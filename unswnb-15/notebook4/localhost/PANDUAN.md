# Paper 4

| Lingkungan | Mulai dari | Petunjuk |
|---|---|---|
| Lokal | [paper4.ipynb](paper4.ipynb) | [Panduan localhost](README.md) |
| AWS SageMaker | [01_lingkungan.ipynb](../sagemaker/01_lingkungan.ipynb) sampai [12](../sagemaker/12_kirim_s3.ipynb) | Petunjuk ada di notebook 01 |

Salin 12 notebook SageMaker ke folder yang sama lalu jalankan sesuai nomor. Kode eksperimen, dependensi yang perlu diinstal, kamus kolom dan arsip acuan sudah dimasukkan dalam notebook. Pertahankan nama dan metadata 01_lingkungan.ipynb.

Letakkan MachineLearningCSV.zip, tiga CSV tanggal 14 sampai 16 Februari 2018, Portmap.csv dan UDPLag.csv di subfolder data atau isi S3_DATA pada 01 dengan URI prefix S3 yang memuat keenam file tersebut. Struktur data repo juga didukung. Notebook membuat folder run4 saat dijalankan.

## Hasil SageMaker melalui S3

1. Jalankan 01 sampai 12 di SageMaker. Notebook 12 mengunggah satu ZIP per percobaan ke `s3://ssh-detection-features-232032302717/paper4/sagemaker/` di ap-southeast-1.
2. Di komputer lokal, buka [01_tarik_s3.ipynb](01_tarik_s3.ipynb). Pilih URI dari tahap 12 atau biarkan kosong untuk arsip terbaru.
3. Buka [paper4.ipynb](paper4.ipynb) dan jalankan dari awal dengan train_models = False untuk melihat pilihan aktif.

Tahap 11 membandingkan dengan arsip localhost.zip. Setelah diunduh, hasil dibandingkan ulang dengan 21 CSV di unswnb-15/out_p4 saat ini. Bila ada perbedaan di luar toleransi absolut 1e-8, laporan menggunakan seluruh tabel dan grafik SageMaker. Bila cocok, laporan menggunakan hasil lokal. Pilihan berlaku untuk paper4.ipynb. Skrip CLI tetap memakai lokasi lokal semula.

## Durasi dan checkpoint

Jalankan satu notebook pada satu waktu dengan direktori kerja yang sama. 01 memulai sesi baru. Untuk melanjutkan, jalankan semua sel dari notebook yang terhenti tanpa mengulang 01. Jika data atau versi paket berubah, mulai ulang dari 01.

| Tahap | Pekerjaan | Checkpoint |
|---|---|---|
| 01 | Lingkungan dan unduhan | Per objek S3 dengan ETag dan ukuran |
| 02 dan 03 | Preprocessing dan verifikasi | Per CSV dan per panel |
| 04 dan 05 | Transfer dua arah | Per arah dan seed |
| 06 | Laporan | Per notebook |
| 07 | Audit | Per hari dan seed |
| 08 | Penghapusan fitur | Per arah dan seed |
| 09 | SlowHTTPTest | Per 40.000 baris |
| 10, 11, 12 | Gambar, perbandingan, upload | Per notebook |

Target 30 menit berlaku per eksekusi. Timer dimulai setelah sel instalasi. Di Linux, peringatan dijadwalkan pada menit 25 dan interupsi Python pada menit 29. Library native atau I/O dapat menunda interupsi. Jika batas tercapai di tengah unit, unit tersebut diulang. Cek catatan run4/durasi.jsonl. Jangan menghapus run4 selama eksperimen. Jika koneksi putus saat upload, periksa objek di S3 sebelum mengulang tahap 12.

## Catatan reproduksibilitas

Prediksi Random Forest paralel dapat berbeda sangat kecil di sekitar ambang 0,5. Dalam uji lokal dengan satu model, 10 panggilan prediksi dengan n_jobs=5 menunjukkan rentang probabilitas maksimum 2,22e-16 dan perubahan kelas pada tiga sampel. Selisih metrik tidak selalu disebabkan oleh perbedaan mesin. Pertahankan n_jobs=5 untuk mengikuti eksperimen asal. Periksa ringkasan dan selisih tahap 11 sebelum memakai hasil.
