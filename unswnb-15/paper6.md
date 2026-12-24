# Evaluasi Pengambilan Keputusan Selektif Berdasarkan Kalibrasi Probabilitas, Perbedaan Prediksi Antarmodel, dan Analisis SHAP pada Deteksi Intrusi Lintas Jaringan

**Judul bahasa Inggris**

Evaluating Selective Decision-Making in Cross-Network Intrusion Detection Using Probability Calibration, Model Disagreement, and SHAP Analysis

Politeknik Elektronika Negeri Surabaya (PENS), Surabaya, Indonesia

## Abstrak

Serangan yang diklasifikasikan sebagai trafik normal dengan keyakinan tinggi berisiko luput dari pemeriksaan lanjutan, terutama ketika kapasitas analis terbatas. Penelitian ini menguji apakah ketidaksepakatan antarmodel, probabilitas terkalibrasi, dan atribusi TreeSHAP dapat membantu memprioritaskan aliran yang perlu diperiksa ketika hanya 10% trafik dapat ditinjau. Kami mengevaluasi sepuluh skenario pada tiga dataset CIC dengan lima benih acak dan melakukan pengujian kontrol menggunakan tiga fitur pada UNSW-NB15. Untuk setiap strategi, kami mengukur proporsi kesalahan pada aliran yang diputuskan secara otomatis, proporsi serangan terlewat berkeyakinan tinggi yang berhasil dialihkan untuk ditinjau, dan beban pemeriksaan aktual. Dengan menyisihkan satu hari secara bergantian pada data sumber 2018, jumlah contoh kesalahan yang tersedia untuk melatih model pemilih meningkat dari 0–1 menjadi 1.403–1.414 per replikasi. Namun, sebagian besar contoh tersebut berasal dari satu hari. Pada transfer dari CIC-IDS2017 ke CSE-CIC-IDS2018, kami menelaah serangan yang diklasifikasikan XGBoost sebagai trafik normal dengan keyakinan minimal 95%. Random Forest juga mengklasifikasikan 90,8% dari serangan tersebut sebagai trafik normal dengan keyakinan minimal 95%. Pada arah sebaliknya, proporsi tersebut mencapai 93,7%. Dibandingkan dengan jarak fitur, penggunaan jarak atribusi absolut meningkatkan risiko kesalahan otomatis sebesar 2,97 poin persentase pada arah pertama dan menurunkannya sebesar 0,68 poin pada arah sebaliknya. Kedua interval kepercayaan 95% antarbenih mencakup nol. Ambang ketidaksepakatan yang ditetapkan pada jaringan sumber mengalihkan masing-masing 60,58% dan 72,01% aliran untuk ditinjau. Temuan ini menunjukkan bahwa dua model dapat melewatkan serangan yang sama dengan keyakinan tinggi. Sebelum diterapkan, strategi penundaan keputusan perlu diuji terhadap kapasitas pemeriksaan di jaringan tujuan dan risiko kesalahan yang tersisa.

**Kata kunci:** deteksi intrusi jaringan, ketidakpastian, kalibrasi probabilitas, prediksi selektif, pergeseran distribusi, TreeSHAP.

## 1. Introduction

Dalam sistem deteksi intrusi jaringan (*network intrusion detection system*, NIDS), keputusan normal sering mengakhiri pemeriksaan suatu aliran. Kesalahan pada tahap ini sulit diketahui sebelum ada bukti insiden. Sebaliknya, terlalu banyak alarm palsu menyita waktu analis. Ketika hanya sebagian trafik dapat diperiksa, aliran mana yang paling perlu ditinjau?

Studi lintas dataset menunjukkan bahwa kemampuan detektor membedakan trafik normal dan serangan dapat berubah ketika lingkungan pengujian berganti [1,2]. Bagi analis, persoalannya juga mencakup kemampuan mengenali keputusan yang keliru sebelum ada konfirmasi insiden. Dua model dapat sama-sama yakin bahwa suatu aliran normal. Jika keduanya melewatkan serangan yang sama, kesepakatan mereka memberi sedikit alasan untuk memeriksa aliran tersebut.

Dalam prediksi selektif, penurunan risiko kesalahan perlu dinilai bersama proporsi kasus yang masih diputuskan secara otomatis [3]. Jika kapasitas pemeriksaan terbatas, tujuan yang relevan adalah meminimalkan risiko pada cakupan otomatis yang telah ditentukan [4]. Ambil contoh dua kebijakan yang sama-sama mengalihkan 2.000 dari 20.000 aliran. Kebijakan pertama mungkin terutama memilih alarm palsu, sedangkan kebijakan kedua memilih lebih banyak serangan yang diprediksi normal. Keduanya dapat menyisakan jumlah kesalahan yang sama dengan konsekuensi berbeda. Karena itu, kami mengukur jenis kesalahan yang terjangkau pada kuota yang sama dan memeriksa apakah keputusan yang paling meyakinkan justru luput dari tinjauan.

Untuk menguji apakah prioritas pemeriksaan tetap tepat saat jaringan berubah, kami mengevaluasi transfer dua arah antara CIC-IDS2017 [5] dan CSE-CIC-IDS2018 [6]. Kami memperluas pengujian ke CIC-DDoS2019 [7] dan menggunakan UNSW-NB15 [8] sebagai kontrol dengan tiga fitur. Kami membandingkan kebijakan pada ID aliran dan keputusan awal yang sama. Pemilih hanya menerima informasi yang tersedia saat inferensi. Label target dipakai untuk evaluasi dan untuk menghitung batas teoretis secara retrospektif. Tidak ada label target yang dipakai untuk melatih pemilih.

### 1.1 Pertanyaan penelitian

Ketika detektor digunakan di jaringan yang berbeda, apakah skor keyakinan yang sama masih mencerminkan proporsi keputusan benar yang sebanding (RQ1)? Untuk menjawabnya, kami mengevaluasi kalibrasi skor lintas hari dan lintas jaringan. Kami kemudian mengkaji metode mana yang menyisakan kesalahan paling sedikit pada aliran yang diputuskan secara otomatis ketika kapasitas tinjauan analis tetap (RQ2). Kami membandingkan risiko selektif setiap metode pada cakupan otomatis 90%, sehingga analis meninjau 10% dari seluruh aliran.

Di antara serangan yang keliru diprediksi sebagai trafik normal, perhatian khusus kami tertuju pada kasus yang diputuskan dengan keyakinan tinggi. Setelah risiko terkalibrasi dan ketidaksepakatan antarmodel diperhitungkan, apakah informasi atribusi membantu menemukan lebih banyak kasus tersebut (RQ3)? Kami mengukur selisih risiko antara P8 dan P6 serta menghitung tambahan kasus negatif palsu (FN) berkeyakinan tinggi yang berhasil dialihkan untuk ditinjau. Terakhir, kami menguji apakah penundaan keputusan tetap bermanfaat ketika biaya serangan yang terlewat dan kapasitas analis berubah (RQ4). Ukuran yang kami gunakan adalah biaya per aliran dan jumlah serangan yang tetap lolos dari deteksi.

### 1.2 Kontribusi penelitian

Penelitian ini mengukur seberapa sering XGBoost dan Random Forest mengklasifikasikan serangan yang sama sebagai trafik normal dengan keyakinan minimal 95%. Kami membedakan kemampuan metode dalam mengurutkan seluruh aliran berdasarkan risiko kesalahan dari kemampuannya menemukan serangan di antara aliran yang diprediksi normal dengan keyakinan tinggi. Untuk mengukur manfaat tambahan atribusi, kami mempertahankan rancangan pemilih dan hanya mengganti satu sinyal masukan. Tiga alternatif yang kami bandingkan adalah jarak fitur, jarak atribusi absolut, dan jarak atribusi bertanda. Kami juga memeriksa apakah kesimpulan berubah ketika contoh kesalahan untuk melatih pemilih diperoleh melalui pembagian data secara acak ke dalam beberapa kelompok (*fold*) atau dengan menyisihkan satu hari secara bergantian.

Dari sisi operasional, kami membandingkan risiko yang tersisa, jenis kesalahan, dan jumlah aliran yang perlu diperiksa ketika kebijakan tinjauan menggunakan kuota tetap, ambang yang ditentukan di jaringan sumber, atau jendela waktu. Kami menguji pengaruh perubahan rasio biaya melalui dua cara terpisah. Pada pengujian pertama, kami menghitung ulang biaya untuk daftar aliran yang sama. Pada pengujian kedua, kami mengubah prioritas aliran sesuai dengan rasio biaya sebelum memilih kasus untuk ditinjau. Pemisahan ini memungkinkan kami membedakan dampak perubahan biaya pada daftar yang sudah dipilih dari dampaknya terhadap kasus yang masuk ke dalam daftar tinjauan.

## 2. Related Work

### 2.1 Kalibrasi dan risiko kesalahan

Kalibrasi menguji kesesuaian antara probabilitas yang dilaporkan dan frekuensi kejadian yang diamati [9]. Probabilitas serangan berbeda dari keyakinan bahwa keputusan yang diambil benar. Jika model memberi probabilitas serangan 0,08 dan memutuskan normal, perkiraan risiko kesalahannya adalah 0,08 selama probabilitas tersebut terkalibrasi. Asumsi ini perlu diuji kembali ketika jaringan berubah.

Penelitian tentang kalibrasi membandingkan cara mengubah skor model menjadi probabilitas [10,11] dan menilai ketepatan berbagai metode setelah pelatihan [12,13]. Vaicenavicius dkk. [14] membahas bagaimana definisi kalibrasi memengaruhi evaluasi, sedangkan Roelofs dkk. [15] mengkaji bias dalam estimasi kesalahan kalibrasi. Pengelompokan skor ke dalam interval juga dapat digunakan untuk membentuk kalibrator berbasis histogram [16]. Dalam evaluasi kami, interval skor digunakan untuk membandingkan keyakinan model dengan frekuensi keputusan benar yang diamati.

Kalibrator yang sesuai pada distribusi asal dapat kehilangan ketepatannya ketika distribusi masukan berubah [17,18]. Pada penelitian ini, kalibrator dilatih hanya di sumber. Kami memisahkan perubahan frekuensi serangan dari perubahan risiko keputusan benar dengan menampilkan keduanya per interval skor.

### 2.2 Prediksi selektif

Prediksi selektif memperbolehkan model menunda keputusan. SelectiveNet mempelajari prediksi dan penolakan secara terpadu [19]. Studi ini mengevaluasi pemilihan kasus setelah detektor dilatih agar setiap kebijakan berhadapan dengan kesalahan awal yang identik. Dalam pembelajaran daring, model dapat menunda keputusan seiring kedatangan kasus [20]. Mozannar dan Sontag [21] memasukkan kemampuan pakar ke dalam pembelajaran keputusan pengalihan. Dalam studi kami, pengalihan berarti aliran masuk ke daftar tinjauan. Kami tidak mengasumsikan bahwa analis akan memperbaiki setiap kesalahan yang dialihkan.

Pemeringkatan kasus dan penetapan kapasitas merupakan dua keputusan yang berbeda [22,23,24]. Kami melaporkan kurva lengkap serta risiko pada satu kapasitas yang ditetapkan sebelum melihat hasil. Prediksi konformal menyediakan pembanding berbasis himpunan label [25,26]. Tibshirani dkk. [27] mengkaji prediksi konformal ketika distribusi kovariat bergeser, sedangkan Gibbs dan Candès [28] membahas perubahan distribusi pada prediksi daring. Dalam konteks NIDS, himpunan yang memuat kedua kelas selalu mencakup label benar, tetapi masih memerlukan keputusan lanjutan. Karena itu, kami mengukur ketercakupan label benar dan proporsi kasus yang diputuskan otomatis secara terpisah.

