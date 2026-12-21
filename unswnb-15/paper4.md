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

Seberapa sering sinyal perubahan distribusi bertepatan dengan penurunan kinerja? Pada kuota dan jeda anotasi yang sama, apakah pemantauan pergeseran memperbaiki keputusan dibandingkan pemeriksaan berkala? Kami menelaah bagaimana pemilihan sampel dan verifikasi memengaruhi penggunaan label dan penerimaan kandidat.

Ketika kandidat ditolak, apakah masalahnya terletak pada pemeringkatan, orientasi skor, ambang atau kekurangan bukti? Kami menilai konsekuensi penolakan melalui deteksi serangan dan alarm palsu pada trafik berikutnya.

### 1.2 Research Contributions

Kami menghubungkan empat indikator kegagalan adaptasi dengan tindakan yang dapat diuji. Kerangka ini membedakan kapan sistem perlu menyesuaikan ambang, membalik skor, melatih ulang model atau menunggu bukti yang cukup untuk menilai kandidat.

Kami menurunkan batas minimum label tambahan dari kekurangan contoh tiap kelas. Untuk mengukur pengaruh pemeriksaan ini, kami membandingkan dua kebijakan yang hanya berbeda dalam keputusan menghentikan permintaan. Kami juga mengukur dampak verifikasi terhadap deteksi dan alarm palsu pada aliran berikutnya.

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

