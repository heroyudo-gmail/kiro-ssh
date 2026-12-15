#!/usr/bin/env bash
# Uji kirim satu pesan MQTT ke broker. Pemakaian: bash test_mqtt.sh <IP-privat-EC2-2>
set -euo pipefail
BROKER="${1:?Beri IP privat EC2-2}"
PASS="$(aws ssm get-parameter --name /iot/mqtt_pass --with-decryption --query Parameter.Value --output text --region ap-southeast-1)"
source "$HOME/iot-venv/bin/activate"
BROKER="$BROKER" PASS="$PASS" python - <<'PY'
import os
import paho.mqtt.publish as p
p.single('test/hello', 'uji', hostname=os.environ['BROKER'], auth={'username': 'iotdev', 'password': os.environ['PASS']})
print('terkirim')
PY