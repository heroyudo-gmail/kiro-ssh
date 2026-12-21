# Paper 7 — Supplementary Material (Appendix A & B)

**Judul bahasa Indonesia**

Paper 7 — Materi Pendukung (Lampiran A dan B)

> Dipisahkan dari paper7.md agar naskah utama mengikuti struktur artikel jurnal.

## Appendix A. Two-Client Experiments (Supporting)

Bagian ini merangkum eksperimen federasi dua klien yang mendahului studi tiga klien dan memotivasi protokolnya. Pada eksperimen ini test set adalah gabungan test kedua klien, dan pasangannya adalah CIC-IDS2017 dan CSE-CIC-IDS2018 (ekstraktor sama, 76 fitur selaras, "near") serta CSE-CIC-IDS2018 dan UNSW-NB15 (ekstraktor berbeda, 9 fitur selaras, "far"); kondisi "near-9" membatasi pasangan near pada sembilan fitur bersama. Seluruh eksperimen di Lampiran A memakai setelan kuat (logaritma bertanda, Adam, lima seed); anggarannya tertera pada Tabel 4.

### A.1 Backbone Sensitivity Probe

Bagian 6.3 mencatat bahwa pohon gradient-boosted mencapai MCC dalam-domain yang jauh lebih tinggi daripada MLP local-only kami. Untuk menguji apakah MLP sekadar kurang terlatih, kami melatih MLP yang sama dalam satu klien, tanpa federasi, pada lima setelan di empat klien pada sembilan fitur (satu seed), dan membandingkannya dengan pohon gradient-boosted (Tabel 12). Setelan baseline mereproduksi nilai local-only sebelumnya (0.644 dan 0.594 pada CIC2017 dan CIC2018, terhadap 0.645 dan 0.592). Pelatihan SGD lebih lama menambah 0.01–0.07 dan Adam menambah 0.08–0.21. Transformasi logaritma bertanda pada fitur aliran berekor-berat sebelum standardisasi menambah lagi 0.02–0.27, dan jaringan lebih dalam menambah paling banyak 0.01. Dengan transformasi dan Adam, MLP berada dalam 0.025 dari pohon pada setiap klien. Kelemahan baseline karenanya terletak pada praproses dan optimisasi, bukan pada kapasitas model atau informasi fitur. Hasil setelan baseline (Lampiran B.1) memakai setelan baseline (z-score, SGD); Lampiran A.2 dan A.3 mengulang perbandingan utama pada setelan yang lebih kuat. Nilai MCC absolut, dan besarnya beberapa efek, berbeda antara kedua setelan.

**Tabel 12.** MCC dalam-domain MLP pada lima setelan pelatihan dan pohon gradient-boosted (sembilan fitur, satu seed, tanpa federasi). S0: z-score, SGD, 100 epoch; S1: S0 dengan 300 epoch; S2: z-score, Adam; S3: transformasi log bertanda, Adam; S4: S3 dengan jaringan lebih dalam.

| Pasangan | Klien | S0 | S1 | S2 | S3 | S4 | Pohon |
|---|---|---|---|---|---|---|---|
| Far | CIC | 0.537 | 0.604 | 0.634 | 0.902 | 0.903 | 0.911 |
| Far | UNSW | 0.662 | 0.705 | 0.749 | 0.771 | 0.778 | 0.789 |
| Near | CIC2017 | 0.644 | 0.655 | 0.857 | 0.935 | 0.934 | 0.956 |
| Near | CIC2018 | 0.594 | 0.630 | 0.677 | 0.828 | 0.836 | 0.842 |

### A.2 Re-Validation under the Stronger Setting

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

### A.3 Training Budget Sensitivity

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

### A.4 Normalization Test: Local vs. Shared and Global Model Compatibility

