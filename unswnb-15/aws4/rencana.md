# Rencana Testbed AWS untuk Paper 4 (folder `aws4`)

Dokumen ini menganalisis desain lingkungan pengujian online di AWS untuk Paper 4,
sebelum file CloudFormation (`.yaml`) dibuat. Tujuannya menyepakati jumlah EC2
attacker, peran tiap mesin, jenis trafik, dan alur data. Belum ada kode infrastruktur
yang dibuat; dokumen ini yang menentukan isinya.

Mengacu pada aturan kerja repo: seluruh komputasi berat (ekstraksi fitur, inferensi,
pelatihan ulang) dijalankan di SageMaker, bukan di laptop. EC2 di sini hanya untuk
membangkitkan dan menangkap trafik, lalu mengunggah hasil ke S3.

---

## 1. Apa yang sebenarnya diuji Paper 4

Paper 4 bukan tentang mendeteksi satu serangan tunggal. Intinya adaptasi model
ketika distribusi trafik berubah antarhari, di bawah keterbatasan label. Jadi yang
harus dihasilkan testbed adalah **beberapa sesi trafik yang distribusinya bergeser**,
bukan sekadar satu ledakan serangan.

Model memakai 9 fitur aliran (per `p01_data.py`):

```
duration  fwd_pkts  bwd_pkts  fwd_bytes  bwd_bytes  fwd_mean  bwd_mean  src_load  dst_load
```

Semua ini statistik tingkat aliran (jumlah/ukuran paket, durasi, laju byte dan paket).
Tidak ada fitur isi paket, tidak ada fitur khusus per protokol. Artinya:

- Yang membedakan "normal" dari "serangan" di mata model adalah **bentuk aliran**:
  banyak koneksi pendek, aliran satu arah, laju paket tinggi, ukuran paket seragam.
- Serangan yang menghasilkan pola aliran khas (flooding, port scan, brute force)
  akan terlihat jelas pada 9 fitur ini. Serangan yang menyusup dalam sedikit aliran
  (misalnya satu eksploit) hampir tidak tergambar pada fitur ini.
- **Pergeseran distribusi** bisa dibuat tanpa menambah attacker: cukup mengubah
  komposisi trafik antarsesi (hari 1 banyak normal, hari 2 campur scan, hari 3
  campur flooding, dan seterusnya).

Konsekuensi utama untuk pertanyaan Anda: **jumlah pergeseran distribusi antar-sesi
jauh lebih penting daripada jumlah mesin attacker.** Satu attacker yang menjalankan
beberapa jenis serangan secara bergiliran sudah dapat menghasilkan pergeseran yang
dibutuhkan model untuk diuji.

---

## 2. Analisis jumlah EC2 attacker

### 2.1 Berapa yang dibutuhkan secara metodologis

Untuk membuktikan klaim Paper 4 (diagnosis kegagalan adaptasi dan kelayakan
verifikasi), testbed perlu menghasilkan trafik dengan ciri berikut, bukan jumlah
mesin tertentu:

1. Beberapa sesi (meniru "hari") dengan proporsi serangan yang berbeda-beda.
2. Lebih dari satu jenis serangan, agar bentuk aliran bergeser antar-sesi.
3. Trafik normal yang cukup di setiap sesi, karena model butuh contoh normal untuk
   verifikasi (interval Wilson pada kelas normal).

Tidak satu pun dari ketiganya mensyaratkan banyak attacker. Semuanya bisa dari satu
mesin attacker yang menjalankan skrip berbeda pada waktu berbeda.

### 2.2 Kapan menambah attacker benar-benar berguna

Menambah mesin attacker baru berguna pada dua kondisi saja:

- **Serangan terdistribusi (DDoS) yang sumbernya harus banyak IP.** Pada 9 fitur
  aliran, DDoS dari banyak sumber menghasilkan banyak aliran pendek dari banyak IP.
  Tetapi ini bisa ditiru sebagian oleh satu mesin yang membuka banyak koneksi
  paralel (hping3, atau banyak proses). Beda IP sumber tidak termasuk 9 fitur, jadi
  nilainya kecil untuk model ini.
- **Throughput serangan melebihi kapasitas satu `t3`.** Baru relevan kalau Anda
  mengejar laju paket sangat tinggi. Untuk menghasilkan ciri aliran, laju moderat
  sudah cukup.

