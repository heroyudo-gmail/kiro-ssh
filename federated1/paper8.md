# Worst-Client-Aware and Personalized Federated Learning for Heterogeneous Network Intrusion Detection

**Judul bahasa Indonesia**

Pembelajaran Federatif Terpersonalisasi yang Memperhatikan Kinerja Klien Terlemah untuk Deteksi Intrusi pada Jaringan Heterogen

**Penulis:** Hero Yudo Martono, Iwan Syarif, Ferry Astika Saputra (Politeknik Elektronika Negeri Surabaya).

---

## Abstrak

Dalam deteksi intrusi lintas jaringan, kenaikan kinerja rata-rata dapat menyembunyikan penurunan pada klien tertentu. Kami membandingkan 13 strategi pada empat klien yang mewakili CIC-IDS2017, CSE-CIC-IDS2018, CIC-DDoS2019, dan UNSW-NB15. Kami mengusulkan WCA-FedAvg untuk membobot pembaruan model global menurut kinerja validasi dan ukuran data, serta FedPer-Cal untuk memadukan lapisan masukan lokal dan global sebelum mengoptimalkan ambang keputusan tiap klien. Evaluasi menggunakan empat agregasi Matthews correlation coefficient (MCC) dan lima seed. Pada data latih penuh, WCA-FedAvg meningkatkan MCC klien terlemah dari 0.4311 menjadi 0.4899 dibandingkan FedAvg (p terkoreksi Holm 0.0310). Karena ablasi belum dilakukan, belum diketahui apakah peningkatan itu berasal dari pembobotan berbasis MCC atau dari pembobotan akar ukuran data. Selisih terhadap FedNova belum signifikan pada taraf 5%. Pelatihan lokal per klien menghasilkan Mean MCC tertinggi (0.8308). Ketika setiap klien menggunakan 1% data latih dengan set validasi berlabel tetap penuh, FedPer-Cal mencapai Worst-Client MCC 0.5112 dibandingkan 0.2161 untuk pelatihan lokal, sedangkan Mean MCC keduanya hampir sama (0.6467 dan 0.6454). Peningkatan terutama terlihat pada klien terlemah. Karena pembanding lokal memakai ambang tetap dan akses terhadap label validasi berbeda antarstrategi, manfaat personalisasi belum dapat dipisahkan dari optimasi ambang, dan hasil ini belum menunjukkan keunggulan pada anggaran label total yang sama. Seluruh hasil berlaku untuk representasi F76P dan lima seed.

**Kata kunci:** federated learning; deteksi intrusi jaringan; personalisasi; heterogenitas klien; Matthews correlation coefficient.

---

## 1. Introduction

Federated learning (FL) memungkinkan organisasi melatih sistem deteksi intrusi jaringan (NIDS) secara kolaboratif sambil mempertahankan data lalu lintas mentah di lokasi masing-masing [1–4]. Namun, organisasi yang mempertimbangkan model bersama perlu mengetahui dampaknya pada jaringan mereka sendiri. Metrik gabungan memberi pengaruh lebih besar kepada jaringan dengan lebih banyak aliran uji, sehingga penurunan kinerja pada satu klien dapat tertutup oleh keberhasilan pada klien lain [4], [5].

Heterogenitas pada node-node jaringan terdistribusi memiliki setidaknya empat sumber. (i) **Heterogenitas fitur**: node jaringan memakai ekstraktor berbeda (CICFlowMeter versus Argus/Bro), sehingga fitur bersama menyusut menjadi beberapa kolom. (ii) **Heterogenitas skala**: fitur yang sama memiliki rentang berbeda di tiap node jaringan, sehingga cara data dinormalisasi mengubah kesimpulan. (iii) **Heterogenitas label**: rasio serangan sangat berbeda antar-node jaringan. (iv) **Heterogenitas ketahanan**: pertahanan yang seragam tidak memengaruhi semua node jaringan dengan cara yang sama.

Keputusan operasional pertama adalah apakah seluruh jaringan harus menggunakan bobot model yang sama. Jika setiap jaringan dapat menyimpan model sendiri, pelatihan lokal per klien menjadi pembanding yang relevan. Jika hanya satu model dapat dipelihara, pertanyaannya adalah seberapa besar peningkatan pada klien terlemah dapat dicapai dan klien mana yang mengalami penurunan.

Kami mengusulkan dua strategi untuk kedua kondisi tersebut. **WCA-FedAvg** mengubah bobot agregasi berdasarkan MCC validasi dan ukuran data lokal. **FedPer-Cal** mempertahankan sebagian parameter masukan lokal dan mengoptimalkan ambang keputusan per klien (*threshold optimization*, bukan kalibrasi probabilitas). Kami membandingkan 13 strategi pada empat dataset dengan arsitektur yang sama. Analisis berfokus pada MCC klien terlemah, disertai rata-rata antarklien dan dua ukuran gabungan untuk menilai konsekuensinya bagi jaringan lain.

**Kontribusi ilmiah.** Makalah ini memberikan empat kontribusi. (1) *Benchmark terkontrol* 13 strategi (baseline non-FL, strategi global lanjutan, dan strategi personalisasi) pada empat klien lintas-ekstraktor dengan arsitektur, praproses, dan anggaran pelatihan yang sama, dilaporkan dengan empat agregasi MCC termasuk Worst-Client MCC. (2) *WCA-FedAvg*, aturan agregasi satu model global yang membobot klien menurut MCC validasi dan akar ukuran data; ia berupa heuristik tanpa jaminan teoretis, dan ablasi yang memisahkan komponen-komponennya belum dilakukan. (3) *FedPer-Cal*, strategi personalisasi yang memadukan pencampuran lunak lapisan masukan dengan optimasi ambang keputusan per klien; manfaat personalisasi belum dipisahkan dari optimasi ambang. (4) *Bukti empiris tentang kapan federasi bermanfaat*: perbandingan dengan pelatihan lokal pada data latih yang dikurangi, uji klien tanpa serangan pada data latih, ketahanan terhadap PGD per klien, dan benchmark transport S3 untuk volume dan waktu pertukaran parameter. Kontribusi (2) dan (3) diposisikan terhadap metode peka-keadilan dan personalisasi yang sudah ada (Bagian 2), tetapi belum dibandingkan langsung dengannya.

---

## 2. Related Work

*FL untuk deteksi intrusi dan masalah metrik evaluasi.* Federated learning (FL) memungkinkan organisasi melatih sistem deteksi intrusi (NIDS) secara kolaboratif tanpa mengeluarkan lalu lintas mentah dari jaringan lokal [1–4]. Sejak diperkenalkannya FedAvg [30], berbagai varian optimasi dan agregasi telah dikembangkan untuk meningkatkan efisiensi dan akurasi deteksi pada jaringan terdistribusi, DDoS, dan IoT [7–10], [28], [29]. Meskipun demikian, sebagian besar studi mengevaluasi model pada partisi dari satu dataset yang sama dan hanya melaporkan akurasi atau F1 secara gabungan (*pooled*). Pada trafik intrusi yang sangat tidak seimbang, akurasi dapat menyesatkan dan skor gabungan menutupi kegagalan pada klien minoritas.

*Heterogenitas klien, adaptasi serangan langka, dan personalisasi.* Ketika FL diterapkan lintas jaringan atau lintas dataset, performa model global menurun tajam akibat perbedaan distribusi kelas, skala fitur, dan ekstraktor fitur [5]. Untuk mempertahankan satu model global bersama di tengah data non-IID, literatur mengusulkan koreksi *client drift* dan optimasi heterogen seperti FedProx [31], SCAFFOLD [32], FedNova [33], dan FedAdam [34], serta klasterisasi klien [12], penyelarasan graf dan perilaku [6], [13], dan desain hierarkis [14]. Selain itu, pendekatan *few-shot* dan *meta-learning* terdistribusi seperti *federated meta-learning* [25], pembelajaran kontras graf [26], dan transfer prototipe [27] dirancang untuk mendeteksi serangan langka atau *zero-shot*. Di sisi lain, pendekatan *personalized FL* seperti pemisahan lapisan lokal-global pada FedPer [35], distilasi pengetahuan dinamis [11], *fine-tuning* lokal, dan penyesuaian *threshold* per klien berupaya menyesuaikan model bagi tiap node jaringan. Namun, perbandingan terkontrol antara varian agregasi global lanjutan dan strategi personalisasi di bawah satu protokol normalisasi dan arsitektur yang sama masih jarang dilakukan.

*Metode FL peka-keadilan dan personalisasi terkini.* Di luar koreksi *client drift*, beberapa metode menargetkan klien terlemah atau memberi tiap klien model sendiri. q-FFL (dengan algoritma q-FedAvg) memberi bobot lebih besar pada klien yang kerugiannya lebih tinggi, dan Agnostic FL mengoptimalkan campuran terburuk dari distribusi klien [36], [37]. Keduanya memakai kerugian pelatihan, sedangkan WCA-FedAvg memakai MCC validasi dan ukuran data, sehingga kedekatan gagasan dan kebaruan relatifnya hanya dapat dibuktikan lewat perbandingan langsung yang belum kami lakukan. Pada sisi personalisasi, Ditto melatih model personal yang diregularisasi terhadap model global dan dibingkai sebagai pendekatan adil serta tangguh [38], FedRep membagi representasi bersama dan kepala lokal [39], dan FedBN mempertahankan normalisasi batch lokal untuk fitur non-IID [40]; survei personalized FL merangkum keluarga ini [41]. FedPer-Cal berbeda dalam dua hal: ia mempersonalisasi lapisan masukan secara lunak (bukan kepala atau seluruh model) dan memilih ambang per klien. Namun keunggulannya atas Ditto atau FedRep belum ditunjukkan, sehingga keduanya perlu ditambahkan sebagai baseline (Bagian 6.2). Celah yang dituju makalah ini adalah belum adanya perbandingan terkontrol pada NIDS lintas-ekstraktor yang menjadikan MCC klien terlemah sebagai metrik utama untuk strategi global lanjutan, personalisasi, dan peka-keadilan; tinjauan kami terbatas dan bukan tinjauan sistematis.

