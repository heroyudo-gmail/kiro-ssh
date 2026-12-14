# Diagnosis Kegagalan Generalisasi Deteksi Intrusi Lintas Dataset dengan SHAP dan Analisis Pergeseran Distribusi

<!-- Lengkapi nama penulis dan kontak korespondensi sebelum pengiriman. -->
Politeknik Elektronika Negeri Surabaya (PENS), Surabaya, Indonesia

## Abstrak

Detektor intrusi dengan kualitas pemeringkatan tinggi masih dapat melewatkan hampir semua serangan. Kami menguji bagaimana pergeseran distribusi dan atribusi fitur membantu membedakan masalah pemeringkatan, ambang keputusan, dan transfer data latih. XGBoost dan Random Forest dievaluasi dua arah antara CIC-IDS2017 dan CSE-CIC-IDS2018 dengan pemisahan hari, lima seed, dan pengujian eksternal pada dua berkas CIC-DDoS2019. Kami membandingkan enam strategi akses label serta enam strategi fitur dan melacak perubahan atribusi TreeSHAP pada aliran yang sama. Dari 2017 ke 2018, XGBoost mencapai ROC-AUC 0,964 tetapi hanya mendeteksi 1,3% serangan pada ambang 0,5. Arah sebaliknya menghasilkan ROC-AUC 0,386. Pada arah kedua, pelatihan XGBoost hanya dengan 500 label target menghasilkan MCC 0,623 dibandingkan 0,249 saat data sumber disertakan. Atribusi ukuran segmen minimum arah maju berlawanan tanda pada alarm palsu dan serangan yang terlewat. Kombinasi peringkat SHAP dan jarak Wasserstein belum mengungguli seleksi acak secara konsisten. Hasil ini mendukung penggunaan atribusi untuk menelusuri kesalahan, dengan manfaat seleksi fitur dan adaptasi yang bergantung pada domain dan hari pengujian.

**Kata kunci** — deteksi intrusi, generalisasi lintas dataset, TreeSHAP, pergeseran distribusi, adaptasi dengan label terbatas.

## Abstract

A network intrusion detector can rank attacks above benign flows yet miss almost every attack at its operating threshold. We evaluated XGBoost and Random Forest in both transfer directions between CIC-IDS2017 and CSE-CIC-IDS2018 using disjoint recording days, five seeds, and an external test on two CIC-DDoS2019 files. We compared six target-label policies and six feature strategies and tracked TreeSHAP contributions on matched flows. From 2017 to 2018, XGBoost achieved a ROC-AUC of 0.964 but detected only 1.3% of attacks at a threshold of 0.5. In the reverse direction, ROC-AUC fell to 0.386. With 500 target labels in this direction, target-only XGBoost achieved a Matthews correlation coefficient of 0.623 compared with 0.249 for joint training. Minimum forward segment size had opposite mean signed contributions for false alarms and missed attacks. Combining SHAP and Wasserstein ranks did not consistently outperform random feature selection. These findings support error-specific attribution for diagnosis while showing that the benefits of adaptation depend on the transfer direction and recording days.

**Keywords** — intrusion detection, cross-dataset generalization, TreeSHAP, distribution shift, label-efficient adaptation.

## 1. Pendahuluan

Transformasi digital memperluas permukaan serangan jaringan dan meningkatkan kebutuhan
terhadap NIDS yang andal. Pendekatan pembelajaran mesin banyak dipakai karena mampu
mempelajari pola trafik dari dataset benchmark seperti CIC-IDS2017 [1] dan CSE-CIC-IDS2018. Beragam detektor semacam ini terdokumentasi dalam survei [2], [3], [4].
Namun, performa tinggi pada evaluasi within-dataset tidak menjamin keandalan operasional
pada lingkungan yang berbeda [5], [6]. Layeghy dan Portmann [7] menunjukkan bahwa model NIDS yang nyaris sempurna pada tolok ukur sintetis sering
tidak tergeneralisasi ke jaringan lain, karena perbedaan infrastruktur dan protokol
dapat mengubah distribusi fitur. Tinjauan
transfer learning untuk IDS [8] menegaskan bahwa adaptasi domain menjadi
kebutuhan ketika label pada domain target langka.

Dua persoalan metodologis menonjol. **Pertama, kebocoran data (data leakage)** muncul bila
seleksi fitur, standardisasi, atau oversampling dilakukan sebelum pemisahan latih-uji,
menghasilkan estimasi performa yang terlalu optimistis. **Kedua, kesesuaian skema fitur
tidak menjamin kesesuaian distribusi**: meskipun nama dan jumlah fitur cocok (karena alat
ekstraksi sama, yaitu CICFlowMeter), nilai statistik fitur dapat berbeda akibat perbedaan
komposisi serangan dan kondisi perekaman. Sejumlah karya mendokumentasikan isu kualitas
label/fitur pada dataset ini [9], [10], [11], [12], [13] dan mempertanyakan seberapa jauh
tolok ukur sintetis mencerminkan trafik nyata [14]. Karena itu, evaluasi lintas-dataset yang kredibel
menuntut pipeline yang sadar-kebocoran dan, idealnya, analisis transfer dua arah agar
keandalan model tidak dinilai dari satu arah saja.

SHAP [15] dan LIME [16] membantu menelusuri keputusan individual. Literatur XAI untuk deteksi intrusi [17–21] memberi landasan untuk menilai fitur mana yang digunakan detektor. Namun, daftar fitur global tidak menjawab apakah model menggunakan fitur itu dengan cara yang sama pada serangan yang terlewat dan trafik normal. Penelitian tentang invariansi domain [22] dan keseragaman fitur [23] memotivasi pertanyaan lanjutan. Jika fitur penting di sumber mengalami pergeseran di target, apakah membuangnya atau menurunkan prioritasnya benar-benar memperbaiki deteksi?

### 1.1 Pertanyaan penelitian

- **RQ1.** Seberapa besar perubahan kualitas pemeringkatan dan keputusan biner ketika model berpindah domain?
- **RQ2.** Bagaimana pergeseran distribusi fitur dan atribusi SHAP menjelaskan pola kesalahan di target?
- **RQ3.** Apakah seleksi fitur berdasarkan SHAP, sendiri atau bersama ukuran pergeseran, meningkatkan MCC lintas domain?
- **RQ4.** Pada anggaran label yang sama, kapan penyesuaian ambang atau pelatihan ulang membantu, dan bagaimana atribusi berubah pada serangan yang kembali terdeteksi?

### 1.2 Kontribusi

1. Kami memisahkan hari pelatihan, adaptasi, dan pengujian menurut peran domain, mengaudit irisan vektor fitur dua arah, dan menguji model beku pada sebagian data tahun 2019.
2. Kami memisahkan kualitas pemeringkatan dari konsekuensi ambang melalui AUC, sensitivitas dan tingkat alarm palsu.
3. Kami menghubungkan pergeseran fitur dengan atribusi per kelas dan per jenis kesalahan, lalu melacak keputusan sebelum dan sesudah adaptasi pada ID aliran yang sama.
4. Kami menguji nilai prediktif diagnosis SHAP melalui seleksi fitur dengan dimensi setara dan penghapusan lima fitur teratas.
5. Kami membandingkan empat penggunaan label target dengan menghitung biaya label untuk kalibrasi dan pelatihan dalam satu anggaran.

