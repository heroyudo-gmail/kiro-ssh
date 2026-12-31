# Alur adaptor evaluasi daring AWS (notebook 11)

`11_aws_online.ipynb` mengubah PCAP sesi trafik AWS (hasil folder `aws4`) menjadi angka
untuk **Tabel 9** dan **Tabel 10** Paper 4. Dijalankan di SageMaker, bukan localhost.

**Lokasi notebook:** `notebook4/sagemaker/11_aws_online.ipynb` (satu folder dengan
notebook 01-10 agar `run_p4/` konsisten). Dokumen protokol pengukuran ada di
`aws4/protokol_pengukuran.md` dan templat lembar di `aws4/sesi_template.csv`.

## Prasyarat

1. Notebook `sagemaker/01_lingkungan_dan_data.ipynb` sudah dijalankan di lingkungan
   yang sama, sehingga `run_p4/src/` (p01..p26) dan `run_p4/out_p3/c14.npz` tersedia.
   Notebook 11 memakai ulang kode dan cache sumber itu.
2. Sesi AWS sudah dijalankan lewat `aws4` dan CSV sesi sudah ada di
   `s3://ssh-detection-features-232032302717/paper4/aws/`.

## Server target (arsitektur web)

Target menjalankan Nginx (port 8080) sebagai reverse proxy ke FastAPI/uvicorn (port
8000), dengan SQLite, endpoint login/logout, upload/download, dan dashboard. Lihat
`aws4/app/server.py`. Tiap permintaan dicatat ke `/opt/app/logs/application.jsonl`
dengan label ground truth (benign/attack) berdasarkan perilaku: login gagal beruntun
dari satu IP (brute force), unggahan sangat besar (anomali volume), dan seterusnya.

## Ground truth dari application log (proses)

Label aliran dibentuk oleh `aws4/app/build_ground_truth.py`, bukan tebakan jadwal:

1. `extract_flows.py` menulis `flow_start_epoch` (waktu mulai tiap aliran) di CSV.
2. Application log target (`application.jsonl`) menandai tiap request benign/attack
   dari perilaku (login gagal beruntun = brute force, unggahan besar = anomali).
3. `build_ground_truth.py` membentuk jendela waktu attack dari application log, lalu
   menandai aliran yang waktunya jatuh di jendela itu sebagai attack. Kolom `label`
   CSV diganti hasil korelasi ini (`label_source=application_log_correlation`).
4. Manifest attacker (`manifest.jsonl`) memverifikasi rentang tiap sesi. chrony
   menyinkronkan waktu agar korelasi lintas mesin sahih.

## Penyesuaian pemicu CUSUM untuk data daring

`replay()` (p19) mengambil label dari jendela `arange(t-1000, t)` tiap pemicu, dan
mensyaratkan jendela antar-pemicu tak tumpang tindih serta ada 1000 aliran riwayat.
Pada data CSE-CIC-IDS2018 (18.000 aliran/hari) syarat ini selalu terpenuhi. Pada sesi
AWS yang lebih padat dan berfluktuasi, pemantau CUSUM bisa menghasilkan pemicu yang
terlalu dekat atau terlalu awal, sehingga `replay()` gagal pada assertion internal.

Notebook 11 sel kebijakan menyaring pemicu sebelum memanggil `replay()`: hanya pemicu
dengan `t >= 1000` dan jarak antar-pemicu `>= 1000 + DELAY` yang dipakai. Penyaringan
ini tidak mengubah logika kebijakan maupun kode p19; ia hanya membuang pemicu yang
melanggar prasyarat, yang di eksperimen offline memang tak pernah muncul. Catat hal ini
sebagai perbedaan lingkungan daring saat menulis paper.

## Pemrosesan dua skema di notebook 11

Notebook 11 kini memproses dua pcap sekaligus dan memisahkan hasil per skema:

- Sel 2: ekstraksi `SK1.pcap` dan `SK2.pcap` -> CSV 9 fitur (di SageMaker).
- Sel 2b: pelabelan `--from-manifest`. Pemetaan `KINDS = {'SK1':'bruteforce', 'SK2':'scan,flood'}`
  menentukan jenis serangan tiap sesi; jendela waktu dari manifest attacker dicocokkan
  ke `flow_start_epoch`.
- Sel 6: jalankan P1/P2/P3 (kolom `session` membedakan SK1 vs SK2).
- Sel 7: ringkas `SK1 -> tabel6.csv` (Tabel 6, Skema 1) dan `SK2 -> tabel7.csv` (Tabel 7,
  Skema 2), lengkap dengan penghematan P3 vs P2 per skema.
- Sel 8: unggah `tabel9.csv`, `tabel6.csv`, `tabel7.csv` ke S3 hasil.

Notebook 11 sel 2b menjalankan proses ini otomatis setelah mengunduh log dari S3.
Jadi label `y` yang masuk ke Tabel 9/10 berasal dari bukti perilaku nyata di server,
dan hasil dapat dilaporkan sebagai hasil serangan nyata. Uji unit korelasi sudah
dilakukan di localhost (request attack detik 50-55 -> aliran index 49-56 dengan pad 1s).

## Strategi (opsi 2+3 di aws4/rencana.md)

- Sesi AWS diperlakukan sebagai **hari uji nyata**, memakai konvensi `(x, y, end)` yang
  sama seperti hari CSE-CIC-IDS2018. Model dasar tetap dilatih dari sumber 14 Feb.
- **Tabel 9:** kinerja model dasar (MCC0, recall, FPR) + latensi inferensi murni pada
  trafik AWS. Ini sah karena mengukur fitur-tersedia sampai keputusan.
- **Tabel 10:** kebijakan P1/P2/P3 dengan logika identik `p19_r3_policy.py`. Hanya
  dijalankan untuk sesi yang cukup besar (>=1200 aliran, >=20 serangan, >=50 normal);
  sesi kecil dilewati dengan pesan, bukan diisi angka palsu.
- **Latensi ujung ke ujung = NA.** Pemrosesan pasca-sesi (pemutaran ulang), bukan live.
  Sesuai izin di README.md dan Lampiran A.2 paper4.md.

## Keluaran

- `run_p4/tabel9.csv` : baris static per (sesi, model, benih).
- `run_p4/tabel10.csv`: ringkasan kebijakan per (kuota, P1/P2/P3) + penghematan P3 vs P2.
- `run_p4/tabel10_raw.csv`: baris mentah per (sesi, model, benih, kuota).
- Semua diunggah ke `s3://.../paper4/aws/hasil/`.

## Mengisi paper

Unduh `tabel9.csv` dan `tabel10.csv` dari S3 ke localhost, lalu isikan ke Tabel 9 dan
Tabel 10 di `paper4.md` Lampiran A. Kolom yang tidak terukur dibiarkan kosong; kolom
latensi ujung ke ujung dan throughput live ditulis `NA`. Jangan menggabungkan hasil
pemutaran ulang dengan klaim serangan langsung.

## Batasan yang harus ditulis jujur di paper

- Hasil berasal dari pemutaran ulang di SageMaker, bukan deteksi live.
- Satu sumber trafik (satu attacker); kesimpulan terbatas pada skenario sumber tunggal.
- Serangan dibangkitkan sendiri, bukan serangan nyata dari internet.
- Bila sesi tidak mencapai skala yang cukup, Tabel 10 dilaporkan apa adanya (sebagian
  kebijakan mungkin selalu "stop"/buntu), dan itu temuan yang sah, bukan kegagalan.
