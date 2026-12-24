# Alur eksperimen Paper 5 di SageMaker

Eksperimen ini menguji seberapa baik model deteksi intrusi yang dilatih pada satu tahun mengenali serangan pada tahun lain, membandingkan strategi adaptasi & pembobotan domain (`B0`–`B6`), kontrol penghapusan fitur (`A0`–`A5`), serta diagnosis transisi keputusan per ID aliran **EC-SHAP** yang menghasilkan seluruh Tabel 2–6 dan gambar pada `paper5.md`.

**Jalankan notebook 01 sampai 16 secara berurutan, satu per satu.** Gunakan *Run All* di setiap notebook dan tunggu sampai muncul pesan `Tahap NN selesai`. Semua notebook memakai direktori kerja yang sama (`run4/`). Setiap notebook mengecek penanda `run4/stage` secara otomatis dan akan menolak berjalan bila tahap sebelumnya belum selesai. Kode Python sudah berada di dalam notebook.

| No | Notebook SageMaker | Setara di `localhost/` | Mengisi `paper5.md` | Checkpoint |
|---:|---|---|---|---|
| 01 | [01_lingkungan.ipynb](01_lingkungan.ipynb) | — | Cek versi, ekstrak `localhost.zip`, unduh data | Per objek S3 |
| 02 | [02_preprocessing.ipynb](02_preprocessing.ipynb) | `p01_prepare.py` | Skema 76 fitur, sampling seed `2404` | Per CSV |
| 03 | [03_panel.ipynb](03_panel.ipynb) | `p01_prepare.py` | **Tabel 2** (5 panel `17train`–`19test`) | Per panel |
| 04 | [04_eksperimen_17_18.ipynb](04_eksperimen_17_18.ipynb) | `p02_experiment.py` | Transfer `17→18` + `19test`, B0–B5, F1–F5, TreeSHAP | Per seed |
| 05 | [05_eksperimen_18_17.ipynb](05_eksperimen_18_17.ipynb) | `p02_experiment.py` | Transfer `18→17` + `19test`, **Tabel 3** (data atribusi) | Per seed |
| 06 | [06_laporan.ipynb](06_laporan.ipynb) | `p03_report.py` | Gabungan `metrics.csv` (480 baris), `attr.csv`, `local.csv`, `paired.csv` | Per notebook |
| 07 | [07_audit.ipynb](07_audit.ipynb) | `p04_audit.py` | Audit 16 Feb (`audit_metadata.csv`, `audit_scores.csv`, `audit_b4.csv`) | Per hari & seed |
| 08 | [08_penghapusan_fitur.ipynb](08_penghapusan_fitur.ipynb) | `p04_audit.py` | Audit penghapusan 5 fitur (`audit_deletion.csv`) | Per arah & seed |
| 09 | [09_slowhttptest.ipynb](09_slowhttptest.ipynb) | `p05_attrition.py` | Audit penyusutan SlowHTTPTest 16 Feb | Per 40.000 baris |
| 10 | [10_visualisasi.ipynb](10_visualisasi.ipynb) | `p06_local.py`, `p07_diagnostics.py` | Grafik `figure-p4/` dan ringkasan audit | Per notebook |
| 11 | [11_kontrol_ecshap.ipynb](11_kontrol_ecshap.ipynb) | `p08_controls.py` | **Tabel 4–6** (data mentah `B6` 25/50/75%, `A1`–`A5`, `transitions.csv`) | Per `(arah, seed)` |
| 12 | [12_latar_shap.ipynb](12_latar_shap.ipynb) | `p09_background.py`, `p10_check_background.py` | Subbab 5.4 (validasi koalisi + Shapley latar bersama `background.csv`) | Per `(arah, seed)` |
| 13 | [13_hari_tambahan.ipynb](13_hari_tambahan.ipynb) | `p11_days.py` | Subbab 5.5 (uji 3 hari tambahan 2018: `21-02`, `22-02`, `02-03`) | Per hari |
| 14 | [14_ringkasan_gambar_p5.ipynb](14_ringkasan_gambar_p5.ipynb) | `p12_compare.py`, `p13_proposed.py`, `p14_method_figures.py` | Ringkasan **Tabel 2–6** & grafik `figure-p5-method/` (`Figure 1–4`) | Per notebook |
| 15 | [15_perbandingan.ipynb](15_perbandingan.ipynb) | — | Bandingkan 5 panel, 21 CSV `out_p4`, & 9 CSV `paper5_results` vs localhost | Per notebook |
| 16 | [16_kirim_s3.ipynb](16_kirim_s3.ipynb) | — | Validasi kelengkapan & unggah 1 ZIP ber-SHA-256 ke S3 | Per notebook |

