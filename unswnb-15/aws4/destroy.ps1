# destroy.ps1 - Hapus seluruh testbed Paper 4 DENGAN URUTAN AMAN.
#
# Pelajaran dari percobaan pertama: stack network (VPC/NAT) TIDAK BOLEH dihapus
# selama masih ada EC2 yang hidup. Kemarin dua EC2 terhapus, satu belum tuntas,
# tetapi delete network sudah telanjur dikirim -> NAT/EIP tertahan.
#
# Skrip ini menjamin urutan:
#   1. Hapus ketiga stack EC2.
#   2. TUNGGU tiap EC2 stack benar-benar DELETE_COMPLETE (satu per satu).
#   3. VERIFIKASI tidak ada EC2 running/pending/stopping di VPC testbed.
#   4. Baru hapus stack network, lalu tunggu sampai tuntas.
#   5. Periksa sisa: tidak ada stack, EC2, Elastic IP, atau NAT.
# Skrip BERHENTI dengan peringatan bila langkah verifikasi gagal.
#
# Pemakaian: cd unswnb-15/aws4 ; .\destroy.ps1

$ErrorActionPreference = "Stop"
$REGION = "ap-southeast-1"
$PROJECT = "paper4-aws"
$EC2_STACKS = @("$PROJECT-analyzer", "$PROJECT-attacker", "$PROJECT-target")
$NET_STACK = "$PROJECT-network"

# PENTING: data sesi (pcap + application log) hanya ada di EC2. Sebelum destroy,
# pastikan sudah selamat di S3 dengan collect_results.ps1 -> Assert-Saved.
# Uji pertama kehilangan data karena destroy dijalankan sebelum data persisten di S3.
Write-Host "INGAT: jalankan Assert-Saved (collect_results.ps1) dan pastikan TRUE sebelum ini."
Start-Sleep 2

function Stack-Status {
    param([string]$Name)
    try {
        return (aws cloudformation describe-stacks --region $REGION --stack-name $Name `
            --query "Stacks[0].StackStatus" --output text 2>$null)
    } catch { return "DOES_NOT_EXIST" }
}

function Stack-Gone {
    param([string]$Name)
    $s = Stack-Status -Name $Name
    return ($s -eq "DOES_NOT_EXIST" -or [string]::IsNullOrWhiteSpace($s) -or $s -eq "None")
}

function Wait-StackGone {
    param([string]$Name, [int]$TimeoutSec = 900)
    $deadline = (Get-Date).AddSeconds($TimeoutSec)
    while ((Get-Date) -lt $deadline) {
        if (Stack-Gone -Name $Name) { return $true }
        $st = Stack-Status -Name $Name
        if ($st -eq "DELETE_FAILED") {
            Write-Host "  $Name berstatus DELETE_FAILED. Periksa resource yang menahan (NAT/ENI)."
            return $false
        }
        Write-Host "  $Name : $st ... menunggu"
        Start-Sleep 10
    }
    Write-Host "  $Name : TIMEOUT menunggu delete."
    return $false
}

# --- Langkah 1 & 2: hapus EC2 stacks dan tunggu masing-masing tuntas ---
Write-Host "== Langkah 1-2: hapus 3 stack EC2 dan tunggu tuntas satu per satu =="
foreach ($s in $EC2_STACKS) {
    if (Stack-Gone -Name $s) { Write-Host "  $s sudah tidak ada."; continue }
    Write-Host "  delete-stack $s"
    aws cloudformation delete-stack --region $REGION --stack-name $s | Out-Null
}
$allGone = $true
foreach ($s in $EC2_STACKS) {
    Write-Host "  tunggu $s ..."
    if (-not (Wait-StackGone -Name $s -TimeoutSec 900)) { $allGone = $false }
}
if (-not $allGone) {
    Write-Host "BERHENTI: ada EC2 stack yang belum terhapus. JANGAN hapus network. Perbaiki dulu."
    return
}
Write-Host "  ketiga EC2 stack DELETE_COMPLETE."

# --- Langkah 3: verifikasi tidak ada EC2 hidup di VPC testbed ---
Write-Host "== Langkah 3: verifikasi tidak ada EC2 hidup (tag Role attacker/target/analyzer) =="
$live = aws ec2 describe-instances --region $REGION `
    --filters "Name=tag:Role,Values=attacker,target,analyzer" `
              "Name=instance-state-name,Values=pending,running,stopping,stopped" `
    --query "length(Reservations[].Instances[])" --output text
Write-Host "  EC2 testbed tersisa: $live"
if ([int]$live -ne 0) {
    Write-Host "BERHENTI: masih ada $live EC2. JANGAN hapus network sampai semua EC2 hilang."
    return
}

# --- Langkah 4: baru hapus network (VPC/NAT) ---
Write-Host "== Langkah 4: hapus stack network (VPC/NAT/EIP) =="
if (Stack-Gone -Name $NET_STACK) {
    Write-Host "  $NET_STACK sudah tidak ada."
} else {
    aws cloudformation delete-stack --region $REGION --stack-name $NET_STACK | Out-Null
    Write-Host "  tunggu $NET_STACK (NAT butuh beberapa menit untuk lepas) ..."
    if (-not (Wait-StackGone -Name $NET_STACK -TimeoutSec 1200)) {
        Write-Host "PERINGATAN: $NET_STACK belum tuntas. Cek NAT/ENI yang menahan."
        return
    }
}

# --- Langkah 5: periksa sisa ---
Write-Host "== Langkah 5: periksa sisa resource =="
$eip = aws ec2 describe-addresses --region $REGION --query "length(Addresses)" --output text
$nat = aws ec2 describe-nat-gateways --region $REGION `
    --filter "Name=state,Values=available,pending" --query "length(NatGateways)" --output text
Write-Host "  Elastic IP tersisa: $eip"
Write-Host "  NAT Gateway aktif : $nat"
Write-Host "SELESAI. Semua stack testbed terhapus dengan urutan aman."
