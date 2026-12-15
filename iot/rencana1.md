# Rencana 1: Virtual IoT Testbed di AWS dan IDS Berbasis Machine Learning untuk MQTT

Status: draf rencana. Belum ada percobaan yang dijalankan, dan belum ada angka hasil.

## 1. Tujuan

Membangun testbed IoT virtual di AWS, membangkitkan lalu lintas normal dan lalu lintas abnormal terkendali, lalu melatih dan mengevaluasi IDS berbasis machine learning pada gateway. Dataset dibangkitkan sendiri dari testbed ini, sehingga label dan skenario serangan diketahui persis.

### 1.1 Perbedaan IDS konvensional dengan IDS untuk IoT

| Aspek | NIDS konvensional | IoT IDS |
|---|---|---|
| Objek monitoring | Trafik jaringan | Trafik jaringan dan perilaku perangkat |
| Data | Network flow | Network flow dan sensor data |
| Protokol | TCP, UDP, HTTP, SSH | MQTT, CoAP, dan lainnya |
| Sumber daya | Relatif besar | Sering kali terbatas |
| Deteksi | Network anomaly | Network dan physical anomaly |
| Dampak serangan | Sistem informasi | Sistem informasi dan lingkungan fisik |
| Mitigasi | Block IP, terminate session | Isolasi perangkat, validasi data, safe mode |
| Konteks | Network context | Network, device, dan physical context |

### 1.2 Jenis serangan dan tujuan penyerang

| No. | Jenis serangan | Tujuan penyerang |
|---|---|---|
| 1 | Brute Force | Mendapatkan akses perangkat |
| 2 | DoS/DDoS | Menghentikan layanan perangkat atau gateway |
| 3 | Man-in-the-Middle | Menyadap atau memodifikasi komunikasi |
| 4 | False Data Injection | Memasukkan data sensor palsu |
| 5 | Replay Attack | Menggunakan kembali pesan lama yang valid |
| 6 | Device Spoofing | Menyamar sebagai perangkat yang sah |
| 7 | Botnet | Mengendalikan banyak perangkat untuk menyerang target lain |
| 8 | Data Exfiltration | Mencuri informasi rahasia |
| 9 | Firmware Manipulation | Mengubah fungsi perangkat |
| 10 | Unauthorized Command | Mengendalikan aktuator tanpa izin |
| 11 | Ransomware | Mengunci sistem untuk meminta tebusan |
| 12 | Battery Exhaustion | Menghabiskan energi perangkat |

Daftar ini adalah gambaran umum ancaman pada IoT. Serangan yang benar-benar disimulasikan di testbed ini dipilih dari daftar tersebut pada bagian 4.2, setelah uji awal.

### 1.3 Contoh skenario: False Data Injection pada sensor suhu

Contoh ini menjelaskan serangan nomor 4 pada bagian 1.2 dan perbedaan "dampak serangan" pada bagian 1.1: serangan di jaringan dapat berujung pada kejadian di lingkungan fisik.

<p align="center">
  <img src="gambar1/iot_2_serangan.png" alt="Contoh serangan False Data Injection pada sensor suhu" width="60%"/><br/>
  <em>Gambar 1. Contoh serangan False Data Injection pada lingkungan Virtual IoT</em>
</p>

Alur pada gambar:
1. Sensor virtual mengirim suhu aktual 45°C lewat MQTT ke gateway.
2. Penyerang mengirim nilai palsu 20°C ke gateway.
3. Gateway menerima nilai yang sudah dimanipulasi (20°C) dan meneruskannya ke pengendali IoT.
4. Pengendali memutuskan pendingin dimatikan (Cooling OFF) karena menganggap suhu normal.
5. Dampaknya server terlalu panas (overheating).

Gambar ini merupakan contoh hipotetis serangan terhadap integritas data sensor yang menyebabkan kesalahan pengambilan keputusan. Pola paket MQTT-nya terlihat normal, sehingga IDS berbasis jaringan saja sulit mendeteksinya. Ini alasan IoT IDS perlu mempertimbangkan konteks perangkat dan konteks fisik (bagian 1.1), misalnya dengan memeriksa kewajaran nilai sensor.

## 2. Arsitektur (sesuai diagram)

<p align="center">
  <img src="gambar1/iot_1.png" alt="Arsitektur Virtual IoT Testbed di AWS" width="60%"/><br/>
  <em>Gambar 2. Arsitektur Virtual IoT Testbed di AWS</em>
</p>

| Node | Peran | Isi |
|---|---|---|
| EC2-1 | Virtual IoT | Simulator sensor suhu, sensor kelembapan, sensor gerak, dan smart energy meter. Semuanya menjadi MQTT publisher. |
| EC2-2 | Virtual IoT Gateway | Broker Mosquitto MQTT, penangkap lalu lintas dan ekstraksi fitur, serta IDS machine learning. |
| EC2-3 | Security Testing | Generator lalu lintas abnormal, autentikasi tidak valid, dan pesan anomali, dalam lingkungan terkendali. |

### 2.1 Spesifikasi server

| Komponen | Spesifikasi awal |
|---|---|
| EC2-1 | t3.micro |
| EC2-2 | t3.small |
| EC2-3 | t3.micro |
| Storage | 3 × 10 GB EBS (satu volume per instance) |
| Network | 1 VPC, subnet privat saja (tanpa IP publik), komunikasi privat antar-instance |
| OS | Amazon Linux 2023 (pilihan pertama) |
| MQTT Broker | Mosquitto (gratis) |
| Machine Learning | Open-source (scikit-learn, XGBoost) |

Catatan spesifikasi (cukup untuk uji awal; perlu diperhatikan sebelum pengambilan data penuh):
- **CPU.** Keluarga t3 bersifat burstable. Saat serangan banjir, CPU EC2-2 (broker, tcpdump, inferensi) bisa menghabiskan kredit CPU, lalu melambat atau, pada mode unlimited, dikenai biaya tambahan. Template memakai mode `standard` secara bawaan (parameter `CpuCredits`). Untuk pengukuran beban gateway (RQ4), EC2-2 sebaiknya diuji juga pada instance non-burstable (mis. keluarga m5/c5).
- **Memori.** t3.micro hanya 1 GiB. Cukup untuk simulator Paho, tetapi pantau bila EC2-1 memuat banyak publisher virtual.
- **Storage (keputusan: tetap 10 GB).** Cukup untuk simulasi sederhana, dengan syarat `tcpdump` memakai rotasi berkas (`-G`/`-C`), pcap diunggah ke S3 secara berkala lalu dihapus dari disk, dan durasi serangan banjir dibatasi. Pantau `df -h` di EC2-2.
### 2.2 Perangkat lunak

| Instance | Fungsi | Software |
|---|---|---|
| EC2-1 | Simulasi perangkat IoT | Python, Paho MQTT |
| EC2-2 | IoT Gateway dan IDS | Mosquitto, tcpdump, scikit-learn, XGBoost |
| EC2-3 | Simulasi trafik abnormal | Python, klien MQTT (Paho) |

Catatan: tcpdump hanya menangkap paket ke pcap. Parsing pcap menjadi fitur (termasuk bidang MQTT) butuh pustaka tambahan di notebook SageMaker, mis. `scapy` atau `pyshark`/`tshark`. Untuk inferensi real-time di EC2-2, ekstraktor fitur yang sama harus dipakai agar fitur latih dan fitur inferensi identik.

Aliran data:
- EC2-1 ke EC2-2 lewat MQTT (garis hijau, lalu lintas normal).
- EC2-3 ke EC2-2 (garis putus-putus merah, lalu lintas serangan).
- Di EC2-2: Mosquitto, lalu penangkapan paket dan ekstraksi fitur, lalu IDS.

### 2.3 Pembuatan arsitektur dengan AWS CloudFormation

Seluruh infrastruktur dibuat dari satu template, `iot/formation1/vpc.yaml`, sehingga testbed dapat dibuat dan dihapus ulang dengan satu perintah. Template sudah dibuat, diuji, dan dihapus sekali pada 15 Desember 2026 (bagian 2.6.1). Template hanya membuat lingkungan. Instalasi paket ada di bagian 2.5.

