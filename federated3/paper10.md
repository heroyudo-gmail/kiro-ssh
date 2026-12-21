# Keandalan Prediksi dan Konsistensi Penjelasan Model Deteksi Intrusi dalam Pembelajaran Federatif Berkelanjutan

**Judul bahasa Inggris**

Trust and Explanation Consistency in Federated Continual Network Intrusion Detection under Distribution Shift

Politeknik Elektronika Negeri Surabaya (PENS), Surabaya, Indonesia

## Abstrak

Perubahan penjelasan model deteksi intrusi dapat terjadi meskipun keputusan klasifikasinya tetap sama. Kami menguji apakah perubahan tersebut membantu memperkirakan kualitas prediksi model global pada fase berikutnya. Tiga dataset CIC mewakili tiga klien persisten dalam simulasi pembelajaran federatif berkelanjutan. Kami membandingkan atribusi Integrated Gradients pada panel tetap dengan kinerja pada trafik bergulir dalam lima skenario komposisi kelas, masing-masing selama 20 fase dengan lima inisialisasi. Pada 750 prakiraan berpasangan, penambahan atribusi pada pemantau berbasis riwayat kesalahan, perubahan skor, dan pergeseran fitur menghasilkan galat absolut rata-rata 0,008172 dibandingkan 0,008127 tanpa atribusi. Interval kepercayaan 95% untuk selisih galat mencakup nol (−0,00029 hingga 0,00029). Dengan kapasitas satu pemeriksaan per putaran, pemantau dengan atribusi menemukan 136 dari 347 pembaruan yang meningkatkan skor Brier, sedangkan pembandingnya menemukan 148. Pemantau berbasis riwayat dan perubahan skor menemukan 151 kasus. Tiga skenario tambahan menguji urutan hari, kemunculan lokal keluarga HOIC dan pergeseran ukuran paket. Secara keseluruhan, 40 rangkaian mencakup 800 fase pelatihan. Pada lima urutan awal, penambahan atribusi meningkatkan galat prakiraan tingkat serangan terlewat pada model global, personal, dan replay. Nilai diagnostik atribusi belum disertai manfaat prakiraan yang konsisten.

**Kata kunci** — deteksi intrusi jaringan, pembelajaran federatif berkelanjutan, konsistensi penjelasan, Integrated Gradients, skor Brier.

## 1. Pendahuluan

Sebuah organisasi memperbarui detektor intrusinya dengan model global hasil pembelajaran bersama. Sebelum pembaruan, model memberi probabilitas serangan 0,92 pada suatu aliran. Sesudah pembaruan, probabilitasnya 0,91. Kedua versi menghasilkan peringatan yang sama. Namun, versi pertama terutama mempertimbangkan pola paket maju, sedangkan versi kedua lebih dipengaruhi lalu lintas balik. Apakah perubahan ini patut memicu pemeriksaan lebih lanjut?

Contoh ilustratif tersebut memperlihatkan tiga hal yang perlu dibedakan. **Kesepakatan prediksi** menunjukkan apakah dua model memberikan keputusan yang sama. **Konsistensi penjelasan** menunjukkan seberapa mirip pola kontribusi fitur ketika kedua model menerima masukan yang sama. **Keandalan prediksi** dinilai dari kesesuaian skor dan keputusan dengan label aktual setelah label tersedia. Dua model dapat sepakat, memberi penjelasan serupa, dan sama-sama salah.

Persoalan ini penting ketika beberapa jaringan berbagi pembaruan model. Rata-rata kinerja seluruh klien dapat membaik sementara satu klien mengalami peningkatan serangan terlewat. Sebaliknya, penjelasan model personal dapat berbeda dari model global karena karakteristik jaringan lokal memang berbeda. Menyamakan setiap perbedaan dengan penurunan keandalan berpotensi menghasilkan terlalu banyak peringatan pemantauan.

Penelitian ini menempatkan **klien, versi model, dan fase evaluasi** sebagai satuan analisis. Pertanyaan utamanya adalah apakah perubahan penjelasan pada kasus acuan yang tetap memberi informasi tambahan tentang kualitas prediksi pada trafik berikutnya, setelah perubahan skor dan riwayat kesalahan diperhitungkan.

### 1.1 Rumusan masalah

| Kode | Pertanyaan penelitian | Bukti yang diperlukan |
|---|---|---|
| RQ1 | Seberapa besar perbedaan penjelasan model lokal, global, dan personal pada aliran yang sama? | Perbandingan berpasangan per klien, termasuk saat keputusan model tetap sama |
| RQ2 | Apakah perubahan atribusi mendahului penurunan kualitas prediksi pada fase berikutnya? | Prakiraan di luar fase pelatihan dibandingkan dengan pemantau berbasis skor dan riwayat kesalahan |
| RQ3 | Apakah hubungan tersebut bertahan ketika distribusi trafik, jenis pembaruan, atau titik acuan atribusi berubah? | Kontrol tanpa pergeseran, perubahan bertahap dan mendadak, serta analisis sensitivitas |
| RQ4 | Pada kapasitas pemeriksaan yang sama, apakah informasi atribusi membantu menemukan lebih banyak pembaruan yang merugikan klien? | Proporsi penurunan yang terjangkau, alarm pemantauan palsu, dan biaya komputasi |

### 1.2 Kontribusi penelitian

1. Memisahkan perubahan penjelasan akibat pergantian model dari perubahan akibat komposisi trafik melalui panel acuan tetap dan panel trafik bergulir.
2. Menguji nilai tambahan atribusi terhadap pembanding yang sudah mengetahui perubahan probabilitas, ketidaksepakatan model, dan riwayat kinerja yang tersedia.
3. Membedakan kemampuan menjelaskan penurunan yang telah terjadi dari kemampuan memperkirakan penurunan pada fase yang belum diamati.
4. Menyusun ringkasan keandalan per sumber yang membedakan hasil terukur, prakiraan, dan batas waktu informasi.

## 2. Penelitian terkait dan posisi penelitian

### 2.1 Pembelajaran federatif dan personalisasi

FedAvg menggabungkan pembaruan dari klien tanpa memusatkan seluruh contoh latih [1]. Ketika distribusi antarklien berbeda, model global perlu dinilai pada setiap klien. Penelitian personalisasi seperti Ditto [2] menunjukkan pentingnya mempertimbangkan kinerja individual dalam pembelajaran federatif. Dalam konteks deteksi intrusi, perbandingan lokal dan global juga perlu memperhitungkan prevalensi serangan serta konsekuensi kegagalan pada tiap jaringan.

