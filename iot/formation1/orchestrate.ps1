<#
.SYNOPSIS
  Orkestrator testbed AWS IoT (formation1 + sim) lewat SSM Run Command dari localhost.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\orchestrate.ps1 -Action deploy
  powershell -ExecutionPolicy Bypass -File .\orchestrate.ps1 -Action install
  powershell -ExecutionPolicy Bypass -File .\orchestrate.ps1 -Action disable-nat
  powershell -ExecutionPolicy Bypass -File .\orchestrate.ps1 -Action pilot
  powershell -ExecutionPolicy Bypass -File .\orchestrate.ps1 -Action collect
  powershell -ExecutionPolicy Bypass -File .\orchestrate.ps1 -Action teardown
#>
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('status', 'deploy', 'install', 'sync-sim', 'test-mqtt', 'disable-nat', 'pilot', 'collect', 'teardown')]
    [string]$Action,

    [string]$Region = 'ap-southeast-1',
    [string]$StackName = 'iot-testbed',
    [string]$Bucket = 'ssh-detection-features-232032302717',
    [string]$Prefix = 'iot/'
)

$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SimDir = Join-Path (Split-Path -Parent $ScriptDir) 'sim'
$TemplateFile = Join-Path $ScriptDir 'vpc.yaml'

function Assert-LastExit([string]$Step) {
    if ($LASTEXITCODE -ne 0) {
        throw "Perintah AWS gagal pada langkah: $Step (exit code $LASTEXITCODE)"
    }
}

function Get-StackOutput([string]$Key) {
    $val = aws cloudformation describe-stacks --stack-name $StackName --region $Region `
        --query "Stacks[0].Outputs[?OutputKey=='$Key'].OutputValue" --output text
    if ($LASTEXITCODE -ne 0 -or -not $val) {
        throw "Gagal membaca output stack '$Key' dari '$StackName'."
    }
    return $val.Trim()
}

function Wait-SsmOnline([string[]]$InstanceIds, [int]$MaxWaitSec = 300) {
    $deadline = (Get-Date).AddSeconds($MaxWaitSec)
    while ((Get-Date) -lt $deadline) {
        $online = aws ssm describe-instance-information --region $Region `
            --filters "Key=PingStatus,Values=Online" `
            --query "InstanceInformationList[].InstanceId" --output text
        $missing = $InstanceIds | Where-Object { $online -notmatch $_ }
        if (-not $missing) {
            Write-Host "[SSM] Semua instance online: $($InstanceIds -join ', ')"
            return
        }
        Write-Host "[SSM] Menunggu agen SSM online: $($missing -join ', ')..."
        Start-Sleep 10
    }
    throw "Timeout menunggu instance SSM online: $($InstanceIds -join ', ')"
}

function Invoke-Ssm([string]$InstanceId, [string]$Cmd, [int]$TimeoutSec = 3600) {
    $tmpFile = Join-Path $env:TEMP "ssm_cmd_$([guid]::NewGuid().ToString('N')).json"
    try {
        @{ commands = @($Cmd); executionTimeout = @("$TimeoutSec") } |
            ConvertTo-Json -Compress |
            Set-Content -Encoding ascii $tmpFile
        $cid = aws ssm send-command --instance-ids $InstanceId --document-name AWS-RunShellScript `
            --parameters "file://$tmpFile" --region $Region --query Command.CommandId --output text
        if ($LASTEXITCODE -ne 0) { throw "Gagal send-command ke $InstanceId" }
        Start-Sleep 3
        do {
            Start-Sleep 5
            $st = aws ssm get-command-invocation --command-id $cid --instance-id $InstanceId --region $Region `
                --query Status --output text 2>$null
        } while (-not $st -or $st -in 'Pending', 'InProgress', 'Delayed')

        $stdout = aws ssm get-command-invocation --command-id $cid --instance-id $InstanceId --region $Region `
            --query StandardOutputContent --output text
        $stderr = aws ssm get-command-invocation --command-id $cid --instance-id $InstanceId --region $Region `
            --query StandardErrorContent --output text
        if ($st -ne 'Success') {
            throw "SSM $InstanceId gagal (Status=$st).`nSTDOUT:`n$stdout`nSTDERR:`n$stderr"
        }
        return $stdout
    }
    finally {
        Remove-Item -Force -ErrorAction SilentlyContinue $tmpFile
    }
}

function Start-SsmAsync([string]$InstanceId, [string]$Cmd, [int]$TimeoutSec = 3600) {
    $tmpFile = Join-Path $env:TEMP "ssm_async_$([guid]::NewGuid().ToString('N')).json"
    try {
        @{ commands = @($Cmd); executionTimeout = @("$TimeoutSec") } |
            ConvertTo-Json -Compress |
            Set-Content -Encoding ascii $tmpFile
        $cid = aws ssm send-command --instance-ids $InstanceId --document-name AWS-RunShellScript `
            --parameters "file://$tmpFile" --region $Region --query Command.CommandId --output text
        if ($LASTEXITCODE -ne 0) { throw "Gagal async send-command ke $InstanceId" }
        return $cid.Trim()
    }
    finally {
        Remove-Item -Force -ErrorAction SilentlyContinue $tmpFile
    }
}

