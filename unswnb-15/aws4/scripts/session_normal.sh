#!/bin/bash
# Dijalankan DI ATTACKER (lewat SSM). Trafik NORMAL ke target via IP privat.
# Banyak permintaan HTTP sah + sesi SSH interaktif singkat. Ini membentuk contoh
# "benign" yang dibutuhkan model untuk verifikasi (interval Wilson pada kelas normal).
# Pemakaian: session_normal.sh <ip_privat_target> <durasi_detik>
set -euo pipefail

TARGET="${1:?ip privat target, mis. 10.6.2.x}"
DURATION="${2:-300}"
END=$(( $(date +%s) + DURATION ))

echo "Sesi NORMAL -> $TARGET selama ${DURATION}s"
while [ "$(date +%s)" -lt "$END" ]; do
  # HTTP sah berukuran wajar, laju sedang.
  curl -s -o /dev/null "http://${TARGET}:8080/" || true
  curl -s -o /dev/null "http://${TARGET}:8080/index.html" || true
  sleep 0.5
done
echo "Sesi NORMAL selesai."
