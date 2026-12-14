# Pengembangan Arsitektur Pertahanan Siber Otonom Berbasis Kecerdasan Buatan untuk Deteksi, Analisis, Pengambilan Keputusan, dan Mitigasi Ancaman Siber

Versi naratif tersedia dalam [Buku Disertasi Berbasis Kumpulan Artikel](buku_disertasi.md).

## Pertanyaan utama disertasi

Dalam kondisi apa sistem pertahanan siber berbasis AI dapat mengubah peringatan jaringan menjadi tindakan yang mengurangi dampak ancaman tanpa menimbulkan gangguan layanan yang tidak dapat diterima?

**Dua paper penutup ditargetkan ke jurnal Q1.** Paper 12 menguji batas otonomi di satu organisasi. Paper 13 menguji apakah kolaborasi antarorganisasi memperbaiki hasil pertahanan dari awal sampai akhir, termasuk bagi organisasi yang paling rentan dirugikan.

## 1. Peta kontribusi penelitian

Nomor paper mengikuti alur ilmiah disertasi. Target kuartil merupakan sasaran publikasi. Paper 5, 9 dan 10 masih berupa usulan penghubung.

| Tahap | Paper | Fokus penelitian | Publikasi atau target |
|---|---|---|---|
| 0. Landasan mitigasi dan pemulihan | [Paper 0](../ransomware/ijece.tex) | Pencadangan awan terisolasi, kompresi adaptif dan verifikasi integritas untuk mitigasi ransomware | IJECE · SINTA 1 · Februari 2027 (keterangan penulis) |
| 1. Deteksi cerdas | [Paper 1](../unswnb-15/paper1-generalisasi.tex) | Generalisasi deteksi intrusi lintas dataset | Q2/Q3 |
| 1 | [Paper 2](../unswnb-15/paper2-adversarial.tex) | Ketahanan detektor terhadap perubahan masukan adversarial | Q2/Q3 |
| 1 | [Paper 3](../unswnb-15/paper3.md) | Adaptasi terhadap perubahan distribusi trafik dari waktu ke waktu | Q2 |
| 1 | [Paper 4](../unswnb-15/paper4-xai.md) | Diagnosis kegagalan deteksi menggunakan SHAP | Q2 |
| 1 | **Paper 5** | Kalibrasi keyakinan, pengukuran ketidakpastian dan prediksi selektif | Q2 |
| 2. Deteksi kolaboratif | [Paper 6](../federated/paper6-federated.md) | Perbandingan model global dan lokal pada klien heterogen | Q3 |
| 2 | [Paper 7](../federated1/paper7.md) | Personalisasi dan kinerja klien dengan hasil terendah | Q2 |
| 2 | [Paper 8](../federated2/paper8.md) | Pembelajaran federatif berkelanjutan saat domain berubah | Q2 |
| 2 | **Paper 9** | Keandalan prediksi dan konsistensi penjelasan lintas klien dan waktu | Q2 |
| 3. Analisis dan intelijen ancaman | **Paper 10** | Korelasi peringatan dan prioritas risiko berbasis bukti tanpa LLM | Q2 |
| 3 | [Paper 11](paper11.md) | Analisis ancaman dan rekomendasi mitigasi dengan LLM, SHAP dan RAG | Q2 |
| 4. Pertahanan siber otonom | [Paper 12](paper12.md) | Keamanan keputusan dan dampak mitigasi lokal | **Q1** |
| 4 | [Paper 13](paper13.md) | Pertahanan kolaboratif dari deteksi hingga pemulihan layanan | **Q1** |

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

*From Federated Intrusion Detection to Threat Intelligence: Evidence-Based Alert Correlation and Risk-Aware Threat Prioritization*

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

**Prioritas saat ini adalah Paper 11 → Paper 12 → Paper 13.** Paper 5, 9 dan 10 dapat dikembangkan kemudian. Sejak awal, simpan ID kejadian, waktu, sumber, versi model, skor, atribusi dan keputusan agar analisis penghubung dapat menggunakan kembali bukti yang relevan. Catat komponen yang telah diuji dan yang masih berupa rancangan.

1. **Audit Paper 11.** Cocokkan ID peringatan, skor, penjelasan, biaya dan label evaluasi. Pisahkan pengamatan nyata dari proyeksi. Pastikan serangan yang tidak menghasilkan peringatan tetap masuk perhitungan dampak keseluruhan.
2. **Bangun simulator bersama.** Tetapkan kondisi awal, biaya gangguan, durasi tindakan, kemungkinan kegagalan, dan aturan pemulihan. Pisahkan pembuat kebijakan dari penilai dampak agar kebijakan tidak otomatis menang karena dinilai memakai rumusnya sendiri.
3. **Selesaikan Paper 12.** Bandingkan kebijakan dengan dan tanpa LLM pada kejadian yang sama. Uji lintas hari atau domain. Bekukan antarmuka, versi kebijakan dan skenario evaluasi. Jika LLM tidak membantu, pertahankan pembanding lokal terbaik untuk Paper 13 dan laporkan hasil negatifnya.
4. **Selesaikan Paper 13.** Pertahankan mekanisme lokal, lalu variasikan pelatihan federatif dan akses bukti eksternal secara terpisah. Uji laporan terlambat, berulang dan bertentangan. Ukur manfaat dan kerugian tiap klien hingga layanan pulih.
5. **Kembangkan Paper 5, 9 dan 10.** Audit ketersediaan data untuk setiap pertanyaan penghubung. Tambahkan pengujian terarah untuk klaim yang belum didukung, dan bedakan analisis retrospektif dari validasi pada data baru.
6. **Sintesis disertasi.** Telusuri kasus yang berhasil, ancaman yang terlewat, dan layanan normal yang terganggu. Identifikasi tahap yang paling berkontribusi terhadap setiap kegagalan. Pisahkan hasil pada trafik rekaman, dampak yang disimulasikan, dan klaim operasional yang memerlukan validasi tersendiri.

## 4. Batas kontribusi publikasi

Paper 12 menjadikan keputusan lokal dan konsekuensinya sebagai unit analisis. Paper 13 menjadikan perubahan hasil akibat pertukaran bukti sebagai unit analisis. Keduanya dapat berbagi simulator, tetapi harus mengungkapkan penggunaan ulang data dan kode, membedakan hipotesis utama, serta menyajikan bukti eksperimen baru untuk masing-masing klaim.