Dalam pembelajaran berkelanjutan, pembaruan pada fase baru dapat mengubah perilaku model terhadap trafik yang sebelumnya telah dikenali. Penelitian ini mengikuti beberapa versi model secara berurutan. Pengujian ulang pada aliran lama mengukur perubahan perilaku model, sedangkan pengujian pada aliran baru mengukur kualitas prediksi setelah pembaruan.

### 2.2 Kalibrasi dan perubahan distribusi

Kalibrasi mengukur kesesuaian probabilitas dengan frekuensi kejadian aktual [3]. Kualitas estimasi ketidakpastian dapat berubah ketika distribusi data bergeser [4]. Dalam NIDS, model dapat memberikan keyakinan tinggi pada keputusan yang salah atau pada masukan yang berbeda dari data latih [5]. Evaluasi lintas dataset juga menunjukkan pentingnya membatasi klaim generalisasi pada kondisi yang benar-benar diuji [6].

Kami akan memisahkan tiga keluaran. Brier score mengukur kualitas probabilitas secara keseluruhan. Diagram reliabilitas dan *expected calibration error* (ECE) memeriksa kalibrasi. Proporsi serangan terlewat dan alarm palsu mengukur konsekuensi pada ambang keputusan tertentu. Perubahan salah satu ukuran tidak otomatis menyiratkan perubahan searah pada ukuran lain.

### 2.3 Konsistensi penjelasan

*Integrated Gradients* (IG) mengatribusikan perubahan keluaran jaringan saraf terhadap perbedaan antara masukan dan titik acuan [7]. Pemilihan titik acuan memengaruhi interpretasi kontribusi sehingga perbandingan antarversi memerlukan acuan yang konsisten.

Mougan dkk. [8] mengkaji perubahan distribusi penjelasan antara data asal dan data baru. Dalam pembelajaran federatif, Wasif dkk. [9] mengembangkan xFedAlign untuk mengoordinasikan atribusi lokal dan global. Kedua arah penelitian ini memotivasi pengujian yang lebih spesifik pada detektor intrusi. Ketika pola kontribusi berubah, apakah informasi tersebut membantu memilih versi model yang perlu diperiksa sebelum label trafik berikutnya tersedia?

### 2.4 Kesenjangan penelitian

| Fokus literatur | Aspek yang menjadi dasar | Pengujian dalam penelitian ini |
|---|---|---|
| Agregasi dan personalisasi [1,2] | Perbedaan model lokal, global dan personal | Apakah perbedaan atribusi tetap terlihat ketika kelas prediksi sama? |
| Ketidakpastian dan kalibrasi [3–5] | Skor model dapat kehilangan keandalan | Apakah atribusi menambah informasi setelah skor dan kesalahan terdahulu tersedia? |
| Evaluasi lintas dataset [6] | Kualitas prediksi bergantung pada lingkungan tujuan | Apakah manfaat pemantauan tersebar di seluruh klien atau terkonsentrasi pada satu sumber? |
| Pergeseran penjelasan [8] | Distribusi penjelasan dapat berubah | Apakah pergeseran tetap terukur pada aliran yang identik dan mendahului penurunan berikutnya? |
| Penyelarasan atribusi federatif [9] | Hubungan penjelasan lokal dan global | Apakah ketidakkonsistenan berguna sebagai indikator pemantauan tanpa memaksa penjelasan menjadi seragam? |

Fokus pengujian terletak pada perbandingan nilai prakiraan sinyal atribusi dalam urutan pembaruan federatif. Manfaatnya harus terlihat pada fase yang belum digunakan untuk membentuk pemantau. Korelasi pada fase yang sama hanya mendukung diagnosis retrospektif.

### 2.5 Posisi terhadap studi terdahulu

Dalam pembelajaran federatif berkelanjutan, transfer parameter antarklien [14], distilasi pengetahuan [15], serta replay berbasis contoh dan generatif [16,17] menawarkan cara berbeda untuk mempertahankan pengetahuan. Survei [18] membahas perubahan distribusi pada sistem terdistribusi. Personalisasi dan optimasi pada klien heterogen [19,20] juga dapat mengubah hubungan antara model lokal dan global. Karena itu, kami menguji pemantau yang sama setelah tiga jenis pembaruan. M4 merupakan kontrol replay sederhana. Hasilnya tidak dapat dianggap sebagai evaluasi langsung algoritma [14–17].

Kajian XAI federatif [21,32] menempatkan cara menghasilkan dan mengevaluasi penjelasan sebagai dua persoalan yang berkaitan. Studi SAGE federatif [22] sangat dekat dengan pertanyaan penelitian ini karena menganalisis distribusi atribusi per klien untuk mendeteksi pergeseran. Penelitian mengenai penalaran kausal pada deteksi intrusi IoT [23] dan Federated SHAP [33] memberi konteks lain mengenai jenis penjelasan yang dibutuhkan. Berbeda dengan tujuan interpretasi satu prediksi [26], kegunaan suatu penjelasan sebagai sinyal pemantauan harus dinilai pada hasil yang belum tersedia. Uji kewajaran dan sensitivitas [24,25] memotivasi penggunaan model beku, acuan alternatif, dan kontrol dengan jumlah prediktor yang sama.

| Studi | Informasi yang dianalisis | Perbandingan yang kami lakukan |
|---|---|---|
| Explanation Shift [8] | Pergeseran distribusi penjelasan | Aliran tetap saat versi model berganti |
| Penyelarasan global–lokal [9] | Hubungan atribusi antarmodel | Mengukur ketidaksepakatan tanpa mengubah tujuan pelatihan |
| SAGE federatif [22] | Pergeseran distribusi atribusi fitur per klien | Menilai galat prakiraan satu fase ke depan setelah perubahan skor diperhitungkan |
| Failing Loudly [27] | Deteksi perubahan distribusi masukan | Memisahkan pergeseran masukan dari penurunan kualitas model |
| Estimasi kinerja dari skor dan kesepakatan [28,29] | Informasi prediktif tanpa label target | Menguji tambahan informasi IG di atas skor dan riwayat label tertunda |
| Penelitian ini | Pembaruan berkelanjutan, atribusi berpasangan dan label tertunda | Menghubungkan prakiraan dengan pemilihan satu atau dua klien pada anggaran tetap |

