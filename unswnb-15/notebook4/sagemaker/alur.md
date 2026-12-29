# Alur Eksperimen Replikasi Paper 4 di AWS SageMaker

**Batas eksekusi** ? Setiap notebook memakai satu sel kerja di Linux dengan GNU timeout. Batas gabungan seluruh proses adalah 28 menit per notebook, termasuk transfer data dalam sel. Jalankan satu per satu. Bila terhenti, cek log dan ulangi tahap tersebut. Berkas parsial mungkin tersisa. Batas ini tidak mematikan instance atau kernel SageMaker. Waktu persiapan kernel terpisah.

Dokumen ini menjelaskan keseluruhan proses replikasi **Paper 4** (*Diagnosis Kegagalan Adaptasi Model dan Kelayakan Verifikasi pada Sistem Deteksi Intrusi Jaringan dengan Keterbatasan Data Berlabel*, [`paper4.md`](../../paper4.md)) di AWS SageMaker melalui **10 notebook berurutan** (`01` sampai `10`).

Tujuan utama rangkaian notebook ini adalah **menjalankan logika, algoritma, benih acak, dan versi pustaka yang sama persis dengan eksekusi localhost** (`notebook4/localhost/p01_data.py`–`p26_figures.py`), lalu **membandingkan secara otomatis seluruh 15 tabel hasil** terhadap acuan localhost dan mengunggah arsip akhirnya ke Amazon S3 agar mudah diunduh kembali ke localhost.

---

## 1. Gambaran Umum & Prinsip Replikasi Identik

1. **Tanpa penyimpangan kode (*zero code drift*):** Seluruh 26 modul localhost (`p01_data.py`–`p26_figures.py`) dikemas bersama *checksum* SHA-256 di dalam metadata `01_lingkungan_dan_data.ipynb`, lalu diekstrak ke `run_p4/src/` saat tahap 01 dijalankan. Hanya path direktori input/output yang diarahkan ke `run_p4/` dan `run_p4/data_paths.json`; **tidak ada rumus, hyperparameter, urutan data, atau benih acak yang diubah**.
2. **Eksekusi wajib berurutan (`01` → `10`):** Setiap notebook memeriksa penanda tahap `run_p4/stage` melalui fungsi `check_prev_stage()` dan `timed()`. Notebook tahap `k` tidak dapat diselesaikan jika tahap `k-1` belum tuntas. Durasi tiap tahap dicatat otomatis ke `run_p4/durasi.jsonl`.
3. **Ruang kerja terisolasi:** Seluruh cache, hasil tabel CSV, grafik, laporan perbandingan, dan metadata disimpan rapi di bawah satu folder kerja `run_p4/` sehingga tidak menimpa folder hasil localhost mana pun.
4. **Versi pustaka acuan localhost:**
   - `Python 3.14` (atau Python 3.11+ yang kompatibel di kernel SageMaker; catatan beda minor *floating-point* dibahas di Bagian 5)
   - `numpy==2.5.1`, `pandas==3.0.3`, `scipy==1.18.0`, `scikit-learn==1.9.0`, `xgboost==3.3.0`, `matplotlib==3.11.0`, `river==0.27.0`, `boto3>=1.34`
   - Salin perintah %pip dari notebook 01 ke sel terpisah untuk persiapan kernel jika diperlukan.

---

## Versi lingkungan yang dipakai di SageMaker

Kernel bawaan SageMaker memakai Python 3.10, sedangkan acuan localhost memakai Python 3.14. Paket versi acuan tidak tersedia untuk Python 3.10, sehingga sel instalasi di notebook 01 memasang versi tertinggi yang masih mendukung Python 3.10:

| Paket | Acuan localhost | Dipakai di SageMaker (Python 3.10) |
|---|---|---|
| numpy | 2.5.1 | 2.2.6 |
| pandas | 3.0.3 | 2.3.3 |
| scipy | 1.18.0 | 1.15.3 |
| scikit-learn | 1.9.0 | 1.7.2 |
| xgboost | 3.3.0 | 3.2.0 |
| matplotlib | 3.11.0 | 3.10.9 |
| river | 0.27.0 | 0.22.0 |

