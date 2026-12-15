#!/usr/bin/env bash
# Dijalankan di instance (Amazon Linux 2023) lewat EC2 Instance Connect. Butuh EnableNat=true (pip ke PyPI).
set -euo pipefail
BUCKET="${BUCKET:-ssh-detection-features-232032302717}"
PREFIX="${PREFIX:-iot/}"
NODE="ec2-1"
echo "[1/5] cek koneksi internet (NAT)"
curl -fsS -o /dev/null --max-time 15 https://pypi.org/simple/ || { echo "PyPI tidak terjangkau. Pastikan stack EnableNat=true."; exit 1; }
echo "[2/5] paket sistem"
sudo dnf install -y python3 python3-pip
if sudo dnf install -y python3.11 python3.11-pip; then PY=python3.11; else PY=python3; fi
echo "Python: $($PY --version)"
echo "[3/5] virtualenv"
$PY -m venv "$HOME/iot-venv"
source "$HOME/iot-venv/bin/activate"
pip install --upgrade pip
echo "[4/5] paket Python"
pip install paho-mqtt numpy
echo "[5/5] simpan daftar versi ke S3"
pip freeze > "/tmp/freeze_${NODE}.txt"
aws s3 cp "/tmp/freeze_${NODE}.txt" "s3://${BUCKET}/${PREFIX}setup/freeze_${NODE}.txt"
echo "Selesai. Aktifkan venv dengan: source ~/iot-venv/bin/activate"