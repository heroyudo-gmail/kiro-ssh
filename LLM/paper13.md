# Quantifying the Limits of Autonomous Network Intrusion Response under Prediction Uncertainty and Operational Risk

**Judul bahasa Indonesia**

Mengukur Batas Otonomi dalam Respons terhadap Intrusi Jaringan di Tengah Ketidakpastian Prediksi dan Risiko Operasional

## Abstract

Kami mengusulkan kerangka untuk mengestimasi cakupan keputusan respons intrusi tertinggi yang memenuhi batas kerugian, gangguan kumulatif pada aliran sah, dan permintaan tinjauan analis. Kami mengukur peluang bahwa setidaknya satu batas terlampaui. Pada eksperimen utama, kami menggunakan 200 rangkaian simulasi berisi 10.000 aliran per kandidat saat pencarian dan 200 rangkaian dengan benih baru untuk memeriksa setiap kebijakan terpilih.

Pada data pengembangan UNSW-NB15, penyaringan berdasarkan batas atas risiko menurunkan cakupan kebijakan berbasis ambiguitas dari 91,84% menjadi 90,13% dan mengurangi ulangan yang melanggar batas dari sembilan menjadi nol. Ketika kondisi operasi berubah bersamaan, cakupan kebijakan berbasis antrean naik dari 89,63% menjadi 96,09%, sedangkan rata-rata margin keselamatan turun dari +12,80% menjadi −29,79%. Pada satu hari CSE-CIC-IDS2018, kalibrasi target menurunkan galat kalibrasi dari 0,5919 menjadi 0,0094. Prediksi konstan mencapai galat lebih rendah (0,0036) dengan ROC-AUC 0,5. Pencarian ulang pada tiga keluarga kebijakan dan empat konfigurasi detektor tidak menemukan kandidat layak.

Pada panel 366 aliran terpilih, fusi selektif skor model bahasa besar mengurangi gangguan tetapi menambah tinjauan analis dan kerugian pada kedua aturan pengalihan berambang tetap. Tambahan kerugian sebelum biaya inferensi mencapai 410,62 unit per 1.000 aliran pada aturan ambiguitas dan 29,88 pada aturan antrean. Temuan simulasi ini menunjukkan perlunya menguji konsekuensi keputusan pada lingkungan tujuan sekalipun kalibrasi membaik.

**Keywords** — deteksi intrusi jaringan, respons otonom, ketidakpastian prediksi, risiko operasional, pengalihan keputusan, model bahasa besar.

## 1. Introduction

Sebuah sistem deteksi intrusi jaringan (*network intrusion detection system*, NIDS) memberi skor ancaman yang sama pada dua koneksi. Koneksi pertama menuju perangkat uji, sedangkan koneksi kedua membawa data pencadangan untuk layanan penting. Membatasi koneksi kedua secara keliru dapat menggagalkan pencadangan. Sebaliknya, menunggu konfirmasi analis ketika ancaman benar-benar terjadi dapat memperbesar kerugian. Contoh ini memperlihatkan mengapa probabilitas serangan saja belum cukup untuk menentukan kewenangan sistem.

