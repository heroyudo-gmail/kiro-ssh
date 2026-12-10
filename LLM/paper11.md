# NIDS Kognitif Hibrida Berbasis Penyaringan Selektif: Menggabungkan Klasifikator Cepat, TreeSHAP *On-Demand*, dan LLM untuk Penjelasan serta Mitigasi Serangan

*(Draft Naskah Bahasa Indonesia — Target Publikasi: Scopus Q3)*

---

## Abstract

Sistem deteksi intrusi jaringan (NIDS) berbasis machine learning cepat, tetapi berupa kotak hitam dan menghasilkan banyak alarm palsu, sedangkan model bahasa besar (LLM) dapat menjelaskan dan memetakan ancaman, tetapi terlalu mahal dan lambat untuk seluruh lalu lintas. Makalah ini mengusulkan *Hybrid Cognitive NIDS*. Detektor XGBoost menyaring semua aliran, dan *Triage Gate* berbasis ketidakpastian dan ketidaksepakatan antar-detektor mengeskalasi 15% aliran. Untuk aliran tereskalasi, TreeSHAP *on-demand*, RAG MITRE ATT&CK tanpa kebocoran label, dan LLM menghasilkan verdict, penjelasan, teknik ATT&CK, dan aturan mitigasi, lalu verdict digabung dengan probabilitas XGBoost melalui *soft-probability fusion*. Pada UNSW-NB15 (175.341 aliran latih/validasi, 82.332 uji), gerbang menangkap 80,89% kesalahan detektor cepat (86,17% alarm palsu, hanya 4,98% serangan terlewat) dengan 85% panggilan LLM lebih sedikit. LLM (gemini-3.5-flash-lite, satu kali jalan) dievaluasi pada 366 aliran terstratifikasi dan diproyeksikan ke seluruh set uji dengan bootstrap: MCC naik dari 0,7635 menjadi 0,8157 (CI 95% 0,7963–0,8373) dan spesifisitas Normal dari 0,7426 menjadi 0,8655, tetapi attack recall turun dari 0,9854 menjadi 0,9438 (setara sekitar 1.900 serangan tambahan terlewat). Heuristik ensambel tanpa LLM mencapai MCC 0,7849 dengan interval yang tumpang tindih. Keluaran JSON valid 99,45%, kutipan fitur SHAP 0,9581 (templat non-LLM 1,0000), akurasi MITRE 0,3142 pada kelas serangan (heuristik 0,3717), dan sintaks aturan mitigasi valid 99,18% (hanya sintaks yang diperiksa). Ablasi eksploratif pada subset kecil menunjukkan contoh KNN few-shot menurunkan penyelamatan trafik Normal. Estimasi waktu 40.300 detik (0,49 detik per aliran, API serial) dan satu dataset membatasi klaim generalisasi dan real-time.

**Keywords:** *Network Intrusion Detection System*, *Large Language Models*, *TreeSHAP*, *Triage Gate*, *MITRE ATT&CK*.

---

## 1. Introduction

Sistem deteksi intrusi jaringan (*Network Intrusion Detection System*, NIDS) di lingkungan perusahaan dan *Internet of Things* (IoT) harus memeriksa trafik berkecepatan tinggi, dan juga harus membantu analis *Security Operations Center* (SOC) memahami serangan serta memilih tindakan mitigasi. Pendekatan *Intelligent NIDS* berbasis *machine learning* (ML) dan *deep learning* (DL), seperti `XGBoost`, `Random Forest`, `MLP`, dan arsitektur hibrida `CNN-RNN` atau `CNN-LSTM`, sangat cepat. Pada studi benchmark berskala besar di dataset IoT, waktu pengujian model hibrida konvolusional-rekuren berkisar `3,88–20,65 detik` [1]. Namun, pendekatan ini memiliki tiga keterbatasan operasional [1–3]: (i) keputusannya berupa kotak hitam (*black box*) tanpa narasi yang dapat dipertanggungjawabkan kepada analis, (ii) alarm palsu (*False Positive*) menumpuk ketika distribusi trafik bergeser, sehingga memicu *alert fatigue*, dan (iii) tidak ada rekomendasi aturan mitigasi yang dapat langsung dipasang pada *firewall* atau IDS.

*Cognitive NIDS*, yaitu NIDS yang tidak hanya mengklasifikasi aliran tetapi juga menjelaskan keputusannya, memetakan perilaku aliran ke taksonomi ancaman, dan menyarankan tindakan, dimungkinkan oleh model *Transformer* dan *Large Language Models* (LLM) [4–7]. Taksonomi yang dimaksud adalah **MITRE ATT&CK**, katalog publik taktik dan teknik penyerang yang disusun dari kasus serangan nyata. Biaya komputasinya tinggi: pada studi yang sama [1], model berbasis *Transformer* (`BERT` [8]) memerlukan waktu pengujian `166,25–688,68 detik`, jauh lebih lama daripada model hibrida konvolusional-rekuren. Pada percobaan kami, satu panggilan LLM komersial melalui API serial membutuhkan rata-rata `3,26 detik` per aliran (Bagian 4.3), sehingga memanggil LLM untuk setiap aliran tidak praktis untuk pemantauan langsung. Angka dari [1] berasal dari dataset IoT yang berbeda dan kami pakai hanya sebagai gambaran orde besar.

Dalam tinjauan non-sistematis kami, karya terdahulu yang memadukan LLM dengan NIDS umumnya memakai LLM untuk menjelaskan alarm secara pasif atau memeriksa aliran tanpa seleksi [4, 7, 9–11]. Kami tidak menemukan karya yang sekaligus (a) memilih aliran yang layak diperiksa LLM lewat gerbang terkalibrasi, (b) mengukur secara kuantitatif seberapa sering narasi LLM mengutip fitur SHAP pemicu keputusan, dan (c) menggabungkan probabilitas detektor statistik dengan keyakinan LLM pada zona yang tumpang tindih.

Pertanyaan dasarnya: *apakah LLM perlu memeriksa 100% aliran?* Pengamatan pada `UNSW-NB15` (*seed* 42) menunjukkan bahwa tidak. Sebanyak `74,25%` aliran uji berada di zona keyakinan tinggi (`p_xgb` di bawah `0,05` atau di atas `0,95`) dengan kesalahan nyaris nol, sedangkan `83,81%` seluruh kesalahan terkumpul pada rentang `p_xgb` `0,50–0,90` yang hanya memuat `15,05%` trafik (Bagian 4.2). Kesalahan terpusat di **zona abu-abu** (*ambiguous alerts*), dan `93,5%` di antaranya berupa alarm palsu pada trafik `Normal`. Pola ini kami amati pada satu dataset dan belum diuji pada dataset lain.