## 2. Metode penelitian

### 2.1 Panel lintas hari dan audit data

CIC-IDS2017 (17) dan CSE-CIC-IDS2018 (18) bergantian menjadi sumber dan target. Di setiap arah, pool awal sumber menjadi data latih dan pool awal target tersedia untuk adaptasi. Hari uji sumber mengukur transfer lintas hari dalam dataset yang sama. Hari uji target tetap sama untuk seluruh strategi dalam satu arah. Dua berkas CIC-DDoS2019 [37] menjadi pengujian eksternal terpisah. Kami hanya menggunakan 76 kolom yang tersedia pada ketiga panel setelah penyeragaman nama, tanpa pemetaan semantik antar-ekstraktor. Port tujuan, protokol, waktu, label, dan salinan panjang header dikeluarkan dari prediktor. Label *benign* dikodekan 0 dan serangan 1.

**Tabel 1. Pembentukan panel.** Unik menghitung kandidat sebelum penghapusan irisan dan pembatasan akhir. Irisan menghitung kandidat yang muncul di panel terdahulu. Kolom terakhir menghitung sel fitur yang perlu diimputasi.

| Panel | Hari atau berkas | Unik | Irisan | N akhir | Serangan | Sel kosong |
|---|---|---:|---:|---:|---:|---:|
| 17 awal | Senin–Kamis | 261097 | 0 | 50000 | 5436 | 50 |
| 18 awal | 14–15 Februari | 91497 | 119 | 50000 | 4596 | 230 |
| 17 uji | Jumat | 141067 | 1701 | 20000 | 5243 | 24 |
| 18 uji | 16 Februari | 44669 | 35 | 20000 | 9326 | 0 |
| 19 eksternal | 03-11/Portmap dan UDPLag | 15997 | 0 | 15997 | 14177 | 116 |

Kami menetapkan berkas berdasarkan hari sebelum menghitung statistik apa pun. Setelah membuang baris tanpa label dan header berulang, tiap baris mendapat prioritas acak (seed 2404). Kami mengambil paling banyak 60.000 baris per berkas, menggabungkannya menurut panel, lalu menyimpan kemunculan pertama menurut urutan prioritas untuk setiap hash 64-bit dari 76 nilai float32 tanpa label. Nilai tak hingga dan nonnumerik diperlakukan sebagai kosong. Panel diproses menurut urutan Tabel 1, dengan batas 50.000 untuk pool awal dan 20.000 untuk uji. Program memeriksa kembali agar tidak ada ID bersama. Pemeriksaan tambahan sesudah imputasi median sumber juga menemukan nol irisan antara uji target dan kedua pool awal pada skema lengkap di kedua arah. Vektor yang sama setelah reduksi dimensi, kemiripan antarsesi, dan dependensi antaraliran masih mungkin terjadi. Pengambilan per berkas dan deduplikasi mengubah prevalensi sehingga hasil berlaku untuk panel ini.

### 2.2 Model dan akses data

Kami menggunakan Random Forest (RF) [25,26] dengan 60 pohon, kedalaman maksimum 14 dan minimal dua observasi per daun, serta XGBoost (XGB) [27] dengan 60 pohon, kedalaman 5, laju belajar 0,1, proporsi baris dan kolom 0,85 serta algoritme histogram. Hiperparameter tetap untuk setiap arah. Kami tidak menerapkan penskalaan atau SMOTE [24]. Median dihitung dari latih sumber untuk semua model yang memakai sumber. Model khusus target memakai hanya data latih target yang diizinkan. Jika seluruh kolom kosong, nilai pengganti adalah nol.

**Tabel 2. Akses label target.** Sumber penuh terdiri atas 50.000 observasi. Nilai n adalah 50, 250, 500, 2.500 atau 5.000 label (0,1%, 0,5%, 1%, 5% atau 10% dari pool target). Pengacakan tanpa stratifikasi menghasilkan subset bertingkat yang sama untuk semua metode pada setiap seed.

| Kode | Pelatihan | Kalibrasi ambang | Total label target |
|---|---|---|---:|
| B0 | Sumber | Tidak | 0 |
| B1 | Sumber beku | n | n |
| B2 | Target n | Tidak | n |
| B3 | Sumber dan target n, dilatih ulang | Tidak | n |
| B4 | Sumber dan 80% dari n | Sisa 20% terpisah | n |
| B5 | Seluruh pool awal target | Tidak | 50000 |

Skor minimal τ menghasilkan prediksi serangan. Ambang baku 0,5 diganti pada B1 dan B4 dengan skor unik yang memaksimalkan Matthews correlation coefficient (MCC) pada bagian kalibrasi. Kandidat diperiksa dari skor tertinggi ke terendah, dengan mengabaikan prediksi konstan. Jika seri, ambang terbesar dipilih. Satu kelas atau skor konstan mengembalikan τ ke 0,5. Kalibrasi di sini mengubah titik keputusan tanpa mengubah urutan skor. B4 sekaligus mengurangi data latih dan menyesuaikan ambang. B5 merupakan referensi dengan label penuh yang juga menghadapi perubahan hari.

### 2.3 Pengukuran pergeseran dan penjelasan model

Untuk tiap seed kami mengambil 4.000 baris latih sumber dan 4.000 baris pool target tanpa menggunakan label serangan target. Untuk fitur j, W adalah jarak Wasserstein orde satu dibagi simpangan baku populasi latih sumber (pembagi satu jika konstan). KS adalah selisih absolut maksimum dua fungsi distribusi empiris. XGB terpisah memprediksi identitas domain pada 6.000 baris gabungan yang diacak, lalu diuji pada 2.000 sisanya. AUC domain mengukur keterpisahan kedua pool. Analisis ini tidak mengidentifikasi perubahan distribusi label bersyarat secara langsung.

Kami menghitung TreeSHAP [15,36] dengan opsi `pred_contribs=True` bawaan XGBoost. Bobot lintasan pohon yang dipelajari saat pelatihan menjadi acuan, tanpa matriks latar eksternal. Program memeriksa bahwa bias ditambah jumlah atribusi sama dengan margin mentah (log-odds serangan) hingga toleransi numerik. Kontribusi positif menaikkan margin. Kepentingan global I adalah rerata nilai absolut atribusi pada 1.000 observasi acak latih sumber atau 1.000 observasi acak uji target tanpa pengembalian. W SHAP membandingkan distribusi atribusi **bertanda** sumber dan target pada model B0 yang sama dalam satuan log-odds.

Kami mengevaluasi B0 dan B3 dengan 500 label pada indeks uji target yang sama. Untuk setiap kelas, TP, TN, FP, FN dan FN yang beralih ke TP, kami mengambil hingga 256 observasi acak tanpa pengembalian per kelompok berdasarkan keputusan awal. Tiap kelompok memakai ID yang sama untuk kedua model. Contoh individual memakai observasi pertama hasil undian. Acuan pohon ikut berubah setelah pelatihan ulang sehingga perbedaan atribusi bersifat deskriptif. Kami tidak membandingkan besaran SHAP XGB dengan RF. Atribusi uji hanya dipakai setelah prediksi, terpisah dari pemilihan fitur.