Sumber daya dalam stack:

| Sumber daya | Rincian |
|---|---|
| VPC | Satu VPC khusus (`10.20.0.0/16`) dengan DNS hostnames aktif. |
| Subnet | Satu subnet privat untuk ketiga EC2 (tanpa IP publik) dan satu subnet publik kecil yang hanya berisi NAT gateway. Satu Availability Zone. |
| Internet gateway, NAT gateway, Elastic IP | Dibuat hanya bila parameter `EnableNat=true`, agar instance privat dapat memasang paket dari internet. Dengan `EnableNat=false` semuanya (dan rute default) dihapus. |
| S3 gateway endpoint | Agar instance memakai repositori `dnf` Amazon Linux 2023 dan bucket S3 proyek tanpa NAT (gratis). |
| Security group | `sg-iot` (EC2-1), `sg-gateway` (EC2-2), `sg-attacker` (EC2-3), dan satu untuk endpoint SSH. |
| EC2 Instance Connect Endpoint | Jalur SSH administrasi tanpa IP publik (opsional, untuk akses manual lewat konsol). |
| VPC interface endpoint SSM | `ssm`, `ssmmessages`, `ec2messages`, dibuat bila `EnableSsmEndpoints=true`, agar perintah SSM dari komputer lokal menjangkau instance privat walau NAT mati. |
| IAM role dan instance profile | Baca/tulis S3 pada prefix `iot/` bucket proyek saja, baca parameter SSM `/iot/*`, dan kebijakan `AmazonSSMManagedInstanceCore`. |
| EC2 (3 instance) | Spesifikasi di bagian 2.1. Memakai satu launch template bersama: volume terenkripsi, IMDSv2 wajib, mode kredit CPU dari parameter. |
| Tag | Tag proyek dan peran pada semua sumber daya untuk pelacakan biaya. |

Aturan security group (prinsip: hanya yang dibutuhkan):
- `sg-gateway` menerima TCP 1883 dan 8883 dari `sg-iot` dan `sg-attacker`, serta SSH hanya dari endpoint Instance Connect. Tidak ada inbound dari internet pada ketiganya.
- `sg-iot` dan `sg-attacker` hanya boleh keluar ke `sg-gateway` pada port MQTT, dan ke HTTPS (443). Tanpa NAT, satu-satunya tujuan HTTPS yang terjangkau adalah S3 karena subnet tidak punya rute default. Dengan NAT, internet ikut terjangkau (lihat catatan di bagian 2.4).
- Serangan hanya diarahkan ke EC2-2 di lingkungan ini, dan penggunaannya harus sesuai kebijakan AWS untuk pengujian keamanan pada sumber daya milik sendiri.

Parameter template: nama proyek, CIDR VPC dan subnet, tipe instance per node, ukuran volume, mode kredit CPU, `EnableNat`, `EnableSsmEndpoints`, ID AMI Amazon Linux 2023 (diambil dari parameter SSM publik AWS agar selalu terbaru), nama bucket S3, dan prefix S3. Output: ID VPC, ID instance dan IP privat ketiga EC2, ID Instance Connect Endpoint, dan status NAT.
### 2.4 Eksekusi pembuatan dan penghapusan stack

Perintah dijalankan dari komputer lokal dengan AWS CLI v2, di folder `iot/formation1/`. Region mengikuti bucket S3 proyek (`ap-southeast-1`). Akun AWS yang dipakai harus berhak membuat VPC, EC2, IAM role, dan Instance Connect Endpoint.

**1. Validasi template**

```
aws cloudformation validate-template --template-body file://vpc.yaml --region ap-southeast-1
```

Perintah ini hanya memeriksa sintaks dan struktur. Kesalahan tipe sumber daya atau kuota baru terlihat saat stack dibuat.

**2. Buat stack**

```
aws cloudformation deploy --template-file vpc.yaml --stack-name iot-testbed --capabilities CAPABILITY_IAM --region ap-southeast-1
```

- `CAPABILITY_IAM` wajib karena template membuat IAM role.
- Parameter bawaan bisa diubah dengan `--parameter-overrides`, misalnya `CpuCredits=unlimited` atau `GatewayInstanceType=t3.medium`.
- Proses berjalan beberapa menit dan berhenti sendiri saat stack selesai atau gagal. Bila gagal, stack kembali ke keadaan rollback dan penyebabnya dapat dilihat di tab Events pada konsol CloudFormation.

**2b. Matikan jalur internet setelah instalasi paket selesai**

Internet hanya dipakai untuk memasang paket. Setelah itu percobaan memakai IP privat saja. Perbarui stack dengan `EnableNat=false`:

```
aws cloudformation deploy --template-file vpc.yaml --stack-name iot-testbed --capabilities CAPABILITY_IAM --parameter-overrides EnableNat=false --region ap-southeast-1
```

Internet gateway, NAT gateway, Elastic IP, subnet publik, dan rute default ikut terhapus, sehingga biaya NAT berhenti. Ketiga EC2, VPC, dan isi disk tidak tersentuh. Instance tetap bisa memakai S3 lewat gateway endpoint. Untuk memasang paket lagi, jalankan ulang dengan `EnableNat=true`.

Catatan: selama `EnableNat=true`, EC2-3 juga bisa keluar ke internet. Jangan jalankan skenario serangan pada periode itu.

**3. Lihat hasilnya**

```
aws cloudformation describe-stacks --stack-name iot-testbed --region ap-southeast-1 --query "Stacks[0].Outputs"
```

Keluarannya berisi ID VPC, ID instance dan IP privat EC2-1, EC2-2, EC2-3, serta ID Instance Connect Endpoint. IP privat EC2-2 dipakai sebagai alamat broker oleh EC2-1 dan EC2-3.

**4. Akses SSH lewat konsol AWS**

1. Buka konsol AWS, region Asia Pacific (Singapore), lalu menu EC2, Instances.
2. Pilih instance (`iot-testbed-ec2-1-iot`, `iot-testbed-ec2-2-gateway`, atau `iot-testbed-ec2-3-security-testing`), lalu klik Connect.
3. Pilih tab EC2 Instance Connect, lalu opsi Connect using EC2 Instance Connect Endpoint, pilih endpoint `iot-testbed-eice`, pengguna `ec2-user`, lalu Connect.

Tidak ada IP publik dan tidak ada key pair. Port 22 hanya terbuka dari endpoint tersebut.

**5. Menghapus semuanya**

```
aws cloudformation delete-stack --stack-name iot-testbed --region ap-southeast-1
aws cloudformation wait stack-delete-complete --stack-name iot-testbed --region ap-southeast-1
```

Seluruh sumber daya dan volume EBS ikut terhapus. Pcap, log, dan hasil harus sudah diunggah ke S3 sebelum langkah ini. Bila ingin menjeda tanpa menghapus, hentikan ketiga instance dari konsol (volume EBS tetap ditagih, instance tidak).

**Sumber paket.** `dnf` selalu terjangkau karena repositori Amazon Linux 2023 ada di S3 (lewat S3 gateway endpoint). `pip` (PyPI) dan kode sumber Mosquitto dari situs resminya hanya terjangkau selama `EnableNat=true`. NAT berbayar per jam (sekitar $0.05 per jam pada tarif US East; tarif Singapura perlu dicek). Alternatif tanpa NAT: siapkan wheel Python dan tarball Mosquitto di S3 lebih dulu dari luar VPC (misalnya `iot/wheelhouse/` dan `iot/pkg/`), lalu pasang dari S3.
### 2.5 Perintah instalasi paket per EC2

Perintah dijalankan langsung di terminal tiap instance. Cara masuk: langkah 4 di bagian 2.4. Stack harus dalam keadaan `EnableNat=true` selama instalasi.

