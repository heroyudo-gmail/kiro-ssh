# Paper 4 — tanggapan atas review promotor

Naskah [Markdown](../paper4.md) dan [PDF](paper4.pdf) mempertahankan judul diagnostik. Hasil menunjukkan konsekuensi keputusan verifikasi dan keterbatasan penghematan label. Bukti yang tersedia belum mendukung keunggulan universal metode baru. Bagian 8.1–8.5 membahas eksperimen satu pembaruan dan kontrol sumber. Bagian 8.6 menguji keputusan berulang. RQ4 dipertahankan sebagai analisis eksploratif yang muncul setelah eksperimen awal.

## Tujuh masukan utama

| No. | Perubahan dan bukti | Batas hasil |
|---|---|---|
| M1 | Kami mendefinisikan empat kondisi diagnosis dan menerapkan keputusan berulang setelah alarm CUSUM. Pada kuota 5%, sistem menerima 39 dari 120 kandidat. | Model sumber diatur ulang setiap hari. Belum ada penerapan langsung lintas hari. |
| M2 | Kami menguji skor asli, pembalikan, pemilihan dengan label terbatas dan diagnosis retrospektif. Menghilangkan pembalikan mengubah MCC₀ rata-rata sebesar 0,0035 pada kuota 5% untuk selisih lengkap dikurangi varian tanpa pembalikan. | Perbedaan harian memiliki dua arah. Identitas AUC tidak diklaim sebagai kontribusi. |
| M3 | Enam prevalensi diuji dengan sampel CIC dan panel evaluasi terpisah. Pada 99,77% serangan, dua kelas muncul pada 4,4% kelompok verifikasi berukuran 20. | Simulasi mengubah komposisi label. Belum ada koleksi trafik normal AWS baru. |
| M4 | Kami membandingkan T1–T6 dan membedakan penyesuaian ambang dari kalibrasi probabilitas. Grid geometrik memulihkan sebagian performa XGBoost pada 16 Februari. | T6 melihat label evaluasi dan hanya dipakai untuk diagnosis. |
| M5 | XGBoost, Random Forest dan regresi logistik diuji dengan lima benih per hari. | Tidak semua percobaan historis diulang untuk setiap model. |
| M6 | Pelatihan ulang diuji dalam satu pembaruan dan sebagai tindakan pada evaluasi berulang. Kami menambahkan 1 dan 2 Maret. Pada kuota 5%, selisih lengkap terhadap statis turun dari +0,0966 menjadi −0,0021 saat 16 Februari dikeluarkan. | Hari tambahan berasal dari satu lingkungan. Evaluasi sensitivitas dilakukan sesudah melihat hasil. |
| M7 | Kami menambahkan batas Wilson, pemeriksaan cakupan dan akumulasi label. Jika tidak ada alarm palsu, sedikitnya 35 contoh normal diperlukan untuk batas atas FPR 10%. Pada kuota 5%, verifikasi menurunkan FPR dari 3,93% menjadi 0,44% dan recall dari 17,18% menjadi 14,14%. | Batas penerimaan adalah asumsi eksperimen. Korelasi aliran membatasi interpretasi interval. Ukuran waktu pemulihan operasional terpisah masih perlu ditetapkan. |

## Sepuluh masukan tambahan

| No. | Tanggapan |
|---|---|
| 1 | Bagian metode menjelaskan laju byte maju dan frekuensi paket balik. Rumus memakai hitungan dasar; satuannya tidak dapat dipertukarkan. |
| 2 | Bagian 8.5 melaporkan tiga batas pemisahan temporal. Dua bagian uji hanya berisi trafik normal. Belum ada pemisahan host atau sesi. |
| 3 | Uji sumber dan sesi baru menggunakan kemunculan pertama tanpa memilih berdasarkan kelas. Cache sumber lama tetap digunakan pada percobaan utama. Pengaruh filter konflik saja belum diisolasi. |
| 4 | Tujuh hari menjadi unit analisis berpasangan. Lima benih per model tidak dihitung sebagai hari independen. |
| 5 | Tabel eksperimen tambahan memakai MCC₀. Berkas hasil juga memuat MCC asli. Beberapa tabel historis masih memakai definisi awal dan analisis sensitivitas terpisah. |
| 6 | Kuota 5% menghemat rata-rata 264,2 label per sesi terhadap permintaan tetap, tetapi MCC₀ turun 0,0145. Durasi eksekusi direkam dalam manifest. Waktu anotator dan biaya komputasi per tindakan belum diukur. |
| 7 | Perbandingan dengan studi [8] dan [9] diperdalam. Tanda tanya pada Tabel 1 tetap menandai aspek yang belum terkonfirmasi. Audit seluruh sumber primer masih terbuka. |
| 8 | Referensi [34] mengarah ke halaman resmi CSE-CIC-IDS2018. |
| 9 | Narasi reproduksibilitas merujuk pada materi pendukung. Pemetaan nama berkas lama tersedia dalam dokumentasi teknis. |
| 10 | Bagian 8.2 menjelaskan parameter dan bobot seragam pada pelatihan ulang khusus target. Pembaruan berulang selalu membentuk kandidat dari model sumber atau pelatihan target baru. |

## Bukti untuk pemeriksaan

- [Protokol satu pembaruan](README.md) dan [kontrol sumber](source.csv)
- [Protokol berulang](stage2/README.md), [hasil per hari](stage2/daily.csv) dan [14 uji berpasangan](stage2/paired.csv)
- [Jejak permintaan dan keputusan](stage2/events.csv) serta [matriks kebingungan per simulasi](stage2/runs.csv)

## Penilaian internal untuk diskusi sebelum submission

Penilaian asisten menggunakan empat komponen roadmap. Nilai ini bukan nilai promotor atau peluang penerimaan. Skor historis di roadmap tetap dipertahankan.

| Komponen | Skor | Dasar |
|---|---:|---|
| Kontribusi ilmiah | 23/25 | Pertanyaan tentang kelayakan verifikasi lebih spesifik. Kebaruan terhadap semua penelitian terdekat belum dipastikan. |
| Desain dan pembanding | 28/30 | Tiga model, pembanding berulang dan pemisahan label. Validasi lintas organisasi masih terbatas. |
| Analisis dan validitas | 22/25 | Tujuh hari, uji berpasangan dan sensitivitas satu hari. Dua hari sangat jarang serangan dan data berasal dari satu lingkungan. |
| Pelaporan dan reproduksibilitas | 19/20 | Kode, log, hash dan tabel tersedia lokal. Reproduksi dari mesin bersih belum diuji. |
| Total | **92/100** | Layak untuk review promotor berikutnya. Belum mencapai sasaran internal 95/100. |

Pertanyaan untuk promotor adalah apakah kontribusi diagnosis dan pengukuran konsekuensi verifikasi sudah memadai untuk target Q2, serta apakah validasi lintas organisasi perlu didahulukan sebelum submission.