Kesimpulan: menambah attacker di atas 1-2 mesin **tidak menambah nilai ilmiah** untuk
9 fitur Paper 4, hanya menambah biaya dan kompleksitas, serta memperbesar risiko
kepatuhan (lihat Bagian 6).

### 2.3 Rekomendasi

| Pilihan | EC2 attacker | Untuk apa | Catatan |
|---|---|---|---|
| **A (disarankan)** | **1** | Semua jenis serangan bergiliran per sesi | Paling murah, cukup untuk klaim Paper 4 |
| B | 2 | Satu untuk brute-force/scan, satu untuk flooding paralel | Berguna hanya jika ingin dua sumber simultan |
| C | 3+ | Meniru DDoS multi-sumber | Nilai kecil untuk 9 fitur; biaya & risiko naik |

**Rekomendasi: Pilihan A (1 attacker).** Pergeseran distribusi dibuat lewat
**penjadwalan jenis serangan per sesi**, bukan lewat jumlah mesin. Jika reviewer
nanti meminta skenario multi-sumber, naik ke Pilihan B cukup dengan menambah satu
template EC2; VPC dan alur data tidak berubah.

---

## 3. Peran mesin (mengikuti pola NIDS-01 dan aws2)

Tiga peran, sama seperti testbed lama di repo (`unswnb-15/aws`, `aws2`):

| Peran | Jumlah | Tipe awal | Tugas |
|---|---|---|---|
| Attacker | 1 (Pilihan A) | `t3.medium` | Membangkitkan serangan terjadwal (scan, brute force, flooding) ke target |
| Target | 1 | `t3.medium` | Menjalankan layanan (SSH 22, HTTP 8080) dan menerima trafik normal + serangan |
| Capture/Analyzer | 1 | `t3.medium` | Menangkap paket di sisi target, mengubahnya jadi aliran, mengunggah CSV ke S3 |

Trafik **normal** dibangkitkan dari attacker (atau generator terpisah di dalam VPC)
ke target pada port layanan, meniru beban sah. Ini penting: model butuh banyak
contoh normal per sesi.

Komputasi fitur dan inferensi **tidak** dilakukan di Analyzer secara live. Analyzer
hanya menangkap paket dan mengekstrak aliran menjadi CSV. CSV diunggah ke S3, lalu
notebook SageMaker (folder `notebook4/sagemaker` atau notebook baru) yang menghitung
9 fitur, menjalankan model, dan mengisi angka untuk paper. Ini menjaga aturan repo
bahwa komputasi ada di SageMaker.

---

## 4. Topologi jaringan

Mengikuti pola NIDS-01 yang sudah dipakai (`aws/unsw-vpc.yaml`, `aws2/cloudformation/01-network.yaml`):

- Satu VPC khusus percobaan (mis. `10.6.0.0/16`), terpisah dari VPC lain.
- Subnet privat untuk Target dan Analyzer (tanpa IP publik).
- Attacker boleh di subnet publik, atau juga privat jika semua trafik internal.
- NAT Gateway hanya bila mesin privat perlu update paket atau SSM. NAT adalah
  penyumbang biaya terbesar; matikan saat idle.
- Akses kelola mesin lewat **SSM Session Manager**, bukan SSH publik (sudah jadi
  pola di template lama). Tidak ada key pair, tidak ada port SSH terbuka ke internet.
- Security group dibatasi: attacker hanya boleh menghubungi target di port layanan
  yang diuji; target dan analyzer hanya boleh keluar ke endpoint S3 regional.

**Seluruh trafik serangan tertahan di dalam VPC percobaan. Tidak ada serangan yang
keluar ke internet.** Ini syarat kepatuhan sekaligus menjaga eksperimen terkendali.

---

## 5. Skenario sesi (sumber pergeseran distribusi)

Rancangan awal, meniru struktur "beberapa hari" Paper 4. Angka pasti ditetapkan saat
menulis skrip:

| Sesi | Komposisi trafik | Tujuan uji |
|---|---|---|
| S1 | 100% normal | Acuan, kalibrasi pemantau CUSUM |
| S2 | Normal + port scan ringan | Pergeseran kecil |
| S3 | Normal + brute force SSH | Jenis serangan baru |
| S4 | Normal + flooding (SYN/HTTP) | Pergeseran besar, uji recall |
| S5 | Normal + campuran S2-S4 | Uji adaptasi berulang |

