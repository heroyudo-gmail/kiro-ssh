#!/bin/bash
# Dijalankan DI ATTACKER. Trafik aplikasi NORMAL ke FastAPI target via IP privat.
# Variasi transaksi: login sah, dashboard, upload/download ukuran wajar. Membentuk
# banyak aliran benign berlabel (ground truth dari application log target).
# Pemakaian: session_appnormal.sh <ip_privat_target> <durasi_detik> [paralel]
set -euo pipefail

TARGET="${1:?ip privat target}"
DURATION="${2:-200}"
PAR="${3:-8}"
BASE="http://${TARGET}:8080"
END=$(( $(date +%s) + DURATION ))

worker() {
  local creds=("alice:wonderland-9271" "bob:builder-5513" "demo:demo-portal-4408")
  while [ "$(date +%s)" -lt "$END" ]; do
    c=${creds[$((RANDOM % 3))]}
    u=${c%%:*}; p=${c##*:}
    curl -s -o /dev/null "$BASE/" 
    curl -s -o /dev/null -X POST "$BASE/login" -d "username=$u&password=$p"
    curl -s -o /dev/null "$BASE/dashboard"
    curl -s -o /dev/null "$BASE/download?size=$((RANDOM % 200000 + 1000))"
    head -c $((RANDOM % 300000 + 1000)) /dev/urandom > /tmp/up.bin
    curl -s -o /dev/null -F "f=@/tmp/up.bin" "$BASE/upload"
    curl -s -o /dev/null -X POST "$BASE/logout"
    sleep 0.2
  done
}

for i in $(seq 1 "$PAR"); do worker & done
wait
echo "sesi APP NORMAL selesai (paralel=$PAR)"
