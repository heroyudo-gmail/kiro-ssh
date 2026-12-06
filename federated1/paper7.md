# Personalized Federated Learning for Heterogeneous Network Intrusion Detection across Distributed Networks

> Terjemahan Indonesia dari `paper7.tex` (isi sama). Status: **kerangka**. Tanda **[TBD]** = belum ada hasil.
> Aturan: tanpa SFM; hanya metode yang sudah terpublikasi; semua angka [TBD] sampai dijalankan.
> Tabel paper 7 harus berisi hasil BARU (setup kuat, personalisasi), bukan salinan tabel paper 6.
> Rencana lengkap: `rencana.md`.

**Penulis:** Hero Yudo Martono, Iwan Syarif, Ferry Astika Saputra (Politeknik Elektronika Negeri Surabaya).

---

## Abstrak

Node-node jaringan yang ingin melatih model deteksi intrusi secara bersama jarang memiliki kondisi yang sama. Ekstraktor aliran yang dipakai berbeda sehingga fiturnya pun berbeda, skala lalu lintasnya tidak sama, dan proporsi serangannya bervariasi. Pertahanan yang menguntungkan satu node jaringan juga dapat merugikan node jaringan lain. Akibatnya, satu model federated global tidak dapat melayani semua node jaringan secara setara. Makalah ini meneliti apakah metode agregasi global lanjutan maupun strategi personalisasi dapat mengatasi ketimpangan tersebut. Kami membandingkan model global standar (FedAvg), varian agregasi global untuk data heterogen (FedProx, SCAFFOLD, FedNova, FedAdam), pelatihan lokal (Local-only dan Local-routed), serta strategi personalisasi (FedPer, fine-tuning lokal, dan threshold keputusan per klien) bersama batas atas terpusat (Centralized). Perbandingan dilakukan pada tiga klien (CIC-IDS2017, CSE-CIC-IDS2018, dan UNSW-NB15) dengan satu protokol evaluasi berbasis MCC (per klien, rata-rata tiga node, dan klien terburuk) dan satu setup pelatihan. Kami menjawab empat pertanyaan: strategi mana yang mengangkat klien yang paling dirugikan; kapan federasi mengungguli pelatihan lokal, yaitu saat data lokal sedikit atau saat serangan hanya terlihat oleh klien lain; apakah personalisasi memulihkan ketahanan klien yang rusak akibat adversarial training seragam; dan berapa biaya setiap strategi pada testbed cloud AWS. Hasil: **[TBD]**.

**Kata kunci:** federated learning; personalized federated learning; network intrusion detection; heterogenitas data; heterogenitas fitur; ketahanan adversarial; MCC; deployment cloud.

---

## 1. Introduction

Organisasi memegang data lalu lintas yang tidak dapat dibagikan, namun detektor yang dilatih pada satu node jaringan berpindah dengan buruk ke node jaringan lain. Federated learning (FL) memungkinkan mereka melatih bersama sementara lalu lintas mentah tetap lokal [1], dan literatur FL-NIDS sangat luas [1–4]. Namun sebagian besar studi melatih satu model global, melaporkan akurasi atau F1 pada data yang sangat tidak seimbang, serta hanya menyajikan nilai rata-rata atau metrik gabungan (*pooled*). Padahal, dari telaah 78 makalah FL-NIDS periode 2020–2026, hanya tiga makalah yang melaporkan *Matthews Correlation Coefficient* (MCC) secara eksplisit, dan belum ada benchmark MCC lintas-dataset yang membandingkan algoritma FL pada protokol yang sama. Rata-rata atau skor gabungan menyembunyikan siapa yang menanggung biaya model bersama: pada klien yang heterogen, model global dapat menguntungkan sebagian node jaringan dan gagal pada node jaringan lain [4], [5]. Selain itu, validasi pada lingkungan cloud publik nyata (seperti AWS EC2) untuk skenario heterogen dan adversarial masih jarang dilaporkan.

