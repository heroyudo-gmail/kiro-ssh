# Federated Continual Learning for Network Intrusion Detection: Disentangling the Effects of Replay, Calibration, and Personalization

**Judul bahasa Indonesia**

Pembelajaran Federatif Berkelanjutan untuk Deteksi Intrusi Jaringan: Memisahkan Pengaruh Pemutaran Ulang Data, Kalibrasi, dan Personalisasi

**Penulis:** Hero Yudo Martono, Iwan Syarif, Ferry Astika Saputra (Politeknik Elektronika Negeri Surabaya).

---

## Abstrak

Peningkatan kinerja detektor intrusi setelah pembaruan model dapat berasal dari perubahan bobot maupun ambang keputusan. Kami mengevaluasi replay, kalibrasi dan personalisasi pada empat domain jaringan dengan tiga subklien dan lima seed. FCL-PerCal menggabungkan replay berstrata, regularisasi selektif lapisan atas, pencampuran parameter masukan dan kalibrasi per fase. Dalam ablasi dengan replay bersama, penghapusan replay menurunkan rata-rata Matthews correlation coefficient (MCC) akhir dari 0.7716 menjadi 0.4425. Kalibrasi saja meningkatkan MCC FedReplay dari 0.7374 menjadi 0.7639. Pada replay lokal dengan partisi acak, selisih rata-rata MCC FCL-PerCal terhadap FedReplay terkalibrasi berkisar antara −0.0048 dan −0.0019 pada tiga urutan domain. Ketiga interval kepercayaan 95% mencakup nol. Pada urutan awal, adaptasi Re-Fed terkalibrasi untuk MLP mencapai MCC 0.9100 pada domain terakhir, tetapi hanya 0.1253 pada tiga domain lama, dibandingkan 0.8927 dan 0.7139 untuk FCL-PerCal. Temuan ini menunjukkan pentingnya menilai retensi secara terpisah dari adaptasi dan menyetarakan kalibrasi sebelum menyimpulkan manfaat tambahan personalisasi.

**Kata kunci:** federated continual learning, deteksi intrusi jaringan, catastrophic forgetting, pergeseran domain, kalibrasi ambang.

---

## 1. Introduction

Organisasi yang memperbarui detektor intrusi perlu mengetahui apakah peningkatan pada lalu lintas terbaru disertai penurunan pada pola yang pernah dipelajari. Pembelajaran federatif (FL) menyediakan kerangka untuk melatih sistem deteksi intrusi jaringan (NIDS) secara kolaboratif [1–4]. Dalam pembelajaran berurutan, skor akhir yang tinggi dapat menyembunyikan kegagalan pada satu domain. Sebaliknya, model yang sejak awal berkinerja rendah dapat menunjukkan sedikit penurunan. Kedua situasi ini memerlukan ukuran kinerja akhir dan perubahan kinerja yang terpisah.

Dalam pembelajaran federatif, setiap peserta dapat menyimpan data di organisasinya sendiri [6]. Lokasi penyimpanan contoh lama dan akses ke label validasi menentukan apakah strategi pembelajaran berkelanjutan dapat diterapkan dalam kondisi tersebut. Penelitian ini membandingkan dua skenario simulasi, yaitu akses bersama ke sampel historis dan replay yang dibatasi pada data milik setiap subklien. Pembanding terpusat digunakan untuk menilai perubahan kinerja ketika pembaruan lokal dan agregasi diganti dengan pelatihan gabungan.

Dua sasaran pembaruan detektor dapat saling bersaing. Penyesuaian bobot terhadap lalu lintas terbaru dapat menurunkan akurasi pada domain lama. Sebaliknya, mempertahankan parameter lama secara ketat dapat membatasi adaptasi. Untuk membedakan kedua efek ini, kami melaporkan kinerja domain baru dan lama secara terpisah, serta perubahan skor domain lama sejak masing-masing pertama kali dipelajari.

Kami menyusun empat dataset lintas tahun sebagai empat domain berurutan. Empat pertanyaan penelitian memandu eksperimen awal. Eksperimen lanjutan menguji kembali RQ2 dan RQ3 dengan kontrol kalibrasi, penyimpanan dan anggaran label yang lebih ketat, termasuk pengujian strategi pemilihan sampel dan dua urutan alternatif.
1. **RQ1.** Seberapa besar perubahan MCC pada fase lama ketika model diperbarui tanpa replay, regularisasi antar fase atau distilasi?
2. **RQ2.** Bagaimana replay, kalibrasi, regularisasi dan pencampuran lapisan memengaruhi kinerja akhir dan BWT? Apakah keunggulan FCL-PerCal bertahan ketika FedReplay juga dikalibrasi? Apakah hasilnya bertahan ketika aturan pemilihan sampel atau urutan domain berubah?
3. **RQ3.** Bagaimana kinerja domain baru dan retensi domain lama ketika label untuk pelatihan dan validasi domain baru dibatasi bersama?
4. **RQ4.** Bagaimana ukuran buffer berkaitan dengan kinerja, waktu komputasi dan kebutuhan penyimpanan, serta berapa volume dan waktu transport parameter melalui S3?


**Kontribusi ilmiah.** Penelitian ini menggunakan FCL-PerCal sebagai kerangka untuk menilai komponen yang menentukan kinerja detektor ketika domain berganti.

1. **Pemisahan efek ambang dan bobot.** Kami mengevaluasi dua pasang model dengan bobot identik sebelum dan sesudah kalibrasi. Ablasi tambahan mengukur perubahan kinerja ketika replay, EWC selektif atau pencampuran lapisan masukan dikeluarkan satu per satu.
2. **Pengukuran retensi sepanjang urutan.** Matriks MCC per tahap dan domain memperlihatkan penurunan sementara serta pemulihan yang tidak terlihat pada skor akhir. Kami membandingkannya dengan BWT untuk membedakan kinerja akhir dari perubahan sejak suatu domain pertama kali dipelajari. Kami memeriksa sensitivitas hasil dengan memindahkan UNSW-NB15 ke posisi kedua dan ketiga sambil mempertahankan domain terakhir.
3. **Evaluasi lintas subklien.** Kami menguji replay lokal pada partisi acak dan non-IID dengan identitas subklien sintetis yang persisten. Dua metrik minimum membedakan kerentanan pada domain tertentu dari ketimpangan kinerja antarklien.
4. **Kontrol anggaran label.** Kami membandingkan pelatihan terpusat dan federatif dengan sampel latih serta validasi yang sama. Analisis ini mengukur dampak keterbatasan label domain baru terhadap adaptasi dan retensi pada tiga domain sebelumnya.
---

## 2. Related Work

*Evolusi FL-NIDS dan celah evaluasi pada data tidak seimbang.* Federated learning (FL) telah menjadi paradigma utama untuk melatih sistem deteksi intrusi secara kolaboratif tanpa mengekspor lalu lintas mentah dari jaringan lokal [1–4]. Sejak diperkenalkannya `FedAvg` [30], berbagai varian optimasi diusulkan untuk meningkatkan akurasi dan efisiensi komunikasi pada jaringan nirkabel, *industrial IoT*, serta deteksi DDoS [7–10], [28], [29]. Meskipun demikian, sebagian besar studi tersebut berasumsi bahwa distribusi trafik bersifat statis (*one-shot training*) dan melaporkan metrik akurasi atau F1 gabungan. Pada trafik intrusi yang sangat timpang (*imbalanced*), akurasi dapat menyesatkan dan menutupi kegagalan pada kelas serangan minoritas.

*Penanganan heterogenitas statis, personalisasi, dan serangan langka.* Ketika FL diterapkan lintas-dataset, perbedaan rasio kelas, skala fitur, dan ekstraktor aliran menyebabkan degradasi tajam pada model global [5]. Untuk menstabilkan satu model bersama di bawah data non-IID, literatur mengusulkan koreksi *client drift* dan optimasi heterogen seperti `FedProx` [31], `SCAFFOLD` [32], `FedNova` [33], dan `FedAdam` [34], di samping klasterisasi klien [12], penyelarasan graf serta perilaku [6], [13], dan desain hierarkis [14]. Di jalur personalisasi, `FedPer` [35] memisahkan parameter lokal dan bersama, sedangkan `Sentinel` [11] memakai distilasi pengetahuan dinamis. Untuk ancaman baru dengan sampel minim, pendekatan *federated meta-learning* dan *few-shot* [25–27] mempercepat adaptasi, sementara studi *adversarial* [15–24] berfokus pada ketahanan terhadap manipulasi *evasion*.

*Continual Learning dan Federated Continual Learning (FCL).* Pada pembelajaran terpusat, masalah *forgetting* ditangani melalui tiga strategi utama: regularisasi bobot penting seperti *Elastic Weight Consolidation* (`EWC`) [36], distilasi keluaran model lama pada *Learning without Forgetting* (`LwF`) [37], serta pencampuran ulang sampel historis melalui *Experience Replay* [38]. Dalam konteks terdistribusi, `FedWeIT` [39] mendekomposisi parameter spesifik-tugas dari pengetahuan bersama antar-klien, sedangkan `CFeD` [40] memanfaatkan *knowledge distillation* untuk menjaga retensi antar-tugas.

**Replay dan personalisasi dalam FCL.** Re-Fed [41] memilih contoh historis untuk disimpan tiap klien berdasarkan kepentingan lokal dan global. Kami membandingkan seleksi berbasis gradien yang diadaptasi dari Re-Fed dengan replay berstrata pada kapasitas lokal yang sama. Yu dkk. [42] membahas integrasi pengetahuan antartugas dan antarklien untuk personalisasi. Kami menilai variasi antarklien pada akhir urutan serta perubahan kinerja setiap domain selama pembaruan.

**Pembelajaran berkelanjutan untuk NIDS.** Fathima dkk. [43] mengembangkan *Task-Aware Memory Replay* untuk memilih sampel yang relevan dengan tugas. Delgado dkk. [44] mengevaluasi NIDS dalam sembilan tahap pengenalan tipe serangan dengan pengujian kumulatif. Pada rancangan kami, empat dataset berganti secara berurutan sementara tugas klasifikasi tetap biner. Pergantian sumber data, ekstraktor dan komposisi trafik membedakan adaptasi lintas domain dari identifikasi famili serangan baru.

**Kontribusi dan batas pembandingan.** FCL-PerCal menggabungkan replay berstrata, EWC selektif pada lapisan atas, pencampuran lapisan masukan dan kalibrasi per fase. Kami menguji kinerja kombinasi ini pada domain terlemah serta membedakan skor akhir dari BWT. Kontrol FedReplay dengan dan tanpa kalibrasi memakai bobot identik. Dengan demikian, pengaruh perubahan aturan keputusan dapat diukur tanpa melatih model baru untuk setiap ambang. FedWeIT, CFeD dan studi [42–44] menjadi acuan konseptual. Perbedaan protokol tidak mendukung klaim peringkat numerik terhadap metode tersebut.

