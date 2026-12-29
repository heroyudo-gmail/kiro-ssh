# run_session.ps1 - Orkestrator satu sesi testbed Paper 4, dijalankan dari localhost.
#
# Memakai HANYA pola yang sudah terbukti di percobaan pertama:
#   - tcpdump: filter tanpa escape, stdout ke file, proses lepas (background).
#   - urutan: start capture -> konfirmasi PID tcpdump -> baru kirim trafik.
#   - trafik selalu dari ATTACKER ke IP privat target (bukan loopback target).
#   - perintah SSM dikirim lewat --parameters file://, hasil dibaca --output json.
#
# Pemakaian:
#   . .\run_session.ps1                 # muat fungsi
#   Set-Testbed                         # isi ID & IP dari stack (sekali per deploy)
#   Invoke-Paper4Session -Name S1_normal -Kind normal -Seconds 150
#   Invoke-Paper4Session -Name S2_scan   -Kind scan   -Seconds 180
#   Invoke-Paper4Session -Name S3_brute  -Kind brute  -Seconds 180
#   Invoke-Paper4Session -Name S4_flood  -Kind flood  -Seconds 150
#
# Tiap sesi: mulai capture di target, kirim trafik dari attacker, verifikasi jumlah
# paket di pcap, lalu laporkan. Tidak lanjut bila pcap kosong.

$script:REGION = "ap-southeast-1"
$script:PROJECT = "paper4-aws"
$script:TARGET = "10.6.2.120"
$script:ATTACKER_ID = ""
$script:TARGET_ID = ""
$script:ANALYZER_ID = ""

function Set-Testbed {
    # Ambil ID instance dan IP privat target dari output stack. Panggil sekali setelah deploy.
    $script:TARGET_ID = aws cloudformation describe-stacks --region $script:REGION `
        --stack-name "$($script:PROJECT)-target" `
        --query "Stacks[0].Outputs[?OutputKey=='TargetInstanceId'].OutputValue" --output text
    $script:ATTACKER_ID = aws cloudformation describe-stacks --region $script:REGION `
        --stack-name "$($script:PROJECT)-attacker" `
        --query "Stacks[0].Outputs[?OutputKey=='AttackerInstanceId'].OutputValue" --output text
    $script:ANALYZER_ID = aws cloudformation describe-stacks --region $script:REGION `
        --stack-name "$($script:PROJECT)-analyzer" `
        --query "Stacks[0].Outputs[?OutputKey=='AnalyzerInstanceId'].OutputValue" --output text
    $script:TARGET = aws cloudformation describe-stacks --region $script:REGION `
        --stack-name "$($script:PROJECT)-target" `
        --query "Stacks[0].Outputs[?OutputKey=='TargetPrivateIp'].OutputValue" --output text
    "TARGET=$($script:TARGET) target_id=$($script:TARGET_ID) attacker=$($script:ATTACKER_ID) analyzer=$($script:ANALYZER_ID)"
}

function Send-SSM {
    # Kirim daftar perintah ke satu instance lewat file parameter. Kembalikan CommandId.
    param([string]$InstanceId, [string[]]$Commands)
    $tmp = Join-Path $env:TEMP ("ssm_" + [guid]::NewGuid().ToString("N").Substring(0,8) + ".json")
    (@{ commands = $Commands } | ConvertTo-Json -Compress) | Set-Content -Path $tmp -Encoding ascii
    $id = aws ssm send-command --region $script:REGION --instance-ids $InstanceId `
        --document-name AWS-RunShellScript --parameters "file://$tmp" `
        --query "Command.CommandId" --output text
    Remove-Item $tmp -ErrorAction SilentlyContinue
    return $id
}

function Wait-SSM {
    # Tunggu satu CommandId selesai, kembalikan objek {Status, Out, Err}.
    param([string]$CommandId, [string]$InstanceId, [int]$TimeoutSec = 300)
    $deadline = (Get-Date).AddSeconds($TimeoutSec)
    while ((Get-Date) -lt $deadline) {
        $r = aws ssm get-command-invocation --region $script:REGION `
            --command-id $CommandId --instance-id $InstanceId `
            --query "{Status:Status,Out:StandardOutputContent,Err:StandardErrorContent}" `
            --output json 2>$null | ConvertFrom-Json
        if ($r -and $r.Status -notin @("Pending","InProgress","Delayed")) { return $r }
        Start-Sleep 3
    }
    return [pscustomobject]@{ Status = "TIMEOUT"; Out = ""; Err = "" }
}

function Get-TrafficCommands {
    # Kembalikan daftar perintah trafik di attacker menurut jenis sesi.
    param([string]$Kind, [int]$Seconds)
    $t = $script:TARGET
    switch ($Kind) {
        "normal" {
            return @(
                "END=`$(( `$(date +%s) + $Seconds ))",
                "n=0",
                "while [ `$(date +%s) -lt `$END ]; do curl -s -o /dev/null http://$t`:8080/ && n=`$((n+1)); sleep 0.3; done",
                "echo http_sukses=`$n"
            )
        }
        "scan" {
            # Trafik normal dulu, lalu scan. nmap sudah terpasang.
            return @(
                "END=`$(( `$(date +%s) + $([int]($Seconds/2)) ))",
                "while [ `$(date +%s) -lt `$END ]; do curl -s -o /dev/null http://$t`:8080/; sleep 0.3; done",
                "nmap -sT -p 1-1024 $t || true",
                "nmap -sS -p 1-65535 --max-rate 500 $t || true",
                "echo scan_selesai"
            )
        }
        "brute" {
            # Pengganti hydra: skrip Python socket ke port 22 (banyak koneksi SSH gagal).
            return @(
                "END=`$(( `$(date +%s) + $([int]($Seconds/2)) ))",
                "while [ `$(date +%s) -lt `$END ]; do curl -s -o /dev/null http://$t`:8080/; sleep 0.3; done",
                "python3 /opt/attack/ssh_probe.py $t 22 300 || true",
                "echo brute_selesai"
            )
        }
        "flood" {
            # Pengganti hping3: nping SYN rate terbatas + beban HTTP sah (ab).
            return @(
                "END=`$(( `$(date +%s) + $([int]($Seconds/2)) ))",
                "while [ `$(date +%s) -lt `$END ]; do curl -s -o /dev/null http://$t`:8080/; sleep 0.3; done",
                "sudo timeout 90 nping --tcp -p 8080 --flags SYN --rate 400 -c 36000 $t 2>&1 | tail -5 || true",
                "command -v ab >/dev/null && ab -t 60 -c 20 http://$t`:8080/ 2>&1 | tail -5 || true",
                "echo flood_selesai"
            )
        }
        default { throw "Kind tidak dikenal: $Kind (pakai normal|scan|brute|flood)" }
    }
}