Karena versi Python dan seluruh pustaka berbeda, jalankan ini sebagai **uji ketahanan lintas versi**, bukan replikasi identik. Perbedaan di notebook 09 (`ringkasan_p4.csv`, `selisih_p4.csv`) dan di perbandingan model (`model_comparison.csv`) diharapkan muncul, dan perlu dibaca sebagai dampak versi pustaka, bukan kesalahan kode. Kode `p01`-`p26` tidak diubah dan lolos pemeriksaan sintaks Python 3.10. Untuk replikasi identik, buat kernel Python 3.14 dengan versi acuan.

`p01_data.py` dan `p07_holdout.py` memakai `hashlib.file_digest`, yang baru ada sejak Python 3.11. Fungsi `run_script` menjalankan setiap skrip lewat `PY310_SHIM`, yang menambahkan pengganti `file_digest` dengan hasil SHA-256 yang sama bila fungsi itu belum ada. Kode `p01`-`p26` tetap tidak diubah.
## Struktur sel dan penanganan galat

Setiap notebook dipecah menjadi sel-sel kecil. Sel pertama memuat konfigurasi dan fungsi pembantu (termasuk `begin_step()`), lalu setiap langkah berikutnya berada di sel sendiri dengan komentar `Tahap NN sel MM`. Sel terakhir memuat `finish_step()` dan mencetak `=== Tahap NN selesai ... ===`.

- Setiap sel diawali `check_prev_stage()` agar urutan tahap tetap terjaga.
- Skrip `p01`-`p26` dijalankan dengan output langsung ke sel (tidak ditangkap di belakang layar). Kalau satu skrip gagal, traceback dari skrip tersebut tampil di sel yang menjalankannya, dan pesan `CalledProcessError` menunjukkan skrip mana yang gagal. Tidak ada lagi pesan umum `Tahap NN gagal (kode 1)` tanpa penyebab.
- Kalau satu sel gagal, perbaiki penyebabnya lalu jalankan ulang sel itu dan sel sesudahnya. Tidak wajib mengulang notebook dari awal, kecuali data atau tahap sebelumnya ikut berubah.
- Tidak ada lagi pembungkus proses dengan batas 28 menit. Hentikan kernel secara manual jika perlu.
## 2. Peta Lengkap 10 Notebook ↔ Localhost (`p01`–`p26`) ↔ `paper4.md`

| No | Notebook SageMaker | Modul Localhost Setara | Luaran Utama di `run_p4/` | Bagian pada `paper4.md` |
|---|---|---|---|---|
| **01** | `01_lingkungan_dan_data.ipynb` | Persiapan lingkungan & arsip | `environment.json`, `src/p01–p26`, `localhost_p4_ref.zip`, `data_paths.json` | Subbab 4.1 (Dataset & Lingkungan) |
| **02** | `02_cache_dasar_dan_aliran_awal.ipynb` | `p01_data.py`, (opsional `p02_stream.py`, `p04_revision.py`) | `out_p3/{c14,c15,c16,uns,a0,a1}.npz`, `out_p3/inputs.json`, `out_p3/revision/` | Subbab 4.1 & Subbab 5.1 (Motivasi aliran campuran) |
| **03** | `03_cache_tujuh_hari.ipynb` | `p09_prepare.py`, `p14_march.py`, `p17_r3_data.py` | `revision4/cache/{16,21,22,23,28,301,302}.npz`, `inputs.csv`, `stage2/march.csv`, `focused/cache/*.npz`, `focused/traffic.csv` | Subbab 4.1 & **Tabel 1** (Ringkasan 7 hari) |
| **04** | `04_pembaruan_tunggal.ipynb` | `p10_revision.py`, `p11_check.py`, `p12_audit.py`, `p13_source.py` | `revision4/{runs,means,prevalence,decision_audit,source}.csv` | Subbab 5.2 & **Tabel 2** (Pembaruan tunggal & kontrol sumber) |
| **05** | `05_pembaruan_berulang_stage2.ipynb` | `p15_stage2.py`, `p16_stage2_audit.py` | `revision4/stage2/{runs,events,daily,paired}.csv` | Subbab 5.5 (Ablasi verifikasi & 14 uji Holm) |
| **06** | `06_gerbang_kelayakan_dan_sensitivitas.ipynb` | `p18_r3_cost.py`, `p19_r3_policy.py` (+ `--within`), `p20_r3_audit.py` | `revision4/focused/{cost,timing,original,within,summary,lodo,profile}.csv`, `cpu.txt` | Subbab 5.3, 5.5 & **Tabel 3, Tabel 4, Tabel 6** |
| **07** | `07_pembanding_alternatif_dan_ablasi.ipynb` | `p21_compare.py` (+ `--plus`), `p22_alarm_check.py`, `p23_monitor_ablation.py` | `paper4_results/{baseline,plus,alarm_check,monitor_ablation,monitor_summary,baseline_deltas}.csv` | Subbab 5.4 & 5.5 (P4–P9, P3+, ablasi fitur CUSUM) |
| **08** | `08_ringkasan_tabel_dan_grafik.ipynb` | `p24_compare_report.py`, `p25_diagrams.py`, `p26_figures.py` | `paper4_results/{summary,days,paired,figure11}.csv`, `figure-p4-focused/*.png` & `*.pdf` | **Tabel 5**, **Figure 1–4**, & ringkasan **Tabel 2–6** |
| **09** | `09_perbandingan_localhost.ipynb` | Audit otomatis SageMaker vs localhost | `ringkasan_p4.csv`, `selisih_p4.csv` | Validasi replikasi (`15/15` tabel, `atol=1e-8`) |
| **10** | `10_kirim_s3.ipynb` | Pengemasan & unggah arsip akhir | 1 file `.zip` ber-SHA-256 di S3 | Sinkronisasi hasil SageMaker ke localhost |