---

## 3. Dataset and Evaluation Metrics

### 3.1 Simulasi pergeseran domain dan pembagian subklien

Kami menyusun empat dataset publik menurut tahun sebagai urutan domain tetap. Satu fase mewakili satu dataset, sedangkan subklien merupakan partisi dalam fase tersebut. Urutan ini menyimulasikan pergeseran domain lintas jaringan. Tahun pengumpulan, karakteristik jaringan, komposisi kelas dan ekstraktor berubah bersama sehingga efek waktu pada satu jaringan tidak dapat diisolasi. F76P menggunakan 77 masukan yang terdiri atas sembilan fitur selaras, 67 posisi khusus CIC yang diisi nol untuk UNSW, dan satu indikator sumber.

*Tabel 1. Urutan domain dalam simulasi pembelajaran berkelanjutan.*

| Phase | Node / Year | Dataset | Extractor | Features (Raw $\to$ Used) | Role in Continual Learning |
|---|---|---|---|---|---|
| $T_1$ | **15** (2015) | UNSW-NB15 | Argus/Bro | 42 $\to$ 9 | Fase awal (general intrusion, skala berbeda) |
| $T_2$ | **2017** | CIC-IDS2017 | CICFlowMeter | 76 $\to$ 76 | Evolusi ekstraktor & serangan web/brute-force |
| $T_3$ | **2018** | CSE-CIC-IDS2018 | CICFlowMeter | 76 $\to$ 76 | Pergeseran skala & distribusi trafik baru |
| $T_4$ | **2019** | CIC-DDoS2019 (`01-12` $\to$ `03-11`) | CICFlowMeter | 76 $\to$ 76 | Domain adaptasi terakhir, lalu lintas DDoS |

### 3.2 Protokol evaluasi MCC lintas fase

Berdasarkan rumus baku MCC dari *confusion matrix* $\mathbf{C} = (\text{TP}, \text{TN}, \text{FP}, \text{FN})$:

$$\text{MCC}(\mathbf{C}) = \frac{\text{TP}\cdot\text{TN} - \text{FP}\cdot\text{FN}}{\sqrt{(\text{TP}+\text{FP})(\text{TP}+\text{FN})(\text{TN}+\text{FP})(\text{TN}+\text{FN})}}$$

Jika $M_{i,j}$ menyatakan MCC pada data uji fase $j$ setelah model selesai dilatih pada fase $i$ ($i, j \in \{1,\dots,T\}$), kami melaporkan:
1. **Average MCC ($\bar{M}_T$):** $\frac{1}{T}\sum_{j=1}^{T} M_{T,j}$ — performa rata-rata pada seluruh fase setelah fase terakhir $T$.
2. **Worst-Phase MCC** $=\min_{j\le T} M_{T,j}$. Nilai ini mengukur fase terlemah, bukan minimum di antara subklien.
3. **Backward Transfer (BWT)** $=\frac{1}{T-1}\sum_{j=1}^{T-1}(M_{T,j}-M_{j,j})$. Nilai negatif menunjukkan penurunan rata-rata dibandingkan saat setiap fase pertama kali selesai dipelajari. BWT mendekati nol dapat terjadi meskipun MCC awal rendah.
4. **MCC pra-adaptasi** $=\frac{1}{T-1}\sum_{j=2}^{T}\mathrm{MCC}(f_{j-1},D_j^{test};\tau=0.5)$. Model akhir fase sebelumnya diuji pada domain berikutnya sebelum pembaruan bobot. Kolom keluaran bernama `fwt_mcc` menyimpan skor langsung tanpa pengurangan skor model acuan. Karena itu, skor ini tidak mengukur peningkatan relatif terhadap inisialisasi acak.

MCC ditetapkan nol ketika penyebutnya nol. Semua ringkasan lintas fase dihitung per seed sebelum dirata-ratakan. Untuk metode dengan kalibrasi ulang, BWT mencakup perubahan bobot sekaligus perubahan ambang. Pada RQ3, MCC domain baru dihitung pada seluruh set uji fase keempat setelah adaptasi, sedangkan retensi adalah rata-rata MCC akhir pada tiga fase sebelumnya.

---

## 4. Metodologi dan rancangan pembandingan

Seluruh strategi memakai arsitektur *Multilayer Perceptron* (MLP) yang identik, yaitu $77 \to 128 \to 64 \to 1$ pada skema `F76P`, dengan aktivasi ReLU pada lapisan tersembunyi dan sigmoid pada keluaran. Secara fungsional, bobot model terbagi menjadi tiga bagian: lapisan pertama ($W_1$) sebagai proyeksi penerjemah fitur masukan, lapisan tengah ($W_2$) sebagai pengekstrak representasi pola serangan, dan lapisan keluaran ($W_3$) yang menghasilkan probabilitas serangan pada rentang $[0,1]$. Fitur ditransformasi dengan $\operatorname{sign}(x)\log(1+|x|)$ lalu distandardisasi menggunakan statistik latih pada tingkat fase atau subklien sesuai protokol.

**Protokol awal (p8_01–03).** Pada setiap fase kami membatasi partisi awal hingga 30.000 aliran latih dan 50.000 aliran uji. Hash baris fitur dipakai untuk menyisakan satu contoh setiap baris unik dan menghapus dari pengujian baris yang juga ada di data latih fase tersebut. Sebanyak 10% data latih bersih disisihkan secara berstrata untuk validasi (seed 0). Rata-rata dan simpangan baku dihitung pada partisi latih sebelum subsampling atau pembagian subklien. Evaluasi pra-adaptasi karenanya memiliki akses ke distribusi fitur domain tujuan tanpa memakai label untuk normalisasi.

Setiap fase menggunakan permutasi acak data latih yang dibagi menjadi tiga bagian hampir sama besar. Masing-masing subklien menjalankan satu epoch lokal per ronde selama 15 ronde. Bobot akhir diteruskan ke fase berikutnya, tetapi indeks subklien tidak mewakili organisasi yang sama dari tahun ke tahun. Setelah setiap fase, kami mengevaluasi seluruh fase yang telah dipelajari. Untuk FedPer, FedPer-Cal dan FCL-PerCal, model acuan adalah model subklien pertama (indeks 0). Metode lain menggunakan model global. Hasil personalisasi karena itu belum merangkum variasi kinerja ketiga subklien.

**Unit evaluasi dan aturan inferensi awal.** Semua aliran uji suatu fase diproses oleh model acuan yang sama, termasuk aliran yang berasal dari domain terdahulu. Nomor fase menentukan normalisasi dan, pada metode terkalibrasi, ambang keputusan. Indeks 0 menentukan model personal yang digunakan, tanpa pemilihan berdasarkan skor uji. Oleh sebab itu, Average MCC merata-ratakan empat domain dan Worst-Phase MCC mengambil minimum domain. Keduanya tidak mengukur rata-rata, minimum atau variasi di antara tiga model subklien.

**Akses historis.** Pada protokol awal, semua subklien dapat memakai sampel lama yang sama. Protokol lanjutan di Bagian 4.4 membatasi akses tersebut dan memperluas evaluasi ke seluruh subklien.

### 4.1 Non-Continual FL Baselines (FL Statis)
Keempat pembanding berikut memperbarui bobot secara berurutan tanpa replay, EWC atau distilasi.
1. **FedAvg [30]:** pada setiap ronde, server merata-ratakan seluruh bobot $(W_1, W_2, W_3)$ dari ketiga sub-klien secara tertimbang menurut jumlah sampel latih ($n_k / N$).
2. **FedAvg-Sqrt.** Setiap ronde menggunakan model global dan validasi fase yang sama untuk semua subklien. Jika $c$ adalah faktor positif yang sama dari skor validasi tersebut, maka bobot setelah normalisasi adalah $w_k=c\sqrt{n_k}/\sum_i c\sqrt{n_i}=\sqrt{n_k}/\sum_i\sqrt{n_i}$. Karena partisi hampir sama besar, bobot juga hampir seragam. Nama lama `WCA-FedAvg` dipertahankan hanya sebagai pengenal keluaran asli. Hasil ini tidak menguji pembobotan menurut MCC validasi masing-masing subklien.
3. **FedPer (varian lapisan masukan dari [35]):** menyimpan lapisan pertama ($W_1$) secara lokal di tiap klien dan hanya merata-ratakan lapisan atas ($W_2, W_3$) di server.
4. **FedPer-Cal:** mengembangkan FedPer melalui pencampuran lunak lapisan pertama ($W_1^{(k)} \leftarrow \alpha W_1^{(k)} + (1-\alpha) W_1^{\text{global}}$ dengan $\alpha = 0.7$) dan kalibrasi ambang batas keputusan berbasis MCC validasi lokal. Validasi fase lama tetap diakses untuk kalibrasi ulang.

### 4.2 Standard Continual FL Baselines
Kelompok ini mengadaptasi tiga mekanisme klasik *continual learning* ke dalam siklus pelatihan FL:
5. **FedEWC [36].** Kami menggunakan pendekatan diagonal berbasis kuadrat gradien per minibatch pada maksimal 2.000 sampel pertama setiap fase. Untuk parameter $\theta_i$, tambahan gradien adalah $\lambda\sum_{j<t} F_i^{(j)}(\theta_i-\theta_i^{(j)})$, dengan $\lambda=5$. Bobot acuan dan estimasi kepentingan parameter disimpan untuk setiap fase terdahulu.
6. **FedReplay [38].** Simulasi mengambil sampel berstrata dari partisi latih lengkap setiap fase. Pada fase berikutnya, setiap subklien menambahkan kumpulan historis yang sama ke partisi aktifnya. Anggaran standar sebesar 500 sampel per fase berlaku untuk satu kumpulan bersama.
7. **FedLwF (*Learning without Forgetting*) [37]:** menyimpan salinan beku model akhir fase sebelumnya ($\theta^{(t-1)}$), lalu menambahkan suku distilasi pengetahuan pada gradien fase baru dengan mencampur label asli $y$ dan prediksi lunak model lama $\hat{y}_{\text{old}}$ melalui bobot $\lambda_{\text{LwF}} = 0.5$, yakni $y_{\text{eff}} = (y + \lambda_{\text{LwF}}\hat{y}_{\text{old}})/(1 + \lambda_{\text{LwF}})$.

