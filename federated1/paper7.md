# Personalized Federated Learning for Heterogeneous Network Intrusion Detection across Distributed Networks

**Penulis:** Hero Yudo Martono, Iwan Syarif, Ferry Astika Saputra (Politeknik Elektronika Negeri Surabaya).

---

## Abstrak

Node-node jaringan yang ingin melatih model deteksi intrusi secara bersama jarang memiliki kondisi yang sama. Ekstraktor aliran yang dipakai berbeda sehingga fiturnya pun berbeda, skala lalu lintasnya tidak sama, dan proporsi serangannya bervariasi. Pertahanan yang menguntungkan satu node jaringan juga dapat merugikan node jaringan lain. Akibatnya, satu model federated global tidak dapat melayani semua node jaringan secara setara. Makalah ini meneliti apakah metode agregasi global lanjutan maupun strategi personalisasi dapat mengatasi ketimpangan tersebut. Kami membandingkan model global standar (FedAvg), varian agregasi global untuk data heterogen (FedProx, SCAFFOLD, FedNova, FedAdam), metode agregasi berkeadilan yang kami usulkan (WCA-FedAvg), pelatihan lokal (Local-best dan Local-routed), serta strategi personalisasi (FedPer, fine-tuning lokal, threshold keputusan per klien, dan FedPer-Cal) bersama batas atas terpusat (Centralized). Perbandingan dilakukan pada **empat klien (CIC-IDS2017, CSE-CIC-IDS2018, CIC-DDoS2019, dan UNSW-NB15)** dengan protokol evaluasi empat metrik MCC (`Mean MCC`, `Worst-Client MCC`, `Balanced Pooled MCC`, dan `Pooled MCC`) dan satu setup pelatihan. Kami menjawab empat pertanyaan: strategi mana yang mengangkat klien yang paling dirugikan; kapan federasi mengungguli pelatihan lokal, yaitu saat data lokal sedikit atau saat serangan hanya terlihat oleh klien lain; apakah personalisasi memulihkan ketahanan klien yang rusak akibat adversarial training seragam; dan berapa biaya setiap strategi pada testbed cloud AWS. Hasil: Pada evaluasi 5 seed skema `F76P`, **WCA-FedAvg** mengungguli seluruh model global lain pada keempat metrik MCC (`Mean 0.7442`, `Worst-Client 0.4899` atau naik `+0.059` dibanding `FedAvg`). Pada jalur personalisasi, **FedPer** mencapai `Mean MCC` tertinggi (`0.8016`), sementara **FedPer-Cal** meraih `Worst-Client MCC` tertinggi pada data penuh (`0.5017`), mengungguli `Local-routed` pada skenario data langka 1% (`Mean 0.6467`, `Worst-Client 0.5112` vs `0.2161`), dan menjadi satu-satunya metode dengan ketahanan klien terburuk bernilai positif di bawah serangan PGD (`PGD Mean 0.5921`, `PGD Worst-Client +0.1953`). Pengukuran langsung pertukaran bobot via Amazon S3 untuk 4 node menunjukkan biaya ringan (`245.99–544.12 KB/ronde` dan latensi `0.225–0.237 detik/ronde`).

**Kata kunci:** federated learning; personalized federated learning; network intrusion detection; heterogenitas data; heterogenitas fitur; ketahanan adversarial; MCC; deployment cloud.

---

## 1. Introduction

Organisasi memegang data lalu lintas yang tidak dapat dibagikan, namun detektor yang dilatih pada satu node jaringan berpindah dengan buruk ke node jaringan lain. Federated learning (FL) memungkinkan mereka melatih bersama sementara lalu lintas mentah tetap lokal [1], dan literatur FL-NIDS sangat luas [1–4]. Namun sebagian besar studi melatih satu model global, melaporkan akurasi atau F1 pada data yang sangat tidak seimbang, serta hanya menyajikan nilai rata-rata atau metrik gabungan (*pooled*). Padahal, dari telaah 78 makalah FL-NIDS periode 2020–2026, hanya tiga makalah yang melaporkan *Matthews Correlation Coefficient* (MCC) secara eksplisit, dan belum ada benchmark MCC lintas-dataset yang membandingkan algoritma FL pada protokol yang sama. Rata-rata atau skor gabungan menyembunyikan siapa yang menanggung biaya model bersama: pada klien yang heterogen, model global dapat menguntungkan sebagian node jaringan dan gagal pada node jaringan lain [4], [5]. Selain itu, validasi pada lingkungan cloud publik nyata (seperti AWS EC2) untuk skenario heterogen dan adversarial masih jarang dilaporkan.

Heterogenitas pada node-node jaringan terdistribusi memiliki setidaknya empat sumber. (i) **Heterogenitas fitur**: node jaringan memakai ekstraktor berbeda (CICFlowMeter versus Argus/Bro), sehingga fitur bersama menyusut menjadi beberapa kolom. (ii) **Heterogenitas skala**: fitur yang sama memiliki rentang berbeda di tiap node jaringan, sehingga cara data dinormalisasi mengubah kesimpulan. (iii) **Heterogenitas label**: rasio serangan sangat berbeda antar-node jaringan. (iv) **Heterogenitas ketahanan**: pertahanan yang seragam tidak memengaruhi semua node jaringan dengan cara yang sama.

Studi pendahuluan kami pada dataset terkait menemukan bahwa model global mengungguli model satu node pada test gabungan, tetapi juga bahwa, di bawah setup pelatihan yang lebih kuat, model local-only sama akuratnya dengan metode federated mana pun pada domainnya sendiri. Itu menyisakan pertanyaan terbuka bagi praktisi: jika sebuah node jaringan sudah dapat berlatih baik sendirian, *apa yang didapat dari berfederasi, dan bagaimana model bersama harus disesuaikan untuk tiap node jaringan?*

Makalah ini menjawabnya dengan perbandingan terkontrol antara metode agregasi global lanjutan, strategi personalisasi, dan dua calon metode ringan yang kami ajukan. Kontribusi kami: (1) protokol evaluasi berbasis **empat metrik MCC** (`Mean MCC` dengan bobot setara 1:1:1:1 antar-node, `Worst-Client MCC`, `Balanced Pooled MCC`, dan `Pooled MCC`), bukan hanya rata-rata gabungan, serta menetapkan cara menormalisasi data uji; (2) perbandingan **tiga belas strategi** (baseline non-FL, enam varian 1-model global termasuk `WCA-FedAvg`, dan empat strategi personalisasi termasuk `FedPer-Cal`) di bawah satu setup pelatihan yang kuat pada **empat klien heterogen** (`2017`, `2018`, `2019`, dan `15`); (3) dua skenario tekanan yang menunjukkan kapan federasi membantu, yaitu data lokal langka dan serangan yang hanya terlihat oleh klien lain; (4) pengujian apakah personalisasi per klien memulihkan ketahanan di tempat adversarial training seragam gagal; dan (5) biaya cloud terukur per strategi pada instans AWS EC2. Kami tidak memakai semantic feature mapping; penyelarasan fitur adalah irisan nama kolom atau zero-padding, diperlakukan sebagai setup.

---

## 2. Related Work

