# Federated Learning Lintas-Dataset untuk Deteksi Intrusi Jaringan: Evaluasi Model Global dan Lokal pada Klien Heterogen

*(Judul versi Inggris: Cross-Dataset Federated Learning for Network Intrusion Detection: Evaluating Global and Local Models across Heterogeneous Clients)*

**Penulis:** Hero Yudo Martono, Iwan Syarif, Ferry Astika Saputra
**Afiliasi:** Politeknik Elektronika Negeri Surabaya (PENS), Surabaya, Indonesia — hero@pens.ac.id, iwanarif@pens.ac.id, ferryas@pens.ac.id

> **Catatan versi.** Naskah kerja berbahasa Indonesia untuk artikel jurnal (tiga klien, MCC gabungan sebagai metrik utama). Eksperimen pendukung dua klien dan *baseline* lama (Lampiran A dan B) telah dipisahkan ke berkas suplemen tersendiri (paper6-supplementary.md) agar struktur naskah sesuai standar artikel jurnal. Versi Inggris yang akan dikirim ada di paper6-federated.tex. Angka tiga klien dari journal_out/threenode*. Angka memakai titik desimal. Naskah ini tidak memakai SFM.

---

## Abstract

Federated learning (FL) memungkinkan berbagai organisasi melatih sistem deteksi intrusi jaringan (NIDS) bersama tanpa membagikan data lalu lintas mentah, namun hasil antar-penelitian sulit dibandingkan karena perbedaan data pembanding, normalisasi, dan metrik evaluasi. Studi ini disusun untuk menguji secara adil kapan FL benar-benar bermanfaat pada NIDS lintas-dataset dan kapan model lokal lebih tepat digunakan. Kami mengevaluasi tiga klien heterogen (CIC-IDS2017, CSE-CIC-IDS2018, dan UNSW-NB15) yang berbeda distribusi serangan maupun alat ekstraksi fiturnya menggunakan *Matthews correlation coefficient* (MCC) gabungan, per klien, dan klien terendah. Seluruh metode (Local-only, Local-routed, FedAvg, FedProx, FedPer, dan pelatihan terpusat) dijalankan dengan arsitektur jaringan saraf seragam, beban pelatihan yang setara, dan data tanpa duplikat. Pada skenario yang diuji, hasilnya menunjukkan tiga pelajaran utama: pertama, pada pengujian gabungan lintas-jaringan FL mengungguli satu model lokal tunggal (MCC gabungan hingga 0.78 dibanding paling tinggi 0.52); kedua, apabila identitas jaringan pengirim diketahui, melatih model lokal masing-masing (Local-routed) sudah sebanding dengan pelatihan terpusat dan lebih baik daripada model global FL; ketiga, MCC gabungan sering menutupi kegagalan pada klien minoritas seperti UNSW-NB15 (MCC per klien 0.26–0.51 pada FL global dibanding 0.66 pada model lokal), sementara ketidaksesuaian statistik normalisasi dan evaluasi *zero-shot* ke jaringan keempat yang belum pernah dilihat (CIC-DDoS2019), tanpa label dan tanpa pelatihan ulang tetapi dengan normalisasi tanpa-label dari jaringan target, menurunkan kinerja secara tajam. Studi ini diharapkan menjadi landasan evaluasi dan tolok ukur awal yang terstandar bagi peneliti yang ingin mempelajari serta mengembangkan FL-NIDS lintas-jaringan.

**Kata kunci:** federated learning; deteksi intrusi jaringan; generalisasi lintas-dataset; evaluasi gabungan; koefisien korelasi Matthews; heterogenitas fitur; normalisasi.

---

## 1. Introduction

Sistem deteksi intrusi jaringan (NIDS) berbasis pembelajaran mesin membutuhkan data lalu lintas yang besar dan representatif, yang jarang boleh dibagikan antar-organisasi karena alasan privasi dan kepatuhan. Federated learning (FL) menawarkan jalan keluar dengan mempertukarkan pembaruan model alih-alih lalu lintas mentah [1]–[4], [31]. Namun pada studi FL-NIDS yang kami tinjau (Bagian 2), evaluasi umumnya melaporkan akurasi atau F1 pada partisi satu dataset [14], dan *Matthews Correlation Coefficient* (MCC) [37] jarang dilaporkan sebagai metrik utama; tinjauan kami bukan tinjauan sistematis. Selain itu, FL lintas-dataset rentan terhadap heterogenitas ganda: dalam setelan kami, klien berbeda baik dalam distribusi serangan (rasio uji 0.136–0.502) maupun ruang fitur (ekstraktor berbeda yang hanya berbagi sembilan fitur selaras) [4], [5].

Dua pilihan evaluasi turut mengubah kesimpulan studi FL-NIDS. Pertama, di mana model diuji: pada *test* tiap klien sendiri (di mana model lokal unggul) atau pada *test* gabungan semua klien yang harus dilayani satu detektor bersama (misalnya pada *security operations center*). Kedua, *baseline* lokal mana yang dipakai: satu model lokal yang dipaksakan ke jaringan asing akan runtuh, padahal di praktik tiap organisasi menjalankan model lokalnya masing-masing (*Local-routed*).

Makalah ini mengkaji strategi federated mana yang memberi kinerja terbaik pada data uji gabungan tiga klien heterogen (CIC-IDS2017, CSE-CIC-IDS2018, UNSW-NB15) dibandingkan pembelajaran lokal dan terpusat, melalui empat pertanyaan penelitian:
- **RQ1.** Bagaimana kinerja FL dibandingkan model lokal yang dilatih sendiri-sendiri pada data uji gabungan ketiga klien?
- **RQ2.** Di antara model global federated (FedAvg, FedProx), strategi mana yang terbaik pada kinerja gabungan dan seberapa jauh dari pelatihan terpusat; serta apa tambahan personalisasi (FedPer)?
- **RQ3.** Bagaimana heterogenitas ruang fitur dan normalisasi spesifik-klien memengaruhi model global?
- **RQ4.** Apakah kinerja gabungan menyembunyikan klien yang lemah?

Makalah ini tidak mengusulkan algoritma FL baru. Kontribusinya adalah protokol evaluasi dan analisis komparatif: metode FL yang sudah terpublikasi (FedAvg, FedProx, FedPer) dibandingkan secara terkontrol dengan baseline lokal dan terpusat pada kondisi heterogen, dengan penyelarasan fitur diperlakukan sebagai pengaturan eksperimen agar fokus tertuju pada keadilan evaluasi. Tiga kontribusi utama kami adalah: (1) protokol evaluasi FL-NIDS lintas-dataset tiga klien dengan MCC gabungan sebagai metrik utama pada data terdeduplikasi dan beban pelatihan setara; (2) pelaporan MCC per klien, seimbang, dan minimum untuk membongkar bahwa skor gabungan yang tinggi dapat menyembunyikan klien lemah; serta (3) penyertaan baseline Local-routed, yang berkinerja sebanding dengan pelatihan terpusat dan di atas model global FL. Analisis pendukung mencakup uji normalisasi lokal vs. bersama, audit duplikat lintas-klien, validasi *training-only imputation*, ablasi fitur proksi dan konversi satuan durasi, serta uji *zero-shot* dengan normalisasi domain-target tanpa label ke jaringan ke-4 tak terlihat (CIC-DDoS2019). Sisa makalah membahas karya terkait (Bagian 2), metodologi (Bagian 3), hasil utama (Bagian 4), analisis dan uji sensitivitas (Bagian 5), serta diskusi dan kesimpulan (Bagian 6), dengan eksperimen pendukung dua klien tersedia sebagai materi suplemen.

---

## 2. Related Work

Federated learning (FL) memungkinkan organisasi melatih sistem deteksi intrusi bersama tanpa memindahkan lalu lintas mentah ke pusat [1]–[4], [31], dengan skema horizontal *cross-silo* sebagai pola yang paling umum [1], [11]. Di atas baseline FedAvg [31] dan regularisasi proksimal FedProx [32], berbagai varian deteksi menyempurnakan agregasi atau pembobotan klien [11]–[15]. Namun, studi yang evaluasinya dapat kami periksa umumnya mensimulasikan klien dari satu sumber atau satu skema—misalnya FLAD yang membagi CIC-DDoS2019 menjadi 13 dan 50 klien [14], serta Entente yang menangani heterogenitas graf antar-klien pada data log jaringan [11]—sehingga studi tersebut umumnya tidak melibatkan klien dengan ekstraktor fitur tabular yang berbeda.

Dalam praktik nyata, organisasi mengalami dua bentuk heterogenitas sekaligus: *heterogenitas distribusi* (perbedaan proporsi kelas dan pola serangan) serta *heterogenitas ruang fitur* (ekstraktor berbeda menghasilkan skema fitur berbeda). Pengklasifikasi konvensional merosot tajam lintas-dataset [39]–[41], dan distribusi yang sangat heterogen dapat menggagalkan konvergensi FL [5]. Pendekatan personalisasi (FedPer [33], Sentinel [16], FedDB [17], FedCross-VAN [18], desain hierarkis [19], [20]) dan pemetaan fitur laten (FLIC [38]) menangani sebagian aspek tersebut, tetapi belum membandingkan dampak keduanya secara terkontrol pada data intrusi lintas-ekstraktor. Klien kami memiliki keduanya sekaligus (rasio serangan uji 0.136–0.502 dan irisan hanya 9 fitur bersama vs. 67 fitur khusus-CIC), yang kami uji lewat trek F9, F76P, dan F76 tanpa mengekstrak ulang aliran.

Studi yang lebih baru mulai menyentuh heterogenitas lintas-domain. Demirbaş Paray dan Aydos [44] melatih FL pada CICIDS-2017, InSDN, dan 5G-NIDD dengan pengujian lintas-domain, dan melaporkan bahwa model satu-domain merosot tajam pada pergeseran domain sehingga pelatihan multi-domain diperlukan; evaluasinya memakai Macro-F1 pada formulasi multikelas dan menitikberatkan penyeimbangan kelas. Doriguzzi-Corin dkk. [45] membandingkan tujuh algoritma FL (di antaranya FedAvg dan FedProx) untuk deteksi DDoS pada 15 klien berbasis jenis serangan dengan F1 sebagai metrik, tetapi pada satu keluarga serangan dan satu skema fitur. Dari sisi fitur, Sarhan dkk. [39] mengatasi skema fitur yang berbeda antar-dataset dengan mengonversi dataset ke himpunan fitur NetFlow standar; pendekatan itu memerlukan ekstraksi ulang dari lalu lintas mentah, sedangkan makalah ini tidak mengekstrak ulang dan menguji irisan fitur serta *zero-padding* (Bagian 3.2). Hasil pada [40], [41] sejalan dengan motivasi ini karena memperlihatkan bahwa pengklasifikasi terpusat pun merosot lintas-dataset.

