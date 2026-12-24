# Analisis Kesalahan Berbasis SHAP dan Adaptasi Hemat Label untuk Deteksi Intrusi Jaringan Lintas Dataset

**Materi pendamping.** Versi lengkap dengan penomoran gambar dan tabel tersendiri. Gunakan naskah utama untuk merujuk hasil ringkas.

**Judul bahasa Inggris**

SHAP-Based Error Analysis and Label-Efficient Adaptation for Cross-Dataset Network Intrusion Detection


<!-- Lengkapi nama penulis dan kontak korespondensi sebelum pengiriman. -->
Politeknik Elektronika Negeri Surabaya (PENS), Surabaya, Indonesia

## Abstrak

Detektor intrusi jaringan dapat mengurutkan serangan di atas trafik normal tetapi tetap melewatkan hampir semua serangan pada ambang keputusan yang digunakan. Penelitian ini mengusulkan kerangka diagnosis berbasis SHAP yang menghubungkan kualitas pemeringkatan, pergeseran fitur, dan perubahan keputusan pada aliran yang sama setelah adaptasi. Kami mengevaluasi XGBoost dan Random Forest dalam dua arah transfer antara CIC-IDS2017 dan CSE-CIC-IDS2018 dengan hari pelatihan dan pengujian terpisah serta lima benih acak. Dua berkas CIC-DDoS2019 digunakan untuk pengujian eksternal tanpa adaptasi. Pada transfer dari 2017 ke 2018, XGBoost mencapai ROC-AUC 0,964 tetapi hanya mendeteksi 1,3% serangan pada ambang 0,5. Penyesuaian ambang dengan 500 label target meningkatkan sensitivitas menjadi 82,5% sekaligus memicu alarm palsu pada 79,5% trafik normal. Pelatihan hanya dengan 500 label target menghasilkan ROC-AUC 0,060 pada 16 Februari, ketika satu keluarga serangan mendominasi panel uji. Pada arah sebaliknya, koefisien korelasi Matthews mencapai 0,623 untuk pelatihan hanya dengan data target dan 0,249 untuk gabungan tanpa pembobotan. Pemberian bobot total 75% pada domain target menghasilkan 0,676. Perbandingan atribusi dengan latar yang sama memperlihatkan bahwa perubahan kontribusi fitur dapat berbeda besarnya menurut acuan penjelasan. Pelacakan aliran menunjukkan bahwa adaptasi dapat memulihkan sebagian deteksi sekaligus menghilangkan deteksi lain. Pemilihan fitur berdasarkan SHAP dan jarak Wasserstein tidak konsisten mengungguli pemilihan acak. Pengujian pada tiga hari tambahan memperlihatkan bahwa manfaat adaptasi bergantung pada hari evaluasi. Kerangka ini membantu menjelaskan kesalahan secara retrospektif dan membatasi kesimpulan tentang strategi yang dapat digunakan sebelum label uji tersedia.

**Kata kunci** — deteksi intrusi, generalisasi lintas dataset, TreeSHAP, pergeseran distribusi, adaptasi dengan label terbatas.

## 1. Introduction