Heterogenitas pada node-node jaringan terdistribusi memiliki setidaknya empat sumber. (i) **Heterogenitas fitur**: node jaringan memakai ekstraktor berbeda (CICFlowMeter versus Argus/Bro), sehingga fitur bersama menyusut menjadi beberapa kolom. (ii) **Heterogenitas skala**: fitur yang sama memiliki rentang berbeda di tiap node jaringan, sehingga cara data dinormalisasi mengubah kesimpulan. (iii) **Heterogenitas label**: rasio serangan sangat berbeda antar-node jaringan. (iv) **Heterogenitas ketahanan**: pertahanan yang seragam tidak memengaruhi semua node jaringan dengan cara yang sama.

Studi kami sebelumnya pada dataset yang sama menemukan bahwa model global mengungguli model satu node pada test gabungan, tetapi juga bahwa, di bawah setup pelatihan yang lebih kuat, model local-only sama akuratnya dengan metode federated mana pun pada domainnya sendiri **[TBD]** (sitasi paper 6 setelah tersedia). Itu menyisakan pertanyaan terbuka bagi praktisi: jika sebuah node jaringan sudah dapat berlatih baik sendirian, *apa yang didapat dari berfederasi, dan bagaimana model bersama harus disesuaikan untuk tiap node jaringan?*

Makalah ini menjawabnya dengan perbandingan terkontrol antara metode agregasi global lanjutan dan strategi personalisasi. Kontribusi kami: (1) protokol evaluasi berbasis MCC yang melaporkan hasil per klien, rata-rata tiga node dengan bobot setara (1:1:1), dan klien terburuk, bukan hanya rata-rata gabungan, serta menetapkan cara menormalisasi data uji; (2) perbandingan sepuluh strategi (baseline non-FL, lima varian 1-model global, dan tiga strategi personalisasi) di bawah satu setup pelatihan yang kuat pada tiga klien heterogen; (3) dua skenario tekanan yang menunjukkan kapan federasi membantu, yaitu data lokal langka dan serangan yang hanya terlihat oleh klien lain; (4) pengujian apakah personalisasi per klien memulihkan ketahanan di tempat adversarial training seragam gagal; dan (5) biaya cloud terukur per strategi pada instans AWS EC2. Kami tidak mengusulkan metode agregasi baru dan tidak memakai semantic feature mapping; penyelarasan fitur adalah irisan nama kolom atau zero-padding, diperlakukan sebagai setup.

---

## 2. Related Work

*FL untuk deteksi intrusi dan masalah metrik evaluasi.* Federated learning (FL) memungkinkan organisasi melatih sistem deteksi intrusi (NIDS) secara kolaboratif tanpa mengeluarkan lalu lintas mentah dari jaringan lokal [1–4]. Berbagai varian optimasi dan agregasi telah dikembangkan untuk meningkatkan efisiensi dan akurasi deteksi pada jaringan terdistribusi dan IoT [7–10]. Meskipun demikian, sebagian besar studi mengevaluasi model pada partisi dari satu dataset yang sama dan hanya melaporkan akurasi atau F1 secara gabungan (*pooled*). Pada trafik intrusi yang sangat tidak seimbang, akurasi dapat menyesatkan dan skor gabungan menutupi kegagalan pada klien minoritas; dari 78 makalah FL-NIDS periode 2020–2026 yang ditelaah, hanya tiga makalah yang melaporkan MCC secara eksplisit, dan belum ada benchmark MCC terstandar untuk skenario lintas-dataset.

