#!/bin/bash
# SKEMA 1 (serangan DIKENAL). Dijalankan DI ATTACKER lewat SSM.
# Brute force SSH ke port 22 target via IP privat. Serangan ini SELARAS dengan data
# latih (CSE-CIC-IDS2018 SSH-Bruteforce), sehingga model dasar diharapkan mengenalinya.
#
# Memakai ssh_probe.py (pengganti hydra yang tidak tersedia di repo AL2023). ssh_probe
# membuka banyak koneksi TCP ke port 22 lalu memutus setelah banner, membentuk pola
# banyak aliran SSH pendek dan gagal. Tidak membobol akun; tanpa kata sandi benar.
#
# Pemakaian: session_bruteforce.sh <ip_privat_target> <durasi_detik>
set -euo pipefail

TARGET="${1:?ip privat target}"
DURATION="${2:-120}"
PROBE="/opt/attack/ssh_probe.py"
END=$(( $(date +%s) + DURATION ))

echo "Sesi SKEMA 1 BRUTE FORCE SSH -> $TARGET:22 selama ${DURATION}s"
n=0
while [ "$(date +%s)" -lt "$END" ]; do
  # 300 percobaan koneksi SSH per putaran; ulang sampai durasi habis.
  python3 "$PROBE" "$TARGET" 22 300 >/dev/null 2>&1 || true
  n=$((n+300))
done
echo "Sesi SKEMA 1 selesai, perkiraan percobaan koneksi SSH=$n"