### 4.3 FCL-PerCal sebagai kerangka ablasi
8. **FCL-PerCal.** Strategi ini menggabungkan empat mekanisme berikut.
   - **Langkah 1 — Replay.** Sampel historis dipilih secara proporsional menurut kelas dengan prosedur yang sama seperti FedReplay. Dalam protokol bersama, setiap subklien mengakses sekitar 1.500 contoh lama saat memasuki fase keempat. Pada protokol lokal, jumlah ini dibagi di antara tiga pemilik data (Bagian 4.4).
   - **Langkah 2 — EWC selektif.** Pada akhir fase, kami menghitung kepentingan parameter seperti pada FedEWC dan menolkan nilai untuk bobot serta bias lapisan pertama. Penalti perubahan parameter hanya berlaku pada $W_2$ dan $W_3$.
   - **Langkah 3 — *Plastic Input Projection via Soft-Mixing*:** karena bebas dari penalti EWC, lapisan pertama ($W_1$) tetap plastis untuk menyerap pergeseran fitur dan skala fase baru. Di setiap ronde komunikasi, bobot $W_1$ tiap klien dicampur lunak dengan rata-rata global:
     $$W_1^{(k)} \leftarrow \alpha\, W_1^{(k)} + (1 - \alpha)\, W_1^{\text{global}}, \quad \alpha = 0.7$$
     sedangkan $(W_2, W_3)$ diagregasi penuh di server.
   - **Langkah 4 — Kalibrasi ambang keputusan.** Setelah fase $t$ selesai, setiap model acuan menghitung ulang probabilitas serangan pada set validasi berlabel dari setiap domain $j\leq t$. Untuk subklien $k$, skor $p$ menghasilkan prediksi serangan jika $p\geq\tau$. Ambang dipilih dengan memaksimalkan MCC validasi pada 33 titik berjarak 0.025.

$$
\mathcal{G}=\{0.1+0.025r\mid r=0,\ldots,32\},\qquad
\tau_{t,j,k}^{*}\in\underset{\tau\in\mathcal{G}}{\arg\max}\;
\mathrm{MCC}\left(y^{\mathrm{val}}_{j,k},\mathbf{1}[p^{\mathrm{val}}_{t,j,k}\geq\tau]\right).
$$

Pencarian berjalan dari 0.1 ke 0.9. Nilai awal ambang adalah 0.5 dan skor awal −1. Ambang diperbarui hanya jika MCC meningkat secara ketat sehingga nilai pertama yang mencapai maksimum dipertahankan. Pada eksperimen lanjutan, validasi satu kelas langsung memakai 0.5. Metode tanpa kalibrasi selalu memakai 0.5. Data uji tidak digunakan untuk memilih ambang. Kalibrasi tidak mengubah bobot atau pembaruan ronde berikutnya. Pada inferensi, identitas domain menentukan statistik normalisasi dan ambang yang digunakan.

**Algoritma 1. FCL-PerCal untuk eksperimen lanjutan.** Pada replay bersama, ketiga model menggunakan data validasi yang sama untuk setiap domain. Pada replay lokal, masing-masing memakai validasi miliknya.

```text
Masukan: 4 fase, 3 subklien, 15 ronde per fase, α = 0.7, λ = 5
Inisialisasi semua model dari bobot yang sama, buffer dan riwayat EWC kosong
Untuk t = 1, ..., 4:
    Untuk setiap subklien k:
        Gabungkan data latih aktif dengan replay yang dapat diakses k
        Catat n_k sebagai jumlah contoh gabungan
    Ulangi 15 ronde:
        Untuk setiap k:
            Latih satu epoch dengan Adam dan penalti EWC dari fase terdahulu
            Terapkan penalti hanya pada lapisan 2 dan 3
        Hitung rata-rata parameter lokal dengan bobot n_k / jumlah n_k
        Untuk setiap k:
            Campur lapisan 1: α × lokal + (1 − α) × rata-rata
            Gunakan rata-rata pada lapisan 2 dan 3
    Untuk setiap k dan setiap domain j = 1, ..., t:
        Pilih ambang pada validasi j sesuai Langkah 4
        Hitung dan simpan MCC uji M[t,j,k] menggunakan ambang terpilih
    Jika t < 4:
        Pada mode bersama, gunakan data latih fase t dan model indeks 0
        Pada mode lokal, gunakan data latih dan model setiap pemilik
        Hitung estimasi Fisher, nolkan entri lapisan 1
        Simpan Fisher dan salinan bobot acuan untuk penalti fase berikutnya
        Tambahkan sampel berstrata fase t ke buffer bersama atau lokal
Keluaran: model akhir, ambang per domain dan subklien, serta matriks MCC
```

*Tabel 1a. Strategi pada protokol awal. Kalibrasi berarti pemilihan ulang ambang per fase. FedAvg-Sqrt dan FedAvg berbeda pada aturan agregasi.*

| Strategi | Replay bersama | EWC | Lapisan masukan | Kalibrasi |
|---|---|---|---|---|
| FedAvg | Tidak | Tidak | Global | Tidak |
| FedAvg-Sqrt | Tidak | Tidak | Global | Tidak |
| FedPer | Tidak | Tidak | Lokal | Tidak |
| FedPer-Cal | Tidak | Tidak | Campuran | Ya |
| FedEWC | Tidak | Semua lapisan | Global | Tidak |
| FedReplay | Ya | Tidak | Global | Tidak |
| FedLwF | Tidak | Tidak, memakai distilasi | Global | Tidak |
| FCL-PerCal | Ya | Lapisan atas | Campuran | Ya |

Pada eksperimen awal, perbandingan FCL-PerCal terhadap FedReplay mengubah tiga komponen sekaligus. Eksperimen lanjutan menambahkan kontrol untuk membedakan kontribusi masing-masing komponen.

### 4.4 Protokol eksperimen lanjutan

**Ablasi dengan replay bersama (p8_04).** Ketiga subklien memakai partisi latih acak dan mengakses 500 sampel bersama per fase lama. Pada setiap tahap, ketiga model personal diuji pada set uji domain yang sama. Model global menghasilkan satu prediksi per sampel. Replikasi nilainya pada tiga indeks memudahkan penghitungan dan tidak menambah jumlah ulangan independen. Fisher bersama dihitung dari model indeks 0 dan data latih fase tersebut. Protokol ini menggunakan aliran bilangan acak terpisah untuk pembagian data, replay dan urutan minibatch.

FCL-B0 menghapus replay tetapi mempertahankan EWC selektif, pencampuran dan kalibrasi. FCL-noEWC menghapus penalti Fisher. FCL-noMix mengganti pencampuran lapisan pertama dengan agregasi global penuh. FCL-noCal mengevaluasi bobot FCL-PerCal pada ambang 0.5. Dengan cara serupa, FedReplay+Cal menggunakan bobot FedReplay dengan ambang yang dioptimalkan ulang pada validasi setiap domain. Perbandingan berpasangan ini mengisolasi perubahan aturan keputusan. Ablasi satu komponen pada satu waktu belum mengukur seluruh interaksi antarkomponen.

**Replay lokal (p8_05).** Setiap subklien menyimpan 167, 167 atau 166 sampel dari partisi miliknya untuk setiap fase terdahulu. Total kapasitas tetap 500 sampel per fase. Seluruh subklien memperbarui bobot hanya dengan data aktif dan replay miliknya. Statistik normalisasi, validasi, estimasi Fisher bila digunakan, serta evaluasi dihitung secara lokal. Model subklien k menguji partisi k pada setiap domain, termasuk saat meninjau kembali domain lama.

Pada partisi acak, setiap set dibagi menjadi tiga bagian hampir sama besar. Pada partisi non-IID, subklien 1–3 masing-masing menerima sekitar 55%, 30% dan 15% dari seluruh contoh normal, serta 15%, 30% dan 55% dari seluruh contoh serangan. Pola ini berlaku pada partisi latih, validasi dan uji. Identitas, memori lokal dan pola alokasi dipertahankan lintas fase. Identitas tersebut merupakan simulasi dan tidak mengikuti organisasi nyata.

**Anggaran label setara dan pembanding terpusat (p8_06).** Hanya domain keempat yang dibatasi. Sampel berstrata dipilih dari partisi latih bersih sebelum pemisahan validasi dan normalisasi. Jumlah aliran latih/validasi adalah 109/12 pada 1%, 546/61 pada 5%, dan 10.930/1.215 pada 100%. Set uji dipertahankan. Seleksi berstrata memanfaatkan kelas yang diketahui dalam dataset sehingga anggaran ini mengukur label yang disediakan untuk pemodelan, tanpa mengukur biaya penemuan label.

Central-Replay+Cal menggabungkan partisi latih yang sudah dinormalisasi masing-masing subklien beserta gabungan buffer lokal mereka. Satu model diperbarui selama satu epoch per ronde dengan kalibrasi per subklien dan domain. Perbandingan terdekat adalah FedReplay+Cal dengan contoh dan anggaran label yang sama. Jumlah langkah Adam serta cara menggabungkan pembaruan berbeda. Semua strategi terkalibrasi memakai ambang 0.5 jika validasi lokal hanya berisi satu kelas.

**Agregasi metrik.** Pada setiap seed, kami merata-ratakan tiga MCC subklien untuk setiap pasangan tahap dan domain sebelum menghitung metrik Bagian 3.2. Untuk mengukur variasi antarklien, kami juga merata-ratakan MCC setiap klien atas empat domain pada tahap akhir, lalu mengambil minimum (*Worst-Client MCC*) dan simpangan baku sampel dari tiga nilai itu. Dengan demikian, minimum antarklien dan minimum antarfase memiliki unit analisis berbeda.

### 4.5 Pemilihan sampel historis dan sensitivitas urutan

**Adaptasi Re-Fed untuk MLP (p8_07).** Kami mengimplementasikan strategi pemilihan sampel berdasarkan Algoritma 1 dan Persamaan 3–5 Li dkk. [41]. Re-Fed-MLP menggunakan partisi lokal acak, data penuh dan urutan awal p8_05. Pada akhir setiap fase sebelum fase terakhir, tiap subklien menginisialisasi model informatif personal $v_0$ dari bobot lokal sebelum agregasi terakhir. Dengan $w$ sebagai bobot global hasil agregasi, model informatif diperbarui lima kali pada data latih aktif $D_k$.

$$
v_r=v_{r-1}-\eta\left[\nabla\overline{\ell}_{D_k}(v_{r-1})+\frac{1-\lambda}{2\lambda}(v_{r-1}-w)\right],
\qquad I_i=\sum_{r=1}^{5}\frac{\|\nabla\ell_i(v_r)\|_2^2}{r}.
$$

Kami menggunakan rata-rata *binary cross-entropy* pada seluruh partisi lokal untuk setiap pembaruan, dengan $\eta=0.01$ dan $\lambda=0.5$. Kuadrat norma gradien per contoh mencakup bobot dan bias. Tiap subklien menyimpan 167, 167 atau 166 contoh dengan skor tertinggi per fase tanpa kuota kelas. Model informatif hanya memilih sampel. Detektor memakai MLP, Adam dan jadwal agregasi FedAvg yang sama dengan FedReplay. Re-Fed-MLP memakai ambang 0.5 dan Re-Fed-MLP+Cal menerapkan Langkah 4 pada bobot yang sama. Penggunaan gradien rata-rata, inisialisasi, jumlah langkah dan alokasi memori per fase merupakan pilihan adaptasi untuk studi ini. Seleksi menambah biaya komputasi lokal meskipun jumlah ronde komunikasi tetap sama.

