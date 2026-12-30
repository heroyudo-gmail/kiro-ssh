#!/bin/bash
# Session Controller wrapper DI ATTACKER (pelengkap run_session.ps1 di localhost).
# Menjalankan satu sesi mandiri di attacker: catat manifest (begin), jalankan trafik,
# catat manifest (end). Monitor resource attacker berjalan paralel. Capture di target
# tetap dipicu dari localhost (run_session.ps1) karena capture ada di sisi target.
#
# Pemakaian: run_session_local.sh <session_id> <kind> <ip_target> <durasi_detik>
#   kind: appnormal | appbrute | scan | flood
set -euo pipefail

SID="${1:?session_id}"; KIND="${2:?kind}"; TARGET="${3:?ip target}"; SECS="${4:-180}"
S="/opt/attack/scripts"

/opt/attack/log_session.sh begin "$SID" "$KIND" "$TARGET" "$SECS"
/opt/attack/monitor_resource.sh "$SID" "$SECS" 2 &
MON=$!

case "$KIND" in
  appnormal) bash "$S/session_appnormal.sh" "$TARGET" "$SECS" 8 ;;
  appbrute)  bash "$S/session_appbrute.sh"  "$TARGET" "$SECS" ;;
  scan)      bash "$S/session_scan.sh"      "$TARGET" ;;
  flood)     bash "$S/session_flood.sh"     "$TARGET" "$SECS" ;;
  *) echo "kind tidak dikenal: $KIND"; exit 1 ;;
esac

wait "$MON" 2>/dev/null || true
/opt/attack/log_session.sh end "$SID" "$KIND" 0
echo "sesi $SID ($KIND) selesai"
