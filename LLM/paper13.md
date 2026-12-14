# Paper 13 — Kapan Bukti dari Organisasi Lain Memperbaiki Keputusan Pertahanan?

**Judul kerja** — Pertahanan Siber Otonom Federatif melalui Kolaborasi Intelijen Ancaman dan Penalaran LLM dengan Pembatasan Informasi

**Status** — Draf ide berbahasa Indonesia. Target pengembangan Scopus Q1. Belum ada hasil eksperimen atau jaminan privasi formal.

## Posisi dalam disertasi

Paper ini merupakan paper penutup kedua dalam [roadmap disertasi](roadmap_disertasi.md). Integrasi keempat fungsi diuji melalui dampak kolaborasi terhadap deteksi, analisis bukti, keputusan dan pemulihan layanan di setiap organisasi.

## 1. Masalah penelitian

Organisasi A menerima peringatan yang sulit diklasifikasikan. Organisasi B dan C melaporkan pola serupa. Apakah laporan itu merupakan dua bukti independen atau salinan dari satu sumber? Jika keduanya keliru, keputusan bersama bisa lebih buruk daripada keputusan lokal.

[Paper 12](paper12.md) membahas kapan satu organisasi boleh bertindak mandiri. Paper 13 menguji **kapan organisasi tersebut sebaiknya mempercayai informasi eksternal, mengabaikannya, atau meminta peninjauan**. Organisasi tetap memegang kewenangan atas aset dan kebijakannya sendiri.

Landasan awal berasal dari [Paper 6](../federated/), [Paper 7](../federated1/) dan [Paper 8](../federated2/). Dua bentuk kolaborasi perlu dipisahkan dalam eksperimen, yaitu berbagi pembaruan model saat pelatihan federatif dan berbagi ringkasan bukti saat mengambil keputusan.

## 2. Pertanyaan riset

| RQ | Pertanyaan | Bukti yang diperlukan |
|---|---|---|
| RQ1 | Apakah pertukaran bukti memperbaiki keputusan setelah model deteksi dibekukan? | Bandingkan klien yang sama dengan dan tanpa informasi eksternal. |
| RQ2 | Apakah pembobotan berdasarkan keandalan, usia dan asal bukti mengurangi dampak laporan yang bertentangan? | Variasikan keterlambatan, duplikasi, kelengkapan dan kualitas laporan. |
| RQ3 | Kapan LLM memberi manfaat dibandingkan agregasi numerik atas informasi yang sama? | Bandingkan keputusan berpasangan, dukungan bukti, biaya dan latensi. |
| RQ4 | Berapa banyak informasi yang perlu dibagikan agar manfaat kolaborasi tetap terasa bagi klien yang paling dirugikan? | Bandingkan beberapa tingkat perincian ringkasan dan ukur manfaat per klien serta risiko pengungkapan. |

## 3. Rancangan kerja

### 3.1 Klien dan data

Gunakan klien simulasi dengan identitas tetap sepanjang periode pengamatan, distribusi trafik berbeda, serta kebijakan dan kepentingan aset lokal. Mulai dari tiga klien untuk memeriksa alur data. Jumlah klien dan domain untuk evaluasi utama ditetapkan setelah audit data. Partisi acak satu dataset menjadi kontrol. Jangan menyebut klien sintetis sebagai organisasi nyata.

Jika memakai UNSW-NB15, CIC-IDS2017 dan CSE-CIC-IDS2018, dokumentasikan perbedaan skema serta kategori. Rekaman dari tahun berbeda tidak otomatis mewakili satu insiden bersama. Pisahkan evaluasi transfer antardomain dari simulasi insiden terkoordinasi dengan waktu dan hubungan kejadian yang didefinisikan secara eksplisit.

### 3.2 Ringkasan bukti

| Informasi | Fungsi dalam pengambilan keputusan |
|---|---|
| ID sumber samaran dan ID asal bukti | Mengenali laporan berulang dari asal yang sama |
| Jendela waktu dan usia laporan | Menurunkan bobot informasi yang kedaluwarsa |
| Kategori dugaan dan tingkat ketidakpastian | Menilai kesesuaian dengan peringatan lokal |
| Ringkasan bukti terstandardisasi | Memungkinkan pemeriksaan alasan tanpa mengirim trafik mentah |
| Versi detektor dan riwayat kalibrasi | Menilai keterbandingan serta keandalan sumber |

Secara bawaan, data aliran mentah, alamat IP, identitas pengguna dan konfigurasi internal tetap lokal. Penerima memeriksa kelengkapan dan mengelompokkan laporan menurut asal. Tingkat kepercayaan hanya boleh diperbarui dari umpan balik yang sudah tersedia sebelum keputusan saat ini.

### 3.3 Pengambilan keputusan lokal

Bandingkan tingkat risiko sebelum dan sesudah menerima ringkasan. LLM lokal diminta menunjukkan ID bukti yang mendukung maupun bertentangan dengan usulan. Kebijakan lokal menentukan apakah sistem tetap memantau, meminta tinjauan, atau menjalankan respons terbatas dalam simulator. Catat keputusan sebelum kolaborasi agar manfaat maupun kerugiannya dapat dihitung pada kejadian yang sama.

## 4. Eksperimen yang diusulkan

| Kode | Detektor | Informasi pada waktu keputusan | Tujuan |
|---|---|---|---|
| F0 | Lokal | Lokal saja | Acuan organisasi mandiri |
| F1 | Federatif | Lokal saja | Efek pelatihan federatif |
| F2 | Lokal | Ringkasan berbobot dan LLM lokal | Efek kolaborasi tanpa pelatihan federatif |
| F3 | Federatif | Ringkasan berbobot dan LLM lokal | Sistem lengkap |
| F4 | Federatif | Ringkasan dengan bobot seragam dan LLM lokal | Efek pembobotan sumber |
| F5 | Federatif | Ringkasan berbobot dengan aturan numerik tanpa LLM | Efek penalaran LLM |

