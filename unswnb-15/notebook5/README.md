# Replikasi evaluasi prediksi selektif

Buka [notebook](paper5.ipynb) pada folder notebook5. Mode awal menampilkan [hasil utama](hasil.md), [pengujian tambahan](revisi.md) dan empat gambar tersimpan tanpa pelatihan. Untuk menjalankan seluruh eksperimen, aktifkan RUN_ALL dan RUN_REVISION lalu jalankan sel berurutan. Alternatifnya gunakan urutan terminal di bawah. Jangan menjalankan kedua jalur bersamaan karena keduanya menulis ke lokasi yang sama.

## Lingkungan dan data

Gunakan Python 3.14.0 dan instal pustaka di [requirements.txt](requirements.txt) pada lingkungan virtual. Versi yang dicatat mengikuti pengujian lokal Windows 11. Seluruh perintah dijalankan dari direktori notebook5. Data mentah tidak disertakan dalam kode.

| Sumber | Lokasi relatif dari notebook5 |
|---|---|
| [CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html) | `../notebook_xai/local_data/MachineLearningCSV.zip` |
| [CSE-CIC-IDS2018](https://www.unb.ca/cic/datasets/ids-2018.html) | `../../CICDDoS2018/data/` berisi CSV TrafficForML_CICFlowMeter tanggal 14, 15, 16, 21 Februari serta 2 Maret 2018 |
| [CIC-DDoS2019](https://www.unb.ca/cic/datasets/ddos-2019.html) | `../../CICDDoS2019/data/CIC-DDoS2019-Dataset/03-11/` berisi Portmap.csv dan UDPLag.csv |
| [UNSW-NB15](https://research.unsw.edu.au/projects/unsw-nb15-dataset) | `../data/UNSW_NB15_testing-set.csv` |

Direktori notebook_xai/local_data cukup berisi arsip mentah saat pertama kali dijalankan. Kamus alias dan urutan 76 fitur tersimpan di [p5_schema.json](p5_schema.json). Skrip tidak memerlukan naskah atau notebook penelitian lain.

## Urutan lengkap

Skrip Python untuk Paper 6 berada di [notebook6/localhost](../notebook6/localhost/README.md). Jalankan perintah berikut dari notebook5.

```powershell
python -m pip install -r requirements.txt
python -B ../notebook6/localhost/p01_days.py
python -B ../notebook6/localhost/p02_verify.py
python -B ../notebook6/localhost/p03_fit.py
python -B ../notebook6/localhost/p04_eval.py
python -B ../notebook6/localhost/p05_boot.py
python -B ../notebook6/localhost/p06_bench.py
python -B ../notebook6/localhost/p07_check.py
python -B ../notebook6/localhost/p08_report.py
python -B ../notebook6/localhost/p09_cross.py
python -B ../notebook6/localhost/p10_transfer.py
python -B ../notebook6/localhost/p11_diagnostic.py
python -B ../notebook6/localhost/p12_stats.py
python -B ../notebook6/localhost/p13_revision_report.py
```

Berhenti jika ada perintah gagal. Jalankan Python tanpa opsi optimasi karena skrip menggunakan assert. p01_days.py membangun lima panel NPZ awal bila belum ada serta dua panel tambahan. Panel yang sudah ada diperiksa terhadap hasil rekonstruksi tanpa menimpanya. p02_verify.py membandingkan 30 nilai SHA-256 dengan [manifes](inputs.sha256). Hash setiap larik memperhitungkan bentuk, tipe data dan isi biner berurutan C. Teks dinormalisasi ke akhir baris LF. Jika pemeriksaan gagal, periksa versi dataset dan pustaka sebelum melanjutkan. Jangan mengganti manifes untuk mengabaikan perbedaan.

## Hasil awal

Hasil lokal di ../out_p5/ berisi inputs.csv (SHA-256), split17.csv dan split18.csv, 30 berkas blind/ tanpa label aktual, serta CSV agregat dan per seed. Peringkat nol adalah prioritas tertinggi. Kasus ditunda jika peringkat kurang dari floor(N × kuota). Rekonstruksi prediksi awal dengan p >= 0,5. Nilai peringkat −1 menandai pemilih yang tidak dapat dilatih. Pada S2, S4 dan S6 seed 42 tidak disertakan untuk P5–P8. P10 merupakan analisis eksploratif tambahan.

metrics.csv melaporkan risiko, AURC dan kesalahan pada enam kuota. high_confidence.csv dan overlap.csv memakai kuota 10%. calibration.csv berisi evaluasi probabilitas dan ambang MCC. conformal.csv memisahkan cakupan label dari cakupan otomatis. bootstrap.csv berisi selisih dalam proporsi, kalikan dengan 100 untuk poin persentase. cost.csv meliputi seluruh kuota dan rasio biaya. timing.csv menyimpan waktu dalam detik. runtime.csv memuat lingkungan dan puncak memori proses. Waktu berubah mengikuti beban CPU.

Skrip pemeriksaan menguji kembali keputusan pada kuota 10% dan menghitung himpunan konformal secara independen melalui kuantil untuk seed 42. Skrip laporan menghasilkan tiga PNG di ../figure-p5/ dan tabel di hasil.md. Gambar 1 ditulis sebagai Mermaid di paper6.md.

## Pengujian tambahan

- `python -B ../notebook6/localhost/p09_cross.py` membentuk 50 berkas prediksi pada sepuluh skenario dan lima seed. Hari atau fold yang ditahan tidak masuk bagian kalibrasi. Skor disimpan sebelum penggabungan label.
- `python -B ../notebook6/localhost/p10_transfer.py` melatih ulang kontrol tiga fitur dengan tambahan ../data/UNSW_NB15_testing-set.csv. Berkas ini hanya dipakai sebagai target.
- `python -B ../notebook6/localhost/p11_diagnostic.py` menghitung diagnosis, P15, P16, ambang tetap dan jendela. AUROC dan AP hanya terdefinisi ketika kedua kelas kesalahan hadir.
- `python -B ../notebook6/localhost/p12_stats.py` menghitung interval antar-seed, koreksi Holm dan bootstrap blok bersyarat pada keputusan yang disimpan.
- `python -B ../notebook6/localhost/p13_revision_report.py` memeriksa ulang hasil awal, kemudian menghasilkan [lampiran revisi](revisi.md) dan diagram diagnosis.

Seluruh analisis berjalan lokal. Berkas di out_p5 tidak disertakan dalam Git. Jangan menggabungkan hasil antarulang jika input atau kode berubah. Kolom mode day berarti leave-one-day-out, oof berarti lima fold acak, base berarti pemisahan awal. Iterasi ulang tidak menimpa naskah.