*Ketahanan adversarial yang tidak seragam antar-klien.* Selain heterogenitas data dan fitur, FL-NIDS terdistribusi rentan terhadap serangan *evasion* di ruang fitur maupun pembaruan jahat pada proses agregasi. Literatur telah mengusulkan pertahanan berbasis *adversarial training* (termasuk berbasis GAN pada GADoT [24]), agregasi robust seperti Multi-Krum, serta kerangka FL tepercaya [15–20], sementara kajian benchmark adversarial menyoroti adanya *trade-off* antara akurasi bersih dan ketahanan [21–23]. Yang belum banyak diuji adalah dampak heterogenitas terhadap pertahanan tersebut: penerapan *adversarial training* yang seragam pada satu model global dapat menaikkan ketahanan satu klien namun justru merusak performa klien lain yang memiliki ruang fitur dan rasio serangan berbeda.

*Pertanyaan penelitian.* Tabel 1 merangkum perbedaan cakupan studi. Perbandingan numerik dalam penelitian ini menggunakan hasil yang diperoleh pada protokol yang sama.

1. **RQ1.** Bagaimana kinerja FedAvg pada setiap klien dibandingkan dengan model lokal masing-masing?
2. **RQ2.** Strategi global dan personalisasi mana yang menghasilkan MCC klien terlemah tertinggi, dan bagaimana dampaknya terhadap rata-rata antarklien?
3. **RQ3.** Bagaimana hasil berubah ketika jumlah sampel untuk pembaruan bobot dikurangi atau seluruh serangan dikeluarkan dari data latih satu klien?
4. **RQ4.** Bagaimana kinerja strategi yang diuji pada data bersih dan pada uji ketahanan di ruang fitur?
5. **RQ5.** Berapa volume pertukaran parameter dan waktu transport melalui Amazon S3 untuk empat klien simulasi?

*Tabel 1. Perbandingan cakupan studi FL-NIDS heterogen dan personalisasi terkait (tidak diperbandingkan langsung karena perbedaan dataset dan metrik).*

| Studi | Fokus Metode | Lintas-Ekstraktor | Metrik MCC & Worst-Client | Data terbatas / transfer | Uji Adversarial | Transport cloud |
|---|---|---|---|---|---|---|
| Lavaur dkk. [5] | FedAvg non-IID | Tidak (skema seragam) | Tidak (Acc./F1) | Tidak | Ya (update jahat) | Tidak |
| Entente [6] | ACS + graph sketch | Tidak (log seragam) | Tidak (AP/AUC/ASR) | Tidak | Tidak | Tidak |
| FLAD [9] | Adaptive FedAvg | Tidak (1 dataset) | Tidak (F1/TPR) | Tidak | Tidak | Tidak |
| Sentinel [11] | Dynamic KD | Tidak (skema seragam) | Tidak (Acc./F1) | Tidak | Tidak | Tidak |
| FedCross-VAN [13] | Behavior alignment | Terbatas (VANET) | Tidak | Tidak | Tidak | Tidak |
| GADoT [24] | GAN adv. training | Tidak (1 dataset) | Tidak | Tidak | Ya | Tidak |
| FedPKT [27] | Prototypical transfer | Lintas-domain | Tidak | Ya (few-shot) | Tidak | Tidak |
| **Studi ini** | **WCA-FedAvg & FedPer-Cal** | **Ya (4 dataset, 2 ekstraktor)** | **Ya (4 metrik MCC)** | **Ya (1%–20% & 0-attack)** | **Ya (PGD)** | **Ya (benchmark transport S3)** |

---

## 3. Problem Setting and Evaluation Protocol

### 3.1 Heterogeneous Clients

Kami menyimulasikan **empat klien** yang masing-masing memegang satu dataset: CIC-IDS2017 (**2017**), CSE-CIC-IDS2018 (**2018**), dan CIC-DDoS2019 (**2019**) yang diekstrak dengan CICFlowMeter (76 fitur bersama), serta UNSW-NB15 (**15**) yang diekstrak dengan Argus/Bro (sembilan fitur yang selaras dengan klien CIC dari total 42 fitur aslinya). Rasio serangan dan pola lalu lintas sangat berbeda antar-node (Tabel 2).

*Tabel 2. Jumlah aliran setelah pembersihan dan pemisahan validasi berstrata 10%.*

| Node | Dataset | Extractor | Features (Raw $\to$ Used) | Train Flows | Validasi | Test Flows | Attack Ratio (Test) |
|---|---|---|---|---| --- |---|---|
| **2017** | CIC-IDS2017 | CICFlowMeter | 76 $\to$ 76 | 24,096 | 2,677 | 43,141 | 0.132 |
| **2018** | CSE-CIC-IDS2018 | CICFlowMeter | 76 $\to$ 76 | 24,476 | 2,720 | 43,087 | 0.192 |
| **2019** | CIC-DDoS2019 | CICFlowMeter | 76 $\to$ 76 | 10,930 | 1,215 | 15,950 | 0.588 |
| **15** | UNSW-NB15 | Argus/Bro | 42 $\to$ 9 | 15,245 | 1,694 | 24,652 | 0.508 |

*(Catatan Tabel 2: jumlah aliran latih `2019` turun ke `10,930` karena tingginya duplikasi aliran refleksi DDoS yang dibersihkan pada tahap deduplikasi.)*

<p align="center">
  <img src="figure/fig_feature_alignment.png" alt="Penyelarasan Sembilan Fitur Inti Lintas Ekstraktor" width="88%"/><br/>
  <em>Gambar 1. Penyelarasan sembilan fitur inti antara CICFlowMeter (76 fitur) dan Argus/Bro (42 fitur).</em>
</p>

<p align="center">
  <img src="figure/fig_fl_architecture.png" alt="Arsitektur Sistem Federated Learning Lintas-Jaringan" width="90%"/><br/>
  <em>Gambar 2. Arsitektur Federated Learning heterogen pada empat node.</em>
</p>

Seperti ditunjukkan pada Gambar 1 dan Gambar 2, ketiga klien CIC (`2017`, `2018`, dan `2019`) mengekstrak 76 fitur menggunakan CICFlowMeter, sedangkan klien `15` (UNSW-NB15) hanya memiliki 9 fitur selaras (*duration*, jumlah dan volume paket maju/mundur, rata-rata ukuran paket maju/mundur, serta *src/dst load*) dari 42 fitur asli Argus/Bro. Simulasi pelatihan menggunakan partisi terpisah per klien. Pengukuran transport S3 dilakukan secara terpisah dari pelatihan (Bagian 5.6).

Untuk representasi input lintas-ekstraktor, kami mengadopsi tampilan *zero-padded* (**F76P**, 77 fitur: 76 fitur CICFlowMeter dengan nilai nol pada 67 fitur khusus-CIC untuk node `15` ditambah satu indikator sumber bernilai 1 untuk CIC dan 0 untuk UNSW) sebagai skema eksperimen utama agar kekayaan fitur klien CIC tetap terjaga sekaligus tetap menyediakan irisan sembilan fitur inti yang selaras (**F9**, Tabel 3). Indikator ini membedakan keluarga ekstraktor, tetapi tidak membedakan ketiga klien CIC satu sama lain.

*Tabel 3. Penyelarasan sembilan fitur inti lintas ekstraktor (tanpa konversi satuan sebelum normalisasi lokal).*

| Fitur Inti | CICFlowMeter (`2017/2018/2019`) | Argus/Bro (`15` / UNSW) | Satuan CIC / UNSW | Status Padanan |
|---|---|---|---|---|
| `duration` | `Flow Duration` | `dur` | mikrodetik / detik | Besaran sama, satuan berbeda ($\sim 10^6\times$) |
| `fwd_pkts` | `Tot Fwd Pkts` | `spkts` | paket / paket | Eksak |
| `bwd_pkts` | `Tot Bwd Pkts` | `dpkts` | paket / paket | Eksak |
| `fwd_bytes` | `TotLen Fwd Pkts` | `sbytes` | byte / byte | Eksak |
| `bwd_bytes` | `TotLen Bwd Pkts` | `dbytes` | byte / byte | Eksak |
| `fwd_mean` | `Fwd Pkt Len Mean` | `smean` | byte / byte | Eksak |
| `bwd_mean` | `Bwd Pkt Len Mean` | `dmean` | byte / byte | Eksak |
| `src_load` | `Flow Byts/s` | `sload` | byte/s 2-arah / bit/s maju | Proksi (arah & satuan berbeda) |
| `dst_load` | `Bwd Pkts/s` | `dload` | paket/s / bit/s | Proksi (besaran berbeda) |

### 3.2 Evaluation Protocol

Untuk setiap klien, jumlah aliran dibatasi hingga 30.000 pada partisi latih awal dan 50.000 pada partisi uji sebelum pembersihan dan pemisahan validasi. Setelah transformasi *signed-log*, rata-rata dan simpangan baku dihitung pada partisi latih lokal dan digunakan kembali untuk validasi serta pengujian. CIC-DDoS2019 menggunakan pemisahan berdasarkan hari pengambilan data (01-12 untuk latih dan 03-11 untuk uji). Pada RQ3, subsampling dilakukan setelah normalisasi sehingga statistik tersebut tetap berasal dari partisi latih penuh.

Sebagai metrik dasar untuk lalu lintas intrusi yang tidak seimbang, *Matthews Correlation Coefficient* (MCC) dihitung dari kombinasi empat komponen *confusion matrix* $\mathbf{C} = (\text{TP}, \text{TN}, \text{FP}, \text{FN})$—yakni *True Positive* ($\text{TP}$), *True Negative* ($\text{TN}$), *False Positive* ($\text{FP}$), dan *False Negative* ($\text{FN}$):

$$\text{MCC}(\mathbf{C}) = \frac{\text{TP}\cdot\text{TN} - \text{FP}\cdot\text{FN}}{\sqrt{(\text{TP}+\text{FP})(\text{TP}+\text{FN})(\text{TN}+\text{FP})(\text{TN}+\text{FN})}}$$

MCC berada pada rentang −1 hingga +1. Nilai +1 menunjukkan klasifikasi sempurna. Nilai 0 juga dapat muncul ketika model memprediksi satu kelas untuk seluruh sampel dan penyebut nol diperlakukan sebagai MCC nol.

