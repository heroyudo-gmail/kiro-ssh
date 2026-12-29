#!/bin/bash
# Dijalankan DI TARGET (lewat SSM). Menangkap paket satu sesi ke file pcap.
# Pemakaian: capture_target.sh <nama_sesi> <durasi_detik>
# Contoh    : capture_target.sh S1_normal 300
set -euo pipefail

SESSION="${1:?nama sesi, mis. S1_normal}"
DURATION="${2:-300}"
OUT="/opt/capture"
mkdir -p "$OUT"
PCAP="$OUT/${SESSION}.pcap"

# Antarmuka privat utama (AL2023 umumnya ens5).
IFACE="$(ip -o -4 route show to default | awk '{print $5}')"

echo "Capture sesi=$SESSION iface=$IFACE durasi=${DURATION}s -> $PCAP"
# Tangkap trafik ke/dari port layanan yang diuji (SSH 22, HTTP 8080).
sudo timeout "$DURATION" tcpdump -i "$IFACE" -w "$PCAP" \
  'tcp port 22 or tcp port 8080' || true

echo "Selesai. Ukuran:"
ls -lh "$PCAP"
