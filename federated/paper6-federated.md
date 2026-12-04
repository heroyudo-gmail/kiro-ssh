# Federated Learning Lintas-Dataset untuk Deteksi Intrusi Jaringan: Evaluasi Model Global dan Lokal pada Klien Heterogen

*(Judul versi Inggris: Cross-Dataset Federated Learning for Network Intrusion Detection: Evaluating Global and Local Models across Heterogeneous Clients)*

**Penulis:** Hero Yudo Martono, Iwan Syarif, Ferry Astika Saputra
**Afiliasi:** Politeknik Elektronika Negeri Surabaya (PENS), Surabaya, Indonesia — hero@pens.ac.id, iwanarif@pens.ac.id, ferryas@pens.ac.id

> **Catatan versi.** Naskah kerja berbahasa Indonesia versi lengkap (tiga klien, MCC gabungan sebagai metrik utama), termasuk Lampiran A dan B yang menjadi materi suplemen. Versi Inggris ringkas (sekitar 12 halaman) yang akan dikirim ada di `paper6-federated.tex`; `.txt` masih versi lama. Angka tiga klien dari `journal_out/threenode*`. Angka memakai titik desimal. Naskah ini tidak memakai SFM.

---

## Abstrak

Federated learning (FL) memungkinkan organisasi melatih sistem deteksi intrusi jaringan (NIDS) bersama tanpa membagikan lalu lintas mentah, tetapi hasil yang dilaporkan sulit dibandingkan karena studi berbeda dalam dataset, protokol, dan baseline lokal. Studi evaluasi ini tidak mengusulkan algoritma FL baru. Ia menanyakan kapan FL bermanfaat bagi NIDS lintas-dataset dan kapan model lokal lebih baik, untuk kasus satu model yang harus melayani beberapa jaringan heterogen. Kami membangun tiga klien dari CIC-IDS2017, CSE-CIC-IDS2018, dan UNSW-NB15, yang hanya berbagi sembilan fitur selaras, dan memakai koefisien korelasi Matthews (MCC) pada test gabungan sebagai metrik utama, dengan MCC per klien, seimbang, dan klien terendah di sampingnya. Model local-only, FedAvg, FedProx, FedPer, dan pelatihan terpusat memakai multilayer perceptron yang sama, anggaran pelatihan sepadan, data tanpa duplikat, dan lima seed. Pertama, FL jelas lebih baik daripada satu model lokal yang diterapkan pada semua jaringan (MCC gabungan sampai 0.78 dibanding paling tinggi 0.52). Kedua, FedAvg dan FedProx berbeda kecil, dan FedPer mendekati pelatihan terpusat tetapi membutuhkan identitas klien saat inferensi; bila identitas tersedia, model lokal tiap klien berkinerja sebanding dengan pelatihan terpusat (tidak ada perbedaan signifikan) dan di atas model global federated. Ketiga, model global tidak melayani semua jaringan secara merata: klien UNSW hanya mencapai 0.26 sampai 0.51 MCC pada FedAvg dan FedProx, dibanding 0.66 untuk model lokalnya sendiri, walaupun MCC gabungan tampak baik. Zero-padding fitur khusus klien membantu model global, tetapi perolehannya tidak dapat dipisahkan dari pengenalan klien implisit. Keterbatasan mencakup imputasi median yang memakai baris uji pada klien CIC, dan tidak adanya uji generalisasi ke jaringan baru.

**Kata kunci:** federated learning; deteksi intrusi jaringan; generalisasi lintas-dataset; evaluasi gabungan; koefisien korelasi Matthews; heterogenitas fitur; normalisasi.

---

## 1. Pendahuluan

Sistem deteksi intrusi jaringan (NIDS) berbasis pembelajaran mesin merupakan komponen inti pertahanan siber, namun model yang akurat membutuhkan data lalu lintas yang besar dan representatif, yang jarang boleh dibagikan antar-organisasi karena alasan privasi dan kepatuhan. Federated learning (FL) menawarkan jalan keluar: setiap klien melatih model pada datanya sendiri dan hanya mempertukarkan pembaruan model, sehingga lalu lintas mentah tidak pernah meninggalkan pemiliknya [1]. FL untuk NIDS berkembang pesat dan telah dirangkum oleh beberapa survei dan taksonomi [1], [2], [3], [4].

Kinerja FL-NIDS yang dilaporkan sulit dibandingkan antar-makalah karena studi berbeda dalam dataset, model, strategi agregasi, dan protokol evaluasi. Dua pilihan evaluasi sangat memengaruhi kesimpulan. Pertama, di mana model diuji: pada test tiap klien sendiri, di mana model lokal diperkirakan kuat, atau pada test gabungan semua klien, yaitu situasi yang harus dilayani satu detektor bersama. Kedua, baseline mana yang disertakan: model lokal yang dipakai pada lalu lintas jaringan yang belum pernah dilihatnya runtuh, tetapi begitulah cara model lokal tidak akan dipakai. FL lintas-dataset juga dikenal rentan terhadap heterogenitas data: FedAvg menurun ketika distribusi antar-klien menyimpang [4], dan distribusi yang sangat heterogen dapat menghalangi federasi mencapai model global yang sesuai [5] (heterogenitas di sini berbentuk dua: distribusi data, dengan rasio serangan uji 0.136 sampai 0.502, dan ruang fitur, dengan ekstraktor berbeda yang hanya berbagi sembilan fitur, sehingga studi ini lebih dari benchmark non-IID), dan klien dengan ekstraktor aliran berbeda hanya berbagi sebagian ruang fitur.

Makalah ini mempelajari satu pertanyaan: *strategi federated mana yang memberi kinerja deteksi terbaik pada data uji gabungan tiga jaringan heterogen, dan bagaimana ia dibandingkan dengan pembelajaran lokal dan terpusat?* Kami menjawabnya dengan tiga klien, CIC-IDS2017, CSE-CIC-IDS2018, dan UNSW-NB15, dan menjadikan test gabungan sebagai target evaluasi utama. Pertanyaan penelitian:

- **RQ1.** Bagaimana kinerja FL dibandingkan model lokal yang dilatih sendiri-sendiri pada data uji gabungan ketiga klien?
- **RQ2.** Di antara model global federated (FedAvg, FedProx), strategi mana yang terbaik pada kinerja gabungan dan seberapa jauh dari pelatihan terpusat; dan apa yang ditambahkan personalisasi (FedPer) sebagai pembanding?
- **RQ3.** Bagaimana heterogenitas ruang fitur dan normalisasi spesifik-klien memengaruhi model global?
- **RQ4.** Apakah kinerja gabungan menyembunyikan klien yang lemah?

Kami *tidak* mengusulkan algoritma FL baru maupun metode pemetaan fitur; penyelarasan fitur adalah irisan nama kolom, diperlakukan sebagai setup eksperimen. Singkatnya, studi ini menanyakan kapan FL bermanfaat bagi NIDS lintas-dataset dan kapan model lokal lebih baik. Kebaruannya terletak pada protokol evaluasi dan analisis trade-off antara model global dan model lokal, bukan pada algoritma pembelajaran: kami mengevaluasi metode FL standar pada NIDS lintas-dataset heterogen dengan MCC gabungan sebagai target, melaporkan hasil per klien untuk memperlihatkan klien yang lemah, dan menyertakan baseline lokal yang dirutekan per klien, yang setahu kami jarang dilaporkan dalam studi FL-NIDS dan mengubah kesimpulan tentang manfaat federasi.

Pesan utama makalah ini ada tiga. (1) Agregasi federated meningkatkan kinerja dibandingkan satu model lokal yang dipaksa mendeteksi lalu lintas semua jaringan. (2) Personalisasi dan pemilihan strategi agregasi sangat memengaruhi MCC gabungan, tetapi metode terbaik dapat membutuhkan identitas klien, dan dengan identitas itu model lokal yang dirutekan per klien sudah sebanding dengan pelatihan terpusat (tidak ada perbedaan signifikan). (3) Satu model global belum tentu memberi kinerja merata pada jaringan heterogen, bahkan ketika MCC gabungan tampak baik.

Tiga kontribusi utama kami: (1) evaluasi FL-NIDS lintas-dataset tiga klien dengan MCC gabungan, dihitung dari jumlah confusion matrix semua klien, sebagai metrik utama; (2) MCC per klien, seimbang, dan minimum, yang menunjukkan bahwa hasil gabungan yang baik dapat menyembunyikan klien yang lemah; dan (3) baseline lokal yang dirutekan per klien (Local-routed), yang pada setelan kami berkinerja di atas model global federated dan sebanding dengan pelatihan terpusat, dan mengubah kesimpulan tentang manfaat federasi. Analisis pendukung mencakup anggaran pelatihan sepadan, seleksi μ dan baseline lokal berbasis validasi (praproses dan optimizer ditetapkan lebih dulu dengan probe satu seed, lihat Keterbatasan), data tanpa duplikat, lima seed, trek fitur dan normalisasi, audit duplikat lintas-klien, analisis sensitivitas, analisis dua klien (Lampiran A dan B), dan skrip yang dapat direproduksi. Zero-padding adalah pilihan representasi, bukan kontribusi, dan kami tidak mengklaim bahwa ia menyelesaikan heterogenitas fitur. Sisa makalah membahas karya terkait (Bagian 2), metodologi (Bagian 3), hasil utama (Bagian 4), analisis heterogenitas fitur, normalisasi, dan pembersihan data (Bagian 5), diskusi dan keterbatasan (Bagian 6), serta kesimpulan (Bagian 7); analisis dua klien pada setelan kuat ada di Lampiran A, dan setelan baseline serta pengujian adversarial di Lampiran B (materi suplemen).

---

## 2. Karya Terkait

Federated learning diusulkan untuk melatih satu model bersama tanpa memindahkan data mentah ke satu pusat [31]. Hal ini menarik bagi deteksi intrusi, karena lalu lintas jaringan bersifat sensitif dan organisasi enggan membaginya. Berbagai survei mengulas detektor berbasis FL tersebut [1], [2], [3], [4], dan FL horizontal cross-silo, di mana sejumlah kecil organisasi melatih bersama, adalah setelan yang paling sering dipelajari [1], [11].

Sebagian besar karya memperbaiki cara model klien digabungkan. FedAvg, yang merata-ratakan model klien dengan bobot ukuran data, adalah baseline yang lazim [31], dan FedProx menambah suku proksimal yang membatasi penyimpangan klien ketika data lokal berbeda [32]. Varian khusus deteksi menyempurnakan agregasi atau pembobotan klien [11], [12], [13], [14], [15]. Pada dua studi di antaranya yang evaluasinya dapat kami periksa, klien disimulasikan dari satu sumber: FLAD membagi CIC-DDoS2019 menurut jenis serangan menjadi 13 dan 50 klien [14], dan Entente membangun klien dari data graf log yang berbagi satu skema [11]. Pada setelan seperti itu semua klien berada dalam ruang fitur yang sama, dan heterogenitasnya berasal dari serangan apa yang dilihat klien, bukan dari cara lalu lintasnya direkam. Kami tidak memeriksa setelan evaluasi varian lain dan tidak menggeneralisasi di luar kedua studi ini.

Organisasi nyata berbeda dalam kedua hal itu. Mereka menangkap lalu lintas dengan alat berbeda dan mengekstrak fitur berbeda, dan studi pada pengklasifikasi konvensional menunjukkan bahwa model yang akurat pada satu dataset menurun tajam pada dataset lain [40], [41]. Set fitur NetFlow standar telah diusulkan agar dataset dapat dibandingkan pada landasan yang sama [39]. Untuk FL, Lavaur dkk. mengilustrasikan dengan dataset publik terstandar bahwa distribusi data yang sangat heterogen dapat menghalangi federasi mencapai model global yang sesuai [5]. Hal ini memunculkan pertanyaan praktis yang tidak dijawab oleh metode agregasi saja: ketika klien heterogen, apakah model federated tetap melayani setiap peserta, dan apakah sebagian peserta justru lebih baik melatih sendiri?

Dua jenis heterogenitas perlu dibedakan. *Heterogenitas distribusi* berarti klien berbagi ruang fitur tetapi berbeda dalam proporsi label, campuran serangan, atau perilaku lalu lintas. Personalisasi menanganinya dengan menjaga sebagian model tetap di klien: FedPer menjaga lapisan pertama tetap lokal dan merata-ratakan sisanya [33], dan studi deteksi memakai personalisasi atau klasterisasi [16], [17], penyelarasan perilaku lintas-domain [18], desain hierarkis [19], dan perbandingan data IID dan non-IID [20]. *Heterogenitas ruang fitur* berarti himpunan fitur klien sendiri berbeda, misalnya karena alat perekam lalu lintas berbeda. Sebagian besar metode di atas mengasumsikan satu skema bersama, dan Rakotomamonjy dkk. melonggarkannya dengan memetakan fitur tiap klien ke ruang bersama memakai embedding lokal [38]. Klien kami menunjukkan keduanya sekaligus: mereka berbeda dalam prevalensi kelas (rasio serangan uji 0.136 sampai 0.502) dan dalam ekstraktor, dengan hanya sembilan fitur bersama. Pembedaan ini menjelaskan tiga trek fitur (Bagian 3.2). Trek F9 hanya memakai sembilan fitur bersama, sehingga ruang fitur disamakan dengan membuang informasi, dan yang tersisa adalah heterogenitas distribusi, ditambah ketidaksesuaian satuan dan proksi pada fitur bersama. Trek F76P dan F76 mempertahankan 67 fitur khusus-CIC dan men-zero-pad-nya untuk UNSW, sehingga heterogenitas ruang fitur tetap berada di dalam model; F76P menambah indikator klien dan F76 tidak, untuk melihat apakah perolehan berasal dari fitur tambahan atau dari pengenalan klien. Penyelarasan ini kami perlakukan sebagai setup eksperimen, bukan kontribusi, dan kami tidak mengekstrak ulang aliran, sehingga FL dipelajari pada skema aslinya. Studi ini karenanya bukan benchmark non-IID biasa: ia memvariasikan ruang fitur selain distribusi data.

Celah kedua ada pada cara hasil dinilai. Studi umumnya melaporkan akurasi, F1, atau detection rate, misalnya F1 dan TPR pada [14]. Koefisien korelasi Matthews (MCC) adalah satu skor yang tetap informatif pada ketidakseimbangan kelas [37], yang penting karena rasio serangan antar-dataset sangat berbeda. Skor yang digabung dari beberapa klien juga didominasi klien terbesar, sehingga klien yang lemah dapat tersembunyi kecuali hasil per klien dilaporkan di sampingnya. Terakhir, model federated hanya sepadan dengan biayanya jika ia mengalahkan alternatif di mana tiap organisasi melatih dengan datanya sendiri. Pada studi yang dapat kami verifikasi, baseline-nya adalah metode FL lain atau model terpusat [14], [11], dan kami tidak menemukan baseline di mana tiap klien memakai model lokalnya sendiri. Tinjauan kami tidak sistematis, sehingga ini tidak berarti baseline semacam itu belum pernah dilaporkan.

*Ketahanan adversarial dan Byzantine/poisoning.* Adversarial training adalah pertahanan evasion yang paling banyak diusulkan: Ennaji dkk. [21] dan SFAT [6] menargetkan robustness di bawah heterogenitas, dan HADA [22] melaporkan akurasi di bawah FGSM/PGD. Pertahanan Byzantine menolak pembaruan berbahaya (FedSecIoT [23], Saha dkk. [7], FORT-IDS [24]); GADoT [25] memakai GAN untuk contoh adversarial. Benchmark dan tinjauan memetakan bidang ini [26], [8], [27]. Pendekatan few-shot dan meta-learning [10], [28], [9], [29], [30] menangani label yang langka dan transfer lintas-domain.

Ringkasnya, karya yang ada memberi kita metode agregasi yang kuat dan bukti bahwa heterogenitas merugikan, tetapi sedikit bukti terkontrol tentang bagaimana pembelajaran federated, lokal, dan terpusat dibandingkan ketika klien berasal dari dataset berbeda, dinilai dengan metrik gabungan bersama hasil per klien. Studi ini menyediakan perbandingan tersebut.

Tabel 1 membandingkan studi yang detailnya dapat kami periksa, menurut metode FL, dataset, jumlah klien, setelan evaluasi, penanganan heterogenitas fitur, metrik utama, pelaporan per klien, dan pemakaian baseline lokal yang dirutekan; studi yang detailnya tidak dapat kami verifikasi dikutip di teks tetapi tidak dimasukkan ke tabel. Kinerja yang dilaporkan tiap karya tidak dapat dibandingkan antar-baris karena metrik dan dataset berbeda, dan itulah yang memotivasi studi terkontrol ini.

**Tabel 1.** Perbandingan dengan studi FL-NIDS yang detailnya sudah diperiksa. Hasil tidak dapat dibandingkan antar-baris karena metrik dan dataset berbeda. "Tidak dilaporkan": tidak ditemukan pada makalah yang dikutip; "n.v.": belum kami verifikasi (untuk Lavaur et al. hanya abstrak yang dapat kami akses). Studi yang detailnya tidak dapat diverifikasi (FedAGRU [12], HADA [22], FedSecIoT [23], Hu et al. [9], Ensemble+XAI [30]) tetap dikutip di teks tetapi tidak dimasukkan ke tabel.

| Studi | Metode FL | Dataset | Klien | Setelan evaluasi | Heterogenitas fitur | Metrik utama | Hasil per klien | Baseline lokal dirutekan |
|---|---|---|---|---|---|---|---|---|
| FLAD [14] | adaptive FedAvg | CIC-DDoS2019 | 13 dan 50 (simulasi) | dalam-dataset; satu atau beberapa jenis serangan per klien | tidak ada (fitur tingkat paket sama) | F1, TPR | TPR pada test klien | Tidak dilaporkan |
| Entente [11] | adaptive contribution scaling + graph sketch | LANL, OpTC, Pivoting | simulasi, bervariasi | IDS berbasis graf; skema log sama, graf heterogen | Tidak berlaku | AP, AUC | n.v. | Tidak dilaporkan (dibandingkan dengan terpusat non-FL) |
| Lavaur et al. [5] | n.v. (demonstrasi dengan alat otomasi) | dataset publik terstandar (tidak disebut di abstrak) | n.v. | distribusi data heterogen; skenario pembaruan berbahaya | n.v. | n.v. | n.v. | n.v. |
| Studi ini | FedAvg, FedProx, FedPer | CIC-IDS2017, CSE-CIC-IDS2018, UNSW-NB15 | 3 (satu dataset per klien) | lintas-dataset; split acak (CIC) dan resmi (UNSW) | 9 bersama + 67 khusus klien (zero-padded) | MCC gabungan | ya (MCC, minimum, seimbang) | ya |