*Heterogenitas klien: perbaikan model global versus personalisasi.* Ketika FL diterapkan lintas jaringan atau lintas dataset, performa model global menurun tajam akibat perbedaan distribusi kelas, skala fitur, dan ekstraktor fitur [5]. Untuk mempertahankan satu model global bersama di tengah data non-IID, sejumlah penelitian mengusulkan koreksi *client drift* maupun penyelarasan lintas-domain, seperti klasterisasi klien [12], penyelarasan graf dan perilaku [6], [13], serta desain hierarkis [14], di samping algoritma agregasi standar seperti FedProx, SCAFFOLD, FedNova, dan FedAdam/FedYogi. Sebaliknya, pendekatan *personalized FL* seperti distilasi pengetahuan dinamis [11], pemisahan lapisan lokal-global (FedPer), *fine-tuning* lokal, dan penyesuaian *threshold* per klien berupaya menyesuaikan model bagi tiap node jaringan. Namun, perbandingan terkontrol antara varian agregasi global lanjutan dan strategi personalisasi di bawah satu protokol normalisasi dan arsitektur yang sama masih jarang dilakukan.

*Ketahanan adversarial yang tidak seragam antar-klien.* Selain heterogenitas data dan fitur, FL-NIDS terdistribusi rentan terhadap serangan *evasion* di ruang fitur maupun pembaruan jahat pada proses agregasi. Literatur telah mengusulkan pertahanan berbasis *adversarial training*, agregasi robust seperti Multi-Krum, serta kerangka FL tepercaya [15–20], sementara kajian benchmark adversarial menyoroti adanya *trade-off* antara akurasi bersih dan ketahanan [21–23]. Yang belum banyak diuji adalah dampak heterogenitas terhadap pertahanan tersebut: penerapan *adversarial training* yang seragam pada satu model global dapat menaikkan ketahanan satu klien namun justru merusak performa klien lain yang memiliki ruang fitur dan rasio serangan berbeda.

*Muara ke penelitian ini.* Berdasarkan celah di atas, studi ini menyusun evaluasi terkontrol yang secara langsung menguji (1) apakah varian satu-model global lanjutan (FedProx, SCAFFOLD, FedNova, FedAdam) mampu mengangkat klien terlemah tanpa kehilangan kemampuan lintas-node, atau kapan strategi personalisasi (FedPer, *fine-tuning* lokal, dan *threshold* per klien) lebih diperlukan; (2) seberapa adil hasil tersebut jika diukur dengan protokol MCC (per klien, rata-rata tiga node 1:1:1, dan klien terburuk) pada tiga dataset dengan perbedaan fitur, skala, kelas, dan kerentanan adversarial sekaligus; (3) pada kondisi apa federasi benar-benar mengungguli pelatihan lokal (data langka dan serangan tersembunyi); serta (4) berapa biaya komunikasi dan latensi nyatanya pada testbed cloud AWS EC2.
> TODO: tambahkan sitasi tambahan dari `soa_fl.md` ([18]–[27], termasuk Ali & Basulaim 2026 dan Johnsson dkk. 2026) setelah DOI diverifikasi.

---

## 3. Problem Setting and Evaluation Protocol

### 3.1 Heterogeneous Clients

Tiga klien sebelumnya kini diperluas menjadi **empat klien** yang masing-masing memegang satu dataset: CIC-IDS2017 (**2017**), CSE-CIC-IDS2018 (**2018**), dan CIC-DDoS2019 (**2019**) yang diekstrak dengan CICFlowMeter (76 fitur bersama), serta UNSW-NB15 (**15**) yang diekstrak dengan Argus/Bro (sembilan fitur yang selaras dengan klien CIC dari total 42 fitur aslinya). Rasio serangan dan pola lalu lintas sangat berbeda antar-node (Tabel 1, **[TBD]**: diisi setelah deduplikasi dan pra-pemrosesan final).

*Tabel 1. Empat klien dan heterogenitasnya (diisi setelah pembersihan data).*