Pada eksperimen utama tiap klien menormalisasi data dengan statistik latihnya sendiri, FedAvg hanya merata-ratakan bobot, dan model global yang sama dijalankan di tiap klien setelah data ujinya dinormalisasi dengan statistik lokal klien itu. Sistem yang kami evaluasi karenanya adalah satu model global dengan preprocessing yang spesifik-klien. Kami menguji dua hal pada tiga kondisi dan setelan kuat yang sama (lima seed). Pertama, FedAvg dengan normalisasi *bersama*: statistik global dihitung lewat agregasi bergaya secure-aggregation (tiap klien hanya mengirim jumlah sampel, jumlah, dan jumlah kuadrat fitur log-bertanda, tanpa data mentah; kami memeriksa bahwa hasilnya sama dengan statistik data gabungan), lalu dipakai untuk latihan dan uji. Kedua, kompatibilitas: model FedAvg lokal diuji dengan statistik klien lain (tukar), statistik gabungan, dan statistik sendiri, sedangkan model FedAvg bersama diuji dengan statistik lokal. Tabel 15 melaporkan MCC uji-gabungan.

**Tabel 15.** Uji normalisasi: MCC uji-gabungan (rata-rata lima seed). Lokal: statistik latih tiap klien; bersama: statistik teragregasi; setiap kolom menyebut statistik yang dipakai saat uji.

| Kondisi | FedAvg lokal, uji lokal | FedAvg lokal, uji tukar | FedAvg lokal, uji gabungan | FedAvg bersama, uji bersama | FedAvg bersama, uji lokal | Terpusat 2x (bersama) |
|---|---|---|---|---|---|---|
| near-76 | 0.808 | 0.622 | 0.716 | 0.776 | 0.784 | 0.923 |
| near-9 | 0.763 | 0.637 | 0.743 | 0.722 | 0.613 | 0.867 |
| far-9 | 0.761 | 0.033 | −0.028 | 0.402 | 0.017 | 0.873 |

Tiga pengamatan berikut. Pertama, normalisasi bersama tidak lebih baik daripada normalisasi lokal. Selisih MCC gabungan FedAvg bersama dikurangi FedAvg lokal adalah −0.032 (CI 95% −0.058 sampai −0.006) pada near-76, −0.041 (−0.097 sampai +0.015) pada near-9, dan −0.360 (−0.526 sampai −0.193) pada far-9. Pada far-9 klien UNSW paling terpukul (−0.366 pada ujinya sendiri). Kedua, model global bergantung pada statistik klien tempat ia dilatih. Menguji model FedAvg lokal dengan statistik klien lain menurunkan MCC gabungan sebesar +0.186 (CI 95% 0.141–0.231), +0.126 (0.062–0.191), dan +0.728 (0.464–0.992) pada near-76, near-9, dan far-9; statistik gabungan menurunkannya sebesar +0.092 (0.046–0.137), +0.020 (−0.042 sampai +0.082), dan +0.789 (0.703–0.875), sejalan dengan hasil Lampiran A.2. Sebaliknya, model yang dilatih dengan statistik bersama kehilangan +0.109 (0.074–0.145) pada near-9 dan +0.384 (0.214–0.555) pada far-9 bila diuji dengan statistik lokal. Karena itu penurunan pada evaluasi pooled bukan sekadar artefak pelaporan: ia menunjukkan bahwa model bersyarat pada preprocessing kliennya, sehingga klien baru perlu menghitung statistiknya sendiri (yang dapat dilakukan dari data tanpa label) sebelum memakai model. Ketiga, jurang ke pelatihan terpusat 2x bukan akibat normalisasi lokal: jurangnya −0.115 (−0.139 sampai −0.090), −0.104, dan −0.112 dengan statistik lokal, tetapi −0.146, −0.145, dan −0.471 dengan statistik bersama. Pada far-9 statistik lokal kemungkinan berperan menyelaraskan skala masukan kedua klien (jarak statistik antar-klien terstandar 0.73, dibanding 0.17–0.18 pada pasangan near), tetapi kami tidak menguji mekanisme ini secara langsung. Satu catatan: FedAvg lokal pada far-9 memberi 0.761 di sini dan 0.711 pada Lampiran A.2 karena aliran acak pelatihan berbeda, sehingga selisih di bawah sekitar 0.05 pada far-9 tidak dapat dianggap pasti.

### A.5 Duplication Check