Satu attacker menjalankan skrip yang berbeda per sesi. Pergeseran distribusi datang
dari perubahan komposisi ini, bukan dari jumlah mesin. Jeda label (ciri khas Paper 4)
ditiru dengan menunda ketersediaan label tiap sesi, persis seperti mekanisme 250
aliran di eksperimen offline.

---

## 6. Kepatuhan dan keamanan (wajib dibaca sebelum deploy)

- Pengujian hanya pada resource milik akun sendiri, di dalam VPC tertutup. Ini sesuai
  kebijakan AWS tentang pengujian keamanan.
- **Serangan volumetrik (flooding) berintensitas tinggi dapat tergolong simulasi DoS
  dan punya aturan khusus AWS.** Untuk testbed internal VPC, batasi laju agar tetap
  di bawah ambang, atau ajukan sesuai prosedur AWS bila perlu intensitas tinggi.
  Rencana ini memakai intensitas rendah-sedang yang cukup untuk membentuk ciri aliran.
- Semua trafik serangan internal VPC; tidak ada target pihak ketiga; tidak ada IP
  publik korban.
- Password list untuk brute force hanya berisi kata umum dan **tidak memuat password
  benar** milik target (pola ini sudah dipakai di `nids01-06-attacker.yaml`).
- Pasang AWS Budgets alert sebelum mulai. Hapus stack (`delete-stack`) setelah selesai
  agar biaya nol. Periksa tidak ada Elastic IP atau NAT yang tertinggal.

---

## 7. Perkiraan biaya (indikatif, ap-southeast-1)

Mengacu pada `aws/cost-estimate.md` yang sudah ada:

| Skenario | Perkiraan |
|---|---|
| 3 EC2 + NAT, uji singkat beberapa jam | ~$1-5 |
| 5 sesi dijadwalkan dalam 1-2 hari (NAT dimatikan saat idle) | ~$5-10 |
| Menyala kontinu beberapa hari | $13-33 (NAT mendominasi) |

Pilihan A (1 attacker) menjaga biaya di ujung bawah. Menambah attacker menambah biaya
EC2 per jam tanpa menambah nilai ilmiah untuk 9 fitur.

---

## 8. Rencana isi folder `aws4` (dibuat setelah disetujui)

```
aws4/
  rencana.md                 <- dokumen ini
  cloudformation/
    01-network.yaml          VPC, subnet, (NAT opsional), security group
    02-roles.yaml            IAM role + instance profile (SSM + S3 terbatas)
    03-attacker.yaml         1 EC2 attacker + bootstrap alat serangan
    04-target.yaml           1 EC2 target (SSH + HTTP) + bootstrap layanan
    05-analyzer.yaml         1 EC2 capture + ekstraksi aliran ke CSV
  scripts/
    session_normal.sh        trafik normal
    session_scan.sh          port scan
    session_bruteforce.sh    brute force SSH (tanpa password benar)
    session_flood.sh         flooding intensitas terbatas
    capture_target.sh        tcpdump di target
    extract_flows.py         pcap -> CSV 7 fitur dasar (3 fitur load dihitung di SageMaker)
    upload_to_s3.sh          unggah CSV sesi ke s3://.../paper4/aws/
  runbook.md                 urutan deploy, jalankan sesi, hentikan, hapus stack
```

Catatan: `extract_flows.py` hanya menghasilkan kolom mentah (durasi, jumlah/ukuran
paket per arah). Perhitungan `src_load` dan `dst_load` serta penyelarasan 9 fitur
dilakukan di SageMaker memakai kode `p01_data.py` yang sama, agar konsisten dengan
hasil offline.

---

## 9. Keputusan yang sudah disepakati

1. **Jumlah attacker: Pilihan A (1 attacker).** Pergeseran distribusi dibuat lewat
   penjadwalan jenis serangan per sesi, bukan jumlah mesin.
2. **Region: `ap-southeast-1`** (tetap, seperti testbed lama).
3. **NAT dipakai untuk instalasi paket saja.** Saat sesi pengujian berjalan, seluruh
   trafik attacker ke target memakai **IP privat** di dalam VPC. NAT boleh dimatikan
   (hapus route atau stack NAT) setelah instalasi selesai untuk menekan biaya.