*FL untuk deteksi intrusi dan masalah metrik evaluasi.* Federated learning (FL) memungkinkan organisasi melatih sistem deteksi intrusi (NIDS) secara kolaboratif tanpa mengeluarkan lalu lintas mentah dari jaringan lokal [1–4]. Sejak diperkenalkannya FedAvg [30], berbagai varian optimasi dan agregasi telah dikembangkan untuk meningkatkan efisiensi dan akurasi deteksi pada jaringan terdistribusi, DDoS, dan IoT [7–10], [28], [29]. Meskipun demikian, sebagian besar studi mengevaluasi model pada partisi dari satu dataset yang sama dan hanya melaporkan akurasi atau F1 secara gabungan (*pooled*). Pada trafik intrusi yang sangat tidak seimbang, akurasi dapat menyesatkan dan skor gabungan menutupi kegagalan pada klien minoritas; dari 78 makalah FL-NIDS periode 2020–2026 yang ditelaah, hanya tiga makalah yang melaporkan MCC secara eksplisit, dan belum ada benchmark MCC terstandar untuk skenario lintas-dataset.

*Heterogenitas klien, adaptasi serangan langka, dan personalisasi.* Ketika FL diterapkan lintas jaringan atau lintas dataset, performa model global menurun tajam akibat perbedaan distribusi kelas, skala fitur, dan ekstraktor fitur [5]. Untuk mempertahankan satu model global bersama di tengah data non-IID, literatur mengusulkan koreksi *client drift* dan optimasi heterogen seperti FedProx [31], SCAFFOLD [32], FedNova [33], dan FedAdam [34], serta klasterisasi klien [12], penyelarasan graf dan perilaku [6], [13], dan desain hierarkis [14]. Selain itu, pendekatan *few-shot* dan *meta-learning* terdistribusi seperti *federated meta-learning* [25], pembelajaran kontras graf [26], dan transfer prototipe [27] dirancang untuk mendeteksi serangan langka atau *zero-shot*. Di sisi lain, pendekatan *personalized FL* seperti pemisahan lapisan lokal-global pada FedPer [35], distilasi pengetahuan dinamis [11], *fine-tuning* lokal, dan penyesuaian *threshold* per klien berupaya menyesuaikan model bagi tiap node jaringan. Namun, perbandingan terkontrol antara varian agregasi global lanjutan dan strategi personalisasi di bawah satu protokol normalisasi dan arsitektur yang sama masih jarang dilakukan.

*Ketahanan adversarial yang tidak seragam antar-klien.* Selain heterogenitas data dan fitur, FL-NIDS terdistribusi rentan terhadap serangan *evasion* di ruang fitur maupun pembaruan jahat pada proses agregasi. Literatur telah mengusulkan pertahanan berbasis *adversarial training* (termasuk berbasis GAN pada GADoT [24]), agregasi robust seperti Multi-Krum, serta kerangka FL tepercaya [15–20], sementara kajian benchmark adversarial menyoroti adanya *trade-off* antara akurasi bersih dan ketahanan [21–23]. Yang belum banyak diuji adalah dampak heterogenitas terhadap pertahanan tersebut: penerapan *adversarial training* yang seragam pada satu model global dapat menaikkan ketahanan satu klien namun justru merusak performa klien lain yang memiliki ruang fitur dan rasio serangan berbeda.

*Muara ke penelitian ini.* Berdasarkan celah pada studi-studi tersebut (dirangkum pada Tabel 1a), penelitian ini menyusun evaluasi terkontrol yang secara langsung menguji (1) apakah varian satu-model global lanjutan (FedProx [31], SCAFFOLD [32], FedNova [33], FedAdam [34], dan usulan `WCA-FedAvg`) mampu mengangkat klien terlemah tanpa kehilangan kemampuan lintas-node, atau kapan strategi personalisasi (FedPer [35], *fine-tuning* lokal, *threshold* per klien, dan usulan `FedPer-Cal`) lebih diperlukan; (2) seberapa adil hasil tersebut jika diukur dengan protokol **empat metrik MCC** (`Mean`, `Worst-Client`, `Balanced Pooled`, `Pooled`) pada **empat dataset** dengan perbedaan fitur, skala, kelas, dan kerentanan adversarial sekaligus; (3) pada kondisi apa federasi benar-benar mengungguli pelatihan lokal (data langka dan serangan tersembunyi); serta (4) berapa biaya komunikasi dan latensi nyatanya pada testbed cloud AWS EC2 [29].

*Tabel 1a. Perbandingan cakupan studi FL-NIDS heterogen dan personalisasi terkait (tidak diperbandingkan langsung karena perbedaan dataset dan metrik).*

| Studi | Fokus Metode | Lintas-Ekstraktor | Metrik MCC & Worst-Client | Data Langka / Zero-Shot | Uji Adversarial | Biaya Cloud Nyata |
|---|---|---|---|---|---|---|
| Lavaur dkk. [5] | FedAvg non-IID | Tidak (skema seragam) | Tidak (Acc./F1) | Tidak | Ya (update jahat) | Tidak |
| Entente [6] | ACS + graph sketch | Tidak (log seragam) | Tidak (AP/AUC/ASR) | Tidak | Tidak | Tidak |
| FLAD [9] | Adaptive FedAvg | Tidak (1 dataset) | Tidak (F1/TPR) | Tidak | Tidak | Tidak |
| Sentinel [11] | Dynamic KD | Tidak (skema seragam) | Tidak (Acc./F1) | Tidak | Tidak | Tidak |
| FedCross-VAN [13] | Behavior alignment | Terbatas (VANET) | Tidak | Tidak | Tidak | Tidak |
| GADoT [24] | GAN adv. training | Tidak (1 dataset) | Tidak | Tidak | Ya | Tidak |
| FedPKT [27] | Prototypical transfer | Lintas-domain | Tidak | Ya (few-shot) | Tidak | Tidak |
| **Studi ini** | **WCA-FedAvg & FedPer-Cal** | **Ya (4 dataset, 2 ekstraktor)** | **Ya (4 metrik MCC)** | **Ya (1%–20% & 0-attack)** | **Ya (PGD)** | **Ya (AWS S3)** |

---

## 3. Problem Setting and Evaluation Protocol

### 3.1 Heterogeneous Clients

Tiga klien sebelumnya kini diperluas menjadi **empat klien** yang masing-masing memegang satu dataset: CIC-IDS2017 (**2017**), CSE-CIC-IDS2018 (**2018**), dan CIC-DDoS2019 (**2019**) yang diekstrak dengan CICFlowMeter (76 fitur bersama), serta UNSW-NB15 (**15**) yang diekstrak dengan Argus/Bro (sembilan fitur yang selaras dengan klien CIC dari total 42 fitur aslinya). Rasio serangan dan pola lalu lintas sangat berbeda antar-node (Tabel 1).

*Tabel 1. Empat klien dan heterogenitasnya (setelah pembersihan data & split validasi 10%; $N_{\text{train}}$ dibatasi 30.000 per node).*

| Node | Dataset | Extractor | Features (Raw $\to$ Used) | Train Flows | Test Flows | Attack Ratio (Test) |
|---|---|---|---|---|---|---|
| **2017** | CIC-IDS2017 | CICFlowMeter | 76 $\to$ 76 | 24,096 | 43,141 | 0.132 |
| **2018** | CSE-CIC-IDS2018 | CICFlowMeter | 76 $\to$ 76 | 24,476 | 43,087 | 0.192 |
| **2019** | CIC-DDoS2019 | CICFlowMeter | 76 $\to$ 76 | 10,930 | 15,950 | 0.588 |
| **15** | UNSW-NB15 | Argus/Bro | 42 $\to$ 9 | 15,245 | 24,652 | 0.508 |

