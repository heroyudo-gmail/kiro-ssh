#!/bin/bash
# Ground Truth Logger sisi ATTACKER. Mencatat APA yang dikirim attacker tiap sesi
# (manifest), sebagai pelengkap application log di target (APA yang diterima).
# Korelasi keduanya lewat chrony memperkuat ground truth.
#
# Pemakaian:
#   log_session.sh begin <session_id> <kind> <target_ip> <planned_seconds>
#   log_session.sh end   <session_id> <kind> <sent_count>
# Keluaran: /opt/attack/logs/manifest.jsonl (satu baris JSON per kejadian).
set -euo pipefail

OUT="/opt/attack/logs/manifest.jsonl"
mkdir -p /opt/attack/logs
EV="${1:?begin|end}"; SID="${2:?session_id}"; KIND="${3:?kind}"
NOW_ISO="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
MONO="$(awk 'BEGIN{print systime()}')"

if [ "$EV" = "begin" ]; then
  TIP="${4:-}"; PLAN="${5:-0}"
  printf '{"event":"begin","session_id":"%s","kind":"%s","target":"%s","planned_s":%s,"ts":"%s","mono":%s}\n' \
    "$SID" "$KIND" "$TIP" "$PLAN" "$NOW_ISO" "$MONO" >> "$OUT"
else
  SENT="${4:-0}"
  printf '{"event":"end","session_id":"%s","kind":"%s","sent":%s,"ts":"%s","mono":%s}\n' \
    "$SID" "$KIND" "$SENT" "$NOW_ISO" "$MONO" >> "$OUT"
fi
tail -1 "$OUT"
