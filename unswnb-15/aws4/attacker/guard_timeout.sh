#!/bin/bash
# Automatic Timeout KERAS di ATTACKER. Pengaman mandiri: membunuh seluruh proses
# pembangkit trafik bila melewati batas waktu, meniru batas 28 menit di protokol.
# Dipasang sebagai systemd timer saat bootstrap. Juga bisa dipanggil manual.
#
# Pemakaian manual: guard_timeout.sh <max_seconds>
# Default dipakai timer: membunuh proses serangan yang berjalan lebih lama dari batas.
set -euo pipefail

MAX="${1:-1680}"   # 28 menit
PATTERNS="nmap|nping|hping3|hydra|ab |curl .*8080|session_"

# Bunuh proses pembangkit trafik yang elapsed-nya melebihi MAX detik.
ps -eo pid,etimes,cmd | grep -E "$PATTERNS" | grep -v grep | while read -r pid etimes cmd; do
  if [ "${etimes:-0}" -gt "$MAX" ]; then
    echo "TIMEOUT: bunuh pid=$pid (etimes=${etimes}s > ${MAX}s): $cmd"
    kill -TERM "$pid" 2>/dev/null || true
  fi
done