Perintah di bawah sudah diujicoba lewat skrip yang sama pada 15 Desember 2026 (bagian 2.6.1). Isi perintah yang sama tersedia sebagai skrip di `iot/formation1/install_ec2-1.sh`, `install_ec2-2.sh`, dan `install_ec2-3.sh` (lihat 2.5.6). Versi pasti paket dikunci saat instalasi: `pip freeze` disimpan ke S3.

Catatan paket:
- **Mosquitto** dibangun dari kode sumber karena paketnya tidak ada di repositori AL2023 menurut beberapa sumber. Pustaka pengembangan tambahan (mis. `c-ares-devel`) dipastikan saat build.
- **`xgboost-cpu`** dipilih agar tidak menarik pustaka GPU yang besar, karena disk hanya 10 GB.
- **`scapy`** dipasang di EC2-2 untuk ekstraksi fitur real-time. Ekstraktornya harus sama dengan di notebook latih (lihat bagian 2.2).
- **`psutil`** dipakai untuk mengukur CPU dan memori pada RQ4.
- **Versi Python.** Versi bawaan `python3` di Amazon Linux 2023 bisa terlalu lama untuk scikit-learn versi baru. Periksa `python3 --version` dan `dnf list python3.11*`; bila perlu pasang Python 3.11 atau lebih baru.
- **Versi model.** Versi `scikit-learn`, `xgboost`, dan `numpy` di EC2-2 harus sama dengan di SageMaker tempat model dilatih, agar berkas model dapat dimuat.
- **Disk.** Paket ML di EC2-2 memakai ratusan MB sampai lebih dari 1 GB. Periksa `df -h` setelah instalasi.
- **Alat serangan lain.** Bila serangan tingkat TCP/IP mentah dibutuhkan di EC2-3 (di luar MQTT), alat tambahan ditentukan saat daftar serangan final di bagian 4.2.
- **AWS CLI** sudah tersedia di Amazon Linux 2023.
#### 2.5.1 EC2-1 (Virtual IoT)

```bash
# Paket sistem dan Python
sudo dnf install -y python3 python3-pip
python3 --version

# Virtualenv dan paket Python
python3 -m venv ~/iot-venv
source ~/iot-venv/bin/activate
pip install --upgrade pip
pip install paho-mqtt numpy

# Catat versi paket ke S3
pip freeze > /tmp/freeze_ec2-1.txt
aws s3 cp /tmp/freeze_ec2-1.txt s3://ssh-detection-features-232032302717/iot/setup/freeze_ec2-1.txt --region ap-southeast-1
```

#### 2.5.2 EC2-2 (Virtual IoT Gateway dan IDS)

Bagian 1: paket sistem, Python, dan paket ML.

```bash
sudo dnf install -y tcpdump python3 python3-pip gcc gcc-c++ make cmake openssl-devel libuuid-devel tar gzip
python3 --version

python3 -m venv ~/iot-venv
source ~/iot-venv/bin/activate
pip install --upgrade pip
pip install scikit-learn xgboost-cpu numpy pandas joblib scapy psutil paho-mqtt
```

Bagian 2: bangun dan pasang Mosquitto dari kode sumber.

```bash
sudo dnf install -y cjson-devel || echo "cjson-devel tidak tersedia"
CJ=no; rpm -q cjson-devel >/dev/null 2>&1 && CJ=yes

MOSQ_VER=2.0.18
cd /tmp
curl -fLO https://mosquitto.org/files/source/mosquitto-${MOSQ_VER}.tar.gz
tar xzf mosquitto-${MOSQ_VER}.tar.gz
cd mosquitto-${MOSQ_VER}
make WITH_DOCS=no WITH_CJSON=$CJ WITH_WEBSOCKETS=no -j"$(nproc)"
sudo make install WITH_DOCS=no WITH_CJSON=$CJ WITH_WEBSOCKETS=no

echo /usr/local/lib | sudo tee /etc/ld.so.conf.d/local.conf
sudo ldconfig
```

Bagian 3: konfigurasi broker dan layanan. Ganti kata sandi sebelum menjalankan. Kata sandi tidak boleh ditulis di repo.

```bash
sudo useradd --system --no-create-home --shell /sbin/nologin mosquitto
sudo mkdir -p /etc/mosquitto /var/lib/mosquitto /var/log/mosquitto

sudo tee /etc/mosquitto/mosquitto.conf >/dev/null <<'CONF'
listener 1883
allow_anonymous false
password_file /etc/mosquitto/passwd
persistence true
persistence_location /var/lib/mosquitto/
log_dest file /var/log/mosquitto/mosquitto.log
log_type all
connection_messages true
CONF

export MQTT_PASS='ganti-dengan-kata-sandi-broker'
sudo /usr/local/bin/mosquitto_passwd -b -c /etc/mosquitto/passwd iotdev "$MQTT_PASS"
sudo chown -R mosquitto:mosquitto /etc/mosquitto /var/lib/mosquitto /var/log/mosquitto
sudo chmod 700 /etc/mosquitto/passwd

sudo tee /etc/systemd/system/mosquitto.service >/dev/null <<'UNIT'
[Unit]
Description=Mosquitto MQTT broker
After=network.target

[Service]
User=mosquitto
ExecStart=/usr/local/sbin/mosquitto -c /etc/mosquitto/mosquitto.conf
Restart=on-failure

[Install]
WantedBy=multi-user.target
UNIT

sudo systemctl daemon-reload
sudo systemctl enable --now mosquitto
systemctl is-active mosquitto
mosquitto_pub -h 127.0.0.1 -u iotdev -P "$MQTT_PASS" -t test/hello -m ok && echo "Broker menerima pesan uji"
```

Bagian 4: catat versi paket ke S3 (dengan virtualenv aktif).

```bash
source ~/iot-venv/bin/activate
pip freeze > /tmp/freeze_ec2-2.txt
aws s3 cp /tmp/freeze_ec2-2.txt s3://ssh-detection-features-232032302717/iot/setup/freeze_ec2-2.txt --region ap-southeast-1
```

#### 2.5.3 EC2-3 (Security Testing)

```bash
sudo dnf install -y python3 python3-pip
python3 --version

python3 -m venv ~/iot-venv
source ~/iot-venv/bin/activate
pip install --upgrade pip
pip install paho-mqtt numpy

pip freeze > /tmp/freeze_ec2-3.txt
aws s3 cp /tmp/freeze_ec2-3.txt s3://ssh-detection-features-232032302717/iot/setup/freeze_ec2-3.txt --region ap-southeast-1
```

#### 2.5.4 Pemeriksaan setelah instalasi

Di EC2-2:
```bash
systemctl is-active mosquitto
sudo tail -n 20 /var/log/mosquitto/mosquitto.log
df -h /
source ~/iot-venv/bin/activate
python -c "import sklearn, xgboost, scapy; print(sklearn.__version__, xgboost.__version__)"
tcpdump --version
```

Di EC2-1 dan EC2-3 (uji koneksi ke broker). Ganti `<IP-EC2-2>` dengan IP privat EC2-2 dari output stack, dan `<kata-sandi>` dengan kata sandi broker:
```bash
source ~/iot-venv/bin/activate
python -c "import paho.mqtt.publish as p; p.single('test/hello','uji',hostname='<IP-EC2-2>',auth={'username':'iotdev','password':'<kata-sandi>'}); print('terkirim')"
```

Di EC2-2, pesan uji dari kedua node harus terlihat di log broker.

#### 2.5.5 Setelah instalasi: matikan internet, lalu lingkungan siap

1. Matikan jalur internet dengan langkah 2b di bagian 2.4 (`EnableNat=false`).
2. Ulangi uji koneksi MQTT dari EC2-1 dan EC2-3 ke EC2-2 lewat IP privat untuk memastikan komunikasi antar-instance tetap jalan.

Setelah dua langkah itu, infrastruktur dan perangkat lunak dasar siap untuk uji coba. Yang masih harus dibuat sebelum pengambilan data: skrip simulator sensor (EC2-1), skrip generator serangan (EC2-3), konfigurasi `tcpdump` dengan rotasi berkas (EC2-2), dan ekstraktor fitur serta notebook analisis (SageMaker).

#### 2.5.6 Alternatif: skrip siap pakai