Dalam evaluasi lintas jaringan, perbedaan cara merekam dan mengekstraksi fitur memengaruhi keterbandingan data. Penelitian ini mengacu pada UNSW-NB15 [[24](#ref-24)] dan metodologi penyusunan dataset intrusi CIC [[25](#ref-25)]. Kami menggunakan XGBoost [[26](#ref-26)] sebagai model awal dan rekaman CSE-CIC-IDS2018 [[27](#ref-27)] untuk mengevaluasi perubahan kinerja antarhari.

ROC dan kurva presisi--*recall* perlu dibaca bersama prevalensi positif [[28](#ref-28), [29](#ref-29)]. Koefisien korelasi Matthews (MCC) menggunakan empat komponen matriks kebingungan [[30](#ref-30)], tetapi nilai yang dapat dicapai bergantung pada aturan keputusan dan tujuan optimasi [[31](#ref-31), [32](#ref-32)]. Hal ini penting saat model hanya memprediksi satu kelas pada domain baru.

### 2.4 Research Gap and Study Positioning

Jin dan Lee [[33](#ref-33)] membedakan transfer ambang sumber, pengaturan jumlah peringatan berdasarkan kuantil target, dan diagnosis orientasi. Dalam transfer HIKARI-2021 ke CICIDS2017, pembalikan retrospektif memperlihatkan informasi yang tersembunyi pada skor XGBoost. Perbandingan mereka juga menunjukkan bahwa model Transformer dapat memperbaiki pemeringkatan tanpa memperbaiki keputusan pada ambang yang dipindahkan. Di sini pemilihan orientasi dibatasi oleh label penyesuaian yang telah tiba. Label evaluasi hanya dipakai untuk menghitung kinerja serta pembanding retrospektif.

Jeon dan Kim [[34](#ref-34)] menguji bias kedatangan pada kelompok duplikat persis. Mereka memilih antara penyesuaian ambang, pelatihan gabungan dan pelatihan target, serta menahan penerapan saat keragaman validasi kurang memadai. Jeon dan Kim menguji empat classifier dan tujuh kelas serangan. Pemeriksaan keragaman mereka menahan 24 dari 30 penerapan yang keliru. Kami menelaah keputusan yang mendahului pengujian kandidat. Apakah sisa anggaran masih memungkinkan cakupan kelas minimum untuk memenuhi batas statistik tertentu? Karena satuan label berbeda, jumlah label kedua studi tidak dapat dibandingkan langsung.

Pemantauan perubahan dan pemilihan sampel menentukan dua keputusan yang berbeda. Uji sekuensial Page [[35](#ref-35)] dan kajian Hinkley tentang titik perubahan [[36](#ref-36)] memberi dasar untuk menentukan kapan perubahan perlu diperiksa. Strategi Lewis dan Gale [[37](#ref-37)] memprioritaskan contoh yang klasifikasinya paling tidak pasti. Kami menguji kedua gagasan ini secara terpisah agar dampak waktu permintaan dapat dibedakan dari dampak pemilihan aliran.

Kontribusi yang kami uji adalah hubungan antara diagnosis kegagalan adaptasi, kelayakan memperoleh bukti, dan konsekuensi penolakan kandidat pada trafik berikutnya.

## 3. Proposed Method

Dalam setiap sesi, sistem memprediksi kelas sebelum menerima anotasi. Tujuan operasionalnya adalah menguji kandidat dengan sisa anggaran terbatas sambil mengendalikan alarm palsu dan kehilangan deteksi. Kami membedakan aliran yang membentuk kandidat dari aliran yang memverifikasi kandidat tersebut. Luas di bawah kurva ROC (AUC) mengukur peluang skor serangan melampaui skor normal dengan setengah bobot untuk skor seri. Pembalikan $1-p$ mengubah AUC menjadi satu dikurangi AUC awal.

Gambar 1 memperlihatkan alur deteksi dan adaptasi model. Setiap kali muncul alarm pergeseran distribusi trafik, sistem menerapkan kebijakan permintaan label yang dipilih untuk sesi tersebut. Jika jumlah contoh berlabel pada salah satu kelas belum mencukupi, sistem menyimpan sampel penyesuaian dan verifikasi hingga alarm berikutnya. Detektor aktif tetap memproses aliran baru meskipun P3 telah menghentikan permintaan label.

![Repeated detection and adaptation under policies P1, P2, and P3](gambar4/method1_framework.png)

**Figure 1.** Detection and adaptation under policies P1, P2, and P3.

### 3.1 Failure Taxonomy

Eksperimen tambahan memisahkan empat kemungkinan yang dapat muncul bersamaan. F1 menandai pemeringkatan yang lemah jika AUC pada sampel penyesuaian berada dalam rentang 0,4 sampai 0,6. Sistem menguji pelatihan ulang pada sampel target itu saja. F2 menandai dugaan orientasi terbalik jika AUC di bawah 0,4. Sistem mencoba skor 1-p. F3 menandai kemungkinan salah ambang ketika pemeringkatan masih berguna. Sistem mencari ambang pada skor unik setelah menentukan orientasi. F4 menandai keterbatasan bukti ketika cakupan kelas atau ketelitian estimasi tidak memadai. Sistem mempertahankan keputusan lama bila kandidat tidak lolos. Label F1 sampai F4 adalah petunjuk operasional, bukan identifikasi pasti penyebab.

Penyesuaian ambang keputusan mengubah klasifikasi tanpa mengalibrasi ulang probabilitas. Pembalikan skor merupakan tindakan terpisah. Seluruh batas berikut adalah asumsi eksploratif untuk membandingkan keputusan, bukan standar layanan yang sudah divalidasi.

### 3.2 Minimum Evidence for Candidate Verification

Misalkan batas atas interval Wilson dua sisi untuk proporsi alarm palsu (FPR) harus paling tinggi $\alpha$ dan batas bawah recall minimal $\rho$. Untuk $n_0$ contoh normal, nilai batas atas terkecil terjadi saat tidak ada alarm palsu. Untuk $n_1$ serangan, batas bawah terbesar terjadi saat semua terdeteksi. Dengan nilai kritis z, rumus Wilson [[3](#ref-3)] memberikan

$$
U_{\min}=\frac{z^2}{n_0+z^2},\qquad L_{\max}=\frac{n_1}{n_1+z^2}.
$$

Menyelesaikan kedua pertidaksamaan dan membulatkan ke atas menghasilkan syarat perlu berikut. Kami juga mensyaratkan sepuluh contoh setiap kelas.

$$
N_0=\max\left(10,\left\lceil z^2(1-\alpha)/\alpha\right\rceil\right),\quad N_1=\max\left(10,\left\lceil z^2\rho/(1-\rho)\right\rceil\right).
$$

Untuk $z=1{,}96$, $\alpha=0{,}10$ dan $\rho=0{,}50$, verifikasi memerlukan sedikitnya $N_0=35$ contoh normal dan $N_1=10$ serangan. Syarat ini optimistis. Kesalahan pada verifikasi dapat menaikkan kebutuhan sampel, dan kandidat masih harus memperbaiki MCC₀.

Tabel 1 memperlihatkan pengaruh batas FPR terhadap jumlah label yang harus tersedia sebelum satu kandidat dapat lolos. Perhitungan dimulai dari dua kelompok kosong. Dengan batas bawah recall 50%, sepuluh serangan yang seluruhnya terdeteksi sudah memenuhi syarat minimum. Karena label dibagi sama rata, setiap tambahan satu contoh normal yang diperlukan untuk verifikasi menambah dua label pada kebutuhan total.

**Tabel 1.** Kebutuhan minimum label dengan pembagian sama dan sepuluh serangan pada sampel verifikasi.

| Batas FPR | Normal minimum | Label verifikasi | Label total |
| --- | --- | --- | --- |
| 20% | 16 | 26 | 52 |
| 10% | 35 | 45 | 90 |
| 5% | 73 | 83 | 166 |
| 1% | 381 | 391 | 782 |
| 0,1% | 3838 | 3848 | 7696 |

Pada kuota 1% dari 18.000 aliran, tersedia 180 label. Batas FPR 10% memerlukan sedikitnya 90 label sehingga tersisa ruang untuk 90 label tambahan jika komposisi kelas belum sesuai. Ketika batas diperketat menjadi 5%, kebutuhan awal meningkat menjadi 166 label. Hanya 14 label yang tersisa untuk menutup kekurangan kelas. Pada batas 1%, bahkan urutan kedatangan kelas yang paling menguntungkan memerlukan 782 label. Dalam kondisi terakhir, P3 dapat menghentikan permintaan sebelum anotasi pertama.

### 3.3 Pre-Adaptation Verification Feasibility Gate

Tuliskan u dan v sebagai hitungan kelas pada kelompok penyesuaian dan verifikasi, serta $[x]_+$ sebagai bagian positif x. Satu pasangan label selalu menambah satu contoh di setiap kelompok. Karena itu banyaknya label tambahan minimum adalah

$$
D_u=\sum_{j=0}^1[10-u_j]_+,\quad D_v=\sum_{j=0}^1[N_j-v_j]_+,\quad B_{\min}=2\max(D_u,D_v).
$$

Setiap kelompok memerlukan setidaknya sejumlah contoh sebesar jumlah kekurangan kedua kelasnya. Dengan alokasi berpasangan, kelompok yang kekurangannya lebih besar menentukan batas bawah. Bila sisa kuota kurang dari $B_{\min}$, tidak ada urutan label yang dapat memenuhi kedua syarat. Sistem menghentikan permintaan untuk sesi itu karena kuota tidak diisi ulang dan tidak ada permintaan tertunda. Jika kuota cukup, komposisi kelas yang diperlukan tetap belum terjamin.

Gambar 2 memperlihatkan cara menghitung kebutuhan tambahan saat kedua kelompok sudah berisi data. Untuk mengilustrasikan perhitungan, misalkan setiap kelompok memuat 40 aliran. Kelompok penyesuaian berisi 31 aliran normal dan sembilan serangan sehingga masih memerlukan satu serangan. Kelompok verifikasi berisi 32 aliran normal dan delapan serangan sehingga masih memerlukan tiga aliran normal dan dua serangan. Hitungan ini merupakan contoh aritmetika. Pada eksperimen, permintaan awal berjumlah 90 label jika kuota mencukupi.

Kekurangan kedua kelompok tidak dapat langsung dijumlahkan. Jika sistem hanya meminta enam label, pembagian sama rata akan memberikan tiga contoh kepada kelompok verifikasi, padahal kelompok ini memerlukan lima. Dengan lima pasang label, kedua kelompok masing-masing memperoleh lima contoh. Karena itu, batas bawah permintaan tambahan adalah $B_{\min}=2\max(1,5)=10$ label.

![Minimum additional label budget for P3 with two partially filled sets](gambar4/method3_gate.png)

**Figure 2.** Minimum additional labels required by P3.

Jika tersisa delapan label, kelompok verifikasi hanya dapat menerima empat contoh. P3 menghentikan permintaan dan detektor aktif tetap memproses trafik. Jika tersisa tepat sepuluh label, verifikasi masih mungkin dilakukan. Lima aliran tambahan untuk verifikasi harus terdiri dari tepat tiga aliran normal dan dua serangan. Kelompok penyesuaian juga harus memperoleh sedikitnya satu serangan. Jika tersedia lebih dari sepuluh label, P3 mengikuti aturan ukuran permintaan P2 pada Bagian 3.4. Dengan demikian, $B_{\min}$ menentukan apakah permintaan masih layak dilakukan, sedangkan P2 menentukan berapa label yang diminta.

### 3.4 Label Acquisition and Candidate Verification

P1 meminta 90 label acak per alarm atau seluruh sisa kuota jika lebih kecil. P2 mengubah besar permintaan berdasarkan kekurangan kelas. P3 menambahkan pemeriksaan $B_{\min}$ sebelum setiap permintaan P2. Dalam ketiganya, pemantau CUSUM memakai rata-rata jarak Wasserstein sembilan fitur yang dinormalisasi. Acuan dan kalibrasi memakai 5.000 dan 12.000 aliran sumber di luar data latih. Statistik mengakumulasi kelebihan terhadap rerata ditambah setengah simpangan baku, dibatasi di bawah oleh nol. Alarm muncul saat akumulasi melampaui lima simpangan baku.

Setiap 250 aliran, pemantau memeriksa jendela 1.000 aliran terakhir. Setelah alarm, pemantau menunggu 1.250 aliran. Pada P2 dan P3, permintaan pertama setiap kelompok mengambil 90 aliran secara acak dari jendela terakhir. Label tersedia setelah 250 aliran dan keputusan baru berlaku setelah seluruh aliran dengan waktu selesai yang sama diprediksi. Separuh permintaan dialokasikan untuk penyesuaian dan separuh untuk verifikasi. Batas kumulatif adalah 180 atau 900 label per hari. Sisa kuota dapat memperkecil permintaan terakhir.

Kami mengakumulasi bukti sampai sampel penyesuaian memuat sedikitnya sepuluh contoh setiap kelas dan verifikasi memuat sedikitnya sepuluh serangan serta 35 contoh normal. Selama bukti belum cukup, permintaan berikutnya adalah empat kali kekurangan terbesar pada empat hitungan tersebut, dibatasi antara 20 dan 120 label. Aturan ini heuristik. Faktor empat memperkirakan kebutuhan dua kali lipat akibat pembagian kelompok dan dua kali lipat lagi jika separuh contoh berasal dari kelas yang kurang. Asumsi itu lemah pada prevalensi ekstrem. Kami juga menguji faktor dua dan enam.

Jika cakupan terpenuhi, kami menguji kandidat terhadap prediksi aktif pada kelompok verifikasi. Kandidat harus meningkatkan MCC₀, memenuhi batas atas Wilson FPR 10% dan batas bawah recall 50%. Kami memilih dua batas ini untuk menyelidiki persyaratan berbeda bagi alarm palsu dan deteksi minimal separuh serangan. Keduanya merupakan skenario analisis. Sesudah keputusan, kedua kelompok dikosongkan. Kandidat berlaku hanya untuk aliran berikutnya.

Sebagai kelanjutan ilustrasi pada Gambar 2, misalkan kelompok verifikasi akhirnya memuat 35 aliran normal dan sepuluh serangan. Dengan $z=1{,}96$, tanpa alarm palsu, batas atas Wilson untuk FPR adalah 9,89%. Satu alarm palsu saja menaikkan batas atas menjadi 14,53%, meskipun FPR teramati hanya 2,86%. Kandidat tersebut gagal memenuhi batas 10%.

Pada sepuluh serangan yang sama, delapan deteksi benar menghasilkan recall teramati 80%, tetapi batas bawah Wilson hanya 49,02%. Sembilan deteksi benar menaikkan batas bawah menjadi 59,58%. Pada komposisi ini, kandidat harus mendeteksi sedikitnya sembilan serangan tanpa menghasilkan alarm palsu dan tetap meningkatkan MCC₀ terhadap model aktif. Contoh ini membedakan keputusan menghentikan anotasi karena bukti tidak mungkin terkumpul dari keputusan menolak kandidat setelah kinerjanya dapat dinilai.

Keputusan utama memakai skor sumber yang dibekukan untuk membentuk kandidat baru. Setelah pelatihan ulang, skor ini menggambarkan kesesuaian model asal dan dapat berbeda dari kemampuan model aktif. Varian skor aktif memakai skor dari model terakhir yang diterima, termasuk orientasinya. Ambang saja tidak mengubah urutan skor. Verifikasi kedua varian selalu membandingkan kandidat terhadap prediksi yang sedang berlaku.

## 4. Experimental Setup

### 4.1 Data and classifiers

Pada tahap awal, kami menyusun aliran campuran dari 6.000 contoh per sumber (CIC, UNSW-NB15 dan AWS) dengan sembilan fitur yang diselaraskan. Setiap pemeriksaan awal memakai 20 label penyesuaian dan 20 label verifikasi. Kami kemudian menguji kebijakan pada setiap hari CSE-CIC-IDS2018 secara terpisah. Setelah menyaring tanggal dan nilai yang tidak valid, kami mempertahankan kemunculan pertama setiap vektor fitur dan menghapus kecocokan dengan data acuan serta hari yang telah diproses. Urutan deduplikasi bukan urutan pelatihan antarhari.

Kami melatih XGBoost [[26](#ref-26)], Random Forest dan regresi logistik pada 30.000 contoh sumber tanggal 14 Februari untuk setiap benih. XGBoost menggunakan 100 pohon, kedalaman 5 dan laju belajar 0,1. Random Forest memakai 100 pohon dan regresi logistik memakai standardisasi dari data latih serta maksimum 1.000 iterasi. Pelatihan ulang utama memakai keluarga dan parameter yang sama dengan bobot seragam pada contoh penyesuaian target, tanpa contoh sumber.

Kami memakai benih 13, 42, 101, 202 dan 303 pada rekaman yang sama. Setiap sesi memakai 18.000 aliran yang dipilih tanpa pengembalian dengan benih 310 dan diurutkan menurut perkiraan waktu selesai. Data 21 dan 28 Februari mula-mula disisihkan untuk validasi awal. Hasil keduanya telah diketahui saat kebijakan lanjutan dirancang. Pengujian sensitivitas berikut bersifat retrospektif.

### 4.2 Single and repeated updates

Untuk pembaruan tunggal pada 16, 21, 22, 23 dan 28 Februari, kami mengambil 90 atau 450 label acak dari 9.000 aliran awal (1% atau 5%). Setelah pembagian label yang sama besar dan jeda 250 aliran, kami menilai 8.750 aliran terakhir. Jadwal ini memisahkan pemilihan tindakan dari pemantauan pergeseran. Kami membandingkan ambang 0,5 dengan pencarian pada 99 ambang linear (0,01 sampai 0,99), 99 ambang geometrik ($10^{-9}$ sampai 1), persentil 1 sampai 99 dan skor unik. Kami memilih ambang terendah bila MCC₀ seri.

Pembaruan berulang menambahkan 1 dan 2 Maret 2018. Setiap hari dimulai dari model sumber pada ambang 0,5. Kami menilai semua 18.000 prediksi sebelum label terkait dapat digunakan. Kuota 1% dan 5% kini berlaku sepanjang sesi (180 dan 900 label). Pembanding berkala memeriksa setiap 1.250 aliran mulai aliran ke-1.000. Dalam ablasi P2, penerapan langsung tetap menuntut cakupan kelas. Penghapusan pelatihan ulang atau pembalikan mengganti tindakan tersebut dengan penyesuaian ambang pada skor asli.

### 4.3 Alternative policies

P4 dan P5 mengganti pemicu CUSUM pada P3 dengan ADWIN [[16](#ref-16)] dan Page-Hinkley. Keduanya menerima peringkat persentil empiris jarak Wasserstein rata-rata terhadap 45 jendela kalibrasi sumber. Setelah pemanasan dengan deret sumber, pemantau diperbarui setiap 250 aliran dengan jarak minimum 1.250 aliran antaralarm. Kami menggunakan River 0.27.0 dengan delta 0,002 untuk ADWIN dan ambang 4, delta 0,02 serta arah naik untuk Page-Hinkley. Perbandingan ini menguji konfigurasi pemantau beserta transformasi masukannya.

P6 menyisihkan sampel verifikasi secara acak, lalu memilih aliran dengan skor terdekat ke ambang model aktif untuk penyesuaian. P7 mempertahankan pengambilan sampel acak P3 tetapi mengganti alarm dengan jadwal setiap 1.250 aliran. Waktu pertama dipilih secara seragam dari aliran ke-1.000 hingga ke-2.000 dengan langkah 250 sebelum sesi dimulai. P4 sampai P7 tetap menggunakan pemeriksaan kelayakan P3. Perbandingan ini mengisolasi perubahan komponen dalam kerangka yang sama.

P8 memperbarui ambang setiap 250 aliran mulai aliran ke-1.000 berdasarkan kuantil 1.000 skor sumber terakhir pada target. Proporsi peringatan nominal 1%, 5% dan 10% tidak menggunakan label. Semua skor yang sama dengan ambang memicu peringatan. P9 mengikuti jadwal P3 dan menguji penyesuaian ambang, pelatihan gabungan dan pelatihan target secara berurutan. P9 memakai persentil ke-90 skor normal saat penyesuaian dan memilih tahap pertama dengan recall minimal 90% dan FPR maksimal 10% saat verifikasi. Dua tahap pertama juga memerlukan 20 vektor serangan berbeda. P9 tidak menggunakan uji Wilson terpisah.

Varian eksploratif P3+ mempertahankan sampel verifikasi acak. Pada kelompok penyesuaian, separuh slot dipilih acak. Jika kekurangan kedua kelas berbeda, hingga seperempat slot diprioritaskan untuk kelas prediksi yang lebih kekurangan contoh. Slot tersisa diisi dengan aliran terdekat ke ambang aktif. Kedua alokasi pecahan dibulatkan ke bawah. Selain syarat P3, recall kandidat pada sampel verifikasi tidak boleh lebih rendah daripada recall model aktif.

### 4.4 Sensitivity analysis

Untuk menilai sensitivitas P3, kami mengubah satu komponen pada setiap pengulangan dan mempertahankan panel serta benih yang sama. Kami memvariasikan batas AUC untuk diagnosis, batas FPR dan recall untuk verifikasi, faktor pengali ukuran permintaan, serta penggunaan skor sumber atau skor aktif. Untuk menguji pengaruh pemantau, kami mengeluarkan satu fitur secara bergantian dari CUSUM dan menghitung ulang acuan serta ambang alarm dari data sumber. Pengklasifikasi tetap menerima sembilan fitur.

Pada kontrol deduplikasi per hari, kami tetap menghapus kecocokan dengan data acuan dan mempertahankan satu kemunculan setiap vektor dalam satu hari. Vektor yang sama boleh muncul pada hari target lain. Kami mengambil ulang 18.000 aliran per sesi dengan benih yang sama. Karena aturan penyaringan juga mengubah komposisi sampel, selisih kinerja mencerminkan kedua perubahan tersebut.

### 4.5 Evaluation metrics and statistical tests

Kami melaporkan MCC₀ sebagai MCC biasa ketika penyebutnya positif dan nol jika penyebutnya nol. MCC yang tidak terdefinisi tetap ditandai pada keluaran mentah. Recall dan FPR yang tidak memiliki penyebut valid tidak diisi dengan nol. Rerata dihitung per simulasi dengan bobot sama. Kami membedakan jumlah kandidat yang dinilai, jumlah yang diterima dan banyaknya permintaan yang sejak awal tidak mungkin memenuhi syarat minimum.

Untuk setiap kuota, kami merata-ratakan MCC₀ tiga model dan lima benih per hari, lalu memasangkan P2 dengan tujuh pembanding pada hari yang sama. Uji dua sisi memakai seluruh 128 pembalikan tanda selisih tujuh hari dengan statistik nilai mutlak rata-rata. Kami menerapkan koreksi Holm pada 14 uji ini.

Untuk setiap kuota, kami memasangkan MCC₀ harian P3 dengan sembilan konfigurasi lain. Koreksi Holm diterapkan pada 18 uji pembalikan tanda dua sisi ini secara terpisah dari 14 uji awal. Analisis tambahan bersifat eksploratif karena panel telah digunakan dalam pengembangan metode.

## 5. Results and Discussion

### 5.1 Failure diagnosis and single updates

Pada aliran campuran, kelima episode penurunan MCC memiliki sinyal CUSUM di sekitar awal penurunan, tetapi hanya 6 dari 53 sinyal berada dalam rentang pencocokan. Sinyal lainnya dapat mencerminkan pergeseran yang menetap atau blok dengan MCC tidak terdefinisi. Dalam 410 pemeriksaan awal berbasis ketidakpastian setelah alarm, 255 terkendala sampel satu kelas dan 134 memiliki MCC verifikasi tidak terdefinisi. Hanya 21 memungkinkan perbandingan dua MCC dan seluruhnya ditolak. Temuan ini memotivasi pemeriksaan kelayakan sebelum anotasi.

Pada seluruh sesi 16 Februari, rerata AUC sumber XGBoost mencapai 0,795 meskipun rerata persentil ke-95 skor hanya sekitar 0,000051. Pada 21 Februari AUC turun menjadi 0,525. Sebaliknya, Random Forest memiliki AUC 0,500 pada 16 Februari. Perbedaan ini menjelaskan mengapa pencarian ambang dapat membantu XGBoost sedangkan Random Forest memerlukan bukti tambahan untuk memperbaiki pemeringkatan. AUC di sini menggunakan label sesi lengkap untuk diagnosis retrospektif.

Pada 16 Februari dengan kuota 5%, pencarian ambang linear, geometrik, persentil dan skor unik pada XGBoost menghasilkan MCC₀ rata-rata 0,000, 0,702, 0,699 dan 0,699. Kebijakan mencapai 0,893 dan pelatihan ulang langsung 0,979. Pada 28 Februari, pelatihan ulang hanya mencapai 0,010. Tabel 2 memuat tiga hari dengan sedikitnya 100 serangan uji. Bagian uji 22 dan 23 Februari hanya memuat enam dan satu serangan.

**Tabel 2.** Rerata MCC₀ lima benih pada kuota 5%. Tanpa verifikasi berarti tindakan terpilih langsung diterapkan. LR, RF dan XGB masing-masing mewakili regresi logistik, Random Forest dan XGBoost.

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

Pada 21 Februari dengan kuota 5%, tidak satu pun sampel verifikasi memiliki 35 contoh normal. Penolakan mempertahankan MCC₀ regresi logistik sebesar 0,825 ketika pembalikan dan penyesuaian ambang akan menghasilkan nilai rata-rata negatif. Sebaliknya, sistem menolak kandidat XGBoost dan Random Forest yang setelah dilatih ulang mencapai MCC₀ lebih tinggi pada data uji daripada model statis masing-masing. Kandidat XGBoost yang dilatih ulang mencapai recall 0,309 dan FPR 0,002 pada bagian uji. Kenaikan MCC₀ itu tidak berarti target recall 0,50 terpenuhi. Label uji hanya dipakai untuk menilai konsekuensi sesudah keputusan.

### 5.2 Label use and verification under repeated updates

Tabel 3 membedakan pengaruh ukuran permintaan (P1 ke P2) dari pemeriksaan kelayakan (P2 ke P3). Gambar 3 menunjukkan mengapa penurunan terbesar dalam penggunaan label pada kuota 5% berasal dari perubahan ukuran permintaan. Pemeriksaan kelayakan menghilangkan sisa permintaan yang sudah tidak dapat menghasilkan bukti yang cukup.

**Tabel 3.** Kinerja pada 105 simulasi per baris. Label adalah rerata per sesi. Buntu menghitung permintaan saat kuota sudah tidak mencukupi. Dua kolom terakhir menghitung kandidat.

| Kuota | Aturan | MCC₀ | Recall | FPR | Label | Buntu | Diuji | Lolos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1% | P1 | 0,1137 | 0,1353 | 0,0210 | 180,00 | 0 | 24 | 13 |
| 1% | P2 | 0,1138 | 0,1283 | 0,0139 | 176,80 | 66 | 30 | 12 |
| 1% | P3 | 0,1138 | 0,1283 | 0,0139 | 164,34 | 0 | 30 | 12 |
| 5% | P1 | 0,1542 | 0,1511 | 0,0039 | 804,86 | 0 | 141 | 39 |
| 5% | P2 | 0,1396 | 0,1414 | 0,0044 | 540,69 | 12 | 120 | 39 |
| 5% | P3 | 0,1396 | 0,1414 | 0,0044 | 538,74 | 0 | 120 | 39 |

![Label use and infeasible requests under P1, P2, and P3](gambar4/fig3_labels_vertical.png)

**Figure 3.** Label use and infeasible requests by policy.

P3 menghentikan permintaan pada 66 dari 105 simulasi berkuota 1% dan 12 dari 105 simulasi berkuota 5%. Penghematan terhadap P2 masing-masing mencapai 7,05% dan 0,36%. Dalam 210 pasangan simulasi, matriks kebingungan dan jumlah kandidat yang diuji serta diterima identik. Ketika cakupan kelas sudah mustahil tercapai, tambahan label yang hanya dipakai untuk pembaruan itu tidak dapat mengubah keputusan.

Pada kuota 5%, P2 menerima 39 dari 120 kandidat. Sebanyak 25 penerimaan terjadi pada 16 Februari, 13 pada 21 Februari dan satu pada 2 Maret. Dibandingkan P1, P2 menghemat 264,2 label per sesi, tetapi rerata MCC₀ turun sebesar 0,0145.

Tabel 4 memisahkan dua pertanyaan tentang biaya anotasi. Perbandingan dengan P1 mengukur perubahan keseluruhan ketika permintaan tetap diganti dengan permintaan adaptif yang disertai pemeriksaan kelayakan. Perbandingan dengan P2 mengukur penghematan yang berasal dari pemeriksaan kelayakan saja. Pada kuota 5%, selisih 266,11 label per sesi terhadap P1 hanya mencakup 1,94 label yang dapat diatribusikan langsung pada pemeriksaan tersebut.

**Tabel 4.** Penghematan P3 per sesi terhadap acuan. Selisih kinerja dihitung sebagai P3 dikurangi acuan sebelum pembulatan. Selisih recall dan FPR dinyatakan dalam poin persentase.

| Kuota | Acuan | Label dihemat | Hemat (%) | Δ MCC₀ | Δ Recall | Δ FPR |
| --- | --- | --- | --- | --- | --- | --- |
| 1% | P1 | 15,66 | 8,70 | +0,0001 | -0,70 | -0,71 |
| 1% | P2 | 12,46 | 7,05 | 0,0000 | 0,00 | 0,00 |
| 5% | P1 | 266,11 | 33,06 | -0,0145 | -0,97 | +0,06 |
| 5% | P2 | 1,94 | 0,36 | 0,0000 | 0,00 | 0,00 |

Penghematan juga terkonsentrasi pada hari tertentu. Pada kuota 1%, sebanyak 654 dari 1.308 label yang dihemat terhadap P2 berasal dari 16 Februari. Pada kuota 5%, seluruh 204 label yang dihemat berasal dari 21 Februari. Dengan anggaran yang lebih besar, sistem lebih jarang mencapai kondisi ketika verifikasi mustahil dilakukan. Hal ini menjelaskan mengapa penghematan relatif terhadap P2 turun dari 7,05% menjadi 0,36% meskipun aturan pemeriksaannya sama.

### 5.3 Comparison with alternative policies

Tabel 5 menempatkan kontrol internal P1, P2 dan P7 di awal, diikuti pembanding berbasis literatur, varian eksploratif P3+ dan usulan utama P3. Angka dalam kurung pada P8 menunjukkan proporsi peringatan nominal. Seluruh hasil berasal dari simulasi pada aliran yang sama. P8 dan P9 mengadaptasi sebagian prosedur publikasi asal.

**Tabel 5.** Metode dan rerata MCC₀ menurut kuota label.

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

Gambar 4 membandingkan MCC₀ dan jumlah label pada kedua kuota. Pada kuota 5%, P1 mencapai MCC₀ tertinggi (0,1542) dengan 804,86 label per sesi. P3 menggunakan 538,74 label atau 33,06% lebih sedikit dengan MCC₀ 0,1396. P4 tidak memicu alarm dan satu alarm P5 per pasangan hari dan benih tidak menghasilkan sampel yang cukup untuk menguji kandidat. Keduanya mempertahankan prediksi statis.

![Detection performance and label use by policy](gambar4/fig7_comparison.png)

**Figure 4.** Detection performance and label use by policy.

Pada kuota 1%, P7 mencapai MCC₀ 0,1221 dibandingkan dengan 0,1138 untuk P3. Pada kuota 5%, selisihnya berbalik dan kecil (0,1389 untuk P7 dan 0,1396 untuk P3), sementara P3 menggunakan rata-rata 60,40 label lebih sedikit. P6 menghasilkan MCC₀ lebih rendah daripada P3 pada kedua kuota. Memusatkan sampel penyesuaian di dekat ambang tidak selalu menyediakan contoh yang sesuai untuk tindakan berikutnya.

P8 mencapai recall tertinggi, tetapi FPR mencapai 32,64% sampai 43,48%. Skor yang sama dengan ambang dan pergeseran antarjendela dapat menaikkan proporsi peringatan di atas target. Pada jumlah label yang sama, P3 mengungguli P9 dalam MCC₀, recall dan FPR di kedua kuota. Pada kuota 5%, recall meningkat dari 7,98% menjadi 14,14% dan FPR turun dari 1,89% menjadi 0,44%.

Berdasarkan nilai sebelum pembulatan, P3+ menaikkan rerata MCC₀ sebesar 0,0009 pada kuota 1%, tetapi menurunkannya sebesar 0,0176 pada kuota 5%. Pada 16 Februari dengan kuota 5%, MCC₀ turun dari 0,6888 menjadi 0,5652. Setelah hari itu dikeluarkan, selisih P3+ terhadap P3 hanya +0,0001. Persyaratan recall pada sampel verifikasi tidak menjamin recall yang sama pada trafik berikutnya. Nilai p terkecil dari 18 uji tambahan adalah 0,03125 sebelum koreksi dan 0,5625 setelah koreksi Holm. Dengan tujuh hari pengamatan, hasil ini belum menunjukkan keunggulan yang konsisten antarhari.

### 5.4 Sensitivity to verification and sampling rules

Tabel 6 menunjukkan bahwa pengaruh batas FPR bergantung pada kuota. Pada kuota 1%, pengetatan batas dari 10% menjadi 5% menurunkan MCC₀ dari 0,1138 menjadi 0,0430. Hanya tiga kandidat yang dapat diperiksa dan tidak satu pun diterima. Hasil ini konsisten dengan sempitnya sisa anggaran setelah kebutuhan minimum 166 label pada Tabel 1 diperhitungkan.

**Tabel 6.** Sensitivitas P3. Dua kolom pertama setelah varian menunjukkan MCC₀ pada masing-masing kuota. Recall, FPR, rerata label per sesi dan jumlah pembaruan yang lolos menggunakan kuota 5%.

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

Pada kuota 5%, batas FPR yang sama ketatnya masih memungkinkan 24 pembaruan. FPR pada trafik berikutnya turun dari 0,44% menjadi 0,07%, tetapi recall juga turun dari 14,14% menjadi 13,14%. Kebutuhan label rata-rata naik dari 538,7 menjadi 653,9 per sesi. Batas yang lebih ketat mengubah jumlah bukti yang harus dikumpulkan dan waktu ketika kandidat dapat diterapkan.

Perubahan batas AUC menghasilkan rentang MCC₀ yang lebih sempit, yaitu 0,1380 sampai 0,1407 pada kuota 5%. Sebaliknya, faktor pengali ukuran permintaan berpengaruh besar pada biaya. Faktor dua mengurangi penggunaan label menjadi 414,3 per sesi dengan MCC₀ 0,1321. Faktor enam memerlukan 647,1 label tanpa meningkatkan MCC₀ terhadap faktor empat. Hasil ini menggambarkan sensitivitas pada panel yang sama dan belum menetapkan nilai parameter terbaik untuk jaringan baru.

### 5.5 Robustness and limitations

Tanpa 16 Februari, selisih rerata MCC₀ antara P2 dan model statis menjadi nol pada kuota 1% dan −0,0021 pada kuota 5%. Sebaliknya, saat setiap fitur dikeluarkan bergantian dari pemantau CUSUM dan ambang dihitung ulang, P3 tetap menghemat 10,63 sampai 12,34 label per sesi terhadap P2 pada kuota 1% dan 1,89 sampai 2,40 pada kuota 5%. Ketiga pengklasifikasi tetap memakai kesembilan fitur. Matriks kebingungan dan jumlah penerimaan tetap identik dalam 1.890 pasangan tambahan.

Pada kuota 5%, menghilangkan pelatihan ulang menurunkan rerata MCC₀ sebesar 0,0386 atau sekitar 27,7%. Menghilangkan pembalikan skor menurunkannya sebesar 0,0035. Ini perbandingan deskriptif. Mengganti pemicu CUSUM dengan jadwal berkala sedikit menaikkan MCC₀ pada kuota 5% dan menurunkannya pada kuota 1%.

Nilai p terkecil adalah 0,0625 untuk perbandingan dengan varian tanpa uji akhir pada kuota 5%. Setelah koreksi Holm atas 14 perbandingan, nilai terkecil menjadi 0,875. Hanya tujuh hari dari satu lingkungan tersedia. Asumsi independensi hari dan simetri selisih belum terjamin. Hasil eksploratif ini tidak membuktikan kesetaraan metode.

Pada kuota 5%, verifikasi akhir P2 menurunkan FPR dari 3,93% menjadi 0,44% dan recall dari 17,18% menjadi 14,14% dibandingkan penerapan langsung setelah cakupan terpenuhi. Recall ini terlalu rendah untuk penggunaan operasional. Korelasi trafik dan pengujian berulang dapat mengurangi cakupan nominal interval Wilson. Tujuh hari dari satu lingkungan dengan model yang dimulai ulang setiap hari belum menguji pembelajaran berkelanjutan atau transfer antarorganisasi.

## 6. Conclusion

Ketika label tersedia dengan jeda waktu dan jumlahnya terbatas, sistem deteksi intrusi dapat kehabisan kesempatan untuk memverifikasi pembaruan sebelum mutu kandidat diketahui. Kerangka diagnosis yang kami usulkan membedakan tiga masalah pada model, yaitu pemeringkatan yang lemah, orientasi skor yang terbalik, dan ambang keputusan yang kurang tepat, dari keterbatasan bukti untuk menilai kandidat. Pembedaan ini penting karena setiap masalah memerlukan tindakan yang berbeda. Sebagai contoh, melatih ulang model tidak akan mengatasi kekurangan contoh serangan pada sampel verifikasi.

Dengan menghitung kekurangan contoh normal dan serangan pada kelompok penyesuaian dan verifikasi, sistem dapat menentukan kapan sisa kuota sudah pasti tidak mencukupi. Dalam pengujian pembaruan berulang, kebijakan P3 yang menerapkan pemeriksaan ini menghemat rata-rata 12,46 label per sesi pada kuota 1% dan 1,94 label pada kuota 5% dibandingkan kebijakan adaptif tanpa pemeriksaan awal (P2). Pada seluruh 210 pasangan simulasi, kedua kebijakan menghasilkan matriks kebingungan yang sama dan menerima jumlah pembaruan yang sama. Penghematan terjadi karena P3 menghentikan permintaan ketika tambahan label dalam batas kuota tidak lagi dapat mengubah keputusan.

Penghematan melalui perubahan ukuran permintaan memiliki konsekuensi berbeda dari menghentikan permintaan yang tidak mungkin memenuhi syarat. Pada kuota 5%, perubahan dari P1 ke P2 menurunkan MCC₀ sebesar 0,0145. Verifikasi akhir mengurangi alarm palsu, tetapi recall pada trafik berikutnya tetap rendah. Ketergantungan hasil pada 16 Februari membatasi kesimpulan tentang manfaat adaptasi lintas hari.

Penelitian lanjutan perlu menguji pembaruan berkelanjutan pada jaringan independen dengan catatan waktu aliran dan kedatangan label yang dapat diaudit. Pemisahan berdasarkan sesi atau host dan bootstrap blok waktu dapat membantu mengukur pengaruh korelasi trafik terhadap verifikasi.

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
