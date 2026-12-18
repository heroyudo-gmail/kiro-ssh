# Hasil eksperimen lanjutan Paper 4

Jalankan [notebook 33](../../notebook4/33_evaluasi_lanjutan.ipynb) untuk menghitung ulang. Semua percobaan memakai rekaman lama. Hasil di sini bersifat eksploratif.

| Pertanyaan | Berkas |
|---|---|
| Apakah kelas terpisah pada skor sumber? | [Per benih](diagnostics.csv), [rerata](domains.csv), [grafik](../../figure-p4/p3_scores.png) |
| Bagaimana pengaruh sampling dan verifikasi? | [Ringkasan](summary.csv), [per benih](runs.csv), [kontras](paired.csv), [log](decisions.csv), [permintaan](queries.csv) |
| Bisakah perubahan ambang memulihkan deteksi? | [Ringkasan](threshold_summary.csv), [per benih](thresholds.csv), [kontras](threshold_pairs.csv), [perubahan](threshold_changes.csv) |
| Apakah pemantau mendeteksi perubahan? | [Kalibrasi](tuning.csv), [sinyal](alarms.csv), [jeda](lags.csv) |

Pada CIC 16 dengan kuota 1%, M4 mencapai MCC 0,6300 ketika kandidat berasal dari skor penyesuaian dan prediksi aktif konstan diberi nilai pembanding nol hanya pada verifikasi dua kelas. Skor bersifat retrospektif bila memakai kolom oracle dalam diagnostics.csv. Nilai oracle tidak digunakan untuk mengambil keputusan. Perhatikan juga jumlah benih valid dan frekuensi sinyal kontrol. Nilai kosong pada MCC, interval, ukuran efek, dan jeda menunjukkan besaran yang tidak terdefinisi atau tidak teramati.