## Sebelum mulai

Salin 16 notebook ke satu folder. Pertahankan nama dan metadata `01_lingkungan.ipynb` (acuan `out_p4`) serta `15_perbandingan.ipynb` (acuan `paper5_results`). Siapkan enam berkas dasar berikut (ditambah tiga berkas 2018 opsional untuk tahap 13) di subfolder `data/` atau di prefix S3 (`S3_DATA` / `S3_EXTRA_DAYS`). Jika dijalankan dalam repo, notebook juga mengenali struktur data asli proyek.

```text
data/
├── MachineLearningCSV.zip
├── Wednesday-14-02-2018_TrafficForML_CICFlowMeter.csv
├── Thursday-15-02-2018_TrafficForML_CICFlowMeter.csv
├── Friday-16-02-2018_TrafficForML_CICFlowMeter.csv
├── Portmap.csv
├── UDPLag.csv
├── Wednesday-21-02-2018_TrafficForML_CICFlowMeter.csv   # tambahan tahap 13
├── Thursday-22-02-2018_TrafficForML_CICFlowMeter.csv    # tambahan tahap 13
└── Friday-02-03-2018_TrafficForML_CICFlowMeter.csv      # tambahan tahap 13
```

`S3_DATA` adalah lokasi **masukan**. Lokasi **hasil** diatur terpisah pada tahap 16. Jika memakai S3, pastikan role SageMaker dapat membaca masukan dan menulis ke tujuan yang dipilih.

## 01–03 · Menyiapkan data yang dapat dibandingkan

### [01 · Lingkungan dan data mentah](01_lingkungan.ipynb)

Notebook memeriksa versi Python dan paket terhadap lingkungan lokal. Acuan menggunakan Python 3.14. Jika paket belum tersedia, aktifkan perintah `%pip` di sel pertama, jalankan, lalu restart kernel dan jalankan kembali dari awal. Perhatikan versi yang berbeda meskipun notebook masih bisa berjalan.

Notebook mengekstrak `localhost.zip` dari metadata, memeriksa SHA-256 arsip, lalu mencari atau mengunduh data mentah. Saat mengulang unduhan, notebook memeriksa ETag dan ukuran objek agar berkas yang sudah lengkap bisa dipakai kembali.

**Keluaran** meliputi `run4/environment.json`, `data.json`, `session.json`, dan `localhost.zip` di dalam `run4/`. Setiap kali 01 berhasil, sesi checkpoint baru dimulai. Untuk melanjutkan tahap yang terputus, langsung buka tahap tersebut.

### [02 · Preprocessing](02_preprocessing.ipynb)

Notebook menyamakan nama kolom dengan kamus alias dan mencari fitur yang tersedia lintas tahun. Kolom seperti label, waktu, protokol, dan port tujuan dikeluarkan dari fitur. Label `benign` menjadi 0 dan serangan menjadi 1.