4. Ketiga mesin berada di **subnet privat**, tanpa IP publik, dikelola lewat SSM.
5. Port layanan target: SSH 22 + HTTP 8080 (mengikuti testbed lama).
6. Bucket S3 tujuan CSV: `ssh-detection-features-232032302717`, prefix `paper4/aws/`.

### Konsekuensi desain "testing via IP privat"

- Attacker dan target berada di subnet privat yang sama. Attacker menyerang target
  memakai **IP privat** target (mis. `10.6.x.x`), bukan DNS publik atau IP publik.
- NAT hanya di route tabel privat untuk `0.0.0.0/0`, dipakai `yum install`, `pip`,
  dan clone alat saat bootstrap. Trafik antar-mesin VPC tidak melewati NAT.
- Alat serangan dan layanan target dipasang saat bootstrap (user data) selagi NAT
  aktif. Jadi walau NAT dimatikan sebelum sesi, semua alat sudah terpasang.
- Analyzer menangkap paket di target melalui IP privat dan mengunggah CSV ke S3.
  Unggahan S3 memakai jalur NAT atau VPC endpoint; jika NAT dimatikan saat sesi,
  tambahkan VPC Gateway Endpoint untuk S3 (gratis) agar unggahan tetap jalan.

## 9b. Pelajaran dari testbed sebelumnya

Repo sudah punya testbed AWS untuk paper konferensi SSH di `../../aws`
(`DEPLOY_GUIDE.md`, `ssm_*.json`, `flow_extractor.py`). Pelajaran yang dipakai di `aws4`:

- **Perintah lewat SSM document JSON**, bukan menempel skrip panjang ke `send-command`.
  Lihat `aws4/ssm/*.json`. Lebih mudah diulang dan diaudit.
- **Pasang alat sebagai langkah SSM tersendiri** (`ssm/install_tools.json`) sebagai jaring
  pengaman bila bootstrap user data gagal. Testbed lama memisahkan `ssm_install_hping.json`.
- **Unggah skrip ke S3 lalu tarik di mesin**, bukan salin-tempel di sesi SSM.
- **Satuan fitur sudah terbukti konsisten**: `aws/flow_extractor.py` dan
  `aws/unsw_extract_infer.py` sepakat duration mikrodetik dan laju per detik.
  `aws4/scripts/extract_flows.py` mengikuti pola yang sama.
- **Semua dapat dijalankan dari localhost** memakai AWS CLI + SSM tanpa SSH. Runbook
  PowerShell ada di `runbook-powershell.md`.
- **Traffic Mirroring** (dipakai testbed lama) adalah alternatif memindah pcap manual.
  Belum dipakai di `aws4` demi kesederhanaan; bisa ditambah bila capture di target
  dianggap mengganggu beban target.

## 10. Struktur folder yang dibangun

```
aws4/
  rencana.md
  cloudformation/
    01-network.yaml     VPC 10.6.0.0/16, subnet privat+publik, NAT, S3 endpoint, SG, IAM
    02-attacker.yaml    1 EC2 attacker (privat) + alat serangan
    03-target.yaml      1 EC2 target (privat) + SSH 22 + HTTP 8080
    04-analyzer.yaml    1 EC2 capture + ekstraksi aliran ke CSV
  scripts/
    session_normal.sh
    session_scan.sh
    session_bruteforce.sh
    session_flood.sh
    capture_target.sh
    extract_flows.py
    upload_to_s3.sh
  ssm/                        SSM document JSON per sesi
  run_session.ps1             orkestrator satu sesi (pola terbukti)
  collect_results.ps1         pindah pcap, ekstrak CSV, unggah S3
  runbook.md
  runbook-powershell.md
```

---

## 11. Kendala percobaan pertama dan perbaikan

Percobaan deploy pertama (29 Des 2026) berhasil mendirikan VPC + 3 EC2 dan membuktikan
trafik attacker->target terlihat di tcpdump target (30 paket tertangkap pada uji
diagnostik), tetapi satu pcap sesi penuh belum tersimpan. Kendala dan perbaikannya:

