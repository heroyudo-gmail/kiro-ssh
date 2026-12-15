#!/usr/bin/env bash
# Tangkap paket MQTT di EC2-2 (gateway) dengan tcpdump dan unggah ke S3 iot/raw/pcap/.
# Pemakaian:
#   bash capture_ec2-2.sh start [tag]
#   bash capture_ec2-2.sh stop
#   bash capture_ec2-2.sh status
#   bash capture_ec2-2.sh upload
set -euo pipefail

CMD="${1:-status}"
TAG="${2:-mqtt}"
REGION="${AWS_REGION:-ap-southeast-1}"
BUCKET="${IOT_BUCKET:-ssh-detection-features-232032302717}"
PREFIX="${IOT_PREFIX:-iot/}"
PCAP_DIR="${IOT_PCAP_DIR:-$HOME/iot-pcap}"
PID_FILE="${PCAP_DIR}/tcpdump.pid"
LOG_FILE="${PCAP_DIR}/tcpdump.log"
ROTATE_MB="${IOT_PCAP_ROTATE_MB:-100}"

detect_iface() {
  local iface
  iface="$(ip -o -4 route show to 10.20.1.0/24 2>/dev/null | awk '{print $3; exit}' || true)"
  if [ -z "$iface" ]; then
    iface="any"
  fi
  echo "$iface"
}

is_running() {
  if [ -f "$PID_FILE" ]; then
    local pid
    pid="$(cat "$PID_FILE")"
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
      return 0
    fi
  fi
  return 1
}

case "$CMD" in
  start)
    mkdir -p "$PCAP_DIR"
    if is_running; then
      echo "tcpdump sudah berjalan (PID $(cat "$PID_FILE"))."
      exit 0
    fi
    IFACE="$(detect_iface)"
    TS_UTC="$(date -u +%Y%m%d_%H%M%S)"
    OUT_PATTERN="${PCAP_DIR}/${TAG}-${TS_UTC}.pcap"
    # -Z root mencegah drop privilege yang menyebabkan gagal membuat file rotasi berikutnya.
    nohup sudo tcpdump -i "$IFACE" -nn -s 0 -Z root -C "$ROTATE_MB" \
      -w "$OUT_PATTERN" 'tcp port 1883 or tcp port 8883' \
      >"$LOG_FILE" 2>&1 &
    PID=$!
    echo "$PID" > "$PID_FILE"
    sleep 1
    if kill -0 "$PID" 2>/dev/null; then
      echo "tcpdump aktif di interface $IFACE (PID $PID), pola: $OUT_PATTERN"
    else
      echo "Gagal memulai tcpdump. Log:"
      cat "$LOG_FILE" || true
      exit 1
    fi
    ;;

  stop)
    if ! is_running; then
      echo "tcpdump tidak sedang berjalan."
      rm -f "$PID_FILE"
      exit 0
    fi
    PID="$(cat "$PID_FILE")"
    sudo kill -INT "$PID" 2>/dev/null || true
    for _ in $(seq 1 10); do
      if ! kill -0 "$PID" 2>/dev/null; then
        break
      fi
      sleep 0.5
    done
    if kill -0 "$PID" 2>/dev/null; then
      sudo kill -TERM "$PID" 2>/dev/null || true
      sleep 1
    fi
    rm -f "$PID_FILE"
    echo "tcpdump dihentikan. Berkas di $PCAP_DIR:"
    ls -lh "$PCAP_DIR"/*.pcap* 2>/dev/null || true
    ;;

  status)
    if is_running; then
      echo "RUNNING (PID $(cat "$PID_FILE"))"
    else
      echo "STOPPED"
    fi
    ls -lh "$PCAP_DIR"/*.pcap* 2>/dev/null || echo "Belum ada berkas pcap."
    ;;

  upload)
    if is_running; then
      echo "Hentikan tcpdump dulu sebelum upload agar berkas terakhir ter-flush."
      exit 1
    fi
    shopt -s nullglob
    pcaps=("$PCAP_DIR"/*.pcap)
    if [ ${#pcaps[@]} -gt 0 ]; then
      gzip -f "${pcaps[@]}"
    fi
    gzs=("$PCAP_DIR"/*.pcap.gz)
    if [ ${#gzs[@]} -eq 0 ]; then
      echo "Tidak ada berkas .pcap.gz untuk diunggah di $PCAP_DIR"
      exit 0
    fi
    for gz in "${gzs[@]}"; do
      aws s3 cp "$gz" "s3://${BUCKET}/${PREFIX}raw/pcap/$(hostname)/$(basename "$gz")" --region "$REGION"
    done
    mkdir -p "$PCAP_DIR/uploaded"
    mv "${gzs[@]}" "$PCAP_DIR/uploaded/"
    echo "Terunggah ${#gzs[@]} berkas pcap.gz dari $PCAP_DIR"
    ;;

  *)
    echo "Perintah tidak dikenal: $CMD (pakai: start [tag] | stop | status | upload)"
    exit 2
    ;;
esac
