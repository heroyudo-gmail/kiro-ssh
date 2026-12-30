#!/usr/bin/env python3
"""
Paper 4 AWS testbed - ekstraksi aliran dari pcap ke CSV 9 fitur.
Dijalankan DI ANALYZER (atau di mana saja yang punya pcap + NFStream).

TANPA inferensi model. Model dan 9 fitur final dihitung ulang di SageMaker memakai
kode p01_data.py yang sama, agar konsisten dengan hasil offline Paper 4. Skrip ini
hanya menyiapkan kolom fitur dan penanda sesi/label kasar.

Kolom keluaran mengikuti urutan fitur p01_data.py:
  duration fwd_pkts bwd_pkts fwd_bytes bwd_bytes fwd_mean bwd_mean src_load dst_load

Satuan mengikuti audit ekstraktor lama (unsw_extract_infer.py):
  - duration = mikrodetik (samakan dengan CIC Flow Duration)
  - src_load = byte/detik, dst_load = paket/detik (pembagi dalam DETIK)

Pemakaian:
  python3 extract_flows.py <pcap> <nama_sesi> <label>  [out_csv]
  label: 0 (benign) atau 1 (ada serangan pada sesi ini). Label per-aliran yang presisi
         ditetapkan di SageMaker dari jadwal sesi; kolom ini hanya penanda kasar.
"""
import os
import sys
import numpy as np
import pandas as pd

CANON = ["duration", "fwd_pkts", "bwd_pkts", "fwd_bytes", "bwd_bytes",
         "fwd_mean", "bwd_mean", "src_load", "dst_load"]


def extract(pcap):
    from nfstream import NFStreamer
    df = NFStreamer(source=pcap, statistical_analysis=True).to_pandas()
    if len(df) == 0:
        return None, None, None
    dur_ms = df.get("bidirectional_duration_ms", pd.Series(np.zeros(len(df))))
    dur_feat_us = dur_ms * 1000.0
    dur_s = (dur_ms / 1000.0).replace(0, np.nan)
    out = pd.DataFrame({
        "duration": dur_feat_us.fillna(0),
        "fwd_pkts": df.get("src2dst_packets", 0).fillna(0),
        "bwd_pkts": df.get("dst2src_packets", 0).fillna(0),
        "fwd_bytes": df.get("src2dst_bytes", 0).fillna(0),
        "bwd_bytes": df.get("dst2src_bytes", 0).fillna(0),
        "fwd_mean": df.get("src2dst_mean_ps", 0).fillna(0),
        "bwd_mean": df.get("dst2src_mean_ps", 0).fillna(0),
        "src_load": (df.get("src2dst_bytes", 0) / dur_s).replace([np.inf, -np.inf], 0).fillna(0),
        "dst_load": (df.get("dst2src_packets", 0) / dur_s).replace([np.inf, -np.inf], 0).fillna(0),
    })[CANON].replace([np.inf, -np.inf], 0).fillna(0).astype(float)
    fs = df.get("bidirectional_first_seen_ms")
    if fs is not None:
        elapsed = ((fs - fs.min()) / 1000.0).values
        epoch = (fs / 1000.0).values              # epoch detik absolut per aliran
    else:
        elapsed = np.arange(len(df)) * 0.5
        epoch = np.full(len(df), np.nan)
    return out, elapsed, epoch


def main():
    if len(sys.argv) < 4:
        print("Usage: extract_flows.py <pcap> <nama_sesi> <label 0|1> [out_csv]")
        sys.exit(1)
    pcap, session, label = sys.argv[1], sys.argv[2], int(sys.argv[3])
    out_csv = sys.argv[4] if len(sys.argv) > 4 else f"/opt/analyzer/csv/{session}.csv"
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)

    feats, elapsed, epoch = extract(pcap)
    if feats is None:
        print("0 aliran. Pastikan capture memakai -i <iface>, bukan -i any.")
        sys.exit(0)
    feats["elapsed_sec"] = np.round(np.asarray(elapsed, float), 3)
    feats["flow_start_epoch"] = np.round(np.asarray(epoch, float), 3)  # untuk korelasi ground truth
    feats["session"] = session
    feats["label"] = label  # label sesi kasar; diganti build_ground_truth.py dari application log
    feats.to_csv(out_csv, index=False)
    print(f"{len(feats)} aliran -> {out_csv} (sesi={session}, label sesi={label})")


if __name__ == "__main__":
    main()