1. **`hydra` dan `hping3` tidak ada di repo Amazon Linux 2023** (`No match for
   argument`). Bootstrap sempat menulis "READY" padahal `dnf install` gagal diam-diam.
   Perbaikan yang dipakai:
   - SYN flood: pakai **nping** (sudah ikut bersama nmap di `/usr/bin/nping`), persis
     pola testbed konferensi lama `aws/ssm_syn_flood.json`. Terbukti ada.
   - Brute force SSH: pakai **skrip Python socket ke port 22** (`/opt/attack/ssh_probe.py`,
     ditulis `Install-SshProbe` di `run_session.ps1`) yang membuka banyak koneksi SSH
     gagal. Untuk 9 fitur aliran, yang penting pola banyak koneksi SSH pendek gagal,
     bukan alat hydranya. Status: masuk akal, perlu satu kali verifikasi di pcap.
   - Bootstrap harus memverifikasi tiap alat dan menulis daftar yang gagal, bukan
     sekadar "READY".

2. **tcpdump di background dalam dokumen SSM tidak andal.** Tanpa redirect, dokumen SSM
   terblokir menunggu tcpdump. Dengan filter yang di-escape (`\"tcp port 22\"`), filter
   rusak dan 0 paket tertangkap. **Pola terbukti** (dipakai di `run_session.ps1`):
   `sudo timeout N tcpdump -ni ens5 -w out.pcap tcp port 8080 or tcp port 22 >log 2>&1 &`
   lalu `sleep 3; pgrep -a tcpdump`. Filter tanpa escape, stdout ke file, proses lepas.

3. **Sinkronisasi capture (target) dan trafik (attacker) rawan timing.** Beberapa pcap
   jadi 24 byte (kosong). **Perbaikan:** orkestrator `Invoke-Paper4Session` menjalankan
   urutan start capture -> konfirmasi PID tcpdump -> baru kirim trafik, dengan durasi
   capture 40 detik lebih panjang dari trafik, lalu memverifikasi jumlah paket dan
   berhenti bila 0.

4. **Trafik harus dari attacker, bukan loopback target.** curl dari target sendiri
   memberi HTTP 200 tanpa paket di `ens5` sehingga menyesatkan. Trafik uji selalu dari
   instance attacker ke IP privat target, diverifikasi dengan hitungan paket (bukan
   kode HTTP). Diterapkan di `Get-TrafficCommands`.

5. **Quoting AWS CLI di PowerShell.** Inline `$var` dan quote bersarang merusak parsing
   `--parameters`. **Pola andal** (dipakai `Send-SSM`): tulis daftar perintah sebagai
   JSON ke file lalu `--parameters file://`, baca hasil dengan `--output json`.

6. **Urutan penghapusan stack (KRITIS).** Pada percobaan pertama, perintah hapus
   dijalankan sebagai loop `delete-stack` + `wait` gabungan yang sempat terputus,
   sehingga satu EC2 belum tuntas terhapus ketika perintah hapus stack network sudah
   dikirim. Stack network (VPC/NAT) tidak bisa dihapus selama masih ada EC2 hidup,
   akibatnya NAT dan Elastic IP tertahan dan harus dihapus manual lewat konsol AWS.
   **Perbaikan:** `destroy.ps1` menghapus 3 EC2 dulu, menunggu TIAP stack benar-benar
   `DELETE_COMPLETE` satu per satu, memverifikasi tidak ada EC2 tersisa, BARU menghapus
   network, lalu memeriksa sisa EIP/NAT. Skrip berhenti dengan peringatan bila ada
   tahap yang gagal, jadi network tidak pernah dihapus saat EC2 masih ada. Deploy juga
   dibakukan lewat `deploy.ps1` (network dulu karena EC2 meng-Import nilainya).

**Cara pakai (deploy, jalankan sesi, hapus):**

```powershell
cd unswnb-15/aws4
.\deploy.ps1                              # network dulu, lalu 3 EC2
. .\run_session.ps1
Set-Testbed
Install-SshProbe
Invoke-Paper4Session -Name S1_normal -Kind normal -Seconds 150
Invoke-Paper4Session -Name S2_scan   -Kind scan   -Seconds 180
Invoke-Paper4Session -Name S3_brute  -Kind brute  -Seconds 180
Invoke-Paper4Session -Name S4_flood  -Kind flood  -Seconds 150
. .\collect_results.ps1
Publish-Scripts
Collect-Session -Name S1_normal -Label 0
Collect-Session -Name S2_scan   -Label 1
Collect-Session -Name S3_brute  -Label 1
Collect-Session -Name S4_flood  -Label 1
Upload-Csv
.\destroy.ps1                             # URUTAN AMAN: EC2 dulu, verifikasi, baru network
```

