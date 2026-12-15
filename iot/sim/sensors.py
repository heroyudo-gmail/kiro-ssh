#!/usr/bin/env python3
"""Simulator sensor IoT untuk EC2-1 (bagian 4.1 rencana1.md).

Empat jenis publisher MQTT: suhu, kelembapan, gerak (berbasis kejadian),
dan smart energy meter. Satu proses == satu sesi == satu kelas Normal.

Pemakaian (lihat 4.5 urutan kerja dan 2.6 Invoke-Ssm):
  python3 sensors.py --duration 300 --devices 5 --jitter 0.2 --qos 1

Variasi antar-sesi (bagian 4.1, "agar data tidak terlalu seragam"):
  --devices, --jitter, dan --qos diubah antar-panggilan skrip ini, bukan
  di dalam kode, agar tercatat jelas di metadata sesi (SessionRecorder).
"""
from __future__ import annotations

import argparse
import json
import random
import threading
import time

import paho.mqtt.client as mqtt

from common import BROKER_HOST, BROKER_PORT, get_mqtt_password, make_mqtt_client, session

STOP = threading.Event()


def _connect(client_id: str) -> mqtt.Client:
    c = make_mqtt_client(client_id)
    c.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
    c.loop_start()
    return c


def _publish_loop(device_id: str, topic: str, qos: int, interval_s: float, jitter: float,
                   payload_fn, stop: threading.Event) -> int:
    client = _connect(f"sensor-{device_id}")
    n_sent = 0
    try:
        while not stop.is_set():
            payload = json.dumps(payload_fn())
            client.publish(topic, payload, qos=qos)
            n_sent += 1
            sleep_s = max(0.05, interval_s * (1 + random.uniform(-jitter, jitter)))
            stop.wait(sleep_s)
    finally:
        client.loop_stop()
        client.disconnect()
    return n_sent


def _temp_payload():
    return {"temp_c": round(random.gauss(24.0, 1.5), 2)}


def _humidity_payload():
    return {"humidity_pct": round(random.gauss(55.0, 5.0), 1)}


def _energy_payload():
    # Muatan lebih besar dari sensor lain (bagian 4.1: "ukuran muatan lebih besar").
    return {
        "power_w": round(random.gauss(120.0, 20.0), 2),
        "voltage_v": round(random.gauss(230.0, 2.0), 2),
        "energy_kwh": round(random.uniform(0, 1000), 3),
        "pf": round(random.uniform(0.9, 1.0), 3),
        "note": "smart-energy-meter",
    }


def _motion_device(device_id: str, qos: int, stop: threading.Event, rate_per_min: float) -> int:
    """Berbasis kejadian (tidak periodik), bagian 4.1."""
    client = _connect(f"sensor-{device_id}")
    n_sent = 0
    try:
        while not stop.is_set():
            # Antarkedatangan kejadian memakai distribusi eksponensial (proses Poisson).
            gap = random.expovariate(rate_per_min / 60.0) if rate_per_min > 0 else 9999
            if stop.wait(gap):
                break
            client.publish(f"sensor/motion/{device_id}", json.dumps({"motion": True}), qos=qos)
            n_sent += 1
    finally:
        client.loop_stop()
        client.disconnect()
    return n_sent


def run(duration_s: int, n_devices: int, jitter: float, qos: int) -> dict:
    STOP.clear()
    get_mqtt_password()  # pastikan cache password siap sebelum banyak thread jalan bersamaan
    threads: list[threading.Thread] = []
    counts: dict[str, int] = {}

    def spawn(name, target, *args):
        def wrapper():
            counts[name] = target(*args)
        t = threading.Thread(target=wrapper, name=name, daemon=True)
        threads.append(t)
        t.start()

    for i in range(n_devices):
        spawn(f"temp-{i}", _publish_loop, f"temp-{i}", f"sensor/temperature/{i}", qos, 5.0, jitter, _temp_payload, STOP)
        spawn(f"hum-{i}", _publish_loop, f"hum-{i}", f"sensor/humidity/{i}", qos, 7.0, jitter, _humidity_payload, STOP)
        spawn(f"energy-{i}", _publish_loop, f"energy-{i}", f"sensor/energy/{i}", qos, 10.0, jitter, _energy_payload, STOP)
        spawn(f"motion-{i}", _motion_device, f"motion-{i}", qos, STOP, 4.0)

    time.sleep(duration_s)
    STOP.set()
    for t in threads:
        t.join(timeout=10)
    return counts


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--duration", type=int, default=300, help="Durasi sesi dalam detik")
    ap.add_argument("--devices", type=int, default=5, help="Jumlah perangkat virtual per jenis sensor")
    ap.add_argument("--jitter", type=float, default=0.2, help="Jitter interval, fraksi 0-1")
    ap.add_argument("--qos", type=int, choices=[0, 1, 2], default=1)
    ap.add_argument("--background", action="store_true", help="Jalankan sebagai trafik latar tanpa mencatat sesi Normal")
    args = ap.parse_args()

    if args.background:
        counts = run(args.duration, args.devices, args.jitter, args.qos)
        print(f"[background] duration={args.duration}s devices={args.devices} total={sum(counts.values())}")
        return

    params = {"duration_s": args.duration, "devices": args.devices, "jitter": args.jitter, "qos": args.qos}
    with session(kind="normal", label="Normal", params=params) as rec:
        counts = run(args.duration, args.devices, args.jitter, args.qos)
        rec.params["messages_sent"] = counts


if __name__ == "__main__":
    main()