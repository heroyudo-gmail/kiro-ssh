# Paper 4 — Hasil eksperimen lokal

**Kesimpulan utama.** Sinyal perubahan muncul setelah kedua perpindahan domain, tetapi M5 tidak menerima pembaruan pada konfigurasi yang diuji. Performa M5 identik dengan model statis. Data ini belum mendukung klaim bahwa kalibrasi berbasis pergeseran memperbaiki MCC. Hasil ini merupakan evaluasi pemutaran ulang, tanpa pengambilan trafik langsung.

## Rancangan yang benar-benar dijalankan

- Enam CSV lokal dibaca tanpa S3. Daftar berkas, SHA-256 dan jumlah baris ada di [inputs.json](inputs.json). Hanya fitur aliran dan label dasar dipakai. Kolom prediksi AWS tidak digunakan.
- Durasi dalam mikrodetik. Dua laju dihitung ulang secara konsisten sebagai byte arah maju dan paket arah balik per detik. Ini berbeda dari sebagian pemetaan notebook 21. Durasi nonpositif dan nilai tidak valid dibuang. Vektor sembilan fitur yang memiliki label bertentangan dalam satu berkas dikeluarkan. Duplikat dibuang dengan prioritas berkas CIC, UNSW, lalu AWS. Pembersihan ini dilakukan sebelum pemutaran ulang dan menggunakan label untuk audit konflik. Distribusi setelah penyaringan dapat berbeda dari trafik asli.
- CIC 14 Februari 2018 dibagi acak tanpa pengembalian per seed menjadi 30.000 baris pelatihan, 5.000 acuan, 12.000 kalibrasi, 6.000 segmen awal dan 18.000 kontrol. Pemisahan berdasarkan vektor fitur, tanpa jaminan pemisahan sesi. XGBoost memakai 100 pohon, kedalaman 5, laju belajar 0,1. Lima seed adalah 13, 42, 101, 202 dan 303.
- Empat aliran uji berukuran 18.000. Aliran campuran memakai masing-masing 6.000 contoh acak CIC, UNSW-NB15 dan AWS. Kontrol memakai CIC dari hari yang sama. Dua aliran lain masing-masing mengambil 18.000 baris tanpa pengembalian dengan seed tetap 310, diurutkan berdasarkan waktu selesai hasil penjumlahan timestamp dan durasi. Pada 15 Februari digunakan jam tercatat 08–12 dan pada 16 Februari jam 01. Ambiguitas format jam membatasi interpretasi urutan lintas jam. Ini sampel terurut, bukan rekaman kontinu. Pengulangan dengan seed berbeda tidak menambah hari independen.
- Acuan normalisasi hanya dari 5.000 baris khusus. Ukuran jendela 1.000, langkah 250. Waktu sinyal berada di ujung jendela. Skor satu jendela menggunakan rerata ditambah tiga simpangan baku. CUSUM memakai toleransi 0,5 dan ambang 5 dalam satuan simpangan baku kalibrasi. Sesudah sinyal, pemantau menunggu keterlambatan label dan satu jendela baru. Sinyal tetap dicatat saat kuota habis.
- Dua kuota 1% dan 5% serta dua keterlambatan 250 dan 1.000 aliran. Satu permintaan kelompok memakai 20 sampel penyesuaian dan 20 verifikasi yang terpisah. Verifikasi menerima kandidat bila MCC meningkat dan FPR tidak meningkat. Perbandingan berkala dan berbasis sinyal memakai batas biaya yang sama. Realisasi biaya bisa berbeda. MCC tanpa penyebut valid dibiarkan kosong.
- 480 baris hasil M0–M5 mencakup semua kombinasi. M6 dievaluasi terpisah sebagai kandidat tanpa verifikasi di blok berikutnya pada kesempatan M5 yang memiliki dua kelas penyesuaian dan cukup data sesudahnya. M6 tidak memiliki lintasan model mandiri. Ada 80 baris tambahan dari pelatihan ulang M1, M2, M4 dan M5 pada kondisi utama. Model dilatih ulang dari data sumber dan akumulasi sampel penyesuaian, lalu ambang dipilih pada kelompok penyesuaian terbaru. Ini analisis eksploratif.

## Hasil utama

Aliran campuran, batas 1%, label setelah 250 aliran. Rerata dan SD sampel atas lima seed. Jumlah pembaruan diterima dijumlahkan lintas seed. Anggaran 180 hanya cukup untuk empat kelompok lengkap.

| Metode | MCC ± SD | Recall | FPR | Label rata-rata | Diterima |
|---|---:|---:|---:|---:|---:|
| M0 statis | 0,2000 ± 0,0766 | 0,1103 | 0,0160 | 0 | 0 |
| M1 berkala, acak | 0,2285 ± 0,0137 | 0,1103 | 0,0038 | 160 | 1 |
| M2 berkala, ketidakpastian | 0,2000 ± 0,0766 | 0,1103 | 0,0160 | 160 | 0 |
| M3 Wasserstein, ketidakpastian | 0,2000 ± 0,0766 | 0,1103 | 0,0160 | 160 | 0 |
| M4 CUSUM, acak | 0,2000 ± 0,0766 | 0,1103 | 0,0160 | 160 | 0 |
| M5 CUSUM, ketidakpastian | 0,2000 ± 0,0766 | 0,1103 | 0,0160 | 160 | 0 |

