# Runbook Testbed AWS Paper 4 (`aws4`)

Urutan lengkap: deploy, instalasi, jalankan sesi via IP privat, kumpulkan CSV ke S3,
hentikan, hapus stack. Lihat [`rencana.md`](rencana.md) untuk analisis desain.

**Prinsip:** komputasi berat di SageMaker. EC2 hanya membangkitkan dan menangkap
trafik lalu mengunggah CSV. NAT dipakai untuk instalasi; seluruh trafik uji antar-mesin
memakai IP privat.

Variabel yang dipakai di contoh:

```bash
REGION=ap-southeast-1
PROJECT=paper4-aws
BUCKET=ssh-detection-features-232032302717
```

---

## 1. Deploy (urut; tiap stack tunggu CREATE_COMPLETE sebelum lanjut)

NAT aktif selama tahap ini agar bootstrap bisa memasang paket.

```bash
aws cloudformation deploy --region $REGION \
  --stack-name ${PROJECT}-network \
  --template-file cloudformation/01-network.yaml \
  --capabilities CAPABILITY_IAM \
  --parameter-overrides ProjectName=$PROJECT

aws cloudformation deploy --region $REGION \
  --stack-name ${PROJECT}-attacker \
  --template-file cloudformation/02-attacker.yaml \
  --parameter-overrides ProjectName=$PROJECT

aws cloudformation deploy --region $REGION \
  --stack-name ${PROJECT}-target \
  --template-file cloudformation/03-target.yaml \
  --parameter-overrides ProjectName=$PROJECT

aws cloudformation deploy --region $REGION \
  --stack-name ${PROJECT}-analyzer \
  --template-file cloudformation/04-analyzer.yaml \
  --parameter-overrides ProjectName=$PROJECT
```

## 2. Catat IP privat dan ID instance

```bash
TARGET_IP=$(aws cloudformation describe-stacks --region $REGION \
  --stack-name ${PROJECT}-target \
  --query "Stacks[0].Outputs[?OutputKey=='TargetPrivateIp'].OutputValue" --output text)

ATTACKER_ID=$(aws cloudformation describe-stacks --region $REGION \
  --stack-name ${PROJECT}-attacker \
  --query "Stacks[0].Outputs[?OutputKey=='AttackerInstanceId'].OutputValue" --output text)

TARGET_ID=$(aws cloudformation describe-stacks --region $REGION \
  --stack-name ${PROJECT}-target \
  --query "Stacks[0].Outputs[?OutputKey=='TargetInstanceId'].OutputValue" --output text)

ANALYZER_ID=$(aws cloudformation describe-stacks --region $REGION \
  --stack-name ${PROJECT}-analyzer \
  --query "Stacks[0].Outputs[?OutputKey=='AnalyzerInstanceId'].OutputValue" --output text)

echo "target=$TARGET_IP attacker=$ATTACKER_ID target_id=$TARGET_ID analyzer=$ANALYZER_ID"
```

## 3. Tunggu bootstrap selesai

Cek penanda `setup_done` di tiap mesin lewat SSM. Attacker menandai `/opt/attack/setup_done`,
target `/opt/setup_done`, analyzer `/opt/analyzer/setup_done`.

```bash
aws ssm send-command --region $REGION --instance-ids $ATTACKER_ID \
  --document-name AWS-RunShellScript \
  --parameters 'commands=["cat /opt/attack/setup_done 2>/dev/null || echo BELUM"]'
# ulangi query hasilnya dengan: aws ssm get-command-invocation ...
```

## 4. (Opsional) Matikan NAT untuk hemat biaya

Setelah semua alat terpasang, trafik uji tidak butuh NAT. Unggahan S3 tetap jalan
lewat VPC endpoint. Untuk mematikan NAT, hapus route keluar privat:

```bash
# Cari route table privat, lalu hapus route 0.0.0.0/0 yang menunjuk NAT.
# Nyalakan kembali dengan create-route bila perlu instalasi tambahan.
```

Cara paling sederhana dan tanpa risiko salah hapus: biarkan NAT aktif selama lab
singkat, dan hapus seluruh stack di akhir (Bagian 9). Untuk lab panjang, pertimbangkan
mematikan NAT di sela sesi.

## 5. Mengirim perintah ke mesin (pola SSM)

Semua skrip di `scripts/` dijalankan lewat SSM. Salin isi skrip ke perintah, atau
unduh dulu dari S3 ke mesin. Contoh menjalankan satu sesi normal di attacker:

```bash
aws ssm send-command --region $REGION --instance-ids $ATTACKER_ID \
  --document-name AWS-RunShellScript \
  --parameters "commands=[\"bash -s $TARGET_IP 300\"]" \
  --cli-input-json file://<(printf '{}')   # ganti dengan isi session_normal.sh
```

Untuk kemudahan, unggah skrip ke S3 lalu tarik di mesin:

```bash
aws s3 cp scripts/ s3://$BUCKET/paper4/aws/scripts/ --recursive --region $REGION
# di tiap mesin (via SSM): aws s3 cp s3://.../scripts/ /opt/scripts/ --recursive
```

