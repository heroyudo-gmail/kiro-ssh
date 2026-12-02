# Federated Learning Lintas-Dataset untuk Deteksi Intrusi Jaringan: Kinerja, Normalisasi, dan Analisis Heterogenitas

*(Judul versi Inggris: Cross-Dataset Federated Learning for Network Intrusion Detection: Performance, Normalization, and Heterogeneity Analysis)*

**Penulis:** Hero Yudo Martono, Iwan Syarif, Ferry Astika Saputra
**Afiliasi:** Politeknik Elektronika Negeri Surabaya (PENS), Surabaya, Indonesia — hero@pens.ac.id, iwanarif@pens.ac.id, ferryas@pens.ac.id

> **Catatan versi.** Ini terjemahan Indonesia dari `paper6-federated.tex` (naskah utama berbahasa Inggris). Isi, angka, tabel, dan nomor referensi sama; angka memakai titik desimal agar identik dengan versi Inggris. Bila `.tex` berubah, berkas ini perlu disinkronkan ulang. Naskah ini tidak memakai SFM.

---

## Abstrak

Federated learning (FL) memungkinkan organisasi melatih sistem deteksi intrusi jaringan (NIDS) secara kolaboratif tanpa memusatkan lalu lintas yang sensitif, tetapi hasil dalam literatur FL-NIDS sulit dibandingkan karena dataset, agregasi, dan protokol evaluasinya berbeda. Makalah ini mengukur apa yang dicapai FL-NIDS lintas-dataset dan berapa biayanya, memakai dua pasangan dataset: klien yang berbagi satu ekstraktor (CIC-IDS2017 dan CSE-CIC-IDS2018, 76 fitur selaras) dan klien dengan ekstraktor berbeda (CSE-CIC-IDS2018 dan UNSW-NB15, 9 fitur selaras). Kami memverifikasi enam klaim representatif pada testbed Amazon Web Services yang seragam, lalu mengulang perbandingan utama dengan setelan pelatihan yang lebih kuat, karena sebuah probe menunjukkan bahwa setelan baseline kami kurang terlatih (underfit). Tiga temuan bertahan. Pertama, federated learning mengungguli model satu-jaringan dengan selisih lebar pada uji gabungan di kedua setelan (misalnya 0.81 terhadap paling tinggi 0.59 koefisien korelasi Matthews, MCC, pada pasangan ekstraktor-sama di setelan kuat). Kedua, federasi punya harga: pada setelan kuat, pelatihan terpusat melampaui FedAvg sebesar 0.08 sampai 0.24 MCC, lebih banyak ronde tidak menutup jurang itu, lebih banyak epoch lokal memperlebarnya, dan pada pasangan ekstraktor-sama kerugian terutama jatuh pada klien kedua; setelan baseline sempat mengesankan bahwa FL menyamai pelatihan terpusat, tetapi model terpusatnya kurang terlatih. Ketiga, cara menormalkan data uji memang penting, tetapi besarnya bergantung pada praproses dan ekstraktor: evaluasi pooled yang tidak konsisten meruntuhkan model federated yang sama pada ekstraktor berbeda (0.71 menjadi −0.11) dan berpengaruh kecil atau tidak sama sekali pada satu ekstraktor di setelan kuat. Ekstraktor yang sama tidak membuat federasi lebih mudah, dan kekayaan fitur hanya membantu secukupnya (0.10 MCC dari 9 ke 76 fitur). Normalisasi lokal bukan sumber kelemahan: FedAvg dengan normalisasi bersama tidak lebih baik dan merusak far-domain, karena model global bergantung pada statistik tiap klien. Pemeriksaan duplikasi (13–53% aliran duplikat dalam split; hingga 48% aliran uji identik dengan data latih) tidak membalik keunggulan federasi atas model satu-jaringan pada pasangan ekstraktor-sama, tetapi menyempitkan jurang ke pelatihan terpusat (tidak lagi signifikan pada near-76) dan membuat hasil far-domain bergantung pada pembersihan data. Sebagai pengamatan sekunder, pada model baseline, adversarial training membantu satu domain tetapi merusak domain lain; kami menjelaskan pergeseran skor keputusan global yang menyertainya tetapi belum menunjukkannya sebagai penyebab, dan kami tidak mengulang eksperimen adversarial dengan model yang lebih kuat. Overhead komunikasi dan eksekusi kecil (sekitar 300 KB dan 16 detik per ronde untuk dua klien; biaya finansial tidak diukur). Semua angka berasal dari eksekusi nyata; skrip dan konfigurasi cloud disediakan untuk reproduksibilitas.

**Kata kunci:** federated learning; deteksi intrusi jaringan; generalisasi lintas-dataset; data non-IID; ketahanan adversarial; protokol evaluasi; deployment cloud; reproduksibilitas.

---

## 1. Pendahuluan

Sistem deteksi intrusi jaringan (NIDS) berbasis pembelajaran mesin merupakan komponen inti pertahanan siber, namun model yang akurat membutuhkan data lalu lintas yang besar dan representatif, yang jarang boleh dibagikan antar-organisasi karena alasan privasi dan kepatuhan. Federated learning (FL) menawarkan jalan keluar: setiap klien melatih model pada datanya sendiri dan hanya mempertukarkan pembaruan model, sehingga lalu lintas mentah tidak pernah meninggalkan pemiliknya [1]. FL untuk NIDS berkembang pesat dan telah dirangkum oleh beberapa survei dan taksonomi [1], [2], [3], [4].

Terlepas dari kemajuan ini, klaim kinerja FL-NIDS sulit dibandingkan antar-makalah karena setiap studi memakai dataset, model, strategi agregasi, dan protokol evaluasi yang berbeda, sehingga angka yang dilaporkan tidak setara. Tiga tantangan berulang. Pertama, heterogenitas data (non-IID): FedAvg, agregator bawaan, dikenal menurun ketika distribusi antar-klien menyimpang, dan dilaporkan gagal pada skenario lintas-dataset [4], [5]. Kedua, kerentanan adversarial dan Byzantine: model deteksi dapat dikelabui oleh perturbasi masukan kecil (evasion), dan pertahanan seperti adversarial training membawa trade-off robustness-akurasi yang belum terselesaikan [6], [7], [8]. Ketiga, bukti deployment cloud publik berskala yang langka: sebagian besar validasi dijalankan pada testbed edge kecil atau simulasi, sehingga biaya komunikasi dan latensi nyata kurang terdokumentasi.

Makalah ini mengajukan satu pertanyaan terfokus: *kapan FL-NIDS lintas-dataset benar-benar bekerja, dan mengapa ia kadang tampak tidak bekerja?* Kami menjawabnya dengan dua pasangan dataset. Pada pasangan near-domain kedua klien diekstrak dengan alat yang sama (CICFlowMeter), sehingga irisan fitur yang andal besar (76 fitur); kliennya CIC-IDS2017 dan CSE-CIC-IDS2018. Pada pasangan far-domain kedua klien memakai ekstraktor berbeda (CICFlowMeter vs Argus/Bro), sehingga hanya sembilan fitur yang selaras; kliennya CSE-CIC-IDS2018 dan UNSW-NB15. Karena kedua pasangan berbeda baik dalam domain maupun jumlah fitur selaras, kami menambahkan ablasi terkontrol-fitur yang membatasi pasangan near-domain pada sembilan fitur yang sama. Bersama protokol evaluasi normalisasi-konsisten, ini memisahkan "FL sulit lintas-dataset" dari "evaluasi kami tidak konsisten" dan dari "ruang fitur bersama yang buruk." Kami menegaskan bahwa makalah ini *tidak* mengusulkan metode pemetaan fitur; penyelarasan fitur di sini hanyalah irisan nama kolom, diperlakukan sebagai setup eksperimen, lazim pada karya lintas-dataset [5].

Kontribusi kami: (1) pengukuran apa yang diperoleh dan berapa harga FL-NIDS lintas-dataset: pada setelan pelatihan yang lebih kuat, federated learning mengungguli model satu-jaringan dengan selisih lebar tetapi tetap di bawah pelatihan terpusat sebesar 0.08 sampai 0.24 MCC, jurang itu bukan karena jumlah ronde pelatihan, dan lebih banyak epoch lokal memperlebarnya, meskipun jurang itu menyempit pada data yang dideduplikasi (Bagian 4.6); (2) protokol evaluasi dengan *normalisasi konsisten*, di mana uji tiap klien dinormalisasi dengan statistik latih klien itu sendiri, beserta demonstrasi kapan evaluasi pooled yang tidak konsisten menyesatkan (kuat pada ekstraktor berbeda, kecil pada satu ekstraktor di setelan kuat); protokol ini menyangkut konsistensi normalisasi, bukan kebocoran antara data latih dan uji, yang kami periksa sebagian lewat audit duplikasi (Bagian 4.6); kami juga menguji kompatibilitas model global dengan statistik klien dan membandingkannya dengan normalisasi bersama (Bagian 4.5); (3) *perbandingan terkontrol-fitur* dua pasangan dataset yang menunjukkan bahwa ekstraktor yang sama tidak membuat federasi lebih mudah dan kekayaan fitur hanya membantu secukupnya; (4) pengamatan sekunder, pada model baseline, tentang bagaimana adversarial training membantu satu domain tetapi merusak domain lain, bersama pergeseran skor keputusan global yang menyertainya (kami tidak menetapkannya sebagai penyebab); dan (5) testbed AWS yang seragam dan dapat direproduksi dengan overhead komunikasi dan eksekusi terukur, dirilis sebagai baseline. Sisa makalah membahas karya terkait (Bagian 2), setup masalah dan protokol normalisasi-konsisten (Bagian 3), hasil (Bagian 4), diskusi dan ancaman validitas (Bagian 5), serta kesimpulan (Bagian 6).

---

## 2. Karya Terkait

Kami mengorganisasi literatur FL-NIDS terkini ke dalam empat tema.

*Arsitektur dan agregasi.* Arsitektur dominan adalah cross-silo horizontal, di mana organisasi melatih bersama tanpa berbagi data mentah [1], [11], dengan FedAvg sebagai agregator baseline [1]. Varian lanjutan mencakup Entente [11] (penskalaan kontribusi adaptif dan graph sketching), FedAGRU [12] (agregasi berbasis attention), FedIn-NID [13] (agregasi global dinamis untuk IIoT), FLAD [14] (FedAvg adaptif untuk deteksi DDoS), dan FL hemat sumber daya [15]. Sebagian besar dievaluasi dalam satu jaringan dan jarang lintas-dataset.

*Heterogenitas dan data non-IID.* Lavaur dkk. [5] menunjukkan FL-NIDS menurun pada skenario lintas-dataset yang mencakup UNSW-NB15, Bot-IoT, ToN_IoT, dan CSE-CIC-IDS2018. Solusi yang diajukan meliputi personalisasi dan klasterisasi (Sentinel [16]; FedDB [17]), penyelarasan fitur atau perilaku [18], [11], desain hierarkis [19], dan studi IID-versus-non-IID eksplisit [20].