Berdasarkan pengamatan itu, makalah ini mengusulkan **Hybrid Cognitive NIDS** dengan dua lapis. Lapis pertama adalah detektor cepat (`XGBoost`) yang menyaring 100% trafik, dengan ***Triage Gate*** selektif berbasis ketidakpastian dan ketidaksepakatan ansambel (`XGBoost`, `Random Forest`, `MLP`) yang memilih aliran untuk dieskalasi. Lapis kedua dijalankan *on-demand* hanya untuk aliran tereskalasi: **TreeSHAP**, modul *Flow-to-Text*, RAG **MITRE ATT&CK** tanpa kebocoran label, dan LLM. Keputusan LLM kemudian digabung dengan probabilitas `XGBoost` melalui ***Soft-Probability Fusion***. Penelitian ini menjawab empat pertanyaan riset (*Research Questions*):

- **RQ1 (*Detection & Ambiguous Refinement*):** Seberapa besar verifikasi *on-demand* LLM pada zona abu-abu, baik secara *hard override* maupun *soft-probability fusion*, memperbaiki **MCC**, **Macro-F1**, dan keseimbangan antara spesifisitas `Normal` dan *attack recall*, dibanding detektor cepat saja dan heuristik ensambel tanpa LLM?
- **RQ2 (*Cost Savings & Error Capture*):** Berapa penghematan panggilan, token, dan waktu pemrosesan yang diperoleh *Triage Gate* (eskalasi `5%–25%`) dibanding memakai LLM untuk `100%` aliran, dan jenis kesalahan apa yang berhasil ditangkapnya?
- **RQ3 (*Explanation Faithfulness & MITRE Mapping*):** Seberapa sering narasi LLM mengutip fitur **Top-k TreeSHAP** pemicu prediksi (*SHAP Faithfulness*), dan seberapa akurat pemetaannya ke taktik dan teknik **MITRE ATT&CK** dibanding pembanding non-LLM?
- **RQ4 (*Actionable Mitigation*):** Seberapa tinggi validitas sintaks aturan mitigasi (`iptables`, `Suricata`, *rate limiting*) yang dihasilkan LLM dalam format JSON terstruktur? (Yang diukur adalah sintaks, bukan efektivitas operasional.)

Kontribusi makalah ini:
1. **Arsitektur dua lapis dengan *Triage Gate* selektif.** Pada anggaran eskalasi `15%`, gerbang `Gate_C_UncDisagree` menangkap `80,89%` kesalahan detektor cepat (`86,17%` alarm palsu, hanya `4,98%` serangan terlewat). Karena TreeSHAP dihitung hanya untuk `15%` aliran, biayanya turun secara proporsional, dari `26,61 detik` menjadi sekitar `3,99 detik` untuk `82.332` aliran.
2. ***Soft-Probability Fusion* dengan analisis pertukarannya.** Fusi menaikkan MCC proyeksi dari `0,7635` menjadi `0,8157` dan spesifisitas `Normal` dari `0,7426` menjadi `0,8655`, tetapi *attack recall* turun dari `0,9854` menjadi `0,9438`. Kami melaporkan kedua sisi pertukaran ini beserta pembanding heuristik tanpa LLM.
3. **Evaluasi kognitif dan ablasi *prompt* eksploratif.** Kami mengukur keandalan JSON, kutipan fitur SHAP, akurasi MITRE ATT&CK, dan validitas sintaks mitigasi pada `366` aliran terstratifikasi. Ablasi pada subset kecil menunjukkan bahwa contoh *nearest-neighbor* justru menurunkan penyelamatan trafik `Normal` (dugaan *RAG over-anchoring*).

Ruang lingkup: evaluasi dilakukan pada satu dataset (`UNSW-NB15`) dengan satu model LLM yang dijalankan satu kali pada `366` aliran, lalu diproyeksikan ke seluruh himpunan uji dengan *bootstrap*. Bagian 2 menelaah karya terkait, Bagian 3 menguraikan metodologi, Bagian 4 menyajikan hasil, Bagian 5 membahas keterbatasan dan ancaman validitas, dan Bagian 6 menyimpulkan.

---

## 2. Related Work

Tinjauan ini mengikuti alur argumen makalah: (i) NIDS berbasis ML/DL cepat, tetapi sulit dijelaskan dan rentan terhadap alarm palsu; (ii) LLM dan *Transformer* memberi kemampuan kognitif, tetapi mahal; dan (iii) penggabungan XAI, LLM, dan MITRE ATT&CK yang ada belum menyeleksi aliran secara terkalibrasi maupun mengukur kualitas keluarannya secara kuantitatif.

### 2.1 ML/DL-Based Intrusion Detection and the *Alert Fatigue* Dilemma
Pendekatan *machine learning* berbasis pohon keputusan (*gradient boosting* seperti `XGBoost` dan `Random Forest`) serta jaringan saraf (`MLP`, `CNN-LSTM`) telah lama menjadi tulang punggung NIDS karena efisiensi komputasinya [2, 3, 12]. Pada percobaan kami, `XGBoost` memeriksa `82.332` aliran dalam `0,5325 detik`, sekitar `155 ribu` aliran per detik (Table 2). Pada dataset IoT seperti `TON_IoT` [13] dan `X-IIoTID` [14], model `CNN-RNN` dan `CNN-LSTM` dilaporkan mencapai akurasi `99,09%–99,99%` [1]; tantangan ketidakseimbangan kelas yang ekstrem tampak pada `CICIoT2023` [15]. Akurasi setinggi itu tidak menjamin kinerja pada kondisi operasional. Ketika distribusi kelas timpang atau data operasional bergeser dari data latih, model sering menaikkan *False Positive* pada kelas `Normal` atau gagal mendeteksi serangan minoritas (`Analysis`, `Fuzzers`, `Shellcode`, `Worms`). Pada percobaan kami, `93,5%` kesalahan `XGBoost` di `UNSW-NB15` berupa alarm palsu (Bagian 4.1). Analis SOC juga sulit memvalidasi peringatan dari model kotak hitam tanpa konteks fitur penyebabnya.

