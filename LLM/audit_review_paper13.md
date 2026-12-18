# Evaluasi review Paper 13

## Rekomendasi

Pertahankan satu kontribusi utama berupa kerangka untuk mengukur batas kewenangan respons intrusi. Kendala gabungan, penyaringan berbasis kepercayaan, pengalihan berbasis antrean dan peta kelayakan mendukung tujuan itu. Pembandingan kebijakan perlu mengungkap konsekuensi keputusan meskipun tidak ada satu metode yang unggul di seluruh skenario.

Keputusan simulatif *Major Revision* konsisten dengan bukti yang tersedia. Nilai 88/100, estimasi penyelesaian tiap RQ dan proyeksi 96/100 merupakan penilaian reviewer. Belum ada validasi independen terhadap kesiapan jurnal atau kebaruan metodologis.

## Pemeriksaan tujuh masukan

| Masukan | Temuan dan implikasi untuk naskah |
|---|---|
| 1. Hierarki kontribusi | Bagian 1.4 mencampur metode dan hasil. Pisahkan satu kontribusi utama, komponen pendukung dan temuan empiris. |
| 2. Nilai tambah LLM | Tabel 13 menjawab efek fusi pada kebijakan tetap. Pencarian panel tidak menghasilkan pasangan batas yang dapat dikurangkan. Pertahankan sasaran RQ2 untuk disertasi. Jika data baru belum tersedia saat pengiriman artikel, batasi pertanyaan artikel pada efek fusi terhadap keputusan, kerugian dan antrean. Jelaskan perubahan ruang lingkup tersebut. |
| 3. Kegagalan transfer | Bagian 3.11 dan 6.1 sudah membedakan kegagalan kandidat dari ketiadaan solusi. Gunakan pembedaan itu juga dalam abstrak, tabel dan kesimpulan. Uji baru di bawah hanya mencakup keluarga B9. |
| 4. D3 dan D4 | Perbandingan dengan prevalensi menunjukkan bahwa ECE rendah saja belum cukup. Audit arah paket, definisi byte, konstruksi aliran dan sensitivitas fitur masih diperlukan. |
| 5. Independensi | Hanya satu hari CIC yang digunakan. Pilih dua hari baru sesudah memverifikasi sumber, tanggal, label dan satuan. Bekukan model serta kebijakan sebelum melihat hasil. Pisahkan pengujian transfer dari adaptasi. |
| 6. Validasi operasi | Tabel 17 berisi rancangan. Prioritaskan pengukuran durasi, kegagalan permintaan sah, latensi, waktu pulih, pembatalan tindakan dan waktu analis. Gunakan data kalibrasi simulator yang terpisah dari pengujian. Belum ada validasi cloud. |
| 7. Perbandingan metodologis | Tabel 1 belum cukup membandingkan cara penelitian terdahulu mendefinisikan risiko, unit keputusan, penolakan, antrean, jaminan dan pengujian transfer. Audit sumber primer diperlukan sebelum menyatakan keunggulan kerangka. |

## Hasil pemeriksaan lokal

### Dua pencarian yang berbeda

**Panel LLM.** [Ringkasan](notebook13/out_l12_20/panel.csv) dihitung dari 101 ambang pada masing-masing B3, B4, B9 dan B10. Di antara kandidat dengan rata-rata beban puncak paling tinggi 200, rata-rata gangguan minimum mencapai 1.573,66 menit-aliran pada B9. Batasnya 500. Bahkan pada tingkat rata-rata, tidak ada kandidat yang memenuhi kedua batas ini bersama. Hitungan pelanggaran per ulangan yang tersimpan mengonfirmasi kegagalan 404 kandidat. Pengulangan 122 baris tidak mewakili trafik operasional. Hasil ini tidak mengidentifikasi LLM sebagai penyebab kegagalan karena kebijakan tanpa LLM juga gagal.

**Pencarian ulang B9 pada CIC.** [Hasil per ambang](notebook13/out_l12_20/target_b9.csv) mencakup empat konfigurasi detektor, masing-masing dengan 101 ambang B9 dari 0 sampai 1. Pada hari 14 Februari 2018, kami mempertahankan 10.486 baris kalibrasi D4 dan membagi sisa baris secara acak dengan benih 20261 menjadi 20.000 untuk pencarian, 20.000 untuk pemeriksaan dan 998.084 untuk evaluasi. Indeks tidak bertumpang tindih. Hari yang sama sudah dipakai pada analisis sebelumnya sehingga ini merupakan analisis eksploratif. Tidak ada pelatihan ulang detektor.

| Detektor | Ambang dengan rata-rata gangguan terkecil | Rata-rata gangguan minimum (menit-aliran) | Kandidat lolos |
|---|---:|---:|---:|
| D1 | 0,36 | 3.086,30 | 0/101 |
| D2 | 0,00 | 1.365,58 | 0/101 |
| D3 | 0,00 | 2.052,79 | 0/101 |
| D4 | 0,12 | 4.409,83 | 0/101 |

Semua kandidat melanggar setidaknya satu batas pada masing-masing dari 200 rangkaian pencarian berisi 10.000 aliran, dengan benih 14000–14199. Tidak ada kandidat untuk diteruskan ke pemeriksaan atau evaluasi. Tidak ada estimasi batas numerik. Tidak ada dasar untuk menyatakan semua bentuk otonomi mustahil pada CIC.

### Kalibrasi dan diskriminasi