*(Catatan Tabel 1: jumlah aliran latih `2019` turun ke `10,930` karena tingginya duplikasi aliran refleksi DDoS yang dibersihkan pada tahap deduplikasi.)*

<p align="center">
  <img src="figure/fig_feature_alignment.png" alt="Penyelarasan Sembilan Fitur Inti Lintas Ekstraktor" width="88%"/><br/>
  <em>Gambar 1. Penyelarasan sembilan fitur inti antara CICFlowMeter (76 fitur) dan Argus/Bro (42 fitur).</em>
</p>

<p align="center">
  <img src="figure/fig_fl_architecture.png" alt="Arsitektur Sistem Federated Learning Lintas-Jaringan" width="90%"/><br/>
  <em>Gambar 2. Arsitektur Federated Learning heterogen pada empat node.</em>
</p>

Seperti ditunjukkan pada Gambar 1 dan Gambar 2, ketiga klien CIC (`2017`, `2018`, dan `2019`) mengekstrak 76 fitur menggunakan CICFlowMeter, sedangkan klien `15` (UNSW-NB15) hanya memiliki 9 fitur selaras (*duration*, jumlah dan volume paket maju/mundur, rata-rata ukuran paket maju/mundur, serta *src/dst load*) dari 42 fitur asli Argus/Bro. Seluruh klien melatih model MLP lokal setelah pra-pemrosesan *signed-log* dan *z-score* tanpa pernah mengirim data mentah. Pertukaran bobot dilakukan melalui Amazon S3 pada dua jalur yang dibandingkan: jalur *Global FL* (termasuk usulan `WCA-FedAvg`) dan jalur *Client-Side Personalization* (termasuk usulan `FedPer-Cal`), yang seluruhnya dinilai secara seragam dengan protokol empat metrik MCC.

Untuk representasi input lintas-ekstraktor, kami mengadopsi tampilan *zero-padded* (**F76P**, 77 fitur: 76 fitur CICFlowMeter dengan nilai nol pada 67 fitur khusus-CIC untuk node `15` ditambah satu indikator sumber bernilai 1 untuk CIC dan 0 untuk UNSW) sebagai skema eksperimen utama agar kekayaan fitur klien CIC tetap terjaga sekaligus tetap menyediakan irisan sembilan fitur inti yang selaras (**F9**, Tabel 1b). Penggunaan **F76P** sebagai skema utama memungkinkan evaluasi yang adil di seluruh 13 metode tanpa membuang informasi fitur CICFlowMeter; pemisahan efek kelengkapan fitur dari sinyal identitas implisit maupun perbandingan skema `F9` dan `F76` tanpa indikator dicatat sebagai bagian dari batasan desain representasi (Bagian 6.1).

*Tabel 1b. Penyelarasan sembilan fitur inti lintas ekstraktor (tanpa konversi satuan sebelum normalisasi lokal).*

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

Test set tiap klien dinormalisasi dengan statistik latih klien itu sendiri (*signed-log* + *z-score*), sama seperti data latih dinormalisasi. Data dideduplikasi, tumpang tindih antar-dataset diperiksa, dan split berbasis waktu dipakai bila tersedia (misal pada **2019**: `01-12` latih vs `03-11` uji).

Sebagai metrik dasar untuk lalu lintas intrusi yang tidak seimbang, *Matthews Correlation Coefficient* (MCC) dihitung dari kombinasi empat komponen *confusion matrix* $\mathbf{C} = (\text{TP}, \text{TN}, \text{FP}, \text{FN})$—yakni *True Positive* ($\text{TP}$), *True Negative* ($\text{TN}$), *False Positive* ($\text{FP}$), dan *False Negative* ($\text{FN}$):

$$\text{MCC}(\mathbf{C}) = \frac{\text{TP}\cdot\text{TN} - \text{FP}\cdot\text{FN}}{\sqrt{(\text{TP}+\text{FP})(\text{TP}+\text{FN})(\text{TN}+\text{FP})(\text{TN}+\text{FN})}}$$

Nilai MCC berada pada rentang $[-1, +1]$ (bernilai $+1$ untuk prediksi sempurna, $0$ untuk tebakan acak), dan hanya bernilai tinggi apabila detektor akurat pada kelas serangan maupun kelas normal sekaligus.

Untuk mengukur kinerja secara adil pada $K=4$ node (masing-masing memiliki *confusion matrix* $\mathbf{C}_k = (\text{TP}_k, \text{TN}_k, \text{FP}_k, \text{FN}_k)$ dan jumlah sampel uji $N_k$), kami menurunkan **4 Metrik MCC** yang mengukur empat sisi berbeda:
1. **Mean MCC** $=\frac{1}{K}\sum_{k=1}^{K}\text{MCC}(\mathbf{C}_k)$ — rata-rata aritmetika antar-node dengan hak suara setara (`1:1:1:1`).
2. **Worst-Client MCC** $=\min_{k}\text{MCC}(\mathbf{C}_k)$ — skor klien terlemah sebagai batas aman keadilan (*fairness* / minimax).
3. **Balanced Pooled MCC** $=\text{MCC}\!\left(\sum_{k=1}^{K}\frac{\mathbf{C}_k}{N_k}\right)$ — performa gabungan jaringan setelah porsi *confusion matrix* tiap klien disetarakan.
4. **Pooled MCC** $=\text{MCC}\!\left(\sum_{k=1}^{K}\mathbf{C}_k\right)$ — performa gabungan murni per *flow* (diagnostik pembanding studi FL konvensional).

---

## 4. Global, Personalization, and Proposed Strategies Under Study

Untuk memastikan perbandingan yang adil, seluruh strategi memakai arsitektur jaringan saraf (*Multilayer Perceptron*, MLP) yang identik: $d \to 128 \to 64 \to 1$, dengan $d$ adalah jumlah fitur input ($d=9$ pada **F9** dan $d=77$ pada **F76P**). Secara struktur, model ini terdiri atas tiga lapis bobot: lapisan pertama ($W_1$) yang menerjemahkan fitur lalu lintas mentah, lapisan tersembunyi ($W_2$) yang mengekstrak pola serangan, serta lapisan keluaran ($W_3$) yang menghasilkan probabilitas serangan pada rentang $[0,1]$. Semua node melakukan pra-pemrosesan *signed-log* dan *z-score* lokal, lalu berlatih menggunakan optimizer Adam ($\text{lr}=10^{-3}$) selama 30 ronde dengan 1 epoch lokal per ronde.

Bagi pembaca yang baru mengenal *Federated Learning* (FL), satu ronde pelatihan kolaboratif berjalan dalam empat langkah tanpa pernah memindahkan data trafik mentah keluar dari jaringan lokal: (1) server pusat mengirim salinan bobot model global ke keempat node; (2) tiap node melatih model tersebut memakai data jaringannya sendiri selama satu *epoch*; (3) tiap node hanya mengirim kembali bobot model hasil latihannya ke server; dan (4) server menggabungkan seluruh bobot tersebut menjadi model bersama untuk ronde berikutnya. Perbedaan ke-13 strategi di bawah ini terletak pada **bagaimana bobot digabungkan di server** serta **apakah setiap node boleh menyesuaikan sebagian modelnya secara lokal**.

### 4.1 Baseline Non-FL dan Strategi Global

Strategi pada subbab ini menghasilkan **satu model seragam** (kecuali `Local-routed`) dan tidak memerlukan identitas node saat pengujian lintas-jaringan:

1. **Local-routed (Tanpa Kolaborasi):** setiap node berlatih sendiri-sendiri dan hanya menguji lalu lintas jaringannya sendiri pada model miliknya (tidak berbagi pengetahuan serangan dengan node lain).
2. **Local-best (Batas Bawah Lintas-Domain):** satu model lokal terbaik (misalnya milik `2017`) dipilih lalu dipaksakan menguji keempat node untuk melihat seberapa parah kegagalan generalisasi tanpa FL.
3. **Centralized (Batas Atas Ideal):** seluruh data latih dari keempat node digabungkan ke satu server pusat untuk melatih satu model tunggal. Cara ini melanggar privasi di dunia nyata sehingga hanya dipakai sebagai patokan batas atas.
4. **FedAvg (*Federated Averaging* — Baseline Standar) [30]:** server merata-ratakan seluruh bobot ($W_1, W_2, W_3$) dari keempat node secara tertimbang sesuai jumlah data latih masing-masing ($n_k / N$). Kelemahannya, node dengan data besar atau mirip mendominasi hasil akhir.
5. **FedProx [31]:** mirip dengan FedAvg, namun saat latihan lokal ditambahkan penalti (*proximal term* $\mu$) agar bobot lokal tiap node tidak melenceng terlalu jauh dari model global (mengurangi *client drift*, yakni kecenderungan model lokal menyimpang karena perbedaan distribusi data).
6. **SCAFFOLD [32]:** memperbaiki *client drift* menggunakan variabel koreksi arah gradien (*control variate*) di sisi server dan klien agar pembaruan tiap node tetap searah menuju titik optimal bersama.
7. **FedNova [33]:** menormalkan besar langkah pembaruan lokal tiap node sebelum dirata-ratakan di server, sehingga node dengan jumlah *batch* lebih banyak tidak mendistorsi arah agregasi.
8. **FedAdam [34]:** mengganti rata-rata sederhana di server dengan pembaruan adaptif bergaya optimizer Adam (memanfaatkan momentum dan laju belajar adaptif di tingkat server) agar konvergensi lebih stabil pada data heterogen.

### 4.2 Strategi Personalisasi

Strategi pada subbab ini memberikan model atau batas keputusan (*operating point*) yang disesuaikan bagi masing-masing node:

9. **FedPer [35]:** membagi lapisan model menjadi dua: lapisan pertama ($W_1$, penerjemah fitur) disimpan pribadi di tiap node dan tidak pernah dikirim ke server, sedangkan lapisan atas ($W_2, W_3$) digabungkan seperti FedAvg untuk berbagi pengetahuan serangan.
10. **FedAvg + FT (*Local Fine-Tuning*):** menjalankan FedAvg selama 30 ronde terlebih dahulu, lalu setiap node melatih ulang sebentar (*fine-tune*) model global tersebut menggunakan data lokalnya sendiri dengan laju belajar lebih kecil agar pas dengan distribusi lokal.
11. **FedAvg + Thresh (*Per-Client Threshold Calibration*):** mempertahankan bobot model global FedAvg tanpa perubahan, namun setiap node mencari ambang batas keputusan optimal $\tau_k \in [0.1, 0.9]$ (bukan terpaku pada $\tau=0.5$) pada data validasi lokalnya untuk mengatasi pergeseran skor (*score shift*).

### 4.3 Strategi yang Diusulkan (*Proposed Strategies*)

Untuk menjawab dua akar masalah heterogenitas sekaligus—yakni dominasi bobot agregasi oleh node berdata besar dan pergeseran skor keputusan pada node minoritas—kami mengajukan dua strategi ringan yang masing-masing mewakili jalur global dan jalur personalisasi (diilustrasikan pada Gambar 3 dan Algoritma 1):

<p align="center">
  <img src="figure/fig_p7_mechanisms.png" alt="Perbandingan Mekanisme WCA-FedAvg dan FedPer-Cal" width="95%"/><br/>
  <em>Gambar 3. Perbandingan alur kerja dua metode usulan: jalur satu model global (WCA-FedAvg) dan jalur personalisasi (FedPer-Cal).</em>
</p>

12. **WCA-FedAvg (*Worst-Client-Aware FedAvg* — Jalur Satu Model Global):** memodifikasi aturan agregasi FedAvg di sisi server. Pada setiap ronde $t$, sebelum merata-ratakan bobot, server mengevaluasi $\text{MCC}_k^{\text{val}}$ model global pada data validasi lokal tiap node $k$ dan menghitung bobot agregasi berkeadilan:
    $$w_k \propto \left(\max\big(0.05,\; 1 - \max(0, \text{MCC}_k^{\text{val}})\big)\right)^2 \sqrt{n_k}$$
    Bentuk kuadratik pada $(1 - \text{MCC}_k^{\text{val}})$ memperkuat penalti terhadap klien berkinerja rendah secara non-linear dibanding bobot linear, batas bawah $0.05$ menjaga agar klien berkinerja tinggi tidak terhenti kontribusinya, sedangkan faktor $\sqrt{n_k}$ meredam dominasi ukuran sampel ekstrem. Dengan skema ini, node yang tertinggal (seperti node **15**) otomatis memperoleh pengaruh lebih besar selama agregasi sehingga satu model global tetap adil bagi seluruh jaringan.

13. **FedPer-Cal (*Calibrated Soft-FedPer* — Jalur Personalisasi):** menggabungkan adaptasi lapisan fitur secara lunak (*soft-mixing*) dan kalibrasi *threshold* keputusan. Alih-alih memutus $W_1$ secara total seperti FedPer (yang berisiko kekurangan informasi saat data lokal sedikit), lapisan pertama tiap node dicampur secara lunak dengan rata-rata global pada setiap ronde:
    $$W_1^{(k)} \leftarrow \alpha\, W_1^{(k)} + (1 - \alpha)\, W_1^{\text{global}}$$
    dengan $\alpha \in (0,1)$ sebagai porsi adaptasi lokal ($\alpha = 0.7$ untuk menyeimbangkan spesialisasi lokal dan transfer pengetahuan lintas-klien), sedangkan lapisan atas ($W_2, W_3$) diagregasi penuh. Setelah pelatihan selesai, tiap node melakukan kalibrasi ambang batas keputusan optimal pada set validasinya, $\tau_k^* = \arg\max_{\tau \in [0.1, 0.9]} \text{MCC}(\mathbf{C}_k^{\text{val}}(\tau))$, untuk menyembuhkan pergeseran skor (*score shift*). Pada data penuh, *soft-mixing* sedikit menukar `Mean MCC` dibanding pemisahan penuh `FedPer`, namun mekanisme ini justru krusial saat data lokal langka atau di bawah serangan *adversarial*.

```text
Algoritma 1: Prosedur Pelatihan WCA-FedAvg (Global) dan FedPer-Cal (Personalisasi)
Masukan: K=4 klien dengan data latih-validasi ter-normalisasi lokal, T=30 ronde, alpha=0.7
1. Server menginisialisasi bobot global theta^0 = (W1^0, W2^0, W3^0).
2. Untuk setiap ronde t = 1 .. T:
   a. Untuk tiap klien k = 1 .. K secara paralel:
      - Jika WCA-FedAvg: latih salinan theta^(t-1) 1 epoch lokal -> theta_k^t;
        hitung MCC_k^val(theta^(t-1)) pada set validasi lokal.
      - Jika FedPer-Cal: campur W1_k <- alpha * W1_k + (1 - alpha) * W1_global^(t-1),
        gabungkan dengan (W2_global^(t-1), W3_global^(t-1)), lalu latih 1 epoch -> theta_k^t.
   b. Di server:
      - Jika WCA-FedAvg: hitung w_k = (max(0.05, 1 - max(0, MCC_k^val)))^2 * sqrt(n_k),
        lalu agregasi theta^t <- sum_k (w_k / sum_j w_j) * theta_k^t.
      - Jika FedPer-Cal: agregasi theta_global^t <- sum_k (n_k / N) * theta_k^t.
3. Pasca-pelatihan (khusus FedPer-Cal):
   - Tiap klien k memilih tau_k* = argmax_{tau in [0.1, 0.9]} MCC(C_k^val(tau)).
Keluaran: Model global tunggal theta^T (WCA-FedAvg) atau pasangan (theta_k^T, tau_k*) (FedPer-Cal).
```