| Node | Dataset | Ekstraktor | Fitur Asli $\to$ Pakai | Aliran Latih | Aliran Uji | Rasio Serangan (Uji) |
|---|---|---|---|---|---|---|
| **2017** | CIC-IDS2017 | CICFlowMeter | 76 $\to$ 76 | [TBD] | [TBD] | [TBD] |
| **2018** | CSE-CIC-IDS2018 | CICFlowMeter | 76 $\to$ 76 | [TBD] | [TBD] | [TBD] |
| **2019** | CIC-DDoS2019 | CICFlowMeter | 76 $\to$ 76 | [TBD] | [TBD] | [TBD] |
| **15** | UNSW-NB15 | Argus/Bro | 42 $\to$ 9 | [TBD] | [TBD] | [TBD] |

![Arsitektur Sistem Federated Learning Lintas-Jaringan](figure/fig_fl_architecture.png)
*Gambar 1. Arsitektur dasar sistem FL lintas-jaringan (versi 3 node dari studi sebelumnya; akan diperbarui ke 4 node setelah eksperimen `p7_01` selesai).*

![Skema Penyelarasan Fitur F9 dan F76P](figure/fig_feature_alignment.png)
*Gambar 2. Skema penyelarasan fitur antara klien CICFlowMeter dan Argus/Bro (`F9` vs `F76P`).*

Dua tampilan input utama dipakai: irisan sembilan fitur (**F9**), dan tampilan zero-padded (**F76P**, skema utama) di mana input UNSW diisi nol hingga 76 fitur ditambah satu input indikator yang bernilai satu untuk klien CIC (total 77 fitur input). Tampilan **F76** tanpa indikator dapat disertakan sebagai ablasi untuk memisahkan efek kelengkapan fitur dari identitas klien.

### 3.2 Evaluation Protocol

Test set tiap klien dinormalisasi dengan statistik latih klien itu sendiri (*signed-log* + *z-score*), sama seperti data latih dinormalisasi. Data dideduplikasi, tumpang tindih antar-dataset diperiksa, dan split berbasis waktu dipakai bila tersedia (misal pada **2019**: `01-12` latih vs `03-11` uji) **[TBD]**.

Untuk mengukur kinerja secara adil pada $K=4$ node (masing-masing memiliki *confusion matrix* $\mathbf{C}_k = (\text{TP}_k, \text{TN}_k, \text{FP}_k, \text{FN}_k)$ dan jumlah sampel uji $N_k$), kami menggunakan **4 Metrik MCC** yang mengukur empat sisi berbeda:
1. **Mean MCC** $=\frac{1}{K}\sum_{k=1}^{K}\text{MCC}(\mathbf{C}_k)$ — rata-rata aritmetika antar-node dengan hak suara setara (`1:1:1:1`).
2. **Worst-Client MCC** $=\min_{k}\text{MCC}(\mathbf{C}_k)$ — skor klien terlemah sebagai batas aman keadilan (*fairness* / minimax).
3. **Balanced Pooled MCC** $=\text{MCC}\!\left(\sum_{k=1}^{K}\frac{\mathbf{C}_k}{N_k}\right)$ — performa gabungan jaringan setelah porsi *confusion matrix* tiap klien disetarakan.
4. **Pooled MCC** $=\text{MCC}\!\left(\sum_{k=1}^{K}\mathbf{C}_k\right)$ — performa gabungan murni per *flow* (diagnostik pembanding studi FL konvensional).

---

## 4. Global, Personalization, and Proposed Strategies Under Study

Semua strategi memakai satu arsitektur MLP ($d \to 128 \to 64 \to 1$) dan satu setup pelatihan: transformasi logaritmik bertanda diikuti z-score per klien, Adam ($\text{lr}=10^{-3}$), 30 ronde satu epoch lokal **[TBD]**.

