#!/usr/bin/env bash
# Dijalankan di instance (Amazon Linux 2023) lewat EC2 Instance Connect. Butuh EnableNat=true (pip ke PyPI).
set -euo pipefail
BUCKET="${BUCKET:-ssh-detection-features-232032302717}"
PREFIX="${PREFIX:-iot/}"
NODE="ec2-2"
echo "[1/5] cek koneksi internet (NAT)"
curl -fsS -o /dev/null --max-time 15 https://pypi.org/simple/ || { echo "PyPI tidak terjangkau. Pastikan stack EnableNat=true."; exit 1; }
echo "[2/5] paket sistem"
sudo dnf install -y tcpdump python3 python3-pip
if sudo dnf install -y python3.11 python3.11-pip; then PY=python3.11; else PY=python3; fi
echo "Python: $($PY --version)"
echo "[3/5] virtualenv"
$PY -m venv "$HOME/iot-venv"
source "$HOME/iot-venv/bin/activate"
pip install --upgrade pip
echo "[4/5] paket Python"
pip install scikit-learn xgboost-cpu numpy pandas joblib scapy psutil paho-mqtt
echo "[4b] Mosquitto dari kode sumber"
MQTT_PASS="${MQTT_PASS:-$(aws ssm get-parameter --name /iot/mqtt_pass --with-decryption --query Parameter.Value --output text --region ap-southeast-1)}"
: "${MQTT_PASS:?Kata sandi kosong. Buat parameter /iot/mqtt_pass atau set MQTT_PASS}"
MOSQ_VER="${MOSQ_VER:-2.0.18}"
sudo dnf install -y gcc gcc-c++ make cmake openssl-devel libuuid-devel tar gzip
sudo dnf install -y cjson-devel || echo "cjson-devel tidak ada di repositori; build memakai WITH_CJSON=no"
CJ=no; rpm -q cjson-devel >/dev/null 2>&1 && CJ=yes
cd /tmp
curl -fLO "https://mosquitto.org/files/source/mosquitto-${MOSQ_VER}.tar.gz"
tar xzf "mosquitto-${MOSQ_VER}.tar.gz"
cd "mosquitto-${MOSQ_VER}"
make WITH_DOCS=no WITH_CJSON=$CJ WITH_WEBSOCKETS=no -j"$(nproc)"
sudo make install WITH_DOCS=no WITH_CJSON=$CJ WITH_WEBSOCKETS=no
echo /usr/local/lib | sudo tee /etc/ld.so.conf.d/local.conf >/dev/null
sudo ldconfig
sudo useradd --system --no-create-home --shell /sbin/nologin mosquitto 2>/dev/null || true
sudo mkdir -p /etc/mosquitto /var/lib/mosquitto /var/log/mosquitto
sudo tee /etc/mosquitto/mosquitto.conf >/dev/null <<'CONF'
listener 1883
allow_anonymous false
password_file /etc/mosquitto/passwd
persistence true
persistence_location /var/lib/mosquitto/
log_dest file /var/log/mosquitto/mosquitto.log
log_type all
connection_messages true
CONF
sudo /usr/local/bin/mosquitto_passwd -b -c /etc/mosquitto/passwd iotdev "$MQTT_PASS"
sudo chown -R mosquitto:mosquitto /etc/mosquitto /var/lib/mosquitto /var/log/mosquitto
sudo chmod 700 /etc/mosquitto/passwd
sudo tee /etc/systemd/system/mosquitto.service >/dev/null <<'UNIT'
[Unit]
Description=Mosquitto MQTT broker
After=network.target

[Service]
User=mosquitto
ExecStart=/usr/local/sbin/mosquitto -c /etc/mosquitto/mosquitto.conf
Restart=on-failure

[Install]
WantedBy=multi-user.target
UNIT
sudo systemctl daemon-reload
sudo systemctl enable --now mosquitto
sleep 2
systemctl is-active mosquitto
mosquitto_pub -h 127.0.0.1 -u iotdev -P "$MQTT_PASS" -t test/hello -m ok && echo "Broker menerima pesan uji."
echo "[5/5] simpan daftar versi ke S3"
pip freeze > "/tmp/freeze_${NODE}.txt"
aws s3 cp "/tmp/freeze_${NODE}.txt" "s3://${BUCKET}/${PREFIX}setup/freeze_${NODE}.txt"
echo "Selesai. Aktifkan venv dengan: source ~/iot-venv/bin/activate"