*Ketahanan adversarial dan Byzantine/poisoning.* Adversarial training adalah pertahanan evasion yang paling banyak diusulkan: Ennaji dkk. [21] dan SFAT [6] menargetkan robustness di bawah heterogenitas, dan HADA [22] melaporkan akurasi di bawah FGSM/PGD. Pertahanan Byzantine menolak pembaruan berbahaya (FedSecIoT [23], Saha dkk. [7], FORT-IDS [24]); GADoT [25] memakai GAN untuk contoh adversarial. Benchmark dan tinjauan memetakan bidang ini [26], [8], [27]. Mengintegrasikan evaluasi adversarial dengan setelan lintas-dataset masih jarang.

*Few-shot, meta-learning, dan transfer lintas-domain.* Ceviz dkk. [10] menerapkan few-shot FL; FeCoGraph [28] memakai graph contrastive learning; Hu dkk. [9] merancang federated meta-learning; FedPKT [29] memakai transfer pengetahuan prototipikal; dan ensemble CNN, LSTM, dan Transformer [30] melaporkan akurasi tinggi dengan biaya tinggi. Menggabungkan penyelarasan dengan evaluasi yang benar-benar lintas-dataset masih tidak lazim.

Tabel 1 membandingkan kerangka kerja representatif. Kinerja yang dilaporkan tiap karya tidak dapat dibandingkan antar-baris karena tiap karya memakai metrik dan dataset berbeda, dan itulah yang memotivasi studi terkontrol kami.

**Tabel 1.** Kerangka kerja FL-NIDS representatif.

| Kerangka | Metode kunci | Lintas-dataset? | Cloud? |
|---|---|---|---|
| Entente [11] | ACS + graph sketch | Tidak | Tidak |
| FedAGRU [12] | attention + GRU-SVM | Tidak | Tidak |
| FedSecIoT [23] | multi-Krum | Tidak | Tidak |
| FLAD [14] | seleksi adaptif | Tidak | Tidak |
| HADA [22] | HADA + SHAP + DP | Tidak | Edge |
| Ensemble+XAI [30] | CNN+LSTM+Transformer | Banyak | Tidak |
| Hu et al. [9] | meta-learning federated | Sebagian | Tidak |

---

## 3. Setup Masalah dan Protokol Normalisasi-Konsisten

### 3.1 Pasangan Dataset dan Penyelarasan Fitur

Kami mempelajari dua konfigurasi. Pada konfigurasi *far-domain* kliennya CSE-CIC-IDS2018 (CIC, CICFlowMeter, sekitar 80 fitur) dan UNSW-NB15 (UNSW, Argus/Bro, 42 fitur); karena ekstraktornya berbeda, hanya sembilan fitur yang punya padanan satu-ke-satu di kedua skema (durasi aliran, jumlah dan volume paket maju/mundur, rata-rata ukuran paket, dan beban/load), sehingga ruang bersama berisi sembilan fitur (Gambar 1). Pada konfigurasi *near-domain* kedua klien berbasis CICFlowMeter (CIC-IDS2017 dan CSE-CIC-IDS2018), sehingga irisan nama yang andal adalah 76 fitur. Jumlah fitur bersama dengan demikian merupakan konsekuensi dari irisan ekstraktor, bukan pilihan desain; penyelarasan nama manual seperti ini lazim pada karya lintas-dataset [5] dan kami memperlakukannya sebagai setup, bukan kontribusi. Kedua pasangan karenanya berbeda dalam lebih dari satu hal (ekstraktor, jumlah fitur selaras, dan tingkat kesulitan dataset), itulah sebabnya Bagian 4 menambahkan ablasi terkontrol-fitur pada pasangan near-domain.

![Gambar 1](figure-fed/fig_feature_alignment.png)

*Gambar 1.* Penyelarasan fitur far-domain (irisan 9 fitur).

### 3.2 Arsitektur Federated

Federasi kami mengikuti pola cross-silo horizontal dengan satu agregator dan dua klien, masing-masing memegang satu dataset (Gambar 2). Tiap klien melatih datanya sendiri dan hanya mengembalikan pembaruan bobot; normalisasi fitur (z-score) dihitung lokal per klien, sehingga tidak ada statistik data yang bocor antar-klien. Pada tiap ronde agregator mengirim model global, tiap klien melatih secara lokal, dan agregator menggabungkan pembaruan dengan FedAvg (dibobot menurut ukuran data) selama 100 ronde. Pada eksekusi far-domain ketiga node adalah tiga instance Amazon EC2 t3.medium yang bertukar bobot lewat Amazon S3; sapuan near-domain dan non-IID dijalankan sebagai simulasi terkontrol dengan kode FedAvg, z-score, dan model yang identik. Dijalankan pada pasangan far-domain dengan seed yang sama, simulasi mereproduksi hasil EC2 persis (MCC gabungan 0.647 ± 0.020 pada keduanya), sehingga kedua pipeline setara secara fungsional.

![Gambar 2](figure-fed/fig_fl_architecture.png)

*Gambar 2.* Arsitektur federated learning.

### 3.3 Model, Metrik, dan Klaim

Semua klien memakai multilayer perceptron (MLP) ringan yang identik (d→128→64→1 dengan unit tersembunyi ReLU, keluaran sigmoid, loss binary cross-entropy), dilatih dengan SGD mini-batch (batch 256, learning rate 0.003) selama lima epoch lokal per ronde sepanjang 100 ronde; d adalah 9 (far) atau 76 (near). MLP dangkal ini adalah *backbone terkontrol* yang disengaja, bukan pilihan yang memaksimalkan kinerja. Model kecil menjaga muatan per ronde tetap kecil (sekitar 76.8 KB per klien), yang esensial untuk deployment cross-silo dan menjadi objek pengukuran overhead R4; ia juga mengisolasi efek yang kami pelajari—agregasi (FedAvg vs FedProx), derajat non-IID, transfer lintas-domain, dan pergeseran skor keputusan adversarial—dari dinamika pelatihan pengganggu pada model besar berkapasitas tinggi, seperti overfitting representasi laten, yang perilakunya di bawah agregasi federated lebih sulit diatribusikan. Karena arsitektur dijaga tetap dan identik di semua klien dan skenario, setiap perbedaan terukur dapat diatribusikan pada faktor yang diuji, bukan pada kapasitas model. Metrik utama adalah koefisien korelasi Matthews (MCC), andal pada ketidakseimbangan kelas; kami juga melaporkan recall dan attack success rate (ASR), yaitu porsi serangan yang terdeteksi sebelum perturbasi tetapi lolos deteksi sesudahnya. Kami memverifikasi enam klaim: R1 FedAvg vs FedProx; R2 dampak non-IID (sapuan α Dirichlet); R3 kelayakan lintas-dataset; R4 overhead komunikasi dan eksekusi; R5 evasion (FGSM, PGD, JSMA, dievaluasi di ruang fitur sebagai analisis kerentanan batas-atas, bukan transmisi paket di kawat); dan R6 adversarial training sebagai pertahanan. Kami memakai lima seed {13,42,101,202,303} untuk R3/R5/R6 dan eksekusi near-domain, dan tiga seed untuk R1/R2, melaporkan rata-rata dan selang kepercayaan 95%. Partisi data tetap, sehingga variasi hanya mencerminkan keacakan pelatihan.

Dua setelan pelatihan dipakai. R1–R6 dan ablasi pada hasil setelan baseline (Bagian 4.7) dijalankan lebih dulu dengan setelan baseline yang dijelaskan di atas (z-score, SGD). Karena sebuah probe (Bagian 4.1) menunjukkan bahwa setelan ini underfit, kami mengulang perbandingan utama dengan setelan yang lebih kuat (transformasi logaritma bertanda sebelum z-score dan Adam dengan learning rate 10⁻³; Bagian 4.2) dan menguji sensitivitasnya terhadap anggaran pelatihan (Bagian 4.3). Setiap hasil diberi label setelannya.

### 3.4 Protokol Evaluasi Normalisasi-Konsisten

Satu poin metodologis sentral adalah bagaimana data uji dinormalisasi. Pada eksekusi federated di EC2, statistik z-score di-fit per klien pada split latihnya sendiri dan tidak pernah dibagikan; agar konsisten, uji tiap klien dinormalisasi dengan statistik latih pemiliknya, dan hasil dilaporkan per klien serta pada gabungan kedua set uji. Inilah protokol *normalisasi-konsisten*. Sebagai pembanding kami juga melaporkan evaluasi *pooled*, di mana seluruh data uji dinormalisasi dengan statistik yang digabung antar-klien; ini secara internal tidak konsisten dengan cara model federated dilatih dan tidak menjaga privasi statistik. Baseline terpusat dilaporkan dengan normalisasi pooled maupun per-domain (lokal), untuk memisahkan efek normalisasi dari efek federasi. Dengan kata lain, sistem yang dievaluasi adalah satu model global dengan preprocessing spesifik-klien: tiap klien menyimpan statistiknya sendiri dan memakainya saat pelatihan dan inferensi, dan hanya bobot yang dirata-ratakan (Bagian 4.5 menguji seberapa jauh model bergantung pada preprocessing ini dan membandingkannya dengan normalisasi bersama). Seperti yang kami tunjukkan berikutnya, tidak menyatakan protokol evaluasi dapat membuat model federated yang sama tampak gagal. Pada semua eksperimen setelan kuat (Bagian 4.1–4.6), statistik normalisasi (rata-rata dan simpangan baku fitur log-bertanda; pada varian pooled, statistik yang digabung dari split latih kedua klien) dihitung hanya dari split latih, dan data uji tidak pernah dipakai untuk menghitung statistik. Hal yang sama berlaku pada eksekusi EC2, di mana statistik di-fit per klien pada split latihnya.

Kami menegaskan apa yang *tidak* dilakukan protokol ini. Ia menangani konsistensi antara cara model dilatih dan cara data ujinya dinormalisasi; ia bukan pemeriksaan kebocoran antara data latih dan uji. Tiap dataset dipecah secara acak menjadi partisi latih dan uji, aliran duplikat tidak dihapus pada hasil utama (Bagian 4.6 mengukur duplikasi dan mengulang perbandingan pada data bersih), tidak ada split berbasis waktu, dan kami tidak mengaudit kualitas label. Angka dalam-dataset karenanya mungkin optimistis (Bagian 5). Demikian pula, set uji gabungan terdiri atas aliran tertahan dari dua jaringan yang ikut dalam pelatihan. Ia mengukur seberapa baik satu model melayani beberapa jaringan yang dikenal, bukan generalisasi ke jaringan yang tidak ikut dalam pelatihan; kasus itu tidak kami evaluasi.

---

## 4. Hasil