M1 menerima satu pembaruan pada seed 13. Kenaikan MCC rata-rata berasal dari satu seed dan tidak disertai kenaikan recall. M5 dan M2 memberikan prediksi sama pada seluruh seed. Perbedaan nol ini tidak membuktikan kesetaraan dua kebijakan yang berhasil memperbarui model.

![Pemeriksaan pembaruan](../figure-p4/p3_decisions.png)

Pada M5, dari 20 kesempatan di kondisi utama campuran, 13 memiliki sampel satu kelas, dua tidak memiliki MCC verifikasi yang terdefinisi dan lima tidak lolos kriteria. Di semua kondisi kalibrasi ambang, jumlahnya masing-masing 255, 134 dan 21 dari 410 kesempatan. M6 hanya memiliki tujuh pasangan MCC terdefinisi di kondisi utama campuran. Rerata selisih M6 dikurangi M5 pada blok tersebut sekitar −0,00025. Hasil terbatas ini belum menunjukkan manfaat verifikasi secara umum.

Pada pelatihan ulang di kondisi utama campuran, MCC M1 adalah 0,2027 dengan tiga pembaruan diterima, M4 sebesar 0,2105 dengan satu pembaruan, sedangkan M2 dan M5 tetap 0,2000 tanpa pembaruan diterima.

## Pemantauan dan keterbatasan

![Sinyal dan MCC per blok](../figure-p4/p3_domains.png)

Kedua pemantau memberi sinyal pada lima dari lima seed sesudah setiap transisi. Median jeda adalah 250 aliran dari CIC ke UNSW dan 500 dari UNSW ke AWS. Jeda diukur sampai sinyal pertama setelah batas. Ini belum membuktikan hubungan kausal. Di kontrol acak satu sumber, rata-rata masing-masing pemantau menghasilkan 0,67 episode per 10.000 aliran pada keterlambatan 250. M5 meminta rata-rata 40 label dibandingkan 160 pada M2, dengan MCC yang sama sebesar 0,9994.

Pada M5 kondisi utama, MCC segmen CIC adalah 0,9993 dan UNSW −0,0766. Di segmen AWS recall nol dan MCC tidak terdefinisi. Hanya 29 dari 12.588 vektor AWS tersaring yang berlabel normal. MCC gabungan tidak mewakili keberhasilan di setiap domain. Pada CIC tanggal 15, MCC M5 −0,0047 untuk tiga seed valid dari lima. Pada tanggal 16 seluruh seed menghasilkan prediksi normal saja, recall nol dan MCC tidak terdefinisi. Grafik membiarkan nilai MCC tidak terdefinisi sebagai celah.

Analisis ini bersifat deskriptif. Belum ada audit label independen, kontrol prevalensi yang disamakan, pemisahan sesi yang terverifikasi, validasi AWS multi-hari atau cukup rekaman independen untuk interval antarsesi. Prioritas berikutnya adalah menguji keterpisahan skor per domain, representasi fitur dan kecukupan label verifikasi sebelum memperluas klaim adaptasi.

## Reproduksi

Jalankan berurutan di direktori notebook4 dengan kernel Python yang sama. Notebook awal arsip/30_drift_detector_poc.ipynb merupakan versi lama dengan akses AWS dan tidak diperlukan.

1. [30_drift_detector_local.ipynb](../notebook4/30_drift_detector_local.ipynb) membangun cache dari CSV.
2. [31_streaming_adaptation.ipynb](../notebook4/31_streaming_adaptation.ipynb) menjalankan pemantauan, simulasi dan pelatihan ulang.
3. [32_statistical_analysis.ipynb](../notebook4/32_statistical_analysis.ipynb) memeriksa anggaran, urutan waktu, duplikasi permintaan dan matriks kebingungan, lalu membuat grafik.

Versi pustaka dan hash kode ada di [environment.json](environment.json). Hasil lengkap tersedia dalam [summary.csv](summary.csv), [paired.csv](paired.csv), [refit_summary.csv](refit_summary.csv), [shadow_pairs.csv](shadow_pairs.csv), [transitions.csv](transitions.csv) dan [per_domain.csv](per_domain.csv). Log per blok dan keputusan ada di [blocks.csv](blocks.csv), [episodes.csv](episodes.csv) dan [decisions.csv](decisions.csv). Pada episodes.csv, onset −1 menandai jumlah sinyal tanpa pasangan, bukan sebuah episode. Nilai pemulihan kosong dapat berarti data tersensor atau MCC tidak terdefinisi.