Celah berikutnya terletak pada protokol penilaian. Mayoritas studi melaporkan akurasi atau F1 [14] alih-alih koefisien korelasi Matthews (MCC) yang tahan ketidakseimbangan kelas [37], mengandalkan skor gabungan yang menyembunyikan klien lemah, serta membandingkan FL hanya dengan varian FL lain atau pelatihan terpusat tanpa baseline model lokal yang dirutekan per klien. Studi ketahanan adversarial/Byzantine dan *few-shot* [6], [9], [21]–[23], [28]–[30] berada di luar cakupan makalah ini. Tabel 1 merangkum studi terkait (kinerja antar-baris tidak sebanding karena metrik dan dataset berbeda) dan menunjukkan bahwa belum ada yang menggabungkan MCC gabungan, MCC per klien/minimum, dan baseline Local-routed pada NIDS lintas-ekstraktor.

Dengan demikian, tinjauan di atas menyisakan tiga celah yang dijawab makalah ini. **Celah 1:** dampak heterogenitas distribusi dan ruang fitur yang hadir bersamaan belum dibandingkan secara terkontrol pada data intrusi (RQ3). **Celah 2:** protokol penilaian yang bergantung pada akurasi/F1 dan skor gabungan tidak memperlihatkan klien yang lemah (RQ4). **Celah 3:** perbandingan FL umumnya tidak menyertakan baseline model lokal yang dirutekan per klien, sehingga manfaat FL atas pembelajaran lokal dan terpusat sulit dinilai (RQ1 dan RQ2).

**Tabel 1.** Perbandingan studi FL-NIDS dan FL heterogen terkait.

| Studi | Metode FL | Dataset | Setelan evaluasi | Heterogenitas fitur | Metrik utama | Hasil per klien | Baseline lokal dirutekan |
|---|---|---|---|---|---|---|---|
| FLAD [14] | adaptive FedAvg | CIC-DDoS2019 | dalam-dataset; 13 & 50 klien (simulasi) | tidak ada (skema seragam) | F1, TPR | ya (TPR klien) | Tidak dilaporkan |
| Entente [11] | ACS + graph sketch | LANL, OpTC, Pivoting | graf log; cross-silo simulasi | heterogenitas graf (bukan fitur tabular) | AP, AUC, ASR | sebagian | Tidak (vs. terpusat) |
| Lavaur et al. [5] | FedAvg (demo) | dataset publik terstandar | non-IID & pembaruan berbahaya | skema seragam | akurasi/F1 | Tidak dilaporkan | Tidak dilaporkan |
| FedIn-NID [13] | seleksi klien + EMA | trafik IIoT | non-IID skala besar | skema seragam | akurasi/F1 | Tidak dilaporkan | Tidak dilaporkan |
| Sentinel [16] | dynamic KD (teacher-student) | IoTID20, 5GNIDD | dalam-dataset non-IID ekstrem | skema seragam | akurasi/F1 | personal per klien | Tidak dilaporkan |
| FedDB [17] | klasterisasi DBSCAN | CIC-DDoS2019 | dalam-dataset non-IID DDoS | skema seragam | akurasi/F1 | per klaster | Tidak dilaporkan |
| FLIC [38] | local embedding + Wasserstein | benchmark non-NIDS | personalisasi lintas-ruang fitur | ruang fitur berbeda | akurasi | ya | Tidak dilaporkan |
| Demirbaş Paray & Aydos [44] | FL + SMOTE per klien; pralatih AutoEncoder | CICIDS-2017, InSDN, 5G-NIDD | satu-domain + uji lintas-domain; pelatihan multi-domain | pergeseran domain lintas-lingkungan (penyelarasan fitur tidak diverifikasi) | Macro-F1 | tidak diverifikasi | tidak diverifikasi |
| Doriguzzi-Corin dkk. [45] | FedAvg, FedProx, SCAFFOLD, FedALA, DAFL, FedSBS, FLAD | data serangan DDoS terbaru (15 klien) | dalam-dataset non-IID; satu klien per jenis serangan | tidak ada (satu skema) | F1 | ya (F1 per klien) | sebagian (model lokal pra-agregasi pada validasi) |
| **Studi ini** | FedAvg, FedProx, FedPer | CIC2017, CIC2018, UNSW-NB15 | lintas-dataset (3 klien) | 9 bersama + 67 zero-padded | **MCC gabungan** | **ya (MCC, min, seimbang)** | **ya (Local-routed)** |

*Posisi studi ini.* Dalam karya yang kami tinjau (Tabel 1 dan [1]–[30]), kami tidak menemukan laporan yang sekaligus (i) memakai MCC pada test gabungan beberapa dataset heterogen sebagai metrik utama, (ii) melaporkan MCC per klien di sampingnya, dan (iii) menyertakan baseline model lokal yang dirutekan per klien. Untuk [44] dan [45], kami memeriksa abstrak dan teks yang dapat diakses dan tidak menemukan penggunaan MCC pada keduanya; sel yang ditandai "tidak diverifikasi" pada Tabel 1 tidak dapat kami pastikan dari teks yang kami akses. Tinjauan kami terbatas dan bukan tinjauan sistematis, sehingga ini bukan klaim bahwa celah tersebut belum pernah ditangani.

---

## 3. Methodology

### 3.1 Clients and Data

**Alasan pemilihan dataset.** Tiga dataset dipilih karena memenuhi tiga syarat. Pertama, ketiganya publik, berlabel, dan dipakai luas sebagai tolok ukur NIDS sehingga eksperimen dapat direproduksi [35], [36], [43]. Kedua, ketiganya heterogen pada beberapa sumbu sekaligus, yang menjadi inti pertanyaan penelitian: (a) *ekstraktor fitur*, yakni CIC2017 dan CIC2018 memakai CICFlowMeter dengan 76 fitur yang sama sedangkan UNSW memakai Argus dan Bro dengan 42 fitur sehingga hanya sembilan fitur yang dapat diselaraskan (Tabel 6); (b) *distribusi kelas*, dengan rasio serangan uji bersih 0.136, 0.171, dan 0.502 (Tabel 3); (c) *skema pembagian data*, yaitu split acak terstratifikasi pada CIC dan partisi resmi pada UNSW yang membawa pergeseran prior kelas; dan (d) *ukuran dan tingkat duplikasi*, dengan 47.4% aliran latih UNSW dibuang saat pembersihan dibanding sekitar 13% pada CIC (Tabel 4). Ketiga, pasangan CIC2017 dan CIC2018 memberi klien yang mirip satu sama lain sedangkan UNSW memberi klien yang berbeda, sehingga satu rancangan dapat memperlihatkan kondisi mirip dan kondisi berbeda pada klien yang sama. Pemilihan ini bukan klaim bahwa ketiganya mewakili seluruh jaringan nyata; keterbatasannya dibahas pada Bagian 6.2.

Tiga kliennya adalah CIC-IDS2017 (CIC2017) dan CSE-CIC-IDS2018 (CIC2018), keduanya diekstrak dengan CICFlowMeter dan berbagi 76 fitur, serta UNSW-NB15 (UNSW), diekstrak dengan Argus dan Bro (42 fitur) [35], [36], [43]. Hanya sembilan fitur yang menjadi kandidat padanan di ketiga skema (durasi aliran, jumlah dan volume paket maju/mundur, rata-rata ukuran paket, dan beban/load); 67 fitur CICFlowMeter lainnya hanya ada pada dua klien CIC. Jumlah fitur bersama adalah konsekuensi ekstraktor, bukan pilihan desain, dan penyelarasan nama manual kami perlakukan sebagai setup eksperimen. Tiap klien memegang hingga 100,000 aliran latih dan set uji tertahan (dibatasi 300,000 aliran). Labelnya biner: benign vs serangan. Urutan langkah praproses sesuai implementasi dirangkum pada Tabel 2, dengan rincian imputasi (Langkah 4) dibahas di bawah dan deduplikasi (Langkah 7) khusus diterapkan pada varian bersih.

**Tabel 2.** Urutan langkah praproses data per klien.

| Langkah | Operasi | CIC2017 dan CIC2018 | UNSW |
|---|---|---|---|
| 1 | Sumber | Berkas CSV mentah; nama kolom kedua rilis disamakan; label biner (benign 0) | Berkas CSV latih dan uji resmi; label biner |
| 2 | Fitur | 76 kolom yang sama pada kedua rilis; kolom metadata dibuang; nilai tak hingga dijadikan hilang | Sembilan kolom selaras (Tabel 6); nilai tak hingga dijadikan hilang |
| 3 | Batas per berkas | Berkas lebih dari 100,000 baris disubsampel, proporsional per kelas, seed 42 | Tidak perlu |
| 4 | Imputasi | Median seluruh data klien, sebelum split (tanpa label; bukan latih-saja, lihat Bagian 5.4) | Median tiap berkas terpisah (tidak ada nilai hilang) |
| 5 | Split latih/uji | Acak terstratifikasi 70/30, seed 42 | Partisi resmi |
| 6 | Batas data latih | Subsampel terstratifikasi ke 100,000 aliran latih, seed 42; batas uji 300,000 tidak tercapai | Tidak perlu (82,332 latih, 175,341 uji) |
| 7 | Deduplikasi | Duplikat persis pada semua fitur, label tidak ada dalam kunci | Sama |
| 8 | Split validasi | 10% kumpulan latih, terstratifikasi menurut kelas, seed 0, tetap untuk semua seed | Sama |
| 9 | Transformasi | Logaritma bertanda, lalu z-score dengan statistik latih klien sendiri (bagian latih saja) | Sama |
| 10 | Pelatihan | Semua metode, lima seed | Sama |

**Skenario eksperimen dan keadilan perbandingan.** Satu dataset menjadi satu klien, dan data tidak dipecah lagi di antara klien; tiap klien memiliki partisi latih, validasi, dan uji sendiri (Tabel 3). Dua skenario penggunaan dievaluasi: (A) satu detektor bersama harus melayani lalu lintas ketiga klien (MCC gabungan, Local-only, FedAvg, FedProx, Terpusat), dan (B) tiap klien hanya mendeteksi lalu lintasnya sendiri (MCC per klien, Local-routed, FedPer). Perbandingan dibuat adil dengan menyamakan arsitektur MLP, praproses, lima seed dan inisialisasi, ambang 0.5, serta anggaran pelatihan (Tabel 7), dan hanya μ FedProx dan pilihan Local-best yang memakai data validasi tanpa menyentuh data uji. Tiga ketidaksetaraan yang tetap ada dinyatakan terbuka: FedPer dan Local-routed memerlukan identitas klien saat inferensi, Terpusat melanggar privasi dan hanya acuan batas atas, dan hiperparameter tidak disetel terpisah untuk tiap metode.

