#!/bin/bash
# Orkestrator sesi per SKEMA. Dijalankan DI ATTACKER lewat SSM.
# Capture di target dimulai TERPISAH dari localhost sebelum ini (run_session.ps1),
# karena capture ada di sisi target. Skrip ini hanya membangkitkan trafik + manifest.
#
# SKEMA 1 (serangan DIKENAL, selaras data latih): trafik normal + brute force SSH.
# SKEMA 2 (serangan BARU, tidak di data latih): trafik normal + port scan + SYN flood.
#
# Pemakaian:
#   run_skema.sh 1 <ip_target> <session_id> <durasi_normal> <durasi_serangan>
#   run_skema.sh 2 <ip_target> <session_id> <durasi_normal> <durasi_scan> <durasi_flood>
set -euo pipefail

SKEMA="${1:?skema 1|2}"
TARGET="${2:?ip target}"
SID="${3:?session_id}"
S="/opt/attack/scripts"
LOG="/opt/attack/log_session.sh"

if [ "$SKEMA" = "1" ]; then
  DN="${4:-80}"; DA="${5:-80}"
  # Trafik normal aplikasi (benign) dulu.
  $LOG begin "$SID" normal "$TARGET" "$DN"
  bash "$S/session_appnormal.sh" "$TARGET" "$DN" 8 || true
  $LOG end "$SID" normal 0
  # Serangan DIKENAL: brute force SSH (selaras CIC SSH-Bruteforce).
  $LOG begin "$SID" bruteforce "$TARGET" "$DA"
  bash "$S/session_bruteforce.sh" "$TARGET" "$DA" || true
  $LOG end "$SID" bruteforce 0
  echo "SKEMA 1 sesi $SID selesai (normal + brute force SSH)"

elif [ "$SKEMA" = "2" ]; then
  DN="${4:-80}"; DS="${5:-60}"; DF="${6:-60}"
  $LOG begin "$SID" normal "$TARGET" "$DN"
  bash "$S/session_appnormal.sh" "$TARGET" "$DN" 8 || true
  $LOG end "$SID" normal 0
  # Serangan BARU 1: port scan.
  $LOG begin "$SID" scan "$TARGET" "$DS"
  timeout "$DS" bash "$S/session_scan.sh" "$TARGET" || true
  $LOG end "$SID" scan 0
  # Serangan BARU 2: SYN flood terbatas.
  $LOG begin "$SID" flood "$TARGET" "$DF"
  bash "$S/session_flood.sh" "$TARGET" "$DF" || true
  $LOG end "$SID" flood 0
  echo "SKEMA 2 sesi $SID selesai (normal + scan + flood)"

else
  echo "skema harus 1 atau 2"; exit 1
fi