Kami lebih dulu memeriksa backbone dan konfigurasi pelatihan (Bagian 4.1). Hasil utama memakai setelan kuat yang dihasilkannya (Bagian 4.2–4.4), diikuti uji normalisasi (Bagian 4.5) dan pemeriksaan duplikasi (Bagian 4.6) yang menguji ketahanan hasil utama. Hasil setelan baseline (z-score, SGD, 100 ronde dengan lima epoch lokal) menyusul sebagai referensi dan analisis sensitivitas (Bagian 4.7). Ketahanan adversarial (Bagian 4.8) adalah pengamatan sekunder yang diukur pada model baseline, dan Bagian 4.9 melaporkan overhead komunikasi dan eksekusi.

### 4.1 Probe Sensitivitas Backbone

Bagian 5 mencatat bahwa pohon gradient-boosted mencapai MCC dalam-domain yang jauh lebih tinggi daripada MLP local-only kami. Untuk menguji apakah MLP sekadar kurang terlatih, kami melatih MLP yang sama dalam satu klien, tanpa federasi, pada lima setelan di empat klien pada sembilan fitur (satu seed), dan membandingkannya dengan pohon gradient-boosted (Tabel 2). Setelan baseline mereproduksi nilai local-only sebelumnya (0.644 dan 0.594 pada CIC2017 dan CIC2018, terhadap 0.645 dan 0.592). Pelatihan SGD lebih lama menambah 0.01–0.07 dan Adam menambah 0.08–0.21. Transformasi logaritma bertanda pada fitur aliran berekor-berat sebelum standardisasi menambah lagi 0.02–0.27, dan jaringan lebih dalam menambah paling banyak 0.01. Dengan transformasi dan Adam, MLP berada dalam 0.025 dari pohon pada setiap klien. Kelemahan baseline karenanya terletak pada praproses dan optimisasi, bukan pada kapasitas model atau informasi fitur. Hasil setelan baseline (Bagian 4.7) memakai setelan baseline (z-score, SGD); Bagian 4.2 dan 4.3 mengulang perbandingan utama pada setelan yang lebih kuat. Nilai MCC absolut, dan besarnya beberapa efek, berbeda antara kedua setelan.

**Tabel 2.** MCC dalam-domain MLP pada lima setelan pelatihan dan pohon gradient-boosted (sembilan fitur, satu seed, tanpa federasi). S0: z-score, SGD, 100 epoch; S1: S0 dengan 300 epoch; S2: z-score, Adam; S3: transformasi log bertanda, Adam; S4: S3 dengan jaringan lebih dalam.

| Pasangan | Klien | S0 | S1 | S2 | S3 | S4 | Pohon |
|---|---|---|---|---|---|---|---|
| Far | CIC | 0.537 | 0.604 | 0.634 | 0.902 | 0.903 | 0.911 |
| Far | UNSW | 0.662 | 0.705 | 0.749 | 0.771 | 0.778 | 0.789 |
| Near | CIC2017 | 0.644 | 0.655 | 0.857 | 0.935 | 0.934 | 0.956 |
| Near | CIC2018 | 0.594 | 0.630 | 0.677 | 0.828 | 0.836 | 0.842 |

### 4.2 Re-Validasi pada Setelan Kuat

Kami mengulang tiga kondisi (near-76, near-9, dan far-9) pada setelan kuat Bagian 4.1: transformasi logaritma bertanda diikuti z-score dengan statistik latih tiap klien sendiri, Adam (learning rate 10⁻³), 30 ronde dengan satu epoch lokal, dan MLP yang sama (d→128→64→1). Near-9 memakai persis aliran near-76 yang dibatasi pada sembilan fitur. Tiap kondisi memiliki dua klien dengan hingga 100,000 aliran latih masing-masing, dievaluasi pada set uji tertahan (dibatasi 300,000 aliran per klien), pada lima seed {13,42,101,202,303}. Kami membandingkan FedAvg dan FedProx (μ=0.01 dan 0.1) dengan model local-only, MLP terpusat (30 dan 60 epoch, dengan statistik pooled dan dengan statistik tiap klien sendiri), dan pohon gradient-boosted terpusat (tanpa standardisasi per situs) sebagai pembelajar acuan. Model local-only yang diterapkan pada data klien lain dievaluasi dengan dua cara: dengan statistik klien yang diuji ("site") atau dengan statistik pemilik model ("own"). Tabel 3 melaporkan MCC uji-gabungan.

**Tabel 3.** Re-validasi setelan kuat: MCC uji-gabungan (rata-rata ± CI 95%, lima seed). "Site": uji tiap klien dinormalisasi dengan statistik latihnya sendiri; "pooled": statistik digabung dari kedua klien; "own": statistik milik pemilik model.

| Metode | Near-76 | Near-9 | Far-9 |
|---|---|---|---|
| Local-only [klien 1], site | 0.474 ± 0.027 | 0.459 ± 0.047 | 0.335 ± 0.040 |
| Local-only [klien 1], own | 0.588 ± 0.040 | 0.469 ± 0.061 | 0.375 ± 0.048 |
| Local-only [klien 2], site | 0.551 ± 0.084 | 0.599 ± 0.015 | 0.448 ± 0.180 |
| Local-only [klien 2], own | 0.500 ± 0.064 | 0.644 ± 0.036 | 0.232 ± 0.189 |
| FedAvg, site | 0.807 ± 0.038 | 0.709 ± 0.073 | 0.711 ± 0.080 |
| FedAvg, pooled | 0.717 ± 0.050 | 0.722 ± 0.049 | -0.110 ± 0.104 |
| FedProx μ=0.01, site | 0.843 ± 0.056 | 0.719 ± 0.079 | 0.773 ± 0.034 |
| FedProx μ=0.1, site | 0.869 ± 0.018 | 0.754 ± 0.098 | 0.771 ± 0.041 |
| Terpusat, pooled, 30 epoch | 0.918 ± 0.001 | 0.861 ± 0.004 | 0.863 ± 0.014 |
| Terpusat, pooled, 60 epoch | 0.921 ± 0.003 | 0.867 ± 0.002 | 0.866 ± 0.009 |
| Terpusat, statistik sendiri, site | 0.921 ± 0.002 | 0.872 ± 0.003 | 0.868 ± 0.005 |
| Terpusat, statistik sendiri, pooled | 0.778 ± 0.077 | 0.751 ± 0.023 | -0.152 ± 0.094 |
| Pohon gradient-boosted, terpusat | 0.933 ± 0.001 | 0.875 ± 0.001 | 0.884 ± 0.001 |

Lima pengamatan berikut; setiap selisih adalah selisih berpasangan antar-seed dengan CI 95% kecuali dinyatakan lain. Pertama, model federated melampaui model local-only terbaik: sebesar 0.255 (0.179–0.332), 0.110 (0.040–0.181), dan 0.254 (0.046–0.463) pada near-76, near-9, dan far-9 ketika model local-only dievaluasi dengan statistik klien yang diuji, dan sebesar 0.220 (0.172–0.268), 0.065 (−0.001 sampai +0.131), dan 0.314 (0.239–0.388) ketika mereka mempertahankan statistik pemiliknya; margin near-9 karenanya kecil dan borderline pada kasus kedua. Kedua, pelatihan terpusat melampaui FedAvg sebesar 0.114 (0.076–0.152), 0.158 (0.085–0.231), dan 0.155 (0.075–0.235) terhadap model 60-epoch (model 30-epoch memberi 0.111, 0.152, dan 0.152), sehingga hasil setelan-baseline bahwa FL menyamai pelatihan terpusat tidak berlaku untuk model terpusat yang terlatih baik; analisis anggaran di bawah menunjukkan bahwa lebih banyak ronde tidak menutup jurang ini. Ketiga, normalisasi konsisten paling penting lintas-ekstraktor: FedAvg dengan statistik site melampaui evaluasi pooled sebesar 0.820 (0.692–0.948) pada far-9, 0.091 (0.048–0.133) pada near-76, dan −0.013 (−0.124 sampai +0.099) pada near-9; model terpusat yang dilatih dengan statistik lokal runtuh dengan cara yang sama ketika dievaluasi dengan statistik pooled pada far-9 (0.868 menjadi −0.152). Keempat, near-76 melampaui near-9 sebesar 0.098 (0.025–0.170, Welch), dan near-9 tidak melampaui far-9 (−0.002, −0.092 sampai +0.089), sehingga ekstraktor bersama tidak memberi keuntungan pada fitur yang sama dan kekayaan fitur membantu secukupnya. Kelima, FedProx membantu secara tidak konsisten: μ=0.1 melampaui FedAvg sebesar 0.062 (0.015–0.108) pada near-76 tetapi tidak signifikan pada near-9 (0.045, −0.107 sampai +0.197) maupun far-9 (0.061, −0.044 sampai +0.165), dan μ=0.01 membantu signifikan hanya pada far-9 (0.063, 0.004–0.122). Pohon terpusat melampaui MLP federated sebesar 0.126 (0.087–0.164), 0.166 (0.094–0.239), dan 0.173 (0.093–0.254), dan berada dalam 0.02 dari MLP terpusat (0.933 terhadap 0.921 pada near-76), sehingga MLP federated, bukan keluarga model, yang tertinggal.

### 4.3 Sensitivitas Anggaran Pelatihan

Jurang terhadap pelatihan terpusat pada Bagian 4.2 bisa saja sekadar mencerminkan bahwa FedAvg dilatih dengan sedikit ronde. Karena itu kami menjalankan FedAvg selama 100 ronde dengan lima epoch lokal per ronde (anggaran setelan baseline) dan dengan satu, mencatat MCC gabungan pada ronde 10, 30, 60, dan 100 untuk kondisi, seed, dan praproses yang sama, dan membandingkannya dengan model terpusat yang dilatih 60 epoch. Tabel 4 memberikan hasilnya.

**Tabel 4.** Anggaran pelatihan federated: MCC uji-gabungan pada empat titik (rata-rata ± CI 95%, lima seed). E5 dan E1 adalah lima dan satu epoch lokal per ronde; kolom terakhir adalah model terpusat (60 epoch).

| Kondisi, setelan | Ronde 10 | Ronde 30 | Ronde 60 | Ronde 100 | Terpusat |
|---|---|---|---|---|---|
| Near-76, E5 | 0.766 ± 0.037 | 0.764 ± 0.049 | 0.780 ± 0.029 | 0.778 ± 0.040 | 0.923 ± 0.001 |
| Near-76, E1 | 0.796 ± 0.016 | 0.812 ± 0.010 | 0.804 ± 0.039 | 0.823 ± 0.016 | 0.923 ± 0.001 |
| Near-9, E5 | 0.648 ± 0.060 | 0.708 ± 0.087 | 0.738 ± 0.049 | 0.757 ± 0.042 | 0.868 ± 0.001 |
| Near-9, E1 | 0.694 ± 0.088 | 0.760 ± 0.039 | 0.754 ± 0.027 | 0.784 ± 0.065 | 0.868 ± 0.001 |
| Far-9, E5 | 0.553 ± 0.112 | 0.664 ± 0.111 | 0.677 ± 0.096 | 0.633 ± 0.107 | 0.872 ± 0.010 |
| Far-9, E1 | 0.686 ± 0.076 | 0.717 ± 0.073 | 0.766 ± 0.027 | 0.744 ± 0.066 | 0.872 ± 0.010 |