**Urutan domain (p8_08).** Kami menggunakan tiga susunan dengan CIC-DDoS2019 tetap sebagai domain terakhir. Urutan A mengikuti Tabel 1. Urutan B dimulai dengan CIC-IDS2017, UNSW-NB15 dan CSE-CIC-IDS2018. Urutan C dimulai dengan CSE-CIC-IDS2018, CIC-IDS2017 dan UNSW-NB15. Susunan B dan C merupakan uji sensitivitas tanpa interpretasi kronologis. Pada setiap seed, partisi subklien, normalisasi dan pemilihan sampel replay berstrata ditautkan pada identitas domain sebelum pengurutan ulang. Pengacakan minibatch mengikuti tahap pelatihan. Diagonal untuk BWT mengikuti posisi domain dalam setiap urutan. Hasil A untuk FedReplay, FedReplay+Cal dan FCL-PerCal diambil dari p8_05 satu kali sebagai kontrol bersama kedua analisis.
---

## 5. Experimental Setup and Results

### 5.1 Experimental Setup
Eksperimen awal dijalankan pada **AWS SageMaker `ml.m5.2xlarge`** (8 vCPU, 32 GB RAM, Amazon Linux 2023) dengan masukan dan bobot awal `float32`, ukuran *batch* `1024`, laju belajar Adam $10^{-3}$, 15 ronde per fase (3 sub-klien per fase), pembatasan maksimal `30.000` aliran latih dan `50.000` aliran uji per fase, serta 5 *seed* `{13, 42, 101, 202, 303}` (3 *seed* untuk analisis sensitivitas buffer RQ4). Eksperimen lanjutan p8_04–08 dijalankan secara lokal pada CPU Intel Core i7-12700 dengan Python 3.14, NumPy 2.5.1 dan satu utas komputasi numerik per proses. Kelima seed, arsitektur, ukuran batch dan jadwal 15 ronde dipertahankan. Waktu komputasi kedua lingkungan tidak dibandingkan.

**RQ3 awal (p8_02).** Pengurangan sampel secara berstrata menjadi 1% atau 5% hanya berlaku pada pembaruan bobot fase keempat. Statistik normalisasi menggunakan seluruh fitur pelatihan fase tersebut. Pemilihan sampel berstrata memerlukan informasi kelas dan FedPer-Cal serta FCL-PerCal memakai seluruh label validasi untuk memilih ambang. FedReplay dan FedEWC memakai ambang tetap 0.5. Karena akses informasi berbeda, persentase tersebut tidak mengukur total biaya anotasi. Pengujian memakai seluruh set uji. RQ4 memakai seed 42, 13 dan 101.

**Analisis statistik awal.** Tabel 2, 3, 3c dan 4 menyajikan rata-rata ± setengah lebar interval kepercayaan t 95% dari lima seed (empat derajat kebebasan). Untuk analisis eksploratif atas hasil tersimpan, kami memasangkan hasil berdasarkan seed dan menghitung selisih FCL-PerCal dikurangi setiap pembanding sebelum pembulatan. Uji t berpasangan dua sisi dengan koreksi Holm mencakup satu keluarga berisi 21 kontras (tujuh pembanding × tiga metrik, yaitu Average MCC, Worst-Phase MCC dan BWT). Taraf signifikansi 0.05 berlaku untuk nilai p terkoreksi. Interval yang disajikan adalah interval individual. MCC pra-adaptasi, RQ3 dan RQ4 dibahas secara deskriptif. Lima seed hanya menangkap variasi antarulangan pada satu urutan domain, dengan asumsi normalitas selisih yang sulit dievaluasi.
 Untuk setiap metrik minimum, kami menghitung minimum masing-masing metode terlebih dahulu di dalam setiap seed, lalu mengurangkan kedua minimum. Fase atau klien yang mencapai minimum dapat berbeda antarmetode.
**Analisis lanjutan.** Tabel 6–11 dan Gambar 4–5 memakai lima seed yang dipasangkan di dalam masing-masing skenario. Selisih dihitung dari skor per seed sebelum pembulatan. Interval t 95% individual pada analisis lanjutan bersifat eksploratif, tanpa koreksi multipel. Hasil tersebut tidak termasuk dalam 21 kontras awal. Kondisi acak 100% pada p8_05 dan p8_06 menghasilkan skor identik dan dihitung satu kali dalam perbandingan lintas kondisi. Untuk perbandingan lintas urutan, kami menghitung selisih skor pada seed yang sama terhadap urutan A. Pemakaian kembali kontrol tidak menambah jumlah seed.

### 5.2 RQ1. Penurunan kinerja pada pembanding tanpa replay, EWC atau distilasi
*Tabel 2. Kinerja setelah empat fase, lima seed.*

| Metode | Average MCC | Worst-Phase MCC | BWT |
|---|---|---|---|
| FedAvg | 0.3918 ± 0.0400 | 0.1260 ± 0.0137 | -0.4895 ± 0.0584 |
| FedAvg-Sqrt | 0.3909 ± 0.0436 | 0.1208 ± 0.0199 | -0.4908 ± 0.0639 |
| FedPer | 0.3890 ± 0.0391 | 0.1156 ± 0.0313 | -0.4931 ± 0.0552 |
| FedPer-Cal | 0.4300 ± 0.0427 | 0.1814 ± 0.0179 | -0.5041 ± 0.0491 |

Rata-rata BWT empat metode berkisar antara −0.5041 dan −0.4895. FedPer-Cal mencapai Average MCC tertinggi di kelompok ini (0.4300) sekaligus BWT paling negatif. Dengan demikian, peringkat berdasarkan skor akhir dapat berbeda dari peringkat berdasarkan penurunan sejak masing-masing fase dipelajari.

### 5.3 RQ2. Kinerja akhir dan retensi
*Tabel 3. Perbandingan metode pembelajaran berkelanjutan, lima seed.*

| Metode | Average MCC | Worst-Phase MCC | BWT | MCC pra-adaptasi |
|---|---|---|---|---|
| FedEWC | 0.4122 ± 0.0276 | 0.1184 ± 0.0288 | -0.4646 ± 0.0438 | -0.1213 ± 0.0997 |
| FedLwF | 0.5151 ± 0.0332 | 0.3761 ± 0.0377 | -0.2831 ± 0.0386 | -0.0879 ± 0.0380 |
| FedReplay | 0.7417 ± 0.0211 | 0.4115 ± 0.0612 | -0.0276 ± 0.0263 | -0.0996 ± 0.1225 |
| **FCL-PerCal** | 0.7851 ± 0.0165 | 0.5726 ± 0.0807 | -0.0299 ± 0.0199 | -0.0979 ± 0.1231 |

FCL-PerCal menghasilkan Average MCC dan Worst-Phase MCC tertinggi di antara delapan strategi. Kedua nilai lebih tinggi daripada ketujuh pembanding setelah koreksi Holm (seluruh p terkoreksi ≤ 0.0340). FedReplay merupakan pembanding dengan skor akhir terdekat. Keunggulan FCL-PerCal pada dua ukuran akhir tidak disertai bukti bahwa penurunan kinerja lebih kecil dibandingkan FedReplay.

*Tabel 3a. MCC akhir per domain setelah fase keempat, rata-rata lima seed.*

| Metode | UNSW-NB15 | CIC-IDS2017 | CSE-CIC-IDS2018 | CIC-DDoS2019 |
|---|---:|---:|---:|---:|
| FedAvg | 0.4081 | 0.1260 | 0.1510 | 0.8822 |
| FedAvg-Sqrt | 0.4084 | 0.1208 | 0.1490 | 0.8854 |
| FedPer | 0.4199 | 0.1156 | 0.1407 | 0.8801 |
| FedPer-Cal | 0.4067 | 0.1814 | 0.2376 | 0.8941 |
| FedEWC | 0.4756 | 0.1184 | 0.1614 | 0.8933 |
| FedReplay | 0.4115 | 0.8680 | 0.7914 | 0.8960 |
| FedLwF | 0.4068 | 0.4157 | 0.4416 | 0.7963 |
| FCL-PerCal | 0.5726 | 0.8846 | 0.7871 | 0.8961 |

Selisih terbesar terhadap FedReplay terdapat pada UNSW-NB15 (+0.1611). Selisih pada CIC-IDS2017 sebesar +0.0166, pada CSE-CIC-IDS2018 sebesar −0.0043 dan pada CIC-DDoS2019 sebesar +0.0001. Jadi, peningkatan rata-rata terutama berasal dari domain pertama. Sebaliknya, FedLwF mencatat MCC pra-adaptasi tertinggi di Tabel 3, meskipun nilainya masih negatif.

*Tabel 3b. Kontras berpasangan FCL-PerCal terhadap tujuh pembanding. Setiap sel memuat selisih rata-rata dan nilai p Holm dalam kurung.*

| Pembanding | Average MCC | Worst-Phase MCC | BWT |
|---|---:|---:|---:|
| FedAvg | +0.3933 (0.0003) | +0.4466 (0.0007) | +0.4595 (0.0005) |
| FedAvg-Sqrt | +0.3942 (0.0004) | +0.4519 (0.0008) | +0.4609 (0.0005) |
| FedPer | +0.3961 (0.0003) | +0.4570 (0.0012) | +0.4631 (0.0004) |
| FedPer-Cal | +0.3551 (0.0005) | +0.3912 (0.0010) | +0.4742 (0.0004) |
| FedEWC | +0.3729 (0.0001) | +0.4542 (0.0011) | +0.4346 (0.0002) |
| FedReplay | +0.0434 (0.0340) | +0.1611 (0.0340) | -0.0024 (0.8916) |
| FedLwF | +0.2700 (0.0004) | +0.1965 (0.0104) | +0.2532 (0.0008) |

Terhadap FedReplay, interval kepercayaan 95% untuk selisih Average MCC adalah [0.0134, 0.0734], untuk Worst-Phase MCC [0.0604, 0.2619], dan untuk BWT [−0.0477, 0.0430]. Interval BWT mencakup nol dan belum menunjukkan kesetaraan kedua metode.

**Kinerja saat pertama dipelajari dan setelah fase terakhir.** Untuk tiga domain lama, rata-rata MCC akhir adalah $L=(M_{4,1}+M_{4,2}+M_{4,3})/3$. Dari definisi BWT, rata-rata MCC pada saat masing-masing domain pertama selesai dipelajari adalah $I=(M_{1,1}+M_{2,2}+M_{3,3})/3=L-\mathrm{BWT}$. Kami menghitung kedua besaran per seed sebelum merata-ratakannya. Keluaran awal p8_01 memuat baris terakhir matriks kinerja dan BWT agregat. Nilai individual pada tiga baris pertama tidak dapat direkonstruksi secara unik. Matriks lengkap p8_04 disajikan terpisah pada Gambar 4.

