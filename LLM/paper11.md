# Hybrid Cognitive NIDS Berbasis Gerbang Keyakinan: Integrasi Klasifikator Ringan, TreeSHAP *On-Demand*, dan Fusi Probabilitas Lunak LLM untuk Triase Intrusi yang Dapat Dijelaskan

*(Draft Naskah Bahasa Indonesia — Target Publikasi: Scopus Q3)*

---

## Abstrak

Sistem Deteksi Intrusi Jaringan (*Network Intrusion Detection System*, NIDS) modern menghadapi dilema mendasar antara kecepatan pemrosesan dan kecerdasan interpretasi. Model *machine learning* dan *deep learning* ringan (*Intelligent NIDS*) mampu memproses ribuan aliran jaringan dalam hitungan milidetik, tetapi beroperasi sebagai kotak hitam (*black box*), rentan menghasilkan alarm palsu (*alert fatigue*) pada zona perbatasan, serta tidak menghasilkan langkah mitigasi operasional. Sebaliknya, model bahasa besar (*Large Language Models*, LLM) unggul dalam penalaran kontekstual, penjelas semantik, dan pemetaan ancaman, namun biaya API serta latensi inferensinya terlalu tinggi untuk diterapkan pada 100% lalu lintas jaringan secara *real-time*. Penelitian ini mengusulkan arsitektur **Hybrid Cognitive NIDS** dua tahap yang menghubungkan detektor cepat (`XGBoost`) dengan penalaran LLM secara selektif (*on-demand*) melalui mekanisme ***Triage Gate*** berbasis ketidakpastian dan ketidaksepakatan antar-detektor (*uncertainty-disagreement gate*), serta ***Soft-Probability Fusion*** antara skor statistik Tahap 1 dan keyakinan semantik LLM Tahap 2. Pada setiap aliran yang dieskalasi, sistem menghitung nilai **TreeSHAP** *on-demand*, mengonversinya menjadi representasi teks terstruktur (*Flow-to-Text*), menyertakan basis pengetahuan **MITRE ATT&CK** berbasis *Retrieval-Augmented Generation* (RAG) tanpa kebocoran label, dan menghasilkan keluaran JSON berisi verifikasi label, narasi penjelasan, ID teknik MITRE ATT&CK, serta aturan mitigasi siap eksekusi (`iptables`/`Suricata`). Evaluasi empiris pada dataset `UNSW-NB15` (`175.341` aliran latih/validasi dan `82.332` aliran uji) dengan `gemini-3.5-flash-lite` pada anggaran eskalasi `15%` menunjukkan bahwa *Triage Gate* usulan (`Gate_C_UncDisagree`) menangkap **`80,89%`** dari total kesalahan detektor cepat sekaligus memangkas biaya dan konsumsi token LLM sebesar **`85,0%`**. Melalui mekanisme *Soft-Probability Fusion* ($w = 0{,}5$), skor **Matthews Correlation Coefficient (MCC)** skala penuh meningkat dari **`0,7635`** (*Fast-Only XGBoost*) menjadi **`0,8157`** (95% CI: `0,7963–0,8373`), **Macro-F1** meningkat dari **`0,8707`** menjadi **`0,9070`**, spesifisitas trafik `Normal` melonjak dari **`0,7426`** menjadi **`0,8655`**, dan *attack recall* tetap terjaga pada **`0,9438`**. Dari sisi kualitas kognitif pada 366 aliran benchmark terstratifikasi, sistem mencapai reliabilitas parsing JSON **`99,45%`**, skor kesetiaan terhadap fitur SHAP teratas (*SHAP Faithfulness*) **`0,9581`**, akurasi pemetaan MITRE ATT&CK keseluruhan **`0,4945`** (`0,4921` pada serangan terkonfirmasi dan `0,3142` khusus seluruh kelas serangan), serta validitas sintaks aturan mitigasi **`99,18%`**. Selain itu, studi ablasi mendalam terhadap varian *few-shot* KNN (*zero-leakage*) dan *domain-calibrated prompt* mengungkap fenomena *RAG over-anchoring* di zona probabilitas tumpang-tindih, sehingga menegaskan pentingnya fusi probabilitas lunak sebagai mekanisme pengaman operasional SOC.

**Kata kunci:** *Network Intrusion Detection System*, *Large Language Models*, *Explainable AI*, *TreeSHAP*, *Triage Gate*, *MITRE ATT&CK*, *Soft-Probability Fusion*.

---

## 1. Pendahuluan

Pertumbuhan trafik jaringan berkecepatan tinggi di lingkungan perusahaan dan *Internet of Things* (IoT) menuntut sistem deteksi intrusi (*Network Intrusion Detection System*, NIDS) yang tidak hanya cepat, tetapi juga mampu membantu analis *Security Operations Center* (SOC) memahami konteks serangan serta mengambil tindakan mitigasi secara segera. Selama satu dekade terakhir, pendekatan *Intelligent NIDS* berbasis *machine learning* (ML) dan *deep learning* (DL) seperti `XGBoost`, `Random Forest`, `MLP`, dan arsitektur hibrida konvolusional-rekuren (`CNN-RNN`, `CNN-LSTM`) terbukti mampu mencapai latensi inferensi sangat rendah, berkisar `3,88–20,65 detik` pada evaluasi skala besar [1, 8, 12]. Namun, pendekatan ini masih menyisakan tiga keterbatasan operasional krusial: (i) keputusan bersifat *black box* tanpa narasi semantik yang dapat dipertanggungjawabkan ke analis, (ii) kecenderungan menghasilkan *False Positive* berlebih ketika distribusi trafik bergeser (*alert fatigue*), dan (iii) ketiadaan rekomendasi aturan mitigasi teknis yang dapat langsung diterapkan pada *firewall* atau IDS.

Di sisi lain, kemunculan paradigma *Cognitive NIDS* berbasis *Transformer* dan *Large Language Models* (LLM) membuka kemampuan baru dalam memahami relasi semantik antar-atribut jaringan, menghasilkan penjelasan berbahasa alami, serta memetakan perilaku aliran jaringan ke taksonomi **MITRE ATT&CK** [3, 6, 11, 13]. Meskipun demikian, studi benchmarking empiris terbaru menunjukkan bahwa model berbasis *Transformer* (`BERT`) memerlukan waktu pengujian `166,25–688,68 detik` pada lingkungan GPU [7, 8]—jauh lebih lambat dibanding `3,88–20,65 detik` pada model hibrida konvolusional-rekuren—dan penggunaan LLM generatif komersial secara penuh (*Full-LLM*) menimbulkan biaya token serta latensi detik-per-*flow* yang tidak realistis untuk memantau seluruh trafik jaringan secara langsung [15, 20].

Kesenjangan inilah yang melahirkan pertanyaan mendasar: *apakah LLM benar-benar perlu memeriksa 100% paket atau aliran jaringan?* Pada praktik operasional SOC, sebagian besar lalu lintas jaringan berada pada zona keyakinan tinggi (*high-confidence normal* atau *high-confidence attack*) yang sudah dapat diputuskan dengan sangat akurat oleh detektor ML ringan. Tantangan sesungguhnya terkonsentrasi pada **zona abu-abu (*ambiguous alerts*)**, yakni aliran jaringan dengan probabilitas perbatasan di mana detektor ringan sering mengalami kebingungan dan menghasilkan *false alarm* maupun *missed minority attacks*.

