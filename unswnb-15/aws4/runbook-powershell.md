# Runbook PowerShell - Testbed AWS Paper 4 (dijalankan dari localhost)

Versi PowerShell dari [`runbook.md`](runbook.md) agar bisa dijalankan langsung dari
laptop Windows. Seluruh operasi memakai AWS CLI dan SSM; **tidak perlu SSH** ke mesin
mana pun. Localhost hanya pengendali. Trafik serangan tetap antar-IP privat di dalam VPC.

Pelajaran dari testbed konferensi di [`../../aws/DEPLOY_GUIDE.md`](../../aws/DEPLOY_GUIDE.md):
kirim perintah lewat SSM document JSON, bukan tempel skrip panjang; pasang alat sebagai
langkah SSM tersendiri sebagai jaring pengaman; unggah skrip lewat S3 lalu tarik di mesin.

## Prasyarat di localhost

```powershell
aws sts get-caller-identity          # pastikan akun benar
aws --version                        # AWS CLI v2
```

Izin IAM yang diperlukan: CloudFormation, EC2, IAM, SSM, S3. Plugin Session Manager
hanya perlu bila ingin shell interaktif (`aws ssm start-session`); untuk runbook ini
cukup `send-command`.

```powershell
$REGION  = "ap-southeast-1"
$PROJECT = "paper4-aws"
$BUCKET  = "ssh-detection-features-232032302717"
```

## 1. Deploy (urut; tiap stack tunggu selesai)

```powershell
aws cloudformation deploy --region $REGION --stack-name "$PROJECT-network" `
  --template-file cloudformation/01-network.yaml --capabilities CAPABILITY_IAM `
  --parameter-overrides ProjectName=$PROJECT

aws cloudformation deploy --region $REGION --stack-name "$PROJECT-attacker" `
  --template-file cloudformation/02-attacker.yaml --parameter-overrides ProjectName=$PROJECT

aws cloudformation deploy --region $REGION --stack-name "$PROJECT-target" `
  --template-file cloudformation/03-target.yaml --parameter-overrides ProjectName=$PROJECT

aws cloudformation deploy --region $REGION --stack-name "$PROJECT-analyzer" `
  --template-file cloudformation/04-analyzer.yaml --parameter-overrides ProjectName=$PROJECT