### 2.4 Ablasi fitur

XGB dilatih ulang pada k ∈ {5, 10, 20} dengan ambang 0,5. F0 memakai seluruh 76 fitur. F1 mengurutkan *gain* menurun, F2 mengurutkan I sumber menurun, F3 mengurutkan W menaik dan F4 meminimalkan jumlah peringkat I menurun serta W menaik dengan bobot sama. F5 memakai satu permutasi acak per seed dengan k yang sama. F3 dan F4 memerlukan akses fitur target tanpa label. Kontrol tambahan membuang lima fitur teratas F2 dan mempertahankan 71 fitur. Tidak ada label uji untuk memilih fitur atau k.

### 2.5 Evaluasi dan ketidakpastian

MCC [32] menjadi ukuran utama dan diberi nilai nol jika penyebutnya nol. Kami juga melaporkan ROC-AUC, average precision (AP), F1 berbobot prevalensi (F1w), sensitivitas (TPR) dan tingkat alarm palsu (FPR). Semua rerata memakai seed 42, 1, 7, 123 dan 2024. Notasi ± h menyatakan setengah lebar interval kepercayaan 95% berbasis t dengan empat derajat bebas. Untuk perbandingan berpasangan, h dihitung dari selisih per seed dan Cohen dz dari rerata selisih dibagi simpangan bakunya. Kami menerapkan koreksi Holm atas uji t dua sisi secara terpisah untuk 12 kontras adaptasi pada n = 500 dan 12 kontras seleksi fitur. Jika variasi selisih nol, dz tidak didefinisikan dan p diatur ke satu secara konservatif.

Semua korelasi peringkat Spearman memakai 76 fitur termasuk peringkat seri. Stabilitas S adalah rerata korelasi sepuluh pasangan seed pada kondisi yang sama. Perubahan peringkat dari B0 ke B3 dihitung dalam setiap seed. Panel uji dan pembagian hari tetap, sehingga kelima seed hanya menggambarkan variasi pengacakan dan pelatihan. Interval individual tidak dikoreksi untuk perbandingan ganda. Dengan lima pengamatan, inferensi bersifat eksploratif.

## 3. Hasil dan pembahasan

### 3.1 RQ1 — Pemeringkatan dan keputusan pada hari yang berbeda

**Tabel 3. Rerata lima seed.** *Within* menguji model sumber pada hari uji sumber, *external* pada panel 2019. B0–B5 diuji pada hari uji target. B1–B4 menggunakan 500 label. B5 setara dengan *within* arah sebaliknya. Angka 0,000 dapat berasal dari pembulatan. Tabel menggunakan titik desimal.

| Arah | Model | Uji | MCC ± h | AUC | AP | F1w | TPR | FPR | τ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 17→18 | XGB | within | 0.470 ± 0.188 | 0.955 | 0.894 | 0.770 | 0.295 | 0.001 | 0.500 |
| 17→18 | XGB | B0 | 0.057 ± 0.083 | 0.964 | 0.977 | 0.384 | 0.013 | 0.000 | 0.500 |
| 17→18 | XGB | B5 | 0.032 ± 0.009 | 0.321 | 0.581 | 0.305 | 0.997 | 0.992 | 0.500 |
| 17→18 | XGB | external | -0.031 ± 0.003 | 0.782 | 0.944 | 0.024 | 0.000 | 0.003 | 0.500 |
| 17→18 | XGB | B1 | 0.009 ± 0.237 | 0.964 | 0.977 | 0.351 | 0.825 | 0.795 | 0.046 |
| 17→18 | XGB | B2 | -0.930 ± 0.002 | 0.060 | 0.445 | 0.033 | 0.060 | 0.987 | 0.500 |
| 17→18 | XGB | B3 | 0.046 ± 0.106 | 0.988 | 0.988 | 0.386 | 0.014 | 0.000 | 0.500 |
| 17→18 | XGB | B4 | 0.630 ± 0.566 | 0.991 | 0.990 | 0.762 | 0.603 | 0.003 | 0.162 |
| 17→18 | RF | within | 0.710 ± 0.000 | 0.948 | 0.889 | 0.879 | 0.582 | 0.001 | 0.500 |
| 17→18 | RF | B0 | 0.073 ± 0.002 | 0.867 | 0.863 | 0.382 | 0.010 | 0.000 | 0.500 |
| 17→18 | RF | B5 | -0.291 ± 0.435 | 0.078 | 0.370 | 0.307 | 0.046 | 0.323 | 0.500 |
| 17→18 | RF | external | -0.021 ± 0.016 | 0.791 | 0.960 | 0.023 | 0.000 | 0.001 | 0.500 |
| 17→18 | RF | B1 | 0.458 ± 0.260 | 0.867 | 0.863 | 0.683 | 0.472 | 0.078 | 0.024 |
| 17→18 | RF | B2 | -0.222 ± 0.429 | 0.041 | 0.422 | 0.314 | 0.010 | 0.201 | 0.500 |
| 17→18 | RF | B3 | 0.073 ± 0.002 | 0.745 | 0.783 | 0.382 | 0.010 | 0.000 | 0.500 |
| 17→18 | RF | B4 | 0.167 ± 0.096 | 0.704 | 0.765 | 0.434 | 0.066 | 0.003 | 0.309 |
| 18→17 | XGB | within | 0.032 ± 0.009 | 0.321 | 0.581 | 0.305 | 0.997 | 0.992 | 0.500 |
| 18→17 | XGB | B0 | -0.208 ± 0.033 | 0.386 | 0.237 | 0.569 | 0.000 | 0.149 | 0.500 |
| 18→17 | XGB | B5 | 0.470 ± 0.188 | 0.955 | 0.894 | 0.770 | 0.295 | 0.001 | 0.500 |
| 18→17 | XGB | external | -0.089 ± 0.083 | 0.513 | 0.875 | 0.036 | 0.008 | 0.032 | 0.500 |
| 18→17 | XGB | B1 | -0.065 ± 0.037 | 0.386 | 0.237 | 0.620 | 0.000 | 0.018 | 0.822 |
| 18→17 | XGB | B2 | 0.623 ± 0.179 | 0.938 | 0.880 | 0.842 | 0.495 | 0.006 | 0.500 |
| 18→17 | XGB | B3 | 0.249 ± 0.103 | 0.782 | 0.625 | 0.685 | 0.109 | 0.005 | 0.500 |
| 18→17 | XGB | B4 | 0.175 ± 0.219 | 0.790 | 0.653 | 0.674 | 0.092 | 0.006 | 0.517 |
| 18→17 | RF | within | -0.291 ± 0.435 | 0.078 | 0.370 | 0.307 | 0.046 | 0.323 | 0.500 |
| 18→17 | RF | B0 | 0.008 ± 0.018 | 0.403 | 0.230 | 0.631 | 0.015 | 0.013 | 0.500 |
| 18→17 | RF | B5 | 0.710 ± 0.000 | 0.948 | 0.889 | 0.879 | 0.582 | 0.001 | 0.500 |
| 18→17 | RF | external | -0.078 ± 0.014 | 0.549 | 0.870 | 0.023 | 0.000 | 0.009 | 0.500 |
| 18→17 | RF | B1 | -0.075 ± 0.077 | 0.403 | 0.230 | 0.613 | 0.023 | 0.068 | 0.367 |
| 18→17 | RF | B2 | 0.663 ± 0.049 | 0.939 | 0.869 | 0.865 | 0.578 | 0.019 | 0.500 |
| 18→17 | RF | B3 | 0.419 ± 0.093 | 0.884 | 0.776 | 0.751 | 0.247 | 0.005 | 0.500 |
| 18→17 | RF | B4 | 0.201 ± 0.372 | 0.884 | 0.781 | 0.691 | 0.144 | 0.003 | 0.735 |

