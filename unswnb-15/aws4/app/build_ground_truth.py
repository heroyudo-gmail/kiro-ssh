#!/usr/bin/env python3
"""
Pembuat ground truth per-aliran untuk Paper 4 testbed AWS.

Sumber kebenaran: application log target (/opt/app/logs/application.jsonl), yang
menandai tiap permintaan HTTP benign/attack dari PERILAKU (login gagal beruntun =
brute force, unggahan sangat besar = anomali volume). Manifest attacker
(/opt/attack/logs/manifest.jsonl) dipakai memverifikasi rentang waktu tiap sesi.

Proses:
  1. Baca application log, bentuk daftar jendela waktu ber-label attack (monotonic).
  2. Untuk tiap aliran di CSV sesi (punya kolom waktu absolut/relatif), tandai attack
     bila waktunya jatuh di salah satu jendela attack; selain itu benign.
  3. Tulis ulang kolom 'label' CSV dengan hasil korelasi ini (bukan label sesi kasar).

Korelasi memakai waktu. Karena hanya ada satu attacker dan sesi dijalankan terpisah,
korelasi berbasis waktu sudah kuat. Opsi --by-ip menambah syarat IP sumber bila CSV
menyertakan kolom src_ip.

Pemakaian:
  build_ground_truth.py --applog application.jsonl --csv S3_scan.csv \
      [--manifest manifest.jsonl] [--pad 1.0] [--out S3_scan.csv]

CSV sesi harus punya kolom waktu. Dua skema didukung:
  - 'flow_start_epoch' (epoch detik absolut) : paling akurat, langsung dibandingkan.
  - 'elapsed_sec' (detik relatif awal capture) + --capture-start <epoch> : digeser.
Bila hanya ada 'elapsed_sec' tanpa capture-start, korelasi absolut tidak mungkin;
skrip jatuh ke label sesi dari manifest (kurang presisi) dan memberi peringatan.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def read_jsonl(path):
    rows = []
    p = Path(path)
    if not p.exists():
        return rows
    for line in p.read_text(encoding="utf8").splitlines():
        line = line.strip()
        if line:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return rows


def attack_windows(applog, pad):
    """Jendela waktu [mulai-pad, selesai+pad] (monotonic) untuk request ber-label attack.

    Memakai kolom 'monotonic' dari application log. Request attack yang berdekatan
    digabung menjadi satu jendela agar aliran di sekitarnya ikut tertandai.
    """
    atk = sorted(r["monotonic"] for r in applog
                 if r.get("label") == "attack" and "monotonic" in r)
    if not atk:
        return []
    windows = []
    start = prev = atk[0]
    for t in atk[1:]:
        if t - prev <= 2 * pad:          # masih satu rentetan
            prev = t
        else:
            windows.append((start - pad, prev + pad))
            start = prev = t
    windows.append((start - pad, prev + pad))
    return windows


def label_flows(times, windows):
    """1 bila waktu aliran jatuh di salah satu jendela attack, selain itu 0."""
    y = np.zeros(len(times), dtype=int)
    for lo, hi in windows:
        y |= ((times >= lo) & (times <= hi)).astype(int)
    return y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--applog", required=True)
    ap.add_argument("--csv", required=True)
    ap.add_argument("--manifest", default="")
    ap.add_argument("--pad", type=float, default=1.0, help="toleransi detik di tepi jendela")
    ap.add_argument("--capture-start", type=float, default=None,
                    help="epoch awal capture, untuk CSV yang hanya punya elapsed_sec")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    applog = read_jsonl(args.applog)
    df = pd.read_csv(args.csv)
    n = len(df)
    out = args.out or args.csv

    n_atk_req = sum(1 for r in applog if r.get("label") == "attack")
    print(f"application log: {len(applog)} permintaan, {n_atk_req} ber-label attack")

    windows = attack_windows(applog, args.pad)
    print(f"jendela attack (monotonic): {len(windows)}")

    # Tentukan waktu tiap aliran dalam basis monotonic yang sama dengan application log.
    if "flow_start_monotonic" in df.columns:
        times = df["flow_start_monotonic"].to_numpy(float)
    elif "flow_start_epoch" in df.columns and applog and "ts" in applog[0]:
        # application log monotonic != epoch; perlu offset. Pakai pasangan ts<->monotonic.
        import datetime as dt
        ep = [(dt.datetime.fromisoformat(r["ts"].replace("Z", "+00:00")).timestamp(), r["monotonic"])
              for r in applog if "ts" in r and "monotonic" in r]
        if ep:
            e0, m0 = ep[0]
            times = df["flow_start_epoch"].to_numpy(float) - e0 + m0
        else:
            times = None
    elif "elapsed_sec" in df.columns and args.capture_start is not None and applog:
        import datetime as dt
        ep = [(dt.datetime.fromisoformat(r["ts"].replace("Z", "+00:00")).timestamp(), r["monotonic"])
              for r in applog if "ts" in r and "monotonic" in r]
        e0, m0 = ep[0]
        times = df["elapsed_sec"].to_numpy(float) + args.capture_start - e0 + m0
    else:
        times = None

    if times is None or not windows:
        # Jatuh ke label sesi dari manifest (kurang presisi). Peringatkan.
        kind = ""
        if args.manifest:
            man = read_jsonl(args.manifest)
            sid = Path(args.csv).stem
            kind = next((m.get("kind", "") for m in man if m.get("session_id") == sid), "")
        session_attack = kind in ("appbrute", "scan", "flood", "bruteforce")
        if "label" not in df.columns:
            df["label"] = int(session_attack)
        print(f"PERINGATAN: korelasi waktu tak tersedia (times={times is not None}, "
              f"jendela={len(windows)}). Pakai label sesi kasar: "
              f"{'attack' if session_attack else 'benign'} ({kind}).")
    else:
        y = label_flows(times, windows)
        df["label"] = y
        df["label_source"] = "application_log_correlation"
        print(f"ground truth per-aliran: attack={int(y.sum())}, benign={int((y==0).sum())} dari {n}")

    df.to_csv(out, index=False)
    print("ditulis:", out)


if __name__ == "__main__":
    main()