```

## 2. Ambil IP privat dan ID instance

```powershell
function Get-Output($stack, $key) {
  aws cloudformation describe-stacks --region $REGION --stack-name $stack `
    --query "Stacks[0].Outputs[?OutputKey=='$key'].OutputValue" --output text
}
$TARGET_IP   = Get-Output "$PROJECT-target"   "TargetPrivateIp"
$ATTACKER_ID = Get-Output "$PROJECT-attacker" "AttackerInstanceId"
$TARGET_ID   = Get-Output "$PROJECT-target"   "TargetInstanceId"
$ANALYZER_ID = Get-Output "$PROJECT-analyzer" "AnalyzerInstanceId"
"target=$TARGET_IP attacker=$ATTACKER_ID target_id=$TARGET_ID analyzer=$ANALYZER_ID"
```

## 3. Tunggu bootstrap selesai

```powershell
$cmd = aws ssm send-command --region $REGION --instance-ids $ATTACKER_ID `
  --document-name AWS-RunShellScript `
  --parameters 'commands=["cat /opt/attack/setup_done 2>/dev/null || echo BELUM"]' `
  --query "Command.CommandId" --output text
Start-Sleep 5
aws ssm get-command-invocation --region $REGION --command-id $cmd --instance-id $ATTACKER_ID `
  --query "StandardOutputContent" --output text
```

Ulangi untuk target (`$TARGET_ID`, `/opt/setup_done`) dan analyzer (`$ANALYZER_ID`,
`/opt/analyzer/setup_done`). Jika alat attacker belum lengkap, jalankan langkah instalasi
ulang (Bagian 4).

## 4. (Opsional) Pasang ulang alat bila bootstrap gagal

```powershell
$body = (Get-Content ssm/install_tools.json -Raw | ConvertFrom-Json).commands
$params = @{ commands = $body } | ConvertTo-Json -Compress
$cmd = aws ssm send-command --region $REGION --instance-ids $ATTACKER_ID `
  --document-name AWS-RunShellScript --parameters $params `
  --query "Command.CommandId" --output text
Start-Sleep 20
aws ssm get-command-invocation --region $REGION --command-id $cmd --instance-id $ATTACKER_ID `
  --query "StandardOutputContent" --output text
```

## 5. Helper: kirim SSM document + variabel, lalu baca output

```powershell
function Invoke-Session($InstanceId, $JsonFile, $Vars) {
  # $Vars contoh: @{ TARGET_IP = $TARGET_IP; DURATION = "300" }
  $cmds = (Get-Content $JsonFile -Raw | ConvertFrom-Json).commands
  # Sisipkan nilai variabel di depan daftar perintah.
  $prefix = $Vars.GetEnumerator() | ForEach-Object { "$($_.Key)=$($_.Value)" }
  $all = @($prefix) + $cmds
  $params = @{ commands = $all } | ConvertTo-Json -Compress
  $id = aws ssm send-command --region $REGION --instance-ids $InstanceId `
    --document-name AWS-RunShellScript --parameters $params `
    --query "Command.CommandId" --output text
  return $id
}

function Get-Result($CommandId, $InstanceId) {
  aws ssm get-command-invocation --region $REGION --command-id $CommandId `
    --instance-id $InstanceId --query "StandardOutputContent" --output text
}
```

## 6. Jalankan satu sesi (contoh S1 normal)

Mulai capture di target, lalu trafik di attacker. Capture harus lebih lama dari trafik.

```powershell
$cap = Invoke-Session $TARGET_ID   "ssm/capture_target.json" @{ SESSION="S1_normal"; SECONDS_CAP="320" }
$run = Invoke-Session $ATTACKER_ID "ssm/session_normal.json" @{ TARGET_IP=$TARGET_IP; DURATION="300" }
Start-Sleep 330
Get-Result $run $ATTACKER_ID
Get-Result $cap $TARGET_ID
```

Sesi lain tinggal mengganti file JSON: `session_scan.json`, `session_bruteforce.json`,
`session_flood.json`. Tiap sesi menghasilkan satu pcap di target (`/opt/capture/<sesi>.pcap`).

## 7. Ekstraksi aliran dan unggah ke S3

Pindahkan pcap dari target ke analyzer lewat S3, lalu ekstrak di analyzer:

```powershell
# target unggah pcap ke S3
Invoke-Session $TARGET_ID "ssm/.." @{}   # atau pakai send-command langsung:
$p = aws ssm send-command --region $REGION --instance-ids $TARGET_ID `
  --document-name AWS-RunShellScript `
  --parameters "commands=[\"aws s3 cp /opt/capture/ s3://$BUCKET/paper4/aws/pcap/ --recursive --region $REGION\"]" `
  --query "Command.CommandId" --output text

# analyzer tarik pcap, ekstrak, unggah CSV (script extract_flows.py sudah diunggah ke /opt/scripts)
```

Unggah skrip ekstraksi ke mesin sekali di awal:

```powershell
aws s3 cp scripts/ "s3://$BUCKET/paper4/aws/scripts/" --recursive --region $REGION
# di analyzer (via SSM): aws s3 cp s3://.../scripts/ /opt/scripts/ --recursive
```

## 8. Lanjut ke SageMaker

CSV sesi ada di `s3://$BUCKET/paper4/aws/`. Notebook SageMaker berikutnya membaca CSV,
menghitung 9 fitur dengan logika `p01_data.py`, menjalankan P1/P2/P3, dan mengisi
Tabel 9-11 di Lampiran A `paper4.md`.

## 9. Hentikan dan hapus (biaya nol)

```powershell
# WAJIB pakai destroy.ps1. Jangan hapus manual dengan loop delete+wait biasa:
# network (VPC/NAT) tidak boleh dihapus selama masih ada EC2 hidup. destroy.ps1
# menghapus 3 EC2 dulu, memverifikasi semuanya DELETE_COMPLETE dan tidak ada EC2
# tersisa, baru menghapus network, lalu memeriksa sisa EIP/NAT.
.\destroy.ps1
```

**Kenapa tidak loop delete+wait biasa?** Pada percobaan pertama, loop seperti itu
sempat terputus sehingga satu EC2 belum tuntas terhapus ketika perintah hapus network
sudah dikirim. Akibatnya NAT dan Elastic IP tertahan dan harus dihapus manual lewat
konsol. `destroy.ps1` mencegah ini dengan memverifikasi setiap tahap dan berhenti bila
masih ada EC2 yang hidup.

## 10. Kontrol biaya dan kepatuhan

Sama seperti [`runbook.md`](runbook.md) Bagian 10: pasang AWS Budgets alert, hapus stack
di akhir, seluruh trafik di VPC privat ke mesin sendiri, flooding dibatasi laju, brute
force tanpa password benar.