Pada 1.038.084 baris evaluasi Tabel 16, model pembanding selalu mengeluarkan prevalensi serangan pada bagian kalibrasi sebesar 0,36687. Analisis mereproduksi ECE, Brier dan F1 yang tersimpan untuk D3 dan D4.

| Model | ECE | Brier | ROC-AUC | Average precision |
|---|---:|---:|---:|---:|
| D3 | 0,59187 | 0,57294 | 0,39272 | 0,39749 |
| D4 | 0,00942 | 0,22595 | 0,57457 | 0,40299 |
| Prevalensi konstan | 0,00360 | 0,23132 | 0,50000 | 0,36327 |

D4 masih memisahkan kelas lebih baik daripada konstanta pada ROC-AUC dan average precision. Skor tertingginya 0,41025 sehingga tidak ada prediksi positif pada ambang 0,5. Hasil F1 nol tidak dapat langsung diterjemahkan menjadi nol tindakan B9. Lihat [metrik](notebook13/out_l12_20/calibration.csv) dan [kelompok probabilitas](notebook13/out_l12_20/bins.csv).

### Margin operasional

Untuk setiap ulangan, margin dalam persen adalah 100 dikalikan nilai terkecil dari 1 − L/650, 1 − D/500 dan 1 − H/200. Pada pemeriksaan D1–B9, rata-rata margin kondisi dasar +12,80% dengan persentil kelima +6,00%. Pada kondisi gabungan rata-rata menjadi −29,79% dan persentil kelima −37,81%. Pada B4 dasar, rata-rata +5,98% masih disertai 17 pelanggaran dalam 200 ulangan. Gunakan [distribusi margin](notebook13/out_l12_20/margin.csv) bersama frekuensi pelanggaran dan batas atas risiko.

## Pemeriksaan lanjutan atas skor dan empat temuan

Jumlah bobot komponen adalah 100. Skor meningkat dari 84 ke 88 melalui kenaikan satu poin pada masing-masing aspek kebaruan, formulasi, metodologi dan eksperimen. Validasi operasional masih 1/5. Bahkan jika komponen itu mencapai 5/5 dan komponen lain tetap, totalnya 92/100. Sisa selisih terhadap skor maksimum tersebar pada SOTA (2), eksperimen (2), kebaruan (1), metodologi (1), statistik (1) dan penulisan serta reproduksibilitas (1). Besaran ini hanya menjelaskan rubrik penilai.

1. **Pemilihan kebijakan.** Pada pemeriksaan D1 dengan benih 9000–9199, penyaring batas atas membuat B4 lolos dengan cakupan 90,13% dan kerugian 456,32. B9 juga lolos dengan cakupan 89,62% dan kerugian 454,60. B4 memberi cakupan lebih tinggi, B9 memberi kerugian rata-rata sedikit lebih rendah. Pada D2 kedua penyaring memilih ambang yang sama untuk B4. Hindari membuat peringkat universal dari hasil D1.
2. **Pengaruh fusi skor.** Menggunakan [ulangan berpasangan](notebook13/out_l12_14/paired_panel.csv), selisih kerugian relatif terhadap pembanding adalah +68,31% untuk B3 terhadap B4, +4,81% untuk B10 terhadap B9, dan −35,70% untuk B10 terhadap B3. Dua perbandingan pertama mengukur perubahan skor dalam masing-masing aturan pengalihan. Perbandingan ketiga mengubah aturan pengalihan dalam kondisi fusi. Selisih kedua efek fusi, (B10 − B9) − (B3 − B4), adalah −380,74 unit per 1.000 aliran. Interval persentil 95% sebesar −386,09 hingga −375,33 diperoleh dengan mengambil ulang 200 pasangan benih sebanyak 10.000 kali menggunakan NumPy default_rng(42), mempertahankan empat kebijakan bersama pada tiap benih. Analisis eksploratif ini bersyarat pada panel yang sama dan tidak memisahkan seluruh mekanisme penyebabnya. Biaya dan waktu inferensi belum diintegrasikan.
3. **Kalibrasi.** Pada subset CIC yang sama, ECE turun 98,41% dan kerugian simulasi turun 46,89% dari D3 ke D4. Keduanya masih mengalami pelanggaran pada 200 dari 200 ulangan. Penurunan kerugian tetap relevan meski kelayakan tidak pulih.
4. **Tekanan antrean.** Saat lonjakan, B11 menurunkan rata-rata beban puncak 1,62% dari B9. Kedua kebijakan tetap melampaui sedikitnya satu batas pada 200 dari 200 ulangan. Ini mendukung penempatan B11 sebagai uji sensitivitas. Besar dampak praktis berbeda dari hasil uji signifikansi statistik.

## Prioritas revisi

1. Pisahkan hasil utama 200 ulangan dari analisis awal 20 ulangan dan pemeringkatan. Pindahkan analisis pendahuluan ke lampiran. Pertahankan validasi cloud sebagai rencana sampai hasil tersedia.
2. Tentukan ruang lingkup RQ2 sebelum mengunci abstrak. Panel representatif membutuhkan baris unik untuk kalibrasi, pencarian dan pengujian, aturan konsultasi tanpa label, akses bukti yang setara dan pencatatan waktu serta biaya inferensi.
3. Uji lintas hari dan validasi operasional sebelum memperluas klaim. Jangan menambah algoritma baru untuk menutup kekurangan data.

Untuk mereproduksi audit dari akar proyek, jalankan `py LLM/notebook13/l12_20_review.py` setelah keluaran eksperimen 10, 14 dan 15 tersedia. Skrip menggunakan data lokal dan tidak memanggil API.