Perintah yang sama sudah dikemas dalam skrip. Dari komputer lokal, unggah ke S3:
```
aws s3 cp iot/formation1/install_ec2-1.sh s3://ssh-detection-features-232032302717/iot/setup/ --region ap-southeast-1
aws s3 cp iot/formation1/install_ec2-2.sh s3://ssh-detection-features-232032302717/iot/setup/ --region ap-southeast-1
aws s3 cp iot/formation1/install_ec2-3.sh s3://ssh-detection-features-232032302717/iot/setup/ --region ap-southeast-1
```

Lalu di tiap instance (contoh EC2-2). Kata sandi broker dibaca dari SSM Parameter `/iot/mqtt_pass` (dibuat di bagian 2.6, langkah 2), atau diisi lewat variabel `MQTT_PASS`:
```bash
aws s3 cp s3://ssh-detection-features-232032302717/iot/setup/install_ec2-2.sh . --region ap-southeast-1
bash install_ec2-2.sh
```
### 2.6 Eksekusi semua langkah dari localhost (SSM Run Command)

Seluruh pembuatan stack, instalasi, dan penghapusan dijalankan dari PowerShell di komputer lokal, di folder `iot/formation1/`, tanpa masuk ke konsol AWS. Perintah dikirim lewat SSM Run Command ke instance privat dengan ID instance, tanpa IP publik dan tanpa SSH. Status: sudah diujicoba sekali (bagian 2.6.1).

Prasyarat (sudah ada di `vpc.yaml`): kebijakan `AmazonSSMManagedInstanceCore` dan izin baca `/iot/*` di role instance, serta tiga VPC interface endpoint SSM (`EnableSsmEndpoints=true`) agar SSM tetap terjangkau saat NAT dimatikan.

**1. Buat stack** (NAT dan endpoint SSM aktif):

```powershell
aws cloudformation deploy --template-file vpc.yaml --stack-name iot-testbed --capabilities CAPABILITY_IAM --region ap-southeast-1
```

**2. Buat kata sandi broker** secara acak, disimpan hanya sebagai SecureString di SSM Parameter Store:

```powershell
$pw = -join ((48..57)+(65..90)+(97..122) | Get-Random -Count 24 | ForEach-Object {[char]$_})
aws ssm put-parameter --name /iot/mqtt_pass --type SecureString --value $pw --overwrite --region ap-southeast-1
Remove-Variable pw
```

**3. Unggah skrip ke S3:**

```powershell
foreach ($f in 'install_ec2-1.sh','install_ec2-2.sh','install_ec2-3.sh','test_mqtt.sh') {
  aws s3 cp $f s3://ssh-detection-features-232032302717/iot/setup/ --region ap-southeast-1
}
```

**4. Ambil ID dan IP dari output stack, lalu definisikan fungsi pengirim perintah:**

```powershell
$R = 'ap-southeast-1'; $S = 'iot-testbed'
function Get-StackOutput($k) {
  aws cloudformation describe-stacks --stack-name $S --region $R --query "Stacks[0].Outputs[?OutputKey=='$k'].OutputValue" --output text
}
$id1 = Get-StackOutput Ec2IotInstanceId
$id2 = Get-StackOutput Ec2GatewayInstanceId
$id3 = Get-StackOutput Ec2AttackerInstanceId
$ip2 = Get-StackOutput Ec2GatewayPrivateIp

function Invoke-Ssm($id, $cmd) {
  $f = "$env:TEMP\ssm.json"
  @{ commands = @($cmd); executionTimeout = @('3600') } | ConvertTo-Json -Compress | Set-Content -Encoding ascii $f
  $cid = aws ssm send-command --instance-ids $id --document-name AWS-RunShellScript --parameters "file://$f" --region $R --query Command.CommandId --output text
  Start-Sleep 5
  do {
    Start-Sleep 10
    $st = aws ssm get-command-invocation --command-id $cid --instance-id $id --region $R --query Status --output text 2>$null
  } while (-not $st -or $st -in 'Pending','InProgress','Delayed')
  aws ssm get-command-invocation --command-id $cid --instance-id $id --region $R --query "[Status,StandardOutputContent,StandardErrorContent]" --output text
}
```

Agen SSM biasanya baru terdaftar beberapa menit setelah instance menyala. Bila perintah pertama gagal dengan `InvalidInstanceId`, tunggu sebentar lalu ulangi.

**5. Instalasi paket**, berurutan: EC2-2 lebih dulu (paling berat dan paling berisiko gagal), lalu EC2-1, lalu EC2-3. Skrip dijalankan sebagai `ec2-user` dan membaca kata sandi broker dari SSM:

```powershell
$B = 's3://ssh-detection-features-232032302717/iot/setup'
Invoke-Ssm $id2 "aws s3 cp $B/install_ec2-2.sh /tmp/ --region $R && sudo -u ec2-user -H bash /tmp/install_ec2-2.sh"
Invoke-Ssm $id1 "aws s3 cp $B/install_ec2-1.sh /tmp/ --region $R && sudo -u ec2-user -H bash /tmp/install_ec2-1.sh"
Invoke-Ssm $id3 "aws s3 cp $B/install_ec2-3.sh /tmp/ --region $R && sudo -u ec2-user -H bash /tmp/install_ec2-3.sh"
```

Baca keluaran tiap perintah. Bila ada galat (nama paket, opsi build Mosquitto), perbaiki skrip, unggah ulang, lalu jalankan lagi langkah yang gagal.

**6. Uji koneksi MQTT** dari EC2-1 dan EC2-3 ke broker, lalu periksa broker:

```powershell
Invoke-Ssm $id1 "aws s3 cp $B/test_mqtt.sh /tmp/ --region $R && sudo -u ec2-user -H bash /tmp/test_mqtt.sh $ip2"
Invoke-Ssm $id3 "aws s3 cp $B/test_mqtt.sh /tmp/ --region $R && sudo -u ec2-user -H bash /tmp/test_mqtt.sh $ip2"
Invoke-Ssm $id2 "systemctl is-active mosquitto; df -h /; sudo tail -n 20 /var/log/mosquitto/mosquitto.log"
```

**7. Matikan jalur internet** (SSM tetap jalan lewat endpoint), lalu ulangi langkah 6 untuk memastikan MQTT lewat IP privat tetap jalan:

```powershell
aws cloudformation deploy --template-file vpc.yaml --stack-name iot-testbed --capabilities CAPABILITY_IAM --parameter-overrides EnableNat=false --region ap-southeast-1
```

**8. Hapus semuanya** setelah ujicoba selesai (stack, kata sandi di SSM):

```powershell
aws cloudformation delete-stack --stack-name iot-testbed --region ap-southeast-1
aws cloudformation wait stack-delete-complete --stack-name iot-testbed --region ap-southeast-1
aws ssm delete-parameter --name /iot/mqtt_pass --region ap-southeast-1
```

Pcap, log, dan hasil harus sudah ada di S3 sebelum langkah 8, karena volume EBS ikut terhapus. Untuk percobaan bab 4, langkah 8 dijalankan setelah pengambilan data. Perintah percobaan (simulator, generator serangan, `tcpdump`) dikirim dengan `Invoke-Ssm` yang sama; proses yang lama dijalankan di latar belakang dengan `nohup`.

Catatan:
- **Biaya.** Tiga interface endpoint SSM berbayar per jam selama stack ada, dan NAT berbayar per jam selama `EnableNat=true`.
- **Kata sandi.** Tidak pernah ditulis di berkas atau perintah. Instance membacanya dari `/iot/mqtt_pass`.
- **Keluaran di Windows.** Keluaran build berisi karakter non-ASCII yang membuat AWS CLI galat (`'charmap' codec`). Set `$env:PYTHONUTF8 = '1'` sebelum membaca keluaran SSM.
- **Tampilan keluaran SSM** dipotong (`--output truncated--`) bila panjang. Untuk galat, baca bagian akhir `StandardErrorContent`.

#### 2.6.2 Skrip orkestrator dan capture (status: ada bug, belum diperbaiki)