### 2.3 Ketidaksepakatan model dan atribusi lokal

XGBoost [29] membangun pohon secara bertahap, sedangkan Random Forest [30] menggabungkan hasil sejumlah pohon yang dilatih dengan pengacakan. Kedua model dapat memberi probabilitas berbeda pada aliran yang sama. Keduanya juga dapat sepakat pada keputusan yang keliru. Kerangka SHAP [31] menguraikan prediksi menjadi kontribusi fitur terhadap suatu nilai acuan. TreeSHAP memungkinkan penghitungan kontribusi tersebut pada model berbasis pohon [32,33]. Kumar dkk. [34] membahas keterbatasan penafsiran nilai Shapley sebagai ukuran kepentingan fitur. Dalam deteksi intrusi, perubahan pola atribusi juga dapat berasal dari variasi trafik sah. Karena itu, kami menguji secara langsung apakah jarak atribusi membantu menemukan kesalahan.

Skor maksimum kelas merupakan pembanding sederhana bagi deteksi kesalahan [35]. Penelitian tentang ensemble dan prediksi kegagalan [36,37] memotivasi pengujian apakah model pendamping menambah informasi. Kami membandingkan dua model berlainan keluarga, sehingga selisih skor hanya diperlakukan sebagai indikator empiris ketidaksepakatan.

### 2.4 Perbandingan dengan penelitian terdahulu

Talpini dkk. [38] membahas keyakinan tinggi pada prediksi yang salah serta pengenalan kelas yang tidak dikenal dalam NIDS. Arepalli dkk. [39] mengevaluasi prediksi konformal sebagai lapisan triase dan membandingkan skor kebaruan pada eksperimen yang menyisihkan keluarga serangan. Keduanya memberi alasan untuk menguji lebih dari sekadar akurasi detektor. Namun, kebaruan suatu keluarga serangan, pergeseran distribusi trafik dan kesalahan pada satu aliran adalah tiga sasaran berbeda. Aliran dari keluarga yang sudah dikenal pun dapat diprediksi normal dengan keyakinan tinggi.

| Studi | Objek evaluasi dalam studi terdahulu | Perbandingan dalam penelitian ini |
|---|---|---|
| Talpini dkk. [38] | Ketidakpastian dan klasifikasi terbuka pada NIDS, termasuk model Bayesian | Frekuensi dua detektor berbasis pohon melewatkan serangan yang sama dengan keyakinan tinggi |
| Liang dkk. [24] | Klasifikasi selektif di bawah pergeseran distribusi | Risiko selektif, FP dan FN yang tetap lolos pada kuota identik |
| Mougan dkk. [40] | Perubahan distribusi penjelasan antara data asal dan data baru | Kemampuan jarak atribusi mengurutkan kesalahan antaraliran dalam satu panel tujuan |
| Arepalli dkk. [39] | Himpunan prediksi untuk triase serta pengenalan keluarga serangan yang disisihkan | Perbedaan antara cakupan label, proporsi keputusan otomatis, dan kuota tinjauan lintas jaringan |
| Cantone dkk. [1] | Generalisasi detektor intrusi ketika dataset pengujian berubah | Generalisasi pemilih kasus setelah keputusan detektor dibekukan |

Karya Li [41], yang tersedia sebagai pracetak, menguji kalibrasi konformal ketika fitur trafik mengalami perturbasi. Di sini perubahan lingkungan diperoleh dari perbedaan hari serta sumber data. Kami tidak melakukan manipulasi fitur untuk menciptakan pergeseran. Masalah kualitas label dan konstruksi dataset CIC [42,43] membatasi interpretasi kegagalan per keluarga, terutama jika hanya sedikit observasi tersisa setelah deduplikasi.

### 2.5 Kesenjangan penelitian dan batas kebaruan

Kemampuan mendeteksi pergeseran penjelasan antarkumpulan data [40] belum menjawab apakah aliran dengan penjelasan paling menyimpang adalah aliran yang salah diklasifikasikan. Untuk menguji hubungan itu, kami membandingkan dua tugas pemeringkatan. Tugas pertama memisahkan semua keputusan salah dari keputusan benar. Tugas kedua hanya memisahkan serangan terlewat dari trafik normal yang diprediksi normal dengan keyakinan minimal 95%. Perubahan AUROC dan AP antar-tugas menunjukkan seberapa jauh hasil agregat mewakili kelompok yang paling mudah luput dari pemeriksaan.

Kontras awal P8–P6 mengukur nilai tambahan jarak atribusi setelah risiko terkalibrasi dan ketidaksepakatan tersedia. Kontras lanjutan P8–P12 menguji apakah keuntungan tersebut juga dapat diperoleh dari jarak fitur tanpa menghitung TreeSHAP. P14 menguji pengaruh mempertahankan arah kontribusi. Kebaruan yang diajukan bersifat empiris dan dibatasi pada perbandingan terkendali ini. Analisis lanjutan dipisahkan dari rancangan awal karena disusun setelah hasil awal diperiksa. Perbedaan protokol pada studi terdahulu tidak mendukung pemeringkatan metode berdasarkan angka lintas publikasi.

Untuk menilai apakah hasil tersebut bergantung pada pilihan pembanding, kami memperluas evaluasi ke empat pendekatan dari literatur. Liang dkk. [24] menggunakan selisih dua logit tertinggi sebagai ukuran keyakinan. Arepalli dkk. [39] membedakan keputusan otomatis yang mengikuti satu-satunya anggota himpunan konformal dari keputusan yang juga harus sesuai dengan prediksi awal. Kedua pendekatan ini dapat diterapkan langsung pada keluaran detektor. Dua pendekatan lain memanfaatkan variasi prediksi jaringan saraf. *Deep ensembles* [36] menggabungkan prediksi beberapa model yang dilatih secara terpisah, sedangkan *Monte Carlo dropout* [44] mempertahankan pengacakan unit saat inferensi. Kami menguji apakah ketidakpastian model pendamping dapat memprioritaskan kesalahan XGBoost pada aliran yang sama.

## 3. Proposed Method

```mermaid
flowchart TD
    A["Data sumber"] --> B["Latih XGBoost dan Random Forest"]
    A --> C["Kalibrasi sumber dan profil atribusi"]
    B --> C
    C --> D["Latih pemilih (sumber terpisah, OOF, atau LODO)"]
    D --> E["Bekukan model dan aturan"]
    F["Fitur uji tanpa label"] --> G["Hitung prediksi awal dan prioritas (P0–P14, P16)"]
    E --> G
    G --> H{"Masuk kuota tinjauan?"}
    H -->|Ya| I["Tunda keputusan"]
    H -->|Tidak| J["Pertahankan keputusan awal"]
    I --> K["Simpan keputusan per ID"]
    J --> K
    K --> L["Evaluasi risiko, biaya dan beban"]
    M["Label aktual"] --> L
```

*Gambar 1. Alur utama evaluasi pada kuota tetap. Label uji baru digunakan setelah keputusan disimpan.*

### 3.1 Detektor dan kalibrasi

Kami menggunakan XGBoost [29] sebagai detektor utama dan Random Forest [30] sebagai model pendamping. XGBoost menggunakan 60 pohon berkedalaman maksimum 5, laju pembelajaran 0,1, metode histogram dan fraksi sampel serta fitur per pohon masing-masing 0,85. Random Forest menggunakan 60 pohon berkedalaman maksimum 14 dan minimal dua observasi per daun. Kedua model memakai lima utas serta seed 42, 1, 7, 123 dan 2024. Panel uji sama untuk seluruh seed.

Untuk aliran $i$, tetapkan skor mentah XGBoost $p_i$ dan keputusan awal $\hat y_i=\mathbf{1}[p_i\geq0{,}5]$. Bandingkan skor mentah, kalibrasi sigmoid Platt dan regresi isotonik. Platt memakai regresi logistik atas logit skor mentah yang dibatasi ke interval [0,0000001 hingga 0,9999999] sebelum transformasi. Isotonik menggunakan skor mentah dengan pemotongan di luar rentang kalibrasi. Jika $q_i$ adalah probabilitas serangan setelah kalibrasi, perkiraan risiko keputusan awal adalah

$$
u_i=(1-\hat y_i)q_i+\hat y_i(1-q_i).
$$

Keputusan awal tetap sama meskipun kalibrasi memindahkan probabilitas ke sisi lain ambang. Dalam analisis pendamping, kami memilih ambang dengan MCC tertinggi pada bagian pelatihan pemilih sumber pada grid 0,01–0,99 berjarak 0,01. Ambang terkecil dipilih jika seri. Hasilnya dilaporkan di lampiran.

### 3.2 Kebijakan pemilihan kasus

Semakin tinggi skor prioritas, semakin dahulu aliran dialihkan untuk ditinjau. Kami memecahkan ikatan skor menggunakan urutan acak tetap yang independen dari label.

| ID | Kebijakan | Skor atau informasi pemilih |
|---|---|---|
| P0 | Acak | Urutan acak sebagai kontrol pada setiap kuota |
| P1 | Kedekatan ambang | $1-2\lvert p_i-0{,}5\rvert$ |
| P2 | Risiko Platt | $u_i$ dari kalibrator sigmoid |
| P3 | Risiko isotonik | $u_i$ dari kalibrator isotonik |
| P4 | Ketidaksepakatan | Selisih absolut probabilitas mentah XGBoost dan Random Forest |
| P5 | Pemilih berbasis skor | Regresi logistik dengan risiko Platt dan kelas prediksi awal |
| P6 | Skor dan ketidaksepakatan | P5 ditambah sinyal P4 |
| P7 | Skor dan atribusi | P5 ditambah jarak atribusi |
| P8 | Seluruh sinyal | P6 ditambah jarak atribusi |
| P9 | Prioritas konformal | Ambiguitas himpunan label dengan pemeringkatan seperti pada Bagian 3.2.1 |
| P10 | Jarak atribusi langsung | Urutan jarak atribusi terbesar, tanpa pemilih terlatih. Pembanding eksploratif setelah audit sumber. |

Untuk P5–P8, target pelatihan pemilih adalah indikator kesalahan detektor pada bagian sumber yang disisihkan untuk pemilih. Kami menggunakan standardisasi berdasarkan bagian tersebut, regularisasi L2 dengan $C=1$, dan konfigurasi yang sama untuk keempat varian. P8 dibandingkan dengan P6 untuk mengukur nilai tambahan atribusi setelah ketidaksepakatan tersedia. P7 dibandingkan dengan P5 untuk menguji kontribusi yang sama tanpa model pendamping.

Kami menghitung TreeSHAP [31,32,33] pada skala log-odds XGBoost. Normalisasi nilai absolut kontribusi setiap fitur dengan jumlah absolut kontribusi pada aliran tersebut. Gunakan vektor nol apabila jumlahnya nol. Bentuk profil acuan dari rata-rata vektor pada bagian kalibrasi sumber untuk masing-masing kelas prediksi. Jarak atribusi adalah jumlah selisih absolut antarkomponen terhadap profil kelas prediksi yang sama. Catat biaya menghitung atribusi pada seluruh aliran sebelum seleksi.