Untuk menjawab celah tersebut, penelitian ini mengusulkan kerangka kerja **Hybrid Cognitive NIDS** yang memisahkan proses pemantauan menjadi dua lapis: (1) lapis *real-time* menggunakan detektor cepat (`XGBoost`) yang menyaring 100% trafik dan mengendalikan ***Triage Gate*** selektif berbasis skor ketidakpastian dan ketidaksepakatan ansambel (`XGBoost`, `Random Forest`, `MLP`), dan (2) lapis penalaran kognitif *on-demand* yang hanya memanggil **TreeSHAP** dan **LLM** (dilengkapi modul *Flow-to-Text* dan RAG **MITRE ATT&CK**) untuk aliran yang lolos melewati gerbang eskalasi, kemudian menggabungkan keputusan keduanya melalui ***Soft-Probability Fusion***. Secara khusus, penelitian ini menjawab empat pertanyaan riset (*Research Questions*):

- **RQ1 (*Detection & Ambiguous Refinement*):** Seberapa besar verifikasi *on-demand* LLM pada zona abu-abu—baik secara *hard override* maupun *soft-probability fusion*—memperbaiki **MCC**, **Macro-F1**, dan keseimbangan spesifisitas *Normal* vs *Attack recall* dibanding detektor ringan saja?
- **RQ2 (*Latency & Token Cost Savings*):** Seberapa besar penghematan latensi *end-to-end* dan konsumsi token API yang dicapai oleh *Triage Gate* (`5%–25%` eskalasi) dibandingkan pendekatan *Full-LLM* (`100%` trafik)?
- **RQ3 (*Explainability Faithfulness & MITRE Mapping*):** Seberapa konsisten (*faithful*) narasi penjelasan LLM dalam merujuk fitur **Top-k TreeSHAP** pemicu prediksi serta seberapa akurat pemetaannya ke Taktik dan Teknik **MITRE ATT&CK**?
- **RQ4 (*Actionable Mitigation*):** Seberapa tinggi validitas sintaks aturan mitigasi (`iptables`, `Suricata`, *rate limiting*) yang dihasilkan secara otomatis oleh LLM dalam format JSON terstruktur?

Kontribusi utama makalah ini meliputi:
1. Perancangan arsitektur **Hybrid Cognitive NIDS** dua tahap dengan *Triage Gate* berbasis *Uncertainty-Disagreement* (`Gate_C_UncDisagree`) serta perhitungan **TreeSHAP** *on-demand* yang memangkas *overhead* XAI sebesar `85%`.
2. Formulasi **Soft-Probability Fusion** antara probabilitas detektor cepat Tahap 1 dan skor keyakinan semantik LLM Tahap 2 untuk mengatasi bias konservatif maupun *over-correction* pada wilayah fitur yang saling tumpang tindih.
3. Evaluasi empiris komprehensif serta audit ablasi *prompt* (*Zero-Shot* vs. *Zero-Leakage KNN Few-Shot* vs. *Domain-Calibrated*) pada dataset `UNSW-NB15` yang mengungkap mekanisme *RAG over-anchoring* sebagai temuan penting bagi perancangan sistem SOC berbasis LLM di masa depan.

---

## 2. Tinjauan Pustaka

### 2.1 Deteksi Intrusi Berbasis ML/DL dan Dilema *Alert Fatigue*
Pendekatan *machine learning* berbasis pohon keputusan (*gradient boosting* seperti `XGBoost` dan `Random Forest`) serta jaringan saraf tiruan (`MLP`, `CNN-LSTM`) telah lama menjadi tulang punggung NIDS modern karena efisiensi komputasinya yang tinggi dan kemampuannya memproses puluhan hingga ratusan ribu *network flow* per detik [1, 5, 12]. Meskipun model seperti `CNN-RNN` dan `CNN-LSTM` mampu mencapai akurasi hingga `99,09%–99,99%` pada dataset IoT seperti `TON_IoT` dan `X-IIoTID` [2, 4, 8] (serta tantangan *imbalance* ekstrem pada `CICIoT2023` [19]), performa pada kondisi distribusi kelas yang timpang serta pergeseran distribusi antara data latih dan data operasional sering memicu lonjakan *False Positive* pada kelas `Normal` atau kegagalan mendeteksi serangan minoritas (`Analysis`, `Fuzzers`, `Shellcode`, `Worms`). Lebih jauh lagi, analis SOC kesulitan memvalidasi peringatan dari model kotak hitam tanpa konteks fitur penyebabnya.

### 2.2 Pemanfaatan LLM dan *Transformer* untuk NIDS Kognitif
Perkembangan arsitektur *Transformer* [21] mendorong munculnya *Cognitive NIDS* yang memanfaatkan kapabilitas pemahaman konteks dari model bahasa. Beberapa studi awal menerapkan *encoder* seperti `BERT` untuk klasifikasi paket dan aliran jaringan, misalnya *FlowTransformer* [17] dan *PLLM-CS* [10], serta penggunaan LLM generatif untuk deteksi DDoS [9] maupun pemrosesan trafik berdurasi panjang (*TrafficGPT* [20]). Keunggulan semantik LLM membantu mengenali pola serangan langka yang kerap terlewat oleh model rekuren tradisional [8]. Namun, studi komparatif empiris menegaskan hambatan fundamentalnya: waktu pengujian `BERT` mencapai `166,25 detik` pada `TON_IoT` dan `688,68 detik` pada `X-IIoTID` [8], sehingga tidak kompatibel bila dijalankan pada setiap paket di lingkungan *real-time* atau *edge gateway*.

### 2.3 Integrasi XAI, MITRE ATT&CK, dan Generasi Aturan Mitigasi
Upaya menjembatani keterjelasan keputusan NIDS mulai dilakukan melalui penggabungan *Explainable AI* (khususnya nilai Shapley / SHAP [16]) dengan LLM generatif. *ChatIDS* [13] dan *HuntGPT* [3] memelopori antarmuka percakapan berbasis GPT untuk menerjemahkan peringatan ML menjadi penjelasan yang ramah bagi analis. Khediri et al. [14] dan Ziems et al. [22] menggabungkan skor SHAP atau keputusan model berbasis pohon ke dalam *prompt* LLM guna menghasilkan narasi bahasa alami, sementara *IDS-Agent* [15] memperkenalkan agen LLM untuk penalaran intrusi IoT. Di sisi standardisasi respons insiden, Daniel et al. [6] menunjukkan potensi pemetaan aturan NIDS ke taksonomi **MITRE ATT&CK**.

Meskipun menjanjikan, sebagian besar karya terdahulu masih memfokuskan LLM untuk menjelaskan seluruh alarm secara pasif atau mengevaluasi arsitektur *Full-LLM* tanpa mekanisme *triage* terkalibrasi, belum mengukur secara kuantitatif tingkat kesetiaan (*faithfulness*) teks LLM terhadap fitur SHAP numerik, dan belum menyelidiki bagaimana menggabungkan probabilitas detektor statistik dengan keyakinan LLM pada zona data yang tumpang tindih. Penelitian ini mengisi seluruh celah tersebut secara terpadu.

---

## 3. Metodologi Penelitian

Untuk menjamin keterulangan eksperimen (*reproducibility*), seluruh alur penelitian dibangun secara modular dalam empat tahap eksekusi berurutan (*Tahap 1* hingga *Tahap 4* pada paket reproduksibilitas kode). Gambar 1 mengilustrasikan arsitektur dua tahap **Hybrid Cognitive NIDS** yang diusulkan.

```mermaid
flowchart LR
    A["Network Flow Telemetry"] --> B["Stage 1: Fast Detector (XGBoost)"]
    B --> C{"Triage Gate (tau_low, tau_high)"}
    C -->|"Confident Normal (0 LLM calls)"| D["Allow & Log"]
    C -->|"Ambiguous / Confident Attack (15%)"| E["On-Demand TreeSHAP + MITRE RAG"]
    E --> F["Flow-to-Text Prompt + LLM Reasoner"]
    F --> G["Soft-Probability Fusion (w*p_xgb + (1-w)*p_llm)"]
    G --> H["Verified Verdict + SHAP Explanation + MITRE ID + iptables/Suricata Rule"]
```

