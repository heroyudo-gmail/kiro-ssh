#!/bin/bash
# Catat CPU dan RAM target tiap interval untuk Tabel 11 Paper 4.
# Dijalankan di TARGET. Keluaran CSV monotonic,cpu_pct,ram_mib ke /opt/app/logs/.
# Pemakaian: monitor_resource.sh <nama_sesi> <durasi_detik> [interval_detik]
set -euo pipefail

SESSION="${1:?nama sesi}"
DURATION="${2:-200}"
INTERVAL="${3:-2}"
OUT="/opt/app/logs/resource_${SESSION}.csv"
mkdir -p /opt/app/logs
echo "monotonic,cpu_pct,ram_mib" > "$OUT"

END=$(( $(date +%s) + DURATION ))
# CPU dihitung dari /proc/stat antar interval; RAM dari proses uvicorn + nginx.
read -r _ a b c idle rest < /proc/stat
prev_idle=$idle
prev_total=$((a+b+c+idle))
while [ "$(date +%s)" -lt "$END" ]; do
  sleep "$INTERVAL"
  read -r _ a b c idle rest < /proc/stat
  total=$((a+b+c+idle))
  d_total=$((total-prev_total)); d_idle=$((idle-prev_idle))
  cpu=0
  [ "$d_total" -gt 0 ] && cpu=$(awk "BEGIN{printf \"%.1f\", (1-($d_idle/$d_total))*100}")
  prev_idle=$idle; prev_total=$total
  ram=$(ps -C uvicorn,nginx -o rss= 2>/dev/null | awk '{s+=$1} END{printf "%.1f", s/1024}')
  printf '%s,%s,%s\n' "$(awk 'BEGIN{print systime()}')" "$cpu" "${ram:-0}" >> "$OUT"
done
echo "monitoring selesai -> $OUT"
wc -l "$OUT"