### 2.2 Leveraging LLMs and *Transformers* for Cognitive NIDS
Arsitektur *Transformer* [16] mendorong lahirnya *Cognitive NIDS* yang memanfaatkan pemahaman konteks model bahasa. Beberapa studi awal memakai *encoder* seperti `BERT` [8] untuk klasifikasi paket dan aliran, misalnya *FlowTransformer* [17] dan *PLLM-CS* [18], sedangkan LLM generatif dipakai untuk deteksi DDoS [19] dan pemrosesan trafik berdurasi panjang (*TrafficGPT* [20]). Keunggulan semantik LLM dilaporkan membantu mengenali pola serangan langka yang kerap terlewat oleh model rekuren tradisional [1]. Hambatannya adalah biaya: studi komparatif melaporkan waktu pengujian `BERT` sebesar `166,25 detik` pada `TON_IoT` dan `688,68 detik` pada `X-IIoTID` [1], sehingga memeriksa setiap aliran pada lingkungan *real-time* atau *edge gateway* tidak praktis. Pada percobaan kami, satu panggilan LLM komersial melalui API serial rata-rata membutuhkan `3,26 detik` per aliran (Bagian 4.3). Hal ini memotivasi pemakaian LLM secara selektif, bukan untuk setiap aliran.

### 2.3 Integrating XAI, MITRE ATT&CK, and Mitigation Rule Generation
Upaya menjembatani keterjelasan keputusan NIDS dimulai dengan menggabungkan *Explainable AI* (khususnya nilai Shapley atau SHAP [21]) dan LLM generatif. *ChatIDS* [7] dan *HuntGPT* [4] memelopori antarmuka percakapan berbasis GPT yang menerjemahkan peringatan ML menjadi penjelasan bagi analis, dan Houssel dkk. [6] mengeksplorasi penjelasan NIDS berbasis LLM. Khediri dkk. [9] dan Ziems dkk. [11] memasukkan skor SHAP atau keputusan model berbasis pohon ke dalam *prompt* LLM untuk menghasilkan narasi bahasa alami, sedangkan *IDS-Agent* [10] memakai agen LLM untuk penalaran intrusi IoT. Di sisi standardisasi respons insiden, Daniel dkk. [5] menunjukkan potensi pemetaan aturan NIDS ke taksonomi **MITRE ATT&CK**.

Dalam tinjauan non-sistematis kami, kombinasi XAI, LLM, dan MITRE ATT&CK sudah dieksplorasi, sehingga komponen-komponen itu sendiri bukan kebaruan penelitian ini. Yang belum kami temukan pada karya di atas adalah (a) seleksi aliran untuk LLM melalui gerbang terkalibrasi, dengan pengukuran jenis dan jumlah kesalahan yang tertangkap, (b) pengukuran kuantitatif seberapa sering narasi LLM mengutip fitur SHAP pemicu keputusan, dan (c) penggabungan probabilitas detektor statistik dengan keyakinan LLM pada zona yang tumpang tindih, beserta pembanding non-LLM pada dataset yang sama. Karena tinjauan ini tidak sistematis, hal tersebut bukan klaim bahwa celah itu belum pernah ditangani. Penelitian ini menguji ketiganya pada satu dataset (`UNSW-NB15`); kebaruannya terletak pada rancangan gerbang selektif dan analisis pertukarannya, bukan pada komponen individual.

---

## 3. Research Methodology

Untuk menjamin keterulangan eksperimen (*reproducibility*), seluruh alur penelitian dibangun secara modular dalam empat tahap eksekusi berurutan (*Tahap 1* hingga *Tahap 4* pada paket reproduksibilitas kode). Gambar 1 mengilustrasikan arsitektur dua lapis **Hybrid Cognitive NIDS** yang diusulkan, yang dijalankan melalui keempat tahap tersebut: Tahap 1 (detektor cepat dan TreeSHAP), Tahap 2 (*Triage Gate*), Tahap 3 (*Flow-to-Text*, RAG, dan LLM), dan Tahap 4 (fusi probabilitas).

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

### 3.1 Dataset and Data Splitting Scheme
Penelitian ini mengevaluasi sistem pada dataset benchmark standar `UNSW-NB15` [22] yang memiliki `42` fitur telemetri aliran (`39` fitur numerik dan `3` fitur kategorikal nominal: `proto`, `service`, `state`) serta label biner (`Normal` vs. `Attack`) beserta `9` famili serangan pada kolom `attack_cat`. Pada penelitian ini, berkas `UNSW_NB15_testing-set.csv` yang berjumlah **`175.341` aliran** digunakan sebagai himpunan latih dan validasi (dibagi secara terstratifikasi `90%` latih dan `10%` validasi per *seed*), sedangkan `UNSW_NB15_training-set.csv` berjumlah **`82.332` aliran** dipertahankan secara ketat sebagai himpunan uji (*hold-out test set*). Peran kedua berkas ini kebalikan dari penamaan pada rilis dataset (rilis memakai *training-set* `82.332` aliran sebagai latih dan *testing-set* `175.341` aliran sebagai uji), sehingga pembagian ini bukan pembagian resmi dan angka kami tidak dapat dibandingkan langsung dengan studi yang memakai pembagian resmi. Pemisahan ini memastikan kelas minoritas memperoleh dukungan pelatihan yang memadai sekaligus menyisakan sampel uji yang representatif pada kelas langka (`Analysis`: `677`, `Backdoor`: `583`, `Shellcode`: `378`, dan `Worms`: `44`), sebagaimana dirangkum pada **Table 1**.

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

### 3.2 Stage 1: Fast Detectors and *On-Demand TreeSHAP*
Pada Tahap 1, tiga model klasifikasi cepat dilatih dan dibandingkan lintas lima *random seeds* (`[42, 13, 101, 202, 303]`): `XGBoost` [12] (`tree_method='hist'`, `enable_categorical=True`, `max_depth=6`, `n_estimators=220`, *early stopping* `20`), `Random Forest` (`n_estimators=160`, `max_depth=18`), serta `MLP` (`(64, 32)`, `StandardScaler` dengan *clipping* $[-10, 10]$, `OneHotEncoder` dengan `max_categories=20`). Dukungan kategorikal asli pada `XGBoost` memungkinkan penghitungan nilai **TreeSHAP** [21] eksak secara langsung (`pred_contribs=True`) satu-ke-satu terhadap `42` fitur asli tanpa fragmentasi *one-hot encoding*.

Dalam skema operasional *Hybrid Cognitive NIDS*, nilai TreeSHAP **tidak perlu** dihitung untuk 100% trafik jaringan. Jika *Triage Gate* hanya meneruskan fraksi $r$ (misalnya $r = 0{,}15$) aliran ke Tahap 2, maka *overhead* komputasi SHAP berkurang secara proporsional menjadi $T_{\text{SHAP,hybrid}} = r \cdot T_{\text{SHAP,full}}$. Setiap aliran yang lolos gerbang hanya mengekstrak **Top-5 fitur SHAP absolut** beserta nilai asli fitur dan arah kontribusinya (`+attack` atau `-normal`).