Sistem deteksi intrusi jaringan (NIDS) berbasis pembelajaran mesin mempelajari pola trafik dari dataset seperti CIC-IDS2017 [1] dan [CSE-CIC-IDS2018](https://www.unb.ca/cic/datasets/ids-2018.html). Survei Buczak dan Guven [2] memetakan penggunaan pembelajaran mesin dalam deteksi intrusi. Penelitian selanjutnya mengeksplorasi pembelajaran mendalam [3] dan arsitektur Transformer [4] untuk mengenali pola serangan. Namun, kinerja yang tinggi pada satu dataset belum menjamin keandalan model ketika diterapkan pada jaringan lain [5], [6]. Perbedaan infrastruktur dan protokol dapat mengubah distribusi fitur yang digunakan model untuk mengenali serangan [7]. Kajian transfer pembelajaran pada jaringan kendali industri [8] juga menyoroti persoalan adaptasi model di lingkungan baru. Ketika label di jaringan tujuan terbatas, pengelola perlu menentukan apakah contoh yang tersedia sebaiknya digunakan untuk menyesuaikan ambang keputusan atau melatih ulang model.

Pilihan tindakan bergantung pada jenis kesalahan yang muncul. Sebagai contoh, dua detektor dapat melewatkan banyak serangan pada ambang yang sama. Detektor pertama masih memberi skor lebih tinggi pada serangan daripada trafik normal, tetapi sebagian besar skor berada di bawah ambang. Pada detektor kedua, skor serangan dan trafik normal sulit dibedakan. Menurunkan ambang pada kedua detektor dapat menghasilkan jumlah alarm palsu yang berbeda meskipun keduanya mendeteksi lebih banyak serangan.

Penelitian ini menelusuri perbedaan tersebut dengan menghubungkan perubahan distribusi fitur, kontribusi fitur terhadap skor model, dan keputusan pada setiap aliran. Kami kemudian menguji apakah informasi yang diperoleh dari analisis kesalahan dapat membantu pemilihan fitur dan bagaimana penggunaan label yang terbatas memengaruhi hasil adaptasi.

### 1.1 Pertanyaan penelitian

Ketika detektor diterapkan pada jaringan yang berbeda, model mungkin masih memberi skor risiko yang lebih tinggi pada serangan daripada pada trafik normal, tetapi skor tersebut belum tentu melampaui ambang keputusan. Karena itu, kami meneliti seberapa besar perubahan kemampuan model dalam mengurutkan risiko dan mengklasifikasikan setiap aliran sebagai trafik normal atau serangan setelah berpindah domain (RQ1). Untuk memahami pola kesalahan di jaringan tujuan, kami kemudian menelaah bagaimana distribusi fitur bergeser dan bagaimana kontribusi setiap fitur terhadap keputusan model berubah menurut nilai SHAP (RQ2).

Temuan dari analisis tersebut memunculkan pertanyaan tentang cara memperbaiki deteksi. Kami menguji apakah pemilihan fitur berdasarkan nilai SHAP, baik secara tersendiri maupun bersama ukuran pergeseran distribusi, dapat meningkatkan koefisien korelasi Matthews (MCC) lintas domain (RQ3). Ketika jumlah label yang tersedia terbatas, kami juga menyelidiki dalam kondisi apa penyesuaian ambang atau pelatihan ulang membantu detektor dengan anggaran label yang sama. Pada serangan yang semula terlewat lalu kembali terdeteksi setelah adaptasi, kami menelusuri bagaimana kontribusi fitur terhadap keputusan model berubah (RQ4).

### 1.2 Kontribusi

Untuk menilai kemampuan detektor saat berpindah jaringan, kami memisahkan hari perekaman untuk pelatihan, adaptasi, dan pengujian sesuai dengan peran setiap dataset sebagai sumber atau tujuan. Kami memeriksa apakah ada vektor fitur yang sama pada kedua dataset dalam setiap arah transfer, lalu menguji model tanpa pembaruan pada sebagian data tahun 2019. Dalam evaluasi ini, kami menggunakan AUC untuk menilai kemampuan model mengurutkan risiko, sedangkan sensitivitas dan tingkat alarm palsu menunjukkan dampak ambang keputusan terhadap hasil deteksi.

Kami mengusulkan kerangka diagnosis berdasarkan jenis kesalahan (EC-SHAP). Kami menghubungkan pergeseran distribusi fitur dengan atribusi SHAP untuk setiap kelas dan jenis kesalahan. Dengan mencocokkan ID aliran, kami dapat menelusuri perubahan keputusan pada aliran yang sama sebelum dan sesudah adaptasi. Untuk menguji apakah diagnosis SHAP dapat memandu pemilihan fitur, kami membandingkan beberapa himpunan dengan jumlah fitur yang sama dan menguji dampak penghapusan lima fitur teratas. Kami juga membandingkan empat cara menggunakan label dari jaringan tujuan dengan memperhitungkan kebutuhan label untuk penyesuaian ambang dan pelatihan dalam satu anggaran yang sama.

## 2. Related Work

### 2.1 Generalisasi lintas dataset dan kualitas data

Studi lintas dataset [5], [6] dan kajian generalisasi oleh Layeghy dan Portmann [7] menunjukkan pentingnya menguji detektor di luar jaringan tempat model dilatih. Penafsiran hasil pengujian tersebut bergantung pada kualitas data. Pada CIC-IDS2017, Engelen dkk. [9] dan Rosay dkk. [10] menelaah masalah pembentukan data, sedangkan Lanvin dkk. [11] menunjukkan bahwa kesalahan perekaman dan pelabelan dapat mengubah hasil evaluasi. Liu dkk. [12] memperluas pemeriksaan ini ke CSE-CIC-IDS2018. Temuan tersebut membatasi sejauh mana penurunan kinerja dapat dikaitkan dengan perubahan trafik saja.

Catillo dkk. [13] mempertanyakan sejauh mana keberhasilan pada dataset publik mencerminkan kemajuan deteksi intrusi. Perbandingan trafik sintetis dengan trafik nyata [14] memperjelas perlunya menguji kondisi di luar data pengembangan. Dalam penelitian ini, kami memisahkan hari perekaman sebelum menghitung statistik prapemrosesan dan memeriksa irisan vektor fitur antarpanel. Kami juga menggunakan dua berkas CIC-DDoS2019 [15] sebagai pengujian eksternal. Cakupan dua berkas ini membatasi generalisasi hasil ke jenis serangan lain.

### 2.2 Penjelasan keputusan dan jenis kesalahan

SHAP [16] dan LIME [17] membantu menjelaskan prediksi individual. Dalam deteksi intrusi, Arreche dkk. [18] mengembangkan kerangka penjelasan model, sedangkan Gaspar dkk. [19] membandingkan penerapan LIME dan SHAP pada perceptron multilapis. Hu dkk. [20] menggunakan SHAP untuk menafsirkan prediksi XGBoost pada jaringan IoT. Tinjauan Mohale dan Obagbuwa [21] serta penerapan pada aliran data IoT oleh Alabbadi dan Bajaber [22] menempatkan interpretasi keputusan sebagai bagian dari evaluasi detektor.

Penjelasan untuk satu prediksi dan ringkasan perilaku model menjawab pertanyaan yang berbeda [23]. TreeSHAP memungkinkan kontribusi fitur pada prediksi individual dirangkum untuk model berbasis pohon [24]. Namun, dua kontribusi yang sama besar dan berlawanan tanda akan tampak identik jika hanya nilai absolutnya yang dilaporkan. Karena itu, kami memisahkan alarm palsu dari serangan yang terlewat dan mempertahankan tanda kontribusi pada setiap kelompok. Mengikuti kehati-hatian dalam menafsirkan relevansi fitur [25], kami menggunakan perubahan atribusi untuk menelusuri keputusan model tanpa menyimpulkan hubungan sebab akibat pada trafik.

### 2.3 Pergeseran distribusi dan pemilihan fitur

Penelitian tentang invariansi domain [26] dan penyeragaman fitur [27] membahas dua persoalan yang saling berkaitan. Kesamaan nama dan jumlah fitur memudahkan perbandingan antardataset, tetapi distribusi nilainya masih dapat berubah akibat komposisi serangan dan kondisi perekaman. Pendekatan Deep CORAL [28], misalnya, berupaya menyelaraskan statistik orde kedua antardomain. Penelitian kami mengukur pergeseran setiap fitur untuk menguji apakah informasi tersebut berguna saat memilih fitur bagi detektor.

Covert dkk. [29] menilai kontribusi global fitur berdasarkan kemampuannya mendukung prediksi. Hooker dkk. [30] mengevaluasi peringkat kepentingan dengan menghapus fitur dan melatih ulang model. Kedua gagasan ini memotivasi pengujian empiris atas peringkat SHAP. Kami membandingkan himpunan fitur berdimensi sama dengan pilihan acak, lalu menguji dampak penghapusan lima fitur teratas. Dengan cara ini, manfaat peringkat fitur dapat dinilai dari perubahan kinerja pada jaringan tujuan.

### 2.4 Model pembanding dan ketidakseimbangan kelas

Komposisi kelas dapat berubah ketika data latih diproses dengan teknik pengambilan sampel berlebih seperti SMOTE [31]. Kami mempertahankan komposisi kelas hasil pembentukan panel dan menggunakan implementasi scikit-learn [32] untuk Random Forest [33]. Sebagai pembanding berbasis penguatan bertahap, kami menggunakan XGBoost [34]. LightGBM [35] merupakan alternatif dalam keluarga model tersebut yang belum kami evaluasi.

Husain dkk. [36] meneliti XGBoost pada UNSW-NB15. Dokumentasi dan analisis statistik dataset tersebut [37], [38] penting untuk memahami perbedaan skema fitur dengan keluarga dataset CIC. Studi Verkerken dkk. [39] juga mengkaji generalisasi detektor dengan metode tanpa pengawasan. Ruang lingkup kami lebih khusus pada dua model terawasi yang diuji dalam dua arah transfer dengan skema fitur yang sama.

### 2.5 Ambang keputusan, adaptasi, dan celah penelitian

Koefisien korelasi Matthews (MCC) memperhitungkan keempat komponen matriks kebingungan [40]. Nilainya bergantung pada keputusan kelas, sehingga cara memilih ambang perlu diperhatikan saat menafsirkan hasil [41]. Jin dan Lee [42] mengkaji transfer ambang dan orientasi skor dalam evaluasi deteksi intrusi lintas dataset. Jeon dan Kim [43] membandingkan pilihan adaptasi dengan biaya label berbeda ketika urutan kedatangan data memengaruhi sampel yang tersedia.

Persoalan yang kami kaji adalah bagaimana menghubungkan perubahan kontribusi fitur dengan perubahan keputusan ketika beberapa strategi adaptasi diberi anggaran label yang sama. Kami membandingkan penggunaan label untuk penyesuaian ambang, pelatihan ulang, atau kombinasi keduanya. Untuk perbandingan model awal dan model yang dilatih ulang dengan data gabungan, kami melacak aliran yang sama agar serangan yang kembali terdeteksi dan serangan yang justru terlewat dapat dihitung secara terpisah.

**Tabel 1. Perbandingan fokus penelitian terdahulu dan penelitian ini.** Setiap baris merangkum pertanyaan yang relevan bagi rancangan eksperimen.

| Studi | Fokus | Hubungan dengan penelitian ini |
| --- | --- | --- |
| Liu dkk. [12] | Kesalahan pada dua dataset CIC | Audit label dan pembentukan panel mendahului interpretasi kesalahan. |
| Arreche dkk. [18] | Kerangka penjelasan NIDS | Kami memisahkan kontribusi fitur menurut keputusan benar dan salah. |
| Jin dan Lee [42] | Generalisasi, ambang dan orientasi skor | Kami menelusuri perpindahan keputusan dengan ID aliran tetap. |
| Jeon dan Kim [43] | Waktu kedatangan contoh dan biaya pelatihan ulang | Kami mengontrol bobot domain pada jumlah label target yang sama. |
| Penelitian ini | Diagnosis retrospektif EC-SHAP | Pemeringkatan, perubahan atribusi dan deteksi yang hilang dinilai bersama. |

## 3. Proposed Method

Kerangka *Error-Conditioned SHAP Diagnostic Framework* (EC-SHAP) menyusun lima tahap analisis. Pertama, kami membandingkan ROC-AUC dengan MCC, sensitivitas, tingkat alarm palsu dan distribusi skor untuk membedakan masalah pemeringkatan dari masalah ambang. Kedua, kami mengukur pergeseran distribusi fitur dengan Wasserstein dan KS serta perubahan distribusi atribusi bertanda. Ketiga, kami memisahkan TP, TN, FP dan FN agar kontribusi yang berlawanan tidak saling meniadakan. Keempat, kami mengevaluasi strategi adaptasi dengan anggaran label yang ditentukan sebelumnya. Kelima, kami mencocokkan ID aliran untuk mengukur deteksi yang pulih, hilang, tetap benar atau tetap terlewat.

Urutan ini menjelaskan cara membaca bukti. Untuk setiap strategi transfer, pelatihan model dan penetapan ambang hanya menggunakan bagian data yang diizinkan. Kontrol tambahan dirancang setelah hasil utama diketahui dan bersifat eksploratif. Keluaran EC-SHAP berupa diagnosis retrospektif atas keputusan model. Kerangka ini tidak melatih pengklasifikasi baru atau memilih strategi secara otomatis dari kesalahan pada hari uji.

Gambar 1 memperlihatkan dua rangkaian eksperimen yang menggunakan data uji yang sama dalam setiap arah transfer. Rangkaian pertama membandingkan penggunaan label target, sedangkan rangkaian kedua menguji manfaat pemilihan fitur. Keduanya dievaluasi secara terpisah agar pengaruh tiap strategi dapat ditelusuri.

![Bidirectional transfer and the two experimental comparisons](gambar5/fig1_method.png)

*Figure 1. The label allocation experiment compares B0–B5 using XGBoost and Random Forest. The feature selection experiment compares F0–F5 using XGBoost. Within each transfer direction, both experiments use the same target test flows. Only training data and permitted target inputs inform model selection.*

### 3.1 Diagnosis pemeringkatan dan keputusan pada ambang tertentu

Kami terlebih dahulu mengevaluasi model sumber tanpa adaptasi (B0). ROC-AUC mengukur kemampuan model mengurutkan skor serangan relatif terhadap trafik normal. Pada ambang keputusan yang digunakan, kami menghitung proporsi serangan yang terdeteksi dan proporsi trafik normal yang memicu alarm palsu. Perbandingan B0 dengan model yang hanya mengalami penyesuaian ambang (B1) menunjukkan seberapa jauh hasil deteksi dapat berubah ketika urutan skor dipertahankan.

Misalkan $s_i$ adalah probabilitas serangan yang diprediksi model untuk aliran $i$, $y_i=1$ menandai serangan, dan $y_i=0$ menandai trafik normal. Dengan ambang $\tau$, aturan keputusan dan dua ukuran kinerjanya adalah

$$
\widehat y_i(\tau)=\mathbf{1}\{s_i\geq\tau\},\qquad
\mathrm{TPR}=\frac{TP}{TP+FN},\qquad
\mathrm{FPR}=\frac{FP}{FP+TN}.
\tag{1}
$$

Fungsi indikator $\mathbf{1}$ bernilai satu jika syaratnya terpenuhi dan nol jika tidak. $TP$ dan $FN$ menghitung serangan yang terdeteksi dan terlewat, sedangkan $FP$ dan $TN$ menghitung aliran normal yang memicu alarm dan yang dikenali dengan benar. TPR juga disebut *recall*. Keempat hitungan tersebut bergantung pada $\tau$.

Untuk mengukur pemeringkatan, kami membandingkan setiap skor serangan dengan setiap skor trafik normal. Jika $P$ dan $N$ masing-masing adalah himpunan indeks serangan dan trafik normal, maka

$$
\mathrm{AUC}=
\frac{\displaystyle\sum_{i\in P}\sum_{j\in N}
\left(\mathbf{1}\{s_i>s_j\}+\tfrac12\mathbf{1}\{s_i=s_j\}\right)}
{|P|\,|N|}.
\tag{2}
$$

Pasangan dengan skor sama memperoleh setengah bobot. Persamaan (2) menjelaskan mengapa B0 dan B1 memiliki AUC yang sama meskipun TPR dan FPR pada persamaan (1) dapat berubah [41]. Untuk menilai keputusan biner dengan memperhitungkan kedua kelas, kami menggunakan koefisien korelasi Matthews [40].

$$
\mathrm{MCC}(\tau)=
\frac{TP\cdot TN-FP\cdot FN}
{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}}.
\tag{3}
$$

Jika penyebut pada persamaan (3) bernilai nol, implementasi menetapkan MCC sebesar nol untuk pelaporan. Pada tahap penyesuaian ambang, kandidat ambang yang menghasilkan prediksi konstan dikeluarkan sebelum optimasi.

### 3.2 Pergeseran distribusi dan atribusi fitur

Kami membandingkan perubahan nilai fitur dengan perubahan kontribusinya terhadap skor model. Jarak Wasserstein dan statistik Kolmogorov–Smirnov (KS) menggambarkan perbedaan distribusi setiap fitur antara sumber dan target. Secara terpisah, kami melatih pengklasifikasi untuk membedakan asal data. Kemampuan model ini mengenali asal suatu aliran memberikan ukuran keterpisahan kedua domain.

Misalkan $\widehat F_{S,j}$ dan $\widehat F_{T,j}$ adalah fungsi distribusi kumulatif empiris fitur $j$ pada sampel awal sumber dan target. Kami menormalkan jarak Wasserstein orde satu dengan simpangan baku populasi fitur pada seluruh data latih sumber, $\sigma_{S,j}$. Pembagi $d_j$ bernilai $\sigma_{S,j}$ jika positif dan satu jika fitur tersebut konstan.

$$
\begin{aligned}
W_j &= \frac{1}{d_j}\int_{-\infty}^{\infty}
\left|\widehat F_{S,j}(u)-\widehat F_{T,j}(u)\right|\,du,\\
\mathrm{KS}_j &= \sup_u
\left|\widehat F_{S,j}(u)-\widehat F_{T,j}(u)\right|.
\end{aligned}
\tag{4}
$$

$W_j$ mengukur luas antara kedua kurva distribusi setelah normalisasi, sedangkan $\mathrm{KS}_j$ mengukur selisih vertikal terbesar. Kedua ukuran dapat dihitung tanpa label serangan target.

Untuk model XGBoost $m$, TreeSHAP menguraikan skor mentah $f_m(x_i)$ dalam satuan *log-odds* menjadi nilai dasar $\phi_0^{(m)}$ dan kontribusi setiap fitur $\phi_j^{(m)}(x_i)$ [16, 24]. Probabilitas yang digunakan pada persamaan (1) diperoleh melalui fungsi logistik.