---

## 3. Data Mentah yang Diperlukan (12 Berkas CSV)

Notebook 01 memakai CSV dari direktori proyek atau `data/` di SageMaker dan memeriksa SHA-256 terhadap 12 CSV localhost. Secara default, jalankan notebook dari checkout repo yang menyertakan kedua CSV di `unswnb-15/notebooks/aws_labeled/` (atau letakkan kedua file tersebut di `data/`). Kedua versi akhir baris Git LF dan Windows CRLF telah diverifikasi. Di bucket `ssh-detection-features-232032302717`, sembilan CSV memakai `datasets/CICD2018/` dan satu CSV memakai `unswnb-15/UNSW_NB15_training-set.csv`. Pemetaan ini tidak membutuhkan pemindaian bucket atau salinan baru di S3. Notebook 10 hanya mengunggah arsip hasil.

Pencarian otomatis menggunakan ListBucket dan dapat menimbulkan biaya permintaan. Batasi cakupan dengan `S3_PREFIX` atau isi `S3_FILES` dengan pasangan nama file dan URI objek yang sudah ada, termasuk jika berbeda bucket. Jika semua file yang belum tersedia dipetakan, pencarian tidak dijalankan. Jika tidak ada kandidat atau ada lebih dari satu, tentukan URI asli di `S3_FILES`. Akses baca objek diperlukan untuk mengunduh. File yang tidak cocok dengan acuan menghentikan tahap 01.

1. **9 berkas CSE-CIC-IDS2018:**
   - `Wednesday-14-02-2018_TrafficForML_CICFlowMeter.csv` (sumber latih `30.000` aliran & kontrol sumber)
   - `Thursday-15-02-2018_TrafficForML_CICFlowMeter.csv` (cache dasar `c15` untuk eliminasi overlap)
   - `Friday-16-02-2018_TrafficForML_CICFlowMeter.csv` (hari uji `16`)
   - `Wednesday-21-02-2018_TrafficForML_CICFlowMeter.csv` (hari uji `21`)
   - `Thursday-22-02-2018_TrafficForML_CICFlowMeter.csv` (hari uji `22`)
   - `Friday-23-02-2018_TrafficForML_CICFlowMeter.csv` (hari uji `23`)
   - `Wednesday-28-02-2018_TrafficForML_CICFlowMeter.csv` (hari uji `28`)
   - `Thursday-01-03-2018_TrafficForML_CICFlowMeter.csv` (hari uji `301` — 1 Maret)
   - `Friday-02-03-2018_TrafficForML_CICFlowMeter.csv` (hari uji `302` — 2 Maret)
2. **1 berkas UNSW-NB15:**
   - `UNSW_NB15_training-set.csv` (cache dasar `uns`)
3. **2 berkas AWS berlabel:**
   - `detect_clean_flows.csv` (cache dasar `a0`)
   - `detect_volumetric_flows.csv` (cache dasar `a1`)

