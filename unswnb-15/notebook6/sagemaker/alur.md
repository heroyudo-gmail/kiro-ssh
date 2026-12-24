# Paper 6 · Replikasi di SageMaker

Eksperimen ini menguji **kasus mana yang sebaiknya ditinjau analis** ketika jumlah tinjauan terbatas. Detektor XGBoost menghasilkan keputusan awal. Kebijakan selektif mengurutkan aliran untuk ditinjau, antara lain berdasarkan probabilitas terkalibrasi, perbedaan prediksi dengan Random Forest, dan kontribusi fitur SHAP. Risiko otomatis adalah proporsi keputusan salah di antara aliran yang tidak dialihkan ke analis. Nilai yang lebih rendah berarti lebih sedikit kesalahan pada keputusan yang dipertahankan. Periksa juga cakupan karena dua metode dapat mempertahankan jumlah keputusan yang berbeda.

Tahap **01–15** mengikuti urutan skrip lokal `p01` sampai `p15`. Tahap **16** membandingkan hasil dengan salinan keluaran localhost dan membuat arsip untuk diunduh. Tidak diperlukan skrip Python eksternal atau akses ke folder localhost saat menjalankan notebook.

## Persiapan sebelum menjalankan 01

1. Salin semua notebook ke satu folder kerja. Pertahankan nama dan metadata `16_perbandingan.ipynb` karena arsip acuan tersimpan di sana.
2. Gunakan kernel Python yang kompatibel dengan dependensi di sel pertama notebook 01. Lingkungan acuan memakai Python 3.14.0 dan CPU. Jika perlu, hapus tanda komentar dari perintah `%pip`, jalankan sel itu sekali, kemudian restart kernel dan jalankan 01 dari awal. Cocokkan versi paket yang dicetak dengan acuan.
3. Pilih salah satu cara menyediakan sembilan berkas di bawah. Untuk penyimpanan lokal, buat subfolder `data/` di samping notebook. Untuk S3, letakkan berkas langsung di bawah satu prefix, isi `S3_INPUT` di 01 dengan URI seperti `s3://nama-bucket/paper6/input/` dan sesuaikan `REGION`. Gunakan role yang dapat membaca objek tersebut. Biarkan `S3_INPUT` kosong bila berkas sudah ada. Jika dijalankan dari struktur repo asli tanpa subfolder `data/`, 01 juga dapat menemukan lokasi data proyek.
4. Jalankan *Run All* pada satu notebook dahulu. Tunggu pesan `Tahap NN selesai` sebelum pindah ke nomor berikutnya. Setiap notebook dapat memakai kernel baru selama direktori kerja dan folder `run6/` tetap sama. Di instance dengan RAM terbatas, matikan kernel tahap yang sudah selesai.

```text
data/
├── MachineLearningCSV.zip
├── Wednesday-14-02-2018_TrafficForML_CICFlowMeter.csv
├── Thursday-15-02-2018_TrafficForML_CICFlowMeter.csv
├── Friday-16-02-2018_TrafficForML_CICFlowMeter.csv
├── Wednesday-21-02-2018_TrafficForML_CICFlowMeter.csv
├── Friday-02-03-2018_TrafficForML_CICFlowMeter.csv
├── Portmap.csv
├── UDPLag.csv
└── UNSW_NB15_testing-set.csv
```

Biarkan arsip 2017 dalam bentuk ZIP. Pertahankan penamaan file, isi dan urutan baris. Kolom hari dalam metadata berasal dari nama file. UNSW-NB15 digunakan sebagai target tambahan pada tahap 10.

## Alur eksperimen

### 01–02 · Memastikan input sama

**[01_panel.ipynb](01_panel.ipynb)** memeriksa paket dan data, membaca CSV per 40.000 baris, menyelaraskan 76 fitur dan mengambil sampel dengan seed 2404. ID dibentuk dari nilai fitur untuk menghapus duplikat dan mencegah baris yang sama masuk dua panel. Skema dan manifes acuan sudah disertakan dalam sel notebook. Hasilnya berupa lima panel utama di `run6/panels/`, dua panel tambahan dan metadata di `run6/out_p5/revision/`, serta catatan lingkungan di `run6/environment.json`.

**[02_verifikasi.ipynb](02_verifikasi.ipynb)** memeriksa 30 sidik jari SHA-256. Pemeriksaan mencakup skema fitur, berkas UNSW, serta nilai fitur, label, ID dan metadata dari tujuh panel. Notebook juga memastikan ID unik dan label sesuai dengan keluarga serangan. Jika muncul `Input mismatch`, periksa input yang disebutkan sebelum melatih model. Jangan mengganti manifes untuk melewati pemeriksaan.

| Panel | Peran | Baris acuan |
|---|---|---:|
| `17train` dan `18train` | Dua sumber pelatihan | 50.000 per sumber |
| `17test` dan `18test` | Pengujian dalam tahun dan lintas tahun | 20.000 per panel |
| `19test` | Uji eksternal CIC-DDoS2019 | 15.997 |
| `extra21` dan `extra02` | 21 Februari dan 2 Maret 2018 | 20.000 per panel |