*Posisi studi ini.* Dalam karya yang kami tinjau (Tabel 1 dan [1]–[30]), kami tidak menemukan laporan yang sekaligus (i) memakai MCC pada test gabungan beberapa dataset heterogen sebagai metrik utama, (ii) melaporkan MCC per klien di sampingnya, dan (iii) menyertakan baseline model lokal yang dirutekan per klien. Tinjauan kami terbatas dan bukan tinjauan sistematis, sehingga ini bukan klaim bahwa celah tersebut belum pernah ditangani.

---

## 3. Metodologi

### 3.1 Klien dan Data

Tiga kliennya adalah CIC-IDS2017 (CIC2017) dan CSE-CIC-IDS2018 (CIC2018), keduanya diekstrak dengan CICFlowMeter dan berbagi 76 fitur, serta UNSW-NB15 (UNSW), diekstrak dengan Argus dan Bro (42 fitur) [35], [36]. Hanya sembilan fitur yang menjadi kandidat padanan di ketiga skema (durasi aliran, jumlah dan volume paket maju/mundur, rata-rata ukuran paket, dan beban/load); 67 fitur CICFlowMeter lainnya hanya ada pada dua klien CIC. Jumlah fitur bersama adalah konsekuensi ekstraktor, bukan pilihan desain, dan penyelarasan nama manual kami perlakukan sebagai setup eksperimen. Tiap klien memegang hingga 100,000 aliran latih dan set uji tertahan (dibatasi 300,000 aliran). Labelnya biner: benign vs serangan. Urutan semua langkah praproses sesuai implementasi diberikan pada Tabel 1b.

**Tabel 1b.** Urutan praproses sesuai implementasi, per klien. Langkah 4 bukan urutan ketat berbasis data latih saja (lihat Imputasi); langkah 7 hanya untuk varian bersih.

| Langkah | Operasi | CIC2017 dan CIC2018 | UNSW |
|---|---|---|---|
| 1 | Sumber | Berkas CSV mentah; nama kolom kedua rilis disamakan; label biner (benign 0) | Berkas CSV latih dan uji resmi; label biner |
| 2 | Fitur | 76 kolom yang sama pada kedua rilis; kolom metadata dibuang; nilai tak hingga dijadikan hilang | Sembilan kolom selaras (Tabel 3); nilai tak hingga dijadikan hilang |
| 3 | Batas per berkas | Berkas lebih dari 100,000 baris disubsampel, proporsional per kelas, seed 42 | Tidak perlu |
| 4 | Imputasi | Median seluruh data klien, sebelum split | Median tiap berkas terpisah (tidak ada nilai hilang) |
| 5 | Split latih/uji | Acak terstratifikasi 70/30, seed 42 | Partisi resmi |
| 6 | Batas data latih | Subsampel terstratifikasi ke 100,000 aliran latih, seed 42; batas uji 300,000 tidak tercapai | Tidak perlu (82,332 latih, 175,341 uji) |
| 7 | Deduplikasi | Duplikat persis pada semua fitur, label tidak ada dalam kunci | Sama |
| 8 | Split validasi | 10% kumpulan latih, terstratifikasi menurut kelas, seed 0, tetap untuk semua seed | Sama |
| 9 | Transformasi | Logaritma bertanda, lalu z-score dengan statistik latih klien sendiri (bagian latih saja) | Sama |
| 10 | Pelatihan | Semua metode, lima seed | Sama |

**Pengambilan sampel.** Dua batas berlaku untuk klien CIC. Pertama, berkas CSV dengan lebih dari 100,000 baris disubsampel ke 100,000 baris, dengan mengambil dari tiap kelas secara proporsional terhadap porsinya pada berkas itu (seed 42), sehingga komposisi kelas tiap berkas terjaga. Kedua, setelah split 70/30, kumpulan latih yang lebih dari 100,000 aliran disubsampel ke 100,000 aliran, terstratifikasi menurut kelas (seed 42); ini berlaku untuk kedua klien CIC. Set uji mempertahankan semua aliran yang tersisa, karena tidak ada yang melebihi batas uji 300,000 aliran (batas acak dengan seed tetap). Kedua batas bekerja sebelum deduplikasi, sehingga set latih bersih lebih kecil dari 100,000 aliran. UNSW berada di bawah kedua batas dan dipakai seperti dirilis.

Dua varian data dipakai. Varian *bersih*, yang utama, dibangun per klien setelah pembatasan jumlah, dalam empat langkah. (i) Dua aliran adalah duplikat persis bila semua nilai fitur klien itu identik (hash 64-bit dari baris fitur setelah imputasi; 76 fitur untuk CIC, 9 untuk UNSW); label bukan bagian dari kunci. (ii) Pada kumpulan latih hanya kemunculan pertama tiap baris fitur yang berbeda dipertahankan, menurut urutan berkas partisi. (iii) Dari data uji dibuang setiap aliran yang mengulang aliran uji sebelumnya atau yang fiturnya sama dengan aliran mana pun di kumpulan latih. (iv) Split validasi, 10% kumpulan latih yang sudah bebas duplikat dan terstratifikasi menurut kelas dengan seed tetap, diambil sesudahnya, sehingga aliran validasi berbeda satu sama lain dan dari aliran latih yang tersisa, dan data uji diperiksa terhadap latih ditambah validasi. Karena label bukan bagian kunci, dua aliran dengan fitur identik tetapi label berbeda dihitung sebagai duplikat: yang kemudian dibuang dari data latih, dan aliran uji dibuang walaupun labelnya berbeda dari aliran latih yang cocok. Konflik label semacam itu tidak kami hitung. Varian *asli* melewati langkah (i) sampai (iii) dan mempertahankan split seperti dirilis dan dilaporkan sebagai analisis sensitivitas; split validasinya diambil dengan cara yang sama. Split validasi tetap untuk semua seed dan hanya dipakai untuk memilih hiperparameter. Tabel 2 memberi ukurannya. Klien UNSW punya set uji terkecil dan rasio serangan yang sangat berbeda, sehingga porsinya pada test gabungan kecil.

**Tabel 2.** Klien dan pembagian data. Ukuran latih dan validasi sesudah pembersihan (varian bersih) dan pemisahan validasi 10%; "porsi" adalah bagian klien itu dari test gabungan.

| Data | Klien | Latih | Val. | Uji | Rasio serangan (uji) | Porsi uji |
|---|---|---|---|---|---|---|
| Bersih | CIC-IDS2017 | 78,189 | 8,688 | 199,382 | 0.136 | 38.6% |
| Bersih | CSE-CIC-IDS2018 | 78,357 | 8,706 | 237,629 | 0.171 | 46.0% |
| Bersih | UNSW-NB15 | 38,992 | 4,333 | 79,921 | 0.502 | 15.5% |
| Asli | CIC-IDS2017 | 90,000 | 10,000 | 239,997 | 0.193 | 33.6% |
| Asli | CSE-CIC-IDS2018 | 90,000 | 10,000 | 299,997 | 0.238 | 41.9% |
| Asli | UNSW-NB15 | 74,099 | 8,233 | 175,341 | 0.681 | 24.5% |

**Makna klien.** Dalam studi ini tiap klien diwakili oleh satu dataset NIDS publik beserta lingkungan ekstraksi fiturnya. Klien eksperimen karenanya meniru heterogenitas lintas-dataset dan bukan jaringan organisasi independen yang menjalankan sistem FL; dataset publik tidak menggambarkan kondisi operasional organisasi nyata.

**Asal dan pembagian data.** Klien CIC dibangun dari berkas CSV CICFlowMeter asli (nama kolom rilis 2017 dan 2018 disamakan), dengan label biner, imputasi median untuk nilai tak hingga atau hilang (lihat catatan imputasi di bawah), dan pemisahan acak 70/30 terstratifikasi per klien, sehingga rasio serangan latih dan uji sama (0.193 untuk CIC2017 dan 0.238 untuk CIC2018). Latih dibatasi 100,000 aliran per klien. Klien UNSW memakai partisi resmi sebagaimana dirilis: berkas `UNSW_NB15_training-set.csv` (82,332 aliran, rasio serangan 0.551) sebagai latih dan `UNSW_NB15_testing-set.csv` (175,341 aliran, rasio serangan 0.681) sebagai uji. Karena itu UNSW, berbeda dari klien CIC, mengalami pergeseran prior kelas antara latih dan uji dan set uji-nya lebih dari dua kali ukuran set latih. Ini dapat ikut menjelaskan mengapa MCC UNSW lebih rendah pada semua metode (termasuk model lokalnya sendiri); kami tidak menguji penjelasan ini. Kedua jenis split memengaruhi tafsiran hasil. Split acak terstratifikasi memberi klien CIC data latih dan uji dari distribusi yang sama, yang cenderung menghasilkan skor uji tinggi dan optimistis, sedangkan split resmi UNSW membuat test UNSW lebih sulit bagi semua metode. Perbandingan antar-metode *di dalam* satu klien tetap adil, karena semua metode memakai data latih dan uji klien itu yang sama. Perbandingan *antar*-klien, dan MCC gabungan yang mencampur kedua rezim, tidak setara: sebagian rendahnya skor UNSW mungkin mencerminkan split, bukan federasi, dan MCC gabungan menggabungkan rezim yang lebih mudah (84.5% aliran test gabungan bersih) dengan yang lebih sulit. Karena itu kami melaporkan hasil per klien dan tidak membandingkan nilai MCC absolut antar-klien. **Imputasi.** Nilai tak hingga lebih dulu dijadikan hilang. Untuk klien CIC, median tiap fitur dihitung pada seluruh data klien *sebelum* pemisahan 70/30, sehingga statistik imputasi memuat baris uji (tanpa labelnya). Untuk UNSW, berkas latih dan uji resmi diimputasi terpisah, masing-masing dengan mediannya sendiri. Label uji tidak pernah dipakai, tetapi urutan ini bukan yang ketat (statistik hanya dari data latih), dan semua hasil utama berasal darinya. Kami mengukur seberapa banyak yang diimputasi dengan membangun ulang partisi dengan baris dan label identik (semua sel yang bukan hasil imputasi sama persis dengan partisi asli) dan median dari data latih akhir saja. Sel yang diimputasi adalah 0.002% sel CIC2017 (83 dari 100,000 baris latih dan 192 dari 239,997 baris uji punya setidaknya satu) dan 0.015 sampai 0.016% sel CIC2018 (530 dari 100,000 baris latih dan 1,645 dari 299,997 baris uji), dan fitur UNSW tidak memuat nilai hilang atau tak hingga sehingga median UNSW tidak berperan. Nilai imputasi berubah pada 166 dan 384 sel CIC2017 serta 1,078 dan 3,380 sel CIC2018 (latih dan uji). Proporsi sel yang terdampak sangat kecil; namun dampak pilihan praproses ini terhadap kinerja model belum dikuantifikasi secara independen, karena model tidak dilatih ulang dengan partisi latih-saja. Angka berlaku bersyarat pada prosedur asli.

**Dampak pembersihan.** Pembersihan membuang 12.9 sampai 13.1% aliran latih+validasi klien CIC dan 47.4% milik UNSW, serta 16.9%, 20.8%, dan 54.4% aliran uji CIC2017, CIC2018, dan UNSW (Tabel 1a). Aliran yang dibuang sebagian besar adalah duplikat serangan, sehingga rasio serangan turun di semua klien. Pergeseran prior UNSW tetap ada setelah pembersihan (sekitar 0.354 pada latih+validasi dan 0.502 pada uji). Karena itu MCC absolut pada data bersih dan asli tidak dapat saling menggantikan, dan klaim tentang efek pembersihan pada satu metode di luar bukti kami.

**Tabel 1a.** Efek pembersihan (asli → bersih). Rasio serangan latih diperkirakan dari split validasi 10% terstratifikasi (positif validasi bersih: 1,160 dari 8,688; 1,687 dari 8,706; 1,532 dari 4,333).

| Klien | Latih+val aliran | Dibuang | Rasio serangan (val) | Uji aliran | Dibuang | Rasio serangan uji |
|---|---|---|---|---|---|---|
| CIC2017 | 100,000 → 86,877 | 13.1% | 0.193 → 0.134 | 239,997 → 199,382 | 16.9% | 0.193 → 0.136 |
| CIC2018 | 100,000 → 87,063 | 12.9% | 0.238 → 0.194 | 299,997 → 237,629 | 20.8% | 0.238 → 0.171 |
| UNSW | 82,332 → 43,325 | 47.4% | 0.551 → 0.354 | 175,341 → 79,921 | 54.4% | 0.681 → 0.502 |

Analisis dua klien pada pasangan far (Lampiran B.1) memakai pipeline data yang berbeda untuk CIC2018 (berkas terpraproses yang dikembalikan ke satuan asli), sehingga tidak identik dengan data tiga klien.

### 3.2 Trek Fitur

Karena model lokal harus diterapkan pada data klien lain, semua metode dalam satu eksperimen harus menerima masukan yang sama. Kami memakai tiga trek fitur. **F9** memakai sembilan fitur bersama untuk semua klien. **F76P** memakai tata letak 76 fitur CIC, dengan nol pada 67 posisi khusus-CIC untuk aliran UNSW, dan menambahkan indikator klien yang bernilai 1 untuk klien CIC dan 0 untuk UNSW. **F76** adalah F76P tanpa indikator, untuk mengontrol kemungkinan bahwa indikator, bukan fitur tambahan, yang menggerakkan perolehan. Indikator bernilai 1 untuk kedua klien CIC dan 0 untuk UNSW, sehingga ia memisahkan kelompok CIC dari UNSW dan tidak mengidentifikasi ketiga klien satu per satu: CIC2017 dan CIC2018 tidak dapat dibedakan oleh indikator maupun pola nol. Ketiga trek menguji kondisi yang berbeda (Tabel 3a).

**Tabel 3a.** Apa yang diwakili dan diuji tiap trek fitur.

| Trek | Representasi | Pertanyaan yang diuji |
|---|---|---|
| F9 | Sembilan fitur bersama | Apakah fitur bersama cukup untuk FL? |
| F76P | 76 fitur (nol untuk UNSW pada 67 posisi khusus-CIC) ditambah indikator (1 untuk CIC, 0 untuk UNSW) | Apakah representasi yang diperluas membantu model global? |
| F76 | Sama dengan F76P tanpa indikator | Apakah perolehan bertahan bila model hanya dapat memakai pola zero-padding? |
 Model lokal yang dilatih di UNSW menerima nol pada posisi khusus-CIC dan nilai indikator saat latihnya ketika diterapkan pada data klien lain.

Enam dari sembilan fitur inti adalah padanan eksak, *duration* mengukur besaran yang sama dalam satuan berbeda, dan dua (`src_load`, `dst_load`) adalah proksi dengan cakupan arah atau satuan yang berbeda antara kedua ekstraktor (Tabel 3). Kesamaan besaran yang diukur tidak berarti kesamaan representasi numerik: aliran dengan panjang yang sama memiliki nilai durasi sekitar 10⁶ kali lebih besar pada CIC daripada UNSW. Pipeline kami tidak mengonversi satuan sebelum normalisasi; transformasi logaritma bertanda dan z-score per klien hanya meredam beda skala, bukan beda semantik pada kedua proksi. Sebagai ilustrasi skala, median durasi aliran pada audit tersebut adalah 20,761 (satuan CICFlowMeter) pada CIC dan 0.0016 pada UNSW. Tiga fitur perlu perhatian khusus. *Duration* mengukur besaran yang sama tetapi dalam mikrodetik (CIC) dan detik (UNSW); satuan tidak dikonversi, dan standardisasi per klien atas logaritma bertanda hanya kira-kira menghapus faktor skala konstan, karena log(1+x) mendekati log x hanya untuk nilai besar, sedangkan banyak durasi UNSW di bawah satu detik. *src_load* memasangkan Flow Bytes/s pada CIC (byte per detik, dua arah) dengan sload pada UNSW (bit per detik, arah maju); keduanya berbeda satuan (byte lawan bit) dan arah, sehingga ia proksi dan bukan padanan. *dst_load* mengukur besaran yang berbeda (paket mundur per detik pada CIC, bit mundur per detik pada UNSW). Trek F9 karenanya memuat dua fitur proksi yang semantiknya tidak setara; eksperimen tanpa keduanya (trek tujuh fitur, F7) tidak dijalankan, sehingga pengaruh kedua fitur itu pada hasil F9 tidak diketahui. Kedua proksi ada di semua trek, karena trek 76 fitur memuat sembilan fitur inti yang sama; bagi klien CIC keduanya dua dari 76 masukan, bagi UNSW dua dari sembilan. Kesimpulan utama sama pada F9 dan trek 76 fitur, tetapi kami tidak dapat menyingkirkan kemungkinan bahwa proksi memengaruhi keduanya. Trek tujuh fitur dan konversi satuan sebelum normalisasi menjadi pekerjaan lanjutan. Trek 76 fitur memakai sembilan fitur inti yang sama dan mewarisi catatan ini untuk klien UNSW.

**Tabel 3.** Sembilan fitur bersama: padanan semantik dan satuan (dari audit kesetaraan fitur kami sebelumnya, dalam proses review). Pipeline data ini tidak menerapkan konversi satuan sebelum normalisasi.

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


### 3.3 Model dan Pelatihan

