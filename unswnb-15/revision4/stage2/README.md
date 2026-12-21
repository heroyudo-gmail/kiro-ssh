# Paper 4 — evaluasi pembaruan berulang di localhost

Dari direktori unswnb-15, siapkan [cache tahap pertama](../README.md) dan berkas CSE-CIC-IDS2018 tanggal 1 dan 2 Maret di ../CICDDoS2018/data. Gunakan dependensi yang sama dengan tahap pertama.

```powershell
python notebook3/p4_march.py
python notebook3/p4_stage2.py
python notebook3/p4_stage2_audit.py
```

Skrip pertama mengganti dua cache Maret, skrip kedua mengganti hasil simulasi tahap kedua, dan skrip terakhir memeriksa jejak permintaan sebelum menghitung statistik. Kode 301 dan 302 berarti 1 dan 2 Maret 2018. Kode lain menyatakan tanggal Februari. Data mentah dan cache tidak disertakan dalam keluaran. [Hash CSV Maret](march.csv) dan [hash program serta cache](manifest.json) mengidentifikasi masukan lokal.

Setiap hari dimulai dengan model sumber baru pada ambang 0,5. Sinyal CUSUM menggunakan acuan 5.000 dan kalibrasi 12.000 aliran sumber di luar 30.000 aliran pelatihan. Statistik rata-rata jarak Wasserstein sembilan fitur yang dinormalisasi dihitung pada 1.000 aliran terakhir setiap 250 aliran. CUSUM mengurangi rerata acuan dan setengah simpangan baku per langkah. Batasnya lima simpangan baku. Setelah alarm, pemantau menunggu 1.250 aliran sebelum kembali aktif.

Pada alarm, pilih 90 aliran acak tanpa pengembalian dari jendela terakhir untuk kelompok baru. Bagikan bergantian ke penyesuaian dan verifikasi. Jika cakupan belum cukup, kumpulkan label pada alarm berikutnya sebanyak empat kali defisit kelas terbesar dengan batas 20 sampai 120 dan sisa kuota harian. Defisit dihitung terhadap 10 normal dan 10 serangan di penyesuaian serta 35 normal dan 10 serangan di verifikasi. Angka empat adalah heuristik. Keputusan hanya menggunakan label yang sudah tiba. Sesudah keputusan, kedua kelompok dikosongkan. Tidak ada permintaan jika label akan tiba setelah sesi berakhir. Tidak ada pembaruan retroaktif.

## Pembanding dan keluaran

- full menggunakan CUSUM, permintaan adaptif, aturan orientasi dan pelatihan ulang tahap pertama serta verifikasi terhadap keputusan aktif.
- static mempertahankan prediksi sumber. periodic mengganti alarm dengan jadwal mulai indeks 1.000 setiap 1.250 aliran. fixed mempertahankan 90 permintaan per alarm hingga kuota tersisa lebih kecil, dengan akumulasi yang sama.
- no_gate tetap meminta label dan memerlukan cakupan kelas yang sama. Setelah itu kandidat langsung digunakan tanpa uji MCC dan Wilson. Ini mengisolasi keputusan penerimaan, bukan biaya memperoleh label.
- no_reverse dan no_refit masing-masing mengganti tindakan yang dihilangkan dengan pencarian ambang skor asli. threshold_only menghilangkan keduanya.
- [Hasil tiap kombinasi](runs.csv) mencakup matriks kebingungan, MCC biasa, MCC dengan konvensi nol, recall, FPR dan label aktual. [Jejak](events.csv) mencatat indeks lokal mulai nol, batas request eksklusif dan indeks ready pertama yang dapat memakai kandidat. ID pada posisi genap mulai nol adalah penyesuaian. Nilai deploy kosong berarti belum ada kandidat.
- [Rerata harian](daily.csv) memberi bobot sama kepada model dan benih. [Perbandingan](paired.csv) menggunakan selisih MCC dengan konvensi nol antara full dan setiap pembanding pada tujuh hari, terpisah untuk tiap kuota. Uji dua sisi membalik tanda selisih dengan seluruh 128 kemungkinan, lalu koreksi Holm pada 14 perbandingan. Simetri selisih dan independensi hari merupakan asumsi yang belum terjamin. Hasil bersifat eksploratif.