Tabel ini membandingkan fokus studi, tanpa mengklaim prioritas historis. Literatur evaluasi deteksi intrusi [30,31] juga mengingatkan bahwa keterwakilan trafik dan mutu dataset membatasi interpretasi hasil. Kami memisahkan evaluasi berdasarkan hari dari simulasi prevalensi untuk memperjelas batas tersebut.

## 3. Metodologi

### 3.1 Audit awal data

Kami memeriksa delapan berkas NPZ lokal. Setiap berkas berisi matriks fitur X, label biner y, dan daftar nama fitur feats. Ketiga dataset CIC [10–12] memiliki 76 nama fitur dalam urutan yang sama. Panel UNSW-NB15 [13] memiliki sembilan fitur. Tabel berikut merupakan inventaris sebelum penetapan partisi eksperimen.

| Dataset | Fitur | Baris latih | Serangan latih | Baris uji | Serangan uji |
|---|---:|---:|---:|---:|---:|
| CIC-IDS2017 | 76 | 100.000 | 19.261 | 239.997 | 46.226 |
| CSE-CIC-IDS2018 | 76 | 100.000 | 23.829 | 299.997 | 71.487 |
| CIC-DDoS2019 | 76 | 100.000 | 92.479 | 210.000 | 179.649 |
| UNSW-NB15 | 9 | 82.332 | 45.332 | 175.341 | 119.341 |

**Audit irisan fitur.** Kami menghitung hash setiap baris menggunakan 76 fitur dalam urutan tersimpan, tanpa label dan indeks baris. Hitungan dilakukan dalam masing-masing dataset. Baris uji yang memiliki padanan latih mencakup kemunculan berulang. Kolom terakhir menghitung vektor unik sesudah mengeluarkan padanan latih.

| Dataset | Vektor latih unik | Vektor uji unik | Baris uji dengan padanan latih | Vektor uji unik tanpa padanan latih |
|---|---:|---:|---:|---:|
| CIC-IDS2017 | 86.877 | 204.066 | 36.216 | 199.382 |
| CSE-CIC-IDS2018 | 87.063 | 247.682 | 49.343 | 237.629 |
| CIC-DDoS2019 | 35.970 | 59.676 | 112.549 | 56.829 |

Irisan vektor mengindikasikan potensi optimisme evaluasi. Kesamaan fitur tidak membuktikan bahwa dua baris berasal dari sesi jaringan yang sama. Kami mengeluarkan vektor lintas klien dan konflik label pada setiap partisi, menyisakan satu salinan tiap vektor, serta mengecualikan dari pengujian semua vektor yang muncul di berkas latih awal. UNSW-NB15 dikeluarkan karena skema fiturnya berbeda.

| Klien | Latih tersaring | Serangan latih | Uji tersaring | Serangan uji |
|---|---:|---:|---:|---:|
| K1 · CIC-IDS2017 | 86.788 | 11.571 | 199.153 | 27.208 |
| K2 · CSE-CIC-IDS2018 | 86.784 | 16.756 | 236.947 | 40.498 |
| K3 · CIC-DDoS2019 | 35.968 | 28.896 | 56.827 | 30.167 |

### 3.2 Klien dan urutan simulasi

Setiap klien mempertahankan identitas dataset sepanjang simulasi. Kami membagi data latih secara berstrata dengan seed 42 menjadi 70% untuk pelatihan, 15% cadangan kalibrasi dan 15% sumber panel acuan. Cadangan kalibrasi tidak digunakan. Ambang klasifikasi tetap 0,5. Dari setiap sumber acuan kami memilih 256 aliran yang sama sepanjang eksperimen.

Setiap fase memuat 1.000 aliran latih dan 1.000 aliran uji per klien. Pengambilan dilakukan tanpa pengembalian di dalam satu urutan. Panel dapat digunakan kembali lintas urutan dan tetap sama antarulangan pelatihan. Proporsi dasar serangan K1, K2 dan K3 masing-masing 15%, 25% dan 78%.

| Urutan | Proporsi serangan selama 20 fase |
|---|---|
| S0 | Proporsi dasar tetap pada semua klien |
| S1 | Semua klien berubah linier dari 10 poin persentase di bawah hingga 10 poin di atas proporsi dasar |
| S2K1, S2K2, S2K3 | Hanya klien yang disebut berubah. Proporsinya 10 poin di atas dasar pada fase 6–13 dan 10 poin di bawah dasar pada fase lainnya |

Urutan ini menguji perubahan prevalensi secara terkendali. Fase simulasi tidak mewakili tanggal pengamatan atau kemunculan keluarga serangan baru.

### 3.3 Pembaruan model

Kami menerapkan transformasi logaritmik bertanda log(1 + |x|) dikalikan tanda x. Standardisasi menggunakan rerata dan simpangan baku gabungan 3.000 contoh latih fase pertama, kemudian nilai dibatasi pada [−8, 8]. Statistik awal dihitung terpusat dalam simulasi. Jaringan saraf memiliki 76 masukan, dua lapisan ReLU berukuran 128 dan 64, serta keluaran sigmoid. Setiap epoch lokal menggunakan Adam dengan laju belajar 0,001 dan ukuran batch 256. Status Adam diatur ulang setiap epoch.

| Model | Aturan pelatihan |
|---|---|
| M0 | Model global M2 fase pertama yang dibekukan |
| M1 | Model lokal berkelanjutan dengan lima epoch per fase |
| M2 | FedAvg [1] dengan lima putaran per fase, satu epoch lokal per putaran dan bobot sama untuk ketiga klien |
| M3 | Salinan M2 terkini dengan tambahan satu epoch lokal per klien |
| M4 | Pelatihan federatif dengan memori lokal hingga 500 contoh historis yang dipilih melalui reservoir sampling |

M3 dan M4 memerlukan pekerjaan tambahan. Perbandingan ini tidak menyamakan biaya komputasi. Lima seed pelatihan (42, 13, 101, 202, 303) menghasilkan 25 rangkaian atau 500 fase pelatihan. Model setelah fase t dinilai pada data uji t+1 sebelum pembaruan berikutnya. Versi terakhir tidak memiliki panel uji lanjutan.