Tiga pengamatan berikut. Pertama, jurang bertahan pada anggaran terbesar: pada ronde 100, FedAvg dengan lima epoch lokal berada di bawah model terpusat sebesar 0.144 (0.105–0.184), 0.111 (0.068–0.153), dan 0.239 (0.132–0.346) pada near-76, near-9, dan far-9, dan dengan satu epoch lokal sebesar 0.100 (0.084–0.115), 0.084 (0.018–0.149), dan 0.128 (0.064–0.192). Kedua, MLP federated sudah konvergen pada ronde 30: perubahan dari ronde 30 ke ronde 100 berada antara −0.032 dan +0.049, dan tidak ada selang yang mengecualikan nol (misalnya E1 pada near-76: +0.011, −0.002 sampai +0.024). Ketiga, lebih banyak epoch lokal tidak membantu: E5 berada di bawah E1 pada ronde 100 di ketiga kondisi, signifikan pada near-76 (−0.045, −0.087 sampai −0.002), dan pada far-9 E5 menurun dari 0.677 pada ronde 60 menjadi 0.633 pada ronde 100, yang konsisten dengan client drift (kami tidak menguji penjelasan ini secara langsung). Kerugian relatif terhadap pelatihan terpusat tidak tersebar merata. Dengan satu epoch lokal pada ronde 100 (nilai terpusat dari eksekusi Bagian 4.2, seed sama), klien pertama pada pasangan near kehilangan 0.008 (near-76) dan 0.012 (near-9) MCC sementara klien kedua kehilangan 0.163 dan 0.134, sedangkan kedua klien far-9 kehilangan sekitar 0.12.

**Kesetaraan anggaran.** Perbandingan dengan pelatihan terpusat dibuat sepadan dalam jumlah sampel yang diproses dan jumlah pembaruan optimizer (Adam, batch 256). Pada setelan kuat, FedAvg 30 ronde dengan satu epoch lokal memproses seluruh data latih gabungan 30 kali (30 x 200,000 = 6.0 juta sampel pada near-76 dan near-9; 30 x 182,332 = 5.5 juta pada far-9), sama dengan model terpusat 30 epoch; model terpusat 2x (60 epoch) memproses dua kali lipat. Jumlah pembaruan lokal total FedAvg adalah 23,460 (near-76, near-9) dan 21,390 (far-9), sama dengan model terpusat 30 epoch, sedangkan model terpusat 2x melakukan 46,920 dan 42,780. Namun pembaruan FedAvg berlangsung paralel di tiap klien dan lintasan berurutan terpanjang hanya 11,730 langkah per klien sebelum bobot dirata-ratakan, dan keadaan momen Adam diinisialisasi ulang pada setiap ronde, sehingga kesetaraan jumlah langkah tidak berarti kesetaraan lintasan optimisasi. Pada anggaran FedAvg yang jauh lebih besar (100 ronde dengan lima epoch lokal, yaitu 500 lintasan atas data latih gabungan, dibanding 60 epoch untuk model terpusat) jurangnya tetap ada. Model local-only dilatih 15 epoch pada data klien masing-masing. Kami tidak mencatat waktu tembok pelatihan pada eksperimen setelan kuat, sehingga perbandingan waktu tidak dilaporkan.

### 4.4 Cek Tiga Klien

Sebagai pemeriksaan pelengkap dengan klien ketiga, kami menjalankan eksperimen federated yang lebih kecil pada setelan yang lebih kuat: transformasi logaritma bertanda diikuti z-score dengan statistik latih tiap klien sendiri, Adam (learning rate 10⁻³), 30 ronde dengan satu epoch lokal, dan MLP yang sama (d→128→64→1). Eksperimen ini memakai tiga klien, CIC-IDS2017 dan CSE-CIC-IDS2018 (76 fitur) dan UNSW-NB15 (sembilan fitur), lima seed {42,13,101,202,303}, dan melaporkan MCC pada uji tiap klien sendiri, dirata-ratakan atas tiga klien. Ini berbeda dari hasil set-gabungan di atas (metrik berbeda, tiga klien, optimizer berbeda), sehingga angkanya tidak dapat dibandingkan langsung dengan Tabel 10 dan 11. Dua tampilan masukan dipakai: irisan sembilan fitur, dan tampilan zero-padded di mana masukan UNSW diisi nol hingga 76 fitur ditambah satu masukan indikator yang bernilai 1 untuk klien CIC dan 0 untuk UNSW. Tabel 5 melaporkan hasilnya.

**Tabel 5.** Cek tiga klien: MCC pada uji tiap klien sendiri (lima seed). Kolom pertama adalah rata-rata tiga klien dengan CI 95%.

| Metode | Rata-rata (CI 95%) | CIC2017 | CIC2018 | UNSW |
|---|---|---|---|---|
| Local-only (fitur sendiri) | 0.870 (0.866–0.874) | 0.970 | 0.883 | 0.757 |
| Terpusat (zero-padded) | 0.864 (0.857–0.872) | 0.969 | 0.881 | 0.743 |
| FedAvg, irisan 9 fitur | 0.608 (0.530–0.685) | 0.894 | 0.600 | 0.329 |
| FedAvg, zero-padded | 0.769 (0.742–0.796) | 0.947 | 0.701 | 0.660 |
| FedPer (lapisan pertama lokal) | 0.840 (0.829–0.851) | 0.977 | 0.883 | 0.660 |
| FedProx, irisan 9 fitur | 0.653 (0.541–0.765) | 0.874 | 0.637 | 0.448 |
| FedProx, zero-padded | 0.811 (0.792–0.830) | 0.943 | 0.787 | 0.704 |

Empat pengamatan berikut. Pertama, model local-only sama akuratnya dengan pelatihan terpusat pada uji tiap klien sendiri (0.870 terhadap 0.864), dan tidak ada metode federated yang melampaui local-only (yang terbaik, FedPer, mencapai 0.840). Kedua, pelatihan terpusat melampaui FedAvg zero-padded sebesar 0.095 (CI 95% 0.062–0.129), kebalikan dari hasil setelan-baseline pada Bagian 4.7.3; FedPer berada 0.024 di bawah pelatihan terpusat. Ketiga, FedProx melampaui FedAvg pada masukan zero-padded sebesar 0.042 (0.020–0.064), sehingga kesimpulan R1 bahwa FedProx tidak membantu tidak berlaku pada setelan ini. Keempat, zero-padding hingga 76 fitur mengalahkan irisan sembilan fitur sebesar 0.161 (0.109–0.214), dan federasi sembilan fitur tidak stabil pada UNSW (MCC 0.10–0.52 antar-seed, simpangan baku 0.200, terhadap 0.011 ketika zero-padded). Perbandingan ini menambahkan fitur CIC ekstra dan masukan indikator sekaligus, sehingga tidak memisahkan kekayaan fitur dari kemampuan membedakan klien. Varian lain yang merata-ratakan bobot fitur ekstra hanya atas klien pemiliknya tidak memberi keuntungan atas zero-padding (selisih −0.005, CI 95% −0.026 sampai +0.016) dan tidak dilanjutkan di sini. Pemeriksaan ini memakai tiga klien, satu konfigurasi MLP, dan set uji per-klien; ia tidak mengukur transfer ke domain klien yang belum dilihat.

---

### 4.5 Uji Normalisasi: Lokal vs Bersama dan Kompatibilitas Model Global

Pada eksperimen utama tiap klien menormalisasi data dengan statistik latihnya sendiri, FedAvg hanya merata-ratakan bobot, dan model global yang sama dijalankan di tiap klien setelah data ujinya dinormalisasi dengan statistik lokal klien itu. Sistem yang kami evaluasi karenanya adalah satu model global dengan preprocessing yang spesifik-klien. Kami menguji dua hal pada tiga kondisi dan setelan kuat yang sama (lima seed). Pertama, FedAvg dengan normalisasi *bersama*: statistik global dihitung lewat agregasi bergaya secure-aggregation (tiap klien hanya mengirim jumlah sampel, jumlah, dan jumlah kuadrat fitur log-bertanda, tanpa data mentah; kami memeriksa bahwa hasilnya sama dengan statistik data gabungan), lalu dipakai untuk latihan dan uji. Kedua, kompatibilitas: model FedAvg lokal diuji dengan statistik klien lain (tukar), statistik gabungan, dan statistik sendiri, sedangkan model FedAvg bersama diuji dengan statistik lokal. Tabel 6 melaporkan MCC uji-gabungan.

**Tabel 6.** Uji normalisasi: MCC uji-gabungan (rata-rata lima seed). Lokal: statistik latih tiap klien; bersama: statistik teragregasi; setiap kolom menyebut statistik yang dipakai saat uji.

| Kondisi | FedAvg lokal, uji lokal | FedAvg lokal, uji tukar | FedAvg lokal, uji gabungan | FedAvg bersama, uji bersama | FedAvg bersama, uji lokal | Terpusat 2x (bersama) |
|---|---|---|---|---|---|---|
| near-76 | 0.808 | 0.622 | 0.716 | 0.776 | 0.784 | 0.923 |
| near-9 | 0.763 | 0.637 | 0.743 | 0.722 | 0.613 | 0.867 |
| far-9 | 0.761 | 0.033 | −0.028 | 0.402 | 0.017 | 0.873 |

Tiga pengamatan berikut. Pertama, normalisasi bersama tidak lebih baik daripada normalisasi lokal. Selisih MCC gabungan FedAvg bersama dikurangi FedAvg lokal adalah −0.032 (CI 95% −0.058 sampai −0.006) pada near-76, −0.041 (−0.097 sampai +0.015) pada near-9, dan −0.360 (−0.526 sampai −0.193) pada far-9. Pada far-9 klien UNSW paling terpukul (−0.366 pada ujinya sendiri). Kedua, model global bergantung pada statistik klien tempat ia dilatih. Menguji model FedAvg lokal dengan statistik klien lain menurunkan MCC gabungan sebesar +0.186 (CI 95% 0.141–0.231), +0.126 (0.062–0.191), dan +0.728 (0.464–0.992) pada near-76, near-9, dan far-9; statistik gabungan menurunkannya sebesar +0.092 (0.046–0.137), +0.020 (−0.042 sampai +0.082), dan +0.789 (0.703–0.875), sejalan dengan hasil Bagian 4.2. Sebaliknya, model yang dilatih dengan statistik bersama kehilangan +0.109 (0.074–0.145) pada near-9 dan +0.384 (0.214–0.555) pada far-9 bila diuji dengan statistik lokal. Karena itu penurunan pada evaluasi pooled bukan sekadar artefak pelaporan: ia menunjukkan bahwa model bersyarat pada preprocessing kliennya, sehingga klien baru perlu menghitung statistiknya sendiri (yang dapat dilakukan dari data tanpa label) sebelum memakai model. Ketiga, jurang ke pelatihan terpusat 2x bukan akibat normalisasi lokal: jurangnya −0.115 (−0.139 sampai −0.090), −0.104, dan −0.112 dengan statistik lokal, tetapi −0.146, −0.145, dan −0.471 dengan statistik bersama. Pada far-9 statistik lokal kemungkinan berperan menyelaraskan skala masukan kedua klien (jarak statistik antar-klien terstandar 0.73, dibanding 0.17–0.18 pada pasangan near), tetapi kami tidak menguji mekanisme ini secara langsung. Satu catatan: FedAvg lokal pada far-9 memberi 0.761 di sini dan 0.711 pada Bagian 4.2 karena aliran acak pelatihan berbeda, sehingga selisih di bawah sekitar 0.05 pada far-9 tidak dapat dianggap pasti.