Untuk kontribusi $\phi_{ij}$ fitur $j$ pada aliran $i$, tetapkan $v_{ij}=|\phi_{ij}|/\sum_k|\phi_{ik}|$ jika penyebut positif. Dengan profil kelas $\mu_h$, skor jarak adalah $d_i=\sum_j |v_{ij}-\mu_{\hat y_i,j}|$. Keluarkan suku bias dari normalisasi dan periksa bahwa jumlah seluruh kontribusi ditambah bias sama dengan margin mentah XGBoost dalam toleransi numerik. Jika profil suatu kelas tidak tersedia, tandai konfigurasi terkait tidak dapat dievaluasi. Karena normalisasi menghilangkan tanda, jarak ini mengukur perubahan komposisi kontribusi.

#### 3.2.1 Prediksi konformal sebagai pembanding

Kami menggunakan *split conformal* dengan probabilitas mentah $p_i(1)=p_i$ dan $p_i(0)=1-p_i$. Pada $n$ kasus kalibrasi, hitung $s_j=1-p_j(y_j)$. Untuk kandidat kelas $y$, hitung

$$
\pi_i(y)=\frac{1+\sum_{j=1}^{n}\mathbf{1}[s_j\geq 1-p_i(y)]}{n+1},
\qquad \Gamma_i=\{y:\pi_i(y)>0{,}10\}.
$$

Kami memisahkan dua analisis.

- **Aturan alami.** Putuskan otomatis hanya untuk himpunan berisi satu kelas. Tunda himpunan kosong atau berisi dua kelas. Laporkan frekuensi setiap ukuran himpunan, proporsi label benar di dalam himpunan, cakupan otomatis dan risiko selektif. Biarkan kuota aktual mengikuti hasil.
- **P9 pada kuota tetap.** Dahulukan himpunan kosong, lalu himpunan dua kelas, kemudian satu kelas. Dalam setiap kelompok, dahulukan selisih absolut nilai $\pi_i(1)$ dan $\pi_i(0)$ terkecil. Pertahankan keputusan awal untuk kasus di luar kuota. Ini merupakan aturan pemeringkatan turunan.

Tingkat salah cakup 0,10 tidak menetapkan kuota tinjauan 10%. Ketercakupan marginal nominal memerlukan asumsi pertukaran observasi kalibrasi dan uji yang belum tentu berlaku lintas jaringan atau waktu [27,28]. Pada kasus biner, P9 dapat menghasilkan urutan serupa P1 karena keduanya bergantung pada skor mentah. Ukur tumpang tindih daftar tinjauan dengan indeks Jaccard.

### 3.3 Kontrol atribusi, batas teoretis dan prioritas biaya

| ID | Sinyal atau kebijakan | Fungsi dalam evaluasi |
|---|---|---|
| P11 | Jarak L1 fitur yang distandardisasi pada data latih | Penyimpangan tanpa atribusi |
| P12 | P6 ditambah jarak P11 | Pembanding langsung P8 dengan jumlah sinyal sama |
| P13 | Jarak L1 atribusi bertanda | Mempertahankan arah kontribusi |
| P14 | P6 ditambah jarak P13 | Menguji nilai tambahan tanda |
| P15 | Prioritas berdasarkan label kesalahan aktual | Batas retrospektif bagi risiko tanpa bobot |
| P16 | Perkiraan biaya kesalahan dari kalibrasi Platt | Seleksi ulang pada setiap rasio biaya |

P11 dan P13 menggunakan pusat kelas prediksi dari data kalibrasi. Pada P13, setiap kontribusi dibagi jumlah nilai absolut kontribusi pada aliran tersebut tanpa menghapus tanda pembilang. Untuk P8 dan P12, detektor, ID, kuota, regresi logistik dan cara pelatihan sama. Hanya jenis jarak yang berbeda. P15 menggunakan label uji setelah prediksi dibekukan. Jika ada $E$ kesalahan dan $k$ slot, batas bawah risiko otomatis adalah $\max(0,E-k)/(N-k)$. P15 tidak dapat dipakai untuk keputusan aktual.

P16 menggunakan skor $r q_i$ untuk prediksi normal dan $1-q_i$ untuk prediksi serangan. Kami mengurutkan ulang aliran untuk setiap $r$ dalam 1, 5, 10, dan 20 dengan biaya tinjauan 0,1. Pada $r=1$ daftar P16 harus sama dengan P2. Pengujian ini berbeda dari perubahan bobot biaya setelah daftar tinjauan ditetapkan pada Bagian 4.4.

### 3.4 Pembentukan label kesalahan pemilih (OOF dan LODO)

Kami mempertahankan eksperimen awal sebagai acuan. Setelah melihat kekurangan contoh kesalahan pada sumber 2018, kami menambahkan analisis berikut untuk membentuk data pelatihan pemilih. Hasil revisi bersifat eksploratif. Hipotesis dan pembanding tambahan disusun setelah hasil awal diketahui.

Kami mempertahankan 10.000 ID kalibrasi sumber terpisah. Untuk membentuk data pelatihan pemilih, kami menggabungkan 30.000 ID latih detektor dan 10.000 ID pemilih menjadi 40.000 ID sumber. Setiap ID menerima satu prediksi dari model yang tidak dilatih pada ID tersebut. Kami menguji dua skema.

1. **OOF acak.** Lima fold terstratifikasi menghasilkan prediksi pada 8.000 ID per fold. Model fold dilatih pada empat fold lain. Kalibrasi dan profil dihitung pada bagian kalibrasi independen.
2. **LODO (*leave-one-day-out*).** Seluruh ID dari satu hari ditahan sekaligus. Model belajar dari hari lain. Kami juga menyingkirkan hari yang ditahan dari bagian kalibrasi sebelum menghitung probabilitas dan profil kelas. Ada empat hari sumber 2017 dan dua hari sumber 2018. Pemisahan ini menguji perbedaan antarhari tanpa mengasumsikan urutan waktu pelatihan selalu mendahului hari yang disisihkan.

Imputasi, standardisasi, kedua detektor, kalibrator dan profil setiap fold dibentuk tanpa aliran evaluasi fold. Label kesalahan diperoleh setelah skor dan sinyal fold dihitung. Regresi logistik pemilih memakai gabungan prediksi di luar fold. Saat pengujian, detektor dan kalibrator akhir kembali menggunakan pembagian awal agar keputusan dasar tetap identik. Perbedaan antara detektor fold dan detektor akhir merupakan salah satu sumber ketidakpastian. Kami menguji subsampel bersarang 10.000, 20.000, dan 40.000 ID, serta pembobotan kelas berbanding terbalik dengan frekuensi jika tersedia sedikitnya sepuluh kesalahan pada 40.000 ID. Batas ini adalah aturan analisis tambahan, tanpa jaminan kecukupan statistik. Tidak ada duplikasi sintetis.

### 3.5 Kuota dan prosedur pengujian

1. Bekukan detektor, kalibrator, profil atribusi dan pemilih sebelum memproses panel uji.
2. Simpan skor serta prediksi setiap ID tanpa menyertakan label aktual dalam masukan pemilih.
3. Urutkan kasus dalam setiap panel. Alihkan $\lfloor bN\rfloor$ kasus berprioritas tertinggi untuk kuota $b$ sebesar 0%, 5%, 10%, 15%, 20% dan 30%. Tetapkan 10% sebagai analisis utama.
4. Simpan keputusan per ID, kemudian gabungkan dengan label aktual. Pastikan kuota nol menghasilkan prediksi dan jumlah kesalahan awal yang identik untuk seluruh metode.

Pemeringkatan menggunakan seluruh panel sekaligus, sedangkan hasil aturan konformal alami disimpan secara terpisah (alur keseluruhan dirangkum pada Gambar 1). Data NPZ tidak mendukung simulasi kedatangan aliran secara berurutan.

### 3.6 Pembanding dari literatur pada keputusan awal yang tetap

Kami menetapkan skor prioritas tinggi untuk aliran yang perlu ditinjau lebih dahulu. Misalkan $H(p)=-p\ln p-(1-p)\ln(1-p)$ menyatakan entropi biner dengan konvensi $0\ln 0=0$. P17 memakai $H(p)$ dari probabilitas serangan XGBoost. P18 memakai $H(\bar p)$ dari rerata probabilitas lima jaringan yang dilatih secara independen [36]. P19 memakai rumus yang sama untuk rerata 30 prediksi satu jaringan dengan *dropout* aktif [44]. Kedua pendekatan terakhir menggunakan jaringan saraf untuk mengurutkan kasus. Keputusan yang tidak ditunda tetap mengikuti XGBoost.

Untuk P20B, kami mengadaptasi aturan B Arepalli dkk. [39] ke dua kelas. Pada setiap kelas $c$, kami mengurutkan skor kalibrasi sumber $1-p_i(c)$ dari $n_c$ aliran berlabel $c$. Ambang $q_c$ adalah nilai pada urutan $\min(n_c,\lceil 0{,}9(n_c+1)\rceil)$, dihitung mulai dari satu. Himpunan prediksi memuat kelas yang memenuhi $1-p_i(c)\leq q_c$. Keputusan otomatis hanya diberikan jika himpunan berisi satu kelas dan kelas tersebut sama dengan prediksi awal. Berbeda dari P9 yang memakai kalibrasi gabungan, P20B menetapkan ambang per kelas dan membiarkan beban tinjauan mengikuti data.

Untuk membandingkan metode pada kapasitas yang sama, kami menambahkan P20Q. Kasus yang ditunda P20B mendapat prioritas pertama. Di dalam masing-masing kelompok, kami mendahulukan kasus terdekat dengan ambang 0,5 menggunakan P1. Kami mengambil tepat sebanyak slot yang tersedia. Pembatasan kuota ini merupakan modifikasi penelitian kami dan tidak mewarisi jaminan cakupan konformal.

P22 mengadaptasi margin keyakinan Liang dkk. [24] dengan mengurutkan nilai absolut margin mentah XGBoost dari yang terkecil. Pada klasifikasi biner dengan fungsi sigmoid, jarak probabilitas ke 0,5 meningkat seiring nilai absolut margin, sedangkan entropi menurun. Karena itu, P17 dan P22 berfungsi sebagai pemeriksaan kesetaraan urutan terhadap P1. Kami tidak menghitung keduanya sebagai bukti independen.

## 4. Experimental Setup

### 4.1 Data dan pemisahan eksperimen

Panel utama menggunakan 76 fitur aliran yang dapat dipadankan pada ketiga dataset CIC. Nama kolom dinormalisasi melalui kamus alias. Label, penanda waktu, protokol dan porta tujuan tidak masuk ke dalam vektor prediktor. Dataset berasal dari CIC-IDS2017 [5] dan CSE-CIC-IDS2018 [6]. Kelas positif adalah serangan. Setiap arah transfer dilaporkan terpisah.

| Skenario | Sumber pelatihan dan kalibrasi | Pengujian | Tujuan |
|---|---|---|---|
| S1 | CIC-IDS2017 | Hari lain CIC-IDS2017 | Acuan lintas hari |
| S2 | CSE-CIC-IDS2018 | Hari lain CSE-CIC-IDS2018 | Acuan lintas hari |
| S3 | CIC-IDS2017 | CSE-CIC-IDS2018 | Transfer 2017 ke 2018 |
| S4 | CSE-CIC-IDS2018 | CIC-IDS2017 | Transfer 2018 ke 2017 |
| S5 | CIC-IDS2017 | CIC-DDoS2019 [7] | Uji tambahan model sumber 2017 |
| S6 | CSE-CIC-IDS2018 | CIC-DDoS2019 [7] | Uji tambahan model sumber 2018 |

