# Diagnosis Kegagalan Adaptasi Model dan Kelayakan Verifikasi pada Sistem Deteksi Intrusi Jaringan dengan Keterbatasan Data Berlabel

**Judul bahasa Inggris**

Diagnosing Model Adaptation Failures and Assessing Verification Feasibility in Network Intrusion Detection under Limited Label Budgets

**Hero Yudo Martono, Iwan Syarif, Ferry Astika Saputra**  
Departemen Teknik Informatika, Politeknik Elektronika Negeri Surabaya

## Abstract

Ketika distribusi trafik berubah, pengelola sistem deteksi intrusi jaringan perlu menentukan apakah model harus diperbarui dan apakah jumlah label yang tersedia cukup untuk memverifikasi pembaruan tersebut. Penelitian ini membedakan empat kemungkinan penyebab kegagalan adaptasi, yaitu lemahnya kemampuan model dalam mengurutkan risiko, orientasi skor yang terbalik, ambang keputusan yang tidak sesuai, serta kurangnya bukti untuk memverifikasi kandidat pembaruan. Kami merumuskan cara menghitung kebutuhan minimum label setiap kelas sebelum meminta anotasi. Agar batas atas interval kepercayaan Wilson dua sisi 95% untuk tingkat alarm palsu tidak melebihi 10%, verifikasi memerlukan sedikitnya 35 contoh trafik normal, bahkan ketika tidak ada alarm palsu. Kami menguji aturan tersebut dengan memutar ulang rekaman trafik CSE-CIC-IDS2018 dari tujuh hari pengamatan menggunakan XGBoost, Random Forest, dan regresi logistik. Setiap sesi mencakup 18.000 aliran dengan keterlambatan anotasi sebesar 250 aliran. Sistem mengevaluasi penyesuaian ambang, pembalikan orientasi skor, atau pelatihan ulang dan mempertahankan model aktif jika bukti belum memadai. Pada kuota 1%, pemeriksaan kelayakan sebelum anotasi mengurangi rata-rata permintaan dari 176,8 menjadi 164,3 label per sesi. Matriks kebingungan tetap identik pada seluruh 105 pasangan simulasi. Pada kuota 5%, penghematan tambahan hanya 1,9 label per sesi. Dalam perbandingan terpisah pada kuota 5%, verifikasi kandidat menurunkan tingkat alarm palsu dari 3,93% menjadi 0,44%, tetapi juga menurunkan proporsi serangan yang terdeteksi (recall) dari 17,18% menjadi 14,14%. Pada kuota yang sama, keunggulan rata-rata kebijakan adaptif terhadap model statis hilang ketika data 16 Februari dikeluarkan. Tidak ada perbedaan yang signifikan setelah koreksi Holm atas 14 perbandingan. Temuan ini menunjukkan pentingnya membedakan keterbatasan bukti dari kegagalan kandidat serta menilai penghematan label bersama dampaknya terhadap kemampuan mendeteksi serangan.

**Keywords** deteksi intrusi jaringan, anggaran label, kelayakan verifikasi, adaptasi, pergeseran distribusi.

## 1. Introduction

