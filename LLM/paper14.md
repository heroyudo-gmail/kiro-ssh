# Quantifying Collaboration Safety Boundaries in Federated Autonomous Cyber Defense under Heterogeneous Operational Risks

**Judul bahasa Indonesia**

Mengukur Batas Keamanan Kolaborasi dalam Pertahanan Siber Otonom Federatif dengan Risiko Operasional yang Heterogen

## Abstract

Kami mengukur batas keamanan kolaborasi sebagai proporsi maksimum keputusan detektor federatif yang boleh berubah karena laporan mitra dengan kendala risiko kerugian tambahan bagi penerima terburuk. Kami membandingkan pelatihan lokal dan federatif dengan serta tanpa bukti historis, menguji gerbang keputusan berbasis manfaat bagi penerima (RACE-Fusion), kemudian memeriksa kebijakan beku pada data terpisah. Eksperimen menggunakan organisasi simulasi dari UNSW-NB15 dan transfer ke CSE-CIC-IDS2018 (CIC).

Pada 100 pembagian tambahan, RACE-Fusion menghemat 29,77 unit per 1.000 aliran terhadap fusi langsung di UNSW dan 15,46 di CIC satu hari. Terhadap detektor federatif tanpa laporan (F1), RACE-Fusion menghemat 14,03 unit di UNSW tetapi menambah 17,34 unit di CIC. Pada toleransi 25 unit dan risiko 5%, 56 dari 100 kebijakan terpilih mengubah tindakan. Sebanyak 48/56 (85,7%) lolos pemeriksaan risiko di UNSW dan 4/56 (7,1%) di CIC satu hari. Dalam audit terpisah atas 20 pembagian awal, delapan kebijakan aktif lolos sertifikasi sumber. Tujuh lolos pemeriksaan akhir UNSW dan tidak satu pun lolos pada kedua korpus transfer.

Penolakan penuh membuat risiko ekor tambahan terhadap F1 bernilai nol karena keputusan tetap sama. Pembobotan adaptif mempertahankan sebagian perubahan, tetapi pada CIC satu hari masih menambah kerugian sebesar 1,81 unit per 1.000 aliran terhadap F1. Hasil ini memperlihatkan keterbatasan transfer batas yang diperoleh dari data sumber. Seluruh dampak layanan merupakan simulasi.

**Keywords** — federated learning, historical evidence sharing, collaboration safety boundary, recipient-level risk, autonomous mitigation.

## 1. Introduction

Dua organisasi mitra melaporkan pola yang sama dengan peringatan lokal. Laporan itu dapat memperkuat alasan untuk bertindak jika keduanya berasal dari pengamatan independen. Namun, jika kedua mitra meneruskan satu laporan yang keliru, keputusan yang didasarkan pada jumlah pengirim dapat mengganggu layanan di beberapa organisasi sekaligus. Penilaian terhadap kolaborasi karena itu perlu menelusuri asal informasi dan perubahan keputusan hingga layanan pulih.

### 1.1 Collaboration During Model Training