**Inventaris data lokal.** Jumlah aliran berikut diperoleh setelah penyaringan dan deduplikasi, dengan urutan pemrosesan yang dijelaskan pada Bagian 4.2. Semua berkas memiliki 76 kolom fitur. Tidak ditemukan ID ganda dalam atau antarberkas. ID berupa hash vektor fitur, sehingga pemeriksaan ini belum menyingkirkan ketergantungan antarsesi.

| Berkas | Cakupan | Aliran | Serangan |
|---|---|---:|---:|
| 17train.npz | Senin–Kamis | 50.000 | 5.436 |
| 17test.npz | Jumat | 20.000 | 5.243 |
| 18train.npz | 14–15 Februari | 50.000 | 4.596 |
| 18test.npz | 16 Februari | 20.000 | 9.326 |
| 19test.npz | Portmap dan UDPLag | 15.997 | 14.177 |

Panel 2019 memuat 88,6% serangan dan hanya dua berkas. S5 dan S6 memakai ID uji yang sama. Keduanya mengukur transfer dari dua sumber ke satu panel terbatas. Panel ini telah dieksplorasi sebelum perumusan analisis lanjutan dan tidak mewakili seluruh CIC-DDoS2019.

Untuk setiap sumber, hari uji dipisahkan sebelum pembentukan bagian pelatihan, kalibrasi dan pemilih. Berkas NPZ hanya menyimpan fitur, label biner dan ID. Di dalam setiap panel latih berukuran 50.000, kami menggunakan pembagian terstratifikasi tetap dengan seed 42 untuk pelatihan detektor (60%), kalibrasi (20%) dan pelatihan pemilih (20%). Manifes tetap untuk seluruh seed model. Bagian kalibrasi digunakan untuk Platt, isotonik, profil atribusi dan skor konformal mentah. Tidak ada model detektor yang dilatih pada bagian tersebut. Evaluasi tambahan berdasarkan waktu memerlukan pemetaan ulang ID ke metadata sumber.

Kami mencocokkan hash dan ukuran panel dengan inventaris lokal. Informasi konflik label sebelum deduplikasi dan keluarga serangan tidak dapat direkonstruksi dari NPZ. Nilai fitur yang hilang diimputasi dengan median bagian pelatihan detektor.

### 4.2 Rekonstruksi panel dan skenario tambahan

**Rekonstruksi panel.** Kami menggunakan generator acak NumPy dengan seed 2404. Urutan pemberian prioritas mengikuti nama berkas 2017 yang diurutkan, tanggal 14–16 Februari 2018, Portmap dan UDPLag 2019, lalu 21 Februari dan 2 Maret 2018. Urutan deduplikasi mendahulukan panel latih 2017 dan 2018, diikuti panel uji 2017, 2018, 2019 dan dua hari tambahan. Seluruh ID dan label biner lima panel lama dicocokkan dengan NPZ. Nama berkas memberikan identitas hari pada data latih 2017. Kami memulihkan keluarga serangan untuk semua panel dan cap waktu pada berkas 2018 serta dua berkas 2019. Arsip 2017 yang digunakan tidak menyertakan cap waktu per aliran.

| Skenario | Sumber | Hari uji CSE-CIC-IDS2018 | Aliran | Serangan |
|---|---|---|---:|---:|
| S7 dan S8 | 2017 dan 2018, berurutan | 21 Februari | 20.000 | 11.781 |
| S9 dan S10 | 2017 dan 2018, berurutan | 2 Maret | 20.000 | 3.948 |

Hari tambahan tidak dipakai untuk pelatihan, kalibrasi atau pengembangan awal pemilih. Dari setiap berkas, prioritas acak menyaring hingga 60.000 baris sebelum deduplikasi. Kami membuang vektor yang sama dengan panel terdahulu dan membatasi setiap panel baru hingga 20.000 ID. Kedua sumber diuji pada ID target yang sama.

### 4.3 Ukuran evaluasi

Misalkan $A$ adalah himpunan keputusan otomatis, $D$ himpunan kasus tertunda, dan $N=|A|+|D|$. Cakupan dan risiko selektif didefinisikan sebagai

$$
C=\frac{|A|}{N}, \qquad
R(C)=\frac{\sum_{i\in A}\mathbf{1}[\hat y_i\ne y_i]}{|A|}.
$$

Ukuran utama adalah $R(0{,}90)$ dengan cakupan aktual setelah pembulatan dilaporkan. Hitung luas di bawah kurva risiko–cakupan (AURC) sebagai rata-rata risiko kumulatif untuk seluruh ukuran himpunan otomatis dari 1 hingga $N$, dimulai dari kasus berprioritas tinjauan terendah. Nilai lebih rendah menunjukkan lebih sedikit kesalahan pada keputusan yang dipertahankan.

| Aspek | Ukuran pendamping |
|---|---|
| Kalibrasi | Brier score, ECE dengan 10 interval sama lebar, diagram reliabilitas dan jumlah sampel per interval |
| Keputusan otomatis | FN yang tersisa dibagi seluruh serangan pada panel, FP yang tersisa dibagi seluruh aliran normal |
| Efektivitas penundaan | Proporsi FP dan FN awal yang masuk ke daftar tinjauan, serta proporsi kasus tertunda yang awalnya benar |
| Kepercayaan berlebih | Kesalahan dengan keyakinan mentah minimal 0,95 dan proporsinya yang berhasil dialihkan |
| Beban operasional | Jumlah kasus tertunda, komposisi kelas, waktu komputasi pemilih dan throughput |

Jika penyebut nol, ukuran dilaporkan sebagai tidak terdefinisi.

#### 4.3.1 Kesalahan berkeyakinan tinggi

Tetapkan keyakinan mentah $h_i=\max(p_i,1-p_i)$. Gunakan ambang utama 0,95 dan analisis sensitivitas pada 0,90 serta 0,99. Pertahankan kelompok yang sama untuk semua kebijakan agar perubahan kalibrasi tidak mengubah penyebut. Untuk ambang $t$, kelompok utama terdiri atas serangan yang semula diprediksi normal dengan $p_i\leq 1-t$.

Laporkan jumlah awal, jumlah yang dialihkan dan jumlah yang tetap lolos. Untuk setiap kebijakan, bagi banyaknya FN berkeyakinan tinggi yang dialihkan dengan jumlah awal FN berkeyakinan tinggi. Tampilkan hasil analog untuk FP berkeyakinan tinggi. Pada perbandingan P8 dan P6, laporkan kasus yang hanya ditemukan P8, hanya ditemukan P6, ditemukan keduanya atau terlewat keduanya. Pengalihan tambahan pada kuota tetap dapat menggantikan kasus lain yang juga penting.

#### 4.3.2 Biaya komputasi atribusi

Pengukuran terpisah mencakup imputasi, inferensi XGBoost, inferensi Random Forest, TreeSHAP beserta pemeriksaan aditivitas, penilaian risiko dan pemeringkatan. Kami menggunakan kelompok berukuran 1 dan 1.024 untuk komputasi fitur serta inferensi. Pemeringkatan kuota tetap dihitung per panel. Model menggunakan lima utas dan BLAS dibatasi pada satu utas untuk pengukuran CPU.

Setiap jalur hanya menghitung fitur dan skor yang digunakan. Selisih waktu P8 terhadap P6 dan P7 terhadap P5 mengukur tambahan beban jalur yang menyertakan TreeSHAP.

### 4.4 Sensitivitas biaya dan kapasitas analis

Dengan biaya satu FP sebagai satuan, definisikan biaya parsial per aliran

$$
J(r,c)=\frac{FP_A+rFN_A+c|D|}{N}.
$$

Kami menggunakan rasio biaya FN terhadap FP $r\in\{1,5,10,20\}$ dan biaya tinjauan $c\in\{0,0{,}1,0{,}5,1\}$. Besaran ini mencakup kesalahan otomatis dan jumlah tinjauan. Kesalahan setelah pemeriksaan analis serta kerugian akibat keterlambatan belum terukur. Pada kuota identik, komponen biaya tinjauan sama untuk semua kebijakan. Variasi $c$ hanya memengaruhi perbandingan antarkuota.

### 4.5 Diagnosis dan simulasi operasional

Kami mengukur persentil 10, median dan persentil 90 skor serangan menurut TP, TN, FP dan FN. Untuk FN dengan probabilitas serangan XGBoost paling tinggi 0,05, kami menghitung proporsi dengan skor Random Forest juga paling tinggi 0,05. Penilaian deteksi kesalahan menggunakan AUROC dan *average precision* (AP sebagai ringkasan kurva presisi–recall). Kelas positif adalah keputusan yang salah. Pada subset prediksi normal berkeyakinan tinggi, kelas positif adalah FN dan pembandingnya TN. AP dibaca bersama prevalensi kesalahan pada subset yang sama. Untuk menilai tumpang tindih atribusi, kami menguji kemampuan jarak P10 dan P13 memisahkan dua kelompok tersebut terhadap P11. Diagnosis ini tidak mengidentifikasi sebab kausal.

P1, P2 dan P4 juga diuji dengan ambang persentil 90 skor pada 10.000 ID pemilih sumber. Kasus dengan skor minimal sebesar ambang ditunda, termasuk seluruh skor seri. Kuota aktual dapat melampaui atau kurang dari 10%. Kami melaporkan cakupan, risiko dan selisih kapasitas terhadap target. Jika cap waktu tersedia, kami membandingkan pemeringkatan panel dengan kuota 10% pada setiap jendela kalender 30 menit yang memiliki observasi. Urutan hanya memerlukan data jendela berjalan setelah ditutup. Data merupakan sampel dan waktu mentah tidak divalidasi terhadap jam jaringan. Hasil tidak mengukur keterlambatan layanan analis.

### 4.6 Analisis statistik

Kontras utama adalah risiko P8 dikurangi risiko P6 pada cakupan 90% untuk masing-masing arah transfer. Selisih negatif mengindikasikan bahwa penambahan atribusi mengurangi risiko. Bandingkan juga P2 dan P3 dengan P1 agar manfaat kalibrasi dapat dinilai tanpa pemilih terlatih.

Kami menggunakan 2.000 pengambilan ulang berpasangan dengan seed 2026. ID diambil dengan pengembalian di dalam setiap panel menggunakan indeks yang sama untuk seluruh metode dan seed. Peringkat dan kuota dihitung kembali per sampel. Selisih dirata-ratakan antar-seed sebelum menghitung interval persentil 95%. Simpangan baku antar-seed dilaporkan terpisah. Korelasi antaraliran dapat mempersempit interval berbasis ID.

Analisis kuota tambahan serta S5 dan S6 bersifat eksploratif. Pengulangan model serta panel uji yang dipakai kembali tidak dihitung sebagai observasi independen. Analisis blok waktu dan keluarga serangan memerlukan metadata tambahan.