Dari 2017 ke 2018, MCC XGB turun dari 0,470 ke 0,057 meskipun AUC berubah dari 0,955 ke 0,964. Pada ambang 0,5, sensitivitas hanya 0,013. Menurunkan ambang melalui B1 meningkatkan sensitivitas menjadi 0,825 sekaligus menghasilkan FPR 0,795. Ambang yang dipilih pada 14–15 Februari tidak memberikan kompromi yang baik pada 16 Februari. RF merespons berbeda. B1 mencapai sensitivitas 0,472 dengan FPR 0,078.

Pada arah 2018 ke 2017, AUC B0 kedua model berada di bawah 0,5. Bahkan pada uji lintas hari dalam 2018, AUC hanya 0,321 untuk XGB dan 0,078 untuk RF. Jadi sumber masalah tidak dapat diatribusikan seluruhnya pada perpindahan dataset. F1w RF sebesar 0,631 di target 2017 juga menyamarkan sensitivitas 0,015 dan MCC 0,008.

Di panel eksternal, serangan mencakup 88,6% observasi. AP sebesar 0,944 pada XGB sumber 2017 perlu dibaca terhadap prevalensi tinggi tersebut. MCC keempat model sumber bernilai negatif dan sensitivitas rerata tertinggi hanya 0,008. Evaluasi ini terbatas pada dua berkas dan tidak mengukur generalisasi ke seluruh serangan tahun 2019.

### 3.2 RQ2 — Apakah model mengandalkan fitur yang bergeser?

**Tabel 4. Keterpisahan domain, korelasi peringkat dan MCC ablasi XGB.** S dilaporkan sebagai rerata (minimum–maksimum) antarpasangan seed. Kolom F0 dan penghapusan fitur memakai MCC ± h.

| Arah | AUC domain | ρ(I,W) | ρ(B0,B3) | S sumber | S B0 | S B3 | F0 | Tanpa 5 teratas |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 17→18 | 0.996 | 0.452 | 0.892 | 0.894 (0.871–0.946) | 0.862 (0.833–0.924) | 0.886 (0.854–0.918) | 0.057 ± 0.083 | 0.128 ± 0.004 |
| 18→17 | 0.997 | 0.346 | 0.754 | 0.826 (0.701–0.888) | 0.838 (0.733–0.884) | 0.865 (0.817–0.928) | -0.208 ± 0.033 | -0.007 ± 0.008 |

**Tabel 5. Lima fitur terpenting di sumber per arah.** I B0 dan I B3 dihitung di uji target. W dan KS membandingkan pool awal. W SHAP membandingkan sumber dan hari uji target untuk B0.

| Arah | Fitur | I sumber | I B0 | I B3 | W | KS | W SHAP |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 17→18 | bwd packet length std | 1.012 | 0.744 | 0.719 | 0.291 | 0.142 | 0.640 |
| 17→18 | init_win_bytes_backward | 0.692 | 0.354 | 0.343 | 0.548 | 0.098 | 0.397 |
| 17→18 | min packet length | 0.649 | 0.250 | 0.303 | 0.215 | 0.203 | 0.685 |
| 17→18 | init_win_bytes_forward | 0.623 | 0.439 | 0.430 | 0.226 | 0.198 | 0.906 |
| 17→18 | avg bwd segment size | 0.408 | 0.566 | 0.366 | 0.308 | 0.125 | 0.252 |
| 18→17 | min_seg_size_forward | 3.948 | 4.243 | 3.173 | 1.130 | 0.394 | 1.825 |
| 18→17 | init_win_bytes_forward | 0.911 | 0.955 | 1.176 | 0.295 | 0.194 | 0.268 |
| 18→17 | bwd packet length std | 0.226 | 0.327 | 0.265 | 1.082 | 0.148 | 0.136 |
| 18→17 | fwd iat max | 0.104 | 0.177 | 0.159 | 0.280 | 0.203 | 0.085 |
| 18→17 | init_win_bytes_backward | 0.099 | 0.158 | 0.445 | 0.265 | 0.099 | 0.081 |

![Kepentingan sumber dan pergeseran fitur pada dua arah transfer](figure-p4/p4_shift_day.png)

*Gambar 1. Setiap titik mewakili satu fitur. Sumbu horizontal memakai ln(1 + W) untuk mengurangi pengaruh nilai ekstrem. Warna menunjukkan jarak distribusi atribusi. Titik yang berimpit dapat mewakili beberapa fitur.*

AUC domain sedikitnya 0,996 menunjukkan bahwa model mudah membedakan asal data. Hubungan peringkat I dan W positif pada kedua arah. Akan tetapi, perubahan nilai fitur dan perubahan kontribusinya tidak selalu sejalan. Pada 17→18, W untuk `init_win_bytes_forward` hanya 0,226 tetapi W SHAP mencapai 0,906. Pada 18→17, `bwd packet length std` memiliki W 1,082 dengan W SHAP 0,136. Kedua ukuran juga memakai hari target berbeda sehingga selisihnya tidak mengisolasi respons model terhadap satu fitur.

**Tabel 6. Fitur dominan menurut kelas dan keputusan awal XGB.** Pasangan angka menunjukkan rerata absolut dan rerata bertanda dalam log-odds. Setiap seed dengan kelompok tidak kosong mendapat bobot sama. N adalah ukuran kelompok sebelum pengambilan sampel. Kolom B3 mengikuti anggota kelompok B0, termasuk yang berubah keputusan.