Dua file dibuat pada sesi ujicoba kedua (terputus sebelum sempat didokumentasikan di sini):
- `iot/formation1/orchestrate.ps1` -- orkestrator PowerShell yang membungkus seluruh alur 2.4-2.6 menjadi satu perintah (`-Action deploy|install|sync-sim|test-mqtt|disable-nat|pilot|collect|teardown`). Aksi `pilot` menjalankan 3 sesi Normal + 8 sesi serangan (satu per skenario); `collect` menjalankan skala penuh sesuai target 4.2a (80 Normal + 80 Serangan).
- `iot/sim/capture_ec2-2.sh` -- mengelola `tcpdump` di EC2-2 (`start|stop|status|upload`), filter port 1883/8883, rotasi per 100 MB, lalu gzip dan upload ke S3 `iot/raw/pcap/`.

**Bug diketahui, belum diperbaiki:** pada sesi ujicoba `pilot` yang terputus, nama berkas pcap yang terunggah ke S3 tetap literal `pilot-%Y%m%d_%H%M%S.pcap.gz` -- variabel `$TS_UTC` (hasil `date -u +%Y%m%d_%H%M%S`) tidak tersubstitusi saat perintah dikirim lewat SSM Run Command. Dugaan penyebab: escaping ganda tanda `%` atau `$(...)` saat perintah shell dibungkus JSON oleh `Invoke-Ssm`/`Start-SsmAsync` di `orchestrate.ps1`. Pcap dan 10 sesi metadata dari sesi itu sudah dihapus dari S3 (lihat percakapan ini) karena belum tentu valid. **Perbaiki dan uji ulang `capture_ec2-2.sh start` secara manual lewat SSM sebelum menjalankan `orchestrate.ps1 -Action pilot` lagi.**

#### 2.6.1 Hasil ujicoba lingkungan (15 Desember 2026)

Tujuan ujicoba: membuat VPC dan tiga EC2, menguji instalasi paket, lalu menghapus semuanya. Semua langkah 1–8 dijalankan dari localhost. Tidak ada pengambilan data atau percobaan bab 4.

| Langkah | Hasil |
|---|---|
| 1. Buat stack | Berhasil. VPC `10.20.0.0/16`; IP privat EC2-1 `10.20.1.81`, EC2-2 `10.20.1.166`, EC2-3 `10.20.1.243`. |
| Agen SSM | Ketiga instance `Online` dalam sekitar satu menit setelah stack selesai. |
| 5. Instalasi EC2-1 dan EC2-3 | Berhasil pada percobaan pertama. |
| 5. Instalasi EC2-2 | Gagal dua kali, berhasil pada percobaan ketiga. Penyebab: build Mosquitto butuh `g++` untuk pustaka C++ (`mosquittopp`), dan opsi `WITH_CPP=no` tidak dihormati versi 2.0.18. Perbaikan: `gcc-c++` ditambahkan ke daftar `dnf` di skrip dan di bagian 2.5.2. |
| Pemeriksaan EC2-2 | Mosquitto 2.0.18 `active`, tcpdump 4.99.1, disk terpakai 2.6 GB dari 10 GB. |
| 6. Uji MQTT (NAT aktif) | Broker mencatat koneksi pengguna `iotdev` dan PUBLISH `test/hello` dari `10.20.1.81` (EC2-1) dan `10.20.1.243` (EC2-3). |
| 7. Matikan NAT | Berhasil. Dari EC2-3, `curl` ke PyPI gagal (timeout), sehingga internet tertutup. SSM tetap jalan lewat endpoint. Uji MQTT ulang dari EC2-1 dan EC2-3 berhasil. |
| 8. Hapus semuanya | Stack terhapus, parameter `/iot/mqtt_pass` terhapus. Tidak ada EC2, VPC, atau Elastic IP bertag `iot-testbed` yang tersisa. |

Versi yang terpasang (dari `pip freeze` di S3 `iot/setup/freeze_<node>.txt`):

| EC2 | Python | Paket utama |
|---|---|---|
| EC2-1, EC2-3 | 3.11.18 | numpy 2.4.6, paho-mqtt 2.2.0 |
| EC2-2 | 3.11.18 | scikit-learn 1.9.1, xgboost-cpu 3.2.0, pandas 3.1.2, numpy 2.4.6, scipy 1.17.1, scapy 2.8.0, psutil 7.2.2, joblib 1.6.0, paho-mqtt 2.2.0 |

Python bawaan Amazon Linux 2023 adalah 3.9.25; skrip memasang `python3.11` dari repositori `dnf`. Versi scikit-learn, xgboost, dan numpy di SageMaker harus disamakan dengan tabel di atas (bagian 2.5).

Catatan lain:
- `publish.single` pada paho-mqtt 2.2.0 menulis peringatan `Client is not connected` di stderr setelah mengirim. Pesan tetap diterima broker, jadi peringatan ini bukan kegagalan.
- Yang masih tersisa di S3 `iot/setup/`: skrip instalasi, `test_mqtt.sh`, dan tiga berkas `freeze`. Ukurannya kecil dan dipakai lagi pada ujicoba berikutnya.
## 3. Pertanyaan penelitian (usulan, untuk didiskusikan)

- RQ1. Seberapa baik model ML mendeteksi tiap kelas lalu lintas abnormal pada MQTT, diukur dengan MCC dan recall per kelas?
- RQ2. Fitur apa yang paling berguna: fitur level aliran (flow), fitur level protokol MQTT, atau gabungan keduanya?
- RQ3. Apakah model yang dilatih pada satu skenario serangan atau satu rentang waktu masih bekerja pada skenario lain yang tidak dilihat saat latih (generalisasi)?
- RQ4. Berapa beban gateway (latensi inferensi, CPU, memori) saat IDS berjalan bersama broker?

Catatan: RQ3 dan RQ4 bersifat opsional pada tahap awal.

## 4. Eksperimen

**Pengambilan data dan pelabelan.**

- Penangkapan paket di EC2-2 dengan `tcpdump` ke berkas pcap per sesi (satu berkas per skenario, nama berkas memuat ID sesi).
- Pelabelan memakai log waktu mulai dan selesai tiap skenario dari EC2-1 dan EC2-3, ditambah alamat IP sumber. Label diturunkan dari sumber lalu lintas yang diketahui, bukan ditebak dari isi paket.
- Log broker Mosquitto disimpan sebagai sumber fitur tambahan (misalnya kegagalan autentikasi).
- Setiap sesi diberi ID, dan seluruh sesi disimpan beserta metadata (jenis skenario, durasi, jumlah perangkat, parameter serangan).

### 4.1 Trafik normal (EC2-1) dan fitur yang diambil

Empat jenis publisher, masing-masing dengan topik, ukuran muatan, interval kirim, dan QoS sendiri:
- Suhu dan kelembapan: pengiriman periodik.
- Gerak: pengiriman berbasis kejadian (tidak periodik).
- Smart energy meter: pengiriman periodik dengan muatan lebih besar.

Variasi yang perlu ada agar data tidak terlalu seragam: jumlah perangkat virtual berbeda per sesi, jitter interval, dan beberapa sesi dengan QoS 0, 1, dan 2. Parameter pasti ditetapkan sebelum pengambilan data dan dicatat di konfigurasi.

**Fitur.** Fitur diambil dari trafik normal dan trafik abnormal dengan satu ekstraktor yang sama, sehingga model membandingkan pola kedua jenis trafik pada fitur yang identik. Perbedaan antar-kelas muncul pada nilai fiturnya, bukan pada jenis fiturnya. Fitur dihitung per jendela waktu per sumber (ukuran jendela dicoba beberapa nilai):
- **Level aliran:** durasi, jumlah paket dan byte per arah, statistik ukuran dan jeda antarpaket, flag TCP.
- **Level MQTT:** jenis paket (CONNECT, CONNACK, PUBLISH, SUBSCRIBE), laju publish per klien, ukuran muatan, QoS, jumlah topik unik, rasio CONNACK gagal, jumlah koneksi per jendela waktu.
- **Log broker Mosquitto:** kejadian seperti kegagalan autentikasi, sebagai sumber fitur tambahan.