Kami menghitung interval t berpasangan 95% pada selisih risiko antar-seed, terpisah dari bootstrap ID. Seed menggunakan data yang sama sehingga interval hanya menggambarkan variasi algoritmik. Untuk perbandingan sekunder, nilai p dua sisi disesuaikan dengan metode Holm pada seluruh kombinasi kontras tambahan dan skenario yang tersedia. Pada panel bercap waktu, bootstrap 2.000 kali mengambil ulang blok 30 menit secara berpasangan, mempertahankan daftar tinjauan yang sudah terbentuk dan menghitung ulang pembilang serta penyebut risiko. Interval blok bersyarat pada keputusan tetap. Sedikit blok dan ketergantungan antarblok membatasi interpretasinya.

### 4.7 Uji transfer dengan skema fitur terpisah

Kami melatih ulang detektor, kalibrator dan pemilih untuk P0–P16 dengan tiga besaran bersama, yaitu durasi dalam mikrodetik dan jumlah paket maju serta balik. Untuk berkas UNSW_NB15_testing-set.csv [8], durasi dalam detik dikalikan satu juta dan dibulatkan, sedangkan spkts dan dpkts dipakai sebagai padanan arah paket. Perbedaan definisi awal aliran dan ekstraktor masih mungkin ada. Baris tidak hingga atau negatif dikeluarkan. Pada setiap berkas kami mempertahankan kemunculan pertama setiap vektor unik dan mengeluarkan vektor uji yang muncul di salah satu sumber latih. Penyusutan ruang fitur dapat menyatukan aliran dengan label berbeda. Hasil berlaku untuk vektor yang tersisa.

Kami menggunakan pembagian sumber 60/20/20 dengan pemilih LODO dan lima seed. Kedua model sumber diuji kembali pada tiga panel tujuan dengan skema yang sama. Angka ini dipisahkan dari hasil 76 fitur karena komposisi panel dan masukan model berubah.

### 4.8 Protokol perbandingan tambahan

Analisis eksploratif ini disusun setelah hasil utama diketahui. Kami menggunakan S1–S10 dan lima benih per skenario. Untuk setiap pasangan sumber dan benih, kami melatih ulang XGBoost pada 30.000 aliran sumber dan memeriksa kesamaan persis probabilitas serta ID uji dengan hasil tersimpan. P20B menggunakan 10.000 aliran kalibrasi sumber. Jaringan pendamping memakai 76 fitur dengan imputasi median dan standardisasi yang dihitung pada 30.000 aliran latih. Setiap jaringan memiliki dua lapisan tersembunyi berisi 64 dan 32 unit ReLU serta keluaran sigmoid. Pelatihan menggunakan entropi silang biner, Adam dengan laju belajar 0,001, 15 epoch dan ukuran minibatch 256. P18 menggunakan lima inisialisasi terpisah tanpa dropout. P19 menggunakan dropout 0,20 setelah setiap lapisan tersembunyi saat pelatihan dan inferensi.

Kami mempertahankan pemilih P8 dan P12 yang dilatih dengan menyisihkan satu hari secara bergantian (LODO) seperti pada Tabel 5. Pemeringkatan menggunakan kuota 10% yang dibulatkan ke bawah dan pemecah seri acak yang sama dengan benih 2026. P20B dievaluasi terpisah tanpa batas kuota. Kesamaan kuota menyetarakan jumlah tinjauan, sedangkan biaya komputasi dan kebutuhan data untuk melatih pemilih dapat berbeda. Label uji hanya dipakai setelah daftar tinjauan terbentuk. Perbandingan ini mengevaluasi adaptasi metode pada tugas yang sama dan tidak mereplikasi seluruh eksperimen publikasi asal.

## 5. Results and Discussion

Hasil lengkap per kebijakan, analisis ambang dan sensitivitas tersedia dalam [lampiran hasil](notebook5/hasil.md). Pada eksperimen awal, tiga panel uji berisi 55.997 ID unik. Keenam skenario awal menggunakan kembali panel tersebut dengan detektor sumber yang berbeda. Jumlah ID unik tidak bertambah ketika seed diganti.

### 5.1 Kelayakan pelatihan pemilih risiko

Dari 10.000 aliran untuk melatih pemilih, detektor sumber 2017 menghasilkan 30, 32, 28, 31, dan 24 kesalahan menurut urutan seed 42, 1, 7, 123, dan 2024. Untuk sumber 2018, jumlahnya 0, 1, 1, 1, dan 1. Pada seed 42, regresi logistik tidak dapat dilatih karena seluruh label kesalahan bernilai nol. Kami mengeluarkan P5–P8 pada seed ini di S2, S4 dan S6 tanpa mengganti model atau memasukkan label target.

Dengan demikian, P5–P8 pada ketiga skenario tersebut hanya memiliki empat seed dan setiap pemilih belajar dari satu contoh kesalahan. Hasilnya bersifat eksploratif. P0–P4, P9 dan P10 tetap tersedia untuk seluruh seed. P10 ditambahkan setelah audit sumber untuk menilai jarak atribusi tanpa melatih pemilih.

### 5.2 Kalibrasi lintas jaringan

Pada S3, Brier score meningkat dari 0,3513 untuk skor mentah menjadi 0,4155 setelah Platt dan 0,4285 setelah isotonik. ECE juga meningkat dari 0,3976 menjadi 0,4378 dan 0,4460. Pada S4, isotonik sedikit menurunkan ECE dari 0,3735 menjadi 0,3690, tetapi Brier score memburuk dari 0,3380 menjadi 0,3510. Kalibrasi sumber tidak memberikan perbaikan yang konsisten di kedua jaringan tujuan.

![Diagram reliabilitas untuk enam skenario](gambar6/kalibrasi.png)

*Gambar 2. Setiap titik menggabungkan observasi dalam satu interval skor lintas seed. Ukuran titik mencerminkan jumlah prediksi. Garis putus-putus menunjukkan kalibrasi sempurna.*

### 5.3 Risiko pada kuota tinjauan 10%

**Tabel 1. Persentase kesalahan di antara keputusan otomatis.** Rerata menggunakan seluruh seed yang tersedia per kebijakan. Pada S1–S4, sebanyak 2.000 dari 20.000 aliran ditunda. Pada S5–S6, sebanyak 1.599 dari 15.997 aliran ditunda. P0 memilih secara acak, P1 memilih prediksi dekat ambang dan P4 menggunakan ketidaksepakatan model.

| Skenario | P0 | P1 | P4 | P6 | P8 | P9 | P10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| S1 | 11,01 | 11,98 | 11,80 | 11,56 | 9,05 | 11,98 | 10,10 |
| S2 | 53,06 | 55,95 | 50,11 | 55,06 | 55,11 | 56,13 | 51,12 |
| S3 | 46,56 | 40,75 | 40,72 | 40,76 | 40,77 | 40,75 | 47,61 |
| S4 | 38,48 | 36,98 | 32,90 | 38,48 | 38,14 | 36,69 | 41,48 |
| S5 | 88,67 | 88,43 | 87,80 | 87,87 | 87,89 | 88,43 | 88,55 |
| S6 | 87,92 | 90,78 | 90,44 | 92,52 | 91,02 | 90,77 | 90,85 |

Pada S3, risiko P4 hampir sama dengan P1. Selisihnya −0,029 poin persentase (IK 95% −0,062 hingga 0,003). Pada S4, P4 mengurangi risiko terhadap P1 sebesar 4,081 poin (IK selisih −4,243 hingga −3,904). Ketika P4 dibatasi pada empat seed yang juga tersedia bagi P8 di S4, risikonya 33,36% dibandingkan 38,14% untuk P8.

![Kurva risiko terhadap cakupan](gambar6/risiko.png)

*Gambar 3. Garis vertikal menunjukkan cakupan 90%. Kurva memakai langkah satu poin persentase. AURC dalam lampiran dihitung pada seluruh ukuran himpunan otomatis.*

### 5.4 Nilai tambahan atribusi dan kesalahan berkeyakinan tinggi

**Tabel 2. Selisih risiko P8 dikurangi P6 dalam poin persentase.** SD mengukur variasi selisih antar-seed. Interval bootstrap bersyarat pada model yang sudah dilatih. Dua kolom terakhir menunjukkan rata-rata jumlah FN berkeyakinan minimal 95% yang dialihkan per seed berpasangan.

| Skenario | Seed | Selisih | SD | IK 95% | FN dialihkan P6 | FN dialihkan P8 |
|---|---:|---:|---:|---|---:|---:|
| S1 | 5 | −2,509 | 1,623 | [−2,682 hingga −2,329] | 75,6 | 525,8 |
| S2 | 4 | +0,044 | 0,052 | [0,013 hingga 0,167] | 9,5 | 6,0 |
| S3 | 5 | +0,002 | 0,003 | [0,000 hingga 0,006] | 0 | 0 |
| S4 | 4 | −0,340 | 0,698 | [−0,386 hingga −0,272] | 0 | 0 |
| S5 | 5 | +0,021 | 0,244 | [−0,031 hingga 0,075] | 1.507,6 | 1.505,6 |
| S6 | 4 | −1,504 | 1,292 | [−1,729 hingga −1,285] | 535,5 | 743,5 |

Pada S1, P8 mengalihkan 460,2 FN berkeyakinan tinggi yang tidak dipilih P6, sedangkan P6 sendiri mengalihkan 10,0 yang tidak dipilih P8. Kedua kebijakan memilih 65,6 kasus yang sama. Keuntungan bersih rata-rata mencapai 450,2 kasus dari 2.148,8 FN berkeyakinan tinggi.

Pola tersebut tidak berulang pada transfer dua arah. Pada S3 dan S4 terdapat rata-rata 495,4 dan 5.158,0 FN berkeyakinan tinggi pada seed berpasangan. Seluruhnya tetap diputuskan otomatis oleh P6 dan P8. Pada S4, jumlah FN otomatis kedua metode sama, yaitu 5.237,0. Pengurangan rata-rata 61,25 FP menjelaskan seluruh penurunan risiko P8. SD antar-seed yang lebih besar daripada selisih rata-rata juga membatasi generalisasi hasil S4.

![Perbandingan proporsi kesalahan yang dipilih](gambar6/tinjauan.png)

*Gambar 4. Proporsi FP dan FN awal yang dialihkan untuk ditinjau. Tanda garis pada S3 menunjukkan tidak adanya FP awal. Kasus tertunda belum tentu dikoreksi.*

### 5.5 Prediksi konformal

Pada S3, aturan konformal alami memasukkan label benar pada 33,40% aliran dan memberikan satu label pada 34,97% aliran. Pada S4, angkanya masing-masing 43,28% dan 68,64%. Pada S2, rata-rata 99,55% himpunan kosong. Karena aturan alami hanya mengotomatiskan 0,45% kasus di S2, risiko selektif 1,39% harus dibaca bersama beban tinjauan yang sangat tinggi. Cakupan label nominal 90% tidak tercapai pada keenam skenario.

Pada kuota tetap, indeks Jaccard daftar tinjauan P9 dan P1 mencapai 0,9996 pada S3 dan 0,8047 pada S4. Kedekatan hasil di S3 sesuai dengan penggunaan skor mentah yang sama oleh kedua aturan.

### 5.6 Biaya kesalahan dan komputasi

