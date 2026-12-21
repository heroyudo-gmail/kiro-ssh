# Tanggapan untuk promotor — revisi terfokus Paper 4

**Beyond Drift Detection: Diagnosing Adaptation Failures and Verification Constraints in Network Intrusion Detection under Limited Label Budgets**

Terima kasih atas evaluasi dan arahan untuk memperjelas kontribusi penelitian. Kami mempertahankan karakter diagnostik naskah dan menempatkan kelayakan verifikasi sebagai pertanyaan utama. Kami memisahkan hasil awal yang memunculkan hipotesis dari pengujian tambahan sesudah hasil awal diketahui.

[Naskah utama](../paper4.pdf) · [Materi pendukung](../paper4-supplementary.pdf) · [Bukti eksperimen dan reproduksi](README.md)

## Temuan yang menentukan interpretasi

Pada kuota 1%, pemeriksaan kelayakan sebelum permintaan mengurangi biaya rata-rata dari 176,80 menjadi 164,34 label. Pada kuota 5%, perubahan hanya dari 540,69 menjadi 538,74. Pada seluruh 210 pasangan, matriks kebingungan dan jumlah penerimaan tetap sama. Pemeriksaan ini menghentikan permintaan ketika pembaruan sudah mustahil dilakukan dengan sisa anggaran dan aturan pembagian yang berlaku.

Penghematan 32,8% pada eksperimen sebelumnya berasal dari perbandingan permintaan adaptif dengan permintaan tetap. Tidak seluruh penghematan tersebut dapat diatribusikan kepada pemeriksaan kelayakan. Setelah 16 Februari dikeluarkan, keuntungan MCC₀ kebijakan adaptif atas model statis pada kuota 5% berubah dari +0,0966 menjadi −0,0021.

## Enam revisi utama

| No. | Perubahan | Lokasi dan hasil |
|---|---|---|
| 1 | Kami menghapus setiap hari secara bergantian dari perhitungan rata-rata pada kedua kuota dan memeriksa komposisi trafik, fitur serta skor. | Bagian 6.2 dan 8.1, Tabel 6. Semua serangan 16 Februari berlabel Hulk. AUC XGBoost pada sesi penuh 0,795, sedangkan Random Forest 0,500. Kesimpulan pemulihan lintas kondisi dibatasi. [Data per hari](lodo.csv) |
| 2 | Kami menguji batas AUC 0,30–0,70, 0,35–0,65, 0,40–0,60 dan 0,45–0,55. | Bagian 8.2, Tabel 7. Pada kuota 5%, MCC₀ berada di antara 0,1380 dan 0,1407. Diagnosis tetap merupakan indikator eksploratif. Interval bootstrap AUC belum diuji. |
| 3 | Kami menurunkan batas optimistis kebutuhan bukti untuk FPR dan recall serta menghitung kekurangan tiap kelas sebelum meminta label. | Bagian 3.1, 4.1 dan 7.3, Tabel 2 dan 5. P3 meniadakan permintaan yang diketahui mustahil sejak awal. Komposisi kelas sesudah anotasi tetap dapat menggagalkan pembaruan. [Jejak keputusan](original_trace.csv) |
| 4 | Kami menambahkan pelatihan gabungan dengan bobot seragam dan bobot total setara tiap domain. Kami mengukur waktu pelatihan dan pencarian ambang pada data penyesuaian yang sama. | Bagian 5.3 dan 7.2, Tabel 4. Pada 16 Februari kuota 5%, MCC₀ XGBoost sebesar 0,979 untuk target, 0,704 untuk gabungan dan 0,940 untuk gabungan berbobot. Waktu bersifat lokal. [Rincian biaya](cost.csv) |
| 5 | Kami menyusun sepuluh bagian utama. Taksonomi dan syarat verifikasi mendahului rancangan eksperimen. Analisis penolakan dan sensitivitas dipisahkan dari pembahasan. | Rincian eksperimen awal dipindahkan ke lampiran dengan nomor historis agar tetap dapat dilacak. RQ4 ditampilkan terlebih dahulu dan tetap ditandai eksploratif. |
| 6 | Kami memperjelas hubungan dengan [Jin dan Lee](https://www.mdpi.com/2079-9292/15/17/3761) serta [Jeon dan Kim](https://www.mdpi.com/2079-9292/15/17/3812). | Bagian 2 dan Tabel 1. Kami membedakan diagnosis orientasi retrospektif, syarat keragaman validasi dan batas bukti sebelum anotasi. Kami tidak mengklaim sebagai penemu metode terdahulu ataupun penelitian pertama. |

## Dua belas revisi tambahan

| No. | Tanggapan dan lokasi |
|---|---|
| 1 | Bagian 1 menempatkan RQ4 di awal dan menerangkan kronologi penemuannya. |
| 2 | Bagian 5 membedakan 90/450 label pada 9.000 aliran awal dari 180/900 label pada 18.000 aliran per sesi. |
| 3 | Bagian 8.2 menguji recall 30%, 50%, 70% serta FPR 5%, 10%, 20%. Nilai ini adalah skenario penelitian, bukan standar produksi. |
| 4 | Bagian 9 membahas asumsi binomial, korelasi trafik dan keterbatasan pemeriksaan berulang. Bootstrap blok waktu masih menjadi pekerjaan lanjutan. |
| 5 | MCC₀ digunakan untuk tabel utama. Nilai MCC asli yang tidak terdefinisi tetap tersedia di CSV dan tabel historis yang diberi keterangan. |
| 6 | Bagian 8.2 membandingkan penyaringan lintas hari dengan deduplikasi per hari sambil tetap mengeluarkan kecocokan dengan cache acuan. Pemilihan ulang juga mengubah komposisi sampel. |
| 7 | Bagian 4.2 menjelaskan faktor empat sebagai heuristik dan Bagian 8.2 membandingkannya dengan dua dan enam. |
| 8 | Bagian 2 membandingkan ruang lingkup studi [8] dan [9] dengan keputusan sebelum dan sesudah anotasi. |
| 9 | Tabel 1 hanya memuat aspek yang terdokumentasi dan pertanyaan yang kami uji. Kami menghapus penandaan aspek yang tidak diketahui agar tidak menyiratkan kekurangan studi lain. |
| 10 | Abstrak memuat kebutuhan minimum 35 contoh normal serta efek tambahan P3 di kedua kuota. |
| 11 | Bagian 4.2 dan 8.2 membandingkan diagnosis skor sumber dan skor aktif. Pada kuota 5%, skor aktif mengubah jumlah penerimaan dari 39 menjadi 38. |
| 12 | Bagian 5 dan 9 menyatakan bahwa setiap hari dimulai ulang. Kami tidak mengklaim pembelajaran berkelanjutan lintas hari. |

## Batas klaim dan langkah berikutnya

Pada kuota 5%, verifikasi menurunkan FPR dari 3,93% menjadi 0,44% sekaligus menurunkan recall dari 17,18% menjadi 14,14%. Recall tersebut tidak mendukung klaim siap produksi. Uji berpasangan atas tujuh hari dan koreksi Holm berlaku untuk 14 perbandingan awal. Hasil sensitivitas terbaru bersifat deskriptif. Validasi lintas organisasi yang memiliki waktu, identitas sesi dan label independen masih diperlukan untuk menilai generalisasi operasional.