Semua metode memakai multilayer perceptron yang sama (d→128→64→1, ReLU, keluaran sigmoid, binary cross-entropy), backbone terkontrol yang sengaja kecil. Masukan ditransformasi dengan logaritma bertanda dan distandardisasi dengan statistik latih tiap klien sendiri (normalisasi lokal; Bagian 3.5 menjelaskan varian statistik bersama). Optimisasi memakai Adam [34] dengan learning rate 10⁻³ dan batch 256; setelan ini dipilih lewat probe backbone (Lampiran A.1) karena z-score biasa dengan SGD kurang terlatih. Probe itu dievaluasi pada partisi uji CIC2017, CIC2018, dan UNSW yang sama dengan studi ini (sebelum pembersihan), dengan satu seed, sehingga pemilihan praproses dan optimizer tidak sepenuhnya bebas dari data uji. Probe itu membuat pilihan kasar dengan selisih besar: logaritma bertanda dengan Adam melampaui z-score dengan SGD sebesar 0.11 sampai 0.37 MCC pada setiap klien, sehingga kecil kemungkinan pilihan berbasis validasi akan berbeda, walaupun hal ini tidak kami verifikasi. Satu-satunya pilihan yang selisihnya kecil dalam probe, jaringan yang lebih dalam (paling banyak 0.01 MCC lebih tinggi), tidak dipakai. Di dalam studi tiga klien tidak ada setelan yang disetel pada data uji: arsitektur, learning rate, ukuran batch, jumlah ronde, dan ambang 0.5 ditetapkan sebelumnya dan tidak diubah, dan satu-satunya pilihan berbasis data (koefisien FedProx dan Local-best) memakai split validasi. Metode federated (FedAvg, FedProx, FedPer) menjalankan 30 ronde dengan satu epoch lokal per ronde; model local-only dilatih 30 epoch pada data klien masing-masing, dan model terpusat 30 epoch pada data gabungan. Definisi kesetaraan anggaran dijelaskan di bawah. Semua model berbagi inisialisasi yang sama untuk seed yang sama. Kami memakai lima seed {13, 42, 101, 202, 303}; partisi tetap, sehingga seed hanya menangkap keacakan pelatihan. Hasil per seed tersedia di berkas suplemen.

**Satu ronde federated.** FedAvg, FedProx, dan FedPer menjalankan ronde sinkron dengan partisipasi penuh:
1. Semua klien memulai ronde dari model yang sama: model global (FedAvg, FedProx) atau, untuk FedPer, lapisan bersama dari ronde sebelumnya bersama lapisan pertama milik klien itu. Pada ronde 1 semua model berbagi inisialisasi seed.
2. Tiap klien melatih satu epoch lokal pada data latihnya dengan Adam (learning rate 10⁻³, batch 256, data diacak ulang tiap epoch). Batch terakhir sebuah epoch tetap dipakai walaupun kurang dari 256 sampel, dan gradiennya dirata-ratakan atas sampel yang dimuatnya. Momen Adam diinisialisasi ulang di awal tiap ronde untuk ketiga metode. FedProx menambahkan gradien proksimal μ(w − w_g) pada setiap parameter.
3. Setelah ketiga klien selesai, server merata-ratakan parameter dengan bobot ukuran data latih klien: semua lapisan untuk FedAvg dan FedProx, dan semua lapisan kecuali yang pertama untuk FedPer, yang lapisan pertamanya tetap di tiap klien.
4. Model hasil rata-rata dikirim kembali ke semua klien untuk ronde berikutnya.

Setelah ronde 30 model akhir dievaluasi; tidak ada ronde yang dipilih berdasarkan data validasi atau uji. Karena tiap klien melewati datanya sekali per ronde, klien dengan data lebih banyak melakukan lebih banyak langkah optimizer per ronde.

**Definisi kesetaraan anggaran.** Kami menyebut anggaran sepadan bila (a) setiap metode melewati data latih tiap klien dengan jumlah lintasan yang sama (di sini 30), sehingga total sampel yang diproses sama, dan (b) total pembaruan optimizer (satu pembaruan per mini-batch 256, ⌈n/256⌉ per lintasan) hampir sama. Pada tiga klien, FedAvg, FedProx, dan FedPer melakukan 30 ronde × 1 epoch lokal, model local-only 30 epoch per klien, dan model terpusat 30 epoch pada data gabungan; Tabel 4 memberi totalnya (pada data bersih 5.87 juta sampel untuk ketiganya, dan 22,980 pembaruan untuk FL dan local-only terhadap 22,920 untuk terpusat). Yang disamakan adalah paparan sampel dan jumlah pembaruan; ini bukan kesetaraan biaya komputasi. Pelatihan federated menambah 30 ronde pertukaran parameter dan menjalankan tiga pelatihan klien paralel, sedangkan pelatihan terpusat adalah satu pekerjaan pada data gabungan, sehingga biaya komputasi keduanya tidak identik, dan waktu tembok, komunikasi, serta dinamika optimisasi juga berbeda. Dinamikanya memang berbeda: pembaruan federated berlangsung paralel di tiap klien lalu dirata-ratakan setiap ronde, momen Adam diinisialisasi ulang pada tiap ronde, dan tiga model local-only dilatih terpisah.

Tabel 4 juga menunjukkan dua ketidakkonsistenan antar-kelompok eksperimen yang harus dibaca bersama hasilnya. Pertama, pada dua klien setelan kuat model local-only dilatih 15 epoch, setengah dari lintasan FL (30), sehingga memproses sekitar setengah sampel dan pembaruan FL; pada tiga klien local-only dilatih 30 epoch (sepadan). Efek perbedaan ini tidak diuji terpisah. Kedua, pada setelan baseline pasangan far, local-only dan terpusat dilatih 20 epoch sedangkan FedAvg memproses 100 ronde × 5 epoch lokal (25 kali lipat sampel), dan pada pasangan near 100 epoch (FedAvg 5 kali lipat); ini konsisten dengan kesan keliru pada setelan baseline bahwa FL menyamai pelatihan terpusat (Lampiran A.1, A.3, dan B.1).

**Tabel 4.** Anggaran pelatihan yang dijalankan per kelompok eksperimen. "Sampel / pembaruan" adalah jumlah total sampel yang diproses (juta) dan jumlah total pembaruan optimizer (mini-batch 256; ⌈n/256⌉ per lintasan; untuk FL dijumlahkan atas klien, yang berjalan paralel; untuk local-only dijumlahkan atas model per klien). Eksperimen anggaran (Lampiran A.3) memakai 100 × 5 dan 100 × 1 untuk FL dan 60 epoch terpusat pada pasangan yang sama.

| Kelompok eksperimen | Praproses dan optimizer | FL (ronde × epoch lokal) | FL: sampel / pembaruan | Local-only (epoch) | Local-only: sampel / pembaruan | Terpusat (epoch) | Terpusat: sampel / pembaruan |
|---|---|---|---|---|---|---|---|
| Tiga klien, data bersih (Bagian 4–5) | log bertanda + z-score lokal; Adam 10⁻³ | 30 × 1 | 5.87 / 22,980 | 30 | 5.87 / 22,980 | 30 | 5.87 / 22,920 |
| Tiga klien, data asli (Bagian 5.3) | log bertanda + z-score lokal; Adam 10⁻³ | 30 × 1 | 7.62 / 29,820 | 30 | 7.62 / 29,820 | 30 | 7.62 / 29,790 |
| Dua klien near, setelan kuat (Lampiran A.2, A.4, A.5) | log bertanda + z-score lokal; Adam 10⁻³ | 30 × 1 | 6.00 / 23,460 | 15 | 3.00 / 11,730 | 30 | 6.00 / 23,460 |
| Dua klien far, setelan kuat (Lampiran A.2, A.4, A.5) | log bertanda + z-score lokal; Adam 10⁻³ | 30 × 1 | 5.47 / 21,390 | 15 | 2.73 / 10,695 | 30 | 5.47 / 21,390 |
| Dua klien near, baseline (Lampiran B.1) | z-score lokal; SGD 0.003 | 100 × 5 | 100.00 / 391,000 | 100 | 20.00 / 78,200 | 100 | 20.00 / 78,200 |
| Dua klien far, baseline (Lampiran B.1) | z-score lokal; SGD 0.003 | 100 × 5 | 91.17 / 356,500 | 20 | 3.65 / 14,260 | 20 | 3.65 / 14,260 |

### 3.4 Metode yang Dibandingkan

**Local-only** melatih satu model per klien (A, B, C) dan menerapkan model yang *sama*, tanpa dilatih ulang, pada test gabungan. **Local-best** adalah model lokal dengan MCC gabungan validasi tertinggi. **Local-routed** bukan satu model: tiap klien menerapkan model lokalnya sendiri pada lalu lintasnya sendiri, dan MCC gabungan dihitung atas prediksi yang digabung; ini cara wajar memakai model lokal ketika jaringan asalnya diketahui. Ketika model lokal klien m diterapkan pada data klien lain t, data itu dinormalisasi dengan statistik latih klien t, yaitu statistik yang tersedia di tempat model dijalankan, bukan statistik klien m; pada trek zero-padded, model yang dilatih di UNSW menerima nol pada posisi khusus-CIC dan indikator tetap bernilai klien latihnya. Pada eksperimen dua klien (Lampiran A.2) kami juga menguji statistik pemilik model; model federated melampaui model local-only terbaik pada kedua pilihan (0.110 sampai 0.255 dengan statistik klien yang diuji dan 0.065 sampai 0.314 dengan statistik pemilik, dengan margin terkecil borderline), sehingga pilihan itu tidak membalik perbandingan; studi ini hanya memakai pilihan pertama. **FedAvg** [31] merata-ratakan model klien dengan bobot jumlah sampel latih bersih tiap klien, tanpa split validasi: 78,189 (CIC2017), 78,357 (CIC2018), dan 38,992 (UNSW), yaitu bobot 0.400, 0.401, dan 0.199. FedProx dan lapisan bersama FedPer memakai bobot yang sama, sehingga UNSW menyumbang sekitar seperlima tiap pembaruan, yang dapat berhubungan dengan lemahnya model global pada klien itu. **FedProx** [32] menambah suku proksimal; μ ∈ {0.01, 0.1} dipilih berdasarkan MCC gabungan validasi. **FedPer** [33] menjaga lapisan pertama tetap lokal pada tiap klien dan merata-ratakan sisanya; pada test gabungan tiap aliran diproses dengan lapisan pertama kliennya sendiri, sehingga FedPer memakai identitas klien dan bukan satu model global murni. **Terpusat** dilatih pada gabungan data latih dan menjadi acuan yang melanggar tujuan privasi. FedAvg, FedProx, dan terpusat adalah model global tunggal yang tidak memakai identitas klien.

Tabel 5 membagi metode ke dalam tiga kategori yang kami pertahankan di seluruh makalah. **Model global federated** (FedAvg, FedProx) adalah fokus utama, karena menghasilkan satu model yang dapat dipakai tanpa identitas klien. **Federated personal** (FedPer) hanyalah pembanding tambahan, karena lapisan pertamanya milik klien dan identitas klien dibutuhkan saat inferensi. **Baseline non-federated** adalah Local-only (satu model lokal diterapkan pada semua klien), Local-routed (tiap klien memakai modelnya sendiri), dan terpusat. Kami tidak menyimpulkan bahwa FedPer menghasilkan satu model global yang dapat dipakai tanpa identitas klien. Local-routed dan FedPer memakai identitas klien sehingga hanya sebanding satu sama lain, sedangkan FedAvg, FedProx, Local-best, dan terpusat sebanding sebagai model global.

**Tabel 5.** Klasifikasi metode yang dibandingkan.

| Metode | Kategori | Satu model global? | Identitas klien saat inferensi? | Data mentah dibagikan? |
|---|---|---|---|---|
| FedAvg | Model global federated (fokus utama) | ya | tidak | tidak |
| FedProx | Model global federated (fokus utama) | ya | tidak | tidak |
| FedPer | Federated personal (pembanding tambahan) | tidak (badan bersama, lapisan pertama lokal) | ya | tidak |
| Local-only (model tunggal pada semua klien) | Baseline non-federated | ya (satu model lokal) | tidak | tidak |
| Local-routed | Baseline non-federated | tidak (tiga model) | ya | tidak |
| Terpusat | Baseline non-federated (acuan; melanggar privasi) | ya | tidak | ya |

### 3.5 Metrik, Statistik, dan Normalisasi

Metrik utama adalah MCC gabungan [37]: MCC dari label dan prediksi ketiga test set yang digabung, dihitung dari jumlah confusion matrix pada ambang 0.5. Ini bukan rata-rata MCC per klien. MCC gabungan seimbang didefinisikan sebagai berikut: dengan n_k aliran uji klien k, n_min = min_k n_k, dan C_k = (TP_k, FP_k, TN_k, FN_k), tiap matriks dikalikan w_k = n_min / n_k lalu dijumlahkan, C̄ = Σ_k w_k·C_k, dan MCC_seimbang = MCC(C̄). Ini bukan rata-rata makro (1/K)·Σ_k MCC_k yang merata-ratakan koefisien. Contoh: klien A 1000 aliran (TP 90, FP 10, TN 890, FN 10; MCC 0.889) dan klien B 100 aliran (TP 10, FP 0, TN 50, FN 40; MCC 0.333). Rata-rata makro 0.611, MCC gabungan 0.751, dan MCC seimbang 0.473, dihitung dari C̄ = (19, 1, 139, 41) dengan w_A = 0.1 dan w_B = 1. Kami melaporkan tiga ukuran dengan peran berbeda: MCC gabungan sebagai target utama; MCC gabungan seimbang (tiap klien berbobot sama) sebagai pengukuran tambahan, karena MCC gabungan membobot klien menurut ukuran test; dan MCC minimum antar klien sebagai indikator risiko bagi klien yang terlemah. MCC per klien dan AUC gabungan menyertainya. **Protokol evaluasi.** Setiap metode, trek fitur, dan klien memakai ambang keputusan tetap 0.5 yang sama, ditetapkan sebelumnya dan tidak pernah disetel; AUC tidak bergantung pada ambang. Untuk tiap metode, trek, dan seed, MCC gabungan dihitung dari jumlah confusion matrix ketiga test set, sehingga tiap metode punya lima nilai gabungan per trek. Sebuah kontras adalah selisih dua metode (atau dua trek) yang dijalankan dengan seed yang sama, yang berbagi inisialisasi dan partisi data. Selangnya adalah selang t 95% (4 derajat kebebasan) atas lima selisih berpasangan, dan nilai p berasal dari uji t berpasangan atas selisih yang sama. Keluarga kontras sebagai berikut.

**Keluarga primer** berisi 24 kontras berpasangan: FedAvg dan FedProx terhadap Local-best; FedAvg, FedProx, FedPer, dan Terpusat terhadap Local-routed; serta Terpusat terhadap FedAvg dan FedProx, masing-masing pada tiga trek fitur. Nilai p (uji t berpasangan atas lima seed) disesuaikan dengan prosedur step-down Holm: nilai p terkecil ke-i dari m dikalikan (m − i + 1), diambil maksimum berjalan agar urutan terjaga, dan dibatasi 1; ini mengendalikan familywise error rate pada 0.05. **Keluarga sekunder** berisi sembilan kontras (FedProx − FedAvg, FedPer − FedAvg, dan FedPer − FedProx di tiap trek) yang disesuaikan dengan Holm atas tiga di dalam tiap trek. Dua puluh satu kontras sisanya (FedPer dan Terpusat terhadap Local-best, Terpusat terhadap FedPer, dan 12 kontras antar-trek fitur RQ3) bersifat eksploratif dengan selang tanpa penyesuaian. Tidak ada kontras yang masuk lebih dari satu keluarga, dan 24 + 9 + 21 = 54 (Tabel 7a). Dengan lima seed dayanya rendah dan selang hanya menangkap keacakan pelatihan. Rencana analisis studi tiga klien, termasuk ambang keputusannya, ditulis sebelum eksperimennya dijalankan; praproses dan optimizer ditetapkan lebih dulu dengan probe satu seed pada partisi uji yang sama (lihat Keterbatasan).

**Peran Local-only.** Local-only (satu model lokal dipakai pada semua klien) adalah baseline transfer lintas-klien, yaitu seberapa jauh model satu jaringan berlaku pada jaringan lain, dan bukan alternatif yang layak dipakai. Pembanding lokal utama bagi model federated adalah Local-routed; Local-best hanya menunjukkan biaya satu model lokal tunggal.

**Normalisasi.** Pada eksperimen utama tiap klien menormalisasi datanya dengan statistik latihnya sendiri, untuk pelatihan dan pengujian. Pada varian bersama, statistik dihitung dengan mengagregasi banyak sampel, jumlah, dan jumlah kuadrat tiap fitur antar-klien tanpa bertukar data mentah (kami memeriksa bahwa hasilnya sama dengan statistik data gabungan untuk sembilan fitur bersama), dan fitur khusus-CIC memakai kedua klien CIC saja. Test gabungan terdiri dari aliran tertahan dari tiga jaringan yang ikut pelatihan; ia mengukur seberapa baik satu model melayani beberapa jaringan yang dikenal, bukan generalisasi ke jaringan yang tidak ikut pelatihan.

**Estimasi volume komunikasi parameter model.** Ini adalah estimasi dari arsitektur, bukan pengukuran lalu lintas jaringan. Asumsinya: (1) vektor parameter penuh dikirim, (2) tanpa kompresi atau kuantisasi, (3) tanpa overhead protokol, (4) tanpa pengiriman ulang atau ronde gagal, dan (5) tiap ronde satu unduhan dan satu unggahan per klien, dengan parameter float 8 byte (separuhnya bila 4 byte). Parameter model: 9,601 (F9), 18,305 (F76P), 18,177 (F76); FedPer dengan F9 membagi 8,321. Satu model: 76.8, 146.4, 145.4, dan 66.6 KB. Satu ronde tiga klien: 460.8, 878.6, 872.5, dan 399.4 KB; 30 ronde: 13.8, 26.4, 26.2, dan 12.0 MB. FedProx sama dengan FedAvg. Normalisasi bersama menambah sekitar 1.8 KB per klien sekali. Sebagai acuan, mengirim data latih+validasi tiga klien ke pusat dengan fitur aslinya (76, 76, dan 9 fitur, 8 byte) sekitar 108.9 MB sekali. Kami tidak menyimpulkan bahwa FL lebih murah secara keseluruhan: komputasi di klien, latensi, ronde gagal, dan infrastruktur server tidak diukur, dan argumen utama FL di sini adalah tidak berbaginya lalu lintas mentah.

