# deploy.ps1 - Bangun testbed Paper 4 dengan urutan benar: network dulu, lalu 3 EC2.
# Network meng-Export nilai yang di-Import EC2, jadi network HARUS ada lebih dulu.
#
# Pemakaian: cd unswnb-15/aws4 ; .\deploy.ps1

$ErrorActionPreference = "Stop"
$REGION = "ap-southeast-1"
$PROJECT = "paper4-aws"

Write-Host "== 1/4 network (VPC/NAT/IAM) =="
aws cloudformation deploy --region $REGION --stack-name "$PROJECT-network" `
    --template-file cloudformation/01-network.yaml --capabilities CAPABILITY_IAM `
    --parameter-overrides ProjectName=$PROJECT

Write-Host "== 2/4 attacker =="
aws cloudformation deploy --region $REGION --stack-name "$PROJECT-attacker" `
    --template-file cloudformation/02-attacker.yaml --parameter-overrides ProjectName=$PROJECT

Write-Host "== 3/4 target =="
aws cloudformation deploy --region $REGION --stack-name "$PROJECT-target" `
    --template-file cloudformation/03-target.yaml --parameter-overrides ProjectName=$PROJECT

Write-Host "== 4/4 analyzer =="
aws cloudformation deploy --region $REGION --stack-name "$PROJECT-analyzer" `
    --template-file cloudformation/04-analyzer.yaml --parameter-overrides ProjectName=$PROJECT

Write-Host "SELESAI deploy. Lanjut: . .\run_session.ps1 ; Set-Testbed ; Install-SshProbe"
Write-Host "Untuk menghapus nanti, WAJIB pakai: .\destroy.ps1 (urutan aman EC2 dulu, baru network)."
