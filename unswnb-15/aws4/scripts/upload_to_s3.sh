#!/bin/bash
# Unggah CSV aliran hasil ekstraksi ke S3 untuk diproses di SageMaker.
# Dijalankan DI ANALYZER (lewat SSM). Memakai VPC endpoint S3, jadi tetap jalan
# walau NAT sudah dimatikan.
# Pemakaian: upload_to_s3.sh [bucket] [prefix]
set -euo pipefail

BUCKET="${1:-ssh-detection-features-232032302717}"
PREFIX="${2:-paper4/aws}"
SRC="/opt/analyzer/csv"
REGION="ap-southeast-1"

echo "Unggah $SRC -> s3://${BUCKET}/${PREFIX}/"
aws s3 cp "$SRC" "s3://${BUCKET}/${PREFIX}/" --recursive \
  --exclude "*" --include "*.csv" --region "$REGION"
echo "Selesai. Daftar objek:"
aws s3 ls "s3://${BUCKET}/${PREFIX}/" --region "$REGION"