### 3.6 Verifikasi Konsistensi Praproses

Kami memeriksa kode dan keluaran eksperimen tiga klien terhadap daftar berikut; semuanya terpenuhi kecuali yang dicatat sebagai keterbatasan.

1. **Statistik normalisasi hanya dari data latih.** Rata-rata dan simpangan baku fitur (setelah logaritma bertanda) dihitung dari data latih tiap klien sesudah pembersihan dan pemisahan validasi, lalu dipakai untuk data validasi dan uji klien yang sama.
2. **Pembersihan sebelum statistik.** Deduplikasi dilakukan sebelum statistik dihitung, dan data bersih yang sama dipakai oleh semua trek fitur dan semua metode.
3. **Statistik bersama sama dengan statistik data gabungan.** Pada varian normalisasi bersama, hasil agregasi jumlah dan jumlah kuadrat dicek sama dengan statistik data gabungan untuk sembilan fitur inti.
4. **Pipeline deterministik.** FedAvg yang dilatih dengan normalisasi lokal di eksperimen normalisasi mereproduksi FedAvg eksperimen utama persis (selisih MCC gabungan nol pada 10 pekerjaan).
5. **Kewajaran terhadap eksperimen terdahulu.** Pada data asli dan trek F76P, MCC model local-only pada test klien asalnya (0.978, 0.884, dan 0.761 untuk CIC2017, CIC2018, dan UNSW) berada dalam 0.03 dari eksperimen tiga klien sebelumnya (0.970, 0.883, 0.757).
6. **MCC gabungan dihitung benar.** MCC gabungan dari jumlah confusion matrix dicek sama dengan MCC langsung dari prediksi yang digabung pada uji kering.
7. **Keterbatasan:** pipeline dua klien dan tiga klien tidak identik dalam pembagian validasi, anggaran local-only, dan (untuk CIC2018 pada pasangan far) asal data (Tabel 4; Bagian 3.1); duplikasi lintas-klien diaudit di Bagian 5.3 (tidak material pada data bersih, material pada data asli).

### 3.7 Arsitektur Sistem: Praproses Spesifik-Klien dan Model Global Bersama

Semua metode, termasuk FedAvg, FedProx, pelatihan terpusat, dan model local-only, memakai normalisasi spesifik-klien saat latih dan uji. Sistem yang dievaluasi untuk FedAvg, FedProx, dan pelatihan terpusat karenanya adalah **praproses spesifik-klien ditambah satu model global bersama**. Pada klien k, sebuah aliran x diproses sebagai

`z = (sign(x)·log(1 + |x|) − μ_k) / σ_k`, lalu `ŷ = f_θ(z)`,

dengan (μ_k, σ_k) adalah rata-rata dan simpangan baku fitur pada data latih klien k, dan θ adalah bobot model global. Hanya θ yang dipertukarkan dan dirata-ratakan; (μ_k, σ_k) adalah ringkasan yang dihitung di tempat dari trafik tanpa label dan tidak dikirim, sehingga tidak ada trafik mentah yang keluar dari klien, dan model global bekerja pada representasi yang dinormalisasi lokal, di mana nilai mentah yang sama dapat terpetakan ke masukan berbeda di klien berbeda. (μ_k, σ_k) tetap di klien (varian statistik bersama pada Bagian 5.2 adalah pengecualian dan hanya dipakai sebagai analisis). Pada FedPer, lapisan pertama juga milik klien.

Akibatnya model global **bukan** model yang dapat langsung dipasang pada jaringan mana pun: ia bermakna hanya bersama statistik (μ, σ) dari jaringan tempat ia dipakai. Bagian 5.2 menunjukkan bahwa memakai statistik yang salah menurunkan MCC gabungan sebesar 0.12 sampai 0.35, jadi penentuan statistik ini menentukan kinerja.

**Bila ada node D yang baru bergabung**, ada tiga hal yang kami ketahui dan tiga yang tidak. Yang diketahui: (i) node D harus menghitung (μ_D, σ_D) sendiri; (ii) statistik itu tidak membutuhkan label, hanya trafik; (iii) statistik yang tidak cocok merusak kinerja. Yang tidak kami uji: (i) apakah model global langsung bekerja pada node D yang tidak ikut pelatihan (test gabungan kami hanya berisi node yang ikut pelatihan); (ii) apakah statistik dari trafik tanpa label cukup stabil, karena statistik itu memuat campuran trafik benign dan serangan yang proporsinya tidak diketahui dan berbeda antar-klien (rasio serangan uji 0.14 sampai 0.50 pada data bersih, Tabel 2); dan (iii) apakah perlu ambang berbeda atau sedikit data berlabel. Karena itu penerapan pada node baru memerlukan konfigurasi tambahan, dan klaim kami berlaku hanya untuk node yang ikut dalam federasi.

---

## 4. Hasil Utama

### 4.1 Kinerja Gabungan (RQ1 dan RQ2)

Tabel 6 melaporkan MCC gabungan dan Gambar 1 menampilkannya untuk data bersih. Satu model lokal gagal pada test gabungan: model yang dipilih di validasi hanya mencapai 0.517 (F9), 0.356 (F76P), dan 0.331 (F76), dan ketiga model lokal secara individual lebih buruk pada klien lain (Tabel 8). FedAvg dan FedProx jauh lebih baik daripada model lokal tunggal terbaik (FedAvg dikurangi Local-best: 0.111 (CI 95% 0.075 sampai 0.147) untuk F9 dan 0.389 (CI 95% 0.373 sampai 0.404) untuk F76P), dan FedPer serta pelatihan terpusat lebih baik lagi (0.820 dan 0.825 pada F9).

**Tabel 6.** MCC gabungan pada test ketiga klien (rata-rata ± setengah lebar CI 95%, lima seed). F9: sembilan fitur bersama; F76P: 76 fitur zero-padded dengan indikator klien; F76: 76 fitur zero-padded tanpa indikator.

| Metode | Bersih F9 | Bersih F76P | Bersih F76 | Asli F9 | Asli F76P | Asli F76 |
|---|---|---|---|---|---|---|
| *Baseline non-federated* | | | | | | |
| Local-only, model CIC2017 | 0.376 ± 0.053 | 0.356 ± 0.025 | 0.331 ± 0.053 | 0.284 ± 0.037 | 0.290 ± 0.034 | 0.278 ± 0.058 |
| Local-only, model CIC2018 | 0.517 ± 0.022 | 0.305 ± 0.079 | 0.266 ± 0.032 | 0.352 ± 0.073 | 0.298 ± 0.055 | 0.291 ± 0.105 |
| Local-only, model UNSW | 0.024 ± 0.048 | 0.026 ± 0.069 | 0.013 ± 0.020 | 0.281 ± 0.138 | 0.315 ± 0.079 | 0.317 ± 0.098 |
| Local-only, model tunggal terbaik | 0.517 ± 0.022 | 0.356 ± 0.025 | 0.331 ± 0.053 | 0.281 ± 0.138 | 0.315 ± 0.079 | 0.317 ± 0.098 |
| Local-only, dirutekan per node | 0.832 ± 0.005 | 0.856 ± 0.006 | 0.857 ± 0.003 | 0.864 ± 0.003 | 0.891 ± 0.005 | 0.892 ± 0.005 |
| Terpusat | 0.825 ± 0.015 | 0.850 ± 0.013 | 0.851 ± 0.014 | 0.861 ± 0.004 | 0.892 ± 0.002 | 0.894 ± 0.003 |
| *Model global federated (fokus utama)* | | | | | | |
| FedAvg | 0.628 ± 0.023 | 0.744 ± 0.017 | 0.762 ± 0.015 | 0.640 ± 0.116 | 0.786 ± 0.010 | 0.802 ± 0.015 |
| FedProx (μ dipilih di validasi) | 0.639 ± 0.010 | 0.778 ± 0.034 | 0.780 ± 0.015 | 0.756 ± 0.046 | 0.835 ± 0.015 | 0.835 ± 0.014 |
| *Federated personal (pembanding tambahan; memakai identitas klien)* | | | | | | |
| FedPer (dirutekan per node) | 0.820 ± 0.015 | 0.819 ± 0.013 | 0.818 ± 0.016 | 0.848 ± 0.008 | 0.866 ± 0.012 | 0.864 ± 0.010 |


![Gambar 1](figure-fed/fig_threenode_pooled.png)

*Gambar 1.* MCC gabungan pada data bersih untuk tiga trek fitur (rata-rata lima seed; batang galat: CI 95%).

Perbandingan ini belum seluruh cerita. Ketika tiap klien memakai model lokalnya sendiri pada lalu lintasnya sendiri (Local-routed), MCC gabungan adalah 0.832, 0.856, dan 0.857, tanpa perbedaan signifikan secara statistik dari pelatihan terpusat (terpusat dikurangi Local-routed: −0.008 (CI 95% −0.021 sampai 0.006) untuk F9 dan −0.006 (CI 95% −0.020 sampai 0.009) untuk F76P). Selang yang memuat nol hanya menunjukkan bahwa perbedaan tidak terdeteksi, bukan bahwa keduanya ekuivalen; kami tidak menjalankan uji ekuivalensi dengan margin yang ditetapkan sebelumnya, sehingga keduanya kami sebut sebanding pada setelan yang dievaluasi. FedAvg berada di bawah Local-routed sebesar 0.204 (CI 95% 0.176 sampai 0.231) (F9) dan 0.112 (CI 95% 0.097 sampai 0.127) (F76P), FedProx sebesar 0.078 (CI 95% 0.039 sampai 0.118) (F76P), dan FedPer sebesar 0.038 (CI 95% 0.023 sampai 0.052) (F76P). Federasi karenanya hanya mengalahkan model lokal bila model itu dipakai pada lalu lintas jaringan yang tidak pernah dilihatnya. Pola yang sama berlaku pada data asli (Tabel 6, tiga kolom terakhir).

**Tabel 7a.** Keluarga hipotesis. Tidak ada kontras yang masuk lebih dari satu keluarga.

| Keluarga | Kontras | Jumlah | Koreksi |
|---|---|---|---|
| Primer (P) | FedAvg, FedProx terhadap Local-best; FedAvg, FedProx, FedPer, Terpusat terhadap Local-routed; Terpusat terhadap FedAvg, FedProx | 24 (8 per trek) | Holm atas 24 |
| Sekunder (S) | FedProx − FedAvg, FedPer − FedAvg, FedPer − FedProx | 9 (3 per trek) | Holm atas 3 per trek |
| Eksploratif (E) | FedPer, Terpusat terhadap Local-best; Terpusat − FedPer; kontras antar-trek fitur (RQ3, Tabel 9) | 21 (9 + 12) | tanpa |
| Total | | 54 | |

**Tabel 7.** Selisih berpasangan MCC gabungan pada data bersih: selisih rata-rata [CI 95%] atas lima seed. Kel.: keluarga hipotesis (Tabel 7a).

| Kel. | Kontras (MCC gabungan) | F9 | F76P | F76 |
|---|---|---|---|---|
| P | FedAvg - Local-best | 0.111 [0.075; 0.147] | 0.389 [0.373; 0.404] | 0.431 [0.391; 0.472] |
| P | FedProx - Local-best | 0.122 [0.094; 0.149] | 0.422 [0.382; 0.462] | 0.449 [0.405; 0.493] |
| E | FedPer - Local-best | 0.302 [0.268; 0.336] | 0.463 [0.448; 0.478] | 0.487 [0.449; 0.525] |
| E | Terpusat - Local-best | 0.307 [0.288; 0.326] | 0.495 [0.483; 0.507] | 0.520 [0.469; 0.571] |
| P | FedAvg - Local-routed | −0.204 [−0.231; −0.176] | −0.112 [−0.127; −0.097] | −0.095 [−0.110; −0.080] |
| P | FedProx - Local-routed | −0.193 [−0.206; −0.181] | −0.078 [−0.118; −0.039] | −0.077 [−0.090; −0.064] |
| P | FedPer - Local-routed | −0.013 [−0.025; −0.001] | −0.038 [−0.052; −0.023] | −0.039 [−0.054; −0.024] |
| P | Terpusat - Local-routed | −0.008 [−0.021; 0.006] | −0.006 [−0.020; 0.009] | −0.006 [−0.021; 0.009] |
| S | FedProx - FedAvg | 0.010 [−0.017; 0.038] | 0.034 [−0.009; 0.076] | 0.018 [0.005; 0.031] |
| S | FedPer - FedAvg | 0.191 [0.159; 0.223] | 0.074 [0.059; 0.090] | 0.056 [0.046; 0.065] |
| S | FedPer - FedProx | 0.181 [0.161; 0.200] | 0.041 [0.005; 0.077] | 0.038 [0.026; 0.049] |
| P | Terpusat - FedAvg | 0.196 [0.169; 0.223] | 0.106 [0.096; 0.117] | 0.089 [0.069; 0.108] |
| P | Terpusat - FedProx | 0.186 [0.165; 0.207] | 0.073 [0.037; 0.109] | 0.071 [0.049; 0.092] |
| E | Terpusat - FedPer | 0.005 [−0.015; 0.026] | 0.032 [0.025; 0.039] | 0.033 [0.017; 0.048] |


Di antara model global federated, yang menjadi fokus utama (RQ2, Tabel 7), FedProx memperbaiki FedAvg sebesar 0.010 (F9), 0.034 (F76P), dan 0.018 (F76); hanya yang terakhir signifikan setelah penyesuaian Holm. Pelatihan terpusat tetap di atas FedAvg maupun FedProx (terpusat dikurangi FedAvg: 0.196, 0.106, 0.089 untuk F9, F76P, F76). FedPer, pembanding personal, berada 0.191 (CI 95% 0.159 sampai 0.223) di atas FedAvg pada F9 dan dalam 0.032 dari pelatihan terpusat pada F76P, tetapi hanya karena lapisan pertamanya milik klien dan identitas klien dibutuhkan saat inferensi; ia bukan model global yang dapat dipakai tanpa identitas klien.

FedProx memberi perolehan numerik atas FedAvg pada ketiga trek, tetapi bukti statistiknya tidak konsisten: p setelah Holm adalah 0.354 (F9), 0.091 (F76P), dan 0.019 (F76), dan selang F9 dan F76P memuat nol. Suku proksimal membatasi penyimpangan klien, tetapi pada tiga dataset ini ia tidak menghilangkan perbedaan antar-klien yang lebih besar: pada UNSW FedProx mencapai 0.260 (F9) dan 0.508 (F76P), dibanding 0.662 dan 0.659 untuk Local-routed, dan jurang MCC gabungan terhadap Local-routed pada F76P tetap −0.078. Regularisasi proksimal saja karenanya belum cukup untuk bentuk heterogenitas ini pada konfigurasi kami, yang hanya mencoba dua nilai μ yang dipilih di validasi. Kami tidak menguji sebabnya, dan agregator lain tidak dijalankan.

Penyesuaian Holm atas 24 kontras primer menyisakan 20 yang signifikan. Pengecualiannya: Terpusat terhadap Local-routed tidak signifikan di semua trek (p disesuaikan 0.56 sampai 0.62), dan FedPer terhadap Local-routed pada F9 (p 0.043 sebelum, 0.172 sesudah penyesuaian). Dua kontras signifikan dengan margin kecil: FedProx terhadap Local-routed pada F76P dan Terpusat terhadap FedProx pada F76P (p disesuaikan 0.029). Bila seluruh 54 kontras studi disesuaikan sebagai satu keluarga, delapan kehilangan signifikansi, termasuk kedua kontras itu. Perbandingan ini sebaiknya dibaca pada efek besarnya (federated terhadap Local-best, dan jarak Terpusat terhadap model global), bukan pada selisih kecil.

### 4.2 Kinerja per Klien (RQ4)

MCC gabungan menyembunyikan klien yang lemah; MCC minimum antar klien berfungsi sebagai indikator risiko. Tabel 8 dan Gambar 2 menunjukkan bahwa klien UNSW yang dikorbankan oleh model global: MCC-nya 0.256 (F9) dan 0.456 (F76P) pada FedAvg, 0.260 dan 0.508 pada FedProx, dibanding 0.662 untuk model lokalnya sendiri. Karena set uji UNSW hanya porsi kecil dari test gabungan, MCC gabungan alami melebih-lebihkan mutu; MCC gabungan seimbang FedAvg adalah 0.513 (F9) dan 0.662 (F76P), jauh di bawah MCC gabungannya, 0.628 dan 0.744. Pelatihan terpusat mencapai 0.646 pada UNSW dengan F76P, dekat dengan model lokalnya, dan FedPer mencapai 0.548. Klien CIC kehilangan sedikit pada metode apa pun. MCC gabungan dapat tampak baik walaupun satu klien buruk karena ia dihitung dari jumlah confusion matrix: klien CIC menyumbang 84.5% aliran test gabungan pada data bersih, sehingga true dan false positive mereka mendominasi total, sedangkan UNSW (15.5% aliran) punya rasio serangan berbeda (0.502 dibanding 0.136 dan 0.171). Model yang kuat pada klien CIC dan lemah pada UNSW tetap memperoleh MCC gabungan tinggi. UNSW juga klien tersulit secara terpisah: model lokalnya sendiri hanya mencapai 0.662 (F9), di bawah model lokal CIC (0.960 dan 0.814). Semua metode memakai ambang keputusan yang sama, 0.5, dan kesalahan model global pada UNSW berat sebelah. Pada F76P, FedAvg punya false positive rate 0.034 tetapi false negative rate 0.587 pada UNSW dan menandai 22.4% aliran uji UNSW sebagai serangan, padahal 50.2% adalah serangan; pada F9 false negative rate-nya 0.802. AUC per klien FedAvg pada UNSW adalah 0.915 dengan F76P, dekat dengan 0.941 milik model lokal UNSW, sedangkan MCC-nya 0.456 dibanding 0.659. Pada F76P jurang itu karenanya konsisten dengan ketidakcocokan titik operasi (ambang), bukan hanya kelemahan peringkat: pada ambang bersama 0.5 model melewatkan sebagian besar serangan UNSW walaupun mengurutkan aliran hampir sebaik model lokal. Selisih AUC dan MCC saja tidak membuktikan bahwa skor tidak terkalibrasi, dan kalibrasi tidak kami uji (misalnya dengan kurva reliabilitas). Pada F9 AUC-nya juga lebih rendah (0.814), jadi peringkat ikut berperan. Rasio serangan UNSW berbeda antara latih+validasi bersih (sekitar 0.354) dan uji (0.502), pergeseran prior yang dapat menggeser ambang terbaik. Ambang per klien tidak kami evaluasi, sehingga tidak diketahui seberapa besar jurang yang akan tertutup.