F0 dan F1 menggunakan pengambil keputusan lokal yang sama dengan F2 dan F3, tanpa laporan eksternal. Bekukan model yang sama untuk F1, F3, F4 dan F5. Samakan anggaran label, batas tinjauan, kebijakan dan urutan kejadian. Perbandingan utama F3 dengan F1 mengukur efek tambahan pertukaran bukti. F3 dengan F5 menguji apakah LLM diperlukan.

### Kondisi pengujian

1. **Bukti saling melengkapi.** Satu klien melihat pola yang belum cukup terwakili di klien lain.
2. **Bukti berulang.** Beberapa laporan berasal dari satu kejadian. Uji apakah sistem terlalu percaya diri ketika laporan yang sama dihitung berulang.
3. **Bukti bertentangan.** Sebagian laporan sintetis terlambat, tidak lengkap atau keliru. Ukur kapan kembali ke keputusan lokal lebih aman.
4. **Perbedaan kebijakan.** Bukti sama diterima oleh dua klien dengan biaya gangguan berbeda. Keputusan berbeda dapat tepat jika keduanya sesuai konteks lokal.

## 5. Kriteria evaluasi

Untuk setiap klien, hitung **manfaat kolaborasi** sebagai kerugian rata-rata F1 dikurangi kerugian rata-rata F3 pada kejadian yang sama. Nilai positif berarti berbagi bukti membantu. Nilai negatif menandakan klien dirugikan. Gunakan matriks biaya yang disepakati sebelum pengujian.

- **Manfaat dan pemerataan** — rerata antarklien dengan bobot sama, manfaat terendah, proporsi klien yang dirugikan, serta perbandingan keputusan yang membaik dan memburuk.
- **Keselamatan** — dampak terhadap trafik normal, serangan tanpa respons tepat waktu, pelanggaran kebijakan lokal dan beban analis.
- **Kualitas penalaran** — klaim tanpa dukungan, kesalahan atribusi sumber dan perubahan keputusan akibat duplikasi laporan.
- **Minimisasi informasi** — bandingkan kategori saja, kategori beserta ketidakpastian, dan ringkasan dengan bukti tambahan. Audit kemunculan atribut terlarang dan ukur volume informasi yang dibagikan. Penghilangan data mentah belum membuktikan privasi formal.
- **Biaya** — byte komunikasi per kejadian, waktu hingga keputusan dan biaya inferensi. Pisahkan biaya pelatihan federatif dari biaya pertukaran ringkasan.

Gunakan pemisahan temporal. Cegah salinan kejadian yang sama tersebar antara pelatihan dan pengujian. Ulangi dengan beberapa pembagian klien dan urutan waktu. Laporkan hasil tiap klien jika jumlahnya kecil. Banyaknya aliran tidak menggantikan jumlah organisasi independen.

### 5.1 Validasi arsitektur dari deteksi hingga pemulihan

Untuk tiap skenario, putar ulang rangkaian kejadian yang sama dengan dan tanpa bukti eksternal. Pertahankan versi kebijakan lokal Paper 12, batas waktu, kapasitas analis dan model dampak simulator. Bila kebijakan terbaik Paper 12 tidak memakai LLM, sertakan kebijakan itu sebagai acuan tambahan. Gunakan bukti eksternal hanya setelah waktu kedatangannya.

Telusuri perubahan keputusan hingga kondisi layanan setelah mitigasi. Bedakan kasus ketika kolaborasi mencegah kerugian, ketika informasi terlambat sehingga tidak mengubah hasil, dan ketika satu laporan keliru memicu gangguan di beberapa klien. Ukur jumlah klien terdampak, total waktu gangguan, waktu pemulihan dan keberhasilan pembatalan. Sertakan serangan yang luput dari detektor dalam evaluasi keseluruhan agar manfaat kolaborasi tidak hanya dihitung pada kasus yang berhasil dieskalasi.

## 6. Kontribusi yang ingin dibuktikan

1. Memisahkan manfaat model federatif dari manfaat kolaborasi saat inferensi.
2. Menilai apakah riwayat keandalan dan asal bukti dapat membatasi keputusan buruk ketika informasi antarklien bertentangan.
3. Mengidentifikasi tingkat perincian ringkasan yang masih bermanfaat dengan biaya komunikasi dan pengungkapan informasi yang terukur.

Jika F3 tidak mengungguli F5, laporkan kondisi ketika agregasi numerik memadai. Jika rerata membaik tetapi klien tertentu dirugikan, teliti kondisi yang memicu kerugian tersebut sebelum menyimpulkan bahwa kolaborasi bermanfaat.

## 7. Catatan terbuka

- [ ] Audit artefak Paper 6–8 untuk menemukan prediksi per klien, waktu, identitas klien dan model yang dapat digunakan kembali.
- [ ] Tentukan bagaimana mengaitkan kejadian lintas klien tanpa memakai label uji sebagai masukan.
- [ ] Rumuskan batas informasi yang boleh dibagikan dan siapa yang dapat melihatnya.
- [ ] Tentukan pembanding literatur terkini dan kriteria keberhasilan sebelum eksperimen utama.

**Bahan ide** — [Judul 1–4](referensi/judul.md), [pemetaan penelitian Level 2](referensi/referensi.md), [integrasi LLM dan IDS](referensi/referensi2.md), [daftar awal jurnal](referensi/daftar_jurnal.md).