### 3.3 Stage 2: *Triage Gate* Calibration
Tahap 2 memodelkan mekanisme pemilihan aliran yang akan dieskalasi ke LLM **tanpa pernah mengakses label uji** (*zero test-label peeking*). Tiga fungsi skor prioritas $u(x)$ dibandingkan pada anggaran eskalasi $r \in \{5\%, 10\%, 15\%, 20\%, 25\%\}$:

1. **Gate A (`Gate_A_Sym05`, Pita Simetris 0,50):** $u_A(x) = 1 - 2|p_{\text{xgb}}(x) - 0{,}50|$.
2. **Gate B (`Gate_B_ValCal`, Pita Terkalibrasi Validasi):** $u_B(x) = 1 - |p_{\text{xgb}}(x) - \tau^*_{\text{val}}|$, di mana $\tau^*_{\text{val}}$ adalah ambang batas pemaksimal MCC pada himpunan validasi (`0,5300` pada *seed* 42).
3. **Gate C (`Gate_C_UncDisagree`, Usulan Ketidakpastian Asimetris + Ketidaksepakatan Ansambel):**
   $$u_C(x) = \left(1 - |p_{\text{xgb}}(x) - 0{,}70|\right) + 0{,}5 \cdot \sigma\big(p_{\text{xgb}}(x),\, p_{\text{rf}}(x),\, p_{\text{mlp}}(x)\big)$$
   di mana pusat ketidakpastian digeser secara heuristik ke `0,70`—mencerminkan titik tengah zona ambigu pada audit himpunan validasi (`[0,45, 0,90]`, tanpa menyentuh label uji)—guna menangkap klaster *False Positive* berprobabilitas menengah-tinggi akibat pergeseran rasio kelas (*prior shift*) antara set latih dan set uji, dipadukan dengan bobot `0,5` terhadap simpangan baku $\sigma(\cdot)$ antar-detektor ringan.

Untuk evaluasi Tahap 3 yang terkendali biayanya, dibentuk himpunan benchmark terstratifikasi sebanyak **`366` aliran uji** yang terdiri dari: `200` aliran `Ambiguous_Triage` (`100 Normal` + `100 Attack` termasuk kategori minoritas `Analysis`, `Fuzzers`, `Exploits`, `Shellcode`, `Backdoor`), `126` aliran `Confident_Attack` (`14` sampel per kategori di seluruh 9 jenis serangan untuk menguji pemetaan **MITRE ATT&CK** dan validitas mitigasi), serta `40` aliran kontrol `Confident_Normal`.

### 3.4 Stages 3 & 4: *Flow-to-Text*, MITRE ATT&CK RAG, and *Soft-Probability Fusion*
Pada Tahap 3, setiap aliran uji diubah menjadi teks terstruktur (*Flow-to-Text*) berisi sinyal probabilitas Tahap 1, ringkasan telemetri aliran, **Top-5 fitur TreeSHAP**, serta **3 kandidat teknik MITRE ATT&CK teratas** yang diambil oleh *retriever* RAG ringan berdasarkan pencocokan fitur terobservasi (`proto`, `service`, `state`, `sttl`, `dttl`, `rate`, `dpkts`, `sbytes`, dan fitur SHAP). Untuk menjaga prinsip *anti-leakage*, **label `label` maupun `attack_cat` asli tidak pernah dimasukkan ke dalam *prompt***.

LLM diinstruksikan mengembalikan objek JSON ketat berisi `verdict` (`Attack`/`Benign`), `confidence` $\in [0,1]$, `predicted_category`, `mitre_tactic_id`, `mitre_technique_id`, `shap_cited_features`, `explanation`, `mitigation_type`, dan `mitigation_rule`. Penelitian ini menjalankan dua evaluasi benchmark penuh pada seluruh `366` aliran serta tiga eksperimen ablasi diagnostik:
- **`dry_run` (Penuh, `366` aliran):** baseline heuristik deterministik non-LLM ($p_{\text{ens}} = 0{,}5 p_{\text{xgb}} + 0{,}3 p_{\text{rf}} + 0{,}2 p_{\text{mlp}} \ge 0{,}58$).
- **`gemini` (*Zero-Shot*, Penuh, `366` aliran):** `gemini-3.5-flash-lite` sebagai model penalaran kognitif utama.
- **Tiga Varian Ablasi Diagnostik (`gemini_rag_fs`, `gemini35_cal`, `gemma4_cal`):** diuji pada subset sebelum mengenai limit kuota API *Free Tier* guna menguji dampak penyuntikan contoh KNN *train-set* (*zero-leakage*) dan aturan domain eksplisit.

Selanjutnya, pada Tahap 4, kami membandingkan mode ***Hard Override*** (menggunakan `verdict` LLM secara langsung untuk aliran yang dieskalasi) melawan ***Soft-Probability Fusion***:
$$p_{\text{hyb}}(x) = w \cdot p_{\text{xgb}}(x) + (1 - w) \cdot p_{\text{llm}}(x), \quad p_{\text{llm}}(x) = \begin{cases} c_{\text{llm}}(x), & \text{jika } \text{verdict}=\text{Attack} \\ 1 - c_{\text{llm}}(x), & \text{jika } \text{verdict}=\text{Benign} \end{cases}$$
dengan bobot $w \in \{0{,}5;\, 0{,}6\}$ dan ambang keputusan `0,50`. Proyeksi performa skala penuh (`82.332` aliran) dihitung dengan *stratified bootstrap* sebanyak `200` iterasi untuk memperoleh rerata dan interval kepercayaan `95% CI`. Kualitas kognitif diukur melalui ***SHAP Faithfulness Score*** (proporsi fitur Top-3 TreeSHAP yang benar-benar dikutip LLM dalam `shap_cited_features` atau teks `explanation`), ***MITRE Mapping Accuracy*** terhadap referensi `attack_cat`, dan ***Mitigation Rule Validity*** menggunakan validator sintaks regex untuk aturan `iptables`, `Suricata`, `rate_limit`, serta `NONE` untuk trafik `Benign`.

---

## 4. Experimental Results and Discussion

Pada bagian ini disajikan hasil eksperimen secara berurutan mengikuti alur Tahap 1 hingga Tahap 4 beserta narasi interpretatif agar seluruh temuan dapat ditelusuri dan direplikasi dengan mudah.