function Wait-SsmCommand([string]$InstanceId, [string]$CommandId) {
    do {
        Start-Sleep 5
        $st = aws ssm get-command-invocation --command-id $CommandId --instance-id $InstanceId --region $Region `
            --query Status --output text 2>$null
    } while (-not $st -or $st -in 'Pending', 'InProgress', 'Delayed')
    if ($st -ne 'Success') {
        $out = aws ssm get-command-invocation --command-id $CommandId --instance-id $InstanceId --region $Region `
            --query "[StandardOutputContent,StandardErrorContent]" --output text
        throw "Async SSM $InstanceId gagal ($st):`n$out"
    }
}

function Get-Ids() {
    return @{
        Id1 = Get-StackOutput 'Ec2IotInstanceId'
        Id2 = Get-StackOutput 'Ec2GatewayInstanceId'
        Id3 = Get-StackOutput 'Ec2AttackerInstanceId'
        Ip1 = Get-StackOutput 'Ec2IotPrivateIp'
        Ip2 = Get-StackOutput 'Ec2GatewayPrivateIp'
        Ip3 = Get-StackOutput 'Ec2AttackerPrivateIp'
    }
}

function Sync-ScriptsToS3() {
    foreach ($f in 'install_ec2-1.sh', 'install_ec2-2.sh', 'install_ec2-3.sh', 'test_mqtt.sh') {
        aws s3 cp (Join-Path $ScriptDir $f) "s3://${Bucket}/${Prefix}setup/${f}" --region $Region
        Assert-LastExit "upload setup/$f"
    }
    foreach ($f in 'common.py', 'sensors.py', 'attacks.py', 'upload_sessions.sh', 'capture_ec2-2.sh') {
        aws s3 cp (Join-Path $SimDir $f) "s3://${Bucket}/${Prefix}sim/${f}" --region $Region
        Assert-LastExit "upload sim/$f"
    }
}

function Sync-SimToInstances($ids) {
    $simUrl = "s3://${Bucket}/${Prefix}sim/"
    Write-Host "[Sync] Mengunduh skrip sim/ ke EC2-1, EC2-2, EC2-3..."
    Invoke-Ssm $ids.Id1 "mkdir -p /home/ec2-user/sim && aws s3 cp $simUrl /home/ec2-user/sim/ --recursive --region $Region && chown -R ec2-user:ec2-user /home/ec2-user/sim && chmod +x /home/ec2-user/sim/*.sh" | Out-Null
    Invoke-Ssm $ids.Id2 "mkdir -p /home/ec2-user/sim && aws s3 cp $simUrl /home/ec2-user/sim/ --recursive --region $Region && chown -R ec2-user:ec2-user /home/ec2-user/sim && chmod +x /home/ec2-user/sim/*.sh" | Out-Null
    Invoke-Ssm $ids.Id3 "mkdir -p /home/ec2-user/sim && aws s3 cp $simUrl /home/ec2-user/sim/ --recursive --region $Region && chown -R ec2-user:ec2-user /home/ec2-user/sim && chmod +x /home/ec2-user/sim/*.sh" | Out-Null
}