**Kelompok A — Baseline Non-FL & Satu Model Global** *(tidak butuh identitas klien saat inferensi)*:
1. **Local-routed:** tiap klien diuji pada model lokalnya sendiri.
2. **Local-best:** satu model lokal tunggal terbaik diuji lintas semua node (batas bawah lintas-domain).
3. **Centralized:** seluruh data latih digabung di pusat (batas atas ideal; tidak boleh di FL nyata).
4. **FedAvg:** baseline satu model global standar.
5. **FedProx:** FedAvg dengan suku proksimal $\mu$ untuk menahan *client drift*.
6. **SCAFFOLD:** koreksi *client drift* menggunakan *control variate*.
7. **FedNova:** normalisasi jumlah langkah pembaruan lokal antar klien.
8. **FedAdam:** agregasi dengan optimizer adaptif Adam di sisi server.
9. **WCA-FedAvg *(Calon Usulan 1)*:** agregasi 1 model global yang memberi bobot tambahan pada klien dengan MCC validasi terendah agar klien minoritas (seperti node **15**) tidak kalah suara oleh klien besar.

**Kelompok B — Strategi Personalisasi** *(setiap klien memperoleh model atau titik operasi khusus)*:
10. **FedPer:** lapisan pertama ($W_1$) tetap lokal; lapisan sisanya dirata-rata di server.
11. **FedAvg + FT:** model global FedAvg di-*fine-tune* beberapa epoch di tiap klien.
12. **FedAvg + Thresh:** model global dipertahankan; tiap klien memilih *threshold* keputusan optimal pada data validasi lokal.
13. **FedPer-Cal *(Calon Usulan 2)*:** *soft-mixing* lapisan pertama ($W_1$ gabungan lokal dan global dengan bobot $\alpha$) ditambah kalibrasi *threshold* keputusan berbasis MCC validasi lokal untuk menyembuhkan pergeseran skor.

---

## 5. Experimental Setup

Lima seed {13, 42, 101, 202, 303}; rata-rata dan interval kepercayaan 95%. Eksperimen berjalan dalam simulasi, divalidasi terhadap tiga instans EC2 `t3.medium` yang bertukar bobot lewat Amazon S3 **[TBD]** (sebutkan hasil mana yang dari EC2). Skenario:

- **Utama:** data lokal penuh.
- **Data langka:** 1%, 5%, dan 20% dari set latih lokal tiap klien **[TBD]**.
- **Serangan tersembunyi:** satu famili serangan dihapus dari data latih satu klien tetapi ada pada klien lain **[TBD]**.
- **Adversarial:** FGSM dan PGD di ruang fitur dengan model ancaman white-box; perturbasi di-clip per fitur dan tidak dibatasi agar konsisten protokol, sehingga ASR adalah ukuran worst-case ruang-fitur, bukan tingkat paket.

---

## 6. Results (Rancangan Tabel & Nilai yang Diharapkan)

> **Catatan:** Seluruh sel **`[TBD]`** akan diisi dari hasil eksperimen nyata di AWS (`p7_01_summary.csv` & eksperimen lanjutan). Angka pada kolom **Target / Nilai Diharapkan** adalah patokan hipotesis berdasarkan hasil historis Paper 6 (skema F76P) untuk memverifikasi klaim paper.

### 6.1 RQ1: Seberapa Besar Heterogenitas Merugikan Model Global?

*Tabel 2. Dampak heterogenitas: model global (FedAvg) vs pelatihan lokal pada skema F76P.*

| Metode | 2017 | 2018 | 2019 | 15 | Mean MCC | Worst-Client MCC | Pooled MCC |
|---|---|---|---|---|---|---|---|
| Local-best *(1 model lintas node)* | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] |
| Local-routed *(model masing-masing)* | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] |
| FedAvg *(1 model global standar)* | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] |

### 6.2 RQ2: Perbandingan 13 Metode dengan 4 Metrik MCC (Tabel Utama)

*Tabel 3. Hasil perbandingan seluruh metode pada skema F76P (rata-rata ± 95% CI dari 5 seed).*

