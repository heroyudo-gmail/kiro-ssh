# collect_results.ps1 - Selamatkan data MENTAH sesi ke S3 (Pilihan A: proses di SageMaker).
#
# Pelajaran uji pertama: ekstraksi di EC2 analyzer GAGAL karena pip nfstream merusak
# AWS CLI, dan data hilang karena tak sempat persisten sebelum destroy. Pilihan A:
#   - EC2 TIDAK mengekstrak. Target hanya mengunggah pcap + application log ke S3.
#   - Ekstraksi 9 fitur + korelasi ground truth + model P1/P2/P3 dilakukan di SageMaker
#     (notebook 11), sesuai aturan repo (komputasi berat di SageMaker).
#   - Verifikasi objek S3 ada dan ukuran > 0 SEBELUM destroy, agar data tidak hilang lagi.
#
# Muat run_session.ps1 dulu (butuh Send-SSM, Wait-SSM, Set-Testbed, dan variabel instance).
# Pemakaian:
#   . .\run_session.ps1 ; Set-Testbed
#   . .\collect_results.ps1
#   Save-Session -Name S1_normal            # unggah pcap sesi + applog, lalu verifikasi
#   Save-Session -Name S4_flood
#   Save-Logs                               # unggah manifest attacker + resource monitor
#   Assert-Saved -Names @('S1_normal','S4_flood')   # pastikan semua ada di S3 sebelum destroy

$script:BUCKET = "ssh-detection-features-232032302717"
$script:PREFIX = "paper4/aws"

function Test-S3Object {
    # True bila objek ada dan ukuran > 0.
    param([string]$Key)
    $sz = aws s3api head-object --bucket $script:BUCKET --key $Key --region $script:REGION `
          --query "ContentLength" --output text 2>$null
    return ($LASTEXITCODE -eq 0 -and [int64]($sz 2>$null) -gt 0)
}

function Save-Session {
    # Target unggah pcap sesi + application log ke S3, lalu verifikasi objeknya.
    param([Parameter(Mandatory)][string]$Name)

    $cmds = @(
        "aws s3 cp /opt/capture/$Name.pcap s3://$($script:BUCKET)/$($script:PREFIX)/pcap/$Name.pcap --region $($script:REGION) && echo pcap_ok || echo pcap_GAGAL",
        "aws s3 cp /opt/app/logs/application.jsonl s3://$($script:BUCKET)/$($script:PREFIX)/logs/application.jsonl --region $($script:REGION) && echo applog_ok || echo applog_GAGAL"
    )
    $id = Send-SSM -InstanceId $script:TARGET_ID -Commands $cmds
    $out = (Wait-SSM -CommandId $id -InstanceId $script:TARGET_ID -TimeoutSec 240).Out
    Write-Host "[$Name] unggah target: $($out.Trim())"

    $pcapOk = Test-S3Object "$($script:PREFIX)/pcap/$Name.pcap"
    $logOk  = Test-S3Object "$($script:PREFIX)/logs/application.jsonl"
    Write-Host "[$Name] verifikasi S3: pcap=$pcapOk applog=$logOk"
    if (-not $pcapOk) { Write-Host "[$Name] PERINGATAN: pcap belum ada di S3. JANGAN destroy." }
    return ($pcapOk -and $logOk)
}

function Save-Logs {
    # Manifest attacker + berkas resource monitor dari kedua mesin ke S3.
    $a = Send-SSM -InstanceId $script:ATTACKER_ID -Commands @(
        "aws s3 cp /opt/attack/logs/manifest.jsonl s3://$($script:BUCKET)/$($script:PREFIX)/logs/manifest.jsonl --region $($script:REGION) && echo manifest_ok",
        "aws s3 cp /opt/attack/logs/ s3://$($script:BUCKET)/$($script:PREFIX)/logs/attacker/ --recursive --exclude '*' --include 'resource_*.csv' --region $($script:REGION)"
    )
    (Wait-SSM -CommandId $a -InstanceId $script:ATTACKER_ID -TimeoutSec 120).Out | Write-Host
    $t = Send-SSM -InstanceId $script:TARGET_ID -Commands @(
        "aws s3 cp /opt/app/logs/ s3://$($script:BUCKET)/$($script:PREFIX)/logs/target/ --recursive --exclude '*' --include 'resource_*.csv' --region $($script:REGION); echo resource_target_ok"
    )
    (Wait-SSM -CommandId $t -InstanceId $script:TARGET_ID -TimeoutSec 120).Out | Write-Host
}

function Assert-Saved {
    # Pemeriksaan akhir sebelum destroy: semua pcap sesi + applog ada di S3.
    param([string[]]$Names)
    $ok = $true
    foreach ($n in $Names) {
        $e = Test-S3Object "$($script:PREFIX)/pcap/$n.pcap"
        Write-Host "  pcap $n : $e"
        if (-not $e) { $ok = $false }
    }
    $log = Test-S3Object "$($script:PREFIX)/logs/application.jsonl"
    Write-Host "  application.jsonl : $log"
    if (-not $log) { $ok = $false }
    if ($ok) { Write-Host "SEMUA DATA SELAMAT DI S3. Aman untuk destroy." }
    else     { Write-Host "BELUM LENGKAP. Jangan destroy; ulangi Save-Session yang gagal." }
    return $ok
}