| Arah | Kelompok | Seed aktif | Min N | Maks N | B0 | B3 |
| --- | --- | --- | --- | --- | --- | --- |
| 17→18 | normal | 5 | 10674 | 10674 | bwd packet length std (1.07, -1.07) | bwd packet length std (1.05, -1.05) |
| 17→18 | attack | 5 | 9326 | 9326 | init_win_bytes_forward (0.63, +0.59) | init_win_bytes_forward (0.55, +0.42) |
| 17→18 | TP | 3 | 11 | 300 | init_win_bytes_forward (0.67, +0.67) | init_win_bytes_forward (0.59, +0.25) |
| 17→18 | TN | 5 | 10673 | 10674 | bwd packet length std (1.07, -1.07) | bwd packet length std (1.05, -1.05) |
| 17→18 | FP | 2 | 1 | 1 | init_win_bytes_forward (0.73, +0.73) | init_win_bytes_forward (0.82, -0.82) |
| 17→18 | FN | 5 | 9026 | 9326 | init_win_bytes_forward (0.63, +0.60) | init_win_bytes_forward (0.54, +0.43) |
| 17→18 | recovered | 3 | 3 | 386 | init_win_bytes_backward (0.71, +0.53) | init_win_bytes_backward (0.73, +0.48) |
| 18→17 | normal | 5 | 14757 | 14757 | min_seg_size_forward (4.35, -0.09) | min_seg_size_forward (3.23, -0.22) |
| 18→17 | attack | 5 | 5243 | 5243 | min_seg_size_forward (3.86, -3.60) | min_seg_size_forward (2.98, -2.75) |
| 18→17 | TP | 2 | 1 | 2 | min_seg_size_forward (5.55, +5.55) | min_seg_size_forward (3.34, +3.34) |
| 18→17 | TN | 5 | 12073 | 13272 | min_seg_size_forward (4.12, -1.16) | min_seg_size_forward (3.12, -0.96) |
| 18→17 | FP | 5 | 1485 | 2684 | min_seg_size_forward (5.82, +5.82) | min_seg_size_forward (3.83, +3.83) |
| 18→17 | FN | 5 | 5241 | 5243 | min_seg_size_forward (3.86, -3.54) | min_seg_size_forward (2.97, -2.69) |
| 18→17 | recovered | 5 | 301 | 802 | min_seg_size_forward (4.14, -4.09) | bwd packet length max (3.79, +3.79) |

Pada 18→17, `min_seg_size_forward` menaikkan margin serangan pada FP (+5,82) dan menurunkannya pada FN (−3,54). Rerata bertanda untuk semua trafik normal (−0,09) menyamarkan dua pola yang berbeda pada TN dan FP. Pada 17→18, `init_win_bytes_forward` justru memberi kontribusi positif pada FN (+0,60). Kontribusi tersebut tidak cukup untuk mengatasi bias dan kontribusi fitur lain. Kelompok FP arah ini hanya berisi satu kasus pada masing-masing dari dua seed, sehingga pola FP tidak dapat digeneralisasi.

### 3.3 RQ3 — Uji seleksi dan penghapusan fitur

**Tabel 7. MCC ± h untuk seleksi fitur XGB tanpa label target.** F1 menggunakan gain, F2 menggunakan SHAP, F3 memilih W rendah, F4 menggabungkan SHAP dan W, serta F5 memilih secara acak. F0 tercantum pada Tabel 4.

| Arah | k | F1 | F2 | F3 | F4 | F5 |
| --- | --- | --- | --- | --- | --- | --- |
| 17→18 | 5 | 0.017 ± 0.056 | -0.004 ± 0.004 | 0.000 ± 0.000 | 0.026 ± 0.044 | 0.031 ± 0.095 |
| 17→18 | 10 | 0.140 ± 0.034 | 0.006 ± 0.016 | 0.000 ± 0.000 | 0.068 ± 0.009 | 0.082 ± 0.073 |
| 17→18 | 20 | 0.064 ± 0.070 | 0.053 ± 0.090 | 0.000 ± 0.000 | 0.027 ± 0.042 | 0.081 ± 0.097 |
| 18→17 | 5 | -0.223 ± 0.162 | -0.122 ± 0.100 | 0.000 ± 0.000 | 0.008 ± 0.132 | -0.011 ± 0.036 |
| 18→17 | 10 | -0.120 ± 0.065 | -0.106 ± 0.025 | 0.000 ± 0.000 | 0.034 ± 0.106 | 0.063 ± 0.157 |
| 18→17 | 20 | -0.213 ± 0.051 | -0.176 ± 0.067 | -0.040 ± 0.027 | -0.029 ± 0.019 | -0.007 ± 0.050 |

Pada 17→18 dengan sepuluh fitur, F2 tertinggal 0,134 dari F1 (p Holm = 0,0121). F4 tidak konsisten mengungguli F5 pada kedua arah. Seleksi berdasarkan W rendah saja menghasilkan MCC mendekati nol pada kebanyakan konfigurasi. Fitur yang serupa distribusinya dapat membawa sedikit informasi untuk membedakan kelas.

Penghapusan lima fitur SHAP teratas meningkatkan rerata MCC dari 0,057 ke 0,128 dan dari −0,208 ke −0,007. Nilai akhir arah kedua masih dekat nol. Karena model dilatih ulang, perubahan itu mencakup interaksi dan substitusi antarprediktor. Tanpa kontrol penghapusan acak lima fitur, manfaat spesifik penghapusan berbasis SHAP belum terisolasi.

### 3.4 RQ4 — Adaptasi dengan anggaran label terbatas

**Tabel 8. MCC ± h menurut jumlah label target.** Tiap baris memakai total label yang sama untuk empat strategi.

| Arah | Model | n | B1 | B2 | B3 | B4 |
| --- | --- | --- | --- | --- | --- | --- |
| 17→18 | XGB | 50 | -0.045 ± 0.063 | 0.022 ± 0.081 | 0.099 ± 0.109 | 0.424 ± 0.614 |
| 17→18 | XGB | 250 | -0.007 ± 0.247 | -0.722 ± 0.521 | 0.140 ± 0.107 | 0.145 ± 0.171 |
| 17→18 | XGB | 500 | 0.009 ± 0.237 | -0.930 ± 0.002 | 0.046 ± 0.106 | 0.630 ± 0.566 |
| 17→18 | XGB | 2500 | -0.057 ± 0.047 | -0.225 ± 0.488 | 0.081 ± 0.020 | -0.049 ± 0.558 |
| 17→18 | XGB | 5000 | -0.047 ± 0.036 | -0.415 ± 0.609 | -0.391 ± 0.383 | -0.116 ± 0.258 |
| 17→18 | RF | 50 | 0.387 ± 0.419 | 0.027 ± 0.076 | 0.073 ± 0.002 | 0.161 ± 0.207 |
| 17→18 | RF | 250 | 0.490 ± 0.253 | 0.007 ± 0.013 | 0.072 ± 0.001 | 0.113 ± 0.132 |
| 17→18 | RF | 500 | 0.458 ± 0.260 | -0.222 ± 0.429 | 0.073 ± 0.002 | 0.167 ± 0.096 |
| 17→18 | RF | 2500 | 0.465 ± 0.255 | -0.401 ± 0.402 | 0.073 ± 0.002 | 0.089 ± 0.030 |
| 17→18 | RF | 5000 | 0.458 ± 0.260 | -0.490 ± 0.563 | 0.072 ± 0.001 | 0.127 ± 0.143 |
| 18→17 | XGB | 50 | -0.126 ± 0.162 | 0.101 ± 0.266 | -0.086 ± 0.049 | -0.069 ± 0.053 |
| 18→17 | XGB | 250 | -0.065 ± 0.037 | 0.553 ± 0.244 | 0.153 ± 0.223 | 0.028 ± 0.119 |
| 18→17 | XGB | 500 | -0.065 ± 0.037 | 0.623 ± 0.179 | 0.249 ± 0.103 | 0.175 ± 0.219 |
| 18→17 | XGB | 2500 | -0.050 ± 0.013 | 0.701 ± 0.009 | 0.470 ± 0.255 | 0.393 ± 0.202 |
| 18→17 | XGB | 5000 | -0.064 ± 0.038 | 0.704 ± 0.002 | 0.332 ± 0.010 | 0.308 ± 0.022 |
| 18→17 | RF | 50 | -0.133 ± 0.082 | 0.345 ± 0.236 | 0.025 ± 0.098 | 0.006 ± 0.023 |
| 18→17 | RF | 250 | -0.104 ± 0.049 | 0.599 ± 0.195 | 0.319 ± 0.022 | 0.147 ± 0.333 |
| 18→17 | RF | 500 | -0.075 ± 0.077 | 0.663 ± 0.049 | 0.419 ± 0.093 | 0.201 ± 0.372 |
| 18→17 | RF | 2500 | -0.099 ± 0.051 | 0.706 ± 0.003 | 0.708 ± 0.005 | 0.705 ± 0.006 |
| 18→17 | RF | 5000 | -0.099 ± 0.051 | 0.708 ± 0.002 | 0.709 ± 0.002 | 0.700 ± 0.022 |