$$
f_m(x_i)=\phi_0^{(m)}+\sum_{j=1}^{76}\phi_j^{(m)}(x_i),
\qquad s_i^{(m)}=\frac{1}{1+\exp[-f_m(x_i)]}.
\tag{5}
$$

Untuk kelompok aliran $G$ yang tidak kosong, kami membedakan kepentingan fitur $I_j^{(m)}(G)$ dari rata-rata kontribusi bertanda $A_j^{(m)}(G)$.

$$
\begin{aligned}
I_j^{(m)}(G)&=\frac{1}{|G|}\sum_{i\in G}\left|\phi_j^{(m)}(x_i)\right|,\\
A_j^{(m)}(G)&=\frac{1}{|G|}\sum_{i\in G}\phi_j^{(m)}(x_i).
\end{aligned}
\tag{6}
$$

Nilai $I_j$ menunjukkan besarnya kontribusi tanpa memandang arah. Nilai $A_j$ yang positif menunjukkan bahwa fitur tersebut rata-rata menaikkan skor mentah serangan pada kelompok yang diperiksa. Kami menghitungnya secara terpisah untuk alarm palsu dan serangan yang terlewat agar kontribusi yang berlawanan arah tidak saling meniadakan.

Untuk menilai pergeseran kontribusi fitur pada model B0 yang tetap, misalkan $\widehat H_{S,j}$ dan $\widehat H_{T,j}$ adalah fungsi distribusi kumulatif empiris dari atribusi bertanda pada sampel latih sumber dan uji target. Kolom *W SHAP* dalam hasil penelitian dihitung sebagai

$$
W^{\mathrm{SHAP}}_j=\int_{-\infty}^{\infty}
\left|\widehat H_{S,j}(u)-\widehat H_{T,j}(u)\right|\,du.
\tag{7}
$$

Jarak pada persamaan (7) tetap dalam satuan *log-odds*. Sampel target pada persamaan (4) berasal dari data awal, sedangkan persamaan (7) memakai hari uji untuk analisis setelah prediksi. Hanya $W_j$ dari persamaan (4) yang digunakan dalam pemilihan fitur berbasis pergeseran.

Gambar 2 memperlihatkan cara menghitung perubahan keputusan untuk setiap aliran serangan. Dua model dapat mendeteksi jumlah serangan yang sama meskipun serangan yang berhasil dikenali berbeda. Pencocokan ID aliran memungkinkan kami menghitung deteksi yang pulih dan yang hilang secara terpisah.

Pada himpunan serangan $P$ yang sama, tuliskan $b_i$ dan $c_i$ sebagai keputusan biner B0 dan B3 pada ambang 0,5. B3 dalam analisis ini menggunakan 500 label target. Jumlah deteksi yang pulih ($R$) dan hilang ($L$) memenuhi

$$
R=\sum_{i\in P}(1-b_i)c_i,\qquad
L=\sum_{i\in P}b_i(1-c_i),\qquad
TP_{\mathrm{B3}}-TP_{\mathrm{B0}}=R-L.
\tag{8}
$$

Jika $R=L$, jumlah serangan yang terdeteksi tetap sama. Jika keduanya positif, sebagian serangan yang terdeteksi oleh B0 digantikan oleh serangan lain yang baru terdeteksi oleh B3. Hitungan ini menggunakan seluruh serangan pada panel uji, sedangkan penjelasan TreeSHAP per kelompok menggunakan sampel yang dijelaskan pada Subbab 4.3.

![Four possible outcomes for the same attack flow before and after adaptation](gambar5/fig2_transitions.png)

*Figure 2. Rows show the initial decision (B0) and columns show the decision after joint training (B3). The off-diagonal cells distinguish recovered detections from lost detections. Cell size does not represent frequency.*

### 3.3 Pengujian manfaat pemilihan fitur

Kami menguji apakah fitur yang berperan besar pada model sumber tetap bermanfaat ketika distribusinya bergeser. Kami membandingkan pemilihan berdasarkan kepentingan fitur, besarnya pergeseran, serta gabungan kedua peringkat tersebut. Setiap strategi dibandingkan dengan pemilihan acak pada jumlah fitur yang sama. Sebagai pengujian tambahan, kami menghapus lima fitur dengan peringkat SHAP tertinggi dan mengukur kembali kinerja model.

Misalkan $g_j$ adalah *gain* fitur $j$ pada XGBoost sumber dan $I_{S,j}$ adalah kepentingan absolut pada persamaan (6) untuk sampel latih sumber dengan model B0. Untuk strategi F4, kami menggunakan jumlah peringkat

$$
r_j=\operatorname{rank}_{\downarrow}(I_{S,j})
   +\operatorname{rank}_{\uparrow}(W_j).
\tag{9}
$$

Pada urutan pertama, fitur dengan kepentingan terbesar mendapat peringkat satu. Pada urutan kedua, peringkat satu diberikan kepada fitur dengan pergeseran terkecil. Fitur dengan nilai yang sama pada satu urutan mendapat peringkat rata-rata. Kedua peringkat berbobot sama. Jika $\operatorname{TopMin}_k$ memilih indeks dari $k$ nilai terkecil, himpunan fitur untuk empat strategi deterministik adalah

$$
\begin{aligned}
\mathcal F_1(k)&=\operatorname{TopMin}_k(-g),&
\mathcal F_2(k)&=\operatorname{TopMin}_k(-I_S),\\
\mathcal F_3(k)&=\operatorname{TopMin}_k(W),&
\mathcal F_4(k)&=\operatorname{TopMin}_k(r).
\end{aligned}
\tag{10}
$$

Kami menguji $k\in\{5,10,20\}$. F0 mempertahankan seluruh 76 fitur dan F5 mengambil $k$ fitur pertama dari permutasi acak untuk setiap benih. Kontrol penghapusan memakai komplemen $\mathcal F_2(5)$ sehingga tersisa 71 fitur. Seluruh model pada percobaan pemilihan fitur dilatih dengan data sumber dan dievaluasi pada ambang 0,5.

### 3.4 Adaptasi dengan anggaran label terbatas

Di antara model sumber tanpa label target (B0) dan model yang menggunakan seluruh data latih target (B5), kami membandingkan empat cara menggunakan anggaran label yang sama. B1 menggunakan seluruh label target untuk menyesuaikan ambang model sumber. B2 melatih model hanya dengan data target berlabel, sedangkan B3 menggabungkannya dengan data sumber. B4 membagi label target antara pelatihan gabungan dan penyesuaian ambang. Dengan membandingkan B2 dan B3, kami dapat menilai apakah penyertaan data sumber membantu deteksi ketika jumlah label target tetap.

Untuk anggaran $n$ label target, misalkan $n_{\mathrm{latih}}$ dan $n_{\mathrm{kal}}$ menyatakan jumlah label target untuk pelatihan dan penyesuaian ambang. Kedua kelompok tidak beririsan dan memenuhi $n_{\mathrm{latih}}+n_{\mathrm{kal}}=n$. Alokasinya adalah

$$
(n_{\mathrm{latih}},n_{\mathrm{kal}})=
\begin{cases}
(0,n), & \mathrm{B1},\\
(n,0), & \mathrm{B2},\ \mathrm{B3},\\
(\lfloor 4n/5\rfloor,n-\lfloor 4n/5\rfloor), & \mathrm{B4}.
\end{cases}
\tag{11}
$$

Pada B1 dan B4, misalkan $C$ adalah himpunan indeks penyesuaian ambang dan $U_C$ adalah himpunan skor unik pada $C$. Kami hanya mempertimbangkan ambang yang menghasilkan kedua kelas prediksi. Dari kandidat tersebut kami memilih ambang terbesar di antara semua ambang yang memaksimalkan MCC pada data penyesuaian ambang.

$$
\begin{aligned}
\mathcal T_C &= \left\{t\in U_C:
0<\sum_{i\in C}\mathbf{1}\{s_i\ge t\}<|C|\right\},\\
\tau^\star &= \max\left(\underset{t\in\mathcal T_C}{\arg\max}\;
\mathrm{MCC}_{C}(t)\right).
\end{aligned}
\tag{12}
$$

Jika semua skor sama atau label penyesuaian ambang hanya mencakup satu kelas, kami menggunakan $\tau^\star=0{,}5$. Nilai ambang ditetapkan sebelum evaluasi pada hari uji. Dengan demikian, label uji tidak ikut menentukan ambang.

### 3.5 Pembobotan domain dan perubahan keputusan

Pada B3, sebanyak 500 dari 50.500 aliran latih berasal dari target. Untuk memisahkan pengaruh rasio sampel dari pengaruh penyertaan sumber, B6 menggunakan data dan prapemrosesan B3 dengan fungsi kerugian empiris berbobot

$$
\mathcal{L}_{\lambda}=\frac{1-\lambda}{N_s}\sum_{i=1}^{N_s}\ell_i^s+
\frac{\lambda}{N_t}\sum_{i=1}^{N_t}\ell_i^t .
\tag{13}
$$

Di sini $N_s$ dan $N_t$ menyatakan jumlah aliran sumber dan target, sedangkan $\ell_i$ adalah kerugian klasifikasi per aliran. Bobot sampel dalam implementasi dikalikan $N_s+N_t$ agar jumlah bobot tetap sama dengan B3. Kami menetapkan $\lambda\in\{0{,}25;0{,}50;0{,}75\}$ sebelum menjalankan kontrol dan melaporkan semuanya. Bobot 0,50 memberikan massa yang sama bagi kedua domain.

Untuk pasangan keputusan awal dan akhir, $N_{a\to b}$ menyatakan jumlah aliran yang beralih dari kategori $a$ ke $b$. Tingkat pemulihan (RR) dan kehilangan deteksi (DLR) menggunakan kelompok awal yang berbeda.

$$
\mathrm{RR}=\frac{N_{\mathrm{FN}\to\mathrm{TP}}}{N_{\mathrm{FN,awal}}},\qquad
\mathrm{DLR}=\frac{N_{\mathrm{TP}\to\mathrm{FN}}}{N_{\mathrm{TP,awal}}}.
\tag{14}
$$

Jika penyebut nol, rasio tidak terdefinisi (NA). Untuk trafik normal, kami menghitung FP yang menjadi TN dan TN yang menjadi FP. Pada aliran yang sama, selisih margin mentah dua model dapat diuraikan menjadi perubahan nilai dasar dan jumlah perubahan atribusi.

$$
m_{\mathrm{akhir}}(x)-m_{\mathrm{awal}}(x)=
\Delta\phi_0+\sum_{j=1}^{76}\Delta\phi_j(x).
\tag{15}
$$

Identitas ini berlaku pada skala log-odds. Perubahan atribusi mencerminkan perbedaan model dan acuan penjelasan. Besarnya tidak mengidentifikasi efek kausal fitur.

## 4. Experimental Setup

### 4.1 Pembentukan panel lintas hari dan audit data