CSV dibaca per 40.000 baris. Nilai fitur dikonversi ke angka dan nilai tak hingga ditandai sebagai data hilang. Dengan seed 2404, setiap baris valid mendapat prioritas acak. Notebook mengambil hingga 60.000 baris berprioritas terkecil per CSV. Pengisian nilai hilang dilakukan pada tahap pelatihan berdasarkan data latih yang digunakan.

**Keluaran** berupa daftar fitur `run4/out_p4/schema.json`, catatan jumlah baris per file `files.csv`, serta sampel dan status generator acak di `run4/checkpoint/`.

### [03 · Pembentukan dan verifikasi panel](03_panel.ipynb)

Panel adalah kumpulan baris yang dipakai untuk satu peran latih atau uji. Notebook membuat ID dari nilai fitur, membuang duplikat, lalu mengeluarkan ID yang sudah dipakai panel sebelumnya. Urutan berikut menentukan panel mana yang mempertahankan baris yang sama.

| Urutan | Panel | Isi | Baris acuan lokal |
|---|---|---|---:|
| 1 | `17train` | Data 2017 selain Jumat | 50.000 |
| 2 | `18train` | 14 dan 15 Februari 2018 | 50.000 |
| 3 | `17test` | Jumat 2017 | 20.000 |
| 4 | `18test` | 16 Februari 2018 | 20.000 |
| 5 | `19test` | Portmap dan UDPLag 2019 untuk uji eksternal | 15.997 |

Panel disimpan dalam `run4/panels/*.npz`. Tabel `run4/out_p4/audit.csv` mencatat jumlah baris unik, tumpang tindih, serangan, dan data hilang. Notebook memeriksa urutan fitur, sidik jari nilai, label dan ID kelima panel, serta tabel `files` dan `audit`. **Jika pemeriksaan gagal, periksa data dan versi paket sebelum melatih model.** Jumlah baris yang sama saja belum menjamin isi panel identik.

## 04–06 · Mengukur adaptasi model

### [04 · Transfer 2017 ke 2018](04_eksperimen_17_18.ipynb)

Model awal belajar dari `17train`. Label untuk adaptasi diambil dari `18train`, sedangkan evaluasi lintas tahun memakai `18test`. Notebook juga menguji model awal pada `17test` dan `19test`.

### [05 · Transfer 2018 ke 2017](05_eksperimen_18_17.ipynb)

Peran kedua tahun dibalik. Model awal belajar dari `18train`, memakai label adaptasi dari `17train`, lalu diuji pada `17test`. Pengujian tahun asal memakai `18test` dan pengujian eksternal tetap memakai `19test`. Dua arah ini memperlihatkan apakah kesimpulan berubah saat sumber dan target ditukar.

**Prosedur yang sama pada 04 dan 05** menggunakan XGBoost dan Random Forest, masing-masing dengan seed 42, 1, 7, 123, dan 2024. Anggaran label adalah jumlah contoh target berlabel yang diperbolehkan untuk adaptasi. Nilainya 50, 250, 500, 2.500, dan 5.000.

| Kode | Apa yang dilakukan |
|---|---|
| `within` | Uji model awal pada tahun asal. |
| `external` | Uji model awal pada data 2019. |
| `B0` | Uji model awal langsung pada tahun target dengan ambang 0,5. |
| `B1` | Pertahankan model awal dan cari ambang keputusan menggunakan label target yang tersedia. |
| `B2` | Latih model hanya dari contoh target sesuai anggaran. |
| `B3` | Latih model dari gabungan data sumber dan seluruh contoh target sesuai anggaran. |
| `B4` | Gabungkan data sumber dengan 80% contoh target untuk pelatihan. Gunakan 20% sisanya untuk menentukan ambang. |
| `B5` | Latih model memakai seluruh 50.000 contoh latih target sebagai pembanding dengan label penuh. |

