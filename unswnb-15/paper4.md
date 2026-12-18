# Melampaui Deteksi Pergeseran Distribusi: Diagnosis Kegagalan Kalibrasi Ambang dan Adaptasi Model pada Deteksi Intrusi Jaringan dengan Anggaran Label Terbatas

**Hero Yudo Martono, Iwan Syarif, Ferry Astika Saputra**  
Departemen Teknik Informatika, Politeknik Elektronika Negeri Surabaya

## Abstrak

Perubahan distribusi trafik tidak menjelaskan apakah kegagalan deteksi dapat diperbaiki dengan mengubah ambang. Kami membedakan perubahan distribusi fitur, penurunan kemampuan pemeringkatan, orientasi skor dan keterbatasan pencarian ambang pada detektor intrusi berbasis XGBoost. Evaluasi meliputi lima pemantau, lima strategi pemilihan sampel dan empat mekanisme verifikasi dalam eksperimen terpisah dengan anotasi tertunda. Pada simulasi lintas domain, pemilihan berdasarkan ketidakpastian menghasilkan Matthews correlation coefficient (MCC) 0,2000 baik dengan jadwal berkala maupun dengan CUSUM pada kuota 1%. Diagnosis retrospektif AWS menunjukkan bahwa pembalikan skor meningkatkan ROC-AUC dari 0,2788 menjadi 0,7212. Pada CIC 16 Februari, seluruh skor berada di bawah grid ambang awal. Pencarian ambang dari sampel berlabel dan penyesuaian aturan verifikasi memulihkan MCC menjadi 0,6300 untuk CUSUM dengan pengambilan acak, tanpa pelatihan ulang. Setelah konfigurasi dibekukan, pengujian pada dua hari CIC yang disisihkan tidak menunjukkan pemulihan serupa. Pada 21 Februari seluruh metode memprediksi normal. Pada 28 Februari dengan kuota 5%, CUSUM meminta rata-rata 456 label dan hanya mencapai *recall* 0,0148. Hasil ini membatasi generalisasi pemulihan pada satu hari dan menunjukkan perlunya memeriksa kualitas skor serta kelayakan verifikasi sebelum memperbarui model.

**Kata kunci:** deteksi intrusi jaringan, pergeseran distribusi, CUSUM, jarak Wasserstein, pembelajaran aktif, kalibrasi ulang.

## 1. Pendahuluan