**Tabel 8a.** MCC pada test tiap klien sendiri, trek F9 (data bersih, lima seed), MCC minimum antar klien, MCC gabungan seimbang (tiap klien berbobot sama), dan MCC gabungan.

| Metode | CIC2017 | CIC2018 | UNSW | Min. klien | Gabungan seimbang | Gabungan |
|---|---|---|---|---|---|---|
| *Baseline non-federated* | | | | | | |
| Local-only, model CIC2017 | 0.960 ± 0.002 | −0.031 ± 0.050 | 0.031 ± 0.051 | −0.032 | 0.302 | 0.376 |
| Local-only, model CIC2018 | 0.342 ± 0.019 | 0.814 ± 0.004 | 0.120 ± 0.075 | 0.120 | 0.415 | 0.517 |
| Local-only, model UNSW | 0.046 ± 0.064 | −0.248 ± 0.039 | 0.662 ± 0.016 | −0.248 | 0.173 | 0.024 |
| Local-only, model tunggal terbaik | 0.342 ± 0.019 | 0.814 ± 0.004 | 0.120 ± 0.075 | 0.120 | 0.415 | 0.517 |
| Local-only, dirutekan per node | 0.960 ± 0.002 | 0.814 ± 0.004 | 0.662 ± 0.016 | 0.662 | 0.797 | 0.832 |
| Terpusat | 0.955 ± 0.005 | 0.807 ± 0.005 | 0.651 ± 0.044 | 0.651 | 0.788 | 0.825 |
| *Model global federated (fokus utama)* | | | | | | |
| FedAvg | 0.872 ± 0.047 | 0.709 ± 0.030 | 0.256 ± 0.027 | 0.256 | 0.513 | 0.628 |
| FedProx (μ dipilih di validasi) | 0.866 ± 0.010 | 0.729 ± 0.021 | 0.260 ± 0.018 | 0.260 | 0.523 | 0.639 |
| *Federated personal (pembanding tambahan; memakai identitas klien)* | | | | | | |
| FedPer (dirutekan per node) | 0.962 ± 0.001 | 0.799 ± 0.007 | 0.635 ± 0.044 | 0.635 | 0.781 | 0.820 |

**Tabel 8b.** MCC pada test tiap klien sendiri, trek F76P (data bersih, lima seed), MCC minimum antar klien, MCC gabungan seimbang (tiap klien berbobot sama), dan MCC gabungan.

| Metode | CIC2017 | CIC2018 | UNSW | Min. klien | Gabungan seimbang | Gabungan |
|---|---|---|---|---|---|---|
| *Baseline non-federated* | | | | | | |
| Local-only, model CIC2017 | 0.982 ± 0.002 | 0.072 ± 0.064 | −0.001 ± 0.034 | −0.001 | 0.268 | 0.356 |
| Local-only, model CIC2018 | −0.102 ± 0.078 | 0.861 ± 0.002 | −0.013 ± 0.071 | −0.102 | 0.171 | 0.305 |
| Local-only, model UNSW | 0.075 ± 0.120 | −0.247 ± 0.051 | 0.659 ± 0.017 | −0.247 | 0.168 | 0.026 |
| Local-only, model tunggal terbaik | 0.982 ± 0.002 | 0.072 ± 0.064 | −0.001 ± 0.034 | −0.001 | 0.268 | 0.356 |
| Local-only, dirutekan per node | 0.982 ± 0.002 | 0.861 ± 0.002 | 0.659 ± 0.017 | 0.659 | 0.811 | 0.856 |
| Terpusat | 0.981 ± 0.003 | 0.860 ± 0.004 | 0.646 ± 0.035 | 0.646 | 0.802 | 0.850 |
| *Model global federated (fokus utama)* | | | | | | |
| FedAvg | 0.950 ± 0.017 | 0.778 ± 0.037 | 0.456 ± 0.042 | 0.456 | 0.662 | 0.744 |
| FedProx (μ dipilih di validasi) | 0.942 ± 0.021 | 0.812 ± 0.056 | 0.508 ± 0.058 | 0.508 | 0.708 | 0.778 |
| *Federated personal (pembanding tambahan; memakai identitas klien)* | | | | | | |
| FedPer (dirutekan per node) | 0.983 ± 0.001 | 0.860 ± 0.003 | 0.548 ± 0.034 | 0.548 | 0.745 | 0.819 |


![Gambar 2](figure-fed/fig_threenode_pernode.png)

*Gambar 2.* MCC pada test tiap klien sendiri, data bersih (rata-rata lima seed; batang galat: CI 95%).

---

## 5. Analisis

### 5.1 Heterogenitas Fitur (RQ3)

Tabel 9 membandingkan trek fitur. Zero-padding fitur khusus-CIC menaikkan FedAvg sebesar 0.116 (CI 95% 0.082 sampai 0.150) dan FedProx sebesar 0.139 (CI 95% 0.103 sampai 0.175) relatif terhadap sembilan fitur bersama, hanya sedikit membantu pelatihan terpusat (0.026), dan tidak mengubah FedPer (−0.001). Indikator klien tidak berpengaruh terukur (F76P dikurangi F76: FedAvg −0.018 (CI 95% −0.041 sampai 0.005)), tetapi ini tidak menunjukkan bahwa perolehan berasal dari fitur tambahan dan bukan dari pengenalan klien: pada F76 aliran UNSW tetap bernilai nol persis pada 67 posisi, sehingga masukan masih mengungkap klien UNSW secara implisit (pola nol memisahkan UNSW dari kelompok CIC, bukan CIC2017 dari CIC2018), dan kedua efek tidak dapat dipisahkan. Peningkatan itu karenanya tidak membuktikan bahwa fitur tambahan adalah penyebab tunggalnya. Ablasi yang memisahkan keduanya dapat, misalnya, mengganti nol pada aliran UNSW dengan nilai yang diambil dari distribusi fitur CIC, sehingga padding tidak lagi menandai klien, atau mengacak fitur tambahan antar-aliran CIC, sehingga fitur itu tidak membawa informasi sementara sinyal identitas tetap ada; ablasi semacam itu tidak kami jalankan. Karena itu perolehan kami kaitkan dengan representasi masukan zero-padded secara keseluruhan. Pengaruh fitur tambahan tidak dapat dipisahkan dari pengenalan klien implisit, dan F76, yang tanpa indikator eksplisit, tetap membawa sinyal klien lewat pola nolnya. Kami tidak mengklaim bahwa fitur tambahan menambah informasi semantik atau bahwa perolehan hanya disebabkan oleh fitur tersebut. Dengan hanya sembilan fitur bersama, FedAvg juga tidak stabil pada UNSW (MCC 0.256).

**Tabel 9.** Pengaruh penanganan heterogenitas fitur pada MCC gabungan (data bersih): selisih rata-rata [CI 95%] atas lima seed.

| Metode | F76P − F9 | F76 − F9 | F76P − F76 (indikator) |
|---|---|---|---|
| FedAvg | 0.116 [0.082; 0.150] | 0.134 [0.113; 0.155] | −0.018 [−0.041; 0.005] |
| FedProx (μ dipilih di validasi) | 0.139 [0.103; 0.175] | 0.141 [0.119; 0.163] | −0.002 [−0.026; 0.021] |
| FedPer | −0.001 [−0.023; 0.020] | −0.002 [−0.031; 0.028] | 0.000 [−0.016; 0.017] |
| Terpusat | 0.026 [0.013; 0.039] | 0.026 [0.014; 0.038] | −0.000 [−0.004; 0.003] |

### 5.2 Normalisasi (RQ3)

Tabel 10 dan Tabel 11 membandingkan statistik lokal dengan bersama. Normalisasi dengan statistik bersama tidak lebih baik daripada normalisasi lokal: MCC gabungan FedAvg berubah sebesar −0.020 (CI 95% −0.082 sampai 0.042) pada F9 dan −0.044 (CI 95% −0.121 sampai 0.034) pada F76P, serta −0.007 dan −0.010 untuk pelatihan terpusat. Namun model bergantung pada statistik tempat ia dilatih: menguji model FedAvg berlatih-lokal dengan statistik bersama mengubah MCC gabungan sebesar −0.354 (CI 95% −0.395 sampai −0.312) (F9) dan −0.179 (CI 95% −0.249 sampai −0.110) (F76P), dan menguji model berlatih-bersama dengan statistik lokal sebesar −0.168 (CI 95% −0.286 sampai −0.049) dan −0.115 (CI 95% −0.185 sampai −0.044); model terpusat menunjukkan penalti ketidakcocokan yang sama (0.825 turun menjadi 0.322 pada F9). Jurang antara pelatihan terpusat dan FedAvg serupa pada kedua normalisasi (0.196 dan 0.209 pada F9), sehingga normalisasi bukan penyebab jurang itu. Klien yang bergabung ke federasi karenanya harus menghitung statistiknya sendiri dari data tanpa label sebelum memakai model.

**Tabel 10.** Normalisasi lokal vs bersama (data bersih, lima seed): MCC gabungan dan MCC klien UNSW. Baris "tidak cocok" diuji dengan statistik berbeda dari yang dipakai saat latih.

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


**Tabel 11.** Kontras normalisasi pada MCC gabungan (data bersih): selisih rata-rata [CI 95%] atas lima seed.

| Kontras | F9 | F76P |
|---|---|---|
| Normalisasi bersama − lokal (FedAvg) | −0.020 [−0.082; 0.042] | −0.044 [−0.121; 0.034] |
| FedAvg dilatih lokal: uji statistik bersama − uji statistik lokal | −0.354 [−0.395; −0.312] | −0.179 [−0.249; −0.110] |
| FedAvg dilatih bersama: uji statistik lokal − uji statistik bersama | −0.168 [−0.286; −0.049] | −0.115 [−0.185; −0.044] |
| Normalisasi bersama − lokal (terpusat) | −0.007 [−0.015; −0.000] | −0.010 [−0.015; −0.006] |
| Terpusat − FedAvg, normalisasi lokal | 0.196 [0.169; 0.223] | 0.106 [0.096; 0.117] |
| Terpusat − FedAvg, normalisasi bersama | 0.209 [0.136; 0.281] | 0.140 [0.072; 0.207] |

### 5.3 Sensitivitas terhadap Pembersihan dan Duplikasi Data

Kesimpulan bertahan pada data asli (Tabel 6), dengan catatan bahwa data asli memuat banyak aliran uji yang identik dengan data latih, baik dalam klien maupun lintas-klien (di bawah). Dengan F76P, Local-routed mencapai 0.891 dan pelatihan terpusat 0.892, dibanding 0.786 untuk FedAvg, 0.835 untuk FedProx, dan 0.866 untuk FedPer. Tingkat kinerja lebih tinggi pada data asli, sejalan dengan aliran uji yang duplikat, dan klien UNSW kembali paling lemah pada model global (0.672 untuk FedAvg). Satu perbedaan: FedProx melampaui FedAvg sebesar 0.116 (CI 95% 0.020 sampai 0.212) pada F9 data asli, di mana FedAvg tidak stabil antar-seed (Tabel 6), sedangkan selisihnya 0.048 pada F76P.

**Audit duplikasi lintas-klien (`jI_03`).** Di atas dan di Lampiran A.5 yang diperiksa adalah duplikasi di dalam satu klien. Audit lintas-klien menghitung, untuk setiap pasangan terurut klien, persen aliran uji yang identik (kecocokan persis) dengan aliran latih klien lain, pada sembilan fitur inti untuk semua pasangan dan pada 76 fitur untuk pasangan CIC. Angka 14.5% pada near-9 di Lampiran A.5 adalah tumpang tindih antar-data-latih, bukan antara uji dan latih klien lain.

*Data bersih (varian utama).* Persen aliran uji yang identik pada sembilan fitur dengan data latih klien lain adalah 4.16% untuk CIC2017, 3.98% untuk CIC2018, dan 0% untuk UNSW, dan 3.43% pada test gabungan. Semuanya di bawah ambang 5% yang ditetapkan sebelum melihat angka, sehingga dampak lintas-klien tidak dianggap material untuk varian bersih; CIC2017 cukup dekat dengan ambang. Kecocokan hanya terjadi antara dua klien CIC (8,292 aliran uji CIC2017 cocok dengan latih CIC2018, dan 9,454 aliran uji CIC2018 dengan latih CIC2017). UNSW tidak punya satu pun kecocokan dengan klien CIC pada kedua arah, sehingga lemahnya UNSW pada model global tidak dapat dijelaskan oleh kebocoran lintas-klien. Pada 76 fitur kecocokan lintas-klien praktis tidak ada (0.05% dan 0.03% aliran uji CIC2017 dan CIC2018), sehingga trek F76P dan F76 hampir tidak terdampak; yang rentan hanya trek F9.

*Sifat kecocokan.* Aliran yang cocok kebanyakan benign (rasio serangan di antara aliran yang cocok 0.024 untuk uji CIC2017 dan 0.110 untuk uji CIC2018, dibanding rasio serangan uji 0.136 dan 0.171) dan labelnya sering tidak sepadan dengan latih: untuk uji CIC2017 terhadap latih CIC2018, 43% berlabel sama, 13% berbeda, dan 44% bercampur (aliran latih dengan vektor sembilan fitur yang sama berlabel bertentangan); untuk uji CIC2018 terhadap latih CIC2017, 77% sama, 10% berbeda, dan 13% bercampur. Banyak kecocokan karenanya adalah tabrakan representasi sembilan fitur, bukan aliran jaringan yang sama, dan karena itu kami tidak membuangnya otomatis. Setelah pembersihan dalam-klien, tabrakan sembilan fitur juga banyak terjadi di dalam klien yang sama: 14.11% (CIC2017) dan 8.91% (CIC2018) aliran uji bersih identik pada sembilan fitur dengan latih klien itu sendiri (0% di UNSW). Ini bukan duplikat pada seluruh fitur asli klien, tetapi akibat memakai hanya sembilan fitur, dan trek F9 karenanya paling mudah "menghafal".

*Data asli (sensitivitas).* Ambang terlampaui: 5.47% (CIC2017) dan 14.23% (CIC2018) aliran uji identik pada sembilan fitur dengan latih klien lain, dan 7.80% pada test gabungan; di dalam klien yang sama 28.30%, 25.08%, dan 47.94% (UNSW). Angka pada data asli, terutama untuk F9, karenanya kemungkinan terlalu optimistis dan tidak dipakai sebagai hasil utama.

*Analisis sensitivitas (`jI_04`).* Karena prediksi tidak disimpan pada eksperimen utama, model trek F9 pada data bersih dilatih ulang dengan kode, seed, data, dan anggaran yang sama, lalu dievaluasi pada tiga kondisi test: seluruh test (516,932 aliran), test tanpa aliran yang identik pada sembilan fitur dengan latih klien lain (499,186), dan test tanpa aliran yang identik dengan latih klien mana pun, termasuk klien sendiri (466,141). Pelatihan ulang mereproduksi eksperimen utama persis (selisih MCC gabungan nol pada 55 pasangan metode dan seed). Kriteria ditetapkan sebelum melihat angka: perubahan material bila MCC gabungan sebuah metode berubah lebih dari 0.02, dan kontras kunci kokoh bila tanda dan status "CI 95% tidak memuat nol" sama di ketiga kondisi.

Tidak ada perubahan yang material: perubahan terbesar adalah +0.016 (FedAvg, tanpa aliran yang identik dengan latih klien mana pun; 0.628 menjadi 0.645), dan perubahan pada metode lain paling besar 0.013. Model global sedikit naik karena aliran yang dibuang kebanyakan benign dan sering berlabel bertentangan; MCC UNSW tidak berubah karena UNSW tidak punya aliran yang terdampak. Delapan dari sembilan kontras kunci kokoh. Pengecualiannya adalah FedPer dikurangi Local-routed pada F9: −0.013 (CI 95% −0.025 sampai −0.001) pada seluruh test menjadi −0.012 (CI 95% −0.025 sampai 0.001) setelah aliran terdampak dibuang, sehingga pada trek F9 FedPer tidak dapat dibedakan dari Local-routed; pada F76P dan F76, yang hampir tidak terdampak, FedPer tetap di bawah Local-routed (−0.038 dan −0.039, kedua CI tidak memuat nol). Kesimpulan bahwa FedAvg dan FedProx berada di bawah Local-routed (sekitar −0.19 sampai −0.20) dan di atas model lokal tunggal terbaik (+0.11 sampai +0.13), dan bahwa FedProx tidak berbeda nyata dari FedAvg pada F9, bertahan di ketiga kondisi.

---

## 6. Diskusi

### 6.1 Interpretasi