Kedua notebook juga mengukur pergeseran distribusi fitur dengan jarak Wasserstein dan statistik Kolmogorov–Smirnov. Untuk XGBoost, notebook menghitung kontribusi fitur dengan SHAP, membandingkan model awal dengan B3 pada 500 label, serta menguji pilihan 5, 10, dan 20 fitur berdasarkan gain, SHAP, kestabilan distribusi, kombinasi peringkat, dan pilihan acak.

**Keluaran per arah dan seed** terdiri dari enam CSV di `run4/out_p4/`. Contohnya, `metrics_17_42.csv` memuat kinerja model dengan sumber 2017 dan seed 42. Lima kelompok lainnya adalah `features`, `ablation`, `attr`, `local`, dan `other`. Checkpoint dibuat setelah keenam file selesai ditulis.

### [06 · Laporan dan statistik](06_laporan.ipynb)

Notebook menggabungkan hasil kedua arah dan lima seed. Untuk setiap arah, seed, dan model terdapat 24 kondisi, yaitu empat pembanding tetap serta empat metode adaptasi pada lima anggaran. Totalnya **2 × 5 × 2 × 24 = 480 baris metrik**.

Buka `metrics.csv` untuk melihat MCC, ROC-AUC, average precision, F1 berbobot, recall, tingkat positif palsu, jumlah prediksi tiap kelas, dan ambang keputusan. Untuk membandingkan adaptasi dengan model awal, pilih arah, seed, dan model yang sama, lalu bandingkan B0 dengan B1–B4 pada anggaran yang diinginkan.

Notebook juga memeriksa 170 baris ablasi dan 760 baris fitur, menyusun perbandingan berpasangan dengan koreksi Holm di `paired.csv`, mengukur kestabilan peringkat di `stability.csv`, dan membuat `tables.json`. Dua grafik pertama disimpan di `run4/figure-p4/`. Hasil gabungan diperlukan oleh audit berikutnya.

## 07–10 · Menelusuri penyebab perubahan hasil

### [07 · Audit model dan kalibrasi](07_audit.ipynb)

Notebook mencocokkan ID panel 2018 dengan data mentah untuk memulihkan hari dan keluarga serangan. Setelah memeriksa label biner, notebook membandingkan distribusi fitur per hari, melatih ulang model pada data 2018, lalu memeriksa apakah skor pada `18test` konsisten dengan laporan 06.

Audit membandingkan skor asli dan skor terbalik, serta memeriksa komposisi kelas pada bagian pelatihan dan kalibrasi B4. Ambang yang dihitung menggunakan label uji hanya digunakan untuk diagnosis retrospektif. Jangan memakainya untuk memilih model.

**Berkas utama** meliputi `audit_metadata.csv`, `audit_day_shift.csv`, `audit_scores.csv`, dan `audit_b4.csv`.

### [08 · Audit penghapusan fitur](08_penghapusan_fitur.ipynb)

Notebook melatih ulang XGBoost setelah menghapus lima fitur teratas menurut gain, lima menurut SHAP, atau lima yang dipilih secara acak dalam sepuluh pengulangan. Urutan fitur yang tersisa dipertahankan. Tujuannya untuk melihat apakah hilangnya fitur berperingkat tinggi lebih memengaruhi kinerja daripada penghapusan acak.

Hasil di `audit_deletion.csv` harus berjumlah **120 baris** dari dua arah, lima seed, dan 12 pilihan penghapusan. Tahap ini berbeda dari uji pemilihan sejumlah kecil fitur pada 04–05.

### [09 · Penelusuran SlowHTTPTest](09_slowhttptest.ipynb)

Notebook membaca ulang data 16 Februari 2018 untuk menjawab mengapa hanya sedikit contoh SlowHTTPTest masuk panel uji. Pada acuan lokal, 139.890 baris berlabel SlowHTTPTest menyusut menjadi 8.059 setelah sampling, 45 setelah deduplikasi, 10 setelah penghapusan tumpang tindih, lalu 5 setelah pembatasan ukuran panel.