---

## 4. Rincian Proses Tahap demi Tahap (`01`–`10`)

### Tahap 01 — `01_lingkungan_dan_data.ipynb`
- **Proses:** Mencatat versi pustaka, mengatur `S3_DATA`/`AWS_REGION`, mencatat versi Python dan pustaka aktif ke `run_p4/environment.json`, mengekstrak 26 modul `p01`–`p26` (terverifikasi SHA-256) ke `run_p4/src/` serta arsip referensi localhost (`run_p4/localhost_p4_ref.zip`), lalu memverifikasi keberadaan 12 berkas CSV mentah (mengunduh dari S3 jika `S3_DATA` diisi).
- **Output:** `run_p4/src/p01–p26`, `run_p4/localhost_p4_ref.zip`, `run_p4/environment.json`, `run_p4/data_paths.json`, `run_p4/stage = 1`.

### Tahap 02 — `02_cache_dasar_dan_aliran_awal.ipynb`
- **Proses:** Menjalankan `p01_data.py` untuk menyelaraskan 9 fitur dasar (`duration`, `fwd_pkts`, `bwd_pkts`, `fwd_bytes`, `bwd_bytes`, `fwd_mean`, `bwd_mean`, `src_load`, `dst_load`), menghapus konflik label serta duplikat vektor lintas sumber. Sel 3 bersifat opsional (`RUN_MIXED_STREAM = True`) untuk mereplikasi eksperimen motivasi aliran campuran (`p02_stream.py` dan `p04_revision.py` — 5 episode penurunan MCC, 53 sinyal CUSUM, 410 pemeriksaan awal di Subbab 5.1).
- **Output:** `run_p4/out_p3/{c14,c15,c16,uns,a0,a1}.npz`, `run_p4/out_p3/inputs.json`, dan (jika `RUN_MIXED_STREAM = True`) `run_p4/out_p3/revision/*.csv` + `run_p4/folder3/p3_scores.png`.

### Tahap 03 — `03_cache_tujuh_hari.ipynb`
- **Proses:** Menjalankan `p09_prepare.py` (5 hari Februari), `p14_march.py` (2 hari Maret: `301`, `302`), dan `p17_r3_data.py` (kontrol deduplikasi per hari `within` serta komposisi keluarga serangan). Setiap hari uji disampling tepat `18.000` aliran unik dengan benih `310`, diurutkan stabil menurut waktu selesai aliran, dan bebas tumpang tindih dengan `c14, c15, uns, a0, a1`.
- **Output:** `run_p4/revision4/cache/{16,21,22,23,28,301,302}.npz`, `inputs.csv`, `stage2/march.csv`, `focused/cache/*.npz`, dan `focused/traffic.csv` (mengisi **Tabel 1**).

### Tahap 04 — `04_pembaruan_tunggal.ipynb`
- **Proses:** Menjalankan eksperimen satu pembaruan (`p10_revision.py`) untuk 3 pengklasifikasi (LR, RF, XGB) × 5 benih (`13, 42, 101, 202, 303`) × kuota `1%` & `5%` pada 5 hari Februari (total `1.800` baris evaluasi di `8.750` aliran uji setelah jeda 250 aliran). Dilanjutkan verifikasi integritas (`p11_check.py`), audit keputusan verifikasi (`p12_audit.py`), dan kontrol temporal sumber 14 Feb pada potongan 30%/50%/70% (`p13_source.py`).
- **Output:** `run_p4/revision4/{runs,means,prevalence,decision_audit,source}.csv` beserta pratinjau **Tabel 2**.

### Tahap 05 — `05_pembaruan_berulang_stage2.ipynb`
- **Proses:** Menjalankan simulasi pembaruan berulang *prequential* 7 hari (`p15_stage2.py`) untuk 8 kebijakan (`full`, `static`, `periodic`, `fixed`, `no_gate`, `no_reverse`, `no_refit`, `threshold_only`) dengan pemantau CUSUM jarak Wasserstein 9 fitur dan kuota `1%` (180 label) serta `5%` (900 label). Kemudian `p16_stage2_audit.py` memeriksa invarian kuota/jeda serta menghitung 14 uji pembalikan tanda (128 permutasi 7 hari) dengan koreksi Holm.
- **Output:** `run_p4/revision4/stage2/{runs,events,daily,paired}.csv` (Subbab 5.5).