Untuk mengukur kinerja secara adil pada $K=4$ node (masing-masing memiliki *confusion matrix* $\mathbf{C}_k = (\text{TP}_k, \text{TN}_k, \text{FP}_k, \text{FN}_k)$ dan jumlah sampel uji $N_k$), kami menurunkan **4 Metrik MCC** yang mengukur empat sisi berbeda:
1. **Mean MCC** $=\frac{1}{K}\sum_{k=1}^{K}\text{MCC}(\mathbf{C}_k)$ — rata-rata aritmetika antar-node dengan hak suara setara (`1:1:1:1`).
2. **Worst-Client MCC** $=\min_{k}\text{MCC}(\mathbf{C}_k)$ — kinerja terendah di antara empat klien pada satu seed.
3. **Balanced Pooled MCC** $=\text{MCC}\!\left(\sum_{k=1}^{K}\frac{\mathbf{C}_k}{N_k}\right)$ — performa gabungan jaringan setelah porsi *confusion matrix* tiap klien disetarakan.
4. **Pooled MCC** $=\text{MCC}\!\left(\sum_{k=1}^{K}\mathbf{C}_k\right)$ — performa gabungan murni per *flow* (diagnostik pembanding studi FL konvensional).

Kami menghitung keempat metrik untuk setiap seed sebelum merata-ratakannya. Klien dengan MCC terendah dapat berbeda antar-seed. Karena itu, rata-rata minimum per seed dapat lebih rendah daripada nilai minimum dari rata-rata per klien, seperti pada Local-best di Tabel 5.

### 3.3 Data Preparation, Cleaning, and Overlap Audit

Praproses tiap klien dijalankan dengan urutan berikut; statistik normalisasi dihitung dari partisi latih saja.

1. **Sumber dan label.** Label dibinarkan (benign 0, serangan 1) dan nilai tak hingga dijadikan hilang. Klien `2017`, `2018`, dan `15` memakai berkas hasil persiapan studi pendahulu kami: CIC-IDS2017 dan CSE-CIC-IDS2018 dengan 76 fitur CICFlowMeter dan split acak terstratifikasi 70/30, serta UNSW-NB15 dengan sembilan fitur selaras dan partisi resmi latih/uji. Klien `2019` disiapkan khusus untuk makalah ini dari CSV CIC-DDoS2019: hari 01-12 sebagai latih dan hari 03-11 sebagai uji, dengan 76 fitur yang sama dengan CIC-IDS2017, tiap berkas CSV dibatasi 30,000 baris (hingga separuhnya benign), lalu disubsampel terstratifikasi ke 100,000 aliran latih dan 300,000 aliran uji.
2. **Imputasi.** Nilai hilang diimputasi dengan median fitur. Pada klien `2019`, median dihitung dari data latih saja. Pada klien `2017` dan `2018`, median berasal dari persiapan sebelumnya yang menghitungnya dari seluruh data klien sebelum split latih/uji (tanpa label), sehingga median memuat aliran uji; UNSW tidak memiliki nilai hilang. Penyimpangan dari praktik latih-saja ini tidak diukur ulang pada empat klien di sini; pada pipeline tiga klien yang serupa, uji ulang imputasi latih-saja mengubah MCC gabungan (pooled) paling besar 0.0149 pada lima seed. Angka ini tidak otomatis berlaku untuk empat klien di sini, yang memakai batas data dan pipeline berbeda.
3. **Pembatasan jumlah.** Sampel acak tanpa stratifikasi hingga 30,000 aliran latih dan 50,000 aliran uji per klien (satu generator acak dengan seed 0, diundi berurutan untuk `2017`, `2018`, `2019`, dan `15`).
4. **Deduplikasi latih.** Duplikat persis pada seluruh fitur mentah (hash 64-bit per baris, label tidak termasuk kunci) dibuang pada partisi latih dan hanya kemunculan pertama dipertahankan.
5. **Pembersihan uji dan audit tumpang tindih latih-uji.** Pada partisi uji, duplikat internal dibuang (kemunculan pertama dipertahankan) dan setiap aliran uji yang identik dengan salah satu aliran latih klien yang sama dibuang. Tumpang tindih latih-uji dalam klien dengan demikian dihilangkan, bukan hanya diukur. Jumlah aliran yang dibuang per tahap tidak dicatat pada eksperimen utama; yang dilaporkan hanya ukuran akhir (Tabel 2).
6. **Validasi dan normalisasi.** Sebesar 10% partisi latih bersih diambil berstrata menurut kelas (seed 0) sebagai validasi. Transformasi *signed-log* diikuti z-score memakai rata-rata dan simpangan baku partisi latih klien itu sendiri (setelah pemisahan validasi), dan statistik yang sama dipakai untuk validasi serta uji.

Tumpang tindih lintas klien (misalnya CIC-IDS2017 dan CSE-CIC-IDS2018) tidak diaudit pada makalah ini, dan duplikat hampir-sama tidak diperiksa. Hasil karenanya tidak boleh dibaca sebagai bebas dari semua bentuk kebocoran data, dan protokol praproses ini belum sepenuhnya bersih: imputasi latih-saja untuk klien `2017` dan `2018` serta audit lintas klien termasuk pekerjaan lanjutan yang diperlukan (Bagian 6.2).

---

## 4. Global, Personalization, and Proposed Strategies Under Study

Untuk memastikan perbandingan yang adil, seluruh strategi memakai arsitektur jaringan saraf (*Multilayer Perceptron*, MLP) yang identik: $d \to 128 \to 64 \to 1$, dengan $d$ adalah jumlah fitur input ($d=9$ pada **F9** dan $d=77$ pada **F76P**). Secara struktur, model ini terdiri atas tiga lapis bobot: lapisan pertama ($W_1$) yang menerjemahkan fitur lalu lintas mentah, lapisan tersembunyi ($W_2$) yang mengekstrak pola serangan, serta lapisan keluaran ($W_3$) yang menghasilkan probabilitas serangan pada rentang $[0,1]$. Semua node melakukan pra-pemrosesan *signed-log* dan *z-score* lokal, lalu berlatih menggunakan optimizer Adam ($\text{lr}=10^{-3}$) selama 30 ronde dengan 1 epoch lokal per ronde.

Dalam simulasi FL, tiap klien memperbarui model pada partisi lokal. Server mengagregasi parameter yang dibagikan dan, untuk WCA-FedAvg, menggunakan skor validasi per klien. Strategi personalisasi dapat menyimpan parameter atau ambang keputusan yang berbeda untuk setiap klien.

### 4.1 Baseline Non-FL dan Strategi Global

Model global menggunakan satu himpunan bobot tanpa memilih model berdasarkan identitas klien. Inferensi tetap memerlukan statistik normalisasi lokal dan indikator ekstraktor F76P.

1. **Local-routed (Tanpa Kolaborasi):** setiap node berlatih sendiri-sendiri dan hanya menguji lalu lintas jaringannya sendiri pada model miliknya (tidak berbagi pengetahuan serangan dengan node lain).
2. **Local-best.** Pada setiap seed, model lokal dengan rata-rata MCC validasi tertinggi di empat klien dipilih untuk menguji seluruh jaringan. Pemilihan ini membutuhkan evaluasi lintas klien.
3. **Centralized.** Seluruh partisi latih digabungkan untuk melatih satu model. Hasilnya menjadi acuan empiris ketika data dapat dipusatkan.
4. **FedAvg (*Federated Averaging* — Baseline Standar) [30]:** server merata-ratakan seluruh bobot ($W_1, W_2, W_3$) dari keempat node secara tertimbang sesuai jumlah data latih masing-masing ($n_k / N$).
5. **FedProx [31]:** mirip dengan FedAvg, namun saat latihan lokal ditambahkan suku proksimal ($\mu=0.01$) agar bobot lokal tiap node tidak melenceng terlalu jauh dari model global (mengurangi *client drift*, yakni kecenderungan model lokal menyimpang karena perbedaan distribusi data).
6. **SCAFFOLD [32]:** memperbaiki *client drift* menggunakan variabel koreksi arah gradien (*control variate*) di sisi server dan klien agar pembaruan tiap node tetap searah menuju titik optimal bersama. Implementasi kami memakai penaksir variabel kontrol "Option II" dari makalah asli dengan laju server 1, tetapi pembaruan lokalnya memakai Adam (lihat catatan pada Bagian 5.3).
7. **FedNova [33]:** menormalkan besar langkah pembaruan lokal tiap node sebelum dirata-ratakan di server, sehingga node dengan jumlah *batch* lebih banyak tidak mendistorsi arah agregasi.
8. **FedAdam [34]:** mengganti rata-rata sederhana di server dengan pembaruan adaptif bergaya optimizer Adam (memanfaatkan momentum dan laju belajar adaptif di tingkat server) agar konvergensi lebih stabil pada data heterogen.

### 4.2 Strategi Personalisasi

Strategi pada subbab ini memberikan model atau batas keputusan (*operating point*) yang disesuaikan bagi masing-masing node:

9. **FedPer (varian lapisan masukan, diadaptasi dari [35]):** membagi lapisan model menjadi dua: lapisan pertama ($W_1$, penerjemah fitur) disimpan pribadi di tiap node dan tidak pernah dikirim ke server, sedangkan lapisan atas ($W_2, W_3$) digabungkan seperti FedAvg untuk berbagi pengetahuan serangan.
10. **FedAvg + FT (*Local Fine-Tuning*):** menjalankan FedAvg selama 30 ronde terlebih dahulu, lalu setiap node melatih ulang model global selama tiga epoch dengan laju belajar 0.0002.
11. **FedAvg + Thresh (*Per-Client Threshold Optimization*):** mempertahankan bobot model global FedAvg tanpa perubahan, namun setiap node mencari ambang batas keputusan optimal $\tau_k \in [0.1, 0.9]$ (bukan terpaku pada $\tau=0.5$) pada data validasi lokalnya untuk mengatasi pergeseran skor (*score shift*).

### 4.3 Strategi yang Diusulkan (*Proposed Strategies*)

Untuk menjawab dua akar masalah heterogenitas sekaligus—yakni dominasi bobot agregasi oleh node berdata besar dan pergeseran skor keputusan pada node minoritas—kami mengajukan dua strategi ringan yang masing-masing mewakili jalur global dan jalur personalisasi (diilustrasikan pada Gambar 3 dan Algoritma 1):

<p align="center">
  <img src="figure/fig_p7_mechanisms.png" alt="Perbandingan Mekanisme WCA-FedAvg dan FedPer-Cal" width="95%"/><br/>
  <em>Gambar 3. Perbandingan alur kerja dua metode usulan: jalur satu model global (WCA-FedAvg) dan jalur personalisasi (FedPer-Cal).</em>