Buka `audit_attrition.csv` untuk melihat perubahan jumlah per tahap dan `audit_overlap.csv` untuk melihat kecocokan ID dengan panel sebelumnya. Notebook memeriksa kembali urutan seluruh ID dan label biner terhadap `18test`. Angka tersebut menjelaskan proses pembentukan data uji, bukan jumlah serangan yang berhasil dideteksi model.

### [10 · Visualisasi dan diagnosis](10_visualisasi.ipynb)

Notebook merangkum hasil penghapusan fitur dan audit skor per seed, lalu menampilkan empat grafik di `run4/figure-p4/`.

| Grafik | Cara membacanya |
|---|---|
| `p4_budget_day.png` | Lihat perubahan kinerja ketika anggaran label bertambah. Dibuat pada 06. |
| `p4_shift_day.png` | Periksa hubungan pergeseran distribusi dan kontribusi fitur. Dibuat pada 06. |
| `p4_local_day.png` | Bandingkan kontribusi SHAP pada contoh individual. |
| `p4_calibration.png` | Periksa diagnosis skor dan kalibrasi ambang. |

Ringkasan numerik tersedia di `audit_seed_deletion.csv`, `audit_summary.csv`, dan `audit_score_summary.csv`.

## 11–14 · Kontrol Paper 5, EC-SHAP, dan ringkasan Tabel 2–6

### [11 · Kontrol EC-SHAP dan pembobotan domain](11_kontrol_ecshap.ipynb)

Setara `p08_controls.py`. Menjalankan kontrol XGBoost pada 500 label (`B0`–`B4`, `B6` bobot target 25%/50%/75%, `same16`), kontrol penghapusan fitur (`A1`–`A5` termasuk 20 ulangan acak `A3`), pelacakan transisi keputusan per ID aliran (`transitions.csv`), serta rincian keluarga serangan (`family.csv`) ke `run4/paper5_results/`. Checkpoint disimpan per `(arah, seed)`.

### [12 · Validasi dan audit Shapley latar bersama](12_latar_shap.ipynb)

Setara `p09_background.py` dan `p10_check_background.py`. Memverifikasi rumus daun terhadap seluruh 16 koalisi model 4 fitur (`error < 3e-7`), lalu menghitung nilai Shapley intervensional berlatar bersama (`100` baris sumber) untuk `B0` dan `B3` ke `run4/paper5_results/background.csv`. Checkpoint per `(arah, seed)`.

### [13 · Uji tiga hari tambahan CSE-CIC-IDS2018](13_hari_tambahan.ipynb)

Setara `p11_days.py`. Menguji model sumber 2017 yang dibekukan pada tiga hari tambahan (`21-02`, `22-02`, `02-03` 2018) dan menyimpan hasilnya ke `run4/paper5_results/days.csv`. Mendukung `S3_EXTRA_DAYS` dan opsi `SKIP_IF_MISSING = True` bila ketiga berkas CSV tambahan belum disiapkan.

### [14 · Ringkasan Tabel 2–6 dan gambar Paper 5](14_ringkasan_gambar_p5.ipynb)

Setara `p12_compare.py`, `p13_proposed.py`, dan `p14_method_figures.py`. Menghasilkan `baseline_means.csv`, `baseline_pairs.csv` (Tabel 4), `diagnostic_pairs.csv` (Tabel 5–6), serta enam grafik Paper 5 di `run4/figure-p5-method/`, sekaligus menampilkan ringkasan Tabel 2–6 langsung di keluaran notebook.

## 15–16 · Membandingkan dengan localhost dan mengirim ke S3

### [15 · Perbandingan dengan acuan lokal](15_perbandingan.ipynb)

Notebook memeriksa sidik jari 5 panel dan membandingkan:
- **21 tabel `out_p4/`** terhadap arsip acuan di metadata `01_lingkungan.ipynb` (`run4/ringkasan.csv`, `run4/selisih.csv`).
- **9 tabel `paper5_results/`** terhadap arsip acuan di metadata `15_perbandingan.ipynb` (`run4/ringkasan_p5.csv`, `run4/selisih_p5.csv`).