Pemilihan fitur dan ukuran jendela dilakukan hanya dari data latih. IP sumber dan client ID tidak boleh menjadi fitur, karena membocorkan label.

**Pola fitur yang diharapkan pada trafik normal (sebagai pembanding):**

| Publisher | Pola yang diharapkan |
|---|---|
| Suhu dan kelembapan | Laju publish stabil, ukuran muatan kecil dan seragam, jeda antarpaket teratur, satu koneksi panjang per perangkat, CONNACK selalu berhasil |
| Gerak | Laju publish rendah dengan ledakan singkat saat ada kejadian, jeda antarpaket tidak teratur |
| Smart energy meter | Laju publish stabil, ukuran muatan lebih besar dari sensor lain |

### 4.2 Trafik abnormal (EC2-3), sesuai tiga kotak diagram, dan fitur yang diambil

Fitur yang diambil sama dengan di bagian 4.1. Kolom terakhir tabel di bawah adalah dugaan fitur yang paling membedakan tiap skenario dari trafik normal. Ini hipotesis desain, belum diuji. Fitur yang benar-benar berpengaruh ditentukan dari hasil (Gambar 5).

Daftar kelas serangan diperluas dari tiga kotak diagram ke label spesifik, dipetakan ke daftar 12 jenis serangan di bagian 1.2. Semua skenario dijalankan hanya di dalam VPC privat (EC2-3 ke EC2-2), tanpa menyentuh jaringan atau mesin di luar lingkungan ini. Delapan jenis di bawah layak disimulasikan dengan satu mesin penyerang; empat jenis di 1.2 (Man-in-the-Middle, Botnet, Firmware Manipulation, Ransomware, Battery Exhaustion) tidak dimasukkan karena butuh posisi jaringan (MITM, diblokir desain VPC AWS), banyak mesin (Botnet), atau target fisik/firmware yang tidak dimiliki perangkat virtual.

| Kelas label | Jenis di 1.2 | Contoh skenario | Fitur yang diduga membedakan |
|---|---|---|---|
| Brute Force | 1 | Percobaan login kata sandi salah, kecepatan rendah dan tinggi | Rasio CONNACK gagal tinggi; banyak CONNECT berulang dari satu klien |
| DoS | 2 (DoS, bukan DDoS — satu mesin penyerang) | Banjir publish, banjir CONNECT, koneksi lambat ditahan terbuka | Laju publish/paket per jendela jauh lebih tinggi; jumlah koneksi per jendela tinggi; durasi koneksi panjang dengan paket sangat sedikit (koneksi lambat) |
| False Data Injection (terlihat di jaringan) | 4 | Nilai sensor di luar rentang wajar (mis. suhu 200°C) | Nilai payload di luar rentang normal (butuh parsing isi pesan) |
| Device Spoofing | 6 | Memakai client ID perangkat sah tanpa izin | Client ID duplikat terdeteksi di log broker; dua koneksi client ID sama dalam satu jendela |
| Data Exfiltration | 8 | Subscribe wildcard (`#`) membaca semua topik | Banyak SUBSCRIBE wildcard; jumlah topik unik yang dibaca tinggi |
| Replay Attack | 5 | Mengirim ulang payload sah yang direkam sebelumnya | Payload identik berulang dari jendela waktu berbeda; timestamp isi pesan tidak sinkron dengan waktu kirim |
| Unauthorized Command | 10 | Mengirim perintah ke topik kontrol (mis. `device/cooling/cmd`) tanpa peran yang sah | Publish pada topik kontrol dari client ID yang bukan pengendali sah |
| Anomalous messages (lain) | – | Muatan sangat besar, muatan acak/rusak, topik di luar pola | Ukuran muatan di luar kisaran normal; topik tidak dikenal; (pesan rusak butuh scapy di EC2-3, belum terpasang) |

Catatan: False Data Injection yang masih wajar secara jaringan (contoh di bagian 1.3) tidak terlihat pada fitur aliran maupun MQTT level paket; baris FDI di atas hanya mencakup nilai yang jelas di luar rentang wajar, dan butuh fitur isi pesan (parsing payload), bukan hanya fitur aliran/MQTT di bagian 4.1.

Daftar akhir kelas dan jumlah sesi per kelas ditetapkan setelah uji awal (bagian 4.5, langkah 3–4). Semua serangan hanya diarahkan ke EC2-2 di lingkungan ini, tidak ada yang keluar VPC atau menyentuh host lain.

### 4.2a Target jumlah data dan pembagian latih/uji

Perkiraan awal, bukan hasil. Angka sebenarnya dicatat di Tabel 1 (bagian 5.1) setelah pengambilan data.

| Kelas | Target jumlah sesi | Perkiraan jendela/baris |
|---|---|---|
| Normal | ~80 sesi (diperbanyak agar setara total serangan) | ~8000–10000 |
| Tiap satu jenis serangan (8 jenis di atas) | ~10 sesi/jenis, bervariasi intensitas | ~800–1200/jenis |
| Total serangan (8 jenis) | ~80 sesi | ~7000–9000 |
| **Total keseluruhan** | **~160 sesi** | **~15000–19000 baris/jendela** |

Prinsip keseimbangan kelas:
- **Label biner** (Normal vs Serangan, dipakai untuk RQ3/leave-one-attack-out): target seimbang 50:50 berdasarkan jumlah sesi, dengan menambah sesi Normal hingga setara total sesi semua jenis serangan.
- **Label multikelas** (9 kelas: Normal + 8 jenis serangan, dipakai untuk RQ1/RQ2): kelas Normal tetap satu kelas besar (setara gabungan semua serangan), sedangkan antar-jenis serangan dibuat sama rata jumlah sesinya (~10 sesi/jenis) agar tidak satu jenis mendominasi evaluasi recall per kelas. MCC dan F1 makro dipakai sebagai metrik utama karena tahan terhadap ketidakseimbangan ini; akurasi keseluruhan tidak dipakai sebagai metrik utama.

Pembagian latih/validasi/uji dilakukan per sesi, stratified per kelas (setiap kelas mendapat proporsi yang sama di tiap partisi):

| Partisi | Proporsi sesi |
|---|---|
| Latih | 70% |
| Validasi | 15% |
| Uji | 15% |

Model dipilih dan di-tuning hanya dari data latih dan validasi; data uji tidak disentuh sampai evaluasi akhir.

### 4.2b Skrip simulator dan generator serangan (status: dibuat, belum dijalankan di EC2)

Skrip sudah ada di `iot/sim/`: `common.py` (konfigurasi bersama, kata sandi dari SSM, pencatatan metadata sesi `SessionRecorder`), `sensors.py` (EC2-1, bagian 4.1), `attacks.py` (EC2-3, delapan skenario bagian 4.2), dan `upload_sessions.sh` (unggah metadata sesi ke S3 `iot/raw/sessions/<host>/`). Diuji dengan mock `paho.mqtt` di komputer lokal (tanpa broker sungguhan): argumen command line, pembangkitan payload, dan penulisan metadata sesi berjalan tanpa galat. Belum diuji terhadap broker Mosquitto sungguhan di EC2-2.

Cara menjalankan satu sesi (lewat `Invoke-Ssm`, bagian 2.6), setelah skrip diunggah ke S3 dan `pip install paho-mqtt numpy` sudah ada di EC2-1/EC2-3 (bagian 2.5):