CIC-IDS2017 (17) dan CSE-CIC-IDS2018 (18) bergantian menjadi sumber dan target. Di setiap arah, pool awal sumber menjadi data latih dan pool awal target tersedia untuk adaptasi. Hari uji sumber mengukur transfer lintas hari dalam dataset yang sama. Hari uji target tetap sama untuk seluruh strategi dalam satu arah. Dua berkas CIC-DDoS2019 [15] menjadi pengujian eksternal terpisah. Kami hanya menggunakan 76 kolom yang tersedia pada ketiga panel setelah penyeragaman nama, tanpa pemetaan semantik antar-ekstraktor. Port tujuan, protokol, waktu, label, dan salinan panjang header dikeluarkan dari prediktor. Label *benign* dikodekan 0 dan serangan 1.

**Tabel 2. Pembentukan panel.** Unik menghitung kandidat sebelum penghapusan irisan dan pembatasan akhir. Irisan menghitung kandidat yang muncul di panel terdahulu. Kolom terakhir menghitung sel fitur yang perlu diimputasi.

| Panel | Hari atau berkas | Unik | Irisan | N akhir | Serangan | Sel kosong |
|---|---|---:|---:|---:|---:|---:|
| 17 awal | Senin–Kamis | 261097 | 0 | 50000 | 5436 | 50 |
| 18 awal | 14–15 Februari | 91497 | 119 | 50000 | 4596 | 230 |
| 17 uji | Jumat | 141067 | 1701 | 20000 | 5243 | 24 |
| 18 uji | 16 Februari | 44669 | 35 | 20000 | 9326 | 0 |
| 19 eksternal | 03-11/Portmap dan UDPLag | 15997 | 0 | 15997 | 14177 | 116 |

Gambar 3 membandingkan proporsi serangan setelah pembentukan panel. Kedua panel uji memuat jumlah aliran yang sama, tetapi proporsi serangan pada hari uji 2018 lebih tinggi daripada pada hari uji 2017.

![Benign and attack flows in the initial, test and external panels](gambar5/fig3_panels.png)

*Figure 3. Attack prevalence rises from 10.87% to 26.22% between the initial and test panels for 2017 and from 9.19% to 46.63% for 2018. Percentages describe the retained samples in Table 2. The 2019 panel is reserved for external evaluation.*

Kami menetapkan berkas berdasarkan hari sebelum menghitung statistik apa pun. Setelah membuang baris tanpa label dan header berulang, tiap baris mendapat prioritas acak (seed 2404). Kami mengambil paling banyak 60.000 baris per berkas, menggabungkannya menurut panel, lalu menyimpan kemunculan pertama menurut urutan prioritas untuk setiap hash 64-bit dari 76 nilai float32 tanpa label. Nilai tak hingga dan nonnumerik diperlakukan sebagai kosong. Panel diproses menurut urutan Tabel 2, dengan batas 50.000 untuk pool awal dan 20.000 untuk uji. Program memeriksa kembali agar tidak ada ID bersama. Pemeriksaan tambahan sesudah imputasi median sumber juga menemukan nol irisan antara uji target dan kedua pool awal pada skema lengkap di kedua arah. Vektor yang sama setelah reduksi dimensi, kemiripan antarsesi, dan dependensi antaraliran masih mungkin terjadi. Pengambilan per berkas dan deduplikasi mengubah prevalensi sehingga hasil berlaku untuk panel ini.

### 4.2 Konfigurasi model dan alokasi label

Kami menggunakan Random Forest (RF) [32, 33] dengan 60 pohon, kedalaman maksimum 14 dan minimal dua observasi per daun, serta XGBoost (XGB) [34] dengan 60 pohon, kedalaman 5, laju belajar 0,1, proporsi baris dan kolom 0,85 serta algoritme histogram. Hiperparameter tetap untuk setiap arah. Kami tidak menerapkan penskalaan atau SMOTE [31]. Median dihitung dari latih sumber untuk semua model yang memakai sumber. Model khusus target memakai hanya data latih target yang diizinkan. Jika seluruh kolom kosong, nilai pengganti adalah nol.

**Tabel 3. Akses label target.** Sumber penuh terdiri atas 50.000 observasi. Nilai n adalah 50, 250, 500, 2.500 atau 5.000 label (0,1%, 0,5%, 1%, 5% atau 10% dari pool target). Pengacakan tanpa stratifikasi menghasilkan subset bertingkat yang sama untuk semua metode pada setiap seed.

| Kode | Pelatihan | Penyesuaian ambang | Total label target |
|---|---|---|---:|
| B0 | Sumber | Tidak | 0 |
| B1 | Sumber beku | n | n |
| B2 | Target n | Tidak | n |
| B3 | Sumber dan target n, dilatih ulang | Tidak | n |
| B4 | Sumber dan 80% dari n | Sisa 20% terpisah | n |
| B5 | Seluruh pool awal target | Tidak | 50000 |
| B6 | Sumber dan 500 target berbobot (XGB) | Tidak | 500 |

Gambar 4 menggunakan anggaran 500 label sebagai contoh. Perbandingan B2 dan B3 mempertahankan jumlah label target yang digunakan untuk pelatihan, sedangkan B4 menyisihkan sebagian label untuk penyesuaian ambang.

![Allocation of 500 target labels to training and threshold adjustment](gambar5/fig4_budget.png)

*Figure 4. B1 uses all 500 target labels for threshold adjustment. B2 trains on target data alone, whereas B3 also uses source data. B4 reserves 100 labels for threshold adjustment and uses the remaining 400 for joint training. B0 and B5 are reference models outside this budget comparison (Table 3).*

Skor minimal τ menghasilkan prediksi serangan. Ambang baku 0,5 diganti pada B1 dan B4 dengan skor unik yang memaksimalkan Matthews correlation coefficient (MCC) pada bagian penyesuaian ambang. Kandidat diperiksa dari skor tertinggi ke terendah, dengan mengabaikan prediksi konstan. Jika seri, ambang terbesar dipilih. Satu kelas atau skor konstan mengembalikan τ ke 0,5. Kalibrasi di sini mengubah titik keputusan tanpa mengubah urutan skor. B4 sekaligus mengurangi data latih dan menyesuaikan ambang. B5 merupakan referensi dengan label penuh yang juga menghadapi perubahan hari.

### 4.3 Prosedur pengukuran pergeseran dan atribusi TreeSHAP

Untuk tiap seed kami mengambil 4.000 baris latih sumber dan 4.000 baris pool target tanpa menggunakan label serangan target. Untuk fitur j, W adalah jarak Wasserstein orde satu dibagi simpangan baku populasi latih sumber (pembagi satu jika konstan). KS adalah selisih absolut maksimum dua fungsi distribusi empiris. XGB terpisah memprediksi identitas domain pada 6.000 baris gabungan yang diacak, lalu diuji pada 2.000 sisanya. AUC domain mengukur keterpisahan kedua pool. Analisis ini tidak mengidentifikasi perubahan distribusi label bersyarat secara langsung.

Kami menghitung TreeSHAP [16, 24] dengan opsi `pred_contribs=True` bawaan XGBoost. Bobot lintasan pohon yang dipelajari saat pelatihan menjadi acuan, tanpa matriks latar eksternal. Program memeriksa bahwa bias ditambah jumlah atribusi sama dengan margin mentah (log-odds serangan) hingga toleransi numerik. Kontribusi positif menaikkan margin. Kepentingan global I adalah rerata nilai absolut atribusi pada 1.000 observasi acak latih sumber atau 1.000 observasi acak uji target tanpa pengembalian. W SHAP membandingkan distribusi atribusi **bertanda** sumber dan target pada model B0 yang sama dalam satuan log-odds.

Kami mengevaluasi B0 dan B3 dengan 500 label pada indeks uji target yang sama. Untuk setiap kelas, TP, TN, FP, FN dan FN yang beralih ke TP, kami mengambil hingga 256 observasi acak tanpa pengembalian per kelompok berdasarkan keputusan awal. Tiap kelompok memakai ID yang sama untuk kedua model. Contoh individual memakai observasi pertama hasil undian. Acuan pohon ikut berubah setelah pelatihan ulang sehingga perbedaan atribusi bersifat deskriptif. Kami tidak membandingkan besaran SHAP XGB dengan RF. Atribusi uji hanya dipakai setelah prediksi, terpisah dari pemilihan fitur.

### 4.4 Konfigurasi eksperimen ablasi fitur

XGB dilatih ulang pada k ∈ {5, 10, 20} dengan ambang 0,5. F0 memakai seluruh 76 fitur. F1 mengurutkan *gain* menurun, F2 mengurutkan I sumber menurun, F3 mengurutkan W menaik dan F4 meminimalkan jumlah peringkat I menurun serta W menaik dengan bobot sama. F5 memakai satu permutasi acak per seed dengan k yang sama. F3 dan F4 memerlukan akses fitur target tanpa label. Kontrol tambahan membuang lima fitur teratas F2 dan mempertahankan 71 fitur. Tidak ada label uji untuk memilih fitur atau k.

### 4.5 Metrik evaluasi dan analisis ketidakpastian

MCC [40] menjadi ukuran utama dan diberi nilai nol jika penyebutnya nol. Kami juga melaporkan ROC-AUC, average precision (AP), F1 berbobot prevalensi (F1w), sensitivitas (TPR) dan tingkat alarm palsu (FPR). Semua rerata memakai seed 42, 1, 7, 123 dan 2024. Notasi ± h menyatakan setengah lebar interval kepercayaan 95% berbasis t dengan empat derajat bebas. Untuk perbandingan berpasangan, h dihitung dari selisih per seed dan Cohen dz dari rerata selisih dibagi simpangan bakunya. Kami menerapkan koreksi Holm atas uji t dua sisi secara terpisah untuk 12 kontras adaptasi pada n = 500 dan 12 kontras seleksi fitur. Jika variasi selisih nol, dz tidak didefinisikan dan p diatur ke satu secara konservatif.

Semua korelasi peringkat Spearman memakai 76 fitur termasuk peringkat seri. Stabilitas S adalah rerata korelasi sepuluh pasangan seed pada kondisi yang sama. Perubahan peringkat dari B0 ke B3 dihitung dalam setiap seed. Panel uji dan pembagian hari tetap, sehingga kelima seed hanya menggambarkan variasi pengacakan dan pelatihan. Interval individual tidak dikoreksi untuk perbandingan ganda. Dengan lima pengamatan, inferensi bersifat eksploratif.

### 4.6 Protokol kontrol tambahan

Kami membatasi kontrol tambahan pada XGB dengan lima benih yang sama. Untuk audit 2018, kami mencocokkan kembali label keluarga dengan kelas biner pada panel awal dan uji, menghitung ulang hash vektor berurutan, memeriksa urutan kelas probabilitas, lalu mereplikasi MCC, ROC-AUC, TP dan FP B0–B4 pada anggaran 500 label untuk kedua arah. Sebagai pemeriksaan terpisah, kami membagi panel 16 Februari secara acak terstratifikasi 80:20. Model yang dilatih pada bagian 80% hanya digunakan untuk audit kemampuan belajar dalam hari yang sama.