function Install-SshProbe {
    # Tulis skrip pengganti brute force di attacker (sekali per deploy).
    $py = @(
        "import socket, sys, time",
        "target = sys.argv[1] if len(sys.argv) > 1 else '127.0.0.1'",
        "port = int(sys.argv[2]) if len(sys.argv) > 2 else 22",
        "attempts = int(sys.argv[3]) if len(sys.argv) > 3 else 200",
        "ok = 0",
        "for i in range(attempts):",
        "    try:",
        "        s = socket.create_connection((target, port), timeout=3)",
        "        s.recv(64)",
        "        s.sendall(b'SSH-2.0-bruteprobe\\r\\n')",
        "        time.sleep(0.02)",
        "        s.close()",
        "        ok += 1",
        "    except Exception:",
        "        pass",
        "print('koneksi_ssh_selesai', ok, 'dari', attempts)"
    )
    $cmds = @("mkdir -p /opt/attack", "cat > /opt/attack/ssh_probe.py << 'PYEOF'") + $py + @("PYEOF", "echo ssh_probe_terpasang; wc -l /opt/attack/ssh_probe.py")
    $id = Send-SSM -InstanceId $script:ATTACKER_ID -Commands $cmds
    (Wait-SSM -CommandId $id -InstanceId $script:ATTACKER_ID -TimeoutSec 60).Out
}

function Invoke-Paper4Session {
    param(
        [Parameter(Mandatory)][string]$Name,
        [Parameter(Mandatory)][ValidateSet("normal","scan","brute","flood")][string]$Kind,
        [int]$Seconds = 150
    )
    $capSeconds = $Seconds + 40   # capture lebih panjang dari trafik

    Write-Host "[$Name] 1/4 mulai capture di target ($capSeconds s)..."
    $capCmds = @(
        "rm -f /opt/capture/$Name.pcap /opt/capture/$Name.log",
        "mkdir -p /opt/capture",
        "sudo timeout $capSeconds tcpdump -ni ens5 -w /opt/capture/$Name.pcap tcp port 8080 or tcp port 22 >/opt/capture/$Name.log 2>&1 &",
        "sleep 3",
        "pgrep -a tcpdump || echo TIDAK_ADA_TCPDUMP"
    )
    $capId = Send-SSM -InstanceId $script:TARGET_ID -Commands $capCmds
    $capStart = Wait-SSM -CommandId $capId -InstanceId $script:TARGET_ID -TimeoutSec 60
    if ($capStart.Out -match "TIDAK_ADA_TCPDUMP" -or $capStart.Out -notmatch "tcpdump") {
        Write-Host "[$Name] GAGAL: tcpdump tidak berjalan. Output:`n$($capStart.Out)"
        return
    }
    Write-Host "[$Name] capture jalan: $($capStart.Out.Trim())"

    Write-Host "[$Name] 2/4 kirim trafik '$Kind' dari attacker ($Seconds s)..."
    $trafId = Send-SSM -InstanceId $script:ATTACKER_ID -Commands (Get-TrafficCommands -Kind $Kind -Seconds $Seconds)
    $traf = Wait-SSM -CommandId $trafId -InstanceId $script:ATTACKER_ID -TimeoutSec ($Seconds + 120)
    Write-Host "[$Name] trafik selesai: $($traf.Out.Trim())"

    Write-Host "[$Name] 3/4 tunggu capture berhenti lalu verifikasi..."
    Start-Sleep ([Math]::Max(0, $capSeconds - $Seconds + 10))
    $verCmds = @(
        "ls -l /opt/capture/$Name.pcap",
        "N=`$(tcpdump -r /opt/capture/$Name.pcap 2>/dev/null | wc -l)",
        "echo PAKET=`$N",
        "cat /opt/capture/$Name.log"
    )
    $verId = Send-SSM -InstanceId $script:TARGET_ID -Commands $verCmds
    $ver = Wait-SSM -CommandId $verId -InstanceId $script:TARGET_ID -TimeoutSec 90
    Write-Host "[$Name] 4/4 hasil:`n$($ver.Out)"

    if ($ver.Out -match "PAKET=(\d+)") {
        $pk = [int]$Matches[1]
        if ($pk -gt 0) { Write-Host "[$Name] OK: $pk paket terekam." }
        else { Write-Host "[$Name] PERINGATAN: 0 paket. Jangan lanjut; periksa trafik/capture." }
    } else {
        Write-Host "[$Name] PERINGATAN: jumlah paket tak terbaca."
    }
}