![Kurva MCC untuk empat strategi adaptasi dan acuan B0](figure-p4/p4_budget_day.png)

*Gambar 2. Rerata MCC per anggaran. Jarak antartitik menunjukkan urutan anggaran. Garis putus-putus menunjukkan B0.*

Pada 17→18 dengan 500 label, XGB B2 hampir membalik keputusan yang diharapkan (MCC −0,930, TPR 0,060 dan FPR 0,987). Penambahan sumber dalam B3 memberi selisih positif 0,977 tetapi hanya menghasilkan MCC 0,046. B4 mencapai 0,630 dengan variasi besar. MCC untuk seed 42, 1, 7, 123 dan 2024 berturut-turut 0,966, 0,955, 0,941, 0,287 dan 0,000. Pada seed terakhir, seluruh observasi diprediksi normal meskipun AUC sebesar 0,993. Rerata B4 turun menjadi −0,049 pada 2.500 label. Kurva ini tidak menunjukkan pemulihan yang konsisten ketika jumlah label bertambah.

Pada 18→17, B2 mengungguli B3 dengan 500 label pada XGB dan RF. Penalti rerata akibat penggabungan sumber masing-masing 0,374 dan 0,244, dengan p Holm 0,0236 dan 0,0306. Pada 5.000 label RF, selisih rerata kedua strategi tinggal sekitar 0,001. Dampak pencampuran sumber bergantung pada komposisi data dan model. Data ini tidak mengisolasi mekanisme penyebab transfer negatif.

**Tabel 9. Perubahan deteksi serangan XGB dari B0 ke B3 pada 500 label.**

| Arah | Seed | FN awal | FN → TP | TP → FN |
| --- | --- | --- | --- | --- |
| 17→18 | 42 | 9315 | 3 | 9 |
| 17→18 | 1 | 9048 | 386 | 0 |
| 17→18 | 7 | 9326 | 0 | 0 |
| 17→18 | 123 | 9026 | 0 | 300 |
| 17→18 | 2024 | 9326 | 5 | 0 |
| 18→17 | 42 | 5243 | 305 | 0 |
| 18→17 | 1 | 5242 | 761 | 0 |
| 18→17 | 7 | 5243 | 802 | 0 |
| 18→17 | 123 | 5243 | 301 | 0 |
| 18→17 | 2024 | 5241 | 688 | 2 |

Pada 17→18, tiga serangan kembali terdeteksi pada seed 42 tetapi sembilan deteksi awal hilang. Pada seed 123, seluruh 300 deteksi awal hilang. Sebaliknya, pada 18→17 terdapat 301–802 FN yang kembali terdeteksi per seed dengan paling banyak dua TP yang hilang. Perhitungan ini melacak ID yang sama di dalam setiap seed. Menjumlahkannya antar-seed akan menghitung sebagian aliran berulang kali.

**Tabel 10. Contoh lokal FN yang menjadi TP pada seed 42.** Skor adalah probabilitas keluaran model. Bias dan kontribusi berada di ruang log-odds. Hanya tiga kontribusi absolut terbesar ditampilkan.

| Arah | Seed | ID | Model | Skor | Bias | Tiga kontribusi terbesar |
| --- | --- | --- | --- | --- | --- | --- |
| 17→18 | 42 | 9753707950848202758 | B0 | 0.35903 | -2.290 | bwd packet length std -0.94, init_win_bytes_backward +0.90, avg bwd segment size -0.74 |
| 17→18 | 42 | 9753707950848202758 | B3 | 0.51239 | -2.298 | init_win_bytes_backward +0.97, bwd packet length std -0.89, avg bwd segment size -0.48 |
| 18→17 | 42 | 17121528446057169142 | B0 | 0.00028 | -2.655 | min_seg_size_forward -4.06, init_win_bytes_forward -1.21, packet length mean -0.14 |
| 18→17 | 42 | 17121528446057169142 | B3 | 0.52545 | -2.624 | bwd packet length max +3.35, min_seg_size_forward -2.71, init_win_bytes_forward -0.53 |

Pada contoh 18→17, skor berubah dari 0,00028 menjadi 0,52545. Kontribusi negatif `min_seg_size_forward` melemah, sementara `bwd packet length max` memberikan kontribusi +3,35 setelah adaptasi. Pada contoh 17→18, penalti `avg bwd segment size` berkurang dari −0,74 menjadi −0,48. Kedua skor akhir hanya sedikit melampaui ambang. Hasil individual ini menjelaskan perubahan keputusan dan tidak menetapkan hubungan sebab akibat antara fitur trafik dan serangan.

### 3.5 Implikasi dan batas validitas

Sejalan dengan persoalan generalisasi NIDS [7,33], evaluasi lintas hari memperlihatkan bahwa kinerja dalam satu dataset pun dapat rendah. Peringkat SHAP yang relatif stabil antar-seed dapat menyertai detektor yang gagal. Karena itu, sebelum menafsirkan kepentingan fitur sebagai dasar seleksi, perlu dilihat tanda kontribusi pada jenis kesalahan tertentu dan diuji dampaknya melalui pelatihan ulang. Pendekatan ini dapat melengkapi studi penyelarasan domain [34] dan interpretabilitas [35].

Eksperimen membatasi perbandingan pada dua model pohon, tanpa LightGBM [28]. Kesamaan keluarga ekstraktor membatasi ekstrapolasi ke studi XGBoost pada UNSW-NB15 [29] yang menggunakan skema fitur berbeda [30,31]. Perbedaan hari, prevalensi, keluarga serangan, dan konfigurasi pencatatan belum dipisahkan. Satu pemisahan hari tidak mengukur variasi antarsitus. Hasil ekstrem pada 2018 memerlukan audit lanjutan per keluarga serangan dan hari sebelum rekomendasi operasional. Analisis SHAP sesudah adaptasi hanya berlaku untuk XGB B3 dengan 500 label. Penjelasan B4 memerlukan analisis terpisah karena ambangnya juga berubah.