**Mengapa model lokal yang dirutekan sebanding dengan pelatihan terpusat.** Tiap klien memiliki data latih yang besar (hingga 100,000 aliran) dan diuji pada distribusinya sendiri, sehingga model lokalnya tidak membutuhkan pengetahuan dari klien lain; agregasi menambah sedikit informasi yang dibutuhkan dan terutama menyatukan satu model untuk semua domain. Penjelasan ini hipotesis: kami tidak menguji skenario data berlabel sedikit atau klien baru. Urutan yang sama berlaku pada MCC gabungan seimbang, yang mengurangi pengaruh perbedaan ukuran test dengan memberi bobot total yang sama pada tiap klien. Namun ukuran ini tidak menghilangkan perbedaan prevalensi kelas maupun prosedur pembuatan split antar-klien: pada F76P, Local-routed 0.811, terpusat 0.802, FedPer 0.745, FedProx 0.708, dan FedAvg 0.662 (pada F9: 0.797, 0.788, 0.781, 0.523, dan 0.513).

**Mengapa model global lemah pada UNSW.** Pada FedAvg dan FedProx klien UNSW mencapai 0.26 sampai 0.51 MCC, dibanding 0.66 untuk model lokalnya sendiri. Tiga kemungkinan penyebab sejalan dengan data kami, dan kami tidak menjalankan eksperimen yang memisahkannya. (i) *Perbedaan ekstraktor.* UNSW hanya berbagi sembilan fitur dengan klien CIC dan bernilai nol pada 67 posisi khusus-CIC, sehingga model global harus melayani dua ekstraktor sekaligus. Sejalan dengan ini, MCC UNSW pada FedAvg naik dari 0.256 (F9) menjadi 0.456 (F76P), tetapi kenaikan itu juga dapat berasal dari pengenalan klien implisit pada masukan zero-padded (Bagian 5.1). (ii) *Fitur proksi.* Dua dari sembilan masukan UNSW adalah proksi yang maknanya berbeda dari fitur CIC, sehingga model bersama dapat mempelajari aturan untuk masukan itu yang cocok bagi klien CIC; trek tanpa keduanya tidak diuji. (iii) *Pergeseran prior kelas.* Split resmi UNSW punya rasio serangan berbeda antara latih dan uji, dan test UNSW paling banyak serangannya (0.502 pada data bersih, dibanding 0.136 dan 0.171). Ini membuat UNSW lebih sulit bagi semua metode: model lokalnya sendiri hanya 0.66, skor lokal terendah. Karena model lokal menghadapi pergeseran yang sama dan tetap jelas melampaui model global, pergeseran itu sendiri tidak menjelaskan jurang antara model lokal dan global. Dua faktor lain mungkin ikut berperan: UNSW punya bobot agregasi terkecil (sekitar 20% data latih), dan ambang keputusan tetap 0.5 untuk semua klien. Kebocoran lintas-klien tersingkir sebagai penyebab, karena tidak ada aliran uji UNSW yang cocok dengan data latih CIC (Bagian 5.3). Kami tidak menetapkan satu penyebab utama.

**Peran identitas klien.** FedPer mencapai MCC gabungan hampir sama dengan pelatihan terpusat, tetapi memakai lapisan pertama milik klien; Local-routed, yang tidak memakai federasi sama sekali, sama baiknya. Keunggulan personalisasi di sini karenanya sebagian besar berasal dari kemampuan membedakan klien, bukan dari pembelajaran bersama. Karena itu kami memperlakukan FedPer sebagai pembanding personal dan tidak menyimpulkan bahwa ia menghasilkan satu model global yang dapat dipakai tanpa identitas klien.

### 6.2 Implikasi Deployment

1. **Bila tiap organisasi mendeteksi lalu lintasnya sendiri dan punya data berlabel cukup,** model lokal sudah memadai pada data ini; nilai FL harus dicari pada skenario lain (klien baru, data berlabel sedikit, atau serangan yang tidak dimiliki satu klien) yang belum kami evaluasi.
2. **Bila satu model bersama tanpa identitas klien dibutuhkan,** FedAvg dan FedProx dengan zero-padding mencapai MCC gabungan yang masih di bawah pelatihan terpusat dan mengorbankan klien yang paling berbeda; MCC per klien dan MCC gabungan seimbang harus dipantau, bukan hanya MCC gabungan.
3. **Praproses spesifik-klien adalah bagian dari sistem.** Yang dideploy adalah praproses spesifik-klien ditambah model global bersama (Bagian 3.7), bukan model yang langsung berlaku di jaringan mana pun. Node baru harus menghitung statistiknya sendiri dari trafik tanpa label, tetapi kami tidak menguji apakah model lalu bekerja pada node yang tidak ikut pelatihan, apakah statistik dari trafik dengan proporsi serangan tak diketahui cukup stabil, atau apakah perlu kalibrasi; menukar atau menggabungkan statistik menurunkan MCC tajam (Bagian 5.2).
4. **Biaya komunikasi moderat (estimasi, bukan pengukuran; lihat Bagian 3.5).** Pada eksperimen baseline, tiap klien mengunggah 76.8 KB per ronde (Lampiran B.3); statistik bersama hanya membutuhkan jumlah, jumlah kuadrat, dan banyaknya sampel per fitur.

5. **Ambang keputusan.** Ambang tunggal 0.5 untuk semua klien membuat model global melewatkan sebagian besar serangan UNSW sambil menjaga false positive tetap rendah; deployment perlu memilih ambang per klien, misalnya pada sedikit data validasi berlabel, dan trade-off antara false positive dan false negative berbeda antar-klien.

### 6.3 Keterbatasan

Pertama, studi memakai tiga klien dan satu MLP kecil; selain probe pada Lampiran A.1, arsitektur lain tidak dijelajahi, dan hasil dapat berbeda pada model lebih besar. Kedua, setelan praproses dan optimizer dipilih dengan probe satu seed pada partisi uji yang sama (sebelum pembersihan); di dalam studi tiga klien hanya μ dan Local-best yang dipilih, pada split validasi. Ketiga, test gabungan berisi aliran tertahan dari jaringan yang ikut pelatihan; ia tidak menunjukkan generalisasi ke jaringan yang belum pernah dilihat. Model juga membutuhkan statistik normalisasi spesifik-klien, sehingga penerapannya pada node baru memerlukan konfigurasi tambahan yang tidak diuji (Bagian 3.7). Keempat, FedPer memakai identitas klien saat inferensi sehingga tidak langsung sebanding dengan model global. Kelima, MCC gabungan membobot klien menurut ukuran test, dan UNSW punya porsi kecil dan rasio serangan berbeda. Keenam, pembagian data tidak seragam: klien CIC memakai pemisahan acak 70/30 terstratifikasi, sedangkan UNSW memakai partisi resmi dengan pergeseran prior (Bagian 3.1). Ketujuh, dua dari sembilan fitur bersama adalah proksi, satuan tidak dikonversi, dan trek tujuh fitur tanpa kedua proksi tidak dijalankan (Bagian 3.2); hanya lima seed yang dipakai. Kedelapan, pembuangan duplikat hanya memakai kecocokan persis dan hanya di dalam satu klien; duplikat hampir-sama tidak diperiksa; duplikasi lintas-klien diaudit (Bagian 5.3) dan tidak material pada data bersih (di bawah ambang 5% yang ditetapkan sebelumnya, walaupun CIC2017 mencapai 4.16%) tetapi material pada data asli, dan tabrakan sembilan fitur (14.11% dan 8.91% aliran uji bersih CIC identik dengan latih klien sendiri pada F9) tidak dibuang dari hasil utama, walaupun analisis sensitivitas menunjukkan bahwa membuangnya tidak mengubah kesimpulan secara material; split bersifat acak, tidak ada split temporal, dan kualitas label tidak diaudit, sehingga angka dalam-dataset mungkin optimistis. Kesembilan, anggaran dan setelan berbeda antar-kelompok eksperimen (Tabel 4), termasuk epoch local-only 15 vs 30. Kesepuluh, normalisasi "site" dipakai untuk model lokal pada klien asing; menguji mereka dengan statistik sendiri bukan bagian studi tiga klien. Kesebelas, kami melaporkan selang atas lima seed yang hanya menangkap keacakan pelatihan karena partisi tetap, dan penyesuaian Holm hanya mencakup 24 kontras primer; kontras lain bersifat eksploratif. Keduabelas, hasil adversarial berasal dari model baseline dan tidak diulang dengan setelan yang lebih kuat. Terakhir, perbandingan dengan studi lain terbatas pada metode (FedAvg, FedProx, FedPer) yang dijalankan ulang pada data kami; nilai MCC yang dilaporkan makalah lain tidak sebanding. Ketigabelas, privasi tidak dievaluasi: FL menghindari berbagi lalu lintas mentah, tetapi parameter model yang dipertukarkan tetap dapat membocorkan informasi tentang data lokal; differential privacy, secure aggregation, dan serangan terhadap pembaruan model (misalnya membership inference, model inversion, atau poisoning) tidak kami evaluasi. Keempatbelas, ambang 0.5 dipakai untuk semua klien; sensitivitas ambang, ambang per klien, dan kalibrasi tidak dievaluasi. Kelimabelas, imputasi median klien CIC memakai statistik seluruh data klien termasuk baris uji tanpa label; semua hasil utama berasal dari prosedur ini dan model tidak dilatih ulang dengan statistik latih-saja. Sel yang diimputasi sedikit (paling banyak 0.016% sel dan 0.55% baris, nol pada UNSW), tetapi dampak pilihan ini terhadap kinerja model belum dikuantifikasi secara independen. Keenambelas, trek F9 bukan himpunan fitur yang setara secara semantik antar-klien (dua proksi, satuan dan alat ekstraksi berbeda); hasil F9 menggambarkan trek ini dan tidak menunjukkan bahwa sifat trafik yang sama diukur di tiap klien. Ketujuhbelas, setiap klien adalah dataset publik beserta lingkungan ekstraksi fiturnya, bukan organisasi nyata yang menjalankan FL; setelan ini hanya meniru heterogenitas lintas-dataset.

### 6.4 Arah Riset

Arah paling mendesak adalah evaluasi FL untuk klien yang bergabung setelah pelatihan dan untuk klien dengan data berlabel sedikit, di mana model lokal lebih lemah; ambang keputusan per klien (misalnya dari sedikit data validasi berlabel) yang dibandingkan dengan ambang tunggal 0.5; pelatihan ulang dengan imputasi dari data latih saja dan trek tujuh fitur tanpa dua proksi; personalisasi dan agregasi sadar-drift yang menyempitkan jurang ke pelatihan terpusat tanpa memakai identitas klien; protokol evaluasi terstandar dengan split temporal dan pelaporan duplikasi; konversi satuan dan validasi semantik fitur; validasi ulang hasil adversarial dengan model yang lebih kuat; dan validasi pada skala klien dan lalu lintas yang lebih dekat ke produksi. Untuk pemilihan model yang menjaga klien terlemah, penelitian lanjutan dapat memaksimalkan MCC gabungan dengan kendala MCC_k ≥ τ untuk setiap klien k, dengan τ ditetapkan secara metodologis sebelum melihat hasil uji (misalnya relatif terhadap MCC model lokal klien itu pada data validasi), bukan dipilih sesudahnya.

---

## 7. Kesimpulan

Kami membandingkan pembelajaran lokal, federated, dan terpusat untuk deteksi intrusi jaringan pada tiga klien heterogen, dengan MCC pada test gabungan sebagai metrik utama.

**Jawaban atas pertanyaan penelitian.**
- **RQ1.** FL jauh lebih baik daripada satu model lokal pada data uji gabungan, tetapi tidak lebih baik daripada model lokal yang dipakai di klien pemiliknya (Local-routed sebanding dengan pelatihan terpusat, tanpa perbedaan signifikan, dan di atas FedAvg dan FedProx; ia juga melampaui FedPer pada 76 fitur, sedangkan pada sembilan fitur selisihnya dengan FedPer tidak kokoh).
- **RQ2.** Di antara model global federated (fokus utama), FedProx hanya sedikit lebih baik daripada FedAvg pada data bersih, dan pelatihan terpusat tetap jelas di atas keduanya. FedPer, pembanding personal, paling dekat dengan pelatihan terpusat tetapi memakai identitas klien dan bukan model global yang dapat dipakai tanpa identitas klien.
- **RQ3.** Zero-padding fitur khusus-CIC membantu FedAvg dan FedProx, dan perolehan itu bukan berasal dari indikator klien. Normalisasi bersama tidak lebih baik daripada lokal, dan model bergantung pada statistik tempat ia dilatih; sistem yang dievaluasi adalah praproses spesifik-klien ditambah model global bersama, bukan model yang langsung dapat dipasang pada jaringan mana pun (Bagian 3.7).
- **RQ4.** MCC gabungan menyembunyikan klien yang lemah: klien UNSW paling lemah pada model global dan porsi test-nya kecil.

**Temuan utama.** (1) Agregasi federated meningkatkan kinerja dibandingkan satu model lokal yang dipaksa mendeteksi semua jaringan. (2) Personalisasi dan pemilihan agregasi sangat memengaruhi MCC gabungan, tetapi metode terbaik membutuhkan identitas klien, dan dengan identitas itu model lokal sudah cukup. (3) Satu model global tidak memberi kinerja merata pada jaringan heterogen, bahkan ketika MCC gabungan tampak baik. Hasil kami tidak menunjukkan bahwa model mana pun dapat digeneralisasi ke jaringan yang tidak ikut federasi; semua evaluasi memakai aliran tertahan dari tiga klien yang ikut pelatihan. Studi ini tidak menawarkan algoritma FL baru; kontribusinya adalah protokol evaluasi dan analisis trade-off antara model global dan model lokal, yang menunjukkan kapan FL bermanfaat bagi NIDS lintas-dataset dan kapan model lokal lebih baik. Pekerjaan lanjutan perlu menguji klien yang bergabung setelah pelatihan dan klien dengan label sedikit, membandingkan ambang per klien dengan ambang tunggal yang dipakai di sini, mengulang studi dengan imputasi dari data latih saja dan tanpa dua fitur proksi, serta memilih model dengan batas kinerja minimum per klien (Bagian 6.4). Skrip dan konfigurasi disediakan untuk reproduksibilitas.

---

## Lampiran A. Eksperimen Dua Klien (Pendukung)

Bagian ini merangkum eksperimen federasi dua klien yang mendahului studi tiga klien dan memotivasi protokolnya. Pada eksperimen ini test set adalah gabungan test kedua klien, dan pasangannya adalah CIC-IDS2017 dan CSE-CIC-IDS2018 (ekstraktor sama, 76 fitur selaras, "near") serta CSE-CIC-IDS2018 dan UNSW-NB15 (ekstraktor berbeda, 9 fitur selaras, "far"); kondisi "near-9" membatasi pasangan near pada sembilan fitur bersama. Seluruh eksperimen di Lampiran A memakai setelan kuat (logaritma bertanda, Adam, lima seed); anggarannya tertera pada Tabel 4.

### A.1 Probe Sensitivitas Backbone

Bagian 6.3 mencatat bahwa pohon gradient-boosted mencapai MCC dalam-domain yang jauh lebih tinggi daripada MLP local-only kami. Untuk menguji apakah MLP sekadar kurang terlatih, kami melatih MLP yang sama dalam satu klien, tanpa federasi, pada lima setelan di empat klien pada sembilan fitur (satu seed), dan membandingkannya dengan pohon gradient-boosted (Tabel 12). Setelan baseline mereproduksi nilai local-only sebelumnya (0.644 dan 0.594 pada CIC2017 dan CIC2018, terhadap 0.645 dan 0.592). Pelatihan SGD lebih lama menambah 0.01–0.07 dan Adam menambah 0.08–0.21. Transformasi logaritma bertanda pada fitur aliran berekor-berat sebelum standardisasi menambah lagi 0.02–0.27, dan jaringan lebih dalam menambah paling banyak 0.01. Dengan transformasi dan Adam, MLP berada dalam 0.025 dari pohon pada setiap klien. Kelemahan baseline karenanya terletak pada praproses dan optimisasi, bukan pada kapasitas model atau informasi fitur. Hasil setelan baseline (Lampiran B.1) memakai setelan baseline (z-score, SGD); Lampiran A.2 dan A.3 mengulang perbandingan utama pada setelan yang lebih kuat. Nilai MCC absolut, dan besarnya beberapa efek, berbeda antara kedua setelan.

**Tabel 12.** MCC dalam-domain MLP pada lima setelan pelatihan dan pohon gradient-boosted (sembilan fitur, satu seed, tanpa federasi). S0: z-score, SGD, 100 epoch; S1: S0 dengan 300 epoch; S2: z-score, Adam; S3: transformasi log bertanda, Adam; S4: S3 dengan jaringan lebih dalam.

| Pasangan | Klien | S0 | S1 | S2 | S3 | S4 | Pohon |
|---|---|---|---|---|---|---|---|
| Far | CIC | 0.537 | 0.604 | 0.634 | 0.902 | 0.903 | 0.911 |
| Far | UNSW | 0.662 | 0.705 | 0.749 | 0.771 | 0.778 | 0.789 |
| Near | CIC2017 | 0.644 | 0.655 | 0.857 | 0.935 | 0.934 | 0.956 |
| Near | CIC2018 | 0.594 | 0.630 | 0.677 | 0.828 | 0.836 | 0.842 |

### A.2 Re-Validasi pada Setelan Kuat

Kami mengulang tiga kondisi (near-76, near-9, dan far-9) pada setelan kuat Lampiran A.1: transformasi logaritma bertanda diikuti z-score dengan statistik latih tiap klien sendiri, Adam (learning rate 10⁻³), 30 ronde dengan satu epoch lokal, dan MLP yang sama (d→128→64→1). Near-9 memakai persis aliran near-76 yang dibatasi pada sembilan fitur. Tiap kondisi memiliki dua klien dengan hingga 100,000 aliran latih masing-masing, dievaluasi pada set uji tertahan (dibatasi 300,000 aliran per klien), pada lima seed {13,42,101,202,303}. Kami membandingkan FedAvg dan FedProx (μ=0.01 dan 0.1) dengan model local-only, MLP terpusat (30 dan 60 epoch, dengan statistik pooled dan dengan statistik tiap klien sendiri), dan pohon gradient-boosted terpusat (tanpa standardisasi per situs) sebagai pembelajar acuan. Model local-only yang diterapkan pada data klien lain dievaluasi dengan dua cara: dengan statistik klien yang diuji ("site") atau dengan statistik pemilik model ("own"). Tabel 13 melaporkan MCC uji-gabungan.