Dua batas ukuran berlaku untuk klien CIC sebelum deduplikasi: berkas CSV dengan lebih dari 100,000 baris disubsampel proporsional per kelas ke 100,000 baris (seed 42), dan setelah split acak terstratifikasi 70/30, kumpulan latih dibatasi 100,000 aliran (seed 42). Seluruh sisa split menjadi set uji karena di bawah batas 300,000 aliran. UNSW berada di bawah kedua batas dan memakai partisi resmi.

Dua varian data dipakai. Varian utama adalah data *bersih*, yang dibangun per klien setelah pembatasan jumlah dengan menghapus duplikat fitur persis (hash 64-bit seluruh fitur pasca-imputasi tanpa label): pada kumpulan latih hanya kemunculan pertama dipertahankan, lalu aliran uji yang mengulang aliran uji lain atau cocok dengan aliran latih/validasi dibuang. Split validasi 10% terstratifikasi (seed 0, tetap untuk semua seed) diambil dari kumpulan latih bersih hanya untuk pemilihan hiperparameter. Varian *asli* melewati deduplikasi sebagai analisis sensitivitas. Ukuran tiap partisi tercantum pada Tabel 3.

**Tabel 3.** Klien dan pembagian data setelah pembersihan serta validasi 10%.

| Data | Klien | Latih | Val. | Uji | Rasio serangan (uji) | Porsi uji |
|---|---|---|---|---|---|---|
| Bersih | CIC-IDS2017 | 78,189 | 8,688 | 199,382 | 0.136 | 38.6% |
| Bersih | CSE-CIC-IDS2018 | 78,357 | 8,706 | 237,629 | 0.171 | 46.0% |
| Bersih | UNSW-NB15 | 38,992 | 4,333 | 79,921 | 0.502 | 15.5% |
| Asli | CIC-IDS2017 | 90,000 | 10,000 | 239,997 | 0.193 | 33.6% |
| Asli | CSE-CIC-IDS2018 | 90,000 | 10,000 | 299,997 | 0.238 | 41.9% |
| Asli | UNSW-NB15 | 74,099 | 8,233 | 175,341 | 0.681 | 24.5% |

Dalam studi ini, tiap klien merepresentasikan satu dataset NIDS publik beserta ekstraktor fiturnya (heterogenitas lintas-dataset, bukan jaringan organisasi independen). Klien CIC memakai split acak 70/30 terstratifikasi sehingga rasio serangan latih dan uji sama (0.193 pada CIC2017; 0.238 pada CIC2018), sedangkan UNSW memakai partisi resmi UNSW_NB15_training-set.csv (82,332 aliran, rasio serangan 0.551) dan UNSW_NB15_testing-set.csv (175,341 aliran, rasio serangan 0.681). Pergeseran prior kelas dan porsi uji kecil pada UNSW (15.5% dari uji gabungan bersih) membuat skor absolut antar-klien tidak sebanding langsung; karena itu perbandingan antar-metode dievaluasi di dalam tiap klien serta pada uji gabungan.

Nilai tak hingga diubah menjadi hilang lalu diimputasi dengan median fitur sebelum split pada klien CIC (tanpa memakai label uji) dan terpisah per berkas pada UNSW (tidak ada nilai hilang). Audit terhadap imputasi latih-saja menunjukkan hanya 0.002% sel CIC2017 dan 0.015–0.016% sel CIC2018 yang terdampak (Bagian 5.4). Karena median dihitung sebelum split, ia memuat aliran uji; ini menyimpang dari praktik latih-saja, meskipun tidak memakai label dan hanya memengaruhi sel yang hilang. Tabel utama tidak dihitung ulang; sebagai gantinya Bagian 5.4 melaporkan metode utama yang diulang dengan imputasi latih-saja (selisih MCC gabungan paling besar 0.0149), sehingga kami menilai efeknya kecil tetapi tetap menyatakan penyimpangan ini sebagai keterbatasan. Pembersihan membuang 12.9–13.1% aliran latih+validasi CIC dan 47.4% milik UNSW, serta 16.9%, 20.8%, dan 54.4% aliran uji masing-masing klien (Tabel 4), terutama duplikat serangan sehingga rasio serangan turun di semua klien.

**Tabel 4.** Efek pembersihan data (asli → bersih; rasio latih diestimasi pada validasi 10%).

| Klien | Latih+val aliran | Dibuang | Rasio serangan (val) | Uji aliran | Dibuang | Rasio serangan uji |
|---|---|---|---|---|---|---|
| CIC2017 | 100,000 → 86,877 | 13.1% | 0.193 → 0.134 | 239,997 → 199,382 | 16.9% | 0.193 → 0.136 |
| CIC2018 | 100,000 → 87,063 | 12.9% | 0.238 → 0.194 | 299,997 → 237,629 | 20.8% | 0.238 → 0.171 |
| UNSW | 82,332 → 43,325 | 47.4% | 0.551 → 0.354 | 175,341 → 79,921 | 54.4% | 0.681 → 0.502 |

### 3.2 Feature Tracks

Semua metode dalam satu eksperimen menerima masukan yang sama melalui tiga trek fitur (Tabel 5): F9 (9 fitur bersama), F76P (76 fitur CIC dengan nol pada 67 fitur khusus-CIC untuk UNSW ditambah indikator 1 untuk CIC dan 0 untuk UNSW), dan F76 (F76P tanpa indikator, sebagai kontrol terhadap sinyal zero-padding). Indikator bernilai 1 untuk kedua klien CIC sehingga memisahkan kelompok CIC dari UNSW tanpa mengidentifikasi CIC2017 vs. CIC2018. Model lokal UNSW menerima nol pada 67 posisi tersebut dan indikator saat latihnya ketika diuji pada klien lain.

**Keterbatasan interpretasi trek F76P dan F76.** Pola nol pada 67 posisi khusus-CIC secara implisit menandai UNSW, sehingga model global pada kedua trek ini dapat mengenali asal klien tanpa indikator eksplisit; F76 menghapus indikator tetapi tidak menghapus sinyal ini. Karena itu kenaikan kinerja pada F76P dan F76 dibandingkan F9 tidak dapat dipisahkan antara manfaat fitur CIC tambahan dan manfaat sinyal identitas dataset, dan kedua trek tidak boleh ditafsirkan sebagai bukti bahwa fitur yang lebih kaya saja menyelesaikan heterogenitas. Pemisahan kedua pengaruh itu belum kami lakukan.

**Tabel 5.** Apa yang diwakili dan diuji tiap trek fitur.

| Trek | Representasi | Pertanyaan yang diuji |
|---|---|---|
| F9 | Sembilan fitur bersama | Apakah fitur bersama cukup untuk FL? |
| F76P | 76 fitur (nol untuk UNSW pada 67 posisi khusus-CIC) ditambah indikator (1 untuk CIC, 0 untuk UNSW) | Apakah representasi yang diperluas membantu model global? |
| F76 | Sama dengan F76P tanpa indikator | Apakah perolehan bertahan bila model hanya dapat memakai pola zero-padding? |

Dari sembilan fitur inti (Tabel 6), enam merupakan padanan eksak, *duration* mengukur besaran sama dengan satuan berbeda (mikrodetik pada CIC vs. detik pada UNSW, selisih skala sekitar 10⁶× dengan median 20,761 vs. 0.0016), sedangkan src_load (byte/s dua arah vs. bit/s maju) dan dst_load (paket/s mundur vs. bit/s mundur) merupakan proksi dengan satuan/arah berbeda. Pada pipeline utama, satuan tidak dikonversi sebelum logaritma bertanda dan z-score; ablasi konversi satuan serta penghapusan dua proksi (trek F7) dibahas pada Bagian 5.4.

**Tabel 6.** Sembilan fitur bersama dan padanan satuannya (tanpa konversi satuan).

| Fitur inti | CICFlowMeter | UNSW (Argus/Bro) | Satuan CIC / UNSW | Status padanan |
|---|---|---|---|---|
| duration | Flow Duration | dur | mikrodetik / detik | besaran sama, satuan berbeda (tidak dikonversi) |
| fwd_pkts | Tot Fwd Pkts | spkts | paket / paket | eksak |
| bwd_pkts | Tot Bwd Pkts | dpkts | paket / paket | eksak |
| fwd_bytes | TotLen Fwd Pkts | sbytes | byte / byte | eksak |
| bwd_bytes | TotLen Bwd Pkts | dbytes | byte / byte | eksak |
| fwd_mean | Fwd Pkt Len Mean | smean | byte / byte | eksak |
| bwd_mean | Bwd Pkt Len Mean | dmean | byte / byte | eksak |
| src_load | Flow Byts/s | sload | byte/s dua arah / bit/s arah maju | proksi (cakupan arah dan satuan berbeda) |
| dst_load | Bwd Pkts/s | dload | paket/s / bit/s | proksi (besaran berbeda) |

### 3.3 Model, Training, and System Architecture

Semua metode memakai MLP yang sama (d→128→64→1, ReLU, keluaran sigmoid, binary cross-entropy). Pada klien k, setiap aliran x dinormalisasi secara lokal memakai statistik latih klien itu sendiri:

z = (sign(x)·log(1 + |x|) − μ_k) / σ_k, lalu ŷ = f_θ(z),

di mana hanya bobot global θ yang dipertukarkan ke server sedangkan (μ_k, σ_k) dan trafik mentah tetap di klien. Akibatnya, model global hanya bermakna bersama statistik (μ_k, σ_k) jaringan targetnya (Bagian 5.2 dan 5.5).

Optimisasi memakai Adam [34] (lr = 10⁻³, batch 256), dipilih melalui probe satu seed pada partisi sebelum pembersihan karena melampaui SGD+z-score biasa sebesar 0.11–0.37 MCC. Arsitektur, laju belajar, ukuran batch, jumlah ronde, dan ambang 0.5 ditetapkan sebelumnya; hanya μ FedProx dan pilihan Local-best yang memakai split validasi. Semua metode dijalankan pada lima seed {13, 42, 101, 202, 303} dengan inisialisasi sama per seed.

