#!/usr/bin/env python3
"""
Pembuat ground truth per-aliran untuk Paper 4 testbed AWS.

Dua mode pelabelan, sesuai jenis serangan:

1. Mode application log (--applog): untuk serangan yang lewat aplikasi HTTP
   (brute force login HTTP). Application log target menandai tiap permintaan
   benign/attack dari PERILAKU (login gagal beruntun = brute force). Jendela waktu
   attack dibentuk dari kolom 'monotonic' application log.

2. Mode manifest (--from-manifest): untuk serangan NON-HTTP (brute force SSH, port
   scan, SYN flood) yang tidak tercatat di application log. Jendela waktu attack
   dibentuk dari manifest attacker (log_session.sh mencatat begin/end tiap sesi
   serangan dengan stempel epoch 'mono'). Aliran yang waktu mulainya jatuh di jendela
   sesi serangan ditandai attack.

Kedua mode memakai 'flow_start_epoch' (epoch detik absolut per aliran) yang ditulis
extract_flows.py. chrony menjaga jam antarmesin tetap sinkron sehingga korelasi sahih.

Pemakaian:
  # Skema 1 brute force HTTP (lewat aplikasi):
  build_ground_truth.py --csv S.csv --applog application.jsonl --pad 1.0
  # Skema 1 brute force SSH / Skema 2 scan+flood (non-HTTP):
  build_ground_truth.py --csv S.csv --from-manifest manifest.jsonl --attack-kinds bruteforce,scan,flood --pad 2.0
"""
import argparse
import json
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


def windows_from_applog(applog, pad):
    """Jendela attack (epoch) dari application log HTTP. Pakai pasangan ts<->mono untuk
    memetakan 'monotonic' ke epoch, lalu gabungkan request attack berdekatan."""
    import datetime as dt
    pairs = [(dt.datetime.fromisoformat(r["ts"].replace("Z", "+00:00")).timestamp(), r["monotonic"])
             for r in applog if "ts" in r and "monotonic" in r]
    if not pairs:
        return []
    e0, m0 = pairs[0]
    atk = sorted(r["monotonic"] - m0 + e0 for r in applog
                 if r.get("label") == "attack" and "monotonic" in r)
    if not atk:
        return []
    wins, start, prev = [], atk[0], atk[0]
    for t in atk[1:]:
        if t - prev <= 2 * pad:
            prev = t
        else:
            wins.append((start - pad, prev + pad)); start = prev = t
    wins.append((start - pad, prev + pad))
    return wins


def windows_from_manifest(manifest, attack_kinds, pad):
    """Jendela attack (epoch) dari manifest attacker: pasangan begin/end tiap sesi
    serangan dengan kind di attack_kinds. 'mono' pada manifest adalah epoch (date +%s)."""
    begins = {}
    wins = []
    for r in manifest:
        kind = r.get("kind", "")
        if kind not in attack_kinds:
            continue
        sid = r.get("session_id", "") + "|" + kind
        if r.get("event") == "begin":
            begins[sid] = float(r.get("mono", 0))
        elif r.get("event") == "end" and sid in begins:
            lo = begins.pop(sid) - pad
            hi = float(r.get("mono", 0)) + pad
            if hi > lo:
                wins.append((lo, hi))
    return wins


def label_flows(times, windows):
    y = np.zeros(len(times), dtype=int)
    for lo, hi in windows:
        y |= ((times >= lo) & (times <= hi)).astype(int)
    return y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--applog", default="", help="mode application log (serangan HTTP)")
    ap.add_argument("--from-manifest", default="", help="mode manifest (serangan non-HTTP)")
    ap.add_argument("--attack-kinds", default="bruteforce,scan,flood",
                    help="jenis sesi serangan di manifest (dipisah koma)")
    ap.add_argument("--pad", type=float, default=2.0, help="toleransi detik di tepi jendela")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    df = pd.read_csv(args.csv)
    n = len(df)
    out = args.out or args.csv

    if "flow_start_epoch" not in df.columns:
        raise SystemExit("CSV tidak punya kolom flow_start_epoch; jalankan extract_flows.py versi terbaru.")
    times = df["flow_start_epoch"].to_numpy(float)

    if args.applog:
        wins = windows_from_applog(read_jsonl(args.applog), args.pad)
        mode = "application_log_correlation"
    elif args.from_manifest:
        kinds = set(k.strip() for k in args.attack_kinds.split(",") if k.strip())
        wins = windows_from_manifest(read_jsonl(args.from_manifest), kinds, args.pad)
        mode = "manifest_time_window"
    else:
        raise SystemExit("Pilih salah satu: --applog atau --from-manifest")

    print(f"jendela attack: {len(wins)} (mode {mode})")
    if not wins:
        print("PERINGATAN: tidak ada jendela attack terbentuk; semua aliran dilabeli benign.")
    y = label_flows(times, wins)
    df["label"] = y
    df["label_source"] = mode
    print(f"ground truth per-aliran: attack={int(y.sum())}, benign={int((y==0).sum())} dari {n}")

    df.to_csv(out, index=False)
    print("ditulis:", out)


if __name__ == "__main__":
    main()