*Tabel 3c. Dua titik evaluasi untuk tiga domain lama. Kolom awal diturunkan dari BWT dan MCC akhir. Kolom perubahan dihitung sebelum pembulatan.*

| Metode | Awal masing-masing domain | Setelah fase 4 | Perubahan (BWT) |
|---|---:|---:|---:|
| FedAvg | 0.7178 ± 0.0103 | 0.2284 ± 0.0492 | -0.4895 ± 0.0584 |
| FedAvg-Sqrt | 0.7168 ± 0.0104 | 0.2260 ± 0.0547 | -0.4908 ± 0.0639 |
| FedPer | 0.7185 ± 0.0160 | 0.2254 ± 0.0473 | -0.4931 ± 0.0552 |
| FedPer-Cal | 0.7793 ± 0.0328 | 0.2752 ± 0.0484 | -0.5041 ± 0.0491 |
| FedEWC | 0.7164 ± 0.0100 | 0.2518 ± 0.0352 | -0.4646 ± 0.0438 |
| FedReplay | 0.7179 ± 0.0119 | 0.6903 ± 0.0265 | -0.0276 ± 0.0263 |
| FedLwF | 0.7045 ± 0.0106 | 0.4213 ± 0.0453 | -0.2831 ± 0.0386 |
| FCL-PerCal | 0.7780 ± 0.0331 | 0.7481 ± 0.0248 | -0.0299 ± 0.0199 |

Keunggulan FCL-PerCal atas FedReplay sudah terlihat saat ketiga domain pertama kali dipelajari (0.7780 dibandingkan 0.7179). Setelah fase keempat, rata-ratanya menjadi 0.7481 dan 0.6903. Selisih akhir terutama mencerminkan perbedaan tingkat kinerja yang sudah ada sejak awal. Ringkasan ini tidak menunjukkan kapan penurunan terjadi atau apakah sempat ada pemulihan di tengah urutan.

<p align="center">
  <img src="figure/p8_retention_endpoints.png" alt="MCC awal dan akhir pada tiga domain lama" width="92%"/>
  <em>Gambar 1. Rata-rata MCC tiga domain lama pada dua titik evaluasi. Garis menghubungkan dua rerata, tanpa interpolasi fase antara.</em>
</p>

### 5.4 RQ3 awal. Pembatasan data latih dengan validasi penuh
*Tabel 4. Adaptasi domain baru. Rata-rata ± setengah lebar interval kepercayaan 95% dari lima seed. Retensi adalah rata-rata MCC tiga domain lama setelah adaptasi.*

| Fraksi latih | Metode | Recall domain baru | MCC domain baru | Retensi |
|---|---|---:|---:|---:|
| 1% | FedPer-Cal | 0.8817 ± 0.0514 | 0.7098 ± 0.1116 | 0.3434 ± 0.0463 |
| 1% | FedEWC | 0.8954 ± 0.0412 | 0.6891 ± 0.0955 | 0.2646 ± 0.0350 |
| 1% | FedReplay | 0.6077 ± 0.2888 | 0.5327 ± 0.3000 | 0.7025 ± 0.0209 |
| 1% | FCL-PerCal | 0.8360 ± 0.0351 | 0.6925 ± 0.1072 | 0.7587 ± 0.0211 |
| 5% | FedPer-Cal | 0.8727 ± 0.0304 | 0.7550 ± 0.0739 | 0.3174 ± 0.0388 |
| 5% | FedEWC | 0.8885 ± 0.0331 | 0.7482 ± 0.0679 | 0.2688 ± 0.0547 |
| 5% | FedReplay | 0.8563 ± 0.0366 | 0.7977 ± 0.0405 | 0.6950 ± 0.0219 |
| 5% | FCL-PerCal | 0.8801 ± 0.0412 | 0.8109 ± 0.0474 | 0.7258 ± 0.0246 |

Pada fraksi 1%, FedPer-Cal mencapai MCC domain baru tertinggi (0.7098), sedangkan FedEWC menghasilkan recall tertinggi (0.8954). FCL-PerCal mencapai MCC 0.6925 pada domain baru dan mempertahankan MCC rata-rata tertinggi pada domain lama (0.7587). Dibandingkan FedReplay, kenaikannya masing-masing 0.1598 dan 0.0561.

Pada fraksi 5%, FCL-PerCal memperoleh rata-rata tertinggi untuk MCC domain baru (0.8109) dan retensi (0.7258). FedEWC tetap memiliki recall tertinggi. Skor ini mengukur klasifikasi biner pada seluruh domain setelah adaptasi. Hasilnya belum mengisolasi kemampuan deteksi famili serangan yang benar-benar baru, misalnya Portmap.

*Tabel 4a. Selisih FCL-PerCal dikurangi FedReplay per pasangan seed. Interval t 95% individual bersifat eksploratif dan tidak termasuk dalam keluarga pengujian Tabel 3b.*

| Fraksi | Metrik MCC | Selisih | Interval 95% |
|---|---|---:|---:|
| 1% | Domain baru | +0.1598 | [-0.1068, +0.4263] |
| 1% | Retensi | +0.0561 | [+0.0287, +0.0836] |
| 5% | Domain baru | +0.0132 | [-0.0169, +0.0433] |
| 5% | Retensi | +0.0308 | [+0.0182, +0.0433] |

Pada kedua fraksi, interval selisih retensi berada di atas nol. Untuk MCC domain baru, kedua interval mencakup nol. Ketidakpastian terbesar muncul pada fraksi 1%, seiring dengan lebarnya interval FedReplay. Dukungan empiris lebih kuat untuk retensi domain lama daripada untuk percepatan adaptasi domain baru.

<p align="center">
  <img src="figure/p8_adaptation_ci.png" alt="Interval MCC domain baru dan retensi fase lama" width="92%"/>
  <em>Gambar 2. Rata-rata dan interval kepercayaan 95% per metode untuk dua fraksi pelatihan fase terakhir.</em>
</p>

### 5.5 RQ4. Sensitivitas kapasitas replay dan waktu simulasi

*Tabel 5. B adalah jumlah sampel per fase. Waktu untuk empat fase dilaporkan dalam detik sebagai rata-rata ± simpangan baku sampel dari tiga seed. Kolom MCC dan BWT berisi rata-rata.*

| Metode | B | Replay (KiB) | Waktu (s) | Average MCC | Worst-Phase MCC | BWT |
|---|---:|---:|---:|---:|---:|---:|
| FedReplay | 100 | 92.6 | 4.64 ± 0.71 | 0.6833 | 0.3904 | -0.0996 |
| FCL-PerCal | 100 | 92.6 | 4.38 ± 0.18 | 0.7444 | 0.6101 | -0.0709 |
| FedReplay | 500 | 462.9 | 4.44 ± 0.06 | 0.7315 | 0.3969 | -0.0394 |
| FCL-PerCal | 500 | 462.9 | 4.75 ± 0.09 | 0.7855 | 0.5891 | -0.0221 |
| FedReplay | 1000 | 925.8 | 5.88 ± 1.65 | 0.7610 | 0.4563 | 0.0020 |
| FCL-PerCal | 1000 | 925.8 | 5.14 ± 0.11 | 0.7638 | 0.4783 | -0.0428 |

Pada FCL-PerCal, B = 500 menghasilkan Average MCC tertinggi (0.7855) dan BWT paling dekat ke nol (−0.0221) di antara tiga ukuran yang diuji. B = 100 menghasilkan Worst-Phase MCC tertinggi (0.6101) dengan ruang penyimpanan terkecil. Untuk FedReplay, B = 1000 memberikan Average MCC 0.7610, mendekati FCL-PerCal 0.7638 pada ukuran yang sama. Tabel 5 menggunakan tiga seed sehingga hasil B = 500 dapat berbeda dari Tabel 3.

**Penyimpanan lintas fase.** Kolom replay mencakup satu salinan fitur dan label tiga fase terdahulu. Saat memasuki fase keempat, MLP memiliki $P=(77+1)\times128+(128+1)\times64+(64+1)=18\,305$ parameter. Untuk setiap fase sebelumnya, FCL-PerCal menyimpan parameter acuan dan larik kepentingan Fisher berdimensi penuh, termasuk entri lapisan pertama yang dinolkan. Dengan representasi 4 byte per entri, keduanya memerlukan $3\times2\times P\times4/1024=429.0$ KiB. Dengan B = 500, estimasi gabungan replay dan dua kelompok larik tersebut sekitar 892 KiB.

Validasi historis menambah $\sum_{j=1}^{3}v_j(77\times4+b_j)/1024$ KiB untuk satu salinan fitur F76P dan label, dengan $v_j$ jumlah baris validasi dan $b_j$ byte per label. CSV tidak mencatat kedua besaran per fase. Estimasi ini tidak memasukkan model aktif, statistik normalisasi, salinan sementara, atau memori proses. Dengan demikian, 462.9 KiB hanya mengukur replay. Seri sensitivitas tiga seed ini membandingkan B = 100, 500 dan 1.000. Kontrol tanpa replay (B = 0, FCL-B0) terdapat pada ablasi lima seed di Bagian 5.7. Efek penghapusan replay dihitung terhadap FCL-PerCal dengan B = 500 dalam ablasi yang sama karena kedua protokol memakai aturan evaluasi model yang berbeda.

<p align="center">
  <img src="figure/fig_p8_buffer.png" alt="Ablasi Ukuran Replay Buffer" width="90%"/><br/>
  <em>Fig. 3. Effect of replay buffer size on MCC performance.</em>
</p>

### 5.6 Pengukuran transport Amazon S3

Di region ap-southeast-1, satu arsip parameter awal terkompresi digunakan untuk mengukur waktu unggah dan unduh secara berurutan bagi tiga subklien. Volume dua arah dihitung dari ukuran arsip dikalikan enam. Waktu rata-rata lima ronde adalah 0.159 detik untuk estimasi volume 400.98 KiB per ronde. Hasil ini berasal dari satu tolok ukur transport yang dipakai bersama. Waktu simulasi Tabel 5 diukur secara terpisah.

Pengukuran tersebut tidak mencatat volume pembaruan aktual setiap metode, biaya penyediaan data historis, atau sinkronisasi antarlokasi. Hasil ini belum mengukur waktu pelatihan FL terdistribusi dari awal hingga akhir.

### 5.7 RQ2 lanjutan. Ablasi dan perkembangan kinerja lintas fase