**Alasan memakai satu arsitektur.** Satu MLP kecil dipilih agar arsitektur menjadi variabel terkontrol: selisih antar-metode dan antar-trek dapat dikaitkan pada strategi pelatihan, heterogenitas, dan normalisasi, bukan pada perbedaan model. MLP sesuai untuk fitur aliran tabular, dan ukurannya kecil (sekitar 9,600 parameter pada F9, 76.8 KB) menjaga biaya komunikasi per ronde. Bahwa pelatihan terpusat dengan arsitektur yang sama mencapai 0.825 menunjukkan kapasitasnya memadai untuk data gabungan. Dampaknya bagi generalisasi hasil: temuan menggambarkan perilaku metode pada kapasitas model yang tetap dan rendah. Model yang lebih dalam atau berbeda jenis (misalnya 1D-CNN, transformer, atau pohon berboosting) dapat mengubah nilai absolut MCC dan besar jurang model global terhadap Local-routed; hal ini tidak diuji dan tidak kami klaim.

Pada tiap ronde federated sinkron (Gambar 1), klien memulai dari model global (atau lapisan bersama + lapisan pertama lokal pada FedPer), melatih 1 epoch lokal dengan Adam (momen diinisialisasi ulang tiap ronde; FedProx menambah gradien proksimal μ(w − w_g)), lalu server merata-ratakan parameter berbobot ukuran data latih. Evaluasi dilakukan setelah ronde ke-30. Kesetaraan anggaran didefinisikan sebagai kesamaan lintasan data (30 lintasan: 30 ronde × 1 epoch lokal untuk FL; 30 epoch untuk local-only dan terpusat) dan jumlah pembaruan optimizer yang hampir identik (Tabel 7), bukan kesetaraan biaya komunikasi atau waktu komputasi.

![Gambar 1](figure-fed/fig_fl_architecture.png)

*Gambar 1.* Arsitektur *horizontal cross-silo federated learning*.

**Tabel 7.** Anggaran pelatihan pada studi tiga klien. Sampel dinyatakan dalam juta aliran yang diproses selama pelatihan (jumlah aliran latih dikali jumlah epoch atau ronde); pembaruan adalah jumlah langkah optimizer Adam (batch 256) pada seluruh klien.

| Kelompok eksperimen | Praproses dan optimizer | FL (ronde × epoch lokal) | FL: sampel (juta) / pembaruan (langkah) | Local-only (epoch) | Local-only: sampel (juta) / pembaruan (langkah) | Terpusat (epoch) | Terpusat: sampel (juta) / pembaruan (langkah) |
|---|---|---|---|---|---|---|---|
| Tiga klien, data bersih (Bagian 4–5) | log bertanda + z-score lokal; Adam 10⁻³ | 30 × 1 | 5.87 / 22,980 | 30 | 5.87 / 22,980 | 30 | 5.87 / 22,920 |
| Tiga klien, data asli (Bagian 5.3) | log bertanda + z-score lokal; Adam 10⁻³ | 30 × 1 | 7.62 / 29,820 | 30 | 7.62 / 29,820 | 30 | 7.62 / 29,790 |

### 3.4 Compared Methods

Tabel 8 merangkum enam metode yang dibandingkan. Local-only melatih satu model per klien dan menerapkan satu model tersebut ke seluruh test gabungan (Local-best dipilih dari MCC gabungan validasi tertinggi; hanya menjadi baseline transfer lintas-klien). Saat model lokal klien m diuji pada klien t, data dinormalisasi memakai statistik latih klien t yang tersedia secara lokal. Local-routed menerapkan model lokal tiap klien pada trafiknya sendiri sehingga memakai identitas klien saat inferensi. FedAvg [31] dan FedProx [32] (μ ∈ {0.01, 0.1} dipilih pada validasi) merata-ratakan parameter berbobot jumlah sampel latih bersih (0.400 CIC2017, 0.401 CIC2018, 0.199 UNSW) menghasilkan satu model global yang tidak memilih parameter berdasarkan identitas klien, tetapi hanya bermakna bersama normalisasi dengan statistik klien setempat (Bagian 3.3 dan 5.2). FedPer [33] dalam bentuk aslinya membagi jaringan menjadi lapisan dasar yang dibagikan dan lapisan personalisasi lokal di bagian atas (kepala). Yang kami implementasikan adalah sebuah varian: lapisan pertama (masukan) dibuat lokal per klien, sedangkan lapisan berikutnya dibagikan dan diagregasi. Kami memilih lapisan pertama karena heterogenitas yang diteliti berada di sisi masukan (ekstraktor fitur dan statistik normalisasi); kami tidak membandingkannya dengan varian kepala-lokal, sehingga hasilnya tidak boleh dibaca sebagai hasil FedPer asli. Varian ini berfungsi sebagai pembanding personal (memerlukan identitas klien). Terpusat dilatih pada gabungan data latih sebagai acuan batas atas yang melanggar privasi.

**Tabel 8.** Klasifikasi metode yang dibandingkan. "Identitas klien saat inferensi" berarti identitas dipakai untuk memilih model atau lapisan. FedAvg dan FedProx tidak memakainya, tetapi tetap bergantung pada normalisasi dengan statistik klien setempat (Bagian 5.2).

| Metode | Kategori | Satu model global? | Identitas klien saat inferensi? | Data mentah dibagikan? |
|---|---|---|---|---|
| FedAvg | Model global federated (fokus utama) | ya | tidak | tidak |
| FedProx | Model global federated (fokus utama) | ya | tidak | tidak |
| FedPer (varian lapisan pertama lokal) | Federated personal (pembanding tambahan) | tidak (badan bersama, lapisan pertama lokal) | ya | tidak |
| Local-only (model tunggal pada semua klien) | Baseline non-federated | ya (satu model lokal) | tidak | tidak |
| Local-routed | Baseline non-federated | tidak (tiga model) | ya | tidak |
| Terpusat | Baseline non-federated (acuan; melanggar privasi) | ya | tidak | ya |

### 3.5 Metrics, Statistics, and Normalization

Metrik utama adalah MCC [37] pada ambang tetap 0.5, yang untuk matriks konfusi $C = (TP, FP, TN, FN)$ didefinisikan sebagai:

$$\mathrm{MCC}(C) = \frac{TP \cdot TN - FP \cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}}$$

Dengan $C_k$ menyatakan matriks konfusi set uji klien $k$ ($n_k$ aliran, $n_{\min} = \min_k n_k$), studi ini mengevaluasi tiga ukuran agregasi sekaligus beserta AUC gabungan dan MCC per klien:

$$\mathrm{MCC}_{\mathrm{gabungan}} = \mathrm{MCC}\!\left(\sum_{k=1}^{K} C_k\right), \quad \mathrm{MCC}_{\mathrm{seimbang}} = \mathrm{MCC}\!\left(\sum_{k=1}^{K} \frac{n_{\min}}{n_k} C_k\right), \quad \mathrm{MCC}_{\min} = \min_{k \in \{1,\dots,K\}} \mathrm{MCC}(C_k)$$

$\mathrm{MCC}_{\mathrm{gabungan}}$ mengukur kinerja keseluruhan pada lalu lintas gabungan, $\mathrm{MCC}_{\mathrm{seimbang}}$ memberi bobot setara antar-klien, dan $\mathrm{MCC}_{\min}$ mendeteksi degradasi pada klien terlemah. Setiap metode memiliki lima nilai gabungan per trek (lima seed). MCC gabungan dihitung dari penjumlahan matriks konfusi seluruh klien, sehingga bukan rata-rata MCC tiap klien. MCC minimum dan MCC seimbang dihitung per seed dari matriks konfusi seed tersebut lalu dirata-ratakan atas lima seed; simbol ± pada Tabel 9, 11, 12, dan 14 adalah setengah lebar selang kepercayaan 95% (t, df=4) atas lima nilai per-seed itu. Selisih berpasangan diuji dengan uji-t berpasangan dan selang kepercayaan t 95% (df=4). Dengan lima seed, selang kepercayaan lebar dan bergantung pada asumsi normalitas yang tidak dapat diuji pada lima nilai; seed hanya mengubah inisialisasi dan urutan batch pada partisi data yang tetap. Karena itu nilai p dan selang kepercayaan dibaca sebagai indikatif, dan selang yang memuat nol berarti tidak ada selisih yang terdeteksi, bukan bukti kesetaraan (tidak ada uji ekivalensi). Penyesuaian step-down Holm diterapkan untuk mengendalikan *familywise error rate* pada 0.05 dalam keluarga primer (24 kontras: FedAvg/FedProx vs. Local-best; FedAvg/FedProx/FedPer/Terpusat vs. Local-routed; Terpusat vs. FedAvg/FedProx di tiga trek) dan keluarga sekunder (9 kontras: FedProx vs. FedAvg, FedPer vs. FedAvg, FedPer vs. FedProx pada tiap trek; Holm dihitung terpisah atas tiga kontras di tiap trek, sedangkan pada keluarga primer Holm dihitung bersama atas seluruh 24 kontras), sedangkan 21 kontras sisanya (termasuk antar-trek RQ3) bersifat eksploratif (total 54 kontras).

Pada eksperimen utama, tiap klien menormalisasi data dengan statistik latihnya sendiri. Pada varian normalisasi bersama (Bagian 5.2), statistik fitur dihitung secara teragregasi antar-klien (jumlah sampel, jumlah, dan jumlah kuadrat; fitur khusus-CIC dari kedua klien CIC) tanpa bertukar trafik mentah, yang menambah sekitar 1.8 KB per klien sekali kirim. Untuk volume komunikasi parameter (asumsi 8 byte per parameter, tanpa kompresi/overhead), satu model berukuran 76.8 KB (F9), 146.4 KB (F76P), 145.4 KB (F76), dan 66.6 KB (bagian bersama FedPer F9); selama 30 ronde untuk tiga klien, total unggah-unduh mencapai 13.8 MB (F9), 26.4 MB (F76P), 26.2 MB (F76), dan 12.0 MB (FedPer F9), dibanding sekitar 108.9 MB bila mengirim data latih+validasi mentah ke pusat. Seluruh pipeline bersifat deterministik; penjumlahan confusion matrix dan penghitungan statistik normalisasi (z-score) dari data latih saja telah diverifikasi, dan satu-satunya langkah praproses yang dihitung sebelum split adalah imputasi median (Bagian 3.1).

---

## 4. Main Results

### 4.1 Pooled Performance (RQ1 and RQ2)