Pada S4, P4 mengalihkan rata-rata 69,81% FP tetapi hanya 1,57% FN awal. Dengan biaya tinjauan 0,1 dan bobot kesalahan sama, biaya parsial per aliran P4 sebesar 0,3061, lebih rendah daripada P0 sebesar 0,3564. Ketika biaya FN menjadi lima kali biaya FP, urutan berbalik menjadi 1,3376 untuk P4 dan 1,2973 untuk P0. Pada S3, P4 tetap lebih rendah daripada P0 pada rasio lima (1,8424 dan 2,1052). Pemilihan kebijakan berdasarkan risiko agregat saja dapat mengabaikan biaya serangan yang terlewat.

**Tabel 3. Pengukuran CPU pada S3, seed 42.** Waktu mencakup imputasi, model yang diperlukan, penilaian risiko dan atribusi jika digunakan. Setiap jalur menjalani satu putaran pemanasan dan lima putaran pengukuran. Pemeringkatan 20.000 kasus diukur terpisah dengan median 1,97 ms.

| Kebijakan | Median 1 aliran (ms) | Median 1.024 aliran (ms) | P95 1.024 aliran (ms) | Aliran/detik pada kelompok 1.024 |
|---|---:|---:|---:|---:|
| P5 | 0,575 | 0,985 | 1,246 | 1.006.734 |
| P6 | 13,642 | 14,305 | 15,158 | 71.175 |
| P7 | 1,117 | 15,910 | 19,916 | 61.990 |
| P8 | 14,170 | 29,366 | 34,342 | 34.041 |

Pengukuran mencakup 160 kelompok tunggal dan 95 kelompok berukuran 1.024 per jalur. Berdasarkan waktu rata-rata kelompok besar, tambahan waktu per 1.000 aliran sekitar 15,3 ms untuk P8 terhadap P6 dan 15,1 ms untuk P7 terhadap P5. Puncak memori proses Windows sebesar 211,3 MiB mencakup pelatihan dan pemanasan. Angka ini tidak mengukur memori setiap kebijakan secara terpisah. Waktu antrean analis tidak diukur karena metadata waktu kedatangan dan layanan tidak tersedia.

### 5.7 Apakah penambahan contoh kesalahan memperbaiki pemilih?

**Tabel 4. Jumlah kesalahan yang tersedia untuk pelatihan pemilih.** Rentang menunjukkan nilai minimum dan maksimum dari lima seed. Bagian awal memuat 10.000 kasus, sedangkan dua metode berikutnya memakai 40.000 prediksi di luar data latih detektor fold.

| Sumber | Awal | OOF acak | LODO | Hari penyumbang kesalahan terbanyak |
|---|---:|---:|---:|---|
| 2017 | 24–32 | 82–92 | 4.392–4.407 | Rabu, rata-rata 4.082,8 |
| 2018 | 0–1 | 5–7 | 1.403–1.414 | 15 Februari, rata-rata 1.339,4 |

LODO memungkinkan seluruh pemilih dilatih pada lima seed. Namun, sekitar 93% kesalahan sumber 2017 dan 95% kesalahan sumber 2018 terkonsentrasi pada satu hari masing-masing. Pertambahan contoh tidak sebanding dengan pertambahan keragaman kondisi. OOF acak pada sumber 2018 tetap memiliki sangat sedikit kesalahan.

Pada S3, risiko P8 dengan OOF acak sebesar 40,76%, sedangkan LODO menghasilkan 51,66%. Pada S4, angkanya 36,67% dan 40,47%. Untuk LODO di S4, peningkatan ukuran sampel dari 10.000 menjadi 20.000 dan 40.000 menghasilkan risiko 39,73%, 39,56% dan 40,47%. Pembobotan kelas pada 40.000 kasus menurunkan risiko menjadi 38,48%. Pada S3, pembobotan hanya mengubah risiko dari 51,66% menjadi 51,58%. Dengan demikian, kelangkaan label kesalahan pada eksperimen awal merupakan kendala nyata, tetapi penggantian prosedur pelatihan tidak dengan sendirinya memperbaiki transfer.

### 5.8 Apakah atribusi mengungguli jarak fitur?

**Tabel 5. Risiko otomatis pada kuota 10%, dalam persen.** Semua pemilih terlatih pada tabel ini menggunakan LODO dengan 40.000 observasi dan lima seed. P15 menyatakan risiko minimum retrospektif. Dua kolom terakhir menghitung rata-rata jumlah FN berkeyakinan minimal 95% yang dialihkan.

| Skenario | P6 | P8 | P12 | P14 | P15 | FN tinggi P8 | FN tinggi P12 |
|---|---:|---:|---:|---:|---:|---:|---:|
| S1 | 12,25 | 12,23 | 12,25 | 12,25 | 1,16 | 0 | 0 |
| S2 | 50,13 | 52,34 | 50,66 | 51,02 | 47,92 | 24,0 | 24,0 |
| S3 | 48,69 | 51,66 | 48,69 | 46,45 | 40,56 | 2,0 | 162,2 |
| S4 | 41,21 | 40,47 | 41,15 | 42,06 | 31,72 | 71,4 | 109,6 |
| S5 | 90,60 | 89,33 | 90,58 | 89,63 | 87,36 | 1.304,8 | 1.126,8 |
| S6 | 89,64 | 90,83 | 88,63 | 90,96 | 86,54 | 671,6 | 1.088,2 |
| S7 | 56,88 | 54,35 | 56,88 | 54,36 | 54,34 | 1.998,4 | 1.542,4 |
| S8 | 55,22 | 56,64 | 55,17 | 56,95 | 54,34 | 1.586,6 | 1.851,2 |
| S9 | 21,66 | 19,09 | 21,66 | 19,35 | 10,85 | 456,6 | 48,2 |
| S10 | 17,90 | 21,82 | 19,66 | 21,82 | 10,84 | 20,8 | 410,4 |

Pada S3, selisih risiko P8 terhadap P12 adalah +2,97 poin persentase (IK antar-seed 95% −2,21 hingga +8,15). Pada S4, selisihnya −0,68 poin (−2,54 hingga +1,18). Keduanya mencakup nol. Pada S4, P8 memiliki risiko rata-rata lebih rendah tetapi mengalihkan 38,2 FN berkeyakinan tinggi lebih sedikit daripada P12.

Koreksi Holm mencakup 60 pengujian sekunder, yakni enam kontras pada sepuluh skenario. Di antara sepuluh perbandingan P8 terhadap P12, dua memiliki nilai p terkoreksi di bawah 0,05. P8 lebih rendah 2,57 poin pada S9 (p = 0,0222) dan lebih tinggi 2,20 poin pada S6 (p = 0,0329). Pada hari uji yang sama dengan S9, pergantian sumber menjadi 2018 pada S10 mengubah arah selisih titik. Tidak tersedia bukti keunggulan yang konsisten lintas jaringan.

![Selisih risiko P8 dan P12 serta kesalahan bersama](gambar6/diagnosis.png)

*Gambar 5. Kiri, selisih risiko P8 terhadap P12 dengan IK t 95% antar-seed. Kanan, proporsi FN berkeyakinan tinggi XGBoost yang juga diprediksi normal dengan keyakinan minimal 95% oleh Random Forest. Proporsi dihitung dari total lintas seed.*

### 5.9 Mengapa kesalahan berkeyakinan tinggi sulit dikenali?

**Skor dan kegagalan bersama.** Pada S3, rata-rata median skor serangan untuk FN dan TN masing-masing 0,0878 dan 0,0093. Pada S4, median keduanya berdekatan, yaitu 0,000309 dan 0,000325. Dari rata-rata 495,4 FN berkeyakinan tinggi XGBoost pada S3, sebanyak 449,6 juga diprediksi normal dengan keyakinan tinggi oleh Random Forest (90,8%). Pada S4, jumlahnya 4.822,8 dari 5.149,0 (93,7%). Angka S4 menggunakan kelima seed, berbeda dari empat seed berpasangan pada Tabel 2. Dua detektor dapat sepakat ketika keduanya keliru.

**Tabel 6. Deteksi kesalahan, bukan klasifikasi serangan.** Setiap pasangan adalah AUROC dan AP. Subset normal yakin mencakup prediksi normal dengan probabilitas serangan maksimal 0,05. Prevalensi kesalahan rata-rata pada subset tersebut adalah 4,45% di S3 dan 34,94% di S4.

| Indikator | S3 seluruh | S3 normal yakin | S4 seluruh | S4 normal yakin |
|---|---:|---:|---:|---:|
| P4 ketidaksepakatan | 0,962 / 0,966 | 0,522 / 0,152 | 0,650 / 0,590 | 0,603 / 0,379 |
| P10 atribusi absolut | 0,378 / 0,506 | 0,118 / 0,026 | 0,330 / 0,294 | 0,232 / 0,237 |
| P11 fitur | 0,007 / 0,281 | 0,044 / 0,024 | 0,743 / 0,605 | 0,713 / 0,576 |
| P13 atribusi bertanda | 0,959 / 0,967 | 0,292 / 0,081 | 0,401 / 0,319 | 0,323 / 0,263 |

Arah skor ditetapkan sebelum evaluasi. AUROC jauh di bawah 0,5 berarti kasus salah cenderung memperoleh prioritas lebih rendah daripada kasus benar. Pada S3, AUROC P13 turun dari 0,959 ke 0,292 ketika analisis dibatasi pada prediksi normal yakin. Koefisien tumpang tindih histogram jarak P10 antara FN dan TN pada subset ini adalah 0,257 di S3 dan 0,473 di S4. Untuk P13 koefisiennya 0,283 dan 0,574. Nilai ini merupakan jumlah minimum proporsi kedua kelompok pada 40 interval sama lebar sepanjang rentang jarak 0–2. Tumpang tindih rendah dapat disertai urutan prioritas yang terbalik.

**Keluarga serangan.** Pada S3, dari 490,4 FN berkeyakinan tinggi keluarga Hulk, P8 dengan LODO mengalihkan rata-rata 2,0 kasus. Kelima observasi SlowHTTPTest tetap lolos. Pada S4, P8 mengalihkan 70,2 dari 193,0 kasus PortScan tetapi hanya 0,4 dari 4.885 kasus DDoS dan 0,8 dari 71 kasus Bot. Pada S7, 1.998,4 kasus yang dialihkan berasal dari HOIC dan tidak satu pun dari 55 kasus LOIC-UDP. Sampel keluarga kecil tidak mendukung klaim generalisasi per keluarga.

### 5.10 Biaya dan kapasitas tinjauan

**Tabel 7. Biaya parsial per aliran pada kuota 10% dan biaya tinjauan 0,1.** Daftar P16 dihitung ulang untuk setiap rasio.

| Skenario | Kebijakan | r = 1 | r = 5 | r = 10 | r = 20 |
|---|---|---:|---:|---:|---:|
| S3 | P2 | 0,3768 | 1,8438 | 3,6775 | 7,3450 |
| S3 | P16 | 0,3768 | 1,8376 | 3,6652 | 7,3204 |
| S4 | P2 | 0,3437 | 1,3912 | 2,7005 | 5,3192 |
| S4 | P16 | 0,3437 | 1,4149 | 2,7307 | 5,3277 |

Pada rasio lima, P16 mengurangi biaya terhadap P2 di S3 tetapi meningkatkannya di S4. Pada S4, kontrol acak mencapai 1,2973, lebih rendah daripada P4 (1,3376) dan P16 (1,4149). Pembobotan konsekuensi kesalahan tetap bergantung pada kualitas probabilitas masukan.

