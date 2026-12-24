# Reproduksi Paper 6 di localhost

[Naskah Paper 6](../../paper6.md) menggunakan 15 skrip. Jalankan p01 sampai p08 untuk eksperimen awal, p09 sampai p13 untuk pengujian lanjutan, lalu p14 dan p15 untuk perbandingan kebijakan dan pemeriksaan hasil.

Lihat [panduan data dan lingkungan](../../notebook5/README.md) untuk menyiapkan input. Jalankan dari notebook6/localhost dengan Python 3.14. Hentikan urutan jika salah satu langkah gagal.

```powershell
python -m pip install -r ../../notebook5/requirements.txt
python -B p01_days.py
python -B p02_verify.py
python -B p03_fit.py
python -B p04_eval.py
python -B p05_boot.py
python -B p06_bench.py
python -B p07_check.py
python -B p08_report.py
python -B p09_cross.py
python -B p10_transfer.py
python -B p11_diagnostic.py
python -B p12_stats.py
python -B p13_revision_report.py
python -B p14_compare.py
python -B p15_check.py
```

Skema fitur dan manifes input tetap di ../../notebook5/. Skrip membaca panel dari ../../notebook_xai/local_data/, menyimpan hasil antara di ../../out_p5/, serta menulis lampiran hasil.md dan revisi.md di ../../notebook5/. Dua tahap terakhir menghasilkan [tabel perbandingan Paper 6](../../paper6_results/README.md). Menjalankan kembali skrip dapat mengganti hasil yang sudah ada.