### 3.4 Pengukuran penjelasan

Kami menghitung Integrated Gradients [7] pada logit dengan 32 titik tengah dan acuan median fitur latih fase pertama masing-masing klien. Untuk setiap aliran yang sama, kami membandingkan M1 dan M3 terhadap M2 serta dua versi M2 berturutan. Jarak atribusi adalah setengah norma L1 selisih dua vektor bertanda yang masing-masing dinormalisasi dengan norma L1. Kami juga mengukur indeks Jaccard lima fitur dengan atribusi absolut terbesar dan kesamaan tanda fitur yang beririsan dengan magnitudo di atas 10⁻⁸. Jarak diringkas dengan median per panel. Analisis sensitivitas memakai seed 42.

### 3.5 Prakiraan dengan label tertunda

Target utama adalah skor Brier M2 pada fase t+1, yaitu rerata kuadrat selisih probabilitas serangan dan label biner. Nilai lebih rendah menunjukkan kesalahan probabilitas yang lebih kecil. Pada akhir t, pemantau dapat menggunakan trafik tanpa label hingga t dan label evaluasi hingga t−1. Batas ini berlaku untuk pemantauan. Data pelatihan tiap fase tetap berlabel.

| Pemantau | Informasi yang digunakan |
|---|---|
| B0 | Skor Brier terakhir sebagai prakiraan langsung |
| B1 | Skor terakhir, rerata tiga skor terakhir, selisih skor terbaru dan terlama dari tiga fase tersebut, serta indikator klien |
| B2 | B1 ditambah rerata perubahan absolut probabilitas dan proporsi perubahan keputusan antarversi, serta selisih absolut probabilitas dan ketidaksepakatan kelas M1 dengan M2 |
| B3 | B2 ditambah median jarak Wasserstein satu dimensi dari 76 fitur trafik fase t terhadap data latih awal klien |
| B4 | B3 ditambah median dan persentil ke-90 jarak atribusi antarversi M2, Jaccard, dan kesamaan tanda |
| B5 | Kontrol B4 dengan pengacakan pasangan aliran pada atribusi versi terkini |

B1–B5 menggunakan regresi ridge terpisah untuk setiap urutan dan seed, dengan standardisasi dari riwayat yang tersedia dan penalti 10. Untuk t dari 10 hingga 19, data pemantau mencakup tiga klien dengan waktu asal prakiraan 5 hingga t−2. Dengan demikian tersedia 12 hingga 39 pasangan latih. Prakiraan Brier dibatasi pada [0, 1]. Galat absolut rata-rata (MAE) dihitung pada fase 11–20 dengan bobot sama untuk setiap kombinasi klien, fase, urutan dan seed.

### 3.6 Pemeriksaan dan ketidakpastian

Target kedua ialah selisih Brier versi t dikurangi versi t−1 pada panel uji t+1 yang identik. Nilai positif menandakan pembaruan yang merugikan menurut ukuran ini. B3 dan B4 memprakirakan selisih secara terpisah, sedangkan B0 memakai selisih terakhir yang tersedia. Setiap putaran memilih satu klien dengan prakiraan selisih tertinggi, termasuk ketika semua prakiraan negatif.

Untuk membandingkan MAE B4 dan B3, kami mengambil ulang blok melingkar tiga fase sebanyak 2.000 kali dengan indeks fase yang sama untuk seluruh klien, urutan dan seed. Persentil 2,5 dan 97,5 membentuk interval eksploratif. Hanya ada sepuluh fase evaluasi, sehingga 750 pasangan tidak dapat dianggap sebagai 750 replikasi independen.

### 3.7 Perluasan skenario pada klien K2

Kami mencocokkan vektor K2 terhadap sepuluh CSV harian CSE-CIC-IDS2018 berdasarkan hash 64 bit dari 76 fitur yang disusun dalam urutan yang sama. Tanggal berasal dari nama berkas dan keluarga serangan dari label asli. Kami membuang pemetaan yang menghasilkan lebih dari satu pasangan tanggal dan label. Pencocokan ini merekonstruksi metadata pada tingkat vektor dan tidak membuktikan kesamaan sesi. K1 dan K3 mengikuti S0.

| Skenario tambahan | Rancangan | Batas interpretasi |
|---|---|---|
| S3 · Urutan hari | Tanggal 14, 15, 16, 20, 21, 28 Februari serta 1 dan 2 Maret 2018 menyumbang berturut-turut 2, 2, 3, 3, 3, 2, 2 dan 3 fase. Panel acuan berasal dari hari pertama. | Tanggal 22 dan 23 Februari dikeluarkan karena contoh serangan sangat sedikit. Urutan di dalam hari diacak. Dua fase berurutan dapat berasal dari hari yang sama. |
| S4 · Keluarga tertahan | Serangan HOIC dikeluarkan dari panel acuan dan sepuluh fase awal K2. Mulai fase 11, semua 250 contoh serangan per panel K2 berasal dari HOIC. | Keterbaruan berlaku lokal pada K2. Hanya evaluasi fase 11 mendahului paparan pelatihan pertama pada HOIC. Fase 12–20 mengukur adaptasi. |
| S5 · Pergeseran fitur | Dalam tiap kelas K2, contoh diurutkan menurut ukuran paket rata-rata. Separuh bawah diacak untuk fase 1–10 dan separuh atas untuk fase 11–20. | Prevalensi tetap 25%. Fitur lain yang berkorelasi dapat ikut berubah. |

Ketiga skenario ditambahkan setelah analisis utama. Kami mempertahankan lima seed per skenario dan melaporkannya terpisah untuk mencegah perubahan bobot analisis awal. Setiap skenario membentuk panel latih dan uji secara terpisah.

### 3.8 Target, riwayat dan kontrol tambahan

Untuk M2, M3, dan M4, setiap pemantau B0–B5 memprakirakan empat target secara terpisah. Selain Brier, kami mengukur Matthews correlation coefficient (MCC), proporsi serangan yang terlewat (FNR) dan proporsi seluruh serangan dengan probabilitas serangan paling tinggi 0,10 (HC-FNR). Ambang 0,10 setara dengan keyakinan minimal 90% pada kelas normal. MCC dibatasi pada [−1, 1] dan target lain pada [0, 1]. Riwayat mengikuti target yang diprakirakan. Perbandingan skor lokal menggunakan M1 terhadap model yang dipantau. ECE menggunakan sepuluh interval probabilitas sama lebar dan bobot proporsi observasi.

