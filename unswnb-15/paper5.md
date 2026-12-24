# Analisis Kesalahan Berbasis SHAP dan Adaptasi Hemat Label untuk Deteksi Intrusi Jaringan Lintas Dataset

**Judul bahasa Inggris**

SHAP-Based Error Analysis and Label-Efficient Adaptation for Cross-Dataset Network Intrusion Detection


<!-- Lengkapi nama penulis dan kontak korespondensi sebelum pengiriman. -->
Politeknik Elektronika Negeri Surabaya (PENS), Surabaya, Indonesia

## Abstrak

Detektor intrusi jaringan dapat mengurutkan serangan di atas trafik normal tetapi tetap melewatkan hampir semua serangan pada ambang keputusan yang digunakan. Penelitian ini mengusulkan kerangka EC-SHAP untuk diagnosis kesalahan yang menghubungkan kualitas pemeringkatan, pergeseran fitur, dan perubahan keputusan pada aliran yang sama setelah adaptasi. Kami mengevaluasi XGBoost dan Random Forest dalam dua arah transfer antara CIC-IDS2017 dan CSE-CIC-IDS2018 dengan hari pelatihan dan pengujian terpisah serta lima benih acak. Dua berkas CIC-DDoS2019 digunakan untuk pengujian eksternal tanpa adaptasi. Pada transfer dari 2017 ke 2018, XGBoost mencapai ROC-AUC 0,964 tetapi hanya mendeteksi 1,3% serangan pada ambang 0,5. Penyesuaian ambang dengan 500 label target meningkatkan sensitivitas menjadi 82,5% sekaligus memicu alarm palsu pada 79,5% trafik normal. Pelatihan hanya dengan 500 label target menghasilkan ROC-AUC 0,060 pada 16 Februari, ketika satu keluarga serangan mendominasi panel uji. Pada arah sebaliknya, koefisien korelasi Matthews mencapai 0,623 untuk pelatihan hanya dengan data target dan 0,249 untuk gabungan tanpa pembobotan. Pemberian bobot total 75% pada domain target menghasilkan 0,676. Pada transfer ke 2018, kenaikan bersih 17 deteksi setelah pelatihan gabungan mencakup rata-rata 78,8 deteksi yang pulih dan 61,8 yang hilang. Penghapusan lima fitur teratas menurut SHAP mengungguli rerata penghapusan acak pada kelima benih di kedua arah. Pemilihan fitur berdasarkan SHAP dan jarak Wasserstein tidak konsisten mengungguli pemilihan acak. Pengujian pada tiga hari tambahan memperlihatkan bahwa manfaat adaptasi bergantung pada hari evaluasi. Kerangka ini membantu menjelaskan kesalahan secara retrospektif dan membatasi kesimpulan tentang strategi yang dapat digunakan sebelum label uji tersedia.

**Kata kunci** — deteksi intrusi, generalisasi lintas dataset, TreeSHAP, pergeseran distribusi, adaptasi dengan label terbatas.

## 1. Introduction