</p>

12. **WCA-FedAvg (*Worst-Client-Aware FedAvg* — Jalur Satu Model Global):** memodifikasi aturan agregasi FedAvg di sisi server. Pada setiap ronde $t$, sebelum merata-ratakan bobot, setiap klien menghitung $\text{MCC}_k^{\text{val}}$ model global pada data validasinya. Server menggunakan skor tersebut untuk menentukan bobot agregasi berikut.
    $$w_k \propto \left(\max\big(0.05,\; 1 - \max(0, \text{MCC}_k^{\text{val}})\big)\right)^2 \sqrt{n_k}$$
    Untuk ukuran data yang sama, skor validasi yang lebih rendah menghasilkan bobot relatif lebih besar hingga MCC mencapai nol. Skor negatif diperlakukan sama dengan nol. Faktor $\sqrt{n_k}$ mengurangi pengaruh ukuran data dibandingkan pembobotan linear. Nilai 0.05 membatasi faktor sebelum dikuadratkan, sehingga bukan jaminan kontribusi minimum 5% setelah normalisasi. Aturan ini merupakan heuristik dan tidak menjamin peningkatan minimum MCC pada setiap ronde.

13. **FedPer-Cal (*Soft-FedPer dengan Threshold Optimization* — Jalur Personalisasi):** menggabungkan adaptasi lapisan fitur secara lunak (*soft-mixing*) dan optimasi *threshold* keputusan. Alih-alih memutus $W_1$ secara total seperti FedPer (yang berisiko kekurangan informasi saat data lokal sedikit), lapisan pertama tiap node dicampur secara lunak dengan rata-rata global pada setiap ronde:
    $$W_1^{(k)} \leftarrow \alpha\, W_1^{(k)} + (1 - \alpha)\, W_1^{\text{global}}$$
    Kami menetapkan $\alpha=0.7$. Setelah setiap epoch lokal, server menghitung rata-rata parameter berbobot jumlah sampel. Setiap klien mencampur bobot dan bias lapisan pertama dengan rata-rata tersebut serta menggunakan rata-rata global untuk dua lapisan berikutnya. Setelah ronde terakhir, tiap klien memilih ambang dengan MCC validasi tertinggi dari 33 nilai berjarak 0.025 antara 0.1 dan 0.9. Metode tanpa optimasi ambang menggunakan ambang 0.5. Istilah "Cal" pada nama FedPer-Cal merujuk pada pemilihan ambang (*threshold optimization*), bukan kalibrasi probabilitas: skor keluaran model tidak dipetakan ulang agar mencerminkan probabilitas, dan hanya titik potong keputusan yang dipilih untuk memaksimalkan MCC validasi tiap klien. Nama metode dipertahankan agar konsisten dengan gambar dan tabel hasil.

```text
Algoritma 1: Prosedur Pelatihan WCA-FedAvg (Global) dan FedPer-Cal (Personalisasi)
Masukan: K=4 klien dengan data latih-validasi ter-normalisasi lokal, T=30 ronde, alpha=0.7
1. Server menginisialisasi bobot global theta^0 = (W1^0, W2^0, W3^0). Setiap klien memulai dengan salinan theta^0.
2. Untuk setiap ronde t = 1 .. T:
   a. Untuk tiap klien k = 1 .. K secara paralel:
      - Jika WCA-FedAvg: latih salinan theta^(t-1) 1 epoch lokal -> theta_k^t;
        hitung MCC_k^val(theta^(t-1)) pada set validasi lokal.
      - Jika FedPer-Cal: latih model personal hasil ronde sebelumnya selama satu epoch.
        Simpan hasil lokal untuk pencampuran setelah agregasi.
   b. Di server:
      - Jika WCA-FedAvg: hitung w_k = (max(0.05, 1 - max(0, MCC_k^val)))^2 * sqrt(n_k),
        lalu agregasi theta^t <- sum_k (w_k / sum_j w_j) * theta_k^t.
      - Jika FedPer-Cal: agregasi theta_global^t <- sum_k (n_k / N) * theta_k^t.
   c. Untuk FedPer-Cal, tiap klien mencampur lapisan pertama lokal dan global (alpha, 1-alpha),
      lalu mengganti dua lapisan berikutnya dengan hasil agregasi global.
3. Pasca-pelatihan (khusus FedPer-Cal):
   - Tiap klien k memilih tau_k* = argmax_{tau in {0.1, 0.125, ..., 0.9}} MCC(C_k^val(tau)).
Keluaran: Model global tunggal theta^T (WCA-FedAvg) atau pasangan (theta_k^T, tau_k*) (FedPer-Cal).
```

---

## 5. Experimental Setup and Results

### 5.1 Experimental Setup

Eksperimen model dijalankan pada AWS SageMaker ml.m5.2xlarge (8 vCPU, 32 GB RAM) dengan lima seed yang sama untuk setiap strategi (13, 42, 101, 202, 303). Data penuh berarti seluruh partisi latih pada Tabel 2 setelah pembatasan dan pembersihan. Pengukuran S3 merupakan pengujian transport terpisah selama lima ronde di ap-southeast-1.

- **Utama (`p7_01`):** data lokal penuh pada keempat node (13 metode, 5 seed).
- **Pengurangan data latih (p7_02).** Setiap klien menggunakan sampel berstrata sebesar 1%, 5%, atau 20% untuk memperbarui bobot. Validasi dan pengujian tetap penuh. Pada fraksi 1%, CIC-IDS2017 menggunakan sekitar 241 aliran untuk pelatihan dan 2.677 untuk validasi. WCA-FedAvg memanfaatkan label validasi setiap ronde dan FedPer-Cal memanfaatkannya untuk memilih ambang. Local-routed dan FedPer menggunakan ambang tetap.
- **Tanpa serangan pada partisi latih target (p7_02).** Secara bergiliran, satu klien hanya menggunakan aliran normal untuk memperbarui bobot. Tiga klien lainnya tetap menggunakan kedua kelas. Validasi target masih memuat label serangan, dan normalisasi dilakukan sebelum penyaringan.
- **Adversarial (`p7_03`):** PGD *white-box* di ruang fitur ($\epsilon=0.25$, 5 langkah, $\alpha=0.08$); perturbasi hanya dikenakan pada fitur aktif masing-masing klien (tidak menyentuh kolom indikator maupun kolom *zero-pad* UNSW).
- **Transport S3 (p7_04).** Parameter awal diserialisasi sebagai arsip .npz terkompresi. Satu ronde menjumlahkan waktu unggah dan unduh secara berurutan untuk empat klien simulasi. Ini adalah benchmark transport S3, bukan implementasi FL terdistribusi *end-to-end*: pelatihan dan agregasi berjalan dalam satu proses pada satu instans, dan pengukuran tidak mencakup pelatihan terdistribusi, penjadwalan, kegagalan klien, atau latensi antar-lokasi.

*Tabel 4. Ringkasan konfigurasi model, hiperparameter, dan lingkungan uji AWS.*

| Komponen | Nilai / Pengaturan | Keterangan |
|---|---|---|
| Arsitektur jaringan saraf | MLP $77 \to 128 \to 64 \to 1$ | ReLU, output sigmoid, *binary cross-entropy* |
| Optimizer & laju belajar | Adam ($\text{lr}=10^{-3}$), batch `1024` | Presisi `float32`, momen direset tiap ronde FL |
| Anggaran pelatihan | `30` ronde $\times$ `1` epoch lokal | Setara 30 epoch pada `Local-routed` & `Centralized` |
| Benih acak (*seed*) | `{13, 42, 101, 202, 303}` (5 seed) | Uji berpasangan t-test ($df=4$) + koreksi Holm |
| Parameter usulan | `FedPer-Cal`: $\alpha = 0.7$, $\tau_k \in [0.1, 0.9]$ | `WCA-FedAvg`: batas bawah $0.05$, eksponen $2$ |
| Serangan PGD (`p7_03`) | *White-box* $\epsilon=0.25$, 5 langkah, $\alpha_{\text{pgd}}=0.08$ | Hanya pada fitur aktif masing-masing node |
| Infrastruktur cloud | AWS SageMaker `ml.m5.2xlarge`, S3 `ap-southeast-1` | 8 vCPU, 32 GB RAM, payload `.npz` terkompresi |
| FedProx | $\mu = 0.01$ (satu nilai) | Tidak dipilih di validasi pada eksperimen ini |
| SCAFFOLD | Adam lokal $10^{-3}$; variabel kontrol "Option II"; laju server 1 | Lihat Bagian 5.3 |
| FedNova | Normalisasi langkah lokal $\tau_k$; $\tau_{\text{eff}}$ berbobot ukuran data | Tanpa momentum server |
| FedAdam | Server: $\eta_s = 10^{-2}$, $\beta_1 = 0.9$, $\beta_2 = 0.99$, $\epsilon = 10^{-3}$ | Pseudo-gradien: selisih model global dan rata-rata lokal |
| FedAvg + FT | 3 epoch lokal, laju $2 \times 10^{-4}$ | Dari model FedAvg ronde ke-30 |
| Ambang keputusan | Grid 33 nilai antara 0.1 dan 0.9 (selang 0.025) | Dipilih dari MCC validasi per klien |
| Pembatasan data | 30,000 latih dan 50,000 uji per klien; validasi 10% berstrata | Bagian 3.3 |

### 5.2 RQ1. Selisih kinerja model global dan lokal

*Tabel 5. Perbandingan model global dan lokal pada F76P (rata-rata lima seed).*

| Method | 2017 | 2018 | 2019 | 15 | Mean MCC | Worst-Client MCC | Pooled MCC |
|---|---|---|---|---|---|---|---|
| Local-best *(1 model lintas node)* | 0.3837 | 0.2010 | 0.3441 | 0.0373 | 0.2415 | -0.0760 | 0.2206 |
| Local-routed *(model masing-masing)* | 0.9688 | 0.8603 | 0.9415 | 0.5524 | 0.8308 | 0.5524 | 0.8341 |
| FedAvg *(1 model global standar)* | 0.9008 | 0.8332 | 0.7721 | 0.4311 | 0.7343 | 0.4311 | 0.7446 |