### 4.1 *Fast Detector* Performance and TreeSHAP *Overhead* (Stage 1)
Evaluasi lima *random seeds* pada himpunan uji `UNSW-NB15` (`82.332` aliran) menunjukkan bahwa `XGBoost` merupakan detektor cepat paling seimbang di Tahap 1 (**Table 2**; sedangkan angka latensi `CNN-RNN` dan `BERT` yang dirujuk di Bagian 1–2 berasal dari studi literatur pada dataset IoT [1]). Dengan ambang standar `0,50`, `XGBoost` mencapai **MCC `0,7643 ± 0,0019`**, **Macro-F1 `0,8708`**, **PR-AUC `0,9893`**, dan **ROC-AUC `0,9854`**, mengungguli `Random Forest` (`MCC 0,7471`) dan `MLP` (`MCC 0,6829`). Kalibrasi ambang validasi ($\tau^*_{\text{val}}$) sedikit menaikkan MCC `XGBoost` menjadi `0,7737`, tetapi belum mampu menyelesaikan masalah utama *false alarm*. Dari sisi efisiensi, inferensi penuh `82.332` aliran oleh `XGBoost` hanya memerlukan **`0,5325 detik`** (`0,0065 detik` per `1.000` aliran), sedangkan penghitungan **TreeSHAP** eksak untuk seluruh `82.332` aliran memerlukan `26,61 detik` (`0,3232 detik` per `1.000` aliran)—yang apabila dijalankan secara *on-demand* pada `15%` aliran tereskalasi hanya menambah beban sekitar **`3,99 detik`**.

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

### 4.2 *Triage Gate* Calibration and Error Localization Map (Stage 2)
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

### 4.3 *On-Demand* LLM Evaluation, *Soft-Probability Fusion*, and Prompt Ablation (RQ1 & RQ2)
Tahap 3 dan Tahap 4 mengevaluasi penalaran LLM nyata menggunakan `gemini-3.5-flash-lite` secara penuh pada **`366` aliran uji terstratifikasi** (rata-rata panjang prompt `~674–685` estimasi token atau sekitar `877–947` token aktual API per *flow*) dan membandingkannya dengan `Fast-Only (XGBoost)` serta `dry_run` (**Table 6** dan **Table 7**).

Pada evaluasi langsung `200` aliran `Ambiguous_Triage` yang seimbang (`100 Normal` dan `100 Attack`), ditemukan dinamika penting: mode *Hard Override* (`Hybrid (gemini, Hard)`) berhasil menyelamatkan **`70%`** trafik `Normal` yang sebelumnya salah diklasifikasikan oleh `XGBoost` (akurasi `Normal` melonjak dari `0,06` menjadi `0,70`), namun bersikap terlalu konservatif terhadap serangan ambigu (`recall Attack = 0,18`), sehingga akurasi seimbang pada sampel 200 aliran turun ke `0,4400` (`MCC = -0,1405`). Ketika diterapkan **Soft-Probability Fusion** ($w = 0{,}5$), akurasi pada zona ambigu meningkat menjadi **`0,5400`** (`MCC = +0,0801`, dengan keseimbangan `Normal = 0,5700` dan `Attack = 0,5100`), dan pada $w = 0{,}6$ naik lagi ke **`0,5650`** (**`MCC = +0,1377`**, tiga kali lipat skor `XGBoost` `0,0459` pada 200 sampel yang sama; selisih ini belum diuji secara statistik dan $n=200$ kecil). Sebagai pembanding, heuristik tanpa LLM (`dry_run`) mencapai MCC `0,1441` pada zona yang sama (Table 6), lebih tinggi daripada fusi $w=0{,}5$ (`0,0801`) dan sedikit di atas $w=0{,}6$ (`0,1377`).

*Table 6. Comparison on stratified benchmark flows (Ambiguous zone and cognitive metrics RQ1, RQ3, RQ4).*