*Tabel 6. Replay bersama, rata-rata lima seed. Kolom terakhir menunjukkan Average MCC FCL-PerCal dikurangi metode pada baris tersebut beserta interval 95%.*

| Strategi | Average MCC | Worst-Phase MCC | BWT | Selisih [IK 95%] |
| --- | ---: | ---: | ---: | ---: |
| FedAvg | 0.3905 | 0.1173 | -0.4979 | +0.3810 [+0.3456, +0.4165] |
| FedReplay | 0.7374 | 0.4288 | -0.0322 | +0.0342 [+0.0020, +0.0664] |
| FedReplay+Cal | 0.7639 | 0.5254 | -0.0600 | +0.0077 [-0.0206, +0.0360] |
| FCL-B0 | 0.4425 | 0.1999 | -0.4948 | +0.3290 [+0.2786, +0.3794] |
| FCL-noEWC | 0.7688 | 0.5346 | -0.0581 | +0.0028 [-0.0110, +0.0167] |
| FCL-noMix | 0.7658 | 0.5217 | -0.0622 | +0.0057 [-0.0261, +0.0375] |
| FCL-noCal | 0.7369 | 0.4292 | -0.0357 | +0.0347 [+0.0099, +0.0595] |
| FCL-PerCal | 0.7716 | 0.5462 | -0.0554 | Acuan |

Menghapus replay menghasilkan penurunan Average MCC terbesar (0.3290). Dengan bobot yang sama, kalibrasi meningkatkan Average MCC FedReplay sebesar 0.0265 [0.0078, 0.0452] dan FCL-PerCal sebesar 0.0347 [0.0099, 0.0595]. Selisih FCL-PerCal terhadap FedReplay menyusut dari 0.0342 menjadi 0.0077 setelah kedua strategi dikalibrasi. Interval selisih untuk ablasi EWC dan pencampuran masing-masing mencakup nol. Hasil ini belum cukup untuk menentukan manfaat tambahan kedua komponen tersebut.

![Matriks MCC per tahap pelatihan dan domain uji](figure/p8_matrix_followup.png)

*Gambar 4. MCC pada akhir setiap tahap pelatihan untuk FedReplay+Cal dan FCL-PerCal dengan replay bersama. Setiap sel merangkum tiga indeks model dan lima seed. Sel kosong menandakan domain yang belum dipelajari.*

Pada UNSW-NB15, MCC FCL-PerCal berubah dari 0.5927 setelah T1 menjadi 0.4971 setelah T2, lalu pulih sebagian menjadi 0.5124 dan 0.5462. Pada CIC-IDS2017, skor turun dari 0.9498 menjadi 0.8556 sebelum meningkat menjadi 0.8747. Perbandingan titik awal dan akhir saja melewatkan penurunan sementara tersebut. BWT mencakup perubahan ambang sehingga tidak mengukur retensi parameter secara terpisah.

### 5.8 RQ2 lanjutan. Kinerja seluruh subklien dengan replay lokal

*Tabel 7. Hasil replay lokal. SD klien adalah rata-rata simpangan baku antarklien yang dihitung di dalam setiap seed.*

| Partisi | Metode | Average MCC | Worst-Phase MCC | Worst-Client MCC | SD klien | BWT |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Acak | FedReplay | 0.7274 | 0.4183 | 0.7253 | 0.0021 | -0.0474 |
| Acak | FedReplay+Cal | 0.7604 | 0.5352 | 0.7446 | 0.0160 | -0.0617 |
| Acak | FCL-noCal | 0.7257 | 0.4177 | 0.7208 | 0.0050 | -0.0493 |
| Acak | FCL-PerCal | 0.7586 | 0.5326 | 0.7398 | 0.0188 | -0.0605 |
| Non-IID | FedReplay | 0.6614 | 0.4448 | 0.5788 | 0.0730 | -0.0165 |
| Non-IID | FedReplay+Cal | 0.7279 | 0.5328 | 0.6688 | 0.0536 | -0.0595 |
| Non-IID | FCL-noCal | 0.6910 | 0.4237 | 0.6432 | 0.0423 | -0.0126 |
| Non-IID | FCL-PerCal | 0.7312 | 0.5376 | 0.6677 | 0.0568 | -0.0609 |

Pada partisi acak, FCL-PerCal mencatat Average MCC sedikit lebih rendah daripada FedReplay+Cal. Pada partisi non-IID urutannya berbalik, tetapi minimum antarklien FCL-PerCal tetap sedikit lebih rendah (0.6677 dibandingkan 0.6688). Simpangan baku antarklien FCL-PerCal naik dari 0.0188 menjadi 0.0568, walaupun minimum antarfase relatif stabil. Skor fase terlemah saja dapat melewatkan ketimpangan antarklien.

### 5.9 RQ3 lanjutan. Adaptasi dengan anggaran label setara

*Tabel 8. Tiga strategi dengan kalibrasi yang sama. Fraksi mencakup pelatihan dan validasi fase terakhir. Retensi merangkum tiga domain lama.*

| Fraksi | Metode | Average MCC | MCC domain baru | Retensi | Worst-Client MCC |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1% | Central-Replay+Cal | 0.7201 | 0.6721 | 0.7361 | 0.6958 |
| 1% | FedReplay+Cal | 0.7041 | 0.6328 | 0.7279 | 0.6759 |
| 1% | FCL-PerCal | 0.6972 | 0.6274 | 0.7204 | 0.6669 |
| 5% | Central-Replay+Cal | 0.7440 | 0.7919 | 0.7280 | 0.7359 |
| 5% | FedReplay+Cal | 0.7189 | 0.7436 | 0.7106 | 0.6950 |
| 5% | FCL-PerCal | 0.7184 | 0.7377 | 0.7120 | 0.6893 |
| 100% | Central-Replay+Cal | 0.7731 | 0.8871 | 0.7351 | 0.7576 |
| 100% | FedReplay+Cal | 0.7604 | 0.8910 | 0.7169 | 0.7446 |
| 100% | FCL-PerCal | 0.7586 | 0.8927 | 0.7139 | 0.7398 |

Central-Replay+Cal menghasilkan Average MCC tertinggi pada ketiga anggaran. Dibandingkan FedReplay+Cal, selisihnya sebesar 0.0160 pada 1%, 0.0251 pada 5% dan 0.0127 pada 100%. Pada 1%, setiap subklien hanya memiliki empat contoh validasi. Satu subklien per seed menggunakan ambang 0.5 karena validasinya hanya memuat satu kelas. Dengan demikian, hasil pada anggaran terkecil mencakup keterbatasan estimasi ambang.

![Selisih berpasangan Average MCC terhadap FedReplay terkalibrasi](figure/p8_calibrated_contrasts.png)

*Gambar 5. Selisih Average MCC terhadap FedReplay+Cal. Titik menunjukkan rata-rata lima selisih berpasangan dan garis menunjukkan interval t 95% individual. Nilai positif menguntungkan FCL-PerCal.*

Kelima interval mencakup nol. Pada anggaran 1% dan 5%, selisih rata-rata masing-masing −0.0070 dan −0.0004. Dengan kalibrasi dan jumlah label yang disamakan, tidak ada pola keunggulan konsisten untuk FCL-PerCal. Interval ini juga belum membuktikan kesetaraan.

### 5.10 Perbedaan kinerja pada fase dan klien terlemah

*Tabel 9. Selisih FCL-PerCal dikurangi FedReplay+Cal beserta interval kepercayaan t 95% berpasangan, lima seed. Fraksi menyatakan anggaran label domain keempat. Nilai positif menunjukkan minimum yang lebih tinggi untuk FCL-PerCal.*

| Replay dan partisi | Fraksi | Worst-Phase MCC [IK 95%] | Worst-Client MCC [IK 95%] |
|---|---:|---:|---:|
| Bersama | 100% | +0.0208 [-0.0631, +0.1047] | +0.0035 [-0.0251, +0.0320] |
| Lokal acak | 100% | -0.0026 [-0.0564, +0.0512] | -0.0048 [-0.0460, +0.0364] |
| Lokal non-IID | 100% | +0.0048 [-0.0155, +0.0250] | -0.0011 [-0.0175, +0.0154] |
| Lokal acak | 1% | -0.0181 [-0.0776, +0.0414] | -0.0091 [-0.0287, +0.0105] |
| Lokal acak | 5% | +0.0117 [-0.0342, +0.0577] | -0.0057 [-0.0195, +0.0082] |

Pada partisi lokal non-IID, selisih minimum antarfase positif (+0.0048), sedangkan selisih minimum antarklien negatif (−0.0011). Semua interval pada Tabel 9 mencakup nol. Dengan demikian, peningkatan pada fase terlemah belum terbukti konsisten dan belum dapat digeneralisasi ke klien terlemah. Pada replay bersama, minimum antarklien membandingkan model pada set uji yang sama. Pada replay lokal, setiap model diuji pada partisi milik kliennya sendiri.
### 5.11 RQ2 lanjutan. Replay berstrata dan seleksi berbasis gradien

*Tabel 10. Kinerja akhir dengan buffer lokal pada partisi acak, urutan A. Retensi adalah rata-rata MCC tiga domain pertama pada akhir tahap keempat.*

| Metode | Average MCC | Worst-Phase MCC | Worst-Client MCC | BWT | Retensi | MCC CIC2019 |
|---|---:|---:|---:|---:|---:|---:|
| FedReplay | 0.7274 | 0.4183 | 0.7253 | -0.0474 | 0.6742 | 0.8869 |
| FedReplay+Cal | 0.7604 | 0.5352 | 0.7446 | -0.0617 | 0.7169 | 0.8910 |
| Re-Fed-MLP | 0.2968 | -0.0410 | 0.2927 | -0.6254 | 0.0940 | 0.9051 |
| Re-Fed-MLP+Cal | 0.3215 | 0.0402 | 0.3117 | -0.6516 | 0.1253 | 0.9100 |
| FCL-PerCal | 0.7586 | 0.5326 | 0.7398 | -0.0605 | 0.7139 | 0.8927 |

Re-Fed-MLP+Cal menghasilkan MCC tertinggi pada CIC-DDoS2019, tetapi retensinya rendah. Dibandingkan Re-Fed-MLP+Cal, FCL-PerCal memperoleh selisih MCC −0.0174 [−0.0303, −0.0044] pada domain terakhir dan +0.5885 [0.5276, 0.6495] pada tiga domain lama. Untuk menguji pemilihan sampel dengan aturan agregasi dan kalibrasi yang sama, kami membandingkan Re-Fed-MLP+Cal dengan FedReplay+Cal. Selisih Average MCC keduanya adalah −0.4389 [−0.4908, −0.3871].