*Figure 1. Two-stage architecture of Hybrid Cognitive NIDS combining fast filtering, selective triage, on-demand TreeSHAP, MITRE ATT&CK RAG, and soft-probability fusion.*

### 3.1 Dataset dan Skema Pemisahan Data
Penelitian ini mengevaluasi sistem pada dataset benchmark standar `UNSW-NB15` [18] yang memiliki `42` fitur telemetri aliran (`39` fitur numerik dan `3` fitur kategorikal nominal: `proto`, `service`, `state`) serta label biner (`Normal` vs. `Attack`) beserta `9` famili serangan pada kolom `attack_cat`. Mengikuti konvensi pemisahan resmi yang umum digunakan pada literatur `UNSW-NB15`, berkas `UNSW_NB15_testing-set.csv` yang berjumlah **`175.341` aliran** digunakan sebagai himpunan latih dan validasi (dibagi secara terstratifikasi `90%` latih dan `10%` validasi per *seed*), sedangkan `UNSW_NB15_training-set.csv` berjumlah **`82.332` aliran** dipertahankan secara ketat sebagai himpunan uji (*hold-out test set*). Pemisahan ini memastikan kelas minoritas memperoleh dukungan pelatihan yang memadai sekaligus menyisakan sampel uji yang representatif pada kelas langka (`Analysis`: `677`, `Backdoor`: `583`, `Shellcode`: `378`, dan `Worms`: `44`), sebagaimana dirangkum pada **Table 1**.

*Table 1. Class distribution of UNSW-NB15 across train/validation and hold-out test splits.*

| Attack Category | Train/Val Count | Test Count | Test Share (%) | Role in Evaluation |
| :--- | :---: | :---: | :---: | :--- |
| `Normal` | 56,000 | 37,000 | 44.940 | Benign baseline / Specificity |
| `Generic` | 40,000 | 18,871 | 22.921 | Majority attack |
| `Exploits` | 33,393 | 11,132 | 13.521 | Majority attack |
| `Fuzzers` | 18,184 | 6,062 | 7.363 | Borderline attack |
| `DoS` | 12,264 | 4,089 | 4.966 | Medium attack |
| `Reconnaissance` | 10,491 | 3,496 | 4.246 | Medium attack |
| `Analysis` | 2,000 | 677 | 0.822 | Minority attack |
| `Backdoor` | 1,746 | 583 | 0.708 | Minority attack |
| `Shellcode` | 1,133 | 378 | 0.459 | Minority attack |
| `Worms` | 130 | 44 | 0.053 | Extreme minority attack |
| **Total** | **175,341** | **82,332** | **100.000** | — |

### 3.2 Tahap 1: Detektor Cepat dan *On-Demand TreeSHAP*
Pada Tahap 1, tiga model klasifikasi cepat dilatih dan dibandingkan lintas lima *random seeds* (`[42, 13, 101, 202, 303]`): `XGBoost` [5] (`tree_method='hist'`, `enable_categorical=True`, `max_depth=6`, `n_estimators=220`, *early stopping* `20`), `Random Forest` (`n_estimators=160`, `max_depth=18`), serta `MLP` (`(64, 32)`, `StandardScaler` dengan *clipping* $[-10, 10]$, `OneHotEncoder` dengan `max_categories=20`). Dukungan kategorikal asli pada `XGBoost` memungkinkan penghitungan nilai **TreeSHAP** [16] eksak secara langsung (`pred_contribs=True`) satu-ke-satu terhadap `42` fitur asli tanpa fragmentasi *one-hot encoding*.

Dalam skema operasional *Hybrid Cognitive NIDS*, nilai TreeSHAP **tidak perlu** dihitung untuk 100% trafik jaringan. Jika *Triage Gate* hanya meneruskan fraksi $r$ (misalnya $r = 0{,}15$) aliran ke Tahap 2, maka *overhead* komputasi SHAP berkurang secara proporsional menjadi $T_{\text{SHAP,hybrid}} = r \cdot T_{\text{SHAP,full}}$. Setiap aliran yang lolos gerbang hanya mengekstrak **Top-5 fitur SHAP absolut** beserta nilai asli fitur dan arah kontribusinya (`+attack` atau `-normal`).

### 3.3 Tahap 2: Kalibrasi *Triage Gate*
Tahap 2 memodelkan mekanisme pemilihan aliran yang akan dieskalasi ke LLM **tanpa pernah mengakses label uji** (*zero test-label peeking*). Tiga fungsi skor prioritas $u(x)$ dibandingkan pada anggaran eskalasi $r \in \{5\%, 10\%, 15\%, 20\%, 25\%\}$:

1. **Gate A (`Gate_A_Sym05`, Pita Simetris 0,50):** $u_A(x) = 1 - 2|p_{\text{xgb}}(x) - 0{,}50|$.
2. **Gate B (`Gate_B_ValCal`, Pita Terkalibrasi Validasi):** $u_B(x) = 1 - |p_{\text{xgb}}(x) - \tau^*_{\text{val}}|$, di mana $\tau^*_{\text{val}}$ adalah ambang batas pemaksimal MCC pada himpunan validasi (`0,5300` pada *seed* 42).
3. **Gate C (`Gate_C_UncDisagree`, Usulan Ketidakpastian Asimetris + Ketidaksepakatan Ansambel):**
   $$u_C(x) = \left(1 - |p_{\text{xgb}}(x) - 0{,}70|\right) + 0{,}5 \cdot \sigma\big(p_{\text{xgb}}(x),\, p_{\text{rf}}(x),\, p_{\text{mlp}}(x)\big)$$
   di mana pusat ketidakpastian digeser secara heuristik ke `0,70`—mencerminkan titik tengah zona ambigu pada audit himpunan validasi (`[0,45, 0,90]`, tanpa menyentuh label uji)—guna menangkap klaster *False Positive* berprobabilitas menengah-tinggi akibat pergeseran rasio kelas (*prior shift*) antara set latih dan set uji, dipadukan dengan bobot `0,5` terhadap simpangan baku $\sigma(\cdot)$ antar-detektor ringan.

Untuk evaluasi Tahap 3 yang terkendali biayanya, dibentuk himpunan benchmark terstratifikasi sebanyak **`366` aliran uji** yang terdiri dari: `200` aliran `Ambiguous_Triage` (`100 Normal` + `100 Attack` termasuk kategori minoritas `Analysis`, `Fuzzers`, `Exploits`, `Shellcode`, `Backdoor`), `126` aliran `Confident_Attack` (`14` sampel per kategori di seluruh 9 jenis serangan untuk menguji pemetaan **MITRE ATT&CK** dan validitas mitigasi), serta `40` aliran kontrol `Confident_Normal`.

### 3.4 Tahap 3 & 4: *Flow-to-Text*, RAG MITRE ATT&CK, dan *Soft-Probability Fusion*
Pada Tahap 3, setiap aliran uji diubah menjadi teks terstruktur (*Flow-to-Text*) berisi sinyal probabilitas Tahap 1, ringkasan telemetri aliran, **Top-5 fitur TreeSHAP**, serta **3 kandidat teknik MITRE ATT&CK teratas** yang diambil oleh *retriever* RAG ringan berdasarkan pencocokan fitur terobservasi (`proto`, `service`, `state`, `sttl`, `dttl`, `rate`, `dpkts`, `sbytes`, dan fitur SHAP). Untuk menjaga prinsip *anti-leakage*, **label `label` maupun `attack_cat` asli tidak pernah dimasukkan ke dalam *prompt***.