Dibandingkan Local-routed, FedAvg menghasilkan MCC lebih rendah pada keempat klien. Selisih rata-rata terbesar terjadi pada CIC-DDoS2019 (0.1694), sedangkan nilai absolut terendah terjadi pada UNSW-NB15 (0.4311). Kedua ukuran ini menjawab pertanyaan berbeda. Klien dengan skor terendah belum tentu mengalami penurunan terbesar terhadap model lokalnya.

### 5.3 RQ2. Perbandingan 13 strategi berdasarkan empat metrik MCC

*Tabel 6. Rata-rata lima seed pada F76P ± setengah lebar interval kepercayaan t 95% (empat derajat kebebasan).*

| Group & Method | Mean MCC | Worst-Client MCC | Balanced Pooled MCC | Pooled MCC |
|---|---|---|---|---|
| Centralized *(acuan terpusat)* | 0.8265 ± 0.0167 | 0.5631 ± 0.0431 | 0.8230 ± 0.0212 | 0.8321 ± 0.0171 |
| Local-routed *(model masing-masing)* | 0.8308 ± 0.0081 | 0.5524 ± 0.0273 | 0.8280 ± 0.0093 | 0.8341 ± 0.0075 |
| **Satu model lintas klien** | | | | |
| Local-best *(lintas klien)* | 0.2415 ± 0.0290 | -0.0760 ± 0.0256 | 0.2075 ± 0.0359 | 0.2206 ± 0.1333 |
| FedAvg *(baseline standar)* | 0.7343 ± 0.0130 | 0.4311 ± 0.0294 | 0.7222 ± 0.0164 | 0.7446 ± 0.0123 |
| FedProx | 0.7304 ± 0.0118 | 0.4412 ± 0.0260 | 0.7230 ± 0.0122 | 0.7389 ± 0.0159 |
| SCAFFOLD (Adam; eksploratif) | 0.2910 ± 0.0671 | -0.0713 ± 0.1322 | 0.3128 ± 0.1139 | 0.2167 ± 0.1271 |
| FedNova | 0.7415 ± 0.0172 | 0.4523 ± 0.0206 | 0.7393 ± 0.0208 | 0.7459 ± 0.0213 |
| FedAdam | 0.7320 ± 0.0208 | 0.4295 ± 0.0220 | 0.7220 ± 0.0205 | 0.7360 ± 0.0253 |
| **WCA-FedAvg *(Usulan 1)*** | 0.7442 ± 0.0054 | 0.4899 ± 0.0157 | 0.7441 ± 0.0059 | 0.7570 ± 0.0056 |
| **Kelompok Personalisasi** | | | | |
| FedPer | 0.8016 ± 0.0137 | 0.4855 ± 0.0232 | 0.7932 ± 0.0167 | 0.8058 ± 0.0115 |
| FedAvg + FT | 0.7726 ± 0.0053 | 0.4572 ± 0.0063 | 0.7647 ± 0.0058 | 0.7815 ± 0.0032 |
| FedAvg + Thresh | 0.7569 ± 0.0207 | 0.4592 ± 0.0357 | 0.7513 ± 0.0284 | 0.7723 ± 0.0220 |
| **FedPer-Cal *(Usulan 2)*** | 0.7848 ± 0.0210 | 0.5017 ± 0.0427 | 0.7808 ± 0.0282 | 0.7980 ± 0.0221 |

*Tabel 7. Rincian MCC per klien untuk ke-13 strategi pada skema F76P (rata-rata 5 seed).*

| Group & Method | Node 2017 | Node 2018 | Node 2019 | Node 15 (UNSW) |
|---|---|---|---|---|
| Centralized *(acuan terpusat)* | 0.9677 | 0.8620 | 0.9130 | 0.5631 |
| Local-routed *(model masing-masing)* | 0.9688 | 0.8603 | 0.9415 | 0.5524 |
| Local-best *(lintas klien)* | 0.3837 | 0.2010 | 0.3441 | 0.0373 |
| FedAvg *(baseline standar)* | 0.9008 | 0.8332 | 0.7721 | 0.4311 |
| FedProx | 0.9003 | 0.7906 | 0.7895 | 0.4412 |
| SCAFFOLD (Adam; eksploratif) | -0.0713 | 0.1633 | 0.7300 | 0.3422 |
| FedNova | 0.8777 | 0.7901 | 0.8458 | 0.4523 |
| FedAdam | 0.9024 | 0.7910 | 0.8050 | 0.4295 |
| **WCA-FedAvg *(Usulan 1)*** | 0.8620 | 0.8221 | 0.8028 | **0.4899** |
| FedPer | **0.9682** | **0.8558** | **0.8970** | 0.4855 |
| FedAvg + FT | 0.9575 | 0.8330 | 0.8428 | 0.4572 |
| FedAvg + Thresh | 0.9352 | 0.8363 | 0.7969 | 0.4592 |
| **FedPer-Cal *(Usulan 2)*** | 0.9551 | 0.8429 | 0.8396 | **0.5017** |

Pada kelompok FL dengan satu model global, WCA-FedAvg menghasilkan rata-rata tertinggi untuk keempat metrik. Selisih Worst-Client MCC terhadap FedAvg sebesar +0.0589 signifikan setelah koreksi Holm (p = 0.0310). Hasil ini menunjukkan WCA-FedAvg lebih baik daripada FedAvg pada Worst-Client MCC, tetapi belum diketahui apakah peningkatan berasal dari pembobotan berbasis MCC atau dari pembobotan akar ukuran data; ablasi belum dilakukan. Terhadap FedNova, selisihnya +0.0376 (p = 0.0502), sedangkan selisih Mean MCC hanya 0.0027. Hasil SCAFFOLD (Mean MCC 0.2910; Worst-Client MCC −0.0713) jauh di bawah metode global lain dan terutama berasal dari skor rendah pada CIC-IDS2017 (−0.0713) dan CSE-CIC-IDS2018 (0.1633). Kami tidak menyimpulkan bahwa SCAFFOLD secara intrinsik buruk pada data ini. Pemeriksaan kode menemukan satu ketidaksesuaian yang dapat menjelaskan hasil tersebut: penaksir variabel kontrol yang dipakai, $c_k^{+} = c_k - c + (x - y_k)/(K\eta)$, diturunkan untuk pembaruan lokal SGD berlaju belajar $\eta$, sedangkan pembaruan lokal di sini memakai Adam ($10^{-3}$, momen direset tiap ronde). Langkah Adam dinormalisasi per koordinat, sehingga $(x - y_k)/(K\eta)$ tidak lagi menaksir rata-rata gradien dan koreksi $g - c_k + c$ dapat didominasi oleh suku variabel kontrol. Ini dugaan yang belum diverifikasi. Hasil SCAFFOLD di sini karenanya harus dibaca sebagai SCAFFOLD yang dipasangkan dengan Adam, bukan SCAFFOLD yang disetel dengan benar; pengujian ulang dengan pembaruan lokal SGD dan penaksir variabel kontrol berbasis gradien adalah pekerjaan lanjutan prioritas. Hingga pengujian itu dilakukan, SCAFFOLD (Adam) dilaporkan sebagai hasil eksploratif, dan kesimpulan tentang keunggulan metode usulan tidak bergantung padanya.

Di antara metode FL, FedPer menghasilkan Mean MCC tertinggi (0.8016). FedPer-Cal menghasilkan Worst-Client MCC tertinggi (0.5017), tetapi selisih terhadap FedPer belum signifikan (p = 0.2898). Pada data penuh, Local-routed dan Centralized sama-sama melampaui seluruh metode FL pada kedua metrik tersebut.

### 5.4 RQ3: Kapan Federasi Mengungguli Pelatihan Lokal?

*Tabel 8. Kinerja menurut fraksi data untuk pembaruan bobot, dengan partisi validasi tetap (rata-rata lima seed).*

| Fraksi | Strategi | Mean MCC | Worst-Client MCC | Balanced Pooled MCC | Pooled MCC |
|---|---|---|---|---|---|
| **1%** | Local-routed | 0.6454 | 0.2161 | 0.6489 | 0.6508 |
| **1%** | FedAvg | 0.3457 | 0.0224 | 0.2844 | 0.3671 |
| **1%** | WCA-FedAvg *(Usulan 1)* | 0.3920 | 0.1116 | 0.3597 | 0.4043 |
| **1%** | FedPer | 0.6398 | 0.1868 | 0.6386 | 0.6379 |
| **1%** | **FedPer-Cal *(Usulan 2)*** | **0.6467** | **0.5112** | **0.6870** | **0.6997** |
| **5%** | Local-routed | **0.6949** | 0.2264 | **0.6854** | **0.6941** |
| **5%** | FedAvg | 0.3942 | -0.0587 | 0.2928 | 0.4264 |
| **5%** | WCA-FedAvg *(Usulan 1)* | 0.4588 | 0.1533 | 0.3980 | 0.4594 |
| **5%** | FedPer | 0.6802 | 0.1972 | 0.6644 | 0.6765 |
| **5%** | **FedPer-Cal *(Usulan 2)*** | 0.6376 | **0.3891** | 0.6367 | 0.6827 |
| **20%** | Local-routed | 0.7670 | 0.4034 | 0.7660 | 0.7697 |
| **20%** | FedAvg | 0.4828 | 0.0493 | 0.3877 | 0.5033 |
| **20%** | WCA-FedAvg *(Usulan 1)* | 0.6317 | 0.3132 | 0.6299 | 0.6466 |
| **20%** | FedPer | 0.7453 | 0.3409 | 0.7394 | 0.7493 |
| **20%** | **FedPer-Cal *(Usulan 2)*** | **0.7691** | **0.6403** | **0.7800** | **0.7992** |

*Tabel 9. Recall / MCC pada klien target ketika hanya aliran normal digunakan untuk pembaruan bobot lokal (rata-rata lima seed).*

| Target Node (0% Serangan Latih) | Local-routed | FedAvg | WCA-FedAvg *(Usulan 1)* | FedPer | FedPer-Cal *(Usulan 2)* |
|---|---|---|---|---|---|
| **cic2017** | 0.0000 / 0.0000 | 0.0001 / -0.0008 | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.0000 / 0.0000 |
| **cic2018** | 0.0000 / 0.0000 | 0.0008 / 0.0155 | 0.0006 / 0.0142 | 0.0000 / 0.0000 | 0.0003 / 0.0095 |
| **cic2019** | 0.0000 / 0.0000 | 0.0131 / -0.1581 | 0.0001 / 0.0001 | 0.0119 / 0.0546 | **0.0482** / 0.0223 |
| **unsw (15)** | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.0005 / 0.0078 |