| Kelompok & Metode | Mean MCC | Worst-Client MCC | Balanced Pooled MCC | Pooled MCC | Target / Nilai Diharapkan (Patokan) |
|---|---|---|---|---|---|
| Centralized *(batas atas)* | [TBD] | [TBD] | [TBD] | [TBD] | *~0.83 (Worst ~0.65)* |
| Local-routed *(model masing-masing)* | [TBD] | [TBD] | [TBD] | [TBD] | *~0.83 (Worst ~0.66)* |
| **Kelompok A — 1 Model Global** | | | | | |
| Local-best *(batas bawah)* | [TBD] | [TBD] | [TBD] | [TBD] | *~0.35–0.50* |
| FedAvg *(baseline standar)* | [TBD] | [TBD] | [TBD] | [TBD] | *~0.73 (Worst ~0.46)* |
| FedProx | [TBD] | [TBD] | [TBD] | [TBD] | *~0.75 (Worst ~0.51)* |
| SCAFFOLD | [TBD] | [TBD] | [TBD] | [TBD] | *~0.76 (Worst ~0.52)* |
| FedNova | [TBD] | [TBD] | [TBD] | [TBD] | *~0.76 (Worst ~0.52)* |
| FedAdam | [TBD] | [TBD] | [TBD] | [TBD] | *~0.77 (Worst ~0.53)* |
| **WCA-FedAvg *(Usulan 1)*** | **[TBD]** | **[TBD]** | **[TBD]** | **[TBD]** | ***Target: Mean ~0.79, Worst ~0.60 (Ungguli FedAvg/FedProx/SCAFFOLD)*** |
| **Kelompok B — Personalized FL** | | | | | |
| FedPer | [TBD] | [TBD] | [TBD] | [TBD] | *~0.80 (Worst ~0.55)* |
| FedAvg + Thresh | [TBD] | [TBD] | [TBD] | [TBD] | *~0.79 (Worst ~0.58)* |
| FedAvg + FT | [TBD] | [TBD] | [TBD] | [TBD] | *~0.82 (Worst ~0.62)* |
| **FedPer-Cal *(Usulan 2)*** | **[TBD]** | **[TBD]** | **[TBD]** | **[TBD]** | ***Target: Mean ~0.83+, Worst ~0.65+ (Samai/Lampaui Centralized & Local-routed)*** |

### 6.3 RQ3: Kapan Federasi Mengungguli Pelatihan Lokal?

*Tabel 4. Skenario data langka (1%, 5%, 20%) dan serangan tersembunyi (hidden-attack recall).*

| Skenario | Local-routed | FedAvg | WCA-FedAvg *(Usulan 1)* | FedPer-Cal *(Usulan 2)* | Target Diharapkan |
|---|---|---|---|---|---|
| Data lokal 1% (Mean MCC) | [TBD] | [TBD] | [TBD] | [TBD] | *FL & Usulan > Local-routed* |
| Data lokal 5% (Mean MCC) | [TBD] | [TBD] | [TBD] | [TBD] | *FL & Usulan > Local-routed* |
| Data lokal 20% (Mean MCC) | [TBD] | [TBD] | [TBD] | [TBD] | *Gap mulai menyempit* |
| Serangan tersembunyi (Recall) | [TBD] | [TBD] | [TBD] | [TBD] | *FL mendeteksi serangan yang nol di lokal* |

> Jika federasi tidak menang di skenario mana pun, klaimnya berubah menjadi "kapan federasi tidak diperlukan".

### 6.4 RQ4: Personalisasi dan Ketahanan Adversarial

*Tabel 5. Ketahanan adversarial di bawah serangan PGD (white-box ruang fitur).*