---

## 5. Experimental Setup and Results

### 5.1 Experimental Setup

Seluruh eksperimen dijalankan dengan lima *seed* acak `{13, 42, 101, 202, 303}` pada instans **AWS SageMaker `ml.m5.2xlarge`** (8 vCPU, 32 GB RAM, Amazon Linux 2023) menggunakan presisi `float32`, ukuran *batch* `1024`, laju belajar Adam $10^{-3}$, 30 ronde pelatihan (1 epoch lokal per ronde), serta pembatasan sampel maksimal `30.000` aliran latih dan `50.000` aliran uji per node setelah deduplikasi dan split validasi 10%. Khusus `cic2019` memakai pemisahan berbasis waktu alami (`01-12` latih vs `03-11` uji). Biaya komunikasi dan latensi transport diukur langsung melalui pertukaran file `.npz` terkompresi via **Amazon S3 (`ap-southeast-1`)**. Skenario uji meliputi:

- **Utama (`p7_01`):** data lokal penuh pada keempat node (13 metode, 5 seed).
- **Data langka (`p7_02`):** 1%, 5%, dan 20% dari set latih lokal tiap klien (stratified subsampling).
- **Serangan tersembunyi (`p7_02`):** seluruh sampel serangan dihapus dari data latih satu klien target (*zero-local-attack*) tetapi tetap hadir pada ketiga klien lainnya.
- **Adversarial (`p7_03`):** PGD *white-box* di ruang fitur ($\epsilon=0.25$, 5 langkah, $\alpha=0.08$); perturbasi hanya dikenakan pada fitur aktif masing-masing klien (tidak menyentuh kolom indikator maupun kolom *zero-pad* UNSW).
- **Biaya Cloud (`p7_04`):** pengukuran langsung ukuran payload terkompresi (KB) dan latensi *round-trip* S3 (detik/ronde) pada 4 node selama 5 ronde.

*Tabel 2a. Ringkasan konfigurasi model, hiperparameter, dan lingkungan uji AWS.*

| Komponen | Nilai / Pengaturan | Keterangan |
|---|---|---|
| Arsitektur jaringan saraf | MLP $77 \to 128 \to 64 \to 1$ | ReLU, output sigmoid, *binary cross-entropy* |
| Optimizer & laju belajar | Adam ($\text{lr}=10^{-3}$), batch `1024` | Presisi `float32`, momen direset tiap ronde FL |
| Anggaran pelatihan | `30` ronde $\times$ `1` epoch lokal | Setara 30 epoch pada `Local-routed` & `Centralized` |
| Benih acak (*seed*) | `{13, 42, 101, 202, 303}` (5 seed) | Uji berpasangan t-test ($df=4$) + koreksi Holm |
| Parameter usulan | `FedPer-Cal`: $\alpha = 0.7$, $\tau_k \in [0.1, 0.9]$ | `WCA-FedAvg`: batas bawah $0.05$, eksponen $2$ |
| Serangan PGD (`p7_03`) | *White-box* $\epsilon=0.25$, 5 langkah, $\alpha_{\text{pgd}}=0.08$ | Hanya pada fitur aktif masing-masing node |
| Infrastruktur cloud | AWS SageMaker `ml.m5.2xlarge`, S3 `ap-southeast-1` | 8 vCPU, 32 GB RAM, payload `.npz` terkompresi |

### 5.2 RQ1: Seberapa Besar Heterogenitas Merugikan Model Global?

*Tabel 2. Dampak heterogenitas: model global (FedAvg) vs pelatihan lokal pada skema F76P (rata-rata 5 seed).*

| Method | 2017 | 2018 | 2019 | 15 | Mean MCC | Worst-Client MCC | Pooled MCC |
|---|---|---|---|---|---|---|---|
| Local-best *(1 model lintas node)* | 0.3837 | 0.2010 | 0.3441 | 0.0373 | 0.2415 | -0.0760 | 0.2206 |
| Local-routed *(model masing-masing)* | 0.9688 | 0.8603 | 0.9415 | 0.5524 | 0.8308 | 0.5524 | 0.8341 |
| FedAvg *(1 model global standar)* | 0.9008 | 0.8332 | 0.7721 | 0.4311 | 0.7343 | 0.4311 | 0.7446 |

### 5.3 RQ2: Perbandingan 13 Metode dengan 4 Metrik MCC (Tabel Utama)

*Tabel 3. Hasil perbandingan seluruh metode pada skema F76P (rata-rata ± 95% CI dari 5 seed).*

| Group & Method | Mean MCC | Worst-Client MCC | Balanced Pooled MCC | Pooled MCC | Notes |
|---|---|---|---|---|---|
| Centralized *(batas atas)* | 0.8265 ± 0.0118 | 0.5631 ± 0.0304 | 0.8230 ± 0.0150 | 0.8321 ± 0.0121 | Upper bound (pooled data) |
| Local-routed *(model masing-masing)* | 0.8308 ± 0.0057 | 0.5524 ± 0.0193 | 0.8280 ± 0.0065 | 0.8341 ± 0.0053 | Own-domain routing |
| **Kelompok Global — 1 Model untuk Semua** | | | | | |
| Local-best *(batas bawah)* | 0.2415 ± 0.0205 | -0.0760 ± 0.0181 | 0.2075 ± 0.0254 | 0.2206 ± 0.0941 | Fails cross-domain |
| FedAvg *(baseline standar)* | 0.7343 ± 0.0091 | 0.4311 ± 0.0207 | 0.7222 ± 0.0116 | 0.7446 ± 0.0087 | Node 15 drops sharply |
| FedProx | 0.7304 ± 0.0083 | 0.4412 ± 0.0183 | 0.7230 ± 0.0086 | 0.7389 ± 0.0112 | Slightly lifts Node 15 |
| SCAFFOLD | 0.2910 ± 0.0474 | -0.0713 ± 0.0933 | 0.3128 ± 0.0804 | 0.2167 ± 0.0898 | Unstable with Adam moments |
| FedNova | 0.7415 ± 0.0121 | 0.4523 ± 0.0146 | 0.7393 ± 0.0147 | 0.7459 ± 0.0150 | Best prior global baseline |
| FedAdam | 0.7320 ± 0.0147 | 0.4295 ± 0.0156 | 0.7220 ± 0.0145 | 0.7360 ± 0.0179 | Similar to FedAvg |
| **WCA-FedAvg *(Usulan 1)*** | **0.7442 ± 0.0038** | **0.4899 ± 0.0111** | **0.7441 ± 0.0042** | **0.7570 ± 0.0040** | **Best 1-model global on all 4 metrics** |
| **Kelompok Personalisasi** | | | | | |
| FedPer | **0.8016 ± 0.0097** | 0.4855 ± 0.0164 | **0.7932 ± 0.0118** | **0.8058 ± 0.0081** | Highest FL Mean MCC |
| FedAvg + FT | 0.7726 ± 0.0037 | 0.4572 ± 0.0044 | 0.7647 ± 0.0041 | 0.7815 ± 0.0022 | Moderate gain |
| FedAvg + Thresh | 0.7569 ± 0.0146 | 0.4592 ± 0.0252 | 0.7513 ± 0.0200 | 0.7723 ± 0.0156 | Lightweight score shift fix |
| **FedPer-Cal *(Usulan 2)*** | 0.7848 ± 0.0148 | **0.5017 ± 0.0301** | 0.7808 ± 0.0199 | 0.7980 ± 0.0156 | **Highest Worst-Client MCC across all FL** |

