# Paper 4

Buka paper4.ipynb. Mode awal membangun ulang tabel dan empat gambar dari CSV per seed dan hasil audit di ../out_p4. Untuk pengulangan penuh, aktifkan prepare_data dan train_models. Data mentah dan kamus alias tetap mengikuti [petunjuk data](../notebook_xai/README.md).

Urutan CLI dari folder ini

```
python p4_prepare.py
python p4_experiment.py
python p4_audit.py
python p4_attrition.py
python p4_report.py
python p4_local.py
python p4_diagnostics.py
```

Untuk mengulang penelusuran SlowHTTPTest tanpa pelatihan, jalankan `python p4_attrition.py` setelah tersedia panel asli, data mentah 16 Februari, files.csv, schema.json dan audit_metadata.csv. Hasil audit_attrition.csv dan audit_overlap.csv ada di ../out_p4. Skrip memeriksa kesamaan urutan 20.000 ID dan label biner dengan panel uji tersimpan.

Tiga langkah terakhir cukup untuk keluaran tersimpan. Grafik masuk ke ../figure-p4. Jika data berubah, selaraskan ulang naskah dengan ../out_p4/tables.json dan audit_*.csv. Audit mencocokkan label 2018 melalui hash, melatih ulang model untuk analisis skor dan menguji penghapusan lima fitur dengan urutan kolom tetap. Ambang oracle hanya untuk diagnosis retrospektif. Jangan gunakan hasil oracle dalam pemilihan model. Untuk mengulang audit saja dari panel dan hasil utama yang sudah tersedia, jalankan p4_audit.py lalu p4_diagnostics.py.