Sistem deteksi intrusi jaringan (NIDS) yang menunjukkan kinerja tinggi pada jaringan asal dapat mengalami penurunan kinerja ketika diterapkan di jaringan lain [[1](#ref-1), [2](#ref-2)]. Di jaringan tujuan, pengelola perlu memantau apakah model masih mampu membedakan trafik normal dari serangan. Ketika kemampuan deteksi menurun, pengelola harus menentukan kapan perlu mengumpulkan label baru dan tindakan apa yang tepat untuk memperbaiki keputusan model.

Salah satu kesulitannya adalah menafsirkan perubahan distribusi trafik. Sebagai contoh, perubahan jadwal pencadangan dapat meningkatkan volume trafik pada jam tertentu tanpa mengurangi ketepatan klasifikasi. Sebaliknya, kemampuan model mendeteksi serangan dapat menurun meskipun ringkasan fitur yang dipantau relatif stabil. Meminta label setiap kali pemantau mengeluarkan alarm berisiko menghabiskan anggaran anotasi untuk perubahan yang tidak memengaruhi deteksi. Pemeriksaan berkala pun dapat melewatkan penurunan kinerja yang terjadi di antara dua jadwal pemeriksaan.

Pilihan tindakan juga bergantung pada cara model memberikan skor risiko. Jika model masih memberi skor lebih tinggi pada serangan daripada pada trafik normal, penyesuaian ambang keputusan mungkin sudah memadai. Jika urutannya terbalik, sistem dapat menguji pembalikan skor. Jika skor kedua kelas sulit dibedakan, pelatihan ulang menjadi pilihan yang perlu diuji. Dalam ketiga situasi tersebut, pengelola memerlukan data berlabel untuk memilih tindakan dan sampel terpisah untuk memeriksa apakah kandidat pembaruan memperbaiki keputusan model aktif.

Pemisahan sampel tersebut membatasi jumlah bukti yang tersedia untuk verifikasi. Misalkan sistem memiliki anggaran 40 label dan mengalokasikan separuhnya untuk verifikasi. Bahkan jika seluruh 20 aliran verifikasi merupakan trafik normal dan tidak ada alarm palsu, batas atas interval kepercayaan Wilson dua sisi 95% untuk tingkat alarm palsu masih sekitar 16,1% [[3](#ref-3)]. Jika pengelola menetapkan batas maksimum 10%, kandidat tidak mungkin memenuhi syarat tersebut dengan anggaran yang tersedia. Dalam kondisi ini, penolakan kandidat belum membuktikan bahwa kinerjanya lebih buruk daripada model aktif.

Penelitian ini menghubungkan diagnosis kegagalan adaptasi dengan pemeriksaan kelayakan verifikasi sebelum sistem meminta label tambahan. Berdasarkan jumlah contoh normal dan serangan yang sudah terkumpul, sistem menghitung kebutuhan minimum label tambahan dan membandingkannya dengan sisa anggaran. Kami menguji pendekatan ini pada trafik CSE-CIC-IDS2018 selama tujuh hari pengamatan untuk menilai berapa banyak label yang dapat dihemat serta bagaimana keputusan menerima atau menolak pembaruan memengaruhi deteksi serangan dan alarm palsu pada trafik berikutnya.

### 1.1 Research Questions

Penelitian ini bermula dari pertanyaan tentang waktu yang tepat untuk meminta label baru. Kami menyelidiki seberapa sering sinyal perubahan distribusi fitur muncul di sekitar waktu ketika model statis mulai mengalami penurunan kinerja. Dengan anggaran dan waktu tunggu label yang sama, kami kemudian menguji apakah pemantauan pergeseran menghasilkan keputusan adaptasi yang lebih baik daripada pemeriksaan berkala. Kami juga menelaah bagaimana pemilihan sampel dan verifikasi kandidat memengaruhi jumlah label yang digunakan, peluang kandidat diterima, dan pemulihan kemampuan deteksi.

Kegagalan verifikasi pada eksperimen awal memunculkan pertanyaan yang kemudian menjadi fokus utama penelitian ini. Ketika pembaruan gagal, bagaimana pengelola dapat membedakan pemeringkatan yang lemah, orientasi skor yang terbalik, ambang keputusan yang kurang tepat, dan bukti verifikasi yang belum memadai? Analisis eksploratif ini juga mengkaji bagaimana penolakan kandidat pembaruan memengaruhi kemampuan deteksi dan tingkat alarm palsu pada trafik berikutnya.

### 1.2 Research Contributions

Kami merumuskan kerangka diagnosis yang menghubungkan empat indikator kegagalan adaptasi dengan tindakan yang dapat diuji. Kerangka ini membantu menentukan kapan sistem perlu menguji penyesuaian ambang, pembalikan skor, atau pelatihan ulang, serta kapan bukti yang tersedia belum cukup untuk menilai kandidat. Kami juga mengidentifikasi keterbatasan diagnosis ketika jumlah sampel berlabel kecil.

Untuk menilai kelayakan verifikasi sebelum meminta label, kami menurunkan batas bawah jumlah label tambahan yang diperlukan berdasarkan jumlah contoh tiap kelas dan persyaratan statistik untuk tingkat alarm palsu dan recall. Jika sisa anggaran berada di bawah batas tersebut, sistem dapat menghentikan permintaan label untuk sesi berjalan. Jika anggaran masih mencukupi, komposisi kelas pada sampel yang diperoleh tetap menentukan apakah verifikasi dapat dilakukan.

Kami menguji kebijakan yang menggunakan hasil diagnosis untuk memilih tindakan adaptasi, lalu membandingkan kandidat dengan model aktif pada sampel verifikasi yang terpisah sebelum penerapan. Kami mengukur dampak penolakan kandidat terhadap trafik berikutnya dan melaporkan penghematan label secara terpisah dari perubahan recall, tingkat alarm palsu, dan koefisien korelasi Matthews (MCC). Kami juga membandingkan pengaruh pemicu pembaruan, pemilihan sampel dan aturan penerimaan pada aliran yang sama. Perbandingan ini membedakan penghematan karena permintaan yang tidak diperlukan dari penggunaan label yang rendah akibat tidak adanya pembaruan.

## 2. Related Work

### 2.1 Domain Shift and Concept Drift

Kajian adaptasi domain membahas konsekuensi perbedaan distribusi sumber dan tujuan [[4](#ref-4)]. Pada aliran data, distribusi bersama pada waktu $t$ dapat ditulis sebagai

$$
P_t(X,Y)=P_t(X)P_t(Y\mid X).\tag{1}
$$

Perubahan $P_t(X)$ dapat diamati melalui fitur tanpa label. Perubahan hubungan $P_t(Y\mid X)$, yang dalam studi ini disebut *concept drift*, memerlukan bukti tambahan [[5](#ref-5)]. Pergantian dataset, perubahan proporsi kelas dan variasi beban jaringan dapat mengubah distribusi fitur. Bahkan penurunan MCC dapat dipengaruhi komposisi kelas. Karena itu, kami menggunakan istilah *pergeseran distribusi fitur* untuk keluaran pemantau.

### 2.2 Drift Monitoring and Active Learning

CUSUM mengakumulasi deviasi terhadap suatu acuan [[6](#ref-6)]. Dalam penelitian ini, masukannya berupa jarak distribusi sehingga pemantauan dapat berjalan sebelum label tersedia. Pembelajaran aktif pada aliran yang berubah mengaitkan pemilihan observasi dengan anggaran anotasi [[7](#ref-7)]. Pemilihan hanya di sekitar batas keputusan dapat melewatkan kesalahan yang dibuat model dengan keyakinan tinggi. Kami menyertakan pengambilan sampel acak sebagai pembanding dan memisahkan sampel pembaruan dari sampel evaluasi.

Alternatif deteksi dan adaptasi mencakup autoencoder [[8](#ref-8)], supervisi mandiri [[9](#ref-9)], pemilihan aktif [[10](#ref-10)] [[11](#ref-11)] dan memori historis [[12](#ref-12)] [[13](#ref-13)].

Pemantauan tanpa label bergantung pada representasi dan sensitivitas terhadap alarm yang tidak diperlukan [[14](#ref-14), [15](#ref-15)]. ADWIN menyesuaikan ukuran jendela [[16](#ref-16)], sedangkan KSWIN menggunakan perbandingan distribusi dalam jendela [[17](#ref-17)]. Uji dua sampel berbasis kernel [[18](#ref-18)] menjadi alternatif bila perubahan struktur multivariat tidak terlihat dari jarak marginal. Dalam evaluasi aliran [[19](#ref-19)], waktu label tersedia menentukan kapan keputusan bisa memengaruhi prediksi [[20](#ref-20), [21](#ref-21)]. Kami menggunakan pendekatan pemilihan aktif [[22](#ref-22)] dan menguji kombinasi ketidakpastian serta keragaman yang terinspirasi oleh literatur pemilihan kelompok [[23](#ref-23)]. Keragaman di sini dihitung dalam ruang fitur masukan.

### 2.3 Cross-Network Transfer and Prior Work

Pada percobaan awal, kami menyelaraskan sembilan fitur berdasarkan besaran trafik yang diukur oleh masing-masing ekstraktor. Kami menggunakan satu model dasar per pengulangan agar pengaruh waktu pembaruan dapat dipelajari secara terpisah. Kalibrasi ambang mengubah keputusan atas skor yang sama. Pelatihan ulang dengan contoh tambahan dapat mengubah urutan skor. Dua tindakan ini diuji terpisah sehingga manfaat pembaruan tidak langsung diatribusikan kepada pemantau.

Transfer lintas jaringan dapat menurunkan performa meskipun evaluasi pada jaringan asal sangat baik [[1](#ref-1), [2](#ref-2)].

Dalam evaluasi lintas jaringan, perbedaan cara merekam dan mengekstraksi fitur memengaruhi keterbandingan data. Penelitian ini mengacu pada UNSW-NB15 [[24](#ref-24)] dan metodologi penyusunan dataset intrusi CIC [[25](#ref-25)]. Kami menggunakan XGBoost [[26](#ref-26)] sebagai model awal dan rekaman CSE-CIC-IDS2018 [[27](#ref-27)] untuk mengevaluasi perubahan kinerja antarhari.

ROC dan kurva presisi--*recall* perlu dibaca bersama prevalensi positif [[28](#ref-28), [29](#ref-29)]. MCC menggunakan empat komponen matriks kebingungan [[30](#ref-30)], tetapi nilai yang dapat dicapai bergantung pada aturan keputusan dan tujuan optimasi [[31](#ref-31), [32](#ref-32)]. Hal ini penting saat model hanya memprediksi satu kelas pada domain baru.

### 2.4 Research Gap and Study Positioning

Jin dan Lee [[33](#ref-33)] membedakan transfer ambang sumber, pengaturan jumlah peringatan berdasarkan kuantil target, dan diagnosis orientasi. Dalam transfer HIKARI-2021 ke CICIDS2017, pembalikan retrospektif memperlihatkan informasi yang tersembunyi pada skor XGBoost. Perbandingan mereka juga menunjukkan bahwa model Transformer dapat memperbaiki pemeringkatan tanpa memperbaiki keputusan pada ambang yang dipindahkan. Di sini pemilihan orientasi dibatasi oleh label penyesuaian yang telah tiba. Label evaluasi hanya dipakai untuk menghitung kinerja serta pembanding retrospektif.

Jeon dan Kim [[34](#ref-34)] menguji bias kedatangan pada kelompok duplikat persis. Mereka memilih antara penyesuaian ambang, pelatihan gabungan dan pelatihan target, serta menahan penerapan saat keragaman validasi kurang memadai. Jeon dan Kim menguji empat classifier dan tujuh kelas serangan. Pemeriksaan keragaman mereka menahan 24 dari 30 penerapan yang keliru. Kami menelaah keputusan yang mendahului pengujian kandidat. Apakah sisa anggaran masih memungkinkan cakupan kelas minimum untuk memenuhi batas statistik tertentu? Karena satuan label berbeda, jumlah label kedua studi tidak dapat dibandingkan langsung.

**Tabel 1.** Perbedaan rancangan yang terdokumentasi pada penelitian terdekat. Setiap baris membatasi perbandingan pada aspek yang dilaporkan.

| Studi | Bukti dan keputusan | Pertanyaan yang kami uji |
| --- | --- | --- |
| Cantone dkk. (2024) | Transfer lintas dataset | Apakah skor masih memisahkan kelas? |
| Pham dkk. (2022) | Jendela aktif dan jeda verifikasi | Kapan label tersedia untuk pembaruan? |
| Nguyen dkk. (2026) | Pemilihan aktif pada pergeseran konsep | Apakah kedua kelas terwakili? |
| Jin dan Lee (2026) | Orientasi retrospektif dan transfer ambang | Bisakah label terbatas mendukung pembalikan? |
| Jeon dan Kim (2026) | Keragaman validasi dan eskalasi tindakan | Kapan anggaran pasti tidak cukup sebelum permintaan? |

Pemantauan perubahan dan pemilihan sampel menentukan dua keputusan yang berbeda. Uji sekuensial Page [[35](#ref-35)] dan kajian Hinkley tentang titik perubahan [[36](#ref-36)] memberi dasar untuk menentukan kapan perubahan perlu diperiksa. Strategi Lewis dan Gale [[37](#ref-37)] memprioritaskan contoh yang klasifikasinya paling tidak pasti. Kami menguji kedua gagasan ini secara terpisah agar dampak waktu permintaan dapat dibedakan dari dampak pemilihan aliran.

Kontribusi yang kami uji adalah hubungan antara diagnosis kegagalan adaptasi, kelayakan memperoleh bukti, dan konsekuensi penolakan kandidat pada trafik berikutnya.

## 3. Proposed Method

Dalam setiap sesi, sistem memprediksi kelas sebelum menerima anotasi. Tujuan operasionalnya adalah menguji kandidat dengan sisa anggaran terbatas sambil mengendalikan alarm palsu dan kehilangan deteksi. Kami membedakan aliran yang membentuk kandidat dari aliran yang memverifikasi kandidat tersebut. Luas di bawah kurva ROC (AUC) mengukur peluang skor serangan melampaui skor normal dengan setengah bobot untuk skor seri. Pembalikan $1-p$ mengubah AUC menjadi satu dikurangi AUC awal.

Gambar 1 memperlihatkan alur deteksi dan adaptasi model. Setiap kali muncul alarm pergeseran distribusi trafik, sistem menerapkan kebijakan permintaan label yang dipilih untuk sesi tersebut. Jika jumlah contoh berlabel pada salah satu kelas belum mencukupi, sistem menyimpan sampel penyesuaian dan verifikasi hingga alarm berikutnya. Detektor aktif tetap memproses aliran baru meskipun P3 telah menghentikan permintaan label.

![Repeated detection and adaptation under policies P1, P2, and P3](../../gambar4/method1_framework.png)

**Figure 1.** Detection and adaptation under policies P1, P2, and P3.

### 3.1 Failure Taxonomy

Eksperimen tambahan memisahkan empat kemungkinan yang dapat muncul bersamaan. F1 menandai pemeringkatan yang lemah jika AUC pada sampel penyesuaian berada dalam rentang 0,4 sampai 0,6. Sistem menguji pelatihan ulang pada sampel target itu saja. F2 menandai dugaan orientasi terbalik jika AUC di bawah 0,4. Sistem mencoba skor 1-p. F3 menandai kemungkinan salah ambang ketika pemeringkatan masih berguna. Sistem mencari ambang pada skor unik setelah menentukan orientasi. F4 menandai keterbatasan bukti ketika cakupan kelas atau ketelitian estimasi tidak memadai. Sistem mempertahankan keputusan lama bila kandidat tidak lolos. Label F1 sampai F4 adalah petunjuk operasional, bukan identifikasi pasti penyebab.

Penyesuaian ambang keputusan mengubah klasifikasi tanpa mengalibrasi ulang probabilitas. Pembalikan skor merupakan tindakan terpisah. Seluruh batas berikut adalah asumsi eksploratif untuk membandingkan keputusan, bukan standar layanan yang sudah divalidasi.

Gambar 2 merangkum urutan tindakan pada konfigurasi acuan. Pemeringkatan yang lemah (F1) memicu pelatihan ulang. Jika orientasi skor terbalik (F2), sistem dapat membalik skor sebelum menyesuaikan ambang (F3). Bukti verifikasi belum memadai (F4) jika jumlah contoh salah satu kelas terlalu sedikit atau estimasi pada sampel verifikasi kurang presisi.

![Failure diagnosis and candidate selection using adjustment-set AUC](../../gambar4/method2_diagnosis.png)

**Figure 2.** Failure diagnosis and candidate selection.

### 3.2 Minimum Evidence for Candidate Verification

Misalkan batas atas interval Wilson dua sisi untuk proporsi alarm palsu (FPR) harus paling tinggi $\alpha$ dan batas bawah recall minimal $\rho$. Untuk $n_0$ contoh normal, nilai batas atas terkecil terjadi saat tidak ada alarm palsu. Untuk $n_1$ serangan, batas bawah terbesar terjadi saat semua terdeteksi. Dengan nilai kritis z, rumus Wilson [[3](#ref-3)] memberikan

$$
U_{\min}=\frac{z^2}{n_0+z^2},\qquad L_{\max}=\frac{n_1}{n_1+z^2}.
$$

Menyelesaikan kedua pertidaksamaan dan membulatkan ke atas menghasilkan syarat perlu berikut. Kami juga mensyaratkan sepuluh contoh setiap kelas.

$$
N_0=\max\left(10,\left\lceil z^2(1-\alpha)/\alpha\right\rceil\right),\quad N_1=\max\left(10,\left\lceil z^2\rho/(1-\rho)\right\rceil\right).
$$

Untuk z = 1,96 dan $\rho$ = 0,50, $N_1$ bernilai 10. Syarat ini optimistis. Kesalahan pada verifikasi dapat menaikkan kebutuhan sampel, dan kandidat masih harus memperbaiki MCC₀.

**Tabel 2.** Kebutuhan dari kelompok kosong dengan pembagian sama dan sepuluh serangan verifikasi.

| Batas FPR | Normal minimum | Label verifikasi | Label total |
| --- | --- | --- | --- |
| 20% | 16 | 26 | 52 |
| 10% | 35 | 45 | 90 |
| 5% | 73 | 83 | 166 |
| 1% | 381 | 391 | 782 |
| 0,1% | 3838 | 3848 | 7696 |

### 3.3 Pre-Adaptation Verification Feasibility Gate

Tuliskan u dan v sebagai hitungan kelas pada kelompok penyesuaian dan verifikasi, serta $[x]_+$ sebagai bagian positif x. Satu pasangan label selalu menambah satu contoh di setiap kelompok. Karena itu banyaknya label tambahan minimum adalah

$$
D_u=\sum_{j=0}^1[10-u_j]_+,\quad D_v=\sum_{j=0}^1[N_j-v_j]_+,\quad B_{\min}=2\max(D_u,D_v).
$$

Setiap kelompok memerlukan setidaknya sejumlah contoh sebesar jumlah kekurangan kedua kelasnya. Dengan alokasi berpasangan, kelompok yang kekurangannya lebih besar menentukan batas bawah. Bila sisa kuota kurang dari $B_{\min}$, tidak ada urutan label yang dapat memenuhi kedua syarat. Sistem menghentikan permintaan untuk sesi itu karena kuota tidak diisi ulang dan tidak ada permintaan tertunda. Jika kuota cukup, komposisi kelas yang diperlukan tetap belum terjamin.

Sebagai contoh, pada batas FPR 10% dan recall 50%, kelompok kosong memerlukan 90 label total. Jika bagian penyesuaian kekurangan satu serangan sedangkan verifikasi kekurangan tiga normal dan dua serangan, jumlah minimum tambahan turun menjadi sepuluh label. Angka 90 tidak diberlakukan kembali pada kelompok yang sudah terisi.

### 3.4 Label Acquisition and Candidate Verification

P1 meminta 90 label acak per alarm atau seluruh sisa kuota jika lebih kecil. P2 mengubah besar permintaan berdasarkan kekurangan kelas. P3 menambahkan pemeriksaan $B_{\min}$ sebelum setiap permintaan P2. Dalam ketiganya, pemantau CUSUM memakai rata-rata jarak Wasserstein sembilan fitur yang dinormalisasi. Acuan dan kalibrasi memakai 5.000 dan 12.000 aliran sumber di luar data latih. Statistik mengakumulasi kelebihan terhadap rerata ditambah setengah simpangan baku, dibatasi di bawah oleh nol. Alarm muncul saat akumulasi melampaui lima simpangan baku.

Setiap 250 aliran, pemantau memeriksa jendela 1.000 aliran terakhir. Setelah alarm, pemantau menunggu 1.250 aliran. Pada P2 dan P3, permintaan pertama setiap kelompok mengambil 90 aliran secara acak dari jendela terakhir. Label tersedia setelah 250 aliran dan keputusan baru berlaku setelah seluruh aliran dengan waktu selesai yang sama diprediksi. Separuh permintaan dialokasikan untuk penyesuaian dan separuh untuk verifikasi. Batas kumulatif adalah 180 atau 900 label per hari. Sisa kuota dapat memperkecil permintaan terakhir.

Kami mengakumulasi bukti sampai sampel penyesuaian memuat sedikitnya sepuluh contoh setiap kelas dan verifikasi memuat sedikitnya sepuluh serangan serta 35 contoh normal. Selama bukti belum cukup, permintaan berikutnya adalah empat kali kekurangan terbesar pada empat hitungan tersebut, dibatasi antara 20 dan 120 label. Aturan ini heuristik. Faktor empat memperkirakan kebutuhan dua kali lipat akibat pembagian kelompok dan dua kali lipat lagi jika separuh contoh berasal dari kelas yang kurang. Asumsi itu lemah pada prevalensi ekstrem. Kami juga menguji faktor dua dan enam.

Jika cakupan terpenuhi, kami menguji kandidat terhadap prediksi aktif pada kelompok verifikasi. Kandidat harus meningkatkan MCC₀, memenuhi batas atas Wilson FPR 10% dan batas bawah recall 50%. Kami memilih dua batas ini untuk menyelidiki persyaratan berbeda bagi alarm palsu dan deteksi minimal separuh serangan. Keduanya merupakan skenario analisis. Sesudah keputusan, kedua kelompok dikosongkan. Kandidat berlaku hanya untuk aliran berikutnya.

Keputusan utama memakai skor sumber yang dibekukan untuk membentuk kandidat baru. Setelah pelatihan ulang, skor ini menggambarkan kesesuaian model asal dan dapat berbeda dari kemampuan model aktif. Varian skor aktif memakai skor dari model terakhir yang diterima, termasuk orientasinya. Ambang saja tidak mengubah urutan skor. Verifikasi kedua varian selalu membandingkan kandidat terhadap prediksi yang sedang berlaku.

Pada contoh di Gambar 3, kelompok penyesuaian dan verifikasi masing-masing berisi 40 aliran. Kelompok verifikasi masih memerlukan tiga aliran normal dan dua serangan. Karena kedua kelompok mendapat alokasi yang sama, sistem membutuhkan sedikitnya lima pasang label tambahan. Jika sisa kuota mencukupi, P3 mengikuti aturan permintaan P2. Kelayakan verifikasi kemudian bergantung pada komposisi kelas yang diperoleh.

![Minimum additional label budget for P3 with two partially filled sets](../../gambar4/method3_gate.png)

**Figure 3.** Minimum additional labels required by P3.

## 4. Experimental Setup

### 4.1 Data Sources and Preprocessing

Enam CSV lokal memasok data tahap pengembangan. Dua sumber publik memakai fitur CIC [[25](#ref-25)] dari CSE-CIC-IDS2018 [[27](#ref-27)] dan UNSW-NB15 [[24](#ref-24)]. Kami menghapus baris dengan durasi nonpositif atau nilai fitur yang tidak valid. Di dalam setiap berkas, vektor fitur dengan label bertentangan dikeluarkan. Kami mempertahankan satu baris per hash fitur dalam representasi tipe data awal, dengan prioritas CIC, UNSW-NB15, lalu AWS. Audit konflik memakai label sebelum simulasi. Prosedur ini mengubah komposisi data dan tidak menjamin pemisahan sesi jaringan. Kolom prediksi lama pada berkas AWS tidak digunakan.

Kami menghitung ulang kedua laju dari hitungan dasar pada semua sumber. Laju byte maju mengukur volume yang dikirim per detik, sedangkan laju paket balik mengukur frekuensi respons. Keduanya mewakili besaran berbeda sehingga tidak dapat dibandingkan sebagai rasio laju dua arah.

Kami memulai dengan segmen berurutan berisi masing-masing 6.000 contoh CIC, UNSW-NB15 dan AWS. Urutan ini menyimulasikan perubahan domain. AWS tidak memiliki penanda waktu yang diperlukan untuk mengukur pemulihan langsung. Dalam analisis awal, 20 label penyesuaian dan 20 label verifikasi digunakan dalam satu pemeriksaan. Materi pendukung memuat protokol asli, pembanding pemantau, definisi M0 sampai M6 serta audit tumpang tindih.

Kami memproses ulang data 16, 21 dan 28 Februari, lalu menambahkan 22 dan 23 Februari. Untuk setiap berkas, kami menyaring tanggal yang tidak sesuai, mengambil kemunculan pertama vektor fitur valid tanpa memilih berdasarkan kelas, lalu menghapus kecocokan dengan cache acuan dan hari yang sudah diproses. Kami membuang sembilan baris bertanggal lain pada berkas 22 Februari. Setiap hari diuji terpisah. Urutan deduplikasi tersebut tidak menyimulasikan pelatihan kronologis antarhari. Kedua hari tambahan berasal dari lingkungan yang sama dan tidak membuktikan transfer antarorganisasi.

### 4.2 Classifiers and Sampling

Kami melatih XGBoost [[26](#ref-26)], Random Forest dan regresi logistik pada 30.000 contoh sumber tanggal 14 Februari untuk setiap benih. XGBoost menggunakan 100 pohon, kedalaman 5 dan laju belajar 0,1. Random Forest memakai 100 pohon dan regresi logistik memakai standardisasi dari data latih serta maksimum 1.000 iterasi. Pelatihan ulang utama memakai keluarga dan parameter yang sama dengan bobot seragam pada contoh penyesuaian target, tanpa contoh sumber.

Kami memakai benih 13, 42, 101, 202 dan 303 pada rekaman yang sama. Setiap sesi memakai 18.000 aliran yang dipilih tanpa pengembalian dengan benih 310 dan diurutkan menurut perkiraan waktu selesai. Data 21 dan 28 Februari mula-mula disisihkan untuk validasi awal. Hasil keduanya telah diketahui saat kebijakan lanjutan dirancang. Pengujian sensitivitas berikut bersifat retrospektif.

### 4.3 Single-Update Protocol and Baselines

Dari 18.000 aliran per hari yang dipilih tanpa pengembalian dan diurutkan menurut estimasi waktu selesai, kami meminta 90 atau 450 label secara acak dari 9.000 aliran awal. Kuota 1% atau 5% berlaku pada bagian awal itu. Separuh label dipakai untuk memilih kandidat dan separuh untuk verifikasi. Setelah jeda 250 aliran, kami menilai keputusan pada 8.750 aliran sisanya. Label evaluasi tidak masuk ke kebijakan. Jadwal tetap ini mengisolasi keputusan adaptasi dari pemantau pergeseran. Karena horizon, sampel dan jadwal berbeda, angka di bawah tidak menggantikan hasil pemutaran ulang sebelumnya.

T1 memakai ambang 0,5. T2 sampai T5 mencari MCC₀ tertinggi pada 99 ambang linear dari 0,01 hingga 0,99, 99 ambang geometrik dari 0,000000001 hingga satu, persentil 1 sampai 99, atau skor unik. MCC₀ bernilai nol bila penyebut MCC nol. Kami memilih ambang terendah jika seri dan mempertahankan T1 bila data penyesuaian hanya memuat satu kelas. O1 sesuai dengan T1 dan O2 membalik skor dengan ambang tetap. O3 memilih orientasi dari label penyesuaian, mencari ambang dan memverifikasi kandidat. T6 mencari ambang pada skor asli bagian uji. O4 memilih orientasi berdasarkan AUC uji lalu mencari ambang pada orientasi itu. T6 dan O4 hanya untuk diagnosis retrospektif.

### 4.4 Repeated-Update Protocol and Baselines

Pada protokol pembaruan berulang, kami menguji apakah diagnosis kegagalan adaptasi tetap membantu ketika sistem dapat memperbarui keputusan beberapa kali dalam satu sesi. Kami menggunakan lima sesi Februari dari pengujian satu pembaruan serta dua sesi tambahan pada 1 dan 2 Maret 2018. Masing-masing sesi memuat 18.000 aliran. Dari setiap berkas Maret kami mengambil kemunculan pertama vektor valid berdasarkan estimasi waktu selesai, membuang kecocokan dengan cache acuan dan sampel Februari, lalu mengambil sampel tanpa pengembalian. Berkas 2 Maret juga disaring terhadap vektor tersisa pada 1 Maret. Setiap sesi dimulai dari model sumber dengan ambang 0,5. Kami menilai seluruh prediksi sebelum label masing-masing aliran dipakai untuk pembaruan. Ini berbeda dari evaluasi bagian akhir sesi pada eksperimen satu pembaruan.

Pembanding berkala mengganti CUSUM dengan jadwal setiap 1.250 aliran mulai aliran ke-1.000. Permintaan tetap memakai 90 label per alarm selama kuota memungkinkan. Varian tanpa uji akhir tetap menuntut cakupan kelas yang sama tetapi langsung menerapkan kandidat. Jika pembalikan atau pelatihan ulang dihilangkan, sistem mengganti tindakan itu dengan penyesuaian ambang pada skor asli. Varian ambang saja menghilangkan keduanya. Setiap pembanding memakai batas biaya yang sama, tetapi jumlah label aktual dapat berbeda.

Gambar 4 membandingkan protokol satu pembaruan (panel A) dengan protokol pembaruan berulang (panel B). Pada evaluasi berulang, setiap hari dimulai dari model sumber dengan ambang 0,5. Kuota 1% dan 5% berarti 180 dan 900 label untuk seluruh 18.000 aliran, berbeda dari 90 dan 450 label untuk 9.000 aliran awal protokol satu pembaruan. Urutan di bawah panel B menggambarkan satu siklus setelah alarm. Waktu munculnya alarm bergantung pada trafik yang diamati. Kelompok verifikasi hanya memakai contoh yang belum digunakan untuk penyesuaian. Label untuk menghitung hasil di luar permintaan tidak pernah diberikan kepada kebijakan.

![Timelines for single and repeated updates](../../gambar4/method4_protocols.png)

**Figure 4.** Single and repeated update protocols.

### 4.5 Computational Cost and Class Prevalence Controls

Untuk membandingkan biaya tindakan, kami memakai bagian penyesuaian yang sama pada protokol satu pembaruan, sebanyak 45 atau 225 contoh. Kami mengukur waktu mencari ambang atau melatih model dengan penghitung monoton lokal, tanpa penyiapan data dan prediksi. Pembanding gabungan menambahkan 30.000 contoh sumber dengan bobot per contoh seragam. Varian berbobot memberi setiap domain separuh bobot total dan mempertahankan jumlah bobot sebesar jumlah baris. Waktu diukur satu kali per konfigurasi pada CPU Windows 11 saat proses lain juga dapat berjalan. Angka ini mengukur biaya relatif lokal.

Kami mengubah proporsi serangan dalam sampel berlabel CIC 21 Februari menjadi 1%, 10%, 25%, 50%, 90% dan 99,77% dengan pengundian binomial. Untuk setiap benih dan kuota 40 atau 450 label, kami mengulang pemilihan 50 kali tanpa pengembalian dalam tiap ulangan. Panel evaluasi terpisah memuat 3.000 aliran per kelas. Pengujian ini mengisolasi komposisi label tanpa urutan waktu. Proporsi terakhir meniru prevalensi AWS tanpa menggandakan 29 contoh normal AWS.

### 4.6 Evaluation Metrics and Statistical Tests

Kami melaporkan MCC₀ sebagai MCC biasa ketika penyebutnya positif dan nol jika penyebutnya nol. MCC yang tidak terdefinisi tetap ditandai pada keluaran mentah. Recall dan FPR yang tidak memiliki penyebut valid tidak diisi dengan nol. Rerata dihitung per simulasi dengan bobot sama. Kami membedakan jumlah kandidat yang dinilai, jumlah yang diterima dan banyaknya permintaan yang sejak awal tidak mungkin memenuhi syarat minimum.

Untuk setiap kuota, kami merata-ratakan MCC₀ tiga model dan lima benih per hari, lalu memasangkan P2 dengan tujuh pembanding pada hari yang sama. Uji dua sisi memakai seluruh 128 pembalikan tanda selisih tujuh hari dengan statistik nilai mutlak rata-rata. Analisis tambahan mengenai P3 dan perubahan satu faktor bersifat deskriptif dan tidak termasuk dalam keluarga 14 uji itu.

### 4.7 Additional Comparison Protocols

P4 dan P5 mengganti pemicu CUSUM pada P3 dengan ADWIN [[16](#ref-16)] dan Page-Hinkley. Keduanya menerima peringkat persentil empiris jarak Wasserstein rata-rata terhadap 45 jendela kalibrasi sumber. Setelah pemanasan dengan deret sumber, pemantau diperbarui setiap 250 aliran dengan jarak minimum 1.250 aliran antaralarm. Kami menggunakan River 0.27.0 dengan delta 0,002 untuk ADWIN dan ambang 4, delta 0,02 serta arah naik untuk Page-Hinkley. Perbandingan ini menguji konfigurasi pemantau beserta transformasi masukannya.

P6 menyisihkan sampel verifikasi secara acak, lalu memilih aliran dengan skor terdekat ke ambang model aktif untuk penyesuaian. P7 mempertahankan pengambilan sampel acak P3 tetapi mengganti alarm dengan jadwal setiap 1.250 aliran. Waktu pertama dipilih secara seragam dari aliran ke-1.000 hingga ke-2.000 dengan langkah 250 sebelum sesi dimulai. P4 sampai P7 tetap menggunakan pemeriksaan kelayakan P3. Perbandingan ini mengisolasi perubahan komponen dalam kerangka yang sama.

P8 mengadaptasi kuantil skor target Jin dan Lee [[33](#ref-33)]. Setiap 250 aliran sejak aliran ke-1.000, sistem menetapkan ambang dari 1.000 skor sumber terbaru pada trafik target untuk proporsi peringatan nominal 1%, 5% atau 10%. Semua skor yang sama dengan ambang memicu peringatan. Ambang baru berlaku setelah seluruh aliran dengan waktu selesai yang sama. P8 tidak meminta label, sehingga kedua kuota anotasi menghasilkan prediksi yang sama.

P9 mengadaptasi urutan tindakan Jeon dan Kim [[34](#ref-34)] dengan jadwal permintaan P3. Sistem mencoba penyesuaian ambang, pelatihan gabungan dengan 30.000 contoh sumber, lalu pelatihan hanya pada sampel penyesuaian target. Setiap tahap memakai persentil ke-90 skor normal pada sampel penyesuaian sebagai ambang. Tahap pertama yang mencapai recall minimal 90% dan FPR maksimal 10% secara empiris pada sampel verifikasi dipilih. Dua tahap pertama juga memerlukan 20 vektor serangan berbeda pada sampel verifikasi. Jika keragaman tidak cukup, sistem menahan penerapan. Jika semua tahap gagal, model aktif dipertahankan. P9 menggunakan sampel verifikasi untuk memilih tahap, tanpa uji Wilson terpisah. Batas label dan durasi sesi tidak memungkinkan pelatihan dengan seluruh label target atau validasi kronologis internal seperti pada studi asal.

Varian eksploratif P3+ mempertahankan sampel verifikasi acak. Pada kelompok penyesuaian, separuh slot dipilih acak. Jika kekurangan kedua kelas berbeda, hingga seperempat slot diprioritaskan untuk kelas prediksi yang lebih kekurangan contoh. Slot tersisa diisi dengan aliran terdekat ke ambang aktif. Kedua alokasi pecahan dibulatkan ke bawah. Selain syarat P3, recall kandidat pada sampel verifikasi tidak boleh lebih rendah daripada recall model aktif.

Kami memakai tujuh hari, tiga pengklasifikasi dan lima benih yang sama. Untuk setiap kuota, kami memasangkan MCC₀ harian P3 dengan sembilan konfigurasi lain. Koreksi Holm diterapkan pada 18 uji pembalikan tanda dua sisi ini secara terpisah dari 14 uji awal. Analisis tambahan bersifat eksploratif karena panel telah digunakan dalam pengembangan metode.

## 5. Results and Discussion

### 5.1 Drift Signals and Verification Failures

Pada aliran campuran, setiap pengulangan menghasilkan satu episode penurunan MCC model statis. Empat episode dimulai setelah 6.000 aliran dan satu setelah 7.000 aliran. Kelima episode memiliki sinyal CUSUM yang berdekatan dengan awal penurunan. Namun, hanya 6 dari 53 sinyal yang berada dalam rentang pencocokan tersebut. Sebanyak 47 sinyal lainnya dapat mencakup pergeseran yang menetap atau blok dengan MCC tidak terdefinisi. Menggolongkan semuanya sebagai alarm palsu akan melebihkan bukti yang tersedia.

Pada aliran campuran, pemilihan berdasarkan ketidakpastian dengan kuota 1% mencapai MCC 0,2000 baik pada jadwal berkala maupun setelah alarm CUSUM. Varian M5 menggabungkan pemicu CUSUM dan pemilihan berdasarkan ketidakpastian. Dalam percobaan awal ini, penerimaan mensyaratkan dua MCC yang terdefinisi.

Pada seluruh kombinasi aliran, kuota dan keterlambatan dalam eksperimen kalibrasi ambang, M5 mencatat 410 pemeriksaan. Sebanyak 255 terkendala sampel satu kelas dan 134 memiliki MCC verifikasi tidak terdefinisi. Hanya 21 pemeriksaan (5,1%) yang memungkinkan perbandingan kedua MCC. Seluruhnya ditolak. Jumlah ini mencakup pemutaran ulang data yang sama dalam konfigurasi berbeda dan tidak mewakili 410 sesi independen.

Kedua berkas AWS berisi 17.753 aliran, termasuk 133 contoh normal. Setelah pembersihan dan penghapusan duplikat, hanya 29 dari 12.588 vektor AWS yang berlabel normal. Dalam keadaan ini, sampel acak berukuran 20 sangat mungkin berisi satu kelas. Proporsi tersebut berasal dari rekaman yang tersedia dan tidak dapat digeneralisasi ke prevalensi serangan pada lingkungan produksi.

Dalam simulasi komposisi label CIC 21 Februari dengan proporsi serangan 99,77%, kedua kelas hadir pada 4,4% dari 250 sampel verifikasi berukuran 20 dan 40,8% dari sampel berukuran 225. Tidak satu pun memenuhi minimum sepuluh per kelas pada kedua bagian. Pada prevalensi 50% dengan 450 label, seluruh pengulangan memenuhi syarat cakupan. Kehadiran kedua kelas saja tidak menjamin verifikasi yang bermakna. Dengan hanya 20 label verifikasi, batas FPR yang dipilih mustahil dipenuhi bahkan jika seluruh label normal. Temuan ini berlaku untuk aturan baru dan tidak menjelaskan secara langsung keputusan M5 yang memakai aturan berbeda.

### 5.2 Failure Diagnosis and Single-Update Results

Seluruh 3.660 serangan dari 18.000 aliran tanggal 16 Februari berlabel DoS Hulk. Pada 21 Februari, 8.371 serangan terdiri dari 8.275 HOIC dan 96 LOIC-UDP. Median durasi aliran pada kedua hari adalah 4,246 detik dan 0,011 detik. Median volume maju sama, yaitu 935 byte. Perbedaan distribusi dan komposisi serangan terjadi bersama sehingga tidak dapat dipisahkan secara kausal.

Pada seluruh sesi 16 Februari, rerata AUC sumber XGBoost mencapai 0,795 meskipun rerata persentil ke-95 skor hanya sekitar 0,000051. Pada 21 Februari AUC turun menjadi 0,525. Sebaliknya, Random Forest memiliki AUC 0,500 pada 16 Februari. Perbedaan ini menjelaskan mengapa pencarian ambang dapat membantu XGBoost sedangkan Random Forest memerlukan bukti tambahan untuk memperbaiki pemeringkatan. AUC di sini menggunakan label sesi lengkap untuk diagnosis retrospektif.

Pada 16 Februari, hasil XGBoost dengan kuota 5% memperlihatkan pengaruh ruang pencarian. MCC₀ rata-rata untuk T2, T3, T4 dan T5 masing-masing 0,000, 0,702, 0,699 dan 0,699. Kebijakan mencapai 0,893 dan pelatihan ulang langsung mencapai 0,979. Hasil ini tidak mendukung klaim bahwa aturan diagnosis selalu memilih tindakan terbaik. Pada 28 Februari, pelatihan ulang XGBoost hanya menghasilkan 0,010. Bagian uji 22 dan 23 Februari masing-masing memuat enam dan satu serangan. Kami tidak menarik kesimpulan umum dari recall kedua hari itu.

**Tabel 3.** Rerata MCC₀ lima benih pada kuota 5%. Tabel ini menampilkan tiga hari dengan sedikitnya 100 serangan pada bagian uji. LR adalah regresi logistik, RF adalah Random Forest dan XGB adalah XGBoost. Kolom tanpa verifikasi menjalankan tindakan terpilih secara langsung.

| Februari | Model | Serangan | Statis | Tanpa verifikasi | Kebijakan |
| --- | --- | --- | --- | --- | --- |
| 16 | LR | 1155 | 0,000 | 0,861 | 0,861 |
| 16 | RF | 1155 | 0,000 | 0,982 | 0,982 |
| 16 | XGB | 1155 | 0,000 | 0,893 | 0,893 |
| 21 | LR | 139 | 0,825 | -0,010 | 0,825 |
| 21 | RF | 139 | 0,000 | 0,398 | 0,000 |
| 21 | XGB | 139 | 0,000 | 0,466 | 0,000 |
| 28 | LR | 642 | -0,009 | 0,043 | -0,009 |
| 28 | RF | 642 | -0,001 | 0,017 | -0,001 |
| 28 | XGB | 642 | 0,002 | 0,010 | 0,002 |

![MCC₀ by day, classifier, and verification policy](../../gambar4/fig1_daily.png)

**Figure 5.** MCC₀ by day and verification policy.

Gambar 5 memperlihatkan bagaimana verifikasi memengaruhi MCC₀ setiap model pada hari uji yang berbeda (Tabel 3). Dari 150 kombinasi hari, kuota, model dan benih, sebanyak 99 kekurangan cakupan kelas saat penyesuaian dan sembilan saat verifikasi. Dua kandidat tidak meningkatkan MCC₀ verifikasi dan 25 gagal pada batas FPR. Semua 15 penerimaan terjadi pada 16 Februari dengan kuota 5%. Dibandingkan menjalankan tindakan terpilih tanpa verifikasi, keputusan akhir meningkatkan MCC₀ pada lima kombinasi, menurunkannya pada 31 dan tidak mengubahnya pada 114. Kelima benih memakai kembali rekaman yang sama. Hitungan ini deskriptif dan tidak mewakili 150 hari independen.

Pada 21 Februari dengan kuota 5%, tidak satu pun sampel verifikasi memiliki 35 contoh normal. Penolakan mempertahankan MCC₀ regresi logistik sebesar 0,825 ketika pembalikan dan penyesuaian ambang akan menghasilkan nilai rata-rata negatif. Sebaliknya, sistem menolak kandidat XGBoost dan Random Forest yang setelah dilatih ulang mencapai MCC₀ lebih tinggi pada data uji daripada model statis masing-masing. Kandidat XGBoost yang dilatih ulang mencapai recall 0,309 dan FPR 0,002 pada bagian uji. Kenaikan MCC₀ itu tidak berarti target recall 0,50 terpenuhi. Label uji hanya dipakai untuk menilai konsekuensi sesudah keputusan.

### 5.3 Recalibration and Retraining Costs

**Tabel 4.** MCC₀ rata-rata dan median waktu lokal dalam milidetik pada 17 konfigurasi yang memenuhi cakupan per model. Setiap sel memuat MCC₀ dan waktu.

| Model | Ambang | Target | Gabungan | Berbobot |
| --- | --- | --- | --- | --- |
| XGB | 0,496 / 0,18 | 0,628 / 42,67 | 0,339 / 205,93 | 0,510 / 191,86 |
| RF | 0,001 / 0,19 | 0,636 / 177,36 | 0,385 / 920,36 | 0,463 / 779,45 |
| LR | 0,455 / 0,18 | 0,558 / 6,80 | 0,241 / 97,98 | 0,477 / 133,88 |

Gambar 6 membandingkan rerata MCC₀ dan waktu komputasi median pada Tabel 4. Sumbu waktu menggunakan skala logaritmik. Pada ketiga pengklasifikasi, penyesuaian ambang memerlukan waktu paling singkat, sedangkan pelatihan ulang hanya dengan data target menghasilkan rerata MCC₀ tertinggi.

![Mean MCC₀ and median runtime for four adaptation strategies](../../gambar4/fig2_cost.png)

**Figure 6.** Detection performance and runtime by strategy.

Hanya 17 dari 50 kombinasi hari, kuota dan benih per model memiliki sepuluh contoh setiap kelas pada bagian penyesuaian. Tabel ini membandingkan kandidat langsung sebelum verifikasi pada kelompok yang sama. Pada 16 Februari dengan kuota 5%, XGBoost mencapai MCC₀ 0,979 dengan pelatihan target, 0,704 dengan gabungan seragam dan 0,940 dengan gabungan berbobot. Tambahan data sumber tidak otomatis memperbaiki hasil. Pencarian ambang lebih murah jika urutan skor masih informatif, sedangkan rerata MCC₀ per tindakan tidak menjadi aturan pemilihan di waktu operasi.

### 5.4 Label Use and Verification Under Repeated Updates

**Tabel 5(a).** Kinerja P1 (permintaan tetap), P2 (permintaan adaptif) dan P3 (usulan utama). Label adalah rerata aktual per sesi. Kolom buntu menghitung permintaan saat kuota sudah tidak cukup, bukan jumlah label. Dua kolom terakhir menghitung kandidat yang diperiksa dan diterima dari 105 simulasi per baris.

| Kuota | Aturan | MCC₀ | Recall | FPR | Label | Buntu | Diuji | Lolos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1% | P1 | 0,1137 | 0,1353 | 0,0210 | 180,00 | 0 | 24 | 13 |
| 1% | P2 | 0,1138 | 0,1283 | 0,0139 | 176,80 | 66 | 30 | 12 |
| 1% | P3 | 0,1138 | 0,1283 | 0,0139 | 164,34 | 0 | 30 | 12 |
| 5% | P1 | 0,1542 | 0,1511 | 0,0039 | 804,86 | 0 | 141 | 39 |
| 5% | P2 | 0,1396 | 0,1414 | 0,0044 | 540,69 | 12 | 120 | 39 |
| 5% | P3 | 0,1396 | 0,1414 | 0,0044 | 538,74 | 0 | 120 | 39 |

**Tabel 5(b).** Perbandingan langsung P3 dengan P1 dan P2. Penghematan dihitung terhadap rerata label acuan. Selisih kinerja dihitung dari nilai P3 dikurangi acuan sebelum pembulatan. Selisih recall dan FPR dinyatakan dalam poin persentase.

| Kuota | Acuan | Label dihemat | Hemat (%) | Δ MCC₀ | Δ Recall | Δ FPR |
| --- | --- | --- | --- | --- | --- | --- |
| 1% | P1 | 15,66 | 8,70 | +0,0001 | -0,70 | -0,71 |
| 1% | P2 | 12,46 | 7,05 | 0,0000 | 0,00 | 0,00 |
| 5% | P1 | 266,11 | 33,06 | -0,0145 | -0,97 | +0,06 |
| 5% | P2 | 1,94 | 0,36 | 0,0000 | 0,00 | 0,00 |

Perbandingan dengan P1 mencakup dua perubahan sekaligus, yaitu penyesuaian ukuran permintaan dan pemeriksaan kelayakan. Perbandingan dengan P2 mengisolasi kontribusi pemeriksaan kelayakan. Pada kuota 1%, sebanyak 654 dari 1.308 label yang dihemat terhadap P2 berasal dari 16 Februari. Pada kuota 5%, seluruh 204 label yang dihemat berasal dari 21 Februari. Penghematan bergantung pada seberapa sering sisa kuota tidak lagi mencukupi untuk verifikasi.

Gambar 7 menunjukkan bahwa pada kuota 5%, penggunaan label turun tajam dari P1 ke P2 dan hanya sedikit dari P2 ke P3. Pada kedua kuota, P3 menghindari seluruh permintaan yang masih dilakukan P2 ketika sisa anggaran sudah tidak mencukupi untuk verifikasi (Tabel 5).

![Label use and infeasible requests under P1, P2, and P3](../../gambar4/fig3_labels.png)

**Figure 7.** Label use and infeasible requests by policy.

P3 menghentikan permintaan pada 66 dari 105 simulasi berkuota 1% dan 12 dari 105 simulasi berkuota 5%. Penghematan relatif terhadap P2 masing-masing sebesar 7,05% dan 0,36%. Pada seluruh 210 pasangan, matriks kebingungan, jumlah kandidat serta penerimaan sama. Kesamaan ini mengikuti desain. Ketika cakupan sudah mustahil dipenuhi dan label hanya dipakai untuk pembaruan itu, menambah label tidak dapat mengubah keputusan. Manfaat empiris yang perlu diukur adalah seberapa sering kondisi itu muncul dan besarnya biaya yang dapat dihindari.

Perbandingan P1 dengan P2 menjawab pertanyaan berbeda. Pada kuota 5%, besar permintaan yang menyesuaikan kekurangan kelas menghemat 32,8% label dengan penurunan MCC₀ sebesar 0,0145. Penghematan ini tidak boleh seluruhnya diatribusikan kepada pemeriksaan awal P3.

Pada kuota 5%, P2 menerima 39 pembaruan dari 120 kandidat di 105 simulasi. Sebanyak 25 penerimaan terjadi pada 16 Februari, 13 pada 21 Februari dan satu pada 2 Maret. Permintaan adaptif menghemat rata-rata 264,2 label per sesi dibandingkan permintaan tetap, dengan penurunan MCC₀ rata-rata 0,0145. Pada 2 Maret, MCC₀ turun dari 0,0884 menjadi 0,0077. Pada 1 Maret tidak ada pembaruan yang diterima. Kedua sesi Maret mencakup 4.174 dan 633 serangan. Hasil ini membatasi klaim manfaat adaptasi pada hari tambahan.

### 5.5 Robustness Across Days and Decision Rules

#### Leave-One-Day-Out Analysis

**Tabel 6.** Selisih rerata MCC₀ antara P2 dan model statis. Setiap penghapusan merata-ratakan ulang enam hari tersisa tanpa melatih ulang model.

| Hari dikeluarkan | Kuota 1% | Kuota 5% |
| --- | --- | --- |
| Tidak ada | 0,0708 | 0,0966 |
| 16 Februari | 0,0000 | -0,0021 |
| 21 Februari | 0,0826 | 0,1156 |
| 22 Februari | 0,0826 | 0,1127 |
| 23 Februari | 0,0826 | 0,1127 |
| 28 Februari | 0,0826 | 0,1127 |
| 1 Maret | 0,0826 | 0,1127 |
| 2 Maret | 0,0826 | 0,1119 |

![Leave-one-day-out differences in MCC₀ between P2 and the static model](../../gambar4/fig4_days.png)

**Figure 8.** Effect of excluding each test day on MCC₀.

Garis vertikal pada Gambar 8 menandai selisih nol antara MCC₀ P2 dan model statis. Hanya ketika 16 Februari dikeluarkan, selisih rerata menjadi nol pada kuota 1% dan sedikit negatif (−0,0021) pada kuota 5% (Tabel 6). Pada kuota 5%, mengeluarkan hari lain tetap menghasilkan selisih positif antara 0,1119 dan 0,1156. Diagnosis berhasil pada kondisi tertentu dan tidak menunjukkan pemulihan umum lintas trafik.

#### Sensitivity to Decision Rules and Preprocessing

**Tabel 7.** Sensitivitas P3. Dua kolom pertama setelah varian memuat MCC₀ pada masing-masing kuota. Kolom lainnya memakai kuota 5%.

| Varian | 1% | 5% | Recall | FPR | Label | Lolos |
| --- | --- | --- | --- | --- | --- | --- |
| Acuan | 0,1138 | 0,1396 | 0,1414 | 0,0044 | 538,7 | 39 |
| AUC 0,30 dan 0,70 | 0,1134 | 0,1380 | 0,1430 | 0,0052 | 538,7 | 41 |
| AUC 0,35 dan 0,65 | 0,1134 | 0,1391 | 0,1430 | 0,0051 | 538,7 | 40 |
| AUC 0,45 dan 0,55 | 0,1138 | 0,1407 | 0,1414 | 0,0043 | 538,7 | 38 |
| Batas FPR 5% | 0,0430 | 0,1460 | 0,1314 | 0,0007 | 653,9 | 24 |
| Batas FPR 20% | 0,1435 | 0,1533 | 0,1574 | 0,0035 | 532,2 | 42 |
| Batas recall 30% | 0,1138 | 0,1419 | 0,1422 | 0,0033 | 538,7 | 40 |
| Batas recall 70% | 0,1071 | 0,1255 | 0,1353 | 0,0136 | 538,7 | 35 |
| Faktor 2 | 0,1094 | 0,1321 | 0,1226 | 0,0013 | 414,3 | 35 |
| Faktor 6 | 0,1134 | 0,1390 | 0,1429 | 0,0051 | 647,1 | 40 |
| Skor aktif | 0,1138 | 0,1393 | 0,1411 | 0,0045 | 538,7 | 38 |
| Deduplikasi per hari | 0,1069 | 0,1410 | 0,1301 | 0,0042 | 546,7 | 36 |

Garis putus-putus pada Gambar 9 menandai MCC₀ acuan untuk setiap kuota. Pada kuota 1%, perubahan batas atas FPR menghasilkan kenaikan sekaligus penurunan MCC₀ terbesar terhadap acuan di antara variasi yang diuji (Tabel 7).

![Sensitivity of MCC₀ to P3 decision rules and preprocessing](../../gambar4/fig5_sensitivity.png)

**Figure 9.** Sensitivity of P3 to decision rules and preprocessing.

Acuan memakai batas AUC 0,40 dan 0,60, FPR 10%, recall 50%, faktor empat dan skor sumber. Perubahan batas AUC memberi rentang MCC₀ 0,1380 sampai 0,1407 pada kuota 5%. Kestabilan rerata tidak menghilangkan ketidakpastian keputusan pada AUC yang berdekatan dengan batas. Faktor dua mengurangi biaya dan MCC₀, sementara faktor enam menambah biaya tanpa memperbaiki MCC₀ rata-rata.

Batas FPR yang lebih ketat mengubah kebutuhan bukti sekaligus jalur pengambilan sampel. Pada kuota 1% dan batas FPR 5%, tiga kandidat diperiksa dan tidak satu pun diterima. Pada kuota 5%, mengubah dasar diagnosis menjadi skor aktif mengurangi jumlah penerimaan dari 39 menjadi 38. Analisis ini menguji ketergantungan terhadap kebijakan. Kami tidak memilih parameter terbaik dari tujuh hari yang sama.

Sebagai kontrol deduplikasi, kami tetap membuang kecocokan dengan cache acuan dan mempertahankan satu vektor per hari, tetapi mengizinkan pengulangan antarhari target. Kami mengambil ulang 18.000 aliran per sesi dengan benih yang sama. Komposisi sampel berubah bersama aturan penyaringan. Selisih MCC₀ terhadap P3 masing-masing sebesar -0,0069 dan +0,0013 pada kuota 1% dan 5%.

#### Temporal Validation on the Source Network

Kami menguji kembali data 14 Februari karena MCC sumber mendekati satu. Kami mengurutkan aliran menurut estimasi waktu selesai, memilih kemunculan pertama setiap vektor tanpa menyaring konflik berdasarkan kelas dan melatih model pada 30.000 contoh acak sebelum titik potong. Pada pemisahan awal 70%, seluruh 165.004 aliran sesudah titik potong berlabel normal. Kami kemudian memeriksa dua pemisahan tambahan. Pada 50% juga tidak ada serangan di bagian uji. Pada 30%, bagian uji memuat 20.493 serangan di antara 385.009 aliran. Dengan ambang 0,5, rerata MCC lima benih mencapai 0,9980 untuk XGBoost, 0,9987 untuk Random Forest dan 0,9873 untuk regresi logistik. Jadi kinerja tinggi masih terlihat pada satu blok waktu dengan kedua kelas. Pada dua blok satu kelas, MCC dan recall tidak terdefinisi. Uji ini tidak memisahkan host dan tidak mengisolasi pengaruh deduplikasi dari perubahan pembagian waktu.

### 5.6 Ablation Study and Paired Comparisons

**Tabel 8.** Ablasi pada P2. Tiap baris merangkum 105 simulasi. Varian tanpa uji akhir tetap mensyaratkan cakupan kelas.

| Kuota | Metode | MCC₀ | Recall | FPR | Label |
| --- | --- | --- | --- | --- | --- |
| 1% | Statis | 0,0430 | 0,0545 | 0,0003 | 0,0 |
| 1% | Berkala | 0,1116 | 0,1239 | 0,0099 | 180,0 |
| 1% | Permintaan tetap | 0,1137 | 0,1353 | 0,0210 | 180,0 |
| 1% | P2 | 0,1138 | 0,1283 | 0,0139 | 176,8 |
| 1% | Tanpa uji akhir | 0,1082 | 0,1516 | 0,0413 | 176,8 |
| 1% | Tanpa latih ulang | 0,0768 | 0,0959 | 0,0137 | 176,8 |
| 1% | Tanpa pembalikan | 0,1138 | 0,1283 | 0,0139 | 176,8 |
| 1% | Ambang saja | 0,0768 | 0,0959 | 0,0137 | 176,8 |
| 5% | Statis | 0,0430 | 0,0545 | 0,0003 | 0,0 |
| 5% | Berkala | 0,1435 | 0,1413 | 0,0037 | 620,3 |
| 5% | Permintaan tetap | 0,1542 | 0,1511 | 0,0039 | 804,9 |
| 5% | P2 | 0,1396 | 0,1414 | 0,0044 | 540,7 |
| 5% | Tanpa uji akhir | 0,1278 | 0,1718 | 0,0393 | 540,7 |
| 5% | Tanpa latih ulang | 0,1010 | 0,1079 | 0,0038 | 540,7 |
| 5% | Tanpa pembalikan | 0,1361 | 0,1368 | 0,0042 | 540,7 |
| 5% | Ambang saja | 0,0975 | 0,1034 | 0,0035 | 540,7 |

Baris yang disorot pada Gambar 10 menunjukkan bahwa penghapusan verifikasi akhir meningkatkan recall sekaligus FPR pada kedua kuota. Kedua metrik ditampilkan dalam persen (Tabel 8).

![MCC₀, recall, and false positive rate in the P2 ablation study](../../gambar4/fig6_ablation.png)

**Figure 10.** Effects of removing adaptation components.

Pada kuota 5%, menghilangkan pelatihan ulang menurunkan rerata MCC₀ sebesar 0,0386 atau sekitar 27,7%. Menghilangkan pembalikan skor menurunkannya sebesar 0,0035. Ini perbandingan deskriptif. Mengganti pemicu CUSUM dengan jadwal berkala sedikit menaikkan MCC₀ pada kuota 5% dan menurunkannya pada kuota 1%.

Nilai p terkecil adalah 0,0625 untuk perbandingan dengan varian tanpa uji akhir pada kuota 5%. Setelah koreksi Holm atas 14 perbandingan, nilai terkecil menjadi 0,875. Hanya tujuh hari dari satu lingkungan tersedia. Asumsi independensi hari dan simetri selisih belum terjamin. Hasil eksploratif ini tidak membuktikan kesetaraan metode.

#### Sensitivity to Individual Monitoring Features

Untuk menguji apakah penghematan bergantung pada satu fitur trafik, kami mengeluarkan setiap fitur secara bergantian dari pemantau CUSUM dan menghitung ulang acuan serta ambang alarm dari sumber. Ketiga pengklasifikasi tetap menerima kesembilan fitur. Kami mengulang P1, P2 dan P3 pada panel dan benih yang sama. Analisis ini bersifat eksploratif dan terpisah dari uji hipotesis utama.

Penghapusan rata-rata panjang paket arah maju dari pemantau menghasilkan kenaikan terbesar pada rerata MCC₀ P3 di kedua kuota, dari 0,1138 menjadi 0,1194 pada kuota 1% dan dari 0,1396 menjadi 0,1440 pada kuota 5%. Namun, pada kuota 5%, P3 tetap berada di bawah P1 pada seluruh penghapusan fitur tunggal. Perubahan jadwal alarm juga mengubah aliran yang dapat dipilih untuk anotasi. Hasil ini belum cukup untuk merekomendasikan penghapusan fitur tersebut pada jaringan lain.

Pada sembilan konfigurasi penghapusan, P3 menghemat rata-rata 10,63–12,34 label per sesi terhadap P2 pada kuota 1% dan 1,89–2,40 pada kuota 5%. Matriks kebingungan dan jumlah pembaruan yang diterima tetap identik antara P2 dan P3 pada seluruh 1.890 pasangan simulasi tambahan. Dengan demikian, manfaat penghematan dari pemeriksaan kelayakan tetap terlihat ketika komposisi fitur pemantau berubah.

#### Comparison with Alternative Adaptation Policies

Tabel 9 dan 10 mengelompokkan kebijakan menurut perannya. Kontrol internal P1, P2 dan P7 disajikan lebih dahulu, diikuti pembanding dari literatur, varian eksploratif P3+ dan usulan utama P3. P1 meminta jumlah label tetap setiap kali alarm muncul, sedangkan P2 menyesuaikannya dengan kekurangan contoh tiap kelas. P3 menambahkan pemeriksaan kelayakan sebelum menjalankan aturan P2. P3+ mengubah pemilihan sampel dan menambah syarat penerimaan. P4–P6 menguji komponen dari literatur dalam kerangka P3, P7 merupakan kontrol internal, sedangkan P8 dan P9 mengadaptasi sebagian prosedur studi terdahulu. Angka dalam kurung pada P8 menunjukkan proporsi peringatan nominal, terpisah dari kuota label pada kepala kolom. Semua nilai berasal dari simulasi penelitian ini.

**Tabel 9.** Metode dan rerata MCC₀ menurut kuota label.

| Kode | Metode | Asal pendekatan | MCC₀ (1%) | MCC₀ (5%) |
| --- | --- | --- | --- | --- |
| P1 | Permintaan tetap | Kontrol internal | 0,1137 | 0,1542 |
| P2 | Permintaan adaptif | Kontrol internal | 0,1138 | 0,1396 |
| P7 | Jadwal dengan awal acak | Kontrol internal | 0,1221 | 0,1389 |
| P4 | ADWIN | Bifet dan Gavaldà (2007) [[16](#ref-16)] | 0,0430 | 0,0430 |
| P5 | Page-Hinkley | Page (1954) [[35](#ref-35)] dan Hinkley (1970) [[36](#ref-36)] | 0,0430 | 0,0430 |
| P6 | Uncertainty sampling | Lewis dan Gale (1994) [[37](#ref-37)] | 0,0801 | 0,0817 |
| P8 (1%) | Kuantil skor target | Jin dan Lee (2026) [[33](#ref-33)] | -0,0080 | -0,0080 |
| P8 (5%) | Kuantil skor target | Jin dan Lee (2026) [[33](#ref-33)] | 0,0150 | 0,0150 |
| P8 (10%) | Kuantil skor target | Jin dan Lee (2026) [[33](#ref-33)] | 0,0139 | 0,0139 |
| P9 | Adaptasi bertahap | Jeon dan Kim (2026) [[34](#ref-34)] | 0,0391 | 0,0447 |
| P3+ | Pemilihan sampel campuran | Varian eksploratif | 0,1148 | 0,1221 |
| **P3** | **Pemeriksaan kelayakan** | **Usulan utama** | **0,1138** | **0,1396** |

Pada kuota 5%, P1 mencapai MCC₀ tertinggi (0,1542) dengan rata-rata 804,86 label per sesi. P3 menggunakan 538,74 label, atau 33,06% lebih sedikit, dengan MCC₀ 0,1396. Untuk mengukur pengaruh pemeriksaan kelayakan saja, pembanding yang tepat adalah P2. Pada kuota 1%, P3 menghemat 7,05% label terhadap P2, sedangkan pada kuota 5% penghematannya 0,36%. Penambahan P1 dan P2 dari Tabel 5 ke dalam ringkasan ini tidak mengubah kelompok 18 uji tambahan.

**Tabel 10.** Kinerja dan penggunaan label per kebijakan. Setiap baris merangkum 105 simulasi. Label adalah rerata per sesi dan Lolos adalah jumlah pembaruan yang diterima. P8 tidak menguji kandidat.

| Kuota | Kode | Recall | FPR | Label | Lolos |
| --- | --- | --- | --- | --- | --- |
| 1% | P1 | 0,1353 | 0,0210 | 180,00 | 13 |
| 1% | P2 | 0,1283 | 0,0139 | 176,80 | 12 |
| 1% | P7 | 0,1251 | 0,0078 | 163,83 | 13 |
| 1% | P4 | 0,0545 | 0,0003 | 0,00 | 0 |
| 1% | P5 | 0,0545 | 0,0003 | 90,00 | 0 |
| 1% | P6 | 0,0868 | 0,0005 | 166,55 | 5 |
| 1% | P8 (1%) | 0,3474 | 0,3264 | 0,00 | — |
| 1% | P8 (5%) | 0,4676 | 0,4029 | 0,00 | — |
| 1% | P8 (10%) | 0,5070 | 0,4348 | 0,00 | — |
| 1% | P9 | 0,0786 | 0,0287 | 164,34 | 4 |
| 1% | P3+ | 0,1283 | 0,0127 | 164,17 | 12 |
| **1%** | **P3** | **0,1283** | **0,0139** | **164,34** | **12** |
| 5% | P1 | 0,1511 | 0,0039 | 804,86 | 39 |
| 5% | P2 | 0,1414 | 0,0044 | 540,69 | 39 |
| 5% | P7 | 0,1362 | 0,0033 | 599,14 | 32 |
| 5% | P4 | 0,0545 | 0,0003 | 0,00 | 0 |
| 5% | P5 | 0,0545 | 0,0003 | 90,00 | 0 |
| 5% | P6 | 0,0883 | 0,0008 | 544,59 | 16 |
| 5% | P8 (1%) | 0,3474 | 0,3264 | 0,00 | — |
| 5% | P8 (5%) | 0,4676 | 0,4029 | 0,00 | — |
| 5% | P8 (10%) | 0,5070 | 0,4348 | 0,00 | — |
| 5% | P9 | 0,0798 | 0,0189 | 538,74 | 11 |
| 5% | P3+ | 0,1341 | 0,0133 | 541,09 | 31 |
| **5%** | **P3** | **0,1414** | **0,0044** | **538,74** | **39** |


Gambar 11 memperlihatkan bahwa penggunaan label yang rendah dapat terjadi karena pemantau tidak memicu pembaruan. Pada 35 pasangan hari dan benih, ADWIN tidak menghasilkan alarm dengan delta 0,002. Page-Hinkley menghasilkan satu alarm per pasangan, tetapi tidak ada sampel yang memenuhi persyaratan untuk menguji kandidat. Akibatnya, P4 dan P5 mempertahankan prediksi statis. Dalam pemeriksaan sensitivitas terpisah, ADWIN menghasilkan 31 alarm pada delta 0,01 serta 35 alarm pada masing-masing delta 0,05 dan 0,20. Kami hanya menghitung alarm untuk parameter tambahan tersebut.

![Detection performance and label use by policy](../../gambar4/fig7_comparison.png)

**Figure 11.** Detection performance and label use by policy.

Pada kuota 1%, P7 mencapai MCC₀ 0,1221 dibandingkan dengan 0,1138 untuk P3. Pada kuota 5%, selisihnya berbalik dan kecil (0,1389 untuk P7 dan 0,1396 untuk P3), sementara P3 menggunakan rata-rata 60,40 label lebih sedikit. P6 menghasilkan MCC₀ lebih rendah daripada P3 pada kedua kuota. Memusatkan sampel penyesuaian di dekat ambang tidak selalu menyediakan contoh yang sesuai untuk tindakan berikutnya.

P8 mencapai recall tertinggi di antara konfigurasi pada Tabel 10, tetapi FPR mencapai 32,64% hingga 43,48%. Banyaknya skor yang sama dengan ambang dan perubahan distribusi antarjendela memungkinkan proporsi peringatan aktual melampaui kuota nominal. Dengan jumlah label yang sama, P3 menghasilkan MCC₀ dan recall lebih tinggi serta FPR lebih rendah daripada P9 pada kedua kuota. Hasil ini berlaku untuk adaptasi komponen yang diuji. Protokol, data dan aturan penerimaan berbeda dari publikasi asal.

Berdasarkan nilai sebelum pembulatan, P3+ menaikkan rerata MCC₀ sebesar 0,0009 pada kuota 1%, tetapi menurunkannya sebesar 0,0176 pada kuota 5%. Pada 16 Februari dengan kuota 5%, MCC₀ turun dari 0,6888 menjadi 0,5652. Setelah hari itu dikeluarkan, selisih P3+ terhadap P3 hanya +0,0001. Persyaratan recall pada sampel verifikasi tidak menjamin recall yang sama pada trafik berikutnya. Nilai p terkecil dari 18 uji tambahan adalah 0,03125 sebelum koreksi dan 0,5625 setelah koreksi Holm. Dengan tujuh hari pengamatan, hasil ini belum menunjukkan keunggulan yang konsisten antarhari.

### 5.7 Operational Implications and Limitations

Bukti yang tidak cukup perlu dibedakan dari hasil verifikasi yang buruk. Pada kelompok pertama, label yang tersisa tidak dapat memenuhi syarat, atau contoh kelas minoritas belum terkumpul. Pada kelompok kedua, kandidat dapat dinilai tetapi tidak meningkatkan MCC₀ atau gagal memenuhi batas Wilson. Mencatat keduanya dalam satu kategori penolakan menyamarkan keputusan yang bisa dihindari.

Pada kuota 5%, uji akhir P2 menurunkan FPR dari 3,93% menjadi 0,44% dibandingkan penerapan langsung setelah cakupan terpenuhi. Recall juga turun dari 17,18% menjadi 14,14%. Dengan demikian, penurunan relatif alarm palsu sekitar 89% disertai penurunan relatif recall sekitar 18%. Recall 14,14% terlalu rendah untuk merekomendasikan penggunaan operasional. Batas recall pada sampel verifikasi tidak menjamin recall pada aliran berikutnya.

Interval Wilson mengasumsikan percobaan binomial. Korelasi trafik dan evaluasi berulang dapat mengurangi cakupan nominal. Batas yang diturunkan adalah syarat aritmetika bagi aturan tersebut, bukan jaminan risiko produksi. Tujuh hari dari lingkungan yang sama tidak cukup untuk menilai ketergantungan antarjaringan.

Kami memulai ulang model setiap hari. Hasil tidak mencakup pembelajaran berkelanjutan lintas hari. Filter konflik pada cache sumber lama, ambiguitas waktu, keberadaan hanya delapan serangan pada masing-masing sesi 22 dan 23 Februari, serta ketiadaan penanda waktu pada rekaman AWS membatasi kesimpulan.

## 6. Conclusion

Ketika label tersedia dengan jeda waktu dan jumlahnya terbatas, sistem deteksi intrusi dapat kehabisan kesempatan untuk memverifikasi pembaruan sebelum mutu kandidat diketahui. Kerangka diagnosis yang kami usulkan membedakan tiga masalah pada model, yaitu pemeringkatan yang lemah, orientasi skor yang terbalik, dan ambang keputusan yang kurang tepat, dari keterbatasan bukti untuk menilai kandidat. Pembedaan ini penting karena setiap masalah memerlukan tindakan yang berbeda. Sebagai contoh, melatih ulang model tidak akan mengatasi kekurangan contoh serangan pada sampel verifikasi.

Dengan menghitung kekurangan contoh normal dan serangan pada kelompok penyesuaian dan verifikasi, sistem dapat menentukan kapan sisa kuota sudah pasti tidak mencukupi. Dalam pengujian pembaruan berulang, kebijakan P3 yang menerapkan pemeriksaan ini menghemat rata-rata 12,46 label per sesi pada kuota 1% dan 1,94 label pada kuota 5% dibandingkan kebijakan adaptif tanpa pemeriksaan awal (P2). Pada seluruh 210 pasangan simulasi, kedua kebijakan menghasilkan matriks kebingungan yang sama dan menerima jumlah pembaruan yang sama. Penghematan terjadi karena P3 menghentikan permintaan ketika tambahan label dalam batas kuota tidak lagi dapat mengubah keputusan.

Cara menghemat label turut menentukan dampaknya terhadap deteksi. Pada kuota 5%, perubahan dari permintaan tetap (P1) ke permintaan adaptif (P2) menghemat rata-rata 264,2 label per sesi, tetapi rerata MCC₀ turun sebesar 0,0145. Dalam perbandingan terpisah pada kuota yang sama, verifikasi akhir pada P2 menurunkan tingkat alarm palsu dari 3,93% menjadi 0,44% dibandingkan penerapan langsung kandidat yang telah memenuhi syarat cakupan kelas. Pada saat yang sama, recall turun dari 17,18% menjadi 14,14%. Rendahnya proporsi serangan yang terdeteksi pada trafik berikutnya membatasi penggunaan kebijakan ini dalam operasi jaringan.

Hasil adaptasi juga sangat bergantung pada hari pengamatan. Ketika data 16 Februari dikeluarkan, keunggulan rerata MCC₀ P2 atas model statis hilang pada kedua kuota. Tidak satu pun dari 14 perbandingan berpasangan menunjukkan perbedaan yang signifikan setelah koreksi Holm. Dengan hanya tujuh hari pengamatan dari satu lingkungan dan model yang diatur ulang setiap hari, hasil ini belum cukup untuk menyimpulkan bahwa manfaat adaptasi akan bertahan lintas hari atau lintas jaringan.

Perbandingan tambahan mendukung penggunaan P3 untuk menghindari permintaan yang tidak lagi dapat mengubah keputusan. Kenaikan MCC₀ pada P3+ tidak bertahan pada kuota yang lebih besar. Pemilihan kebijakan perlu mempertimbangkan beban anotasi, serangan yang terlewat dan alarm palsu secara bersamaan.

Penelitian berikutnya perlu menguji pembaruan berkelanjutan pada jaringan independen dengan catatan waktu aliran dan kedatangan label yang dapat diaudit. Pengelompokan aliran berdasarkan sesi atau host serta bootstrap blok waktu dapat membantu menilai pengaruh korelasi trafik terhadap hasil verifikasi. Dalam evaluasi tersebut, pencatatan terpisah atas permintaan yang dihentikan karena kuota tidak mencukupi, kandidat yang gagal dalam pengujian, dan kinerja pada trafik berikutnya akan membantu pengelola menilai kapan penghematan label dapat dipertahankan tanpa mengurangi kemampuan mendeteksi serangan.

## Supplementary Materials

Materi pendukung memuat prosedur awal, konfigurasi pemantau dan hasil tambahan. Berkas reproduksi mencakup parameter, catatan permintaan, matriks kebingungan, hash dan skrip pemeriksaan. Data mentah dan bobot model tidak disertakan dalam artikel.

[Materi pendukung](../../paper4-supplementary.md) dan [petunjuk reproduksi](../../revision4/focused/README.md)

[Protokol, kode dan hasil perbandingan tambahan](../../paper4_results/README.md), [ringkasan hasil](../../paper4_results/summary.csv), [uji berpasangan](../../paper4_results/paired.csv), [selisih terhadap kontrol](../../paper4_results/baseline_deltas.csv) dan [analisis fitur pemantau](../../paper4_results/monitor_summary.csv).

## References

<a id="ref-1"></a>

**[1]** M. Cantone, C. Marrocco, dan A. Bria, Machine learning in network intrusion detection: A cross-dataset generalization study, *IEEE Access*, 2024. <https://doi.org/10.1109/ACCESS.2024.3472907>.

<a id="ref-2"></a>

**[2]** R. Elangovan dkk., Cross-dataset temporal and semantic generalization of intrusion detection models for the future internet, *Future Internet*, 2026. <https://doi.org/10.3390/fi18040194>.

<a id="ref-3"></a>

**[3]** E. B. Wilson, Probable inference, the law of succession, and statistical inference, Journal of the American Statistical Association, 22(158), 209--212, 1927. <https://doi.org/10.2307/2276774>.

<a id="ref-4"></a>

**[4]** S. Ben-David *et al.*, A theory of learning from different domains, *Machine Learning*, vol. 79, hlm. 151–175, 2010. <https://doi.org/10.1007/s10994-009-5152-4>.

<a id="ref-5"></a>

**[5]** J. Gama *et al.*, A survey on concept drift adaptation, *ACM Computing Surveys*, 2014. <https://doi.org/10.1145/2523813>.

<a id="ref-6"></a>

**[6]** E. S. Page, Continuous inspection schemes, *Biometrika*, vol. 41, hlm. 100–115, 1954. <https://doi.org/10.1093/biomet/41.1-2.100>.

<a id="ref-7"></a>

**[7]** I. Žliobaitė *et al.*, Active learning with drifting streaming data, *IEEE Transactions on Neural Networks and Learning Systems*, 2014. <https://doi.org/10.1109/TNNLS.2012.2236570>.

<a id="ref-8"></a>

**[8]** Y. Mirsky dkk., Kitsune: An ensemble of autoencoders for online network intrusion detection, *NDSS*, 2018. <https://doi.org/10.14722/ndss.2018.23204>.

<a id="ref-9"></a>

**[9]** S. Yang dkk., Self-supervised adaptation method to concept drift for network intrusion detection, *IEEE Transactions on Dependable and Secure Computing*, 2025. <https://doi.org/10.1109/TDSC.2025.3599321>.

<a id="ref-10"></a>

**[10]** C. Nixon dkk., SALAD: A split active learning based unsupervised network data stream anomaly detection method using autoencoders, *Expert Systems with Applications*, 2024. <https://doi.org/10.1016/j.eswa.2024.123439>.

<a id="ref-11"></a>

**[11]** P. A. D. Nguyen dkk., CD-AHAL: A concept drift-aware hybrid active learning framework for network intrusion detection, *Journal of Computer Science and Cybernetics*, 2026. <https://doi.org/10.15625/1813-9663/24229>.

<a id="ref-12"></a>

**[12]** N. Fathima A H dkk., Adaptive memory replay for network intrusion detection: Tackling data drift and catastrophic forgetting, *Computer Networks*, 2025. <https://doi.org/10.1016/j.comnet.2025.111712>.

<a id="ref-13"></a>

**[13]** O. Delgado dkk., Continual learning for adaptive IoT network intrusion detection via domain-incremental learning methods, *Applied Soft Computing*, 2026. <https://doi.org/10.1016/j.asoc.2026.116022>.

<a id="ref-14"></a>

**[14]** F. Hinder dkk., One or two things we know about concept drift—a survey on monitoring in evolving environments. Part A: detecting concept drift, *Frontiers in Artificial Intelligence*, 2024. <https://doi.org/10.3389/frai.2024.1330257>.

<a id="ref-15"></a>

**[15]** D. Lukats dkk., A benchmark and survey of fully unsupervised concept drift detectors on real-world data streams, *International Journal of Data Science and Analytics*, 2025. <https://doi.org/10.1007/s41060-024-00620-y>.

<a id="ref-16"></a>

**[16]** A. Bifet dan R. Gavaldà, Learning from time-changing data with adaptive windowing, *SDM*, 2007. <https://doi.org/10.1137/1.9781611972771.42>.

<a id="ref-17"></a>

**[17]** C. Raab, M. Heusinger, dan F.-M. Schleif, Reactive soft prototype computing for concept drift streams, *Neurocomputing*, 2020. <https://doi.org/10.1016/j.neucom.2019.11.111>.

<a id="ref-18"></a>

**[18]** A. Gretton dkk., A kernel two-sample test, *Journal of Machine Learning Research*, 2012. <https://jmlr.org/papers/v13/gretton12a.html>.

<a id="ref-19"></a>

**[19]** A. Bifet dkk., MOA: Massive online analysis, a framework for stream classification and clustering, *PMLR 11*, 2010. <https://proceedings.mlr.press/v11/bifet10a.html>.

<a id="ref-20"></a>

**[20]** M. Grzenda, H. M. Gomes, dan A. Bifet, Delayed labelling evaluation for data streams, *Data Mining and Knowledge Discovery*, 2020. <https://doi.org/10.1007/s10618-019-00654-y>.

<a id="ref-21"></a>

**[21]** T. Pham dkk., Stream-based active learning for sliding windows under the influence of verification latency, *Machine Learning*, 2022. <https://doi.org/10.1007/s10994-021-06099-z>.

<a id="ref-22"></a>

**[22]** B. Settles, Active learning literature survey, *University of Wisconsin--Madison*, 2009. <https://minds.wisc.edu/items/37538f44-36ae-413e-8967-e6c831e17a8e>.

<a id="ref-23"></a>

**[23]** J. T. Ash dkk., Deep batch active learning by diverse, uncertain gradient lower bounds, *ICLR*, 2020. <https://openreview.net/pdf/333298af887073a9582b3fb8f532a53ce4bcf078.pdf>.

<a id="ref-24"></a>

**[24]** N. Moustafa dan J. Slay, UNSW-NB15: A comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set), *MilCIS*, 2015. <https://doi.org/10.1109/MilCIS.2015.7348942>.

<a id="ref-25"></a>

**[25]** I. Sharafaldin, A. H. Lashkari, dan A. A. Ghorbani, Toward generating a new intrusion detection dataset and intrusion traffic characterization, *ICISSP*, 2018. <https://doi.org/10.5220/0006639801080116>.

<a id="ref-26"></a>

**[26]** T. Chen dan C. Guestrin, XGBoost: A scalable tree boosting system, *KDD*, 2016. <https://doi.org/10.1145/2939672.2939785>.

<a id="ref-27"></a>

**[27]** Canadian Institute for Cybersecurity, University of New Brunswick, CSE-CIC-IDS2018 on AWS, 2018. <https://www.unb.ca/cic/datasets/ids-2018.html>.

<a id="ref-28"></a>

**[28]** J. Davis dan M. Goadrich, The relationship between precision-recall and ROC curves, *ICML*, 2006. <https://doi.org/10.1145/1143844.1143874>.

<a id="ref-29"></a>

**[29]** T. Saito dan M. Rehmsmeier, The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets, *PLoS ONE*, 2015. <https://doi.org/10.1371/journal.pone.0118432>.

<a id="ref-30"></a>

**[30]** D. Chicco dan G. Jurman, The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation, *BMC Genomics*, 2020. <https://doi.org/10.1186/s12864-019-6413-7>.

<a id="ref-31"></a>

**[31]** S. Boughorbel dkk., Optimal classifier for imbalanced data using Matthews Correlation Coefficient metric, *PLoS ONE*, 2017. <https://doi.org/10.1371/journal.pone.0177678>.

<a id="ref-32"></a>

**[32]** J. Hernández-Orallo, P. Flach, dan C. Ferri, A unified view of performance metrics: Translating threshold choice into expected classification loss, *JMLR*, 2012. <https://jmlr.org/papers/v13/hernandez-orallo12a.html>.

<a id="ref-33"></a>

**[33]** H. Jin dan H. Lee, Benchmark-shift-aware intrusion detection for evolving network traffic: Cross-dataset generalization, calibrated alerting, and score-orientation diagnostics, *Electronics*, 2026. <https://doi.org/10.3390/electronics15173761>.

<a id="ref-34"></a>

**[34]** S. Jeon dan A. Kim, A label-efficient adaptive retraining framework for network intrusion detection under streaming arrival bias, *Electronics*, 2026. <https://doi.org/10.3390/electronics15173812>.

<a id="ref-35"></a>

**[35]** E. S. Page, Continuous Inspection Schemes, Biometrika, 41(1–2), 100–115, 1954. <https://doi.org/10.1093/biomet/41.1-2.100>.

<a id="ref-36"></a>

**[36]** D. V. Hinkley, Inference about the change-point in a sequence of random variables, Biometrika, 57(1), 1–17, 1970. <https://doi.org/10.1093/biomet/57.1.1>.

<a id="ref-37"></a>

**[37]** D. D. Lewis dan W. A. Gale, A Sequential Algorithm for Training Text Classifiers, 1994. <https://arxiv.org/abs/cmp-lg/9407020>.
