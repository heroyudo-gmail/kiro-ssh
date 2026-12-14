# Paper 3 — Eksperimen streaming lokal

Untuk meninjau hasil tanpa menjalankan ulang eksperimen, buka [laporan Paper 3](../out_p3/hasil_paper3.md). Versi pustaka dan hash ketiga modul tersedia di [environment.json](../out_p3/environment.json).

| Urutan | Notebook | Modul | Fungsi |
|---|---|---|---|
| 1 | [30_drift_detector_local.ipynb](30_drift_detector_local.ipynb) | [p3_data.py](p3_data.py) | Membaca enam CSV, menyelaraskan fitur dan membuat cache |
| 2 | [31_streaming_adaptation.ipynb](31_streaming_adaptation.ipynb) | [p3_stream.py](p3_stream.py) | Menghitung sinyal, menjalankan M0–M5, mengevaluasi M6 per blok dan melatih ulang model pembanding |
| 3 | [32_statistical_analysis.ipynb](32_statistical_analysis.ipynb) | [p3_report.py](p3_report.py) | Memeriksa hasil, menghitung statistik dan membuat grafik |
| 4 | [33_evaluasi_lanjutan.ipynb](33_evaluasi_lanjutan.ipynb) | [Diagnosis](p3_revision.py), [ambang](p3_thresholds.py), [pemantau](p3_monitors.py) | Menguji lima strategi, V1–V4, dua ruang ambang, lima pemantau dan enam skenario |
| 5 | [34_validasi_temporal.ipynb](34_validasi_temporal.ipynb) | [Validasi](p3_holdout.py), [audit](audit34.py) | Validasi dua hari CIC, orientasi skor, sensitivitas MCC, biaya label dan audit irisan |

Untuk tahap akhir, lihat [panduan reproduksi dan hasil validasi](../out_p3/validation/README.md). Gunakan Python 3.14.0 dan [daftar versi pustaka](requirements-paper3.txt). Tahap 34 juga memerlukan CSV CIC 21 dan 28 Februari 2018 di direktori yang sama dengan berkas tanggal 14–16. Simpan berkas kode dan hasil tanpa konversi otomatis akhir baris karena protokol memeriksa hash byte.

Notebook 33 bisa dijalankan langsung jika cache serta keluaran 30 lokal dan 31 masih lengkap. Hasilnya ada di [revision](../out_p3/revision/README.md). Untuk perbandingan pemantau, River 0.27.0 dipasang khusus di folder lokal _river. Jika menyalin kode ke komputer lain, pasang river==0.27.0 pada lingkungan Python yang digunakan. Versi pustaka utama mengikuti [environment.json](../out_p3/environment.json).

Jalankan sel dari atas ke bawah. Jika cache sudah tersedia, mulai dari 31. Jika hanya ingin memperbarui ringkasan dan grafik dari hasil yang tersedia, cukup jalankan 32. Menjalankan ulang akan menulis kembali keluaran terkait di `../out_p3/` dan `../folder3/`.

Data masukan tetap di lokasi bersama, relatif terhadap folder ini.

- `../../CICDDoS2018/data/` untuk CIC tanggal 14–16 Februari 2018.
- `../data/UNSW_NB15_training-set.csv` untuk UNSW-NB15.
- `../notebooks/aws_labeled/` untuk dua CSV AWS berlabel.

Ketiga notebook lokal tidak memerlukan koneksi AWS. [PoC SageMaker](arsip/30_drift_detector_poc.ipynb) disimpan untuk riwayat pengembangan. Notebook arsip memiliki operasi S3 dan tidak digunakan untuk hasil lokal.
