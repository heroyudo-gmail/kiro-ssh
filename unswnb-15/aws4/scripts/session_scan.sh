#!/bin/bash
# Dijalankan DI ATTACKER (lewat SSM). Port scan ke target via IP privat.
# Menghasilkan banyak aliran sangat pendek satu arah: ciri khas scan pada fitur aliran.
# Pemakaian: session_scan.sh <ip_privat_target>
set -euo pipefail

TARGET="${1:?ip privat target}"
echo "Sesi SCAN -> $TARGET"

# TCP connect + SYN scan rentang port umum. Laju default nmap (bukan flooding).
nmap -sT -p 1-1024 "$TARGET" || true
nmap -sS -p 1-65535 --max-rate 500 "$TARGET" || true

echo "Sesi SCAN selesai."