Hasil sebelumnya memakai split acak tanpa pemeriksaan duplikasi. Kami memeriksanya pada tiga kondisi yang sama; duplikat didefinisikan sebagai vektor fitur yang identik. Duplikasi substansial: aliran duplikat dalam split latih sebesar 13% pada near-76, 21–25% pada near-9, dan 19% (klien CIC) serta 47% (UNSW) pada far-9; dalam split uji 15–17%, 27–28%, dan 24% serta 53%. Sebesar 15–16% aliran uji near-76 identik dengan baris latih klien yang sama (near-9 26–29%; far-9 23% dan 48%). Ada kelompok duplikat dengan label bertentangan (hingga 2,209 kelompok pada uji near-9). Tumpang tindih identik antara latih kedua klien kecil pada near-76 (0.1–0.2%) dan nol pada far-9, tetapi 14.5% latih klien kedua near-9 identik dengan latih klien pertama karena hanya sembilan fitur dipakai. Kami mengulang model dengan dua varian latih (asli; deduplikasi, yakni duplikat dalam latih dibuang) dan dua varian uji (asli; bersih, yakni aliran yang identik dengan baris latih mana pun atau duplikat dalam uji dibuang), lima seed. Definisi ini memakai seluruh fitur yang dipakai model (76 atau 9) dan kesamaan nilai persis; duplikat hampir-sama (near-duplicate) tidak diperiksa. Pada sembilan fitur sebagian tabrakan mencerminkan lalu lintas yang memang berulang dan tidak dapat dibedakan oleh fitur itu (terlihat dari kelompok berlabel bertentangan), sehingga deduplikasi dapat membuang pola yang sah, dan angka bersih near-9 dan far-9 perlu ditafsirkan dengan hati-hati. Tabel 16 melaporkan MCC uji-gabungan.

**Tabel 16.** Pemeriksaan duplikasi: MCC uji-gabungan (rata-rata lima seed). Asli: latih dan uji asli; bersih: latih dideduplikasi dan uji dibersihkan. Local-only: dua model satu-klien.

| Kondisi | FedAvg asli | FedAvg bersih | Terpusat asli | Terpusat bersih | Local-only asli | Local-only bersih |
|---|---|---|---|---|---|---|
| near-76 | 0.807 | 0.880 | 0.918 | 0.902 | 0.474 / 0.551 | 0.508 / 0.430 |
| near-9 | 0.709 | 0.807 | 0.862 | 0.875 | 0.459 / 0.599 | 0.531 / 0.661 |
| far-9 | 0.711 | 0.652 | 0.860 | 0.802 | 0.335 / 0.448 | 0.537 / 0.057 |

Empat pengamatan berikut. Pertama, pembersihan tidak menurunkan hasil pada pasangan near: MCC FedAvg naik +0.073 (CI 95% 0.030–0.115) pada near-76 dan +0.098 (0.004–0.192) pada near-9, sebagian besar karena set uji bersih (+0.018 dan +0.050); pada far-9 ia turun −0.059 (−0.161 sampai +0.044). Kedua, keunggulan atas model satu-jaringan bertahan pada near: FedAvg dikurangi local-only terbaik adalah +0.372 (0.303–0.440) pada near-76 dan +0.146 (0.066–0.227) pada near-9, tetapi pada far-9 +0.115 (−0.019 sampai +0.248) dan tidak lagi signifikan. Ketiga, jurang ke pelatihan terpusat menyempit: terpusat dikurangi FedAvg adalah +0.023 (−0.008 sampai +0.054) pada near-76, +0.068 (0.016–0.120) pada near-9, dan +0.150 (0.093–0.208) pada far-9, dibanding +0.111, +0.152, dan +0.149 pada data asli; pada near-76 jurang itu tidak lagi dapat dibedakan dari nol. Kami belum menguji penyebabnya; salah satu penjelasan yang masuk akal adalah bahwa model terpusat paling diuntungkan oleh baris uji yang identik dengan baris latih. Keempat, efek kekayaan fitur bertahan (near-76 dikurangi near-9: +0.073, CI 95% 0.021–0.125, dibanding +0.098 pada data asli), tetapi near-9 kini melampaui far-9 sebesar +0.155 (0.093–0.217), sedangkan pada data asli selisihnya −0.002. Hasil far-9 rapuh terhadap pembersihan: deduplikasi menyusutkan UNSW dari 82 ribu ke 43 ribu aliran, dan FedAvg far-9 yang dilatih pada data terdeduplikasi turun ke 0.399 bila diuji pada uji asli (0.652 pada uji bersih). Pembersihan juga dapat mengubah komposisi kelas dan ukuran data, dan kami tidak memisahkan efek-efek itu.