<p align="center">
  <img src="figure/fig_p7_scarce.png" alt="Kurva Data Langka RQ3" width="92%"/><br/>
  <em>Gambar 4. Kinerja pada variasi fraksi data latih lokal (1%, 5%, 20%, dan 100%).</em>
</p>

Pada fraksi 1%, FedPer-Cal meningkatkan Worst-Client MCC terhadap Local-routed sebesar 0.2952 (p Holm = 0.0072), sedangkan Mean MCC hanya berbeda 0.0013. Perbandingan ini memadukan tiga faktor: personalisasi lapisan masukan, optimasi ambang dari label validasi (Local-routed dan FedPer memakai ambang tetap 0.5), dan pembelajaran bersama. Keunggulan ini karenanya tidak boleh dikaitkan hanya dengan personalisasi. Pada fraksi 1%, CIC-IDS2017 memakai sekitar 241 aliran latih tetapi 2.677 aliran validasi berlabel, sehingga rasio label validasi terhadap latih sangat tinggi. Pada fraksi 20%, selisih Worst-Client MCC mencapai 0.2369 (p Holm = 0.0029). Pada 5%, FedPer-Cal juga menghasilkan minimum tertinggi, tetapi Mean MCC lebih rendah daripada Local-routed (0.6376 dibandingkan 0.6949). Perbandingan 5% bersifat deskriptif.

Pada Tabel 9, recall target tertinggi hanya 0.0482. Pengurangan data secara berstrata mempertahankan kedua kelas, sedangkan penyaringan pada Tabel 9 mengubah komposisi kelas satu klien. Kedua skenario tersebut tidak menentukan persentase minimum label serangan yang diperlukan.

### 5.5 RQ4: Personalisasi dan Ketahanan Adversarial

*Tabel 10. Ketahanan adversarial di bawah serangan PGD white-box ruang fitur (rata-rata 5 seed).*

| Defense Strategy | Clean Mean | Clean Worst / Node 15 | PGD Mean | PGD Worst-Client | PGD Node 15 MCC | PGD Node 15 Recall | Score Shift (15) |
|---|---|---|---|---|---|---|---|
| FedAvg (Clean) | 0.7320 | 0.4419 / 0.4419 | -0.0420 | -0.0970 | -0.0177 | 0.0811 | 0.0000 |
| FedAvg + Uniform Adv | 0.6312 | 0.3488 / 0.3632 | 0.3248 | -0.0933 | 0.1614 | 0.1645 | +0.0109 |
| FedAvg + 1-Client Adv | 0.7054 | 0.4096 / 0.4096 | 0.1735 | -0.1079 | 0.0409 | 0.0966 | -0.0149 |
| **WCA-FedAvg + Adv *(Usulan 1)*** | 0.7048 | 0.4377 / 0.4377 | 0.3064 | -0.0478 | 0.1817 | 0.1899 | +0.0060 |
| FedAvg + Uniform Adv + Thresh | 0.7474 | **0.4957 / 0.4957** | 0.2857 | -0.1780 | **0.2009** | **0.3347** | +0.0109 |
| **FedPer-Cal + Adv *(Usulan 2)*** | **0.7817** | 0.4868 / 0.4868 | **0.5921** | **+0.1953** | 0.1953 | 0.3041 | +0.0153 |

<p align="center">
  <img src="figure/fig_p7_adv.png" alt="Ketahanan Adversarial PGD RQ4" width="92%"/><br/>
  <em>Gambar 5. Ketahanan adversarial di bawah serangan PGD white-box pada enam strategi pertahanan.</em>
</p>

Dalam enam konfigurasi Tabel 10, hanya FedPer-Cal + Adv yang menghasilkan rata-rata PGD Worst-Client MCC positif (0.1953). Dibandingkan FedAvg + Uniform Adv, selisihnya +0.2886 (p Holm = 0.0061). Pada UNSW saja, FedAvg + Uniform Adv + Thresh menghasilkan recall lebih tinggi (0.3347 dibandingkan 0.3041), tetapi rata-rata minimum antarkliennya negatif. Hasil ini berlaku untuk evaluasi ruang fitur yang diuji. Perbandingan antarkonfigurasi tidak memisahkan kontribusi setiap komponen personalisasi.

### 5.6 RQ5. Volume parameter dan waktu transport melalui Amazon S3

*Tabel 11. Ukuran arsip satu arah dan estimasi volume dua arah untuk empat klien. Waktu S3 dilaporkan sebagai rata-rata ± simpangan baku lima ronde.*

| Strategy | Jumlah parameter | Payload / Client (KiB) | Total 4 Nodes / Round (KiB) | S3 Latency / Round (s) |
|---|---|---|---|---|
| FedAvg / FedProx / WCA-FedAvg | 18,305 | 66.83 | 534.65 | 0.237 ± 0.013 |
| SCAFFOLD | 36,610 | 68.02 | 544.12 | 0.235 ± 0.009 |
| FedPer | **8,321** | **30.75** | **245.99** | **0.225 ± 0.013** |
| FedPer-Cal | 18,305 | 66.83 | 534.65 | 0.234 ± 0.012 |

Volume per ronde dihitung dari ukuran arsip satu arah dikalikan dua arah dan empat klien, sebelum pembulatan (1 KiB = 1.024 byte). FedPer hanya mengirim lapisan atas sehingga volumenya 245.99 KiB, dibandingkan 534.65 KiB untuk pertukaran model penuh. Pengukuran WCA-FedAvg memakai arsip yang sama dengan FedAvg dan belum memasukkan pesan skor validasi. Vektor koreksi SCAFFOLD diinisialisasi dengan nol sehingga mudah dikompresi. Ukuran setelah pembaruan dapat berbeda. Waktu 0.225–0.237 detik mencakup transport S3 saja, tanpa pelatihan, agregasi atau sinkronisasi lintas lokasi; angka ini tidak boleh dibaca sebagai waktu ronde FL terdistribusi.

### 5.7 Ringkasan Uji Signifikansi Statistik (Koreksi Holm–Bonferroni)

Kami memasangkan hasil berdasarkan seed dalam setiap skenario dan menghitung selisih metode pertama dikurangi metode kedua dari angka sebelum pembulatan. Uji t berpasangan dua sisi menggunakan lima selisih (df = 4). Koreksi Holm diterapkan pada satu keluarga berisi 11 kontras di Tabel 12 dengan taraf 0.05. Interval kepercayaan 95% dihitung per kontras tanpa koreksi simultan. Perbandingan lain bersifat deskriptif. Kesebelas kontras dipilih untuk menguji klaim utama makalah, yaitu setiap metode usulan terhadap pembanding terdekatnya pada tiap skenario (FL global, data langka, dan adversarial). Kontras ini tidak diregistrasi secara formal sebelum hasil diketahui, sehingga bersifat konfirmatori terbatas; koreksi Holm hanya mengendalikan kesalahan di dalam kesebelas kontras itu dan bukan di seluruh perbandingan yang mungkin. Kontras FedPer-Cal − FedPer pada data penuh dimasukkan walaupun tidak signifikan. Perluasan ke sepuluh seed direncanakan sebelum kesimpulan inferensial dianggap final. Kelima seed mengukur variasi antarulangan pada kumpulan jaringan yang sama. Dengan lima pengamatan, asumsi normalitas selisih sulit dinilai dan hasil inferensial perlu dibaca sebagai indikasi.

*Tabel 12. Selisih berpasangan dan koreksi Holm untuk 11 kontras. Setiap baris menggunakan lima pasangan seed.*

| Skenario & Kontras | Metrik | Selisih Rata-rata ($\Delta$) | Selang Kepercayaan 95% | $p_{\text{raw}}$ | $p_{\text{Holm}}$ |
|---|---|---|---|---|---|
| Data Penuh (`F76P`): `WCA-FedAvg` $-$ `FedAvg` | Worst-Client MCC | +0.0589 | [+0.0259, +0.0919] | 0.007757 | 0.031027 |
| Data Penuh (`F76P`): `WCA-FedAvg` $-$ `FedAdam` | Worst-Client MCC | +0.0604 | [+0.0393, +0.0816] | 0.001364 | 0.008186 |
| Data Penuh (`F76P`): `WCA-FedAvg` $-$ `FedNova` | Worst-Client MCC | +0.0376 | [+0.0082, +0.0671] | 0.023758 | 0.050208 |
| Data Penuh (`F76P`): `FedPer-Cal` $-$ `FedPer` | Worst-Client MCC | +0.0162 | [-0.0208, +0.0533] | 0.289817 | 0.289817 |
| Data Langka 1%: `FedPer-Cal` $-$ `Local-routed` | Worst-Client MCC | +0.2952 | [+0.1994, +0.3909] | 0.001022 | 0.007152 |
| Data Langka 1%: `FedPer-Cal` $-$ `FedPer` | Worst-Client MCC | +0.3244 | [+0.2561, +0.3928] | 0.000191 | 0.001914 |
| Data Langka 20%: `FedPer-Cal` $-$ `Local-routed` | Worst-Client MCC | +0.2369 | [+0.1799, +0.2939] | 0.000322 | 0.002895 |
| Data Langka 20%: `WCA-FedAvg` $-$ `FedAvg` | Mean MCC | +0.1489 | [+0.0887, +0.2092] | 0.002363 | 0.011817 |
| Adversarial PGD: `FedPer-Cal+Adv` $-$ `FedAvg+UnifAdv` | PGD Mean MCC | +0.2673 | [+0.2387, +0.2959] | 0.000013 | 0.000144 |
| Adversarial PGD: `FedPer-Cal+Adv` $-$ `FedAvg+UnifAdv` | PGD Worst-Client | +0.2886 | [+0.2020, +0.3753] | 0.000759 | 0.006071 |
| Adversarial PGD: `WCA-FedAvg+Adv` $-$ `FedAvg+UnifAdv` | Clean Mean MCC | +0.0736 | [+0.0219, +0.1252] | 0.016736 | 0.050208 |

Delapan dari sebelas kontras memenuhi ambang signifikansi setelah koreksi. Dua kontras dengan p terkoreksi 0.0502 memiliki interval individual yang tidak melintasi nol. Perbedaan ini timbul karena koreksi diterapkan pada nilai p saja.