Untuk 21 Februari, 22 Februari dan 2 Maret 2018, kami mengambil hingga 60.000 kandidat per hari berdasarkan prioritas acak dengan benih 2405 yang diinisialisasi ulang per hari. Setelah deduplikasi dan penghapusan irisan dengan lima panel awal serta hari tambahan sebelumnya, kami mempertahankan 20.000 aliran pertama per hari. Model dan ambang dari arah 17→18 tetap dibekukan. Setiap hari dilaporkan terpisah.

Kontrol A0 memakai 76 fitur. A1–A5 menghapus lima fitur berdasarkan SHAP tertinggi, SHAP terendah, pilihan acak, Wasserstein tertinggi dan gain tertinggi, secara berurutan. A3 memakai 20 himpunan per benih. Semua kontrol mempertahankan urutan relatif kolom semula. Dalam eksperimen awal, kolom yang tersisa diurutkan menurut SHAP. Perbedaan urutan dapat memengaruhi pengambilan sampel kolom oleh XGB.

Kami memilih B3 untuk dibandingkan dengan B0 karena keduanya memakai imputasi sumber dan ambang 0,5. B2 menjadi pembanding dengan imputasi target. Kami mengambil paling banyak 256 aliran per jenis transisi dan benih untuk atribusi berbasis lintasan pohon. Untuk menguji sensitivitas acuan B0 dan B3, kami juga mengambil paling banyak 16 aliran per transisi serangan dan benih. Kedua model menjelaskan aliran yang persis sama dengan 100 baris latih sumber sebagai latar bersama. Kami menghitung nilai Shapley intervensional dengan menjumlahkan kontribusi setiap daun berdasarkan peluang urutan fitur dan merata-ratakannya terhadap latar. Pada uji implementasi dengan empat fitur, selisih absolut maksimum terhadap enumerasi seluruh 16 koalisi fitur kurang dari $3\times 10^{-7}$. Rekonstruksi margin diperiksa dengan toleransi absolut $3\times 10^{-5}$. Acuan bersama menyamakan distribusi pembanding, tetapi nilai dasar tetap dapat berbeda karena fungsi prediksi berubah.

Untuk membandingkan metode pada benih yang sama, kami menghitung selisih MCC sebelum pembulatan. Pada A3, kami merata-ratakan 20 penghapusan acak dalam setiap benih sebelum menghitung selisih. Kami melakukan uji dua sisi dengan seluruh 32 pembalikan tanda selisih lima benih dan statistik nilai mutlak rerata. Analisis eksploratif ini terpisah dari uji pada Lampiran A. Hasilnya bersyarat pada panel tetap.

## 5. Results and Discussion

### 5.1 RQ1 — Pemeringkatan dan keputusan pada hari yang berbeda

**Tabel 4. Rerata lima seed.** *Within* menguji model sumber pada hari uji sumber, *external* pada panel 2019. B0–B5 diuji pada hari uji target. B1–B4 menggunakan 500 label. B5 setara dengan *within* arah sebaliknya. Angka 0,000 dapat berasal dari pembulatan. Tabel menggunakan titik desimal.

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

**Audit hasil ekstrem 2018.** Label benign dipetakan ke 0 dan keluarga serangan ke 1. Urutan kelas XGB adalah 0 lalu 1, sehingga kolom kedua menyatakan skor serangan. Hash 76 fitur dan hasil replikasi sesuai dengan artefak awal. Pemeriksaan ini menguji konsistensi internal panel. Kesetaraan satuan dan implementasi ekstraktor antarversi belum dapat dipastikan hanya dari nama kolom.

Pada 16 Februari, 9.321 dari 9.326 serangan merupakan Hulk dan lima lainnya SlowHTTPTest. Untuk B2, rerata median skor per benih adalah 0,897 untuk trafik normal, 0,379 untuk Hulk dan 0,196 untuk SlowHTTPTest. Pada ambang 0,5, rata-rata 98,7% trafik normal dan 6,0% Hulk diprediksi sebagai serangan. Tidak ada SlowHTTPTest yang terdeteksi, tetapi lima kasus terlalu sedikit untuk generalisasi. Pembalikan urutan skor B2 menghasilkan ROC-AUC $1-0{,}060=0{,}940$ secara retrospektif. Kami tidak menggunakan label uji untuk mengubah orientasi model.

Pada pemisahan acak dalam hari yang sama, ROC-AUC XGB melebihi 0,999 pada kelima benih. Sebaliknya, pelatihan B5 pada seluruh pool 14–15 Februari menghasilkan ROC-AUC 0,321 untuk XGB dan 0,078 untuk RF. Pemisahan acak dapat mempertemukan trafik yang sangat mirip pada kedua bagian. Kontras ini konsisten dengan perubahan komposisi serangan antarhari, tetapi tidak memisahkan pengaruh hari, keluarga serangan dan proses pencatatan. Pada 24 dari 480 baris evaluasi utama, prediksi konstan membuat penyebut MCC nol. Nilai pelaporan untuk baris tersebut adalah nol.

### 5.2 RQ2 — Apakah model mengandalkan fitur yang bergeser?

**Tabel 5. Keterpisahan domain, korelasi peringkat dan MCC ablasi XGB.** S dilaporkan sebagai rerata (minimum–maksimum) antarpasangan seed. Kolom F0 dan penghapusan fitur memakai MCC ± h.

| Arah | AUC domain | ρ(I,W) | ρ(B0,B3) | S sumber | S B0 | S B3 | F0 | Tanpa 5 teratas |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 17→18 | 0.996 | 0.452 | 0.892 | 0.894 (0.871–0.946) | 0.862 (0.833–0.924) | 0.886 (0.854–0.918) | 0.057 ± 0.083 | 0.128 ± 0.004 |
| 18→17 | 0.997 | 0.346 | 0.754 | 0.826 (0.701–0.888) | 0.838 (0.733–0.884) | 0.865 (0.817–0.928) | -0.208 ± 0.033 | -0.007 ± 0.008 |

**Tabel 6. Lima fitur terpenting di sumber per arah.** I B0 dan I B3 dihitung di uji target. W dan KS membandingkan pool awal. W SHAP membandingkan sumber dan hari uji target untuk B0.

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

![Kepentingan sumber dan pergeseran fitur pada dua arah transfer](gambar5/p5_shift_day.png)

*Gambar 5. Setiap titik mewakili satu fitur. Sumbu horizontal memakai ln(1 + W) untuk mengurangi pengaruh nilai ekstrem. Warna menunjukkan jarak distribusi atribusi. Titik yang berimpit dapat mewakili beberapa fitur.*

AUC domain sedikitnya 0,996 menunjukkan bahwa model mudah membedakan asal data. Hubungan peringkat I dan W positif pada kedua arah. Akan tetapi, perubahan nilai fitur dan perubahan kontribusinya tidak selalu sejalan. Pada 17→18, W untuk `init_win_bytes_forward` hanya 0,226 tetapi W SHAP mencapai 0,906. Pada 18→17, `bwd packet length std` memiliki W 1,082 dengan W SHAP 0,136. Kedua ukuran juga memakai hari target berbeda sehingga selisihnya tidak mengisolasi respons model terhadap satu fitur.

**Tabel 7. Fitur dominan menurut kelas dan keputusan awal XGB.** Pasangan angka menunjukkan rerata absolut dan rerata bertanda dalam log-odds. Setiap seed dengan kelompok tidak kosong mendapat bobot sama. N adalah ukuran kelompok sebelum pengambilan sampel. Kolom B3 mengikuti anggota kelompok B0, termasuk yang berubah keputusan.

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

### 5.3 RQ3 — Uji seleksi dan penghapusan fitur

**Tabel 8. MCC ± h untuk seleksi fitur XGB tanpa label target.** F1 menggunakan gain, F2 menggunakan SHAP, F3 memilih W rendah, F4 menggabungkan SHAP dan W, serta F5 memilih secara acak. F0 tercantum pada Tabel 5.

| Arah | k | F1 | F2 | F3 | F4 | F5 |
| --- | --- | --- | --- | --- | --- | --- |
| 17→18 | 5 | 0.017 ± 0.056 | -0.004 ± 0.004 | 0.000 ± 0.000 | 0.026 ± 0.044 | 0.031 ± 0.095 |
| 17→18 | 10 | 0.140 ± 0.034 | 0.006 ± 0.016 | 0.000 ± 0.000 | 0.068 ± 0.009 | 0.082 ± 0.073 |
| 17→18 | 20 | 0.064 ± 0.070 | 0.053 ± 0.090 | 0.000 ± 0.000 | 0.027 ± 0.042 | 0.081 ± 0.097 |
| 18→17 | 5 | -0.223 ± 0.162 | -0.122 ± 0.100 | 0.000 ± 0.000 | 0.008 ± 0.132 | -0.011 ± 0.036 |
| 18→17 | 10 | -0.120 ± 0.065 | -0.106 ± 0.025 | 0.000 ± 0.000 | 0.034 ± 0.106 | 0.063 ± 0.157 |
| 18→17 | 20 | -0.213 ± 0.051 | -0.176 ± 0.067 | -0.040 ± 0.027 | -0.029 ± 0.019 | -0.007 ± 0.050 |

Pada 17→18 dengan sepuluh fitur, F2 tertinggal 0,134 dari F1 (p Holm = 0,0121). F4 tidak konsisten mengungguli F5 pada kedua arah. Seleksi berdasarkan W rendah saja menghasilkan MCC mendekati nol pada kebanyakan konfigurasi. Fitur yang serupa distribusinya dapat membawa sedikit informasi untuk membedakan kelas.

Penghapusan lima fitur SHAP teratas meningkatkan rerata MCC dari 0,057 ke 0,128 dan dari −0,208 ke −0,007. Nilai akhir arah kedua masih dekat nol. Karena model dilatih ulang, perubahan itu mencakup interaksi dan substitusi antarprediktor. Pada kontrol dengan urutan kolom tetap (Tabel A3), A1 mencapai MCC 0,127 dan −0,002, dibandingkan dengan 0,074 dan −0,202 untuk A3. Pada arah balik, penghapusan berdasarkan gain mencapai 0,008. Selisih terhadap pilihan acak tidak menunjukkan keunggulan khusus SHAP atas semua peringkat lain. Simpangan baku MCC untuk 100 pelatihan acak per arah adalah 0,066 dan 0,056. Himpunan ini berbagi panel dan benih sehingga tidak diperlakukan sebagai 100 replikasi independen.

### 5.4 RQ4 — Adaptasi dengan anggaran label terbatas

**Tabel 9. MCC ± h menurut jumlah label target.** Tiap baris memakai total label yang sama untuk empat strategi.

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

![Kurva MCC untuk empat strategi adaptasi dan acuan B0](gambar5/p5_budget_day.png)

*Gambar 6. Rerata MCC per anggaran. Jarak antartitik menunjukkan urutan anggaran. Garis putus-putus menunjukkan B0.*