### Tahap 06 — `06_gerbang_kelayakan_dan_sensitivitas.ipynb`
- **Proses:** Terbagi dalam 3 bagian dalam satu sel agar tiap langkah mudah dipantau:
  1. `p18_r3_cost.py`: mengukur kinerja dan biaya waktu komputasi 1 pembaruan (ambang, *target-only*, *joint*, *weighted*) pada CPU SageMaker.
  2. `p19_r3_policy.py` (normal dan `--within`): menjalankan `P1` (statis), `P2` (pembaruan terverifikasi tanpa gerbang), `P3` (gerbang kelayakan), 10 varian sensitivitas parameter (`original.csv`: `2.730` baris), serta kontrol deduplikasi per hari (`within.csv`: `210` baris).
  3. `p20_r3_audit.py`: memverifikasi kesamaan 210 pasangan `P2–P3`, menjalankan analisis hapus-satu-hari (`lodo.csv`), merangkum waktu latih (`timing.csv`), dan menyusun `summary.csv`.
- **Output:** `run_p4/revision4/focused/{cost,timing,original,within,summary,lodo,profile}.csv`, `cpu.txt`, `manifest.json` (mengisi **Tabel 3, Tabel 4, dan Tabel 6**).

### Tahap 07 — `07_pembanding_alternatif_dan_ablasi.ipynb`
- **Proses:**
  1. `p21_compare.py` (normal dan `--plus`): menjalankan 1.890 simulasi pembanding `P3, P4` (ADWIN), `P5` (Page-Hinkley via River 0.27.0), `P6` (Uncertainty Sampling), `P7` (jadwal acak), `P8_1 / P8_5 / P8_10` (kuantil skor target), `P9` (adaptasi bertahap), ditambah 210 simulasi varian eksploratif `P3+`.
  2. `p22_alarm_check.py`: mengukur sensitivitas pemicu alarm pada variasi parameter ADWIN & Page-Hinkley.
  3. `p23_monitor_ablation.py`: ablasi mengeluarkan 1 dari 9 fitur secara bergantian dari pemantau CUSUM (`6.300` simulasi, pengklasifikasi tetap memakai 9 fitur).
- **Output:** `run_p4/paper4_results/{baseline,plus,alarm_check,monitor_ablation,monitor_summary,baseline_deltas}.csv`.

### Tahap 08 — `08_ringkasan_tabel_dan_grafik.ipynb`
- **Proses:**
  1. `p24_compare_report.py`: mengaudit seluruh 2.100 simulasi, menghitung 18 uji pembalikan tanda + koreksi Holm (**Tabel 5**), dan membuat `fig7_comparison.png` (**Figure 4**).
  2. `p25_diagrams.py`: membuat diagram metode (`method1_framework.png`–`method4_protocols.png`, **Figure 1–2**).
  3. `p26_figures.py`: membuat grafik harian, penggunaan label, dan ablasi (`fig1_daily.png`–`fig6_ablation.png`, **Figure 3**).
  4. Bagian 3 mencetak pratinjau lengkap **Tabel 2, Tabel 3, Tabel 4, Tabel 5, dan Tabel 6** langsung di layar.
- **Output:** `run_p4/paper4_results/{summary,days,paired,figure11}.csv` dan seluruh gambar di `run_p4/figure-p4-focused/`.

### Tahap 09 — `09_perbandingan_localhost.ipynb`
- **Proses:** Membandingkan **sel-demi-sel seluruh 15 tabel CSV utama** pada `run_p4/` terhadap arsip referensi localhost (`run_p4/localhost_p4_ref.zip`) yang terverifikasi SHA-256 dengan toleransi absolut `atol = 1e-8`.
- **Output:** `run_p4/ringkasan_p4.csv` (ringkasan status `sesuai` / `berbeda` dan `maks_selisih` per tabel) serta `run_p4/selisih_p4.csv` (rincian tiap sel yang melebihi `1e-8`).

