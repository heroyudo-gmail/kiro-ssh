#!/bin/bash
# Labeled Traffic Replay (OPSIONAL) di ATTACKER. Kerangka pemutar ulang rekaman
# berlabel ke target, agar sesi "pemutaran ulang" dapat dibandingkan dengan sesi
# "langsung". Rekaman berlabel (mis. CSV CSE-CIC-IDS2018) harus sudah diunduh ke
# /opt/attack/replay/. Replay di sini membangkitkan ulang pola HTTP sesuai rekaman,
# BUKAN mengirim ulang paket mentah (yang butuh tcpreplay dan L2 yang tidak tersedia
# di subnet biasa).
#
# Status: KERANGKA. Isi pemetaan rekaman->permintaan sesuai kebutuhan sebelum pakai.
# Pemakaian: replay_labeled.sh <ip_target> <file_rekaman.csv> <durasi_detik>
set -euo pipefail

TARGET="${1:?ip privat target}"
RECORD="${2:?file rekaman berlabel csv}"
DURATION="${3:-180}"
BASE="http://${TARGET}:8080"

[ -f "$RECORD" ] || { echo "Rekaman tidak ada: $RECORD"; exit 1; }
echo "REPLAY (kerangka) dari $RECORD ke $BASE selama ${DURATION}s"
echo "CATATAN: lengkapi pemetaan baris rekaman -> permintaan HTTP sebelum eksperimen."
# Contoh placeholder: tiap baris memicu satu permintaan. Ganti sesuai skema rekaman.
END=$(( $(date +%s) + DURATION )); n=0
while IFS= read -r line && [ "$(date +%s)" -lt "$END" ]; do
  curl -s -o /dev/null "$BASE/" && n=$((n+1))
done < <(tail -n +2 "$RECORD")
echo "replay selesai, permintaan=$n"