Pada 17→18 dengan 500 label, XGB B2 hampir membalik keputusan yang diharapkan (MCC −0,930, TPR 0,060 dan FPR 0,987). Penambahan sumber dalam B3 memberi selisih positif 0,977 tetapi hanya menghasilkan MCC 0,046. B4 mencapai 0,630 dengan variasi besar. MCC untuk seed 42, 1, 7, 123 dan 2024 berturut-turut 0,966, 0,955, 0,941, 0,287 dan 0,000. Pada seed terakhir, seluruh observasi diprediksi normal meskipun AUC sebesar 0,993. Rerata B4 turun menjadi −0,049 pada 2.500 label. Kurva ini tidak menunjukkan pemulihan yang konsisten ketika jumlah label bertambah.

Pada 18→17, B2 mengungguli B3 dengan 500 label pada XGB dan RF. Penalti rerata akibat penggabungan sumber masing-masing 0,374 dan 0,244, dengan p Holm 0,0236 dan 0,0306. Pada 5.000 label RF, selisih rerata kedua strategi tinggal sekitar 0,001. Dampak pencampuran sumber bergantung pada komposisi data dan model. Data ini tidak mengisolasi mekanisme penyebab transfer negatif.

**Tabel 10. Transisi XGB dari B0 ke B3 dengan 500 label.** RR dan DLR dalam persen. NA menunjukkan tidak ada TP awal.

| Arah | Seed | FN awal | TP awal | FN → TP | TP → FN | RR | DLR | FP → TN | TN → FP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 17→18 | 42 | 9315 | 11 | 3 | 9 | 0.032 | 81.82 | 0 | 0 |
| 17→18 | 1 | 9048 | 278 | 386 | 0 | 4.266 | 0.00 | 1 | 0 |
| 17→18 | 7 | 9326 | 0 | 0 | 0 | 0.000 | NA | 0 | 0 |
| 17→18 | 123 | 9026 | 300 | 0 | 300 | 0.000 | 100.00 | 1 | 0 |
| 17→18 | 2024 | 9326 | 0 | 5 | 0 | 0.054 | NA | 0 | 0 |
| 18→17 | 42 | 5243 | 0 | 305 | 0 | 5.817 | NA | 1890 | 24 |
| 18→17 | 1 | 5242 | 1 | 761 | 0 | 14.517 | 0.00 | 2197 | 20 |
| 18→17 | 7 | 5243 | 0 | 802 | 0 | 15.297 | NA | 1423 | 6 |
| 18→17 | 123 | 5243 | 0 | 301 | 0 | 5.741 | NA | 2537 | 31 |
| 18→17 | 2024 | 5241 | 2 | 688 | 2 | 13.127 | 100.00 | 2641 | 10 |

Perbandingan agregat B0 dengan B3 pada 17→18 menunjukkan kenaikan bersih rata-rata 17 deteksi serangan per benih. Dengan mencocokkan ID aliran, EC-SHAP memisahkan perubahan itu menjadi 78,8 deteksi yang pulih dan 61,8 deteksi yang hilang. Pemisahan ini menentukan kelompok aliran yang perlu dijelaskan dengan SHAP. Jumlah transisi diperoleh dari pasangan keputusan, tanpa memerlukan atribusi fitur.

Pada 17→18, tiga serangan kembali terdeteksi pada seed 42 tetapi sembilan deteksi awal hilang. Pada seed 123, seluruh 300 deteksi awal hilang. Sebaliknya, pada 18→17 terdapat 301–802 FN yang kembali terdeteksi per seed dengan paling banyak dua TP yang hilang. Perhitungan ini melacak ID yang sama di dalam setiap seed. Menjumlahkannya antar-seed akan menghitung sebagian aliran berulang kali.

**Tabel 11. Contoh lokal FN yang menjadi TP pada seed 42.** Skor adalah probabilitas keluaran model. Bias dan kontribusi berada di ruang log-odds. Hanya tiga kontribusi absolut terbesar ditampilkan.

| Arah | Seed | ID | Model | Skor | Bias | Tiga kontribusi terbesar |
| --- | --- | --- | --- | --- | --- | --- |
| 17→18 | 42 | 9753707950848202758 | B0 | 0.35903 | -2.290 | bwd packet length std -0.94, init_win_bytes_backward +0.90, avg bwd segment size -0.74 |
| 17→18 | 42 | 9753707950848202758 | B3 | 0.51239 | -2.298 | init_win_bytes_backward +0.97, bwd packet length std -0.89, avg bwd segment size -0.48 |
| 18→17 | 42 | 17121528446057169142 | B0 | 0.00028 | -2.655 | min_seg_size_forward -4.06, init_win_bytes_forward -1.21, packet length mean -0.14 |
| 18→17 | 42 | 17121528446057169142 | B3 | 0.52545 | -2.624 | bwd packet length max +3.35, min_seg_size_forward -2.71, init_win_bytes_forward -0.53 |

Pada contoh 18→17, skor berubah dari 0,00028 menjadi 0,52545. Kontribusi negatif `min_seg_size_forward` melemah, sementara `bwd packet length max` memberikan kontribusi +3,35 setelah adaptasi. Pada contoh 17→18, penalti `avg bwd segment size` berkurang dari −0,74 menjadi −0,48. Kedua skor akhir hanya sedikit melampaui ambang. Hasil individual ini menjelaskan perubahan keputusan dan tidak menetapkan hubungan sebab akibat antara fitur trafik dan serangan.

**Perubahan margin pada aliran yang sama.** Pada 17→18, untuk transisi B0 ke B3, rerata perubahan margin berbasis lintasan pohon adalah +0,709 untuk FN yang pulih, −1,257 untuk TP yang hilang dan −0,074 untuk FN yang tetap terlewat. Pada kelompok TP yang hilang, perubahan nilai dasar menyumbang −0,003 dan jumlah perubahan kontribusi fitur −1,254. Rerata hanya mencakup benih dengan kelompok terisi. Pada benih 42, sembilan deteksi hilang dari sebelas TP awal. Karena penyebutnya kecil, DLR 81,82% harus dibaca bersama hitungan absolut.

Pada 18→17, B2 memulihkan rata-rata 2.593,8 deteksi per benih dan B3 memulihkan 571,4. Rerata kenaikan margin kelompok yang pulih masing-masing 9,847 dan 8,934. Kelompok ini berbeda anggotanya. B2 juga menghasilkan rata-rata 80,2 alarm baru per benih, sedangkan B3 menghasilkan 18,2. Perbandingan ini memperlihatkan biaya tambahan dari pemulihan deteksi.

Pada subsampel 18→17 dengan latar bersama, perubahan rerata atribusi panjang paket balik maksimum untuk FN yang pulih mencapai +3,945, dibandingkan dengan +3,783 berdasarkan lintasan pohon pada aliran yang sama. Pada FN yang tetap terlewat, nilainya +2,137 dan +1,957. Kontribusi positif satu fitur dapat muncul pada kedua kelompok. Pada 17→18, perubahan atribusi jendela awal arah maju untuk TP yang hilang adalah −0,746 dan −0,757. Arah perubahan pada contoh tersebut konsisten, sedangkan besarnya bergantung pada acuan.

Tabel 12 membandingkan strategi adaptasi pada lima benih XGB. B0 memakai nol label target sebagai acuan. B1 sampai B4 dan seluruh varian B6 menggunakan anggaran total 500 label target. Persentase B6 menyatakan bobot total domain target dalam pelatihan. B5 memakai 50.000 label dan dilaporkan terpisah pada Tabel 4.

**Tabel 12. Kinerja XGBoost menurut strategi adaptasi dan bobot target.**

| Arah | Kode | Strategi | MCC | ROC-AUC | Recall | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| 17→18 | B0 | Sumber saja | 0.0566 | 0.9637 | 0.0126 | 0.0000 |
| 17→18 | B1 | Penyesuaian ambang | 0.0094 | 0.9637 | 0.8255 | 0.7955 |
| 17→18 | B2 | Target saja | -0.9305 | 0.0602 | 0.0600 | 0.9870 |
| 17→18 | B3 | Gabungan seragam | 0.0464 | 0.9879 | 0.0145 | 0.0000 |
| 17→18 | B4 | Gabungan dan ambang | 0.6297 | 0.9914 | 0.6029 | 0.0032 |
| 17→18 | B6 (25%) | Gabungan berbobot | 0.1951 | 0.9677 | 0.0770 | 0.0017 |
| 17→18 | B6 (50%) | Gabungan berbobot | 0.2228 | 0.9822 | 0.1109 | 0.0081 |
| 17→18 | B6 (75%) | Gabungan berbobot | 0.2367 | 0.8176 | 0.1178 | 0.0033 |
| 18→17 | B0 | Sumber saja | -0.2084 | 0.3856 | 0.0001 | 0.1489 |
| 18→17 | B1 | Penyesuaian ambang | -0.0646 | 0.3856 | 0.0000 | 0.0182 |
| 18→17 | B2 | Target saja | 0.6231 | 0.9381 | 0.4948 | 0.0062 |
| 18→17 | B3 | Gabungan seragam | 0.2494 | 0.7821 | 0.1090 | 0.0053 |
| 18→17 | B4 | Gabungan dan ambang | 0.1751 | 0.7904 | 0.0919 | 0.0057 |
| 18→17 | B6 (25%) | Gabungan berbobot | 0.5995 | 0.8825 | 0.4652 | 0.0057 |
| 18→17 | B6 (50%) | Gabungan berbobot | 0.5215 | 0.9119 | 0.3801 | 0.0033 |
| 18→17 | B6 (75%) | Gabungan berbobot | 0.6756 | 0.9329 | 0.5461 | 0.0035 |

Pada 18→17 (Tabel 12), semua bobot B6 menghasilkan rerata MCC lebih tinggi daripada B3. Pada bobot target 0,75, MCC mencapai 0,676 dan melampaui rerata B2 sebesar 0,623. Pada 17→18, kenaikan MCC terhadap B3 disertai penurunan ROC-AUC pada ketiga bobot. Hasil ini menunjukkan bahwa besarnya pengaruh sumber bergantung pada pembobotan. Perbandingan ini deskriptif dan tidak menetapkan bobot optimal untuk hari berikutnya.

**Tabel 13. Rerata MCC pada hari tambahan tahun 2018.** Setiap panel berisi 20.000 aliran. Tiga kolom terakhir menunjukkan B6 menurut bobot target.

| Hari | Serangan | B0 | B1 | B2 | B3 | B4 | 0,25 | 0,50 | 0,75 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 21-02 | 11777 | 0.0000 | 0.1050 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 22-02 | 8 | -0.0003 | -0.0012 | -0.0004 | -0.0003 | -0.0017 | -0.0003 | -0.0002 | -0.0002 |
| 02-03 | 3984 | -0.0076 | -0.0813 | -0.0076 | -0.0076 | -0.0329 | -0.0064 | -0.0060 | -0.0065 |

Pada 21 Februari (Tabel 13), B1 mencapai sensitivitas 0,054 dan FPR 0,003. Strategi lain tidak mendeteksi serangan pada hari tersebut. Pada 22 Februari hanya delapan serangan yang tersisa sehingga perubahan satu prediksi menggeser sensitivitas per benih sebesar 12,5 poin persentase. Pada 2 Maret, B6 dengan bobot 0,50 mencapai ROC-AUC 0,970 tetapi sensitivitas nol pada ambang 0,5. Dengan demikian, kualitas pemeringkatan yang tinggi kembali disertai kegagalan keputusan pada ambang tetap.