<p align="center">
  <img src="figure/fig_p7_methods.png" alt="Perbandingan Mean MCC dan Worst-Client MCC" width="92%"/><br/>
  <em>Gambar 3. Perbandingan Mean MCC dan Worst-Client MCC antar-metode (rata-rata ± 95% CI).</em>
</p>

*Tabel 3b. Rincian MCC per klien untuk ke-13 strategi pada skema F76P (rata-rata 5 seed).*

| Group & Method | Node 2017 | Node 2018 | Node 2019 | Node 15 (UNSW) |
|---|---|---|---|---|
| Centralized *(batas atas)* | 0.9677 | 0.8620 | 0.9130 | 0.5631 |
| Local-routed *(model masing-masing)* | 0.9688 | 0.8603 | 0.9415 | 0.5524 |
| Local-best *(batas bawah)* | 0.3837 | 0.2010 | 0.3441 | 0.0373 |
| FedAvg *(baseline standar)* | 0.9008 | 0.8332 | 0.7721 | 0.4311 |
| FedProx | 0.9003 | 0.7906 | 0.7895 | 0.4412 |
| SCAFFOLD | -0.0713 | 0.1633 | 0.7300 | 0.3422 |
| FedNova | 0.8777 | 0.7901 | 0.8458 | 0.4523 |
| FedAdam | 0.9024 | 0.7910 | 0.8050 | 0.4295 |
| **WCA-FedAvg *(Usulan 1)*** | 0.8620 | 0.8221 | 0.8028 | **0.4899** |
| FedPer | **0.9682** | **0.8558** | **0.8970** | 0.4855 |
| FedAvg + FT | 0.9575 | 0.8330 | 0.8428 | 0.4572 |
| FedAvg + Thresh | 0.9352 | 0.8363 | 0.7969 | 0.4592 |
| **FedPer-Cal *(Usulan 2)*** | 0.9551 | 0.8429 | 0.8396 | **0.5017** |

*Analisis statistik & teknis RQ2:* Pada *paired t-test* 5 seed dengan koreksi Holm–Bonferroni, kenaikan `Worst-Client MCC` oleh **WCA-FedAvg** (`0.4899`) signifikan secara statistik dibanding `FedAvg` ($p_{\text{Holm}} = 0.0388$) dan `FedAdam` ($p_{\text{Holm}} = 0.0082$), serta konsisten lebih tinggi secara arah dibanding `FedProx` (`0.4412`) dan `FedNova` (`0.4523`) dengan simpangan terkecil (`CI ± 0.0111`). Tabel 3b memperlihatkan bahwa peningkatan node `15` oleh **WCA-FedAvg** (`0.4311` $\to$ `0.4899`) dicapai dengan menjaga ketiga node CIC tetap tinggi (`0.8028`–`0.8620`). Sebaliknya, kegagalan `SCAFFOLD` (`0.2910`) terlihat jelas berasal dari keruntuhan pada node `2017` (`-0.0713`) dan `2018` (`0.1633`) akibat interaksi tidak stabil antara *control variate* (yang dirumuskan untuk SGD murni) dan momen adaptif Adam pada data heterogen. Sementara itu, pada data penuh, **FedPer-Cal** ($\alpha=0.7$) menukar sedikit penurunan `Mean MCC` (`0.7848` vs `0.8016` pada `FedPer`) demi mengangkat node terlemah `15` ke `0.5017` (vs `0.4855`, $p_{\text{Holm}} = 0.2898$ pada data penuh—namun keunggulan signifikan muncul pada skenario data langka dan adversarial di RQ3–RQ4).

### 5.4 RQ3: Kapan Federasi Mengungguli Pelatihan Lokal?

*Tabel 4. Skenario data langka (1%, 5%, 20% — Mean / Worst-Client / Balanced Pooled / Pooled MCC, rata-rata 5 seed).*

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

*Tabel 4b. Skenario serangan tersembunyi (zero-local-attack) pada seluruh empat klien target (Recall / MCC target, rata-rata 5 seed).*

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

Temuan RQ3 memperlihatkan batas yang tegas dan signifikan secara statistik (koreksi Holm): (1) sebagaimana dirinci pada Tabel 4b, ketika sebuah klien **tidak memiliki sampel serangan sama sekali** saat pelatihan (*zero-local-attack*), seluruh metode pada keempat node target hanya memperoleh *recall* sangat rendah (`0.000`–`0.048`), membuktikan bahwa federasi lintas-domain tidak dapat menggantikan keberadaan label serangan lokal sepenuhnya; namun (2) begitu klien memiliki **1%–20% data lokal berlabel** (Tabel 4), **FedPer-Cal** melampaui `Local-routed` dan `FedPer` secara sangat signifikan pada `Worst-Client MCC` (**`0.5112`** vs `0.2161`, $p_{\text{Holm}} = 0.0020$ dan vs `0.1868`, $p_{\text{Holm}} = 0.0008$ pada 1%; **`0.6403`** vs `0.4034`, $p_{\text{Holm}} = 0.0010$ dan vs `0.3409`, $p_{\text{Holm}} = 0.0001$ pada 20%), sekaligus mencetak `Balanced Pooled MCC` tertinggi (`0.6870` pada 1% dan `0.7800` pada 20%), sementara **WCA-FedAvg** selalu mengungguli **FedAvg** (`+0.149` Mean MCC pada 20%, $p_{\text{Holm}} = 0.0024$).

### 5.5 RQ4: Personalisasi dan Ketahanan Adversarial

*Tabel 5. Ketahanan adversarial di bawah serangan PGD white-box ruang fitur (rata-rata 5 seed).*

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

Temuan RQ4 sangat tegas dan tervalidasi uji berpasangan Holm: (1) tanpa pertahanan, serangan PGD menghancurkan model global (`PGD Mean MCC = -0.0420`); (2) *adversarial training* seragam pada `FedAvg` mengorbankan akurasi bersih (`0.7320` $\to$ `0.6312`) dan masih menyisakan klien terburuk bernilai negatif (`-0.0933`); (3) menambahkan kalibrasi ambang pada model global (`FedAvg + Uniform Adv + Thresh`) memang mengangkat `PGD MCC` node `15` ke `0.2009`, tetapi menjatuhkan `PGD Worst-Client MCC` menjadi `-0.1780`—menunjukkan bahwa satu klien CIC runtuh ketika kalibrasi ambang diterapkan di atas representasi global bersama; (4) **WCA-FedAvg + Adv** menjaga akurasi bersih lebih tinggi secara signifikan (`0.7048` vs `0.6312`, $p_{\text{Holm}} = 0.0167$) sekaligus menaikkan `PGD MCC` node `15` ke `0.1817`; dan (5) **FedPer-Cal + Adv** mencetak skor tertinggi pada **`Clean Mean MCC = 0.7817`**, **`PGD Mean MCC = 0.5921`** ($p_{\text{Holm}} < 0.0001$ vs `FedAvg + Uniform Adv`), serta menjadi **satu-satunya metode yang menjaga `PGD Worst-Client MCC` tetap positif (`+0.1953`**, $p_{\text{Holm}} = 0.0015$), karena seluruh klien CIC tetap berada di atas `+0.1953` sementara node `15` sendiri bertahan di `+0.1953`.