Sistem deteksi intrusi jaringan (NIDS) berbasis pembelajaran mesin mempelajari pola trafik dari dataset seperti CIC-IDS2017 [1] dan [CSE-CIC-IDS2018](https://www.unb.ca/cic/datasets/ids-2018.html). Survei Buczak dan Guven [2] memetakan penggunaan pembelajaran mesin dalam deteksi intrusi. Penelitian selanjutnya mengeksplorasi pembelajaran mendalam [3] dan arsitektur Transformer [4] untuk mengenali pola serangan. Namun, kinerja yang tinggi pada satu dataset belum menjamin keandalan model ketika diterapkan pada jaringan lain [5], [6]. Perbedaan infrastruktur dan protokol dapat mengubah distribusi fitur yang digunakan model untuk mengenali serangan [7]. Kajian transfer pembelajaran pada jaringan kendali industri [8] juga menyoroti persoalan adaptasi model di lingkungan baru. Ketika label di jaringan tujuan terbatas, pengelola perlu menentukan apakah contoh yang tersedia sebaiknya digunakan untuk menyesuaikan ambang keputusan atau melatih ulang model.

Pilihan tindakan bergantung pada jenis kesalahan yang muncul. Sebagai contoh, dua detektor dapat melewatkan banyak serangan pada ambang yang sama. Detektor pertama masih memberi skor lebih tinggi pada serangan daripada trafik normal, tetapi sebagian besar skor berada di bawah ambang. Pada detektor kedua, skor serangan dan trafik normal sulit dibedakan. Menurunkan ambang pada kedua detektor dapat menghasilkan jumlah alarm palsu yang berbeda meskipun keduanya mendeteksi lebih banyak serangan.

Penelitian ini menelusuri perbedaan tersebut dengan menghubungkan perubahan distribusi fitur, kontribusi fitur terhadap skor model, dan keputusan pada setiap aliran. Kami kemudian menguji apakah informasi yang diperoleh dari analisis kesalahan dapat membantu pemilihan fitur dan bagaimana penggunaan label yang terbatas memengaruhi hasil adaptasi.

### 1.1 Pertanyaan penelitian

Ketika detektor diterapkan pada jaringan yang berbeda, model mungkin masih memberi skor risiko yang lebih tinggi pada serangan daripada pada trafik normal, tetapi skor tersebut belum tentu melampaui ambang keputusan. Karena itu, kami meneliti seberapa besar perubahan kemampuan model dalam mengurutkan risiko dan mengklasifikasikan setiap aliran sebagai trafik normal atau serangan setelah berpindah domain (RQ1). Untuk memahami pola kesalahan di jaringan tujuan, kami kemudian menelaah bagaimana distribusi fitur bergeser dan bagaimana kontribusi setiap fitur terhadap keputusan model berubah menurut nilai SHAP (RQ2).

Temuan dari analisis tersebut memunculkan pertanyaan tentang cara memperbaiki deteksi. Kami menguji apakah pemilihan fitur berdasarkan nilai SHAP, baik secara tersendiri maupun bersama ukuran pergeseran distribusi, dapat meningkatkan koefisien korelasi Matthews (MCC) lintas domain (RQ3). Ketika jumlah label yang tersedia terbatas, kami juga menyelidiki dalam kondisi apa penyesuaian ambang atau pelatihan ulang membantu detektor dengan anggaran label yang sama. Pada serangan yang semula terlewat lalu kembali terdeteksi setelah adaptasi, kami menelusuri bagaimana kontribusi fitur terhadap keputusan model berubah (RQ4).

### 1.2 Kontribusi

Kami mengusulkan EC-SHAP untuk menelusuri kesalahan menurut jenis keputusan dan ID aliran. Perbandingan pada aliran yang sama menunjukkan deteksi mana yang pulih atau hilang setelah adaptasi. Atribusi bertanda kemudian membantu menjelaskan perubahan skor dalam tiap kelompok.

Kami menguji manfaat peringkat SHAP dengan menghapus atau memilih fitur dan melatih ulang model. Untuk isolasi pengaruh data sumber, kami mengubah bobot domain pada anggaran label target yang tetap. Seluruh penjelasan berdasarkan label uji bersifat retrospektif.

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
| Proposed | Diagnosis retrospektif EC-SHAP | Pemeringkatan, perubahan atribusi dan deteksi yang hilang dinilai bersama. |

## 3. Proposed Method

### 3.1 EC-SHAP (Proposed)

Kami membandingkan model awal dan model hasil adaptasi pada ID aliran uji yang sama. Gambar 1 merangkum cara membaca hasil setelah prediksi kedua model dibekukan. Label uji dipakai untuk mengelompokkan hasil keputusan. Pemilihan fitur, pelatihan, penyesuaian ambang dan penetapan bobot domain hanya menggunakan masukan yang diizinkan sebelum pengujian.

![Proposed EC-SHAP workflow](gambar5/fig1_proposed.png)

*Figure 1. Proposed EC-SHAP workflow.*

Dalam setiap arah transfer, kami membedakan tiga kelompok data. Kelompok pertama berisi aliran sumber berlabel untuk melatih detektor awal. Kelompok kedua berisi aliran target yang dapat digunakan untuk adaptasi sesuai anggaran anotasi. Kelompok ketiga berasal dari hari uji target dan hanya digunakan untuk evaluasi. Sebagai contoh, pada transfer 2017 ke 2018, adaptasi menggunakan sampel 14–15 Februari 2018, sedangkan penilaian utama menggunakan aliran 16 Februari. Pemisahan ini memungkinkan kami menguji apakah perubahan yang dipelajari dari trafik sebelumnya masih berguna pada hari berikutnya.

Gambar 1 memisahkan dua pertanyaan. Pertama, seberapa baik detektor membedakan serangan dari trafik normal dan bagaimana hasilnya berubah setelah adaptasi? Kedua, aliran mana yang berubah keputusan dan fitur apa yang menyertai perubahan tersebut? Untuk pertanyaan pertama, unit perbandingannya adalah panel uji pada satu benih. Untuk pertanyaan kedua, unit perbandingannya adalah satu ID aliran yang dinilai oleh dua model. Dengan demikian, serangan yang kembali terdeteksi dapat ditelusuri meskipun jumlah deteksi secara keseluruhan turun.

Kami menilai kemampuan mengurutkan skor dengan ROC-AUC dan keputusan pada ambang tertentu dengan MCC, recall dan tingkat alarm palsu (FPR). Untuk membedakan pergeseran masukan dari perubahan atribusi, kami menghitung jarak Wasserstein orde satu antara distribusi fitur sumber dan target, lalu membandingkannya dengan kepentingan fitur sumber. Untuk fitur $j$, simpangan baku sumber $s_j$ diganti satu jika nol. Nilai TreeSHAP $\phi_{ij}$ menyatakan kontribusi terhadap margin log-odds serangan.

$$
W_j=\frac{W_1(P_j^s,P_j^t)}{s_j},\qquad I_j=\frac{1}{n}\sum_{i=1}^{n}|\phi_{ij}|.
\tag{1}
$$

Kepentingan absolut dapat menyamarkan arah kontribusi. Karena itu, kami menghitung rerata bertanda pada setiap kelompok keputusan $G$ yang terisi, termasuk alarm palsu (FP) dan serangan terlewat (FN). Untuk model awal dan akhir pada masukan $x$ yang sama, perubahan margin $m$ mencakup perubahan nilai dasar dan kontribusi fitur.

$$
\bar\phi_{j,G}=\frac{1}{|G|}\sum_{i\in G}\phi_{ij},\qquad \Delta m(x)=\Delta\phi_0+\sum_{j=1}^{76}\Delta\phi_j(x).
\tag{2}
$$

### 3.2 Pelacakan keputusan pada aliran yang sama

Misalkan $p_i^{(0)}$ dan $p_i^{(a)}$ adalah probabilitas serangan untuk aliran $i$ menurut model awal B0 dan model setelah adaptasi. Ambang masing-masing model dinyatakan dengan $\tau_0$ dan $\tau_a$. Kami menyimpan keputusan biner $b_i$ dan $c_i$ sebelum menggabungkan prediksi dengan label aktual $y_i$. Nilai satu menyatakan prediksi serangan.

$$
b_i=\mathbf{1}\{p_i^{(0)}\geq\tau_0\},\qquad c_i=\mathbf{1}\{p_i^{(a)}\geq\tau_a\}.
\tag{3}
$$

Gambar 2 memperlihatkan empat kemungkinan untuk aliran yang diketahui sebagai serangan. Baris menyatakan keputusan awal, sedangkan kolom menyatakan keputusan setelah adaptasi. Dua sel diagonal menunjukkan serangan yang tetap terlewat dan serangan yang tetap terdeteksi. Dua sel lainnya memisahkan deteksi yang pulih dari deteksi yang hilang. Ukuran sel pada diagram tidak menyatakan frekuensi.

![Attack detection before and after adaptation.](gambar5/fig2_transitions.png)

*Figure 2. Attack detection before and after adaptation.*

Untuk menghitung frekuensi setiap transisi, misalkan $N^{(y)}_{uv}$ adalah jumlah aliran dari kelas aktual $y$ dengan keputusan awal $u$ dan keputusan akhir $v$. Kami membentuk satu matriks untuk serangan dan satu lagi untuk trafik normal. Setiap ID masuk tepat satu sel dalam matriks kelasnya.

$$
N^{(y)}_{uv}=\sum_{i=1}^{n}\mathbf{1}\{y_i=y,\ b_i=u,\ c_i=v\},\qquad u,v,y\in\{0,1\}.
\tag{4}
$$

Jumlah setiap baris harus sama dengan hitungan keputusan model awal. Jumlah setiap kolom harus sama dengan hitungan model setelah adaptasi. Sebagai contoh, $N^{(1)}_{00}+N^{(1)}_{01}$ harus sama dengan jumlah serangan yang terlewat oleh B0. Pemeriksaan ini dilakukan pada seluruh panel uji sebelum memilih subsampel untuk penjelasan fitur.

Di antara serangan, $R$ menghitung FN yang menjadi deteksi benar (TP) dan $L$ menghitung TP yang menjadi FN. Perubahan jumlah TP, tingkat pemulihan (RR) dan tingkat kehilangan deteksi (DLR) memenuhi

$$
\Delta TP=R-L,\qquad \mathrm{RR}=\frac{R}{FN_{\mathrm{awal}}},\qquad \mathrm{DLR}=\frac{L}{TP_{\mathrm{awal}}}.
\tag{5}
$$

Rasio dengan penyebut nol tidak terdefinisi. Pada trafik normal kami menghitung alarm yang hilang dan alarm baru. Transisi diperoleh dari pasangan keputusan. EC-SHAP menghubungkan transisi itu dengan pola atribusi, tanpa menyimpulkan hubungan sebab akibat.

Dalam Persamaan (5), $R=N^{(1)}_{01}$ dan $L=N^{(1)}_{10}$. Untuk trafik normal, $N^{(0)}_{01}$ menghitung alarm palsu baru dan $N^{(0)}_{10}$ menghitung alarm palsu yang hilang. Oleh karena itu, penambahan deteksi serangan perlu dibaca bersama jumlah alarm baru yang harus diperiksa analis. Dua strategi dengan kenaikan bersih TP yang sama dapat memulihkan deteksi pada serangan yang berbeda atau menghasilkan beban pemeriksaan yang berbeda.

### 3.3 Penjelasan perubahan skor dengan TreeSHAP

Untuk XGBoost, kami memeriksa perubahan keputusan pada skala margin mentah. Jika $h$ menyatakan salah satu model, kontribusi TreeSHAP dan nilai dasar merekonstruksi margin $m_i^{(h)}$ [16, 24]. Fungsi logistik mengubah margin menjadi probabilitas serangan.

$$
m_i^{(h)}=\phi_0^{(h)}+\sum_{j=1}^{76}\phi_{ij}^{(h)},\qquad p_i^{(h)}=\frac{1}{1+\exp(-m_i^{(h)})}.
\tag{6}
$$

Pada ambang probabilitas 0,5, batas keputusan berada pada margin nol. Serangan yang semula terlewat menjadi terdeteksi jika margin bergerak dari nilai negatif ke nol atau lebih tinggi. Sebaliknya, kenaikan margin yang besar dapat tetap menyisakan kesalahan jika skor awal sangat rendah. Untuk membedakan kedua keadaan, kami menyimpan margin awal dan akhir bersama selisih atribusi pada Persamaan (2).

Perubahan ambang perlu dipisahkan dari perubahan model. Untuk ambang yang terletak di antara nol dan satu, jarak bertanda $d_i^{(h)}$ dari batas keputusan pada skala log-odds dapat ditulis sebagai

$$
d_i^{(h)}=m_i^{(h)}-\log\frac{\tau_h}{1-\tau_h},\qquad 0<\tau_h<1.
\tag{7}
$$

B1 mempertahankan model sumber. Perubahan keputusan pada B1 hanya berasal dari perpindahan ambang sehingga atribusi model untuk masukan yang sama tetap. B0 dan B3 menggunakan ambang 0,5 serta imputasi sumber yang sama. Pada pasangan ini, perubahan keputusan dapat ditelusuri melalui perubahan margin tanpa pengaruh perubahan ambang. B2 menggunakan imputasi target sehingga perbandingan B0 dengan B2 juga dapat mencakup perubahan nilai masukan pada fitur yang semula kosong.

Kami memeriksa arah perubahan kontribusi pada dua tingkat. Pada tingkat kelompok, kami membandingkan rerata kontribusi bertanda untuk deteksi yang pulih, deteksi yang hilang dan serangan yang tetap terlewat. Pada tingkat aliran, kami mengurutkan fitur menurut besar perubahan absolut kontribusinya untuk ID yang sama. Fitur dengan kontribusi terbesar pada satu model belum tentu mengalami perubahan terbesar setelah pelatihan ulang. Seluruh kontribusi, termasuk nilai dasar, tetap diperhitungkan saat merekonstruksi perubahan margin.

### 3.4 Kontrol pemilihan dan penghapusan fitur

Kami membandingkan seleksi 5, 10 dan 20 fitur berdasarkan gain (F1), SHAP (F2), pergeseran rendah (F3), gabungan peringkat SHAP dan pergeseran (F4), serta pemilihan acak (F5). Dalam uji terpisah, A0 memakai semua fitur. A1 sampai A5 masing-masing menghapus lima fitur dengan SHAP tertinggi, SHAP terendah, pilihan acak, pergeseran tertinggi atau gain tertinggi. Model dilatih ulang dengan urutan relatif kolom tetap. Peringkat SHAP berasal dari data latih sumber.

Pemilihan dan penghapusan menguji dua hal berbeda. Pemilihan menguji apakah sejumlah kecil fitur cukup untuk mempertahankan kinerja model. Penghapusan menguji apakah model dapat menggunakan informasi yang tersisa setelah fitur tertentu dikeluarkan. Sebagai contoh, F2 dengan lima fitur hanya mempertahankan lima fitur teratas menurut SHAP sumber. A1 mengeluarkan kelima fitur itu dan mempertahankan 71 fitur lain. Keduanya memerlukan pelatihan ulang.

Pada F4, peringkat pertama untuk kepentingan diberikan kepada fitur dengan $I_j$ terbesar, sedangkan peringkat pertama untuk kestabilan diberikan kepada fitur dengan $W_j$ terkecil. Kami memilih $k$ fitur dengan jumlah peringkat terendah.

$$
S_j=\operatorname{rank}_{\downarrow}(I_j)+\operatorname{rank}_{\uparrow}(W_j),\qquad k\in\{5,10,20\}.
\tag{8}
$$

F3 dan F4 memerlukan fitur target tanpa label untuk menghitung pergeseran. F1 dan F2 hanya memerlukan data sumber. Pada pengujian penghapusan, A3 mengukur variasi yang timbul karena mengeluarkan lima fitur secara acak. Perbandingan A1 dengan A3 menguji apakah pemilihan fitur menurut SHAP memberikan hasil berbeda dari sekadar mengurangi jumlah masukan dengan ukuran yang sama.

### 3.5 Alokasi label dan pembobotan domain

B0 merupakan model sumber tanpa pembaruan. B1 menggunakan seluruh anggaran target untuk menyesuaikan ambang. B2 melatih model hanya pada target dan B3 menggabungkan data sumber dan target dengan bobot seragam. B4 menggunakan 80% label target untuk pelatihan gabungan dan 20% sisanya untuk ambang. B5 menggunakan seluruh data latih target sebagai acuan terpisah. B6 memakai data dan ambang yang sama dengan B3, dengan bobot total target $\lambda$ dan kerugian per contoh $\ell$.

Gambar 3 menggunakan anggaran 500 label untuk menunjukkan perbedaan antara memperbarui model dan menyesuaikan ambang. B1 memakai semua label untuk menilai kandidat ambang pada model sumber yang dibekukan. B2 dan B3 menggunakan seluruh label untuk melatih model, dengan perbedaan pada penyertaan data sumber. B4 membagi aliran target menjadi 400 contoh pelatihan dan 100 contoh penyesuaian ambang yang terpisah. Kedua kelompok diambil dari 500 ID yang sama dengan strategi pembanding pada benih tersebut.

![Allocation of 500 target labels across B1–B4.](gambar5/fig4_budget.png)

*Figure 3. Allocation of 500 target labels across B1–B4.*

B0 dan B5 memberi acuan di luar anggaran ini. B6 menggunakan alokasi label B3 sehingga tidak memerlukan anotasi tambahan. Untuk memisahkan pengaruh bobot dari pengaruh jumlah contoh, kami mempertahankan ID pelatihan serta ambang yang sama dan mengubah bagian bobot total yang diberikan kepada domain target. Fungsi kerugian berbobot dinyatakan sebagai

$$
\mathcal L_\lambda=\frac{1-\lambda}{N_s}\sum_{i=1}^{N_s}\ell_i^s+\frac{\lambda}{N_t}\sum_{i=1}^{N_t}\ell_i^t.
\tag{9}
$$

Kami mempertahankan jumlah bobot sebesar $N_s+N_t$ dalam implementasi. Pada $N_s=50.000$ dan $N_t=500$, target hanya menyumbang sekitar 0,99% dari bobot B3. B6 menguji bobot 25%, 50% dan 75% yang ditetapkan sebelum kontrol dijalankan. EC-SHAP tidak menentukan bobot tersebut.

Bobot per contoh untuk domain sumber dan target diperoleh dengan mengalikan koefisien setiap suku pada Persamaan (9) dengan jumlah observasi gabungan.

$$
w_s=\frac{(N_s+N_t)(1-\lambda)}{N_s},\qquad w_t=\frac{(N_s+N_t)\lambda}{N_t}.
\tag{10}
$$

Sebagai contoh, pada $\lambda=0{,}50$ setiap aliran target mendapat bobot 50,5 dan setiap aliran sumber mendapat bobot 0,505. Satu aliran target membawa bobot 100 kali satu aliran sumber. Karena jumlah aliran sumber juga 100 kali lebih besar, kedua domain menyumbang bobot total yang sama. Pada $\lambda=0{,}75$ rasio per contoh meningkat menjadi 300. Rasio ini menjelaskan mengapa penggunaan 500 label yang sama dapat menghasilkan keputusan berbeda pada B3 dan B6.

## 4. Experimental Setup

### 4.1 Data dan pemisahan waktu

Kami menggunakan 76 fitur bersama dari keluarga CICFlowMeter. Setiap berkas menyumbang hingga 60.000 kandidat dengan prioritas acak (benih 2404). Setelah menghapus header berulang dan baris tanpa label, kami mempertahankan satu vektor untuk setiap hash 64-bit dari nilai fitur tanpa label. Kami menghapus irisan dengan panel sebelumnya sesuai urutan Tabel 2. Pemeriksaan setelah imputasi pada skema lengkap tidak menemukan irisan antara uji target dan kedua kelompok latih. Deduplikasi mengubah prevalensi dan tidak menjamin independensi sesi.

**Tabel 2. Panel setelah deduplikasi dan pembatasan ukuran.**

| Dataset | Peran | Hari atau berkas | Aliran | Serangan |
| --- | --- | --- | --- | --- |
| 2017 | Latih | Senin–Kamis | 50.000 | 5.436 |
| 2018 | Latih | 14–15 Februari | 50.000 | 4.596 |
| 2017 | Uji | Jumat | 20.000 | 5.243 |
| 2018 | Uji | 16 Februari | 20.000 | 9.326 |
| 2019 | Eksternal | Portmap dan UDPLag | 15.997 | 14.177 |

Kami menggunakan Random Forest (RF) [32, 33] dengan 60 pohon, kedalaman maksimum 14 dan minimal dua observasi per daun, serta XGBoost (XGB) [34] dengan 60 pohon, kedalaman 5, laju belajar 0,1, proporsi baris dan kolom 0,85 serta algoritme histogram. Hiperparameter tetap untuk setiap arah. Kami tidak menerapkan penskalaan atau SMOTE [31]. Median dihitung dari latih sumber untuk semua model yang memakai sumber. Model khusus target memakai hanya data latih target yang diizinkan. Jika seluruh kolom kosong, nilai pengganti adalah nol.

Kami menguji 50, 250, 500, 2.500 dan 5.000 label dari awalan permutasi target yang sama per benih. B1 dan B4 memilih skor unik yang memaksimalkan MCC pada sampel penyesuaian. Prediksi konstan dikeluarkan dan ambang terbesar dipilih jika seri. Jika skor konstan atau hanya satu kelas tersedia, kami memakai ambang baku 0,5. Model lain memakai 0,5. Tiga hari tambahan tahun 2018 diuji dengan model dan ambang yang dibekukan pada anggaran 500 label.

### 4.2 Atribusi dan pengujian berpasangan

Kami membandingkan distribusi pada 4.000 contoh per domain, melatih XGB untuk membedakan domain pada 6.000 dari 8.000 contoh dan menguji pada sisanya. Kepentingan global dihitung pada 1.000 contoh per domain. Untuk atribusi kelompok, kami memakai paling banyak 256 aliran per kelompok dan benih. Kami menghitung TreeSHAP berbasis lintasan pohon pada XGB lalu memeriksa kembali B0 dan B3 dengan nilai Shapley intervensional pada 100 baris latih sumber sebagai latar bersama dan hingga 16 aliran per transisi serangan. Rekonstruksi margin diperiksa dengan toleransi absolut $3\times10^{-5}$.

Semua rerata memakai benih 42, 1, 7, 123 dan 2024 pada panel yang sama. MCC dengan penyebut nol dilaporkan sebagai nol. Dua keluarga uji t berpasangan untuk adaptasi dan seleksi fitur masing-masing memuat 12 kontras dengan koreksi Holm. Kontrol tambahan bersifat eksploratif. Untuk setiap benih, kami merata-ratakan 20 penghapusan acak A3 sebelum menghitung selisih MCC. Uji dua sisi menggunakan seluruh 32 pembalikan tanda selisih dengan statistik nilai mutlak rerata. Lima benih mengukur variasi pelatihan dan pengambilan sampel pada panel tetap.

## 5. Results and Discussion

### 5.1 RQ1 — Kualitas skor dan keputusan

Pada transfer 2017 ke 2018 (17→18), XGB tanpa adaptasi mencapai ROC-AUC 0,964 tetapi hanya mendeteksi 1,3% serangan. Pada 500 label, B1 meningkatkan recall menjadi 82,5% dengan FPR 79,5%. Pada arah balik (18→17), ROC-AUC awal hanya 0,386. Mengubah ambang tidak dapat memperbaiki urutan skor yang terbalik.

Pada 16 Februari, B2 menghasilkan ROC-AUC 0,060 dan MCC −0,930. Sebanyak 9.321 dari 9.326 serangan merupakan Hulk. Median skor rata-rata untuk trafik normal adalah 0,897 dan untuk Hulk 0,379. Audit memeriksa label normal 0, serangan 1, urutan kelas probabilitas, urutan fitur dan replikasi hasil. ROC-AUC XGB melampaui 0,999 pada pemisahan 80:20 terstratifikasi dalam hari yang sama, tetapi hanya 0,321 ketika B5 dilatih pada 14–15 Februari. Pembalikan skor B2 secara retrospektif menghasilkan ROC-AUC 0,940. Kami tidak memakai hasil uji itu untuk mengubah orientasi model.

Di panel eksternal, serangan mencakup 88,6% observasi. AP sebesar 0,944 pada XGB sumber 2017 perlu dibaca terhadap prevalensi tinggi tersebut. MCC keempat model sumber bernilai negatif dan sensitivitas rerata tertinggi hanya 0,008. Evaluasi ini terbatas pada dua berkas dan tidak mengukur generalisasi ke seluruh serangan tahun 2019.

### 5.2 RQ2 — Informasi yang hilang dalam rerata kelas

ROC-AUC pengenal domain mencapai 0,996 dan 0,997, sedangkan korelasi Spearman antara kepentingan SHAP sumber dan pergeseran fitur hanya 0,452 dan 0,346. Keterpisahan dataset saja tidak menunjukkan fitur yang mendorong kesalahan tertentu.

Tabel 3 membandingkan dua cara merangkum atribusi ukuran segmen minimum arah maju pada B0 untuk 18→17. Kontribusi rata-rata pada trafik normal mendekati nol. EC-SHAP menunjukkan bahwa fitur yang sama menaikkan skor serangan pada alarm palsu dan menurunkannya pada trafik normal yang diklasifikasikan dengan benar. Pemisahan berdasarkan keputusan membuat kedua pola terlihat.

**Tabel 3. Atribusi bertanda ukuran segmen minimum arah maju pada XGB, 18→17.**

| Ringkasan | Trafik normal | Serangan |
| --- | --- | --- |
| Rerata kelas | −0,09 | −3,60 |
| EC-SHAP (Proposed) | TN −1,16 dan FP +5,82 | FN −3,54 dan TP +5,55 |

Setiap benih dengan kelompok terisi mendapat bobot yang sama. Kelompok TP hanya muncul pada dua benih, masing-masing berisi satu atau dua contoh. Nilai TP tersebut tidak mendukung generalisasi. Pada 17→18, kontribusi positif jendela awal arah maju pada FN (+0,60) tidak cukup untuk mengatasi nilai dasar dan kontribusi fitur lain.

### 5.3 RQ3 — Penghapusan fitur dibandingkan dengan kontrol

Pada 17→18 dengan sepuluh fitur, F2 tertinggal 0,134 dari F1 (p Holm = 0,0121). F4 tidak konsisten mengungguli F5 pada kedua arah. Seleksi berdasarkan W rendah saja menghasilkan MCC mendekati nol pada kebanyakan konfigurasi. Fitur yang serupa distribusinya dapat membawa sedikit informasi untuk membedakan kelas.

Pada Gambar 4(a), A1 menghasilkan MCC tertinggi untuk 17→18, yaitu 0,1270 dibandingkan dengan 0,0566 untuk A0 dan 0,0741 untuk A3. A1 melampaui rerata penghapusan acak pada kelima benih di kedua arah (Tabel 4). Pada 18→17, hasil A1 masih mendekati nol (−0,0017) dan tertinggal dari penghapusan berdasarkan gain (0,0082). Keuntungan terhadap kontrol acak tidak berlaku untuk semua metode pembanding.

![Feature removal and adaptation](gambar5/fig7_baselines.png)

*Figure 4. Feature removal and adaptation across transfer directions.*

### 5.4 RQ4 — Manfaat adaptasi dan perubahan keputusan

Pada 18→17 dengan 500 label, pembobotan target 75% (B6) menghasilkan MCC rata-rata tertinggi di antara strategi pada Gambar 4(b), yaitu 0,6756. Dibandingkan dengan pelatihan gabungan seragam (B3, 0,2494), peningkatannya mencapai 0,4262 dan terjadi pada kelima benih. Dibandingkan dengan pelatihan hanya pada target (B2, 0,6231), B6 unggul pada dua dari lima benih. Dibandingkan dengan B3, B6 pada bobot 75% juga menaikkan recall rata-rata dari 10,90% menjadi 54,61% sekaligus menurunkan tingkat alarm palsu dari 0,526% menjadi 0,354%.

Pada 17→18, B6 dengan bobot 75% menaikkan MCC dari 0,0464 menjadi 0,2367 terhadap B3, tetapi ROC-AUC turun dari 0,9879 menjadi 0,8176. B4 mencapai MCC tertinggi (0,6297) dengan variasi besar antarbenih. Dengan demikian, penyesuaian ambang tetap relevan ketika model mampu mengurutkan skor dengan baik.

**Tabel 4. Selisih MCC rata-rata terhadap acuan dan jumlah benih yang unggul.**

| Metode | Acuan | $\Delta$ MCC 17→18 | Unggul | $\Delta$ MCC 18→17 | Unggul |
| --- | --- | --- | --- | --- | --- |
| A1 | A0 | +0,0704 | 4/5 | **+0,2067** | 5/5 |
| A1 | A3 | **+0,0530** | 5/5 | **+0,2003** | 5/5 |
| A1 | A5 | +0,0648 | 4/5 | -0,0099 | 3/5 |
| B6 25% | B3 | +0,1487 | 4/5 | **+0,3501** | 5/5 |
| B6 50% | B3 | +0,1764 | 4/5 | +0,2721 | 4/5 |
| B6 75% | B3 | +0,1903 | 4/5 | **+0,4262** | 5/5 |
| B6 75% | B2 | **+1,1672** | 5/5 | +0,0525 | 2/5 |
| B6 75% | B4 | -0,3930 | 1/5 | **+0,5004** | 5/5 |

Tabel 4 menghitung selisih sebagai MCC metode dikurangi MCC acuan pada benih yang sama. Cetak tebal menandai keunggulan pada kelima benih. Nilai p minimum uji dua sisi adalah 0,0625 sehingga konsistensi ini belum membuktikan signifikansi pada taraf 5%.

Apa yang luput jika evaluasi hanya melaporkan kenaikan bersih deteksi? Pada 17→18, B3 menghasilkan rata-rata 17 deteksi tambahan per benih. Dengan memasangkan ID aliran, EC-SHAP (Proposed) menunjukkan bahwa 78,8 serangan yang semula terlewat berhasil dideteksi, sementara 61,8 serangan yang semula terdeteksi justru terlewat. Tabel 5 juga menunjukkan bahwa B2 menghasilkan 10.535 alarm palsu baru per benih pada arah yang sama.

**Tabel 5. Perubahan bersih dan diagnosis EC-SHAP (Proposed) pada XGB, rata-rata per benih dengan 500 label.**

| Arah | Transisi | $\Delta$ TP | Pulih | Hilang | FN tetap | FP baru |
| --- | --- | --- | --- | --- | --- | --- |
| 17→18 | B0→B2 | 441,6 | 557,2 | 115,6 | 8651,0 | 10535,0 |
| 17→18 | B0→B3 | 17,0 | 78,8 | 61,8 | 9129,4 | 0,0 |
| 18→17 | B0→B2 | 2593,8 | 2593,8 | 0,0 | 2648,6 | 80,2 |
| 18→17 | B0→B3 | 571,0 | 571,4 | 0,4 | 4671,0 | 18,2 |

Tabel 6 merinci perubahan yang membentuk rerata pada Tabel 5. Untuk setiap benih, kolom FN tetap, pulih, hilang dan TP tetap mengikuti empat sel pada Gambar 2. Jumlah keempat kolom selalu 9.326. TP awal mencakup deteksi yang hilang dan yang bertahan. TP akhir mencakup deteksi yang pulih dan yang bertahan.

**Tabel 6. Transisi keputusan XGBoost dari B0 ke B3 pada 9.326 serangan yang sama, 17→18 dengan 500 label.**

| Benih | TP awal | FN tetap | Pulih | Hilang | TP tetap | TP akhir | $\Delta$ TP |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 278 | 8662 | 386 | 0 | 278 | 664 | +386 |
| 7 | 0 | 9326 | 0 | 0 | 0 | 0 | 0 |
| 42 | 11 | 9312 | 3 | 9 | 2 | 5 | -6 |
| 123 | 300 | 9026 | 0 | 300 | 0 | 0 | -300 |
| 2024 | 0 | 9321 | 5 | 0 | 0 | 5 | +5 |

Pada benih 1, semua 278 deteksi awal bertahan dan 386 serangan tambahan terdeteksi. Pada benih 123, seluruh 300 deteksi awal hilang tanpa satu pun pemulihan. Pada benih 7, tidak ada serangan yang terdeteksi sebelum maupun sesudah adaptasi. Dalam kasus terakhir, DLR tidak terdefinisi karena jumlah TP awal nol. Mengisi DLR dengan nol akan menyamakan kondisi tanpa deteksi awal dengan kondisi saat seluruh deteksi awal berhasil dipertahankan.

Benih 42 memberi contoh ketika kedua arah perubahan muncul bersamaan. B0 mendeteksi 11 serangan. B3 mempertahankan dua di antaranya, kehilangan sembilan dan memulihkan tiga dari 9.315 serangan yang semula terlewat. Dengan demikian, jumlah deteksi turun dari 11 menjadi lima meskipun ada tiga kasus yang berhasil dipulihkan. RR sebesar 0,032% dan DLR sebesar 81,82% memakai penyebut yang berbeda. Keduanya tidak dapat langsung dikurangkan untuk menghitung perubahan bersih.

**Perubahan margin pada aliran yang sama.** Pada 17→18, untuk transisi B0 ke B3, rerata perubahan margin berbasis lintasan pohon adalah +0,709 untuk FN yang pulih, −1,257 untuk TP yang hilang dan −0,074 untuk FN yang tetap terlewat. Pada kelompok TP yang hilang, perubahan nilai dasar menyumbang −0,003 dan jumlah perubahan kontribusi fitur −1,254. Rerata hanya mencakup benih dengan kelompok terisi.

Pada 18→17, B2 memulihkan rata-rata 2.593,8 deteksi per benih dan B3 memulihkan 571,4. Rerata kenaikan margin kelompok yang pulih masing-masing 9,847 dan 8,934. Kelompok ini berbeda anggotanya. B2 juga menghasilkan rata-rata 80,2 alarm baru per benih, sedangkan B3 menghasilkan 18,2. Perbandingan ini memperlihatkan biaya tambahan dari pemulihan deteksi.

Pada subsampel 18→17 dengan latar bersama, perubahan rerata atribusi panjang paket balik maksimum untuk FN yang pulih mencapai +3,945, dibandingkan dengan +3,783 berdasarkan lintasan pohon pada aliran yang sama. Pada FN yang tetap terlewat, nilainya +2,137 dan +1,957. Kontribusi positif satu fitur dapat muncul pada kedua kelompok. Pada 17→18, perubahan atribusi jendela awal arah maju untuk TP yang hilang adalah −0,746 dan −0,757. Arah perubahan pada contoh tersebut konsisten, sedangkan besarnya bergantung pada acuan.

#### Penelusuran dua deteksi yang pulih

Gambar 5 menelusuri satu dari tiga deteksi yang pulih pada benih 42 untuk 17→18 serta satu contoh dari arah sebaliknya. Setiap contoh merupakan aliran pertama yang terpilih dalam pengambilan sampel kelompok tersebut. Kami membandingkan B0 dan B3 pada ID yang sama. Sumbu vertikal menyatakan margin dalam satuan log-odds. Batang awal dan akhir menunjukkan margin serangan. Batang di antaranya menunjukkan perubahan nilai dasar, tiga perubahan kontribusi terbesar menurut nilai absolut dan jumlah perubahan 73 fitur lainnya. Angka ditampilkan dengan pembulatan tiga desimal.

![Changes in the attack margin for two recovered detections](gambar5/fig5_margin_changes.png)

*Figure 5. Changes in the attack margin for two recovered detections.*

Pada 17→18, ID 9753707950848202758 memiliki probabilitas serangan 0,35903 sebelum adaptasi dan 0,51239 sesudahnya. Perubahan kontribusi rata-rata selang waktu antarpaket dalam satu aliran (*flow IAT mean*) sebesar +0,290 hampir diimbangi oleh perubahan durasi tidak aktif maksimum sebesar −0,283. Perubahan kontribusi ukuran segmen rata-rata arah balik sebesar +0,263 dan gabungan 73 fitur lain sebesar +0,367 ikut mendorong margin melewati nol. Contoh ini memperlihatkan mengapa melihat satu fitur teratas saja dapat menghasilkan penjelasan yang tidak lengkap.

Pada 18→17, ID 17121528446057169142 mengalami kenaikan probabilitas dari 0,00028 menjadi 0,52545. Perubahan kontribusi panjang paket maksimum arah balik mencapai +3,351. Kontribusi ukuran segmen minimum arah maju berubah dari −4,060 menjadi −2,706. Fitur tersebut masih menurunkan margin serangan pada B3, tetapi pengaruh negatifnya melemah sebesar 1,354. Perubahan bernilai positif ini berbeda maknanya dari kontribusi akhir yang positif.

Skala vertikal kedua panel berbeda karena besar perubahan margin pada kedua aliran sangat berbeda. Keduanya berakhir dekat ambang 0,5 pada skala probabilitas. Karena contoh dipilih dari kelompok yang pulih, hasil ini menjelaskan dua keputusan tertentu. Frekuensi pemulihan dan kehilangan deteksi tetap dihitung dari seluruh panel pada Tabel 5 dan Tabel 6.

### 5.5 Implikasi dan batas validitas

Keuntungan pembobotan bergantung pada arah transfer dan komposisi target. Pada pengujian tambahan tanggal 2 Maret, B6 dengan bobot 50% mencapai ROC-AUC 0,970 tetapi tidak mendeteksi satu pun serangan pada ambang yang digunakan. Hasil pada 22 Februari juga perlu dibaca dengan hati-hati karena hanya ada delapan serangan.

Lima benih mengukur variasi pelatihan pada panel uji yang sama. Generalisasi ke jaringan independen dan lingkungan produksi masih perlu diuji. Atribusi SHAP bergantung pada latar penjelasan dan menggambarkan perilaku model. Analisis ini memerlukan label setelah pengujian dan tidak menetapkan hubungan sebab akibat atau memilih strategi adaptasi secara otomatis.

## 6. Conclusion

Pada panel 2017 ke 2018, XGB mempertahankan kemampuan pemeringkatan tinggi tetapi melewatkan hampir seluruh serangan pada ambang baku. Pada arah sebaliknya, penambahan data sumber tanpa pembobotan menurunkan MCC dibandingkan dengan pelatihan hanya pada 500 label target. Perbedaan ini berbalik pada bobot target 0,75. Karena itu, penilaian manfaat data sumber perlu mengendalikan kontribusi relatif setiap domain. Analisis per jenis kesalahan mengungkap kontribusi berlawanan yang tersembunyi dalam rerata kelas. Namun, kombinasi kepentingan SHAP dan pergeseran fitur belum terbukti sebagai aturan seleksi yang andal. Temuan terkuat penelitian ini adalah kemampuan menelusuri perubahan keputusan pada aliran yang sama serta mengukur deteksi yang hilang bersamaan dengan deteksi yang pulih.

Hasil praktisnya adalah perlunya melaporkan deteksi yang pulih, deteksi yang hilang dan alarm palsu baru secara terpisah. Pengujian berikutnya perlu menilai apakah pola tersebut bertahan pada jaringan independen dengan label yang tersedia secara bertahap.

**Materi pendamping.** [Versi lengkap](paper5-supplementary.md) memuat eksperimen tambahan, rincian per benih dan lampiran dengan penomoran tersendiri. [Skrip pemeriksaan](notebook4/localhost/p5_proposed.py) menghasilkan data Tabel 5.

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