## 6. Discussion and Conclusion

### 6.1 Discussion

**Kinerja minimum dan rata-rata.** Dibandingkan FedAvg, WCA-FedAvg meningkatkan MCC UNSW sebesar 0.0588 dan CIC-DDoS2019 sebesar 0.0307 berdasarkan rata-rata yang dibulatkan pada Tabel 7. Sebaliknya, MCC CIC-IDS2017 turun 0.0388 dan CSE-CIC-IDS2018 turun 0.0111. Kenaikan Mean MCC sebesar 0.0099 merangkum perubahan yang arahnya berbeda. Pengelola jaringan perlu menilai apakah penurunan pada dua klien tersebut dapat diterima.

**Ketersediaan validasi.** Worst-Client MCC FedPer-Cal berubah dari 0.5112 menjadi 0.3891, 0.6403, dan 0.5017 pada fraksi 1%, 5%, 20%, dan 100%. Pola ini tidak monoton. Fraksi 20% menghasilkan nilai tertinggi yang diamati, tetapi data tersebut belum menetapkan ukuran pelatihan optimum. Ketika data latih berkurang, jumlah label validasi relatif terhadap sampel latih meningkat. Karena model lokal pembanding menggunakan ambang tetap, selisih yang diamati mencakup manfaat potensial optimasi ambang sekaligus pembelajaran bersama.

*Tabel 13. Pertimbangan pemilihan strategi berdasarkan hasil pada empat klien penelitian.*

| Kondisi Operasional Jaringan | Strategi yang Direkomendasikan | Alasan Empiris Utama |
|---|---|---|
| Satu model global dengan normalisasi lokal | WCA-FedAvg | Minimum tertinggi di kelompok FL global. Keunggulan terhadap FedNova belum signifikan, dan sumber peningkatan belum diablasi. |
| Data penuh dan model per klien dapat disimpan | Local-routed atau FedPer jika kolaborasi diperlukan | Mean MCC masing-masing 0.8308 dan 0.8016. |
| Sampel latih dikurangi dan validasi berlabel tersedia | FedPer-Cal | Minimum tertinggi pada tiga fraksi yang diuji. Mean MCC lebih rendah daripada Local-routed pada fraksi 5%. |
| Ancaman *evasion* PGD pada klien heterogen | **`FedPer-Cal + Adv`** | Satu-satunya strategi dengan `PGD Worst-Client MCC` positif (`+0.1953`) dan `Clean Mean 0.7817` |
| Partisi latih target hanya memuat aliran normal | Belum ada strategi yang memadai | Recall target paling tinggi 0.0482 walaupun validasi tetap memuat kedua kelas. |

### 6.2 Ancaman terhadap validitas

**Validitas internal.** Pada RQ3, normalisasi dan validasi menggunakan partisi yang ditentukan sebelum pengurangan sampel. Persentase yang dilaporkan mengukur ketersediaan data untuk pembaruan bobot. Perbandingan dengan anggaran label total yang disamakan, termasuk Local-routed dengan optimasi ambang, masih terbuka. Tanpa ablasi, pengaruh pembobotan berbasis MCC belum dapat dipisahkan dari akar ukuran sampel. Demikian pula, pengaruh pencampuran lapisan belum dapat dipisahkan dari optimasi ambang. Nilai koefisien yang digunakan belum terbukti optimal. Local-routed dan FedPer pada data langka memakai ambang 0.5 sedangkan FedPer-Cal memakai ambang yang dipilih dari validasi; pembanding yang setara (Local-routed dengan optimasi ambang) belum dijalankan. Metode peka-keadilan dan personalisasi yang lebih baru (q-FedAvg, AFL, Ditto, FedRep) belum menjadi baseline. Hasil SCAFFOLD dipengaruhi pemasangan dengan Adam (Bagian 5.3). Imputasi median pada klien `2017` dan `2018` dihitung sebelum split latih/uji (Bagian 3.3).

**Validitas pengukuran.** Worst-Client MCC merangkum satu nilai minimum per seed. Identitas klien terlemah dapat berubah, dan skor ini tidak menjamin kesetaraan antarorganisasi. Indikator ekstraktor serta 67 posisi nol pada UNSW memberikan informasi sumber kepada model. Oleh karena itu, efek perbedaan fitur, distribusi kelas dan sumber data tidak dapat diisolasi. Evaluasi ketahanan terbatas pada ruang fitur terstandardisasi dan belum menunjukkan ketahanan pada lalu lintas jaringan nyata.

**Validitas eksternal.** Setiap dataset mewakili satu klien. Empat dataset publik, pembatasan jumlah aliran, satu arsitektur MLP dan satu representasi F76P membatasi generalisasi ke organisasi baru. Simulasi dan pengukuran S3 dalam satu region belum menguji skalabilitas lintas lokasi. Pemisahan data mentah juga belum memberikan jaminan privasi formal atas parameter dan skor validasi yang dibagikan.

**Pekerjaan lanjutan yang diperlukan.** Tulisan ini belum memuat eksperimen berikut, dan klaim di atas dibatasi sesuai itu:
1. Imputasi median latih-saja untuk klien `2017` dan `2018`, dan audit tumpang tindih duplikat lintas klien, sebelum eksperimen tambahan dijalankan.
2. Pengujian ulang SCAFFOLD dengan pembaruan lokal SGD atau penaksir variabel kontrol berbasis gradien.
3. Anggaran label yang disamakan, dengan pembanding berpasangan ambang tetap dan teroptimasi: Local-routed dan Local-routed + optimasi ambang; FedPer dan FedPer + optimasi ambang; Soft-FedPer dan FedPer-Cal.
4. Ablasi WCA-FedAvg (pembobotan MCC saja versus akar ukuran data saja) dan FedPer-Cal (pencampuran lapisan saja versus optimasi ambang saja).
5. Baseline q-FedAvg serta Ditto atau FedRep.
6. Evaluasi trek fitur F9 dan F76 untuk metode usulan dan baseline utama, analisis sensitivitas parameter ($\alpha$, batas bawah bobot), perluasan ke sepuluh seed, dan penguatan evaluasi ketahanan adversarial.

### 6.3 Conclusion

Pada empat jaringan yang diuji, WCA-FedAvg meningkatkan MCC klien terlemah dibandingkan FedAvg dengan konsekuensi penurunan pada dua klien CIC. FedPer-Cal memberikan keuntungan terbesar terhadap pelatihan lokal pada metrik minimum ketika sampel pembaruan bobot dikurangi dan validasi berlabel tetap tersedia. Pada data penuh, pelatihan lokal per klien menghasilkan Mean MCC tertinggi. Dengan demikian, pilihan strategi bergantung pada kebutuhan mempertahankan satu model, ketersediaan validasi lokal, dan prioritas antara kinerja minimum dan rata-rata. Kesimpulan ini terbatas pada representasi F76P dan lima seed. Ablasi, perbandingan dengan baseline peka-keadilan dan personalisasi, anggaran label yang disamakan, serta evaluasi pada F9 dan F76 diperlukan sebelum kebaruan kedua metode usulan dapat dinyatakan terbukti.

---

## Data and Code Availability

Keempat dataset yang digunakan bersifat publik (`CIC-IDS2017`, `CSE-CIC-IDS2018`, `CIC-DDoS2019`, dan `UNSW-NB15`). Seluruh eksperimen dijalankan dengan notebook berurutan: `p7_00` (persiapan klien `2019`), `p7_01` (benchmark 13 metode, 4 metrik MCC), `p7_02` (data latih dikurangi dan klien tanpa serangan latih), `p7_03` (PGD white-box), dan `p7_04` (benchmark transport S3). Konfigurasi lengkap (arsitektur, optimizer, hiperparameter tiap metode, grid ambang, pembatasan data, dan seed {13, 42, 101, 202, 303}) dirangkum pada Tabel 4 dan Bagian 3.3, dan keluaran per seed disimpan sebagai berkas CSV (`p7_01_raw.csv`, `p7_01_summary.csv`, dan sejenisnya). Notebook, konfigurasi, dan berkas hasil tersedia dari penulis; tautan repositori publik akan dicantumkan saat naskah dikirim.

## Declaration of Generative AI and AI-Assisted Technologies

Selama penyusunan naskah ini, penulis memanfaatkan alat bantu berbasis AI untuk perapian draf kode eksperimen dan penyuntingan naskah serta pemeriksaan konsistensi statistik berdasarkan hasil tersimpan. Seluruh eksperimen pada instans AWS SageMaker dan S3 dijalankan oleh penulis, seluruh angka berasal langsung dari keluaran eksperimen tersebut, dan penulis memeriksa serta bertanggung jawab penuh atas isi makalah.

---

## References

[1] A. Khraisat, A. Alazab, S. Singh, T. Jan, and A. Gomez Jr., "Survey on Federated Learning for Intrusion Detection System: Concept, Architectures, Aggregation Strategies, Challenges, and Future Directions," ACM Computing Surveys, vol. 57, no. 1, pp. 1–38, 2024, doi: 10.1145/3687124.

[2] J. L. Hernández-Ramos et al., "Intrusion Detection Based on Federated Learning: A Systematic Review," ACM Computing Surveys, vol. 57, no. 12, pp. 1–65, 2025, doi: 10.1145/3731596.

[3] A. A. Wardana and P. Sukarno, "Taxonomy and Survey of Collaborative Intrusion Detection System using Federated Learning," ACM Computing Surveys, vol. 57, no. 4, pp. 1–36, 2024, doi: 10.1145/3701724.

[4] E. Fedorchenko, E. Novikova, and A. Shulepov, "Comparative Review of the Intrusion Detection Systems Based on Federated Learning: Advantages and Open Challenges," Algorithms, vol. 15, no. 7, art. no. 247, 2022, doi: 10.3390/a15070247.

[5] L. Lavaur, Y. Busnel, and F. Autrel, "Demo: Highlighting the Limits of Federated Learning in Intrusion Detection," in Proc. 2024 IEEE 44th International Conference on Distributed Computing Systems (ICDCS), 2024, pp. 1416–1419, doi: 10.1109/icdcs60910.2024.00135.

[6] J. Xu, C. Li, Y. Zheng, and Z. Li, "Entente: Cross-silo Intrusion Detection on Network Log Graphs with Federated Learning," arXiv:2503.14284, 2025, doi: 10.48550/arXiv.2503.14284.