---

## Appendix B. Baseline Setting and Adversarial Testing (Supplementary Material)

Lampiran ini memuat eksperimen dua klien pada **setelan baseline**, yang dijalankan lebih dulu dan tidak dipakai untuk kesimpulan utama makalah; ia dapat dipindahkan ke materi suplemen bila batas halaman jurnal mengharuskan. Setelan baseline memakai z-score, SGD mini-batch (batch 256, learning rate 0.003), dan lima epoch lokal per ronde selama 100 ronde. Setelan baseline memverifikasi enam klaim representatif: R1 FedAvg vs FedProx; R2 dampak non-IID (sapuan α Dirichlet); R3 kelayakan lintas-dataset; R4 overhead komunikasi dan eksekusi; R5 evasion (FGSM, PGD, JSMA, dievaluasi di ruang fitur sebagai analisis kerentanan batas-atas, bukan transmisi paket); dan R6 adversarial training sebagai pertahanan. Lima seed {13, 42, 101, 202, 303} dipakai untuk R3/R5/R6 dan eksekusi near-domain, dan tiga seed untuk R1/R2. Pada eksekusi far-domain, tiga node adalah tiga instance Amazon EC2 t3.medium yang bertukar bobot lewat Amazon S3; sapuan near-domain dan non-IID dijalankan sebagai simulasi dengan kode FedAvg, normalisasi, dan model yang identik, dan simulasi itu mereproduksi hasil EC2 far-domain persis (MCC gabungan 0.647 ± 0.020).

**Mengapa kesimpulan FL vs terpusat berbeda dari setelan kuat.** Pada setelan baseline FL tampak menyamai atau melampaui pelatihan terpusat, sedangkan pada setelan kuat (Lampiran A.2) terpusat lebih baik. Penyebabnya adalah konfigurasi yang berbeda, bukan kesalahan satu eksperimen: pada baseline pasangan far, local-only dan terpusat dilatih 20 epoch sedangkan FedAvg memproses 25 kali lipat sampel (Tabel 4), dan probe backbone menunjukkan bahwa model baseline kurang terlatih (Lampiran A.1). Kesimpulan tentang FL vs terpusat karenanya diambil dari setelan kuat dan eksperimen tiga klien, bukan dari setelan baseline.

### B.1 Baseline Setting Results: Reference and Sensitivity Analysis

Subbagian ini melaporkan setelan baseline, yang dijalankan lebih dulu. Tingkat absolutnya lebih rendah daripada setelan kuat, dan perbandingan dengan pelatihan terpusat berbalik (Lampiran A.2). Kami mempertahankannya karena analisis normalisasi, kekayaan fitur, dan keseimbangan kelas dijalankan di bawahnya. Anggaran pelatihan setelan baseline tidak seragam antar-metode (Tabel 4): pada pasangan far local-only dan terpusat dilatih 20 epoch, pada pasangan near 100 epoch, sedangkan FedAvg 100 ronde × 5 epoch lokal; hal ini perlu diingat saat membaca perbandingan FL dengan pelatihan terpusat di bawah.

#### B.1.1 Far-Domain Verification (R1–R3)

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

