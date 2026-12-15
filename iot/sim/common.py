#!/usr/bin/env python3
"""Util bersama untuk simulator (EC2-1) dan generator serangan (EC2-3).

Tidak bergantung pada paket di luar daftar bagian 2.5: paho-mqtt, numpy.
Semua sesi mencatat metadata (jenis, waktu mulai/selesai, parameter) ke
satu baris JSONL lokal, yang diunggah ke S3 prefix iot/raw/sessions/
setelah sesi selesai. Metadata inilah yang dipakai iot_01 untuk pelabelan.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import threading
import time
import uuid
from contextlib import contextmanager

BROKER_HOST = os.environ.get("MQTT_BROKER", "127.0.0.1")
BROKER_PORT = int(os.environ.get("MQTT_PORT", "1883"))
MQTT_USER = os.environ.get("MQTT_USER", "iotdev")
S3_BUCKET = os.environ.get("IOT_BUCKET", "ssh-detection-features-232032302717")
S3_PREFIX = os.environ.get("IOT_PREFIX", "iot/")
SESSION_LOG_DIR = os.environ.get("IOT_SESSION_DIR", os.path.expanduser("~/iot-sessions"))

_PW_LOCK = threading.Lock()
_CACHED_PW: str | None = None


def get_mqtt_password() -> str:
    """Ambil kata sandi broker. Urutan: variabel lingkungan, cache memori, lalu SSM Parameter Store.

    Tidak pernah ditulis ke berkas atau argumen command line (lihat bagian 2.5/2.6).
    """
    global _CACHED_PW
    pw = os.environ.get("MQTT_PASS")
    if pw:
        return pw
    with _PW_LOCK:
        if _CACHED_PW is not None:
            return _CACHED_PW
        region = os.environ.get("AWS_REGION", "ap-southeast-1")
        out = subprocess.check_output(
            [
                "aws", "ssm", "get-parameter", "--name", "/iot/mqtt_pass",
                "--with-decryption", "--query", "Parameter.Value", "--output", "text",
                "--region", region,
            ],
            text=True,
        )
        _CACHED_PW = out.strip()
        return _CACHED_PW


def make_mqtt_client(client_id: str, user: str | None = None, pw: str | None = None):
    """Buat klien paho-mqtt yang kompatibel dengan paho-mqtt v1.x maupun v2.x."""
    import paho.mqtt.client as mqtt

    kwargs = {"client_id": client_id, "protocol": mqtt.MQTTv311}
    cb_api = getattr(mqtt, "CallbackAPIVersion", None)
    if cb_api is not None:
        kwargs["callback_api_version"] = cb_api.VERSION2
    client = mqtt.Client(**kwargs)
    client.username_pw_set(user or MQTT_USER, pw if pw is not None else get_mqtt_password())
    return client


def new_session_id(kind: str) -> str:
    """ID sesi: <kind>-<epoch>-<8 hex acak>, dipakai juga sebagai nama berkas pcap (bagian 4, 4.3)."""
    return f"{kind}-{int(time.time())}-{uuid.uuid4().hex[:8]}"


def _get_local_ip(target_host: str, target_port: int) -> str | None:
    """Dapatkan IP lokal yang merutekan ke target_host tanpa mengirim paket."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect((target_host, target_port))
            return sock.getsockname()[0]
    except OSError:
        return None


class SessionRecorder:
    """Mencatat metadata satu sesi (bagian "Pengambilan data dan pelabelan" di bab 4).

    Satu baris JSONL per sesi: session_id, kind, label, host, host_ip, waktu mulai/selesai,
    dan parameter bebas (jumlah perangkat, intensitas, dsb). File lokal lalu diunggah
    ke S3 dengan upload_sessions.sh.
    """

    def __init__(self, kind: str, label: str, params: dict | None = None):
        self.session_id = new_session_id(kind)
        self.kind = kind
        self.label = label
        self.params = params or {}
        self.host = socket.gethostname()
        self.host_ip = _get_local_ip(BROKER_HOST, BROKER_PORT)
        self.t_start: float | None = None
        self.t_end: float | None = None

    def __enter__(self) -> "SessionRecorder":
        self.t_start = time.time()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.t_end = time.time()
        os.makedirs(SESSION_LOG_DIR, exist_ok=True)
        path = os.path.join(SESSION_LOG_DIR, f"{self.session_id}.json")
        record = {
            "session_id": self.session_id,
            "kind": self.kind,
            "label": self.label,
            "host": self.host,
            "host_ip": self.host_ip,
            "t_start_unix": self.t_start,
            "t_end_unix": self.t_end,
            "duration_s": (self.t_end or 0) - (self.t_start or 0),
            "params": self.params,
            "error": None if exc_type is None else f"{exc_type.__name__}: {exc}",
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(record, f, ensure_ascii=False)
            f.write("\n")
        print(f"[session] {self.session_id} label={self.label} duration={record['duration_s']:.1f}s")
        # Tidak menekan exception: kegagalan skenario tetap harus terlihat di keluaran SSM.


@contextmanager
def session(kind: str, label: str, params: dict | None = None):
    rec = SessionRecorder(kind, label, params)
    with rec:
        yield rec