[7] Z. Chen, N. Lv, P. Liu, Y. Fang, K. Chen, and W. Pan, "Intrusion Detection for Wireless Edge Networks Based on Federated Learning," IEEE Access, vol. 8, pp. 217463–217472, 2020, doi: 10.1109/access.2020.3041793.

[8] J. Mao, Z. Wei, B. Li, R. Zhang, and L. Song, "FedIn-NID: A Federated Learning Framework for Network Intrusion Detection in Large-Scale Heterogeneous Industrial IoT," IEEE Transactions on Information Forensics and Security, vol. 20, pp. 9250–9262, 2025, doi: 10.1109/tifs.2025.3602226.

[9] R. Doriguzzi-Corin and D. Siracusa, "FLAD: Adaptive Federated Learning for DDoS attack detection," Computers & Security, vol. 137, art. no. 103597, 2024, doi: 10.1016/j.cose.2023.103597.

[10] R. Doriguzzi-Corin, S. Cretti, and D. Siracusa, "Resource-Efficient Federated Learning for Network Intrusion Detection," in Proc. 2024 IEEE 10th International Conference on Network Softwarization (NetSoft), 2024, pp. 357–362, doi: 10.1109/netsoft60951.2024.10588938.

[11] G. Singh, K. Sood, P. Rajalakshmi, and Y. Xiang, "Sentinel: Dynamic Knowledge Distillation for Personalized Federated Intrusion Detection in Heterogeneous IoT Networks," arXiv:2510.23019, 2025, doi: 10.48550/arXiv.2510.23019.

[12] Y.-C. Lee, W.-C. Chien, and Y.-C. Chang, "FedDB: A Federated Learning Approach Using DBSCAN for DDoS Attack Detection," Applied Sciences, vol. 14, no. 22, art. no. 10236, 2024, doi: 10.3390/app142210236.

[13] M. Khalid, U. Zukaib, M. S. Al-Rakhami, and A. M. Alamri, "FedCross-VAN: Federated Cross-Domain Behavior Alignment for VANET Intrusion Detection," Transactions on Emerging Telecommunications Technologies, vol. 37, no. 1, art. no. e70309, 2025, doi: 10.1002/ett.70309.

[14] S. Izadi, S. Komasi, A. Salimi, A. Rezaei, and M. Ahmadi, "Mist-Assisted Federated Learning for Intrusion Detection in Heterogeneous IoT Networks," arXiv:2511.00271, 2025, doi: 10.48550/arXiv.2511.00271.

[15] J. Zhu, J. Yao, T. Liu, Q. Yao, J. Xu, and B. Han, "Combating Exacerbated Heterogeneity for Robust Models in Federated Learning," arXiv:2303.00250, 2023, doi: 10.48550/arXiv.2303.00250.

[16] S. Saha, M. Sayed, M. M. Rahman, M. Faezipour, and S. Bhatt, "Resilient Federated Learning for DDoS Detection with Multi-Krum Aggregation and Anomaly Detection," in Proc. 2025 International Conference on Smart Applications, Communications and Networking (SmartNets), 2025, pp. 1–6, doi: 10.1109/smartnets65254.2025.11106859.

[17] E. M. Ennaji, S. El Hajla, Y. Maleh, and S. Mounir, "Adversarially robust federated deep learning models for intrusion detection in IoT," Indonesian Journal of Electrical Engineering and Computer Science, vol. 37, no. 2, pp. 937–947, 2025, doi: 10.11591/ijeecs.v37.i2.pp937-947.

[18] C. Gutti, K. Thumula, and P. Balbudhe, "Federated Learning for Distributed IoT Security: A Privacy-Preserving Approach to Intrusion Detection," IEEE Access, vol. 13, pp. 135863–135875, 2025, doi: 10.1109/access.2025.3592481.

[19] S. K. Ghimire and S. Lodh, "FedSecIoT: A Federated Learning Framework for Collaborative and Privacy-Preserving Botnet Detection in IoT Networks with Adversarial Robustness," in Proc. 2025 IEEE Silchar Subsection Conference (SILCON), 2025, pp. 1–6, doi: 10.1109/silcon67893.2025.11327096.

[20] A. Al Mazroa, "FORT-IDS: a federated, optimized, robust and trustworthy intrusion detection system for IIoT security," Scientific Reports, vol. 16, no. 1, art. no. 1483, 2025, doi: 10.1038/s41598-025-31025-x.

[21] S. Saini, A. Chennamaneni, and B. Sawyerr, "A Review of the Duality of Adversarial Learning in Network Intrusion: Attacks and Countermeasures," arXiv:2412.13880, 2024, doi: 10.48550/arXiv.2412.13880.

[22] H. Dadhwal, M. de Abreu, N. Parvizi, and S. Saha, "Benchmarking the adversarial resilience of machine learning models for DDoS detection," Array, vol. 29, art. no. 100664, 2026, doi: 10.1016/j.array.2025.100664.

[23] I. Debicha, T. Debatty, J.-M. Dricot, and W. Mees, "Adversarial Training for Deep Learning-based Intrusion Detection Systems," arXiv:2104.09852, 2021, doi: 10.48550/arXiv.2104.09852.

[24] M. Abdelaty, S. Scott-Hayward, R. Doriguzzi-Corin, and D. Siracusa, "GADoT: GAN-based Adversarial Training for Robust DDoS Attack Detection," arXiv:2201.13102, 2022, doi: 10.48550/arXiv.2201.13102.

[25] Y. Hu, J. Wu, G. Li, J. Li, and J. Cheng, "Privacy-Preserving Few-Shot Traffic Detection Against Advanced Persistent Threats via Federated Meta Learning," IEEE Transactions on Network Science and Engineering, vol. 11, no. 3, pp. 2549–2560, 2024, doi: 10.1109/tnse.2023.3304556.

[26] Q. Mao et al., "FeCoGraph: Label-Aware Federated Graph Contrastive Learning for Few-Shot Network Intrusion Detection," IEEE Transactions on Information Forensics and Security, vol. 20, pp. 2266–2280, 2025, doi: 10.1109/tifs.2025.3541890.

[27] K. Yin, J. Zhang, Z. Xia, and C. Yu, "FedPKT: Robust Cross-Domain Few-Shot Intrusion Detection via Prototypical Knowledge Transfer," in Proc. 2025 5th International Conference on Computer, Internet of Things and Control Engineering (CITCE), 2025, pp. 65–68, doi: 10.1109/citce67565.2025.11360061.

[28] A. F. I. M. Zainudin, R. Akter, D.-S. Kim, and J.-M. Lee, "FedDDoS: an efficient federated learning-based DDoS attacks classification in SDN-enabled IIoT networks," *Proc. IEEE ICTC*, Oct. 2022, pp. 1279–1283, doi: 10.1109/ICTC55196.2022.9952610.

[29] K. S, V. Malathi, B. J. Lakshmi, A. V. Sriharsha, T. D. Kumar, and T. Lakshmibai, "Federated and Explainable Intrusion Detection Systems for Large-Scale Heterogeneous Networks using Ensemble Deep Learning," in Proc. 2025 4th International Conference on Automation, Computing and Renewable Systems (ICACRS), 2025, pp. 1133–1139, doi: 10.1109/icacrs67045.2025.11324277.

[30] H. B. McMahan, E. Moore, D. Ramage, S. Hampson, and B. Agüera y Arcas, "Communication-efficient learning of deep networks from decentralized data," *Proc. AISTATS (PMLR 54)*, 2017, pp. 1273–1282, doi: 10.48550/arXiv.1602.05629.

[31] T. Li, A. K. Sahu, M. Zaheer, M. Sanjabi, A. Talwalkar, and V. Smith, "Federated optimization in heterogeneous networks," *Proc. MLSys*, vol. 2, 2020, pp. 429–450, doi: 10.48550/arXiv.1812.06127.

[32] S. P. Karimireddy, S. Kale, M. Mohri, S. J. Reddi, S. U. Stich, and A. T. Suresh, "SCAFFOLD: stochastic controlled averaging for federated learning," *Proc. ICML (PMLR 119)*, 2020, pp. 5132–5143, doi: 10.48550/arXiv.1910.06378.

[33] J. Wang, Q. Liu, H. Liang, G. Joshi, and H. V. Poor, "Tackling the objective inconsistency problem in heterogeneous federated optimization," *Proc. NeurIPS*, vol. 33, 2020, doi: 10.48550/arXiv.2007.07481.

[34] S. J. Reddi *et al.*, "Adaptive federated optimization," *Proc. ICLR*, 2021, doi: 10.48550/arXiv.2003.00295.

[35] M. G. Arivazhagan, V. Aggarwal, A. K. Singh, and S. Choudhary, "Federated Learning with Personalization Layers," arXiv:1912.00818, 2019, doi: 10.48550/arXiv.1912.00818.

[36] T. Li, M. Sanjabi, A. Beirami, and V. Smith, "Fair Resource Allocation in Federated Learning," in Proc. Int. Conf. Learning Representations (ICLR), 2020, arXiv:1905.10497.

[37] M. Mohri, G. Sivek, and A. T. Suresh, "Agnostic Federated Learning," in Proc. Int. Conf. Machine Learning (ICML), PMLR vol. 97, 2019, arXiv:1902.00146.

[38] T. Li, S. Hu, A. Beirami, and V. Smith, "Ditto: Fair and Robust Federated Learning Through Personalization," in Proc. Int. Conf. Machine Learning (ICML), PMLR vol. 139, 2021, arXiv:2012.04221.

[39] L. Collins, H. Hassani, A. Mokhtari, and S. Shakkottai, "Exploiting Shared Representations for Personalized Federated Learning," in Proc. Int. Conf. Machine Learning (ICML), PMLR vol. 139, 2021, arXiv:2102.07078.

[40] X. Li, M. Jiang, X. Zhang, M. Kamp, and Q. Dou, "FedBN: Federated Learning on Non-IID Features via Local Batch Normalization," in Proc. Int. Conf. Learning Representations (ICLR), 2021, arXiv:2102.07623.

[41] A. Z. Tan, H. Yu, L. Cui, and Q. Yang, "Towards Personalized Federated Learning," IEEE Trans. Neural Netw. Learn. Syst., vol. 34, no. 12, pp. 9587–9603, 2023, doi: 10.1109/tnnls.2022.3160699.