### 4.6 Pemeriksaan Duplikasi

Hasil sebelumnya memakai split acak tanpa pemeriksaan duplikasi. Kami memeriksanya pada tiga kondisi yang sama; duplikat didefinisikan sebagai vektor fitur yang identik. Duplikasi substansial: aliran duplikat dalam split latih sebesar 13% pada near-76, 21–25% pada near-9, dan 19% (klien CIC) serta 47% (UNSW) pada far-9; dalam split uji 15–17%, 27–28%, dan 24% serta 53%. Sebesar 15–16% aliran uji near-76 identik dengan baris latih klien yang sama (near-9 26–29%; far-9 23% dan 48%). Ada kelompok duplikat dengan label bertentangan (hingga 2,209 kelompok pada uji near-9). Tumpang tindih identik antara latih kedua klien kecil pada near-76 (0.1–0.2%) dan nol pada far-9, tetapi 14.5% latih klien kedua near-9 identik dengan latih klien pertama karena hanya sembilan fitur dipakai. Kami mengulang model dengan dua varian latih (asli; deduplikasi, yakni duplikat dalam latih dibuang) dan dua varian uji (asli; bersih, yakni aliran yang identik dengan baris latih mana pun atau duplikat dalam uji dibuang), lima seed. Definisi ini memakai seluruh fitur yang dipakai model (76 atau 9) dan kesamaan nilai persis; duplikat hampir-sama (near-duplicate) tidak diperiksa. Pada sembilan fitur sebagian tabrakan mencerminkan lalu lintas yang memang berulang dan tidak dapat dibedakan oleh fitur itu (terlihat dari kelompok berlabel bertentangan), sehingga deduplikasi dapat membuang pola yang sah, dan angka bersih near-9 dan far-9 perlu ditafsirkan dengan hati-hati. Tabel 7 melaporkan MCC uji-gabungan.

**Tabel 7.** Pemeriksaan duplikasi: MCC uji-gabungan (rata-rata lima seed). Asli: latih dan uji asli; bersih: latih dideduplikasi dan uji dibersihkan. Local-only: dua model satu-klien.

| Kondisi | FedAvg asli | FedAvg bersih | Terpusat asli | Terpusat bersih | Local-only asli | Local-only bersih |
|---|---|---|---|---|---|---|
| near-76 | 0.807 | 0.880 | 0.918 | 0.902 | 0.474 / 0.551 | 0.508 / 0.430 |
| near-9 | 0.709 | 0.807 | 0.862 | 0.875 | 0.459 / 0.599 | 0.531 / 0.661 |
| far-9 | 0.711 | 0.652 | 0.860 | 0.802 | 0.335 / 0.448 | 0.537 / 0.057 |

Empat pengamatan berikut. Pertama, pembersihan tidak menurunkan hasil pada pasangan near: MCC FedAvg naik +0.073 (CI 95% 0.030–0.115) pada near-76 dan +0.098 (0.004–0.192) pada near-9, sebagian besar karena set uji bersih (+0.018 dan +0.050); pada far-9 ia turun −0.059 (−0.161 sampai +0.044). Kedua, keunggulan atas model satu-jaringan bertahan pada near: FedAvg dikurangi local-only terbaik adalah +0.372 (0.303–0.440) pada near-76 dan +0.146 (0.066–0.227) pada near-9, tetapi pada far-9 +0.115 (−0.019 sampai +0.248) dan tidak lagi signifikan. Ketiga, jurang ke pelatihan terpusat menyempit: terpusat dikurangi FedAvg adalah +0.023 (−0.008 sampai +0.054) pada near-76, +0.068 (0.016–0.120) pada near-9, dan +0.150 (0.093–0.208) pada far-9, dibanding +0.111, +0.152, dan +0.149 pada data asli; pada near-76 jurang itu tidak lagi dapat dibedakan dari nol. Kami belum menguji penyebabnya; salah satu penjelasan yang masuk akal adalah bahwa model terpusat paling diuntungkan oleh baris uji yang identik dengan baris latih. Keempat, efek kekayaan fitur bertahan (near-76 dikurangi near-9: +0.073, CI 95% 0.021–0.125, dibanding +0.098 pada data asli), tetapi near-9 kini melampaui far-9 sebesar +0.155 (0.093–0.217), sedangkan pada data asli selisihnya −0.002. Hasil far-9 rapuh terhadap pembersihan: deduplikasi menyusutkan UNSW dari 82 ribu ke 43 ribu aliran, dan FedAvg far-9 yang dilatih pada data terdeduplikasi turun ke 0.399 bila diuji pada uji asli (0.652 pada uji bersih). Pembersihan juga dapat mengubah komposisi kelas dan ukuran data, dan kami tidak memisahkan efek-efek itu.

### 4.7 Hasil Setelan Baseline: Referensi dan Analisis Sensitivitas

Subbagian ini melaporkan setelan baseline, yang dijalankan lebih dulu. Tingkat absolutnya lebih rendah daripada setelan kuat, dan perbandingan dengan pelatihan terpusat berbalik (Bagian 4.2). Kami mempertahankannya karena analisis normalisasi, kekayaan fitur, dan keseimbangan kelas dijalankan di bawahnya.

#### 4.7.1 Verifikasi Far-Domain (R1–R3)

Tabel 8 merangkum enam klaim pada konfigurasi far-domain; R4 dilaporkan di Bagian 4.9 serta R5 dan R6 di Bagian 4.8.

**Tabel 8.** Verifikasi far-domain atas enam klaim FL-NIDS (setelan baseline).

| Klaim | Hasil lab kami | Berlaku? |
|---|---|---|
| R1 FedProx>FedAvg | 0.572 vs. 0.571, tidak signifikan | Tidak |
| R2 non-IID merugikan FL | CIC turun; UNSW datar | Bergantung domain |
| R3 lintas-dataset sulit | fed. 0.65 vs. terpusat 0.62 | Tidak |
| R4 biaya komunikasi | 300 KB, 16 dtk / ronde | — |
| R5 evasion | ASR 0.91 pada budget 0.1 | Ya |
| R6 adversarial training | CIC naik; UNSW rusak | Bergantung domain |

*R1 (FedProx vs FedAvg): tidak berlaku.* FedAvg dan FedProx tidak dapat dibedakan secara statistik (MCC 0.572 vs 0.571), keduanya konvergen dalam 7–11 ronde (setelan baseline; pada setelan kuat FedProx membantu secara tidak konsisten, Bagian 4.2).

*R2 (dampak non-IID): bergantung domain.* Pada Client-CIC, MCC stabil pada α tinggi dan turun menjadi 0.387 pada α=0.1 dengan simpangan baku besar; pada Client-UNSW ia datar atau naik. Rata-rata CIC didorong oleh satu eksekusi: pada α=0.1 dua dari tiga seed memperoleh 0.57–0.59 dan satu runtuh ke MCC 0 (model degeneratif yang memprediksi satu kelas). Tindak lanjut yang menukar rasio serangan (CIC dinaikkan ke 55%, UNSW diturunkan ke 17%, protokol sama, tiga seed) tidak mereproduksi asimetri itu sebagai selisih penurunan rata-rata: penurunan dari α=100 ke α=0.1 adalah 0.07 untuk CIC pada 55% dan 0.02 untuk UNSW pada 17%. Eksekusi runtuh (MCC di bawah 0.1) hanya terjadi pada rasio serangan rendah (3 dari 24 eksekusi versus 0 dari 24; Fisher p=0.23), yang bersifat sugestif tetapi tidak signifikan dengan tiga seed. Karena itu kami melaporkan asimetri CIC–UNSW sebagai pengamatan keruntuhan sesekali pada non-IID ekstrem, dan kami tidak menetapkan rasio serangan sebagai penyebabnya.

*R3 (FL lintas-dataset sulit): tidak berlaku di bawah protokol yang konsisten.* Di bawah protokol normalisasi-konsisten, model federated mencapai MCC uji-gabungan 0.647 ± 0.020 (lima seed; CIC 0.533, UNSW 0.610). Model terpusat mencapai 0.565 ± 0.028 (norm. pooled) dan 0.616 ± 0.012 (norm. per-domain), sehingga pada normalisasi yang sepadan model federated sedikit tetapi konsisten lebih baik (selisih +0.031, Welch p=0.009). Model satu-jaringan (local-only) gagal ditransfer: dilatih pada CIC ia mencapai 0.226 pada set gabungan, dilatih pada UNSW hanya 0.010. Yang krusial, model federated yang sama yang dievaluasi dengan statistik pooled yang tidak konsisten dengan pelatihannya turun menjadi 0.229 ± 0.228, tidak menentu antar-seed—ini menunjukkan model bergantung pada statistik klien tempat ia dilatih (Bagian 4.5), bukan kegagalan pembelajaran (Gambar 3). Pada setelan kuat perbandingan dengan pelatihan terpusat berbalik (Bagian 4.2).

![Gambar 3](figure-fed/fig_results.png)

*Gambar 3.* Far-domain: (a) dampak non-IID berbeda antar-domain (R2); (b) FL lintas-dataset pada set uji gabungan (R3). Batang galat: simpangan baku (a), CI 95% (b).

#### 4.7.2 Pasangan Near-Domain: Ekstraktor Sama, Fitur Lebih Kaya

Ketika kedua klien berbagi ekstraktor (CIC-IDS2017 dan CSE-CIC-IDS2018, 76 fitur), ruang fitur jauh lebih kaya dan rasio serangan serupa (19.3% vs 23.8%), tidak seperti kasus far-domain (16.9% vs 55.1%). Tabel 9 melaporkan partisi dan Tabel 10 hasilnya, dengan protokol normalisasi-konsisten yang sama.

**Tabel 9.** Partisi near-domain (CICFlowMeter 2017 vs 2018, 76 fitur).

| Klien (split) | Total | Serangan | Rasio |
|---|---|---|---|
| CIC2017 (latih) | 100{,}000 | 19{,}261 | 0.193 |
| CIC2017 (uji) | 239{,}997 | 46{,}226 | 0.193 |
| CIC2018 (latih) | 100{,}000 | 23{,}829 | 0.238 |
| CIC2018 (uji) | 299{,}997 | 71{,}487 | 0.238 |