```powershell
$SIMB = 's3://ssh-detection-features-232032302717/iot/sim'
# Sekali per instance: unggah dan ambil skrip
Invoke-Ssm $id1 "aws s3 cp $SIMB/ /home/ec2-user/sim/ --recursive --region $R"
Invoke-Ssm $id3 "aws s3 cp $SIMB/ /home/ec2-user/sim/ --recursive --region $R"

# Satu sesi Normal di EC2-1 (5 menit, 5 perangkat per jenis sensor)
Invoke-Ssm $id1 "cd /home/ec2-user/sim && MQTT_BROKER=$ip2 sudo -E -u ec2-user -H /home/ec2-user/iot-venv/bin/python sensors.py --duration 300 --devices 5 --jitter 0.2 --qos 1"

# Satu sesi DoS banjir di EC2-3
Invoke-Ssm $id3 "cd /home/ec2-user/sim && MQTT_BROKER=$ip2 sudo -E -u ec2-user -H /home/ec2-user/iot-venv/bin/python attacks.py dos_flood --duration 60 --rate 200"

# Setelah satu batch sesi: unggah metadata ke S3
Invoke-Ssm $id1 "sudo -E -u ec2-user -H bash /home/ec2-user/sim/upload_sessions.sh"
Invoke-Ssm $id3 "sudo -E -u ec2-user -H bash /home/ec2-user/sim/upload_sessions.sh"
```

Delapan skenario `attacks.py` dan parameternya ada di docstring skrip dan di tabel 4.2. Durasi dan intensitas (`--duration`, `--rate`, `--devices`, `--connections`) diubah antar-panggilan untuk menghasilkan variasi sesi yang dibutuhkan bagian 4.2a (bukan hardcoded di kode), dan tercatat otomatis di metadata tiap sesi.

Yang masih harus diperiksa pada uji kecil pertama di EC2 sungguhan (bagian 4.5, langkah 3-4):
- Tangkapan `tcpdump` benar-benar berisi trafik dari kedua sesi, dengan rentang waktu yang cocok dengan metadata sesi.
- `dos_slow` tidak membuat EC2-2 kehabisan koneksi/memori sebelum durasi sesi selesai (catatan CPU burstable di bagian 2.1).
- `data_exfil` dan `replay` menerima pesan sungguhan dari sensor EC2-1 (pada uji mock, tidak ada broker sehingga `data_exfil` menerima nol pesan).
- Payload JSON di `fdi` dan `device_spoof` terbaca benar oleh ekstraktor fitur `iot_02` (bagian 4.4).

### 4.3 Pembagian data, model, dan evaluasi

**Pembagian data dan model.**

- Pembagian latih, validasi, dan uji per sesi, stratified per kelas, dengan proporsi 70/15/15 (bagian 4.2a). Pembagian acak per baris membuat jendela yang bertumpang tindih bocor ke data uji dan menggelembungkan hasil.
- Transformasi (normalisasi, imputasi) dihitung dari data latih saja.
- **Model: klasifikasi terawasi** (bukan regresi atau clustering). Model pembanding awal: Random Forest dan XGBoost (sesuai software di EC2-2), serta MLP kecil bila diperlukan. Ketiganya dilatih dua kali dengan skema label berbeda: multikelas (9 kelas: Normal + 8 jenis serangan di 4.2) untuk RQ1/RQ2, dan biner (Normal vs Serangan) untuk RQ3. Ditambah satu model deteksi anomali yang dilatih hanya pada lalu lintas normal (mis. Isolation Forest atau autoencoder) sebagai pembanding untuk serangan baru.
- Metrik: MCC (utama) dan F1 makro, karena keduanya tahan terhadap jumlah sesi yang tidak sama rata antar-jenis serangan (4.2a). Dilengkapi recall dan presisi per kelas serta tingkat alarm palsu pada lalu lintas normal. Akurasi keseluruhan tidak dipakai sebagai metrik utama.
- Beberapa seed dan interval kepercayaan, mengikuti praktik Paper 6 dan 7.

**Evaluasi generalisasi (RQ3).**

- Leave-one-attack-out: satu jenis serangan (dari 8 di bagian 4.2) ditahan dari data latih dan hanya muncul di uji. Evaluasinya memakai label biner (Normal vs Serangan), karena kelas yang ditahan dari latih tidak bisa dinilai sebagai kelas spesifiknya sendiri, hanya sebagai "terdeteksi sebagai serangan" atau tidak.
- Pemisahan waktu: latih pada sesi awal, uji pada sesi terakhir.

**Beban gateway (RQ4, opsional).**

Ukur latensi inferensi per jendela, penggunaan CPU dan memori EC2-2 dengan dan tanpa IDS, pada beberapa tingkat laju pesan.

### 4.4 Pelaksanaan di AWS dan rencana notebook

Aturan workspace: semua komputasi analisis dijalankan di SageMaker. Testbed ini perlu EC2 karena tujuannya membangkitkan dan menangkap lalu lintas jaringan nyata antar-mesin, sehingga bagian itu tidak bisa di notebook SageMaker. Pembagiannya:

| Tahap | Tempat |
|---|---|
| Menjalankan simulator sensor, broker, generator serangan, penangkapan paket | EC2-1, EC2-2, EC2-3 |
| Unggah pcap dan log mentah | S3, prefix `iot/raw/` |
| Ekstraksi fitur, pelabelan, pelatihan, evaluasi, tabel dan gambar | Notebook di SageMaker |
| Inferensi IDS (model hasil latih, dimuat dari S3) dan pengukuran beban gateway | EC2-2 |
| Artefak hasil (JSON/CSV/figure) | `artifacts/`, lalu S3 prefix `iot/` |
| Hasil untuk paper | Diunduh dari S3 ke lokal untuk mengisi `[ISI]` |

Pembuatan lingkungan AWS dijelaskan di bab 2. Notebook ditulis self-contained dengan sel KONFIG di atas dan keluaran ke `artifacts/`, mengikuti pola paper sebelumnya.

| Berkas | Isi |
|---|---|
| `iot/formation1/` | Template `vpc.yaml` dan skrip instalasi per EC2 (sudah ada) |
| `iot/sim/` | Simulator sensor (`sensors.py`, EC2-1) dan generator serangan (`attacks.py`, EC2-3), dengan util bersama `common.py` dan `upload_sessions.sh`. Sudah dibuat dan lolos uji mock lokal (lihat 4.3a). |
| `iot_01.ipynb` | Pemeriksaan data mentah, pelabelan dari log, ringkasan sesi. **Sudah dibuat** (`iot/notebooks/`), sintaks tervalidasi, belum dijalankan (menunggu pcap+metadata sungguhan di S3). |
| `iot_02.ipynb` | Ekstraksi fitur, audit duplikat/tumpang tindih, split 70/15/15 per sesi. **Sudah dibuat**, sintaks tervalidasi, belum dijalankan. Fitur level-MQTT saat ini masih terbatas pada statistik port (lihat catatan di notebook); jenis paket, QoS, topik unik belum terhitung. |\n| `iot_03.ipynb` | Training dan testing (RQ1, RQ2): Random Forest/XGBoost/MLP (multikelas dan biner), Isolation Forest, beberapa seed, Tabel 2-3 dan Gambar 3-5. **Sudah dibuat**, sintaks tervalidasi, belum dijalankan. Hyperparameter masih nilai bawaan (belum di-tuning pada data sungguhan). |\n| `iot_04.ipynb` | Generalisasi leave-one-attack-out dan pemisahan waktu (RQ3). **Belum dibuat.** |\n| `iot_05.ipynb` | Beban gateway (RQ4), bila dijalankan. **Belum dibuat.** |

### 4.5 Urutan kerja, risiko, dan batasan

**Urutan kerja.**

1. Buat stack dengan `EnableNat=true` (bagian 2.4), pasang paket di tiap EC2 (2.5), lalu matikan NAT.
2. Tetapkan konfigurasi: ukuran jendela dan daftar skenario akhir (4.2).
3. Uji skrip simulator (`iot/sim/sensors.py`) dan generator serangan (`iot/sim/attacks.py`) terhadap broker sungguhan, pada volume kecil (bagian 4.2b).
4. Kumpulkan data uji kecil, periksa pelabelan secara manual pada beberapa sesi.
5. Kumpulkan dataset penuh, unggah ke S3.
6. Jalankan `iot_01` sampai `iot_04` di SageMaker.
7. Unduh hasil, isi angka ke bab 5.
8. Hentikan instance atau hapus stack (bagian 2.4, langkah 5).

**Risiko dan batasan yang perlu dinyatakan di paper.**

