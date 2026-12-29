# collect_results.ps1 - Kumpulkan pcap sesi, ekstrak jadi CSV 9 fitur, unggah ke S3.
# Dijalankan dari localhost setelah semua sesi selesai. Muat run_session.ps1 dulu
# (butuh Send-SSM, Wait-SSM, dan variabel instance).
#
# Pemakaian:
#   . .\run_session.ps1 ; Set-Testbed
#   . .\collect_results.ps1
#   Publish-Scripts                         # unggah extract_flows.py ke mesin (sekali)
#   Collect-Session -Name S1_normal -Label 0
#   Collect-Session -Name S4_flood  -Label 1
#   Upload-Csv                              # unggah semua CSV ke S3

$script:BUCKET = "ssh-detection-features-232032302717"
$script:PREFIX = "paper4/aws"

function Publish-Scripts {
    # Unggah extract_flows.py dari S3 ke analyzer. Asumsikan file sudah di S3 scripts/.
    aws s3 cp "$PSScriptRoot\scripts\extract_flows.py" "s3://$($script:BUCKET)/$($script:PREFIX)/scripts/extract_flows.py" --region $script:REGION | Out-Null
    $cmds = @(
        "mkdir -p /opt/scripts /opt/analyzer/pcap /opt/analyzer/csv",
        "aws s3 cp s3://$($script:BUCKET)/$($script:PREFIX)/scripts/extract_flows.py /opt/scripts/extract_flows.py --region $($script:REGION)",
        "python3 -c 'import nfstream' 2>/dev/null && echo NFSTREAM_OK || pip3 install --quiet nfstream pandas 2>&1 | tail -2",
        "echo scripts_siap"
    )
    $id = Send-SSM -InstanceId $script:ANALYZER_ID -Commands $cmds
    (Wait-SSM -CommandId $id -InstanceId $script:ANALYZER_ID -TimeoutSec 300).Out
}

function Collect-Session {
    # Pindah pcap dari target ke S3, tarik di analyzer, ekstrak jadi CSV.
    param([Parameter(Mandatory)][string]$Name, [int]$Label = 0)

    # 1) target unggah pcap ke S3
    $up = @("aws s3 cp /opt/capture/$Name.pcap s3://$($script:BUCKET)/$($script:PREFIX)/pcap/$Name.pcap --region $($script:REGION) && echo pcap_terunggah")
    $id = Send-SSM -InstanceId $script:TARGET_ID -Commands $up
    (Wait-SSM -CommandId $id -InstanceId $script:TARGET_ID -TimeoutSec 180).Out | Write-Host

    # 2) analyzer tarik pcap lalu ekstrak
    $ex = @(
        "aws s3 cp s3://$($script:BUCKET)/$($script:PREFIX)/pcap/$Name.pcap /opt/analyzer/pcap/$Name.pcap --region $($script:REGION)",
        "python3 /opt/scripts/extract_flows.py /opt/analyzer/pcap/$Name.pcap $Name $Label /opt/analyzer/csv/$Name.csv"
    )
    $id2 = Send-SSM -InstanceId $script:ANALYZER_ID -Commands $ex
    (Wait-SSM -CommandId $id2 -InstanceId $script:ANALYZER_ID -TimeoutSec 300).Out | Write-Host
}

function Upload-Csv {
    # Unggah semua CSV sesi ke S3 untuk diproses di SageMaker.
    $cmds = @(
        "aws s3 cp /opt/analyzer/csv/ s3://$($script:BUCKET)/$($script:PREFIX)/ --recursive --exclude '*' --include '*.csv' --region $($script:REGION)",
        "aws s3 ls s3://$($script:BUCKET)/$($script:PREFIX)/ --region $($script:REGION)"
    )
    $id = Send-SSM -InstanceId $script:ANALYZER_ID -Commands $cmds
    (Wait-SSM -CommandId $id -InstanceId $script:ANALYZER_ID -TimeoutSec 180).Out
}