**Tabel 13.** Re-validasi setelan kuat: MCC uji-gabungan (rata-rata ± CI 95%, lima seed). "Site": uji tiap klien dinormalisasi dengan statistik latihnya sendiri; "pooled": statistik digabung dari kedua klien; "own": statistik milik pemilik model.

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

### A.3 Sensitivitas Anggaran Pelatihan

Jurang terhadap pelatihan terpusat pada Lampiran A.2 bisa saja sekadar mencerminkan bahwa FedAvg dilatih dengan sedikit ronde. Karena itu kami menjalankan FedAvg selama 100 ronde dengan lima epoch lokal per ronde (anggaran setelan baseline) dan dengan satu, mencatat MCC gabungan pada ronde 10, 30, 60, dan 100 untuk kondisi, seed, dan praproses yang sama, dan membandingkannya dengan model terpusat yang dilatih 60 epoch. Tabel 14 memberikan hasilnya.

**Tabel 14.** Anggaran pelatihan federated: MCC uji-gabungan pada empat titik (rata-rata ± CI 95%, lima seed). E5 dan E1 adalah lima dan satu epoch lokal per ronde; kolom terakhir adalah model terpusat (60 epoch).

| Kondisi, setelan | Ronde 10 | Ronde 30 | Ronde 60 | Ronde 100 | Terpusat |
|---|---|---|---|---|---|
| Near-76, E5 | 0.766 ± 0.037 | 0.764 ± 0.049 | 0.780 ± 0.029 | 0.778 ± 0.040 | 0.923 ± 0.001 |
| Near-76, E1 | 0.796 ± 0.016 | 0.812 ± 0.010 | 0.804 ± 0.039 | 0.823 ± 0.016 | 0.923 ± 0.001 |
| Near-9, E5 | 0.648 ± 0.060 | 0.708 ± 0.087 | 0.738 ± 0.049 | 0.757 ± 0.042 | 0.868 ± 0.001 |
| Near-9, E1 | 0.694 ± 0.088 | 0.760 ± 0.039 | 0.754 ± 0.027 | 0.784 ± 0.065 | 0.868 ± 0.001 |
| Far-9, E5 | 0.553 ± 0.112 | 0.664 ± 0.111 | 0.677 ± 0.096 | 0.633 ± 0.107 | 0.872 ± 0.010 |
| Far-9, E1 | 0.686 ± 0.076 | 0.717 ± 0.073 | 0.766 ± 0.027 | 0.744 ± 0.066 | 0.872 ± 0.010 |

Tiga pengamatan berikut. Pertama, jurang bertahan pada anggaran terbesar: pada ronde 100, FedAvg dengan lima epoch lokal berada di bawah model terpusat sebesar 0.144 (0.105–0.184), 0.111 (0.068–0.153), dan 0.239 (0.132–0.346) pada near-76, near-9, dan far-9, dan dengan satu epoch lokal sebesar 0.100 (0.084–0.115), 0.084 (0.018–0.149), dan 0.128 (0.064–0.192). Kedua, MLP federated sudah konvergen pada ronde 30: perubahan dari ronde 30 ke ronde 100 berada antara −0.032 dan +0.049, dan tidak ada selang yang mengecualikan nol (misalnya E1 pada near-76: +0.011, −0.002 sampai +0.024). Ketiga, lebih banyak epoch lokal tidak membantu: E5 berada di bawah E1 pada ronde 100 di ketiga kondisi, signifikan pada near-76 (−0.045, −0.087 sampai −0.002), dan pada far-9 E5 menurun dari 0.677 pada ronde 60 menjadi 0.633 pada ronde 100, yang konsisten dengan client drift (kami tidak menguji penjelasan ini secara langsung). Kerugian relatif terhadap pelatihan terpusat tidak tersebar merata. Dengan satu epoch lokal pada ronde 100 (nilai terpusat dari eksekusi Lampiran A.2, seed sama), klien pertama pada pasangan near kehilangan 0.008 (near-76) dan 0.012 (near-9) MCC sementara klien kedua kehilangan 0.163 dan 0.134, sedangkan kedua klien far-9 kehilangan sekitar 0.12.

**Kesetaraan anggaran.** Perbandingan dengan pelatihan terpusat dibuat sepadan dalam jumlah sampel yang diproses dan jumlah pembaruan optimizer (Adam, batch 256). Pada setelan kuat, FedAvg 30 ronde dengan satu epoch lokal memproses seluruh data latih gabungan 30 kali (30 x 200,000 = 6.0 juta sampel pada near-76 dan near-9; 30 x 182,332 = 5.5 juta pada far-9), sama dengan model terpusat 30 epoch; model terpusat 2x (60 epoch) memproses dua kali lipat. Jumlah pembaruan lokal total FedAvg adalah 23,460 (near-76, near-9) dan 21,390 (far-9), sama dengan model terpusat 30 epoch, sedangkan model terpusat 2x melakukan 46,920 dan 42,780. Namun pembaruan FedAvg berlangsung paralel di tiap klien dan lintasan berurutan terpanjang hanya 11,730 langkah per klien sebelum bobot dirata-ratakan, dan keadaan momen Adam diinisialisasi ulang pada setiap ronde, sehingga kesetaraan jumlah langkah tidak berarti kesetaraan lintasan optimisasi. Pada anggaran FedAvg yang jauh lebih besar (100 ronde dengan lima epoch lokal, yaitu 500 lintasan atas data latih gabungan, dibanding 60 epoch untuk model terpusat) jurangnya tetap ada. Model local-only pada dua klien dilatih 15 epoch, setengah dari 30 lintasan FL: pada near ia memproses 3.00 juta sampel dan melakukan 11,730 pembaruan (FedAvg: 6.00 juta dan 23,460), dan pada far 2.73 juta sampel dan 10,695 pembaruan (FedAvg: 5.47 juta dan 21,390). Perbandingan FL dengan local-only pada dua klien (Lampiran A.2) karenanya tidak sepadan dalam anggaran dan selisih yang dilaporkan di sana dapat sebagian mencerminkan anggaran; perbandingan sepadan ada pada eksperimen tiga klien (30 epoch; Bagian 3.3). Pengulangan dua klien dengan local-only 30 epoch belum dilakukan. Kami tidak mencatat waktu tembok pelatihan pada eksperimen setelan kuat, sehingga perbandingan waktu tidak dilaporkan.

### A.4 Uji Normalisasi: Lokal vs Bersama dan Kompatibilitas Model Global

Pada eksperimen utama tiap klien menormalisasi data dengan statistik latihnya sendiri, FedAvg hanya merata-ratakan bobot, dan model global yang sama dijalankan di tiap klien setelah data ujinya dinormalisasi dengan statistik lokal klien itu. Sistem yang kami evaluasi karenanya adalah satu model global dengan preprocessing yang spesifik-klien. Kami menguji dua hal pada tiga kondisi dan setelan kuat yang sama (lima seed). Pertama, FedAvg dengan normalisasi *bersama*: statistik global dihitung lewat agregasi bergaya secure-aggregation (tiap klien hanya mengirim jumlah sampel, jumlah, dan jumlah kuadrat fitur log-bertanda, tanpa data mentah; kami memeriksa bahwa hasilnya sama dengan statistik data gabungan), lalu dipakai untuk latihan dan uji. Kedua, kompatibilitas: model FedAvg lokal diuji dengan statistik klien lain (tukar), statistik gabungan, dan statistik sendiri, sedangkan model FedAvg bersama diuji dengan statistik lokal. Tabel 15 melaporkan MCC uji-gabungan.

**Tabel 15.** Uji normalisasi: MCC uji-gabungan (rata-rata lima seed). Lokal: statistik latih tiap klien; bersama: statistik teragregasi; setiap kolom menyebut statistik yang dipakai saat uji.

| Kondisi | FedAvg lokal, uji lokal | FedAvg lokal, uji tukar | FedAvg lokal, uji gabungan | FedAvg bersama, uji bersama | FedAvg bersama, uji lokal | Terpusat 2x (bersama) |
|---|---|---|---|---|---|---|
| near-76 | 0.808 | 0.622 | 0.716 | 0.776 | 0.784 | 0.923 |
| near-9 | 0.763 | 0.637 | 0.743 | 0.722 | 0.613 | 0.867 |
| far-9 | 0.761 | 0.033 | −0.028 | 0.402 | 0.017 | 0.873 |

Tiga pengamatan berikut. Pertama, normalisasi bersama tidak lebih baik daripada normalisasi lokal. Selisih MCC gabungan FedAvg bersama dikurangi FedAvg lokal adalah −0.032 (CI 95% −0.058 sampai −0.006) pada near-76, −0.041 (−0.097 sampai +0.015) pada near-9, dan −0.360 (−0.526 sampai −0.193) pada far-9. Pada far-9 klien UNSW paling terpukul (−0.366 pada ujinya sendiri). Kedua, model global bergantung pada statistik klien tempat ia dilatih. Menguji model FedAvg lokal dengan statistik klien lain menurunkan MCC gabungan sebesar +0.186 (CI 95% 0.141–0.231), +0.126 (0.062–0.191), dan +0.728 (0.464–0.992) pada near-76, near-9, dan far-9; statistik gabungan menurunkannya sebesar +0.092 (0.046–0.137), +0.020 (−0.042 sampai +0.082), dan +0.789 (0.703–0.875), sejalan dengan hasil Lampiran A.2. Sebaliknya, model yang dilatih dengan statistik bersama kehilangan +0.109 (0.074–0.145) pada near-9 dan +0.384 (0.214–0.555) pada far-9 bila diuji dengan statistik lokal. Karena itu penurunan pada evaluasi pooled bukan sekadar artefak pelaporan: ia menunjukkan bahwa model bersyarat pada preprocessing kliennya, sehingga klien baru perlu menghitung statistiknya sendiri (yang dapat dilakukan dari data tanpa label) sebelum memakai model. Ketiga, jurang ke pelatihan terpusat 2x bukan akibat normalisasi lokal: jurangnya −0.115 (−0.139 sampai −0.090), −0.104, dan −0.112 dengan statistik lokal, tetapi −0.146, −0.145, dan −0.471 dengan statistik bersama. Pada far-9 statistik lokal kemungkinan berperan menyelaraskan skala masukan kedua klien (jarak statistik antar-klien terstandar 0.73, dibanding 0.17–0.18 pada pasangan near), tetapi kami tidak menguji mekanisme ini secara langsung. Satu catatan: FedAvg lokal pada far-9 memberi 0.761 di sini dan 0.711 pada Lampiran A.2 karena aliran acak pelatihan berbeda, sehingga selisih di bawah sekitar 0.05 pada far-9 tidak dapat dianggap pasti.

### A.5 Pemeriksaan Duplikasi

Hasil sebelumnya memakai split acak tanpa pemeriksaan duplikasi. Kami memeriksanya pada tiga kondisi yang sama; duplikat didefinisikan sebagai vektor fitur yang identik. Duplikasi substansial: aliran duplikat dalam split latih sebesar 13% pada near-76, 21–25% pada near-9, dan 19% (klien CIC) serta 47% (UNSW) pada far-9; dalam split uji 15–17%, 27–28%, dan 24% serta 53%. Sebesar 15–16% aliran uji near-76 identik dengan baris latih klien yang sama (near-9 26–29%; far-9 23% dan 48%). Ada kelompok duplikat dengan label bertentangan (hingga 2,209 kelompok pada uji near-9). Tumpang tindih identik antara latih kedua klien kecil pada near-76 (0.1–0.2%) dan nol pada far-9, tetapi 14.5% latih klien kedua near-9 identik dengan latih klien pertama karena hanya sembilan fitur dipakai. Kami mengulang model dengan dua varian latih (asli; deduplikasi, yakni duplikat dalam latih dibuang) dan dua varian uji (asli; bersih, yakni aliran yang identik dengan baris latih mana pun atau duplikat dalam uji dibuang), lima seed. Definisi ini memakai seluruh fitur yang dipakai model (76 atau 9) dan kesamaan nilai persis; duplikat hampir-sama (near-duplicate) tidak diperiksa. Pada sembilan fitur sebagian tabrakan mencerminkan lalu lintas yang memang berulang dan tidak dapat dibedakan oleh fitur itu (terlihat dari kelompok berlabel bertentangan), sehingga deduplikasi dapat membuang pola yang sah, dan angka bersih near-9 dan far-9 perlu ditafsirkan dengan hati-hati. Tabel 16 melaporkan MCC uji-gabungan.

**Tabel 16.** Pemeriksaan duplikasi: MCC uji-gabungan (rata-rata lima seed). Asli: latih dan uji asli; bersih: latih dideduplikasi dan uji dibersihkan. Local-only: dua model satu-klien.

| Kondisi | FedAvg asli | FedAvg bersih | Terpusat asli | Terpusat bersih | Local-only asli | Local-only bersih |
|---|---|---|---|---|---|---|
| near-76 | 0.807 | 0.880 | 0.918 | 0.902 | 0.474 / 0.551 | 0.508 / 0.430 |
| near-9 | 0.709 | 0.807 | 0.862 | 0.875 | 0.459 / 0.599 | 0.531 / 0.661 |
| far-9 | 0.711 | 0.652 | 0.860 | 0.802 | 0.335 / 0.448 | 0.537 / 0.057 |

Empat pengamatan berikut. Pertama, pembersihan tidak menurunkan hasil pada pasangan near: MCC FedAvg naik +0.073 (CI 95% 0.030–0.115) pada near-76 dan +0.098 (0.004–0.192) pada near-9, sebagian besar karena set uji bersih (+0.018 dan +0.050); pada far-9 ia turun −0.059 (−0.161 sampai +0.044). Kedua, keunggulan atas model satu-jaringan bertahan pada near: FedAvg dikurangi local-only terbaik adalah +0.372 (0.303–0.440) pada near-76 dan +0.146 (0.066–0.227) pada near-9, tetapi pada far-9 +0.115 (−0.019 sampai +0.248) dan tidak lagi signifikan. Ketiga, jurang ke pelatihan terpusat menyempit: terpusat dikurangi FedAvg adalah +0.023 (−0.008 sampai +0.054) pada near-76, +0.068 (0.016–0.120) pada near-9, dan +0.150 (0.093–0.208) pada far-9, dibanding +0.111, +0.152, dan +0.149 pada data asli; pada near-76 jurang itu tidak lagi dapat dibedakan dari nol. Kami belum menguji penyebabnya; salah satu penjelasan yang masuk akal adalah bahwa model terpusat paling diuntungkan oleh baris uji yang identik dengan baris latih. Keempat, efek kekayaan fitur bertahan (near-76 dikurangi near-9: +0.073, CI 95% 0.021–0.125, dibanding +0.098 pada data asli), tetapi near-9 kini melampaui far-9 sebesar +0.155 (0.093–0.217), sedangkan pada data asli selisihnya −0.002. Hasil far-9 rapuh terhadap pembersihan: deduplikasi menyusutkan UNSW dari 82 ribu ke 43 ribu aliran, dan FedAvg far-9 yang dilatih pada data terdeduplikasi turun ke 0.399 bila diuji pada uji asli (0.652 pada uji bersih). Pembersihan juga dapat mengubah komposisi kelas dan ukuran data, dan kami tidak memisahkan efek-efek itu.

---

## Lampiran B. Setelan Baseline dan Pengujian Adversarial (Materi Suplemen)

Lampiran ini memuat eksperimen dua klien pada **setelan baseline**, yang dijalankan lebih dulu dan tidak dipakai untuk kesimpulan utama makalah; ia dapat dipindahkan ke materi suplemen bila batas halaman jurnal mengharuskan. Setelan baseline memakai z-score, SGD mini-batch (batch 256, learning rate 0.003), dan lima epoch lokal per ronde selama 100 ronde. Setelan baseline memverifikasi enam klaim representatif: R1 FedAvg vs FedProx; R2 dampak non-IID (sapuan α Dirichlet); R3 kelayakan lintas-dataset; R4 overhead komunikasi dan eksekusi; R5 evasion (FGSM, PGD, JSMA, dievaluasi di ruang fitur sebagai analisis kerentanan batas-atas, bukan transmisi paket); dan R6 adversarial training sebagai pertahanan. Lima seed {13, 42, 101, 202, 303} dipakai untuk R3/R5/R6 dan eksekusi near-domain, dan tiga seed untuk R1/R2. Pada eksekusi far-domain, tiga node adalah tiga instance Amazon EC2 t3.medium yang bertukar bobot lewat Amazon S3; sapuan near-domain dan non-IID dijalankan sebagai simulasi dengan kode FedAvg, normalisasi, dan model yang identik, dan simulasi itu mereproduksi hasil EC2 far-domain persis (MCC gabungan 0.647 ± 0.020).

**Mengapa kesimpulan FL vs terpusat berbeda dari setelan kuat.** Pada setelan baseline FL tampak menyamai atau melampaui pelatihan terpusat, sedangkan pada setelan kuat (Lampiran A.2) terpusat lebih baik. Penyebabnya adalah konfigurasi yang berbeda, bukan kesalahan satu eksperimen: pada baseline pasangan far, local-only dan terpusat dilatih 20 epoch sedangkan FedAvg memproses 25 kali lipat sampel (Tabel 4), dan probe backbone menunjukkan bahwa model baseline kurang terlatih (Lampiran A.1). Kesimpulan tentang FL vs terpusat karenanya diambil dari setelan kuat dan eksperimen tiga klien, bukan dari setelan baseline.

### B.1 Hasil Setelan Baseline: Referensi dan Analisis Sensitivitas