#### Paired Baseline Comparisons

Gambar 7 merangkum dua eksperimen dengan skala sumbu vertikal berbeda. Area berarsir menandai penghapusan lima fitur teratas menurut SHAP (A1) dan pelatihan berbobot (B6). A0 mempertahankan semua fitur. A3 menghapus lima fitur acak, A2 menghapus fitur dengan atribusi terendah, A4 menghapus fitur dengan pergeseran tertinggi dan A5 menghapus fitur dengan gain tertinggi. Pada panel kedua, B3 menjadi acuan langsung B6 karena data latih dan ambang keputusannya sama. Pembobotan B6 ditentukan sebelum evaluasi dan tidak dipilih oleh EC-SHAP.

![Mean MCC for feature removal and model adaptation](gambar5/fig7_baselines.png)

*Figure 7. Feature removal and adaptation across transfer directions.*

Pada Tabel 14, Δ MCC adalah rerata selisih metode yang diuji terhadap acuan. Kolom Unggul menghitung jumlah benih dengan MCC lebih tinggi daripada acuan. Kami menampilkan perbandingan terhadap kontrol utama dan menyertakan seluruh 40 kontras dalam berkas pendukung.

**Tabel 14. Selisih MCC dan konsistensi hasil pada lima benih.**

| Metode | Acuan | Δ MCC 17→18 | Unggul | Δ MCC 18→17 | Unggul |
| --- | --- | --- | --- | --- | --- |
| A1 | A0 | +0.0704 | 4/5 | +0.2067 | 5/5 |
| A1 | A3 | +0.0530 | 5/5 | +0.2003 | 5/5 |
| A1 | A5 | +0.0648 | 4/5 | -0.0099 | 3/5 |
| B6 (25%) | B3 | +0.1487 | 4/5 | +0.3501 | 5/5 |
| B6 (50%) | B3 | +0.1764 | 4/5 | +0.2721 | 4/5 |
| B6 (75%) | B3 | +0.1903 | 4/5 | +0.4262 | 5/5 |
| B6 (75%) | B2 | +1.1672 | 5/5 | +0.0525 | 2/5 |
| B6 (75%) | B4 | -0.3930 | 1/5 | +0.5004 | 5/5 |

A1 mengungguli rerata penghapusan acak A3 pada kelima benih di setiap arah. Pada 17→18, MCC A1 mencapai 0,1270 dibandingkan dengan 0,0741 untuk A3. Pada 18→17, kenaikan terhadap A3 lebih besar, tetapi MCC A1 masih mendekati nol (−0,0017) dan berada di bawah A5 (0,0082). Kenaikan terhadap acuan yang lemah belum menjamin deteksi yang baik.

Pada 18→17, B6 dengan bobot target 75% mencapai MCC 0,6756 dibandingkan dengan 0,2494 untuk B3 dan 0,6231 untuk B2. B6 melampaui B3 pada lima benih, tetapi hanya melampaui B2 pada dua benih. Selisih terhadap B2 berkisar dari −0,0701 hingga +0,3386. Pada 17→18, B4 mencapai rerata MCC tertinggi (0,6297). Dengan lima benih, nilai p terkecil yang mungkin pada uji dua sisi ini adalah 0,0625. Selisih yang diamati merupakan hasil deskriptif, tanpa bukti keunggulan statistik pada taraf 5%.

### 5.5 Implikasi dan batas validitas

Sejalan dengan persoalan generalisasi NIDS [7, 39], evaluasi lintas hari memperlihatkan bahwa kinerja dalam satu dataset pun dapat rendah. Peringkat SHAP yang relatif stabil antar-seed dapat menyertai detektor yang gagal. Karena itu, sebelum menafsirkan kepentingan fitur sebagai dasar seleksi, perlu dilihat tanda kontribusi pada jenis kesalahan tertentu dan diuji dampaknya melalui pelatihan ulang. Pendekatan ini dapat melengkapi studi penyelarasan domain [28] dan interpretabilitas [23].

Eksperimen membatasi perbandingan pada dua model pohon, tanpa LightGBM [35]. Kesamaan keluarga ekstraktor membatasi ekstrapolasi ke studi XGBoost pada UNSW-NB15 [36] yang menggunakan skema fitur berbeda [37, 38]. Perbedaan hari, prevalensi, keluarga serangan, dan konfigurasi pencatatan belum dipisahkan. Tiga hari tambahan hanya menguji XGB pada satu arah transfer. Lima benih mengukur variasi bersyarat pada panel tetap. Uji t dan ukuran efek tidak mengukur variasi antarsitus. Atribusi setelah adaptasi terbatas pada XGB B2 dan B3 dengan 500 label, sedangkan latar bersama hanya diuji pada B0 dan B3. Penjelasan B4 memerlukan analisis terpisah karena ambangnya juga berubah.

## 6. Conclusion

Pada panel 2017 ke 2018, XGB mempertahankan kemampuan pemeringkatan tinggi tetapi melewatkan hampir seluruh serangan pada ambang baku. Pada arah sebaliknya, penambahan data sumber tanpa pembobotan menurunkan MCC dibandingkan dengan pelatihan hanya pada 500 label target. Perbedaan ini berbalik pada bobot target 0,75. Karena itu, penilaian manfaat data sumber perlu mengendalikan kontribusi relatif setiap domain. Analisis per jenis kesalahan mengungkap kontribusi berlawanan yang tersembunyi dalam rerata kelas. Namun, kombinasi kepentingan SHAP dan pergeseran fitur belum terbukti sebagai aturan seleksi yang andal. Temuan terkuat penelitian ini adalah kemampuan menelusuri perubahan keputusan pada aliran yang sama serta mengukur deteksi yang hilang bersamaan dengan deteksi yang pulih.

EC-SHAP menghubungkan kualitas pemeringkatan dengan perubahan keputusan dan atribusi pada aliran yang sama. Pemeriksaan latar bersama memperlihatkan pentingnya menyatakan acuan ketika membandingkan model. Hasil pada hari tambahan juga membatasi penerapan keputusan yang dipilih dari satu hari pengujian. Penelitian lanjutan perlu menguji jaringan dengan ekstraktor independen dan mengevaluasi pemilihan strategi hanya dari label yang benar-benar tersedia sebelum penerapan.

## Lampiran A. Perbandingan berpasangan dan kontrol fitur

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

**Tabel A3. Kontrol penghapusan fitur dengan urutan kolom tetap.** A0 mempertahankan semua fitur. A1–A5 menyisakan 71 fitur. Setiap benih diberi bobot sama.

| Arah | Model | MCC | ROC-AUC | Recall | FPR |
| --- | --- | --- | --- | --- | --- |
| 17→18 | A0 | 0.0566 | 0.9637 | 0.0126 | 0.0000 |
| 17→18 | A1 | 0.1270 | 0.9559 | 0.0304 | 0.0002 |
| 17→18 | A2 | 0.0815 | 0.9641 | 0.0208 | 0.0001 |
| 17→18 | A3 | 0.0741 | 0.9639 | 0.0181 | 0.0000 |
| 17→18 | A4 | 0.0000 | 0.9617 | 0.0000 | 0.0000 |
| 17→18 | A5 | 0.0623 | 0.9624 | 0.0152 | 0.0000 |
| 18→17 | A0 | -0.2084 | 0.3856 | 0.0001 | 0.1489 |
| 18→17 | A1 | -0.0017 | 0.6758 | 0.0060 | 0.0064 |
| 18→17 | A2 | -0.2210 | 0.3389 | 0.0003 | 0.1649 |
| 18→17 | A3 | -0.2020 | 0.3896 | 0.0014 | 0.1493 |
| 18→17 | A4 | -0.1191 | 0.4193 | 0.0001 | 0.0846 |
| 18→17 | A5 | 0.0082 | 0.6596 | 0.0097 | 0.0045 |

## Lampiran B. Reproduksibilitas

Perbandingan berpasangan tersedia dalam [skrip analisis](notebook4/localhost/p5_compare.py), [rerata per metode](paper5_results/baseline_means.csv) dan [seluruh kontras](paper5_results/baseline_pairs.csv).

Setelah panel dan hasil utama tersedia, buat metadata melalui [audit panel](notebook4/localhost/p4_audit.py), kemudian jalankan [kontrol utama](notebook4/localhost/p5_controls.py), [audit latar bersama](notebook4/localhost/p5_background.py) dan [uji lintas hari](notebook4/localhost/p5_days.py). Hasil per benih tersedia dalam [kontrol](paper5_results/controls.csv), [keluarga serangan](paper5_results/family.csv), [penghapusan fitur](paper5_results/removal.csv), [transisi](paper5_results/transitions.csv), [atribusi](paper5_results/background.csv) dan [hari tambahan](paper5_results/days.csv).

Eksperimen lokal menggunakan Python 3.14.0, NumPy 2.5.1, pandas 3.0.3, SciPy 1.18.0, scikit-learn 1.9.0, XGBoost 3.3.0 dan Matplotlib 3.11.0. TreeSHAP dijalankan melalui XGBoost. [Petunjuk replikasi](notebook_xai/README.md) menjelaskan urutan skrip serta lokasi data.

- [Berkas sumber](out_p4/files.csv), [skema](out_p4/schema.json) dan [audit panel](out_p4/audit.csv).
- [Metrik dan matriks kebingungan per seed](out_p4/metrics.csv), [ablasi](out_p4/ablation.csv) dan [kontras berpasangan](out_p4/paired.csv).
- [Pergeseran dan kepentingan 76 fitur](out_p4/features.csv), [ringkasan per seed](out_p4/other.csv) dan [stabilitas per pasangan](out_p4/stability.csv).
- [Atribusi kelompok](out_p4/attr.csv) dan [nilai fitur serta atribusi lokal](out_p4/local.csv).

## Ucapan Terima Kasih

Penulis berterima kasih kepada Politeknik Elektronika Negeri Surabaya (PENS) atas dukungannya dan kepada mitra AWS atas dukungan infrastruktur pada tahap awal penelitian.

## Daftar Pustaka

[1] SHARAFALDIN, I., LASHKARI, A.H. dan GHORBANI, A.A., 2018. Toward generating a new intrusion detection dataset and intrusion traffic characterization. *Proc. 4th Int. Conf. Information Systems Security and Privacy (ICISSP)*, pp. 108-116. <https://doi.org/10.5220/0006639801080116>.

[2] BUCZAK, A.L. dan GUVEN, E., 2016. A survey of data mining and machine learning methods for cyber security intrusion detection. *IEEE Communications Surveys and Tutorials*, 18(2), pp. 1153-1176.

[3] SHONE, N., NGOC, T.N., PHAI, V.D. dan SHI, Q., 2018. A deep learning approach to network intrusion detection. *IEEE Transactions on Emerging Topics in Computational Intelligence*, 2(1), pp. 41-50.