**Tabel 8. Ambang tetap dari sumber.** Penyimpangan positif menyatakan kelebihan beban terhadap kapasitas tinjauan 10%. Cakupan adalah proporsi keputusan otomatis.

| Skenario | Aturan | Cakupan (%) | Risiko (%) | Kelebihan tinjauan (poin persentase) |
|---|---|---:|---:|---:|
| S3 | P1 | 42,80 | 4,21 | 47,20 |
| S3 | P2 | 42,63 | 4,22 | 47,38 |
| S3 | P4 | 39,42 | 9,06 | 50,58 |
| S4 | P1 | 68,60 | 36,95 | 21,40 |
| S4 | P2 | 68,60 | 36,95 | 21,40 |
| S4 | P4 | 27,99 | 13,82 | 62,01 |

Pada S3, pemeringkatan P4 per jendela 30 menit menghasilkan cakupan 90,005% dengan risiko 40,71%. Untuk ambang sumber P4, risiko yang lebih rendah dibayar dengan peninjauan sekitar 60,58% kasus. Karena itu, risiko kedua aturan perlu dibaca bersama kapasitas yang digunakan.

Interval t antar-seed untuk selisih awal P8 terhadap P6 pada S4 mencapai −1,45 hingga +0,77 poin, lebih lebar daripada interval berbasis ID pada Tabel 2. Pada S3 terdapat hanya tujuh blok 30 menit berisi data. Bootstrap blok P8 terhadap P12 dengan LODO menghasilkan interval 0 hingga 35,38 poin dari 1.995 sampel ulang dengan penyebut positif. Lima sampel lainnya tidak menyisakan keputusan otomatis pada sedikitnya satu kombinasi. Konsentrasi waktu ini membatasi interpretasi lintas periode.

### 5.11 Kontrol lintas keluarga dataset

Setelah penyelarasan tiga fitur dan penyaringan vektor, panel UNSW-NB15 menyisakan 77.126 aliran dengan 38.341 serangan. Pada sumber 2017, risiko otomatis P8 dan P12 masing-masing 51,73% dan 49,64%. Pada sumber 2018 nilainya 50,95% dan 49,78%. Pada kedua sumber, P12 memiliki risiko titik lebih rendah daripada P8. Hasil ini hanya membandingkan metode pada skema tiga fitur yang sama. [Lampiran revisi](notebook5/revisi.md) memuat seluruh metode, kontrol CIC dengan tiga fitur, perbandingan antar-seed dan hasil per keluarga.

### 5.12 Perbandingan dengan metode dari literatur

**Tabel 9. Risiko kesalahan di antara keputusan otomatis pada kuota tinjauan 10% (%).** Setiap nilai adalah rerata lima benih. P8 dan P12 memakai LODO. P18 menggunakan ensemble jaringan saraf, P19 menggunakan Monte Carlo dropout, dan P20Q menggunakan triase konformal dengan kuota tetap.

| Panel | P1 | P4 | P8 | P12 | P18 | P19 | P20Q |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S1 | 11,98 | 11,80 | 12,23 | 12,25 | 5,93 | 5,20 | 6,77 |
| S2 | 55,95 | 50,11 | 52,34 | 50,66 | 57,64 | 50,15 | 55,95 |
| S3 | 40,75 | 40,72 | 51,66 | 48,69 | 41,32 | 41,08 | 40,75 |
| S4 | 36,98 | 32,90 | 40,47 | 41,15 | 39,32 | 39,19 | 36,98 |
| S5 | 88,43 | 87,80 | 89,33 | 90,58 | 90,95 | 88,16 | 88,43 |
| S6 | 90,78 | 90,44 | 90,83 | 88,63 | 88,97 | 88,33 | 90,78 |
| S7 | 54,58 | 54,65 | 54,35 | 56,88 | 54,55 | 58,22 | 54,58 |
| S8 | 55,46 | 55,22 | 56,64 | 55,17 | 54,34 | 54,35 | 55,46 |
| S9 | 20,96 | 21,67 | 19,09 | 21,66 | 19,07 | 20,01 | 20,97 |
| S10 | 21,92 | 17,90 | 21,82 | 19,66 | 21,59 | 21,10 | 21,92 |

Pada seluruh 50 pasangan skenario dan benih, P17 dan P22 memilih daftar aliran yang identik dengan P1. Karena itu, Tabel 9 hanya menampilkan P1 untuk ketiganya. Pada S3 dan S4, P20Q juga memilih daftar yang sama dengan P1. Kesamaan ini tidak berlaku pada seluruh panel. Pada S1, risiko P20Q mencapai 6,77% dibandingkan dengan 11,98% untuk P1.

**Tabel 10. Risiko dan jumlah serangan terlewat berkeyakinan tinggi yang dialihkan pada kuota 10%.** S3 menguji transfer 2017 ke 2018 dan S4 arah sebaliknya. Pada setiap benih tersedia 2.000 slot. Rerata jumlah FN dengan keyakinan minimal 95% sebelum tinjauan adalah 495,4 pada S3 dan 5.149,0 pada S4. Hitungan desimal menunjukkan rerata lima benih.

| Kebijakan | S3 risiko (%) | S3 FN dialihkan | S4 risiko (%) | S4 FN dialihkan |
| --- | ---: | ---: | ---: | ---: |
| P1 | 40,75 | 0,0 | 36,98 | 0,0 |
| P4 | 40,72 | 4,8 | 32,90 | 22,6 |
| P8 | 51,66 | 2,0 | 40,47 | 71,4 |
| P12 | 48,69 | 162,2 | 41,15 | 109,6 |
| P18 | 41,32 | 26,0 | 39,32 | 32,4 |
| P19 | 41,08 | 36,0 | 39,19 | 37,6 |
| P20Q | 40,75 | 0,0 | 36,98 | 0,0 |

Pada kedua arah, P4 menyisakan risiko terendah di antara kebijakan pada Tabel 10. Namun, pada S3 hanya 4,8 FN berkeyakinan tinggi yang masuk daftar P4, dibandingkan dengan 36,0 untuk P19 dan 162,2 untuk P12. Pada S4, P8 mengalihkan 71,4 kasus tersebut, lebih banyak daripada P4 (22,6), tetapi risiko P8 lebih tinggi sebesar 7,57 poin persentase. Pengalihan ini hanya menunjukkan kasus yang tersedia untuk diperiksa. Hasil koreksi oleh analis belum diukur.

Pada S3, selisih risiko P8 dikurangi P18 mencapai +10,34 poin persentase (interval t 95% antarbenih +10,26 hingga +10,43). Selisih P8 terhadap P19 mencapai +10,58 poin (+10,15 hingga +11,01). Pada S4, kedua interval mencakup nol, masing-masing −0,93 hingga +3,22 dan −0,59 hingga +3,14 poin. Interval ini deskriptif, bersyarat pada panel tetap dan tanpa koreksi perbandingan berganda.

**Beban pemeriksaan aturan B tanpa kuota.** Pada S3 dan S4, P20B mengalihkan masing-masing 81,50% dan 46,26% trafik serta menyisakan risiko 23,05% dan 35,85% pada keputusan otomatis. Ketercakupan label benar dalam himpunan prediksi hanya 16,94% dan 34,22%. Kedua nilai jauh di bawah tingkat nominal 90% pada kalibrasi sumber. Karena jumlah tinjauan melampaui kapasitas, risiko P20B tidak dapat dibandingkan langsung dengan risiko pada Tabel 9.

### 5.13 Pembahasan dan keterbatasan

Hasil lintas jaringan menunjukkan dua bentuk kegagalan. Pertama, kedua detektor sering memberi skor sangat rendah pada serangan yang sama. Ketidaksepakatan kecil dalam keadaan ini tidak menjamin keputusan benar. Kedua, penyimpangan fitur atau atribusi dapat mengurutkan kesalahan secara terbalik. Pemisahan distribusi yang kuat belum menjamin bahwa kasus yang paling jauh dari profil sumber adalah kasus yang paling perlu diperiksa. Pengamatan ini bersifat diagnostik dan tidak membuktikan penyebab kausal.

Dalam eksperimen awal dengan satu pembagian, pada sumber 2017, penambahan atribusi membantu mengenali sebagian kesalahan pada hari berbeda di jaringan yang sama. Manfaat ini tidak terbawa ke sumber 2017 yang diuji pada jaringan 2018. Pada arah sebaliknya, risiko rata-rata yang lebih rendah setelah penambahan atribusi hanya mencerminkan pengurangan FP. Temuan ini mendukung pemisahan evaluasi antara kualitas pemeringkatan risiko dan kemampuan menjangkau serangan yang terlewat.

Kelangkaan kesalahan sumber membatasi pelatihan pemilih. Empat replikasi dengan satu contoh positif per replikasi tidak cukup untuk menyimpulkan bahwa pemilih telah mempelajari pola kesalahan yang stabil. P10 tidak memerlukan label kesalahan, tetapi risiko P10 melampaui pemilihan acak pada S3 dan S4. Jarak terhadap profil atribusi sumber saja belum memadai sebagai indikator kesalahan lintas jaringan.

Skenario eksternal memberikan peringatan tambahan. Pada S6, P8 mengurangi risiko dibandingkan P6 tetapi tetap melampaui risiko kontrol acak. Dua berkas dengan prevalensi serangan tinggi tidak cukup untuk memperkirakan beban tinjauan di jaringan operasional. Duplikasi ID telah diaudit. Sejumlah panel hanya memuat sedikit blok waktu dan cap waktu per aliran tidak tersedia pada panel 2017. Interval bootstrap berbasis ID dapat terlalu sempit. Perbandingan sekunder bersifat eksploratif.

#### 5.13.1 Implikasi untuk pembelajaran kolaboratif

Pada jaringan yang berbeda, skor risiko yang sama dapat diikuti frekuensi kesalahan yang berbeda. Hasil per jaringan memotivasi pertanyaan berikutnya untuk evaluasi federatif. Apakah model global dan model lokal memerlukan kalibrator atau kuota tinjauan yang berbeda pada setiap klien? Perbandingan tersebut memerlukan pemisahan validasi per klien. Studi saat ini belum menguji penggabungan parameter lintas organisasi.

### 5.14 Ringkasan temuan dan kesimpulan

Menyisihkan satu hari sumber secara bergantian menyediakan lebih banyak contoh kegagalan untuk melatih pemilih risiko. Namun, jarak atribusi SHAP tidak mengungguli jarak fitur secara konsisten. Keunggulan awal P8 di S1 juga tidak bertahan setelah perubahan cara membentuk contoh kesalahan. Pada dua arah transfer utama, lebih dari sembilan dari sepuluh FN berkeyakinan tinggi XGBoost juga luput dari Random Forest dengan keyakinan tinggi. Analisis per keluarga memperlihatkan bahwa pengalihan kasus dapat terkonsentrasi pada satu jenis serangan.

Perbandingan tambahan menunjukkan bahwa kebijakan dengan risiko otomatis terendah dapat melewatkan sebagian besar serangan yang diprediksi normal dengan keyakinan tinggi. Pada dua arah transfer utama, P4 menghasilkan risiko lebih rendah daripada P8 berbasis LODO, sedangkan P12 mengalihkan lebih banyak FN berkeyakinan tinggi daripada keduanya. Hasil ini membatasi klaim manfaat tambahan atribusi dan memperjelas konsekuensi pemilihan ukuran keberhasilan.