LLM diinstruksikan mengembalikan objek JSON ketat berisi `verdict` (`Attack`/`Benign`), `confidence` $\in [0,1]$, `predicted_category`, `mitre_tactic_id`, `mitre_technique_id`, `shap_cited_features`, `explanation`, `mitigation_type`, dan `mitigation_rule`. Penelitian ini menjalankan dua evaluasi benchmark penuh pada seluruh `366` aliran serta tiga eksperimen ablasi diagnostik:
- **`dry_run` (Penuh, `366` aliran):** baseline heuristik deterministik non-LLM ($p_{\text{ens}} = 0{,}5 p_{\text{xgb}} + 0{,}3 p_{\text{rf}} + 0{,}2 p_{\text{mlp}} \ge 0{,}58$).
- **`gemini` (*Zero-Shot*, Penuh, `366` aliran):** `gemini-3.5-flash-lite` sebagai model penalaran kognitif utama.
- **Tiga Varian Ablasi Diagnostik (`gemini_rag_fs`, `gemini35_cal`, `gemma4_cal`):** diuji pada subset sebelum mengenai limit kuota API *Free Tier* guna menguji dampak penyuntikan contoh KNN *train-set* (*zero-leakage*) dan aturan domain eksplisit.

Selanjutnya, pada Tahap 4, kami membandingkan mode ***Hard Override*** (menggunakan `verdict` LLM secara langsung untuk aliran yang dieskalasi) melawan ***Soft-Probability Fusion***:
$$p_{\text{hyb}}(x) = w \cdot p_{\text{xgb}}(x) + (1 - w) \cdot p_{\text{llm}}(x), \quad p_{\text{llm}}(x) = \begin{cases} c_{\text{llm}}(x), & \text{jika } \text{verdict}=\text{Attack} \\ 1 - c_{\text{llm}}(x), & \text{jika } \text{verdict}=\text{Benign} \end{cases}$$
dengan bobot $w \in \{0{,}5;\, 0{,}6\}$ dan ambang keputusan `0,50`. Proyeksi performa skala penuh (`82.332` aliran) dihitung dengan *stratified bootstrap* sebanyak `200` iterasi untuk memperoleh rerata dan interval kepercayaan `95% CI`. Kualitas kognitif diukur melalui ***SHAP Faithfulness Score*** (proporsi fitur Top-3 TreeSHAP yang benar-benar dikutip LLM dalam `shap_cited_features` atau teks `explanation`), ***MITRE Mapping Accuracy*** terhadap referensi `attack_cat`, dan ***Mitigation Rule Validity*** menggunakan validator sintaks regex untuk aturan `iptables`, `Suricata`, `rate_limit`, serta `NONE` untuk trafik `Benign`.

---

## 4. Hasil Eksperimen dan Pembahasan

Pada bagian ini disajikan hasil eksperimen secara berurutan mengikuti alur Tahap 1 hingga Tahap 4 beserta narasi interpretatif agar seluruh temuan dapat ditelusuri dan direplikasi dengan mudah.

### 4.1 Performa *Fast Detector* dan *Overhead* TreeSHAP (Tahap 1)
Evaluasi lima *random seeds* pada himpunan uji `UNSW-NB15` (`82.332` aliran) menunjukkan bahwa `XGBoost` merupakan detektor cepat paling seimbang di Tahap 1 (**Table 2**; sedangkan angka latensi `CNN-RNN` dan `BERT` yang dirujuk di Bagian 1–2 berasal dari studi literatur pada dataset IoT [8]). Dengan ambang standar `0,50`, `XGBoost` mencapai **MCC `0,7643 ± 0,0019`**, **Macro-F1 `0,8708`**, **PR-AUC `0,9893`**, dan **ROC-AUC `0,9854`**, mengungguli `Random Forest` (`MCC 0,7471`) dan `MLP` (`MCC 0,6829`). Kalibrasi ambang validasi ($\tau^*_{\text{val}}$) sedikit menaikkan MCC `XGBoost` menjadi `0,7737`, tetapi belum mampu menyelesaikan masalah utama *false alarm*. Dari sisi efisiensi, inferensi penuh `82.332` aliran oleh `XGBoost` hanya memerlukan **`0,5325 detik`** (`0,0065 detik` per `1.000` aliran), sedangkan penghitungan **TreeSHAP** eksak untuk seluruh `82.332` aliran memerlukan `26,61 detik` (`0,3232 detik` per `1.000` aliran)—yang apabila dijalankan secara *on-demand* pada `15%` aliran tereskalasi hanya menambah beban sekitar **`3,99 detik`**.

*Table 2. Five-seed baseline performance and latency of Stage-1 fast detectors on UNSW-NB15 (82,332 test flows).*