Kami membandingkan pelatihan terpisah dengan tiga variasi pada lima urutan awal, selalu dalam seed yang sama. Pemantau gabungan memakai seluruh urutan. Validasi lintas skenario mengeluarkan urutan target. Validasi lintas klien mengeluarkan seluruh riwayat klien target dan indikator identitas dari pelatihan regresi. Riwayat lokal terdahulu tetap tersedia saat inferensi. Model deteksi federatif tetap melibatkan ketiga klien. Untuk pemantau gabungan dan lintas skenario, kami memotong riwayat setiap urutan sumber sebelum panel uji pertama yang beririsan dengan panel sasaran. Seluruh variasi mempertahankan batas label t−1. Pengulangan panel di antara sumber membuat jumlah baris gabungan lebih besar daripada jumlah bukti independen.

Untuk mendiagnosis manfaat atribusi, kami menguji empat ringkasan IG saja, B3 ditambah empat prediktor acak normal baku, IG yang tertunda satu atau dua fase, serta B3 ditambah 76 rerata perubahan absolut atribusi per fitur. Kontrol geometri menambahkan median jarak kosinus dan satu dikurangi korelasi peringkat Spearman atas magnitudo atribusi. Pada M2 seed 42, kami juga mengulang prakiraan menggunakan 64 dan 128 titik integrasi, acuan nol dalam ruang terstandardisasi dan median gabungan. Galat relatif kelengkapan dihitung sebagai rasio rerata galat absolut terhadap rerata nilai absolut selisih logit.

### 3.9 Evaluasi pemilihan klien

Analisis tambahan memakai selisih Brier M2 pada lima urutan awal. Kami mengurutkan tiga klien setiap putaran dan memilih satu atau dua. Jika skor sama, indeks klien lebih kecil didahulukan. Pembanding acak memakai ekspektasi analitis dan oracle mengurutkan selisih aktual secara retrospektif. Recall@K menghitung bagian kejadian yang terpilih. Cakupan berbobot membagi jumlah kenaikan Brier yang terpilih dengan seluruh kenaikan di atas ambang. AUROC dan average precision (AP sebagai ringkasan kurva presisi–recall) dihitung lintas pasangan, bukan per putaran. Interval selisih temuan B4 terhadap B3 menggunakan blok fase yang sama dengan analisis MAE. Ambang tambahan 0,001 dan 0,005 dipilih setelah analisis awal sehingga bersifat eksploratif.

## 4. Hasil

### 4.1 Perbedaan penjelasan dan keputusan (RQ1)

| Pasangan | Klien | Keputusan berbeda | Jarak atribusi | Jaccard |
|---|---|---:|---:|---:|
| Lokal–global | K1 | 2,27% | 0,31433 | 0,45548 |
| Lokal–global | K2 | 3,46% | 0,42109 | 0,36596 |
| Lokal–global | K3 | 3,49% | 0,44260 | 0,39962 |
| Personal–global | K1 | 1,77% | 0,06273 | 0,82705 |
| Personal–global | K2 | 3,61% | 0,06140 | 0,84230 |
| Personal–global | K3 | 2,63% | 0,10852 | 0,77331 |

Pada K2, model personal lebih dekat dengan model global dalam pilihan fitur utama, tetapi sedikit lebih sering berbeda keputusan dibandingkan pasangan lokal–global. Kedekatan atribusi dan kesepakatan kelas mengukur dua aspek berbeda. M3 juga berangkat langsung dari bobot M2, sehingga kemiripannya tidak serta-merta membuktikan keunggulan personalisasi.

Pada perbandingan dua versi global berturutan, rerata median jarak atribusi mencapai 0,07438 ketika keputusan tetap dan 0,08934 ketika keputusan berubah. Hanya kelompok yang berisi observasi yang masuk perhitungan. Kelompok dengan keputusan berubah berisi rata-rata sekitar lima aliran per panel sehingga estimasinya lebih rentan terhadap variasi sampel.

![Evaluasi keandalan model per klien](figure-p9/reliabilitas.png)

### 4.2 Nilai tambahan atribusi (RQ2)

| Pemantau | MAE Brier fase 11–20 |
|---|---:|
| B0 · Nilai terakhir | 0,008091 |
| B1 · Riwayat | 0,008154 |
| B2 · Riwayat dan skor | **0,007932** |
| B3 · Tambahan pergeseran fitur | 0,008127 |
| B4 · Tambahan atribusi | 0,008172 |
| B5 · Atribusi diacak | 0,008291 |

B2 menghasilkan MAE terendah secara deskriptif. Perbandingan utama B4 dengan B3 mengisolasi penambahan empat ringkasan atribusi. Selisih MAE sebesar +0,000045 memiliki simpangan baku antar-seed 0,00017 dan interval kepercayaan 95% [−0,00029, 0,00029]. Blok dua dan empat fase juga menghasilkan interval yang mencakup nol. Hasil ini belum menunjukkan manfaat rata-rata yang konsisten maupun kesetaraan kedua pemantau.

![Perbandingan prakiraan](figure-p9/prakiraan.png)

### 4.3 Variasi antarurutan dan klien (RQ3)

| Urutan | MAE B3 | MAE B4 | Selisih B4 − B3 |
|---|---:|---:|---:|
| S0 | 0,00660 | 0,00678 | +0,00018 |
| S1 | 0,00661 | 0,00648 | −0,00013 |
| S2K1 | 0,00805 | 0,00822 | +0,00017 |
| S2K2 | 0,01323 | 0,01294 | −0,00029 |
| S2K3 | 0,00614 | 0,00643 | +0,00029 |

B4 menurunkan galat pada dua dari lima urutan dan lima dari sepuluh fase evaluasi. Berdasarkan klien, selisihnya −0,00017 pada K1, −0,00034 pada K2, dan +0,00064 pada K3. Ketiga interval per klien mencakup nol. Rerata keseluruhan memberi bobot 60% pada perubahan mendadak karena S2 mencakup tiga urutan.

![Galat prakiraan per fase](figure-p9/fase.png)