function Run-SessionBatch($ids, [string]$Tag, [object[]]$NormalRuns, [object[]]$AttackRuns) {
    $py = '/home/ec2-user/iot-venv/bin/python'
    Write-Host "=== Memulai capture tcpdump di EC2-2 (tag=$Tag) ==="
    Write-Host (Invoke-Ssm $ids.Id2 "sudo -E -u ec2-user -H bash /home/ec2-user/sim/capture_ec2-2.sh start $Tag")

    try {
        $i = 0
        foreach ($n in $NormalRuns) {
            $i++
            Write-Host "[Normal $i/$($NormalRuns.Count)] duration=$($n.dur)s devices=$($n.dev) jitter=$($n.jit) qos=$($n.qos)"
            $cmd = "cd /home/ec2-user/sim && MQTT_BROKER=$($ids.Ip2) sudo -E -u ec2-user -H $py sensors.py --duration $($n.dur) --devices $($n.dev) --jitter $($n.jit) --qos $($n.qos)"
            Write-Host (Invoke-Ssm $ids.Id1 $cmd)
            Start-Sleep 3
        }

        $j = 0
        foreach ($a in $AttackRuns) {
            $j++
            Write-Host "[Attack $j/$($AttackRuns.Count)] $($a.name) duration=$($a.dur)s $($a.extra)"
            $bgCmdId = $null
            if ($a.bg) {
                $bgDur = [int]$a.dur + 8
                $bgCmd = "cd /home/ec2-user/sim && MQTT_BROKER=$($ids.Ip2) sudo -E -u ec2-user -H $py sensors.py --duration $bgDur --devices 3 --jitter 0.2 --qos 0 --background"
                $bgCmdId = Start-SsmAsync $ids.Id1 $bgCmd
                Start-Sleep 3
            }
            $atkCmd = "cd /home/ec2-user/sim && MQTT_BROKER=$($ids.Ip2) sudo -E -u ec2-user -H $py attacks.py $($a.name) --duration $($a.dur) $($a.extra)"
            Write-Host (Invoke-Ssm $ids.Id3 $atkCmd)
            if ($bgCmdId) {
                Wait-SsmCommand $ids.Id1 $bgCmdId
            }
            Start-Sleep 3
        }
    }
    finally {
        Write-Host "=== Menghentikan tcpdump & mengunggah data ke S3 ==="
        Write-Host (Invoke-Ssm $ids.Id2 "sudo -E -u ec2-user -H bash /home/ec2-user/sim/capture_ec2-2.sh stop")
        Write-Host (Invoke-Ssm $ids.Id2 "sudo -E -u ec2-user -H bash /home/ec2-user/sim/capture_ec2-2.sh upload")
        Write-Host (Invoke-Ssm $ids.Id1 "sudo -E -u ec2-user -H bash /home/ec2-user/sim/upload_sessions.sh")
        Write-Host (Invoke-Ssm $ids.Id3 "sudo -E -u ec2-user -H bash /home/ec2-user/sim/upload_sessions.sh")
    }
}