Tabel 9 melaporkan MCC gabungan pada data bersih dan asli. Satu model lokal gagal pada test gabungan: Local-best hanya mencapai 0.517 (F9), 0.356 (F76P), dan 0.331 (F76). FedAvg dan FedProx melampaui Local-best secara substansial (FedAvg − Local-best: 0.111 pada F9 dan 0.389 pada F76P), sementara FedPer dan pelatihan terpusat lebih tinggi lagi (0.820 dan 0.825 pada F9).

**Tabel 9.** MCC gabungan pada test ketiga klien (rata-rata lima seed ± setengah lebar CI 95%, t, df=4).

| Metode | Bersih F9 | Bersih F76P | Bersih F76 | Asli F9 | Asli F76P | Asli F76 |
|---|---|---|---|---|---|---|
| *Baseline non-federated* | | | | | | |
| Local-only, model CIC2017 | 0.376 ± 0.053 | 0.356 ± 0.025 | 0.331 ± 0.053 | 0.284 ± 0.037 | 0.290 ± 0.034 | 0.278 ± 0.058 |
| Local-only, model CIC2018 | 0.517 ± 0.022 | 0.305 ± 0.079 | 0.266 ± 0.032 | 0.352 ± 0.073 | 0.298 ± 0.055 | 0.291 ± 0.105 |
| Local-only, model UNSW | 0.024 ± 0.048 | 0.026 ± 0.069 | 0.013 ± 0.020 | 0.281 ± 0.138 | 0.315 ± 0.079 | 0.317 ± 0.098 |
| Local-only, model tunggal terbaik (Local-best) | 0.517 ± 0.022 | 0.356 ± 0.025 | 0.331 ± 0.053 | 0.281 ± 0.138 | 0.315 ± 0.079 | 0.317 ± 0.098 |
| Local-routed (model tiap klien) | 0.832 ± 0.005 | 0.856 ± 0.006 | 0.857 ± 0.003 | 0.864 ± 0.003 | 0.891 ± 0.005 | 0.892 ± 0.005 |
| Terpusat | 0.825 ± 0.015 | 0.850 ± 0.013 | 0.851 ± 0.014 | 0.861 ± 0.004 | 0.892 ± 0.002 | 0.894 ± 0.003 |
| *Model global federated (fokus utama)* | | | | | | |
| FedAvg | 0.628 ± 0.023 | 0.744 ± 0.017 | 0.762 ± 0.015 | 0.640 ± 0.116 | 0.786 ± 0.010 | 0.802 ± 0.015 |
| FedProx (μ dipilih di validasi) | 0.639 ± 0.010 | 0.778 ± 0.034 | 0.780 ± 0.015 | 0.756 ± 0.046 | 0.835 ± 0.015 | 0.835 ± 0.014 |
| *Federated personal (pembanding tambahan; memakai identitas klien)* | | | | | | |
| FedPer (dirutekan per node) | 0.820 ± 0.015 | 0.819 ± 0.013 | 0.818 ± 0.016 | 0.848 ± 0.008 | 0.866 ± 0.012 | 0.864 ± 0.010 |

Namun ketika tiap klien memakai modelnya sendiri (Local-routed), MCC gabungan mencapai 0.832, 0.856, dan 0.857, sebanding dengan pelatihan terpusat (selisih −0.008 pada F9 dan −0.006 pada F76P; CI 95% memuat nol, yang berarti tidak ada selisih terdeteksi dengan lima seed dan bukan bukti kesetaraan). Seluruh metode federated tetap berada di bawah Local-routed, misalnya FedAvg sebesar −0.204 (F9) dan −0.112 (F76P), serta FedProx sebesar −0.078 (F76P). Dengan demikian, model global federated hanya mengalahkan model lokal apabila satu model harus diterapkan lintas-jaringan.

**Mengapa model global tertinggal dari Local-routed.** Bukti dalam studi ini menunjuk pada prosedur federated, bukan pada kapasitas model. Pelatihan terpusat memakai MLP, praproses, dan statistik lokal yang sama, dan satu model terpusat yang tidak memakai identitas klien sebagai masukan (masukannya dinormalisasi dengan statistik tiap klien) sudah mencapai 0.825 pada F9 (setara Local-routed 0.832), sehingga satu jaringan kecil sanggup melayani ketiga distribusi bila dilatih pada data gabungan. Jurang FedAvg terhadap Terpusat (0.196 pada F9) karenanya terkait dengan proses pelatihan terdesentralisasi pada data heterogen: pembaruan lokal yang berbeda arah dirata-ratakan, dan klien UNSW hanya berbobot 0.199 pada agregasi. Pola itu konsisten dengan kerugian yang terkonsentrasi pada UNSW (Tabel 11), sedangkan FedPer, yang mempertahankan lapisan pertama lokal, memulihkan sebagian besar jurang (0.820). Regularisasi proksimal FedProx hanya memberi perbaikan kecil. Penjelasan ini tidak diuji dengan ablasi (misalnya jumlah epoch lokal atau pembobotan klien), sehingga tetap berstatus dugaan. Local-routed sebanding dengan Terpusat karena tiap jaringan dalam studi ini memiliki data berlabel cukup untuk mempelajari distribusinya sendiri (MCC dalam-klien 0.960, 0.814, dan 0.662 pada F9); manfaat pembelajaran bersama pada klien dengan data berlabel terbatas tidak diukur di sini.

Tabel 10 merangkum kontras berpasangan dalam tiga keluarga hipotesis: Primer (P, 24 kontras dengan koreksi Holm atas 24), Sekunder (S, 9 kontras dengan Holm atas 3 per trek), dan Eksploratif (E, 21 kontras tanpa koreksi, termasuk kontras antar-trek pada Tabel 13). Di antara model global federated (RQ2), FedProx memperbaiki FedAvg sebesar 0.010 (F9, p=0.354), 0.034 (F76P, p=0.091), dan 0.018 (F76, p=0.019 setelah Holm); regularisasi proksimal belum cukup menutup jurang heterogenitas, sementara terpusat tetap unggul 0.071–0.196 di atas FedAvg/FedProx. FedPer unggul 0.191 atas FedAvg pada F9, tetapi memerlukan identitas klien saat inferensi. Dari 24 kontras primer, 20 signifikan setelah Holm (pengecualian: Terpusat vs. Local-routed di tiga trek, p_adj 0.564, 0.619, dan 0.619, serta FedPer vs. Local-routed pada F9, p_adj 0.172).

**Tabel 10.** Selisih berpasangan MCC gabungan pada data bersih (mean [CI 95%]; uji-t berpasangan, df=4). Untuk kelompok P dan S, p_adj adalah nilai p terkoreksi Holm (P: 24 kontras; S: tiga kontras per trek); untuk kelompok E dilaporkan nilai p tak terkoreksi.

| Kel. | Kontras (MCC gabungan) | F9 | F76P | F76 |
|---|---|---|---|---|
| P | FedAvg - Local-best | 0.111 [0.075; 0.147] (p_adj=0.009) | 0.389 [0.373; 0.404] (p_adj<0.001) | 0.431 [0.391; 0.472] (p_adj<0.001) |
| P | FedProx - Local-best | 0.122 [0.094; 0.149] (p_adj=0.003) | 0.422 [0.382; 0.462] (p_adj<0.001) | 0.449 [0.405; 0.493] (p_adj<0.001) |
| E | FedPer - Local-best | 0.302 [0.268; 0.336] (p<0.001) | 0.463 [0.448; 0.478] (p<0.001) | 0.487 [0.449; 0.525] (p<0.001) |
| E | Terpusat - Local-best | 0.307 [0.288; 0.326] (p<0.001) | 0.495 [0.483; 0.507] (p<0.001) | 0.520 [0.469; 0.571] (p<0.001) |
| P | FedAvg - Local-routed | −0.204 [−0.231; −0.176] (p_adj<0.001) | −0.112 [−0.127; −0.097] (p_adj<0.001) | −0.095 [−0.110; −0.080] (p_adj<0.001) |
| P | FedProx - Local-routed | −0.193 [−0.206; −0.181] (p_adj<0.001) | −0.078 [−0.118; −0.039] (p_adj=0.029) | −0.077 [−0.090; −0.064] (p_adj<0.001) |
| P | FedPer - Local-routed | −0.013 [−0.025; −0.001] (p_adj=0.172) | −0.038 [−0.052; −0.023] (p_adj=0.014) | −0.039 [−0.054; −0.024] (p_adj=0.015) |
| P | Terpusat - Local-routed | −0.008 [−0.021; 0.006] (p_adj=0.564) | −0.006 [−0.020; 0.009] (p_adj=0.619) | −0.006 [−0.021; 0.009] (p_adj=0.619) |
| S | FedProx - FedAvg | 0.010 [−0.017; 0.038] (p_adj=0.354) | 0.034 [−0.009; 0.076] (p_adj=0.091) | 0.018 [0.005; 0.031] (p_adj=0.019) |
| S | FedPer - FedAvg | 0.191 [0.159; 0.223] (p_adj<0.001) | 0.074 [0.059; 0.090] (p_adj<0.001) | 0.056 [0.046; 0.065] (p_adj<0.001) |
| S | FedPer - FedProx | 0.181 [0.161; 0.200] (p_adj<0.001) | 0.041 [0.005; 0.077] (p_adj=0.069) | 0.038 [0.026; 0.049] (p_adj=0.002) |
| P | Terpusat - FedAvg | 0.196 [0.169; 0.223] (p_adj<0.001) | 0.106 [0.096; 0.117] (p_adj<0.001) | 0.089 [0.069; 0.108] (p_adj=0.003) |
| P | Terpusat - FedProx | 0.186 [0.165; 0.207] (p_adj<0.001) | 0.073 [0.037; 0.109] (p_adj=0.029) | 0.071 [0.049; 0.092] (p_adj=0.008) |
| E | Terpusat - FedPer | 0.005 [−0.015; 0.026] (p=0.532) | 0.032 [0.025; 0.039] (p<0.001) | 0.033 [0.017; 0.048] (p=0.004) |

### 4.2 Per-Client Performance (RQ4)

MCC gabungan menyembunyikan klien lemah karena klien CIC menyumbang 84.5% aliran uji bersih. Tabel 11, Tabel 12, dan Gambar 2 memperlihatkan bahwa UNSW paling dirugikan pada model global: MCC FedAvg hanya 0.256 (F9) dan 0.456 (F76P), serta FedProx 0.260 dan 0.508, dibanding 0.662 untuk model lokal UNSW sendiri. Akibatnya, MCC gabungan seimbang FedAvg turun menjadi 0.513 (F9) dan 0.662 (F76P). Pada F76P, AUC FedAvg pada UNSW tetap tinggi (0.915 vs. 0.941 lokal), tetapi pada ambang 0.5 *false negative rate*-nya mencapai 0.587 (FPR 0.034; 0.802 pada F9), menunjukkan ketidakcocokan titik operasi di samping pergeseran prior UNSW (0.354 latih vs. 0.502 uji). Pelatihan terpusat mempertahankan kinerja UNSW (0.646 pada F76P), sedangkan FedPer mencapai 0.548.

