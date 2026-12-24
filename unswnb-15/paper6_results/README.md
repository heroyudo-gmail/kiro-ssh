# Paper 6 — perbandingan metode penentuan prioritas tinjauan

Jalankan dari direktori unswnb-15 sesudah menyiapkan panel dan prediksi melalui [alur eksperimen](../notebook5/README.md), termasuk p09_cross.py dan p11_diagnostic.py. Skrip membaca pembagian sumber di out_p5/split17.csv dan split18.csv, panel di notebook_xai/local_data dan out_p5/revision, 50 berkas prediksi, serta revision_metrics.csv. Gunakan lingkungan [dependensi eksperimen](../notebook5/requirements.txt) dengan threadpoolctl.

~~~powershell
python notebook6/localhost/p14_compare.py
python notebook6/localhost/p15_check.py
~~~

- comparisons.csv menyimpan hasil per skenario, benih dan kebijakan. risk dan coverage berupa proporsi. review, fp, fn dan hc_captured berupa hitungan. hc_total adalah jumlah serangan dengan probabilitas serangan XGBoost paling tinggi 0,05. changed_vs_P1 menghitung anggota selisih simetris dua daftar tinjauan.
- means.csv merangkum rerata lima benih per panel. Jika tidak ada keputusan otomatis, risiko tidak terdefinisi. Periksa jumlah benih valid sebelum menafsirkan rerata.
- paired.csv memuat selisih P8 dikurangi pembanding pada kuota sama. delta_pp dalam poin persentase, delta_hc dalam jumlah FN berkeyakinan tinggi yang dialihkan. low dan high adalah batas interval t 95% deskriptif antarlima benih, tanpa koreksi multipel. Semua benih menggunakan panel yang sama.

P8 dan P12 menggunakan pemilih LODO dari Tabel 5. P17 mengurutkan entropi XGBoost. P18 memakai entropi rerata probabilitas lima jaringan. P19 memakai entropi rerata 30 prediksi dengan dropout aktif. P20B menerapkan aturan B konformal per kelas. P20Q menambahkan batas kuota dan prioritas P1 dalam tiap kelompok. P22 mengurutkan margin logit XGBoost terkecil. P21 (SelectiveNet) tidak diuji. Semua keputusan otomatis tetap memakai XGBoost. Perbandingan ini mengevaluasi pengalihan aliran, tanpa mengukur hasil koreksi oleh analis.

Urutan panel dan benih dikunci dalam skrip agar aliran acak dropout dapat direproduksi. Semua metode tambahan diuji setelah hasil awal diketahui. Rujukan metode dan batas adaptasi tercantum dalam [paper6.md](../paper6.md).