Subbagian ini melaporkan setelan baseline, yang dijalankan lebih dulu. Tingkat absolutnya lebih rendah daripada setelan kuat, dan perbandingan dengan pelatihan terpusat berbalik (Lampiran A.2). Kami mempertahankannya karena analisis normalisasi, kekayaan fitur, dan keseimbangan kelas dijalankan di bawahnya. Anggaran pelatihan setelan baseline tidak seragam antar-metode (Tabel 4): pada pasangan far local-only dan terpusat dilatih 20 epoch, pada pasangan near 100 epoch, sedangkan FedAvg 100 ronde × 5 epoch lokal; hal ini perlu diingat saat membaca perbandingan FL dengan pelatihan terpusat di bawah.

#### B.1.1 Verifikasi Far-Domain (R1–R3)

Tabel 17 merangkum enam klaim pada konfigurasi far-domain; R4 dilaporkan di Lampiran B.3 serta R5 dan R6 di Lampiran B.2.

**Tabel 17.** Verifikasi far-domain atas enam klaim FL-NIDS (setelan baseline).

| Klaim | Hasil lab kami | Berlaku? |
|---|---|---|
| R1 FedProx>FedAvg | 0.572 vs. 0.571, tidak signifikan | Tidak |
| R2 non-IID merugikan FL | CIC turun; UNSW datar | Bergantung domain |
| R3 lintas-dataset sulit | fed. 0.65 vs. terpusat 0.62 | Tidak |
| R4 biaya komunikasi | 300 KB, 16 dtk / ronde | — |
| R5 evasion | ASR 0.91 pada budget 0.1 | Ya |
| R6 adversarial training | CIC naik; UNSW rusak | Bergantung domain |

*R1 (FedProx vs FedAvg): tidak berlaku.* FedAvg dan FedProx tidak dapat dibedakan secara statistik (MCC 0.572 vs 0.571), keduanya konvergen dalam 7–11 ronde (setelan baseline; pada setelan kuat FedProx membantu secara tidak konsisten, Lampiran A.2).

*R2 (dampak non-IID): bergantung domain.* Pada Client-CIC, MCC stabil pada α tinggi dan turun menjadi 0.387 pada α=0.1 dengan simpangan baku besar; pada Client-UNSW ia datar atau naik. Rata-rata CIC didorong oleh satu eksekusi: pada α=0.1 dua dari tiga seed memperoleh 0.57–0.59 dan satu runtuh ke MCC 0 (model degeneratif yang memprediksi satu kelas). Tindak lanjut yang menukar rasio serangan (CIC dinaikkan ke 55%, UNSW diturunkan ke 17%, protokol sama, tiga seed) tidak mereproduksi asimetri itu sebagai selisih penurunan rata-rata: penurunan dari α=100 ke α=0.1 adalah 0.07 untuk CIC pada 55% dan 0.02 untuk UNSW pada 17%. Eksekusi runtuh (MCC di bawah 0.1) hanya terjadi pada rasio serangan rendah (3 dari 24 eksekusi versus 0 dari 24; Fisher p=0.23), yang bersifat sugestif tetapi tidak signifikan dengan tiga seed. Karena itu kami melaporkan asimetri CIC–UNSW sebagai pengamatan keruntuhan sesekali pada non-IID ekstrem, dan kami tidak menetapkan rasio serangan sebagai penyebabnya.

*R3 (FL lintas-dataset sulit): tidak berlaku di bawah protokol yang konsisten.* Di bawah protokol normalisasi-konsisten, model federated mencapai MCC uji-gabungan 0.647 ± 0.020 (lima seed; CIC 0.533, UNSW 0.610). Model terpusat mencapai 0.565 ± 0.028 (norm. pooled) dan 0.616 ± 0.012 (norm. per-domain), sehingga pada normalisasi yang sepadan model federated sedikit tetapi konsisten lebih baik (selisih +0.031, Welch p=0.009). Model satu-jaringan (local-only) gagal ditransfer: dilatih pada CIC ia mencapai 0.226 pada set gabungan, dilatih pada UNSW hanya 0.010. Yang krusial, model federated yang sama yang dievaluasi dengan statistik pooled yang tidak konsisten dengan pelatihannya turun menjadi 0.229 ± 0.228, tidak menentu antar-seed—ini menunjukkan model bergantung pada statistik klien tempat ia dilatih (Lampiran A.4), bukan kegagalan pembelajaran (Gambar 3). Pada setelan kuat perbandingan dengan pelatihan terpusat berbalik (Lampiran A.2).

![Gambar 3](figure-fed/fig_results.png)

*Gambar 3.* Far-domain: (a) dampak non-IID berbeda antar-domain (R2); (b) FL lintas-dataset pada set uji gabungan (R3). Batang galat: simpangan baku (a), CI 95% (b).

#### B.1.2 Pasangan Near-Domain: Ekstraktor Sama, Fitur Lebih Kaya

Ketika kedua klien berbagi ekstraktor (CIC-IDS2017 dan CSE-CIC-IDS2018, 76 fitur), ruang fitur jauh lebih kaya dan rasio serangan serupa (19.3% vs 23.8%), tidak seperti kasus far-domain (16.9% vs 55.1%). Tabel 18 melaporkan partisi dan Tabel 19 hasilnya, dengan protokol normalisasi-konsisten yang sama.

**Tabel 18.** Partisi near-domain (CICFlowMeter 2017 vs 2018, 76 fitur).

| Klien (split) | Total | Serangan | Rasio |
|---|---|---|---|
| CIC2017 (latih) | 100{,}000 | 19{,}261 | 0.193 |
| CIC2017 (uji) | 239{,}997 | 46{,}226 | 0.193 |
| CIC2018 (latih) | 100{,}000 | 23{,}829 | 0.238 |
| CIC2018 (uji) | 299{,}997 | 71{,}487 | 0.238 |

Model federated mencapai MCC uji-gabungan 0.851 ± 0.010, di atas nilai far-domain (0.647; Lampiran B.1.3 menunjukkan selisih ini bukan karena kedekatan domain) dan sedikit di atas baseline terpusat (0.828), sementara model local-only kembali gagal ditransfer (0.433 dan 0.598 pada set gabungan, padahal sekitar 0.86 pada domainnya sendiri). Model federated yang sama pada evaluasi pooled turun menjadi 0.536—ketergantungan pada statistik klien muncul kembali. Gambar 4(a) memvisualisasikan ini. Pada non-IID, Gambar 4(b) menunjukkan kedua dataset stabil sampai α=0.5 lalu turun pada α≤0.1, dengan variansi meledak pada titik ekstrem; efeknya lebih seragam antar-dataset dibanding far-domain.

**Tabel 19.** MCC uji-gabungan near-domain (rata-rata ± CI 95%, lima seed).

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

#### B.1.3 Ablasi Terkontrol-Fitur

Pasangan near-domain mencapai MCC lebih tinggi daripada pasangan far-domain, tetapi kedua pasangan berbeda dalam domain dan jumlah fitur (76 vs 9). Untuk memisahkan kedua faktor kami mengulang federasi near-domain hanya dengan sembilan fitur yang mendefinisikan ruang far-domain (nama kolom yang sama setelah pencocokan alias); semua setelan lain identik: model, FedAvg, 100 ronde, lima seed, dan protokol normalisasi-konsisten. Tabel 20 melaporkan hasilnya.

**Tabel 20.** Ablasi terkontrol-fitur: MCC uji-gabungan (rata-rata ± CI 95%, lima seed). Local-only: dua model satu-klien.

| Pasangan | Fitur | Federated | Terpusat | Local-only |
|---|---|---|---|---|
| Near (2017+2018) | 76 | 0.851 ± 0.010 | 0.828 ± 0.017 | 0.433 / 0.598 |
| Near (2017+2018) | 9 | 0.537 ± 0.022 | 0.435 ± 0.012 | 0.444 / 0.430 |
| Far (2018+UNSW) | 9 | 0.647 ± 0.020 | 0.565 ± 0.028 | 0.226 / 0.010 |
| Far, UNSW 17% | 9 | 0.614 ± 0.002 | – | – |

Mengurangi pasangan near-domain dari 76 ke 9 fitur menurunkan MCC gabungan federated dari 0.851 ke 0.537 ± 0.022 (Welch p<10⁻⁷ pada lima seed). Pada sembilan fitur yang sama, pasangan near-domain *lebih rendah* daripada pasangan far-domain (0.537 vs 0.647, p<10⁻⁵). Kekayaan fitur karenanya menjelaskan selisih 0.65→0.85, sedangkan kedekatan domain, sebagaimana diukur oleh ekstraktor bersama, tidak. Federasi mempertahankan keunggulannya pada sembilan fitur: ia melampaui pelatihan terpusat (0.435 dengan normalisasi pooled dan 0.372 dengan normalisasi lokal) dan kedua model local-only (0.444 dan 0.430); perbandingan dengan pelatihan terpusat berbalik pada setelan kuat (Lampiran A.2). Kedua pasangan juga berbeda dalam keseimbangan kelas: UNSW-NB15 didominasi serangan (55.1%). Untuk menguji apakah ini menjelaskan keunggulan far-domain, kami mengulang federasi far-domain dalam simulasi dengan UNSW disampel ulang menjadi 17% serangan (latih dan uji), dekat dengan pasangan near-domain (baris terakhir Tabel 20). MCC gabungan turun hanya dari 0.647 ke 0.614 ± 0.002 (−0.033, p=0.01), yang menyumbang sekitar 30% dari selisih 0.11 terhadap pasangan near-domain pada sembilan fitur. Sisa 0.077 (p<10⁻³) tidak dijelaskan oleh rasio serangan. Ia juga tidak dijelaskan oleh separabilitas dalam-dataset: pohon gradient-boosted per klien memisahkan serangan dari aliran benign hampir sama baiknya di setiap klien pada sembilan fitur (AUC 0.957–0.998; UNSW 0.983 terhadap 0.998 dan 0.957 pada dua klien near-domain), sehingga selisihnya tetap tidak terjelaskan. Per klien, rasio UNSW yang lebih rendah bahkan menaikkan CIC (0.533 ke 0.610), sehingga keseimbangan kelas mitra memengaruhi klien lainnya.

Untuk mengganti label near/far dengan pengukuran, kami menghitung rata-rata jarak Wasserstein-1 per-fitur antara set latih kedua klien (winsorized pada persentil 1–99 dan distandardisasi dengan statistik pooled). Pada sembilan fitur yang sama, pasangan far-domain sekitar dua kali lebih jauh daripada near-domain (0.455 terhadap 0.235; 0.205 dengan 76 fitur), namun federasi far-domain bernilai lebih tinggi. Jarak terukur karenanya tidak memprediksi kualitas federated di sini. Pengklasifikasi domain memisahkan setiap pasangan hampir sempurna (AUC 0.978–1.000), sehingga bahkan pasangan near-domain jauh dari terdistribusi identik dan statistik ini tidak membedakan antar-pasangan.

### B.2 Ketahanan Adversarial pada Model Baseline

Hasil ini berasal dari model baseline (MCC 0.647), bukan setelan kuat, dan merupakan pengamatan sekunder. Kami tidak mengulanginya pada setelan kuat.

*R5 (evasion): berlaku.* Kami menyatakan model ancaman secara eksplisit: serangan beroperasi pada ruang fitur aliran tabular dengan asumsi white-box, dan perturbasi dipotong per fitur ke persentil 1–99 data latihnya tetapi *tidak* dibatasi untuk menjaga konsistensi protokol antar-fitur (misalnya mengubah durasi aliran tanpa menurunkan ulang jumlah byte dan paket yang sesuai). ASR kami karenanya merupakan ukuran *kerentanan ruang-fitur sebagai batas atas kasus terburuk*, bukan kemampuan dikirimkannya paket; kami tidak mengklaim aliran terperturbasi dapat dikirim di kawat. Pembingkaian ini disengaja: ia mengisolasi seberapa rapuh permukaan keputusan yang dipelajari, terlepas dari upaya rekayasa yang dibutuhkan penyerang untuk mewujudkan aliran semacam itu. Pada basis yang sehat (recall 0.61, MCC 0.647), pada ε=0.1 ASR mencapai 0.89 (FGSM) dan 0.91 (PGD); untuk ε≥0.2 ASR paling sedikit 0.98 dan MCC menjadi negatif. JSMA, yang hanya mengubah dua fitur, lebih lemah (ASR 0.37–0.91).

*R6 (adversarial training): bergantung domain.* Pada CIC ia membantu (MCC di bawah PGD 0.149→0.500, ASR 0.74→0.13), tetapi pada UNSW MCC bersih turun dari 0.610 ke 0.170 dan recall dari 0.70 ke 0.10. Kami menelaahnya di Lampiran B.4.

### B.3 Overhead Komunikasi dan Eksekusi

Setiap unggahan klien berukuran 76.8 KB, sehingga lalu lintas agregator sekitar 300 KB per ronde; 100 ronde memakan sekitar 27 menit (sekitar 16 detik per ronde termasuk sinkronisasi S3). Biaya finansial tidak kami ukur.

### B.4 Adversarial Training pada Model Baseline: Sebuah Hipotesis

R6 bergantung domain, dan kami menelaah mekanismenya dengan membandingkan distribusi skor keputusan model bersih dan model hasil adversarial training pada lima seed (Gambar 5). Adversarial training menggeser skor keputusan global secara seragam ke arah "serangan", yang membantu CIC tetapi merugikan UNSW karena kedua domain mulai dari titik yang berbeda. Pada CIC rata-rata skor serangan naik dari 0.534 ke 0.751, mendorong serangan melewati ambang 0.5 dan menaikkan recall dari 0.48 ke 0.91. Pada UNSW rata-rata skor serangan justru *turun* dari 0.687 ke 0.325, melewati ambang ke arah sebaliknya, sehingga recall runtuh dari 0.70 ke 0.10 dan porsi aliran yang ditandai sebagai serangan turun dari 0.49 ke 0.07. Alasan yang masuk akal adalah bahwa contoh FGSM dari kedua klien diagregasi menjadi satu model global lewat FedAvg sementara tiap klien memakai z-score lokalnya sendiri, sehingga arah yang memperbaiki CIC dapat berlawanan dengan arah yang dibutuhkan UNSW, dan model global dapat lebih condong ke CIC, yang serangannya lebih sulit dideteksi. Degradasi ini karenanya bukan ketidakstabilan acak: ia konsisten antar-seed dan bertepatan dengan pergeseran skor di atas. Kami menafsirkannya sebagai *konflik arah pembaruan lintas-domain di bawah pertahanan statis yang seragam*, tetapi kami belum menguji penjelasan ini dengan ablasi (misalnya adversarial training pada satu klien saja, atau variasi rasio dan budget adversarial), sehingga ia tetap hipotesis yang didukung oleh distribusi skor, bukan penyebab yang terbukti.

![Gambar 5](figure-fed/fig_unsw_degradation.png)

*Gambar 5.* Distribusi skor keputusan (benign vs serangan), bersih vs adversarial training, per domain. Setelah adversarial training skor serangan UNSW bergeser di bawah ambang 0.5 dan tidak lagi terdeteksi.

---

## Ketersediaan Data dan Kode

Dataset yang dipakai bersifat publik [35, 36]. Skrip, notebook, konfigurasi, dan berkas hasil tersedia dari penulis dan akan dirilis di repositori publik saat publikasi.

## Pernyataan Penggunaan AI Generatif dan Teknologi Berbantuan AI

Dalam penyusunan karya ini penulis memakai alat berbantuan AI untuk penyusunan awal kode, penyuntingan bahasa, dan penataan ulang naskah. Semua eksperimen dijalankan oleh penulis, semua angka berasal dari eksekusi tersebut, dan penulis telah meninjau serta bertanggung jawab penuh atas isinya.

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

[31] B. McMahan, E. Moore, D. Ramage, S. Hampson, and B. A. y Arcas, "Communication-Efficient Learning of Deep Networks from Decentralized Data," in Proc. 20th Int. Conf. Artificial Intelligence and Statistics (AISTATS), PMLR vol. 54, 2017, pp. 1273–1282.

[32] T. Li, A. K. Sahu, M. Zaheer, M. Sanjabi, A. Talwalkar, and V. Smith, "Federated Optimization in Heterogeneous Networks," in Proc. Machine Learning and Systems (MLSys), vol. 2, 2020, pp. 429–450.

[33] M. G. Arivazhagan, V. Aggarwal, A. K. Singh, and S. Choudhary, "Federated Learning with Personalization Layers," arXiv:1912.00818, 2019, doi: 10.48550/arXiv.1912.00818.

[34] D. P. Kingma and J. Ba, "Adam: A Method for Stochastic Optimization," in Proc. Int. Conf. Learning Representations (ICLR), 2015, arXiv:1412.6980.

[35] I. Sharafaldin, A. H. Lashkari, and A. A. Ghorbani, "Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization," in Proc. Int. Conf. Information Systems Security and Privacy (ICISSP), 2018, pp. 108–116.

[36] N. Moustafa and J. Slay, "UNSW-NB15: A comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set)," in Proc. Military Communications and Information Systems Conf. (MilCIS), 2015, pp. 1–6, doi: 10.1109/MilCIS.2015.7348942.

[37] D. Chicco and G. Jurman, "The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation," BMC Genomics, vol. 21, art. no. 6, 2020, doi: 10.1186/s12864-019-6413-7.

[38] A. Rakotomamonjy, M. Vono, H. J. Medina Ruiz, and L. Ralaivola, "Personalised Federated Learning On Heterogeneous Feature Spaces," arXiv:2301.11447, 2023, doi: 10.48550/arXiv.2301.11447.

[39] M. Sarhan, S. Layeghy, and M. Portmann, "Towards a Standard Feature Set for Network Intrusion Detection System Datasets," Mobile Networks and Applications, vol. 27, no. 1, pp. 357–370, 2022.

[40] L. D'Hooge, T. Wauters, B. Volckaert, and F. De Turck, "Inter-dataset generalization strength of supervised machine learning methods for intrusion detection," Journal of Information Security and Applications, vol. 54, art. no. 102564, 2020.

[41] M. Cantone, C. Marrocco, and A. Bria, "Machine Learning in Network Intrusion Detection: A Cross-Dataset Generalization Study," IEEE Access, vol. 12, pp. 144491–144509, 2024.
