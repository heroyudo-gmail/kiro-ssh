#!/bin/bash
# Dijalankan DI ATTACKER (lewat SSM). Flooding INTENSITAS TERBATAS ke target via IP privat.
# Tujuannya membentuk ciri aliran flooding (banyak aliran pendek, laju paket tinggi),
# BUKAN melumpuhkan layanan. Laju dibatasi agar tetap di bawah ambang simulasi DoS dan
# seluruhnya tertahan di dalam VPC privat.
# Pemakaian: session_flood.sh <ip_privat_target> <durasi_detik>
set -euo pipefail

TARGET="${1:?ip privat target}"
DURATION="${2:-120}"

echo "Sesi FLOOD (terbatas) -> $TARGET selama ${DURATION}s"

# SYN flood laju terbatas via nping (hping3 tidak ada di repo AL2023). Laju terkendali,
# bukan --flood. Kepatuhan: untuk intensitas lebih tinggi, ikuti prosedur simulasi DoS AWS.
sudo timeout "$DURATION" nping --tcp -p 8080 --flags SYN --rate 400 -c 1000000 "$TARGET" 2>&1 | tail -5 || true

# Tambahan beban HTTP sah berlaju lebih tinggi (ab) sebagai pergeseran distribusi.
command -v ab >/dev/null && ab -t "$DURATION" -c 20 "http://${TARGET}:8080/" || true

echo "Sesi FLOOD selesai."