## 6. Jalankan sesi (meniru beberapa "hari" Paper 4)

Untuk tiap sesi: mulai capture di TARGET, lalu jalankan trafik di ATTACKER ke
`$TARGET_IP`. Durasi capture harus menutupi durasi trafik.

| Sesi | Capture di target | Trafik di attacker |
|---|---|---|
| S1 normal | `capture_target.sh S1_normal 300` | `session_normal.sh $TARGET_IP 300` |
| S2 scan | `capture_target.sh S2_scan 300` | `session_normal.sh $TARGET_IP 300` lalu `session_scan.sh $TARGET_IP` |
| S3 brute | `capture_target.sh S3_brute 300` | `session_normal.sh $TARGET_IP 300` + `session_bruteforce.sh $TARGET_IP` |
| S4 flood | `capture_target.sh S4_flood 240` | `session_normal.sh $TARGET_IP 240` + `session_flood.sh $TARGET_IP 120` |
| S5 campur | `capture_target.sh S5_mix 360` | gabungan S2-S4 bergiliran |

Setiap sesi memberi satu pcap di target (`/opt/capture/<sesi>.pcap`).

## 7. Ekstraksi aliran dan unggah ke S3

Pindahkan pcap dari target ke analyzer (lewat S3 sementara atau salinan SSM), lalu di
analyzer ekstrak tiap pcap menjadi CSV dan unggah:

```bash
# di analyzer (via SSM), untuk tiap sesi:
python3 /opt/scripts/extract_flows.py /opt/analyzer/pcap/S1_normal.pcap S1_normal 0
python3 /opt/scripts/extract_flows.py /opt/analyzer/pcap/S4_flood.pcap  S4_flood  1
# ...
bash /opt/scripts/upload_to_s3.sh $BUCKET paper4/aws
```

Label 0/1 di sini hanya penanda kasar per sesi. Label per-aliran yang presisi
ditetapkan di SageMaker dari jadwal serangan tiap sesi.

## 8. Lanjut ke SageMaker

CSV sesi kini ada di `s3://$BUCKET/paper4/aws/`. Tahap berikutnya membuat notebook
SageMaker yang: membaca CSV sesi, menghitung 9 fitur final dengan logika `p01_data.py`,
menjalankan kebijakan P1/P2/P3 pada urutan sesi, dan menghasilkan tabel untuk paper.
Notebook ini dibuat terpisah setelah data sesi nyata tersedia.

## 9. Hentikan dan hapus (biaya kembali nol)

**Urutan wajib: hapus 3 EC2 dan pastikan tuntas, baru hapus network (VPC/NAT).**
Network tidak boleh dihapus selama masih ada EC2 hidup. Di Windows, pakai
`destroy.ps1` yang sudah memverifikasi tiap tahap. Padanan Bash:

```bash
# 1) hapus EC2 dulu, tunggu TIAP stack benar-benar hilang (satu per satu)
for s in analyzer attacker target; do
  aws cloudformation delete-stack --region $REGION --stack-name ${PROJECT}-$s
done
for s in analyzer attacker target; do
  aws cloudformation wait stack-delete-complete --region $REGION --stack-name ${PROJECT}-$s \
    || { echo "GAGAL: ${PROJECT}-$s belum terhapus. JANGAN hapus network."; exit 1; }
done

# 2) verifikasi tidak ada EC2 testbed yang masih hidup
LIVE=$(aws ec2 describe-instances --region $REGION \
  --filters "Name=tag:Role,Values=attacker,target,analyzer" \
            "Name=instance-state-name,Values=pending,running,stopping,stopped" \
  --query "length(Reservations[].Instances[])" --output text)
[ "$LIVE" = "0" ] || { echo "BERHENTI: masih ada $LIVE EC2. Jangan hapus network."; exit 1; }

# 3) baru hapus network, tunggu NAT lepas
aws cloudformation delete-stack --region $REGION --stack-name ${PROJECT}-network
aws cloudformation wait stack-delete-complete --region $REGION --stack-name ${PROJECT}-network

# 4) pastikan tak ada EIP/NAT tertinggal
aws ec2 describe-addresses --region $REGION --query "Addresses[].PublicIp"
aws ec2 describe-nat-gateways --region $REGION --filter "Name=state,Values=available,pending" \
  --query "NatGateways[].NatGatewayId"
```

## 10. Kontrol biaya dan kepatuhan (wajib)

- Pasang AWS Budgets alert sebelum mulai.
- NAT penyumbang biaya utama. Hapus stack di akhir lab.
- Seluruh trafik serangan tertahan di VPC privat, hanya ke IP privat target milik
  sendiri. Tidak ada serangan keluar ke internet.
- Flooding dibatasi laju (`session_flood.sh`). Untuk intensitas lebih tinggi, ikuti
  prosedur simulasi DoS AWS lebih dulu.
- Brute force memakai daftar kata umum tanpa password benar target. Akun `testuser`
  di target memakai password acak panjang.