**Mengapa FedAvg dan FedProx tertinggal pada UNSW.** Data yang ada menyingkirkan satu penjelasan dan konsisten dengan beberapa lainnya. Informasi dalam fitur cukup: model lokal UNSW dari sembilan fitur saja mencapai 0.662 dan Terpusat 0.651 (F9), dan AUC FedAvg pada F76P masih 0.915, jadi urutan skor tetap baik. Kerugian muncul pada keputusan di ambang 0.5: FNR 0.587 pada F76P dan 0.802 pada F9 menunjukkan titik operasi model global tidak cocok dengan distribusi UNSW, yang prior serangannya bergeser dari 0.354 pada latih ke 0.502 pada uji. Faktor yang konsisten dengan pola ini adalah UNSW hanya berbobot 0.199 pada agregasi sehingga pembaruan CIC mendominasi (pola serupa, yaitu klien berdata kecil kurang terwakili pada agregasi berbobot ukuran data, dilaporkan pada [45]); representasi sembilan fitur yang tidak membedakan klien (UNSW 0.256 pada F9 versus 0.456 pada F76P); dan pembaruan lokal yang berbeda arah. Regularisasi proksimal FedProx hanya menaikkan UNSW sebesar 0.004 pada F9 dan 0.052 pada F76P, sehingga membatasi penyimpangan lokal saja belum cukup. Kami tidak menguji faktor-faktor ini secara terpisah (misalnya pembobotan klien atau kalibrasi ambang per klien), sehingga masing-masing tetap dugaan.

**Tabel 11.** MCC per klien pada trek F9 (data bersih, lima seed). Semua nilai adalah rata-rata lima seed ± setengah lebar CI 95% (t, df=4); Min. klien dan Gabungan seimbang dihitung per seed lalu dirata-ratakan.

| Metode | CIC2017 | CIC2018 | UNSW | Min. klien | Gabungan seimbang | Gabungan |
|---|---|---|---|---|---|---|
| *Baseline non-federated* | | | | | | |
| Local-only, model CIC2017 | 0.960 ± 0.002 | −0.031 ± 0.050 | 0.031 ± 0.051 | −0.032 ± 0.048 | 0.302 ± 0.046 | 0.376 ± 0.053 |
| Local-only, model CIC2018 | 0.342 ± 0.019 | 0.814 ± 0.004 | 0.120 ± 0.075 | 0.120 ± 0.075 | 0.415 ± 0.036 | 0.517 ± 0.022 |
| Local-only, model UNSW | 0.046 ± 0.064 | −0.248 ± 0.039 | 0.662 ± 0.016 | −0.248 ± 0.039 | 0.173 ± 0.053 | 0.024 ± 0.048 |
| Local-only, model tunggal terbaik (Local-best) | 0.342 ± 0.019 | 0.814 ± 0.004 | 0.120 ± 0.075 | 0.120 ± 0.075 | 0.415 ± 0.036 | 0.517 ± 0.022 |
| Local-routed (model tiap klien) | 0.960 ± 0.002 | 0.814 ± 0.004 | 0.662 ± 0.016 | 0.662 ± 0.016 | 0.797 ± 0.009 | 0.832 ± 0.005 |
| Terpusat | 0.955 ± 0.005 | 0.807 ± 0.005 | 0.651 ± 0.044 | 0.651 ± 0.044 | 0.788 ± 0.025 | 0.825 ± 0.015 |
| *Model global federated (fokus utama)* | | | | | | |
| FedAvg | 0.872 ± 0.047 | 0.709 ± 0.030 | 0.256 ± 0.027 | 0.256 ± 0.027 | 0.513 ± 0.019 | 0.628 ± 0.023 |
| FedProx (μ dipilih di validasi) | 0.866 ± 0.010 | 0.729 ± 0.021 | 0.260 ± 0.018 | 0.260 ± 0.018 | 0.523 ± 0.013 | 0.639 ± 0.010 |
| *Federated personal (pembanding tambahan; memakai identitas klien)* | | | | | | |
| FedPer (dirutekan per node) | 0.962 ± 0.001 | 0.799 ± 0.007 | 0.635 ± 0.044 | 0.635 ± 0.044 | 0.781 ± 0.025 | 0.820 ± 0.015 |

**Tabel 12.** MCC per klien pada trek F76P (data bersih, lima seed). Semua nilai adalah rata-rata lima seed ± setengah lebar CI 95% (t, df=4); Min. klien dan Gabungan seimbang dihitung per seed lalu dirata-ratakan.

| Metode | CIC2017 | CIC2018 | UNSW | Min. klien | Gabungan seimbang | Gabungan |
|---|---|---|---|---|---|---|
| *Baseline non-federated* | | | | | | |
| Local-only, model CIC2017 | 0.982 ± 0.002 | 0.072 ± 0.064 | −0.001 ± 0.034 | −0.001 ± 0.034 | 0.268 ± 0.025 | 0.356 ± 0.025 |
| Local-only, model CIC2018 | −0.102 ± 0.078 | 0.861 ± 0.002 | −0.013 ± 0.071 | −0.102 ± 0.078 | 0.171 ± 0.073 | 0.305 ± 0.079 |
| Local-only, model UNSW | 0.075 ± 0.120 | −0.247 ± 0.051 | 0.659 ± 0.017 | −0.247 ± 0.051 | 0.168 ± 0.064 | 0.026 ± 0.069 |
| Local-only, model tunggal terbaik (Local-best) | 0.982 ± 0.002 | 0.072 ± 0.064 | −0.001 ± 0.034 | −0.001 ± 0.034 | 0.268 ± 0.025 | 0.356 ± 0.025 |
| Local-routed (model tiap klien) | 0.982 ± 0.002 | 0.861 ± 0.002 | 0.659 ± 0.017 | 0.659 ± 0.017 | 0.811 ± 0.009 | 0.856 ± 0.006 |
| Terpusat | 0.981 ± 0.003 | 0.860 ± 0.004 | 0.646 ± 0.035 | 0.646 ± 0.035 | 0.802 ± 0.021 | 0.850 ± 0.013 |
| *Model global federated (fokus utama)* | | | | | | |
| FedAvg | 0.950 ± 0.017 | 0.778 ± 0.037 | 0.456 ± 0.042 | 0.456 ± 0.042 | 0.662 ± 0.027 | 0.744 ± 0.017 |
| FedProx (μ dipilih di validasi) | 0.942 ± 0.021 | 0.812 ± 0.056 | 0.508 ± 0.058 | 0.508 ± 0.058 | 0.708 ± 0.043 | 0.778 ± 0.034 |
| *Federated personal (pembanding tambahan; memakai identitas klien)* | | | | | | |
| FedPer (dirutekan per node) | 0.983 ± 0.001 | 0.860 ± 0.003 | 0.548 ± 0.034 | 0.548 ± 0.034 | 0.745 ± 0.022 | 0.819 ± 0.013 |

![Gambar 2](figure-fed/fig_threenode_pernode.png)

*Gambar 2.* MCC pada test masing-masing klien, data bersih (lima seed, CI 95%).

---

## 5. Analysis

### 5.1 Feature Heterogeneity (RQ3)

Tabel 13 menunjukkan bahwa representasi *zero-padded* menaikkan FedAvg sebesar 0.116 [0.082; 0.150] (F76P−F9) dan FedProx sebesar 0.139 [0.103; 0.175], sedikit membantu terpusat (0.026), dan tidak mengubah FedPer (−0.001). Menghilangkan indikator eksplisit (F76P−F76) tidak berdampak nyata (FedAvg −0.018 [−0.041; 0.005]), namun pola nol pada 67 fitur tetap secara implisit membedakan UNSW dari kelompok CIC. Karena itu, perolehan kinerja dikaitkan pada representasi zero-padded secara keseluruhan, tanpa memisahkan kontribusi fitur tambahan dari sinyal identitas implisit.

**Tabel 13.** Pengaruh trek fitur pada MCC gabungan (data bersih, mean [CI 95%]).

| Metode | F76P − F9 | F76 − F9 | F76P − F76 (indikator) |
|---|---|---|---|
| FedAvg | 0.116 [0.082; 0.150] | 0.134 [0.113; 0.155] | −0.018 [−0.041; 0.005] |
| FedProx (μ dipilih di validasi) | 0.139 [0.103; 0.175] | 0.141 [0.119; 0.163] | −0.002 [−0.026; 0.021] |
| FedPer | −0.001 [−0.023; 0.020] | −0.002 [−0.031; 0.028] | 0.000 [−0.016; 0.017] |
| Terpusat | 0.026 [0.013; 0.039] | 0.026 [0.014; 0.038] | −0.000 [−0.004; 0.003] |

### 5.2 Normalization (RQ3)

Tabel 14 membandingkan normalisasi lokal dengan statistik bersama teragregasi. Normalisasi bersama tidak mengungguli normalisasi lokal (FedAvg bersama−lokal: −0.020 [−0.082; 0.042] pada F9 dan −0.044 [−0.121; 0.034] pada F76P), serta mempertahankan jurang terhadap terpusat (0.209 vs. 0.196 pada F9). Sebaliknya, ketidakcocokan statistik latih dan uji merusak kinerja: menguji FedAvg berlatih-lokal dengan statistik bersama menurunkan MCC gabungan sebesar −0.354 [−0.395; −0.312] (F9) dan −0.179 [−0.249; −0.110] (F76P), dan arah sebaliknya turun −0.168 (F9) serta −0.115 (F76P). Klien karenanya harus memakai statistik yang konsisten dengan kondisi pelatihannya.

**Tabel 14.** Normalisasi lokal vs. bersama pada data bersih (rata-rata lima seed ± setengah lebar CI 95%, t, df=4).