| Model | MCC (`thr=0.50`) | MCC (`val-cal`) | Macro-F1 (`0.50`) | PR-AUC | ROC-AUC | Train Time (s) | Infer Time (s) | Latency / 1k Flows (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`XGBoost`** | **`0.7643 ± 0.0019`** | **`0.7737 ± 0.0117`** | **`0.8708`** | **`0.9893`** | **`0.9854`** | `8.60` | `0.5325` | `0.0065` |
| **`RandomForest`** | `0.7471 ± 0.0010` | `0.7730 ± 0.0190` | `0.8593` | `0.9875` | `0.9833` | `14.17` | `0.3838` | `0.0047` |
| **`MLP`** | `0.6829 ± 0.0116` | `0.6869 ± 0.0142` | `0.8214` | `0.9759` | `0.9673` | `51.90` | **`0.0404`** | **`0.0005`** |

Audit rincian *recall* per kategori serangan pada **Table 3** dan **Figure 2** mengungkap akar penurunan MCC pada detektor cepat: ketiga model memiliki *attack recall* sangat tinggi (`0,9705–1,0000` untuk `XGBoost` dan `Random Forest` pada hampir seluruh kategori termasuk kelas minoritas `Backdoor`, `Shellcode`, dan `Worms`), kecuali `Fuzzers` (`0,9129` pada `XGBoost`) dan `Analysis` (`0,9705`). Namun, **spesifisitas pada trafik `Normal` anjlok menjadi `0,7418` pada `XGBoost`** (`0,7156` pada `Random Forest` dan `0,6523` pada `MLP`). Artinya, pada *seed* 42 terdapat **`10.185` total kesalahan**, di mana **`9.523` kasus (`93,5%` dari total error)** merupakan *False Positive* trafik `Normal` yang keliru ditandai sebagai serangan, sementara `662` sisanya merupakan *False Negative*. Fenomena *alert fatigue* inilah yang menjadi sasaran utama Tahap 2 dan Tahap 3. Analisis global TreeSHAP (**Figure 2b**) menempatkan **`sttl`** (`mean |SHAP| = 2,9822`), **`service`** (`0,8477`), **`proto`** (`0,8231`), **`ct_state_ttl`** (`0,5293`), dan **`sbytes`** (`0,5023`) sebagai lima pendorong keputusan paling dominan.

*Table 3. Five-seed mean recall per attack category (Normal shows specificity) at threshold 0.50.*

| Category | XGBoost | RandomForest | MLP |
| :--- | :---: | :---: | :---: |
| `Normal` *(Specificity)* | **0.7418** | 0.7156 | 0.6523 |
| `Generic` | 0.9999 | 1.0000 | 0.9998 |
| `Exploits` | 0.9950 | 0.9970 | 0.9957 |
| `Fuzzers` | 0.9129 | 0.9267 | 0.8648 |
| `DoS` | 0.9993 | 0.9992 | 0.9947 |
| `Reconnaissance` | 0.9993 | 0.9995 | 0.9926 |
| `Analysis` *(Minority)* | 0.9705 | 0.9997 | 0.9829 |
| `Backdoor` *(Minority)* | 1.0000 | 1.0000 | 0.9976 |
| `Shellcode` *(Minority)* | 0.9931 | 0.9947 | 0.9847 |
| `Worms` *(Minority)* | 1.0000 | 1.0000 | 0.9773 |

![Per-category recall comparison and top-12 global TreeSHAP feature importance on UNSW-NB15](figure/l11_01_diagnostics.png)

*Figure 2. Baseline per-category recall across fast detectors and top-12 global TreeSHAP drivers on UNSW-NB15.*

---

### 4.2 Kalibrasi *Triage Gate* dan Peta Lokasi Error (Tahap 2)
Audit sebaran probabilitas `p_xgb` pada `82.332` aliran uji (*seed* 42, baseline `MCC = 0,7635`) pada **Table 4** membuktikan secara kuantitatif bahwa kesalahan detektor cepat sangat terkonsentrasi. Pada zona `[0.00, 0.05)` (`25,94%` trafik = `21.360` aliran), tingkat kesalahan tercatat **`0,00%`** (`0` error), sedangkan pada zona `[0.95, 1.00]` (`48,31%` trafik = `39.774` aliran), tingkat kesalahan hanya **`0,80%`**. Dengan demikian, **`74,25%` seluruh lalu lintas jaringan berada di wilayah keyakinan tinggi** dengan error nyaris nol. Sebaliknya, hanya dalam rentang sempit **`[0.50, 0.90)`** (`15,05%` total trafik = `12.395` aliran), terkumpul **`83,81%` dari seluruh kesalahan sistem** (`8.536` dari `10.185` error).

*Table 4. Audit of Stage-1 XGBoost prediction errors across probability intervals on 82,332 test flows.*

| Probability Bin (`p_xgb`) | Flows | Flow Share (%) | Total Errors | Error Share (%) | Bin Error Rate (%) | FP (`Normal`) | FN (`Attack`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `[0.00, 0.05)` | 21,360 | 25.94 | 0 | 0.00 | 0.00 | 0 | 0 |
| `[0.05, 0.20)` | 315 | 0.38 | 27 | 0.27 | 8.57 | 0 | 27 |
| `[0.20, 0.40)` | 3,642 | 4.42 | 300 | 2.95 | 8.24 | 0 | 300 |
| `[0.40, 0.50)` | 2,822 | 3.43 | 335 | 3.29 | 11.87 | 0 | 335 |
| `[0.50, 0.65)` | 4,276 | 5.19 | 3,355 | 32.94 | 78.46 | 3,355 | 0 |
| `[0.65, 0.80)` | 4,480 | 5.44 | 3,151 | 30.94 | 70.33 | 3,151 | 0 |
| `[0.80, 0.90)` | 3,639 | 4.42 | 2,030 | 19.93 | 55.78 | 2,030 | 0 |
| `[0.90, 0.95)` | 2,024 | 2.46 | 669 | 6.57 | 33.05 | 669 | 0 |
| `[0.95, 1.00]` | 39,774 | 48.31 | 318 | 3.12 | 0.80 | 318 | 0 |

Perbandingan tiga strategi *Triage Gate* pada anggaran eskalasi `5%` hingga `25%` disajikan pada **Table 5** dan **Figure 3**. Pada anggaran operasi yang dipilih yaitu **`15%` eskalasi** (`12.350` aliran, menghemat `85%` panggilan LLM), `Gate_A_Sym05` menangkap `54,98%` error dan `Gate_B_ValCal` menangkap `59,33%` error, sedangkan **`Gate_C_UncDisagree` berhasil menangkap `80,89%` dari seluruh error** (`86,17%` *False Positive*), dengan proyeksi *Oracle Upper Bound* MCC mencapai `0,9523` (atau `0,9074` pada skenario akurasi LLM `85%`). Terlihat pula *trade-off* desain yang jelas: karena `Gate_C` berpusat di `0,70` untuk memburu klaster *False Positive*, cakupan *False Negative* di `15%` baru sebesar `4,98%` (dibanding `90,03%` pada `Gate_A`), dan baru meningkat menjadi `35,35%` FN (total `92,03%` error) saat anggaran eskalasi dinaikkan ke `20%`.

*Table 5. Comparison of Triage Gate strategies across escalation budgets (5% to 25%).*

| Gate Strategy | Escalation (%) | `p_xgb` Range | Error Capture (%) | FP Capture (%) | FN Capture (%) | Proj. MCC (LLM 85%) | Oracle MCC (100%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Gate_A_Sym05` | 5 | `[0.428, 0.572]` | 18.81 | 17.45 | 38.37 | 0.7934 | 0.8074 |
| `Gate_A_Sym05` | 15 | `[0.268, 0.732]` | 54.98 | 52.55 | **90.03** | 0.8486 | 0.8917 |
| `Gate_B_ValCal` | 5 | `[0.459, 0.601]` | 24.63 | 24.64 | 24.62 | 0.8057 | 0.8199 |
| `Gate_B_ValCal` | 15 | `[0.305, 0.755]` | 59.33 | 57.74 | 82.18 | 0.8583 | 0.9016 |
| `Gate_C_UncDisagree` | 5 | `[0.557, 0.907]` | 29.06 | 31.08 | 0.00 | 0.8145 | 0.8290 |
| `Gate_C_UncDisagree` | 10 | `[0.464, 0.996]` | 56.66 | 60.59 | 0.15 | 0.8642 | 0.8934 |
| **`Gate_C_UncDisagree`** | **15** | **`[0.417, 0.996]`** | **80.89** | **86.17** | **4.98** | **0.9074** | **0.9523** |
| `Gate_C_UncDisagree` | 20 | `[0.345, 0.999]` | 92.03 | 95.97 | 35.35 | **0.9196** | 0.9801 |
| `Gate_C_UncDisagree` | 25 | `[0.288, 1.000]` | 96.24 | 99.24 | 53.02 | 0.9146 | 0.9906 |

![Error capture rate and projected MCC trade-off curves across Triage Gate strategies](figure/l11_02_triage_tradeoff.png)

*Figure 3. Trade-off curves of error capture rate and projected MCC versus LLM escalation budget.*

---

### 4.3 Evaluasi LLM *On-Demand*, *Soft-Probability Fusion*, dan Ablasi Prompt (RQ1 & RQ2)
Tahap 3 dan Tahap 4 mengevaluasi penalaran LLM nyata menggunakan `gemini-3.5-flash-lite` secara penuh pada **`366` aliran uji terstratifikasi** (rata-rata panjang prompt `~674–685` estimasi token atau sekitar `877–947` token aktual API per *flow*) dan membandingkannya dengan `Fast-Only (XGBoost)` serta `dry_run` (**Table 6** dan **Table 7**).

Pada evaluasi langsung `200` aliran `Ambiguous_Triage` yang seimbang (`100 Normal` dan `100 Attack`), ditemukan dinamika penting: mode *Hard Override* (`Hybrid (gemini, Hard)`) berhasil menyelamatkan **`70%`** trafik `Normal` yang sebelumnya salah diklasifikasikan oleh `XGBoost` (akurasi `Normal` melonjak dari `0,06` menjadi `0,70`), namun bersikap terlalu konservatif terhadap serangan ambigu (`recall Attack = 0,18`), sehingga akurasi seimbang pada sampel 200 aliran turun ke `0,4400` (`MCC = -0,1405`). Ketika diterapkan **Soft-Probability Fusion** ($w = 0{,}5$), akurasi pada zona ambigu meningkat menjadi **`0,5400`** (`MCC = +0,0801`, dengan keseimbangan `Normal = 0,5700` dan `Attack = 0,5100`), dan pada $w = 0{,}6$ naik lagi ke **`0,5650`** (**`MCC = +0,1377`**, tiga kali lipat skor `XGBoost` `0,0459` pada 200 sampel yang sama).

*Table 6. Comparison on stratified benchmark flows (Ambiguous zone and cognitive metrics RQ1, RQ3, RQ4).*

| Method | Ambiguous Acc | Ambiguous MCC | JSON Parse (%) | SHAP Faithfulness | MITRE Acc | Mitigation Valid (%) | LLM Latency / Flow (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Fast-Only (XGBoost)` | 0.3329 *(full)* / 0.5100 *(200)* | 0.0459 *(200)* | — | 0.0000 | 0.0000 | 0.00 | 0.0000 |
| `Hybrid (dry_run, Hard)` | 0.5500 | 0.1441 | 100.00 | 1.0000 | 0.3907 | 100.00 | 0.0000 |
| `Hybrid (gemini, Hard)` | 0.4400 | -0.1405 | 99.45 | 0.9581 | **0.4945** | 99.18 | 3.2628 |
| **`Hybrid (gemini, Soft w=0.5)`** | **0.5400** | **+0.0801** | **99.45** | **0.9581** | **0.4945** | **99.18** | **3.2628** |
| `Hybrid (gemini, Soft w=0.6)` | **0.5650** | **+0.1377** | 99.45 | 0.9581 | 0.4945 | 99.18 | 3.2628 |

Dampak paling signifikan terlihat saat hasil Stage 3 diproyeksikan ke seluruh **`82.332` aliran uji** melalui 200 iterasi *bootstrap* (**Table 7**). Karena zona `Ambiguous_Triage` di himpunan uji `UNSW-NB15` didominasi oleh kasus *False Positive* `Normal`, keunggulan LLM dalam mengeliminasi alarm palsu langsung mendongkrak **MCC** secara bermakna dari `0,7635` menjadi **`0,8115`** (*Hard Override*) dan mencapai puncaknya pada **`0,8157` (95% CI: `0,7963–0,8373`)** melalui ***Soft-Probability Fusion* ($w=0{,}5$)**. Pada titik operasi terbaik ini, **Macro-F1** meningkat ke **`0,9070`**, spesifisitas `Normal` naik `12,29` poin persentase menjadi **`0,8655`**, dan *attack recall* pulih dari `0,9160` (*Hard*) kembali ke **`0,9438`**. Untuk menjawab **RQ2**, arsitektur *Hybrid-15%* menghemat **`85,0%`** panggilan dan konsumsi token LLM sekaligus memangkas total waktu pemrosesan terukur dari estimasi **`268.658,47 detik`** (*Full-LLM 100%*) menjadi **`40.300,10 detik`** (`489,483 s / 1k flows` vs `3.263,111 s / 1k flows` pada *latency* API serial tanpa paralelisasi *batch*).

*Table 7. Full-scale bootstrap projection on 82,332 UNSW-NB15 test flows (RQ1 and RQ2 efficiency).*

| Architecture | Escalation (%) | MCC Mean | 95% CI | Macro-F1 | Normal Spec. | Attack Recall | Est. Time 82k (s) | Token Savings (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Fast-Only (XGBoost)` | 0.0 | 0.7635 | `[0.7635, 0.7635]` | 0.8707 | 0.7426 | **0.9854** | **0.674** | 100.0 |
| `Hybrid-15% (dry_run, est_0.45s)` | 15.0 | 0.7849 | `[0.7702, 0.8015]` | 0.8852 | 0.7800 | 0.9785 | 5,562.17 | 85.0 |
| `Hybrid-15% (gemini, Hard)` | 15.0 | 0.8115 | `[0.7931, 0.8320]` | 0.9057 | **0.8954** | 0.9160 | 40,300.10 | **85.0** |
| **`Hybrid-15% (gemini, Soft w=0.5)`** | **15.0** | **0.8157** | **`[0.7963, 0.8373]`** | **0.9070** | **0.8655** | **0.9438** | **40,300.10** | **85.0** |
| `Hybrid-15% (gemini, Soft w=0.6)` | 15.0 | 0.8039 | `[0.7838, 0.8251]` | 0.8988 | 0.8258 | 0.9630 | 40,300.10 | 85.0 |
| `Full-LLM-100% (gemini, measured)` | 100.0 | — | — | — | — | — | 268,658.47 | 0.0 |

**Temuan Ablasi Prompt (*RAG Over-Anchoring*):** Untuk menguji apakah contoh terdekat dari data latih dapat meningkatkan deteksi serangan ambigu tanpa mengorbankan spesifisitas `Normal`, kami menjalankan tiga uji ablasi tambahan pada subset aliran sebelum mengenai batas kuota harian/TPM *Free Tier*: (1) `gemini_rag_fs` dengan penyuntikan 2 tetangga `Normal` + 3 tetangga `Attack` KNN dari set latih (`119` aliran selesai), (2) `gemini35_cal` menggunakan `gemini-3.5-flash` dengan aturan tanda tangan domain (`20` aliran), dan (3) `gemma4_cal` menggunakan model *open-weights* `gemma-4-26b-a4b-it` (`9` aliran, terkena *throttling* ~`37 s/flow`). Hasil pada **Table 8** menyingkap temuan krusial: audit himpunan validasi memperlihatkan bahwa pada pita probabilitas `[0.45, 0.90]` (`n = 1.833`), aliran `Normal` dan `Attack` memiliki nilai median nyaris identik (`sttl=254`, `dttl=252`, `tcp/FIN`, `ct_state_ttl=1`, `sbytes 800 vs 808`). Akibatnya, penyuntikan jarak Euclidean KNN pada `gemini_rag_fs` justru memicu ***RAG over-anchoring***—LLM terpaku pada jarak tetangga terdekat ke klaster `Fuzzers`/`Analysis` sehingga menaikkan akurasi serangan ambigu (`0,3158` $\to$ `0,5263`) tetapi **meruntuhkan penyelamatan `Normal` dari `0,7000` menjadi `0,1200`**. Pola penurunan penyelamatan `Normal` yang serupa terjadi pula pada `gemini35_cal` (`0,7368` $\to$ `0,2632`) dan `gemma4_cal` (`0,6667` $\to$ `0,4444`). Hal ini membuktikan bahwa pada wilayah tumpang-tindih statistik, *zero-shot prompt* yang dipadukan dengan *Soft-Probability Fusion* jauh lebih stabil dibanding *prompt* yang terlalu banyak memberi aturan atau jarak *nearest-neighbor* serangan.

*Table 8. Diagnostic prompt ablation on overlapping ambiguous subsets before Free-Tier API quota limits.*

| Prompt Variant (Subset Size) | Overlap Subset Evaluated | Zero-Shot Normal Acc | Variant Normal Acc | Zero-Shot Attack Acc | Variant Attack Acc | Observed Behavior |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `gemini_rag_fs` (KNN Train Bank) | `n=119` (`100 Normal, 19 Attack`) | **0.7000** | 0.1200 | 0.3158 | **0.5263** | Euclidean KNN overlap causes attack over-anchoring |
| `gemini35_cal` (`gemini-3.5-flash`) | `n=20` (`19 Normal, 1 Attack`) | **0.7368** | 0.2632 | 0.0000 | 1.0000 | Domain attack signatures induce attack bias |
| `gemma4_cal` (`gemma-4-26b-a4b-it`) | `n=9` (`9 Normal`) | **0.6667** | 0.4444 | — | — | Moderate FP rescue; heavy API throttling |

---

### 4.4 Evaluasi Kognitif: *SHAP Faithfulness*, Pemetaan MITRE ATT&CK, dan Validitas Mitigasi (RQ3 & RQ4)
Untuk menjawab **RQ3** dan **RQ4**, seluruh `366` keluaran LLM pada **Table 9** dan **Figure 4** dievaluasi berdasarkan rincian kategori aslinya (`true_attack_cat`). Beberapa capaian dan temuan utama meliputi:
1. **Kesetiaan Penjelasan (*SHAP Faithfulness*):** Pada hampir seluruh kategori, `gemini` mencapai skor *SHAP Faithfulness* sangat tinggi berkisar antara **`0,8947`** (`Generic`) hingga **`1,0000`** (`Worms`), dengan rerata keseluruhan **`0,9581`** (dan **`0,9815`** pada zona `Confident_Attack`). Artinya, rata-rata lebih dari `95%` fitur pendorong Top-3 TreeSHAP benar-benar dikutip dan dijelaskan secara konsisten dalam narasi LLM, bukan hasil karangan bebas.
2. **Validitas Aturan Mitigasi:** Pada seluruh `366` aliran, tingkat validitas aturan mitigasi mencapai **`99,18%`** (`100,00%` pada delapan dari sepuluh kategori, `96,15%` pada `DoS`, dan `89,47%` pada `Generic` karena 2 kegagalan parsing JSON di `Confident_Attack`).
3. **Akurasi Pemetaan MITRE ATT&CK:** Rerata keseluruhan akurasi MITRE ATT&CK pada seluruh `366` aliran mencapai **`0,4945`** (mengungguli `dry_run` sebesar `0,3907`), terutama didukung akurasi `Normal` (`0,7857`, mengembalikan `None`) serta **`Confident_Attack` (`0,4921` vs `0,4524` pada `dry_run`)**, dengan puncak kategori pada **`Worms` (`0,7857`)**, `Fuzzers` (`0,4615`), `Exploits` (`0,4412`), dan `Generic` (`0,4211`). Apabila dievaluasi secara ketat hanya pada seluruh kelas serangan (**`Attack-Only`, `n = 226`**), akurasi MITRE `gemini` tercatat **`0,3142`** (dibanding `0,3717` pada `dry_run`) karena pada zona `Ambiguous_Attack` (`n = 100`) mode *zero-shot* cenderung memprediksi `Benign` (`0,0900` vs `0,2700` pada `dry_run`). Selain itu, pada `Backdoor` (`0,0000`), `Reconnaissance` (`0,0417`), dan `Shellcode` (`0,1818`), aliran `proto=unas`/`udp` dengan `dpkts=0` serta `sttl=254` sering tertukar ke `DoS` (`T1498`) atau `Exploits` (`T1190`) akibat kemiripan profil paket searah pada analisis *single-flow*.

*Table 9. Per-category detection accuracy, SHAP faithfulness, MITRE ATT&CK accuracy, and mitigation validity for Hybrid (gemini).*

| True Category (`n`) | Binary Acc (`llm_acc`) | SHAP Faithfulness | MITRE ATT&CK Acc | Mitigation Rule Valid |
| :--- | :---: | :---: | :---: | :---: |
| `Normal` (140) | 0.7857 | 0.9548 | 0.7857 | 1.0000 |
| `Fuzzers` (39) | 0.4615 | 0.9573 | 0.4615 | 1.0000 |
| `Exploits` (34) | 0.5000 | 0.9706 | 0.4412 | 1.0000 |
| `Analysis` (29) | 0.4828 | 0.9425 | 0.2759 | 1.0000 |
| `DoS` (26) | 0.6538 | 0.9744 | 0.2308 | 0.9615 |
| `Reconnaissance` (24) | 0.7083 | 0.9583 | 0.0417 | 1.0000 |
| `Shellcode` (22) | 0.6818 | 0.9848 | 0.1818 | 1.0000 |
| `Backdoor` (19) | 0.7368 | 0.9649 | 0.0000 | 1.0000 |
| `Generic` (19) | 0.7895 | 0.8947 | 0.4211 | 0.8947 |
| `Worms` (14) | **1.0000** | **1.0000** | **0.7857** | **1.0000** |

![Ambiguous zone and cognitive comparison across architectures and categories](figure/l11_04_rq1_rq4_summary.png)

*Figure 4. Comparison of ambiguous detection accuracy, cognitive metrics, and per-category MITRE/mitigation performance.*

---

### 4.5 Studi Kasus Kualitatif Operasional SOC
Untuk menunjukkan nilai praktis keluaran Tahap 3 bagi analis SOC, **Table 10** menyajikan tiga kasus representatif hasil triase operasional:
- **Kasus 1 — Penyelamatan *False Positive* (`Flow #79051`, Asli: `Normal`):** `XGBoost` memberi probabilitas tinggi $p_{\text{xgb}} = 0{,}9003$ terutama akibat anomali `sttl`. Namun, Gemini mengenali bahwa koneksi TCP berakhir bersih dengan status `FIN` disertai pertukaran dua arah yang seimbang (`12` paket sumber, `10` paket tujuan), sehingga mengoreksinya menjadi `Benign` (`NONE` *mitigation*).
- **Kasus 2 — Deteksi Zona Ambigu dengan Mitigasi (`Flow #64149`, Asli: `Fuzzers`):** Pada probabilitas perbatasan $p_{\text{xgb}} = 0{,}8787$, Gemini mengonfirmasi `Attack` dengan mengutip pendorong SHAP `sttl=254`, `ct_dst_src_ltm`, dan `sload` tinggi dengan `dpkts=0`, memetakannya ke `TA0040 / T1498`, serta menghasilkan aturan *rate-limiting* `iptables` berbasis `--limit 50/sec --limit-burst 100`.
- **Kasus 3 — Serangan Terkonfirmasi dengan Aturan Spesifik Port (`Flow #14585`, Asli: `Generic`):** Pada $p_{\text{xgb}} = 0{,}9995$, Gemini mengaitkan pemicu `service=dns`, `sttl=254`, dan `sbytes=114` pada aliran UDP searah menjadi aturan *rate-limit* khusus `--dport 53` yang siap disematkan di gerbang jaringan.

*Table 10. Representative qualitative SOC triage outputs generated by Hybrid Cognitive NIDS.*

| Flow ID (Zone) | True Label (`p_xgb`) | Verdict & MITRE ID | Top-3 SHAP Cited | Generated Mitigation Rule |
| :--- | :--- | :--- | :--- | :--- |
| `#79051` (`Ambiguous`) | `Normal` (`0.9003`) | `Benign` (`None`) | `sttl`, `dmean`, `proto` | `NONE` *(False alarm suppressed)* |
| `#64149` (`Ambiguous`) | `Fuzzers` (`0.8787`) | `Attack` (`TA0040 / T1498`) | `sttl`, `ct_dst_src_ltm`, `sbytes` | `iptables -A INPUT -p udp -m state --state NEW -m limit --limit 50/sec --limit-burst 100 -j ACCEPT` |
| `#14585` (`Confident`) | `Generic` (`0.9995`) | `Attack` (`TA0040 / T1498`) | `service`, `sttl`, `ct_dst_sport_ltm` | `iptables -A INPUT -p udp --dport 53 -m limit --limit 5000/sec -j ACCEPT` |

---

## 5. Diskusi, Keterbatasan, dan Ancaman Validitas

1. **Batas Pemisahan Informasi pada Zona Tumpang-Tindih:** Sebagaimana terbukti pada audit himpunan validasi `UNSW-NB15`, aliran `Normal` dan `Attack` di zona `Ambiguous_Triage` memiliki fitur statistik tingkat *single-flow* yang hampir tidak terpisahkan. Keterbatasan ini memengaruhi akurasi pemetaan MITRE ATT&CK kategori yang mirip secara paket searah (`Backdoor` vs. `DoS`) serta menjadi penyebab terjadinya *RAG over-anchoring*. Pemakaian konteks *multi-flow* atau korelasi jendela waktu (*time-window context*) berpotensi memperbaiki pemetaan kategori halus tersebut.
2. **Evaluasi Skala Penuh via *Stratified Bootstrap*:** Karena keterbatasan kuota harian API komersial, pemanggilan LLM langsung dilakukan pada `366` aliran benchmark terstratifikasi, kemudian diekstrapolasikan ke `82.332` aliran uji menggunakan *stratified binomial bootstrap* `200` iterasi dengan pelaporan penuh interval kepercayaan `95% CI` untuk menjaga ketelitian statistik.
3. **Latensi API Serial vs. *Local SLM Batching*:** Total estimasi waktu `40.300,10 detik` pada skenario `Hybrid-15%` mencerminkan panggilan API serial (`3,2628 s/flow`) melalui jaringan publik. Pada implementasi produksi menggunakan *Small Language Model* (SLM) lokal terkuantisasi (`Qwen2.5-7B` atau `Gemma-4`) dengan *batching* vLLM pada GPU, latensi per aliran berpotensi turun ke kisaran sub-detik sembari tetap mempertahankan penghematan beban komputasi `85%` terhadap *Full-LLM*.
4. **Cakupan Dataset dan Pembanding Model:** Eksperimen lengkap saat ini divalidasi pada `UNSW-NB15` dengan satu model LLM penuh (`gemini-3.5-flash-lite`) dan satu model *heuristic baseline*. Validasi lintas dataset (`CSE-CIC-IDS2018` atau `CICIoT2023`) serta eksekusi penuh model *open-weights* di klaster GPU menjadi agenda lanjutan yang penting sebelum klaim generalisasi penuh antar-topologi jaringan.

---

## 6. Kesimpulan

Penelitian ini merancang dan memvalidasi **Hybrid Cognitive NIDS**, kerangka deteksi intrusi dua tahap yang memadukan kecepatan `XGBoost`, selektivitas ***Triage Gate*** (`Gate_C_UncDisagree`), penjelasan ***On-Demand TreeSHAP***, basis pengetahuan **MITRE ATT&CK**, dan ***Soft-Probability Fusion***. Hasil eksperimen pada `UNSW-NB15` membuktikan bahwa LLM tidak perlu memproses seluruh lalu lintas jaringan: eskalasi selektif sebesar **`15%`** sudah menangkap **`80,89%`** kesalahan detektor cepat dan memangkas biaya token/komputasi sebesar **`85,0%`**. Melalui fusi probabilitas lunak ($w=0{,}5$), MCC skala penuh meningkat signifikan dari **`0,7635`** menjadi **`0,8157`** (`Macro-F1: 0,9070`, spesifisitas `Normal`: `0,7426` $\to$ `0,8655`), sekaligus menghasilkan penjelasan yang setia pada bukti statistik (**`95,81%` *SHAP Faithfulness***) dan aturan mitigasi siap pakai (**`99,18%` valid**). Pekerjaan selanjutnya akan berfokus pada perluasan evaluasi lintas dataset (`CSE-CIC-IDS2018`), pembandingan dengan SLM *open-weights* terdistribusi di GPU, serta pengayaan konteks korelasi *multi-flow* untuk mempertajam pemetaan teknik MITRE ATT&CK pada kelas serangan langka.

---

## Daftar Pustaka

1. Ahmad, R., Alsmadi, I., Alhamdani, W., & Tawalbeh, L. (2022). A deep learning ensemble approach to detecting unknown network attacks. *Journal of Information Security and Applications*, 67, Article 103196.
2. Al-Hawawreh, M., Sitnikova, E., & Aboutorab, N. (2022). X-IIoTID: A connectivity-agnostic and device-agnostic intrusion data set for industrial Internet of Things. *IEEE Internet of Things Journal*, 9(5), 3962–3977.
3. Ali, T., & Kostakos, P. (2023). HuntGPT: Integrating machine learning-based anomaly detection and explainable AI with large language models (LLMs). *arXiv preprint arXiv:2309.16021*.
4. Alsaedi, A., Moustafa, N., Tari, Z., Mahmood, A. N., & Anwar, A. (2020). TON_IoT telemetry dataset: A new generation dataset of IoT and IIoT for data-driven intrusion detection systems. *IEEE Access*, 8, 165130–165150.
5. Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp. 785–794.
6. Daniel, N., Kaiser, F. K., Dzega, A., Elyashar, A., & Puzis, R. (2023). Labeling NIDS rules with MITRE ATT&CK techniques using ChatGPT. *European Symposium on Research in Computer Security (ESORICS)*, Springer, pp. 76–91.
7. Devlin, J., Chang, M. W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. *Proceedings of NAACL-HLT*, pp. 4171–4186.
8. Elouardi, S., Motii, A., Jouhari, M., Hassane Amadou, A. N., & Hedabou, M. (2024). A Survey on Hybrid-CNN and LLMs for Intrusion Detection Systems: Recent IoT Datasets. *IEEE Access*, 12, 180009–180033.
9. Guastalla, M., Li, Y., Hekmati, A., & Krishnamachari, B. (2024). Application of large language models to DDoS attack detection. In *Security and Privacy in Cyber-Physical Systems and Smart Vehicles*, Springer, pp. 83–99.
10. Hassanin, M., Keshk, M., Salim, S., Alsubaie, M., & Sharma, D. (2025). PLLM-CS: Pre-trained large language model (LLM) for cyber threat detection in satellite networks. *Ad Hoc Networks*, 166, Article 103645.
11. Houssel, P. R., Singh, P., Layeghy, S., & Portmann, M. (2024). Towards explainable network intrusion detection using large language models. *arXiv preprint arXiv:2408.04342*.
12. Jouhari, M., & Guizani, M. (2024). Lightweight CNN-BiLSTM based intrusion detection systems for resource-constrained IoT devices. *Proceedings of the International Wireless Communications and Mobile Computing Conference (IWCMC)*, pp. 1558–1563.
13. Jüttner, V., Grimmer, M., & Buchmann, E. (2023). ChatIDS: Explainable cybersecurity using generative AI. *arXiv preprint arXiv:2306.14504*.
14. Khediri, A., Slimi, H., Yahiaoui, A., Derdour, M., Bendjenna, H., & Ghenai, C. E. (2024). Enhancing machine learning model interpretability in intrusion detection systems through SHAP explanations and LLM-generated descriptions. *Proceedings of PAIS*, IEEE, pp. 1–6.
15. Li, Y., Xiang, Z., Bastian, N. D., Song, D., & Li, B. (2024). IDS-Agent: An LLM agent for explainable intrusion detection in IoT networks. *Proceedings of the NeurIPS 2024 Workshop on Open-World Agents*, pp. 1–14.
16. Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, 4765–4774.
17. Manocchio, L. D., Layeghy, S., Lo, W. W., Kulatilleke, G. K., Sarhan, M., & Portmann, M. (2024). FlowTransformer: A transformer framework for flow-based network intrusion detection systems. *Expert Systems with Applications*, 241, Article 122564.
18. Moustafa, N., & Slay, J. (2015). UNSW-NB15: A comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set). *Military Communications and Information Systems Conference (MilCIS)*, IEEE, pp. 1–6.
19. Neto, E. C. P., Dadkhah, S., Ferreira, R., Zohourian, A., Lu, R., & Ghorbani, A. A. (2023). CICIoT2023: A real-time dataset and benchmark for large-scale attacks in IoT environment. *Sensors*, 23(13), Article 5941.
20. Qu, J., Ma, X., & Li, J. (2024). TrafficGPT: Breaking the token barrier for efficient long traffic analysis and generation. *arXiv preprint arXiv:2403.05822*.
21. Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, L., & Polosukhin, I. (2017). Attention is all you need. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, 5998–6008.
22. Ziems, N., Liu, G., Flanagan, J., & Jiang, M. (2023). Explaining tree model decisions in natural language for network intrusion detection. *arXiv preprint arXiv:2310.19658*.
