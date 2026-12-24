# Paper 4 di localhost


Buka paper4.ipynb. Mode awal membangun ulang tabel dan empat gambar dari CSV per seed dan hasil audit di ../../out_p4. Untuk pengulangan penuh, aktifkan prepare_data dan train_models. Data mentah dan kamus alias tetap mengikuti [petunjuk data](../../notebook_xai/README.md).

Urutan CLI dari folder ini

```
python p4_prepare.py
python p4_experiment.py
python p4_report.py
python p4_audit.py
python p4_attrition.py
python p4_local.py
python p4_diagnostics.py
```

Untuk mengulang penelusuran SlowHTTPTest tanpa pelatihan, jalankan `python p4_attrition.py` setelah tersedia panel asli, data mentah 16 Februari, files.csv, schema.json dan audit_metadata.csv. Hasil audit_attrition.csv dan audit_overlap.csv ada di ../../out_p4. Skrip memeriksa kesamaan urutan 20.000 ID dan label biner dengan panel uji tersimpan.

Skrip p4_report.py, p4_local.py dan p4_diagnostics.py cukup untuk keluaran tersimpan. Grafik masuk ke ../../figure-p4. Jika data berubah, selaraskan ulang naskah dengan ../../out_p4/tables.json dan audit_*.csv. Audit mencocokkan label 2018 melalui hash, melatih ulang model untuk analisis skor dan menguji penghapusan lima fitur dengan urutan kolom tetap. Ambang oracle hanya untuk diagnosis retrospektif. Jangan gunakan hasil oracle dalam pemilihan model. Untuk mengulang audit saja dari panel dan hasil utama yang sudah tersedia, jalankan p4_audit.py lalu p4_diagnostics.py.

## Pilihan hasil dari S3

Buka [01_tarik_s3.ipynb](01_tarik_s3.ipynb) setelah tahap 12 di SageMaker. Gunakan profil AWS yang dapat membaca objek dan mendaftar isi prefix untuk pencarian terbaru. Notebook memerlukan hasil lokal di ../../out_p4.

Unduhan yang lolos verifikasi SHA-256, pemeriksaan kelengkapan dan skema disimpan di hasil_s3/. Tiap folder berisi perbandingan_lokal.csv, selisih_lokal.csv dan pilihan.json. File hasil_s3/aktif.json menunjuk percobaan aktif. Kegagalan unduhan tidak mengganti pilihan sebelumnya. Untuk kembali ke laporan lokal manual, ganti nama aktif.json. Setelah melatih ulang lokal, jalankan ulang 01_tarik_s3.ipynb untuk memperbarui perbandingan.

## Konfigurasi AWS

Tujuan bawaan adalah `s3://ssh-detection-features-232032302717/paper4/sagemaker/` di ap-southeast-1. Untuk menggantinya, atur variabel lingkungan P4_BUCKET, P4_PREFIX dan P4_REGION secara konsisten di kedua mesin sebelum menjalankan notebook. Jika modul sudah dimuat, restart kernel. Gunakan konfigurasi AWS bawaan boto3 tanpa menyimpan kunci di notebook.