Model federated mencapai MCC uji-gabungan 0.851 ± 0.010, di atas nilai far-domain (0.647; Bagian 4.7.3 menunjukkan selisih ini bukan karena kedekatan domain) dan sedikit di atas baseline terpusat (0.828), sementara model local-only kembali gagal ditransfer (0.433 dan 0.598 pada set gabungan, padahal sekitar 0.86 pada domainnya sendiri). Model federated yang sama pada evaluasi pooled turun menjadi 0.536—ketergantungan pada statistik klien muncul kembali. Gambar 4(a) memvisualisasikan ini. Pada non-IID, Gambar 4(b) menunjukkan kedua dataset stabil sampai α=0.5 lalu turun pada α≤0.1, dengan variansi meledak pada titik ekstrem; efeknya lebih seragam antar-dataset dibanding far-domain.

**Tabel 10.** MCC uji-gabungan near-domain (rata-rata ± CI 95%, lima seed).

| Model | Gabungan | CIC2017 | CIC2018 |
|---|---|---|---|
| Federated (norm. lokal) | 0.851 ± 0.010 | 0.895 | 0.821 |
| Terpusat (norm. pooled) | 0.828 ± 0.017 | 0.847 | 0.815 |
| Terpusat (norm. lokal) | 0.572 ± 0.122 | 0.806 | 0.421 |
| Local-only [CIC2017] | 0.433 ± 0.085 | 0.865 | 0.076 |
| Local-only [CIC2018] | 0.598 ± 0.025 | 0.047 | 0.837 |
| Federated (evaluasi pooled) | 0.536 ± 0.038 | 0.732 | 0.380 |

![Gambar 4](figure-fed/fig_neardomain.png)

*Gambar 4.* Near-domain: (a) federated vs terpusat vs local-only pada set uji gabungan; (b) dampak non-IID (MCC vs konsentrasi Dirichlet). Batang galat: CI 95% (a), simpangan baku (b).

#### 4.7.3 Ablasi Terkontrol-Fitur

Pasangan near-domain mencapai MCC lebih tinggi daripada pasangan far-domain, tetapi kedua pasangan berbeda dalam domain dan jumlah fitur (76 vs 9). Untuk memisahkan kedua faktor kami mengulang federasi near-domain hanya dengan sembilan fitur yang mendefinisikan ruang far-domain (nama kolom yang sama setelah pencocokan alias); semua setelan lain identik: model, FedAvg, 100 ronde, lima seed, dan protokol normalisasi-konsisten. Tabel 11 melaporkan hasilnya.

**Tabel 11.** Ablasi terkontrol-fitur: MCC uji-gabungan (rata-rata ± CI 95%, lima seed). Local-only: dua model satu-klien.

| Pasangan | Fitur | Federated | Terpusat | Local-only |
|---|---|---|---|---|
| Near (2017+2018) | 76 | 0.851 ± 0.010 | 0.828 ± 0.017 | 0.433 / 0.598 |
| Near (2017+2018) | 9 | 0.537 ± 0.022 | 0.435 ± 0.012 | 0.444 / 0.430 |
| Far (2018+UNSW) | 9 | 0.647 ± 0.020 | 0.565 ± 0.028 | 0.226 / 0.010 |
| Far, UNSW 17% | 9 | 0.614 ± 0.002 | – | – |

Mengurangi pasangan near-domain dari 76 ke 9 fitur menurunkan MCC gabungan federated dari 0.851 ke 0.537 ± 0.022 (Welch p<10⁻⁷ pada lima seed). Pada sembilan fitur yang sama, pasangan near-domain *lebih rendah* daripada pasangan far-domain (0.537 vs 0.647, p<10⁻⁵). Kekayaan fitur karenanya menjelaskan selisih 0.65→0.85, sedangkan kedekatan domain, sebagaimana diukur oleh ekstraktor bersama, tidak. Federasi mempertahankan keunggulannya pada sembilan fitur: ia melampaui pelatihan terpusat (0.435 dengan normalisasi pooled dan 0.372 dengan normalisasi lokal) dan kedua model local-only (0.444 dan 0.430); perbandingan dengan pelatihan terpusat berbalik pada setelan kuat (Bagian 4.2). Kedua pasangan juga berbeda dalam keseimbangan kelas: UNSW-NB15 didominasi serangan (55.1%). Untuk menguji apakah ini menjelaskan keunggulan far-domain, kami mengulang federasi far-domain dalam simulasi dengan UNSW disampel ulang menjadi 17% serangan (latih dan uji), dekat dengan pasangan near-domain (baris terakhir Tabel 11). MCC gabungan turun hanya dari 0.647 ke 0.614 ± 0.002 (−0.033, p=0.01), yang menyumbang sekitar 30% dari selisih 0.11 terhadap pasangan near-domain pada sembilan fitur. Sisa 0.077 (p<10⁻³) tidak dijelaskan oleh rasio serangan. Ia juga tidak dijelaskan oleh separabilitas dalam-dataset: pohon gradient-boosted per klien memisahkan serangan dari aliran benign hampir sama baiknya di setiap klien pada sembilan fitur (AUC 0.957–0.998; UNSW 0.983 terhadap 0.998 dan 0.957 pada dua klien near-domain), sehingga selisihnya tetap tidak terjelaskan. Per klien, rasio UNSW yang lebih rendah bahkan menaikkan CIC (0.533 ke 0.610), sehingga keseimbangan kelas mitra memengaruhi klien lainnya.

Untuk mengganti label near/far dengan pengukuran, kami menghitung rata-rata jarak Wasserstein-1 per-fitur antara set latih kedua klien (winsorized pada persentil 1–99 dan distandardisasi dengan statistik pooled). Pada sembilan fitur yang sama, pasangan far-domain sekitar dua kali lebih jauh daripada near-domain (0.455 terhadap 0.235; 0.205 dengan 76 fitur), namun federasi far-domain bernilai lebih tinggi. Jarak terukur karenanya tidak memprediksi kualitas federated di sini. Pengklasifikasi domain memisahkan setiap pasangan hampir sempurna (AUC 0.978–1.000), sehingga bahkan pasangan near-domain jauh dari terdistribusi identik dan statistik ini tidak membedakan antar-pasangan.

### 4.8 Ketahanan Adversarial pada Model Baseline

Hasil ini berasal dari model baseline (MCC 0.647), bukan setelan kuat, dan merupakan pengamatan sekunder. Kami tidak mengulanginya pada setelan kuat.

*R5 (evasion): berlaku.* Kami menyatakan model ancaman secara eksplisit: serangan beroperasi pada ruang fitur aliran tabular dengan asumsi white-box, dan perturbasi dipotong per fitur ke persentil 1–99 data latihnya tetapi *tidak* dibatasi untuk menjaga konsistensi protokol antar-fitur (misalnya mengubah durasi aliran tanpa menurunkan ulang jumlah byte dan paket yang sesuai). ASR kami karenanya merupakan ukuran *kerentanan ruang-fitur sebagai batas atas kasus terburuk*, bukan kemampuan dikirimkannya paket; kami tidak mengklaim aliran terperturbasi dapat dikirim di kawat. Pembingkaian ini disengaja: ia mengisolasi seberapa rapuh permukaan keputusan yang dipelajari, terlepas dari upaya rekayasa yang dibutuhkan penyerang untuk mewujudkan aliran semacam itu. Pada basis yang sehat (recall 0.61, MCC 0.647), pada ε=0.1 ASR mencapai 0.89 (FGSM) dan 0.91 (PGD); untuk ε≥0.2 ASR paling sedikit 0.98 dan MCC menjadi negatif. JSMA, yang hanya mengubah dua fitur, lebih lemah (ASR 0.37–0.91).

*R6 (adversarial training): bergantung domain.* Pada CIC ia membantu (MCC di bawah PGD 0.149→0.500, ASR 0.74→0.13), tetapi pada UNSW MCC bersih turun dari 0.610 ke 0.170 dan recall dari 0.70 ke 0.10. Kami menelaahnya di Bagian 5.

### 4.9 Overhead Komunikasi dan Eksekusi

Setiap unggahan klien berukuran 76.8 KB, sehingga lalu lintas agregator sekitar 300 KB per ronde; 100 ronde memakan sekitar 27 menit (sekitar 16 detik per ronde termasuk sinkronisasi S3). Biaya finansial tidak kami ukur.

## 5. Diskusi dan Ancaman Validitas

### 5.1 Apa yang Menentukan Kualitas FL Lintas-Dataset

Di kedua setelan, ablasi terkontrol-fitur, analisis anggaran, dan cek tiga klien, lima pelajaran muncul; masing-masing dinyatakan bersama setelan tempat ia diukur. (i) Federasi mengungguli model satu-jaringan: pada set uji gabungan model federated melampaui model local-only terbaik di setiap kondisi pada kedua setelan (setelan kuat: +0.255, +0.110, dan +0.254 MCC pada near-76, near-9, dan far-9, Bagian 4.2); margin kecil dan borderline untuk near-9 ketika model local-only mempertahankan statistik normalisasinya sendiri (+0.065, CI 95% −0.001 sampai +0.131). (ii) Federasi punya harga relatif terhadap pelatihan terpusat. Setelan baseline mengesankan bahwa FL menyamai atau melampaui pelatihan terpusat, tetapi model terpusatnya kurang terlatih (Bagian 4.1). Pada setelan kuat, pelatihan terpusat melampaui FedAvg sebesar 0.11 sampai 0.16 MCC; jurang itu tidak ditutup oleh lebih banyak ronde (0.08 sampai 0.13 pada kasus terbaik, dengan satu epoch lokal, Bagian 4.3), lebih banyak epoch lokal memperburuknya, dan pada pasangan near kerugian terutama jatuh pada klien kedua. Karena itu kami tidak mengklaim bahwa federasi menyamai pelatihan terpusat. Pada data yang dideduplikasi dengan uji bersih jurangnya menyempit (+0.023 pada near-76, CI 95% −0.008 sampai +0.054; +0.068 pada near-9; +0.150 pada far-9; Bagian 4.6), sehingga besarnya jurang bergantung pada kebersihan data dan penyebab penyempitan belum diuji. (iii) Efek konsistensi normalisasi bergantung pada praproses dan ekstraktor. Dengan praproses baseline, evaluasi pooled yang tidak konsisten menurunkan MCC dari 0.65 ke 0.23 (far) dan dari 0.85 ke 0.54 (near); pada setelan kuat penurunannya tetap besar lintas-ekstraktor (0.711 menjadi −0.110) tetapi kecil pada satu ekstraktor (0.091 pada near-76) dan tidak ada pada sembilan fitur (near-9). Klaim bahwa FL lintas-dataset sulit [5] karenanya tidak dapat dinilai tanpa menyatakan protokol normalisasi dan baseline yang sepadan. Uji normalisasi bersama (Bagian 4.5) menunjukkan bahwa normalisasi lokal bukan sumber kelemahan: FedAvg dengan statistik bersama tidak lebih baik (−0.032 pada near-76, −0.041 pada near-9, −0.360 pada far-9), dan model global sangat bergantung pada statistik klien (penalti tukar +0.186, +0.126, dan +0.728). (iv) Ekstraktor bersama tidak membantu: pada sembilan fitur pasangan ekstraktor-sama tidak lebih baik daripada pasangan ekstraktor-berbeda (lebih rendah pada setelan baseline, −0.002 dengan CI 95% −0.092 sampai +0.089 pada setelan kuat). Kekayaan fitur membantu secukupnya: berpindah dari sembilan ke 76 fitur menaikkan MCC gabungan sebesar 0.31 pada setelan baseline tetapi hanya 0.098 (CI 95% 0.025–0.170) pada setelan kuat. Pada data bersih pernyataan ini tidak bertahan: near-9 melampaui far-9 sebesar +0.155 (CI 95% 0.093–0.217), tetapi far-9 sensitif terhadap deduplikasi (UNSW menyusut dari 82 ribu ke 43 ribu aliran), sehingga kami menyatakannya sebagai temuan yang bergantung pada data (Bagian 4.6). (v) Besarnya setiap efek bergantung pada setelan pelatihan, dan hasil adversarial (R5, R6) hanya diukur pada setelan baseline.