## 4. Kesimpulan

Pada panel 2017 ke 2018, XGB mempertahankan kemampuan pemeringkatan tinggi tetapi melewatkan hampir seluruh serangan pada ambang baku. Arah sebaliknya menunjukkan pemeringkatan yang buruk dan kerugian ketika data sumber ditambahkan pada 500 label target. Analisis per jenis kesalahan mengungkap kontribusi berlawanan yang tersembunyi dalam rerata kelas. Namun, kombinasi kepentingan SHAP dan pergeseran fitur belum terbukti sebagai aturan seleksi yang andal. Temuan terkuat penelitian ini adalah kemampuan menelusuri perubahan keputusan pada aliran yang sama serta mengukur deteksi yang hilang bersamaan dengan deteksi yang pulih.

## Lampiran A. Perbandingan berpasangan

**Tabel A1. Adaptasi pada 500 label.** Δ dihitung sebagai metode pertama dikurangi metode kedua sebelum pembulatan. CI t dapat melampaui batas teoretis metrik. Nilai dz yang besar dapat timbul dari simpangan baku antarseed yang kecil.

| Arah | Model/k | Kontras | Δ MCC ± h | dz | p Holm |
| --- | --- | --- | --- | --- | --- |
| 17→18 | XGB | B1 − B0 | -0.047 ± 0.280 | -0.21 | 0.8352 |
| 17→18 | XGB | B3 − B2 | 0.977 ± 0.107 | 11.34 | 0.0001726 |
| 17→18 | XGB | B4 − B3 | 0.583 ± 0.534 | 1.36 | 0.2322 |
| 17→18 | RF | B1 − B0 | 0.385 ± 0.259 | 1.85 | 0.1163 |
| 17→18 | RF | B3 − B2 | 0.295 ± 0.431 | 0.85 | 0.5212 |
| 17→18 | RF | B4 − B3 | 0.094 ± 0.096 | 1.22 | 0.2627 |
| 18→17 | XGB | B1 − B0 | 0.144 ± 0.042 | 4.23 | 0.007679 |
| 18→17 | XGB | B3 − B2 | -0.374 ± 0.151 | -3.07 | 0.0236 |
| 18→17 | XGB | B4 − B3 | -0.074 ± 0.228 | -0.40 | 0.8352 |
| 18→17 | RF | B1 − B0 | -0.084 ± 0.063 | -1.64 | 0.15 |
| 18→17 | RF | B3 − B2 | -0.244 ± 0.109 | -2.78 | 0.03058 |
| 18→17 | RF | B4 − B3 | -0.218 ± 0.422 | -0.64 | 0.6733 |

**Tabel A2. Seleksi fitur pada ukuran k yang sama.**

| Arah | Model/k | Kontras | Δ MCC ± h | dz | p Holm |
| --- | --- | --- | --- | --- | --- |
| 17→18 | 5 | F2 − F1 | -0.021 ± 0.053 | -0.48 | 1 |
| 17→18 | 5 | F4 − F5 | -0.005 ± 0.065 | -0.10 | 1 |
| 17→18 | 10 | F2 − F1 | -0.134 ± 0.043 | -3.84 | 0.01214 |
| 17→18 | 10 | F4 − F5 | -0.014 ± 0.077 | -0.23 | 1 |
| 17→18 | 20 | F2 − F1 | -0.012 ± 0.130 | -0.11 | 1 |
| 17→18 | 20 | F4 − F5 | -0.054 ± 0.120 | -0.56 | 1 |
| 18→17 | 5 | F2 − F1 | 0.101 ± 0.137 | 0.91 | 1 |
| 18→17 | 5 | F4 − F5 | 0.019 ± 0.139 | 0.17 | 1 |
| 18→17 | 10 | F2 − F1 | 0.014 ± 0.046 | 0.38 | 1 |
| 18→17 | 10 | F4 − F5 | -0.028 ± 0.221 | -0.16 | 1 |
| 18→17 | 20 | F2 − F1 | 0.037 ± 0.100 | 0.46 | 1 |
| 18→17 | 20 | F4 − F5 | -0.022 ± 0.052 | -0.53 | 1 |

## Lampiran B. Reproduksibilitas

Eksperimen lokal menggunakan Python 3.14.0, NumPy 2.5.1, pandas 3.0.3, SciPy 1.18.0, scikit-learn 1.9.0, XGBoost 3.3.0 dan Matplotlib 3.11.0. TreeSHAP dijalankan melalui XGBoost. [Petunjuk replikasi](notebook_xai/README.md) menjelaskan urutan skrip serta lokasi data.

- [Berkas sumber](out_p4/files.csv), [skema](out_p4/schema.json) dan [audit panel](out_p4/audit.csv).
- [Metrik dan matriks kebingungan per seed](out_p4/metrics.csv), [ablasi](out_p4/ablation.csv) dan [kontras berpasangan](out_p4/paired.csv).
- [Pergeseran dan kepentingan 76 fitur](out_p4/features.csv), [ringkasan per seed](out_p4/other.csv) dan [stabilitas per pasangan](out_p4/stability.csv).
- [Atribusi kelompok](out_p4/attr.csv) dan [nilai fitur serta atribusi lokal](out_p4/local.csv).

## Ucapan Terima Kasih

Penulis berterima kasih kepada Politeknik Elektronika Negeri Surabaya (PENS) atas dukungannya dan kepada mitra AWS atas dukungan infrastruktur pada tahap awal penelitian.

## Daftar Pustaka

[1] SHARAFALDIN, I., LASHKARI, A.H. dan GHORBANI, A.A., 2018. Toward generating a new intrusion detection dataset and intrusion traffic characterization. *Proc. 4th Int. Conf. Information Systems Security and Privacy (ICISSP)*, pp. 108-116.

[2] BUCZAK, A.L. dan GUVEN, E., 2016. A survey of data mining and machine learning methods for cyber security intrusion detection. *IEEE Communications Surveys and Tutorials*, 18(2), pp. 1153-1176.

[3] SHONE, N., NGOC, T.N., PHAI, V.D. dan SHI, Q., 2018. A deep learning approach to network intrusion detection. *IEEE Transactions on Emerging Topics in Computational Intelligence*, 2(1), pp. 41-50.

[4] WU, Z., ZHANG, H., WANG, P. dan SUN, Z., 2022. RTIDS: A robust transformer-based approach for intrusion detection system. *IEEE Access*, 10, pp. 64375-64387.

[5] D'HOOGE, L., WAUTERS, T., VOLCKAERT, B. dan DE TURCK, F., 2020. Inter-dataset generalization strength of supervised machine learning methods for intrusion detection. *Journal of Information Security and Applications*, 54, 102564.

[6] CANTONE, M., MARROCCO, C. dan BRIA, A., 2024. Machine learning in network intrusion detection: A cross-dataset generalization study. *IEEE Access*, 12, pp. 144491-144509.