Pada penalti ridge 1 dan 100, MAE B4 tetap lebih tinggi daripada B3. Pada seed 42, peningkatan jumlah titik integrasi dari 32 menjadi 64 mengubah jarak atribusi rata-rata antarversi dari 0,06910 menjadi 0,06891. Acuan median gabungan menghasilkan 0,06782. Jaccard untuk tiga, lima, dan sepuluh fitur berturut-turut sebesar 0,82669, 0,83286 dan 0,84691. Pemeriksaan ini menilai kestabilan pengukuran atribusi. Prakiraan utama hanya menggunakan konfigurasi 32 titik dan lima fitur.

### 4.4 Prioritas pemeriksaan (RQ4)

Sebanyak 347 dari 750 pasangan versi–klien mengalami kenaikan Brier. Dengan satu pemeriksaan per putaran, kapasitas total adalah 250 pemeriksaan. Hanya 222 putaran memiliki setidaknya satu pembaruan yang merugikan.

| Kebijakan | Temuan | Cakupan dari 347 | Pemeriksaan tanpa temuan |
|---|---:|---:|---:|
| B0 | 103 | 29,68% | 147 |
| B3 | 148 | 42,65% | 102 |
| B4 | 136 | 39,19% | 114 |

Pemilihan acak menghasilkan ekspektasi 115,67 temuan. B4 menemukan 12 kasus lebih sedikit daripada B3 pada anggaran yang sama. Hanya dua kenaikan melebihi 0,01 dan tidak ada yang melebihi 0,02. Pada ambang 0,01, B3 menemukan satu kasus dan B4 tidak menemukan keduanya. Jumlah ini terlalu kecil untuk menyimpulkan kemampuan menemukan penurunan besar. Satuan temuan adalah pembaruan model pada klien, bukan insiden keamanan.

Untuk M2, penghitungan atribusi beserta pemeriksaan kelengkapan memerlukan rata-rata 0,02186 detik per 256 aliran pada CPU lokal. Galat absolut rata-rata antara jumlah atribusi dan selisih logit mencapai 0,02529. Pengukuran waktu tidak mencakup komunikasi jaringan.

### 4.5 Jenis pembaruan dan risiko serangan terlewat

Tabel berikut menunjukkan selisih MAE B4 dikurangi B3 pada lima urutan awal. Nilai positif berarti penambahan IG memperburuk prakiraan. Angka ini mengukur kesalahan pemantau, bukan perubahan langsung tingkat serangan terlewat.

| Model | Brier | MCC | FNR | HC-FNR |
|---|---:|---:|---:|---:|
| M2 · FedAvg | +0,000045 | +0,000941 | +0,001541 | +0,001241 |
| M3 · Personal | +0,000344 | +0,001907 | +0,002091 | +0,001682 |
| M4 · Replay | −0,000224 | −0,000179 | +0,001285 | +0,001106 |

Untuk M4, penambahan IG menurunkan MAE Brier dari 0,008400 menjadi 0,008177, dengan interval selisih [−0,000528, 0,000027]. Pada M3, intervalnya [0,000091, 0,000635]. Untuk FNR dan HC-FNR, keenam selisih mengarah pada galat yang lebih besar dan seluruh batas bawah interval eksploratif berada di atas nol. ECE rata-rata M2 pada fase 11–20 adalah 0,03887. Hasil lintas target bersifat eksploratif karena banyak perbandingan dilakukan tanpa koreksi simultan. [Lampiran tambahan](notebook9/tambahan.md) memuat keenam pemantau dan interval setiap pasangan. Lampiran memakai indeks bootstrap yang sama untuk seluruh kontras sehingga batas interval M2 sedikit berbeda dari simulasi bootstrap awal.

### 4.6 Pergeseran berdasarkan hari, keluarga dan fitur

| Urutan | MAE Brier M2, B3 | MAE Brier M2, B4 | Interval 95% selisih |
|---|---:|---:|---|
| S3 · Hari pengamatan | 0,042950 | 0,044629 | [−0,000477, 0,003668] |
| S4 · HOIC | 0,016076 | 0,016001 | [−0,000581, 0,000441] |
| S5 · Ukuran paket | 0,030274 | 0,031257 | [−0,000170, 0,002301] |

Rerata tiga klien dapat menyamarkan pengalaman K2. Pada S3 fase 11, ketika tanggal berubah dari 20 ke 21 Februari, MAE K2 mencapai 0,318985 untuk B3 dan 0,316857 untuk B4. Pada fase 12–20 nilainya turun menjadi 0,065794 dan 0,062932. Pada paparan pertama HOIC, kedua galat K2 berturut-turut 0,039760 dan 0,038476. Satu transisi keluarga tidak cukup untuk menyimpulkan kemampuan generalisasi ke serangan baru.

### 4.7 Diagnosis nilai tambah atribusi

| Pelatihan pemantau M2 | MAE Brier B3 | MAE Brier B4 | Interval selisih 95% |
|---|---:|---:|---|
| Terpisah | 0,008127 | 0,008172 | [−0,000264, 0,000291] |
| Gabungan | 0,008098 | 0,008028 | [−0,000546, 0,000394] |
| Skenario target dikeluarkan | 0,008381 | 0,008406 | [−0,000450, 0,000508] |
| Klien target dikeluarkan | 0,026648 | 0,026339 | [−0,001044, 0,000509] |

Menggabungkan riwayat membalik arah selisih, tetapi intervalnya tetap mencakup nol. Ketika klien target dikeluarkan, galat kedua pemantau meningkat lebih dari tiga kali lipat dibandingkan pelatihan terpisah. Kondisi ini juga menghilangkan indikator klien sehingga pengaruh identitas dan riwayat tidak dapat dipisahkan.

Pada lima urutan awal M2, korelasi Spearman gabungan perubahan probabilitas dengan jarak atribusi L1 adalah −0,173, sedangkan korelasinya dengan jarak peringkat mencapai 0,684. Korelasi jarak L1 dengan kenaikan Brier berikutnya hanya −0,023. Agregasi lintas klien dan pengukuran berulang membatasi interpretasi korelasi ini.