- Lalu lintas dibangkitkan oleh simulator, sehingga lebih seragam daripada perangkat fisik. Hasil tidak langsung berlaku untuk jaringan IoT nyata.
- Serangan dibuat oleh penulis. Detektor mungkin hanya belajar pola generator, bukan pola serangan sungguhan. Karena itu RQ3 dan pembanding anomali penting.
- Satu region, satu konfigurasi broker, dan satu jenis instance membatasi generalisasi.
- Kebocoran label lewat IP, client ID, atau jendela yang bertumpang tindih dicegah dengan aturan di bagian 4.1 dan 4.3.
## 5. Hasil

Bab ini hanya menyajikan hasil dalam bentuk tabel dan grafik. Cara memperoleh hasil dijelaskan di bab 4. Belum ada percobaan yang dijalankan, jadi semua nilai masih `[ISI]`. Angka hanya boleh berasal dari keluaran nyata notebook di SageMaker (`artifacts/`), dan tidak boleh diisi dari perkiraan.

Status alur offline (training lalu testing, bagian 4.3): notebook iot_01-iot_03 sudah dibuat dan tervalidasi sintaksnya, tetapi belum dijalankan karena dataset berlabel sungguhan dari EC2 belum ada. Tabel 1-3 di bawah dapat diisi dari ketiga notebook itu setelah pengambilan data (bagian 4.5). Tabel 4 butuh iot_04 (belum dibuat); Tabel 5 butuh iot_05 dan inferensi real-time di EC2-2 (belum dibuat).

### 5.1 Ringkasan dataset hasil pengambilan data

Sumber: `iot_01`, `iot_02`.

Kelas mengikuti daftar multikelas di bagian 4.2 (9 kelas: Normal + 8 jenis serangan). Target jumlah sesi ada di bagian 4.2a.

| Kelas | Jumlah sesi | Jumlah jendela atau aliran latih | Validasi | Uji |
|---|---|---|---|---|
| Normal | [ISI] | [ISI] | [ISI] | [ISI] |
| Brute Force | [ISI] | [ISI] | [ISI] | [ISI] |
| DoS | [ISI] | [ISI] | [ISI] | [ISI] |
| False Data Injection | [ISI] | [ISI] | [ISI] | [ISI] |
| Device Spoofing | [ISI] | [ISI] | [ISI] | [ISI] |
| Data Exfiltration | [ISI] | [ISI] | [ISI] | [ISI] |
| Replay Attack | [ISI] | [ISI] | [ISI] | [ISI] |
| Unauthorized Command | [ISI] | [ISI] | [ISI] | [ISI] |
| Anomalous messages (lain) | [ISI] | [ISI] | [ISI] | [ISI] |

Tabel 1. Komposisi dataset per kelas dan per partisi (multikelas). Daftar kelas mengikuti keputusan akhir di bagian 4.2; proporsi partisi mengikuti 4.2a.

### 5.2 Kinerja deteksi (RQ1)

Sumber: `iot_03`. Rata-rata beberapa seed dengan interval kepercayaan 95%. Dua skema label dievaluasi terpisah: multikelas (9 kelas) dan biner (Normal vs Serangan).

| Model | Skema | MCC | F1 makro | Presisi | Recall | Alarm palsu pada trafik normal |
|---|---|---|---|---|---|---|
| Random Forest | Multikelas | [ISI] | [ISI] | [ISI] | [ISI] | [ISI] |
| Random Forest | Biner | [ISI] | [ISI] | [ISI] | [ISI] | [ISI] |
| XGBoost | Multikelas | [ISI] | [ISI] | [ISI] | [ISI] | [ISI] |
| XGBoost | Biner | [ISI] | [ISI] | [ISI] | [ISI] | [ISI] |
| MLP (bila dipakai) | Multikelas | [ISI] | [ISI] | [ISI] | [ISI] | [ISI] |
| Deteksi anomali (hanya normal) | Biner | [ISI] | [ISI] | [ISI] | [ISI] | [ISI] |

Tabel 2. Kinerja deteksi tiap model pada data uji, multikelas dan biner.

Grafik yang disiapkan:
- Gambar 3. Matriks konfusi model terbaik.
- Gambar 4. Recall per kelas serangan untuk tiap model (batang berkelompok).

### 5.3 Pengaruh jenis fitur (RQ2)

Sumber: `iot_03`.

| Set fitur | MCC | F1 makro | Recall terendah antarkelas |
|---|---|---|---|
| Level aliran saja | [ISI] | [ISI] | [ISI] |
| Level MQTT saja | [ISI] | [ISI] | [ISI] |
| Gabungan | [ISI] | [ISI] | [ISI] |

Tabel 3. Kinerja menurut set fitur pada model yang sama.

Grafik yang disiapkan: Gambar 5. Sepuluh fitur terpenting (importance) pada model terbaik.

### 5.4 Generalisasi (RQ3)

Sumber: `iot_04`.

| Serangan yang ditahan dari data latih | Recall pada serangan itu | MCC keseluruhan |
|---|---|---|
| [ISI] | [ISI] | [ISI] |
| [ISI] | [ISI] | [ISI] |

Tabel 4. Hasil leave-one-attack-out.

| Skema pembagian | MCC | F1 makro |
|---|---|---|
| Acak per sesi | [ISI] | [ISI] |
| Pemisahan waktu (latih sesi awal, uji sesi akhir) | [ISI] | [ISI] |

Tabel 5. Perbandingan skema pembagian data.

### 5.5 Beban gateway (RQ4, bila dijalankan)

Sumber: `iot_05` dan pengukuran di EC2-2.

| Laju pesan (pesan per detik) | CPU tanpa IDS (%) | CPU dengan IDS (%) | Memori dengan IDS (MiB) | Latensi inferensi per jendela (ms) |
|---|---|---|---|---|
| [ISI] | [ISI] | [ISI] | [ISI] | [ISI] |
| [ISI] | [ISI] | [ISI] | [ISI] | [ISI] |

Tabel 6. Beban EC2-2 pada beberapa laju pesan. Mode kredit CPU yang dipakai dicatat di keterangan tabel.

Grafik yang disiapkan: Gambar 6. Penggunaan CPU dan latensi terhadap laju pesan.

## 6. Kesimpulan

Bab ini ditulis setelah bab 5 terisi dari hasil nyata. Kerangkanya mengikuti pertanyaan penelitian di bab 3, dan tiap kalimat harus didukung tabel atau grafik di bab 5.

- Kinerja deteksi (RQ1): [ISI]
- Jenis fitur yang paling berguna (RQ2): [ISI]
- Generalisasi ke serangan atau waktu yang tidak dilihat saat latih (RQ3): [ISI]
- Beban gateway (RQ4, bila dijalankan): [ISI]
- Batasan: hasil berasal dari trafik simulasi di satu testbed, sehingga tidak otomatis berlaku untuk jaringan IoT nyata (lihat bagian 4.5).
- Pekerjaan lanjutan: [ISI]

## Lampiran A. Pertanyaan terbuka

1. Tujuan akhir: paper tersendiri, atau bagian dari rangkaian paper federated (mis. tiap EC2 atau tiap gateway sebagai klien FL)? Ini menentukan apakah perlu beberapa gateway.
2. Daftar serangan pasti: apakah tiga kategori di diagram sudah cukup, atau ada serangan MQTT tertentu yang ingin ditambahkan?
3. Autentikasi di broker: pakai username/password saja, atau juga TLS dan sertifikat klien?
4. Region `ap-southeast-1` dan bucket `ssh-detection-features-232032302717` (prefix `iot/`) dipakai sebagai bawaan template. Konfirmasi, atau sebutkan bucket lain.
5. Lingkungan SageMaker: Studio atau Notebook Instance klasik.
6. Target volume data (jumlah sesi, durasi per sesi) belum ditentukan. Perlu diputuskan setelah uji kecil.
7. Lokasi IDS pada uji deteksi (4.3): di EC2-2 (gateway, sesuai diagram) atau di EC2-3. Rencana ini mengasumsikan EC2-2.