Kami juga menguji apakah indeks sederhana ketidakcocokan antara statistik tiap klien dan statistik pooled (pergeseran rata-rata ditambah pergeseran skala) memprediksi penurunan MCC pada normalisasi yang tidak konsisten. Ternyata tidak (Spearman ρ=0.54 pada enam klien, di bawah 0.89 yang dibutuhkan untuk signifikansi pada n=6), sehingga ukuran artefak tidak dapat diramalkan dari momen sederhana, dan protokol harus ditetapkan sejak awal, bukan dikoreksi belakangan.

Karena itu kami tidak mengklaim bahwa FL membaik ketika domain mendekat. Data kami tidak dapat mengisolasi efek kedekatan domain murni: menyamakan rasio serangan hanya menutup sekitar 30% dari selisih sisa, dan kedua pasangan masih berbeda dalam tingkat kesulitan dataset. Uji yang lebih bersih akan memakai pasangan dengan ekstraktor yang sama, set fitur yang sama, dan kesulitan yang sepadan, misalnya dataset yang diekstrak ulang dengan satu flow exporter standar; kami menyerahkannya pada kerja mendatang.

### 5.2 Adversarial Training pada Model Baseline: Sebuah Hipotesis

R6 bergantung domain, dan kami menelaah mekanismenya dengan membandingkan distribusi skor keputusan model bersih dan model hasil adversarial training pada lima seed (Gambar 5). Adversarial training menggeser skor keputusan global secara seragam ke arah "serangan", yang membantu CIC tetapi merugikan UNSW karena kedua domain mulai dari titik yang berbeda. Pada CIC rata-rata skor serangan naik dari 0.534 ke 0.751, mendorong serangan melewati ambang 0.5 dan menaikkan recall dari 0.48 ke 0.91. Pada UNSW rata-rata skor serangan justru *turun* dari 0.687 ke 0.325, melewati ambang ke arah sebaliknya, sehingga recall runtuh dari 0.70 ke 0.10 dan porsi aliran yang ditandai sebagai serangan turun dari 0.49 ke 0.07. Alasan yang masuk akal adalah bahwa contoh FGSM dari kedua klien diagregasi menjadi satu model global lewat FedAvg sementara tiap klien memakai z-score lokalnya sendiri, sehingga arah yang memperbaiki CIC dapat berlawanan dengan arah yang dibutuhkan UNSW, dan model global dapat lebih condong ke CIC, yang serangannya lebih sulit dideteksi. Degradasi ini karenanya bukan ketidakstabilan acak: ia konsisten antar-seed dan bertepatan dengan pergeseran skor di atas. Kami menafsirkannya sebagai *konflik arah pembaruan lintas-domain di bawah pertahanan statis yang seragam*, tetapi kami belum menguji penjelasan ini dengan ablasi (misalnya adversarial training pada satu klien saja, atau variasi rasio dan budget adversarial), sehingga ia tetap hipotesis yang didukung oleh distribusi skor, bukan penyebab yang terbukti.

![Gambar 5](figure-fed/fig_unsw_degradation.png)

*Gambar 5.* Distribusi skor keputusan (benign vs serangan), bersih vs adversarial training, per domain. Setelah adversarial training skor serangan UNSW bergeser di bawah ambang 0.5 dan tidak lagi terdeteksi.

### 5.3 Ancaman Validitas

Pertama, kami mengukur apakah *arah* sebuah klaim bertahan pada testbed seragam, bukan replikasi persis, sehingga selisih absolut dari makalah asli wajar terjadi. Kedua, cakupan sengaja sempit: dua dataset per konfigurasi dan dua klien, dengan tiga seed untuk R1/R2 dan lima untuk sisanya; selang kepercayaan hanya menangkap keacakan pelatihan, karena partisi tetap. Penjelasan skor-keputusan untuk degradasi UNSW didasarkan pada satu pasangan dataset dan perlu diuji pada lebih banyak pasangan. Ketiga, normalisasi dan protokol evaluasi sangat memengaruhi hasil, dan angka EC2 (z-score per klien) dan simulasi (z-score global bersama untuk R1/R2) tidak boleh dibandingkan langsung. Keempat, eksperimen adversarial bekerja pada ruang fitur aliran tabular, bukan paket mentah, dan ini pilihan cakupan yang disengaja, bukan kelalaian: perturbasi dipotong pada persentil 1–99 tiap fitur tetapi tidak menegakkan batasan protokol atau fungsional antar-fitur (misalnya hubungan byte, paket, dan durasi), sehingga aliran terperturbasi tidak perlu dapat diwujudkan secara fisik di jaringan nyata. Kami karenanya menafsirkan hasilnya sebagai baseline ketahanan kasus terburuk di ruang fitur di bawah model ancaman white-box, sengaja dipisahkan dari kemampuan pengiriman paket; menunjukkan bahwa perturbasi semacam itu dapat diwujudkan sebagai lalu lintas yang dapat dikirim adalah masalah tersendiri yang tidak kami tangani. Terakhir, ASR dihitung hanya atas serangan yang terdeteksi sebelum perturbasi dan tidak dapat dibandingkan antar-model dengan recall berbeda. Kelima, kami sengaja memakai satu MLP dangkal sebagai backbone terkontrol (Bagian 3), sehingga temuan kami menggambarkan perilaku federated pada kapasitas model yang tetap dan rendah; apakah selisih kinerja lintas-domain dan pergeseran skor keputusan adversarial bertahan pada arsitektur yang lebih dalam (misalnya 1D-CNN atau transformer encoder) tidak ditetapkan di sini dan diserahkan pada kerja mendatang, yang akan memisahkan batas kapasitas model dari efek yang benar-benar federated. Selisih terhadap pembelajar yang lebih sederhana besar: pada sembilan fitur pohon gradient-boosted per klien mencapai MCC dalam-domain 0.84–0.95 pada dua klien near-domain, versus 0.59–0.65 untuk MLP local-only. Bagian 4.1 menunjukkan bahwa selisih ini sebagian besar merupakan efek praproses dan optimizer, bukan batas kapasitas atau informasi: transformasi log bertanda dan Adam membawa MLP yang sama dalam 0.025 dari pohon. Hasil federated setelan baseline (Bagian 4.7) dan semua eksperimen adversarial (R5, R6) memakai setelan baseline yang lebih lemah. Re-validasi Bagian 4.2, analisis anggaran Bagian 4.3, dan cek tiga klien Bagian 4.4 memakai setelan yang lebih kuat dan membalik beberapa kesimpulan baseline (pelatihan terpusat versus FedAvg, besarnya efek fitur, dan besarnya artefak normalisasi). Apakah kerentanan evasion (R5) dan efek sepihak adversarial training (R6) bertahan pada model yang lebih kuat belum diuji. Keenam, split data bersifat acak dalam tiap dataset dan tidak ada split berbasis waktu; duplikasi substansial (Bagian 4.6), hasil utama dilaporkan pada data asli, dan perbandingan pada data bersih hanya diulang untuk tiga kondisi setelan kuat; kualitas label tidak diaudit dan ada kelompok duplikat berlabel bertentangan, sehingga angka dalam-dataset mungkin optimistis. Ketujuh, nilai p yang dilaporkan tidak dikoreksi untuk perbandingan ganda, dan R1/R2 hanya memakai tiga seed. Kedelapan, eksperimen setelan-kuat memakai satu konfigurasi MLP dan dua klien per kondisi; analisis anggaran menunjukkan bahwa ronde pelatihan bukan penyebab jurang terhadap pelatihan terpusat, tetapi personalisasi dan optimizer federated lain tidak dieksplorasi di luar FedProx. Kesembilan, set uji gabungan berisi aliran tertahan dari jaringan yang ikut pelatihan, sehingga hasil kami tidak menunjukkan generalisasi ke jaringan yang belum pernah dilihat. Kesepuluh, uji normalisasi dan pemeriksaan duplikasi dijalankan dengan aliran acak yang berbeda dari re-validasi Bagian 4.2 (FedAvg lokal far-9 berbeda sekitar 0.05), dan deduplikasi mengubah ukuran dan komposisi data (terutama UNSW) tanpa memisahkan efek ukuran dari efek pembersihan. Terakhir, kami tidak mengklaim generalisasi ke lalu lintas masa depan: tidak ada split temporal (stempel waktu tidak disimpan pada partisi), dan duplikat hampir-sama tidak diperiksa.

### 5.4 Arah Riset

Arah paling mendesak adalah protokol normalisasi dan evaluasi yang terstandar untuk FL lintas-dataset, termasuk split berbasis waktu dan pelaporan duplikasi yang baku; pertahanan evasion yang sadar-domain sebagai ganti adversarial training statis; re-validasi hasil adversarial (R5, R6) pada setelan yang lebih kuat; personalisasi dan agregasi sadar-drift untuk menyempitkan jurang terhadap pelatihan terpusat, dimotivasi oleh kerugian yang terkonsentrasi pada satu klien; penyelarasan fitur sadar-semantik (yang kami kerjakan secara terpisah); dan validasi pada skala klien dan lalu lintas yang lebih dekat ke produksi, termasuk domain lalu lintas IoT.

---

## 6. Kesimpulan