Saran: setelah deploy, jalankan **S1 dulu sampai pcap terverifikasi berisi paket**
sebelum lanjut S2-S4, agar tidak boros waktu saat stack menyala. Selalu akhiri dengan
`destroy.ps1` dan pastikan laporannya menunjukkan 0 Elastic IP dan 0 NAT.


---

## 12. Analisis skala data: berapa aliran yang dibutuhkan tiap sesi

Setelah membaca ulang kode kebijakan (`p19_r3_policy.py`, `p15_stage2.py`), muncul
kendala desain yang menentukan strategi sesi AWS. Kebijakan P1/P2/P3 TIDAK bisa jalan
pada sesi kecil. Alasannya dari kode:

- `limit = len(y) * pct // 100`. Pada kuota 1%, sesi 500 aliran hanya memberi 5 label.
  Satu permintaan verifikasi saja butuh puluhan label. Jadi sesi kecil langsung buntu.
- Verifikasi butuh `n0 = ceil(1.96^2 (1-fpr)/fpr)` contoh normal (~173 pada fpr 10%)
  dan `n1` serangan. Tanpa itu, tiap kandidat gagal di tahap cakupan, bukan karena
  kebijakannya, melainkan karena datanya kurang.
- `ids = arange(t-1000, t)`: tiap titik pemicu menarik dari jendela 1000 aliran
  sebelumnya. Sesi harus jauh lebih besar dari 1000 aliran.
- Eksperimen offline memakai **18.000 aliran per hari**. Itu skala acuannya.

Konsekuensi: sesi 150 detik dengan curl tiap 0,3 detik (~500 aliran) JAUH terlalu
kecil. Inilah sebab lain kenapa percobaan kemarin tidak akan mengisi Tabel 10 meski
capture berhasil.

### Pilihan strategi (perlu keputusan)

1. **Sesi besar dan padat (disarankan untuk mengisi tabel apa adanya).** Bangkitkan
   ribuan aliran per sesi: banyak koneksi HTTP paralel (mis. `ab -n 20000 -c 50`),
   port scan rentang penuh (ribuan aliran pendek), dan ssh_probe ratusan koneksi.
   Target realistis beberapa ribu aliran per sesi, bukan 18.000, lalu kuota dan ambang
   `n0/n1` disesuaikan di notebook agar proporsional dengan ukuran sesi.

2. **Gabungkan trafik AWS sebagai "hari tambahan" ke cache offline.** Perlakukan sesi
   AWS sebagai sumber uji nyata yang ditambahkan ke panel 7 hari yang sudah ada, bukan
   menggantikannya. P1/P2/P3 tetap jalan pada skala penuh, dan kontribusi AWS adalah
   menunjukkan perilaku pada trafik yang benar-benar dikumpulkan sendiri. Ini paling
   jujur secara metodologis dan paling mungkin menghasilkan angka yang bermakna.

3. **Ubah klaim tabel AWS menjadi deskriptif, bukan P1/P2/P3 penuh.** Laporkan ciri
   aliran per sesi (jumlah, proporsi serangan, AUC model dasar pada trafik nyata) dan
   latensi inferensi, tanpa memaksakan simulasi kebijakan berkuota. Tabel 9 (model
   dasar) realistis; Tabel 10 (kebijakan) diganti deskripsi.

### Catatan kolom latensi (Tabel 9 dan 11)

Desain memproses fitur dan model di SageMaker SETELAH sesi (pemutaran ulang), bukan
live di jalur deteksi. Jadi latensi "ujung ke ujung" tidak terukur dari desain ini.
Lampiran A.2 `paper4.md` sudah mengizinkan NA untuk kolom ini. Latensi inferensi murni
(fitur tersedia -> keputusan) tetap bisa diukur di SageMaker dan sah untuk Tabel 9.

### Rekomendasi

Opsi 2 untuk Tabel 10 (jalankan P1/P2/P3 pada skala penuh dengan AWS sebagai hari uji
nyata) ditambah opsi deskriptif untuk Tabel 9 (kinerja model dasar + latensi inferensi
pada trafik AWS). Ini menghasilkan angka yang sahih tanpa mengarang, dan jujur soal
kolom yang NA. Notebook adaptor SageMaker akan dibangun untuk pola ini.