[4] WU, Z., ZHANG, H., WANG, P. dan SUN, Z., 2022. RTIDS: A robust transformer-based approach for intrusion detection system. *IEEE Access*, 10, pp. 64375-64387. <https://doi.org/10.1109/ACCESS.2022.3182333>.

[5] D'HOOGE, L., WAUTERS, T., VOLCKAERT, B. dan DE TURCK, F., 2020. Inter-dataset generalization strength of supervised machine learning methods for intrusion detection. *Journal of Information Security and Applications*, 54, 102564. <https://doi.org/10.1016/j.jisa.2020.102564>.

[6] CANTONE, M., MARROCCO, C. dan BRIA, A., 2024. Machine learning in network intrusion detection: A cross-dataset generalization study. *IEEE Access*, 12, pp. 144491-144509. <https://doi.org/10.1109/ACCESS.2024.3472907>.

[7] LAYEGHY, S. dan PORTMANN, M., 2023. On generalisability of machine learning-based network intrusion detection systems. *Computers and Electrical Engineering*, 108, 108692. <https://doi.org/10.1016/j.compeleceng.2023.108692>.

[8] KHEDDAR, H., HIMEUR, Y. dan AWAD, A.I., 2023. Deep transfer learning for intrusion detection in industrial control networks: A comprehensive review. *Journal of Network and Computer Applications*, 220, 103760. <https://doi.org/10.1016/j.jnca.2023.103760>.

[9] ENGELEN, G., RIMMER, V. dan JOOSEN, W., 2021. Troubleshooting an intrusion detection dataset: The CICIDS2017 case study. *Proc. IEEE Security and Privacy Workshops (SPW)*, pp. 7-12.

[10] ROSAY, A., CHEVAL, E., CARLIER, F. dan LEROUX, P., 2022. Network intrusion detection: A comprehensive analysis of CIC-IDS2017. *Proc. 8th Int. Conf. Information Systems Security and Privacy (ICISSP)*, pp. 25-36. <https://doi.org/10.5220/0010774000003120>.

[11] LANVIN, M., GIMENEZ, P.-F., HAN, Y., MAJORCZYK, F., MÉ, L. dan TOTEL, E., 2023. Errors in the CICIDS2017 dataset and the significant differences in detection performances it makes. *Proc. Int. Conf. Risks and Security of Internet and Systems (CRiSIS)*, pp. 18-33. <https://doi.org/10.1007/978-3-031-31108-6_2>.

[12] LIU, L., ENGELEN, G., LYNAR, T., ESSAM, D. dan JOOSEN, W., 2022. Error prevalence in NIDS datasets: A case study on CIC-IDS-2017 and CSE-CIC-IDS-2018. *Proc. IEEE Conf. Communications and Network Security (CNS)*. <https://doi.org/10.1109/CNS56114.2022.9947235>.

[13] CATILLO, M., PECCHIA, A. dan VILLANO, U., 2023. Machine learning on public intrusion datasets: Academic hype or concrete advances in NIDS? *Proc. 53rd IEEE/IFIP Int. Conf. Dependable Systems and Networks (DSN-S)*, pp. 132-136. <https://doi.org/10.1109/DSN-S58398.2023.00038>.

[14] LAYEGHY, S., GALLAGHER, M. dan PORTMANN, M., 2024. Benchmarking the benchmark - Comparing synthetic and real-world network IDS datasets. *Journal of Information Security and Applications*, 80, 103689. <https://doi.org/10.1016/j.jisa.2023.103689>.

[15] SHARAFALDIN, I., LASHKARI, A.H., HAKAK, S. dan GHORBANI, A.A., 2019. Developing Realistic Distributed Denial of Service (DDoS) Attack Dataset and Taxonomy. *IEEE International Carnahan Conference on Security Technology*. [CIC-DDoS2019, Canadian Institute for Cybersecurity](https://www.unb.ca/cic/datasets/ddos-2019.html). <https://doi.org/10.1109/CCST.2019.8888419>.

[16] LUNDBERG, S.M. dan LEE, S.-I., 2017. A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, pp. 4765-4774.

[17] RIBEIRO, M.T., SINGH, S. dan GUESTRIN, C., 2016. "Why should I trust you?": Explaining the predictions of any classifier. *Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining*, pp. 1135-1144.

[18] ARRECHE, O., GUNTUR, T. dan ABDALLAH, M., 2024. XAI-IDS: Toward proposing an explainable artificial intelligence framework for enhancing network intrusion detection systems. *Applied Sciences*, 14(10), 4170. <https://doi.org/10.3390/app14104170>.

[19] GASPAR, D., SILVA, P. dan SILVA, C., 2024. Explainable AI for intrusion detection systems: LIME and SHAP applicability on multi-layer perceptron. *IEEE Access*, 12, pp. 30164-30175. <https://doi.org/10.1109/ACCESS.2024.3368377>.

[20] HU, Y., XIAO, K., LUO, L. dan CHEN, L., 2026. An XGBoost-based intrusion detection framework with interpretability analysis for IoT networks. *Applied Sciences*, 16(2), 980. <https://doi.org/10.3390/app16020980>.

[21] MOHALE, V.Z. dan OBAGBUWA, I.C., 2025. A systematic review on the integration of explainable artificial intelligence in intrusion detection systems to enhancing transparency and interpretability in cybersecurity. *Frontiers in Artificial Intelligence*, 8, 1526221. <https://doi.org/10.3389/frai.2025.1526221>.

[22] ALABBADI, A. dan BAJABER, F., 2025. An intrusion detection system over the IoT data streams using eXplainable artificial intelligence (XAI). *Sensors*, 25(3), 847. <https://doi.org/10.3390/s25030847>.

[23] MOLNAR, C., 2022. *Interpretable Machine Learning: A Guide for Making Black Box Models Explainable*. Edisi ke-2.

[24] LUNDBERG, S.M., ERION, G., CHEN, H., dkk., 2020. [From local explanations to global understanding with explainable AI for trees](https://www.nature.com/articles/s42256-019-0138-9). *Nature Machine Intelligence*, 2, 56–67.

[25] JANZING, D., MINORICS, L. dan BLOEBAUM, P., 2020. Feature relevance quantification in explainable AI: A causal problem. *Proceedings of Machine Learning Research*, 108, pp. 2907–2916. <https://proceedings.mlr.press/v108/janzing20a.html>.

[26] LAYEGHY, S., BAKTASHMOTLAGH, M. dan PORTMANN, M., 2023. DI-NIDS: Domain invariant network intrusion detection system. *Knowledge-Based Systems*, 273, 110626. <https://doi.org/10.1016/j.knosys.2023.110626>.

[27] SARHAN, M., LAYEGHY, S. dan PORTMANN, M., 2022. Towards a standard feature set for network intrusion detection system datasets. *Mobile Networks and Applications*, 27(1), pp. 357-370. <https://doi.org/10.1007/s11036-021-01843-0>.

[28] SUN, B. dan SAENKO, K., 2016. Deep CORAL: Correlation alignment for deep domain adaptation. *Proc. European Conf. Computer Vision (ECCV) Workshops*, pp. 443-450.

[29] COVERT, I., LUNDBERG, S.M. dan LEE, S.-I., 2020. Understanding global feature contributions with additive importance measures. *Advances in Neural Information Processing Systems*, 33. <https://proceedings.neurips.cc/paper_files/paper/2020/hash/c7bf0b7c1a86d5eb3be2c722cf2cf746-Abstract.html>.

[30] HOOKER, S., ERHAN, D., KINDERMANS, P.-J. dan KIM, B., 2019. A benchmark for interpretability methods in deep neural networks. *Advances in Neural Information Processing Systems*, 32. <https://proceedings.neurips.cc/paper_files/paper/2019/hash/fe4b8556000d0f0cae99daa5c5c5a410-Abstract.html>.

[31] CHAWLA, N.V., BOWYER, K.W., HALL, L.O. dan KEGELMEYER, W.P., 2002. SMOTE: Synthetic minority over-sampling technique. *Journal of Artificial Intelligence Research*, 16, pp. 321-357.

[32] PEDREGOSA, F., VAROQUAUX, G., GRAMFORT, A., MICHEL, V., THIRION, B., GRISEL, O., dkk., 2011. Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, pp. 2825-2830.

[33] BREIMAN, L., 2001. Random forests. *Machine Learning*, 45(1), pp. 5-32.

[34] CHEN, T. dan GUESTRIN, C., 2016. XGBoost: A scalable tree boosting system. *Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining*, pp. 785-794.

[35] KE, G., MENG, Q., FINLEY, T., WANG, T., CHEN, W., MA, W., YE, Q. dan LIU, T.-Y., 2017. LightGBM: A highly efficient gradient boosting decision tree. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, pp. 3146-3154.

[36] HUSAIN, A., SALEM, A., JIM, C. dan DIMITOGLOU, G., 2019. Development of an efficient network intrusion detection model using Extreme Gradient Boosting (XGBoost) on the UNSW-NB15 dataset. *Proc. IEEE Int. Symp. Signal Processing and Information Technology (ISSPIT)*, pp. 1-7. <https://doi.org/10.1109/ISSPIT47144.2019.9001867>.

[37] MOUSTAFA, N. dan SLAY, J., 2015. UNSW-NB15: A comprehensive data set for network intrusion detection systems. *Proc. Military Communications and Information Systems Conf. (MilCIS)*, pp. 1-6.

[38] MOUSTAFA, N. dan SLAY, J., 2016. The evaluation of network anomaly detection systems: Statistical analysis of the UNSW-NB15 data set and the comparison with the KDD99 data set. *Information Security Journal: A Global Perspective*, 25(1-3), pp. 18-31.

[39] VERKERKEN, M., D'HOOGE, L., WAUTERS, T., VOLCKAERT, B. dan DE TURCK, F., 2022. Towards model generalization for intrusion detection: Unsupervised machine learning techniques. *Journal of Network and Systems Management*, 30(1), pp. 1-25. <https://doi.org/10.1007/s10922-021-09615-7>.

[40] CHICCO, D. dan JURMAN, G., 2020. The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation. *BMC Genomics*, 21(1), 6.

[41] HERNÁNDEZ-ORALLO, J., FLACH, P. dan FERRI, C., 2012. A unified view of performance metrics: Translating threshold choice into expected classification loss. *Journal of Machine Learning Research*, 13(91), pp. 2813–2869. <https://www.jmlr.org/papers/v13/hernandez-orallo12a.html>.

[42] JIN, H. dan LEE, H., 2026. Benchmark-shift-aware intrusion detection for evolving network traffic: Cross-dataset generalization, calibrated alerting, and score-orientation diagnostics. *Electronics*, 15(17), 3761. <https://doi.org/10.3390/electronics15173761>.

[43] JEON, S. dan KIM, A., 2026. A label-efficient adaptive retraining framework for network intrusion detection under streaming arrival bias. *Electronics*, 15(17), 3812. <https://doi.org/10.3390/electronics15173812>.