Kami mengukur apa yang dicapai federated learning lintas-dataset untuk deteksi intrusi jaringan dan berapa biayanya, pada dua pasangan dataset, dengan protokol evaluasi normalisasi-konsisten, ablasi terkontrol-fitur, dan re-validasi pada setelan pelatihan yang lebih kuat. Federated learning tidak runtuh: ia mengungguli model satu-jaringan dengan selisih lebar pada set uji gabungan di kedua setelan, meskipun margin terhadap model local-only terbaik kecil dan borderline untuk pasangan ekstraktor-sama pada sembilan fitur ketika model local-only mempertahankan statistiknya sendiri. Ia memang mengorbankan akurasi: pada setelan yang lebih kuat pelatihan terpusat melampaui FedAvg sebesar 0.08 sampai 0.24 MCC, lebih banyak ronde tidak menutup jurang, lebih banyak epoch lokal memperlebarnya, dan pada pasangan ekstraktor-sama kerugian terutama jatuh pada klien kedua; kesan sebelumnya bahwa FL menyamai pelatihan terpusat berasal dari baseline terpusat yang kurang terlatih. Cara data uji dinormalisasi mengubah kinerja terukur secara kuat lintas-ekstraktor dan kecil pada satu ekstraktor, sehingga protokol harus dinyatakan; model global ternyata bergantung pada statistik tiap klien, dan normalisasi bersama tidak lebih baik daripada normalisasi lokal. Ekstraktor bersama tidak membuat federasi lebih mudah, dan kekayaan fitur hanya membantu secukupnya. Pemeriksaan duplikasi (13–53% aliran duplikat dalam split) tidak membalik keunggulan federasi atas model satu-jaringan pada pasangan ekstraktor-sama, tetapi menyempitkan jurang ke pelatihan terpusat dan membuat hasil far-domain bergantung pada pembersihan data. Pada model baseline, detektor yang sehat sangat rentan terhadap evasion (ASR 0.91 pada budget 0.1) dan adversarial training membantu satu domain sambil merusak yang lain, bertepatan dengan pergeseran seragam skor keputusan global, meskipun kami belum menunjukkan pergeseran itu sebagai penyebab dan tidak mengulang eksperimen ini dengan model yang lebih kuat. Overhead komunikasi dan eksekusi kecil (sekitar 300 KB dan 16 detik per ronde untuk dua klien); biaya finansial tidak kami ukur. Kontribusinya adalah bukti dan protokol, bukan metode baru. Langkah berikutnya yang paling penting adalah mengulang eksperimen adversarial pada setelan yang lebih kuat, menguji personalisasi dan agregasi sadar-drift terhadap jurang ke pelatihan terpusat, dan menambah split berbasis waktu. Skrip dan konfigurasi cloud disediakan untuk reproduksibilitas.

---

## Referensi

[1] A. Khraisat, A. Alazab, S. Singh, T. Jan, and A. Gomez Jr., "Survey on Federated Learning for Intrusion Detection System: Concept, Architectures, Aggregation Strategies, Challenges, and Future Directions," ACM Computing Surveys, vol. 57, no. 1, pp. 1–38, 2024, doi: 10.1145/3687124.

[2] J. L. Hernández-Ramos et al., "Intrusion Detection Based on Federated Learning: A Systematic Review," ACM Computing Surveys, vol. 57, no. 12, pp. 1–65, 2025, doi: 10.1145/3731596.

[3] A. A. Wardana and P. Sukarno, "Taxonomy and Survey of Collaborative Intrusion Detection System using Federated Learning," ACM Computing Surveys, vol. 57, no. 4, pp. 1–36, 2024, doi: 10.1145/3701724.

[4] E. Fedorchenko, E. Novikova, and A. Shulepov, "Comparative Review of the Intrusion Detection Systems Based on Federated Learning: Advantages and Open Challenges," Algorithms, vol. 15, no. 7, art. no. 247, 2022, doi: 10.3390/a15070247.

[5] L. Lavaur, Y. Busnel, and F. Autrel, "Demo: Highlighting the Limits of Federated Learning in Intrusion Detection," in Proc. 2024 IEEE 44th International Conference on Distributed Computing Systems (ICDCS), 2024, pp. 1416–1419, doi: 10.1109/icdcs60910.2024.00135.

[6] J. Zhu, J. Yao, T. Liu, Q. Yao, J. Xu, and B. Han, "Combating Exacerbated Heterogeneity for Robust Models in Federated Learning," arXiv:2303.00250, 2023, doi: 10.48550/arXiv.2303.00250.

[7] S. Saha, M. Sayed, M. M. Rahman, M. Faezipour, and S. Bhatt, "Resilient Federated Learning for DDoS Detection with Multi-Krum Aggregation and Anomaly Detection," in Proc. 2025 International Conference on Smart Applications, Communications and Networking (SmartNets), 2025, pp. 1–6, doi: 10.1109/smartnets65254.2025.11106859.

[8] S. Saini, A. Chennamaneni, and B. Sawyerr, "A Review of the Duality of Adversarial Learning in Network Intrusion: Attacks and Countermeasures," arXiv:2412.13880, 2024, doi: 10.48550/arXiv.2412.13880.

[9] Y. Hu, J. Wu, G. Li, J. Li, and J. Cheng, "Privacy-Preserving Few-Shot Traffic Detection Against Advanced Persistent Threats via Federated Meta Learning," IEEE Transactions on Network Science and Engineering, vol. 11, no. 3, pp. 2549–2560, 2024, doi: 10.1109/tnse.2023.3304556.

[10] O. Ceviz, S. Sen, and P. Sadioglu, "Distributed Intrusion Detection in Dynamic Networks of UAVs using Few-Shot Federated Learning," arXiv:2501.13213, 2025, doi: 10.48550/arXiv.2501.13213.

[11] J. Xu, C. Li, Y. Zheng, and Z. Li, "Entente: Cross-silo Intrusion Detection on Network Log Graphs with Federated Learning," arXiv:2503.14284, 2025, doi: 10.48550/arXiv.2503.14284.

[12] Z. Chen, N. Lv, P. Liu, Y. Fang, K. Chen, and W. Pan, "Intrusion Detection for Wireless Edge Networks Based on Federated Learning," IEEE Access, vol. 8, pp. 217463–217472, 2020, doi: 10.1109/access.2020.3041793.

[13] J. Mao, Z. Wei, B. Li, R. Zhang, and L. Song, "FedIn-NID: A Federated Learning Framework for Network Intrusion Detection in Large-Scale Heterogeneous Industrial IoT," IEEE Transactions on Information Forensics and Security, vol. 20, pp. 9250–9262, 2025, doi: 10.1109/tifs.2025.3602226.

[14] R. Doriguzzi-Corin and D. Siracusa, "FLAD: Adaptive Federated Learning for DDoS attack detection," Computers & Security, vol. 137, art. no. 103597, 2024, doi: 10.1016/j.cose.2023.103597.

[15] R. Doriguzzi-Corin, S. Cretti, and D. Siracusa, "Resource-Efficient Federated Learning for Network Intrusion Detection," in Proc. 2024 IEEE 10th International Conference on Network Softwarization (NetSoft), 2024, pp. 357–362, doi: 10.1109/netsoft60951.2024.10588938.

[16] G. Singh, K. Sood, P. Rajalakshmi, and Y. Xiang, "Sentinel: Dynamic Knowledge Distillation for Personalized Federated Intrusion Detection in Heterogeneous IoT Networks," arXiv:2510.23019, 2025, doi: 10.48550/arXiv.2510.23019.

[17] Y.-C. Lee, W.-C. Chien, and Y.-C. Chang, "FedDB: A Federated Learning Approach Using DBSCAN for DDoS Attack Detection," Applied Sciences, vol. 14, no. 22, art. no. 10236, 2024, doi: 10.3390/app142210236.

[18] M. Khalid, U. Zukaib, M. S. Al-Rakhami, and A. M. Alamri, "FedCross-VAN: Federated Cross-Domain Behavior Alignment for VANET Intrusion Detection," Transactions on Emerging Telecommunications Technologies, vol. 37, no. 1, art. no. e70309, 2025, doi: 10.1002/ett.70309.

[19] S. Izadi, S. Komasi, A. Salimi, A. Rezaei, and M. Ahmadi, "Mist-Assisted Federated Learning for Intrusion Detection in Heterogeneous IoT Networks," arXiv:2511.00271, 2025, doi: 10.48550/arXiv.2511.00271.

[20] M. Benkaddour, "Enhancing Federated Learning for Privacy Preserving Intrusion Detection in IoT Networks," Przegląd Elektrotechniczny, no. 9, pp. 129–135, 2025, doi: 10.15199/48.2025.09.21.

[21] E. M. Ennaji, S. El Hajla, Y. Maleh, and S. Mounir, "Adversarially robust federated deep learning models for intrusion detection in IoT," Indonesian Journal of Electrical Engineering and Computer Science, vol. 37, no. 2, pp. 937–947, 2025, doi: 10.11591/ijeecs.v37.i2.pp937-947.

[22] C. Gutti, K. Thumula, and P. Balbudhe, "Federated Learning for Distributed IoT Security: A Privacy-Preserving Approach to Intrusion Detection," IEEE Access, vol. 13, pp. 135863–135875, 2025, doi: 10.1109/access.2025.3592481.

[23] S. K. Ghimire and S. Lodh, "FedSecIoT: A Federated Learning Framework for Collaborative and Privacy-Preserving Botnet Detection in IoT Networks with Adversarial Robustness," in Proc. 2025 IEEE Silchar Subsection Conference (SILCON), 2025, pp. 1–6, doi: 10.1109/silcon67893.2025.11327096.

[24] A. Al Mazroa, "FORT-IDS: a federated, optimized, robust and trustworthy intrusion detection system for IIoT security," Scientific Reports, vol. 16, no. 1, art. no. 1483, 2025, doi: 10.1038/s41598-025-31025-x.

[25] M. Abdelaty, S. Scott-Hayward, R. Doriguzzi-Corin, and D. Siracusa, "GADoT: GAN-based Adversarial Training for Robust DDoS Attack Detection," arXiv:2201.13102, 2022, doi: 10.48550/arXiv.2201.13102.

[26] H. Dadhwal, M. de Abreu, N. Parvizi, and S. Saha, "Benchmarking the adversarial resilience of machine learning models for DDoS detection," Array, vol. 29, art. no. 100664, 2026, doi: 10.1016/j.array.2025.100664.

[27] I. Debicha, T. Debatty, J.-M. Dricot, and W. Mees, "Adversarial Training for Deep Learning-based Intrusion Detection Systems," arXiv:2104.09852, 2021, doi: 10.48550/arXiv.2104.09852.

[28] Q. Mao et al., "FeCoGraph: Label-Aware Federated Graph Contrastive Learning for Few-Shot Network Intrusion Detection," IEEE Transactions on Information Forensics and Security, vol. 20, pp. 2266–2280, 2025, doi: 10.1109/tifs.2025.3541890.

[29] K. Yin, J. Zhang, Z. Xia, and C. Yu, "FedPKT: Robust Cross-Domain Few-Shot Intrusion Detection via Prototypical Knowledge Transfer," in Proc. 2025 5th International Conference on Computer, Internet of Things and Control Engineering (CITCE), 2025, pp. 65–68, doi: 10.1109/citce67565.2025.11360061.

[30] K. S, V. Malathi, B. J. Lakshmi, A. V. Sriharsha, T. D. Kumar, and T. Lakshmibai, "Federated and Explainable Intrusion Detection Systems for Large-Scale Heterogeneous Networks using Ensemble Deep Learning," in Proc. 2025 4th International Conference on Automation, Computing and Renewable Systems (ICACRS), 2025, pp. 1133–1139, doi: 10.1109/icacrs67045.2025.11324277.