switch ($Action) {
    'status' {
        aws cloudformation describe-stacks --stack-name $StackName --region $Region --query "Stacks[0].{Status:StackStatus,Outputs:Outputs}"
    }

    'deploy' {
        Write-Host "[1/3] Membuat parameter /iot/mqtt_pass di SSM jika belum ada..."
        $existing = aws ssm describe-parameters --parameter-filters "Key=Name,Values=/iot/mqtt_pass" --region $Region --query "Parameters[0].Name" --output text
        Assert-LastExit 'ssm describe-parameters'
        if ($existing -ne '/iot/mqtt_pass') {
            $pw = -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 24 | ForEach-Object { [char]$_ })
            aws ssm put-parameter --name /iot/mqtt_pass --type SecureString --value $pw --region $Region | Out-Null
            Assert-LastExit 'ssm put-parameter'
            Remove-Variable pw
        }
        Write-Host "[2/3] Deploy CloudFormation $StackName (EnableNat=true)..."
        aws cloudformation deploy --template-file $TemplateFile --stack-name $StackName --capabilities CAPABILITY_IAM --region $Region
        Assert-LastExit 'cloudformation deploy'
        Write-Host "[3/3] Unggah skrip setup dan sim ke S3..."
        Sync-ScriptsToS3
        $ids = Get-Ids
        Wait-SsmOnline @($ids.Id1, $ids.Id2, $ids.Id3)
        Write-Host "Stack siap: EC2-1=$($ids.Id1) ($($ids.Ip1)) | EC2-2=$($ids.Id2) ($($ids.Ip2)) | EC2-3=$($ids.Id3) ($($ids.Ip3))"
    }

    'install' {
        Sync-ScriptsToS3
        $ids = Get-Ids
        Wait-SsmOnline @($ids.Id1, $ids.Id2, $ids.Id3)
        $setupUrl = "s3://${Bucket}/${Prefix}setup"
        Write-Host "[1/3] Install EC2-2 (Gateway + Mosquitto + tcpdump + Python)..."
        Write-Host (Invoke-Ssm $ids.Id2 "aws s3 cp $setupUrl/install_ec2-2.sh /tmp/ --region $Region && sudo -u ec2-user -H bash /tmp/install_ec2-2.sh")
        Write-Host "[2/3] Install EC2-1 (Sensors Python)..."
        Write-Host (Invoke-Ssm $ids.Id1 "aws s3 cp $setupUrl/install_ec2-1.sh /tmp/ --region $Region && sudo -u ec2-user -H bash /tmp/install_ec2-1.sh")
        Write-Host "[3/3] Install EC2-3 (Attacker Python)..."
        Write-Host (Invoke-Ssm $ids.Id3 "aws s3 cp $setupUrl/install_ec2-3.sh /tmp/ --region $Region && sudo -u ec2-user -H bash /tmp/install_ec2-3.sh")
        Sync-SimToInstances $ids
    }

    'sync-sim' {
        Sync-ScriptsToS3
        $ids = Get-Ids
        Sync-SimToInstances $ids
    }

    'test-mqtt' {
        $ids = Get-Ids
        $setupUrl = "s3://${Bucket}/${Prefix}setup"
        Write-Host "[EC2-1 -> EC2-2]"
        Write-Host (Invoke-Ssm $ids.Id1 "aws s3 cp $setupUrl/test_mqtt.sh /tmp/ --region $Region && sudo -u ec2-user -H bash /tmp/test_mqtt.sh $($ids.Ip2)")
        Write-Host "[EC2-3 -> EC2-2]"
        Write-Host (Invoke-Ssm $ids.Id3 "aws s3 cp $setupUrl/test_mqtt.sh /tmp/ --region $Region && sudo -u ec2-user -H bash /tmp/test_mqtt.sh $($ids.Ip2)")
        Write-Host "[EC2-2 Mosquitto Status]"
        Write-Host (Invoke-Ssm $ids.Id2 "systemctl is-active mosquitto; df -h /; sudo tail -n 15 /var/log/mosquitto/mosquitto.log")
    }

    'disable-nat' {
        Write-Host "Menonaktifkan NAT Gateway (EnableNat=false) untuk isolasi VPC..."
        aws cloudformation deploy --template-file $TemplateFile --stack-name $StackName --capabilities CAPABILITY_IAM --parameter-overrides EnableNat=false --region $Region
        Assert-LastExit 'cloudformation disable-nat'
        $ids = Get-Ids
        Wait-SsmOnline @($ids.Id1, $ids.Id2, $ids.Id3)
    }

    'pilot' {
        # Pilot kecil: 3 sesi Normal + 1 sesi per 8 skenario serangan (~12-15 menit total)
        Sync-ScriptsToS3
        $ids = Get-Ids
        Sync-SimToInstances $ids

        $normal = @(
            @{ dur = 60; dev = 3; jit = 0.2; qos = 0 },
            @{ dur = 60; dev = 5; jit = 0.2; qos = 1 },
            @{ dur = 60; dev = 4; jit = 0.3; qos = 2 }
        )
        $attacks = @(
            @{ name = 'brute_force';      dur = 45; extra = '--rate 4';                    bg = $false },
            @{ name = 'dos_flood';        dur = 45; extra = '--rate 150';                  bg = $false },
            @{ name = 'dos_slow';         dur = 45; extra = '--connections 15';            bg = $false },
            @{ name = 'fdi';              dur = 45; extra = '--rate 2';                    bg = $false },
            @{ name = 'device_spoof';     dur = 45; extra = '--target-id sensor-temp-0';   bg = $true  },
            @{ name = 'data_exfil';       dur = 45; extra = '';                            bg = $true  },
            @{ name = 'replay';           dur = 45; extra = '--rate 2';                    bg = $true  },
            @{ name = 'unauthorized_cmd'; dur = 45; extra = '--rate 2';                    bg = $false }
        )
        Run-SessionBatch $ids 'pilot' $normal $attacks
    }

    'collect' {
        # Batch penuh sesuai rencana1.md bagian 4.2a (~80 Normal + ~80 Attack = ~160 sesi;
        # durasi per sesi disesuaikan 60-90s agar efisien biaya EC2 & tetap > 6 jendela/sesi).
        Sync-ScriptsToS3
        $ids = Get-Ids
        Sync-SimToInstances $ids

        $normal = @()
        $devs = @(3, 5, 8)
        $qoss = @(0, 1, 2)
        for ($k = 0; $k -lt 80; $k++) {
            $normal += @{
                dur = if ($k % 2 -eq 0) { 90 } else { 60 }
                dev = $devs[$k % $devs.Count]
                jit = if ($k % 2 -eq 0) { 0.15 } else { 0.30 }
                qos = $qoss[$k % $qoss.Count]
            }
        }

        $attacks = @()
        for ($k = 0; $k -lt 10; $k++) {
            $bfRate = @(2, 5, 10)[$k % 3]
            $flRate = @(100, 200, 300)[$k % 3]
            $slConn = @(15, 25, 35)[$k % 3]
            $fdiRate = @(1, 2, 4)[$k % 3]
            $spoofId = "sensor-temp-$($k % 3)"
            $repRate = @(1, 2, 4)[$k % 3]
            $ucRate = @(1, 2, 4)[$k % 3]

            $attacks += @{ name = 'brute_force';      dur = 60; extra = "--rate $bfRate";         bg = $false }
            $attacks += @{ name = 'dos_flood';        dur = 60; extra = "--rate $flRate";         bg = $false }
            $attacks += @{ name = 'dos_slow';         dur = 60; extra = "--connections $slConn";  bg = $false }
            $attacks += @{ name = 'fdi';              dur = 60; extra = "--rate $fdiRate";        bg = $false }
            $attacks += @{ name = 'device_spoof';     dur = 60; extra = "--target-id $spoofId";   bg = $true  }
            $attacks += @{ name = 'data_exfil';       dur = 60; extra = "";                       bg = $true  }
            $attacks += @{ name = 'replay';           dur = 60; extra = "--rate $repRate";        bg = $true  }
            $attacks += @{ name = 'unauthorized_cmd'; dur = 60; extra = "--rate $ucRate";         bg = $false }
        }
        Run-SessionBatch $ids 'full' $normal $attacks
    }

    'teardown' {
        Write-Host "Menghapus stack $StackName dan parameter /iot/mqtt_pass..."
        aws cloudformation delete-stack --stack-name $StackName --region $Region
        aws cloudformation wait stack-delete-complete --stack-name $StackName --region $Region
        aws ssm delete-parameter --name /iot/mqtt_pass --region $Region 2>$null
        Write-Host "Selesai menghapus testbed."
    }
}