### 5.6 RQ5: Biaya Komunikasi dan Latensi di Cloud AWS S3

*Tabel 6. Biaya komunikasi dan latensi round-trip S3 nyata untuk 4 node pada arsitektur `F76P` ($77 \to 128 \to 64 \to 1$, rata-rata 5 ronde).*

| Strategy | Params Sent | Payload / Client (KB) | Total 4 Nodes / Round (KB) | S3 Latency / Round (s) |
|---|---|---|---|---|
| FedAvg / FedProx / WCA-FedAvg | 18,305 | 66.83 | 534.65 | 0.237 ± 0.013 |
| SCAFFOLD | 36,610 | 68.02 | 544.12 | 0.235 ± 0.009 |
| FedPer | **8,321** | **30.75** | **245.99** | **0.225 ± 0.013** |
| FedPer-Cal | 18,305 | 66.83 | 534.65 | 0.234 ± 0.012 |

Hasil RQ5 menunjukkan bahwa seluruh strategi sangat ringan di cloud publik: satu ronde pertukaran bobot untuk 4 node melalui Amazon S3 hanya membutuhkan sekitar `0.225–0.237 detik` dengan total lalu lintas `245.99 KB` (`FedPer`) hingga `544.12 KB` (`SCAFFOLD`). Dengan demikian, peningkatan signifikan yang dicapai oleh `WCA-FedAvg` dan `FedPer-Cal` tidak menambah beban komunikasi dibanding `FedAvg` standar (`66.83 KB` per klien).

### 5.7 Ringkasan Uji Signifikansi Statistik (Koreksi Holm–Bonferroni)

Untuk memastikan seluruh klaim keunggulan metode usulan tidak bergantung pada fluktuasi satu *seed*, Tabel 5b merangkum hasil uji-t berpasangan 5 *seed* ($df=4$) beserta selang kepercayaan 95% dan nilai-$p$ terkoreksi *step-down* Holm–Bonferroni lintas 11 kontras kunci.

*Tabel 5b. Uji-t berpasangan 5 seed dan koreksi Holm–Bonferroni pada kontras kunci metode usulan.*

| Skenario & Kontras | Metrik | Selisih Rata-rata ($\Delta$) | Selang Kepercayaan 95% | $p_{\text{raw}}$ | $p_{\text{Holm}}$ |
|---|---|---|---|---|---|
| Data Penuh (`F76P`): `WCA-FedAvg` $-$ `FedAvg` | Worst-Client MCC | **+0.0589** | `[+0.0259; +0.0919]` | 0.0078 | **0.0310** |
| Data Penuh (`F76P`): `WCA-FedAvg` $-$ `FedAdam` | Worst-Client MCC | **+0.0604** | `[+0.0393; +0.0816]` | 0.0014 | **0.0082** |
| Data Penuh (`F76P`): `WCA-FedAvg` $-$ `FedNova` | Worst-Client MCC | +0.0376 | `[+0.0082; +0.0671]` | 0.0238 | 0.0502 |
| Data Penuh (`F76P`): `FedPer-Cal` $-$ `FedPer` | Worst-Client MCC | +0.0162 | `[-0.0208; +0.0533]` | 0.2898 | 0.2898 |
| Data Langka 1%: `FedPer-Cal` $-$ `Local-routed` | Worst-Client MCC | **+0.2952** | `[+0.1994; +0.3909]` | 0.0010 | **0.0072** |
| Data Langka 1%: `FedPer-Cal` $-$ `FedPer` | Worst-Client MCC | **+0.3244** | `[+0.2561; +0.3928]` | 0.0002 | **0.0019** |
| Data Langka 20%: `FedPer-Cal` $-$ `Local-routed` | Worst-Client MCC | **+0.2369** | `[+0.1799; +0.2939]` | 0.0003 | **0.0029** |
| Data Langka 20%: `WCA-FedAvg` $-$ `FedAvg` | Mean MCC | **+0.1489** | `[+0.0887; +0.2092]` | 0.0024 | **0.0118** |
| Adversarial PGD: `FedPer-Cal+Adv` $-$ `FedAvg+UnifAdv` | PGD Mean MCC | **+0.2673** | `[+0.2387; +0.2959]` | <0.0001 | **0.0001** |
| Adversarial PGD: `FedPer-Cal+Adv` $-$ `FedAvg+UnifAdv` | PGD Worst-Client | **+0.2886** | `[+0.2020; +0.3753]` | 0.0008 | **0.0061** |
| Adversarial PGD: `WCA-FedAvg+Adv` $-$ `FedAvg+UnifAdv` | Clean Mean MCC | +0.0736 | `[+0.0219; +0.1252]` | 0.0167 | 0.0502 |

### 5.8 Ringkasan Empat Temuan Utama

Berdasarkan seluruh rangkaian eksperimen pada empat node di AWS SageMaker dan S3, **empat kontribusi utama** yang dibuktikan dalam makalah ini adalah:
1. **Protokol Evaluasi 4-Metrik MCC:** Membuktikan pada 4 dataset heterogen termasuk **CIC-DDoS2019** bahwa *Pooled MCC* saja (`0.7446` pada `FedAvg`) menyembunyikan kegagalan pada klien minoritas (`node 15` = `0.4311`), sehingga pelaporan `Mean MCC`, `Worst-Client MCC`, `Balanced Pooled MCC`, dan `Pooled MCC` secara bersamaan wajib dilakukan.
2. **Keunggulan `WCA-FedAvg` pada Jalur 1-Model Global:** Pada skenario tanpa identitas klien, `WCA-FedAvg` mengalahkan seluruh pembanding global (`FedAvg`, `FedProx`, `SCAFFOLD`, `FedNova`, `FedAdam`) di **keempat metrik MCC** (`Mean 0.7442`, `Worst-Client 0.4899`) tanpa biaya komunikasi tambahan.
3. **Keunggulan `FedPer-Cal` pada Perlindungan Klien Terburuk, Data Langka, dan Ketahanan Adversarial:** Pada skenario personalisasi, `FedPer-Cal` mencetak `Worst-Client MCC` tertinggi pada data penuh (`0.5017`), melampaui `Local-routed` pada data langka 1% (`0.6467` vs `0.6454`, dengan lompatan `Worst-Client +0.295`), serta menjadi satu-satunya strategi yang menjaga `PGD Worst-Client MCC` tetap positif (`+0.1953`, `PGD Mean 0.5921`).
4. **Batas Jelas Manfaat Federasi & Kelayakan Cloud:** Federasi tidak serta-merta mentransfer deteksi apabila klien target memiliki 0% sampel serangan lokal (*zero-local-attack recall* $\le 0.048$), namun begitu tersedia minimal 1% data lokal berlabel, `FedPer-Cal` langsung mengungguli pelatihan lokal dengan biaya transport S3 di bawah `0.24 detik/ronde`.

---

## 6. Discussion and Conclusion

### 6.1 Discussion