---

## 13. Server target web (pembaruan): Nginx + FastAPI + log ground truth

Agar hasil pengujian dapat dilaporkan sebagai hasil serangan nyata, target bukan lagi
sekadar halaman statis. Komponen yang dipasang (`03-target.yaml`, `app/server.py`):

| Komponen | Status | Kegunaan |
|---|---|---|
| Nginx (port 8080) | Wajib, terpasang | Reverse proxy, access log, layanan trafik normal |
| FastAPI/uvicorn (port 8000) | Tinggi, terpasang (systemd) | Variasi transaksi aplikasi |
| SQLite | Opsional, terpasang | Data sintetis (files, events) |
| Login/logout | Tinggi, terpasang | Variasi autentikasi; login gagal beruntun = brute force |
| Upload/download | Tinggi, terpasang | Variasi volume; unggahan sangat besar = anomali |
| Dashboard | Opsional, terpasang | Demonstrasi |
| Traffic capture | Wajib | tcpdump di target (lewat SSM), sudah terbukti |
| Access log | Wajib | Nginx access log aktif |
| Application log | Tinggi, terpasang | `application.jsonl` berlabel ground truth per permintaan |
| Sinkronisasi waktu | Wajib, terpasang | chrony aktif, makestep saat boot |
| Monitoring resource | Tinggi, terpasang | `monitor_resource.sh` CPU/RAM untuk Tabel 11 |

Alur label: jenis sesi menetapkan label aliran (appnormal -> benign; appbrute/scan/
flood -> attack), lalu application log memverifikasi (jumlah login gagal, unggahan
besar, dll). deploy.ps1 mengunggah `app/` ke S3 sebelum stack target; bootstrap target
menariknya. Skrip sesi aplikasi: `session_appnormal.sh`, `session_appbrute.sh`.

---

## 14. Komponen attacker (pembaruan)

| Komponen | Status | Lokasi |
|---|---|---|
| Python 3 | Terpasang | bootstrap `02-attacker.yaml` |
| HTTP client (curl) | Terpasang | bawaan AMI |
| Normal traffic generator | Terpasang | `scripts/session_appnormal.sh` |
| Labeled traffic replay | Kerangka (opsional) | `attacker/replay_labeled.sh` |
| Session controller | Utama di localhost (`run_session.ps1`); wrapper di attacker | `attacker/run_session_local.sh` |
| Ground truth logger | Terpasang | `attacker/log_session.sh` -> `manifest.jsonl` |
| Chrony | Terpasang | bootstrap, `chronyc makestep` |
| Resource monitor | Terpasang | `attacker/monitor_resource.sh` (CPU/RAM/jaringan) |
| AWS CLI | Terpasang | bawaan AMI |
| SSM Agent | Terpasang | bawaan AMI + IAM role |
| Automatic timeout keras | Terpasang | systemd timer `paper4guard.timer` -> `guard_timeout.sh` |
| Experiment dashboard | Dilewati (opsional) | — |

Ground truth dua sisi: attacker mencatat APA yang dikirim (`manifest.jsonl`), target
mencatat APA yang diterima (`application.jsonl`). chrony menyinkronkan waktu agar
korelasi keduanya sahih. Alat serangan: nmap (scan), nping (SYN flood, pengganti
hping3), ssh_probe (brute SSH, pengganti hydra), curl (brute login aplikasi).
deploy.ps1 mengunggah `app/`, `scripts/`, dan `attacker/` ke S3 sebelum stack dibuat.

---

## 15. Pilihan A: ekstraksi di SageMaker, analyzer dicadangkan

Uji end-to-end pertama berhasil membuktikan rantai (web target -> trafik nyata ->
capture -> fitur -> ground truth korelasi application log: 4.062 attack / 1.396 benign
dari 5.458 aliran). Tetapi muncul tiga kendala yang membuat data hilang:

1. **pip nfstream merusak AWS CLI di EC2** (dateutil hilang), sehingga `aws s3 cp`
   di analyzer gagal dan data tidak persisten.
2. **Analyzer jadi mubazir**: ekstraksi terpaksa di target, analyzer menganggur.
3. **Data E2E hilang** saat destroy karena belum sempat terunggah ke S3. Set-Content
   -Encoding utf8 juga menambah BOM yang ditolak AWS CLI (pakai UTF8Encoding($false)).

