#!/usr/bin/env bash
# Unggah metadata sesi (JSON per sesi di ~/iot-sessions) ke S3 iot/raw/sessions/.
# Dipanggil setelah satu batch sesi selesai di EC2-1 atau EC2-3 (bagian 4.5, langkah 4-5).
set -euo pipefail
REGION="${AWS_REGION:-ap-southeast-1}"
BUCKET="${IOT_BUCKET:-ssh-detection-features-232032302717}"
PREFIX="${IOT_PREFIX:-iot/}"
DIR="${IOT_SESSION_DIR:-$HOME/iot-sessions}"
if [ ! -d "$DIR" ] || [ -z "$(ls -A "$DIR" 2>/dev/null)" ]; then
  echo "Tidak ada metadata sesi di $DIR"; exit 0
fi
aws s3 cp "$DIR" "s3://${BUCKET}/${PREFIX}raw/sessions/$(hostname)/" --recursive --region "$REGION"
echo "Terunggah $(ls "$DIR" | wc -l) berkas metadata dari $DIR"