| Model | F9 gabungan | F9 UNSW | F76P gabungan | F76P UNSW |
|---|---|---|---|---|
| FedAvg, dilatih dengan statistik lokal, diuji dengan statistik lokal | 0.628 ± 0.023 | 0.256 | 0.744 ± 0.017 | 0.456 |
| FedAvg, dilatih dengan statistik lokal, diuji dengan statistik bersama (tidak cocok) | 0.275 ± 0.046 | −0.014 | 0.565 ± 0.056 | −0.040 |
| FedAvg, dilatih dengan statistik bersama, diuji dengan statistik lokal (tidak cocok) | 0.441 ± 0.057 | 0.050 | 0.586 ± 0.036 | −0.068 |
| FedAvg, dilatih dengan statistik bersama, diuji dengan statistik bersama | 0.609 ± 0.076 | 0.263 | 0.701 ± 0.073 | 0.409 |
| Terpusat, dilatih dengan statistik lokal, diuji dengan statistik lokal | 0.825 ± 0.015 | 0.651 | 0.850 ± 0.013 | 0.646 |
| Terpusat, dilatih dengan statistik lokal, diuji dengan statistik bersama (tidak cocok) | 0.322 ± 0.043 | −0.059 | 0.543 ± 0.058 | −0.012 |
| Terpusat, dilatih dengan statistik bersama, diuji dengan statistik lokal (tidak cocok) | 0.354 ± 0.086 | −0.168 | 0.582 ± 0.057 | −0.108 |
| Terpusat, dilatih dengan statistik bersama, diuji dengan statistik bersama | 0.817 ± 0.010 | 0.649 | 0.840 ± 0.010 | 0.627 |

### 5.3 Sensitivity to Data Cleaning and Duplication

Pada data asli (Tabel 9), seluruh kesimpulan utama bertahan dengan skor absolut lebih tinggi karena duplikat uji; pengecualiannya adalah FedProx yang melampaui FedAvg sebesar 0.116 [0.020; 0.212] pada F9 asli karena FedAvg tidak stabil antar-seed. Audit duplikasi lintas-klien (jI_03) menunjukkan kecocokan sembilan fitur antar-klien pada data bersih hanya terjadi antara dua klien CIC (4.16% CIC2017, 3.98% CIC2018, 0% UNSW, 3.43% gabungan—semua di bawah ambang 5%), dan hampir nol pada 76 fitur (0.05% dan 0.03%), berbanding 7.80% gabungan pada data asli. Pada uji sensitivitas pelatihan ulang F9 (jI_04), membuang aliran uji yang cocok dengan latih klien lain (499,186 aliran) maupun seluruh latih termasuk klien sendiri (466,141 aliran) hanya mengubah MCC gabungan paling besar +0.016 (FedAvg: 0.628 → 0.645, di bawah batas materialitas 0.02), dengan delapan dari sembilan kontras kunci tetap kokoh (kecuali FedPer−Local-routed pada F9: CI berubah dari [−0.025; −0.001] menjadi [−0.025; 0.001]).

### 5.4 Sensitivity to Training-Only Imputation, Unit Conversion, and Proxy Features

Dua pemeriksaan sensitivitas tambahan (float32, lima seed) mengonfirmasi ketahanan hasil utama. Pertama, pada imputasi median *train-only* (jJ_01), pergeseran MCC gabungan di ketiga trek paling besar 0.0149 untuk seluruh metode federated, Local-routed, dan Terpusat (FedAvg F76P: 0.7441 → 0.7501; FedProx F76P: 0.7777 → 0.7628), tanpa mengubah penurunan UNSW (0.260–0.497). Kedua, pada penghapusan fitur proksi (src_load, dst_load) (jJ_02), selisih F7 vs. F9 dan F74P vs. F76P hanya −0.0187 sampai +0.0204 (FedAvg F74P−F76P +0.0204, CI 95% [−0.0082; 0.0490]). Konversi satuan durasi CIC ke detik (clean_u) tidak mengubah trek 76-fitur (≤ 0.0002) dan menurunkan MCC F9/F7 sebesar 0.042–0.073 karena kompresi log(1+|x|) di bawah 1 detik, namun peringkat metode dan penurunan UNSW (0.205–0.275 vs. 0.662 lokal) tetap sama.

### 5.5 Generalization to an Unseen Network (CIC-DDoS2019)

Untuk menguji generalisasi ke jaringan ke-4 yang tidak ikut pelatihan, seluruh model tunggal terlatih dievaluasi pada set uji bersih CIC-DDoS2019 [42] (59,676 aliran, rasio serangan 0.5524) tanpa pelatihan ulang, tanpa pembaruan bobot, dan tanpa label dari jaringan target. Protokol ini kami sebut evaluasi *zero-shot* dengan normalisasi domain-target tanpa label: statistik normalisasi (μ, σ) dihitung dari data jaringan target tanpa memakai labelnya, sehingga model menerima informasi distribusi (bukan label) dari jaringan yang belum pernah dilihat. Ini bukan *zero-shot* murni, dan sebagian bentuk penyelarasan skala masukan sudah ikut terjadi (Tabel 15).

**Tabel 15.** Evaluasi *zero-shot* dengan normalisasi domain-target tanpa label pada klien ke-4 tak terlihat (CIC-DDoS2019, lima seed, ambang 0.5).

| Metode | F9 MCC | F9 AUC | F76P MCC | F76P AUC | F76P Recall / FPR |
|---|---|---|---|---|---|
| Local-best | −0.388 ± 0.242 | 0.301 ± 0.127 | −0.007 ± 0.084 | 0.508 ± 0.248 | 0.030 / 0.036 |
| FedAvg | −0.415 ± 0.211 | 0.233 ± 0.085 | −0.124 ± 0.073 | 0.654 ± 0.150 | 0.012 / 0.054 |
| FedProx | −0.359 ± 0.130 | 0.172 ± 0.044 | −0.121 ± 0.077 | 0.530 ± 0.274 | 0.014 / 0.061 |
| Terpusat | −0.301 ± 0.156 | 0.340 ± 0.099 | −0.062 ± 0.052 | 0.680 ± 0.098 | 0.024 / 0.047 |

Tidak satu pun model (termasuk Terpusat) mampu melakukan transfer *zero-shot* pada ambang 0.5 ke pola refleksi DDoS baru (MCC ≤ 0 di kedua trek). Pada F76P, FedAvg (AUC 0.654) dan Terpusat (AUC 0.680) memberi sinyal peringkat lebih baik daripada Local-best (0.508), tetapi normalisasi *z-score* tanpa label pada trafik yang didominasi serangan membuat *recall* anjlok (0.012–0.024), sehingga jaringan baru tetap membutuhkan adaptasi ambang atau data latih lokal.

---

## 6. Discussion and Conclusion

### 6.1 Key Findings and Deployment Implications

Seluruh temuan berikut dibatasi pada skenario yang diuji: tiga klien dari tiga dataset publik, satu MLP kecil, data bersih, trek F9/F76P/F76, dan klien yang memiliki data berlabel cukup. Temuan ini tidak menyatakan bahwa FL selalu lebih baik atau selalu lebih buruk daripada model lokal atau terpusat.

* **Kapan FL unggul vs. model lokal (RQ1 & RQ2):** Pada skenario di mana tiap organisasi memiliki data berlabel cukup dan hanya mendeteksi trafiknya sendiri, Local-routed berkinerja sebanding dengan pelatihan terpusat (0.832–0.857 vs. 0.825–0.851) dan mengungguli model global FL (FedAvg, FedProx). Pada pengujian gabungan lintas-jaringan, FL unggul jauh atas satu model lokal yang dipaksakan ke jaringan lain (Local-only hanya 0.013–0.517), sementara uji ke jaringan ke-4 tak terlihat (CIC-DDoS2019, Bagian 5.5) menunjukkan bahwa evaluasi *zero-shot* (tanpa label dan tanpa pembaruan bobot, dengan normalisasi tanpa-label dari jaringan target) pada ambang 0.5 gagal bagi seluruh model (MCC ≤ 0), termasuk Terpusat.
* **Bias MCC gabungan dan lemahnya klien berbeda ekstraktor (RQ4):** MCC gabungan didominasi klien berukuran besar (84.5% dari CIC), sehingga menyembunyikan anjloknya klien UNSW di bawah model global (0.256–0.508 vs. 0.662 lokal). Penyebab yang konsisten dengan data adalah kombinasi perbedaan ekstraktor (9 fitur inti vs. 67 posisi nol), dua fitur *proxy*, *prior shift* pada *split* resmi UNSW, bobot agregasi kecil (~20%), dan pemakaian *threshold* tunggal 0.5 (FNR UNSW 0.587 meski AUC 0.915). Duplikasi lintas-klien tampaknya tidak menjelaskan penurunan UNSW: audit menemukan tumpang tindih di bawah ambang materialitas 5% pada data bersih dan pelatihan ulang tanpa aliran yang tumpang tindih mengubah MCC gabungan paling besar 0.016 (Bagian 5.3), tetapi duplikat hampir-sama tidak diperiksa. Oleh karena itu, evaluasi FL heterogen wajib memantau **MCC per klien** dan **MCC minimum antar-klien**, bukan MCC gabungan semata.
* **Representasi fitur, identitas klien, dan normalisasi (RQ3):** *Zero-padding* (F76P/F76) menaikkan FedAvg dan FedProx, tetapi efek fitur tambahan tidak terpisahkan dari identifikasi implisit pola nol UNSW. Sementara itu, FedPer mendekati Terpusat pada sebagian representasi fitur (selisih 0.005 pada F9, tetapi 0.032 pada F76P dan 0.033 pada F76), yang konsisten dengan pemakaian lapisan pertama lokal yang membutuhkan identitas klien saat inferensi—sebanding dengan Local-routed. Di sisi praproses, sistem yang di-deploy adalah **normalisasi spesifik-klien + model global** (Bagian 3.3); menukar statistik lokal saat latih dengan statistik bersama saat uji menjatuhkan MCC hingga −0.354 (F9). Karena itu "tanpa identitas klien" pada FedAvg dan FedProx hanya berarti tidak ada pemilihan model atau lapisan per klien.

**Panduan pemilihan pendekatan pada jaringan heterogen** (berdasarkan hasil studi ini, bukan klaim umum):
* Bila tiap organisasi hanya perlu mendeteksi lalu lintasnya sendiri dan memiliki data berlabel yang cukup, model lokal (Local-routed) sudah sebanding dengan pelatihan terpusat; keuntungan FL pada kondisi ini tidak terlihat pada MCC, dan alasan memakainya harus datang dari faktor lain yang tidak diukur di sini (misalnya data lokal terbatas atau berbagi pengetahuan serangan).
* Bila satu detektor bersama harus melayani beberapa jaringan tanpa memilih model berdasarkan identitas jaringan (tiap jaringan tetap menormalisasi trafiknya dengan statistiknya sendiri), model global FL jauh lebih baik daripada satu model lokal, tetapi tetap di bawah Local-routed dan Terpusat, dan klien dengan ekstraktor berbeda dan proporsi kecil paling dirugikan.
* Bila identitas klien tersedia saat inferensi dan sedikit personalisasi dapat diterima, FedPer mendekati Terpusat tanpa membagikan data mentah.
* Bila jaringan baru tanpa data lokal akan dilayani, tidak satu pun model yang diuji dapat dipakai langsung (MCC ≤ 0 pada CIC-DDoS2019); diperlukan adaptasi lokal atau kalibrasi ambang.