| Method | Ambiguous Acc | Ambiguous MCC | JSON Parse (%) | SHAP Faithfulness | MITRE Acc | Mitigation Valid (%) | LLM Latency / Flow (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Fast-Only (XGBoost)` | 0.3329 *(full)* / 0.5100 *(200)* | 0.0459 *(200)* | — | 0.0000 | 0.0000 | 0.00 | 0.0000 |
| `Hybrid (dry_run, Hard)` | 0.5500 | 0.1441 | 100.00 | 1.0000 | 0.3907 | 100.00 | 0.0000 |
| `Hybrid (gemini, Hard)` | 0.4400 | -0.1405 | 99.45 | 0.9581 | **0.4945** | 99.18 | 3.2628 |
| **`Hybrid (gemini, Soft w=0.5)`** | **0.5400** | **+0.0801** | **99.45** | **0.9581** | **0.4945** | **99.18** | **3.2628** |
| `Hybrid (gemini, Soft w=0.6)` | **0.5650** | **+0.1377** | 99.45 | 0.9581 | 0.4945 | 99.18 | 3.2628 |

Dampak terbesar terlihat saat hasil Stage 3 diproyeksikan ke seluruh **`82.332` aliran uji** melalui 200 iterasi *bootstrap* (**Table 7**). Karena zona `Ambiguous_Triage` di himpunan uji `UNSW-NB15` didominasi oleh kasus *False Positive* `Normal`, keunggulan LLM dalam mengeliminasi alarm palsu meningkatkan **MCC** proyeksi dari `0,7635` menjadi **`0,8115`** (*Hard Override*) dan mencapai puncaknya pada **`0,8157` (95% CI: `0,7963–0,8373`)** melalui ***Soft-Probability Fusion* ($w=0{,}5$)**. Pada titik operasi terbaik ini, **Macro-F1** meningkat ke **`0,9070`**, spesifisitas `Normal` naik `12,29` poin persentase menjadi **`0,8655`**, dan *attack recall* pulih dari `0,9160` (*Hard*) kembali ke **`0,9438`**. Namun angka ini masih `0,0416` di bawah detektor cepat saja (`0,9854`): dari `45.332` aliran serangan uji, sekitar `1.900` serangan tambahan terlewat (`2.548` dibanding `662`), sementara alarm palsu turun sekitar `4.500` (`4.976` dibanding `9.524`). Jumlah ini kami hitung dari tingkat yang dilaporkan pada Table 7. Karena gerbang hanya menangkap `33` dari `662` serangan yang terlewat detektor cepat, selisih tersebut berarti sekitar `1.900` serangan yang semula terdeteksi benar berbalik menjadi *Benign* setelah eskalasi dan fusi. Tiga catatan mengiringi angka ini: (i) heuristik ensambel tanpa LLM (`Hybrid-15% dry_run`) mencapai MCC `0,7849` (95% CI `0,7702–0,8015`) yang tumpang tindih dengan interval *Soft* ($w=0{,}5$), sehingga sumbangan khusus LLM belum terpisah dengan pasti; (ii) $w$ dipilih dari `{0,5; 0,6}` setelah melihat hasil pada benchmark yang sama, dan $w=0{,}6$ memberi MCC zona ambigu lebih tinggi tetapi MCC proyeksi lebih rendah (`0,8039`); (iii) interval kepercayaan mencerminkan *bootstrap* atas `366` aliran dari satu kali jalan LLM, bukan variabilitas keluaran LLM atau pemilihan $w$. Untuk menjawab **RQ2**, arsitektur *Hybrid-15%* menghemat **`85,0%`** panggilan dan konsumsi token LLM sekaligus memangkas estimasi total waktu pemrosesan (dihitung dari latensi API terukur per aliran) dari **`268.658,47 detik`** (*Full-LLM 100%*) menjadi **`40.300,10 detik`** (`489,483 s / 1k flows` vs `3.263,111 s / 1k flows` pada *latency* API serial tanpa paralelisasi *batch*). Dalam jam, `40.300 detik` masih sekitar `11,2 jam` untuk `82.332` aliran (rata-rata `0,49 detik` per aliran), dibanding `0,674 detik` untuk detektor cepat saja. Penghematan `85%` karenanya bersifat relatif terhadap *Full-LLM* dan tidak membuat sistem berjalan *real-time* dengan API serial.

*Table 7. Full-scale bootstrap projection on 82,332 UNSW-NB15 test flows (RQ1 and RQ2 efficiency).*

| Architecture | Escalation (%) | MCC Mean | 95% CI | Macro-F1 | Normal Spec. | Attack Recall | Est. Time 82k (s) | Token Savings (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Fast-Only (XGBoost)` | 0.0 | 0.7635 | `[0.7635, 0.7635]` | 0.8707 | 0.7426 | **0.9854** | **0.674** | 100.0 |
| `Hybrid-15% (dry_run, est_0.45s)` | 15.0 | 0.7849 | `[0.7702, 0.8015]` | 0.8852 | 0.7800 | 0.9785 | 5,562.17 | 85.0 |
| `Hybrid-15% (gemini, Hard)` | 15.0 | 0.8115 | `[0.7931, 0.8320]` | 0.9057 | **0.8954** | 0.9160 | 40,300.10 | **85.0** |
| **`Hybrid-15% (gemini, Soft w=0.5)`** | **15.0** | **0.8157** | **`[0.7963, 0.8373]`** | **0.9070** | **0.8655** | **0.9438** | **40,300.10** | **85.0** |
| `Hybrid-15% (gemini, Soft w=0.6)` | 15.0 | 0.8039 | `[0.7838, 0.8251]` | 0.8988 | 0.8258 | 0.9630 | 40,300.10 | 85.0 |
| `Full-LLM-100% (gemini, measured)` | 100.0 | — | — | — | — | — | 268,658.47 | 0.0 |

**Temuan Ablasi Prompt (*RAG Over-Anchoring*):** Untuk menguji apakah contoh terdekat dari data latih dapat meningkatkan deteksi serangan ambigu tanpa mengorbankan spesifisitas `Normal`, kami menjalankan tiga uji ablasi tambahan pada subset aliran sebelum mengenai batas kuota harian/TPM *Free Tier*: (1) `gemini_rag_fs` dengan penyuntikan 2 tetangga `Normal` + 3 tetangga `Attack` KNN dari set latih (`119` aliran selesai), (2) `gemini35_cal` menggunakan `gemini-3.5-flash` dengan aturan tanda tangan domain (`20` aliran), dan (3) `gemma4_cal` menggunakan model *open-weights* `gemma-4-26b-a4b-it` (`9` aliran, terkena *throttling* ~`37 s/flow`). Hasil pada **Table 8** menyingkap pola yang menarik: audit himpunan validasi memperlihatkan bahwa pada pita probabilitas `[0.45, 0.90]` (`n = 1.833`), aliran `Normal` dan `Attack` memiliki nilai median nyaris identik (`sttl=254`, `dttl=252`, `tcp/FIN`, `ct_state_ttl=1`, `sbytes 800 vs 808`). Akibatnya, penyuntikan jarak Euclidean KNN pada `gemini_rag_fs` justru memicu ***RAG over-anchoring***—LLM terpaku pada jarak tetangga terdekat ke klaster `Fuzzers`/`Analysis` sehingga menaikkan akurasi serangan ambigu (`0,3158` $\to$ `0,5263`) tetapi **meruntuhkan penyelamatan `Normal` dari `0,7000` menjadi `0,1200`**. Pola penurunan penyelamatan `Normal` yang serupa terjadi pula pada `gemini35_cal` (`0,7368` $\to$ `0,2632`) dan `gemma4_cal` (`0,6667` $\to$ `0,4444`). Hasil ini mengindikasikan bahwa pada wilayah tumpang-tindih statistik, *zero-shot prompt* lebih baik mempertahankan penyelamatan `Normal` daripada *prompt* yang memberi banyak aturan atau jarak *nearest-neighbor* serangan. Efek *Soft-Probability Fusion* pada varian-varian ablasi ini tidak diuji. Karena subsetnya kecil (`n = 119`, `20`, dan `9`, terhenti oleh kuota API) dan mekanisme *over-anchoring* belum diuji secara kausal, temuan ini bersifat eksploratif.

*Table 8. Diagnostic prompt ablation on overlapping ambiguous subsets before Free-Tier API quota limits.*

| Prompt Variant (Subset Size) | Overlap Subset Evaluated | Zero-Shot Normal Acc | Variant Normal Acc | Zero-Shot Attack Acc | Variant Attack Acc | Observed Behavior |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `gemini_rag_fs` (KNN Train Bank) | `n=119` (`100 Normal, 19 Attack`) | **0.7000** | 0.1200 | 0.3158 | **0.5263** | Euclidean KNN overlap causes attack over-anchoring |
| `gemini35_cal` (`gemini-3.5-flash`) | `n=20` (`19 Normal, 1 Attack`) | **0.7368** | 0.2632 | 0.0000 | 1.0000 | Domain attack signatures induce attack bias |
| `gemma4_cal` (`gemma-4-26b-a4b-it`) | `n=9` (`9 Normal`) | **0.6667** | 0.4444 | — | — | Moderate FP rescue; heavy API throttling |

---

### 4.4 Cognitive Evaluation: *SHAP Faithfulness*, MITRE ATT&CK Mapping, and Mitigation Validity (RQ3 & RQ4)
Untuk menjawab **RQ3** dan **RQ4**, seluruh `366` keluaran LLM pada **Table 9** dan **Figure 4** dievaluasi berdasarkan rincian kategori aslinya (`true_attack_cat`). Beberapa capaian dan temuan utama meliputi:
1. **Kesetiaan Penjelasan (*SHAP Faithfulness*):** Pada hampir seluruh kategori, `gemini` mencapai skor *SHAP Faithfulness* sangat tinggi berkisar antara **`0,8947`** (`Generic`) hingga **`1,0000`** (`Worms`), dengan rerata keseluruhan **`0,9581`** (dan **`0,9815`** pada zona `Confident_Attack`). Artinya, rata-rata lebih dari `95%` fitur pendorong Top-3 TreeSHAP benar-benar dikutip dan dijelaskan secara konsisten dalam narasi LLM, bukan hasil karangan bebas. Metrik ini mengukur pengutipan fitur yang telah disediakan di *prompt*, sehingga ia tidak membuktikan bahwa LLM bernalar dari fitur tersebut; templat non-LLM `dry_run` bahkan mencapai `1,0000` (Table 6).
2. **Validitas Aturan Mitigasi:** Pada seluruh `366` aliran, tingkat validitas aturan mitigasi mencapai **`99,18%`** (`100,00%` pada delapan dari sepuluh kategori, `96,15%` pada `DoS`, dan `89,47%` pada `Generic` karena 2 kegagalan parsing JSON di `Confident_Attack`). Validitas ini hanya diperiksa dengan *regex* sintaks dan tidak diuji pada *firewall* atau IDS nyata. Sebagian contoh pada Table 10 memakai target `ACCEPT` bersama modul `limit`; efek mitigasinya bergantung pada aturan lanjutan dan kebijakan bawaan, sehingga perlu diverifikasi sebelum dipasang.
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

### 4.5 Qualitative SOC Operational Case Studies
Untuk menunjukkan nilai praktis keluaran Tahap 3 bagi analis SOC, **Table 10** menyajikan tiga kasus ilustratif hasil triase operasional (contoh kualitatif, bukan ukuran kinerja):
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

## 5. Discussion, Limitations, and Threats to Validity

1. **Batas Pemisahan Informasi pada Zona Tumpang-Tindih:** Sebagaimana terbukti pada audit himpunan validasi `UNSW-NB15`, aliran `Normal` dan `Attack` di zona `Ambiguous_Triage` memiliki fitur statistik tingkat *single-flow* yang hampir tidak terpisahkan. Keterbatasan ini memengaruhi akurasi pemetaan MITRE ATT&CK kategori yang mirip secara paket searah (`Backdoor` vs. `DoS`) serta menjadi penyebab terjadinya *RAG over-anchoring*. Pemakaian konteks *multi-flow* atau korelasi jendela waktu (*time-window context*) berpotensi memperbaiki pemetaan kategori halus tersebut.
2. **Evaluasi Skala Penuh via *Stratified Bootstrap*:** Karena keterbatasan kuota harian API komersial, pemanggilan LLM langsung dilakukan pada `366` aliran benchmark terstratifikasi, kemudian diekstrapolasikan ke `82.332` aliran uji menggunakan *stratified binomial bootstrap* `200` iterasi dengan pelaporan interval kepercayaan `95% CI`. Interval ini mencerminkan pengambilan sampel ulang atas `366` aliran dari satu kali jalan LLM; ia tidak mencakup variabilitas keluaran LLM, pemilihan $w$, maupun pergantian *seed* detektor.
3. **Latensi API Serial vs. *Local SLM Batching*:** Total estimasi waktu `40.300,10 detik` pada skenario `Hybrid-15%` mencerminkan panggilan API serial (`3,2628 s/flow`) melalui jaringan publik. Pada implementasi produksi menggunakan *Small Language Model* (SLM) lokal terkuantisasi (`Qwen2.5-7B` atau `Gemma-4`) dengan *batching* vLLM pada GPU, latensi per aliran berpotensi turun ke kisaran sub-detik sembari tetap mempertahankan penghematan beban komputasi `85%` terhadap *Full-LLM*.
4. **Cakupan Dataset dan Pembanding Model:** Eksperimen lengkap saat ini divalidasi pada `UNSW-NB15` dengan satu model LLM penuh (`gemini-3.5-flash-lite`) dan satu model *heuristic baseline*. Validasi lintas dataset (`CSE-CIC-IDS2018` atau `CICIoT2023`) serta eksekusi penuh model *open-weights* di klaster GPU menjadi agenda lanjutan yang penting sebelum klaim generalisasi penuh antar-topologi jaringan.
5. **Pertukaran alarm palsu dan serangan terlewat:** Fusi menurunkan alarm palsu sekitar `4.500` tetapi menambah serangan terlewat sekitar `1.900` (Bagian 4.3). Pertukaran ini lebih mahal bagi SOC yang memprioritaskan *recall*, sehingga pemilihan $w$ dan anggaran eskalasi perlu mengikuti biaya kesalahan operasional. Heuristik ensambel tanpa LLM mencapai MCC proyeksi `0,7849`, tumpang tindih dengan interval fusi Gemini, sehingga sumbangan khusus LLM belum terpisah dengan pasti; pembanding non-LLM pada anggaran eskalasi yang sama (misalnya ambang terkalibrasi validasi, MCC `0,7737` pada Table 2) perlu disertakan pada studi lanjutan.
6. **Gerbang, pembagian data, dan aturan mitigasi:** `Gate_C_UncDisagree` terutama menyaring alarm palsu (`86,17%` FP lawan `4,98%` FN), dan komposisi kesalahan pada dataset lain dapat berbeda. Peran berkas latih dan uji `UNSW-NB15` di sini kebalikan dari rilis dataset (Bagian 3.1). Validitas aturan mitigasi dinilai dari sintaks; efek operasionalnya pada trafik nyata belum diuji.

---

## 6. Conclusion

Penelitian ini merancang dan mengevaluasi **Hybrid Cognitive NIDS**, kerangka deteksi intrusi dua lapis yang memadukan `XGBoost`, ***Triage Gate*** (`Gate_C_UncDisagree`), ***On-Demand TreeSHAP***, RAG **MITRE ATT&CK**, LLM, dan ***Soft-Probability Fusion***. Pada `UNSW-NB15`, eskalasi selektif `15%` menangkap `80,89%` kesalahan detektor cepat (terutama alarm palsu: `86,17%` FP lawan `4,98%` FN) dan mengurangi panggilan serta konsumsi token LLM sebesar `85,0%`. Dari proyeksi *bootstrap* atas `366` aliran (satu kali jalan LLM), fusi lunak ($w=0{,}5$) menaikkan MCC dari `0,7635` menjadi `0,8157` dan spesifisitas `Normal` dari `0,7426` menjadi `0,8655`, tetapi menurunkan *attack recall* dari `0,9854` menjadi `0,9438`, setara dengan sekitar `1.900` serangan tambahan yang terlewat. Heuristik ensambel tanpa LLM mencapai MCC `0,7849` dengan interval yang tumpang tindih, sehingga sumbangan khusus LLM belum terpisah dengan pasti. Pada kualitas keluaran kognitif, JSON valid `99,45%`, pengutipan fitur SHAP `0,9581`, akurasi MITRE `0,3142` pada kelas serangan (di bawah heuristik `0,3717`), dan sintaks aturan mitigasi valid `99,18%`; efektivitas operasional aturan belum diuji. Estimasi waktu pemrosesan `40.300 detik` (sekitar `0,49 detik` per aliran dengan API serial) menunjukkan bahwa penghematan `85%` relatif terhadap *Full-LLM* belum cukup untuk operasi *real-time* tanpa model lokal atau paralelisasi. Seluruh hasil berasal dari satu dataset. Pekerjaan selanjutnya mencakup evaluasi lintas dataset (`CSE-CIC-IDS2018`), pembanding non-LLM pada anggaran eskalasi yang sama, ablasi per komponen, SLM *open-weights* pada GPU, pengujian aturan mitigasi di lingkungan uji, dan konteks *multi-flow* untuk memperbaiki pemetaan MITRE ATT&CK pada kelas serangan langka.

---

## References

1. Elouardi, S., Motii, A., Jouhari, M., Hassane Amadou, A. N., & Hedabou, M. (2024). A Survey on Hybrid-CNN and LLMs for Intrusion Detection Systems: Recent IoT Datasets. *IEEE Access*, 12, 180009–180033.
2. Ahmad, R., Alsmadi, I., Alhamdani, W., & Tawalbeh, L. (2022). A deep learning ensemble approach to detecting unknown network attacks. *Journal of Information Security and Applications*, 67, Article 103196.
3. Jouhari, M., & Guizani, M. (2024). Lightweight CNN-BiLSTM based intrusion detection systems for resource-constrained IoT devices. *Proceedings of the International Wireless Communications and Mobile Computing Conference (IWCMC)*, pp. 1558–1563.
4. Ali, T., & Kostakos, P. (2023). HuntGPT: Integrating machine learning-based anomaly detection and explainable AI with large language models (LLMs). *arXiv preprint arXiv:2309.16021*.
5. Daniel, N., Kaiser, F. K., Dzega, A., Elyashar, A., & Puzis, R. (2023). Labeling NIDS rules with MITRE ATT&CK techniques using ChatGPT. *European Symposium on Research in Computer Security (ESORICS)*, Springer, pp. 76–91.
6. Houssel, P. R., Singh, P., Layeghy, S., & Portmann, M. (2024). Towards explainable network intrusion detection using large language models. *arXiv preprint arXiv:2408.04342*.
7. Jüttner, V., Grimmer, M., & Buchmann, E. (2023). ChatIDS: Explainable cybersecurity using generative AI. *arXiv preprint arXiv:2306.14504*.
8. Devlin, J., Chang, M. W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. *Proceedings of NAACL-HLT*, pp. 4171–4186.
9. Khediri, A., Slimi, H., Yahiaoui, A., Derdour, M., Bendjenna, H., & Ghenai, C. E. (2024). Enhancing machine learning model interpretability in intrusion detection systems through SHAP explanations and LLM-generated descriptions. *Proceedings of PAIS*, IEEE, pp. 1–6.
10. Li, Y., Xiang, Z., Bastian, N. D., Song, D., & Li, B. (2024). IDS-Agent: An LLM agent for explainable intrusion detection in IoT networks. *Proceedings of the NeurIPS 2024 Workshop on Open-World Agents*, pp. 1–14.
11. Ziems, N., Liu, G., Flanagan, J., & Jiang, M. (2023). Explaining tree model decisions in natural language for network intrusion detection. *arXiv preprint arXiv:2310.19658*.
12. Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp. 785–794.
13. Alsaedi, A., Moustafa, N., Tari, Z., Mahmood, A. N., & Anwar, A. (2020). TON_IoT telemetry dataset: A new generation dataset of IoT and IIoT for data-driven intrusion detection systems. *IEEE Access*, 8, 165130–165150.
14. Al-Hawawreh, M., Sitnikova, E., & Aboutorab, N. (2022). X-IIoTID: A connectivity-agnostic and device-agnostic intrusion data set for industrial Internet of Things. *IEEE Internet of Things Journal*, 9(5), 3962–3977.
15. Neto, E. C. P., Dadkhah, S., Ferreira, R., Zohourian, A., Lu, R., & Ghorbani, A. A. (2023). CICIoT2023: A real-time dataset and benchmark for large-scale attacks in IoT environment. *Sensors*, 23(13), Article 5941.
16. Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, L., & Polosukhin, I. (2017). Attention is all you need. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, 5998–6008.
17. Manocchio, L. D., Layeghy, S., Lo, W. W., Kulatilleke, G. K., Sarhan, M., & Portmann, M. (2024). FlowTransformer: A transformer framework for flow-based network intrusion detection systems. *Expert Systems with Applications*, 241, Article 122564.
18. Hassanin, M., Keshk, M., Salim, S., Alsubaie, M., & Sharma, D. (2025). PLLM-CS: Pre-trained large language model (LLM) for cyber threat detection in satellite networks. *Ad Hoc Networks*, 166, Article 103645.
19. Guastalla, M., Li, Y., Hekmati, A., & Krishnamachari, B. (2024). Application of large language models to DDoS attack detection. In *Security and Privacy in Cyber-Physical Systems and Smart Vehicles*, Springer, pp. 83–99.
20. Qu, J., Ma, X., & Li, J. (2024). TrafficGPT: Breaking the token barrier for efficient long traffic analysis and generation. *arXiv preprint arXiv:2403.05822*.
21. Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, 4765–4774.
22. Moustafa, N., & Slay, J. (2015). UNSW-NB15: A comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set). *Military Communications and Information Systems Conference (MilCIS)*, IEEE, pp. 1–6.