Pemantau IG saja menghasilkan MAE 0,023721. Penambahan empat prediktor acak pada B3 menghasilkan 0,008603. Dengan IG tertunda satu dan dua fase, MAE masing-masing 0,008210 dan 0,008330. Penambahan 76 perubahan per fitur menghasilkan 0,012042. Kombinasi jarak kosinus dan peringkat menghasilkan 0,008002, sedikit lebih rendah daripada B3, tetapi masih di atas B2 (0,007932). Kombinasi ini juga menggunakan dua prediktor tambahan, sedangkan B4 menggunakan empat. Karena itu, hasil ini belum mengisolasi pengaruh pilihan jarak.

### 4.8 Ketelitian integrasi dan biaya pengukuran

Pada delapan urutan M2 seed 42, galat kelengkapan absolut rata-rata turun dari 0,02660 menjadi 0,01326 dan 0,00662 ketika jumlah titik naik dari 32 ke 64 dan 128. Dibandingkan perubahan logit absolut rata-rata 3,20715, galat relatifnya 0,83%, 0,41% dan 0,21%. Pada lima urutan awal seed yang sama, MAE Brier B3 sebesar 0,008618. B4 menghasilkan 0,008563 pada 64 titik dan 0,008545 pada 128 titik. Acuan nol dan median gabungan pada 32 titik menghasilkan 0,008545 dan 0,008731. Keempat interval selisih terhadap B3 mencakup nol.

Pada K2, S0, seed 42, fase 10, median waktu ekstraksi sinyal dari 30 pengukuran CPU berpasangan adalah 2,29 ms tanpa IG dan 26,49 ms dengan IG. Atribusi versi lama tersedia dalam memori. Pengukuran mencakup skor panel dan pergeseran fitur, serta IG dan perbandingan atribusi untuk B4. Waktu pelatihan pemantau, komunikasi, dan pembacaan berkas dikecualikan.

### 4.9 Kapasitas pemeriksaan dan besaran kerugian

| Kebijakan | Temuan K=1 | Temuan K=2 | Cakupan berbobot K=1 | Cakupan berbobot K=2 | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|
| Acak, acuan teoretis | 115,67 | 231,33 | 33,33% | 66,67% | 0,500 | 0,463 |
| B0 | 103 | 231 | 25,18% | 58,53% | 0,472 | 0,446 |
| B2 | 151 | 257 | 42,61% | 70,93% | 0,599 | 0,538 |
| B3 | 148 | 256 | 42,77% | 70,54% | 0,591 | 0,524 |
| B4 | 136 | 255 | 38,47% | 68,72% | 0,560 | 0,500 |
| Oracle | 222 | 339 | 78,81% | 99,23% | 1,000 | 1,000 |

Untuk semua kenaikan positif, selisih temuan B4 terhadap B3 adalah −12 pada K=1 dengan interval 95% [−22, −3] dan −1 pada K=2 dengan interval [−7, 5]. B2 menjangkau 43,52% dan 74,06% dari 347 kejadian. Pada K=1, B3 menjangkau sedikit lebih banyak kerugian berbobot meskipun B2 menemukan lebih banyak kejadian. Perbedaan jumlah dan besaran ini penting jika biaya penurunan tidak seragam. Hasil menurut lima ambang tersedia dalam lampiran tambahan.

## 5. Pembahasan dan keterbatasan

Perbedaan atribusi dapat membantu analis memilih fitur yang perlu ditelaah ketika dua versi memberikan keputusan serupa. Namun, pertanyaan operasionalnya ialah apakah informasi itu mengubah urutan pemeriksaan secara menguntungkan. Dalam simulasi ini, memasukkan atribusi ke dalam pemantau justru meningkatkan jumlah pemeriksaan tanpa temuan dari 102 menjadi 114. Karena itu, penggunaan atribusi sebagai bahan diagnosis setelah pemilihan klien layak diteliti lebih lanjut. Manfaatnya bagi analis manusia belum diuji.

Ada dua kemungkinan yang perlu dibedakan. Perubahan atribusi mungkin membawa informasi yang sudah tercermin dalam perubahan probabilitas. Selain itu, penambahan empat prediktor pada riwayat awal yang hanya berisi 12 pasangan dapat meningkatkan variasi estimasi. Kontrol acak dan perluasan riwayat menunjukkan bahwa jumlah prediktor dapat berperan. Korelasi yang berbeda antara jarak L1 dan jarak peringkat juga memperlihatkan bahwa redundansi bergantung pada representasi. Bukti ini belum menetapkan satu penyebab kegagalan. Perbandingan B4 dengan B5 juga perlu dibaca hati-hati karena pengacakan mengubah kesesuaian identitas aliran.

Klien mewakili dataset, sehingga karakteristik lingkungan dan proses pengumpulan data tidak dapat dipisahkan. Kesamaan nama fitur belum menjamin kesamaan satuan dan riwayat transformasi berkas NPZ. Kami belum menelusuri seluruh transformasi dari trafik mentah. Penyaringan vektor identik tidak menjamin pemisahan sesi. Delapan urutan menggunakan satu ukuran panel dan data yang dipakai bersama lintas seed. Hanya K2 yang memiliki urutan berbasis hari dan satu keluarga yang sengaja ditahan. S3 mencampurkan perubahan prevalensi, fitur dan keluarga. Generalisasi ke jaringan lain dan implementasi lintas organisasi masih memerlukan validasi. Memori puncak dan volume komunikasi belum diukur.

## 6. Kesimpulan

Pada tiga klien simulasi, penjelasan dapat berubah meskipun kelas prediksi tetap sama. Setelah riwayat kesalahan, perubahan skor, dan pergeseran fitur tersedia, penambahan atribusi belum terbukti memperbaiki prakiraan skor Brier. Pada kapasitas satu klien, B2 mencatat jumlah temuan tertinggi di antara pemantau yang dapat diterapkan. Ketika dua klien diperiksa, selisih temuan B3 dan B4 menyusut dari 12 menjadi satu. Pada M4, penurunan kecil galat Brier tidak diikuti perbaikan prakiraan risiko serangan terlewat. Hasil ini memberi alasan untuk memisahkan fungsi diagnosis model dari penentuan prioritas pemeriksaan dalam rancangan sistem deteksi intrusi.

## Reproduksibilitas