*R3 (FL lintas-dataset sulit): tidak berlaku di bawah protokol yang konsisten.* Di bawah protokol normalisasi-konsisten, model federated mencapai MCC uji-gabungan 0.647 ± 0.020 (lima seed; CIC 0.533, UNSW 0.610). Model terpusat mencapai 0.565 ± 0.028 (norm. pooled) dan 0.616 ± 0.012 (norm. per-domain), sehingga pada normalisasi yang sepadan model federated sedikit tetapi konsisten lebih baik (selisih +0.031, Welch p=0.009). Model satu-jaringan (local-only) gagal ditransfer: dilatih pada CIC ia mencapai 0.226 pada set gabungan, dilatih pada UNSW hanya 0.010. Yang krusial, model federated yang sama yang dievaluasi dengan statistik pooled yang tidak konsisten dengan pelatihannya turun menjadi 0.229 ± 0.228, tidak menentu antar-seed—ini menunjukkan model bergantung pada statistik klien tempat ia dilatih (Lampiran A.4), bukan kegagalan pembelajaran (Gambar 5). Pada setelan kuat perbandingan dengan pelatihan terpusat berbalik (Lampiran A.2).

![Gambar 5](figure-fed/fig_results.png)

*Gambar 5.* Far-domain: (a) dampak non-IID berbeda antar-domain (R2); (b) FL lintas-dataset pada set uji gabungan (R3). Batang galat: simpangan baku (a), CI 95% (b).

#### B.1.2 Near-Domain Pair: Same Extractor, Richer Features

Ketika kedua klien berbagi ekstraktor (CIC-IDS2017 dan CSE-CIC-IDS2018, 76 fitur), ruang fitur jauh lebih kaya dan rasio serangan serupa (19.3% vs 23.8%), tidak seperti kasus far-domain (16.9% vs 55.1%). Tabel 18 melaporkan partisi dan Tabel 19 hasilnya, dengan protokol normalisasi-konsisten yang sama.

**Tabel 18.** Partisi near-domain (CICFlowMeter 2017 vs 2018, 76 fitur).

| Klien (split) | Total | Serangan | Rasio |
|---|---|---|---|
| CIC2017 (latih) | 100{,}000 | 19{,}261 | 0.193 |
| CIC2017 (uji) | 239{,}997 | 46{,}226 | 0.193 |
| CIC2018 (latih) | 100{,}000 | 23{,}829 | 0.238 |
| CIC2018 (uji) | 299{,}997 | 71{,}487 | 0.238 |

Model federated mencapai MCC uji-gabungan 0.851 ± 0.010, di atas nilai far-domain (0.647; Lampiran B.1.3 menunjukkan selisih ini bukan karena kedekatan domain) dan sedikit di atas baseline terpusat (0.828), sementara model local-only kembali gagal ditransfer (0.433 dan 0.598 pada set gabungan, padahal sekitar 0.86 pada domainnya sendiri). Model federated yang sama pada evaluasi pooled turun menjadi 0.536—ketergantungan pada statistik klien muncul kembali. Gambar 6(a) memvisualisasikan ini. Pada non-IID, Gambar 6(b) menunjukkan kedua dataset stabil sampai α=0.5 lalu turun pada α≤0.1, dengan variansi meledak pada titik ekstrem; efeknya lebih seragam antar-dataset dibanding far-domain.

**Tabel 19.** MCC uji-gabungan near-domain (rata-rata ± CI 95%, lima seed).

| Model | Gabungan | CIC2017 | CIC2018 |
|---|---|---|---|
| Federated (norm. lokal) | 0.851 ± 0.010 | 0.895 | 0.821 |
| Terpusat (norm. pooled) | 0.828 ± 0.017 | 0.847 | 0.815 |
| Terpusat (norm. lokal) | 0.572 ± 0.122 | 0.806 | 0.421 |
| Local-only [CIC2017] | 0.433 ± 0.085 | 0.865 | 0.076 |
| Local-only [CIC2018] | 0.598 ± 0.025 | 0.047 | 0.837 |
| Federated (evaluasi pooled) | 0.536 ± 0.038 | 0.732 | 0.380 |

![Gambar 6](figure-fed/fig_neardomain.png)

*Gambar 6.* Near-domain: (a) federated vs terpusat vs local-only pada set uji gabungan; (b) dampak non-IID (MCC vs konsentrasi Dirichlet). Batang galat: CI 95% (a), simpangan baku (b).

#### B.1.3 Feature-Controlled Ablation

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

### B.2 Adversarial Robustness on the Baseline Model

Hasil ini berasal dari model baseline (MCC 0.647), bukan setelan kuat, dan merupakan pengamatan sekunder. Kami tidak mengulanginya pada setelan kuat.

