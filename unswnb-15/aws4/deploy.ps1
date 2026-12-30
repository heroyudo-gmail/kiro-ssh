# deploy.ps1 - Bangun testbed Paper 4 dengan urutan benar: network dulu, lalu 3 EC2.
# Network meng-Export nilai yang di-Import EC2, jadi network HARUS ada lebih dulu.
#
# Pemakaian: cd unswnb-15/aws4 ; .\deploy.ps1

$ErrorActionPreference = "Stop"
$REGION = "ap-southeast-1"
$PROJECT = "paper4-aws"

$BUCKET = "ssh-detection-features-232032302717"
$APP_PREFIX = "paper4/aws/app"

Write-Host "== 0/4 unggah kode aplikasi dan skrip ke S3 =="
aws s3 cp "$PSScriptRoot\app\server.py" "s3://$BUCKET/$APP_PREFIX/server.py" --region $REGION | Out-Null
aws s3 cp "$PSScriptRoot\app\monitor_resource.sh" "s3://$BUCKET/$APP_PREFIX/monitor_resource.sh" --region $REGION | Out-Null
aws s3 cp "$PSScriptRoot\app\build_ground_truth.py" "s3://$BUCKET/$APP_PREFIX/build_ground_truth.py" --region $REGION | Out-Null
aws s3 cp "$PSScriptRoot\scripts" "s3://$BUCKET/paper4/aws/scripts" --recursive --exclude "*" --include "*.sh" --include "*.py" --region $REGION | Out-Null
aws s3 cp "$PSScriptRoot\attacker" "s3://$BUCKET/paper4/aws/attacker" --recursive --exclude "*" --include "*.sh" --region $REGION | Out-Null
Write-Host "  app/, scripts/, attacker/ terunggah ke s3://$BUCKET/paper4/aws/"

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