Toleransi absolut numerik adalah `1e-8` tanpa toleransi relatif.

### [16 · Unggah hasil lengkap ke S3](16_kirim_s3.ipynb)

Periksa bucket, prefix, dan region sebelum menjalankan sel terakhir. Tujuan bawaan adalah `s3://ssh-detection-features-232032302717/paper5/sagemaker/` di `ap-southeast-1` (dapat diatur lewat `P5_BUCKET`, `P5_PREFIX`, `P5_REGION`). Arsip ZIP memuat seluruh `out_p4/`, `figure-p4/`, `paper5_results/`, `figure-p5-method/`, versi lingkungan, dan seluruh laporan perbandingan dengan metadata SHA-256.

**Simpan URI yang dicetak setelah unggahan berhasil.** Perbedaan angka dengan acuan tidak menghentikan unggahan hasil yang lengkap.

### Setelah tahap 16 di komputer lokal (unduh S3 & pembaruan `paper5.md`)

1. Unduh arsip ZIP hasil tahap 16 dari S3 ke folder terpisah di localhost agar hasil lokal asli (`unswnb-15/out_p4/` dan `unswnb-15/paper5_results/`) tidak tertimpa:
   ```powershell
   aws s3 cp s3://ssh-detection-features-232032302717/paper5/sagemaker/<nama-arsip>.zip . --region ap-southeast-1
   Expand-Archive <nama-arsip>.zip -DestinationPath .\hasil_sagemaker_p5
   ```
2. Periksa `ringkasan.csv` (21 tabel `out_p4`) dan `ringkasan_p5.csv` (9 tabel `paper5_results`), serta detail `selisih.csv` dan `selisih_p5.csv` bila ada tabel berstatus `berbeda`.
   - Selisih sangat kecil (mis. di desimal ke-4/5) tetap wajar lintas lingkungan Windows lokal vs Linux SageMaker karena paralelisme Random Forest (`n_jobs=5`), operasi SIMD XGBoost `hist`, atau perbedaan versi Python/paket.
3. Jika seluruh tabel berstatus `sesuai`, angka di `paper5.md` sudah terverifikasi identik di localhost dan SageMaker. Jika ada perbedaan dan Anda ingin memakai hasil SageMaker, perbarui angka Tabel 2–6 dan grafik di `paper5.md` / `paper5.tex` dari `out_p4/`, `paper5_results/`, dan `figure-p5-method/` hasil ekstraksi ZIP tersebut.

## Jika notebook terputus atau mendekati 30 menit

- Baca `run4/stage` untuk mengetahui nomor tahap terakhir yang selesai dan `run4/durasi.jsonl` untuk melihat durasi serta status setiap percobaan.
- Jalankan ulang semua sel **pada notebook yang terhenti**. Tahap 02 melanjutkan per CSV, 03 per panel, 04–05 per seed, 07 per hari dan seed, 08 per arah dan seed, 09 per 40.000 baris, 11–12 per `(arah, seed)`, serta 13 per hari tambahan. Tahap 06, 10, 14, 15, dan 16 diulang dari awal.
- Di Linux, timer menjadwalkan peringatan pada menit ke-25 dan meminta interupsi pada menit ke-29. Operasi pustaka atau akses data dapat menunda interupsi. Target 30 menit per eksekusi tidak menjamin seluruh tahap selesai dalam satu kali jalan.
- Pertahankan folder `run4/` selama sesi. Jika data atau versi paket berubah, simpan hasil lama yang masih diperlukan lalu mulai sesi baru dari 01. Jika koneksi terputus saat unggahan, periksa S3 sebelum mengulang 16 agar tidak mengunggah dua arsip untuk percobaan yang sama.
