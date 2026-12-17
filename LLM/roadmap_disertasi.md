# Pengembangan Arsitektur Pertahanan Siber Otonom Berbasis Kecerdasan Buatan untuk Deteksi, Analisis, Pengambilan Keputusan, dan Mitigasi Ancaman Siber

Versi naratif tersedia dalam [Buku Disertasi Berbasis Kumpulan Artikel](buku_disertasi.md).

## Pertanyaan utama disertasi

Dalam kondisi apa sistem pertahanan siber berbasis AI dapat mengubah peringatan jaringan menjadi tindakan yang mengurangi dampak ancaman tanpa menimbulkan gangguan layanan yang tidak dapat diterima?

**Dua paper penutup ditargetkan ke jurnal Q1.** Paper 12 menguji batas otonomi di satu organisasi. Paper 13 menguji apakah kolaborasi antarorganisasi memperbaiki hasil pertahanan dari awal sampai akhir, termasuk bagi organisasi yang paling rentan dirugikan.

## 1. Peta kontribusi penelitian

Nomor paper mengikuti alur ilmiah disertasi. Target kuartil merupakan sasaran publikasi. Paper 5, 9 dan 10 sudah memiliki naskah dan hasil eksperimen sebagai penghubung antartahap.

| Tahap | Paper | Fokus penelitian | Publikasi atau target |
|---|---|---|---|
| 0. Landasan mitigasi dan pemulihan | [Paper 0](../ransomware/ijece.tex) | Pencadangan awan terisolasi, kompresi adaptif dan verifikasi integritas untuk mitigasi ransomware | IJECE · SINTA 1 · dijadwalkan terbit Februari 2027 menurut penulis |
| 1. Deteksi cerdas | [Paper 1](../unswnb-15/paper1-generalisasi.tex) | Generalisasi deteksi intrusi lintas dataset | [IAES IJ-AI](https://ijai.iaescore.com/index.php/IJAI) · Q3 |
| 1 | [Paper 2](../unswnb-15/paper2-adversarial.tex) | Ketahanan detektor terhadap perubahan masukan adversarial | [JICTRA ITB](https://journals.itb.ac.id/index.php/jictra) · Q4 |
| 1 | [Paper 3](../unswnb-15/paper3.md) | Adaptasi terhadap perubahan distribusi trafik dari waktu ke waktu | Q2 |
| 1 | [Paper 4](../unswnb-15/paper4-xai.md) | Diagnosis kegagalan deteksi menggunakan SHAP | Q2 |
| 1 | [Paper 5](../unswnb-15/paper5.md) | Kalibrasi keyakinan, pengukuran ketidakpastian dan prediksi selektif | Q2 |
| 2. Deteksi kolaboratif | [Paper 6](../federated/paper6-federated.md) | Perbandingan model global dan lokal pada klien heterogen | Q3 |
| 2 | [Paper 7](../federated1/paper7.md) | Personalisasi dan kinerja klien dengan hasil terendah | Q2 |
| 2 | [Paper 8](../federated2/paper8.md) | Pembelajaran federatif berkelanjutan saat domain berubah | Q2 |
| 2 | [Paper 9](../federated3/paper9.md) | Keandalan prediksi dan konsistensi penjelasan lintas klien dan waktu | Q2 |
| 3. Analisis dan intelijen ancaman | [Paper 10](../federated3/paper10.md) | Korelasi peringatan dan prioritas risiko berbasis bukti tanpa LLM | Q2 |
| 3 | [Paper 11](paper11.md) | Analisis ancaman dan rekomendasi mitigasi dengan LLM, SHAP dan RAG | Q2 |
| 4. Pertahanan siber otonom | [Paper 12](paper12.md) | Keamanan keputusan dan dampak mitigasi lokal | **Q1** |
| 4 | [Paper 13](paper13.md) | Pertahanan kolaboratif dari deteksi hingga pemulihan layanan | **Q1** |

### 1.1 Penilaian sementara Paper 0–13 per 17 Desember 2026

**Asisten telah menilai material Paper 0–11. Rata-rata 91,42/100 dan 10 dari 12 paper mencapai minimal 90/100.** Paper 6 dan 7 masih di bawah ambang pemantauan tersebut. Paper 12 memperoleh 91/100 pada ulasan revisi keempat. Promotor memberi Paper 13 nilai 92/100 pada ulasan ketiga, setelah 76/100 dan 88/100. Nilai promotor dan penulis tidak masuk ke dalam rata-rata.

| Paper | Target | Asisten (/100) | Promotor / reviewer (/100) | Dasar penilaian dan batas bukti |
|---:|---|---:|---:|---|
| 0 | IJECE · SINTA 1 | **90** | — | Pemulihan dan integritas diuji pada dua platform. Cakupan terbatas pada simulasi dengan 43 berkas sintetis. |
| 1 | IAES IJ-AI · Q3 | **91** | — | Pemetaan sembilan fitur dan validasi AWS memperkuat diagnosis lintas jaringan. Model utama hanya XGBoost. |
| 2 | JICTRA ITB · Q4 | **92** | — | Uji dua arah memisahkan generalisasi dan ketahanan. Bukti ketahanan pada trafik operasional masih terbatas. |
| 3 | Q2 | **90** | 90 | Diagnosis membedakan pergeseran data dari kegagalan ambang. Selisih MCC pada simulasi campuran sensitif terhadap satu seed. |
| 4 | Q2 | **94** | 94 | Evaluasi lintas hari dan atribusi bertanda memperjelas sumber kesalahan. Beberapa keluarga serangan memiliki sampel sangat kecil. |
| 5 | Q2 | **93** | 93 | Evaluasi kesalahan berkeyakinan tinggi lintas model kuat. Contoh kesalahan untuk melatih pemilih terkonsentrasi pada satu hari. |
| 6 | JOIN · Q3 | **88** | 87,5 | Pembanding lokal per klien memperjelas manfaat federasi. Pola fitur kosong dapat mengungkap asal klien dan lima seed hanya menguji partisi tetap. |
| 7 | JOIV · Q2 | **87** | 85 | Kinerja klien terlemah dianalisis terpisah. Validasi berlabel tetap tersedia ketika data latih dikurangi, dan kontribusi komponen pembobotan belum terisolasi. |
| 8 | Q2 | **93** | 93 | Ablasi, replay lokal dan tiga urutan domain memisahkan efek kalibrasi. Bukti belum menunjukkan keunggulan tambahan atas FedReplay+Cal. |
| 9 | Q2 | **92** | 81 | Delapan urutan, empat target dan kontrol atribusi mendukung diagnosis. Pengujian hari dan keluarga tertahan terbatas pada K2. |
| 10 | Q2 | **93** | 92 | Promotor memberikan Minor Revision sebelum E20–E25. Uji AIT-ADS menilai cakupan fase pada skenario terpisah. Validasi identitas insiden dan dampak aset nyata masih terbuka. |
| 11 | Q2 | **94** | 95 | Perbandingan biaya pada 1.000 ID yang sama dan 9.000 respons memperkuat kesimpulan. Generalisasi terbatas pada aliran terpilih dan satu model bahasa. |
| 12 | Q1 | — | **91** | Revisi keempat, *Major Revision*. Revisi kelima menambah validasi simulasi. Uji lintas hari dan layanan nyata masih terbuka. |
| 13 | Q1 | — | **92** | Target minimal 90 tercapai. [Ulasan ketiga](catatan_paper12_13.md) mencatat skor berbobot 91,4/100 dan simulasi keputusan *Major Revision*. Revisi dijeda. |

**Dasar penilaian.** Asisten meninjau bagian utama naskah, termasuk hasil dan keterbatasan, tanpa menjalankan ulang eksperimen. Untuk Paper 3 dan 4, versi yang diperiksa adalah [paper3-streaming.tex](../unswnb-15/paper3-streaming.tex) dan [paper4-xai.tex](../unswnb-15/paper4-xai.tex). Skor bersifat sementara dan tidak menyatakan peluang diterima jurnal. Target publikasi mengikuti arahan penulis.

**Riwayat nilai.** Penulis menetapkan nilai 90 untuk Paper 0. Penilaian asisten pada tabel dihitung tersendiri. Nilai promotor untuk Paper 3–9 dan 11 berasal dari bagian 11 ulasan pertama Paper 10. Urutan nilai promotor Paper 10 adalah 78, 87 dan 92. Angka 92 dari promotor dan 93 dari asisten menilai versi sebelum E20–E25. Nilai promotor Paper 9 juga belum mencakup revisi terakhir. Tanda — menunjukkan nilai belum tersedia. Riwayat skor reviewer Paper 12 adalah 48 → 72 → 84 → 88 → 91. [Revisi kelima](catatan_paper12_13.md) belum dinilai ulang.

### 1.2 Rincian skor asisten

| Paper | Kontribusi ilmiah (/25) | Desain dan pembanding (/30) | Analisis dan validitas (/25) | Pelaporan dan reproduksibilitas (/20) | Total (/100) |
|---:|---:|---:|---:|---:|---:|
| 0 | 22 | 27 | 22 | 19 | 90 |
| 1 | 23 | 27 | 22 | 19 | 91 |
| 2 | 23 | 28 | 22 | 19 | 92 |
| 3 | 23 | 27 | 21 | 19 | 90 |
| 4 | 24 | 28 | 23 | 19 | 94 |
| 5 | 24 | 28 | 22 | 19 | 93 |
| 6 | 22 | 26 | 21 | 19 | 88 |
| 7 | 23 | 25 | 21 | 18 | 87 |
| 8 | 23 | 29 | 22 | 19 | 93 |
| 9 | 23 | 28 | 22 | 19 | 92 |
| 10 | 24 | 28 | 22 | 19 | 93 |
| 11 | 24 | 28 | 23 | 19 | 94 |

Pada penilaian berikutnya, catat tanggal, versi naskah dan sumber nilai agar perubahan skor dapat ditelusuri.

### Paper 0 — Dari pemulihan data menuju deteksi ancaman

*Design of a cloud backup system based on multi-compression algorithms for ransomware attack mitigation*

Paper 0 berangkat dari pertanyaan tentang cara memulihkan data secara utuh ketika ransomware mengganggu sistem utama. Dalam pengujian terkendali, sistem memulihkan seluruh 43 berkas tanpa kesalahan dalam 4,3–5,3 detik. Hasil ini memberi dua ukuran konkret untuk menilai keberhasilan mitigasi, yaitu waktu pemulihan dan integritas data yang dipulihkan.

Paper 1 memperluas perhatian ke tahap sebelum dampak terjadi. Seberapa andal detektor mengenali ancaman ketika kondisi jaringan berubah? Pada Paper 12 dan 13, alur penelitian kembali ke persoalan awal Paper 0 dengan menguji dampak keputusan pertahanan terhadap gangguan dan pemulihan layanan. Waktu pemulihan berkas pada Paper 0 hanya berlaku untuk skenario uji tersebut dan tidak dijadikan ambang pemulihan layanan jaringan.

### Paper 5 — Dari diagnosis kesalahan menuju kepercayaan pada prediksi

*Beyond Confidence Calibration: Evaluating High-Confidence Failures and Selective Prediction in Cross-Network Intrusion Detection*

Paper 4 menelusuri penyebab kesalahan setelah hasil diketahui. Paper 5 menanyakan apakah risiko kesalahan dapat dikenali **sebelum label tersedia**. Bandingkan kalibrasi skor, ketidaksetujuan antarmodel dan informasi atribusi pada tingkat cakupan prediksi yang sama. Ukur kesalahan yang masih terjadi ketika model diizinkan menunda sebagian keputusan.

Hasil yang dituju adalah prosedur untuk menguji apakah skor dengan nilai yang sama memiliki arti yang sebanding di jaringan berbeda. Prosedur ini dapat dipakai untuk membandingkan model lokal dan global pada Paper 6 serta menentukan kapan keputusan perlu ditinjau analis pada Paper 12.

### Paper 9 — Dari pembelajaran federatif menuju keandalan bukti

*Trust and Explanation Consistency in Federated Continual Network Intrusion Detection under Distribution Shift*

Paper 8 menguji adaptasi dan retensi pengetahuan. Paper 9 menanyakan kapan perubahan penjelasan menjadi tanda penurunan keandalan. Uji prediksi model lokal dan global pada kasus acuan yang sama. Hubungkan perubahan peringkat dan arah kontribusi fitur dengan kesalahan, kalibrasi dan ketidaksetujuan model. Bedakan variasi akibat karakteristik klien dari perubahan yang mendahului penurunan kinerja.

Keluaran yang dituju adalah ringkasan keandalan menurut sumber dan waktu untuk Paper 10 dan 13. Analisis perubahan pada klien yang sama memerlukan identitas klien yang tetap. Jika eksperimen sebelumnya hanya memiliki partisi sementara, batasi klaim pada perbedaan antarfase atau siapkan skenario dengan klien persisten.

### Paper 10 — Dari peringatan tepercaya menuju intelijen ancaman

*Cost-Aware Network Incident Prioritization under Limited Review Capacity: Alert Correlation and Dynamic Source Reliability*

Dengan kapasitas analis terbatas, kejadian mana yang perlu diperiksa lebih dahulu? Paper 10 mengelompokkan peringatan yang berkaitan, menelusuri asal bukti dan menggabungkan keandalan sumber dengan tingkat kepentingan aset. Bandingkan prioritas ini dengan urutan waktu dan skor detektor saja. Ukur insiden penting yang ditemukan pada kuota tinjauan tetap, peringatan berulang dan waktu tunggu.

Paper 10 menggunakan aturan terstruktur tanpa LLM. Keluaran berupa daftar insiden berprioritas beserta bukti pendukung. Masukan yang sama dapat digunakan untuk menguji nilai tambah penalaran LLM pada Paper 11 dan 12. Kewenangan untuk menjalankan mitigasi baru diuji pada Paper 12.

## 2. Arsitektur yang menghubungkan kedua paper Q1

| Fungsi | Keluaran yang dapat diuji | Ukuran keberhasilan |
|---|---|---|
| Deteksi | ID kejadian, waktu, skor terkalibrasi dan ketidakpastian | Recall serangan, alarm palsu, MCC dan kalibrasi |
| Analisis | Ringkasan LLM dengan ID bukti, konteks aset, bukti yang bertentangan dan informasi yang belum diketahui | Proporsi klaim tanpa dukungan dan kesesuaian alasan dengan bukti |
| Pengambilan keputusan | Usulan, hasil pemeriksaan kebijakan, keputusan akhir dan alasan eskalasi | Kerugian pada kuota analis tetap, pelanggaran kebijakan dan cakupan otomatis |
| Mitigasi | Status tindakan simulasi, dampak pada layanan, hasil pemeriksaan ulang dan pemulihan | Dampak ancaman tersisa, gangguan layanan normal, waktu pemulihan dan keberhasilan pembatalan |

Setiap tahap mempertahankan ID kejadian dan waktu sehingga hasil akhir dapat ditelusuri ke bukti awal. Setelah tindakan, simulator memperbarui kondisi layanan. Sistem mengamati hasilnya dan memilih untuk mengakhiri, membatalkan, atau meneruskan kasus kepada analis. Keputusan hanya menggunakan informasi yang tersedia saat itu.

## 3. Urutan pengerjaan dan syarat lanjut

**Prioritas saat ini adalah Paper 11 → Paper 12 → Paper 13.** Paper 5, 9 dan 10 telah mencapai tahap evaluasi empiris. Sejak awal, simpan ID kejadian, waktu, sumber, versi model, skor, atribusi dan keputusan agar analisis penghubung dapat menggunakan kembali bukti yang relevan. Catat komponen yang telah diuji dan yang masih berupa rancangan.

1. **Audit Paper 11.** Cocokkan ID peringatan, skor, penjelasan, biaya dan label evaluasi. Pisahkan pengamatan nyata dari proyeksi. Pastikan serangan yang tidak menghasilkan peringatan tetap masuk perhitungan dampak keseluruhan.
2. **Bangun simulator bersama.** Tetapkan kondisi awal, biaya gangguan, durasi tindakan, kemungkinan kegagalan, dan aturan pemulihan. Pisahkan pembuat kebijakan dari penilai dampak agar kebijakan tidak otomatis menang karena dinilai memakai rumusnya sendiri.
3. **Selesaikan Paper 12.** Bandingkan kebijakan dengan dan tanpa LLM pada kejadian yang sama. Uji lintas hari atau domain. Bekukan antarmuka, versi kebijakan dan skenario evaluasi. Jika LLM tidak membantu, pertahankan pembanding lokal terbaik untuk Paper 13 dan laporkan hasil negatifnya.
4. **Selesaikan Paper 13.** Pertahankan mekanisme lokal, lalu variasikan pelatihan federatif dan akses bukti eksternal secara terpisah. Uji laporan terlambat, berulang dan bertentangan. Ukur manfaat dan kerugian tiap klien hingga layanan pulih.
5. **Tinjau hasil Paper 5, 9 dan 10.** Audit ketersediaan data untuk setiap pertanyaan penghubung. Tambahkan pengujian terarah untuk klaim yang belum didukung, dan bedakan analisis retrospektif dari validasi pada data baru.
6. **Sintesis disertasi.** Telusuri kasus yang berhasil, ancaman yang terlewat, dan layanan normal yang terganggu. Identifikasi tahap yang paling berkontribusi terhadap setiap kegagalan. Pisahkan hasil pada trafik rekaman, dampak yang disimulasikan, dan klaim operasional yang memerlukan validasi tersendiri.

## 4. Batas kontribusi publikasi

Paper 12 menjadikan keputusan lokal dan konsekuensinya sebagai unit analisis. Paper 13 menjadikan perubahan hasil akibat pertukaran bukti sebagai unit analisis. Keduanya dapat berbagi simulator, tetapi harus mengungkapkan penggunaan ulang data dan kode, membedakan hipotesis utama, serta menyajikan bukti eksperimen baru untuk masing-masing klaim.