Untuk penerapan pada jaringan heterogen, implikasinya: (i) laporkan MCC per klien dan minimum selain MCC gabungan; (ii) tetapkan dan dokumentasikan cara normalisasi karena model global hanya bermakna bersama statistik klien tempat ia dilatih; dan (iii) hindari menarik kesimpulan dari satu model lokal yang dipaksakan ke jaringan lain sebagai pembanding FL.

### 6.2 Limitations and Future Work

1. **Cakupan dataset dan klien:** Studi ini hanya memakai tiga dataset publik dan tiga klien, dengan label biner (benign vs serangan) sehingga jenis serangan tidak dianalisis. Satu dataset mewakili satu klien, sehingga klien bukan organisasi independen dengan lalu lintas operasional; hasilnya belum tentu berlaku pada jumlah klien lebih banyak atau distribusi lain, dan tidak ada analisis skala klien.
2. **Arsitektur dan *split*:** Satu MLP kecil ($d{\to}128{\to}64{\to}1$) dan algoritma terpublikasi (FedAvg, FedProx, dan varian FedPer lapisan-pertama-lokal; varian kepala-lokal tidak diuji) yang dipakai; *split* CIC memakai acak 70/30 sedangkan UNSW memakai partisi resmi dengan *prior shift*. Trek F76P dan F76 membawa sinyal identitas dataset secara implisit (Bagian 3.2), sehingga manfaat fitur tambahan tidak terpisah dari sinyal itu. Tidak ada split berbasis waktu, dan hanya duplikat persis yang dideteksi (duplikat hampir-sama tidak diperiksa), sehingga kami tidak mengklaim generalisasi ke lalu lintas masa depan.
3. **Pemilihan hiperparameter:** Optimizer dan laju belajar dipilih dari probe satu seed pada partisi sebelum pembersihan yang melaporkan kinerja dalam-domain, lalu dipakai sama untuk semua metode tanpa penyetelan terpisah; ini dapat memengaruhi metode secara tidak merata.
4. **Praproses & fitur proksi:** Imputasi median pada tabel utama dihitung sebelum *split*, sehingga median memuat aliran uji ($\le 0.016\%$ sel CIC terdampak); ini menyimpang dari praktik latih-saja. Uji ulang *train-only imputation* (Bagian 5.4) menunjukkan selisih $\le 0.015$ MCC pada metode utama; penghapusan fitur proksi (F7/F74P) dan konversi satuan duration juga tidak mengubah kesimpulan.
5. **Statistik & keacakan:** Lima *seed* membatasi daya statistik: selang kepercayaan hanya menangkap keacakan pelatihan pada partisi tetap, lebar dengan df=4, dan klaim "sebanding" (misalnya Local-routed vs. Terpusat) berarti tidak ada selisih yang terdeteksi, bukan kesetaraan terbukti. Koreksi Holm diterapkan pada 24 kontras primer. Menambah seed atau memakai beberapa partisi data akan memperkuat kesimpulan; hal itu belum dilakukan.
6. **Privasi & keamanan:** Parameter model yang dipertukarkan tetap berisiko membocorkan informasi lokal; *differential privacy*, *secure aggregation*, serta serangan terhadap pembaruan model (*poisoning*, inferensi keanggotaan) dan ketahanan adversarial FL belum dievaluasi. Statistik normalisasi teragregasi (Bagian 5.2) juga belum dianalisis dari sisi kebocoran informasi.
7. **Arah riset (lanjutan):** Perluasan ke klien baru atau data berlabel terbatas (*scarce data*), metode agregasi global maupun personalisasi yang menjaga klien terlemah (termasuk kalibrasi *threshold* per klien dan pembobotan berkeadilan), serta evaluasi ketahanan adversarial pada FL heterogen.

### 6.3 Conclusion

Studi ini membandingkan pembelajaran lokal, federated, dan terpusat pada NIDS lintas-dataset heterogen tiga klien dengan MCC gabungan dan metrik per klien:
* **RQ1:** Pada skenario yang diuji, FL jauh mengungguli satu model lokal tunggal pada pengujian gabungan lintas-jaringan (Local-only), tetapi tidak mengungguli Local-routed pada klien berlabel penuh.
* **RQ2:** Di antara model global FL, FedProx hanya memberi perbaikan tipis atas FedAvg dan keduanya masih di bawah Terpusat; Varian FedPer lapisan-pertama-lokal mendekati Terpusat pada F9 (selisih 0.005, tidak terdeteksi) tetapi tertinggal 0.032 dan 0.033 pada F76P dan F76, dan membutuhkan identitas klien saat inferensi.
* **RQ3:** *Zero-padding* membantu model global tanpa terpisahkan dari sinyal identitas implisit, dan konsistensi statistik normalisasi antara latih dan uji bersifat wajib.
* **RQ4:** MCC gabungan menutupi degradasi klien minoritas/berbeda ekstraktor (UNSW), sehingga metrik per klien dan MCC minimum antar-klien harus selalu dilaporkan.

Kesimpulan ini berlaku untuk skenario yang diuji dan tidak digeneralisasi ke jumlah klien, dataset, arsitektur, atau tingkat kelangkaan data yang berbeda. Kontribusi utama makalah ini adalah protokol evaluasi terkontrol dan pemetaan *trade-off* model global vs. lokal sebagai acuan praktis *deployment* FL-NIDS. Skrip dan konfigurasi disediakan untuk reproduksibilitas.

---

## Data and Code Availability

Dataset yang dipakai bersifat publik [35], [36], [42], [43]. Skrip, notebook, konfigurasi, dan berkas hasil tersedia dari penulis dan akan dirilis di repositori publik saat publikasi.

## Declaration of Generative AI and AI-Assisted Technologies

Dalam penyusunan karya ini penulis memakai alat berbantuan AI untuk penyusunan awal kode, penyuntingan bahasa, dan penataan ulang naskah. Semua eksperimen dijalankan oleh penulis, semua angka berasal dari eksekusi tersebut, dan penulis telah meninjau serta bertanggung jawab penuh atas isinya.

---

## References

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

[31] B. McMahan, E. Moore, D. Ramage, S. Hampson, and B. A. y Arcas, "Communication-Efficient Learning of Deep Networks from Decentralized Data," in Proc. 20th Int. Conf. Artificial Intelligence and Statistics (AISTATS), PMLR vol. 54, 2017, pp. 1273–1282.

[32] T. Li, A. K. Sahu, M. Zaheer, M. Sanjabi, A. Talwalkar, and V. Smith, "Federated Optimization in Heterogeneous Networks," in Proc. Machine Learning and Systems (MLSys), vol. 2, 2020, pp. 429–450.

[33] M. G. Arivazhagan, V. Aggarwal, A. K. Singh, and S. Choudhary, "Federated Learning with Personalization Layers," arXiv:1912.00818, 2019, doi: 10.48550/arXiv.1912.00818.

[34] D. P. Kingma and J. Ba, "Adam: A Method for Stochastic Optimization," in Proc. Int. Conf. Learning Representations (ICLR), 2015, arXiv:1412.6980.

[35] I. Sharafaldin, A. H. Lashkari, and A. A. Ghorbani, "Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization," in Proc. Int. Conf. Information Systems Security and Privacy (ICISSP), 2018, pp. 108–116.

[36] N. Moustafa and J. Slay, "UNSW-NB15: A comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set)," in Proc. Military Communications and Information Systems Conf. (MilCIS), 2015, pp. 1–6, doi: 10.1109/MilCIS.2015.7348942.

[37] D. Chicco and G. Jurman, "The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation," BMC Genomics, vol. 21, art. no. 6, 2020, doi: 10.1186/s12864-019-6413-7.

[38] A. Rakotomamonjy, M. Vono, H. J. Medina Ruiz, and L. Ralaivola, "Personalised Federated Learning On Heterogeneous Feature Spaces," arXiv:2301.11447, 2023, doi: 10.48550/arXiv.2301.11447.

[39] M. Sarhan, S. Layeghy, and M. Portmann, "Towards a Standard Feature Set for Network Intrusion Detection System Datasets," Mobile Networks and Applications, vol. 27, no. 1, pp. 357–370, 2022, doi: 10.1007/s11036-021-01843-0.

[40] L. D'Hooge, T. Wauters, B. Volckaert, and F. De Turck, "Inter-dataset generalization strength of supervised machine learning methods for intrusion detection," Journal of Information Security and Applications, vol. 54, art. no. 102564, 2020, doi: 10.1016/j.jisa.2020.102564.

[41] M. Cantone, C. Marrocco, and A. Bria, "Machine Learning in Network Intrusion Detection: A Cross-Dataset Generalization Study," IEEE Access, vol. 12, pp. 144489–144508, 2024, doi: 10.1109/access.2024.3472907.

[42] I. Sharafaldin, A. H. Lashkari, S. Hakak, and A. A. Ghorbani, "Developing Realistic Distributed Denial of Service (DDoS) Attack Dataset and Taxonomy," in Proc. 2019 Int. Carnahan Conf. Security Technology (ICCST), 2019, pp. 1–8, doi: 10.1109/ccst.2019.8888419.

[43] Communications Security Establishment and Canadian Institute for Cybersecurity, "A Realistic Cyber Defense Dataset (CSE-CIC-IDS2018)," Registry of Open Data on AWS. [Online]. Available: https://registry.opendata.aws/cse-cic-ids2018/. Dataset description: [35].

[44] A. Demirbaş Paray and M. Aydos, "Federated Learning for Intrusion Detection Under Class Imbalance: A Multi-Domain Ablation Study with Per-Client SMOTE," Applied Sciences, vol. 16, no. 2, art. no. 801, 2026, doi: 10.3390/app16020801.

[45] R. Doriguzzi-Corin, S. Cretti, P. Sabel, and S. Ranise, "Federated Learning in the Wild: A Comparative Study for Cybersecurity under Non-IID and Unbalanced Settings," arXiv:2509.17836, 2025, doi: 10.48550/arXiv.2509.17836.