**Pemeriksaan komposisi buffer.** Pada tiga subklien dan lima seed, masing-masing domain lama menyumbang 2.500 pilihan sampel, termasuk contoh yang dapat terpilih kembali pada seed berbeda. Proporsi serangan pada UNSW-NB15 berubah dari 35.83% di data latih menjadi 35.48% di buffer Re-Fed-MLP. Pada CIC-IDS2017 proporsi ini naik dari 13.79% menjadi 72.24%, dan pada CSE-CIC-IDS2018 dari 20.15% menjadi 93.16%. Setelah kalibrasi, rata-rata proporsi prediksi serangan pada kedua domain CIC lama mencapai 84.59% dan 93.63%. Ketimpangan komposisi ini konsisten dengan rendahnya retensi, tetapi peran kausalnya belum terisolasi dari cara pemeringkatan sampel. Pengulangan diagnostik menghasilkan matriks evaluasi yang sama dan tidak dihitung sebagai seed tambahan.

### 5.12 RQ2 lanjutan. Sensitivitas terhadap urutan domain

*Tabel 11. Rata-rata lima seed dengan replay lokal acak. Huruf A, B dan C menunjukkan posisi UNSW-NB15 masing-masing pertama, kedua dan ketiga. Domain keempat tetap CIC-DDoS2019.*

| Urutan | Metode | Average MCC | Worst-Phase MCC | Worst-Client MCC | BWT |
|---|---|---:|---:|---:|---:|
| A | FedReplay | 0.7274 | 0.4183 | 0.7253 | -0.0474 |
| A | FedReplay+Cal | 0.7604 | 0.5352 | 0.7446 | -0.0617 |
| A | FCL-PerCal | 0.7586 | 0.5326 | 0.7398 | -0.0605 |
| B | FedReplay | 0.7331 | 0.4368 | 0.7299 | -0.0558 |
| B | FedReplay+Cal | 0.7562 | 0.5110 | 0.7394 | -0.0480 |
| B | FCL-PerCal | 0.7535 | 0.5018 | 0.7364 | -0.0510 |
| C | FedReplay | 0.7273 | 0.4289 | 0.7241 | -0.0578 |
| C | FedReplay+Cal | 0.7588 | 0.5177 | 0.7422 | -0.0425 |
| C | FCL-PerCal | 0.7540 | 0.5071 | 0.7374 | -0.0472 |

Dibandingkan urutan A, Average MCC FCL-PerCal berubah sebesar −0.0051 [−0.0170, 0.0069] pada B dan −0.0046 [−0.0284, 0.0192] pada C. Worst-Phase MCC turun dari 0.5326 menjadi 0.5018 dan 0.5071. Interval selisih minimum terhadap A masing-masing [−0.0829, 0.0214] dan [−0.0955, 0.0445]. Dengan demikian, perubahan kecil pada rata-rata belum menjamin kestabilan fase terlemah.

Selisih Average MCC FCL-PerCal terhadap FedReplay+Cal adalah −0.0019 [−0.0192, 0.0154] pada A, −0.0027 [−0.0187, 0.0133] pada B, dan −0.0048 [−0.0233, 0.0137] pada C. Urutan peringkat rata-rata kedua metode tetap sama. Ketiga interval mencakup nol sehingga hasil tersebut belum membuktikan keunggulan maupun kesetaraan kedua metode.

---

## 6. Discussion and Conclusion

### 6.1 Discussion
**Apa yang berubah setelah kalibrasi disetarakan?** Pada protokol awal, FCL-PerCal mengungguli FedReplay berambang tetap pada Average MCC dan Worst-Phase MCC, sedangkan perbedaan BWT belum meyakinkan. Dalam ablasi lanjutan, peningkatan Average MCC sebesar 0.0265 diperoleh hanya dengan mengubah ambang FedReplay tanpa mengubah bobot. Karena itu, selisih terhadap FedReplay berambang tetap tidak dapat diatribusikan seluruhnya pada regularisasi atau personalisasi bobot.

**Skor akhir dan retensi.** Pada replay bersama, kalibrasi meningkatkan skor akhir FedReplay, tetapi BWT berubah dari −0.0322 menjadi −0.0600. BWT membandingkan skor akhir dengan skor saat tiap fase pertama kali selesai dipelajari. Kalibrasi dapat mengubah kedua titik itu secara berbeda. Skor akhir yang lebih tinggi tidak dengan sendirinya membuktikan bahwa pengetahuan lama lebih terlindungi.

**Implikasi bagi pemilihan metode.** Jika organisasi dapat menyimpan sampel dan validasi lokal serta mengenali domain asal, FedReplay+Cal menjadi pembanding praktis sebelum menambahkan Fisher dan pencampuran lapisan. Pada partisi non-IID, FCL-PerCal menghasilkan Average MCC sedikit lebih tinggi, tetapi skor klien terlemahnya tidak meningkat. Untuk organisasi yang memprioritaskan klien terlemah, pemilihan model berdasarkan Average MCC saja dapat mengabaikan perbedaan ini.

**Pelatihan terpusat.** Pada data penuh, Central-Replay+Cal menghasilkan retensi 0.7351 dibandingkan 0.7169 untuk FedReplay+Cal lokal. Sebaliknya, MCC domain baru masing-masing 0.8871 dan 0.8910. Pembanding terpusat memberi acuan ketika pemusatan data diizinkan. Hasil ini tidak memisahkan pengaruh agregasi dari perbedaan jumlah langkah optimasi.

**Pemilihan sampel dan urutan domain.** Seleksi berdasarkan skor gradien mengubah proporsi kelas dalam buffer secara berbeda antardomain. Pada dua dataset CIC lama, pemilihan berstrata mempertahankan lebih banyak contoh normal daripada pemilihan berdasarkan peringkat gradien. Kedua strategi perlu dinilai dari kemampuan mempertahankan kinerja pada domain lama, karena penilaian pada CIC-DDoS2019 saja menghasilkan peringkat yang berbeda. Uji urutan mendukung kesimpulan yang lebih terbatas bahwa keuntungan FCL-PerCal terhadap FedReplay berambang tetap mengecil setelah kalibrasi pada tiga susunan yang diuji.

### 6.2 Ancaman terhadap validitas

**Validitas internal.** Protokol awal memakai satu model personal acuan dan validasi penuh. Analisis lanjutan mengevaluasi ketiga model, mengubah aliran bilangan acak dan, dalam skenario lokal, memisahkan normalisasi, validasi, Fisher dan data uji per subklien. Satu sampel historis bersama dapat dipakai tiga kali dalam satu ronde, sedangkan sampel lokal hanya digunakan oleh pemiliknya. Selisih lintas protokol tidak mengisolasi pengaruh lokasi penyimpanan. Pada fraksi 1%, empat contoh validasi per subklien membatasi ketelitian pemilihan ambang.

**Validitas pengukuran.** Skor fase terlemah dan klien terlemah mengukur dua aspek berbeda. Pada replay bersama, variasi antarmodel personal mencerminkan perbedaan bobot pada set uji yang sama. Pada replay lokal, variasi juga mencakup komposisi data uji. Semua metode terkalibrasi mengandalkan identitas domain dan akses label historis. FedAvg-Sqrt tidak menguji pembobotan berdasarkan MCC tiap subklien. Interval lima seed bersifat eksploratif dan mengukur variasi antarseed dalam kontras tertentu. Tiga susunan tidak mewakili seluruh kemungkinan urutan.

**Validitas eksternal dan privasi.** Pola non-IID menyimulasikan ketimpangan kelas pada subklien dengan indeks persisten. Empat domain dengan domain terakhir tetap, satu MLP, indikator sumber dan pola pengisian nol F76P membatasi generalisasi ke jaringan baru. Penyimpanan replay lokal memisahkan kepemilikan contoh di dalam simulasi, tetapi belum menyediakan jaminan privasi formal. Uji transport S3 satu region belum mengukur pelatihan terdistribusi antarlokasi secara menyeluruh.

**Batas pembandingan dan agenda lanjutan.** Hasil Re-Fed-MLP berlaku untuk satu implementasi, satu konfigurasi model informatif dan urutan A. Biaya seleksi berbasis gradien tidak disetarakan dengan pengambilan sampel berstrata. Besarnya selisih retensi perlu diuji melalui variasi hiperparameter dan seleksi berbasis gradien dengan kuota kelas. Urutan yang mengubah domain terakhir juga diperlukan untuk menguji apakah pola adaptasi bergantung pada karakteristik CIC-DDoS2019.

### 6.3 Kesimpulan
Pada empat domain yang diuji, penghapusan replay menghasilkan penurunan Average MCC terbesar dalam ablasi FCL-PerCal. Kalibrasi meningkatkan skor FedReplay dan FCL-PerCal tanpa mengubah bobot. Dengan replay lokal acak, selisih Average MCC FCL-PerCal terhadap FedReplay+Cal berada dalam rentang −0.0048 hingga −0.0019 untuk tiga urutan, dengan seluruh interval 95% mencakup nol. Keunggulan tambahan FCL-PerCal atas pembanding terkalibrasi ini belum terbukti. Dalam konfigurasi Re-Fed-MLP yang diuji, skor tinggi pada domain terakhir disertai retensi rendah dan pergeseran komposisi kelas buffer. Evaluasi detektor berkelanjutan perlu melaporkan kinerja domain lama dan baru secara terpisah, serta menyetarakan akses validasi dan kapasitas replay.

## Ketersediaan data dan kode

Penelitian menggunakan UNSW-NB15, CIC-IDS2017, CSE-CIC-IDS2018 dan CIC-DDoS2019. Notebook p8_01 memuat evaluasi utama, p8_02 memuat adaptasi fase terakhir, dan p8_03 memuat analisis ukuran buffer serta pengukuran S3. Statistik berpasangan dihitung dari hasil per seed pada `p8_01_raw.csv`.

Skrip `report_p8.py` membaca tiga berkas `p8_0*_raw.csv` pada direktori keluaran masing-masing notebook. Perintah `python report_p8.py` menghitung ulang Tabel 3b, 3c, 4, 4a dan 5 dengan NumPy dan SciPy. Opsi `--plots` menghasilkan Gambar 1–2 menggunakan Matplotlib. Nama kolom `emerging_mcc` dan `emerging_recall` pada keluaran asli merujuk pada pengujian domain terakhir.

Eksperimen lanjutan tersedia dalam [p8_04](notebooks/p8_04.ipynb), [p8_05](notebooks/p8_05.ipynb) dan [p8_06](notebooks/p8_06.ipynb) dengan [modul komputasi bersama](notebooks/p8_followup.py). Setiap direktori keluaran berisi identitas data (SHA-256), konfigurasi, jumlah observasi, ambang dan matriks kebingungan per tahap, skor per seed, serta selisih berpasangan. [Laporan pendamping](notebooks/hasil_p8_04_06.md) merangkum seluruh konfigurasi. Keluaran ini memisahkan pengukuran ulang pada data lokal penuh dari kondisi label terbatas.