Sistem deteksi intrusi jaringan (NIDS) yang dipindahkan ke jaringan lain dapat mengalami penurunan kinerja. Studi pendahuluan kami menyelaraskan fitur dari beberapa ekstraktor melalui *Semantic Feature Mapping* (SFM) dan menguji penambahan sejumlah kecil contoh berlabel dari jaringan tujuan [[1](#ref-1)]. Studi tersebut berfokus pada pemindahan awal. Dalam operasi berkelanjutan, pengelola harus memutuskan kapan label baru perlu dikumpulkan dan kapan model yang sedang digunakan layak diganti.

Misalnya, perubahan jadwal pencadangan dapat menggeser distribusi volume trafik tanpa mengurangi ketepatan klasifikasi. Sebaliknya, kinerja dapat berubah meskipun ringkasan fitur yang dipantau relatif stabil. Jika setiap perubahan statistik langsung diikuti pembaruan, sebagian anggaran anotasi dapat habis untuk perubahan yang tidak relevan. Jika penilaian dilakukan hanya pada jadwal tetap, penurunan kinerja di antara dua jadwal dapat berlangsung lama.

Kami memusatkan penelitian pada tiga pertanyaan berikut.

1. **RQ1.** Seberapa sering awal pergeseran distribusi yang terdeteksi bertepatan dengan penurunan MCC pada model yang dibekukan?
2. **RQ2.** Pada batas jumlah label dan keterlambatan anotasi yang sama, apakah pemilihan waktu berbasis pergeseran memperbaiki MCC dibandingkan jadwal tetap?
3. **RQ3.** Bagaimana pemilihan sampel dan verifikasi kandidat memengaruhi jumlah label yang digunakan, frekuensi pembaruan yang merugikan, dan waktu pemulihan?

Setelah analisis utama, kami menambahkan satu pertanyaan eksploratif. **RQ4.** Pada domain mana skor model masih memisahkan kelas, dan dalam kondisi apa perubahan ruang pencarian ambang serta aturan verifikasi memungkinkan pemulihan deteksi?

### 1.1 Kontribusi ilmiah

1. Kami membedakan perubahan distribusi fitur, penurunan kemampuan pemeringkatan kelas, orientasi skor dan keterbatasan ruang pencarian ambang pada transfer lintas jaringan.
2. Kami menyusun protokol pemutaran ulang yang membatasi jumlah label, menunda ketersediaan anotasi, memilih sampel secara aktif dan memisahkan contoh penyesuaian dari verifikasi kandidat.
3. Kami membandingkan secara terkendali lima strategi pemilihan sampel, empat mekanisme verifikasi, dan lima pemantau perubahan distribusi dengan mencatat biaya label aktual serta alarm kontrol.
4. Kami menguji kapan perubahan ruang pencarian ambang dan aturan verifikasi dapat memulihkan deteksi tanpa pelatihan ulang, kemudian mengevaluasi aturan yang dibekukan pada dua hari tambahan.

## 2. Landasan dan posisi penelitian

**Perubahan domain dan konsep.**

Kajian adaptasi domain membahas konsekuensi perbedaan distribusi sumber dan tujuan [[2](#ref-2)]. Pada aliran data, distribusi bersama pada waktu $t$ dapat ditulis sebagai

$$
P_t(X,Y)=P_t(X)P_t(Y\mid X).\tag{1}
$$

Perubahan $P_t(X)$ dapat diamati melalui fitur tanpa label. Perubahan hubungan $P_t(Y\mid X)$, yang dalam studi ini disebut *concept drift*, memerlukan bukti tambahan [[3](#ref-3)]. Pergantian dataset, perubahan proporsi kelas dan variasi beban jaringan dapat mengubah distribusi fitur. Bahkan penurunan MCC dapat dipengaruhi komposisi kelas. Karena itu, kami menggunakan istilah *pergeseran distribusi fitur* untuk keluaran pemantau.

**Pemantauan dan pembelajaran aktif.**

CUSUM mengakumulasi deviasi terhadap suatu acuan [[4](#ref-4)]. Dalam penelitian ini, masukannya berupa jarak distribusi sehingga pemantauan dapat berjalan sebelum label tersedia. Pembelajaran aktif pada aliran yang berubah mengaitkan pemilihan observasi dengan anggaran anotasi [[5](#ref-5)]. Pemilihan hanya di sekitar batas keputusan dapat melewatkan kesalahan yang dibuat model dengan keyakinan tinggi. Kami menyertakan pengambilan sampel acak sebagai pembanding dan memisahkan sampel pembaruan dari sampel evaluasi.

**Hubungan dengan studi awal.**

Kami memakai sembilan fitur yang mengacu pada SFM dan satu model dasar per pengulangan agar pengaruh pemilihan waktu dapat dipelajari secara terpisah. Kalibrasi ambang mengubah keputusan atas skor yang sama. Pelatihan ulang dengan contoh tambahan dapat mengubah urutan skor. Dua tindakan ini diuji terpisah sehingga manfaat pembaruan tidak langsung diatribusikan kepada pemantau.

### 2.1 Perbandingan dengan penelitian terdahulu
Transfer lintas jaringan dapat menurunkan performa meskipun evaluasi pada jaringan asal sangat baik [[6](#ref-6), [7](#ref-7)]. Jin dan Lee [[8](#ref-8)] membahas orientasi skor dan kalibrasi peringatan. Jeon dan Kim [[9](#ref-9)] membedakan kasus yang dapat ditangani dengan perubahan ambang dari kasus yang memerlukan pelatihan ulang. Mereka juga menilai keragaman data sebelum penerapan. Studi kami memeriksa penyebab yang lebih spesifik, yaitu kapan ambang yang berguna berada di luar grid pencarian dan kapan prediksi konstan membuat perbandingan kandidat tidak terdefinisi.

Deteksi daring menggunakan autoencoder [[10](#ref-10)], adaptasi dengan supervisi mandiri [[11](#ref-11)], pemilihan aktif pada aliran jaringan [[12](#ref-12), [13](#ref-13)] dan penggunaan memori historis [[14](#ref-14), [15](#ref-15)] menjawab kebutuhan adaptasi dengan cara berbeda. Kami membekukan skor pada percobaan utama untuk memisahkan pengaruh pemilihan label dan keputusan penerimaan kandidat dari perubahan bobot. Tabel [1](#tabel-1) merangkum ruang lingkup pembandingan.

<a id="tabel-1"></a>

**Tabel 1.** Fokus penelitian terdahulu. D menunjukkan pemantauan perubahan, B anggaran label, L keterlambatan label, A pemilihan aktif, X evaluasi lintas domain dan V verifikasi sebelum penerapan. Tanda + berarti aspek terdokumentasi dalam sumber yang ditinjau. Tanda ? berarti belum dapat dipastikan, bukan bukti ketiadaan.

| Studi | D | B | L | A | X | V |
| --- | --- | --- | --- | --- | --- | --- |
| Cantone dkk. [[6](#ref-6)] | ? | ? | ? | ? | + | ? |
| Pham dkk. [[23](#ref-23)] | ? | + | + | + | ? | ? |
| Nguyen dkk. [[13](#ref-13)] | ? | ? | ? | + | ? | ? |
| Jin dan Lee [[8](#ref-8)] | ? | ? | ? | ? | + | ? |
| Jeon dan Kim [[9](#ref-9)] | ? | + | ? | ? | + | + |
| Studi ini (simulasi) | + | + | + | + | + | + |

Pemantauan tanpa label bergantung pada representasi dan sensitivitas terhadap alarm yang tidak diperlukan [[18](#ref-18), [19](#ref-19)]. ADWIN menyesuaikan ukuran jendela [[16](#ref-16)], sedangkan KSWIN menggunakan perbandingan distribusi dalam jendela [[17](#ref-17)]. Uji dua sampel berbasis kernel [[20](#ref-20)] menjadi alternatif bila perubahan struktur multivariat tidak terlihat dari jarak marginal. Dalam evaluasi aliran [[21](#ref-21)], waktu label tersedia menentukan kapan keputusan bisa memengaruhi prediksi [[22](#ref-22), [23](#ref-23)]. Kami menggunakan pendekatan pemilihan aktif [[24](#ref-24)] dan menguji kombinasi ketidakpastian serta keragaman yang terinspirasi oleh literatur pemilihan kelompok [[25](#ref-25)]. Keragaman di sini dihitung dalam ruang fitur masukan.

ROC dan kurva presisi--*recall* perlu dibaca bersama prevalensi positif [[26](#ref-26), [27](#ref-27)]. MCC menggunakan empat komponen matriks kebingungan [[28](#ref-28)], tetapi nilai yang dapat dicapai bergantung pada aturan keputusan dan tujuan optimasi [[29](#ref-29), [30](#ref-30)]. Hal ini penting saat model hanya memprediksi satu kelas pada domain baru.

## 3. Metode

### 3.1 Urutan data dan batas akses
Setiap aliran $i$ memiliki vektor fitur $x_i$ dan label $y_i$. Pada simulasi, indeks aliran menyatakan urutan pemutaran ulang. Pada sampel bertimestamp, waktu selesai diestimasi dari waktu mulai ditambah durasi. Kami menyimpan keputusan sebelum memakai label aliran tersebut untuk pembaruan. Jika beberapa aliran memiliki waktu selesai yang sama saat label tersedia, model baru hanya berlaku setelah seluruh kelompok itu selesai diprediksi.

Enam CSV lokal memasok data tahap pengembangan. Dua sumber publik memakai keluarga fitur CIC [[32](#ref-32)] dan UNSW-NB15 [[31](#ref-31)]. Kami menghapus baris dengan durasi nonpositif atau nilai fitur yang tidak valid. Di dalam setiap berkas, vektor fitur dengan label bertentangan dikeluarkan. Kami mempertahankan satu baris per hash fitur dalam representasi tipe data awal, dengan prioritas CIC, UNSW-NB15, lalu AWS. Audit konflik memakai label sebelum simulasi. Prosedur ini mengubah komposisi data dan tidak menjamin pemisahan sesi jaringan. Kolom prediksi lama pada berkas AWS tidak digunakan.

<a id="tabel-2"></a>

**Tabel 2.** Sembilan fitur masukan setelah penyelarasan. Arah maju mengikuti arah awal aliran. Definisi operasional mengikuti ekstraktor sumber.

| Nama | Besaran | Satuan |
| --- | --- | --- |
| `duration` | Durasi aliran | Mikrodetik |
| `fwd_pkts` | Jumlah paket maju | Paket |
| `bwd_pkts` | Jumlah paket balik | Paket |
| `fwd_bytes` | Volume maju | Byte |
| `bwd_bytes` | Volume balik | Byte |
| `fwd_mean` | Rerata panjang paket maju | Byte |
| `bwd_mean` | Rerata panjang paket balik | Byte |
| `src_load` | Volume maju dibagi durasi dalam detik | Byte/detik |
| `dst_load` | Paket balik dibagi durasi dalam detik | Paket/detik |

<a id="tabel-3"></a>

**Tabel 3.** Jumlah aliran sebelum dan setelah prapengolahan, sebelum pengambilan sampel evaluasi. Dua baris terakhir merupakan data validasi tambahan. Kolom serangan dan normal merujuk pada data tersaring.

| Sumber | Awal | Tersaring | Serangan | Normal |
| --- | --- | --- | --- | --- |
| CIC 14 Februari | 1.048.575 | 549.889 | 90.720 | 459.169 |
| CIC 15 Februari | 1.048.575 | 640.267 | 50.384 | 589.883 |
| CIC 16 Februari | 1.048.575 | 564.747 | 120.642 | 444.105 |
| UNSW-NB15 (latih) | 82.332 | 43.106 | 15.146 | 27.960 |
| AWS `detect_clean` | 434 | 148 | 139 | 9 |
| AWS `detect_volumetric` | 17.319 | 12.440 | 12.420 | 20 |
| CIC 21 Februari | 1.048.575 | 311.695 | 145.627 | 166.068 |
| CIC 28 Februari | 613.104 | 256.530 | 15.192 | 241.338 |

**Audit irisan fitur.**

Kami menghitung ulang hash baris dengan `pandas.util.hash_pandas_object` tanpa indeks setelah mengonversi sembilan kolom pada Tabel [2](#tabel-2) ke `float64` dalam urutan tetap. Audit ini diperlukan karena bilangan yang sama dalam kolom integer dan pecahan dapat menghasilkan hash berbeda. Pada CIC 14, lima bagian data pada setiap benih menghasilkan 50 perbandingan berpasangan lintas lima benih. Tidak ditemukan hash bersama dalam satu pun pasangan. Pemeriksaan ini mengurangi kekhawatiran bahwa MCC sumber 0,9993 berasal dari salinan vektor latih yang identik. Keterkaitan sesi, host atau pola lalu lintas yang hampir identik masih mungkin terjadi. ROC-AUC sumber sebesar 0,999993 sebelum pembulatan juga tidak membuktikan kemampuan transfer.

Pada enam berkas awal di Tabel [3](#tabel-3), audit ulang menemukan 7.659 vektor CIC 16 yang cocok dengan CIC 14 atau 15, serta satu vektor UNSW yang cocok dengan CIC 15. Di antara 18.000 contoh uji CIC 16, sebanyak 146 cocok dengan CIC 14 dan 99 dengan CIC 15. Dari 146 tersebut, hanya 3–13 per benih yang cocok dengan bagian pelatihan XGBoost. Kami mempertahankan hasil awal untuk ketertelusuran dan mengulang pengujian CIC 16 setelah mengganti seluruh 245 contoh tersebut tanpa pengembalian dari sisa rentang waktu yang sama, menggunakan benih 310 dan mengurutkan kembali waktu selesai. Kedua hari validasi baru sepenuhnya disaring dengan hash bertipe seragam sebelum pengambilan sampel.

### 3.2 Pemantauan distribusi fitur

Kami menyelaraskan durasi dalam mikrodetik, jumlah paket, jumlah byte dan ukuran rata-rata paket per arah. Dua fitur tambahan dihitung ulang sebagai byte arah maju per detik dan paket arah balik per detik. Untuk fitur $j$, rata-rata $\mu_j$ dan simpangan baku $s_j$ dihitung hanya dari acuan $\mathcal R$. Transformasi
$z_{ij}=(x_{ij}-\mu_j)/s_j$ menggunakan pembagi satu bila $s_j=0$. Satuan dan definisi fitur diselaraskan sebelum transformasi. Nilai yang hilang dan fitur konstan dicatat per sumber.

Untuk jendela $\mathcal W_m$ berisi $w$ aliran terakhir, skor dihitung setelah aliran terakhir jendela tersedia. Dengan $\widehat F$ sebagai fungsi distribusi empiris fitur yang telah distandardisasi, kami mendefinisikan

$$
D_{mj}=\int_{\mathbb R}\left|\widehat F_{\mathcal W_m,j}(u)-
                 \widehat F_{\mathcal R,j}(u)\right|\,du,\tag{2}
$$

$$
S_m=\frac{1}{9}\sum_{j=1}^{9} D_{mj}.\tag{3}
$$

$D_{mj}$ adalah jarak Wasserstein orde satu pada satu dimensi. Rata-rata jarak marginal ini dapat melewatkan perubahan korelasi antarfitur meskipun semua fitur diamati. Kontribusi tiap fitur disimpan untuk analisis setelah evaluasi.

Dengan rata-rata skor $\mu_0$ dan simpangan baku $\sigma_0$ dari periode kalibrasi awal, statistik satu sisi mengikuti

$$
C_0=0,\qquad C_m=\max\{0,C_{m-1}+S_m-\mu_0-k\}.\tag{4}
$$

Pembanding tanpa akumulasi memakai skor satu jendela. Tabel [4](#tabel-4) merangkum parameter yang dipakai di semua pengulangan. Kami menghitung $\mu_0$ dan $\sigma_0$ pada data kalibrasi yang terpisah dari data uji.

<a id="tabel-4"></a>

**Tabel 4.** Parameter pemantauan dalam simulasi.

| Komponen | Nilai awal |
| --- | --- |
| Ukuran acuan | 5.000 aliran |
| Ukuran segmen simulasi | 6.000 aliran per domain |
| Lebar jendela $w$ dan langkah | 1.000 dan 250 aliran |
| Ambang skor satu jendela | $\mu_0+3\sigma_0$ |
| Toleransi $k$ dan ambang $h$ CUSUM | $0{,}5\sigma_0$ dan $5\sigma_0$ |

### 3.3 Dari sinyal perubahan ke permintaan label

Ketika $C_m>h$, pemantau mencatat sinyal dan mengatur ulang akumulator. Sinyal berikutnya dapat muncul setelah jeda sebesar keterlambatan label ditambah satu jendela penuh. Aturan jeda yang sama berlaku untuk pemantau satu jendela. Acuan tetap sepanjang pengujian.

Pemantau tetap mencatat sinyal setelah anggaran habis. Karena itu, jumlah sinyal dapat melebihi jumlah pemeriksaan kandidat. Sinyal menunjukkan perubahan fitur dan tidak menetapkan status intrusi.

### 3.4 Anggaran anotasi dan pembaruan

Untuk $N$ aliran evaluasi, batas $B$ menyatakan jumlah maksimal permintaan anotasi per metode. Setiap permintaan dihitung satu kali, termasuk jika kandidat ditolak. Identitas aliran mencegah permintaan ganda.

Pada setiap kesempatan pembaruan, sejumlah $b$ permintaan dibagi menjadi sampel penyesuaian dan sampel verifikasi. Dari jendela 1.000 aliran terakhir, hanya contoh yang belum pernah diminta yang dapat dipilih. Sampel verifikasi dipilih acak terlebih dahulu dan disisihkan. Dari sisa aliran yang sudah diprediksi, kebijakan aktif memilih contoh dengan $|p_i-\tau|$ terkecil, dengan $p_i$ skor serangan dan $\tau$ ambang aktif. Kebijakan acak menggunakan jumlah yang sama. Jika kuota tersisa tidak mencukupi satu kelompok lengkap, pembaruan dihentikan. Semua metode memakai jadwal keterlambatan label yang sama per aliran.

**Kandidat utama.**

Dengan model XGBoost yang dibekukan, ambang kandidat memaksimalkan MCC pada sampel penyesuaian berlabel $\mathcal A$,

$$
\tau' \in \arg\max_{u\in\mathcal G}
 \operatorname{MCC}\bigl(y_{\mathcal A},\mathbf 1[p_{\mathcal A}\ge u]\bigr).\tag{5}
$$

Jika beberapa ambang memaksimalkan MCC, kami memilih nilai terdekat ke ambang aktif, lalu nilai terkecil. Jika semua nilai MCC penyesuaian tidak terdefinisi, ambang lama dipertahankan. Pada analisis pelatihan ulang, XGBoost menggunakan data sumber dan akumulasi contoh penyesuaian yang telah tersedia. Pemilihan ambang menggunakan kelompok penyesuaian terbaru.

**Verifikasi.**

Model aktif dan kandidat dinilai pada sampel verifikasi baru yang sama. Kandidat digunakan hanya jika MCC meningkat dan tingkat positif palsu tidak meningkat. Jika salah satu sampel hanya berisi satu kelas atau MCC tidak terdefinisi, pembaruan ditunda hingga kesempatan berikutnya dengan sampel baru. Pemeriksaan saat ini ditutup tanpa mengubah model. Sampel verifikasi tidak dipakai lagi untuk memilih kandidat berikutnya. Aturan ini membatasi penggunaan ulang data. Keandalannya pada sampel kecil merupakan pertanyaan empiris.

<a id="tabel-5"></a>

**Tabel 5.** Urutan operasi pada setiap langkah evaluasi.

| Tahap | Operasi |
| --- | --- |
| 1 | Prediksi aliran baru dengan versi model yang aktif saat kedatangannya. Simpan prediksi sebelum menerima label. |
| 2 | Perbarui statistik jendela lengkap dan catat sinyal perubahan beserta waktu akhir jendela. |
| 3 | Proses label yang sudah tersedia untuk permintaan terdahulu. Pisahkan label audit dari label yang boleh digunakan model. |
| 4 | Jika kesempatan pembaruan terbuka dan kuota cukup, pilih aliran yang belum diminta dan kurangi kuota. |
| 5 | Setelah label yang diperlukan tersedia, bentuk dan verifikasi kandidat. Catat keputusan serta waktu berlakunya untuk aliran berikutnya. |

## 4. Rancangan eksperimen

### 4.1 Dua tingkat pengujian
**Simulasi transisi domain.**

Untuk setiap benih acak, kami mengambil 71.000 vektor unik tanpa pengembalian dari CSE-CIC-IDS2018 (CIC) tanggal 14 Februari 2018. Sebanyak 30.000 digunakan untuk melatih XGBoost [[33](#ref-33)] (100 pohon, kedalaman maksimum 5, laju belajar 0,1), 5.000 sebagai acuan, dan 12.000 untuk kalibrasi awal. Ambang awal memaksimalkan MCC kalibrasi dengan nilai acuan 0,5. Sebanyak 6.000 contoh CIC menjadi segmen pertama simulasi, diikuti 6.000 contoh acak UNSW-NB15 dan 6.000 contoh acak AWS. Sisa 18.000 contoh CIC membentuk kontrol satu sumber. Urutan campuran menguji perubahan sumber data. Kedua berkas AWS tidak memuat waktu sehingga segmen ini tidak menggambarkan urutan trafik AWS sebenarnya.

**Sampel CIC terurut.**

Kami mengambil masing-masing 18.000 contoh tanpa pengembalian dengan benih tetap 310 dari rentang jam tercatat 08–12 pada 15 Februari dan jam 01 pada 16 Februari 2018. Contoh diurutkan menurut estimasi waktu selesai. Pemilihan rentang terpisah membatasi pengaruh ambiguitas pencatatan jam. Kedua sampel berisi 2.269 dan 3.884 contoh serangan. Keduanya merupakan sampel terurut dengan jeda antarobservasi.

### 4.2 Pembanding dan ablasi

<a id="tabel-6"></a>

**Tabel 6.** Pembandingan pada aliran dan inisialisasi yang sama.

| Kode | Waktu permintaan | Sampel penyesuaian | Verifikasi kandidat |
| --- | --- | --- | --- |
| M0 | Tanpa pembaruan | Tidak ada | Tidak berlaku |
| M1 | Berkala | Acak | Ya |
| M2 | Berkala | Ketidakpastian | Ya |
| M3 | $W_1$ satu jendela | Ketidakpastian | Ya |
| M4 | $W_1$ dan CUSUM | Acak | Ya |
| M5 | $W_1$ dan CUSUM | Ketidakpastian | Ya |
| M6 | Sama dengan M5 | Sama dengan M5 | Tanpa verifikasi, simulasi |

Kontras utama M5 terhadap M2 menguji waktu permintaan. M5 terhadap M3 menguji kontribusi akumulasi, M5 terhadap M4 menguji cara memilih sampel, dan M5 terhadap M0 mengukur manfaat keseluruhan. M6 memutar ulang permintaan dan kandidat M5 secara terpisah untuk menilai keputusan menerima atau menolak kandidat pada blok berikutnya. M6 tidak mengubah model operasional.

Kami menggunakan batas 1% dan 5% dari jumlah aliran evaluasi, dengan 1% sebagai kondisi utama. Satu kelompok memuat 40 permintaan, terdiri atas 20 untuk penyesuaian dan 20 untuk verifikasi. Pada M1 dan M2, sebanyak $\lfloor B/40\rfloor$ kesempatan disebarkan merata sepanjang periode evaluasi setelah satu jendela awal. Jika $B<40$, kondisi ditandai tidak cukup untuk pembaruan. Ambang kandidat berasal dari $\{0{,}01,\ldots,0{,}99\}$ dengan langkah $0{,}01$ ditambah ambang aktif. Skenario awal memberikan label setelah satu langkah jendela. Analisis sensitivitas menggunakan empat langkah.

Kuota 1% dan 5% menyediakan 180 dan 900 label. Pada protokol awal dengan kelompok tetap, penggunaan kelompok lengkap membatasi pemakaian hingga 160 dan 880 label. Kami melaporkan jumlah aktual karena metode berbasis sinyal dapat menggunakan lebih sedikit label.

### 4.3 Ukuran hasil
**RQ1.**

Kami mengukur jeda dari batas setiap segmen hingga sinyal pertama sesudah batas itu dan sebelum segmen berikutnya berakhir. Untuk kontrol satu sumber, kami menghitung jumlah sinyal per 10.000 aliran. Kami mendefinisikan penurunan sebagai dua blok berurutan, masing-masing 1.000 aliran tanpa tumpang tindih, dengan MCC M0 sekurangnya 0,05 di bawah MCC kalibrasi awal. Sinyal dikaitkan dengan awal penurunan jika muncul pada blok pertama penurunan atau satu blok sebelumnya.

**RQ2.**

Untuk setiap rangkaian uji, hitung MCC dari seluruh prediksi yang dibuat sebelum label diketahui. Kontras utama adalah

$$
\Delta_{\mathrm{waktu}} =
 \mathrm{MCC}_{\mathrm{M5}}-\mathrm{MCC}_{\mathrm{M2}}.\tag{6}
$$

Setiap aliran menyumbang satu prediksi per metode meskipun muncul pada beberapa jendela. Kami juga menghitung *recall* serangan $TP/(TP+FN)$, tingkat positif palsu $FP/(FP+TN)$ dan jumlah observasi per kelas. Jika penyebut metrik nol, nilai ditandai tidak terdefinisi. MCC gabungan dan lintasan MCC per blok menjawab pertanyaan berbeda sehingga keduanya disajikan terpisah.

**RQ3.**

Kami mencatat penggunaan label dan hasil verifikasi. Untuk M6 kami membandingkan kandidat tanpa verifikasi dengan keputusan M5 pada 1.000 aliran berikutnya jika sampel penyesuaian memiliki dua kelas dan blok berikutnya lengkap. Waktu pemulihan diukur sejak awal penurunan M0 hingga awal dua blok berurutan dengan MCC setidaknya sebesar MCC kalibrasi awal dikurangi 0,05. Jika MCC tidak terdefinisi, pemulihan tidak dapat dipastikan.

**Label evaluasi.**

Evaluator menggunakan label dasar semua aliran untuk menghitung metrik, sedangkan pembaruan hanya mengakses label yang diminta setelah keterlambatan simulasi. Penggunaan label mengukur jumlah permintaan simulasi, tanpa mengukur biaya tenaga anotator.

### 4.4 Ketidakpastian dan reproduksibilitas
Kami memasangkan metode berdasarkan urutan aliran dan benih acak $\{13,42,101,202,303\}$. Empat aliran uji, lima benih, dua kuota, dua keterlambatan dan enam metode M0--M5 menghasilkan 480 baris evaluasi. Pada kuota 1% dan keterlambatan 250 aliran, pelatihan ulang M1, M2, M4 dan M5 menghasilkan 80 baris tambahan. M6 dianalisis per blok.

Kami melaporkan rerata dan simpangan baku sampel (SD) dari pengulangan dengan metrik terdefinisi. Pengulangan memakai sumber data yang sama dan tidak mewakili sesi independen. Karena itu, analisis bersifat deskriptif dan tidak menggunakan jendela yang bertumpang tindih sebagai ulangan statistik.

Kode lokal berada pada direktori `notebook4/`. Notebook 30 versi lokal menyiapkan data, notebook 31 menjalankan simulasi, dan notebook 32 menghitung ringkasan. Notebook 33 menjalankan eksperimen lanjutan dan menyimpan hasil terpisah di `out_p4/revision/`. Notebook 34 menjalankan validasi dan audit. Konfigurasi, jadwal permintaan label, hasil per benih dan audit irisan tersimpan di `out_p4/validation/`. Direktori `out_p4/` memuat identitas dan hash data, versi pustaka, catatan permintaan label, keputusan kandidat, matriks kebingungan serta hasil per benih.

## 5. Hasil eksperimen

Kondisi utama menggunakan kuota label 1% dan keterlambatan 250 aliran. Kami menyajikan hasil simulasi lintas domain terlebih dahulu, lalu membandingkannya dengan kontrol satu sumber dan sampel terurut.

### 5.1 RQ1. Sinyal pergeseran dan penurunan kinerja
Pada kelima pengulangan, pemantau Wasserstein satu jendela dan CUSUM sama-sama menghasilkan sinyal setelah kedua transisi. Median jeda untuk kedua pemantau adalah 250 aliran setelah perpindahan CIC ke UNSW-NB15 dan 500 aliran setelah perpindahan UNSW-NB15 ke AWS. Pada kontrol satu sumber, masing-masing pemantau menghasilkan rata-rata 0,67 sinyal per 10.000 aliran. Berdasarkan dua ukuran ini, kami belum menemukan manfaat tambahan dari akumulasi CUSUM.

Pada aliran campuran, setiap pengulangan menghasilkan satu episode penurunan MCC model statis. Empat episode dimulai setelah 6.000 aliran dan satu setelah 7.000 aliran. Kelima episode memiliki sinyal CUSUM yang berdekatan dengan awal penurunan. Namun, hanya 6 dari 53 sinyal yang berada dalam rentang pencocokan tersebut. Sebanyak 47 sinyal lainnya dapat mencakup pergeseran yang menetap atau blok dengan MCC tidak terdefinisi. Menggolongkan semuanya sebagai alarm palsu akan melebihkan bukti yang tersedia.

<a id="gambar-1"></a>

![Gambar 1](figure-p4/p3_domains.png)

**Gambar 1.** Jarak Wasserstein rata-rata pada skala logaritmik (atas) dan MCC M5 per blok 1.000 aliran (bawah) untuk lima benih acak. Bidang berwarna menunjukkan sumber data. Celah pada kurva MCC menunjukkan nilai yang tidak terdefinisi.

Gambar [1](#gambar-1) memperlihatkan pentingnya memeriksa setiap domain. Pada M5, rata-rata MCC per segmen adalah 0,9993 untuk CIC dan $-0{,}0766$ untuk UNSW-NB15. Di segmen AWS, M5 tidak mengenali satu pun contoh serangan. Semua prediksi berada pada kelas normal sehingga *recall* bernilai nol dan MCC tidak terdefinisi. Dari 30 blok per segmen, MCC tersedia pada 30 blok CIC, 28 blok UNSW-NB15 dan nol blok AWS. Dengan demikian, MCC gabungan tidak cukup untuk menilai keberhasilan deteksi pada jaringan tujuan.

### 5.2 RQ2. Waktu kalibrasi dan anggaran label

<a id="tabel-7"></a>

**Tabel 7.** Kalibrasi ambang pada aliran campuran, kuota 1% dan keterlambatan 250 aliran. SD mengukur variasi MCC lintas lima benih. Label adalah rata-rata permintaan per pengulangan dan kolom terakhir adalah total pembaruan yang diterima.

| Metode | MCC | SD | Recall | FPR | Label | Diterima |
| --- | --- | --- | --- | --- | --- | --- |
| M0 | 0,2000 | 0,0766 | 0,1103 | 0,0160 | 0 | 0 |
| M1 | 0,2285 | 0,0137 | 0,1103 | 0,0038 | 160 | 1 |
| M2 | 0,2000 | 0,0766 | 0,1103 | 0,0160 | 160 | 0 |
| M3 | 0,2000 | 0,0766 | 0,1103 | 0,0160 | 160 | 0 |
| M4 | 0,2000 | 0,0766 | 0,1103 | 0,0160 | 160 | 0 |
| M5 | 0,2000 | 0,0766 | 0,1103 | 0,0160 | 160 | 0 |

Tabel [7](#tabel-7) menunjukkan bahwa M2 dan M5 menghasilkan prediksi identik dengan M0 pada setiap pengulangan. Selisih $\Delta_{\mathrm{waktu}}$ bernilai nol karena kedua kebijakan mempertahankan model awal. Hasil ini belum membuktikan kesetaraan manfaat kedua jadwal ketika pembaruan dapat diterapkan.

M1 mencapai rata-rata MCC tertinggi, yakni 0,2285. Seluruh perbedaan terhadap M0 berasal dari satu pembaruan pada benih 13, ketika ambang naik dari 0,50 ke 0,98. Rata-rata FPR turun dari 0,0160 menjadi 0,0038, sementara *recall* tetap 0,1103. Kenaikan MCC tersebut tidak disertai peningkatan kemampuan mengenali serangan.

<a id="tabel-8"></a>

**Tabel 8.** Sensitivitas terhadap kuota dan keterlambatan label pada aliran campuran. Jeda dinyatakan dalam jumlah aliran. Label dan MCC adalah rerata lima pengulangan.

| Kuota | Jeda | Label M2 | Label M5 | MCC M2 | MCC M5 |
| --- | --- | --- | --- | --- | --- |
| 1% | 250 | 160 | 160 | 0,2000 | 0,2000 |
| 1% | 1000 | 160 | 160 | 0,2000 | 0,2000 |
| 5% | 250 | 880 | 416 | 0,2000 | 0,2000 |
| 5% | 1000 | 880 | 264 | 0,2000 | 0,2000 |

Pada kuota 5%, M5 meminta lebih sedikit label daripada M2 (Tabel [8](#tabel-8)). Pada kontrol satu sumber dalam kondisi utama, M5 meminta rata-rata 40 label dan M2 meminta 160 label dengan MCC sama sebesar 0,9994. Model statis juga mencapai 0,9994 tanpa label tambahan. Penghematan terhadap jadwal tetap perlu dipertimbangkan bersama biaya menjalankan pemeriksaan yang tidak menghasilkan perubahan model.

### 5.3 RQ3. Verifikasi dan penerapan kandidat
Pada aliran campuran dalam kondisi utama, M5 menggunakan 20 kesempatan pemeriksaan lintas lima benih (Gambar [2](#gambar-2)). Pada 13 kesempatan, setidaknya satu dari dua sampel hanya memuat satu kelas. Pada dua kesempatan lain, MCC model aktif atau kandidat tidak terdefinisi pada data verifikasi. Lima kandidat yang dapat dibandingkan tidak memenuhi syarat peningkatan MCC tanpa kenaikan FPR.

<a id="gambar-2"></a>

![Gambar 2](figure-p4/p3_decisions.png)

**Gambar 2.** Keputusan pembaruan M1--M5 pada kondisi utama aliran campuran. Kategori menunjukkan kandidat diterima, kandidat ditolak, sampel satu kelas, dan MCC verifikasi tidak terdefinisi. M0 tidak meminta label.

Pada seluruh kombinasi aliran, kuota dan keterlambatan dalam eksperimen kalibrasi ambang, M5 mencatat 410 pemeriksaan. Sebanyak 255 terkendala sampel satu kelas dan 134 memiliki MCC verifikasi tidak terdefinisi. Hanya 21 pemeriksaan (5,1%) yang memungkinkan perbandingan kedua MCC. Seluruhnya ditolak. Jumlah ini mencakup pemutaran ulang data yang sama dalam konfigurasi berbeda dan tidak mewakili 410 sesi independen.

Pada kondisi utama campuran terdapat tujuh pasangan blok dengan MCC M6 dan M5 yang terdefinisi. Rerata selisih M6 dikurangi M5 adalah $-0{,}000254$, dengan rentang $-0{,}007106$ hingga $0{,}005327$. Cakupan terbatas ini belum cukup untuk menentukan manfaat verifikasi. Pada kelima episode penurunan, M5 tidak mencatat dua blok pemulihan berurutan sebelum pengamatan berakhir. Karena seluruh blok AWS tidak memiliki MCC yang terdefinisi, waktu pemulihan tidak dapat diestimasi dengan andal.

### 5.4 Analisis tambahan dengan pelatihan ulang

<a id="tabel-9"></a>

**Tabel 9.** Pelatihan ulang XGBoost dan penyesuaian ambang pada aliran campuran dalam kondisi utama. Definisi kolom mengikuti Tabel [7](#tabel-7).

| Metode | MCC | SD | Recall | FPR | Label | Diterima |
| --- | --- | --- | --- | --- | --- | --- |
| M1 | 0,2027 | 0,0478 | 0,1236 | 0,0216 | 160 | 3 |
| M2 | 0,2000 | 0,0766 | 0,1103 | 0,0160 | 160 | 0 |
| M4 | 0,2105 | 0,0530 | 0,1150 | 0,0142 | 160 | 1 |
| M5 | 0,2000 | 0,0766 | 0,1103 | 0,0160 | 160 | 0 |

Pada eksperimen pelatihan ulang (Tabel [9](#tabel-9)), M1 menerima tiga pembaruan dan M4 menerima satu. M2 dan M5 tetap menggunakan model awal. M4 memperoleh MCC tertinggi dalam kelompok ini, tetapi hanya satu pembaruan yang diterapkan. Hasil tersebut belum menunjukkan keunggulan yang konsisten dari pemilihan waktu berbasis CUSUM.

### 5.5 Pengujian pada sampel CIC terurut
Pada sampel 15 Februari, M5 menghasilkan rata-rata MCC $-0{,}0047$ pada tiga dari lima benih dengan nilai terdefinisi. Pada 16 Februari, kelima benih memprediksi seluruh aliran sebagai normal. MCC tidak terdefinisi. Pada kedua tanggal, *recall* serangan bernilai nol untuk M5 dalam kondisi utama. Hanya dua dari 90 blok tanggal 15 dan tidak satu pun dari 90 blok tanggal 16 memiliki MCC terdefinisi. Oleh sebab itu, data ini tidak mendukung estimasi waktu pemulihan pada aliran terurut.

## 6. Eksperimen lanjutan

Eksperimen berikut dirancang setelah kami meninjau hasil utama. Kami membedakan diagnosis retrospektif, pemutaran ulang dengan akses label terbatas, dan simulasi pemantauan tanpa label. Hasil ini bersifat eksploratif. Tidak ada sesi baru yang dikumpulkan.

### 6.1 RQ4. Apakah skor masih memisahkan kelas?
Kami menghitung ROC-AUC dan luas presisi--*recall* berbentuk *average precision* (AP), yaitu jumlah presisi yang dibobot kenaikan *recall* tanpa interpolasi linier. Serangan merupakan kelas positif. Untuk setiap pengulangan dan domain, MCC oracle adalah MCC tertinggi di antara seluruh ambang skor unik yang menghasilkan kedua kelas prediksi. Nilai tersebut memakai label uji lengkap dari segmen yang sama. Hanya evaluator retrospektif yang memiliki akses ini. Ambang oracle tidak diteruskan ke mekanisme adaptasi.

<a id="tabel-10"></a>

**Tabel 10.** Diagnosis skor sumber sebelum adaptasi. $\pi$ adalah proporsi serangan. MCC awal memakai ambang hasil kalibrasi sumber. Tanda -- menunjukkan seluruh nilai tidak terdefinisi. MCC awal CIC 15 dihitung dari tiga benih valid. Kolom lain memakai lima benih.

| Sampel | $\pi$ | ROC-AUC | AP | MCC awal | MCC oracle |
| --- | --- | --- | --- | --- | --- |
| CIC | 0,1675 | 1,0000 | 1,0000 | 0,9993 | 0,9995 |
| UNSW | 0,3525 | 0,4203 | 0,3044 | -0,0766 | 0,0027 |
| AWS | 0,9977 | 0,2788 | 0,9964 | -- | 0,0349 |
| Kontrol CIC | 0,1640 | 0,9999 | 0,9999 | 0,9994 | 0,9996 |
| CIC 15 | 0,1261 | 0,4548 | 0,1455 | -0,0047 | 0,1236 |
| CIC 16 | 0,2158 | 0,7938 | 0,7712 | -- | 0,7949 |

<a id="tabel-11"></a>

**Tabel 11.** Matriks kebingungan sebelum adaptasi, dijumlahkan atas lima pemutaran ulang. TN dan FP berasal dari kelas normal, FN dan TP dari kelas serangan. Hitungan ini mencakup pengulangan observasi yang sama.

| Sampel | TN | FP | FN | TP |
| --- | --- | --- | --- | --- |
| CIC | 24976 | 0 | 6 | 5018 |
| UNSW | 18708 | 718 | 10568 | 6 |
| AWS | 68 | 0 | 29932 | 0 |
| Kontrol CIC | 75242 | 1 | 15 | 14742 |
| CIC 15 | 78646 | 9 | 11345 | 0 |
| CIC 16 | 70580 | 0 | 19420 | 0 |

Pada AWS, AP sebesar 0,9964 terlihat tinggi, tetapi proporsi serangan mencapai 0,9977. ROC-AUC hanya 0,2788 dan MCC oracle 0,0349. Pada UNSW-NB15, MCC oracle hanya 0,0027. Pada kedua segmen ini, pencarian ambang yang lebih rinci dengan aturan skor tinggi berarti serangan memiliki potensi terbatas. Hasil ini tidak membuktikan bahwa pelatihan ulang pasti berhasil.

CIC tanggal 16 memperlihatkan pola berbeda (Tabel [10](#tabel-10) dan [11](#tabel-11)). ROC-AUC mencapai 0,7938 dan MCC oracle rata-rata 0,7949. Skor maksimum di seluruh benih kurang dari 0,0016, jauh di bawah batas bawah grid awal 0,01. Seluruh ambang pada grid tersebut menghasilkan prediksi normal. Gambar [3](#gambar-3) menunjukkan konsentrasi skor kedua kelas di dekat nol.

<a id="gambar-3"></a>

![Gambar 3](figure-p4/p3_scores.png)

**Gambar 3.** Distribusi kumulatif empiris skor per kelas dari lima pengulangan. Transformasi logit memperlihatkan perbedaan skor kecil tanpa mengubah urutannya. CIC, UNSW dan AWS adalah segmen aliran campuran. Panel stable adalah kontrol, c15 dan c16 adalah sampel per tanggal.

### 6.2 Pemilihan aktif dan verifikasi bertahap
Pada aliran campuran kami mempertahankan jadwal sinyal CUSUM, keterlambatan 250 aliran dan kuota 1% serta 5%. Lima strategi pemilihan dan empat aturan verifikasi menghasilkan 200 konfigurasi lintas lima benih. Dua pembanding V1 dengan pemilihan acak dan ketidakpastian mereproduksi hitungan klasifikasi dan penggunaan label M4 serta M5. Hasil tersebut tidak menambah jumlah pengulangan independen.

Setelah menyisihkan verifikasi awal secara acak, kebijakan acak dan ketidakpastian mengikuti eksperimen utama. Strategi keragaman dimulai dari satu contoh acak, lalu berulang kali memilih contoh dengan jarak Euclidean minimum terbesar ke himpunan terpilih pada fitur terstandardisasi. Strategi hibrida mengambil delapan contoh terdekat dengan ambang, menambahkan delapan contoh berdasarkan keragaman terhadap himpunan yang sudah dipilih, lalu empat secara acak. Strategi berstrata mengambil empat contoh acak dari setiap kuintil peringkat skor. Rasio hibrida 40/40/20 ditetapkan sebagai konfigurasi eksploratif. Pemilih tidak menggunakan label yang belum diminta.

- **V1** Gunakan 20 contoh penyesuaian dan 20 contoh verifikasi baru.
- **V2** Simpan kelompok verifikasi yang belum dipakai untuk perbandingan karena cakupan kelas belum lengkap pada salah satu sampel. Gabungkan dengan kelompok verifikasi berikutnya. Kosongkan buffer setelah percobaan perbandingan, termasuk jika MCC tidak terdefinisi.
- **V3** Jika penyesuaian memuat kedua kelas, tambah 20 contoh verifikasi acak per tahap hingga kedua kelas muncul atau jumlahnya mencapai 60.
- **V4** Ikuti V3 dengan syarat sekurangnya tiga contoh tiap kelas. Jika syarat gagal, tunda pembaruan.

Setiap kelompok tambahan menunggu 250 aliran lagi dan mengurangi kuota. Label penyesuaian dan verifikasi tetap terpisah. Kelompok baru tidak diminta saat pemeriksaan masih aktif. Setiap pembaruan berlaku pada aliran berikutnya. V2 dapat memadukan domain lama dan baru sehingga cakupan kelas yang lebih baik belum tentu mencerminkan kondisi terkini.

<a id="tabel-12"></a>

**Tabel 12.** Perbandingan strategi pada kuota 1%. Setiap sel berisi jumlah pemeriksaan yang menghasilkan dua MCC valid dibagi jumlah pemeriksaan, kemudian MCC aliran rata-rata.

| Strategi | V1 | V2 | V3 | V4 |
| --- | --- | --- | --- | --- |
| Acak | 10/20, 0,2000 | 10/20, 0,2000 | 10/20, 0,2000 | 10/19, 0,2000 |
| Ketidakpastian | 5/20, 0,2000 | 6/20, 0,2000 | 5/20, 0,2000 | 5/20, 0,2000 |
| Keragaman | 5/20, 0,2303 | 5/20, 0,2303 | 5/20, 0,2303 | 5/20, 0,2285 |
| Hibrida | 8/20, 0,2303 | 8/20, 0,2303 | 8/20, 0,2303 | 8/19, 0,2285 |
| Strata skor | 10/20, 0,2000 | 10/20, 0,2000 | 10/20, 0,2000 | 10/19, 0,2000 |

Tabel [12](#tabel-12) memperlihatkan bahwa pada V1 hibrida menghasilkan delapan pemeriksaan valid dibanding lima untuk ketidakpastian. Namun, hanya satu pembaruan hibrida diterima, pada benih 13. Pada biaya identik 160 label, selisih MCC hibrida dikurangi ketidakpastian adalah $0{,}0303$ dengan interval 95% $[-0{,}0537,0{,}1142]$ dan $d_z=0{,}447$. Pemilihan acak dan berstrata masing-masing menghasilkan sepuluh pemeriksaan valid tanpa pembaruan diterima. V2 menambah satu pemeriksaan valid pada strategi ketidakpastian tanpa mengubah MCC. Pada kuota 5%, hibrida V1 dan V3 mencapai MCC 0,2303 dengan rata-rata 416 dan 520 label. V4 memakai 544 label dan menghasilkan MCC 0,2285. Penambahan biaya verifikasi belum memberi kenaikan kinerja yang konsisten.

### 6.3 Memisahkan dampak grid dan aturan verifikasi
Untuk menguji diagnosis CIC 16, kami memutar ulang permintaan acak M1 dan M4 pada keempat aliran dan kedua kuota. Pemilihan acak tidak bergantung pada ambang baru. Kami menyilangkan dua ruang pencarian dan dua aturan verifikasi. Ruang pertama adalah grid semula. Ruang kedua terdiri atas skor unik dari 20 contoh penyesuaian setelah labelnya tersedia, ditambah ambang aktif. Keduanya memaksimalkan MCC penyesuaian tanpa akses ke ambang oracle.

Pada aturan ketat, MCC yang tidak terdefinisi menunda pembaruan. Pada aturan alternatif, hanya untuk keputusan verifikasi, model aktif yang memprediksi satu kelas diberi nilai pembanding nol jika label verifikasi mencakup dua kelas. MCC kandidat harus terdefinisi dan melampaui nilai pembanding tanpa kenaikan FPR verifikasi. Pelaporan MCC uji tetap menganggap penyebut nol sebagai tidak terdefinisi. Aturan alternatif ini merupakan pilihan kebijakan yang perlu diuji lagi.

<a id="tabel-13"></a>

**Tabel 13.** Pemulihan CIC 16 dengan ambang dari sampel dan aturan alternatif. Label adalah rerata permintaan aktual. V/P adalah verifikasi valid per pemeriksaan, A jumlah diterima, dan biaya adalah total label dibagi A lintas lima benih. Tiga kombinasi aturan lainnya tidak menerima pembaruan.

| Metode | Kuota | MCC | Recall | FPR | Label | V/P | A | Biaya |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M1 | 1% | 0,6193 | 0,5934 | 0,0179 | 160 | 18/20 | 6 | 133,3 |
| M4 | 1% | 0,6300 | 0,5704 | 0,0059 | 160 | 20/20 | 5 | 160,0 |
| M1 | 5% | 0,6362 | 0,5796 | 0,0059 | 880 | 102/110 | 6 | 733,3 |
| M4 | 5% | 0,6273 | 0,5722 | 0,0074 | 536 | 59/67 | 7 | 382,9 |

Verifikasi valid memerlukan kedua kelas pada kedua sampel dan MCC kandidat terdefinisi. Aturan alternatif memberi skor pembanding nol hanya untuk model aktif konstan dengan label verifikasi dua kelas. Pelaporan utama tetap membiarkan MCC tidak terdefinisi. Sebagai analisis sensitivitas, kami juga menghitung $\mathrm{MCC}_0$ dengan memberikan nol pada semua penyebut nol setelah prediksi disimpan. Konvensi pelaporan kedua tidak mengubah keputusan pembaruan.

Pada CIC 16, MCC M0 tidak terdefinisi pada semua benih, dengan *recall* dan FPR nol. Selisih MCC biasa terhadap M0 karenanya tidak dapat dihitung. Dengan konvensi nol, kenaikan terhadap M0 sama dengan masing-masing MCC pada Tabel [13](#tabel-13). Median waktu pembaruan pertama untuk kedua metode dan kedua kuota adalah 1.250 aliran sejak awal. Jeda pemulihan menurut definisi dua blok tidak dapat ditentukan karena M0 tidak mempunyai MCC blok yang terdefinisi. Pembaruan pertama tidak selalu menandakan pemulihan.

Pada kuota 1%, M4 mencapai MCC 0,6300 dan M1 mencapai 0,6193 (Tabel [13](#tabel-13)). Selisih berpasangan sebesar 0,0107 memiliki interval 95% $[-0{,}0356,0{,}0570]$ dan $d_z=0{,}287$. M4 memberikan FPR lebih rendah, tetapi juga *recall* lebih rendah. MCC M4 berkisar dari $-0{,}0357$ sampai 0,8041. Pada kuota yang sama, M4 tidak menerima pembaruan di CIC 15 dan aliran campuran. Karena itu, pemulihan pada CIC 16 tidak dapat digeneralisasi ke seluruh domain atau dikaitkan secara khusus dengan CUSUM.

Untuk kedua kontras eksploratif, kami menghitung selisih per benih sebelum pembulatan. Interval menggunakan $\bar d\pm t_{0{,}975;4}s_d/\sqrt{5}$ dan ukuran efek $d_z=\bar d/s_d$ untuk simpangan baku selisih $s_d>0$. Interval individual tanpa koreksi multipel ini menggambarkan variasi antarbenih bersyarat pada rekaman yang sama. Satu benih dapat sangat memengaruhi hasil.

**Sensitivitas terhadap irisan fitur.**

Setelah mengganti 245 vektor CIC 16 yang cocok dengan hari sebelumnya, pada kuota 1% M1 mencapai MCC 0,6428 dan M4 0,6385. Selisih M4 dikurangi M1 menjadi $-0{,}0043$ dengan interval 95% $[-0{,}0117,0{,}0030]$. Pemulihan tetap terlihat, tetapi urutan rerata metode berbalik. Penggantian juga mengubah susunan jendela sehingga analisis ini tidak mengisolasi efek duplikasi saja.

### 6.4 Perbandingan pemantau pada perubahan terkendali
Kami melakukan eksperimen pemantauan terpisah tanpa memperbarui klasifikator. Semua metode menerima urutan yang sama berupa peringkat empiris skor Wasserstein pada distribusi acuan tambahan dari 18.000 contoh CIC 14. Peringkat berada pada rentang $[0,1]$. Sebelum pengujian, masing-masing pemantau menerima skor dari 12.000 contoh kalibrasi. Tiga kontrol kalibrasi tambahan masing-masing berisi 18.000 contoh CIC 14 yang terpisah dari data uji. Untuk setiap benih dan pemantau, kami memilih satu dari lima konfigurasi yang menghasilkan rerata jumlah sinyal paling dekat dengan satu per kontrol. Hasil uji tidak digunakan dalam pemilihan. Pencatatan sinyal menerapkan jarak minimal 1.250 aliran.

Pembanding mencakup ambang peringkat satu jendela, CUSUM peringkat dengan kenaikan sebesar peringkat dikurangi 0,6, ADWIN, Page--Hinkley satu sisi naik (PH), dan KSWIN. Tiga metode terakhir memakai River 0.27.0. Tabel [14](#tabel-14) mencantumkan nilai yang diuji. Jika jarak terhadap target sama, kami memilih nilai pertama dalam urutan tabel. Grid dan hasil kalibrasi tersedia dalam `out_p4/revision/tuning.csv`. Transformasi peringkat dan prosedur kalibrasi berbeda dari eksperimen utama sehingga jeda kedua eksperimen dilaporkan terpisah.

Kontrol menggunakan CIC 14 acak. Pergeseran mendadak mengganti CIC dengan UNSW setelah 6.000 aliran. Pergeseran bertahap menaikkan peluang mengambil contoh UNSW secara linier dari nol ke satu selama 6.000 aliran berikutnya. Pada skenario berulang, CIC muncul kembali setelah segmen UNSW. Skenario prevalensi mempertahankan sumber CIC dan mengubah proporsi serangan menjadi 50% setelah 6.000 aliran. Label hanya digunakan untuk membangun skenario prevalensi. Skenario lintas domain memakai urutan CIC, UNSW dan AWS sebagaimana simulasi awal.

<a id="tabel-14"></a>

**Tabel 14.** Parameter pembanding pada eksperimen pemantauan terpisah. Panjang jendela KSWIN dan periode awal dinyatakan dalam jumlah skor.

| Pemantau | Grid dalam urutan prioritas | Parameter tetap |
| --- | --- | --- |
| $W_1$ | 0,98 / 0,995 / 1 / 0,95 / 0,9 | Peringkat $\geq$ ambang |
| CUSUM | 2 / 3 / 5 / 1 / 0,5 | Pusat 0,6, reset setelah sinyal |
| ADWIN | $\delta$: 0,01 / 0,001 / 0,0001 / 0,05 / 0,2 | Pemeriksaan tiap skor, subjendela minimum 5, periode awal 10 |
| PH | 4 / 6 / 10 / 3 / 2 | Minimum 10, $\delta=0{,}02$, $\alpha=0{,}9999$, arah naik |
| KSWIN | $\alpha$: 0,01 / 0,005 / 0,001 / 0,05 / 0,1 | Jendela 30, sampel statistik 10, benih sesuai pengulangan |

<a id="tabel-15"></a>

**Tabel 15.** Pemantauan tanpa label. Sel transisi menunjukkan jumlah pengulangan dengan sinyal dalam 6.000 aliran setelah batas dari lima benih, diikuti median jeda dalam aliran untuk pengulangan yang terdeteksi. Kontrol menunjukkan rerata sinyal per 18.000 aliran.

| Skenario | $W_1$ | CUSUM | ADWIN | PH | KSWIN |
| --- | --- | --- | --- | --- | --- |
| Kontrol | 0,8 | 0,8 | 0,2 | 0,8 | 1,2 |
| Mendadak | 5/5, 250 | 5/5, 1250 | 1/5, 5750 | 4/5, 1625 | 4/5, 2125 |
| Bertahap | 5/5, 750 | 5/5, 1500 | 2/5, 5625 | 4/5, 1750 | 4/5, 2375 |
| Kembali ke CIC | 4/5, 500 | 3/5, 1500 | 0/5, -- | 0/5, -- | 5/5, 3500 |
| Prevalensi | 2/5, 750 | 5/5, 1500 | 0/5, -- | 4/5, 2000 | 5/5, 2250 |
| CIC ke UNSW | 5/5, 250 | 5/5, 1250 | 1/5, 5750 | 4/5, 1625 | 4/5, 2125 |
| UNSW ke AWS | 4/5, 500 | 5/5, 1250 | 4/5, 3250 | 1/5, 2750 | 1/5, 3000 |

Tabel [15](#tabel-15) menunjukkan bahwa jumlah sinyal kontrol masih berbeda meskipun target kalibrasi sama. Pada perubahan bertahap, ambang satu jendela dan CUSUM merespons kelima pengulangan, dengan median jeda 750 dan 1.500 aliran. Pada perubahan prevalensi, CUSUM merespons kelima pengulangan sedangkan ambang satu jendela hanya dua. Sinyal setelah batas dapat berasal dari perubahan sebelumnya yang menetap. Median yang dihitung hanya pada transisi terdeteksi harus dibaca bersama jumlah deteksi dan alarm kontrol. Perbandingan ini menilai respons pemantau terhadap ringkasan jarak yang sama, bukan kemampuan setiap metode pada seluruh vektor fitur asli.

## 7. Validasi pada dua hari yang disisihkan

### 7.1 Protokol dan batas independensi
Kami membekukan konfigurasi dan hash kode dalam `out_p4/validation/protocol.json` sebelum membaca hasil evaluasi CIC tanggal 21 dan 28 Februari 2018. Kedua berkas tidak dipakai untuk pengembangan metode Paper 4. Ini merupakan pemisahan waktu dalam satu lingkungan pengumpulan data. Tidak ada klaim independensi antarorganisasi atau praregistrasi eksternal.

Kami memakai model sumber, normalisasi, acuan, ambang awal dan parameter CUSUM yang sama seperti pada eksperimen awal. Setiap hari dimulai kembali dari model sumber. M0 mempertahankan model statis, M1 meminta label acak secara berkala dan M4 meminta label acak setelah sinyal CUSUM. Kedua metode adaptif memakai ambang dari skor penyesuaian, aturan alternatif untuk prediksi konstan, verifikasi terpisah 20 contoh, kuota 1% dan 5%, serta keterlambatan 250 aliran. Tidak ada pembalikan skor atau penyesuaian konfigurasi berdasarkan hasil kedua hari ini.

Pada setiap berkas baru, kami mengurutkan menurut estimasi waktu selesai yang tercatat, mempertahankan kemunculan pertama tiap vektor tanpa memakai nilai kelas untuk memilih duplikat, dan membuang vektor yang cocok dengan sumber sebelumnya. Dari 345.035 dan 293.686 vektor unik yang valid, masing-masing 33.340 dan 37.156 cocok dengan data sebelumnya. Dengan benih 310 kami mengambil 18.000 aliran tanpa pengembalian per hari dan mempertahankan urutan tersebut. Sampel uji memuat 8.421 dan 1.051 serangan. Ambiguitas jam dan pengambilan sampel membatasi interpretasi waktu. Biaya label dihitung untuk pembaruan selama pemutaran ulang, di luar label yang digunakan evaluator.

### 7.2 Kinerja, biaya dan sensitivitas MCC

<a id="tabel-16"></a>

**Tabel 16.** Validasi temporal. MCC memakai benih terdefinisi saja ($n$ dari lima). $\mathrm{MCC}_0$ memberi nol bila penyebut nol. Recall, FPR dan jumlah label adalah rerata lima benih. V/P adalah jumlah verifikasi valid dibagi pemeriksaan. A adalah jumlah pembaruan diterima. M0 sama untuk kedua kuota.

| Hari | Kuota | Model | MCC | $n$ | $\mathrm{MCC}_0$ | Recall | FPR | Label | V/P | A |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 21 | -- | M0 | -- | 0 | 0,0000 | 0,0000 | 0,0000 | 0 | -- | 0 |
| 21 | 1% | M1 | -- | 0 | 0,0000 | 0,0000 | 0,0000 | 160 | 0/20 | 0 |
| 21 | 1% | M4 | -- | 0 | 0,0000 | 0,0000 | 0,0000 | 160 | 0/20 | 0 |
| 21 | 5% | M1 | -- | 0 | 0,0000 | 0,0000 | 0,0000 | 880 | 2/110 | 0 |
| 21 | 5% | M4 | -- | 0 | 0,0000 | 0,0000 | 0,0000 | 552 | 1/69 | 0 |
| 28 | -- | M0 | 0,0061 | 3 | 0,0037 | 0,0017 | 0,0009 | 0 | -- | 0 |
| 28 | 1% | M1 | 0,0061 | 3 | 0,0037 | 0,0017 | 0,0009 | 160 | 2/20 | 0 |
| 28 | 1% | M4 | 0,0061 | 3 | 0,0037 | 0,0017 | 0,0009 | 160 | 6/20 | 0 |
| 28 | 5% | M1 | 0,0109 | 3 | 0,0065 | 0,0133 | 0,0102 | 880 | 31/110 | 1 |
| 28 | 5% | M4 | 0,0264 | 4 | 0,0212 | 0,0148 | 0,0040 | 456 | 15/57 | 2 |

Pada 21 Februari, semua metode selalu memprediksi normal. *Recall* dan FPR sama-sama nol. Dari 219 pemeriksaan M1 dan M4 lintas kuota dan benih, 206 terkendala sampel satu kelas, 10 menghasilkan MCC kandidat tidak terdefinisi dan tiga ditolak. Mengganti MCC tidak terdefinisi dengan nol tidak mengubah kesimpulan bahwa tidak ada serangan terdeteksi.

Pada 28 Februari dengan kuota 1%, tidak ada kandidat yang diterima. Pada kuota 5%, M4 memakai rata-rata 456 label dibandingkan 880 untuk M1. Dua pembaruan M4 terjadi pada satu benih. Biaya per pembaruan diterima sebesar 1.140 label untuk M4 dan 4.400 untuk M1 ketika semua benih diperhitungkan. Rerata MCC yang mengabaikan nilai tidak terdefinisi menggunakan jumlah benih berbeda (Tabel [16](#tabel-16)). Dengan konvensi nol pada seluruh lima pasangan, selisih M4 terhadap M1 sebesar 0,0146 dengan interval 95% $[-0{,}0365,0{,}0657]$. Selisih M4 terhadap M0 sebesar 0,0175 dengan interval $[-0{,}0310,0{,}0660]$. Pada kedua konvensi, perbaikan besar CIC 16 tidak terulang. FPR M4 meningkat dari 0,0009 pada model statis menjadi 0,0040 dan *recall* hanya mencapai 0,0148.

### 7.3 Diagnosis retrospektif orientasi skor
Mengikuti persoalan orientasi skor yang dibahas Jin dan Lee [[8](#ref-8)], kami menghitung ulang ROC-AUC dan MCC oracle untuk $p$ dan $1-p$. Kedua orientasi memakai kelas positif serangan yang sama. Dengan kontribusi setengah untuk skor seri, $\mathrm{AUC}(1-p)=1-\mathrm{AUC}(p)$. Identitas ini diperiksa per benih. MCC oracle dihitung ulang pada seluruh pemisah unik dengan kedua kelas prediksi terwakili. Karena pemisah konstan dikecualikan, nilai maksimum dapat negatif. Seluruh label segmen digunakan hanya untuk diagnosis ini.

<a id="tabel-17"></a>

**Tabel 17.** Rerata lima benih menurut orientasi skor. Dua kolom oracle menggunakan label uji sehingga tidak dapat dibandingkan sebagai kebijakan operasional dengan kuota label terbatas.

| Sampel | AUC $p$ | AUC $1-p$ | Oracle $p$ | Oracle $1-p$ |
| --- | --- | --- | --- | --- |
| CIC | 1,0000 | 0,0000 | 0,9995 | -0,2781 |
| UNSW | 0,4203 | 0,5797 | 0,0027 | 0,2900 |
| AWS | 0,2788 | 0,7212 | 0,0349 | 0,2056 |
| Kontrol | 0,9999 | 0,0001 | 0,9996 | -0,2748 |
| CIC 15 | 0,4548 | 0,5452 | 0,1236 | 0,1625 |
| CIC 16 | 0,7938 | 0,2062 | 0,7949 | 0,1817 |
| CIC 21 | 0,5225 | 0,4775 | 0,1265 | -0,0022 |
| CIC 28 | 0,4887 | 0,5113 | 0,0469 | 0,0621 |

Pada AWS, pembalikan meningkatkan AUC dari 0,2788 ke 0,7212, tetapi MCC oracle hanya mencapai 0,2056 (Tabel [17](#tabel-17)). Pada UNSW, MCC oracle meningkat dari 0,0027 ke 0,2900. Kedua hasil menunjukkan bahwa orientasi ikut menjelaskan kegagalan transfer. Pada CIC 16, pembalikan justru menurunkan potensi MCC. Pada kedua hari baru, AUC mendekati 0,5 dan kedua orientasi menghasilkan MCC oracle rendah. Tidak ada satu arah skor yang sesuai untuk semua domain. Pemilihan arah untuk operasi mendatang harus menggunakan label penyesuaian dan verifikasi terpisah.

## 8. Pembahasan dan keterbatasan

Perbedaan antara hasil pemantauan dan hasil klasifikasi terlihat paling jelas di segmen AWS. Pemantau merespons pergantian sumber dengan cepat, tetapi skor model tidak menghasilkan keputusan positif pada ambang aktif. Memilih sampel di sekitar ambang juga tidak menjamin tersedianya dua kelas. Pada M5, 389 dari 410 pemeriksaan berhenti sebelum dua nilai MCC yang valid dapat dibandingkan. Perbandingan lanjutan memperlihatkan bahwa memperbesar sampel verifikasi saja tidak mengatasi ketidakcocokan antara skala skor dan grid ambang.

Kedua berkas AWS berisi 17.753 aliran, termasuk 133 contoh normal. Setelah pembersihan dan penghapusan duplikat, hanya 29 dari 12.588 vektor AWS yang berlabel normal. Dalam keadaan ini, sampel acak berukuran 20 sangat mungkin berisi satu kelas. Proporsi tersebut berasal dari rekaman yang tersedia dan tidak dapat digeneralisasi ke prevalensi serangan pada lingkungan produksi.

Perpindahan domain mencampur perbedaan ekstraktor, karakteristik jaringan dan komposisi kelas. Penelitian ini belum mengendalikan prevalensi antarsumber, mengaudit label secara independen, atau memvalidasi operasi langsung AWS selama beberapa hari. Pengukuran keterlambatan menggunakan jumlah aliran dan tidak mengukur waktu kerja anotator. Eksperimen eksploratif sebelum validasi menggunakan rekaman yang sama dengan eksperimen awal sehingga perubahan metode setelah diagnosis berisiko menyesuaikan diri dengan sampel yang dianalisis. Belum ada kebijakan otomatis yang memilih di antara mempertahankan model, mengalibrasi ambang dan melatih ulang berdasarkan diagnosis tanpa label uji. Validasi dua hari tambahan membatasi risiko penyesuaian terhadap CIC 16, tetapi tidak membuktikan transfer antarorganisasi. Pengujian lanjutan perlu memakai jaringan lain dengan waktu yang dapat diverifikasi dan melaporkan cakupan kelas pada setiap tahap pembaruan.

## 9. Kesimpulan

Pemantau pergeseran dapat menemukan perubahan distribusi tanpa menghasilkan pembaruan yang bermanfaat. Pada simulasi campuran, pemilihan hibrida meningkatkan jumlah pemeriksaan valid dibanding pemilihan berdasarkan ketidakpastian, tetapi selisih MCC bergantung pada satu benih. Pada UNSW-NB15 dan AWS, bahkan penggunaan seluruh label uji untuk diagnosis ambang menghasilkan MCC maksimum yang rendah.

Pada CIC tanggal 16, ruang pencarian semula tidak menjangkau skor model. Kalibrasi dengan ambang dari sampel penyesuaian dan aturan alternatif untuk prediksi konstan memulihkan sebagian kemampuan deteksi dalam pemutaran ulang. Hasil ini tidak konsisten pada domain lain. Validasi dengan konfigurasi yang dibekukan menunjukkan bahwa seluruh metode gagal mendeteksi serangan pada 21 Februari. Pada 28 Februari, pemakaian label M4 lebih rendah pada kuota 5%, tetapi kenaikan MCC tidak konsisten antarbenih. Pemilihan waktu pembaruan saja belum cukup untuk mengatasi kegagalan pemeringkatan atau keterbatasan cakupan kelas.

## Daftar Pustaka

<a id="ref-1"></a>

**[1]** H. Y. Martono, I. Syarif, dan F. A. Saputra,
*Semantic Feature Mapping for Cross-Network Intrusion Detection: Validation on a Controlled Cloud Testbed*, naskah kerja, 2026.

<a id="ref-2"></a>

**[2]** S. Ben-David *et al.*, A theory of learning from different domains, *Machine Learning*, vol. 79, hlm. 151–175, 2010. <https://doi.org/10.1007/s10994-009-5152-4>.

<a id="ref-3"></a>

**[3]** J. Gama *et al.*, A survey on concept drift adaptation, *ACM Computing Surveys*, 2014. <https://doi.org/10.1145/2523813>.

<a id="ref-4"></a>

**[4]** E. S. Page, Continuous inspection schemes, *Biometrika*, vol. 41, hlm. 100–115, 1954. <https://doi.org/10.1093/biomet/41.1-2.100>.

<a id="ref-5"></a>

**[5]** I. Žliobaitė *et al.*, Active learning with drifting streaming data, *IEEE Transactions on Neural Networks and Learning Systems*, 2014. <https://doi.org/10.1109/TNNLS.2012.2236570>.

<a id="ref-6"></a>

**[6]** M. Cantone, C. Marrocco, dan A. Bria, Machine learning in network intrusion detection: A cross-dataset generalization study, *IEEE Access*, 2024. <https://doi.org/10.1109/ACCESS.2024.3472907>.

<a id="ref-7"></a>

**[7]** R. Elangovan dkk., Cross-dataset temporal and semantic generalization of intrusion detection models for the future internet, *Future Internet*, 2026. <https://doi.org/10.3390/fi18040194>.

<a id="ref-8"></a>

**[8]** H. Jin dan H. Lee, Benchmark-shift-aware intrusion detection for evolving network traffic: Cross-dataset generalization, calibrated alerting, and score-orientation diagnostics, *Electronics*, 2026. <https://doi.org/10.3390/electronics15173761>.

<a id="ref-9"></a>

**[9]** S. Jeon dan A. Kim, A label-efficient adaptive retraining framework for network intrusion detection under streaming arrival bias, *Electronics*, 2026. <https://doi.org/10.3390/electronics15173812>.

<a id="ref-10"></a>

**[10]** Y. Mirsky dkk., Kitsune: An ensemble of autoencoders for online network intrusion detection, *NDSS*, 2018. <https://doi.org/10.14722/ndss.2018.23204>.

<a id="ref-11"></a>

**[11]** S. Yang dkk., Self-supervised adaptation method to concept drift for network intrusion detection, *IEEE Transactions on Dependable and Secure Computing*, 2025. <https://doi.org/10.1109/TDSC.2025.3599321>.

<a id="ref-12"></a>

**[12]** C. Nixon dkk., SALAD: A split active learning based unsupervised network data stream anomaly detection method using autoencoders, *Expert Systems with Applications*, 2024. <https://doi.org/10.1016/j.eswa.2024.123439>.

<a id="ref-13"></a>

**[13]** P. A. D. Nguyen dkk., CD-AHAL: A concept drift-aware hybrid active learning framework for network intrusion detection, *Journal of Computer Science and Cybernetics*, 2026. <https://doi.org/10.15625/1813-9663/24229>.

<a id="ref-14"></a>

**[14]** N. Fathima A H dkk., Adaptive memory replay for network intrusion detection: Tackling data drift and catastrophic forgetting, *Computer Networks*, 2025. <https://doi.org/10.1016/j.comnet.2025.111712>.

<a id="ref-15"></a>

**[15]** O. Delgado dkk., Continual learning for adaptive IoT network intrusion detection via domain-incremental learning methods, *Applied Soft Computing*, 2026. <https://doi.org/10.1016/j.asoc.2026.116022>.

<a id="ref-16"></a>

**[16]** A. Bifet dan R. Gavaldà, Learning from time-changing data with adaptive windowing, *SDM*, 2007. <https://doi.org/10.1137/1.9781611972771.42>.

<a id="ref-17"></a>

**[17]** C. Raab, M. Heusinger, dan F.-M. Schleif, Reactive soft prototype computing for concept drift streams, *Neurocomputing*, 2020. <https://doi.org/10.1016/j.neucom.2019.11.111>.

<a id="ref-18"></a>

**[18]** F. Hinder dkk., One or two things we know about concept drift—a survey on monitoring in evolving environments. Part A: detecting concept drift, *Frontiers in Artificial Intelligence*, 2024. <https://doi.org/10.3389/frai.2024.1330257>.

<a id="ref-19"></a>

**[19]** D. Lukats dkk., A benchmark and survey of fully unsupervised concept drift detectors on real-world data streams, *International Journal of Data Science and Analytics*, 2025. <https://doi.org/10.1007/s41060-024-00620-y>.

<a id="ref-20"></a>

**[20]** A. Gretton dkk., A kernel two-sample test, *Journal of Machine Learning Research*, 2012. <https://jmlr.org/papers/v13/gretton12a.html>.

<a id="ref-21"></a>

**[21]** A. Bifet dkk., MOA: Massive online analysis, a framework for stream classification and clustering, *PMLR 11*, 2010. <https://proceedings.mlr.press/v11/bifet10a.html>.

<a id="ref-22"></a>

**[22]** M. Grzenda, H. M. Gomes, dan A. Bifet, Delayed labelling evaluation for data streams, *Data Mining and Knowledge Discovery*, 2020. <https://doi.org/10.1007/s10618-019-00654-y>.

<a id="ref-23"></a>

**[23]** T. Pham dkk., Stream-based active learning for sliding windows under the influence of verification latency, *Machine Learning*, 2022. <https://doi.org/10.1007/s10994-021-06099-z>.

<a id="ref-24"></a>

**[24]** B. Settles, Active learning literature survey, *University of Wisconsin--Madison*, 2009. <https://minds.wisc.edu/items/37538f44-36ae-413e-8967-e6c831e17a8e>.

<a id="ref-25"></a>

**[25]** J. T. Ash dkk., Deep batch active learning by diverse, uncertain gradient lower bounds, *ICLR*, 2020. <https://openreview.net/pdf/333298af887073a9582b3fb8f532a53ce4bcf078.pdf>.

<a id="ref-26"></a>

**[26]** J. Davis dan M. Goadrich, The relationship between precision-recall and ROC curves, *ICML*, 2006. <https://doi.org/10.1145/1143844.1143874>.

<a id="ref-27"></a>

**[27]** T. Saito dan M. Rehmsmeier, The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets, *PLoS ONE*, 2015. <https://doi.org/10.1371/journal.pone.0118432>.

<a id="ref-28"></a>

**[28]** D. Chicco dan G. Jurman, The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation, *BMC Genomics*, 2020. <https://doi.org/10.1186/s12864-019-6413-7>.

<a id="ref-29"></a>

**[29]** S. Boughorbel dkk., Optimal classifier for imbalanced data using Matthews Correlation Coefficient metric, *PLoS ONE*, 2017. <https://doi.org/10.1371/journal.pone.0177678>.

<a id="ref-30"></a>

**[30]** J. Hernández-Orallo, P. Flach, dan C. Ferri, A unified view of performance metrics: Translating threshold choice into expected classification loss, *JMLR*, 2012. <https://jmlr.org/papers/v13/hernandez-orallo12a.html>.

<a id="ref-31"></a>

**[31]** N. Moustafa dan J. Slay, UNSW-NB15: A comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set), *MilCIS*, 2015. <https://doi.org/10.1109/MilCIS.2015.7348942>.

<a id="ref-32"></a>

**[32]** I. Sharafaldin, A. H. Lashkari, dan A. A. Ghorbani, Toward generating a new intrusion detection dataset and intrusion traffic characterization, *ICISSP*, 2018. <https://doi.org/10.5220/0006639801080116>.

<a id="ref-33"></a>

**[33]** T. Chen dan C. Guestrin, XGBoost: A scalable tree boosting system, *KDD*, 2016. <https://doi.org/10.1145/2939672.2939785>.