Dalam studi terhadap satu pusat operasi keamanan, Yang dkk. [[1]](#ref-1) menganalisis sekitar 115 juta peringatan selama empat tahun. Pusat tersebut menerima antara 24.000 dan 134.000 peringatan per hari. Rentang ini berasal dari satu organisasi, tetapi menunjukkan mengapa kapasitas pemeriksaan perlu diperhitungkan saat merancang respons. Ketika sistem meneruskan banyak kasus yang meragukan secara bersamaan, waktu tunggu kasus lain ikut berubah.

### 1.1 From Detection Scores to Operational Decisions

Lee dkk. [[2]](#ref-2) memasukkan biaya kerusakan serta biaya respons manual dan otomatis ke dalam evaluasi sistem deteksi intrusi. Penerapan prinsip tersebut pada contoh pencadangan memerlukan dua penilaian. Pertama, berapa kerugian jika sistem membiarkan koneksi berbahaya selama analis memeriksa bukti? Kedua, berapa lama layanan yang sah akan terganggu jika sistem keliru membatasi koneksi? Kedua konsekuensi itu sulit dibedakan hanya dengan menghitung kesalahan klasifikasi.

Mozannar dan Sontag [[3]](#ref-3) memformulasikan pembelajaran untuk memilih antara membuat prediksi sendiri dan menyerahkan kasus kepada ahli. Dalam penelitian ini, pilihan tersebut diperluas ke keputusan respons yang memiliki konsekuensi sepanjang waktu. Simulasi memperhitungkan keterlambatan tinjauan dan durasi gangguan akibat pembatasan yang keliru. Dengan cara ini, kebijakan yang sering mengalihkan keputusan dapat dinilai juga dari beban yang ditimbulkannya bagi analis.

### 1.2 Evidence, Policy, and the Limits of Autonomy

Model bahasa besar (LLM) dapat menjalankan beberapa peran dalam alur pertahanan. Ziems dkk. [[4]](#ref-4) mengkaji penjelasan berbahasa alami atas keputusan model pohon untuk deteksi intrusi dan mengevaluasi pemahaman pembaca. Karunanayake dkk. [[5]](#ref-5) mengusulkan penggunaan agen LLM untuk menyesuaikan kebijakan deteksi pada perangkat IoT. Alsubait [[6]](#ref-6) menempatkan LLM dalam kerangka yang mencakup deteksi dan respons ancaman. Ketiga jalur penelitian tersebut memunculkan pertanyaan evaluasi yang berbeda. Penjelasan yang mudah dipahami perlu diuji lebih lanjut untuk mengetahui apakah keputusan yang menggunakannya mengurangi kerugian.

Prapublikasi SecODD oleh Kang dkk. [[7]](#ref-7) membahas pengaturan kewenangan agen pertahanan saat tindakan akan dijalankan. Penelitian kami berangkat dari situasi ketika organisasi sudah menentukan tindakan yang diizinkan. Pertanyaan berikutnya ialah seberapa banyak keputusan yang dapat didelegasikan ketika kualitas prediksi berubah dan kapasitas tinjauan terbatas. Untuk menilai konsekuensinya, kami mengikuti prinsip perencanaan pemulihan NIST [[8]](#ref-8) dengan mengaitkan skenario uji pada tingkat kepentingan layanan serta memeriksa kondisi layanan setelah tindakan.

### 1.3 Research Gap and Objective

Respons berbasis biaya [[2]](#ref-2) menilai konsekuensi tindakan. Prediksi selektif [[37]](#ref-37), [[39]](#ref-39) mengukur kesalahan pada kasus yang tetap diputuskan model. Pengalihan kepada ahli [[3]](#ref-3) menyediakan pilihan ketika sistem memerlukan bantuan. Bagi pengelola jaringan, ketiga ukuran ini menyisakan persoalan yang sama. Pada ambang mana tambahan keputusan otomatis mulai mengganggu layanan, dan apakah mengalihkan lebih banyak kasus masih mungkin dilakukan oleh analis yang tersedia?

Kami membedakan cakupan yang teramati dari cakupan yang layak. Ketika waktu tunggu bertambah, sistem dapat memilih lebih banyak keputusan otomatis karena manfaat menunggu analis menurun. Namun, keputusan itu tetap dapat menimbulkan kerugian atau mengganggu aliran yang sah. Pertanyaan utamanya ialah seberapa luas kewenangan yang memenuhi ketiga kendala dan kapan kewenangan tersebut perlu ditinjau kembali.

### 1.4 Contributions and Scope

Kontribusi utama kami adalah kerangka simulasi untuk mengukur batas otonomi respons intrusi dengan kendala risiko gabungan. Untuk setiap keluarga kebijakan, kami mengestimasi cakupan tertinggi yang lolos penyaringan, memeriksa kandidat terpilih dengan ulangan baru dan mengukur kembali kelayakannya ketika lingkungan berubah. Kegagalan satu kandidat dan pencarian tanpa kandidat layak dilaporkan terpisah.

Tiga komponen mendukung pengukuran ini. Pertama, kami membandingkan dua cara menyaring kandidat berdasarkan proporsi pelanggaran dan batas kepercayaan atasnya. Kedua, kami mengevaluasi aturan pengalihan yang memperhitungkan biaya tindakan dan waktu tunggu bersama aturan berbasis ambiguitas prediksi. Ketiga, kami memetakan pengaruh toleransi gangguan dan kapasitas tinjauan terhadap cakupan yang lolos pemeriksaan.

Kami menguji tiga pertanyaan empiris yang menyertai pengukuran tersebut. Apakah kenaikan cakupan tetap memenuhi kendala operasional? Apakah kalibrasi ulang memulihkan kelayakan pada jaringan tujuan? Bagaimana skor tambahan dari LLM mengubah keputusan dan antrean pada aturan pengalihan yang sama?

## 2. Related Work

### 2.1 Response Costs and Service Dependencies

Respons preventif mengharuskan organisasi menilai biaya tindakan sebelum kerusakan dapat diamati sepenuhnya [[9]](#ref-9). Kajian pemilihan respons berbasis biaya [[10]](#ref-10) dan taksonomi penilaian risiko intrusi [[11]](#ref-11) memberi dasar untuk membedakan kerugian akibat ancaman dari kerugian akibat respons. Ketergantungan antarlayanan memperluas unit analisis tersebut [[12]](#ref-12), [[13]](#ref-13). Satu koneksi yang dibatasi dapat memengaruhi beberapa layanan hilir. Kami menguji biaya gangguan melalui bobot layanan sintetis dan durasi pembatasan tiap aliran. Dampak berantai pada layanan hilir belum dimodelkan.

Penelitian mengenai pengetahuan tindakan yang berubah sepanjang waktu [[14]](#ref-14) dan pengukuran respons otomatis [[15]](#ref-15), [[16]](#ref-16) mengangkat dua persoalan evaluasi. Pilihan tindakan dapat berubah ketika informasi baru muncul, sedangkan dampaknya mungkin baru terlihat setelah keputusan dibuat. Upaya standardisasi evaluasi respons intrusi [[17]](#ref-17) dan penelitian tentang metrik ketahanan sistem siber [[18]](#ref-18) mendukung pencatatan kondisi awal, tindakan, dan keadaan akhir layanan secara terpisah. Dalam penelitian ini, berakhirnya peringatan dan pulihnya layanan akan dicatat sebagai dua kejadian berbeda.

### 2.2 Alert Triage and Analyst Capacity

Kajian kualitatif terhadap analis [[19]](#ref-19) dan survei prioritisasi peringatan [[20]](#ref-20) mengarahkan perhatian pada kegunaan informasi bagi pengambil keputusan. Pengelompokan alarm menurut akar masalah [[21]](#ref-21) dan korelasi probabilistik [[22]](#ref-22) menawarkan cara untuk memeriksa apakah beberapa peringatan memerlukan satu tinjauan yang sama. Jika setiap salinan dihitung sebagai kasus mandiri, estimasi beban kerja analis dapat meningkat tanpa perubahan jumlah insiden.

Metode pemeringkatan triase [[23]](#ref-23), penelusuran asal kejadian pada NoDoze [[24]](#ref-24), analisis konteks pada DEEPCASE [[25]](#ref-25), dan penentuan prioritas pada AlertPro [[26]](#ref-26) menyediakan pendekatan berbeda untuk memilih kasus yang perlu ditinjau dahulu. Kami membedakan urutan pemeriksaan dari kewenangan eksekusi. Insiden berprioritas tinggi dapat tetap memerlukan tinjauan manusia jika tindakan yang diusulkan berisiko menghentikan layanan penting.

### 2.3 Calibration, Selective Prediction, and Deferral

Studi mengenai probabilitas keluaran pengklasifikasi [[27]](#ref-27), kalibrasi jaringan saraf [[28]](#ref-28), dan kalibrasi beta [[29]](#ref-29) membahas bagaimana skor model dapat dikaitkan dengan frekuensi kesalahan. Survei Silva Filho dkk. [[30]](#ref-30) memberikan konteks untuk memilih ukuran kalibrasi. Dalam deteksi intrusi, kuantifikasi ketidakpastian [[31]](#ref-31) dan prediksi konformal untuk triase keluarga serangan yang belum dikenal [[32]](#ref-32) memberi dasar untuk menguji kapan satu skor terlalu tidak pasti untuk langsung digunakan.

Ketidakpastian dapat diestimasi dari variasi prediksi saat menggunakan *dropout* [[33]](#ref-33) atau dari beberapa model yang dilatih secara terpisah [[34]](#ref-34). Kedua pendekatan itu memberi konteks bagi penggunaan ketidaksetujuan antarmodel sebagai salah satu sinyal tinjauan. Deteksi perubahan distribusi [[35]](#ref-35) menilai perubahan pada populasi data. Karena itu, kami akan membedakan tanda pergeseran pada satu periode dari alasan untuk mengalihkan satu kasus kepada analis.

Klasifikasi selektif memungkinkan model menolak sebagian prediksi [[36]](#ref-36), [[37]](#ref-37). Keandalan pilihan ini perlu dievaluasi kembali ketika distribusi data bergeser [[38]](#ref-38), [[39]](#ref-39). Dalam sistem yang melibatkan manusia, pengalihan kasus juga bergantung pada kemampuan ahli yang menerima kasus tersebut [[40]](#ref-40). Karena itu, kami akan melaporkan kesalahan pada keputusan otomatis, waktu tunggu tinjauan, dan kasus yang tidak sempat ditangani. Ketiga ukuran itu mencegah penurunan kesalahan pada sebagian kecil kasus disalahartikan sebagai penurunan kerugian keseluruhan.

### 2.4 Explanations and Decision Support

Random Forests [[41]](#ref-41) dan XGBoost [[42]](#ref-42) merupakan dua contoh model berbasis pohon yang dapat dijelaskan melalui atribusi fitur. SHAP [[43]](#ref-43) dan pengembangannya untuk model pohon [[44]](#ref-44) mengaitkan nilai fitur dengan prediksi model. Penelitian mengenai deskripsi berbasis LLM atas penjelasan SHAP [[45]](#ref-45) dan pelabelan aturan NIDS dengan teknik MITRE ATT&CK [[46]](#ref-46) memperluas bentuk informasi yang dapat diterima analis. Ketepatan atribusi, kesesuaian taktik, dan konsekuensi rekomendasi tetap memerlukan pengukuran masing-masing.

Pengambilan informasi pendukung saat generasi teks [[47]](#ref-47) memungkinkan model menerima konteks tambahan. Agar manfaat konteks ini tidak bercampur dengan manfaat penalaran LLM, pembanding numerik akan menerima fakta terstruktur dari sumber yang sama. Kami juga akan menilai apakah perubahan distribusi penjelasan [[48]](#ref-48) mendahului perubahan keputusan yang merugikan.

### 2.5 Validation Beyond the Training Environment

Pembelajaran penguatan untuk pertahanan jaringan [[49]](#ref-49), representasi berbasis entitas [[50]](#ref-50), dan evaluasi agen pertahanan otonom [[51]](#ref-51) menunjukkan pilihan pendekatan untuk meneliti rangkaian keputusan. Fokus kami adalah menguji batas kewenangan yang sama setelah lingkungan berubah. Peringatan tentang evaluasi deteksi dalam lingkungan tertutup [[52]](#ref-52) dan studi generalisasi lintas dataset [[53]](#ref-53) mendasari pemisahan data pemilihan kebijakan dari pengujian transfer.

UNSW-NB15 [[54]](#ref-54) menjadi sumber evaluasi awal. Analisis kesalahan pada dataset CIC [[55]](#ref-55), [[56]](#ref-56) menunjukkan pentingnya memeriksa label dan pemrosesan fitur sebelum membandingkan hasil antarjaringan. Kajian data log yang dapat dipelihara [[57]](#ref-57) dan data peringatan untuk insiden bertahap [[58]](#ref-58) juga memberi dasar bagi audit urutan waktu dan keterkaitan kejadian. Untuk kelas yang tidak seimbang, kami akan melengkapi evaluasi deteksi dengan kurva presisi–perolehan kembali [[59]](#ref-59). Kerugian layanan tetap diukur terpisah melalui simulasi.

Terakhir, penelitian tentang pemutaran ulang data untuk mengatasi pergeseran trafik [[60]](#ref-60) dan pembelajaran bertahap lintas domain [[61]](#ref-61) menyoroti kemungkinan perubahan model selama penggunaan. Kami membekukan versi model dalam pengujian utama. Dengan demikian, perubahan hasil pada hari baru dapat ditelusuri tanpa mencampurkannya dengan efek pelatihan ulang.

### 2.6 From LLM Benchmarks to Response Authority

Pelayo-Benedet dkk. [[62]](#ref-62) mengevaluasi identifikasi domain yang dihasilkan secara algoritmik. Pada unit analisis yang lebih dekat dengan penelitian ini, Mehavilla dkk. [[63]](#ref-63) membandingkan LLM dengan model pembelajaran mesin dan pembelajaran mendalam untuk deteksi berbasis aliran. Kedua studi tersebut memberi alasan untuk mempertahankan detektor konvensional sebagai pembanding. Dalam studi kami, prediksi detektor juga digunakan untuk menentukan kasus yang diteruskan kepada analis. Perubahan skor dapat memengaruhi dua hal sekaligus, yaitu label prediksi dan pemilihan kasus untuk ditinjau.

Pada tingkat operasi keamanan, Rieger dkk. [[64]](#ref-64) membandingkan delapan LLM dan pembanding pembelajaran mesin pada 178 peringatan berlabel manual. Mereka membedakan klasifikasi peringatan dari penetapan prioritas. Jones dkk. [[65]](#ref-65) menelaah peran LLM dalam pengelolaan insiden, sedangkan Maseno dkk. [[66]](#ref-66) mengevaluasi interpretasi peringatan Suricata yang diperkaya informasi kerentanan untuk mendukung analis. Perbedaan tugas ini penting ketika manfaat bantuan LLM diukur melalui dampak keputusan dan beban tinjauan.

### 2.7 Risk Control, Congestion and Response Authority

Luedtke dan Ahmed [[67]](#ref-67) menelaah optimasi dengan kendala probabilistik menggunakan pendekatan sampel. Dalam penelitian ini, satu sampel risiko mencakup satu rangkaian kedatangan beserta antrean dan konsekuensi tindakan. Jika sedikitnya satu batas terlampaui, rangkaian itu dihitung satu kali sebagai pelanggaran. Batas binomial Clopper–Pearson [[68]](#ref-68) mengukur ketidakpastian proporsi tersebut untuk kandidat tetap.

Bates dkk. [[69]](#ref-69) mengaitkan pembentukan himpunan prediksi dengan pengendalian risiko. Kerangka *Learn then Test* [[70]](#ref-70) menghubungkan pemilihan parameter dengan pengujian hipotesis untuk mengendalikan risiko. Dalam studi kami, cakupan label pada himpunan prediksi dan peluang pelanggaran selama satu rangkaian merupakan dua besaran berbeda. Kami memeriksa satu kandidat yang dibekukan per keluarga. Pemeriksaan itu tidak memberikan jaminan serentak untuk seluruh kandidat atau sel peta.

Saketos dkk. [[71]](#ref-71) membahas keputusan untuk menyerahkan pertanyaan kepada ahli ketika kapasitas ahli terbatas. Pada respons intrusi, pilihan otomatis sendiri terdiri atas dua tindakan dengan konsekuensi berbeda. Menunggu tinjauan dapat meningkatkan kerugian serangan, sedangkan pembatasan yang keliru dapat mengganggu aliran sah. Keduanya memengaruhi kelayakan kebijakan.

Optimasi robust terhadap distribusi dapat mempertimbangkan sekumpulan distribusi di sekitar data empiris [[72]](#ref-72). Di sini kami mengukur transfer pada data tujuan yang diamati. Arsitektur *Black-Box Simplex* [[73]](#ref-73) juga membedakan operasi pengendali utama dan pengalihan kewenangan saat sistem berjalan. Evaluasi kami berlangsung secara luring. Pengalihan kewenangan saat operasi masih merupakan usulan pada Bagian 6.5.

**Table 1. Decision units and scope of risk assessment**

| Penelitian | Objek evaluasi | Hubungan dengan batas otonomi respons intrusi |
|---|---|---|
| Lee dkk. [[2]](#ref-2) | Biaya kerusakan dan respons | Kami menambahkan batas durasi gangguan dan beban puncak yang diperiksa terpisah dari biaya |
| Luedtke dan Ahmed [[67]](#ref-67) | Optimasi dengan kendala probabilistik | Kami mencari cakupan maksimum pada kisi kebijakan dan memeriksa kandidat terpilih |
| Bates dkk. [[69]](#ref-69), Angelopoulos dkk. [[70]](#ref-70) | Risiko prediksi dan pemilihan parameter | Risiko operasional dihitung dari seluruh rangkaian keputusan yang berbagi antrean |
| Mozannar dan Sontag [[3]](#ref-3), Saketos dkk. [[71]](#ref-71) | Pengalihan ke ahli dan keterbatasan kapasitas | Kami membandingkan pemantauan, pembatasan dan tinjauan melalui konsekuensi ketiga keputusan |
| Liang dkk. [[39]](#ref-39), Mohajerin Esfahani dan Kuhn [[72]](#ref-72) | Pergeseran distribusi dan optimasi robust | Kami memisahkan transfer kebijakan, kalibrasi target dan pemilihan ulang ambang |
| Rieger dkk. [[64]](#ref-64) | Klasifikasi dan prioritas peringatan | Kami mengukur perubahan beban dan kerugian setelah fusi skor pada panel yang sama |
| Mehmood dkk. [[73]](#ref-73) | Pengawasan kewenangan saat operasi | Kelayakan dalam simulasi belum membuktikan keamanan mekanisme pengalihan saat operasi |

Celah yang kami teliti adalah bagaimana menentukan dan memeriksa batas kewenangan ketika biaya respons, durasi gangguan dan permintaan tinjauan harus memenuhi batas secara bersamaan. Kontribusi metodologis terletak pada integrasi ukuran tersebut dan pemisahan tahap pencarian, pemeriksaan dan transfer.

## 3. Proposed Framework

### 3.1 Problem Formulation

Untuk kejadian $x_i$, mesin kebijakan $\pi$ memilih $a_i$ dari pemantauan $M$, tindakan sementara $A$, atau tinjauan analis $R$. Masukannya meliputi probabilitas serangan terkalibrasi $p_i$, ketidakpastian $u_i$, bobot dampak serangan $v_i^{\rm attack}$ dan gangguan $v_i^{\rm service}$. Kualitas bukti $e_i$ merupakan masukan yang direncanakan untuk uji penalaran. Label $y_i$ hanya digunakan untuk pelatihan, kalibrasi, dan penilaian hasil, kecuali pada pembanding ideal.

**Table 2. Research questions and estimands**

| RQ | Pertanyaan | Ukuran |
|---|---|---|
| RQ1 | Berapa cakupan otomatis maksimum yang memenuhi tiga kendala? | Batas empiris dan cakupan tindakan aktif per keluarga kebijakan |
| RQ2 | Pada panel terpilih, bagaimana fusi selektif skor LLM mengubah kerugian, gangguan dan jumlah tinjauan pada aturan ambiguitas dan antrean dengan ambang tetap? | Selisih berpasangan B3−B4 dan B10−B9 dalam kerugian per 1.000 aliran, menit-aliran dan permintaan tinjauan per panel |
| RQ3 | Bagaimana ketidakpastian, mutu bukti dan ketersediaan analis memengaruhi keputusan? | Kesalahan tindakan, waktu tunggu dan selisih kerugian berpasangan |
| RQ4 | Apakah kebijakan terpilih tetap layak ketika dipindahkan ke jaringan lain dan apakah pencarian ulang menemukan kandidat layak? | Pelanggaran setelah transfer dan jumlah kandidat yang lolos pencarian pada satu hari CIC |

### 3.2 System Architecture

Detektor mengirim skor ke kalibrator. Modul bukti menyandingkan fitur aliran dengan informasi aset dan, bila tersedia, atribusi SHAP serta intelijen ancaman. LLM dapat memberikan rekomendasi. Mesin kebijakan memeriksa izin tindakan, memilih respons dan mengirim kasus yang perlu ditinjau ke antrean. Jika LLM tidak tersedia, mesin menggunakan kebijakan numerik. Hanya simulator yang menerapkan konsekuensi tindakan. Pengukuran pemulihan pada layanan nyata memerlukan pengujian terpisah.

### 3.3 Calibrated Intrusion Detection

Untuk simulasi lintas dataset, kami melatih XGBoost baru dengan tiga fitur yang tersedia pada kedua sumber. Regresi isotonik memetakan skor mentah ke $p_i$ pada sampel kalibrasi terpisah. Kami mengevaluasi skor ini dengan Brier, log-loss dan *expected calibration error* (ECE) menggunakan sepuluh interval sama lebar. Analisis panel menggunakan model terdahulu dengan fitur yang lebih luas dan skor mentah.

Studi awal menggunakan UNSW-NB15 [[54]](#ref-54). Dalam salinan lokal, berkas bernama *testing-set* berisi 175.341 aliran yang digunakan untuk pelatihan dan validasi internal, sedangkan berkas bernama *training-set* berisi 82.332 aliran evaluasi. Pembagian mengikuti isi berkas tersebut dan perlu dicocokkan dengan distribusi sumber sebelum replikasi eksternal. Kami menggunakan skor XGBoost tersimpan dari satu pelatihan dengan benih acak 42.

Sidik SHA-256 salinan lokal UNSW_NB15_testing-set.csv adalah `bec7dd5ec88dc2a0ccc7a07879d338395ed7421750f675fd0339e07dfe0648fa` dan UNSW_NB15_training-set.csv adalah `734fe6642edf758f7c94d7d9149426b49d202fe8e7bf0bef47392489c3c0a559`. Nilai ini mengidentifikasi berkas yang digunakan. Kecocokannya dengan arsip penerbit belum diverifikasi.

Untuk evaluasi LLM, kami mengambil 100 aliran normal dan 100 serangan dengan skor XGBoost antara 0,45 dan 0,90, ditambah 40 aliran normal berskor di bawah 0,10 dan 126 serangan berskor di atas 0,90. Panel ini terdiri atas 366 aliran unik yang dipasangkan dengan data evaluasi melalui indeks baris. Label acuan digunakan dalam pengambilan sampel berstrata dan evaluasi. Proporsi kelas pada panel ini tidak mewakili prevalensi trafik operasional.

### 3.4 LLM Score Fusion

Untuk kasus terpilih, kami menggunakan rata-rata skor XGBoost dan skor serangan LLM tersimpan. Untuk kasus lain, skor tetap berasal dari XGBoost. Aturan pemilihan dan kalibrasi dijelaskan pada Bagian 4.4. Analisis tambahan tentang pemeringkatan serta penilaian taktik tersedia di Lampiran B.

### 3.5 Operational Loss Model

Untuk tindakan otomatis yang diizinkan $\mathcal A_i\subseteq\{M,A\}$, kami menghitung

$$
EL_i(a)=\sum_{y=0}^1 P(y\mid x_i)\,\ell(a,y,v_i),\qquad
a_i^{\rm auto}\in\arg\min_{a\in\mathcal A_i} EL_i(a).
$$

Kami menetapkan $v_i=1$ dan mengizinkan kedua tindakan otomatis. Misalkan $c$ adalah biaya per menit gangguan layanan, dengan nilai dasar 2 unit. Jika sistem membatasi aliran sah, durasi gangguan potensial $d_i$ adalah satu menit dengan probabilitas 0,95 atau tiga menit dengan probabilitas 0,05. Sistem hanya mengetahui rata-rata $\mathbb E[d_i]=1{,}1$ saat memilih tindakan. Simulator menggunakan realisasi $d_i$ saat menghitung biaya. Serangan yang dipantau menimbulkan kerugian 5 unit, sedangkan tindakan terhadap serangan menyisakan 0,5 unit. Pemantauan aliran sah tidak menimbulkan biaya.

$$
EL_i(M)=5p_i,\qquad EL_i(A)=0{,}5p_i+1{,}1c(1-p_i).
$$

Tindakan aktif memiliki biaya harapan lebih rendah bila $p_i>\theta(c)$, dengan

$$
\theta(c)=\frac{1{,}1c}{4{,}5+1{,}1c}.
$$

Pada tarif dasar, $\theta(2)\approx0{,}328$. Jika biaya harapan sama, sistem memantau. Aturan ini memilih tindakan otomatis dengan kerugian langsung terendah. Pemilihan kebijakan pada Bagian 3.7 memperhitungkan pula dampak keputusan terhadap antrean dan layanan.

### 3.6 Uncertainty-Aware Decision Deferral

Dengan $u_i=1-|2p_i-1|$, ambang $\tau$ mengatur pengalihan keputusan. Kebijakan B4 pada tarif $c$ adalah

$$
\pi_{\tau,c}(x_i)=
\begin{cases}
R & u_i>\tau,\\
A & u_i\le\tau\ \text{dan}\ p_i>\theta(c),\\
M & u_i\le\tau\ \text{dan}\ p_i\le\theta(c).
\end{cases}
$$

Analis simulasi memproses kasus sesuai urutan kedatangan tanpa kesalahan klasifikasi. Jika kasus tiba pada menit $z_i$ dan analis pertama yang tersedia bebas pada menit $f$, pemeriksaan selesai pada menit $\max(z_i,f)+1$. Waktu hingga selesai adalah $t_i=\max(0,f-z_i)+1$. Waktu ketersediaan analis tersebut diperbarui setelah penugasan. Seluruh analis tersedia pada awal simulasi dan antrean diproses hingga kosong.

Dengan $y_i=1$ untuk serangan dan 0 untuk aliran normal, biaya yang terealisasi adalah

$$
\ell_i=
\begin{cases}
5y_i & a_i=M,\\
0{,}5y_i+c\,d_i(1-y_i) & a_i=A,\\
0{,}1+y_i\min(5,\ 0{,}5+0{,}2t_i) & a_i=R.
\end{cases}
$$

Biaya pemeriksaan adalah 0,1 unit per kasus. Selama tinjauan, kerugian serangan bertambah 0,2 unit per menit hingga total kerugian serangan mencapai 5 unit. Asumsi analis sempurna menguntungkan kebijakan yang sering mengalihkan kasus.

### 3.7 Risk-Constrained Autonomy Optimization

Dalam simulasi setiap aliran memerlukan satu keputusan. Pengelompokan beberapa aliran per insiden memerlukan pengenal sesi yang dapat diverifikasi. Semua kebijakan dievaluasi pada penyebut yang sama. Dari $N$ kejadian, $N_M$ berakhir dengan keputusan pemantauan otomatis dan $N_A$ dengan tindakan aktif otomatis. Kasus yang dialihkan atau belum selesai tetap masuk penyebut. Cakupan keputusan otomatis dan cakupan tindakan aktif masing-masing adalah

$$
C(\pi)=\frac{N_M+N_A}{N}, \qquad C_A(\pi)=\frac{N_A}{N}.
$$

Kedua nilai dilaporkan bersama. Kebijakan yang selalu memantau dapat mencapai cakupan keputusan penuh meskipun tidak pernah melakukan mitigasi. Karena itu, pemantauan tanpa intervensi menjadi pembanding eksplisit. Kerugian dari ancaman yang tidak ditangani tetap diperhitungkan.

Untuk $F=N$ aliran, misalkan $b_i^{R}=1$ jika analis memutuskan pembatasan setelah tinjauan. Indikator $g_i$ mencatat pembatasan aliran sah oleh sistem maupun analis. Kerugian dan durasi dihitung sebagai

$$
\begin{aligned}
g_i&=(1-y_i)\left(\mathbf 1\{a_i=A\}+\mathbf 1\{a_i=R\}b_i^{R}\right),\\
D(\pi)&=\sum_{i=1}^{F}g_i d_i,\qquad
L(\pi)=\frac{1000}{F}\sum_{i=1}^{F}\ell_i.
\end{aligned}
$$

$D$ menyatakan *cumulative flow-disruption minutes* (menit-aliran). Seratus aliran yang dibatasi bersamaan selama satu menit menyumbang 100 menit-aliran, meskipun gangguan pada satu layanan mungkin hanya berlangsung satu menit. Untuk menghitung waktu henti layanan, interval ketidaktersediaan yang tumpang tindih perlu digabung per layanan. Jumlah permintaan sah yang gagal memerlukan catatan permintaan dan hasilnya. Kedua ukuran tersebut tidak tersedia dalam data aliran.

Dalam skenario dasar, biaya gangguan dan pemeriksaan per 1.000 aliran masing-masing adalah $1000cD/F$ dan $1000(0{,}1N_R)/F$, dengan $N_R$ jumlah tinjauan. Untuk layanan dengan bobot berbeda, biaya gangguan menggunakan $\sum_i v_i^{\rm service}g_i d_i$ sebagai pengganti $D$ di dalam kerugian. Kendala durasi tetap menggunakan $D$ tanpa pembobotan.

Untuk setiap keluarga $m$, kami mengevaluasi himpunan kandidat berhingga $\Pi_m$ pada data pemilihan $v$. Kebijakan tetap memiliki satu kandidat. B7 menggunakan label acuan sehingga hanya berfungsi sebagai pembanding ideal. Kami menyatakan $C$ dan $C_A$ sebagai proporsi dalam persamaan dan persen dalam tabel.

Misalkan $S$ adalah himpunan benih simulasi, $n=|S|$, dan $d$ menyatakan bagian data. Untuk kandidat $\pi$ dan benih $s$, simulator menghasilkan $C_{d,s}$, $C_{A,d,s}$, $L_{d,s}$, $D_{d,s}$ dan $H_{d,s}$. Jika $\mathcal R_{d,s}$ adalah himpunan kasus yang dialihkan dan $z_i$ adalah waktu kedatangan dalam menit, beban puncak dihitung sebagai

$$
H_{d,s}(\pi)=\max_h\sum_{i\in\mathcal R_{d,s}(\pi)}
\mathbf 1\{h-60<z_i\le h\}.
$$

Kami mengevaluasi $h$ pada setiap waktu permintaan dan menetapkan $H=0$ bila tidak ada permintaan. Untuk $n$ ulangan, $b_k$ menyatakan toleransi ukuran $k$. Cakupan rata-rata dan frekuensi pelanggaran gabungan adalah

$$
\bar C_d(\pi)=\frac{1}{n}\sum_{s\in S} C_{d,s}(\pi),\qquad
J_d(\pi)=\frac{1}{n}\sum_{s\in S}\mathbf 1\{\exists k\in\{L,D,H\}: k_{d,s}(\pi)>b_k\}.
$$

Untuk sumber trafik tetap $d$ dan pengacakan simulator $\omega$, sasaran penelitian adalah

$$
\max_{\pi\in\Pi_m}\ \mathbb E_\omega[C_{d,\omega}(\pi)]
\quad\text{dengan}\quad
\rho_d(\pi)=P_\omega\!\left(\bigcup_{k\in\{L,D,H\}}\{k_{d,\omega}(\pi)>b_k\}\right)\le 0{,}05.
$$

Kami membandingkan dua penyaring pada tahap pencarian. Untuk satu kandidat yang dibekukan sebelum pemeriksaan, misalkan $r$ dari $n$ ulangan baru melanggar sedikitnya satu batas. Batas atas binomial Clopper–Pearson satu sisi 95% [[68]](#ref-68) adalah $U=F^{-1}_{\mathrm{Beta}(r+1,n-r)}(0{,}95)$ bila $r<n$ dan $U=1$ bila $r=n$. Kami menyatakan kandidat lolos pemeriksaan jika $U\le0{,}05$. Angka 0,05 pada kendala menunjukkan toleransi risiko. Tingkat kepercayaan 95% mengukur ketidakpastian estimasi risiko tersebut.

Untuk penyaring $g\in\{J,U\}$ dan toleransi risiko $\alpha=0{,}05$, kami mendefinisikan himpunan kandidat yang lolos pencarian dan batas empiris pada data pemilihan $v$ sebagai

$$
\widehat{\mathcal F}_{m,g}(v;b)=\{\pi\in\Pi_m:g_v(\pi)\le\alpha\},\qquad
C^*_{m,g}(v;b)=\max_{\pi\in\widehat{\mathcal F}_{m,g}(v;b)}\bar C_v(\pi).
$$

Jika himpunan kosong, batas tidak terdefinisi. Jika ada beberapa pemaksimum, kami mengutamakan kerugian rata-rata terendah, lalu parameter terkecil. Penyaringan berdasarkan $U$ pada banyak kandidat dapat memengaruhi pilihan. Karena itu, kami selalu menghitung ulang $U$ pada benih baru untuk kandidat terpilih. Cakupan pada pemeriksaan adalah kinerja kandidat yang dibekukan, bukan estimasi ulang maksimum pada data pemeriksaan.

### 3.8 Autonomy Boundary Estimation Algorithm

**Algorithm 1. Selection and pointwise risk assessment**

~~~text
Untuk setiap pasangan detektor dan keluarga kebijakan
    Evaluasi 101 kandidat pada 200 rangkaian pencarian yang sama
    Gunakan batas 10 pelanggaran untuk J atau 4 untuk U dari 200 ulangan
    Bila tidak ada kandidat, laporkan pencarian tanpa solusi dan lanjutkan
    Pilih cakupan rata-rata tertinggi, lalu kerugian dan parameter terkecil
    Bekukan kandidat dan jalankan 200 rangkaian pemeriksaan baru
    Hitung jumlah pelanggaran, batas atas U dan cakupan pemeriksaan
    Nyatakan lolos jika U tidak melebihi 0,05
    Laporkan hasil pemeriksaan tanpa mengganti kandidat yang gagal
    Uji transfer kandidat sebagai diagnosis terpisah tanpa mengubah parameter
~~~

Kegagalan kandidat terpilih tidak meniadakan kemungkinan adanya kandidat lain yang layak. Batas kepercayaan berlaku per kandidat atau per sel peta dengan asumsi ulangan simulasi independen bersyarat pada data tetap. Kami tidak mengklaim jaminan simultan atas seluruh peta, maksimum populasi, atau jaringan lain.

### 3.9 Incremental Value of LLM Assistance

Untuk setiap pasangan kebijakan dengan dan tanpa fusi skor, kami mempertahankan ambang, urutan aliran dan kondisi simulasi dalam setiap ulangan. Pasangan $(m_+,m_0)$ adalah (B3, B4) untuk ambiguitas dan (B10, B9) untuk antrean. Untuk ukuran $X$ berupa kerugian per 1.000 aliran, menit-aliran gangguan atau jumlah permintaan tinjauan per panel, kami menghitung selisih rata-rata pada $R$ ulangan.

$$
\widehat{\Delta X}=\frac{1}{R}\sum_{r=1}^{R}\left[X_r(m_+)-X_r(m_0)\right].
$$

Nilai positif menunjukkan tambahan biaya, gangguan atau tinjauan akibat penggantian skor pada panel yang sama. Pencarian ulang dengan kalibrasi terpisah merupakan analisis eksploratif tambahan. Selisih batas maksimum hanya terdefinisi bila kedua keluarga memiliki kandidat layak.

### 3.10 Queue-Aware Asymmetric Deferral

B9 membandingkan manfaat tinjauan dengan biaya menunggu. Misalkan $a$ adalah peluang analis mengambil keputusan benar untuk masing-masing kelas, $w_i$ waktu hingga analis pertama tersedia, dan $\hat t_i=w_i+1$ estimasi waktu hingga selesai. Bobot $v_i^{\rm attack}$ mengukur dampak serangan dan $v_i^{\rm service}$ mengukur dampak gangguan pada aliran sah. Bagian 3.5–3.6 merupakan kasus khusus dengan kedua bobot bernilai satu. Dengan tarif $c$, biaya harapan adalah

$$
\begin{aligned}
M_i &= 5v_i^{\rm attack} p_i,\\
A_i &= 0{,}5v_i^{\rm attack}p_i+1{,}1c\,v_i^{\rm service}(1-p_i),\\
T_i &= 0{,}1+p_iv_i^{\rm attack}\left[a\min(5,0{,}5+0{,}2\hat t_i)+5(1-a)\right]\\
&\quad +1{,}1c\,v_i^{\rm service}(1-p_i)(1-a).
\end{aligned}
$$

Sistem mengalihkan kasus jika $\min(M_i,A_i)-T_i>\lambda$. Jika tidak, sistem memilih biaya otomatis terendah dan memantau jika seri. Parameter $\lambda$ adalah penghematan minimum yang disyaratkan untuk menggunakan waktu analis. Nilainya hanya digunakan dalam keputusan. Kerugian yang direalisasikan tetap dihitung dari hasil simulasi. Dengan analis sempurna, antrean kosong, $c=2$ dan kedua bobot satu dan $\lambda=0{,}31$, tinjauan dipilih saat $0{,}41/4{,}3<p_i<1{,}79/2{,}4$. Wilayah ini berubah saat antrean bertambah. Aturan tersebut menggunakan keadaan antrean saat ini dan tidak mengoptimalkan seluruh kedatangan mendatang.

Kerugian serangan dikalikan $v_i^{\rm attack}$, termasuk ketika analis melewatkan serangan sehingga kerugiannya mencapai $5v_i^{\rm attack}$. Kesalahan pada aliran normal menyebabkan gangguan dengan distribusi durasi yang sama seperti kesalahan otomatis. Ketika penilaian benar, biaya ancaman selama tinjauan menggunakan waktu selesai aktual. Setiap tinjauan tetap dikenai biaya 0,1 unit.

### 3.11 Operational Safety Margin and Transfer

Untuk setiap ulangan dengan ketiga toleransi positif, kami menghitung margin relatif terhadap kendala yang paling dekat dengan batas atau paling jauh melampauinya.

$$
M^{\rm op}_{d,s}(\pi)=100\min_{k\in\{L,D,H\}}\left(1-\frac{k_{d,s}(\pi)}{b_k}\right).
$$

Margin positif berarti seluruh ukuran berada di bawah batas. Nilai nol berarti satu atau beberapa ukuran tepat pada batas tanpa pelanggaran lain. Nilai negatif menandai pelanggaran gabungan. Kami merangkum margin per ulangan dengan rata-rata dan persentil kelima. Rata-rata positif masih memungkinkan pelanggaran pada sebagian ulangan. Untuk setiap kelompok, kami menghitung persentil kelima dengan interpolasi linear pada posisi $1+0{,}05(n-1)$ setelah mengurutkan margin dari kecil ke besar.

Kami membedakan tiga hasil evaluasi. Pertama, kandidat memenuhi kriteria pemeriksaan jika $U\le\alpha$. Kedua, kandidat yang sebelumnya lolos dapat gagal ketika dipindahkan tanpa perubahan ke lingkungan lain. Ketiga, pencarian ulang di lingkungan tujuan dapat berakhir tanpa kandidat yang lolos pada keluarga dan kisi yang diuji. Hasil ketiga tidak meniadakan kemungkinan solusi di luar ruang pencarian tersebut.

### 3.12 LLM-Assisted and Capacity-Aware Deferral

B10 menerapkan aturan B9 pada skor fusi selektif yang juga digunakan B3. Pada eksperimen ambang tetap, skor ini merupakan masukan keputusan yang belum dikalibrasi ulang. Selisih B10 dan B9 mengukur efek perubahan skor pada pengalihan berbasis antrean, sedangkan selisih B10 dan B3 mengukur efek perubahan aturan pengalihan dengan skor sama.

B11 memperhitungkan permintaan yang sudah diterima. Untuk kasus sebelum keputusan ke-$i$, $Q_i$ menghitung tinjauan yang belum mulai dan $H_i$ menghitung permintaan dalam 60 menit terakhir. Kami menguji aturan berikut.

$$
\lambda_i=\lambda_0+I_i\left[0{,}1\min(1,Q_i/20)+0{,}1\min(1,H_i/200)\right].
$$

Indikator $I_i$ bernilai satu hanya jika pemantauan merupakan pilihan otomatis berbiaya terendah, $M_i<1$, dan kedua bobot dampak paling tinggi satu. Dengan demikian tekanan antrean tidak dapat langsung mengubah tinjauan menjadi pembatasan aktif pada kasus yang sama. Ambang tambahan masih dapat meningkatkan risiko serangan yang dibiarkan. Nilai 20 adalah skala normalisasi eksperimental. B11 belum memprediksi kedatangan mendatang atau mengoptimalkan seluruh antrean.

## 4. Experimental Methodology

### 4.1 Data and Validation Protocol

Untuk simulasi, kami mengacak 175.341 indeks UNSW-NB15 dengan benih 42 dan menggunakan 135.341 baris untuk pelatihan, 20.000 untuk kalibrasi dan 20.000 untuk pemilihan kebijakan. Kami menggunakan 82.332 baris dari berkas lainnya untuk pengujian. XGBoost menggunakan 100 pohon, kedalaman maksimum 5 dan laju pembelajaran 0,1. Fitur yang dipadankan ialah durasi dalam detik dan jumlah paket maju serta balik. Pada CSE-CIC-IDS2018 tanggal 14 Februari 2018, kami membagi durasi dalam mikrodetik dengan satu juta dan mengeluarkan lima baris berdurasi negatif. Tersisa 1.048.570 aliran yang mencakup trafik normal dan dua kategori serangan. Padanan fitur ini masih bergantung pada cara masing-masing pencatat membentuk aliran.

Setiap ulangan utama mengambil 10.000 baris tanpa pengembalian dari satu bagian data. Kami menyimulasikan waktu kedatangan seragam selama 600 menit, empat analis dan durasi gangguan potensial yang sama untuk kebijakan berpasangan. Batas skenario adalah 650 unit kerugian per 1.000 aliran, 500 menit-aliran kumulatif dan 200 permintaan dalam satu jam bergulir. Biaya serta waktu layanan bersifat sintetis. Lampiran A memuat eksperimen awal dengan 20 ulangan dan Lampiran B memuat analisis klasifikasi serta pemeringkatan.

**Detektor dan audit data.** D1 menggunakan tiga fitur Bagian 4.1. D2 menambahkan indikator TCP dan UDP, proporsi paket balik terhadap jumlah paket dengan penyebut minimal satu, dan laju paket dengan durasi minimal satu mikrodetik. Pemetaan ini menggunakan nama protokol UNSW serta nomor 6 dan 17 pada CIC. D2 merupakan perluasan terbatas yang menguji kesetaraan fitur turunan. Kami juga menguji bagian UNSW yang vektor fitur detektornya tidak pernah muncul dalam seluruh berkas pengembangan. Kecocokan fitur tidak membuktikan bahwa dua aliran berasal dari sesi yang sama.

**Transfer dan adaptasi.** D3 mengadaptasi sembilan fitur dari pemetaan semantik penelitian terdahulu. Kami menyelaraskan durasi dalam detik, jumlah paket serta byte untuk tiap arah, lalu menghitung ulang dua ukuran byte per paket dan dua laju bit per detik. Penyebut minimal satu paket atau satu mikrodetik. Kami tidak langsung menyamakan laju gabungan kedua arah dengan laju satu arah. Perbedaan definisi byte dan arah pada pencatat sumber tetap mungkin terjadi. Detektor dan kalibrator D3 dilatih hanya pada UNSW dengan pembagian D1. Kami memilih ambang B9 menggunakan penyaring $U$ di sumber.

### 4.2 Response Policies and Uncertainty

**Table 3. Response policies and evaluation status**

| Kode | Aturan keputusan | Status |
|---|---|---|
| B0 | Ambang probabilitas 0,5 | Simulasi |
| B1 | Minimum kerugian harapan | Simulasi |
| B2 | B1 dengan fusi skor LLM selektif | Panel tersimpan |
| B3 | B2 dengan pengalihan ke analis | Panel tersimpan |
| B4 | B1 dengan pengalihan ke analis | Simulasi |
| B5 | Ambang probabilitas 0,5 dengan pengalihan berdasarkan keyakinan | Simulasi |
| B6 | Pengalihan berbasis himpunan prediksi konformal | Simulasi |
| B7 | Oracle yang mengetahui label dan bertindak hanya pada serangan | Acuan ideal simulasi |
| B8 | Seluruh kasus ditinjau analis | Simulasi |
| B9 | Pengalihan berdasarkan manfaat tinjauan dan waktu tunggu | Simulasi |
| B10 | B9 dengan fusi skor selektif | Panel tersimpan |
| B11 | B9 dengan ambang adaptif dan pembatasan perubahan tindakan | Simulasi |
| U2 | B1 dengan pengalihan berdasarkan variasi antarmodel | Simulasi |

**Ketidakpastian.** U1 adalah ambiguitas probabilitas B4. U2 memakai dua kali simpangan baku populasi dari lima skor mentah XGBoost. Satu model dilatih pada seluruh bagian pelatihan dan empat model pada sampel bootstrap berukuran sama dengan benih 43–46. Keputusan otomatis U2 tetap memakai probabilitas terkalibrasi model pertama. B6 menggunakan skor konformal $1-\hat p_y$ dari model mentah pertama pada 20.000 aliran kalibrasi. Untuk parameter kesalahan nominal $\epsilon$, ambil statistik urutan $\lceil(n_{\rm cal}+1)(1-\epsilon)\rceil$, dengan nilai batas $-\infty$ dan $+\infty$ untuk indeks 0 dan $n_{\rm cal}+1$. Sertakan kelas dengan skor tidak melebihi batas. Himpunan kosong atau dua kelas dialihkan. Himpunan tunggal memicu tindakan sesuai kelas. Kami menguji pula $\epsilon=0{,}05$ secara tetap. Cakupan label konformal dan cakupan keputusan otomatis diukur terpisah.

### 4.3 Selection, Verification and Stress Tests

**Pemilihan dan transfer.** Kisi 0 hingga 1 dengan langkah 0,01 digunakan untuk ambang U1, U2, parameter $\epsilon$ B6 dan $\lambda$ B9 sesuai satuannya masing-masing. Benih 2000–2199 digunakan untuk pencarian dan 3000–3199 untuk pemeriksaan pada 20.000 baris yang sama. Pengujian UNSW, CIC dan bagian UNSW tanpa kecocokan masing-masing menggunakan 4000–4199, 5000–5199 dan 6000–6199. Setiap ulangan mencakup 10.000 baris. Untuk selisih B9 terhadap B4, kami mengambil 10.000 sampel bootstrap pasangan benih pemeriksaan dengan benih 42. Interval ini mengukur variasi Monte Carlo.

**Pemilihan berbasis kepercayaan.** Kami membandingkan penyaringan $J\le0{,}05$ dengan $U\le0{,}05$ pada kisi dan rangkaian pencarian yang sama. Pada 200 ulangan, kriteria kedua menerima paling banyak empat pelanggaran. Urutan pemecah seri mengikuti Algoritma 1. Kami memeriksa kedua pilihan pada benih berpasangan 9000–9199 tanpa memilih ulang. Batas pada pencarian berfungsi sebagai penyaring, karena pencarian menguji banyak kandidat. Pemeriksaan baru tetap diperlukan.

**Kondisi operasional.** Dengan empat analis, kami mengubah satu kelompok asumsi per skenario. Pada skenario variasi dampak serangan, bobot serangan dipilih seragam dari 0,5, 1, 2 dan 4. Bobot gangguan layanan tetap satu pada seluruh skenario Tabel 10. Pada skenario analis, akurasi menjadi 95% dan waktu layanan 0,5, 1 atau 2 menit dengan peluang 0,4, 0,4 dan 0,2. Pada skenario lonjakan, 30% kedatangan secara harapan terjadi dalam satu jam pertama dari sepuluh jam. Skenario gabungan menerapkan ketiganya. Ambang dibekukan. B9 menggunakan nilai aset dan akurasi sesuai skenario serta waktu layanan harapan satu menit.

Untuk setiap kondisi, kami menghitung frekuensi pelanggaran per kendala dan jumlah ulangan yang melanggar sedikitnya satu kendala. Untuk membandingkan skenario gabungan dengan kondisi dasar pada D1–B9, kami menghitung selisih cakupan dalam setiap pasangan benih 3000–3199. Interval persentil 95% menggunakan 10.000 sampel ulang pasangan benih dengan benih bootstrap 42. Perbandingan tambahan ini bersifat eksploratif dan hanya mencakup variasi Monte Carlo.

**Peta kelayakan.** Untuk D1, kami memvariasikan batas gangguan dari 350 hingga 650 menit-aliran dengan langkah 50 dan batas permintaan dari 100 hingga 250 dengan langkah 25. Setiap sel menggunakan hasil pencarian yang sama, empat analis, batas kerugian 650 dan benih pemeriksaan 8000–8199. Kami tidak menyesuaikan kembali ambang setelah pemeriksaan.

**Tekanan kapasitas.** Pada D1, B9 dan B11 menggunakan ambang dasar 0,31 serta benih yang sama dengan pemeriksaan tambahan. Kami memvariasikan bobot serangan saja, bobot layanan saja, lalu keduanya secara independen dari himpunan 0,5, 1, 2 dan 4 dengan peluang sama. Bobot yang tidak divariasikan tetap satu. Skenario lonjakan dan analis mengikuti pengaturan pada Tabel 10.

### 4.4 Paired LLM Evaluation

Pada panel 366 aliran, B2 dan B3 memakai rata-rata skor mentah XGBoost dan LLM hanya untuk 200 aliran dengan skor XGBoost antara 0,45 dan 0,90. Aliran lainnya tetap memakai XGBoost. B1 dan B4 memakai XGBoost pada seluruh panel. B3 dan B4 menggunakan ambang pengalihan 0,55 dengan skor masing-masing. Kami menjalankan 200 permutasi panel yang sama dengan benih 7000–7199 selama 21,96 menit per ulangan agar laju kedatangan rata-rata setara dengan 10.000 aliran per 600 menit. B9 dan B10 menggunakan ambang manfaat 0,31 dengan skor XGBoost dan fusi selektif. Keenam kebijakan memakai simulator, durasi potensial, urutan, tarif dan empat analis yang sama. Biaya dilaporkan per 1.000 aliran. Kami tidak mengekstrapolasi batas gangguan atau beban satu jam dari panel pendek ini.

Eksperimen ini mengukur efek penggantian skor pada kebijakan tetap. Input historis LLM memuat konteks tambahan. Waktu inferensi dan biaya API tidak masuk dalam kerugian dasar. Jika biaya per konsultasi adalah $g$ unit, tambahkan $1000(200/366)g$ pada kerugian B2, B3 dan B10. Perbandingan batas teroptimasi pada Bagian 3.9 masih memerlukan bukti setara dan keluaran yang tersedia untuk data pemilihan serta pengujian terpisah.

**Pencarian pada panel LLM.** Kami memisahkan 366 aliran menjadi tiga bagian berisi masing-masing 122 baris berdasarkan strata kelas dan status konsultasi dengan benih 151. Dua regresi logistik satu skor dikalibrasi pada bagian pertama untuk XGBoost dan fusi selektif. Pada bagian kedua kami mengambil ulang 10.000 aliran dengan pengembalian untuk setiap benih 12000–12199 dan menguji 101 ambang bagi masing-masing B3, B4, B9 dan B10. Hanya kandidat yang memenuhi penyaring $U$ dapat diteruskan ke bagian ketiga. Eksperimen ini merupakan uji tekanan sintetis. Pengambilan ulang tidak menambah kejadian unik dan tidak menghilangkan bias pemilihan panel atau menyetarakan akses bukti.

Untuk setiap benih, kami menghitung selisih kerugian fusi terhadap pembanding numerik pada kedua aturan pengalihan dan interaksinya, $(L_{B10}-L_{B9})-(L_{B3}-L_{B4})$. Kami mengambil 10.000 sampel bootstrap dari 200 pasangan benih menggunakan benih 42 dengan keempat hasil kebijakan dipertahankan bersama. Interval persentil 95% menggambarkan ketidakpastian pengacakan simulator pada panel tetap. Kami tidak mengambil sampel ulang model, aliran unik atau keluaran LLM dalam analisis ini.

### 4.5 Target Calibration and Boundary Re-estimation

Untuk D4, kami mempertahankan detektor dan ambang D3, lalu mengganti kalibrator isotonik menggunakan 10.486 baris CIC yang dipilih acak dengan benih 145. Keempat detektor dievaluasi pada 1.038.084 baris CIC lainnya dengan benih 11000–11199. Perbandingan merupakan analisis tambahan pada hari yang sudah digunakan dalam evaluasi terdahulu. Pemisahan baris menghindari penggunaan label evaluasi untuk kalibrasi D4 tetapi tidak menjamin independensi sesi. Uji D3 pada UNSW menggunakan benih 10000–10199.

Kami membandingkan D3 dan D4 dengan prediksi konstan sebesar proporsi serangan pada 10.486 baris kalibrasi CIC. Kami menghitung ROC-AUC, *average precision* (AP), skor Brier dan ECE pada baris evaluasi yang sama. Diagram reliabilitas menampilkan frekuensi serangan dan rerata skor pada setiap interval probabilitas yang terisi.

Untuk pencarian ulang, kami mengacak 1.038.084 indeks CIC di luar kalibrasi dengan benih 20261. Sebanyak 20.000 baris dialokasikan untuk pencarian, 20.000 untuk pemeriksaan dan 998.084 untuk pengujian akhir. Kami menguji 101 nilai dari 0 hingga 1 dengan langkah 0,01 untuk ambang ambiguitas B4, tingkat kesalahan nominal B6 dan ambang manfaat B9. Setiap kandidat menerima 200 rangkaian pencarian yang sama (benih 14000–14199). Hanya kandidat yang lolos penyaring batas atas dapat diteruskan ke pemeriksaan lalu pengujian. Penggunaan kembali hari yang sudah dianalisis membatasi hasil ini pada eksplorasi.

B4 dan B9 menggunakan probabilitas masing-masing konfigurasi. B6 memakai skor mentah dan membentuk kuantil konformal pada 10.486 baris kalibrasi CIC yang terpisah dari pencarian. Dengan demikian, B6 memperoleh kalibrasi target pada semua detektor. D3 dan D4 memiliki skor mentah identik sehingga satu perhitungan B6 berlaku bagi keduanya. Sebagai acuan kami juga mensimulasikan pemantauan tanpa intervensi dan aturan ideal dengan akses label (*oracle*) yang hanya mengintervensi serangan. Keduanya tidak meminta tinjauan.

## 5. Experimental Results

### 5.1 Detection and Calibration Performance

**Table 4. Three-feature detector and calibration metrics**

| Data | Precision | Recall | F1 | MCC | AP | Brier | ECE | NLL |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pemilihan UNSW | 0,908 | 0,993 | 0,949 | 0,834 | 0,968 | 0,057 | 0,004 | 0,199 |
| Uji UNSW | 0,728 | 0,991 | 0,839 | 0,617 | 0,853 | 0,147 | 0,114 | 0,488 |
| Uji CIC | 0,462 | 0,809 | 0,588 | 0,272 | 0,799 | 0,271 | 0,308 | 0,844 |

AP merangkum kurva presisi dan recall dengan pembobotan menurut perubahan recall. Ukuran klasifikasi menggunakan ambang 0,5. Tabel 4 mencakup seluruh baris yang layak.

Pada seluruh aliran CIC yang memenuhi syarat pada 14 Februari, penambahan indikator protokol saja pada D1 menghasilkan F1 sebesar 0,0011. Penambahan proporsi paket dan laju saja menghasilkan F1 sebesar 0,1441. Dari 380.949 aliran berlabel serangan, semuanya tercatat menggunakan TCP. Model D1 dan D2 yang dilatih ulang mereproduksi probabilitas tersimpan. Pemeriksaan tersebut belum dapat memastikan kesetaraan cara pencatat mendefinisikan fitur. Sebagai contoh, median byte maju sebesar 430 pada UNSW dan 36 pada CIC. Perbedaan distribusi trafik dan cara penghitungan byte masih dapat memengaruhi hasil.

### 5.2 Risk-Constrained Autonomy Boundary

Kami terlebih dahulu menyaring kandidat berdasarkan proporsi pelanggaran pada pencarian. Tabel 5 membedakan cakupan maksimum yang lolos penyaringan pada tahap pencarian dari cakupan kandidat yang dibekukan pada 200 ulangan pemeriksaan baru. Kerugian, pelanggaran dan batas atas risiko dihitung pada pemeriksaan.

**Table 5. Maximum screened coverage and independent simulation checks on the same UNSW traffic pool**

| Detektor | Metode | Parameter | Maksimum pencarian (%) | Cakupan pemeriksaan (%) | Aktif saat pemeriksaan (%) | Kerugian rata-rata | Pelanggaran per 200 | Batas atas risiko (%) |
|---|---|---:| ---: |---:| ---: |---:|---:|---:|
| D1 | B4 dan B5 | 0,52 | 91,83 | 91,83 | 66,73 | 459,39 | 17 | 12,48 |
| D1 | B6 | 0,14 | 91,10 | 91,09 | 66,66 | 457,19 | 14 | 10,73 |
| D1 | B9 | 0,31 | 89,63 | 89,63 | 65,25 | 454,20 | 0 | 1,49 |
| D2 | B4 dan B5 | 0,50 | 91,19 | 91,18 | 65,56 | 445,87 | 0 | 1,49 |
| D2 | B6 | 0,12 | 92,09 | 92,08 | 66,76 | 448,86 | 0 | 1,49 |
| D2 | B9 | 0,35 | 91,03 | 91,02 | 65,76 | 443,05 | 0 | 1,49 |
| D2 | U2 | 0,03 | 88,93 | 88,92 | 64,72 | 459,74 | 10 | 8,33 |

Pada D1, U2 gagal pada tahap pencarian dengan sedikitnya 191 pelanggaran dari 200 ulangan. B4 mencatat 9 pelanggaran saat pencarian dan 17 saat pemeriksaan. Dengan penyaring proporsi, hanya B9 yang lolos pemeriksaan pada D1. Pada D2, cakupan pemeriksaan tertinggi di antara kandidat yang lolos dicapai B6. Parameter 0,12 pada B6 adalah tingkat kesalahan nominal untuk pembentukan himpunan kelas. Angka ini berbeda dari toleransi pelanggaran operasional 5%.

### 5.3 Confidence-Aware Policy Selection

**Table 6. Screening criteria and paired checks on seeds 9000–9199, D1**

| Kebijakan | Penyaring | Ambang | Maksimum pencarian (%) | Cakupan pemeriksaan (%) | Ulangan melanggar | Batas atas risiko (%) |
|---|---|---:| ---: |---:|---:|---:|
| B4 | Proporsi | 0,52 | 91,83 | 91,84 | 9/200 | 7,72 |
| B4 | Batas atas | 0,46 | 90,13 | 90,13 | 0/200 | 1,49 |
| B6 | Proporsi | 0,14 | 91,10 | 91,10 | 6/200 | 5,83 |
| B6 | Batas atas | 0,04 | 89,77 | 89,77 | 1/200 | 2,35 |
| B9 | Keduanya | 0,31 | 89,63 | 89,62 | 1/200 | 2,35 |

B5 mengikuti hasil B4. Pada D2, kedua penyaring memilih kandidat sama untuk B4, B5, B6 dan B9. U2 pada D2 kehilangan seluruh kandidat ketika penyaring diperketat. Perbandingan berpasangan pada Tabel 6 menggunakan kelompok benih berbeda dari Tabel 5. Dengan penyaringan sejak awal, B4 lolos pemeriksaan D1 dengan cakupan lebih tinggi daripada B9. Peringkat kebijakan karena itu bergantung pada prosedur pemilihan.

Pada kelompok pemeriksaan yang sama, B4 yang disaring dengan batas atas memiliki cakupan 0,50 poin persentase lebih tinggi daripada B9. Sebaliknya, kerugian rata-rata B9 sedikit lebih rendah, yaitu 454,60 dibandingkan 456,32 unit per 1.000 aliran. Perubahan prosedur pemilihan dapat mengubah kesimpulan pada D1 tanpa menambah kerumitan kebijakan.

Pada 200 ulangan Tabel 6, margin rata-rata setelah penyaringan batas atas mencapai +13,36% untuk B4 dan +12,15% untuk B9. Persentil kelima masing-masing +8,39% dan +6,80%. B4 mempertahankan jarak rata-rata lebih besar terhadap kendala terdekat meskipun kerugiannya sedikit lebih tinggi.

### 5.4 Queue-Aware Decision Reliability

Pada pemeriksaan dengan penyaring proporsi di Tabel 5, B9 pada D1 menurunkan cakupan sebesar 2,20 poin persentase dibandingkan B4 (interval bootstrap Monte Carlo 95% sebesar −2,22 hingga −2,19 untuk B9 dikurangi B4). Gangguan turun rata-rata 34,11 menit-aliran (−34,87 hingga −33,35) dan kerugian turun 5,20 unit per 1.000 aliran (−5,38 hingga −5,01). Beban puncak naik 22,88 permintaan per jam (22,35 hingga 23,42). Dengan demikian, pengurangan gangguan membutuhkan tambahan kapasitas tinjauan.

**Table 7. Separate impact weights and adaptive review thresholds on D1**

| Kondisi | Cakupan B9 / B11 (%) | Kerugian B9 / B11 | Pelanggaran B9 / B11 dari 200 |
|---|---:|---:|---:|
| Dasar | 89,62 / 90,09 | 454,60 / 455,92 | 1 / 0 |
| Lonjakan | 90,41 / 90,64 | 457,77 / 458,29 | 200 / 200 |
| Analis tidak sempurna | 95,44 / 95,48 | 480,87 / 480,79 | 200 / 200 |
| Bobot serangan bervariasi | 91,80 / 91,87 | 764,94 / 765,16 | 200 / 200 |
| Bobot layanan bervariasi | 86,07 / 86,31 | 478,64 / 479,19 | 0 / 0 |
| Kedua bobot bervariasi | 87,73 / 87,79 | 796,89 / 797,05 | 200 / 200 |

Pada lonjakan kedatangan, B11 menurunkan rata-rata beban puncak dari 225,70 menjadi 222,05 permintaan per jam. Nilai ini masih melampaui batas 200. Pada B9, variasi bobot layanan saja menurunkan rata-rata gangguan dari 439,28 menjadi 401,20 menit-aliran, sementara rata-rata beban puncak naik dari 125,37 menjadi 164,54. Hasil ini membedakan dampak menghindari intervensi keliru dari dampak membiarkan serangan.

### 5.5 Incremental Effect of LLM Score Fusion

**Table 8. Paired replay on 366 selected flows before inference charges**

| Kebijakan | Otomatis (%) | Tindakan aktif (%) | Rata-rata tinjauan per panel | Tunggu per tinjauan (menit) | Kerugian per 1.000 aliran |
|---|---:|---:|---:|---:|---:|
| B1 | 100,00 | 89,07 | 0 | — | 910,77 |
| B2 | 100,00 | 88,52 | 0 | — | 898,52 |
| B3 | 49,73 | 38,80 | 184 | 11,89 | 1.011,73 |
| B4 | 73,77 | 62,84 | 96 | 1,43 | 601,11 |
| B9 | 75,97 | 65,04 | 87,95 | 0,59 | 620,65 |
| B10 | 70,65 | 59,72 | 107,43 | 3,72 | 650,52 |

Tanpa pengalihan, selisih kerugian B2 terhadap B1 sebesar −12,24 unit per 1.000 aliran (interval bootstrap Monte Carlo 95% sebesar −12,79 hingga −11,75). Keuntungan tersebut habis pada biaya sekitar 0,0224 unit per konsultasi. Pada ambang pengalihan identik, B3 mengurangi rata-rata gangguan dari 40,69 menjadi 5,65 menit-aliran per panel dibandingkan B4, tetapi menambah 88 permintaan tinjauan. Selisih kerugian B3 terhadap B4 mencapai +410,62 unit (+406,26 hingga +414,97), dan terhadap B2 sebesar +113,20 unit (+107,86 hingga +118,47).

B9 menambah 19,54 unit kerugian dibandingkan B4 (17,73 hingga 21,38). Ketika skor fusi digunakan, B10 menurunkan kerugian sebesar 361,20 unit dibandingkan B3 (selisih −366,82 hingga −355,56), tetapi menambah 29,88 unit dibandingkan B9 (27,00 hingga 32,83). Karena itu, penurunan kerugian B10 terhadap B3 menunjukkan manfaat perubahan aturan pengalihan pada panel ini. Selisih tersebut tidak mengukur manfaat penambahan LLM pada B9. Pada pasangan B10 dan B9, rata-rata gangguan turun dari 47,75 menjadi 38,02 menit-aliran per panel, sedangkan rata-rata jumlah tinjauan meningkat dari 87,945 menjadi 107,430.

Dibandingkan dengan kebijakan numerik masing-masing, kerugian meningkat 68,31% pada pengalihan berbasis ambiguitas dan 4,81% pada pengalihan berbasis antrean. Selisih kedua efek pada skala biaya adalah −380,74 unit per 1.000 aliran (interval Monte Carlo 95% sebesar −386,09 hingga −375,33). Dengan skor fusi yang sama, perubahan dari B3 ke B10 mengurangi kerugian 35,70%. Ketiga perbandingan ini menggunakan panel terpilih dan belum memasukkan biaya inferensi. Analisis pemeringkatan pada Lampiran B menunjukkan bahwa pada K=20 fusi skor tidak mengubah NDCG ketika kedua proksi dipertahankan.

Pada pencarian terpisah dengan kalibrasi per skor, semua 404 kandidat melanggar sedikitnya satu kendala dalam setiap ulangan pencarian. Tidak ada kandidat yang dapat diteruskan ke bagian pengujian. Batas keempat keluarga serta selisih batas B3–B4 dan B10–B9 tidak terdefinisi pada skenario ini.

**Table 9. Lowest mean disruption among candidates with mean peak demand at most 200**

| Kebijakan | Minimum rata-rata gangguan (menit-aliran) | Kandidat lolos penyaringan |
|---|---:|---:|
| B3 | 2.164,26 | 0/101 |
| B4 | 1.982,15 | 0/101 |
| B9 | 1.573,66 | 0/101 |
| B10 | 1.756,57 | 0/101 |

Rata-rata gangguan terendah pada Tabel 9 masih lebih dari tiga kali batas 500 menit-aliran. Ringkasan rata-rata ini membantu menjelaskan pertentangan antara beban tinjauan dan gangguan. Keputusan tentang kelayakan tetap menggunakan pelanggaran per ulangan. Kegagalan juga terjadi pada kebijakan tanpa LLM. Sampel yang diperkaya dengan aliran ambigu membatasi interpretasi penyebab kegagalan.

Persentil ke-95 latensi yang tersimpan untuk 200 konsultasi sebesar 3,38 detik. Semua nama fitur yang dikutip dalam bidang atribusi terstruktur termasuk dalam lima fitur SHAP yang diberikan. Pemeriksaan nama fitur ini tidak menguji kebenaran penalaran atau kesesuaian taktik. Interval berasal dari pengacakan waktu, urutan dan dampak pada panel tetap. Panel ini tidak memberikan estimasi perubahan batas maksimum pada trafik operasional.

Pada seluruh panel, 195 dari 1.827 nama fitur unik per aliran yang dikutip di bidang SHAP tidak terdapat pada lima atribusi yang disediakan. Seluruh 997 kutipan dalam 200 konsultasi selektif sesuai daftar. Sebanyak 59 pengenal CVE yang dikutip pada 56 aliran ditemukan dalam petunjuk yang diberikan, termasuk satu kutipan pada kelompok selektif. Pencocokan ini hanya memeriksa keanggotaan pengenal per aliran. Fitur di luar daftar SHAP dapat muncul pada telemetri dan pengenal yang cocok tidak membuktikan bahwa suatu kerentanan benar-benar relevan.

### 5.6 Operational Stress, Feasibility Map and Safety Margin

![Peta kelayakan B4 dan B9 pada data pengembangan UNSW](figure12/l12_12_map.png)

**Figure 1. Pointwise feasibility of frozen candidates under alternative operating limits.** Angka menunjukkan persentase keputusan otomatis pada pemeriksaan baru. Tanda × berarti kandidat terpilih melampaui batas kepercayaan risiko yang disyaratkan. Tanda — berarti tidak ada kandidat yang lolos pencarian.

Dari 49 kombinasi batas, B4 menghasilkan kandidat pada 35 sel dan lolos pemeriksaan pada 25 sel. B9 menghasilkan kandidat pada 34 sel dan lolos pada seluruh 34 sel tersebut. Sel memakai rangkaian yang sama sehingga hitungan ini bersifat deskriptif. Pada batas gangguan 500 menit dan 200 permintaan, B4 mengalami 12 pelanggaran dan B9 tidak mengalami pelanggaran pada 200 benih khusus peta.

**Table 10. D1–B9 under changes in operating conditions, fixed review threshold 0.31**

| Kondisi | Cakupan (%) | Kerugian rata-rata | Gangguan rata-rata (menit-aliran) | Rata-rata beban puncak | Ulangan melanggar dari 200 |
|---|---:|---:|---:|---:|---:|
| Dasar | 89,63 | 454,20 | 436,01 | 125,37 | 0 |
| Dampak serangan bervariasi | 91,78 | 764,74 | 496,06 | 102,29 | 200 |
| Analis dengan kesalahan dan durasi bervariasi | 95,42 | 480,67 | 598,62 | 61,72 | 200 |
| Lonjakan kedatangan | 90,40 | 457,31 | 458,00 | 226,50 | 200 |
| Gabungan | 96,09 | 785,47 | 648,84 | 116,91 | 200 |

Pada skenario gabungan, cakupan otomatis meningkat pada seluruh 200 pasangan ulangan. Kenaikan rata-rata mencapai 6,46 poin persentase (interval Monte Carlo 95% sebesar 6,44 hingga 6,49). Cakupan tindakan aktif naik dari 65,25% menjadi 71,45%. Meskipun rata-rata beban puncak turun dari 125,37 menjadi 116,91 permintaan per jam, kerugian dan gangguan melampaui batas dalam setiap ulangan.

![Cakupan otomatis dan frekuensi pelanggaran setiap kendala pada lima kondisi D1–B9](figure12/l12_19_feasibility.png)

**Figure 2. Automatic coverage and operational feasibility under stress.** Panel kiri menunjukkan cakupan rata-rata. Panel kanan menghitung ulangan yang melampaui batas kerugian, gangguan, atau permintaan tinjauan. Kolom terakhir menghitung setiap ulangan paling banyak satu kali, meskipun beberapa batas terlampaui.

Keempat kondisi di luar kondisi dasar sama-sama mencatat 200 ulangan dengan pelanggaran, tetapi kendala yang terlampaui berbeda. Ketika dampak serangan bervariasi, kerugian melampaui batas dalam 200 ulangan dan gangguan dalam 85 ulangan. Ketika akurasi dan durasi pemeriksaan analis berubah, hanya gangguan yang melampaui batas. Saat kedatangan melonjak, permintaan tinjauan melampaui batas dalam seluruh ulangan dan gangguan dalam lima ulangan.

Untuk memisahkan pengaruh rata-rata bobot aset dari variasinya, kami mengulang D1–B9 pada benih 3000–3199. Kami membandingkan bobot seragam dengan bobot acak yang diskalakan secara proporsional agar rata-rata setiap ulangan tepat 1 atau 1,875. Pada rata-rata 1, kerugian untuk bobot seragam dan bervariasi masing-masing 454,20 dan 449,40 tanpa pelanggaran. Pada rata-rata 1,875, kerugian masing-masing 775,76 dan 764,49 dengan 200/200 pelanggaran pada keduanya. Dalam perbandingan ini, kenaikan rata-rata bobot sudah cukup untuk menggagalkan kebijakan. Variasi pada rata-rata tetap 1 tidak menghasilkan kegagalan.

**Table 11. Operational safety margin on D1 with the proportion filter, seeds 3000–3199**

| Kebijakan dan kondisi | Rata-rata margin (%) | Persentil kelima (%) | Ulangan dengan margin negatif |
|---|---:|---:|---:|
| B4, dasar | +5,98 | −0,80 | 17/200 |
| B9, dasar | +12,80 | +6,00 | 0/200 |
| B9, variasi dampak serangan | −17,65 | −19,81 | 200/200 |
| B9, variasi kinerja analis | −19,72 | −27,40 | 200/200 |
| B9, lonjakan | −13,25 | −16,50 | 200/200 |
| B9, gabungan | −29,79 | −37,81 | 200/200 |

Pada kondisi dasar, rata-rata margin positif untuk B4 dan B9. Namun, untuk B4 persentil kelima sudah negatif. Pada skenario gabungan, B9 mencapai cakupan tertinggi di Tabel 10 sekaligus memiliki margin rata-rata terendah di Tabel 11. Frekuensi dan besar pelampauan memberikan informasi yang berbeda.

**Table 11a. Sensitivity of fixed D1 policies to hypothetical operating limits**

| Skenario | Batas kerugian / gangguan / tinjauan puncak | Toleransi risiko | Margin rata-rata B4 / B9 (%) | Pelanggaran B4 / B9 | Batas atas risiko masing-masing |
|---|---|---:|---:|---:|---:|
| Restriktif | 500 / 350 / 150 | 1% | −23,46 / −25,15 | 500 / 500 | 100% |
| Moderat | 650 / 500 / 200 | 5% | +13,57 / +12,40 | 0 / 0 | 0,597% |
| Permisif | 800 / 650 / 250 | 10% | +33,52 / +32,61 | 0 / 0 | 0,597% |

Kami membekukan B4 pada 0,46 dan B9 pada 0,31 dari Tabel 6. Tiap skenario memakai 500 ulangan berpasangan yang sama (benih 23000–23499) pada kumpulan pemeriksaan UNSW. Batas berturut-turut dinyatakan dalam unit per 1.000 aliran, menit-aliran per simulasi dan permintaan per jam. Untuk nol pelanggaran, batas atas satu sisi 95% sebesar $1-0{,}05^{1/500}$ memungkinkan pemeriksaan toleransi 1% per kandidat. Kedua kebijakan lolos pada skenario moderat dan permisif. Kegagalan keduanya pada skenario restriktif berlaku untuk ambang beku. Karena batas berubah bersama, hasil ini tidak mengisolasi dampak setiap batas.

### 5.7 Cross-Domain Robustness and Target Re-estimation

#### 5.7.1 Frozen Policies

**Table 12. Transfer performance and automatic coverage of B9**

| Detektor dan data | F1 | MCC | ECE | Cakupan B9 (%) | Pelanggaran per 200 |
|---|---:|---:|---:|---:|---:|
| D1, uji UNSW | 0,839 | 0,617 | 0,114 | 86,19 | 200 |
| D2, uji UNSW | 0,851 | 0,647 | 0,098 | 86,08 | 200 |
| D1, uji CIC | 0,588 | 0,272 | 0,308 | 75,97 | 200 |
| D2, uji CIC | 0,118 | −0,270 | 0,465 | 81,89 | 200 |

D2 meningkatkan F1 pada uji UNSW, tetapi mengalami penurunan tajam pada CIC. Semua kandidat terpilih di kedua konfigurasi melanggar sedikitnya satu batas pada setiap ulangan pengujian UNSW dan CIC. Untuk B6 dengan $\epsilon=0{,}05$ tetap pada D1, proporsi label benar yang masuk himpunan prediksi turun dari 95,2% saat pemeriksaan menjadi 85,2% pada uji UNSW dan 68,8% pada CIC. Jaminan nominal pada sumber tidak dapat diasumsikan berlaku pada domain tujuan.

Dari 82.332 aliran uji UNSW, sebanyak 39.765 memiliki kombinasi tiga fitur yang sama dengan baris pengembangan. Untuk seluruh 42 fitur tanpa pengenal dan label, jumlah kecocokan adalah 8.541. Setelah mengecualikan pola masukan yang pernah muncul, tersisa 42.567 aliran untuk D1 dan 42.736 untuk D2. F1 masing-masing menjadi 0,715 dan 0,722. Semua kandidat terpilih tetap melanggar batas dalam 200 dari 200 ulangan pada kedua bagian tersebut. Komposisi trafik ikut berubah saat penyaringan sehingga perbedaan F1 tidak dapat diatribusikan sepenuhnya pada duplikasi.

Pada data pengembangan, D3–B9 memilih $\lambda=0{,}94$, mencapai cakupan pemeriksaan 95,62% dan melanggar kendala pada 2 dari 200 ulangan. Pada uji UNSW, F1 mencapai 0,885 dan cakupan mencapai 92,02%, tetapi seluruh 200 ulangan melanggar kendala.

#### 5.7.2 Target Calibration and Discrimination

**Table 13. Frozen B9 on the common CIC evaluation subset, with adaptation only for D4**

| Detektor | F1 | MCC | ECE | Cakupan otomatis (%) | Kerugian per 1.000 aliran | Pelanggaran |
|---|---:|---:|---:|---:|---:|---:|
| D1 | 0,5883 | 0,2719 | 0,3083 | 75,98 | 944,76 | 200/200 |
| D2 | 0,1182 | −0,2697 | 0,4646 | 81,93 | 1.830,60 | 200/200 |
| D3 | 0,000032 | −0,4269 | 0,5919 | 97,06 | 2.350,67 | 200/200 |
| D4 | 0 | 0 | 0,0094 | 75,79 | 1.248,47 | 200/200 |

**Table 14. Discrimination and calibration on the same 1,038,084 CIC evaluation flows**

| Skor | ROC-AUC | AP | Brier | ECE | Skor unik | Pasangan seri (%) |
|---|---:|---:|---:|---:|---:|---:|
| XGBoost mentah D3/D4 | 0,3616 | 0,3981 | 0,53518 | 0,57820 | 20.189 | 0,67 |
| D3 | 0,3927 | 0,3975 | 0,57294 | 0,59187 | 637 | 17,75 |
| D4 | 0,5746 | 0,4030 | 0,22595 | 0,00942 | 30 | 48,17 |
| Logistik target | 0,6384 | 0,5005 | 0,17869 | 0,23443 | 20.189 | 0,67 |
| Konstan | 0,5000 | 0,3633 | 0,23132 | 0,00360 | 1 | 100,00 |

Median skor mentah untuk serangan sebesar 0,0574, sedangkan untuk trafik normal sebesar 0,1322. Pada D3, persentil ke-95 skor serangan hanya 0,0035 dan kuartil atas trafik normal mencapai 0,9458. Kedua kalibrator isotonik memetakan vektor skor mentah yang sama secara terpisah. Kami memeriksa seluruh 249.257.634.164 pasangan serangan–normal dengan penghitungan frekuensi per skor. Tidak ada pasangan yang terbalik relatif terhadap skor mentah.

Dalam ROC-AUC, pasangan seri memperoleh kredit setengah. Terhadap seluruh pasangan, D4 mengubah 45,05% dari salah urut menjadi seri dan 2,45% dari benar menjadi seri. Pada D3, proporsinya 11,66% dan 5,42%. Setengah selisih kedua proporsi pada setiap kalibrator menghasilkan kenaikan AUC terhadap skor mentah sebesar 0,213017 untuk D4 dan 0,031164 untuk D3. Perbedaan pengelompokan skor menjelaskan seluruh selisih AUC 0,181853 antara keduanya.

Sebagai pembanding diagnostik, regresi logistik satu prediktor pada probabilitas mentah menggunakan sampel kalibrasi D4 dan regularisasi L2 dengan C = 1. Koefisien −7,4623 dan intersep 0,4091 menghasilkan fungsi menurun. Pembalikan seluruh pasangan dengan skor berbeda memberi AUC sebesar satu dikurangi AUC mentah. Kami belum menguji kelayakan operasional pembanding ini.

![Diagram reliabilitas D3, D4 dan prediksi konstan](figure12/l12_21_reliability.png)

**Figure 3. Reliability of D3, D4 and the calibration-set prevalence baseline.** Setiap titik mewakili satu interval skor yang terisi. Titik lebih besar menunjukkan lebih banyak aliran. Garis putus-putus menunjukkan kesesuaian sempurna antara skor rata-rata dan proporsi serangan.

Prediksi konstan 0,36687 menghasilkan ECE terendah meskipun tidak membedakan kelas. D4 memberikan skor Brier lebih rendah serta ROC-AUC dan AP lebih tinggi daripada konstanta. Skor maksimum D4 hanya 0,41025 sehingga tidak ada aliran yang mencapai ambang klasifikasi 0,5. Keputusan B9 tetap mengikuti perhitungan biaya. Dibandingkan D3, D4 menurunkan ECE 98,41% dan kerugian rata-rata 46,89%. Kedua konfigurasi tetap melanggar kendala dalam setiap ulangan.

#### 5.7.3 Target-Domain Boundary Re-estimation

**Table 15. Minimum mean loss per 1,000 flows and screening outcomes on the CIC search split**

| Detektor | B4 | B6 | B9 | Kandidat lolos B4 / B6 / B9 |
|---|---:|---:|---:|---:|
| D1 | 770,39 | 708,30 | 834,38 | 0 / 0 / 0 |
| D2 | 1.800,43 | 1.783,96 | 1.793,98 | 0 / 0 / 0 |
| D3 | 1.882,59 | 1.922,04 | 2.258,02 | 0 / 0 / 0 |
| D4 | 1.489,06 | 1.922,04 | 1.226,43 | 0 / 0 / 0 |

Setiap sel kebijakan merangkum 101 parameter. Dari 1.212 kombinasi nominal, 101 hasil B6 digunakan bersama oleh D3 dan D4. Setiap kandidat melanggar sedikitnya satu kendala pada seluruh 200 ulangan pencarian. Kerugian rata-rata terendah, 708,30 pada D1–B6, masih melampaui batas 650. Pada B9, minimum rata-rata gangguan untuk D1 hingga D4 berturut-turut 3.086,30, 1.365,58, 2.052,79 dan 4.409,83 menit-aliran. Minimum antarukuran dapat terjadi pada ambang berbeda. Penyaringan tetap menggunakan kejadian pelanggaran gabungan per ulangan.

Pemantauan tanpa intervensi menghasilkan kerugian 1.834,74 dengan 200 pelanggaran. Aturan ideal berakses label menghasilkan 183,47 tanpa pelanggaran. Keduanya mencatat nol gangguan dan nol tinjauan. Sebagai acuan teoretis, aturan ideal memperlihatkan bahwa batas dapat dipenuhi dengan informasi sempurna. Tidak ada kandidat B4, B6 atau B9 yang dapat diteruskan ke pemeriksaan dan pengujian akhir. Batas empiris pada kisi ini tidak terdefinisi. Pencarian ini terpisah dari uji panel LLM pada Tabel 9.

## 6. Discussion

### 6.1 Automatic Coverage and Operational Feasibility

Cakupan 96,09% pada skenario gabungan mengukur seberapa sering B9 mengambil keputusan sendiri. Kebijakan tersebut gagal memenuhi kendala pada seluruh ulangan. Karena ambang B9 dipertahankan, hasil ini menunjukkan kegagalan transfer kebijakan terpilih. Penentuan apakah ada kebijakan lain yang layak pada skenario gabungan membutuhkan pencarian tersendiri.

Gambar 2 menunjukkan mengapa penyebab pelanggaran perlu diperiksa sebelum mengubah kapasitas analis. Saat kedatangan melonjak, evaluasi perlu meninjau kemampuan melayani permintaan pada jam sibuk. Pada skenario gabungan, beban puncak selalu berada di bawah batas, sedangkan kerugian dan gangguan selalu melampauinya. Dalam kondisi itu, perubahan aturan tindakan dan dampak kesalahan perlu diuji bersama penambahan analis.

Perubahan skor LLM juga dapat mengubah jumlah kasus yang masuk antrean. Pada panel terpilih, B10 mengurangi waktu tunggu dibandingkan B3. Namun, pembanding yang mengisolasi penambahan skor pada aturan antrean yang sama adalah B9. Dibandingkan B9, B10 justru menambah rata-rata 19,49 tinjauan per panel dan meningkatkan kerugian. Pembedaan pasangan ini penting untuk menilai kontribusi LLM.

Kualitas pemeringkatan dan kesesuaian taktik mengukur dua hal yang berbeda. Sebuah aliran dapat berada di urutan atas karena probabilitas serangan dan kepentingan layanannya tinggi meskipun dugaan taktiknya keliru. Jika pilihan tindakan bergantung pada taktik tersebut, prioritas yang tepat masih dapat menghasilkan tindakan yang merugikan. Perbandingan kebijakan pada Tabel 3 diperlukan untuk menilai konsekuensi itu.

### 6.2 Classification Coverage and Operational Authority

Cakupan klasifikasi sekitar 80% pada Tabel B2 berarti 65.866 aliran tetap menerima prediksi. Pada saat yang sama, 16.466 aliran disisihkan tanpa diketahui berapa banyak insiden unik yang diwakilinya. Tanpa waktu kedatangan, pengelompokan peringatan, dan durasi pemeriksaan, angka tersebut belum dapat diterjemahkan menjadi kebutuhan analis per jam. Demikian pula, satu alarm palsu tidak selalu memicu satu tindakan yang mengganggu layanan. Tabel B4 menunjukkan perubahan biaya akibat variasi bobot dua jenis kesalahan prediksi, sedangkan batas otonomi pada Bagian 3.7 berlaku untuk keputusan yang konsekuensinya telah dihitung.

### 6.3 Failure Analysis

Pada D1, prosedur pemilihan memengaruhi apakah B4 lolos pemeriksaan. Perbandingan B4 dan B9 pada satu ambang saja tidak cukup untuk menilai keluarga kebijakan. Pada CIC, pencarian ulang untuk B4, B6 dan B9 juga tidak memulihkan kelayakan. Kegagalan ini tidak mengesampingkan keluarga lain, pelatihan ulang detektor atau perubahan kapasitas.

D4 memperlihatkan keterbatasan penggunaan ECE sebagai dasar keputusan. Skor konstan dapat mendekati frekuensi serangan agregat tanpa memberikan urutan prioritas. Pada D4, sebanyak 70 aliran dalam interval skor 0,2 hingga kurang dari 0,3 memiliki proporsi serangan 90%. Kelompok kecil ini hanya menyumbang sedikit pada ECE berbobot frekuensi (Gambar 3).

Dalam simulasi, gangguan hanya terjadi ketika sistem membatasi aliran normal. Penurunan presisi dan kenaikan ECE pada pengujian beriringan dengan meningkatnya gangguan. Menambah analis memperpendek antrean, tetapi tidak memperbaiki keputusan otomatis yang keliru karena aturan pengalihan tetap sama.

Pada panel LLM, 191 dari 226 dugaan taktik berbeda dari pemetaan kategori. Data aliran mungkin tidak cukup untuk mengenali tujuan pelaku, konteks aset dapat hilang, pemetaan kategori dapat ambigu, atau model dapat keliru menafsirkan bukti. Angka 191 tidak dapat digunakan sebagai jumlah halusinasi. Pemisahan penyebab memerlukan pemeriksaan bukti per kasus dan opsi abstensi.

### 6.4 Threats to Validity

Panel LLM dipilih menurut label dan skor awal. Sebanyak 286 dari 366 aliran tidak memiliki identitas layanan yang spesifik. Kedua proksi pada E4 dan E5 bergantung pada layanan yang sama. LLM historis juga menerima konteks dan atribusi tambahan. Perbandingan ini mengisolasi penggantian skor dalam rumus, tetapi belum menyamakan seluruh informasi yang diproses kedua model.

Pemisahan acak berdasarkan baris tidak menjamin sesi independen. Semua pengembangan lanjutan menggunakan data yang hasil awalnya sudah diketahui sehingga eksperimen ini bersifat eksploratif. Hanya satu hari CIC yang diuji dan waktu kedatangan dibuat sintetis. Satu aliran dianggap satu keputusan, pada skenario dasar semua aset dianggap setara dan durasi gangguan dijumlahkan meskipun dapat tumpang tindih. Parameter kerugian, batas organisasi, akurasi analis dan durasi pemulihan merupakan asumsi skenario. Dalam Lampiran A, dua puluh ulangan memberi estimasi persentil ekor yang terbatas, terutama ketika P95 gangguan hanya 3,30 menit di bawah batas pada tahap pemilihan. Validasi temporal, pengulangan lintas hari dan pengukuran layanan nyata masih diperlukan.

Hitungan pada peta, pemeriksaan utama dan analisis sensitivitas berasal dari kelompok benih berbeda. Pada data pemeriksaan D1, ambang 0,52 dan 0,55 menghasilkan ukuran agregat yang sama. Pemeriksaan dengan benih baru menggunakan kembali populasi trafik yang sama. Ketergantungan antaraliran, variasi pelatihan dan perbedaan organisasi berada di luar cakupan interval tersebut. Skenario aset awal mengubah rata-rata dan variasi sekaligus. Uji terkontrol pada Bagian 5.6 memisahkan keduanya untuk dua rata-rata dan satu pola variasi. Skenario analis mengubah dua parameter bersamaan. Kegagalan D2 pada CIC juga memerlukan audit semantik protokol, arah paket dan pencatatan durasi sebelum menafsirkan dampak masing-masing fitur. Kami belum memvalidasi dampak tindakan pada layanan nyata, kebenaran seluruh bukti LLM atau stabilitas antarmodel bahasa.

### 6.5 Autonomy Safety Governor

Penelitian berikutnya dapat menguji pengendali yang membatasi intervensi berdasarkan antrean, latensi dan kesehatan layanan yang teramati. Margin berbasis label aktual dalam studi ini hanya tersedia setelah kejadian.

### 6.6 Controlled Operational Validation

Validasi pada layanan terisolasi memerlukan beban berpasangan, pengenal permintaan dan pencatatan waktu tersinkronisasi. Prioritas pengukuran meliputi kondisi dasar, respons sementara, kesalahan intervensi dan pemulihan. Durasi gangguan per layanan perlu menggabungkan interval yang bertumpang tindih.

**Table 16. Planned operational measurements**

| ID | Skenario | Parameter yang akan diperiksa |
|---|---|---|
| CLOUD-01 | Layanan normal | Latensi, ketersediaan dan kegagalan dasar per kelas layanan |
| CLOUD-02 | Respons sementara atas kejadian uji terkendali | Waktu keputusan hingga tindakan dan perubahan dampak residual |
| CLOUD-03 | Pembatasan keliru pada layanan sah | Waktu tidak tersedia serta jumlah permintaan sah yang gagal |
| CLOUD-04 | Antrean dan keterlambatan | Distribusi waktu tunggu dan durasi pemeriksaan saat beban berubah |
| CLOUD-05 | Pembatalan tindakan | Proporsi pemulihan berhasil dan waktu hingga layanan sehat kembali |
| CLOUD-06 | Perbandingan B4, B9 dan B10 | Latensi menyeluruh termasuk inferensi, konsumsi sumber daya dan dampak layanan |

Tabel 16 memuat rancangan pengukuran. Durasi gangguan dan efektivitas respons masih berupa asumsi simulasi.

### 6.7 Evidence Validation and Independent Traffic

Penilaian kontribusi LLM di luar panel memerlukan trafik representatif, akses bukti yang setara bagi kedua pembanding dan pemeriksaan independen atas dukungan tiap klaim. Kalibrasi, pemilihan ambang dan evaluasi perlu menggunakan data terpisah.

Ulangan baru mengubah sampel dan urutan dari kumpulan trafik yang sama. Pemisahan sesi memerlukan pengenal atau jejak kejadian yang sesuai. Uji lintas hari memerlukan setidaknya dua hari CIC tambahan yang dipertahankan sebagai pengujian setelah parameter dibekukan. Kalibrasi D4 menggunakan bagian lain dari hari yang sama sehingga tidak menguji ketahanan temporal.

## 7. Conclusion

Cakupan otomatis yang tinggi dapat disertai hilangnya kelayakan operasional. Pada D1–B9, cakupan naik dari 89,63% menjadi 96,09% ketika tiga kondisi berubah bersamaan. Dalam kelompok pemeriksaan yang sama, jumlah ulangan yang melampaui batas meningkat dari nol menjadi 200.

**RQ1 — Autonomy boundary.** Pada D1, penyaringan berdasarkan batas atas risiko menghasilkan kandidat B4 dengan cakupan pemeriksaan 90,13% dan nol pelanggaran dalam 200 ulangan. Penggunaan proporsi saja menghasilkan cakupan 91,84% dengan sembilan pelanggaran. Angka ini menunjukkan konsekuensi pilihan prosedur pada kandidat yang diuji.

**RQ2 — LLM contribution.** Pada panel terpilih, fusi skor mengurangi gangguan rata-rata sebesar 35,04 menit-aliran untuk B3 terhadap B4 dan 9,73 untuk B10 terhadap B9. Jumlah tinjauan bertambah masing-masing 88 dan 19,49 per panel. Kerugian meningkat 410,62 dan 29,88 unit per 1.000 aliran sebelum biaya inferensi. Hasil pada ambang tetap ini belum mengukur perubahan batas maksimum pada trafik representatif.

**RQ3 — Decision reliability.** Pemisahan dampak serangan dan layanan mengubah pola pengalihan. B11 mengurangi beban puncak saat lonjakan tetapi tetap gagal memenuhi batas. Pemeriksaan nama fitur dan pengenal bukti belum menguji kebenaran rekomendasi.

**RQ4 — Cross-domain robustness.** Pada hari CIC yang diuji, kebijakan dari UNSW kehilangan kelayakan. Kalibrasi target menurunkan kerugian tetapi tidak memulihkan kelayakan. Pencarian ulang tidak menemukan parameter B4, B6 atau B9 yang lolos untuk D1–D4. Generalisasi terhadap hari, jaringan dan keluarga kebijakan lain masih memerlukan validasi terpisah.

## Appendix A. Preliminary Simulation and Cost Sensitivity

### A.1 Marginal Quantile Protocol

Setiap ulangan mengambil 10.000 baris tanpa pengembalian dari satu bagian data. Benih 42 hingga 61 menentukan urutan acak, waktu kedatangan seragam selama 600 menit dan durasi gangguan potensial. Setiap kebijakan menerima rangkaian yang sama. Kami menggunakan empat analis, kemudian mengulang pengujian UNSW dengan dua analis. Batas ilustratif adalah 650 unit kerugian per 1.000 aliran, 500 menit-aliran kumulatif per rangkaian dan 200 permintaan dalam satu jam bergulir. Batas permintaan berlaku terpisah dari jumlah analis. Kami memilih $\tau$ dari 0 sampai 1 dengan langkah 0,05 sebelum mengevaluasi transfer.

Kami melaporkan cakupan otomatis dan aktif, kerugian per 1.000 aliran, beban puncak, menit gangguan dan pelampauan kendala. Untuk perubahan jumlah analis, kami menghitung selisih kerugian pada benih yang sama dan melakukan bootstrap atas 20 pasangan benih sebanyak 10.000 kali dengan benih 42. Interval persentil 95% ini hanya mengukur variasi Monte Carlo bersyarat pada berkas yang tersedia. Baris dapat muncul kembali antarulangan. Inferensi lintas insiden atau hari membutuhkan sampel ulang per kelompok independen.

Untuk menilai kepekaan pemilihan ambang terhadap satu rangkaian simulasi, kami mengeluarkan satu benih secara bergiliran dari data pemilihan dan menjalankan kembali optimasi pada 19 benih tersisa. Kami membandingkan hasilnya dengan ambang yang dipilih dari 20 benih. Semua analisis frekuensi pelanggaran menggunakan kebijakan dari 20 benih tersebut.

Sebagai analisis sensitivitas eksploratif setelah simulasi awal, kami mengulangi pemilihan B4 pada tarif $c\in\{1,2,4,8\}$ unit per menit. Tarif tersebut mewakili setengah, satu, dua dan empat kali tarif dasar. Setiap tarif mengubah ambang tindakan $\theta(c)$ dan biaya gangguan yang terealisasi. Kami mempertahankan empat analis, batas skenario dan rangkaian acak yang sama. Untuk setiap tarif, kami memilih $\tau$ hanya pada data pemilihan. Jika tidak ada kandidat layak, pengujian transfer untuk tarif tersebut dihentikan.

Untuk analisis awal, $Q_{q,v}$ adalah kuantil empiris antarulangan dengan interpolasi linear pada posisi $1+(n-1)q$, $q=0{,}95$. Himpunan kandidat awal menggunakan persentil setiap kendala secara terpisah.

$$
\mathcal F_m(v;b)=\{\pi\in\Pi_m:\ \forall k\in\{L,D,H\},\ Q_{q,v}(k(\pi))\le b_k\}.
$$

Pemaksimum cakupan mengikuti aturan pemecah seri Bagian 3.7. Tiga persentil marginal tidak memberikan jaminan bersama.

**Algorithm A1. Initial selection by marginal quantiles and frozen-policy evaluation**

~~~text
Masukan  Πm, data pemilihan v, data uji t, benih S, batas b, kuantil q
         tarif c, jumlah analis, detektor dan kalibrator terlatih
Keluaran kebijakan terpilih, batas pada v, hasil uji dan pelampauan

Evaluasi(π, d)
    Untuk setiap s dalam S
        Bentuk rangkaian dari d dengan benih s yang sama untuk semua kandidat
        Hitung probabilitas terkalibrasi dan ketidakpastian tiap aliran
        Inisialisasi waktu bebas setiap analis pada menit nol
        Untuk setiap aliran menurut waktu kedatangan
            Tentukan tindakan dari π tanpa melihat label atau durasi aktual
            Untuk B4, dahulukan tinjauan bila u > τ
            Jika B4 tidak mengalihkan, pilih tindakan aktif bila p > θ(c)
            Jika dirujuk, jadwalkan kasus pada analis pertama yang tersedia
            Hitung kerugian dari tindakan dan hasil simulasi menurut Bagian 3.6
        Sertakan semua tinjauan yang selesai setelah periode kedatangan
        Catat C, CA, L, D, H untuk rangkaian tersebut
    Kembalikan rata-rata C, CA, L, kuantil q dari L, D, H dan frekuensi J

Untuk setiap π dalam Πm
    Hitung Evaluasi(π, v)
    Simpan π bila ketiga kuantil tidak melampaui batas masing-masing
Jika tidak ada kandidat tersimpan
    Kembalikan status tidak layak dan AB tidak terdefinisi untuk keluarga ini
Pilih π teratas menurut C rata-rata menurun, L rata-rata menaik, lalu τ menaik
Tetapkan AB sebesar C rata-rata kandidat terpilih pada v
Bekukan model, kalibrator dan kebijakan terpilih
Hitung Evaluasi(π terpilih, t) dan pelampauan setiap kendala
Kembalikan π terpilih, AB, hasil uji dan pelampauan
~~~

Untuk hari atau domain tujuan $t$, besar pelampauan tiap kendala dihitung dalam satuan aslinya.

$$
V_{m,k}(t)=\max\{0,Q_{q,t}(k(\hat\pi_m))-b_k\},\qquad k\in\{L,D,H\}.
$$

Di sini $b_k$ adalah batas untuk ukuran $k$. Kami melaporkan perubahan cakupan $\bar C_t(\hat\pi_m)-\bar C_v(\hat\pi_m)$ bersama ketiga pelampauan tersebut. Sebuah kebijakan mempertahankan kelayakan hanya jika semua pelampauan bernilai nol. Cakupan teramati pada domain tujuan mengukur kinerja kebijakan yang dibekukan. Penaksiran ulang cakupan maksimum pada domain tujuan memerlukan data validasi baru dan akan dipisahkan dari pengujian transfer.

### A.2 Initial Results

![Kurva cakupan, kerugian, gangguan dan tinjauan terhadap ambang ketidakpastian](figure12/l12_06_boundary.png)

**Figure A1. B4 policy selection on UNSW-NB15.** Garis menunjukkan rata-rata 20 ulangan. Pita menunjukkan persentil ke-5 hingga ke-95, garis putus-putus menunjukkan batas dan lingkaran hijau menandai kandidat yang memenuhi seluruh kendala.

**Table A1. Simulated coverage and constraint checks**

| Kondisi | C (%) | CA (%) | L rata-rata | P95 L | P95 D | P95 H | Kendala yang dilampaui P95 |
|---|---:|---:|---:|---:|---:|---:|---|
| B0 pemilihan | 100,00 | 74,20 | 510,50 | 517,43 | 773,80 | 0 | D |
| B1 pemilihan | 100,00 | 74,89 | 504,03 | 510,42 | 812,00 | 0 | D |
| B8 pemilihan | 0,00 | 0,00 | 3.479,94 | 3.502,05 | 0 | 1.105,15 | L, H |
| B4/B5 pemilihan | 91,79 | 66,68 | 459,69 | 466,90 | 496,70 | 113,10 | Tidak ada |
| B4/B5 uji UNSW | 88,39 | 64,36 | 604,25 | 613,12 | 1.539,50 | 149,30 | D |
| B4/B5 uji UNSW, dua analis | 88,39 | 64,36 | 644,04 | 679,66 | 1.539,50 | 149,30 | L, D |
| B4/B5 uji CIC | 83,29 | 55,87 | 824,46 | 837,88 | 3.041,80 | 206,15 | L, D, H |

Untuk RQ1, B4 dan B5 mencapai batas empiris yang sama pada $\tau=0{,}55$. Pada ambang berikutnya, 0,60, cakupan B4 naik menjadi 95,56% tetapi P95 gangguan mencapai 611,30 menit. Untuk RQ3, pengurangan jumlah analis dari empat menjadi dua pada uji UNSW meningkatkan waktu tunggu rata-rata dari 0,04 menjadi 4,96 menit per kasus tinjauan dan menambah kerugian 39,79 unit per 1.000 aliran (interval bootstrap Monte Carlo 95% sebesar 31,82 hingga 48,50).

Untuk RQ4, P95 gangguan pada pengujian UNSW melampaui batas sebesar 1.039,50 menit-aliran. Pada CIC, pelampauan mencapai 187,88 unit kerugian, 2.541,80 menit-aliran dan 6,15 permintaan pada persentil yang diinterpolasi. Kebijakan yang dibekukan kehilangan kelayakan pada kedua pengujian.

Sebagai pemeriksaan sensitivitas, kami mengulangi pemilihan B4 dengan mengeluarkan satu benih secara bergiliran. Seluruh 20 pemilihan menghasilkan $\tau=0{,}55$. Pada data pemilihan lengkap, satu dari 20 ulangan melampaui batas gangguan dengan 510 menit-aliran ($J_v=5\%$). Pada uji UNSW dan CIC, seluruh ulangan melampaui batas gangguan ($J_t=100\%$). Pada CIC, kerugian juga melampaui batas dalam 20 ulangan dan permintaan tinjauan dalam lima ulangan. Dengan dua analis pada uji UNSW, enam dari 20 ulangan melampaui batas kerugian, dibandingkan dengan nol ketika tersedia empat analis.

Ambang B4 stabil ketika satu ulangan dikeluarkan, tetapi kelayakannya berubah pada data uji. P95 gangguan pada tahap pemilihan berada 3,30 menit di bawah batas. Dengan 20 ulangan, kuantil ini berada di antara pengamatan ke-19 dan ke-20. Satu kejadian pelampauan masih mungkin terjadi. Organisasi yang mensyaratkan tidak ada pelampauan dalam seluruh rangkaian pengujian perlu mengevaluasi maksimum gangguan secara eksplisit. Kebijakan terpilih akan gagal pada kriteria tersebut bahkan di tahap pemilihan.

Pada $\tau=0{,}55$, B4 dan B5 mengalihkan semua kasus dengan $0{,}225<p_i<0{,}775$. Ambang biaya B4 sekitar 0,328 dan ambang B5 sebesar 0,5 berada di dalam interval tersebut. Kedua aturan akhirnya memilih tindakan otomatis yang sama. Kesamaan hasil ini membatasi bukti manfaat pemilihan berbasis biaya.

Pada audit awal dengan ambang lama 0,55 dan 200 benih tambahan (1000–1199), B4 melanggar setidaknya satu batas dalam 8 ulangan. Estimasi titik 4% memiliki batas atas 7,10%. Kami kemudian menjalankan pencarian baru dengan kisi lebih rapat dan memisahkan benih pemeriksaan dari pencarian.

### A.3 Sensitivity to Service Disruption Cost

Dengan empat analis, tiga tarif pertama menghasilkan $\tau=0{,}55$ dan batas empiris 91,79% pada data pemilihan. P95 kerugian per 1.000 aliran meningkat dari 416,54 pada tarif 1 menjadi 466,90 pada tarif 2 dan 566,24 pada tarif 4. P95 gangguan tetap 496,70 menit dan P95 beban puncak tetap 113,10 permintaan. Pada ketiga tarif, kebijakan terpilih melampaui batas gangguan pada kedua pengujian.

Pada tarif 8, tidak ada kandidat B4 yang layak. Untuk $\tau\le0{,}40$, P95 permintaan sedikitnya 200,15, melampaui batas 200. Untuk $\tau\ge0{,}45$, P95 kerugian sedikitnya 693,94, melampaui batas 650. Karena itu, batas otonomi pada tarif 8 tidak terdefinisi dalam kisi yang diuji. Selisih 0,15 permintaan pada kandidat terdekat menunjukkan bahwa kesimpulan ini peka terhadap batas beban dan interpolasi kuantil.

Pada tarif dasar, rata-rata biaya gangguan per 1.000 aliran naik dari 93,74 pada tahap pemilihan menjadi 298,19 pada uji UNSW dan 593,73 pada uji CIC. Sebaliknya, komponen kerugian ancaman turun dari 357,74 menjadi 294,45 dan 214,02. Kenaikan total kerugian dalam simulasi terutama berasal dari pembatasan aliran sah.

## Appendix B. Ranking and Classification Analyses

### B.1 Ranking Performance

Skor heuristik historis menggunakan $R_i=100(0{,}5q_i+0{,}3s_i+0{,}2c_i)$, dengan $q_i$ rata-rata skor XGBoost dan LLM, $s_i$ keparahan taktik dugaan, dan $c_i$ proksi kepentingan layanan. Bobot ini hanya digunakan untuk pembanding pemeringkatan.

Untuk panel terpisah, NDCG@K menggunakan perolehan $2^r-1$ dengan relevansi $r$ sebesar 0 untuk normal, 1 untuk Reconnaissance dan Analysis, 2 untuk DoS, Fuzzers dan Generic, 3 untuk Exploits dan Shellcode, serta 4 untuk Backdoor dan Worms. Kami merata-ratakan perolehan pada skor seri. Precision@K menghitung proporsi serangan. Pada E2, E4 dan E5, proksi keparahan adalah rata-rata $r/4$ di antara serangan per jenis layanan dari berkas pengembangan UNSW. Jika layanan tidak ditemukan, kami menggunakan rata-rata semua serangan pengembangan. Proksi kepentingan bernilai 0,90 untuk DNS dan HTTP, 0,85 untuk SMTP, 0,80 untuk FTP dan 0,45 untuk layanan tanpa identitas. Label panel hanya digunakan untuk penyusunan sampel dan evaluasi.

**Table B1. Ranking ablation on 366 selected flows**

| Skor | NDCG@5 | @10 | @20 | @50 | Precision@50 |
|---|---:|---:|---:|---:|---:|
| E1 XGBoost | 0,2000 | 0,2090 | 0,2524 | 0,4355 | 1,00 |
| E2 E1 + keparahan | 0,4096 | 0,4641 | 0,6046 | 0,6280 | 1,00 |
| E3 E1 + kepentingan | 0,2000 | 0,2000 | 0,2716 | 0,4797 | 0,98 |
| E4 E1 + keduanya | 0,3746 | 0,4994 | 0,6263 | 0,5613 | 0,98 |
| E5 E4 dengan skor fusi | 0,3746 | 0,4994 | 0,6263 | 0,5693 | 1,00 |
| Heuristik historis dengan taktik LLM | 0,5575 | 0,6162 | 0,6759 | 0,5941 | 1,00 |

Setiap komponen yang disertakan mempertahankan bobot pada rumus skor heuristik di atas. E5 mengganti skor XGBoost pada E4 dengan rata-rata skor XGBoost dan LLM. Selisih NDCG E5 terhadap E4 adalah nol hingga K=20 dan +0,0080 pada K=50. E2 mencapai NDCG@50 tertinggi. Precision@5, @10 dan @20 seluruh metode bernilai 1,00. Perataan skor seri mengubah NDCG@20 E1 dari 0,2516 menjadi 0,2524. Heuristik historis juga mengubah sumber keparahan, sehingga perbedaannya terhadap E1 tidak mengisolasi manfaat skor LLM.

### B.2 Agreement with the Reference Tactic Mapping

Dugaan taktik sesuai dengan pemetaan acuan pada 35 dari 226 aliran serangan (15,49%). Pemetaan ini menggunakan kategori serangan sebagai acuan. Kesesuaian dengan kategori belum menunjukkan bahwa taktik pada setiap aliran telah diverifikasi melalui pengamatan langsung.

### B.3 Selective Error and Review Workload

Kami mengurutkan kasus menurut jarak absolut skor dari ambang 0,5. Jarak ini merupakan pendekatan ketidakpastian yang belum dikalibrasi. Kami menyisihkan kasus dengan jarak terkecil menurut kuota 0%, 5%, 10%, 20%, 30%, dan 50%, dibulatkan ke bilangan bulat terdekat. Indeks baris menjadi pemecah seri. Tingkat kesalahan selektif adalah jumlah alarm palsu (FP) dan serangan terlewat (FN) dibagi jumlah kasus yang tersisa. Hasil tinjauan manusia belum tersedia sehingga kami tidak mengasumsikan bahwa kasus yang disisihkan dapat diselesaikan dengan benar.

Pada panel 366 aliran, kami menggunakan dua cara seleksi. Pertama, skor XGBoost menentukan kasus yang disisihkan bagi kedua metode agar prediksinya dibandingkan pada kasus identik. Kedua, skor fusi menentukan sendiri kasus yang disisihkan. Perbandingan kedua mengukur pengaruh perubahan seleksi pada kuota yang sama. Seluruh kuota bersifat eksploratif dan ditentukan berdasarkan urutan skor pada panel evaluasi. Prosedur ini belum menghasilkan ambang untuk penggunaan prospektif.

**Table B2. XGBoost classification errors by review workload on the full evaluation set**

| Dialihkan | Tersisa | FP | FN | Kesalahan pada kasus tersisa |
|---:|---:|---:|---:|---:|
| 0 | 82.332 | 9.420 | 644 | 12,22% |
| 4.117 | 78.215 | 7.745 | 411 | 10,43% |
| 8.233 | 74.099 | 6.157 | 212 | 8,60% |
| 16.466 | 65.866 | 2.307 | 24 | 3,54% |
| 24.700 | 57.632 | 38 | 0 | 0,07% |
| 41.166 | 41.166 | 0 | 0 | 0,00% |

Pada kuota 20%, 24 serangan masih terlewat di antara kasus yang dipertahankan. Pada kuota 50%, semua prediksi yang tersisa sesuai dengan label acuan, tetapi separuh aliran belum diputuskan. Terdapat skor seri pada batas 50%. Hasil ini bergantung pada distribusi skor dalam satu pembagian data dan belum mempertimbangkan antrean analis.

### B.4 Paired Error Analysis and Cost Sensitivity

**Table B3. Prediction and selection effects on the 366-flow panel**

| Skor seleksi | Prediksi | Dialihkan | Tersisa | FP | FN | Kesalahan |
|---|---|---:|---:|---:|---:|---:|
| Tanpa seleksi | XGBoost | 0 | 366 | 86 | 3 | 24,32% |
| Tanpa seleksi | Fusi | 0 | 366 | 57 | 21 | 21,31% |
| XGBoost | XGBoost | 73 | 293 | 52 | 0 | 17,75% |
| XGBoost | Fusi | 73 | 293 | 51 | 1 | 17,75% |
| Fusi | Fusi | 73 | 293 | 32 | 10 | 14,33% |

Tanpa pengalihan, fusi menghasilkan 29 alarm palsu lebih sedikit dan 18 serangan terlewat lebih banyak. Jika biaya satu FP adalah satu unit dan biaya satu FN adalah $r$ unit, selisih biaya fusi terhadap XGBoost adalah $18r-29$. Titik impas pada panel ini adalah $r=29/18$. Sebagai ilustrasi, jika $r=5$, fusi menambah 61 unit biaya meskipun jumlah kesalahan berkurang. Perhitungan ini mengabaikan biaya inferensi, tinjauan, dan dampak tindakan terhadap layanan.

Ketika XGBoost menentukan 73 kasus yang dialihkan, kedua metode menghasilkan 52 kesalahan pada 293 kasus yang sama. Penggunaan skor fusi untuk seleksi mengubah komposisi kasus yang tersisa. Penurunan menjadi 42 kesalahan pada baris terakhir tidak dapat diatribusikan pada perbaikan klasifikasi atas kasus yang sama.

### B.5 Paired Uncertainty Estimates

Pada 366 aliran tanpa pengalihan, kami membandingkan prediksi XGBoost dan fusi pada indeks aliran yang sama. Dengan biaya satu alarm palsu (FP) sebesar satu unit dan biaya satu serangan terlewat (FN) sebesar $r$ unit, ukuran analisis adalah selisih total biaya kesalahan fusi terhadap XGBoost. Nilai positif menunjukkan biaya fusi lebih tinggi.

Kami mengambil 10.000 sampel ulang berpasangan dengan pengembalian menggunakan benih 42. Ukuran setiap strata dipertahankan sesuai desain pengambilan sampel, yaitu dua kelas pada kelompok ambigu, satu kelompok normal berkeyakinan tinggi, dan sembilan kategori serangan berkeyakinan tinggi. Persentil 2,5 dan 97,5 memberikan interval eksploratif 95% untuk setiap rasio biaya. Interval ini bersyarat pada komposisi panel dan mengasumsikan aliran independen dalam strata. Pengambilan sampel ulang tidak mencakup variasi pelatihan, pengulangan inferensi, atau korelasi dalam sesi.

Dari 140 aliran normal, fusi memperbaiki 29 alarm palsu tanpa menambah alarm palsu baru. Dari 226 serangan, 18 yang dikenali XGBoost menjadi terlewat dan tidak ada serangan terlewat yang diperbaiki. Pada 319 aliran lainnya, status benar atau salah tetap sama.

**Table B4. Paired differences in total classification cost on 366 selected flows**

| Biaya FN relatif terhadap FP | XGBoost | Fusi | Selisih fusi − XGBoost | Interval bootstrap 95% |
|---:|---:|---:|---:|---:|
| 1 | 89 | 78 | −11 | −23 hingga 0 |
| 2 | 92 | 99 | +7 | −10 hingga 25 |
| 5 | 101 | 162 | +61 | 23 hingga 101 |
| 10 | 116 | 267 | +151 | 77,98 hingga 230,02 |

Pada biaya yang sama, selisih tingkat kesalahan adalah −3,01 poin persentase dengan interval −6,28 hingga 0,00. Pada rasio biaya 2, interval selisih biaya mencakup nilai negatif dan positif. Untuk rasio 5 dan 10, seluruh interval berada di atas nol. Keempat skenario menggunakan pasangan prediksi yang sama. Angka ini mengukur biaya salah klasifikasi pada panel terpilih dan belum mencakup kerugian layanan.

## References

<a id="ref-1"></a>[1] L. Yang et al., “[True Attacks, Attack Attempts, or Benign Triggers? An Empirical Measurement of Network Alerts in a Security Operations Center](https://www.usenix.org/conference/usenixsecurity24/presentation/yang-limin),” in *33rd USENIX Security Symposium*, 2024, pp. 1525–1542.

<a id="ref-2"></a>[2] W. Lee, W. Fan, M. Miller, S. J. Stolfo, and E. Zadok, “[Toward cost-sensitive modeling for intrusion detection and response](https://doi.org/10.3233/JCS-2002-101-202),” *Journal of Computer Security*, vol. 10, nos. 1–2, pp. 5–22, 2002.

<a id="ref-3"></a>[3] H. Mozannar and D. Sontag, “[Consistent Estimators for Learning to Defer to an Expert](https://proceedings.mlr.press/v119/mozannar20b.html),” in *37th International Conference on Machine Learning*, PMLR, vol. 119, 2020, pp. 7076–7087.

<a id="ref-4"></a>[4] N. Ziems, G. Liu, J. Flanagan, and M. Jiang, “[Explaining Tree Model Decisions in Natural Language for Network Intrusion Detection](https://arxiv.org/abs/2310.19658),” arXiv:2310.19658, 2023, preprint.

<a id="ref-5"></a>[5] B. Karunanayake, I. Khalil, X. Yi, and K.-Y. Lam, “[Toward LLM-Driven Adaptive Policy Orchestration for Host-Based Intrusion Detection Systems in IoT Environments](https://doi.org/10.1109/MNET.2025.3579532),” *IEEE Network*, vol. 39, no. 5, pp. 66–73, 2025.

<a id="ref-6"></a>[6] T. Alsubait, “[A Large Language Model-Driven Autonomous Framework for Intelligent Cyber Threat Detection and Response](https://doi.org/10.32604/cmc.2026.083550),” *Computers, Materials & Continua*, vol. 89, no. 1, art. 34, 2026.

<a id="ref-7"></a>[7] J. Kang, J.-H. Yun, and H. Choi, “[SecODD: Adapting the Operational Design Domain from Driving Autonomy to Autonomous Cyber Defense](https://arxiv.org/abs/2610.24741),” arXiv:2610.24741, 2026, preprint.

<a id="ref-8"></a>[8] M. Bartock, J. Cichonski, M. Souppaya, M. Smith, G. Witte, and K. Scarfone, “[Guide for Cybersecurity Event Recovery](https://csrc.nist.gov/pubs/sp/800/184/final),” National Institute of Standards and Technology, NIST SP 800-184, 2016.

<a id="ref-9"></a>[9] Stakhanova, Basu, Wong, “[A Cost-Sensitive Model for Preemptive Intrusion Response Systems](https://doi.org/10.1109/aina.2007.9),” *21st International Conference on Advanced Networking and Applications (AINA '07)*, 2007.

<a id="ref-10"></a>[10] Stakhanova et al., “[Towards cost-sensitive assessment of intrusion response selection](https://doi.org/10.3233/jcs-2011-0436),” *Journal of Computer Security*, 2012.

<a id="ref-11"></a>[11] Shameli-Sendi, Cheriet, Hamou-Lhadj, “[Taxonomy of intrusion risk assessment and response system](https://doi.org/10.1016/j.cose.2014.04.009),” *Computers & Security*, 2014.

<a id="ref-12"></a>[12] Kheir et al., “[A Service Dependency Model for Cost-Sensitive Intrusion Response](https://doi.org/10.1007/978-3-642-15497-3_38),” *Lecture Notes in Computer Science*, 2010.

<a id="ref-13"></a>[13] Kheir et al., “[Ex-SDF: An Extended Service Dependency Framework for Intrusion Impact Assessment](https://doi.org/10.1007/978-3-642-15257-3_14),” *IFIP Advances in Information and Communication Technology*, 2010.

<a id="ref-14"></a>[14] Hughes, McLaughlin, Sezer, “[Dynamic Countermeasure Knowledge for Intrusion Response Systems](https://doi.org/10.1109/issc49989.2020.9180198),” *2020 31st Irish Signals and Systems Conference (ISSC)*, 2020.

<a id="ref-15"></a>[15] Mateos et al., “[Definition of response metrics for an ontology-based Automated Intrusion Response Systems](https://doi.org/10.1016/j.compeleceng.2012.06.001),” *Computers & Electrical Engineering*, 2012.

<a id="ref-16"></a>[16] Strasburg, Wong, “[A Pragmatic Approach to Intrusion Response Metrics](https://doi.org/10.4018/978-1-4666-0978-5.ch001),” *Advances in Information Security, Privacy, and Ethics (book chapter)*, 2012.

<a id="ref-17"></a>[17] Marchioro, Saroui, Olivereau, “[Network Intrusion Response Systems: Towards Standardized Evaluation of Intrusion Response](https://doi.org/10.1007/978-3-032-16092-8_7),” *Lecture Notes in Computer Science*, 2026.

<a id="ref-18"></a>[18] Linkov et al., “[Resilience metrics for cyber systems](https://doi.org/10.1007/s10669-013-9485-y),” *Environment Systems and Decisions*, 2013.

<a id="ref-19"></a>[19] B. A. Alahmadi, L. Axon, and I. Martinovic, “[99% False Positives: A Qualitative Study of SOC Analysts’ Perspectives on Security Alarms](https://www.usenix.org/conference/usenixsecurity22/presentation/alahmadi),” *USENIX Security*, 2022.

<a id="ref-20"></a>[20] Jalalvand et al., “[Alert Prioritisation in Security Operations Centres: A Systematic Survey on Criteria and Methods](https://doi.org/10.1145/3695462),” *ACM Computing Surveys*, 2024.

<a id="ref-21"></a>[21] Julisch, “[Clustering intrusion detection alarms to support root cause analysis](https://doi.org/10.1145/950191.950192),” *ACM Transactions on Information and System Security*, 2003.

<a id="ref-22"></a>[22] Valdes, Skinner, “[Probabilistic Alert Correlation](https://doi.org/10.1007/3-540-45474-8_4),” *Lecture Notes in Computer Science*, 2001.

<a id="ref-23"></a>[23] Bierma, Doak, Hudson, “[Learning to rank for alert triage](https://doi.org/10.1109/ths.2016.7568907),” *2016 IEEE Symposium on Technologies for Homeland Security (HST)*, 2016.

<a id="ref-24"></a>[24] Hassan et al., “[NoDoze: Combatting Threat Alert Fatigue with Automated Provenance Triage](https://doi.org/10.14722/ndss.2019.23349),” *Proceedings 2019 Network and Distributed System Security Symposium*, 2019.

<a id="ref-25"></a>[25] van Ede et al., “[DEEPCASE: Semi-Supervised Contextual Analysis of Security Events](https://doi.org/10.1109/sp46214.2022.9833671),” *2022 IEEE Symposium on Security and Privacy (SP)*, 2022.

<a id="ref-26"></a>[26] Wang et al., “[Combating alert fatigue with AlertPro: Context-aware alert prioritization using reinforcement learning for multi-step attack detection](https://doi.org/10.1016/j.cose.2023.103583),” *Computers & Security*, 2024.

<a id="ref-27"></a>[27] Niculescu-Mizil, Caruana, “[Predicting good probabilities with supervised learning](https://doi.org/10.1145/1102351.1102430),” *Proceedings of the 22nd international conference on Machine learning  - ICML '05*, 2005.

<a id="ref-28"></a>[28] Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). [On Calibration of Modern Neural Networks](https://proceedings.mlr.press/v70/guo17a.html). ICML.

<a id="ref-29"></a>[29] Kull, M., Silva Filho, T., & Flach, P. (2017). [Beta calibration: a well-founded and easily implemented improvement on logistic calibration for binary classifiers](https://proceedings.mlr.press/v54/kull17a.html). AISTATS.

<a id="ref-30"></a>[30] Silva Filho et al., “[Classifier calibration: a survey on how to assess and improve predicted class probabilities](https://doi.org/10.1007/s10994-023-06336-7),” *Machine Learning*, 2023.

<a id="ref-31"></a>[31] Talpini, Sartori, Savi, “[Enhancing trustworthiness in ML-based network intrusion detection with uncertainty quantification](https://doi.org/10.1007/s40860-024-00238-8),” *Journal of Reliable Intelligent Environments*, 2024.

<a id="ref-32"></a>[32] Arepalli et al., “[Conformal prediction for network intrusion triage and analysis of unseen attack families](https://doi.org/10.1007/s44564-026-00033-y),” *Discover Informatics*, 2026.

<a id="ref-33"></a>[33] Y. Gal and Z. Ghahramani, “[Dropout as a Bayesian Approximation: Representing Model Uncertainty in Deep Learning](https://proceedings.mlr.press/v48/gal16.html),” *ICML*, 2016.

<a id="ref-34"></a>[34] B. Lakshminarayanan, A. Pritzel, and C. Blundell, “[Simple and Scalable Predictive Uncertainty Estimation using Deep Ensembles](https://proceedings.neurips.cc/paper_files/paper/2017/hash/9ef2ed4b7fd2c810847ffa5fa85bce38-Abstract.html),” *NeurIPS*, 2017.

<a id="ref-35"></a>[35] S. Rabanser, S. Günnemann, and Z. C. Lipton, “[Failing Loudly: An Empirical Study of Methods for Detecting Dataset Shift](https://proceedings.neurips.cc/paper_files/paper/2019/hash/846c260d715e5b854ffad5f70a516c88-Abstract.html),” *NeurIPS*, 2019.

<a id="ref-36"></a>[36] Y. Geifman and R. El-Yaniv, “[Selective Classification for Deep Neural Networks](https://proceedings.neurips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html),” *NeurIPS*, 2017.

<a id="ref-37"></a>[37] Geifman, Y., & El-Yaniv, R. (2019). [SelectiveNet: A Deep Neural Network with an Integrated Reject Option](https://proceedings.mlr.press/v97/geifman19a.html). ICML.

<a id="ref-38"></a>[38] Y. Ovadia et al., “[Can You Trust Your Model's Uncertainty? Evaluating Predictive Uncertainty Under Dataset Shift](https://proceedings.neurips.cc/paper_files/paper/2019/hash/8558cb408c1d76621371888657d2eb1d-Abstract.html),” *NeurIPS*, 2019.

<a id="ref-39"></a>[39] Liang, H., Peng, L., & Sun, J. (2024). [Selective Classification Under Distribution Shifts](https://openreview.net/forum?id=dmxMGW6J7N). Transactions on Machine Learning Research.

<a id="ref-40"></a>[40] M.-A. Charusaie et al., “[Sample Efficient Learning of Predictors that Complement Humans](https://proceedings.mlr.press/v162/charusaie22a.html),” *ICML*, 2022.

<a id="ref-41"></a>[41] Breiman, “[Random Forests](https://doi.org/10.1023/a:1010933404324),” *Machine Learning*, 2001.

<a id="ref-42"></a>[42] Chen, Guestrin, “[XGBoost: A Scalable Tree Boosting System](https://doi.org/10.1145/2939672.2939785),” *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, 2016.

<a id="ref-43"></a>[43] S. Lundberg and S.-I. Lee, “[A Unified Approach to Interpreting Model Predictions](https://proceedings.neurips.cc/paper_files/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html),” *NeurIPS*, 2017.

<a id="ref-44"></a>[44] Lundberg et al., “[From local explanations to global understanding with explainable AI for trees](https://doi.org/10.1038/s42256-019-0138-9),” *Nature Machine Intelligence*, 2020.

<a id="ref-45"></a>[45] Khediri et al., “[Enhancing Machine Learning Model Interpretability in Intrusion Detection Systems through SHAP Explanations and LLM-Generated Descriptions](https://doi.org/10.1109/pais62114.2024.10541168),” *2024 6th International Conference on Pattern Analysis and Intelligent Systems (PAIS)*, 2024.

<a id="ref-46"></a>[46] Daniel et al., “[Labeling NIDS Rules with MITRE ATT&CK Techniques Using ChatGPT](https://doi.org/10.1007/978-3-031-54129-2_5),” *Lecture Notes in Computer Science*, 2024.

<a id="ref-47"></a>[47] Lewis, P., et al. (2020). [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401). NeurIPS.

<a id="ref-48"></a>[48] Mougan, C., et al. (2025). [Explanation Shift: How Did the Distribution Shift Impact the Model?](https://mlanthology.org/tmlr/2025/mougan2025tmlr-explanation/). TMLR.

<a id="ref-49"></a>[49] Foley et al., “[Autonomous Network Defence using Reinforcement Learning](https://doi.org/10.1145/3488932.3527286),” *Proceedings of the 2022 ACM on Asia Conference on Computer and Communications Security*, 2022.

<a id="ref-50"></a>[50] Symes Thompson et al., “[Entity-based Reinforcement Learning for Autonomous Cyber Defence](https://doi.org/10.1145/3689933.3690835),” *Proceedings of the Workshop on Autonomous Cybersecurity*, 2023.

<a id="ref-51"></a>[51] Morris, Procter, Wallbank, “[Evaluating Reinforcement Learning Agents for Autonomous Cyber Defence](https://doi.org/10.1002/ail2.125),” *Applied AI Letters*, 2025.

<a id="ref-52"></a>[52] Sommer, Paxson, “[Outside the Closed World: On Using Machine Learning for Network Intrusion Detection](https://doi.org/10.1109/sp.2010.25),” *2010 IEEE Symposium on Security and Privacy*, 2010.

<a id="ref-53"></a>[53] Cantone, Marrocco, Bria, “[Machine Learning in Network Intrusion Detection: A Cross-Dataset Generalization Study](https://doi.org/10.1109/access.2024.3472907),” *IEEE Access*, 2024.

<a id="ref-54"></a>[54] Moustafa, Slay, “[UNSW-NB15: a comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set)](https://doi.org/10.1109/milcis.2015.7348942),” *2015 Military Communications and Information Systems Conference (MilCIS)*, 2015.

<a id="ref-55"></a>[55] Liu et al., “[Error Prevalence in NIDS datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018](https://doi.org/10.1109/cns56114.2022.9947235),” *2022 IEEE Conference on Communications and Network Security (CNS)*, 2022.

<a id="ref-56"></a>[56] Engelen, Rimmer, Joosen, “[Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study](https://doi.org/10.1109/spw53761.2021.00009),” *2021 IEEE Security and Privacy Workshops (SPW)*, 2021.

<a id="ref-57"></a>[57] Landauer et al., “[Maintainable Log Datasets for Evaluation of Intrusion Detection Systems](https://doi.org/10.1109/tdsc.2022.3201582),” *IEEE Transactions on Dependable and Secure Computing*, 2023.

<a id="ref-58"></a>[58] Landauer, Skopik, Wurzenberger, “[Introducing a New Alert Data Set for Multi-Step Attack Analysis](https://doi.org/10.1145/3675741.3675748),” *Proceedings of the 17th Cyber Security Experimentation and Test Workshop*, 2024.

<a id="ref-59"></a>[59] Saito, Rehmsmeier, “[The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets](https://doi.org/10.1371/journal.pone.0118432),” *PLOS ONE*, 2015.

<a id="ref-60"></a>[60] A H et al., “[Adaptive memory replay for network intrusion detection: Tackling data drift and catastrophic forgetting](https://doi.org/10.1016/j.comnet.2025.111712),” *Computer Networks*, 2025.

<a id="ref-61"></a>[61] Delgado et al., “[Continual learning for adaptive IoT network intrusion detection via domain-incremental learning methods](https://doi.org/10.1016/j.asoc.2026.116022),” *Applied Soft Computing*, 2026.

<a id="ref-62"></a>[62] T. Pelayo-Benedet, R. J. Rodríguez, and C. H. Gañán, “[The machines are watching: Exploring the potential of Large Language Models for detecting Algorithmically Generated Domains](https://doi.org/10.1016/j.jisa.2025.104176),” *Journal of Information Security and Applications*, vol. 93, art. 104176, 2025.

<a id="ref-63"></a>[63] L. Mehavilla, M. Rodríguez, J. García, and Á. Alesanco, “[Evaluating large language models effectiveness for flow-based intrusion detection: a comparative study with ML and DL baselines](https://doi.org/10.1007/s10462-025-11432-2),” *Artificial Intelligence Review*, vol. 59, art. 50, 2026.

<a id="ref-64"></a>[64] M. Rieger, A. Shah, A. Alam, and M. J. Hossain, “[Possibilities and limitations of using large language models (LLMs) for alert classification and prioritisation in security operations centers (SOCs)](https://doi.org/10.1016/j.eswa.2026.133194),” *Expert Systems with Applications*, vol. 331, part C, art. 133194, 2026.

<a id="ref-65"></a>[65] G. Jones, D. Kasimatis, N. Pitropakis, R. Macfarlane, and W. J. Buchanan, “[Analysing the role of LLMs in cybersecurity incident management](https://doi.org/10.1007/s10207-025-01144-7),” *International Journal of Information Security*, vol. 24, art. 228, 2025.

<a id="ref-66"></a>[66] E. M. Maseno, Y. Sun, and Z. Wang, “[Augmenting Suricata alerts with large language models for SOC decision support: an empirical evaluation of performance, reliability, and robustness](https://doi.org/10.1016/j.ipm.2026.105394),” *Information Processing & Management*, vol. 64, no. 3, art. 105394, Mar. 2027.

<a id="ref-67"></a>[67] J. Luedtke and S. Ahmed, “[A Sample Approximation Approach for Optimization with Probabilistic Constraints](https://www.isye.gatech.edu/~sahmed/saa_chance.pdf),” *SIAM Journal on Optimization*, vol. 19, pp. 674–699, 2008.

<a id="ref-68"></a>[68] C. J. Clopper and E. S. Pearson, “[The Use of Confidence or Fiducial Limits Illustrated in the Case of the Binomial](https://doi.org/10.1093/biomet/26.4.404),” *Biometrika*, vol. 26, no. 4, pp. 404–413, 1934.

<a id="ref-69"></a>[69] S. Bates, A. Angelopoulos, L. Lei, J. Malik, and M. I. Jordan, “[Distribution-Free, Risk-Controlling Prediction Sets](https://arxiv.org/abs/2101.02703),” arXiv:2101.02703, 2021.

<a id="ref-70"></a>[70] A. N. Angelopoulos, S. Bates, E. J. Candès, M. I. Jordan, and L. Lei, “[Learn then Test: Calibrating Predictive Algorithms to Achieve Risk Control](https://arxiv.org/abs/2110.01052),” arXiv:2110.01052, 2021.

<a id="ref-71"></a>[71] V. Saketos, W. Reveillard, A. Proutiere, S. Dalleiger, and M. Xiao, “[To Defer or Not to Defer? Online Learning with LLMs and Congested Experts](https://arxiv.org/abs/2610.15128),” arXiv:2610.15128, 2026, preprint.

<a id="ref-72"></a>[72] P. Mohajerin Esfahani and D. Kuhn, “[Data-driven Distributionally Robust Optimization Using the Wasserstein Metric: Performance Guarantees and Tractable Reformulations](https://arxiv.org/abs/1505.05116),” arXiv:1505.05116, 2015.

<a id="ref-73"></a>[73] U. Mehmood, S. Sheikhi, S. Bak, S. A. Smolka, and S. D. Stoller, “[The Black-Box Simplex Architecture for Runtime Assurance of Autonomous CPS](https://arxiv.org/abs/2102.12981),” arXiv:2102.12981, 2021.