[Pembandingan Re-Fed-MLP](notebooks/p8_07.ipynb) dan [uji urutan domain](notebooks/p8_08.ipynb) memakai [modul simulasi](notebooks/p8_sensitivity.py), [pemilihan sampel](notebooks/p8_refed.py) dan data lokal yang diperiksa terhadap hash p8_05. Keluaran mencakup [komposisi buffer](notebooks/out_p8_07/p8_07_selection.csv), [kontras metode](notebooks/out_p8_07/p8_07_contrasts.csv) dan [selisih lintas urutan](notebooks/out_p8_08/p8_08_order_effects.csv).

## References

[1] A. Khraisat, A. Alazab, T. Jan, dan A. Gopez, "Survey on federated learning for intrusion detection system," *ACM Comput. Surv.*, 2024, doi: 10.1145/3687124.

[2] J. L. Hernández-Ramos *et al.*, "Intrusion detection based on federated learning: a systematic review," *ACM Comput. Surv.*, vol. 57, 2025, doi: 10.1145/3731596.

[3] A. A. Wardana dan P. Sukarno, "Taxonomy and survey of collaborative intrusion detection system using federated learning," *ACM Comput. Surv.*, 2024, doi: 10.1145/3701724.

[4] E. V. Fedorchenko, E. Novikova, dan A. N. Shulepov, "Comparative review of the intrusion detection systems based on federated learning," *Algorithms*, vol. 15, no. 7, p. 247, 2022, doi: 10.3390/a15070247.

[5] L. Lavaur, Y. Busnel, dan F. Autrel, "Demo: highlighting the limits of federated learning in intrusion detection," *Proc. IEEE ICDCS*, 2024, pp. 1416–1419, doi: 10.1109/ICDCS60910.2024.00135.

[6] J. Xu, C. Li, Y. Zheng, dan Z. Li, "Entente: cross-silo intrusion detection on network log graphs with federated learning," *arXiv:2503.14284*, 2025.

[7] Z. Chen *et al.*, "Intrusion detection for wireless edge networks based on federated learning," *IEEE Access*, vol. 8, pp. 217463–217472, 2020.

[8] J. Mao *et al.*, "FedIn-NID: a federated learning framework for network intrusion detection in large-scale heterogeneous industrial IoT," *IEEE Trans. Inf. Forensics Security*, 2025.

[9] R. Doriguzzi-Corin dan D. Siracusa, "FLAD: adaptive federated learning for DDoS attack detection," *Comput. Secur.*, vol. 138, art. 103661, 2024.

[10] R. Doriguzzi-Corin, S. Cretti, dan D. Siracusa, "Resource-efficient federated learning for network intrusion detection," *Proc. IEEE NetSoft*, 2024.

[11] G. Singh *et al.*, "Sentinel: dynamic knowledge distillation for personalized federated intrusion detection in heterogeneous IoT networks," *arXiv:2510.23019*, 2025.

[12] Y.-C. Lee, W.-C. Chien, dan Y.-C. Chang, "FedDB: a federated learning approach using DBSCAN for DDoS attack detection," *Appl. Sci.*, vol. 14, no. 22, art. 10236, 2024.

[13] M. Khalid *et al.*, "FedCross-VAN: federated cross-domain behavior alignment for VANET intrusion detection," *Trans. Emerg. Telecommun. Technol.*, vol. 37, 2025.

[14] S. Ali, R. Alireza, dan A. Mahmood, "Mist-assisted federated learning for intrusion detection in heterogeneous IoT networks," *arXiv:2511.00271*, 2025.

[15] J. Zhang *et al.*, "Combating exacerbated heterogeneity for robust models in federated learning," *arXiv:2303.00250*, 2023.

[16] S. Saha, M. I. Sayed, M. Faezipour, dan S. Bhatt, "Resilient federated learning for DDoS detection with multi-Krum aggregation," *Proc. IEEE SmartNets*, 2025.

[17] E. M. Ennaji *et al.*, "Adversarially robust federated deep learning models for intrusion detection in IoT," *Indones. J. Electr. Eng. Comput. Sci.*, vol. 37, no. 2, p. 937, 2024.

[18] G. Chandu, T. S. Karthik, dan B. Parag, "Federated learning for distributed IoT security: a privacy-preserving approach to intrusion detection," *IEEE Access*, 2025.

[19] S. K. Ghimire dan S. Lodh, "FedSecIoT: a federated learning framework for collaborative and privacy-preserving botnet detection in IoT with adversarial robustness," *Proc. IEEE SILCON*, 2025.

[20] A. Al Mazroa *et al.*, "FORT-IDS: a federated, optimized, robust and trustworthy intrusion detection system for IIoT security," *Sci. Rep.*, vol. 15, 2025.

[21] S. Saini, A. Chennamaneni, dan B. A. Sawyerr, "A review of the duality of adversarial learning in network intrusion," *arXiv:2412.13880*, 2024.

[22] H. Dadhwal *et al.*, "Benchmarking the adversarial resilience of machine learning models for DDoS detection," *Array*, vol. 29, p. 100664, 2026.

[23] I. Debicha *et al.*, "Adversarial training for deep learning-based intrusion detection systems," *arXiv:2104.09852*, 2021.

[24] "GADoT: GAN-based adversarial training for robust DDoS attack detection," *arXiv:2201.13102*, Jan. 2022, doi: 10.48550/arXiv.2201.13102.

[25] Y. Hu, J. Wu, G. Li, J. Li, dan J. Cheng, "Privacy-preserving few-shot traffic detection against advanced persistent threats via federated meta learning," *IEEE Trans. Netw. Sci. Eng.*, vol. 11, pp. 2549–2560, May 2024, doi: 10.1109/tnse.2023.3304556.

[26] Q. Mao, X. Lin, G. Li, dan J. Li, "FeCoGraph: label-aware federated graph contrastive learning for few-shot network intrusion detection," *IEEE Trans. Inf. Forensics Security*, 2025, doi: 10.1109/tifs.2025.3541890.

[27] K. Yin, J. Zhang, Z. Xia, dan C. Yu, "FedPKT: robust cross-domain few-shot intrusion detection via prototypical knowledge transfer," *IEEE Xplore* (Doc. 11360061).

[28] A. F. I. M. Zainudin, R. Akter, D.-S. Kim, dan J.-M. Lee, "FedDDoS: an efficient federated learning-based DDoS attacks classification in SDN-enabled IIoT networks," *Proc. IEEE ICTC*, Oct. 2022, pp. 1279–1283, doi: 10.1109/ICTC55196.2022.9952610.

[29] K. S., V. Malathi, B. J. Lakshmi, A. V. Sriharsha, T. D. Kumar, dan T. Lakshmibai, "Federated and explainable intrusion detection systems for large-scale heterogeneous networks using ensemble deep learning," *Proc. IEEE ICACRS*, Dec. 2025, pp. 1133–1139, doi: 10.1109/icacrs67045.2025.11324277.

[30] H. B. McMahan, E. Moore, D. Ramage, S. Hampson, dan B. Agüera y Arcas, "Communication-efficient learning of deep networks from decentralized data," *Proc. AISTATS (PMLR 54)*, 2017, pp. 1273–1282, doi: 10.48550/arXiv.1602.05629.

[31] T. Li, A. K. Sahu, M. Zaheer, M. Sanjabi, A. Talwalkar, dan V. Smith, "Federated optimization in heterogeneous networks," *Proc. MLSys*, vol. 2, 2020, pp. 429–450, doi: 10.48550/arXiv.1812.06127.

[32] S. P. Karimireddy, S. Kale, M. Mohri, S. J. Reddi, S. U. Stich, dan A. T. Suresh, "SCAFFOLD: stochastic controlled averaging for federated learning," *Proc. ICML (PMLR 119)*, 2020, pp. 5132–5143, doi: 10.48550/arXiv.1910.06378.

[33] J. Wang, Q. Liu, H. Liang, G. Joshi, dan H. V. Poor, "Tackling the objective inconsistency problem in heterogeneous federated optimization," *Proc. NeurIPS*, vol. 33, 2020, doi: 10.48550/arXiv.2007.07481.

[34] S. J. Reddi *et al.*, "Adaptive federated optimization," *Proc. ICLR*, 2021, doi: 10.48550/arXiv.2003.00295.

[35] M. G. Arivazhagan, V. Aggarwal, A. K. Singh, dan S. Choudhary, "Federated learning with personalization layers," *arXiv:1912.00818*, 2019, doi: 10.48550/arXiv.1912.00818.

[36] J. Kirkpatrick *et al.*, "Overcoming catastrophic forgetting in neural networks," *Proc. Natl. Acad. Sci. U.S.A.*, vol. 114, no. 13, pp. 3521–3526, 2017, doi: 10.1073/pnas.1611835114.

[37] Z. Li dan D. Hoiem, "Learning without forgetting," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 40, no. 12, pp. 2935–2947, 2018, doi: 10.1109/TPAMI.2017.2773081.

[38] D. Rolnick, A. Ahuja, J. Schwarz, T. Lillicrap, dan G. Wayne, "Experience replay for continual learning," *Adv. Neural Inf. Process. Syst. (NeurIPS)*, 2019, doi: 10.48550/arXiv.1811.11682.

[39] J. Yoon, W. Jeong, G. Lee, E. Yang, dan S. J. Hwang, "Federated continual learning with weighted inter-client transfer," *Proc. ICML*, 2021, doi: 10.48550/arXiv.2003.03196.

[40] Y. Ma, Z. Xie, J. Wang, K. Chen, dan L. Shou, "Continual federated learning based on knowledge distillation," *Proc. IJCAI*, 2022, pp. 2182–2188, doi: 10.24963/ijcai.2022/303.

[41] Y. Li, Q. Li, H. Wang, R. Li, W. Zhong, dan G. Zhang, “[Towards Efficient Replay in Federated Incremental Learning](https://doi.org/10.1109/CVPR52733.2024.01218),” *Proc. CVPR*, 2024.

[42] H. Yu dkk., “[Robust Personalized Federated Continual Learning via Explainable Multi-Granularity Prompt](https://doi.org/10.1109/TPAMI.2026.3711828),” *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 48, no. 11, hlm. 13984–14001, 2026.

[43] N. Fathima A H, A. Khraisat, S. Ibrahim S P, dan G. Li, “[Adaptive memory replay for network intrusion detection: Tackling data drift and catastrophic forgetting](https://doi.org/10.1016/j.comnet.2025.111712),” *Computer Networks*, 2025.

[44] O. Delgado, H. Kang, U. Lam, J. T. Seo, dan D. D. Kim, “[Continual learning for adaptive IoT network intrusion detection via domain-incremental learning methods](https://doi.org/10.1016/j.asoc.2026.116022),” *Applied Soft Computing*, vol. 203, art. 116022, 2026.
