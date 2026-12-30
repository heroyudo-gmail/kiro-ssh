#!/bin/bash
# Resource Monitor di ATTACKER. Catat CPU, RAM, dan trafik jaringan tiap interval.
# Keluaran CSV monotonic,cpu_pct,ram_mib,rx_bytes,tx_bytes ke /opt/attack/logs/.
# Pemakaian: monitor_resource.sh <nama_sesi> <durasi_detik> [interval_detik]
set -euo pipefail

SESSION="${1:?nama sesi}"
DURATION="${2:-200}"
INTERVAL="${3:-2}"
OUT="/opt/attack/logs/resource_${SESSION}.csv"
mkdir -p /opt/attack/logs
echo "monotonic,cpu_pct,ram_mib,rx_bytes,tx_bytes" > "$OUT"

IFACE="$(ip -o -4 route show to default | awk '{print $5}')"
read -r _ a b c idle _ < /proc/stat
prev_idle=$idle; prev_total=$((a+b+c+idle))
END=$(( $(date +%s) + DURATION ))
while [ "$(date +%s)" -lt "$END" ]; do
  sleep "$INTERVAL"
  read -r _ a b c idle _ < /proc/stat
  total=$((a+b+c+idle)); d_total=$((total-prev_total)); d_idle=$((idle-prev_idle))
  cpu=0; [ "$d_total" -gt 0 ] && cpu=$(awk "BEGIN{printf \"%.1f\",(1-($d_idle/$d_total))*100}")
  prev_idle=$idle; prev_total=$total
  mem=$(free -m | awk '/^Mem:/{print $3}')
  rx=$(cat /sys/class/net/$IFACE/statistics/rx_bytes 2>/dev/null || echo 0)
  tx=$(cat /sys/class/net/$IFACE/statistics/tx_bytes 2>/dev/null || echo 0)
  printf '%s,%s,%s,%s,%s\n' "$(awk 'BEGIN{print systime()}')" "$cpu" "${mem:-0}" "$rx" "$tx" >> "$OUT"
done
echo "monitoring attacker selesai -> $OUT"; wc -l "$OUT"