**Keputusan (Pilihan A):**
- EC2 TIDAK mengekstrak. Target hanya mengunggah **pcap mentah + application log** ke S3.
- Ekstraksi 9 fitur + korelasi ground truth + model P1/P2/P3 dilakukan **di SageMaker**
  (notebook 11 sel 2), sesuai aturan repo. NFStream dipasang di kernel SageMaker, bukan
  di EC2, sehingga tidak merusak AWS CLI.
- `collect_results.ps1`: `Save-Session` unggah + **verifikasi objek S3** (head-object,
  ukuran > 0); `Assert-Saved` memastikan semua data selamat SEBELUM `destroy.ps1`.
- Instans analyzer dicadangkan (tidak memproses). Deskripsi Lampiran A.1 paper4.md
  disesuaikan. Pilihan B (analyzer mengekstrak via virtualenv terpisah) dicoba nanti
  setelah Pilihan A terbukti mengisi Tabel 9/10/11.

**Alur mengisi Tabel 9/10/11:**
deploy.ps1 -> jalankan sesi (padat, 5 benih) -> Save-Session tiap sesi + Save-Logs ->
Assert-Saved (harus TRUE) -> destroy.ps1 -> SageMaker: notebook 01 lalu notebook 11
(tarik pcap dari S3, ekstrak, korelasi ground truth, jalankan model) -> tabel9.csv,
tabel10.csv -> isi paper4.md.

---

## 16. Dua skema pengujian (Skema 1 dan Skema 2)

Pengujian online AWS dibagi dua skema, selaras Subbab 4.2 paper4.md. Model dasar (15:
LR/RF/XGB x 5 seed) dilatih di SageMaker dari CIC+UNSW (tanpa data AWS), lalu diuji
pada trafik AWS nyata.

| Skema | Serangan | Selaras data latih? | Skrip | Pelabelan ground truth |
|---|---|---|---|---|
| 1 | Brute force SSH (port 22) | Ya (CIC SSH-Bruteforce) | `scripts/session_bruteforce.sh` (ssh_probe, bukan hydra) | `build_ground_truth.py --from-manifest --attack-kinds bruteforce` |
| 2 | Port scan + SYN flood | Tidak (jenis baru) | `scripts/session_scan.sh`, `scripts/session_flood.sh` | `build_ground_truth.py --from-manifest --attack-kinds scan,flood` |

Tujuan: Skema 1 menguji deteksi saat serangan dikenal (harap recall tinggi -> kebijakan
P1/P2/P3 jalan -> isi Tabel 6). Skema 2 menguji saat serangan baru (lihat seberapa
turun -> isi Tabel 7). Kontras keduanya adalah temуan paper.

### Perubahan skrip untuk skema

- `session_bruteforce.sh`: diganti dari hydra (tak ada di AL2023) ke `ssh_probe.py`,
  menyerang port 22 berulang selama durasi. Ini Skema 1.
- `attacker/run_skema.sh`: orkestrator baru. `run_skema.sh 1 <ip> <sid> <dn> <da>` untuk
  Skema 1; `run_skema.sh 2 <ip> <sid> <dn> <ds> <df>` untuk Skema 2. Mencatat manifest
  begin/end tiap segmen (normal/bruteforce/scan/flood).
- `build_ground_truth.py`: dua mode. `--applog` untuk serangan HTTP (lama). `--from-manifest`
  (baru) untuk serangan non-HTTP (SSH brute, scan, flood): jendela attack dari pasangan
  begin/end manifest attacker, dicocokkan ke `flow_start_epoch` aliran. chrony menjaga
  jam sinkron. Teruji: sesi brute 80-200 dtk -> aliran 78-202 ditandai attack, normal benign.

### Catatan jujur sebelum eksekusi

Sesi S1 lama (brute HTTP) menghasilkan recall 0 karena bentuk aliran HTTP berbeda dari
data latih. Skema 1 memakai brute SSH agar lebih selaras, tetapi ekstraksi fitur dari
trafik SSH nyata AWS tetap bisa berbeda dari fitur CIC (beda alat ekstraksi, beda
jaringan). Jadi recall tinggi belum dijamin; recall rendah pun temuan sah (batas
transfer). Yang penting: label ground truth sahih sehingga Tabel 6/7 dapat diisi apa
adanya setelah sesi dijalankan.