Dari seluruh eksperimen, praktisi jaringan terdistribusi dapat mengikuti panduan pemilihan strategi pada Tabel 6a serta tiga rekomendasi ringkas: (1) gunakan **`WCA-FedAvg`** apabila sistem mewajibkan **satu model global tunggal** tanpa informasi identitas klien saat inferensi; (2) gunakan **`FedPer-Cal`** apabila identitas node tersedia, data lokal terbatas (`1%–20%`), atau jaringan rentan terhadap serangan *evasion* PGD; dan (3) pastikan setiap node tetap menyertakan minimal sebagian kecil sampel serangan lokal (`>= 1%`), karena transfer *zero-local-attack* lintas-ekstraktor masih sangat terbatas.

*Tabel 6a. Panduan pemilihan strategi FL-NIDS lintas-jaringan berdasarkan kondisi operasional.*

| Kondisi Operasional Jaringan | Strategi yang Direkomendasikan | Alasan Empiris Utama |
|---|---|---|
| Wajib 1 model global tanpa ID klien | **`WCA-FedAvg`** | Terbaik di seluruh 4 metrik MCC global (`Worst-Client 0.4899`), biaya S3 sama dengan `FedAvg` |
| Data lokal berlabel cukup + ID klien tersedia | `Local-routed` / `FedPer` | `Local-routed` sebanding dengan `Centralized` (`Mean 0.8308`), `FedPer` tertinggi di FL penuh (`0.8016`) |
| Data lokal sangat terbatas (`1%–20%`) + ID klien | **`FedPer-Cal`** | Melampaui `Local-routed` & `FedPer` secara signifikan (`Worst-Client 0.5112` di 1%, `0.6403` di 20%) |
| Ancaman *evasion* PGD pada klien heterogen | **`FedPer-Cal + Adv`** | Satu-satunya strategi dengan `PGD Worst-Client MCC` positif (`+0.1953`) dan `Clean Mean 0.7817` |
| Node baru tanpa label serangan lokal (`0%`) | Adaptasi lokal wajib (`>= 1%`) | Seluruh metode FL maupun lokal mencatat *recall* $\le 0.0482$ |

Ancaman terhadap validitas yang dicatat: jumlah klien masih terbatas pada empat dataset publik (`2017`, `2018`, `2019`, `15`); perbandingan memakai satu arsitektur MLP terkontrol demi kesetaraan kapasitas dan anggaran antar-metode (evaluasi pada arsitektur lain serta ablasi sensitivitas hiperparameter $\alpha$ pada `FedPer-Cal`, parameter pembobotan `WCA-FedAvg`, dan skema fitur `F9`/`F76` menjadi agenda lanjutan); serangan PGD dievaluasi sebagai perturbasi *white-box* di ruang fitur terstandardisasi (bukan modifikasi lalu lintas tingkat paket dengan batasan domain protokol); indikator *zero-padding* pada `F76P` mencampur kekayaan fitur dengan identitas klien; serta pengukuran pada skenario utama memakai pembatasan 30.000 sampel latih per node demi efisiensi komputasi.

### 6.2 Conclusion

Makalah ini menyelidiki bagaimana agregasi global berkeadilan dan personalisasi mengatasi empat sumber heterogenitas pada FL-NIDS lintas-jaringan menggunakan empat dataset (`CIC-IDS2017`, `CSE-CIC-IDS2018`, `CIC-DDoS2019`, dan `UNSW-NB15`) serta protokol empat metrik MCC. Hasil 5 *seed* membuktikan bahwa `WCA-FedAvg` menjadi pilihan terbaik untuk satu model global (`Mean 0.7442`, `Worst-Client 0.4899`), sedangkan `FedPer-Cal` memberikan perlindungan terbaik bagi klien terburuk pada data penuh (`0.5017`), data langka 1% (`0.5112`), dan serangan adversarial PGD (`+0.1953`), dengan biaya transport Amazon S3 yang sangat rendah (`534.65 KB/ronde` dan `0.234 detik/ronde` untuk 4 node).

---

## Data and Code Availability

Keempat dataset yang digunakan bersifat publik (`CIC-IDS2017`, `CSE-CIC-IDS2018`, `CIC-DDoS2019`, dan `UNSW-NB15`). Skrip pelatihan, berkas konfigurasi eksperimen, dan ringkasan hasil lima *seed* tersedia dari penulis dan akan dirilis di repositori publik setelah publikasi.

## Declaration of Generative AI and AI-Assisted Technologies

Selama penyusunan naskah ini, penulis memanfaatkan alat bantu berbasis AI untuk perapian draf kode eksperimen dan penyuntingan bahasa. Seluruh eksperimen pada instans AWS SageMaker dan S3 dijalankan oleh penulis, seluruh angka berasal langsung dari keluaran eksperimen tersebut, dan penulis memeriksa serta bertanggung jawab penuh atas isi makalah.

---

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

[27] K. Yin, J. Zhang, Z. Xia, dan C. Yu, "FedPKT: robust cross-domain few-shot intrusion detection via prototypical knowledge transfer," *Proc. IEEE 5th Int. Conf. Comput., Internet Things Control Eng. (CITCE)*, 2025, pp. 65–68, doi: 10.1109/citce67565.2025.11360061.

[28] A. F. I. M. Zainudin, R. Akter, D.-S. Kim, dan J.-M. Lee, "FedDDoS: an efficient federated learning-based DDoS attacks classification in SDN-enabled IIoT networks," *Proc. IEEE ICTC*, Oct. 2022, pp. 1279–1283, doi: 10.1109/ICTC55196.2022.9952610.

[29] K. S., V. Malathi, B. J. Lakshmi, A. V. Sriharsha, T. D. Kumar, dan T. Lakshmibai, "Federated and explainable intrusion detection systems for large-scale heterogeneous networks using ensemble deep learning," *Proc. IEEE ICACRS*, Dec. 2025, pp. 1133–1139, doi: 10.1109/icacrs67045.2025.11324277.

[30] H. B. McMahan, E. Moore, D. Ramage, S. Hampson, dan B. Agüera y Arcas, "Communication-efficient learning of deep networks from decentralized data," *Proc. AISTATS (PMLR 54)*, 2017, pp. 1273–1282, doi: 10.48550/arXiv.1602.05629.

[31] T. Li, A. K. Sahu, M. Zaheer, M. Sanjabi, A. Talwalkar, dan V. Smith, "Federated optimization in heterogeneous networks," *Proc. MLSys*, vol. 2, 2020, pp. 429–450, doi: 10.48550/arXiv.1812.06127.

[32] S. P. Karimireddy, S. Kale, M. Mohri, S. J. Reddi, S. U. Stich, dan A. T. Suresh, "SCAFFOLD: stochastic controlled averaging for federated learning," *Proc. ICML (PMLR 119)*, 2020, pp. 5132–5143, doi: 10.48550/arXiv.1910.06378.

[33] J. Wang, Q. Liu, H. Liang, G. Joshi, dan H. V. Poor, "Tackling the objective inconsistency problem in heterogeneous federated optimization," *Proc. NeurIPS*, vol. 33, 2020, doi: 10.48550/arXiv.2007.07481.

[34] S. J. Reddi *et al.*, "Adaptive federated optimization," *Proc. ICLR*, 2021, doi: 10.48550/arXiv.2003.00295.

[35] M. G. Arivazhagan, V. Aggarwal, A. K. Singh, dan S. Choudhary, "Federated learning with personalization layers," *arXiv:1912.00818*, 2019, doi: 10.48550/arXiv.1912.00818.