| Strategi Pertahanan | Clean Mean MCC | PGD Mean MCC | PGD Worst-Client MCC (Node 15) | Pergeseran Skor |
|---|---|---|---|---|
| FedAvg (tanpa adv. training) | [TBD] | [TBD] | [TBD] | [TBD] |
| Adversarial Training Seragam | [TBD] | [TBD] | [TBD] | [TBD] *(Node 15 rusak)* |
| Adversarial Training 1 Klien | [TBD] | [TBD] | [TBD] | [TBD] |
| **FedPer-Cal / Per-Client Threshold** | **[TBD]** | **[TBD]** | **[TBD]** | ***Memulihkan Node 15*** |

### 6.5 RQ5: Biaya Komunikasi dan Latensi di Cloud AWS EC2

*Tabel 6. Biaya per ronde pada testbed AWS EC2 (`t3.medium` + S3).*

| Strategi | Payload per Ronde (KB) | Latensi per Ronde (detik) | Catatan |
|---|---|---|---|
| FedAvg / FedProx / WCA-FedAvg | [TBD] | [TBD] | *~300 KB, ~16 dtk pada pengukuran awal* |
| SCAFFOLD | [TBD] | [TBD] | *~2× payload (bobot + control variate)* |
| FedPer / FedPer-Cal | [TBD] | [TBD] | *Lebih hemat bandwidth ($W_1$ lokal/parsial)* |

### 6.6 Ringkasan Nilai yang Diharapkan & Klaim Utama Paper

Jika hasil eksperimen memenuhi target di atas, **empat klaim utama** yang akan diangkat pada naskah final (target **JOIV — Scopus Q2 / SINTA 1**) adalah:
1. **Klaim Protokol Evaluasi MCC (Menjawab Gap f):** Memperkenalkan protokol 4-metrik MCC (`Mean`, `Worst-Client`, `Balanced Pooled`, `Pooled`) pada 4 dataset heterogen termasuk **CIC-DDoS2019**, membuktikan bahwa *Pooled MCC* saja menutupi kegagalan klien minoritas (**15**).
2. **Klaim Kontribusi Metode (`WCA-FedAvg` dan/atau `FedPer-Cal`):**
   - Pada skenario tanpa identitas klien (1 model global), **WCA-FedAvg** ditargetkan mengungguli `FedAvg`, `FedProx`, `SCAFFOLD`, `FedNova`, dan `FedAdam` terutama dengan mengangkat *Worst-Client MCC* ke `~0.60`.
   - Pada skenario dengan identitas klien, **FedPer-Cal** ditargetkan mengungguli `FedPer` dan menyamai/melampaui `Centralized` (`Mean MCC ~0.83+`, `Worst-Client ~0.65+`).
   *(Metode yang kontribusi empirisnya paling kuat setelah uji coba akan dijadikan metode unggulan utama di judul dan abstrak.)*
3. **Klaim Kondisi Keunggulan Federasi (RQ3 & RQ4):** Menunjukkan secara kuantitatif kapan FL wajib dipakai (data langka 1%–5% dan serangan tersembunyi) serta bagaimana kalibrasi personalisasi memulihkan klien yang rusak akibat *adversarial training* seragam.
4. **Klaim Kelayakan Cloud Nyata (RQ5):** Membuktikan efisiensi biaya komunikasi dan latensi secara langsung pada testbed **AWS EC2 + S3**.

---

## 7. Discussion and Threats to Validity

**[TBD]** Rekomendasi per kondisi (strategi mana untuk situasi klien apa).

Ancaman yang dicatat: hanya tiga klien; satu backbone MLP; model ancaman adversarial di ruang fitur; split acak versus split waktu; nilai $p$ tanpa koreksi atau dengan koreksi Holm; simulasi versus EC2; indikator zero-padding mencampur kekayaan fitur dengan identitas klien.

## 8. Conclusion

**[TBD]** Ditulis setelah hasil tersedia.

---

## References

> Diambil dari `paper6-federated.tex` (penomoran kunci sama). Tambahkan referensi personalized FL setelah DOI diverifikasi. Detail lengkap ada di `paper7.tex`.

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