[7] LAYEGHY, S. dan PORTMANN, M., 2023. On generalisability of machine learning-based network intrusion detection systems. *Computers and Electrical Engineering*, 108, 108692.

[8] KHEDDAR, H., HIMEUR, Y. dan AWAD, A.I., 2023. Deep transfer learning applications in intrusion detection systems: A comprehensive review. *arXiv preprint* arXiv:2304.10550.

[9] ENGELEN, G., RIMMER, V. dan JOOSEN, W., 2021. Troubleshooting an intrusion detection dataset: The CICIDS2017 case study. *Proc. IEEE Security and Privacy Workshops (SPW)*, pp. 7-12.

[10] ROSAY, A., CHEVAL, E., CARLIER, F. dan LEROUX, P., 2022. Network intrusion detection: A comprehensive analysis of CIC-IDS2017. *Proc. 8th Int. Conf. Information Systems Security and Privacy (ICISSP)*, pp. 25-36.

[11] LANVIN, M., GIMENEZ, P.-F., HAN, Y., MAJORCZYK, F., ME, L. dan TOTEL, E., 2022. Errors in the CICIDS2017 dataset and the significant differences in detection performances it makes. *Proc. Int. Conf. Risks and Security of Internet and Systems (CRiSIS)*, pp. 18-33.

[12] LIU, L., ENGELEN, G., LYNAR, T., ESSAM, D. dan JOOSEN, W., 2022. Error prevalence in NIDS datasets: A case study on CIC-IDS-2017 and CSE-CIC-IDS-2018. *Proc. IEEE Conf. Communications and Network Security (CNS)*, pp. 254-262.

[13] CATILLO, M., PECCHIA, A. dan VILLANO, U., 2023. Machine learning on public intrusion datasets: Academic hype or concrete advances in NIDS? *Proc. 53rd IEEE/IFIP Int. Conf. Dependable Systems and Networks (DSN-S)*, pp. 132-136.

[14] LAYEGHY, S., GALLAGHER, M. dan PORTMANN, M., 2024. Benchmarking the benchmark - Comparing synthetic and real-world network IDS datasets. *Journal of Information Security and Applications*, 80, 103689.


[15] LUNDBERG, S.M. dan LEE, S.-I., 2017. A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, pp. 4765-4774.

[16] RIBEIRO, M.T., SINGH, S. dan GUESTRIN, C., 2016. "Why should I trust you?": Explaining the predictions of any classifier. *Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining*, pp. 1135-1144.

[17] ARRECHE, O., GUNTUR, T.R., ROBERTS, J.W. dan ABDALLAH, M., 2024. XAI-IDS: Toward an explainable AI framework for network intrusion detection systems. *Applied Sciences*, 14(10), 4170.

[18] GASPAR, D., SILVA, P. dan SILVA, C., 2024. Explainable AI for intrusion detection systems: LIME and SHAP applicability on multi-layer perceptron. *IEEE Access*, 12, pp. 30164-30175.

[19] WANG, H., LI, J. dan ZHANG, Y., 2024. Explainable deep learning for network intrusion detection using SHAP. *Computers and Security*, 138, 103651.

[20] MOHALE, V.Z. dan OBAGBUWA, I.C., 2025. A systematic review of explainable artificial intelligence in intrusion detection systems. *Frontiers in Artificial Intelligence*, 8, 1526221.

[21] ALABBAADI, A. dan BAJABER, F., 2025. IDS over IoT data streams using explainable AI. *Sensors*, 25(3), 847.

[22] LAYEGHY, S., BAKTASH, M. dan PORTMANN, M., 2023. DI-NIDS: Domain invariant network intrusion detection system. *Knowledge-Based Systems*, 273, 110626.

[23] SARHAN, M., LAYEGHY, S. dan PORTMANN, M., 2022. Towards a standard feature set for network intrusion detection system datasets. *Mobile Networks and Applications*, 27(1), pp. 357-370.

[24] CHAWLA, N.V., BOWYER, K.W., HALL, L.O. dan KEGELMEYER, W.P., 2002. SMOTE: Synthetic minority over-sampling technique. *Journal of Artificial Intelligence Research*, 16, pp. 321-357.

[25] PEDREGOSA, F., VAROQUAUX, G., GRAMFORT, A., MICHEL, V., THIRION, B., GRISEL, O., dkk., 2011. Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, pp. 2825-2830.

[26] BREIMAN, L., 2001. Random forests. *Machine Learning*, 45(1), pp. 5-32.

[27] CHEN, T. dan GUESTRIN, C., 2016. XGBoost: A scalable tree boosting system. *Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining*, pp. 785-794.

[28] KE, G., MENG, Q., FINLEY, T., WANG, T., CHEN, W., MA, W., YE, Q. dan LIU, T.-Y., 2017. LightGBM: A highly efficient gradient boosting decision tree. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, pp. 3146-3154.

[29] HUSAIN, A., SALEM, A., JIM, C. dan DIMITOGLOU, G., 2019. Development of an efficient network intrusion detection model using XGBoost on the UNSW-NB15 dataset. *Proc. IEEE Int. Symp. Signal Processing and Information Technology (ISSPIT)*, pp. 1-7.

[30] MOUSTAFA, N. dan SLAY, J., 2015. UNSW-NB15: A comprehensive data set for network intrusion detection systems. *Proc. Military Communications and Information Systems Conf. (MilCIS)*, pp. 1-6.

[31] MOUSTAFA, N. dan SLAY, J., 2016. The evaluation of network anomaly detection systems: Statistical analysis of the UNSW-NB15 data set and the comparison with the KDD99 data set. *Information Security Journal: A Global Perspective*, 25(1-3), pp. 18-31.

[32] CHICCO, D. dan JURMAN, G., 2020. The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation. *BMC Genomics*, 21(1), 6.

[33] VERKERKEN, M., D'HOOGE, L., WAUTERS, T., VOLCKAERT, B. dan DE TURCK, F., 2022. Towards model generalization for intrusion detection: Unsupervised machine learning techniques. *Journal of Network and Systems Management*, 30(1), pp. 1-25.

[34] SUN, B. dan SAENKO, K., 2016. Deep CORAL: Correlation alignment for deep domain adaptation. *Proc. European Conf. Computer Vision (ECCV) Workshops*, pp. 443-450.

[35] MOLNAR, C., 2022. *Interpretable Machine Learning: A Guide for Making Black Box Models Explainable*. Edisi ke-2.

[36] LUNDBERG, S.M., ERION, G., CHEN, H., dkk., 2020. [From local explanations to global understanding with explainable AI for trees](https://www.nature.com/articles/s42256-019-0138-9). *Nature Machine Intelligence*, 2, 56–67.

[37] SHARAFALDIN, I., LASHKARI, A.H., HAKAK, S. dan GHORBANI, A.A., 2019. Developing Realistic Distributed Denial of Service (DDoS) Attack Dataset and Taxonomy. *IEEE International Carnahan Conference on Security Technology*. [CIC-DDoS2019, Canadian Institute for Cybersecurity](https://www.unb.ca/cic/datasets/ddos-2019.html).