*R5 (evasion): berlaku.* Kami menyatakan model ancaman secara eksplisit: serangan beroperasi pada ruang fitur aliran tabular dengan asumsi white-box, dan perturbasi dipotong per fitur ke persentil 1–99 data latihnya tetapi *tidak* dibatasi untuk menjaga konsistensi protokol antar-fitur (misalnya mengubah durasi aliran tanpa menurunkan ulang jumlah byte dan paket yang sesuai). ASR kami karenanya merupakan ukuran *kerentanan ruang-fitur sebagai batas atas kasus terburuk*, bukan kemampuan dikirimkannya paket; kami tidak mengklaim aliran terperturbasi dapat dikirim di kawat. Pembingkaian ini disengaja: ia mengisolasi seberapa rapuh permukaan keputusan yang dipelajari, terlepas dari upaya rekayasa yang dibutuhkan penyerang untuk mewujudkan aliran semacam itu. Pada basis yang sehat (recall 0.61, MCC 0.647), pada ε=0.1 ASR mencapai 0.89 (FGSM) dan 0.91 (PGD); untuk ε≥0.2 ASR paling sedikit 0.98 dan MCC menjadi negatif. JSMA, yang hanya mengubah dua fitur, lebih lemah (ASR 0.37–0.91).

*R6 (adversarial training): bergantung domain.* Pada CIC ia membantu (MCC di bawah PGD 0.149→0.500, ASR 0.74→0.13), tetapi pada UNSW MCC bersih turun dari 0.610 ke 0.170 dan recall dari 0.70 ke 0.10. Kami menelaahnya di Lampiran B.4.

### B.3 Communication and Execution Overhead

Setiap unggahan klien berukuran 76.8 KB, sehingga lalu lintas agregator sekitar 300 KB per ronde; 100 ronde memakan sekitar 27 menit (sekitar 16 detik per ronde termasuk sinkronisasi S3). Biaya finansial tidak kami ukur.

### B.4 Adversarial Training on the Baseline Model: A Hypothesis

R6 bergantung domain, dan kami menelaah mekanismenya dengan membandingkan distribusi skor keputusan model bersih dan model hasil adversarial training pada lima seed (Gambar 7). Adversarial training menggeser skor keputusan global secara seragam ke arah "serangan", yang membantu CIC tetapi merugikan UNSW karena kedua domain mulai dari titik yang berbeda. Pada CIC rata-rata skor serangan naik dari 0.534 ke 0.751, mendorong serangan melewati ambang 0.5 dan menaikkan recall dari 0.48 ke 0.91. Pada UNSW rata-rata skor serangan justru *turun* dari 0.687 ke 0.325, melewati ambang ke arah sebaliknya, sehingga recall runtuh dari 0.70 ke 0.10 dan porsi aliran yang ditandai sebagai serangan turun dari 0.49 ke 0.07. Alasan yang masuk akal adalah bahwa contoh FGSM dari kedua klien diagregasi menjadi satu model global lewat FedAvg sementara tiap klien memakai z-score lokalnya sendiri, sehingga arah yang memperbaiki CIC dapat berlawanan dengan arah yang dibutuhkan UNSW, dan model global dapat lebih condong ke CIC, yang serangannya lebih sulit dideteksi. Degradasi ini karenanya bukan ketidakstabilan acak: ia konsisten antar-seed dan bertepatan dengan pergeseran skor di atas. Kami menafsirkannya sebagai *konflik arah pembaruan lintas-domain di bawah pertahanan statis yang seragam*, tetapi kami belum menguji penjelasan ini dengan ablasi (misalnya adversarial training pada satu klien saja, atau variasi rasio dan budget adversarial), sehingga ia tetap hipotesis yang didukung oleh distribusi skor, bukan penyebab yang terbukti.

![Gambar 7](figure-fed/fig_unsw_degradation.png)

*Gambar 7.* Distribusi skor keputusan (benign vs serangan), bersih vs adversarial training, per domain. Setelah adversarial training skor serangan UNSW bergeser di bawah ambang 0.5 dan tidak lagi terdeteksi.