[Notebook eksperimen](notebook9/paper9.ipynb), [petunjuk eksekusi lokal](notebook9/README.md), [checksum sumber](notebook9/sumber.sha256), dan [tabel rinci](notebook9/hasil.md) menyertai naskah. Skrip verifikasi memeriksa konsistensi prediksi dari bobot tersimpan, atribusi model beku dan batas waktu label. Ringkasan per sumber di `out_p9/source_records.csv` mencatat prakiraan beserta batas label terakhir dan fase berlakunya. Nilai prakiraan menyatakan galat probabilitas yang diharapkan pada satu panel dan tidak dapat ditafsirkan sebagai probabilitas serangan individual.

[Lampiran perluasan](notebook9/tambahan.md) menyajikan hasil untuk tiga model, empat target, kontrol diagnostik, dan simulasi kapasitas pemeriksaan.

## Referensi

1. McMahan, H. B., dkk. (2017). [Communication-Efficient Learning of Deep Networks from Decentralized Data](https://proceedings.mlr.press/v54/mcmahan17a.html). AISTATS.
2. Li, T., dkk. (2021). [Ditto: Fair and Robust Federated Learning Through Personalization](https://proceedings.mlr.press/v139/li21h). ICML.
3. Guo, C., dkk. (2017). [On Calibration of Modern Neural Networks](https://proceedings.mlr.press/v70/guo17a.html). ICML.
4. Ovadia, Y., dkk. (2019). [Can You Trust Your Model’s Uncertainty? Evaluating Predictive Uncertainty Under Dataset Shift](https://arxiv.org/abs/1906.02530). NeurIPS.
5. Talpini, J., Sartori, F., & Savi, M. (2024). [Enhancing trustworthiness in ML-based network intrusion detection with uncertainty quantification](https://doi.org/10.1007/s40860-024-00238-8). Journal of Reliable Intelligent Environments.
6. Cantone, M., Marrocco, C., & Bria, A. (2024). [Machine Learning in Network Intrusion Detection: A Cross-Dataset Generalization Study](https://doi.org/10.1109/ACCESS.2024.3472907). IEEE Access.
7. Sundararajan, M., Taly, A., & Yan, Q. (2017). [Axiomatic Attribution for Deep Networks](https://proceedings.mlr.press/v70/sundararajan17a.html). ICML.
8. Mougan, C., dkk. (2025). [Explanation Shift: How Did the Distribution Shift Impact the Model?](https://mlanthology.org/tmlr/2025/mougan2025tmlr-explanation/). TMLR.
9. Wasif, D., Moore, T. J., Lu, C.-T., & Cho, J.-H. (2026). [Explainable Federated Learning via Global–Local Attribution Alignment](https://proceedings.mlr.press/v306/wasif26a.html). ICML.
10. Canadian Institute for Cybersecurity. [CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html). University of New Brunswick.
11. Canadian Institute for Cybersecurity dan Communications Security Establishment. [CSE-CIC-IDS2018](https://www.unb.ca/cic/datasets/ids-2018.html). University of New Brunswick.
12. Canadian Institute for Cybersecurity. [CIC-DDoS2019](https://www.unb.ca/cic/datasets/ddos-2019.html). University of New Brunswick.
13. Moustafa, N., & Slay, J. (2015). [UNSW-NB15: A comprehensive data set for network intrusion detection systems](https://doi.org/10.1109/MilCIS.2015.7348942). MilCIS.
14. [Federated Continual Learning with Weighted Inter-client Transfer](https://arxiv.org/abs/2003.03196)
15. [Continual Federated Learning Based on Knowledge Distillation](https://ijcai.org/proceedings/2022/303)
16. [Towards Efficient Replay in Federated Incremental Learning](https://ieeexplore.ieee.org/abstract/document/10657026)
17. [Better Generative Replay for Continual Federated Learning](https://www.microsoft.com/en-us/research/publication/better-generative-replay-for-continual-federated-learning/)
18. [Federated continual learning: A comprehensive survey on lifelong and privacy-preserving learning over distributed and non-stationary data](https://arxiv.org/abs/2606.11272)
19. [FedL2P: Federated Learning to Personalize](https://proceedings.neurips.cc/paper_files/paper/2023/hash/2fb57276bfbaf1b832d7bfcba36bb41c-Abstract-Conference.html)
20. [Federated Optimization in Heterogeneous Networks](https://proceedings.mlsys.org/paper/2020/hash/1f5fe83998a09396ebe6477d9475ba0c-Abstract.html)
21. [Federated Explainable Artificial Intelligence: Roles, Architectures, Evaluation, and Open Challenges](https://arxiv.org/abs/2607.13045)
22. [Explainable Federated Learning: Detecting Drift with Feature-Level Attribution Using SAGE](https://viscom.uni-ulm.de/publications/explainable-federated-learning-detecting-drift-with-feature-level-attribution-using-sage/)
23. [Explainable federated learning through causal reasoning for intrusion detection in IoT](https://link.springer.com/article/10.1007/s43926-026-00292-z)
24. [Sanity Checks for Saliency Maps](https://proceedings.neurips.cc/paper/2018/hash/294a8ed24b1ad22ec2e7efea049b8737-Abstract.html)
25. [On the (In)fidelity and Sensitivity for Explanations](https://arxiv.org/abs/1901.09392)
26. [A Unified Approach to Interpreting Model Predictions](https://arxiv.org/abs/1705.07874)
27. [Failing Loudly: An Empirical Study of Methods for Detecting Dataset Shift](https://proceedings.neurips.cc/paper_files/paper/2019/hash/846c260d715e5b854ffad5f70a516c88-Abstract.html)
28. [Leveraging Unlabeled Data to Predict Out-of-Distribution Performance](https://arxiv.org/abs/2201.04234)
29. [Agreement-on-the-line: Predicting the Performance of Neural Networks under Distribution Shift](https://proceedings.neurips.cc/paper_files/paper/2022/hash/7a8d388b7a17df480856dff1cc079b08-Abstract.html)
30. [Outside the Closed World: On Using Machine Learning for Network Intrusion Detection](https://ieeexplore.ieee.org/abstract/document/5504793)
31. [Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study](https://ieeexplore.ieee.org/abstract/document/9474286)
32. [Explainable AI Approaches in Federated Learning: Systematic Review](https://pmc.ncbi.nlm.nih.gov/articles/PMC12914235/)
33. [Federated SHAP: Privacy-Preserving and Consistent Post-hoc Explainability in Federated Learning](https://alerenda.github.io/assets/pdf/ML2026.pdf)