Dalam pembelajaran federatif, peserta memperbarui model menggunakan data lokal, kemudian menggabungkan pembaruan tersebut [[1]](#ref-1). Sarhan dkk. [[2]](#ref-2) menerapkan pendekatan ini untuk berbagi pengetahuan tentang ancaman dalam deteksi intrusi lintas jaringan heterogen. Pengaruh kolaborasi sudah tersimpan dalam detektor ketika suatu peringatan muncul, bahkan jika organisasi tidak menerima laporan mitra pada saat itu.

Kualitas pembaruan model juga dapat berbeda antarorganisasi. Dalam prapublikasi Tri-LLM, Jamshidi dkk. [[3]](#ref-3) memanfaatkan ketidaksepakatan semantik antarmodel untuk memperkirakan ketidakpastian dan menggunakan keandalan klien untuk membobot pembaruan federatif. Dalam penelitian kami, keandalan juga dinilai pada tahap yang berbeda, yaitu ketika laporan dari mitra dipertimbangkan untuk satu keputusan. Klien yang menyumbang pembaruan model bermanfaat tetap dapat meneruskan laporan lama atau salinan laporan dari sumber lain.

### 1.2 Intelligence Sharing at Decision Time

Trocoso-Pastoriza dkk. [[4]](#ref-4) membahas pengolahan intelijen ancaman dari data yang tersebar ketika organisasi memiliki batas kerahasiaan. Pertimbangan ini mendasari pilihan kami untuk membandingkan beberapa tingkat perincian ringkasan bukti. Informasi yang lebih rinci dapat membantu penerima menilai kesesuaian suatu laporan, tetapi juga menambah biaya komunikasi dan jumlah atribut yang diungkapkan.

Dalam studi komunitas berbagi intelijen ancaman, Bouwman dkk. [[5]](#ref-5) menemukan bahwa sebagian besar informasi yang dihimpun berasal dari sumber industri yang telah tersedia. Temuan itu memberi alasan untuk memeriksa seberapa banyak informasi baru yang diterima suatu organisasi. Kami menguji pengaruh salinan dengan mempertahankan isi laporan asal dan mengubah banyaknya penghitungan dalam keputusan.

### 1.3 Research Gap and Objective

Perbandingan antara sistem lokal dan sistem yang sekaligus memakai detektor federatif serta laporan mitra hanya menunjukkan perubahan gabungan. Hasil seperti itu belum menjelaskan apakah informasi eksternal masih membantu setelah detektor belajar dari organisasi lain. Sebagai contoh, laporan mitra dapat membantu mengenali ancaman yang jarang muncul di jaringan lokal. Manfaat tambahan laporan yang sama mungkin berkurang jika detektor federatif sudah mengenali pola tersebut. Untuk menguji kemungkinan ini, kami memisahkan pelatihan bersama [[1]](#ref-1), [[2]](#ref-2) dari pertukaran informasi pada saat pengambilan keputusan [[4]](#ref-4), [[5]](#ref-5) dalam rancangan faktorial.

Mohri dkk. [[6]](#ref-6) membahas bagaimana model federatif dapat lebih menguntungkan sebagian klien daripada klien lain. Pada tahap mitigasi, perbedaan itu dapat bertambah karena biaya gangguan bergantung pada layanan yang terdampak. Dengan mengacu pada pentingnya kriteria pemulihan layanan [[7]](#ref-7), kami menetapkan horizon pengamatan yang sama dan membedakan biaya gangguan penerima. Kami menguji apakah kerugian rata-rata yang lebih rendah juga berarti gangguan yang lebih singkat bagi setiap penerima.

Pertanyaan utama kami adalah berapa banyak keputusan yang boleh dipengaruhi bukti mitra ketika organisasi sudah memiliki detektor federatif. Pembanding tersebut penting karena organisasi dapat menolak sebuah laporan tanpa meninggalkan federasi. Kami menyebut cakupan perubahan tindakan maksimum yang lolos penyaringan risiko pada ruang kebijakan tertentu sebagai *collaboration safety boundary*. Istilah keamanan di sini terbatas pada model biaya, data dan toleransi yang diuji.

### 1.4 Contributions and Scope

1. **Risiko pada penerima.** Kami memisahkan manfaat pelatihan federatif dari manfaat tambahan bukti historis. Kami menguji apakah manfaat rata-rata bertahan saat biaya dipertukarkan dan apakah perbaikan itu juga dialami penerima terburuk.
2. **Penerimaan bukti berdasarkan konsekuensi lokal.** Kami memperkirakan manfaat perubahan tindakan menurut arah perubahan, kedekatan skor dengan ambang dan biaya penerima. Detektor federatif tetap memegang keputusan ketika dukungan validasi terlalu lemah.
3. **Batas keamanan kolaborasi.** Kami mengestimasi proporsi keputusan yang dapat berubah akibat bukti eksternal di bawah toleransi kerugian penerima. Kami membedakan kebijakan yang lolos dengan intervensi bukti aktif dari kebijakan yang lolos karena sepenuhnya kembali ke detektor. Seluruh konsekuensi layanan disimulasikan.

## 2. Related Work

### 2.1 Collaborative Detection and Model Sharing

Survei deteksi intrusi kolaboratif [[8]](#ref-8) mencakup bentuk kerja sama yang lebih luas daripada pelatihan federatif. Dua tinjauan khusus mengenai deteksi berbasis pembelajaran federatif [[9]](#ref-9), [[10]](#ref-10) dan kajian komparatif sistem deteksi [[11]](#ref-11) menjadi dasar untuk membedakan apa yang dipertukarkan, kapan pertukaran terjadi, dan siapa yang mengambil keputusan. Sebuah model juga dapat dibagikan sebagai indikator ancaman [[12]](#ref-12). Dalam eksperimen ini, kami membatasi faktor pelatihan pada pembaruan detektor sebelum pengujian, sedangkan faktor pertukaran intelijen hanya mencakup ringkasan skor historis yang dicari pada saat keputusan.

Penerapan federasi di jaringan tepi nirkabel [[13]](#ref-13) dan lingkungan industri heterogen [[14]](#ref-14) memberi konteks bagi perbedaan sumber trafik. FLAD [[15]](#ref-15), FedDB [[16]](#ref-16), dan FedDDoS [[17]](#ref-17) mengkaji deteksi serangan penolakan layanan secara federatif dengan pendekatan berbeda. Keberhasilan mengenali kejadian semacam itu menyisakan pertanyaan operasional. Jika sistem membatasi trafik, berapa lama pengguna sah kehilangan akses dan kapan layanan kembali memenuhi kriteria pemulihan?

### 2.2 Heterogeneity and the Distribution of Benefits

Perbedaan distribusi data dapat memengaruhi proses optimasi federatif. FedProx [[18]](#ref-18) dan SCAFFOLD [[19]](#ref-19) menawarkan pendekatan berbeda untuk menangani heterogenitas selama pelatihan. Ketika perbedaan terletak pada distribusi fitur, FedBN [[20]](#ref-20) mempertahankan sebagian komponen model secara lokal. Pendekatan personalisasi lain menggunakan representasi bersama [[21]](#ref-21) atau memungkinkan model akhir yang berbeda bagi setiap peserta [[22]](#ref-22), [[23]](#ref-23). Dalam studi ini, detektor dipilih sebelum laporan mitra ditambahkan agar dampak personalisasi tidak tercampur dengan dampak pertukaran bukti.

Alokasi sumber daya yang adil [[24]](#ref-24) dan personalisasi untuk ketahanan serta keadilan [[22]](#ref-22) memotivasi pelaporan hasil per organisasi. Kami membedakan organisasi dengan kerugian akhir tertinggi dari organisasi yang paling dirugikan oleh kolaborasi. Organisasi pertama masih dapat memperoleh perbaikan besar dari kondisi awalnya. Organisasi kedua mengalami perubahan paling buruk dibandingkan dengan kinerjanya sendiri ketika bukti eksternal tidak tersedia.

Studi efisiensi sumber daya [[25]](#ref-25), deteksi dengan sedikit contoh berlabel [[26]](#ref-26), dan pembelajaran federatif untuk keamanan IoT terdistribusi [[27]](#ref-27) menyoroti keterbatasan yang berbeda pada tiap peserta. Kami menyamakan jumlah langkah pelatihan dan mengubah resolusi skor sambil mempertahankan metadata. Pendekatan federatif yang menekankan ketahanan [[28]](#ref-28), [[29]](#ref-29) juga memberi pembanding konseptual untuk membedakan gangguan selama pelatihan dari laporan bermasalah yang muncul setelah model dibekukan.

### 2.3 Source Reliability and Information Value

Kerangka berbagi intelijen ancaman [[30]](#ref-30) dan penelitian mengenai insentif untuk berbagi [[31]](#ref-31) membahas kondisi organisasi yang memengaruhi partisipasi. Penelitian mengenai pertukaran dan korelasi peringatan dengan perlindungan privasi [[32]](#ref-32) memperlihatkan dimensi lain dari desain kolaborasi. Kami membatasi isi laporan dan menghitung kebutuhan bit ideal untuk bidang skor. Pengukuran ini hanya mendeskripsikan paparan atribut pada skenario yang diuji.

Evaluasi informasi komersial [[33]](#ref-33), mutu umpan intelijen [[34]](#ref-34), dan kualitas informasi dari sudut pandang pengguna [[35]](#ref-35) memotivasi penggunaan keputusan penerima sebagai unit evaluasi. Penelitian tentang indikator yang andal dan tepat waktu [[36]](#ref-36) juga relevan bagi desain pemutaran ulang kejadian. Katalog hanya memuat bukti yang diasumsikan sudah tersedia ketika keputusan dibuat. Kami menguji peluruhan bobot menurut usia, tanpa menyimulasikan keterlambatan pengiriman paket.

Pengelolaan kepercayaan pada sistem deteksi kolaboratif telah diteliti melalui penilaian mitra [[37]](#ref-37), [[38]](#ref-38), pengelolaan hubungan antarpeserta [[39]](#ref-39), dan pemodelan berbasis distribusi Dirichlet [[40]](#ref-40). Penelitian kami membedakan keandalan pengirim dan independensi laporan. Dua pengirim dengan riwayat baik tetap dapat meneruskan bukti yang sama. Korelasi probabilistik [[41]](#ref-41) dan pengelompokan alarm menurut akar masalah [[42]](#ref-42) menjadi dasar pembandingan antara jumlah laporan yang diterima dan jumlah sumber pengamatan yang berbeda.

### 2.4 From Alerts to Service Recovery

Studi lapangan terhadap peringatan pusat operasi keamanan [[43]](#ref-43), [[44]](#ref-44) serta survei prioritisasi [[45]](#ref-45) memberi konteks bagi keterbatasan kapasitas analis. Pemeringkatan triase [[46]](#ref-46), penelusuran asal kejadian [[47]](#ref-47), dan analisis konteks peristiwa [[48]](#ref-48) membantu merumuskan pertanyaan tentang informasi tambahan yang dapat mengubah prioritas. Untuk memisahkan efek laporan dari perubahan kapasitas analis, eksperimen utama membatasi tindakan pada pemantauan dan intervensi sementara.

Studi pemilihan respons berbasis biaya [[49]](#ref-49) dan pemodelan ketergantungan layanan [[50]](#ref-50) mendasari penggunaan biaya lokal yang berbeda. Penelitian tentang metrik respons [[51]](#ref-51), [[52]](#ref-52) dan ketahanan sistem siber [[53]](#ref-53) menjadi acuan untuk memisahkan waktu keputusan, durasi gangguan, dan waktu pemulihan. Organisasi dapat memilih tindakan berbeda atas bukti yang identik jika layanan yang berisiko dan biaya gangguannya berbeda.

### 2.5 Evaluation Across Networks and Time

Evaluasi deteksi di luar lingkungan pelatihan [[54]](#ref-54), [[55]](#ref-55) dan studi kuantifikasi ketidakpastian detektor [[56]](#ref-56) menyoroti pentingnya memeriksa keterbandingan skor yang berasal dari jaringan berbeda. Kami mengkalibrasi setiap detektor dengan sampel lokal terpisah [[57]](#ref-57). Berbeda dari kajian adaptasi terhadap pergeseran data [[58]](#ref-58) dan pembelajaran berkelanjutan lintas domain [[59]](#ref-59), uji transfer kami mempertahankan model dan katalog yang telah dibekukan.

Dataset aliran seperti UNSW-NB15 [[60]](#ref-60) dan audit terhadap dataset CIC [[61]](#ref-61), [[62]](#ref-62) memberi dasar untuk memeriksa kualitas fitur dan label tiap domain. Literatur tentang log evaluasi [[63]](#ref-63) dan peringatan serangan bertahap [[64]](#ref-64) membantu merumuskan pemeriksaan keterkaitan waktu dan asal kejadian. Kami menggunakan kelompok fitur untuk mencari riwayat yang serupa. Kesamaan kategori pada dua dataset yang dikumpulkan secara terpisah tidak membuktikan bahwa kedua organisasi menyaksikan insiden yang sama.

### 2.6 Positioning against Prior Work

| Landasan | Pertanyaan yang dimotivasi | Perbandingan dalam studi ini |
|---|---|---|
| FedAvg [[1]](#ref-1), deteksi federatif lintas jaringan [[2]](#ref-2), FedProx [[18]](#ref-18) | Apa yang diperoleh dari pelatihan bersama? | Mempertahankan katalog yang sama saat mengganti detektor penerima |
| Pembelajaran federatif agnostik [[6]](#ref-6) dan alokasi adil [[24]](#ref-24) | Siapa yang menerima manfaat? | Mengukur perubahan terhadap acuan masing-masing peserta dan risiko setidaknya satu peserta dirugikan |
| Informasi berulang [[5]](#ref-5) dan penilaian mitra [[37]](#ref-37), [[38]](#ref-38) | Apakah laporan layak digunakan? | Membandingkan keandalan sumber dengan manfaat perubahan tindakan pada penerima |
| Respons berbasis biaya [[49]](#ref-49) dan ketergantungan layanan [[50]](#ref-50) | Apa konsekuensi salah intervensi? | Menguji seluruh penempatan biaya pada empat penerima dengan skor yang dipertahankan |

Tabel ini menunjukkan hubungan dengan penelitian terdahulu. Kontribusi yang kami uji adalah pengendalian pengaruh bukti pada tindakan setelah federasi, dengan acuan biaya dan risiko untuk masing-masing penerima.

### 2.7 Risk Control after Policy Selection

Himpunan prediksi dengan pengendalian risiko [[66]](#ref-66) dan *Learn then Test* [[67]](#ref-67) memotivasi pemisahan antara pencarian parameter dan pemeriksaan risiko. Dalam studi ini, kejadian yang diuji adalah kerugian berlebih pada sedikitnya satu penerima dalam satu rangkaian. Kami menggunakan batas binomial Clopper–Pearson [[65]](#ref-65) setelah satu kebijakan dibekukan. Estimasi pada distribusi empiris berbeda cakupannya dari optimasi robust atas himpunan distribusi [[68]](#ref-68). Kami mengukur kegagalan transfer dan tidak mengasumsikan bahwa setiap jaringan baru berada dalam suatu wilayah distribusi yang telah dijamin.

## 3. Methods

### 3.1 Research Questions and Estimands

Unit keputusan adalah satu aliran. Unit pelaporan adalah organisasi simulasi. Setiap organisasi menghadapi aliran, label evaluasi, biaya dan durasi potensial yang sama pada semua kondisi. Kami mengubah detektor dan akses bukti secara terpisah.

**Table 1. Research questions and paired outcomes**

| RQ | Pertanyaan | Ukuran utama |
|---|---|---|
| RQ1 | Bagaimana pelatihan federatif berinteraksi dengan pertukaran bukti historis? | Efek utama dan interaksi pada kondisi faktorial |
| RQ2 | Apakah seleksi berdasarkan manfaat lokal mengurangi kerugian dibandingkan fusi langsung dan detektor saja? | Selisih berpasangan pada dua pembanding, termasuk pemeriksaan atas salinan dan resolusi skor |
| RQ3 | Seberapa sering bukti boleh mengubah tindakan dalam batas risiko penerima? | Frekuensi perubahan, peluang kerugian terburuk, risiko ekor dan frekuensi kembali ke detektor |
| RQ4 | Bagaimana kolaborasi mengubah konsekuensi mitigasi dalam simulasi? | Intervensi keliru, serangan terlewat, menit gangguan dan episode belum pulih |
| RQ5 | Apakah hasil bertahan ketika biaya, model dan domain berubah? | Permutasi biaya, pembanding nonlinear, transfer beku dan federasi dua dataset |

### 3.2 Separating Model Updates from Partner Evidence

Kami memisahkan dua jalur informasi. Pada jalur pelatihan, empat klien memulai regresi logistik dengan parameter nol. Model lokal menjalani 90 langkah gradien pada seluruh data latih klien. Untuk model federatif, setiap putaran terdiri dari tiga langkah lokal diikuti FedAvg [[1]](#ref-1) berbobot jumlah baris latih. Setelah 30 putaran, masing-masing klien memetakan logit lokal dan logit federatif ke probabilitas melalui dua regresi logistik terpisah pada data kalibrasi lokal dengan kekuatan regularisasi $L_2$ terbalik $\lambda_{\text{cal}}=1$ (menghindari tumpang tindih notasi dengan cakupan $\mathcal{C}(\pi)$). Kedua jalur pelatihan memakai laju belajar 0,6 dan penalti gradien $0{,}001w$ untuk seluruh parameter, termasuk intersep. Perbandingan ini menyamakan jumlah langkah per peserta. Model federatif memperoleh informasi dari lebih banyak peserta.

Pada jalur bukti, setiap mitra membentuk katalog dari bagian riwayat yang terpisah menggunakan **detektor lokal yang sama pada seluruh kondisi**. Untuk suatu aliran, kunci pencarian terdiri dari kelompok jumlah paket maju dan balik, masing-masing $\min(7,\lfloor\log_2(1+n)\rfloor)$, serta kelompok durasi dengan batas 100, 10.000 dan 1.000.000 mikrodetik. Terdapat 256 kemungkinan kunci. Sumber hanya mengirim ringkasan jika sedikitnya lima aliran riwayat cocok. Penerima tidak menggunakan katalognya sendiri. Kecocokan menunjukkan kemiripan statistik. Dua aliran dengan kunci sama belum tentu terkait dengan insiden yang sama.

**Table 2. Logical contents of a historical partner report**

| Atribut | Asal dan fungsi |
|---|---|
| Sumber dan kunci | Pasangan identitas klien dan kelompok fitur pada satu versi katalog menjadi pengenal asal |
| Skor $s_j$ | Rerata probabilitas lokal pada riwayat dengan kunci yang sama |
| Dukungan $n_j$ | Jumlah aliran riwayat yang membentuk skor |
| Keandalan $r_j$ | Fungsi skor Brier sumber pada seluruh bagian riwayat berlabel |
| Usia $a_j$ | Usia sintetis seragam 0–48 jam, dibangkitkan per permintaan dan sumber |

Label uji tidak dipakai untuk membentuk laporan atau memilih penerima. Riwayat berlabel diasumsikan tersedia sebelum keputusan. Istilah riwayat mengacu pada peran partisi dalam simulasi. Urutan kalender antarsampel tidak diketahui. Sistem menyimulasikan pertukaran ringkasan di satu komputer dan tidak mengukur lalu lintas jaringan aktual.

### 3.3 Evidence Fusion and Local Authority

Untuk himpunan asal unik $J$ yang tersedia, probabilitas lokal atau federatif $p$ digabungkan dengan ringkasan mitra menjadi $\tilde p$.

$$
r_j=\max(0{,}05,1-4\,\mathrm{Brier}_j),\quad
w_j=r_j\exp(-a_j/24)\min(1,n_j/50),\quad
\tilde p=\frac{p+\sum_{j\in J}w_js_j}{1+\sum_{j\in J}w_j}.
$$

Bila tidak ada mitra yang cocok, $\tilde p=p$. Konstanta pembobotan merupakan asumsi skenario. Dukungan sampel mengurangi bobot kelompok kecil, tetapi tidak menjamin kecocokan konteks. Keragaman pendapat mitra juga tidak menjamin independensi pengamatan.

Kebijakan lokal membandingkan dua tindakan sintetis. Untuk probabilitas $z$, biaya harapan pemantauan adalah $5z$ dan biaya intervensi sementara adalah $0{,}5z+2{,}2c_i(1-z)$. Koefisien $c_i$ mengukur biaya relatif gangguan pada organisasi $i$. Sistem mengintervensi hanya jika biaya kedua lebih rendah. Menyamakan kedua biaya harapan memberikan $5z = 0{,}5z + 2{,}2c_i(1-z) \Rightarrow 4{,}5z = 2{,}2c_i(1-z)$, sehingga ambang keputusan dan perubahan skor memenuhi

$$
\tau_i=\frac{2{,}2c_i}{4{,}5+2{,}2c_i},\qquad
\tilde p-\tau_i=\frac{p-\tau_i+\sum_j w_j(s_j-\tau_i)}{1+\sum_j w_j}.
$$

Persamaan ini menunjukkan kapan laporan dapat mengubah tindakan. Bila $p\leq\tau_i$, jumlah dukungan berbobot di atas ambang harus melebihi $\tau_i-p$ untuk memicu intervensi. Menghitung salinan berulang dapat melampaui selisih tersebut tanpa tambahan pengamatan. Penghapusan salinan menghilangkan penggandaan bobot tetapi tidak memperbaiki kesalahan laporan asal.

### 3.4 Loss and Recovery Model

Untuk label serangan $y$ dan keputusan intervensi $u$, keduanya biner, kerugian terealisasi dan durasi gangguan potensial diberikan oleh

$$
\ell=5y(1-u)+0{,}5yu+2c_i T_R(1-y)u,\qquad
D=T_R(1-y)u+T_M y(1-u).
$$

Pada intervensi keliru, layanan pulih setelah pembatalan dengan $T_R=1$ menit pada probabilitas 0,95 atau 3 menit pada probabilitas 0,05. Nilai harapan $2c_iT_R$ adalah $2{,}2c_i$. Serangan yang terlewat menyebabkan pemulihan $T_M$ selama 5 atau 15 menit dengan probabilitas 0,8 dan 0,2. Intervensi tepat menyisakan kerugian 0,5 tanpa gangguan layanan. Setiap aliran membentuk satu episode terpisah. Kami menjumlahkan $\min(D,10)$ dan menghitung episode $D>10$ per 1.000 aliran. Angka pertama merupakan menit-episode terakumulasi, sehingga tidak dapat dibaca sebagai waktu henti satu layanan bersama.

Model ini mempunyai konsekuensi yang dapat diperiksa. Misalkan $\Delta FP$ dan $\Delta FN$ menyatakan penurunan jumlah intervensi keliru dan serangan terlewat per 1.000 aliran terhadap acuan. Dengan prevalensi yang sama, manfaat biaya harapan adalah $2{,}2c_i\Delta FP+4{,}5\Delta FN$, sedangkan pengurangan menit gangguan harapan adalah $1{,}1\Delta FP+6\Delta FN$. Kedua ukuran dapat berbeda tanda ketika kebijakan menukar satu jenis kesalahan dengan yang lain. Frekuensi episode belum pulih bergantung langsung pada asumsi ekor $T_M$. Karena itu kami juga mengubah durasi dalam analisis sensitivitas.

### 3.5 Recipient-Aware Risk-Constrained Evidence Fusion

F1 menentukan keputusan tanpa laporan setelah federasi. F3 menggabungkan laporan menurut persamaan Bagian 3.3. Kami menyebut aturan penyaringan berikut *RACE-Fusion* sebagai nama kerja. Tujuannya adalah menerima perubahan tindakan hanya bila arah perubahan itu memiliki dukungan empiris pada penerima. Unit penilaiannya adalah kelompok perubahan, sehingga estimasi ini tidak menjamin manfaat untuk satu aliran tertentu.

Misalkan $u_1$ dan $u_3$ menyatakan keputusan biner F1 dan F3. Kami menggunakan label historis penerima untuk menghitung penghematan harapan akibat perubahan tindakan dengan mengintegrasikan durasi pembatalan.

$$
g=(u_3-u_1)\,[4{,}5y-2{,}2c_i(1-y)].
$$

Pada kasus yang mengubah tindakan, kami membentuk empat kelompok dari dua arah perubahan dan dua jarak probabilitas F1 dari ambang penerima, yaitu $|p-\tau_i|\leq 0{,}10$ atau lebih jauh. Untuk satu kelompok berisi $n$ baris dan $G$ klaster sidik aliran (*flow fingerprint*) berbeda yang diindeks oleh $h\in\{1,\dots,G\}$, kami menghitung batas bawah pendekatan normal satu sisi 95% (kuantil $z_{0{,}95}=1{,}645$) dengan galat baku berkelompok (*cluster-robust standard error*).

$$
b=\bar g-1{,}645\sqrt{\frac{G}{G-1}\frac{\sum_{h=1}^{G}[\sum_{r\in h}(g_r-\bar g)]^2}{n^2}} .
$$

Kebijakan $G_m$ mengikuti F3 hanya jika kelompok mempunyai sedikitnya 20 sidik dan $b>m$. Selain itu keputusan mengikuti F1. Pada eksperimen inti kami menggunakan $m=0$ dan $0{,}5$ unit per perubahan, lalu memperluasnya dalam kisi diskret $m\in\{-0{,}25,0,0{,}25,0{,}5,1{,}0,1{,}5,2{,}0\}$ serta penskalaan bobot fusi $\lambda\in\{0,0{,}1,0{,}25,0{,}5,0{,}75,1\}$ dengan $\tilde p_\lambda=(p+\lambda\sum_j w_j s_j)/(1+\lambda\sum_j w_j)$. Untuk menguji perlindungan terhadap pergeseran domain tanpa label uji, kami juga mengevaluasi pelindung pergeseran tanpa label (*label-free OOD guard*, $G_{0,\text{OOD}}$): untuk tiap penerima, kami membangun histogram referensi skor F1 (10 interval) dan kunci katalog (256 kunci) pada paruh pertama riwayat validasi, lalu mengukur divergensi Jensen–Shannon (JSD) lintas-belahan (*cross-split*) serta tingkat cakupan katalog pada 200 sampel paruh kedua berisi 1.000 aliran, dan menetapkan ambang abstensi pada $1{,}25\times$ kuantil ke-99 JSD dan kuantil ke-1 cakupan dikurangi 0,05. Bila suatu gelombang uji melampaui ambang tersebut, $G_{0,\text{OOD}}$ secara otomatis kembali ke F1 tanpa membaca label uji.

**Algorithm 1. Recipient-level evidence decision**

```text
Fit phase
  For each historical recipient flow, compare F1 and F3 actions
  Group changed actions by direction and distance to the cost threshold
  Estimate b for groups with at least 20 fingerprints
  Freeze group bounds, source weights and the distribution reference
Decision phase
  Estimate the shift multiplier from unlabeled recipient scores
  For each flow, retrieve distinct eligible source summaries
  If no summary is available, return the F1 action
  Fuse scores with the multiplier and compute the candidate action
  If the action is unchanged, retain the F1 action
  If the group lacks support or b <= m, retain the F1 action
  Otherwise return the candidate action
```

Pada varian adaptif kelompok latih tetap dibentuk dari F3 tanpa pelemahan. Saat pengujian, gerbang menilai arah dan jarak perubahan setelah bobot dilemahkan. Manfaat kelompok historis dapat berubah ketika komposisi kasus yang lolos berubah.

### 3.6 Collaboration Safety Boundary

Pada satu ulangan berisi 1.000 aliran per organisasi, manfaat penerima $B_i(\pi)$ adalah kerugian F1 dikurangi kerugian kebijakan $\pi$ pada aliran dan durasi yang sama. Kami menghitung $\bar B=K^{-1}\sum_i B_i$, $B_{\min}=\min_i B_i$ dan kerugian penerima terburuk $H=-B_{\min}$, dengan $K=4$. Nilai $H$ dapat negatif jika seluruh penerima memperoleh manfaat. Risiko pelampauan adalah $\Pr(H>\epsilon)$. CVaR empiris 95% dihitung sebagai rata-rata sepuluh nilai $H$ tertinggi dari 200 ulangan.

Ukuran pengaruh bukti $\mathcal{C}(\pi)$ adalah rerata antarorganisasi dari proporsi tindakan yang berbeda dari F1. Ukuran ini tidak menghitung laporan yang hanya mengubah probabilitas. Kami mendefinisikan batas empiris pada ruang kebijakan $\Pi$ (himpunan dasar $\{F1,F3,G_0,G_{0{,}5}\}$ dan himpunan perluasan $\Pi_{\text{ext}}$ yang mencakup sapuan $\lambda$ serta margin $m$) sebagai

$$
\widehat{\mathcal{C}}^*(\epsilon,\alpha)=\max_{\pi\in\Pi}\{\widehat{\mathcal{C}}(\pi):
  \widehat{\bar B}(\pi)\geq 0,\ U_{0{,}95}(k_\pi,200)\leq\alpha\}.
$$

Di sini $k_\pi$ menghitung ulangan dengan sedikitnya satu penerima melampaui toleransi dan $U$ adalah batas atas Clopper–Pearson satu sisi, kuantil 0,95 dari Beta$(k+1,200-k)$ untuk $k<200$, atau satu untuk $k=200$. Kami memilih cakupan terbesar lalu manfaat rata-rata tertinggi bila seri. Toleransi $\epsilon$ bernilai 0, 10, 25 atau 50 unit per 1.000 aliran dan $\alpha=0{,}05$. Semua nilai adalah asumsi skenario. F1 memberi titik acuan nol. Kebijakan yang tidak pernah mengubah tindakan tidak dihitung sebagai keberhasilan kolaborasi aktif.

### 3.7 Independent Certification of a Frozen Candidate

Batas pada Bagian 3.6 adalah hasil pencarian. Untuk memeriksa pengaruh pemilihan beberapa kandidat, kami menambahkan tahap sertifikasi pada sidik yang terpisah. Untuk setiap partisi dan toleransi, kami memilih satu kandidat pada validasi, membekukannya, kemudian menguji kandidat tersebut sekali. Jika gagal, sistem kembali ke F1 tanpa mencoba kandidat berikutnya pada data sertifikasi.

Untuk $N$ rangkaian, kami mensyaratkan $U_{0{,}975}(k,N)\leq\alpha$ dan batas bawah manfaat $L\geq0$. Misalkan $d_i$ adalah penghematan per aliran dalam kumpulan empiris penerima $i$, dengan varians populasi empiris $v_i$. Setiap rangkaian mengambil 1.000 aliran per penerima secara independen dengan pengembalian. Dengan durasi melekat pada baris dan pengacakan antarorganisasi independen, varians rerata manfaat satu rangkaian adalah $V=1000\sum_i v_i/K^2$. Dari ketaksamaan Cantelli satu sisi diperoleh

$$
L=\frac{1}{N}\sum_{r=1}^N\bar B_r-\sqrt{39V/N},\qquad
\Pr(L>\mathbb E[\bar B])\leq 1/40.
$$

Dengan membagi galat 5% menjadi 2,5% untuk setiap syarat, batas gabungan peluang salah sertifikasi paling tinggi 5% untuk satu kandidat tetap, bersyarat pada kumpulan empiris dan model simulator. Varians dihitung persis dari frekuensi nilai $d_i$ pada kumpulan tersebut. Batas ini tidak mencakup ketidakpastian pengambilan sampel jaringan, seleksi ulang berdasarkan hasil akhir atau seluruh tabel sensitivitas sekaligus. CVaR melaporkan besarnya kerugian ekor. Kelulusan risiko ditentukan oleh peluang melampaui toleransi, sehingga CVaR di atas toleransi saja tidak membuktikan kegagalan.

## 4. Experimental Design

### 4.1 Data, Grouped Splits and Transfer

Kami menggabungkan kedua berkas lokal UNSW-NB15 [[60]](#ref-60) menjadi 257.673 baris untuk membangun partisi baru. Hasilnya tidak sebanding langsung dengan pengujian pada pembagian resmi. Sidik aliran menggunakan durasi yang dibulatkan ke mikrodetik, jumlah paket maju dan balik, serta byte maju dan balik. Dalam setiap pengulangan, seluruh baris dengan sidik sama mendapat satu peran melalui pengacakan kelompok dengan peluang 55% latih, 15% kalibrasi, 10% riwayat dan 20% uji. Pemisahan ini tidak menjamin independensi sesi.

Dari lima nilai $x$ tersebut, kami menghitung $z=\log(1+x)$ dibagi berturut-turut dengan 15, 4, 4, 9 dan 9. Masukan model terdiri dari intersep, lima nilai $z$, kuadratnya, lima indikator nilai nol, serta selisih maju–balik bagi paket dan byte. Transformasi tetap tidak memerlukan statistik uji.

Untuk menciptakan heterogenitas, kami membagi durasi ternormalisasi pada 0,2, 0,55 dan 0,9. Setiap baris masuk organisasi Org-1, Org-2, Org-3 atau Org-4 sesuai kelompok durasinya dengan peluang 0,6. Selebihnya dialokasikan secara seragam kepada empat organisasi. Kontrol acak memakai alokasi seragam penuh. Profil utama menetapkan $c_i$ sebesar 0,5, 1, 2 dan 4 untuk Org-1 hingga Org-4. Kontrol biaya menyamakan semuanya menjadi 1.

Uji transfer utama menggunakan CSE-CIC-IDS2018 satu hari (14 Februari 2018). Setelah mengecualikan durasi negatif dan sidik yang juga terdapat pada UNSW, tersisa 1.048.567 baris. Karena satu hari tersebut didominasi serangan *brute-force*, kami menambahkan korpus **transfer multi-hari CSE-CIC-IDS2018** (`cic2018_test.csv.gz`) berisi 81.067 baris setelah penghapusan tumpang tindih sidik UNSW, yang mencakup trafik jinak (39.600) dan 13 kategori serangan dalam empat famili: *DoS/DDoS* (18.391), *Infiltration/Web* (10.206), *BruteForce* (7.920) dan *Bot* (4.950). Pada kedua korpus transfer, kami mengambil 10.000 baris tanpa pengembalian per penerima dan benih. Sampel antarorganisasi dapat tumpang tindih. Detektor, kalibrator dan katalog tetap berasal dari UNSW. Uji ini menilai kemampuan transfer lintas jaringan dengan skema lima fitur yang diselaraskan, tanpa menganggap pencatat jaringan identik [[61]](#ref-61), [[62]](#ref-62).

Dua salinan lokal UNSW_NB15_testing-set.csv dan UNSW_NB15_training-set.csv memuat masing-masing 175.341 dan 82.332 baris. Berkas Wednesday-14-02-2018_TrafficForML_CICFlowMeter.csv menyediakan timestamp. Berkas gabungan cic2018_test.csv.gz merupakan turunan lokal dengan kolom label dan kategori serangan, tanpa tanggal, pengenal sesi atau identitas jaringan. Identitas berkas direkam melalui SHA-256 dalam audit.json. Asal setiap baris gabungan dan irisan antarberkas CIC belum dapat direkonstruksi. Hasil CIC gabungan tidak menjadi replikasi temporal independen.

### 4.2 Factorial Design and Controls

**Table 3. Frozen policies and evidence controls**

| Kode | Detektor | Bukti pada waktu keputusan |
|---|---|---|
| F0 / F1 | Lokal / federatif | Tanpa mitra |
| F2 / F3 | Lokal / federatif | Skor mitra berbobot menurut Bagian 3.3 |
| F4 | Federatif | Setiap asal berbobot satu |
| F5 / F6 | Federatif | Skor biner pada 0,5 / skor dibulatkan ke kelipatan 1/15 |
| F7 / F8 | Federatif | Skor mitra pertama diganti $1-s_j$, dihitung sekali / tiga kali dengan bobot asal |
| F9 | Federatif | Laporan F8 dengan bobot satu per salinan |
| F10 | Federatif | Seluruh usia ditambah 72 jam |
| F11 | Federatif | Laporan F7 dengan bobot satu per asal |

Mitra pertama mengikuti urutan siklis Org-1→Org-2→Org-3→Org-4→Org-1. Apabila sumber itu tidak memiliki kelompok yang memenuhi syarat, perubahan skornya tidak berdampak. F7 dan F8 menggunakan laporan asal yang sama. F7 memodelkan pengelompokan salinan yang sempurna dengan pengenal tepercaya. Pembanding tambahan selalu memantau atau selalu mengintervensi. Pada F5 dan F6 hanya nilai skor yang berubah. Representasi ideal skor masing-masing memerlukan satu dan empat bit, di luar identitas, dukungan, usia dan keandalan. Kami tidak menyimpulkan penghematan byte paket atau jaminan privasi.

### 4.3 Paired Estimation and Distribution of Benefits

Untuk setiap penerima dan benih, $L_k$ menyatakan rerata kerugian per 1.000 aliran pada F$k$. Tanda positif berarti perbaikan terhadap kondisi pembanding.

**Table 4. Within-organization contrasts**

| Besaran | Kontras |
|---|---|
| Pelatihan federatif | $[(L_0-L_1)+(L_2-L_3)]/2$ |
| Pertukaran bukti | $[(L_0-L_2)+(L_1-L_3)]/2$ |
| Interaksi | $(L_1-L_3)-(L_0-L_2)$ |
| Manfaat gabungan | $L_0-L_3$ |

Interaksi positif berarti manfaat pertukaran lebih besar pada detektor federatif. Nilai itu dapat positif meskipun kedua manfaat negatif. Jumlah dua efek utama harus sama dengan manfaat gabungan. Kami memeriksa identitas ini juga untuk ukuran gangguan.

Kami menggunakan 20 benih (1300–1319). Untuk tiap benih, kami merata-ratakan kontras berpasangan dengan bobot sama bagi empat organisasi. Interval Monte Carlo 95% dihitung dari 20 nilai rata-rata menggunakan kuantil $t$ dengan 19 derajat bebas. Interval bersifat eksploratif per kontras, bersyarat pada dataset dan simulator. Kami tidak menganggap 80 pasangan organisasi–benih sebagai 80 organisasi independen. Untuk menilai distribusi manfaat, kami mengambil minimum di antara empat organisasi terlebih dahulu, lalu merata-ratakan minimum tersebut antarbenih. Kami juga menghitung berapa kali rata-rata positif terjadi bersama manfaat minimum negatif.

### 4.4 Validation and Frozen Policy Checks

Untuk tiap penerima, kami mengacak sidik dalam bagian riwayat UNSW menjadi dua kelompok dengan peluang sama. Kelompok pertama menetapkan $b$ dan kelompok kedua memilih kebijakan untuk keempat peserta sebagai satu kesatuan. Setiap penerima hanya berkonsultasi dengan katalog peserta lain. Katalog dan penilaian keandalan sumber tetap memakai seluruh riwayat sumber. Dengan demikian, pemisahan ini berlaku bagi fungsi lokal tiap penerima, sementara riwayat tetap dapat terhubung melalui katalog. Semua baris uji terpisah dari seluruh riwayat.

Untuk setiap partisi dan setiap $\epsilon$, kami mengukur pengaruh tindakan dan rata-rata manfaat dari seluruh baris seleksi dengan bobot sama per organisasi. Untuk mengukur risiko gabungan, kami mengambil 200 sampel berpasangan dengan pengembalian, masing-masing 1.000 baris per penerima. Durasi potensial melekat pada baris. Setelah seleksi, kami membekukan kebijakan dan mengulangi pemeriksaan pada sampel uji UNSW dan CIC dengan pengacakan baru. Hasil lolos pada pengujian merujuk pada $U\leq 0{,}05$. Manfaat rata-rata pengujian dilaporkan terpisah. Interval binomial berlaku per kandidat tetap dan kumpulan empiris, tanpa jaminan simultan saat memilih kandidat atau mentransfer kebijakan.

Kami menambahkan 100 pembagian (benih 1500–1599) untuk replikasi internal model logistik dengan $\epsilon=25$. Nilai itu adalah skenario menengah yang ditetapkan setelah eksplorasi awal. Untuk setiap seri pembagian, kami menggunakan koreksi Holm atas enam uji $t$ dua sisi pada kontras berpasangan per benih. Ketiga kontras di tiap domain adalah interaksi, manfaat $G_0$ terhadap F3 dan manfaat $G_0$ terhadap F1. Analisis lain bersifat eksploratif.

### 4.5 Detector, Cost and Domain Controls

Pada 20 pembagian awal, regresi logistik terpusat menggunakan gabungan seluruh baris latih selama 90 langkah dengan laju dan penalti yang sama. Kalibrasi tetap dilakukan per penerima. Untuk mengisolasi pengaruh penempatan biaya, kami menghitung ulang seluruh 24 permutasi empat biaya pada F0–F3. Skor, penerima dan durasi tidak berubah. Ambang dan biaya terealisasi dihitung ulang bersama. Permutasi tidak menambah jumlah replikasi independen.

Sebagai pembanding nonlinear, kami menggunakan MLP dengan delapan neuron tersembunyi tanh, keluaran logistik dan kalibrasi logit lokal. Ketiga metode memakai inisialisasi yang sama, 30 putaran, tiga langkah per putaran, minibatch berukuran 256 dengan pengembalian dan laju 0,25. Model lokal tidak diagregasi. FedAvg dan FedProx [[18]](#ref-18) memberi bobot sama kepada tiap peserta. FedProx memakai koefisien proksimal 0,1. Katalog dibentuk dengan MLP lokal dan dipertahankan bagi semua pembanding dalam satu skenario. Selain kontras faktorial F0–F3, kami juga menjalankan evaluasi penuh RACE-Fusion ($G_0, G_{0{,}5}$) dan pemeriksaan batas keamanan kolaborasi ($\epsilon=25, \alpha=0{,}05$) bagi MLP-FedAvg dan MLP-FedProx pada UNSW dan transfer multi-hari CIC.

Untuk menguji dampak keterkaitan struktural antara fitur durasi, alokasi klien dan kunci katalog, kami menambahkan **kontrol dekopel non-durasi** (*non-duration decoupling control*) pada 20 benih (1300–1319). Aliran serangan UNSW-NB15 dikelompokkan berdasarkan atribut `attack_cat` ke empat profil ancaman (Org-1: *Generic/Fuzzers*; Org-2: *Exploits/Shellcode*; Org-3: *DoS/Worms*; Org-4: *Reconnaissance/Analysis/Backdoor*) dengan afinitas 0,6, sedangkan seluruh aliran jinak dialokasikan secara seragam tanpa bergantung pada durasi. Dengan demikian, heterogenitas klien murni berasal dari komposisi ancaman dan terpisah dari kunci katalog berbasis durasi.

Kami membandingkan empat peserta UNSW dengan federasi campuran Org-1–Org-2 dari UNSW dan Org-3–Org-4 dari CIC. Pada federasi campuran, CIC dibagi menurut sidik dengan peluang tahap yang sama dan dialokasikan seragam ke dua peserta. Data CIC ikut melatih model dan membentuk katalog hanya pada eksperimen campuran. Dalam uji transfer utama maupun multi-hari, tidak ada data CIC dalam pelatihan. Kami tidak menyamakan gabungan dua dataset ini dengan empat jaringan operasional independen.

### 4.6 Certification, Adaptive Fusion and Benchmarks

Audit menggunakan 20 pembagian awal. Kami membagi ulang bagian uji UNSW menurut paritas hash sidik lima fitur, genap untuk sertifikasi dan ganjil untuk uji akhir. Aturan sama berlaku pada semua penerima. Ini merupakan pemisahan retrospektif pada data yang pernah dianalisis. Pemilihan kandidat tetap mengikuti hasil validasi tersimpan, tanpa label sertifikasi atau uji akhir. Tahapan lengkapnya adalah pelatihan dan kalibrasi, pembelajaran gerbang, seleksi kandidat, sertifikasi terpisah lalu evaluasi beku. Kondisi utama menggunakan $N=2000$, $\epsilon=25$ dan $\alpha=0{,}05$. Kami memeriksa $N=200,1000,2000$ pada awalan rangkaian yang sama serta $\alpha=0{,}01,0{,}05,0{,}10$ tanpa memilih ulang kandidat saat $\alpha$ berubah.

Untuk mengisolasi pengaruh pelemahan laporan, kami membandingkan dua pengendali dengan masukan pergeseran identik. Divergensi Jensen–Shannon $D$ diukur antara histogram sepuluh interval skor F1 pada paruh pertama riwayat dan kumpulan evaluasi penerima tanpa label. Ambang $T$ adalah 1,25 kali kuantil 99% atas 200 sampel berukuran 1.000 dari paruh kedua riwayat, dengan minimum $10^{-6}$. Pengendali keras memakai $\lambda=\mathbf{1}(D\leq T)$. Varian adaptif memakai $\lambda=\min(1,\sqrt{T/\max(D,10^{-12})})$. Keduanya menerapkan gerbang bermargin nol. Berbeda dari pengendali awal pada Bagian 3.5, perbandingan ini hanya memakai distribusi skor. Faktor dihitung sekali per penerima dan kumpulan sebelum resampling sehingga analisis mengasumsikan keputusan per kelompok, bukan respons seketika.

Pembanding median mengambil median skor F1 dan seluruh skor mitra yang tersedia. Stacking logistik memprediksi label dari skor F1, skor F3, jumlah skor mitra berbobot dan total bobot. Gerbang belajar menggunakan empat masukan yang sama untuk memprediksi apakah perubahan tindakan F3 menguntungkan, dengan bobot kelas kejadian sebesar nilai absolut perubahan biaya harapan. Pembelajaran memakai paruh riwayat yang sama dengan RACE-Fusion. Bila target gerbang hanya memiliki satu kelas, gerbang kembali ke F1. Oracle memakai label evaluasi untuk menerima perubahan F3 yang menguntungkan saja. Kami membandingkan metode pada kriteria risiko sama dan melaporkan cakupan aktual karena jumlah perubahan berbeda. Pembanding ini tidak ikut dipilih ulang dalam sertifikasi.

### 4.7 Mechanism, Feature Mapping and Scale

Kami memisahkan perubahan menuju intervensi dan menuju pemantauan, lalu menghitung penghematan setiap arah. Pada baris dengan laporan, kami mengelompokkan skor detektor dan skor mitra rata-rata berbobot ke sepuluh interval sama lebar. Estimasi informasi timbal balik bersyarat dalam bit dikurangi rerata 20 permutasi skor mitra dalam setiap kelompok skor detektor. Ukuran ini bersifat diagnostik untuk variabel yang didiskretkan. Pengelompokan dapat menyisakan informasi skor asli di dalam interval.

Pemetaan semantik tambahan (SFM) memakai byte per paket dan bit per detik untuk masing-masing arah, laju paket gabungan, proporsi paket balik dan proporsi byte balik. Lima besaran laju dan rata-rata ditransformasi dengan logaritma satu ditambah nilai, lalu dibagi 8 untuk byte per paket, 20 untuk bit per detik dan 15 untuk paket per detik. Penyebut minimum adalah satu paket, satu byte atau satu mikrodetik. Kami melatih ulang FedAvg dan model lokal serta membandingkan XGBoost lokal dengan 100 pohon, kedalaman lima dan laju 0,1. Parameter merupakan pilihan skenario tetap untuk perbandingan terkontrol, tanpa optimasi pada hasil CIC. Uji SFM mengukur interaksi dan diskriminasi, tanpa sertifikasi ulang batas SFM.

Uji skala terpisah memakai sepuluh benih 1800–1809. Kami membagi setiap kelompok durasi menjadi satu, dua atau empat penerima secara acak dengan biaya kelompok tetap, melatih ulang model dan membentuk katalog baru. Jumlah baris UNSW tetap. Gerbang memakai seluruh riwayat penerima dan risiko diuji pada bagian uji UNSW dengan 2.000 rangkaian. Variasi jumlah peserta juga mengubah ukuran sampel lokal dan jumlah sumber yang dapat diakses.

## 5. Results

### 5.1 Factorial Effects and Transfer

**Table 5. Mean outcomes per 1,000 flows with heterogeneous clients and costs**

| Domain | Kondisi | Kerugian | Intervensi keliru | Serangan terlewat | Menit gangguan terbatas | Belum pulih pada menit ke-10 |
|---|---|---:|---:|---:|---:|---:|
| UNSW | F0 | 1.356,78 | 113,87 | 157,14 | 1.068,00 | 31,40 |
| UNSW | F1 | 1.398,68 | 98,80 | 178,54 | 1.179,41 | 35,61 |
| UNSW | F2 | 1.347,35 | 111,42 | 159,75 | 1.081,28 | 31,98 |
| UNSW | F3 | 1.405,80 | 112,11 | 176,51 | 1.182,35 | 35,28 |
| CIC | F0 | 1.925,87 | 410,13 | 98,07 | 1.039,39 | 19,58 |
| CIC | F1 | 1.714,72 | 362,54 | 93,38 | 959,00 | 18,64 |
| CIC | F2 | 1.848,80 | 400,80 | 96,31 | 1.018,68 | 19,24 |
| CIC | F3 | 1.740,61 | 384,19 | 93,39 | 982,88 | 18,64 |

Pada UNSW, selalu memantau dan selalu mengintervensi menghasilkan kerugian masing-masing 3.008,27 dan 2.046,13. Pada CIC kedua acuan menghasilkan 1.818,50 dan 2.804,93. Di domain tujuan, F0 dan F2 bahkan lebih mahal daripada pemantauan tanpa intervensi. F1 memiliki kerugian terendah di antara empat kondisi faktorial CIC.

**Table 6. Paired reductions in loss with pointwise 95% Monte Carlo intervals**

| Kontras | UNSW | CIC |
|---|---:|---:|
| Pelatihan federatif | −50,17 [−68,29 hingga −32,06] | +159,67 [125,45 hingga 193,88] |
| Pertukaran bukti | +1,15 [−13,46 hingga 15,76] | +25,59 [11,42 hingga 39,76] |
| Interaksi | −16,55 [−31,04 hingga −2,05] | −102,96 [−135,42 hingga −70,51] |
| Gabungan F0−F3 | −49,02 [−78,08 hingga −19,96] | +185,26 [149,32 hingga 221,19] |
| Bukti pada model lokal F0−F2 | +9,42 [−0,21 hingga 19,06] | +77,07 [52,32 hingga 101,83] |
| Bukti setelah federasi F1−F3 | −7,12 [−28,07 hingga 13,83] | −25,89 [−43,65 hingga −8,13] |

![Efek pelatihan, bukti, interaksi dan gabungan menurut domain](figure13/l13_effects.png)

**Figure 1. Paired loss reductions across domains.** Titik di kanan nol menunjukkan penurunan kerugian. Rentang sumbu berbeda antarpanel. Garis mendatar menggambarkan variasi rerata akibat pengulangan simulasi pada data tetap.

Pada CIC, penggunaan federasi saja menghemat 211,15 unit dibandingkan F0. Penambahan laporan mitra mengurangi penghematan itu menjadi 185,26 unit. Pada F3, intervensi keliru meningkat sekitar 21,65 per 1.000 aliran terhadap F1, sedangkan jumlah serangan terlewat hampir sama. Skor Brier justru membaik dari 0,3028 menjadi 0,2994. Perubahan mutu skor rata-rata dan konsekuensi tindakan di dekat ambang lokal dapat berbeda arah.

### 5.2 Who Benefits from Collaboration?

**Table 7. Mean reduction in loss by recipient and cost profile**

| Penerima | Biaya relatif | Serangan UNSW (%) | F0−F3 UNSW | F1−F3 UNSW | F0−F3 CIC |
|---|---:|---:|---:|---:|---:|
| Org-1 | 0,5 | 82,29 | +4,10 | +0,74 | −0,93 |
| Org-2 | 1 | 49,96 | −74,12 | +1,67 | −247,32 |
| Org-3 | 2 | 46,26 | −102,85 | −46,68 | +962,03 |
| Org-4 | 4 | 62,16 | −23,22 | +15,79 | +27,25 |

![Sebaran manfaat pada setiap organisasi UNSW](figure13/l13_clients.png)

**Figure 2. Within-client effects on UNSW-NB15.** Legenda di bagian atas membedakan setiap partisi tunggal (titik berwarna) dari rata-rata penerima (berlian gelap). Panel kiri membandingkan F3 dengan F0, sedangkan panel kanan mengisolasi penambahan bukti setelah federasi.

Pada CIC, rata-rata manfaat gabungan positif dalam 19 pengulangan. Seluruh 19 pengulangan tersebut memuat sedikitnya satu penerima yang dirugikan. Sebanyak 40 dari 80 pasangan penerima–benih mengalami peningkatan kerugian. Rerata manfaat terendah per pengulangan adalah −275,94 unit. Ukuran ini berbeda dari rerata Org-2 sebesar −247,32 karena identitas penerima terburuk dapat berubah antarbenih.

Dalam pemeriksaan tambahan, kami menghitung ulang rata-rata tanpa satu penerima secara bergiliran. Mengeluarkan Org-3 mengubah manfaat gabungan CIC menjadi −73,67 unit dan hanya tiga pengulangan tetap positif. Mengeluarkan Org-1, Org-2 atau Org-4 menghasilkan +247,32, +329,45 dan +237,93. Pemeriksaan ini mengubah agregasi hasil. Semua peserta tetap menyumbang pada pelatihan dan katalog.

### 5.3 Provenance, Conflicting Scores and Resolution

**Table 8. Paired effects of report handling and score resolution, in loss units saved per 1,000 flows**

| Perubahan | Kontras | UNSW | CIC |
|---|---|---:|---:|
| Pembobotan pada laporan asli | F4−F3 | +75,95 | +21,15 |
| Pembobotan saat satu skor dibalik | F11−F7 | +142,00 | −45,63 |
| Menghitung satu asal sekali alih-alih tiga kali | F8−F7 | +114,65 | −62,65 |
| Pembobotan dan penghapusan salinan | F9−F7 | +256,62 | −209,43 |
| Skor biner terhadap tanpa mitra | F1−F5 | −25,29 | −7,17 |
| Skor 16 tingkat terhadap tanpa mitra | F1−F6 | −4,50 | −21,88 |
| Laporan lebih tua 72 jam terhadap tanpa mitra | F1−F10 | +1,42 | +0,12 |

Penghapusan salinan pada laporan yang dibalik menurunkan kerugian UNSW sebesar 114,65 [88,43 hingga 140,88], tetapi meningkatkan kerugian CIC sebesar 62,65 [35,00 hingga 90,30]. Pembalikan mengubah isi pesan tanpa melihat label. Oleh karena itu, skor yang dibalik dapat lebih sesuai dengan domain tujuan secara kebetulan. Pada CIC, F7 bahkan menghasilkan Brier 0,2932 dibandingkan 0,2994 pada F3. Hasil ini tidak mendukung pemberian bobot tambahan pada salinan dan tidak membuktikan keandalan sumber di domain baru.

Sedikitnya satu laporan tersedia untuk sekitar 99,0% aliran UNSW dan 64,9% aliran CIC. Pada UNSW, manfaat minimum rata-rata relatif terhadap F1 mencapai −102,16 untuk skor biner, −73,47 untuk 16 tingkat dan −80,41 untuk skor penuh. Hanya satu dari 20 pengulangan biner memperbaiki seluruh penerima. Tidak satu pun pengulangan 16 tingkat atau skor penuh melakukannya. Pada CIC tidak ada pengulangan dengan manfaat positif bagi semua penerima untuk ketiga resolusi. Dengan demikian, eksperimen belum menemukan resolusi yang membantu seluruh peserta secara konsisten.

### 5.4 Recovery and Sensitivity

Pada UNSW, F3 terhadap F0 mengurangi intervensi keliru sebesar 1,76 tetapi menambah 19,37 serangan terlewat per 1.000 aliran. Gangguan bertambah 114,35 menit-episode [82,59 hingga 146,11] dan jumlah episode belum pulih bertambah 3,88 [2,89 hingga 4,88]. Pada F2 dibandingkan F0, rata-rata kerugian turun 9,42 unit tetapi menit gangguan bertambah 13,28. Interval manfaat biaya pada perbandingan terakhir mencakup nol.

**Table 9. Joint loss reduction under alternative UNSW allocations and costs**

| Alokasi | Biaya | F0−F3 | Interval Monte Carlo 95% |
|---|---|---:|---|
| Heterogen | Berbeda | −49,02 | −78,08 hingga −19,96 |
| Heterogen | Sama | −4,44 | −19,61 hingga 10,72 |
| Acak | Berbeda | +0,38 | −2,56 hingga 3,33 |
| Acak | Sama | +4,52 | −0,63 hingga 9,67 |

Kerugian tambahan terbesar muncul pada kombinasi alokasi heterogen dan biaya berbeda. Menyamakan biaya mengubah ambang serta konsekuensi intervensi sehingga perbandingan ini mengukur perubahan kebijakan dan biaya sekaligus.

Kami menilai ulang keputusan UNSW yang sama pada sembilan kombinasi durasi rata-rata terbatas. Waktu pembatalan ditetapkan 1, 1,1 atau 3 menit dan waktu pemulihan serangan terlewat 3, 6 atau 10 menit. Berdasarkan frekuensi kesalahan, F3 menambah 52,84 hingga 191,96 menit per 1.000 aliran terhadap F0 di seluruh kombinasi. Dibandingkan F1, efek F3 berkisar dari tambahan 33,84 hingga pengurangan 7,02 menit. Evaluasi ini mengubah konsekuensi setelah keputusan, tanpa melatih ulang atau menyesuaikan ambang.

### 5.5 Centralized Detection and Nonlinear Controls

**Table 10. Detector performance before evidence fusion and loss without partner reports**

| Domain | Logistik | F1 | MCC | ROC-AUC | AP | ECE | Brier | MCC minimum rata-rata | Kerugian |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| UNSW | Lokal | 0,768 | 0,420 | 0,797 | 0,823 | 0,100 | 0,166 | 0,234 | 1.356,78 |
| UNSW | FedAvg | 0,752 | 0,420 | 0,783 | 0,815 | 0,105 | 0,170 | 0,245 | 1.398,68 |
| UNSW | Terpusat | 0,754 | 0,426 | 0,786 | 0,816 | 0,107 | 0,169 | 0,263 | 1.390,52 |
| CIC | Lokal | 0,503 | 0,122 | 0,535 | 0,388 | 0,376 | 0,310 | −0,220 | 1.925,87 |
| CIC | FedAvg | 0,537 | 0,202 | 0,519 | 0,385 | 0,354 | 0,303 | −0,024 | 1.714,72 |
| CIC | Terpusat | 0,531 | 0,198 | 0,521 | 0,385 | 0,347 | 0,304 | −0,028 | 1.730,81 |

F1 dan MCC memakai ambang 0,5. AP adalah *average precision*, ECE memakai sepuluh interval sama lebar dan MCC minimum dihitung di antara penerima sebelum dirata-ratakan antarbenih. Keputusan mitigasi tetap memakai ambang biaya. Pada CIC, baik pembelajaran terpusat maupun federasi mengurangi kerugian terhadap model lokal. Karena itu, seluruh penghematan FedAvg terhadap F0 tidak dapat diatribusikan pada prosedur agregasi federatif.

**Table 11. MLP loss with and without partner reports, averaged across the four recipients**

| Peserta | Model | Tanpa laporan | Dengan laporan | Interaksi terhadap model lokal [IK 95%] |
|---|---|---:|---:|---|
| UNSW | Lokal | 1.386,72 | 1.369,53 | — |
| UNSW | FedAvg | 1.405,52 | 1.425,69 | −37,36 [−60,89 hingga −13,82] |
| UNSW | FedProx | 1.408,39 | 1.430,18 | −38,97 [−63,08 hingga −14,85] |
| Campuran | Lokal | 753,88 | 810,67 | — |
| Campuran | FedAvg | 1.286,30 | 1.200,81 | +142,27 [87,46 hingga 197,09] |
| Campuran | FedProx | 1.282,84 | 1.202,35 | +136,77 [85,31 hingga 188,23] |

Pada peserta UNSW, interaksi negatif juga terlihat untuk kedua model federatif nonlinear. Pada federasi campuran, interaksi menjadi positif. Meski demikian, kedua model federatif dengan laporan masih lebih mahal daripada sistem lokal tanpa laporan. Contohnya, pada peserta CIC dalam federasi campuran, laporan menurunkan kerugian FedAvg dari 1.652,37 menjadi 1.467,68, sedangkan model lokal tanpa laporan hanya mencapai 764,53. Interaksi positif mengukur perubahan manfaat tambahan, bukan keunggulan sistem secara keseluruhan.

### 5.6 Cost Permutations

**Table 12. Mean joint benefit on CIC at each recipient cost**

| Penerima | 0,5 | 1 | 2 | 4 |
|---|---:|---:|---:|---:|
| Org-1 | −0,93 | −41,46 | +11,09 | −208,05 |
| Org-2 | −179,04 | −247,32 | +138,84 | +330,25 |
| Org-3 | −1,32 | +275,69 | +962,03 | +462,91 |
| Org-4 | +0,01 | +0,37 | −31,77 | +27,25 |

Pada CIC, manfaat gabungan positif pada 20 dari 24 susunan dengan rentang −122,11 hingga +322,93. Pada UNSW, hanya 11 susunan yang positif dengan rentang −86,37 hingga +38,10. Interaksi negatif terjadi pada 18 susunan CIC dan delapan susunan UNSW. Manfaat besar Org-3 pada Tabel 7 bergantung pada penempatan biaya 2. Pada biaya 0,5, arah manfaat Org-3 berubah meskipun skor dan trafik tetap.

### 5.7 Recipient Gate and Collaboration Safety Boundary

**Table 13. Effect of evidence relative to F1 across 20 initial partitions**

| Domain | Kebijakan | Tindakan berubah per 1.000 | Manfaat terhadap F1 | Menit gangguan |
|---|---|---:|---:|---:|
| UNSW | F3 | 37,01 | −7,12 | 1.182,35 |
| UNSW | G₀ | 9,51 | +16,97 | 1.161,49 |
| UNSW | G₀,₅ | 9,04 | +16,31 | 1.162,75 |
| CIC | F3 | 31,81 | −25,89 | 982,88 |
| CIC | G₀ | 9,43 | −11,92 | 967,58 |
| CIC | G₀,₅ | 7,92 | −8,53 | 965,89 |

Pada UNSW, G₀ menghemat 24,09 unit terhadap F3 dan 16,97 terhadap F1 (nilai p Holm 0,0059 dan 0,0152). Pada CIC, selisih terhadap kedua acuan belum meyakinkan pada 20 pembagian (keduanya 0,2854). Untuk interaksi pada Tabel 6, nilai p terkoreksi sebesar 0,0822 pada UNSW dan kurang dari 0,001 pada CIC. Interval per kontras dalam Tabel 6 tidak dikoreksi untuk perbandingan berganda.

![Kebijakan aktif yang lolos dan gagal serta keputusan yang kembali ke detektor](figure13/l13_boundary.png)

**Figure 3. Frozen policy checks by recipient loss tolerance.** Hijau menunjukkan kebijakan aktif yang lolos pemeriksaan risiko. Jingga menunjukkan kebijakan aktif yang gagal. Abu-abu menunjukkan keputusan detektor tanpa pengaruh laporan. Setiap kolom mencakup 20 pembagian yang sama.

Pada toleransi 25, seleksi memilih F1 pada 11 pembagian, F3 pada enam dan G₀ pada tiga. Rata-rata batas pengaruh pada seleksi mencapai 8,66 perubahan per 1.000 keputusan. Pada uji UNSW, delapan dari sembilan kebijakan aktif lolos pemeriksaan, sedangkan pada CIC hanya satu. Menghitung 11 kebijakan F1 sebagai kolaborasi aktif akan melebihkan keberhasilan. Rata-rata CVaR empiris antarpembagian meningkat dari 3,83 pada UNSW menjadi 88,37 pada CIC. Pada toleransi nol, tidak ada kebijakan aktif yang lolos di CIC.

### 5.8 Replication on 100 Additional Partitions

**Table 14. Paired loss reductions per 1,000 flows across 100 additional partitions**

| Kontras | UNSW [IK 95%] | CIC [IK 95%] |
|---|---:|---:|
| Interaksi | −19,81 [−28,59 hingga −11,04] | −112,92 [−126,06 hingga −99,79] |
| G₀ terhadap F3 | +29,77 [21,81 hingga 37,73] | +15,46 [6,56 hingga 24,35] |
| G₀ terhadap F1 | +14,03 [10,60 hingga 17,46] | −17,34 [−23,99 hingga −10,70] |

Keenam nilai p terkoreksi Holm berada di bawah 0,001. Interval pada tabel merupakan interval per kontras. Replikasi menambah presisi terhadap variasi partisi dan simulator. Seluruh pengulangan tetap berasal dari dua sumber trafik yang sama. G₀ mengurangi efek merugikan fusi langsung pada CIC, tetapi mempertahankan F1 lebih murah daripada menggunakan G₀.

**Table 15. Frozen selection at a tolerance of 25 units per 1,000 flows**

| Ukuran | Seleksi UNSW | Uji UNSW | Transfer CIC |
|---|---:|---:|---:|
| Perubahan tindakan per 1.000 | 8,64 | 8,05 | 10,86 |
| Manfaat relatif terhadap F1 | +15,80 | +13,06 | −15,65 |
| Rata-rata CVaR 95% | 3,18 | 6,26 | 107,42 |
| Aktif dan lolos risiko | 56 | 48 | 4 |
| Aktif dan gagal | 0 | 8 | 52 |
| Detektor saja | 44 | 44 | 44 |

Seleksi memilih F1 sebanyak 44 kali, F3 sebanyak 19 kali, G₀ sebanyak 36 kali dan gerbang bermargin 0,5 sebanyak satu kali. Tiga baris pertama Tabel 15 merata-ratakan seluruh pembagian termasuk F1. Bila hanya 56 kebijakan aktif dihitung, manfaat rata-rata berubah dari +23,33 di UNSW menjadi −27,94 di CIC. CVaR rata-rata pada kelompok aktif meningkat dari 11,19 menjadi 191,82. Kebijakan dibekukan, tetapi frekuensi aktual perpindahan tindakan dapat berubah karena distribusi skor berubah.

Pada seluruh 100 pembagian UNSW, seleksi menurunkan gangguan dari 1.151,96 menjadi 1.132,34 menit-episode per 1.000 aliran terhadap F1. Jumlah episode yang belum pulih pada menit ke-10 turun dari 34,49 menjadi 33,71. Pada CIC, gangguan justru meningkat dari 936,66 menjadi 947,45 menit-episode dan jumlah episode belum pulih bergerak dari 17,58 menjadi 17,61.

### 5.9 Cross-Network Transfer by Attack Family

Untuk menguji apakah pola kegagalan transfer disebabkan oleh dominasi serangan *brute-force* pada satu hari CIC (ROC-AUC 0,519–0,535), keterbatasan empat kandidat kebijakan, arsitektur linear, atau keterkaitan antara durasi dan alokasi klien, kami menjalankan empat rangkaian validasi tambahan pada 20 partisi (benih 1300–1319).

Pada korpus **transfer multi-hari CSE-CIC-IDS2018** (81.067 aliran lintas 13 kategori serangan), detektor FedAvg mencapai kinerja jauh lebih kuat daripada transfer satu hari: F1 = 0,653, MCC = 0,215, ROC-AUC = 0,653, AP = 0,636, ECE = 0,173 dan Brier = 0,251 (dibandingkan model lokal: ROC-AUC = 0,648, AP = 0,624, ECE = 0,183). Meskipun detektor lebih baik dan interaksi agregat tetap negatif secara konsisten (−9,67 [IK 95%: −16,10 hingga −3,24]), pemecahan per famili serangan pada Tabel 16 memperlihatkan bahwa interaksi negatif muncul di seluruh empat famili serangan—bahkan pada *DoS/DDoS* yang memiliki ROC-AUC 0,78.

**Table 16. Multi-day CSE-CIC-IDS2018 transfer breakdown by attack family (paired with Benign)**

| Famili | Serangan (%) | AUC F1 | F0 | F1 | F2 | F3 | G₀ | Interaksi [IK 95%] |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| BruteForce | 16,66 | 0,55 | 1.877,61 | 1.674,19 | 1.802,73 | 1.706,62 | 1.689,01 | −107,32 [−139,31 hingga −75,32] |
| DoS/DDoS | 31,71 | 0,78 | 1.644,06 | 1.481,83 | 1.584,91 | 1.505,47 | 1.492,81 | −82,79 [−107,72 hingga −57,86] |
| Bot | 11,08 | 0,61 | 1.898,16 | 1.731,08 | 1.831,33 | 1.732,68 | 1.736,65 | −68,43 [−89,27 hingga −47,59] |
| Infiltration/Web | 20,47 | 0,53 | 1.915,50 | 1.790,79 | 1.876,91 | 1.805,06 | 1.798,21 | −52,85 [−69,84 hingga −35,87] |

Setiap famili dipasangkan dengan baris jinak dalam sampel uji masing-masing penerima. Prevalensi adalah rerata proporsi serangan pada sampel tersebut. AUC F1 merujuk pada ROC-AUC detektor federatif. Kolom F0 hingga G₀ melaporkan kerugian per 1.000 aliran. Interval interaksi memakai 20 kontras rata-rata antarorganisasi, satu per benih. Pemakaian ulang trafik jinak menghubungkan hasil antarfamili. Interaksi agregat tidak dapat diperoleh dengan merata-ratakan empat baris tersebut.

### 5.10 Empirical Risk–Coverage Frontier

Pada UNSW, CVaR rata-rata meningkat dari 30,01 pada bobot 0,10 menjadi 131,70 pada bobot 1,00. Pada kisi margin RACE-Fusion, CVaR berkisar dari 0,00 pada margin 2,0 hingga 7,05 pada margin −0,25. Rentang cakupan metode berbeda. Kurva yang menghubungkan titik pengamatan tidak membuktikan dominasi pada semua cakupan.

Pada uji awal, pengendali keras berbasis skor, kunci dan ketersediaan laporan mempertahankan 14,40 dari 16,97 unit manfaat G₀ pada UNSW. Pada CIC satu hari dan gabungan, seluruh gelombang menolak bukti sehingga CVaR tambahan terhadap F1 turun dari 93,44 dan 35,71 menjadi nol. Keberhasilan ini terjadi tanpa perubahan tindakan pada gelombang tersebut.

![Batas risiko-cakupan empiris dan perbandingan batas keamanan lintas rezim](figure13/l13_frontier.png)

**Figure 4. Empirical risk–coverage frontier and cross-regime safety boundary checks.** Panel A membandingkan kurva penskalaan bobot $\lambda$ (garis putus-putus), sapuan margin RACE-Fusion $G_m$ (garis utuh) dan pelindung OOD tanpa label (bintang) pada UNSW dan CIC multi-hari. Panel B merangkum proporsi partisi yang aktif-lolos, aktif-gagal dan tanpa perubahan tindakan pada toleransi $\epsilon=25$ lintas empat rezim uji.

**Table 17. Cross-regime safety boundary checks at $\epsilon=25$ across 20 partitions**

| Rezim / Model | Domain | Perubahan per 1.000 | Manfaat vs. F1 | CVaR 95% | Non-F1 lolos | Non-F1 gagal | Detektor saja |
|---|---|---:|---:|---:|---:|---:|---:|
| Frontier perluasan ($\Pi_{\text{ext}}$) | UNSW | 9,11 | +16,29 | 6,67 | 12 | 1 | 7 |
| Frontier perluasan ($\Pi_{\text{ext}}$) | CIC-1d | 11,69 | −13,34 | 114,11 | 3 | 10 | 7 |
| Frontier perluasan ($\Pi_{\text{ext}}$) | CIC-Multi | 12,05 | +3,24 | 43,81 | 4 | 9 | 7 |
| MLP-FedAvg (nonlinear) | UNSW | 4,31 | +9,44 | 2,74 | 9 | 0 | 11 |
| MLP-FedAvg (nonlinear) | CIC-Multi | 3,96 | +0,40 | 20,33 | 4 | 5 | 11 |
| MLP-FedProx (nonlinear) | UNSW | 5,39 | +11,09 | 6,01 | 11 | 0 | 9 |
| MLP-FedProx (nonlinear) | CIC-Multi | 5,72 | +0,76 | 26,13 | 3 | 7 | 10 |
| Kontrol dekopel (`attack_cat`) | UNSW | 4,74 | +6,19 | 5,81 | 14 | 1 | 5 |
| Kontrol dekopel (`attack_cat`) | CIC-Multi | 0,59 | +1,16 | 7,69 | 12 | 2 | 6 |

Tabel 17 dan Gambar 4B memakai definisi aktif yang sama, yaitu sedikitnya satu tindakan berubah terhadap F1. Saat transfer, gerbang terpilih pada MLP-FedProx benih 1304 dan kontrol kategori benih 1309 tidak mengubah tindakan. Keduanya masuk kolom terakhir. Tingkat kelulusan di antara kebijakan aktif di CIC gabungan mencapai 4/9 untuk MLP-FedAvg, 3/10 untuk MLP-FedProx dan 12/14 untuk kontrol kategori.

Pada kontrol kategori serangan, interaksi mencapai +0,82 [−5,05 hingga +6,68] di UNSW dan +0,88 [−3,11 hingga +4,87] di CIC multi-hari. Kontrol ini menunjukkan sensitivitas terhadap pembentukan peserta. Perubahan komposisi data dan hubungannya dengan kunci katalog terjadi bersamaan sehingga kontribusi kausal masing-masing belum terisolasi.

### 5.11 Post-Selection Certification

Dari 20 pembagian, seleksi awal pada toleransi 25 unit mengusulkan sembilan kandidat selain F1. Delapan lolos kedua syarat sertifikasi. Satu kandidat yang gagal diganti F1 sehingga 12 pembagian tidak menggunakan laporan. Tabel 18 membedakan delapan kandidat aktif dari seluruh pembagian yang menentukan rata-rata hasil.

**Table 18. Frozen policies after certification at 5% risk and 25 loss units**

| Tahap | Aktif lolos kedua syarat | Perubahan per 1.000 | Manfaat vs. F1 | Pelampauan (%) | CVaR 95% |
|---|---:|---:|---:|---:|---:|
| Sertifikasi UNSW | 8/8 | 7,89 | +15,60 | 0,19 | 2,41 |
| Uji akhir UNSW | 7/8 | 7,64 | +14,71 | 0,35 | 3,58 |
| CIC satu hari | 0/8 | 9,13 | −10,26 | 39,65 | 88,86 |
| CIC gabungan | 0/8 | 8,91 | +1,11 | 22,15 | 34,05 |

Empat kolom numerik terakhir merata-ratakan semua 20 pembagian termasuk nilai nol setelah kembali ke F1. Pada CIC gabungan, manfaat positif menyertai seringnya pelampauan. Angka sertifikasi dihitung setelah keputusan penerimaan dan tidak memberikan estimasi kinerja pengujian yang bebas seleksi. Tabel 18 mengukur kandidat terpilih dalam audit retrospektif, sedangkan Tabel 15 memakai 100 pembagian lain tanpa tahap sertifikasi tambahan.

Pada toleransi 25 dan risiko 5%, jumlah aktif yang lolos pada empat tahap tetap 8, 7, 0 dan 0 saat jumlah rangkaian berubah dari 200 ke 1.000 dan 2.000. Pada 2.000 rangkaian, pengetatan risiko menjadi 1% menyisakan tujuh kandidat aktif pada sertifikasi. Pada risiko 10% jumlahnya delapan. Pada risiko 5% dan toleransi 0, 10, 25 dan 50 unit, masing-masing enam, tujuh, delapan dan sembilan kandidat aktif lolos sertifikasi.

### 5.12 Distribution-Aware Collaboration

**Table 19. Mean gain relative to F1 and active risk checks across 20 partitions**

| Metode | UNSW | CIC satu hari | CIC gabungan | Aktif lolos / aktif di CIC gabungan |
|---|---:|---:|---:|---:|
| F1 | 0 | 0 | 0 | — |
| F3 | −9,67 | −26,40 | +11,40 | 3/20 |
| Median | −87,70 | −112,25 | +24,38 | 0/20 |
| Stacking logistik | −23,57 | −43,39 | −25,36 | 1/20 |
| Gerbang belajar berbobot biaya | +24,21 | −20,82 | +6,74 | 6/19 |
| RACE-Fusion G₀ | +17,61 | −12,23 | +2,40 | 2/10 |
| G₀ dengan penolakan keras | +15,75 | 0,00 | 0,00 | — |
| G₀ adaptif | +16,12 | −1,81 | +1,85 | 5/10 |
| Oracle berakses label | +62,64 | +34,34 | +64,81 | 20/20 |

Tabel 19 menguji setiap metode langsung pada data akhir yang sama tanpa memilih pemenang dari data tersebut. Kolom terakhir menggunakan batas atas risiko satu sisi 97,5% pada 2.000 rangkaian dengan toleransi 25 unit dan risiko 5%. Ini adalah diagnostik risiko per metode, bukan sertifikasi gabungan pada Tabel 18. Gerbang belajar memberi manfaat tertinggi di UNSW di antara metode tanpa label uji. Median menghasilkan manfaat tertinggi di CIC gabungan tetapi gagal memenuhi kendala risiko pada seluruh pembagian. Oracle hanya memberikan acuan bagi perubahan yang tersedia dari F3.

![Manfaat dan risiko ekor tiga pengendali](figure13/l13_adaptive.png)

**Figure 5. Average benefit and tail risk relative to the federated detector.** Kedua pengendali pergeseran pada gambar ini memakai histogram skor yang sama. Penolakan keras menghasilkan nol pada kedua ukuran CIC karena keputusan F1 dipertahankan.

Pada CIC satu hari, CVaR rata-rata turun dari 94,65 [30,98 hingga 158,31] untuk G₀ menjadi 39,95 [5,27 hingga 74,62] pada varian adaptif. Pada CIC gabungan, nilainya turun dari 34,97 [11,12 hingga 58,82] menjadi 24,18 [4,25 hingga 44,11]. Interval 95% ini mengukur variasi rata-rata CVaR antarpartisi. Hasil tidak menjamin bahwa setiap penerima memperoleh manfaat. Di CIC satu hari, hanya tiga dari sepuluh kebijakan adaptif aktif lolos pemeriksaan risiko.

Pada CIC satu hari, laporan tersedia untuk 64,95% aliran. Gerbang adaptif menerima skor fusi pada sekitar 2,1% seluruh aliran. Hanya 4,01 keputusan per 1.000 yang berubah, terdiri atas 0,64 perubahan menguntungkan dan 3,37 merugikan. Rasio total manfaat terhadap total perubahan mencapai −45,21 unit per 100 perubahan, dibandingkan −128,99 untuk G₀. Pada CIC gabungan, varian adaptif menghasilkan +36,87 unit per 100 perubahan. Menerima skor tidak selalu mengubah tindakan.

### 5.13 Interaction Mechanisms and Semantic Mapping

Pada CIC satu hari, bukti pada model lokal menghasilkan −12,62 unit dari perubahan menuju intervensi dan +91,22 dari perubahan menuju pemantauan. Setelah federasi, kontribusi masing-masing menjadi −60,68 dan +34,28. Keduanya menjelaskan secara aritmetis interaksi sekitar −105,01 unit pada sampel audit. Brier F1 membaik dari 0,3027 menjadi 0,2993 setelah fusi, sedangkan ECE naik dari 0,3538 menjadi 0,3571. Informasi bersyarat terkoreksi pada baris dengan laporan mencapai 0,157 bit untuk model lokal dan 0,149 bit setelah federasi. Penurunan kecil ini tidak cukup untuk menyimpulkan bahwa redundansi adalah penyebab tunggal. Perubahan keputusan di sekitar ambang menghasilkan kontribusi biaya yang berbeda meskipun informasi tambahan masih terukur.

**Table 20. Detector sensitivity on the same final rows**

| Domain | AUC FedAvg awal | AUC SFM-FedAvg | AUC XGBoost lokal dengan SFM | Interaksi SFM [IK 95%] |
|---|---:|---:|---:|---:|
| UNSW | 0,773 | 0,785 | 0,970 | +11,26 [−2,26 hingga 24,77] |
| CIC satu hari | 0,519 | 0,570 | 0,422 | −16,23 [−31,79 hingga −0,67] |
| CIC gabungan | 0,653 | 0,662 | 0,488 | −0,20 [−10,44 hingga 10,04] |

SFM memperbaiki pemeringkatan FedAvg pada ketiga kumpulan. Pada CIC satu hari, interaksi negatif melemah tetapi masih terlihat. Pada CIC gabungan, interval mencakup nol. XGBoost lokal memiliki AUC tertinggi di UNSW dan kurang dari 0,5 di kedua korpus CIC. Hasil ini memperlihatkan bahwa kekuatan detektor di sumber tidak cukup untuk menyingkirkan pergeseran distribusi sebagai penjelasan atas hasil transfer.

### 5.14 Time Blocks, Scale and Communication

Pada 14 Februari 2018, kami mengelompokkan hasil uji menurut sepuluh nilai jam yang tersimpan dan mengambil ulang blok jam sebanyak 5.000 kali dengan pengembalian. Seluruh baris dan pengulangan dalam jam yang sama mengikuti bloknya. Manfaat adaptif terhadap F1 negatif di semua kelompok jam. Rerata berbobot aliran mencapai −1,81 unit [persentil 2,5–97,5% sebesar −2,77 hingga −1,24]. Nilai G₀ mencapai −12,23 [−16,88 hingga −9,14]. Ini adalah pemeriksaan deskriptif pada satu tanggal. Format jam tanpa penanda pagi atau sore, keterkaitan sesi dan jumlah blok yang kecil membatasi inferensi temporal.

**Table 21. Scale sensitivity on UNSW, ten partitions per setting**

| Organisasi | Manfaat F3 | Pelampauan F3 | Manfaat G₀ | Pelampauan G₀ | Perubahan G₀ per 1.000 |
|---:|---:|---:|---:|---:|---:|
| 4 | −18,19 | 70,87% | +14,28 | 0,38% | 6,92 |
| 8 | −20,43 | 76,62% | +19,53 | 0,12% | 10,13 |
| 16 | +9,31 | 90,10% | +36,45 | 0,44% | 18,12 |

Pada 16 peserta, fusi langsung menghemat rata-rata 9,31 unit tetapi sedikitnya satu penerima mengalami kerugian tambahan di atas toleransi pada 90,10% rangkaian. Perubahan ukuran kelompok, dukungan katalog, dan jumlah sumber terjadi bersamaan. Perbandingan ini tidak mengisolasi pengaruh jumlah peserta saja.

Pada 1.000 aliran uji pertama per penerima dan 20 pembagian awal, kami mengodekan sumber, kunci, skor, dukungan, keandalan dan usia. Format biner memakai dua bilangan 8 bit, tiga bilangan pecahan 32 bit dan satu bilangan bulat 32 bit. Ukuran rata-rata per laporan adalah 18 byte untuk format biner dan 66,09 byte untuk larik JSON ringkas. Setelah satu pemanasan dan lima pengulangan, median waktu pengodean dan pembacaan kembali per pesan pada mesin lokal adalah 0,20 dan 4,51 mikrodetik. Angka ini tidak menyertakan autentikasi, transportasi jaringan, inferensi atau pelaksanaan mitigasi.

## 6. Discussion

### 6.1 Attribution and Local Authority

Tiga pembanding menjawab pertanyaan yang berbeda. F0 mengukur nilai beralih dari sistem lokal, F1 mengukur nilai laporan setelah bergabung dalam federasi, dan F3 mengukur nilai seleksi dibandingkan penerimaan laporan secara langsung. Dalam replikasi CIC satu hari, seleksi memperbaiki F3 tetapi tetap kalah terhadap F1. Bahkan pada transfer CIC multi-hari—ketika manfaat rata-rata $G_0$ maupun batas perluasan $\Pi_{\text{ext}}$ sedikit positif (+1,89 dan +3,24 unit)—CVaR 95% penerima terburuk tetap mencapai 35,71 hingga 43,81 unit. Penolakan sebagian laporan berdasarkan riwayat domain asal saja belum cukup untuk mempertahankan risiko ekor pada tingkat yang terukur di sumber.

Kegagalan transfer juga terlihat pada ukuran ekor lintas arsitektur. Pada pengujian UNSW 100 partisi, 92 pembagian memenuhi batas risiko jika kebijakan tanpa pengaruh laporan ikut dihitung, tetapi hanya 48 pembagian benar-benar mengubah tindakan dan lolos. Pada CIC satu hari, hitungan yang sama berubah menjadi 48 dan empat.

Hasil CIC juga memberikan dua jawaban berbeda untuk dua posisi awal organisasi. Organisasi yang memulai dari detektor lokal memperoleh manfaat agregat ketika beralih ke F3. Organisasi yang sudah menggunakan F1 mengalami kenaikan kerugian rata-rata atau lonjakan risiko ekor ketika mengaktifkan bukti yang sama. Bahkan di antara peserta sistem lengkap, manfaat Org-3 cukup besar untuk membalik arah rata-rata. Evaluasi kolaborasi perlu melaporkan pembanding yang tersedia bagi masing-masing penerima sebelum menyatakan nilai tambahan pertukaran.

Pada CIC, F3 meningkatkan intervensi keliru meskipun Brier membaik. Kecocokan kelompok paket dan durasi belum menjamin kesesuaian konteks. Pelindung pergeseran distribusi menghasilkan CVaR nol terhadap F1 di CIC melalui abstensi penuh. Angka itu hanya berlaku bagi gerbang yang dilindungi secara langsung. Memasukkan gerbang tersebut ke dalam daftar kandidat tidak menjamin bahwa prosedur seleksi memilihnya, dan kerugian dasar F1 tetap ada.

### 6.2 Threats to Validity

Empat organisasi berasal dari partisi buatan. Pada skenario utama, durasi turut menentukan alokasi peserta dan kunci laporan, sedangkan profil biaya utama terkait dengan identitas peserta. Kontrol acak, biaya seragam, 24 permutasi biaya, serta kontrol dekopel non-durasi berbasis `attack_cat` memperlihatkan sensitivitas langsung terhadap rancangan tersebut. Pengulangan pada berkas yang sama tidak mewakili jaringan atau hari operasional yang sepenuhnya independen. Pemisahan sidik lima fitur mengurangi tumpang tindih persis antarperan tetapi belum memisahkan sesi, kampanye atau seluruh korelasi dalam trafik.

Meskipun pengujian batas keamanan kolaborasi kini mencakup regresi logistik, perluasan frontier empiris, MLP-FedAvg, MLP-FedProx dan transfer multi-hari CSE-CIC-IDS2018 (13 kategori serangan), fitur turunan SFM tetap berpangkal pada lima atribut aliran yang diselaraskan agar kompatibel lintas dataset tanpa pemetaan protokol spesifik. Kinerja pada representasi fitur yang lebih kaya (misalnya NetFlow terstandarisasi lengkap atau model pohon gradien federatif) perlu diuji pada riset lanjutan. Pada federasi campuran, domain dan biaya penerima masih terkait. Usia, identitas asal dan keandalan tersedia secara sintetis atau melalui riwayat berlabel. Kemampuan mendeteksi pemalsuan asal, biaya transportasi jaringan dan privasi formal belum diuji, dan tidak ada klaim bahwa skor historis setara dengan laporan insiden terverifikasi.

Durasi pemulihan merupakan asumsi skenario pada episode terpisah. Simulator tidak mengukur kegagalan pembatalan pada infrastruktur nyata, ketergantungan antarlayanan, kapasitas tinjauan analis atau ketersediaan aplikasi. Model dua tindakan (pemantauan vs. intervensi sementara) menyederhanakan spektrum respons operasional nyata tanpa memodelkan antrean analis atau kebijakan eskalasi bertingkat.

### 6.3 Reproducibility

Rangkaian analisis tersedia dalam direktori `notebook13/`. Skrip `l13_04_factorial.py` mencatat sidik SHA-256 berkas masukan, versi perangkat lunak, ukuran partisi dan hasil setiap kondisi. Skrip `l13_05_summary.py` menghasilkan kontras berpasangan serta Gambar 1 dan 2, sedangkan `l13_06_checks.py` memverifikasi kembali kerugian dari frekuensi kesalahan dan menit gangguan, sensitivitas durasi, serta uji *leave-one-out* penerima. Skrip `l13_07_models.py` hingga `l13_11_replication.py` merekonstruksi model, menjalankan seleksi penerima, membandingkan MLP, menghasilkan Gambar 3 dan mengulangi analisis pada 100 pembagian tambahan. Skrip `l13_12_frontier_multiday.py`, `l13_13_decouple_mlp_boundary.py` dan `l13_14_q1_figures.py` menjalankan perluasan frontier kebijakan empiris, pelindung OOD tanpa label, transfer multi-hari CSE-CIC-IDS2018, kontrol dekopel `attack_cat`, pemeriksaan batas MLP-FedAvg/FedProx serta menghasilkan Gambar 4. Kami memastikan seluruh kerugian F0–F3 pada 20 pembagian heterogen awal terekam identik sebelum membandingkan kebijakan baru. Skrip l13_15 hingga l13_20 mencakup sertifikasi, gerbang adaptif, SFM, skala, pemeriksaan agregat dan pengukuran serialisasi. Waktu pengukuran dapat berbeda antarperangkat.

## 7. Conclusion

**RQ1 — Collaboration interaction.** Interaksi negatif berulang pada eksperimen utama. Pada kontrol kategori serangan, interval mencakup nol. Hubungan ini sensitif terhadap pembentukan peserta.

**RQ2 — Recipient-aware fusion.** Gerbang G₀ memperbaiki fusi langsung tetapi tidak selalu mengungguli gerbang belajar berbobot biaya atau F1. Penolakan penuh menghilangkan risiko tambahan dengan menghentikan pengaruh bukti. Pelemahan adaptif mempertahankan perubahan tindakan, namun rata-rata manfaat terhadap F1 tetap negatif di CIC satu hari.

**RQ3 — Collaboration safety boundary.** Pada toleransi 25 unit, seleksi 100 partisi menghasilkan rerata batas 8,64 perubahan per 1.000 keputusan. Di antara 56 kebijakan yang mengubah tindakan, 48 lolos di UNSW dan empat di CIC satu hari. Pada CIC multi-hari, hanya 4 dari 9 kebijakan aktif MLP-FedAvg dan 3 dari 10 kebijakan aktif MLP-FedProx yang lolos. Dalam audit sertifikasi terpisah, tujuh dari delapan kandidat aktif lolos kedua syarat pada uji akhir UNSW dan tidak ada yang lolos pada dua korpus CIC. Pemeriksaan sumber tidak menjamin keamanan transfer.

**RQ4 — Simulated consequences.** Seleksi menurunkan menit gangguan relatif terhadap F1 di UNSW dan menaikkannya pada transfer CIC satu hari. Waktu pemulihan layanan nyata belum diukur dan memerlukan validasi pada lingkungan uji layanan terintegrasi.

**RQ5 — Generalization.** Permutasi biaya mengubah arah manfaat. Pada CIC multi-hari, 12 dari 14 kebijakan yang mengubah tindakan lolos dalam kontrol kategori serangan. Hasil bergantung pada komposisi peserta. Pengukuran layanan nyata dan validasi pada jaringan independen masih diperlukan.

## References

<a id="ref-1"></a>[1] B. McMahan, E. Moore, D. Ramage, S. Hampson, and B. Aguera y Arcas, “[Communication-Efficient Learning of Deep Networks from Decentralized Data](https://proceedings.mlr.press/v54/mcmahan17a.html),” in *20th International Conference on Artificial Intelligence and Statistics*, PMLR, vol. 54, 2017, pp. 1273–1282.

<a id="ref-2"></a>[2] M. Sarhan, S. Layeghy, N. Moustafa, and M. Portmann, “[Cyber Threat Intelligence Sharing Scheme Based on Federated Learning for Network Intrusion Detection](https://doi.org/10.1007/s10922-022-09691-3),” *Journal of Network and Systems Management*, vol. 31, art. 3, 2023.

<a id="ref-3"></a>[3] S. Jamshidi, O. Abdul Wahab, F. Khomh, and K. W. Nafi, “[Tri-LLM Cooperative Federated Zero-Shot Intrusion Detection with Semantic Disagreement and Trust-Aware Aggregation](https://arxiv.org/abs/2602.00219),” arXiv:2602.00219, 2026, preprint.

<a id="ref-4"></a>[4] J. R. Trocoso-Pastoriza et al., “[Orchestrating Collaborative Cybersecurity: A Secure Framework for Distributed Privacy-Preserving Threat Intelligence Sharing](https://arxiv.org/abs/2209.02676),” arXiv:2209.02676, 2022, preprint.

<a id="ref-5"></a>[5] X. Bouwman et al., “[Helping hands: Measuring the impact of a large threat intelligence sharing community](https://www.usenix.org/conference/usenixsecurity22/presentation/bouwman),” in *31st USENIX Security Symposium*, 2022, pp. 1149–1165.

<a id="ref-6"></a>[6] M. Mohri, G. Sivek, and A. T. Suresh, “[Agnostic Federated Learning](https://proceedings.mlr.press/v97/mohri19a.html),” in *36th International Conference on Machine Learning*, PMLR, vol. 97, 2019, pp. 4615–4625.

<a id="ref-7"></a>[7] M. Bartock, J. Cichonski, M. Souppaya, M. Smith, G. Witte, and K. Scarfone, “[Guide for Cybersecurity Event Recovery](https://csrc.nist.gov/pubs/sp/800/184/final),” National Institute of Standards and Technology, NIST SP 800-184, 2016.

<a id="ref-8"></a>[8] Wardana and Sukarno, “[Taxonomy and Survey of Collaborative Intrusion Detection System using Federated Learning](https://doi.org/10.1145/3701724),” *ACM Computing Surveys*, 2024.

<a id="ref-9"></a>[9] Khraisat et al., “[Survey on Federated Learning for Intrusion Detection System: Concept, Architectures, Aggregation Strategies, Challenges, and Future Directions](https://doi.org/10.1145/3687124),” *ACM Computing Surveys*, 2024.

<a id="ref-10"></a>[10] Hernandez-Ramos et al., “[Intrusion Detection Based on Federated Learning: A Systematic Review](https://doi.org/10.1145/3731596),” *ACM Computing Surveys*, 2025.

<a id="ref-11"></a>[11] Fedorchenko, Novikova, and Shulepov, “[Comparative Review of the Intrusion Detection Systems Based on Federated Learning: Advantages and Open Challenges](https://doi.org/10.3390/a15070247),” *Algorithms*, 2022.

<a id="ref-12"></a>[12] Preuveneers and Joosen, “[Sharing Machine Learning Models as Indicators of Compromise for Cyber Threat Intelligence](https://doi.org/10.3390/jcp1010008),” *Journal of Cybersecurity and Privacy*, 2021.

<a id="ref-13"></a>[13] Chen et al., “[Intrusion Detection for Wireless Edge Networks Based on Federated Learning](https://doi.org/10.1109/access.2020.3041793),” *IEEE Access*, 2020.

<a id="ref-14"></a>[14] Mao et al., “[FedIn-NID: A Federated Learning Framework for Network Intrusion Detection in Large-Scale Heterogeneous Industrial IoT](https://doi.org/10.1109/tifs.2025.3602226),” *IEEE Transactions on Information Forensics and Security*, 2025.

<a id="ref-15"></a>[15] Doriguzzi-Corin and Siracusa, “[FLAD: Adaptive Federated Learning for DDoS attack detection](https://doi.org/10.1016/j.cose.2023.103597),” *Computers & Security*, 2024.

<a id="ref-16"></a>[16] Lee, Chien, and Chang, “[FedDB: A Federated Learning Approach Using DBSCAN for DDoS Attack Detection](https://doi.org/10.3390/app142210236),” *Applied Sciences*, 2024.

<a id="ref-17"></a>[17] Zainudin et al., “[FedDDoS: An Efficient Federated Learning-based DDoS Attacks Classification in SDN-Enabled IIoT Networks](https://doi.org/10.1109/ictc55196.2022.9952610),” *2022 13th International Conference on Information and Communication Technology Convergence (ICTC)*, 2022.

<a id="ref-18"></a>[18] T. Li, A. K. Sahu, M. Zaheer, M. Sanjabi, A. Talwalkar, and V. Smith, “[Federated optimization in heterogeneous networks](https://arxiv.org/abs/1812.06127),” *Proc. MLSys*, vol. 2, 2020, pp. 429–450.

<a id="ref-19"></a>[19] S. P. Karimireddy, S. Kale, M. Mohri, S. J. Reddi, S. U. Stich, and A. T. Suresh, “[SCAFFOLD: stochastic controlled averaging for federated learning](https://arxiv.org/abs/1910.06378),” *Proc. ICML (PMLR 119)*, 2020, pp. 5132–5143.

<a id="ref-20"></a>[20] X. Li, M. Jiang, X. Zhang, M. Kamp, and Q. Dou, “[FedBN: Federated Learning on Non-IID Features via Local Batch Normalization](https://arxiv.org/abs/2102.07623),” in *Proc. Int. Conf. Learning Representations (ICLR)*, 2021.

<a id="ref-21"></a>[21] L. Collins, H. Hassani, A. Mokhtari, and S. Shakkottai, “[Exploiting Shared Representations for Personalized Federated Learning](https://arxiv.org/abs/2102.07078),” in *Proc. Int. Conf. Machine Learning (ICML)*, PMLR, vol. 139, 2021.

<a id="ref-22"></a>[22] T. Li, S. Hu, A. Beirami, and V. Smith, “[Ditto: Fair and Robust Federated Learning Through Personalization](https://proceedings.mlr.press/v139/li21h.html),” in *Proc. Int. Conf. Machine Learning (ICML)*, PMLR, vol. 139, 2021.

<a id="ref-23"></a>[23] Tan et al., “[Towards Personalized Federated Learning](https://doi.org/10.1109/tnnls.2022.3160699),” *IEEE Transactions on Neural Networks and Learning Systems*, 2023.

<a id="ref-24"></a>[24] T. Li, M. Sanjabi, A. Beirami, and V. Smith, “[Fair Resource Allocation in Federated Learning](https://arxiv.org/abs/1905.10497),” in *Proc. Int. Conf. Learning Representations (ICLR)*, 2020.

<a id="ref-25"></a>[25] Doriguzzi-Corin, Cretti, and Siracusa, “[Resource-Efficient Federated Learning for Network Intrusion Detection](https://doi.org/10.1109/netsoft60951.2024.10588938),” in *2024 IEEE 10th International Conference on Network Softwarization (NetSoft)*, 2024.

<a id="ref-26"></a>[26] Mao et al., “[FeCoGraph: Label-Aware Federated Graph Contrastive Learning for Few-Shot Network Intrusion Detection](https://doi.org/10.1109/tifs.2025.3541890),” *IEEE Transactions on Information Forensics and Security*, 2025.

<a id="ref-27"></a>[27] Gutti, Thumula, and Balbudhe, “[Federated Learning for Distributed IoT Security: A Privacy-Preserving Approach to Intrusion Detection](https://doi.org/10.1109/access.2025.3592481),” *IEEE Access*, 2025.

<a id="ref-28"></a>[28] Saha et al., “[Resilient Federated Learning for DDoS Detection with Multi-Krum Aggregation and Anomaly Detection](https://doi.org/10.1109/smartnets65254.2025.11106859),” *2025 International Conference on Smart Applications, Communications and Networking (SmartNets)*, 2025.

<a id="ref-29"></a>[29] Mazroa, “[FORT-IDS: a federated, optimized, robust and trustworthy intrusion detection system for IIoT security](https://doi.org/10.1038/s41598-025-31025-x),” *Scientific Reports*, 2025.

<a id="ref-30"></a>[30] Jasper, “[U.S. Cyber Threat Intelligence Sharing Frameworks](https://doi.org/10.1080/08850607.2016.1230701),” *International Journal of Intelligence and CounterIntelligence*, 2016.

<a id="ref-31"></a>[31] Reittinger, Grill, and Pernul, “[Share and benefit: incentives for cyber threat intelligence sharing](https://doi.org/10.1007/s10207-025-01165-2),” *International Journal of Information Security*, 2026.

<a id="ref-32"></a>[32] P. Lincoln, P. Porras, and V. Shmatikov, “[Privacy-Preserving Sharing and Correlation of Security Alerts](https://www.usenix.org/conference/13th-usenix-security-symposium/privacy-preserving-sharing-and-correlation-security-alerts),” *USENIX Security*, 2004.

<a id="ref-33"></a>[33] X. Bouwman et al., “[A Different Cup of TI? The Added Value of Commercial Threat Intelligence](https://www.usenix.org/conference/usenixsecurity20/presentation/bouwman),” *USENIX Security*, 2020.

<a id="ref-34"></a>[34] Griffioen, Booij, and Doerr, “[Quality Evaluation of Cyber Threat Intelligence Feeds](https://doi.org/10.1007/978-3-030-57878-7_14),” *Lecture Notes in Computer Science*, 2020.

<a id="ref-35"></a>[35] Qiang et al., “[A Quality Evaluation Method of Cyber Threat Intelligence in User Perspective](https://doi.org/10.1109/trustcom/bigdatase.2018.00049),” *IEEE TrustCom/BigDataSE*, 2018.

<a id="ref-36"></a>[36] Arikkat et al., “[Discerning reliable cyber threat indicators for timely Cyber Threat Intelligence](https://doi.org/10.1007/s11416-025-00561-5),” *Journal of Computer Virology and Hacking Techniques*, 2025.

<a id="ref-37"></a>[37] Fung et al., “[Trust Management for Host-Based Collaborative Intrusion Detection](https://doi.org/10.1007/978-3-540-87353-2_9),” *Lecture Notes in Computer Science*, 2008.

<a id="ref-38"></a>[38] Fung et al., “[Robust and scalable trust management for collaborative intrusion detection](https://doi.org/10.1109/inm.2009.5188784),” *2009 IFIP/IEEE International Symposium on Integrated Network Management*, 2009.

<a id="ref-39"></a>[39] Fung, Zhang, and Boutaba, “[Effective acquaintance management for Collaborative Intrusion Detection Networks](https://doi.org/10.1109/cnsm.2010.5691316),” in *2010 International Conference on Network and Service Management*, 2010.

<a id="ref-40"></a>[40] Fung et al., “[Dirichlet-Based Trust Management for Effective Collaborative Intrusion Detection Networks](https://doi.org/10.1109/tnsm.2011.050311.100028),” *IEEE Transactions on Network and Service Management*, 2011.

<a id="ref-41"></a>[41] Valdes and Skinner, “[Probabilistic Alert Correlation](https://doi.org/10.1007/3-540-45474-8_4),” *Lecture Notes in Computer Science*, 2001.

<a id="ref-42"></a>[42] Julisch, “[Clustering intrusion detection alarms to support root cause analysis](https://doi.org/10.1145/950191.950192),” *ACM Transactions on Information and System Security*, 2003.

<a id="ref-43"></a>[43] L. Yang et al., “[True Attacks, Attack Attempts, or Benign Triggers? An Empirical Measurement of Network Alerts in a Security Operations Center](https://www.usenix.org/conference/usenixsecurity24/presentation/yang-limin),” *USENIX Security*, 2024.

<a id="ref-44"></a>[44] B. A. Alahmadi, L. Axon, and I. Martinovic, “[99% False Positives: A Qualitative Study of SOC Analysts’ Perspectives on Security Alarms](https://www.usenix.org/conference/usenixsecurity22/presentation/alahmadi),” *USENIX Security*, 2022.

<a id="ref-45"></a>[45] Jalalvand et al., “[Alert Prioritisation in Security Operations Centres: A Systematic Survey on Criteria and Methods](https://doi.org/10.1145/3695462),” *ACM Computing Surveys*, 2024.

<a id="ref-46"></a>[46] Bierma, Doak, and Hudson, “[Learning to rank for alert triage](https://doi.org/10.1109/ths.2016.7568907),” in *2016 IEEE Symposium on Technologies for Homeland Security (HST)*, 2016.

<a id="ref-47"></a>[47] Hassan et al., “[NoDoze: Combatting Threat Alert Fatigue with Automated Provenance Triage](https://doi.org/10.14722/ndss.2019.23349),” *Proceedings 2019 Network and Distributed System Security Symposium*, 2019.

<a id="ref-48"></a>[48] van Ede et al., “[DEEPCASE: Semi-Supervised Contextual Analysis of Security Events](https://doi.org/10.1109/sp46214.2022.9833671),” *2022 IEEE Symposium on Security and Privacy (SP)*, 2022.

<a id="ref-49"></a>[49] Stakhanova et al., “[Towards cost-sensitive assessment of intrusion response selection](https://doi.org/10.3233/jcs-2011-0436),” *Journal of Computer Security*, 2012.

<a id="ref-50"></a>[50] Kheir et al., “[A Service Dependency Model for Cost-Sensitive Intrusion Response](https://doi.org/10.1007/978-3-642-15497-3_38),” *Lecture Notes in Computer Science*, 2010.

<a id="ref-51"></a>[51] Mateos et al., “[Definition of response metrics for an ontology-based Automated Intrusion Response Systems](https://doi.org/10.1016/j.compeleceng.2012.06.001),” *Computers & Electrical Engineering*, 2012.

<a id="ref-52"></a>[52] Marchioro, Saroui, and Olivereau, “[Network Intrusion Response Systems: Towards Standardized Evaluation of Intrusion Response](https://doi.org/10.1007/978-3-032-16092-8_7),” *Lecture Notes in Computer Science*, 2026.

<a id="ref-53"></a>[53] Linkov et al., “[Resilience metrics for cyber systems](https://doi.org/10.1007/s10669-013-9485-y),” *Environment Systems and Decisions*, 2013.

<a id="ref-54"></a>[54] Sommer and Paxson, “[Outside the Closed World: On Using Machine Learning for Network Intrusion Detection](https://doi.org/10.1109/sp.2010.25),” in *2010 IEEE Symposium on Security and Privacy*, 2010.

<a id="ref-55"></a>[55] Cantone, Marrocco, and Bria, “[Machine Learning in Network Intrusion Detection: A Cross-Dataset Generalization Study](https://doi.org/10.1109/access.2024.3472907),” *IEEE Access*, 2024.

<a id="ref-56"></a>[56] Talpini, Sartori, and Savi, “[Enhancing trustworthiness in ML-based network intrusion detection with uncertainty quantification](https://doi.org/10.1007/s40860-024-00238-8),” *Journal of Reliable Intelligent Environments*, 2024.

<a id="ref-57"></a>[57] Silva Filho et al., “[Classifier calibration: a survey on how to assess and improve predicted class probabilities](https://doi.org/10.1007/s10994-023-06336-7),” *Machine Learning*, 2023.

<a id="ref-58"></a>[58] A H et al., “[Adaptive memory replay for network intrusion detection: Tackling data drift and catastrophic forgetting](https://doi.org/10.1016/j.comnet.2025.111712),” *Computer Networks*, 2025.

<a id="ref-59"></a>[59] Delgado et al., “[Continual learning for adaptive IoT network intrusion detection via domain-incremental learning methods](https://doi.org/10.1016/j.asoc.2026.116022),” *Applied Soft Computing*, 2026.

<a id="ref-60"></a>[60] Moustafa and Slay, “[UNSW-NB15: a comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set)](https://doi.org/10.1109/milcis.2015.7348942),” in *2015 Military Communications and Information Systems Conference (MilCIS)*, 2015.

<a id="ref-61"></a>[61] Liu et al., “[Error Prevalence in NIDS datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018](https://doi.org/10.1109/cns56114.2022.9947235),” in *2022 IEEE Conference on Communications and Network Security (CNS)*, 2022.

<a id="ref-62"></a>[62] Engelen, Rimmer, and Joosen, “[Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study](https://doi.org/10.1109/spw53761.2021.00009),” in *2021 IEEE Security and Privacy Workshops (SPW)*, 2021.

<a id="ref-63"></a>[63] Landauer et al., “[Maintainable Log Datasets for Evaluation of Intrusion Detection Systems](https://doi.org/10.1109/tdsc.2022.3201582),” *IEEE Transactions on Dependable and Secure Computing*, 2023.

<a id="ref-64"></a>[64] Landauer, Skopik, and Wurzenberger, “[Introducing a New Alert Data Set for Multi-Step Attack Analysis](https://doi.org/10.1145/3675741.3675748),” in *Proceedings of the 17th Cyber Security Experimentation and Test Workshop*, 2024.

<a id="ref-65"></a>[65] C. J. Clopper and E. S. Pearson, “[The Use of Confidence or Fiducial Limits Illustrated in the Case of the Binomial](https://doi.org/10.1093/biomet/26.4.404),” *Biometrika*, vol. 26, no. 4, pp. 404–413, 1934.

<a id="ref-66"></a>[66] S. Bates, A. Angelopoulos, L. Lei, J. Malik, and M. I. Jordan, “[Distribution-Free, Risk-Controlling Prediction Sets](https://arxiv.org/abs/2101.02703),” arXiv:2101.02703, 2021.

<a id="ref-67"></a>[67] A. N. Angelopoulos, S. Bates, E. J. Candès, M. I. Jordan, and L. Lei, “[Learn then Test: Calibrating Predictive Algorithms to Achieve Risk Control](https://arxiv.org/abs/2110.01052),” arXiv:2110.01052, 2021.

<a id="ref-68"></a>[68] P. Mohajerin Esfahani and D. Kuhn, “[Data-driven Distributionally Robust Optimization Using the Wasserstein Metric: Performance Guarantees and Tractable Reformulations](https://arxiv.org/abs/1505.05116),” arXiv:1505.05116, 2015.