### 03–08 · Eksperimen awal dan Tabel 1–3

**[03_fit.ipynb](03_fit.ipynb)** membagi setiap sumber menjadi 30.000 baris pelatihan detektor, 10.000 kalibrasi, dan 10.000 pelatihan pemilih risiko. Notebook menghitung probabilitas, perbedaan prediksi, SHAP dan peringkat tinjauan sebelum membuka label target. Lima seed yang digunakan adalah 42, 1, 7, 123 dan 2024. Enam skenario menghasilkan 30 file prediksi di `out_p5/blind/`. Semua path keluaran berikut relatif terhadap `run6/`.

**[04_eval.ipynb](04_eval.ipynb)** mencocokkan ID prediksi dengan label target dan menghitung risiko, cakupan, kalibrasi, kesalahan berkeyakinan tinggi serta biaya. Untuk **Tabel 1**, pilih `budget=10` di `out_p5/metrics.csv` dan kalikan risiko dengan 100. Pemilih tertentu tidak dapat dilatih jika contoh kesalahan tidak cukup. Periksa jumlah seed yang tersedia dan jangan mengganti nilai kosong dengan nol.

**[05_boot.ipynb](05_boot.ipynb)** mengambil 2.000 sampel ulang per skenario, menghitung kembali kuota, dan membandingkan enam pasangan kebijakan. Untuk **Tabel 2**, baca baris `P8-P6` dari `out_p5/bootstrap.csv` bersama jumlah FN berkeyakinan tinggi yang dialihkan di `high_confidence.csv`. Selisih negatif berarti risiko P8 lebih rendah daripada P6.

**[06_bench.ipynb](06_bench.ipynb)** mengukur waktu komputasi P5–P8 pada skenario S3, seed 42, untuk satu aliran dan kelompok 1.024 aliran. S3 di sini berarti skenario ketiga. Hindari proses berat lain ketika mengukur. **Tabel 3** memakai `out_p5/bench.csv`. Ubah detik menjadi milidetik dengan mengalikan 1.000. Catatan mesin dan pengukuran individual tersimpan di `runtime.csv` dan `timing.csv`.

**[07_check.ipynb](07_check.ipynb)** menguji konsistensi kuota, jumlah kesalahan yang tetap otomatis, urutan ID, dan aturan prediksi konformal dengan perhitungan independen pada seed 42. Jika pemeriksaan gagal, pastikan tahap 03–05 berasal dari sesi yang sama.

**[08_report.ipynb](08_report.ipynb)** menyusun lampiran `hasil.md` serta tiga grafik di `gambar6/`. Baca `kalibrasi.png` untuk reliabilitas probabilitas, `risiko.png` untuk hubungan risiko dan cakupan, serta `tinjauan.png` untuk proporsi kesalahan yang berhasil dialihkan.

### 09–13 · Pengujian lanjutan dan Tabel 4–8

**[09_cross.ipynb](09_cross.ipynb)** membandingkan pembagian awal, prediksi di luar fold acak (OOF) dan validasi dengan satu hari ditahan bergantian (LODO). Pada LODO, hari yang diuji juga dikeluarkan dari kalibrasi. Tujuannya menguji apakah tambahan contoh kesalahan membantu pemilih risiko. Tahap ini menghasilkan 50 berkas `pred_*.npz` dan 10 berkas `fold_*.csv` di `out_p5/revision/`. **Tabel 4** juga memakai kolom `meta_errors` dari `out_p5/audit.csv`.

| Tahun sumber | Target 2017 | Target 2018 | Target 2019 | 21 Feb 2018 | 2 Mar 2018 |
|---|---|---|---|---|---|
| 2017 | S1 | S3 | S5 | S7 | S9 |
| 2018 | S4 | S2 | S6 | S8 | S10 |

**[10_transfer.ipynb](10_transfer.ipynb)** melatih ulang kontrol dengan tiga fitur bersama, yaitu durasi, jumlah paket maju, dan jumlah paket balik. Notebook menyelaraskan satuan durasi, menyaring nilai tidak valid dan menghapus vektor duplikat sebelum menguji target CIC dan UNSW-NB15. Hasil 510 kombinasi disimpan di `out_p5/revision/harmonized.csv`. Jangan mencampur kontrol ini dengan model utama 76 fitur.

**[11_diagnostic.ipynb](11_diagnostic.ipynb)** membuka label untuk mengevaluasi sepuluh skenario. Tahap ini mengukur kemampuan mendeteksi kesalahan, membandingkan biaya FN dengan FP dan menilai beban tinjauan jika ambang sumber dipertahankan. P15 memakai label uji sebagai batas retrospektif sehingga tidak dapat dipakai sebagai kebijakan operasional.

