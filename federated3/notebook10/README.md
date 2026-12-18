# Analisis lokal keandalan prediksi federatif

Buka [paper10.ipynb](paper10.ipynb) dari direktori ini. Mode awal membaca [lampiran](hasil.md) dan tiga grafik. Untuk melatih ulang jalankan dari terminal atau aktifkan RUN_ALL pada notebook. Pilih satu cara agar berkas tidak ditulis oleh dua proses. Proses penuh akan memperbarui artefak di out_p10 dan figure-p10. Naskah tidak ditimpa.

## Data masukan

Direktori relatif ../../federated2/notebooks/p8_cache/ harus berisi pasangan NPZ train dan test untuk cic2017, cic2018, cic2019. Setiap berkas berisi X dengan 76 fitur, y biner, dan feats dengan nama kolom. Unduhan dataset mentah saja belum memuat konversi panel ini. Samakan SHA-256 dengan sumber.sha256 sebelum membandingkan angka. Tidak ada pengiriman data ke layanan eksternal.

## Langkah

Gunakan Python 3.14.0 dan pustaka dalam requirements.txt. Jalankan berurutan dan hentikan bila suatu langkah gagal. Jangan menonaktifkan assert.

```powershell
python -m pip install -r requirements.txt
python -B prepare.py
python -B models.py
python -B experiment.py
python -B forecast.py
python -B verify.py
python -B report.py
```

Uji terbatas dapat dijalankan dengan `python -B experiment.py --pilot` setelah persiapan data. Untuk melanjutkan pelatihan yang terputus gunakan `python -B experiment.py --resume` hanya jika data, kode dan konfigurasi tidak berubah. Versi ini melewati folder yang sudah memiliki performance.csv.

## Hasil

- prepare.py mencatat berkas masukan, hash, manifest ID, audit duplikasi dan panel per klien. Kolom seen, other_client dan conflict saling tumpang tindih. Hasil dibangun ulang dari enam berkas CIC, tanpa menggunakan bobot lama.
- models.py mengimplementasikan MLP, satu epoch Adam serta Integrated Gradients pada logit. Pemeriksaan aditivitas menggunakan masukan acuan nol untuk jaringan tanpa bias awal. Pada jaringan terlatih galat integrasi dilaporkan dalam ig.csv.
- experiment.py membangun lima urutan 20 fase. Kode S2K1, S2K2 dan S2K3 menunjukkan klien yang mengalami perubahan. Berkas phase_t.npz memakai kunci klien_model_indeks. Bobot bersama M0, M2, M4 disimpan sekali dengan awalan 1. predictions.npz memakai klien_faseEvaluasi_model. Indeks 5 menunjukkan M2 versi satu langkah lebih lama. Hasil tahap 20 disimpan tetapi tidak memiliki evaluasi berikutnya.
- forecast.py membentuk prakiraan untuk fase 11–20. File source_records.csv berisi informasi yang tersedia saat prakiraan, tanpa target aktual. Gunakan kombinasi sc, seed, c, t sebagai kunci, dan forecast.csv untuk evaluasi retrospektif. Skor B0–B5 adalah prakiraan Brier, bukan probabilitas kebenaran satu peringatan.
- verify.py memeriksa seluruh ID, Brier, FP dan FN. Bobot versi 1, 10, 19 diuji ulang, begitu juga acuan model beku dan pengaruh label yang belum tersedia pada titik 10, 15, 19.
- report.py menyusun hasil.md dan tiga grafik. Timing bergantung perangkat. CSV serta bobot berada di ../out_p10/ yang tidak disertakan dalam Git.

## Perluasan eksperimen

Setelah tahap utama, jalankan urutan berikut dari notebook10. Notebook menyediakan sakelar RUN_EXTENSION secara terpisah. Untuk replikasi bersih gunakan direktori keluaran baru tanpa artefak sebelumnya. extend.py dan days.py melewati hasil yang sudah tersedia. Jangan menggunakan ulang hasil jika sumber atau kode berubah.

```powershell
python -B metadata.py
python -B extend.py
python -B days.py
python -B analysis10.py
python -B timing.py
python -B appendix.py
```

metadata.py membutuhkan sepuluh CSV harian *TrafficForML*.csv pada ../../CICDDoS2018/data/. Periksa nama kolom dan tanggal sebelum menggunakan edisi lain. extend.py memproses bobot awal dan melatih S5. days.py merekonstruksi S3 dan S4 dan menjalankan lima seed masing-masing. analysis10.py membuat new_predictions.csv, new_summary.csv, ig2.csv dan review2.csv. timing.py mengukur ekstraksi sinyal pada CPU lokal. appendix.py menguji kembali angka utama B3 dan B4 dan menyusun [lampiran tambahan](tambahan.md). Verifikasi bobot oleh verify.py berlaku untuk lima urutan awal.

## Batas penggunaan

Lima urutan awal menyimulasikan prevalensi. S3 menggunakan hari pengamatan hanya pada K2. S4 dan S5 menyimulasikan perubahan keluarga dan ukuran paket pada K2. Panel acuan berisi 256 kasus per klien. Interpretasi kejadian penurunan memakai kenaikan Brier pada kumpulan aliran yang sama. Angka peninjauan mengukur pemilihan klien tanpa pengukuran perbaikan setelah intervensi.