Untuk menentukan kapan keputusan perlu ditunda, evaluasi perlu memasangkan tiga ukuran pada aliran yang sama, yaitu risiko otomatis, proporsi FN berkeyakinan tinggi yang dialihkan, dan jumlah pemeriksaan yang diperlukan. Ambang yang dipilih di sumber perlu diuji terhadap kapasitas tujuan. Hasil ini belum mengukur efektivitas koreksi oleh analis atau mitigasi otomatis.

## Reproduksibilitas dan ketersediaan data

Perbandingan tambahan dapat direproduksi melalui [skrip eksperimen](notebook6/localhost/p14_compare.py) dan [pemeriksaan berpasangan](notebook6/localhost/p15_check.py). [Petunjuk replikasi](paper6_results/README.md) menjelaskan [hasil per benih](paper6_results/comparisons.csv), [rerata](paper6_results/means.csv) dan [selisih berpasangan](paper6_results/paired.csv).

Data berasal dari CIC-IDS2017 [5], CSE-CIC-IDS2018 [6], CIC-DDoS2019 [7] dan UNSW-NB15 [8]. Ketentuan penggunaan mengikuti masing-masing penyedia. Paket analisis memuat [notebook](notebook5/paper5.ipynb), [petunjuk replikasi](notebook5/README.md), [versi dependensi](notebook5/requirements.txt), [skema fitur](notebook5/p5_schema.json) dan [sidik jari masukan](notebook5/inputs.sha256). Lingkungan pengujian menggunakan Python 3.14.0 di Windows 11. Belum ada DOI atau tautan repositori publik untuk paket kode.

Kami membangun ulang tujuh panel CIC dari data mentah pada direktori terpisah. Fitur, label biner dan urutan ID cocok dengan berkas eksperimen. Pemeriksaan SHA-256 mencakup tiga larik dan metadata pada tiap panel, skema fitur serta masukan UNSW-NB15. Peringkat nol selalu menunjukkan prioritas tertinggi. Keputusan awal diperoleh dari skor mentah pada ambang 0,5. Status tinjauan diperoleh dengan membandingkan peringkat terhadap jumlah slot yang dibulatkan ke bawah. Penanda −1 menunjukkan bahwa pemilih tidak dapat dilatih dan kasus konfigurasi tersebut dikeluarkan dari agregasi.

[Lampiran eksperimen awal](notebook5/hasil.md) dan [lampiran pengujian lanjutan](notebook5/revisi.md) melaporkan hasil per kebijakan beserta jumlah seed yang tersedia. Penghitungan ulang mencocokkan 318 nilai risiko awal pada kuota 10%. Sepuluh skenario CIC menggunakan 95.997 ID uji unik. Hasil kontrol tiga fitur dilaporkan terpisah. Estimasi waktu dan memori bergantung pada perangkat serta beban sistem.

## Referensi

1. Cantone, M., Marrocco, C., & Bria, A. (2024). [Machine Learning in Network Intrusion Detection: A Cross-Dataset Generalization Study](https://doi.org/10.1109/ACCESS.2024.3472907). IEEE Access.
2. Sommer, R., & Paxson, V. (2010). [Outside the Closed World: On Using Machine Learning for Network Intrusion Detection](https://doi.org/10.1109/SP.2010.25). IEEE Symposium on Security and Privacy.
3. El-Yaniv, R., & Wiener, Y. (2010). [On the Foundations of Noise-free Selective Classification](https://jmlr.org/papers/v11/el-yaniv10a.html). Journal of Machine Learning Research, 11(53), 1605–1641.
4. Franc, V., Prusa, D., & Voracek, V. (2023). [Optimal Strategies for Reject Option Classifiers](https://jmlr.org/papers/v24/21-0048.html). Journal of Machine Learning Research, 24(11), 1–49.
5. Canadian Institute for Cybersecurity. [CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html). University of New Brunswick.
6. Canadian Institute for Cybersecurity dan Communications Security Establishment. [CSE-CIC-IDS2018](https://www.unb.ca/cic/datasets/ids-2018.html). University of New Brunswick.
7. Canadian Institute for Cybersecurity. [CIC-DDoS2019](https://www.unb.ca/cic/datasets/ddos-2019.html). University of New Brunswick.
8. Moustafa, N., & Slay, J. (2015). [UNSW-NB15: A comprehensive data set for network intrusion detection systems](https://doi.org/10.1109/MilCIS.2015.7348942). MilCIS. [Halaman dataset](https://research.unsw.edu.au/projects/unsw-nb15-dataset).
9. Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). [On Calibration of Modern Neural Networks](https://proceedings.mlr.press/v70/guo17a.html). ICML.
10. Niculescu-Mizil, A., & Caruana, R. (2005). [Predicting Good Probabilities with Supervised Learning](https://doi.org/10.1145/1102351.1102430). ICML.
11. Kull, M., Silva Filho, T., & Flach, P. (2017). [Beta calibration: a well-founded and easily implemented improvement on logistic calibration for binary classifiers](https://proceedings.mlr.press/v54/kull17a.html). AISTATS.
12. Silva Filho, T., dkk. [Classifier Calibration: A survey on how to assess and improve predicted class probabilities](https://arxiv.org/abs/2112.10327).
13. Valery Manokhin, Daniel Grønhaug (2026). [Classifier Calibration at Scale: An Empirical Study of Model-Agnostic Post-Hoc Methods](https://arxiv.org/abs/2601.19944).
14. Vaicenavicius, J., dkk. (2019). [Evaluating model calibration in classification](https://proceedings.mlr.press/v89/vaicenavicius19a.html). AISTATS, PMLR 89, 3459–3467.
15. Rebecca Roelofs dkk. (2020). [Mitigating Bias in Calibration Error Estimation](https://arxiv.org/abs/2012.08668).
16. Gupta, C., & Ramdas, A. (2021). [Distribution-Free Calibration Guarantees for Histogram Binning without Sample Splitting](https://proceedings.mlr.press/v139/gupta21b.html). ICML, PMLR 139, 3942–3952.
17. Yaniv Ovadia dkk. (2019). [Can You Trust Your Model's Uncertainty? Evaluating Predictive Uncertainty Under Dataset Shift](https://arxiv.org/abs/1906.02530).
18. Sangdon Park dkk. (2020). [Calibrated Prediction with Covariate Shift via Unsupervised Domain Adaptation](https://arxiv.org/abs/2003.00343).
19. Geifman, Y., & El-Yaniv, R. (2019). [SelectiveNet: A Deep Neural Network with an Integrated Reject Option](https://proceedings.mlr.press/v97/geifman19a.html). ICML.
20. Cortes, C., DeSalvo, G., Gentile, C., Mohri, M., & Yang, S. (2018). [Online Learning with Abstention](https://proceedings.mlr.press/v80/cortes18a.html). ICML, PMLR 80, 1059–1067.
21. Mozannar, H., & Sontag, D. (2020). [Consistent Estimators for Learning to Defer to an Expert](https://proceedings.mlr.press/v119/mozannar20b.html). ICML, PMLR 119, 7076–7087.
22. Jeremias Traub dkk. (2024). [Overcoming Common Flaws in the Evaluation of Selective Classification Systems](https://arxiv.org/abs/2407.01032).
23. Yonatan Geifman, Ran El-Yaniv (2017). [Selective Classification for Deep Neural Networks](https://arxiv.org/abs/1705.08500).
24. Liang, H., Peng, L., & Sun, J. (2024). [Selective Classification Under Distribution Shifts](https://openreview.net/forum?id=dmxMGW6J7N). Transactions on Machine Learning Research.
25. Anastasios N. Angelopoulos, Stephen Bates (2021). [A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification](https://arxiv.org/abs/2107.07511).
26. Yaniv Romano, Matteo Sesia, Emmanuel J. Candès (2020). [Classification with Valid and Adaptive Coverage](https://arxiv.org/abs/2006.02544).
27. Ryan J. Tibshirani dkk. (2019). [Conformal Prediction Under Covariate Shift](https://arxiv.org/abs/1904.06019).
28. Isaac Gibbs, Emmanuel Candès (2022). [Conformal Inference for Online Prediction with Arbitrary Distribution Shifts](https://arxiv.org/abs/2208.08401).
29. Chen, T., & Guestrin, C. (2016). [XGBoost: A Scalable Tree Boosting System](https://doi.org/10.1145/2939672.2939785). KDD.
30. Breiman, L. (2001). [Random Forests](https://doi.org/10.1023/A:1010933404324). Machine Learning.
31. Scott Lundberg, Su-In Lee (2017). [A Unified Approach to Interpreting Model Predictions](https://arxiv.org/abs/1705.07874).
32. Lundberg, S. M., dkk. (2018). [Consistent Individualized Feature Attribution for Tree Ensembles](https://arxiv.org/abs/1802.03888).
33. Lundberg, S. M., dkk. (2020). [From local explanations to global understanding with explainable AI for trees](https://doi.org/10.1038/s42256-019-0138-9). Nature Machine Intelligence.
34. Kumar, I. E., Venkatasubramanian, S., Scheidegger, C., & Friedler, S. (2020). [Problems with Shapley-value-based explanations as feature importance measures](https://proceedings.mlr.press/v119/kumar20e.html). ICML, PMLR 119, 5491–5500.
35. Dan Hendrycks, Kevin Gimpel (2016). [A Baseline for Detecting Misclassified and Out-of-Distribution Examples in Neural Networks](https://arxiv.org/abs/1610.02136).
36. Balaji Lakshminarayanan, Alexander Pritzel, Charles Blundell (2016). [Simple and Scalable Predictive Uncertainty Estimation using Deep Ensembles](https://arxiv.org/abs/1612.01474).
37. Fei Zhu dkk. (2024). [Revisiting Confidence Estimation: Towards Reliable Failure Prediction](https://arxiv.org/abs/2403.02886).
38. Talpini, J., Sartori, F., & Savi, M. (2024). [Enhancing trustworthiness in ML-based network intrusion detection with uncertainty quantification](https://doi.org/10.1007/s40860-024-00238-8). Journal of Reliable Intelligent Environments, 10, 501–520.
39. Arepalli, S. V., dkk. (2026). [Conformal prediction for network intrusion triage and analysis of unseen attack families](https://doi.org/10.1007/s44564-026-00033-y). Discover Informatics.
40. Mougan, C., dkk. (2025). [Explanation Shift: How Did the Distribution Shift Impact the Model?](https://mlanthology.org/tmlr/2025/mougan2025tmlr-explanation/). TMLR.
41. Zhenpeng Li (2026). [Robust Conformal Intrusion Detection via Traffic-Aware Calibration and Attack-Orbit Invariance](https://arxiv.org/abs/2609.19241). Pracetak arXiv.
42. Liu, L., dkk. (2022). [Error Prevalence in NIDS Datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018](https://doi.org/10.1109/CNS56114.2022.9947235). IEEE CNS.
43. Engelen, G., Rimmer, V., & Joosen, W. (2021). [Troubleshooting an Intrusion Detection Dataset: The CICIDS2017 Case Study](https://doi.org/10.1109/SPW53761.2021.00009). IEEE SPW.
44. Gal, Y., & Ghahramani, Z. (2016). [Dropout as a Bayesian Approximation: Representing Model Uncertainty in Deep Learning](https://proceedings.mlr.press/v48/gal16.html). ICML, PMLR 48, 1050–1059.