### Tahap 10 — `10_kirim_s3.ipynb`
- **Proses:** Memvalidasi kelengkapan dan ukuran seluruh 15 tabel wajib, berkas metadata/perbandingan (`environment.json`, `durasi.jsonl`, `ringkasan_p4.csv`, `selisih_p4.csv`), berkas tambahan (`cost.csv`, `timing.csv`, `traffic.csv`, `decision_audit.csv`, dll.), serta seluruh grafik di `figure-p4-focused/`, mengemasnya menjadi satu arsip ZIP terverifikasi SHA-256, lalu mengunggahnya ke `s3://ssh-detection-features-232032302717/paper4/sagemaker/`.
- **Output:** URI lengkap objek S3 (`paper4-<timestamp>-<id>.zip`) dan nilai SHA-256 arsip.

---

## 5. Cara Membaca Hasil Perbandingan (`09_perbandingan_localhost.ipynb`)

- **Ideal (versi pustaka sama persis):** Seluruh `15/15` tabel berstatus `sesuai` dengan `maks_selisih <= 1e-8` dan `selisih_p4.csv` kosong (hanya baris header).
- **Jika muncul selisih kecil pada lingkungan Linux/CPU berbeda:** Perbedaan kecil di urutan $10^{-6}$–$10^{-4}$ dapat terjadi jika versi `scikit-learn`/`xgboost`/`numpy` berbeda dari versi acuan localhost (`requirements-paper3.txt`) atau akibat perbedaan instruksi BLAS/AVX antara CPU Windows dan CPU Linux SageMaker pada batas *tie-breaking* pohon keputusan (RF/XGB). Periksa `run_p4/selisih_p4.csv` dan bandingkan apakah nilai pembulatan 3–4 angka desimal pada **Tabel 2–6** tetap identik.
- **Catatan waktu komputasi (`timing.csv`, `cpu.txt`):** Waktu latih per pembaruan bergantung pada tipe *instance* SageMaker (misalnya `ml.c5.2xlarge` atau `ml.m5.2xlarge`) sehingga wajar berbeda dari localhost dan sengaja tidak dimasukkan ke kriteria `atol = 1e-8` pada 15 tabel pembanding.

---

## 6. Mengunduh Hasil dari S3 ke Localhost

Setelah notebook `10_kirim_s3.ipynb` selesai dan mencetak alamat URI S3 (misalnya `s3://ssh-detection-features-232032302717/paper4/sagemaker/paper4-YYYYMMDDTHHMMSSZ-xxxxxxxx.zip`), jalankan perintah berikut di terminal PowerShell localhost untuk mengunduh dan mengekstraknya tanpa menimpa folder hasil localhost:

```powershell
aws s3 cp s3://ssh-detection-features-232032302717/paper4/sagemaker/<nama-file>.zip .\hasil_sagemaker_p4.zip --region ap-southeast-1
Expand-Archive .\hasil_sagemaker_p4.zip -DestinationPath .\hasil_sagemaker_p4 -Force
```

Setelah diekstrak, buka `hasil_sagemaker_p4\ringkasan_p4.csv` dan `hasil_sagemaker_p4\selisih_p4.csv` untuk konfirmasi akhir, serta bandingkan angka atau grafik jika diperlukan untuk pembaruan `paper4.md`.

## 7. Perbandingan model dasar localhost dan SageMaker

Notebook 01 mengekstrak 26 modul dan export_models.py. Jalankan ulang 01 jika memakai arsip lama. Notebook 06 melatih ulang model dasar sesuai pembagian data p19 sebelum adaptasi, lalu menyimpan 15 model beserta metadata dan probabilitas tujuh hari. Notebook 10 menyertakan folder models_p4 dalam ZIP. Model hasil pembaruan per sesi tidak disimpan.

Dari direktori unswnb-15, gunakan cache lokal yang sama dengan eksperimen Paper 4. Perintah pertama hanya diperlukan untuk membuat ulang acuan lokal. Jalankan perintah kedua setelah mengekstrak ZIP sesuai bagian 6.

~~~powershell
python notebook4/localhost/export_models.py
python notebook4/localhost/export_models.py --compare hasil_sagemaker_p4/models_p4
~~~

Pembanding memeriksa kesamaan fitur dan checksum data latih serta uji, lalu membaca probabilitas tanpa membuka model dari ZIP. File model_comparison.csv berisi 105 baris. Kolom match bernilai True jika selisih maksimum probabilitas tidak melebihi 1e-8 dan tidak ada keputusan berbeda pada ambang 0,5. Pemeriksaan ini melengkapi perbandingan hasil kebijakan di notebook 09.