| Tabel | Berkas dalam `out_p5/revision/` | Cara membaca |
|---|---|---|
| 5 | `revision_metrics.csv` | Gunakan `dayP6`, `dayP8`, `dayP12`, `dayP14` dan `P15`. Awalan `day` menunjukkan LODO. |
| 6 | `separation.csv` | Rata-ratakan AUROC dan AP per indikator serta subset untuk S3 dan S4. Bulatkan dari angka CSV asli. |
| 7 | `weighted.csv` | Bandingkan biaya `J` untuk P2 dan P16 pada rasio 1, 5, 10, dan 20. |
| 8 | `fixed.csv` | Periksa cakupan, risiko dan selisih beban tinjauan terhadap kuota 10%. |

**[12_stats.ipynb](12_stats.ipynb)** menghitung selisih risiko berpasangan antar-seed, interval kepercayaan dan koreksi Holm di `seed_ci.csv`. Bootstrap blok waktu tersedia di `block_ci.csv`. Keduanya mengukur sumber variasi berbeda.

**[13_revision_report.ipynb](13_revision_report.ipynb)** memeriksa konsistensi hasil lanjutan dengan hasil awal, menyusun `revisi.md` serta membuat `gambar6/diagnosis.png`. Grafik tersebut membandingkan P8 dengan P12 dan menunjukkan kesalahan berkeyakinan tinggi yang dialami kedua detektor.

### 14–16 · Pembanding tambahan, validasi, dan ekspor

**[14_compare.ipynb](14_compare.ipynb)** membandingkan sepuluh kebijakan dengan keputusan dasar XGBoost yang sama. Pembanding mencakup entropi, ansambel, dropout dan aturan konformal. Urutan target dipertahankan karena prediksi dropout memakai aliran angka acak. Lihat `paper6_results/comparisons.csv` untuk setiap kombinasi dan `paper6_results/means.csv` untuk rerata lima seed. **Tabel 9** memakai `risk × 100` dan **Tabel 10** juga memakai `hc_captured` pada S3 serta S4.

**[15_check.ipynb](15_check.ipynb)** memeriksa 500 evaluasi dari 10 skenario × 5 seed × 10 kebijakan. Tahap ini menguji kuota, pengecualian aturan konformal P20B, dan konsistensi risiko dengan jumlah FP dan FN. Hasil `paper6_results/paired.csv` berisi 80 ringkasan selisih P8 terhadap delapan pembanding.

**[16_perbandingan.ipynb](16_perbandingan.ipynb)** membandingkan 36 CSV dengan salinan hasil localhost yang disertakan saat notebook dibuat. Setiap tabel dipasangkan berdasarkan kunci seperti skenario, seed, kebijakan dan kuota. Urutan baris boleh berbeda. Teks harus sama, nilai kosong harus berpasangan dan toleransi angka memakai selisih absolut `1e-8` tanpa toleransi relatif. Waktu CPU dibandingkan terpisah.

| Berkas di `run6/` | Tindakan |
|---|---|
| `ringkasan.csv` | Periksa status semua tabel, jumlah baris dan selisih maksimum. |
| `selisih.csv` | Telusuri sel yang berbeda melalui kunci, nama kolom, nilai lokal, dan nilai percobaan. Jika struktur tabel berbeda, lihat ringkasan dahulu. |
| `benchmark.csv` | Bandingkan performa mesin untuk ukuran kelompok dan kebijakan yang sama. |
| `hasil_paper6.zip` | Unduh dari Jupyter untuk membawa hasil, laporan, gambar dan perbandingan ke localhost. Panel mentah dan cache prediksi tidak disertakan. |

Tahap 16 tidak mengunggah data secara otomatis atau mengubah `paper6.md`. Jika hasil lokal diperbarui setelah notebook dibuat, acuan yang tertanam tetap mewakili versi sebelumnya. Kesamaan input dan seed belum menjamin kesamaan numerik pada mesin berbeda.

## Jika proses berhenti

- Periksa `run6/stage` untuk melihat tahap terakhir yang selesai. `run6/durasi.jsonl` mencatat waktu eksekusi tiap tahap.
- Tahap 03, 09, 10 dan 14 memiliki checkpoint per sumber dan seed. Tahap 05 menyimpan hasil per skenario. Jika terputus, jalankan ulang semua sel notebook yang sama. Unit yang belum selesai akan dihitung ulang.
- Saat pengecekan progres mencapai 25 menit, notebook berhenti sebelum memulai unit berikutnya. Satu unit yang sedang berjalan dapat memakan waktu lebih lama. Tidak ada jaminan batas 30 menit. Tahap 01 dapat memakai kembali objek S3 yang sudah diunduh, tetapi preprocessing dimulai lagi jika terhenti.
- Jika mengganti data, kode atau versi pustaka, simpan atau ganti nama folder `run6/` lama terlebih dahulu. Mulai ulang dari 01 di folder kerja bersih agar checkpoint lama tidak tercampur dengan eksperimen baru.
