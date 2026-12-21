# Mengukur Dampak Konsultasi LLM Selektif terhadap Deteksi Intrusi Jaringan dengan Biaya Kesalahan Asimetris

**Judul bahasa Inggris**

Quantifying the Impact of Selective LLM Consultation on Network Intrusion Detection under Asymmetric Error Costs

## Abstrak

Model bahasa besar (*large language models*, LLM) dapat membantu memeriksa prediksi detektor intrusi jaringan. Namun, belum jelas kapan konsultasi LLM menurunkan biaya kesalahan deteksi, terutama jika biaya alarm palsu (*false positive*, FP) berbeda dari biaya serangan yang terlewat (*false negative*, FN).

Penelitian ini mengukur dampak konsultasi LLM selektif terhadap biaya kesalahan deteksi intrusi jaringan. Kami menggunakan triase berbasis risiko untuk memilih 500 aliran dari masing-masing dataset UNSW-NB15 dan CSE-CIC-IDS2018 setelah deduplikasi dan pengecualian kasus uji pendahuluan. Kami menguji Qwen2.5-3B-Instruct dalam tiga konfigurasi dengan tiga pengulangan per aliran, menghasilkan 9.000 respons valid. Evaluasi mencakup penggunaan penjelasan fitur TreeSHAP, kandidat teknik MITRE ATT&CK, dan fusi keputusan. Kami membandingkan metode dengan dan tanpa LLM secara berpasangan pada aliran yang sama untuk beberapa rasio biaya kesalahan.

Pada rasio biaya FN terhadap FP sebesar 5:1, konsultasi LLM dengan TreeSHAP dan kandidat teknik MITRE ATT&CK meningkatkan biaya rata-rata sebesar 77,3 unit pada UNSW-NB15 (interval kepercayaan 95% untuk selisih biaya, 26,3 hingga 130,7) dan menurunkannya sebesar 256,0 unit pada CSE-CIC-IDS2018 (−333,7 hingga −181,3) dibandingkan dengan XGBoost standar. Pada CSE-CIC-IDS2018, XGBoost dengan ambang keputusan yang ditentukan pada data validasi menghasilkan biaya lebih rendah, yaitu 298 unit dibandingkan dengan 699 unit untuk konfigurasi LLM tersebut. Pada UNSW-NB15, XGBoost standar menghasilkan biaya terendah sebesar 281 unit.

Pada 1.000 aliran terpilih ini, manfaat konsultasi LLM bergantung pada distribusi kesalahan, rasio biaya, dan ambang keputusan model pembanding. Sebelum mengalokasikan kapasitas pemeriksaan untuk konsultasi LLM, pengelola sistem perlu membandingkan manfaatnya dengan penyesuaian ambang detektor serta menimbang pengurangan serangan yang terlewat terhadap tambahan alarm palsu.

**Keywords** — Network Intrusion Detection, Large Language Models, Selective Consultation, Asymmetric Error Costs, Risk-Based Triage, Decision Fusion, Explainable AI.

## 1. Pendahuluan

Sebuah sistem deteksi intrusi dapat mengurangi beban analis dengan memeriksa ulang alarm yang meragukan. Namun, jika pemeriksaan itu terutama diarahkan pada aliran yang sudah dinyatakan berbahaya, banyak serangan yang semula dianggap normal tidak pernah mendapat kesempatan untuk dikoreksi. Dalam keadaan tersebut, proporsi kesalahan yang masuk gerbang dapat terlihat tinggi meskipun gerbang melewatkan hampir seluruh FN.

Klasifikator cepat dan model bahasa memiliki peran berbeda [1–7]. Klasifikator menyaring aliran, sedangkan model bahasa dapat menafsirkan telemetri, atribusi fitur dan konteks ancaman. Pertanyaan praktisnya adalah apakah tambahan informasi dan biaya inferensi itu menghasilkan keputusan yang lebih baik dibanding aturan numerik dengan masukan setara.

- **RQ1.** Pada kasus yang sama, berapa perubahan MCC ketika keputusan heuristik diganti oleh LLM atau fusi skor?
- **RQ2.** Bagaimana kuota eskalasi dan biaya relatif FN terhadap FP mengubah jenis kesalahan yang terjangkau dan biaya akhir?
- **RQ3.** Seberapa lengkap nama fitur penting dikutip dan seberapa sesuai taktik serta teknik yang diberikan dengan acuan kategori?
- **RQ4.** Bagian mana dari rekomendasi mitigasi yang dapat diperiksa secara otomatis, dan klaim apa yang masih memerlukan pengujian independen?

Studi empiris ini menyelidiki lima pertanyaan terkait.

1. **Lokalisasi kesalahan.** Berapa proporsi FP dan FN yang dapat dijangkau dengan kuota eskalasi tetap?
2. **Triase berbasis risiko.** Bagaimana Gate D dibandingkan dengan ambang sensitif biaya pada seluruh trafik?
3. **Kontribusi komponen.** Bagaimana keputusan berubah ketika LLM menerima fitur, atribusi SHAP, lalu kandidat ATT&CK, dan ketika skor difusikan?
4. **Biaya dan performa.** Kapan kenaikan MCC disertai kenaikan biaya kesalahan?
5. **Kualitas bukti.** Apakah fitur, nilai dan arah atribusi yang dikutip sesuai dengan masukan, dan kapan pemetaan teknik sebaiknya ditahan?

## 2. Related Work

Tinjauan ini mengikuti alur argumen makalah: (i) NIDS berbasis ML/DL cepat, tetapi sulit dijelaskan dan rentan terhadap alarm palsu; (ii) LLM dan *Transformer* memberi kemampuan kognitif, tetapi mahal; dan (iii) penggabungan XAI, LLM, dan MITRE ATT&CK yang ada belum menyeleksi aliran secara terkalibrasi maupun mengukur kualitas keluarannya secara kuantitatif.

### 2.1 ML/DL-Based Intrusion Detection and the *Alert Fatigue* Dilemma
Pendekatan *machine learning* berbasis pohon keputusan (*gradient boosting* seperti `XGBoost` dan `Random Forest`) serta jaringan saraf (`MLP`, `CNN-LSTM`) telah lama menjadi tulang punggung NIDS karena efisiensi komputasinya [2, 3, 12]. Pada percobaan kami, `XGBoost` memeriksa `82.332` aliran dalam `0,5325 detik`, sekitar `155 ribu` aliran per detik (Table 2). Pada dataset IoT seperti `TON_IoT` [13] dan `X-IIoTID` [14], model `CNN-RNN` dan `CNN-LSTM` dilaporkan mencapai akurasi `99,09%–99,99%` [1]; tantangan ketidakseimbangan kelas yang ekstrem tampak pada `CICIoT2023` [15]. Akurasi setinggi itu tidak menjamin kinerja pada kondisi operasional. Ketika distribusi kelas timpang atau data operasional bergeser dari data latih, model sering menaikkan *False Positive* pada kelas `Normal` atau gagal mendeteksi serangan minoritas (`Analysis`, `Fuzzers`, `Shellcode`, `Worms`). Pada percobaan kami, `93,5%` kesalahan `XGBoost` di `UNSW-NB15` berupa alarm palsu (Bagian 4.1). Analis SOC juga sulit memvalidasi peringatan dari model kotak hitam tanpa konteks fitur penyebabnya.

### 2.2 Leveraging LLMs and *Transformers* for Cognitive NIDS
Arsitektur *Transformer* [16] mendorong lahirnya *Cognitive NIDS* yang memanfaatkan pemahaman konteks model bahasa. Beberapa studi awal memakai *encoder* seperti `BERT` [8] untuk klasifikasi paket dan aliran, misalnya *FlowTransformer* [17] dan *PLLM-CS* [18], sedangkan LLM generatif dipakai untuk deteksi DDoS [19] dan pemrosesan trafik berdurasi panjang (*TrafficGPT* [20]). Keunggulan semantik LLM dilaporkan membantu mengenali pola serangan langka yang kerap terlewat oleh model rekuren tradisional [1]. Hambatannya adalah biaya: studi komparatif melaporkan waktu pengujian `BERT` sebesar `166,25 detik` pada `TON_IoT` dan `688,68 detik` pada `X-IIoTID` [1], sehingga memeriksa setiap aliran pada lingkungan *real-time* atau *edge gateway* tidak praktis. Pada percobaan kami, satu panggilan LLM komersial melalui API serial rata-rata membutuhkan `3,26 detik` per aliran (Bagian 4.3). Hal ini memotivasi pemakaian LLM secara selektif, bukan untuk setiap aliran.

### 2.3 Integrating XAI, MITRE ATT&CK, and Mitigation Rule Generation
Upaya menjembatani keterjelasan keputusan NIDS dimulai dengan menggabungkan *Explainable AI* (khususnya nilai Shapley atau SHAP [21]) dan LLM generatif. *ChatIDS* [7] dan *HuntGPT* [4] memelopori antarmuka percakapan berbasis GPT yang menerjemahkan peringatan ML menjadi penjelasan bagi analis, dan Houssel dkk. [6] mengeksplorasi penjelasan NIDS berbasis LLM. Khediri dkk. [9] dan Ziems dkk. [11] memasukkan skor SHAP atau keputusan model berbasis pohon ke dalam *prompt* LLM untuk menghasilkan narasi bahasa alami, sedangkan *IDS-Agent* [10] memakai agen LLM untuk penalaran intrusi IoT. Di sisi standardisasi respons insiden, Daniel dkk. [5] menunjukkan potensi pemetaan aturan NIDS ke taksonomi **MITRE ATT&CK**.


### 2.4 Klasifikasi selektif, inferensi bertingkat dan biaya keputusan

SelectiveNet [24] mempelajari prediksi dan penolakan secara bersama. FrugalGPT [25] menguji pemilihan rangkaian model berdasarkan biaya dan kualitas. Pada NIDS, meneruskan kasus ke tingkat kedua tetap menghasilkan risiko jika pemeriksa kedua mengganti prediksi yang sudah benar. Karena itu, cakupan kesalahan awal harus dibedakan dari perubahan jumlah FP dan FN sesudah fusi. Kalibrasi kepercayaan [26] dan pembelajaran sensitif biaya [27] memberi dasar untuk memeriksa perbedaan ini.

### 2.5 Penjelasan, pencarian pengetahuan dan rekomendasi respons

Atribusi TreeSHAP [21,28] dapat disertakan bersama konteks hasil pencarian [29]. Ketepatan menyebutkan fitur, dukungan terhadap klaim dalam narasi dan kesesuaian kategori dengan MITRE ATT&CK [30] merupakan tiga penilaian terpisah. Studi peringatan SOC [31] dan pedoman respons insiden [32] juga menunjukkan perlunya membedakan peringatan, kejadian dan dampak respons. Pemeriksaan keluaran berbentuk teks hanya memberi bukti tentang struktur rekomendasi.

**Tabel S1. Perbandingan ruang lingkup metode terpilih.** Tanda — berarti prosedur yang setara belum terkonfirmasi dari sumber yang diperiksa. Pencarian pengetahuan pada IDS-Agent tidak disamakan dengan pencarian teknik ATT&CK pada studi ini.

| Studi | Seleksi inferensi | SHAP | Pencarian pengetahuan | Fusi keputusan | Biaya | Validasi mitigasi |
|---|---|---|---|---|---|---|
| [HuntGPT](https://arxiv.org/abs/2309.16021) [4] | — | SHAP dan LIME | — | — | — | — |
| [ChatIDS](https://arxiv.org/abs/2306.14504) [7] | Penjelasan peringatan | — | — | — | — | — |
| [IDS-Agent](https://openreview.net/forum?id=iiK0pRyLkw) [10] | — | — | Modul pengambilan pengetahuan | — | — | — |
| FrugalGPT [25] | Kaskade LLM | — | — | Pemilihan model | Inferensi | Di luar tugas |
| Studi ini | Kuota per batch | Fitur teratas | Kata kunci ATT&CK | Penggantian dan bobot skor | FP, FN dan latensi | Format rekomendasi saja |

Studi terdahulu tentang kualitas data, generalisasi dan waktu kedatangan label [33–35] memotivasi audit terpisah atas pembagian dan komposisi data. Kebaruan yang diuji adalah hubungan antara pemilihan aliran, koreksi yang benar-benar dihasilkan dan rasio biaya yang mengubah pilihan metode. Komponen seleksi dan kaskade sendiri sudah dikenal. Perbandingan ini merupakan tinjauan terarah.

## 3. Research Methodology

Untuk menjamin keterulangan eksperimen (*reproducibility*), seluruh alur penelitian dibangun secara modular dalam empat tahap eksekusi berurutan (*Tahap 1* hingga *Tahap 4* pada paket reproduksibilitas kode). Gambar 1 mengilustrasikan arsitektur dua lapis **Hybrid Cognitive NIDS** yang diusulkan, yang dijalankan melalui keempat tahap tersebut: Tahap 1 (detektor cepat dan TreeSHAP), Tahap 2 (*Triage Gate*), Tahap 3 (*Flow-to-Text*, RAG, dan LLM), dan Tahap 4 (fusi probabilitas).

```mermaid
flowchart LR
    A["Network Flow Telemetry"] --> B["Stage 1: Fast Detector (XGBoost)"]

    B --> C{"Gate C, kuota 15%"}
    C -->|"Di luar kuota"| D["Pertahankan prediksi XGBoost"]
    C -->|"Terpilih"| E["TreeSHAP dan kandidat ATT&CK"]
    E --> F["LLM dan pemeriksaan format"]
    F --> G["Keputusan langsung atau fusi skor"]
    G --> H["Prediksi dan rekomendasi untuk tinjauan"]
    A --> I["Panel U dan K setelah deduplikasi"]
    I --> J["XGB, RF dan stacking"]
    J --> K["Ambang biaya tanpa triase"]
    J --> L{"C2, U0 atau D, kuota 15%"}
    L -->|"Tidak dipilih"| D
    L -->|"Terpilih"| M["Stacking dengan ambang biaya"]
    L -->|"Subsampel D, rasio 5"| N["Qwen lokal B4 hingga B6 dan fusi B7"]
```

*Gambar 1. Gate C pada panel awal dan evaluasi terpisah pada panel deduplikasi. Cabang Qwen mengevaluasi subsampel Gate D.*

### 3.1 Dataset and Data Splitting Scheme

Eksperimen awal memakai 42 prediktor UNSW-NB15 [22] setelah ID dan label dikeluarkan. Berkas lokal bernama *testing-set* memiliki 175.341 baris dan dipakai untuk pelatihan serta validasi. Berkas *training-set* memiliki 82.332 baris dan dipakai untuk uji. Ukuran tersebut mengikuti deskripsi UNSW [23] tetapi nama berkas pada salinan lokal berlawanan. Kesamaan jumlah baris tidak membuktikan identitas setiap baris dengan rilis asli. Bagian 4.6 mengaudit kedua orientasi serta panel CIC2018. Tabel 1–9 merujuk pada eksperimen awal sebelum audit duplikasi.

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


Untuk evaluasi awal, atribusi dihitung pada seluruh panel uji agar kasus dapat ditelusuri. Dalam rancangan selektif, hanya lima fitur dengan nilai absolut SHAP terbesar untuk aliran yang terpilih yang perlu dimasukkan ke prompt. Pengurangan waktu komputasi secara proporsional terhadap kuota merupakan asumsi proyeksi.

### 3.3 Stage 2: *Triage Gate* Calibration
Tahap 2 memodelkan mekanisme pemilihan aliran yang akan dieskalasi ke LLM **tanpa pernah mengakses label uji** (*zero test-label peeking*). Tiga fungsi skor prioritas $u(x)$ dibandingkan pada anggaran eskalasi $r \in \{5\%, 10\%, 15\%, 20\%, 25\%\}$:

1. **Gate A (`Gate_A_Sym05`, Pita Simetris 0,50):** $u_A(x) = 1 - 2|p_{\text{xgb}}(x) - 0{,}50|$.
2. **Gate B (`Gate_B_ValCal`, Pita Terkalibrasi Validasi):** $u_B(x) = 1 - |p_{\text{xgb}}(x) - \tau^*_{\text{val}}|$, di mana $\tau^*_{\text{val}}$ adalah ambang batas pemaksimal MCC pada himpunan validasi (`0,5300` pada *seed* 42).
3. **Gate C (`Gate_C_UncDisagree`, Usulan Ketidakpastian Asimetris + Ketidaksepakatan Ansambel):**
   $$u_C(x) = \left(1 - |p_{\text{xgb}}(x) - 0{,}70|\right) + 0{,}5 \cdot \sigma\big(p_{\text{xgb}}(x),\, p_{\text{rf}}(x),\, p_{\text{mlp}}(x)\big)$$

Pusat 0,70 adalah pilihan heuristik untuk meninjau alarm berkeyakinan menengah hingga tinggi. Skor Gate C diurutkan menggunakan kuantil batch ke-85 pada seed 42. Batas ini bergantung pada distribusi skor batch, sehingga belum merupakan ambang tetap untuk penggunaan streaming. Pemilihan konfigurasi bersifat eksploratif.

Untuk evaluasi Tahap 3 yang terkendali biayanya, dibentuk himpunan benchmark terstratifikasi sebanyak **`366` aliran uji** yang terdiri dari: `200` aliran `Ambiguous_Triage` (`100 Normal` + `100 Attack` termasuk kategori minoritas `Analysis`, `Fuzzers`, `Exploits`, `Shellcode`, `Backdoor`), `126` aliran `Confident_Attack` (`14` sampel per kategori di seluruh 9 jenis serangan untuk menguji pemetaan **MITRE ATT&CK** dan validitas mitigasi), serta `40` aliran kontrol `Confident_Normal`.

### 3.4 Stages 3 & 4: *Flow-to-Text*, MITRE ATT&CK RAG, and *Soft-Probability Fusion*
Pada Tahap 3, setiap aliran uji diubah menjadi teks terstruktur (*Flow-to-Text*) berisi sinyal probabilitas Tahap 1, ringkasan telemetri aliran, **Top-5 fitur TreeSHAP**, serta **3 kandidat teknik MITRE ATT&CK teratas** yang diambil oleh *retriever* RAG ringan berdasarkan pencocokan fitur terobservasi (`proto`, `service`, `state`, `sttl`, `dttl`, `rate`, `dpkts`, `sbytes`, dan fitur SHAP). Untuk menjaga prinsip *anti-leakage*, **label `label` maupun `attack_cat` asli tidak pernah dimasukkan ke dalam *prompt***.

LLM diinstruksikan mengembalikan objek JSON ketat berisi `verdict` (`Attack`/`Benign`), `confidence` $\in [0,1]$, `predicted_category`, `mitre_tactic_id`, `mitre_technique_id`, `shap_cited_features`, `explanation`, `mitigation_type`, dan `mitigation_rule`. Penelitian ini menjalankan dua evaluasi benchmark penuh pada seluruh `366` aliran serta tiga eksperimen ablasi diagnostik:
- **`dry_run` (Penuh, `366` aliran):** baseline heuristik deterministik non-LLM ($p_{\text{ens}} = 0{,}5 p_{\text{xgb}} + 0{,}3 p_{\text{rf}} + 0{,}2 p_{\text{mlp}} \ge 0{,}58$).
- **`gemini` (*Zero-Shot*, Penuh, `366` aliran):** `gemini-3.5-flash-lite` sebagai model penalaran kognitif utama.
- **Tiga Varian Ablasi Diagnostik (`gemini_rag_fs`, `gemini35_cal`, `gemma4_cal`):** diuji pada subset sebelum kuota API habis guna menguji dampak penyuntikan contoh KNN *train-set*  dan aturan domain eksplisit.

Selanjutnya, pada Tahap 4, kami membandingkan mode ***Hard Override*** (menggunakan `verdict` LLM secara langsung untuk aliran yang dieskalasi) melawan ***Soft-Probability Fusion***:
$$p_{\text{hyb}}(x) = w \cdot p_{\text{xgb}}(x) + (1 - w) \cdot p_{\text{llm}}(x), \quad p_{\text{llm}}(x) = \begin{cases} c_{\text{llm}}(x), & \text{jika } \text{verdict}=\text{Attack} \\ 1 - c_{\text{llm}}(x), & \text{jika } \text{verdict}=\text{Benign} \end{cases}$$

Bobot XGBoost yang dibahas adalah 0,5 dan 0,6 dengan ambang 0,5. Untuk keluaran Attack digunakan nilai confidence sebagai skor LLM, sedangkan untuk Benign digunakan satu dikurangi confidence. Skor tersebut belum dikalibrasi. Evaluasi langsung menggunakan pasangan ID. Proyeksi kategori dan analisis sensitivitas mengikuti Bagian 4.3. Pengembangan Gate D pada Bagian 4.7 merupakan eksperimen terpisah tanpa LLM.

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

![Per-category recall comparison and top-12 global TreeSHAP feature importance on UNSW-NB15](figure11/l11_01_diagnostics.png)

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

![Error capture rate and projected MCC trade-off curves across Triage Gate strategies](figure11/l11_02_triage_tradeoff.png)

*Figure 3. Trade-off curves of error capture rate and projected MCC versus LLM escalation budget.*

Kolom MCC 85% dan oracle pada Tabel 5 adalah simulasi berdasarkan asumsi kualitas pemeriksa. Keduanya tidak berasal dari inferensi Gemini untuk seluruh kuota.

### 4.3 Keputusan berpasangan pada UNSW-NB15

Dari 366 aliran yang dijadwalkan, 200 berasal dari Gate C, 126 dari kontrol serangan berkeyakinan tinggi dan 40 dari kontrol normal. Dua respons pada kontrol serangan tidak tersedia sebagai JSON valid. Seluruh 200 kasus gerbang dapat dipasangkan melalui ID antara keluaran Gemini dan heuristik. Analisis keputusan berikut menggunakan 200 ID tersebut. Kontrol di luar gerbang tidak dipakai untuk memperbanyak sampel keputusan.

**Tabel 6. Pengamatan langsung pada 100 aliran normal dan 100 serangan yang masuk Gate C.** Selisih dihitung terhadap heuristik. IK adalah interval persentil 95% dari 5.000 pengambilan ulang berpasangan dalam kategori, seed 2026.

| Metode | Akurasi | MCC | FP | FN | Δ MCC | IK 95% |
|---|---:|---:|---:|---:|---:|---|
| XGBoost | 0,510 | 0,0459 | 94 | 4 | −0,0982 | [−0,2370, 0,0438] |
| Heuristik | 0,550 | 0,1441 | 81 | 9 | Acuan | — |
| Gemini langsung | 0,440 | −0,1405 | 30 | 82 | −0,2846 | [−0,4493, −0,1140] |
| Fusi w = 0,5 | 0,540 | 0,0801 | 43 | 49 | −0,0640 | [−0,2140, 0,0859] |
| Fusi w = 0,6 | 0,565 | 0,1377 | 60 | 27 | −0,0064 | [−0,1330, 0,1238] |

Dibanding heuristik, fusi berbobot sama mengurangi 38 FP tetapi menambah 40 FN. Akurasi tertinggi pada w = 0,6 tidak disertai MCC tertinggi. Kedua interval selisih fusi mencakup nol. Interval ini bersyarat pada satu realisasi model bahasa dan tidak mengukur variasi antarpermintaan API.

#### 4.3.1 Mengapa proyeksi populasi berbeda?

Populasi Gate C meliputi 8.484 aliran normal dan 3.866 serangan dari 12.350 aliran. Dari seluruh serangan di gerbang, 3.059 tergolong Fuzzers, tetapi hanya 25 dari 100 serangan sampel berasal dari kategori itu. Sebaliknya, Analysis mencakup 39 serangan di gerbang dan 15 di sampel. Sampel berkuota tidak dapat dianggap mewakili prevalensi masing-masing kategori secara langsung.

Untuk kategori dengan sampel, tiap prediksi LLM dibobot dengan jumlah aliran kategori di gerbang dibagi ukuran sampel kategori. Matriks kebingungan berbobot dijumlahkan dengan hasil XGB di luar gerbang. Ketiga aliran Worms yang masuk gerbang tidak memiliki sampel LLM di strata itu, sehingga dipertahankan pada keputusan XGB untuk seluruh metode. Semua prediksi XGB dan heuristik dapat dihitung langsung. Untuk proyeksi, hanya keputusan LLM pada strata yang terwakili diambil ulang. MCC dihitung dari matriks gabungan, bukan dari rerata MCC strata.

**Tabel 7. Proyeksi eksploratif pada panel awal 82.332 aliran.** FP dan FN untuk metode LLM adalah estimasi yang dibulatkan. Biaya dihitung sebelum pembulatan dengan biaya FP satu unit dan tanpa biaya inferensi. Kolom IK menunjukkan selisih MCC terhadap heuristik yang dihitung pada panel tetap.

| Metode | MCC | FP | FN | IK 95% Δ MCC | J(1) | J(5) | J(10) | J(20) |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| XGB | 0,7635 | 9523 | 662 | — | 10185 | 12833 | 16143 | 22763 |
| Heuristik pada gerbang | 0,7805 | 8222 | 1066 | Acuan | 9288 | 13552 | 18882 | 29542 |
| Gemini langsung | 0,8169 | 3862 | 3595 | [0,0130, 0,0582] | 7458 | 21839 | 39815 | 75769 |
| Fusi w = 0,5 | 0,8148 | 4965 | 2594 | [0,0095, 0,0594] | 7559 | 17935 | 30904 | 56843 |
| Fusi w = 0,6 | 0,8034 | 6407 | 1728 | [−0,0010, 0,0475] | 8136 | 15049 | 23691 | 40975 |

Untuk w = 0,5, pengurangan sekitar 4.558 FP terhadap XGB diikuti sekitar 1.932 FN tambahan. Titik impas biaya kesalahan adalah (9523 − 4965,12) / (2593,88 − 662) ≈ 2,36. Biaya inferensi positif akan menurunkan titik impas ini. Angka tersebut adalah sensitivitas proyeksi, bukan rasio biaya yang dianjurkan untuk suatu organisasi.

Analisis lama menggunakan 200 iterasi dan membangkitkan prediksi berdasarkan tingkat keberhasilan dua kelas. Proyeksi barunya menggunakan kategori dan 5.000 replikasi, menggantikan estimasi MCC lama 0,8157. Perbedaan arah antara Tabel 6 dan 7 mencerminkan perbedaan populasi, proporsi kelas, dan kontribusi baris yang tidak dieskalasi. Interval proyeksi tidak mencakup ketidakpastian desain sampel, duplikasi, pemilihan bobot maupun perubahan model. Tidak ada klaim keunggulan konfirmatori dari proyeksi ini.

Kuota 15% mengurangi jumlah permintaan terencana sekitar 85% dibanding pemrosesan seluruh aliran. Latensi yang tercatat sekitar 3,26 detik per aliran LLM. Perkiraan 40.300 detik untuk pemrosesan serial seluruh batch hibrida merupakan ekstrapolasi dengan asumsi latensi stabil. Panjang prompt, respons, dan percobaan ulang dapat berbeda sehingga penghematan token serta biaya aktual harus diukur terpisah.

**Ablasi prompt dan hipotesis *over-anchoring*:** Untuk menguji apakah contoh terdekat dari data latih dapat meningkatkan deteksi serangan ambigu tanpa mengorbankan spesifisitas `Normal`, kami menjalankan tiga uji ablasi tambahan pada subset aliran sebelum mengenai batas kuota harian/TPM *Free Tier*: (1) `gemini_rag_fs` dengan penyuntikan 2 tetangga `Normal` + 3 tetangga `Attack` KNN dari set latih (`119` aliran selesai), (2) `gemini35_cal` menggunakan `gemini-3.5-flash` dengan aturan tanda tangan domain (`20` aliran), dan (3) `gemma4_cal` menggunakan model *open-weights* `gemma-4-26b-a4b-it` (`9` aliran, terkena *throttling* ~`37 s/flow`). Hasil pada **Table 8** menyingkap pola yang menarik: audit himpunan validasi memperlihatkan bahwa pada pita probabilitas `[0.45, 0.90]` (`n = 1.833`), aliran `Normal` dan `Attack` memiliki nilai median nyaris identik (`sttl=254`, `dttl=252`, `tcp/FIN`, `ct_state_ttl=1`, `sbytes 800 vs 808`). Salah satu hipotesis adalah bahwa model terlalu mengandalkan tetangga terdekat (*over-anchoring*). Pada subset `gemini_rag_fs` tampak kenaikan akurasi serangan ambigu (`0,3158` $\to$ `0,5263`) disertai **penurunan penyelamatan `Normal` dari `0,7000` menjadi `0,1200`**. Pola penurunan penyelamatan `Normal` yang serupa terjadi pula pada `gemini35_cal` (`0,7368` $\to$ `0,2632`) dan `gemma4_cal` (`0,6667` $\to$ `0,4444`). Hasil ini mengindikasikan bahwa pada wilayah tumpang-tindih statistik, *zero-shot prompt* lebih baik mempertahankan penyelamatan `Normal` daripada *prompt* yang memberi banyak aturan atau jarak *nearest-neighbor* serangan. Efek *Soft-Probability Fusion* pada varian-varian ablasi ini tidak diuji. Karena subsetnya kecil (`n = 119`, `20`, dan `9`, terhenti oleh kuota API) dan mekanisme *over-anchoring* belum diuji secara kausal, temuan ini bersifat eksploratif.

*Table 8. Diagnostic prompt ablation on overlapping ambiguous subsets before Free-Tier API quota limits.*

| Prompt Variant (Subset Size) | Overlap Subset Evaluated | Zero-Shot Normal Acc | Variant Normal Acc | Zero-Shot Attack Acc | Variant Attack Acc | Observed Behavior |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `gemini_rag_fs` (KNN Train Bank) | `n=119` (`100 Normal, 19 Attack`) | **0.7000** | 0.1200 | 0.3158 | **0.5263** | Possible over-anchoring, mechanism untested |
| `gemini35_cal` (`gemini-3.5-flash`) | `n=20` (`19 Normal, 1 Attack`) | **0.7368** | 0.2632 | 0.0000 | 1.0000 | Domain attack signatures induce attack bias |
| `gemma4_cal` (`gemma-4-26b-a4b-it`) | `n=9` (`9 Normal`) | **0.6667** | 0.4444 | — | — | Moderate FP rescue; heavy API throttling |

### 4.4 Evaluasi kutipan fitur, kecocokan ATT&CK dan format rekomendasi

**Kutipan fitur.** Metrik lama bernama *SHAP Faithfulness* pada kode menghitung proporsi tiga nama fitur teratas yang ditemukan di daftar kutipan atau teks penjelasan, tanpa membedakan huruf besar dan kecil. Rerata Gemini sebesar 0,9581 dan templat heuristik 1,0000. Templat menyalin nama fitur secara langsung. Nilai ini tidak menguji arah atribusi, kebenaran nilai, kelengkapan alasan, atau manfaat bagi analis. Kecocokan substring juga berpotensi memberi kredit pada nama pendek yang muncul dalam kata lain.

**Format rekomendasi.** Dari 366 kasus terjadwal, 364 memiliki keluaran yang dapat diurai (99,45%). Sebanyak 99,18% baris hasil melewati pemeriksaan bentuk rekomendasi, termasuk keluaran tanpa tindakan untuk prediksi benign. Pemeriksaan memakai pola teks dan syarat panjang minimum menurut jenis usulan. Angka ini bukan tingkat keberhasilan parser resmi, kepatuhan kebijakan, kebenaran semantik, atau efektivitas mitigasi. Tidak ada tindakan yang dijalankan.

**Pemetaan ATT&CK.** Tabel 9 memakai kecocokan taktik **atau** teknik terhadap daftar yang diizinkan per kategori. Rerata seluruh kasus 0,4945 pada Gemini juga memuat kelas normal. Karena satu kategori UNSW dapat sesuai dengan beberapa teknik, evaluasi di bawah ini memisahkan 226 aliran serangan termasuk dua kegagalan keluaran. Acuan adalah proksi kategori, bukan anotasi teknik oleh analis untuk setiap aliran.

| Komponen pada serangan | Heuristik | Gemini |
|---|---:|---:|
| Taktik sesuai daftar kategori | 31,86% | 29,65% |
| Teknik tunggal sesuai daftar kategori | 36,28% | 27,43% |
| Taktik atau teknik sesuai | 37,17% | 31,42% |

Rekonstruksi pencarian dengan tiga kandidat dari basis pengetahuan yang sama menemukan setidaknya satu teknik yang sesuai pada 75,66% aliran serangan. Rerata kebalikan peringkat pertama yang sesuai, dengan nilai nol jika tidak ada kecocokan pada tiga kandidat (MRR@3), adalah 0,5531. Angka pertama adalah Hit@3, bukan Recall@3 atas seluruh teknik relevan. Ini adalah pengujian modul pencarian secara terpisah. Model hanya mengeluarkan satu teknik sehingga akurasi tiga prediksi teratas dan ketepatan abstensi belum tersedia.

*Tabel 9. Akurasi deteksi biner, kutipan fitur, kecocokan taktik atau teknik menurut kategori, dan kesesuaian format rekomendasi Gemini.*

| True Category (`n`) | Binary Acc (`llm_acc`) | Kutipan fitur | Taktik atau teknik | Format sesuai |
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

### 4.5 Ilustrasi keluaran untuk analis

Contoh berikut dipilih untuk memeriksa jenis keluaran yang diusulkan, tanpa pengukuran efektivitas terhadap trafik atau layanan. Kasus kontrol di luar gerbang tidak digunakan untuk menghitung peningkatan akibat triase.

*Table 10. Representative qualitative SOC triage outputs generated by Hybrid Cognitive NIDS.*

| Flow ID (Zone) | True Label (`p_xgb`) | Verdict & MITRE ID | Top-3 SHAP Cited | Generated Mitigation Rule |
| :--- | :--- | :--- | :--- | :--- |
| `#79051` (`Ambiguous`) | `Normal` (`0.9003`) | `Benign` (`None`) | `sttl`, `dmean`, `proto` | `NONE` *(False alarm suppressed)* |
| `#64149` (`Ambiguous`) | `Fuzzers` (`0.8787`) | `Attack` (`TA0040 / T1498`) | `sttl`, `ct_dst_src_ltm`, `sbytes` | `iptables -A INPUT -p udp -m state --state NEW -m limit --limit 50/sec --limit-burst 100 -j ACCEPT` |
| `#14585` (`Confident`) | `Generic` (`0.9995`) | `Attack` (`TA0040 / T1498`) | `service`, `sttl`, `ct_dst_sport_ltm` | `iptables -A INPUT -p udp --dport 53 -m limit --limit 5000/sec -j ACCEPT` |

### 4.6 Audit pemisahan data dan pembanding non-LLM

Eksperimen lanjutan memakai dua panel UNSW-NB15 serta satu panel CSE-CIC-IDS2018. Panel U mengikuti jumlah baris yang dilaporkan UNSW [23]. Panel F mengikuti nama berkas lokal. Panel K memakai pembagian terstratifikasi dalam dataset yang dibuat notebook 05 dari data CIC2018 dengan kuota per kategori. Ketiganya merupakan pengujian dalam domain. U dan F membalik peran dua berkas yang sama, sehingga tidak independen.

**Tabel 11. Audit sebelum dan sesudah penghapusan duplikasi.** Irisan menghitung seluruh baris uji yang hash prediktornya ditemukan pada data latih, sebelum menyaring duplikat internal. Kolom akhir menunjukkan ukuran panel unik.

| Panel | Latih awal | Uji awal | Irisan baris | Irisan unik | Latih unik | Uji unik | Serangan uji |
|---|---:|---:|---:|---:|---:|---:|---:|
| U | 175341 | 82332 | 8541 | 1302 | 101040 | 52644 | 18982 |
| F | 82332 | 175341 | 10279 | 1302 | 53946 | 99738 | 48292 |
| K | 164590 | 81068 | 18579 | 5882 | 133085 | 61646 | 25128 |

Kami menghitung hash dari 42 prediktor UNSW atau 78 prediktor CIC, tanpa ID, label maupun kategori. Kemunculan pertama dipertahankan di setiap panel dan seluruh hash latih dikeluarkan dari uji. Kecocokan fitur belum membuktikan bahwa dua sesi jaringan identik. Deduplikasi juga mengubah prevalensi. Karena itu hasil baru tidak dapat dibandingkan langsung dengan Tabel 2–9 sebagai selisih akibat satu komponen.

Dalam audit eksploratif dengan seed 42, data latih unik dipisahkan secara terstratifikasi menjadi 70% untuk model dasar, 15% untuk regresi logistik atas skor kedua model dan 15% untuk pemilihan ambang B1. Kategori dikodekan dengan one-hot mengikuti kolom pelatihan. Median untuk nilai hilang dihitung pada bagian pelatihan model dasar. XGBoost memakai 80 pohon, kedalaman 5 dan laju belajar 0,1. Random Forest memakai 60 pohon, kedalaman maksimum 14 dan minimal dua contoh per daun.

**Tabel 12. MCC uji untuk empat metode tanpa LLM.**

| Panel | B0 XGB 0,5 | B1 XGB ambang validasi | Ambang B1 | B2 ensambel | B3 stacking |
|---|---:|---:|---:|---:|---:|
| U | 0,6831 | 0,6590 | 0,47 | 0,6706 | 0,7064 |
| F | 0,7145 | 0,7110 | 0,52 | 0,7170 | 0,7182 |
| K | 0,7595 | 0,7573 | 0,53 | 0,7621 | 0,7573 |

B1 memilih ambang dengan MCC validasi tertinggi pada grid 0,01–0,99 dengan langkah 0,01. B2 memakai bobot tetap 0,6 untuk XGB dan 0,4 untuk RF. B3 memakai regresi logistik di atas kedua probabilitas. B2 dan B3 memakai ambang 0,5. B1 mengubah ambang saja, tanpa mengalibrasi probabilitas. B3 memberi MCC tertinggi pada U dan F, tetapi B2 sedikit lebih tinggi pada K. Pembanding ini mengevaluasi seluruh panel dan hanya dipasangkan dengan inferensi lokal pada subsampel eksploratif U dan K di Bagian 4.8.

### 4.7 Gate D dan keputusan berbasis biaya

Misalkan $p$ adalah skor XGB, $q$ estimasi probabilitas serangan dari stacking dan $r=C_{FN}/C_{FP}$. Dengan biaya FP satu unit, Gate D memberi prioritas berikut.

$$
D(x)=
\\begin{cases}
1-q(x), & p(x) \\ge 0{,}5,\\\\
r q(x), & p(x)<0{,}5.
\\end{cases}
$$

Cabang pertama menilai risiko alarm palsu, cabang kedua menilai risiko serangan terlewat. Kedua cabang bersaing untuk 15% tempat dalam satu batch. Tidak ada jaminan kuota minimum per cabang. Skor sama diurutkan secara acak dengan seed tetap. Sebagai pembanding digunakan C2, yaitu pendekatan Gate C dengan pusat 0,70 dan simpangan baku dua model saja, serta U0 yang memprioritaskan skor XGB terdekat dengan 0,5. C2 berbeda dari Gate C tiga model pada eksperimen awal.

Untuk mengisolasi pemilihan kasus, semua gerbang memakai pemeriksa kedua yang sama. Pada baris terpilih, prediksi serangan diberikan bila $q \\ge 1/(1+r)$, sedangkan baris lain mempertahankan B0. Aturan ini mengikuti perbandingan biaya harapan dengan asumsi probabilitas tepat. Reliabilitas probabilitas pada populasi baru belum terjamin. Nilai $r$ ditetapkan sebagai skenario, tanpa memilih rasio terbaik dari data uji. Ini merupakan simulasi keputusan biner berbasis ML. Belum ada panggilan LLM atau penundaan kepada analis dalam percobaan ini.

**Tabel 13. Cakupan kesalahan awal dan biaya keputusan akhir pada rasio 5.** Persentase adalah bagian FP atau FN B0 yang masuk kuota, termasuk kasus yang tidak berhasil dikoreksi.

| Panel | Gerbang | Jumlah | FP tercakup | FN tercakup | FP akhir | FN akhir | FP + 5 FN |
|---|---|---:|---:|---:|---:|---:|---:|
| U | C2 | 7896 | 56,17% | 0,00% | 8984 | 425 | 11109 |
| U | U0 | 7896 | 36,99% | 83,29% | 12476 | 71 | 12831 |
| U | D | 7896 | 24,19% | 99,06% | 13222 | 24 | 13342 |
| F | C2 | 14960 | 91,74% | 6,26% | 1158 | 13658 | 69448 |
| F | U0 | 14960 | 71,92% | 45,35% | 1705 | 11279 | 58100 |
| F | D | 14960 | 46,37% | 62,29% | 1707 | 11276 | 58087 |
| K | C2 | 9246 | 100,00% | 18,32% | 2180 | 5177 | 28065 |
| K | U0 | 9246 | 75,70% | 42,91% | 5082 | 3668 | 23422 |
| K | D | 9246 | 0,00% | 56,89% | 6608 | 2732 | 20268 |

**Tabel 14. Sensitivitas biaya.** Tiap sel memuat biaya C2 / D. Nilai hanya dibandingkan dalam panel dan rasio yang sama.

| Panel | 1 | 5 | 10 | 20 |
|---|---:|---:|---:|---:|
| U | 9292 / 8431 | 11109 / 13342 | 13236 / 13898 | 17491 / 13902 |
| F | 15241 / 15233 | 69448 / 58087 | 137728 / 96119 | 274298 / 140630 |
| K | 7196 / 7234 | 28065 / 20268 | 53950 / 33928 | 105710 / 61248 |

Gate D menjangkau lebih banyak FN pada rasio 5 di semua panel, tetapi peningkatan cakupan tidak menjamin penurunan biaya. Pada U, jumlah FN akhir turun dari 425 menjadi 24 dibandingkan C2, dengan tambahan 4.238 FP. Bahkan B0 tanpa eskalasi hanya memerlukan 11.115 unit pada rasio tersebut. Pada K, Gate D sama sekali tidak memilih FP awal. Hasil ini memotivasi pengujian batas alokasi per cabang serta opsi tinjauan manusia dengan anggaran tetap.

Untuk sistem dengan LLM, fungsi biaya yang diusulkan adalah $J=FP+r FN+C_{LLM}N_{LLM}$. Jika ada penundaan, waktu tunggu dan biaya analis harus dilaporkan juga. Tabel 13–14 hanya memasukkan biaya kesalahan. Kedua model dasar telah dihitung untuk seluruh baris sehingga kuota 15% membatasi perubahan keputusan, bukan biaya menghitung skor RF.

### 4.8 Uji kelayakan inferensi lokal pada subsampel Gate D

Kami mengambil 25 ID pertama dari masing-masing manifest acak U dan K pada rasio biaya 5 dan anggaran eskalasi 15%. Model Qwen2.5-3B-Instruct (GGUF Q4_K_M) menerima skor XGB dan RF serta sepuluh fitur pilihan data latih (B4). B5 menambahkan lima kontribusi TreeSHAP lokal beserta nama dan nilai fitur. B6 menambahkan hingga tiga kandidat teknik dari pencarian lokal. Kandidat ditemukan pada 25/25 kasus U dan 7/25 kasus K. Label uji disimpan terpisah. Setiap format diuji sekali per pasangan kasus dan konfigurasi pada suhu 0,2.

Format pertama meminta kelas, skor dan alasan singkat. Dari 150 permintaan, 142 menghasilkan keluaran valid. Pada 54 dari 142 keluaran tersebut, kelas berbeda dari hasil penerapan ambang 50% pada skor. Kami kemudian meminta skor dan satu indeks bukti pada kasus yang sama. Program menentukan kelas dari skor ≥ 50% dan mengambil bukti dari input. Seluruh 150 keluaran format kedua valid dan indeksnya cocok dengan input. Prosedur ini menjamin konsistensi mekanis, tetapi relevansi bukti dan kalibrasi skor belum teruji. Dengan tiga slot pada GTX 1660 Super, waktu pemrosesan kedua format masing-masing 214 dan 161 detik di luar pemuatan model.

**Kesalahan pada kasus yang sama untuk XGB dan B6 format kedua.** Biaya dihitung sebagai FP + 5 FN.

| Panel | Serangan / kasus | XGB FP / FN | B6 FP / FN | Biaya XGB | Biaya B6 |
|---|---:|---:|---:|---:|---:|
| U | 4/25 | 9 / 2 | 17 / 0 | 19 | 17 |
| K | 14/25 | 0 / 14 | 2 / 8 | 70 | 42 |

Pada U, dua serangan tambahan terdeteksi dengan delapan alarm palsu tambahan. Pada K, enam serangan tambahan terdeteksi dengan dua alarm palsu tambahan. Hasil ini sensitif terhadap bobot biaya dan komposisi kasus. Karena format kedua dirancang setelah memeriksa format pertama, semua 50 ID merupakan data pengembangan dan perlu dikeluarkan dari evaluasi konfirmatori. Hasil ini tidak digunakan untuk memproyeksikan performa populasi. [Prosedur dan skrip lokal](notebook11/README_lokal.md) memuat rincian replikasi.

**Ablasi pada pilot format kedua.** Semua baris memakai 25 ID yang sama dalam masing-masing panel. B1 memakai ambang validasi, B2 dan B3 mengikuti Bagian 4.6. B7 merata-ratakan skor B6 dan XGB dengan ambang 0,5. Jika respons tidak valid, keputusan kembali ke XGB. Kolom terakhir memuat interval persentil 95% untuk selisih MCC terhadap B0 pada B1–B4, lalu terhadap baris sebelumnya pada B5–B7. Sebanyak 2.000 bootstrap memasangkan metode berdasarkan ID, dengan MCC nol bila penyebut nol. Hanya ada empat serangan pada U sehingga interval bersifat eksploratif.

| Panel | Model | MCC | FP | FN | Recall | Biaya | Median detik per permintaan | IK ΔMCC |
|---|---|---:|---:|---:|---:|---:|---:|---|
| U | B0 | 0,053 | 9 | 2 | 0,50 | 19 | — | — |
| U | B1 | −0,053 | 12 | 2 | 0,50 | 22 | — | [−0,244; 0] |
| U | B2 | −0,017 | 11 | 2 | 0,50 | 21 | — | [−0,191; 0] |
| U | B3 | 0,010 | 5 | 3 | 0,25 | 20 | — | [−0,441; 0,290] |
| U | B4 | 0,029 | 15 | 1 | 0,75 | 20 | 2,85 | [−0,340; 0,380] |
| U | B5 | 0,065 | 14 | 1 | 0,75 | 19 | 3,32 | [−0,094; 0,192] |
| U | B6 | 0,190 | 17 | 0 | 1,00 | 17 | 3,45 | [−0,150; 0,518] |
| U | B7 | 0,190 | 17 | 0 | 1,00 | 17 | 3,45 | [0; 0] |
| K | B0 | 0 | 0 | 14 | 0 | 70 | — | — |
| K | B1 | 0 | 0 | 14 | 0 | 70 | — | [0; 0] |
| K | B2 | 0,181 | 0 | 13 | 0,071 | 65 | — | [0; 0,361] |
| K | B3 | 0,040 | 2 | 11 | 0,214 | 57 | — | [−0,359; 0,408] |
| K | B4 | −0,036 | 1 | 13 | 0,071 | 66 | 3,18 | [−0,384; 0,307] |
| K | B5 | −0,007 | 4 | 9 | 0,357 | 49 | 3,40 | [−0,418; 0,447] |
| K | B6 | 0,263 | 2 | 8 | 0,429 | 42 | 3,61 | [0; 0,586] |
| K | B7 | 0,309 | 1 | 9 | 0,357 | 46 | 3,61 | [−0,174; 0,300] |

Waktu hanya mencakup permintaan lokal termasuk antrean. B7 menggunakan kembali B6. Pada K, fusi meningkatkan MCC tetapi menambah satu FN sehingga biaya naik dari 42 menjadi 46. Semua interval selisih MCC mencakup nol. B5 dapat memperkenalkan nilai fitur tambahan bersama SHAP, sehingga pengaruh arah atribusi saja belum terisolasi.

### 4.9 Pembanding tanpa triase dan kalibrasi

Kami mengulangi pelatihan pada seed 42–46 dengan membagi ulang data latih menjadi bagian pelatihan, pembentukan stacking dan validasi. Panel uji U dan K [36] tetap. Ambang biaya teoretis 1/(1+r) diterapkan pada XGB atau stacking untuk seluruh trafik. Dalam skema selektif, hanya 15% aliran yang mendapat keputusan stacking pada ambang tersebut. Sisanya mengikuti XGB pada 0,5. Tabel menyajikan rata-rata ± simpangan baku sampel untuk FP + 5 FN. Variasi ini tidak mengukur ketidakpastian lintas lingkungan.

| Kebijakan | U | K |
|---|---:|---:|
| XGB 0,5 | 11.116,8 ± 111,7 | 32.381,2 ± 190,7 |
| XGB 1/6 | 13.910,4 ± 24,4 | 18.047,8 ± 142,9 |
| Stacking 1/6 | 13.099,2 ± 188,3 | 17.747,4 ± 103,2 |
| C2 + stacking | 11.111,0 ± 108,1 | 28.088,8 ± 94,0 |
| U0 + stacking | 12.799,6 ± 67,9 | 23.488,6 ± 119,8 |
| D + stacking | 13.099,2 ± 188,3 | 20.537,2 ± 189,3 |

Pada K, Gate D mengungguli kedua gerbang pembanding tetapi biaya rata-ratanya 2.789,8 unit lebih tinggi daripada stacking tanpa triase. Pada U, biaya rata-rata D menyamai stacking tanpa triase dan melampaui XGB standar. Gate D sendiri memerlukan skor stacking pada seluruh trafik untuk menyusun peringkat. Kuota membatasi keputusan lanjutan, tanpa menjamin penghematan komputasi stacking.

Brier adalah rata-rata kuadrat galat probabilitas. ECE menggunakan sepuluh interval probabilitas sama lebar dan selisih absolut antara skor rata-rata dan proporsi serangan, dibobot menurut jumlah aliran. Pada U, rata-rata Brier/ECE XGB dan stacking masing-masing 0,11049/0,12886 dan 0,11228/0,12418. Pada K, nilainya 0,08336/0,01607 dan 0,08330/0,03469. Ketidaksesuaian probabilitas dengan frekuensi aktual membatasi interpretasi ambang 1/6 sebagai optimum empiris.

![Diagram reliabilitas XGB dan stacking pada dua panel](figure11/l11_12_reliability.png)

*Diagram reliabilitas. Titik menggabungkan prediksi lima seed menurut jumlah observasi tiap interval. Garis putus-putus menunjukkan kalibrasi sempurna.*

### 4.10 Audit penjelasan dan abstensi

Pada 142 respons valid pilot teks bebas, pola eksplisit nama dalam tanda kutip sesudah kata *feature* atau *for* menghasilkan 92 kutipan yang semuanya cocok dengan nama fitur masukan. Sebanyak 26 klaim nilai yang dapat diurai sesuai dengan nilai masukan pada toleransi relatif 0,0001. Dari 56 klaim arah yang dapat dicocokkan dengan tanda TreeSHAP, 45 sesuai (80,4%). Penyebut adalah klaim yang dikenali pola, sehingga pernyataan lain dan kegunaan bagi analis belum dinilai. Format kedua mengambil nilai dari input secara otomatis dan tidak digunakan untuk menilai kemampuan mengutip.

Pada 226 aliran serangan dalam sampel awal yang mencakup kasus Gate C dan kontrol serangan di luar gerbang, kami mensimulasikan aturan *insufficient evidence* jika teknik keluaran tidak ada dalam tiga kandidat. Acuan abstensi adalah ketiadaan teknik yang sesuai kategori dalam kandidat (55 kasus). Untuk Gemini, 34 dari 87 abstensi memenuhi acuan (presisi 39,1%, recall 61,8%). Untuk heuristik, 4 dari 13 memenuhi acuan (30,8% dan 7,3%). Kecocokan teknik pada prediksi yang dipertahankan adalah 62/139 dan 82/213. Aturan ini diterapkan setelah inferensi. Ketiadaan kandidat yang cocok dengan kategori tidak membuktikan ketiadaan bukti teknik pada aliran tertentu.

### 4.11 Large-Scale Local LLM Evaluation

Panel evaluasi menggunakan posisi 26–525 pada setiap manifest acak Gate D dan mengeluarkan seluruh 50 ID pengembangan. Model ML dibekukan pada seed 42. Tiap ID mendapat tiga pengulangan per konfigurasi B4–B6, dengan seed inferensi 2026 + indeks berbasis nol + 10.000 × indeks pengulangan. B7 memakai ulang B6. Kontrak keluaran mewajibkan persentase serangan bulat dan satu indeks bukti, maksimum 48 token pada suhu 0,2. [Prompt lengkap](notebook11/l11_10_control.py) membedakan nilai observasi, kontribusi SHAP terhadap log-odds dan kandidat teknik yang belum diverifikasi.

Pengukuran dirata-ratakan antarulangan. Bootstrap mengambil ulang ID yang sama untuk seluruh metode dan pengulangan dalam satu panel. Pemisahan ID menghindari penggunaan ulang kasus pengembangan prompt. Panel ini tetap berasal dari pemisahan data yang telah dianalisis sebelumnya sehingga validasi eksternal masih diperlukan.

Seluruh 9.000 respons memenuhi skema keluaran sehingga penggantian dengan skor XGB tidak diperlukan. Angka FP, FN dan biaya merupakan rata-rata tiga pengulangan. Interval persentil 95% untuk selisih MCC memakai pembanding pada kolom acuan. Median waktu permintaan B7 mengikuti B6.

| Panel | Model | Acuan | MCC | FP | FN | Recall | Biaya | Detik | IK ΔMCC |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| U | B0 | B0 | 0,149 | 136,0 | 29,0 | 0,525 | 281,0 | — | — |
| U | B1 | B0 | 0,101 | 213,0 | 22,0 | 0,639 | 323,0 | — | [-0,102; 0,014] |
| U | B2 | B0 | 0,133 | 171,0 | 25,0 | 0,590 | 296,0 | — | [-0,061; 0,035] |
| U | B3 | B0 | 0,093 | 57,0 | 47,0 | 0,230 | 292,0 | — | [-0,154; 0,039] |
| U | B4 | B0 | 0,187 | 238,3 | 10,7 | 0,825 | 291,7 | 2,82 | [-0,040; 0,123] |
| U | B5 | B4 | 0,159 | 193,3 | 19,3 | 0,683 | 290,0 | 3,24 | [-0,086; 0,028] |
| U | B6 | B5 | 0,125 | 333,3 | 5,0 | 0,918 | 358,3 | 3,47 | [-0,100; 0,035] |
| U | B7 | B6 | 0,107 | 327,7 | 7,0 | 0,885 | 362,7 | 3,47 | [-0,051; 0,005] |
| K | B0 | B0 | 0,000 | 0,0 | 191,0 | 0,000 | 955,0 | — | — |
| K | B1 | B0 | 0,000 | 0,0 | 191,0 | 0,000 | 955,0 | — | [0,000; 0,000] |
| K | B2 | B0 | 0,157 | 4,0 | 177,0 | 0,073 | 889,0 | — | [0,068; 0,236] |
| K | B3 | B0 | 0,163 | 46,0 | 137,0 | 0,283 | 731,0 | — | [0,071; 0,254] |
| K | B4 | B0 | 0,112 | 24,0 | 162,7 | 0,148 | 837,3 | 2,72 | [0,025; 0,199] |
| K | B5 | B4 | 0,064 | 86,0 | 126,3 | 0,339 | 717,7 | 3,33 | [-0,130; 0,041] |
| K | B6 | B5 | 0,081 | 87,3 | 122,3 | 0,360 | 699,0 | 3,24 | [-0,060; 0,094] |
| K | B7 | B6 | 0,075 | 56,3 | 144,3 | 0,244 | 778,0 | 3,24 | [-0,055; 0,043] |

### 4.12 Biaya keputusan pada 1.000 ID yang sama

Kami mempertahankan 500 ID U (61 serangan) dan 500 ID K (191 serangan) pada seluruh perbandingan. ST memakai stacking dengan ambang teoretis 1/(1+r). SV dan XV memakai stacking dan XGBoost dengan ambang yang meminimalkan FP + r FN pada validasi terpisah (U 15.156, K 19.963 aliran). Bagian ini terpisah dari pelatihan detektor, pembentukan stacking dan pengujian. Grid 0,01–0,99 berjarak 0,01 dan ambang terkecil dipilih bila biaya sama. Berbeda dari B1 yang memaksimalkan MCC, ambang SV saat r = 5 adalah 0,11 pada kedua panel dan ambang XV masing-masing 0,24 dan 0,19.

**Sensitivitas biaya dan selisih berpasangan.** Kolom J menunjukkan total biaya per 500 aliran, dirata-ratakan atas tiga pengulangan. Dua kolom terakhir menyajikan biaya metode dikurangi biaya acuan saat r = 5 dan interval persentil 95% dari 2.000 bootstrap berpasangan (seed 2026). Setiap penarikan mempertahankan seluruh pengulangan dan metode untuk satu ID. Nilai negatif berarti penghematan. ID Gate D tetap dipilih pada r = 5. Hanya ambang ST, SV dan XV yang mengikuti perubahan r. Analisis ini mengukur sensitivitas keputusan pada kasus tetap, tanpa memilih ulang gerbang atau mengoptimalkan ambang LLM.

| Panel | Metode | J1 | J5 | J10 | J20 | ΔJ5 terhadap B0 [IK 95%] | ΔJ5 terhadap SV [IK 95%] |
|---|---|---:|---:|---:|---:|---|---|
| U | B0 | 165,0 | 281,0 | 426,0 | 716,0 | — | -155,0 [-214,0 hingga -94,0] |
| U | B1 | 235,0 | 323,0 | 433,0 | 653,0 | 42,0 [10,0 hingga 71,0] | -113,0 [-166,0 hingga -61,0] |
| U | B2 | 196,0 | 296,0 | 421,0 | 671,0 | 15,0 [-10,0 hingga 37,0] | -140,0 [-195,0 hingga -83,0] |
| U | B3 | 104,0 | 292,0 | 527,0 | 997,0 | 11,0 [-31,0 hingga 59,0] | -144,0 [-216,0 hingga -68,0] |
| U | B4 | 249,0 | 291,7 | 345,0 | 451,7 | 10,7 [-35,3 hingga 53,3] | -144,3 [-184,0 hingga -101,7] |
| U | B5 | 212,7 | 290,0 | 386,7 | 580,0 | 9,0 [-24,0 hingga 39,3] | -146,0 [-194,0 hingga -96,7] |
| U | B6 | 338,3 | 358,3 | 383,3 | 433,3 | 77,3 [26,3 hingga 130,7] | -77,7 [-101,3 hingga -52,3] |
| U | B7 | 334,7 | 362,7 | 397,7 | 467,7 | 81,7 [31,7 hingga 131,0] | -73,3 [-100,7 hingga -45,0] |
| U | ST | 104,0 | 406,0 | 439,0 | 439,0 | 125,0 [65,0 hingga 183,0] | -30,0 [-44,0 hingga -14,0] |
| U | SV | 172,0 | 436,0 | 436,0 | 439,0 | 155,0 [94,0 hingga 214,0] | — |
| U | XV | 117,0 | 444,0 | 449,0 | 439,0 | 163,0 [103,0 hingga 220,0] | 8,0 [1,0 hingga 19,0] |
| K | B0 | 191,0 | 955,0 | 1910,0 | 3820,0 | — | 646,0 [520,0 hingga 772,0] |
| K | B1 | 191,0 | 955,0 | 1910,0 | 3820,0 | 0,0 [0,0 hingga 0,0] | 646,0 [520,0 hingga 772,0] |
| K | B2 | 181,0 | 889,0 | 1774,0 | 3544,0 | -66,0 [-104,0 hingga -33,0] | 580,0 [457,0 hingga 707,0] |
| K | B3 | 183,0 | 731,0 | 1416,0 | 2786,0 | -224,0 [-294,0 hingga -157,0] | 422,0 [307,0 hingga 533,0] |
| K | B4 | 186,7 | 837,3 | 1650,7 | 3277,3 | -117,7 [-171,0 hingga -68,3] | 528,3 [409,0 hingga 646,0] |
| K | B5 | 212,3 | 717,7 | 1349,3 | 2612,7 | -237,3 [-311,0 hingga -165,0] | 408,7 [305,6 hingga 512,4] |
| K | B6 | 209,7 | 699,0 | 1310,7 | 2534,0 | -256,0 [-333,7 hingga -181,3] | 390,0 [291,7 hingga 489,3] |
| K | B7 | 200,7 | 778,0 | 1499,7 | 2943,0 | -177,0 [-236,3 hingga -118,7] | 469,0 [364,3 hingga 575,3] |
| K | ST | 183,0 | 309,0 | 309,0 | 309,0 | -646,0 [-772,0 hingga -520,0] | 0,0 [0,0 hingga 0,0] |
| K | SV | 182,0 | 309,0 | 309,0 | 309,0 | -646,0 [-772,0 hingga -520,0] | — |
| K | XV | 189,0 | 298,0 | 306,0 | 307,0 | -657,0 [-784,0 hingga -534,0] | -11,0 [-18,0 hingga -5,0] |

Pada U, ST menghasilkan 401 FP dan satu FN, SV 436 FP tanpa FN dan XV 439 FP dengan satu FN saat r = 5. Pada K, ST dan SV menandai seluruh kasus sebagai serangan (309 FP, nol FN, MCC nol). XV menghasilkan 298 FP dan nol FN. Biaya rendah pada K dapat disertai beban alarm yang tinggi. Ambang yang dipilih pada validasi seluruh trafik belum tentu sesuai untuk distribusi bersyarat setelah triase.

### 4.13 Perubahan keputusan, variasi antarulangan dan beban inferensi

Setiap prediksi dipasangkan dengan B0 berdasarkan ID. Perbaikan FP berarti alarm palsu berubah menjadi negatif benar. Perbaikan FN berarti serangan terlewat berubah menjadi positif benar. Perubahan sebaliknya dihitung sebagai kesalahan baru. Angka merupakan rata-rata jumlah kasus per pengulangan. SD adalah simpangan baku sampel biaya dari tiga pengulangan. Kolom terakhir menghitung ID unik dengan setidaknya satu keputusan berbeda antarulangan.

| Panel | Model | FP diperbaiki | FN diperbaiki | FP baru | FN baru | SD J5 | ID berubah / 500 |
|---|---|---:|---:|---:|---:|---:|---:|
| U | B4 | 0 | 18,3 | 102,3 | 0 | 2,31 | 23 |
| U | B5 | 0 | 9,7 | 57,3 | 0 | 3,46 | 55 |
| U | B6 | 0 | 24,0 | 197,3 | 0 | 12,34 | 113 |
| U | B7 | 0 | 22,0 | 191,7 | 0 | 15,63 | 117 |
| K | B4 | 0 | 28,3 | 24,0 | 0 | 3,79 | 17 |
| K | B5 | 0 | 64,7 | 86,0 | 0 | 7,51 | 95 |
| K | B6 | 0 | 68,7 | 87,3 | 0 | 24,43 | 106 |
| K | B7 | 0 | 46,7 | 56,3 | 0 | 18,73 | 114 |

Log tiga slot mencatat 3.053.445 token masukan dan 224.714 token keluaran selama 9.267,50 detik, setara dengan 0,971 permintaan per detik atau 24,25 token keluaran per detik secara agregat. Waktu ini tidak mencakup pemuatan model, pelatihan atau ekstraksi fitur. B7 memakai kembali keluaran B6. Biaya J hanya menghitung kesalahan klasifikasi, tanpa harga komputasi atau waktu analis.

## 5. Pembahasan dan keterbatasan

Pada U, B6 memperbaiki rata-rata 24 FN senilai 120 unit tetapi menambah 197,3 FP. Pada K, penghematan dari 68,7 FN yang diperbaiki melebihi biaya 87,3 FP tambahan. Keunggulan B6 atas B0 pada K hilang ketika dibandingkan dengan SV (selisih +390,0, IK 95% 291,7 hingga 489,4). Pada U, B6 mengungguli SV tetapi kalah dari B0. Kedua pembanding diperlukan untuk menghindari kesimpulan yang bergantung pada satu pilihan ambang.

Ketika r naik menjadi 10 pada U, B4 menghasilkan biaya 345 dibandingkan 426 untuk B0. Pada r = 20, B6 mencapai 433,3 dibandingkan 439 untuk ST. Selisih titik yang kecil ini memerlukan kehati-hatian karena ambang LLM tetap, kasus dipilih pada r = 5 dan tiga pengulangan hanya menggambarkan variasi inferensi. Pada K, XV mengungguli B6 untuk keempat rasio.

Pada anggaran terbatas, gerbang yang menjangkau banyak kesalahan belum tentu memilih kesalahan yang sanggup diperbaiki oleh pemeriksa kedua. Kinerja LLM pada sampel seimbang dan proyeksi berbobot memberi kesimpulan berbeda. Pelaporan proporsi FP dan FN serta biaya keduanya lebih informatif daripada pemilihan bobot berdasarkan satu MCC tertinggi. Hasil U dan F juga menunjukkan bahwa membalik peran berkas mengubah prevalensi dan pola kesalahan. Keduanya bukan replikasi independen.

Analisis utama Gate D pada Bagian 4.7 memakai satu seed, satu pemisahan CIC dalam dataset dan dua detektor untuk Gate D. Bagian 4.9 menguji lima seed pada pemisahan uji yang sama. Tidak tersedia label teknik independen per kejadian. Tidak ada bukti bahwa penjelasan menyebabkan perbaikan keputusan. Pengukuran LLM pada Gate C berasal dari panel awal yang masih memiliki irisan fitur latih–uji. Hasil tersebut tidak dipindahkan ke panel baru yang sudah dideduplikasi. Interval bootstrap bersifat deskriptif dan tidak dikoreksi untuk pemilihan konfigurasi setelah melihat data.

Perbandingan lokal memakai satu model terkuantisasi dan satu seed pelatihan. Lima seed di Bagian 4.9 mengukur variasi pembanding tanpa LLM. Bootstrap per ID tidak menangkap ketergantungan antarsesi, perubahan lingkungan atau pemilihan metode setelah melihat hasil. Pengujian terpisah pada trafik baru diperlukan untuk menilai pemindahan kebijakan ambang. Audit teks pilot tidak mengukur kegunaan bukti terstruktur bagi analis pada 1.000 kasus evaluasi.

## 6. Kesimpulan

Pada 1.000 aliran terpilih, tidak ada konfigurasi LLM yang menghasilkan biaya rata-rata terendah di kedua panel pada rasio 5. XGBoost standar mencapai biaya terendah pada U (281), sedangkan XGBoost dengan ambang validasi mencapai biaya terendah pada K (298). Pengurangan FN oleh LLM perlu ditimbang terhadap alarm palsu tambahan dan kapasitas pemeriksaan. Sebelum mengalokasikan kuota LLM, bandingkan keputusan pada ID yang sama dengan ambang standar dan ambang berbasis biaya. Hasil ini berlaku untuk sampel Gate D dan belum membuktikan efektivitas mitigasi otomatis.

## Reproduksibilitas

Notebook 01–04 menghasilkan eksperimen UNSW awal dan notebook 05 menyiapkan panel CIC. [Audit dan Gate D](notebook11/l11_07_audit.py), [bootstrap berpasangan](notebook11/l11_08_paired.py) dan [audit ATT&CK](notebook11/l11_09_mapping.py) dijalankan secara lokal dari artefak tersebut. Hasil disimpan dalam folder `notebook11/out_l11_07`. Angka pada Tabel 6–7 menggunakan perhitungan baru, menggantikan proyeksi notebook 04. Prosedur tambahan tidak mengirim data ke layanan eksternal.

[Evaluasi biaya](notebook11/l11_12_cost.py) dan [audit penjelasan serta kalibrasi](notebook11/l11_12_summary.py) menghasilkan analisis tambahan. [Inferensi lokal](notebook11/l11_11_final.py) dan [laporan berpasangan](notebook11/l11_11_report.py) memisahkan ID evaluasi dari pilot.

[Pemilihan ambang](notebook11/l11_13_validation.py) merekonstruksi pembagian seed 42 dan memeriksa skor terhadap artefak tersimpan. [Analisis biaya](notebook11/l11_13_cost.py) menghasilkan tabel sensitivitas, interval berpasangan dan 33.000 catatan keputusan per ID untuk sebelas metode dan tiga pengulangan. Prediksi deterministik diulang untuk penyandingan. [Petunjuk reproduksi](notebook11/README_lokal.md) menjelaskan urutan eksekusi.

## References

1. Elouardi, S., Motii, A., Jouhari, M., Hassane Amadou, A. N., & Hedabou, M. (2024). A Survey on Hybrid-CNN and LLMs for Intrusion Detection Systems: Recent IoT Datasets. *IEEE Access*, 12, 180009–180033. [DOI](https://doi.org/10.1109/ACCESS.2024.3506604).
2. Ahmad, R., Alsmadi, I., Alhamdani, W., & Tawalbeh, L. (2022). A deep learning ensemble approach to detecting unknown network attacks. *Journal of Information Security and Applications*, 67, Article 103196. [DOI](https://doi.org/10.1016/j.jisa.2022.103196).
3. Jouhari, M., & Guizani, M. (2024). Lightweight CNN-BiLSTM based intrusion detection systems for resource-constrained IoT devices. *Proceedings of the International Wireless Communications and Mobile Computing Conference (IWCMC)*, pp. 1558–1563. [DOI](https://doi.org/10.1109/IWCMC61514.2024.10592352).
4. Ali, T., & Kostakos, P. (2023). HuntGPT: Integrating machine learning-based anomaly detection and explainable AI with large language models (LLMs). *arXiv preprint [arXiv:2309.16021](https://arxiv.org/abs/2309.16021)*.
5. Daniel, N., Kaiser, F. K., Dzega, A., Elyashar, A., & Puzis, R. (2024). Labeling NIDS rules with MITRE ATT&CK techniques using ChatGPT. *Computer Security. ESORICS 2023 International Workshops*, Springer, pp. 76–91. [DOI](https://doi.org/10.1007/978-3-031-54129-2_5).
6. Houssel, P. R. B., Singh, P., Layeghy, S., & Portmann, M. (2024). Towards explainable network intrusion detection using large language models. *arXiv preprint [arXiv:2408.04342](https://arxiv.org/abs/2408.04342)*.
7. Jüttner, V., Grimmer, M., & Buchmann, E. (2023). ChatIDS: Advancing explainable cybersecurity using generative AI. *arXiv preprint [arXiv:2306.14504](https://arxiv.org/abs/2306.14504)*.
8. Devlin, J., Chang, M. W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. *Proceedings of NAACL-HLT*, pp. 4171–4186. [DOI](https://doi.org/10.18653/v1/N19-1423).
9. Khediri, A., Slimi, H., Yahiaoui, A., Derdour, M., Bendjenna, H., & Ghenai, C. E. (2024). Enhancing machine learning model interpretability in intrusion detection systems through SHAP explanations and LLM-generated descriptions. *Proceedings of PAIS*, IEEE, pp. 1–6. [DOI](https://doi.org/10.1109/PAIS62114.2024.10541168).
10. Li, Y., Xiang, Z., Bastian, N. D., Song, D., & Li, B. (2024). IDS-Agent: An LLM agent for explainable intrusion detection in IoT networks. *Proceedings of the NeurIPS 2024 Workshop on Open-World Agents*, pp. 1–14.
11. Ziems, N., Liu, G., Flanagan, J., & Jiang, M. (2023). Explaining tree model decisions in natural language for network intrusion detection. *arXiv preprint [arXiv:2310.19658](https://arxiv.org/abs/2310.19658)*.
12. Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp. 785–794. [DOI](https://doi.org/10.1145/2939672.2939785).
13. Alsaedi, A., Moustafa, N., Tari, Z., Mahmood, A. N., & Anwar, A. (2020). TON_IoT telemetry dataset: A new generation dataset of IoT and IIoT for data-driven intrusion detection systems. *IEEE Access*, 8, 165130–165150. [DOI](https://doi.org/10.1109/ACCESS.2020.3022862).
14. Al-Hawawreh, M., Sitnikova, E., & Aboutorab, N. (2022). X-IIoTID: A connectivity-agnostic and device-agnostic intrusion data set for industrial Internet of Things. *IEEE Internet of Things Journal*, 9(5), 3962–3977. [DOI](https://doi.org/10.1109/JIOT.2021.3102056).
15. Neto, E. C. P., Dadkhah, S., Ferreira, R., Zohourian, A., Lu, R., & Ghorbani, A. A. (2023). CICIoT2023: A real-time dataset and benchmark for large-scale attacks in IoT environment. *Sensors*, 23(13), Article 5941. [DOI](https://doi.org/10.3390/s23135941).
16. Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, L., & Polosukhin, I. (2017). Attention is all you need. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, 5998–6008.
17. Manocchio, L. D., Layeghy, S., Lo, W. W., Kulatilleke, G. K., Sarhan, M., & Portmann, M. (2024). FlowTransformer: A transformer framework for flow-based network intrusion detection systems. *Expert Systems with Applications*, 241, Article 122564. [DOI](https://doi.org/10.1016/j.eswa.2023.122564).
18. Hassanin, M., Keshk, M., Salim, S., Alsubaie, M., & Sharma, D. (2025). PLLM-CS: Pre-trained large language model (LLM) for cyber threat detection in satellite networks. *Ad Hoc Networks*, 166, Article 103645. [DOI](https://doi.org/10.1016/j.adhoc.2024.103645).
19. Guastalla, M., Li, Y., Hekmati, A., & Krishnamachari, B. (2024). Application of large language models to DDoS attack detection. In *Security and Privacy in Cyber-Physical Systems and Smart Vehicles*, Springer, pp. 83–99. [DOI](https://doi.org/10.1007/978-3-031-51630-6_6).
20. Qu, J., Ma, X., & Li, J. (2024). TrafficGPT: Breaking the token barrier for efficient long traffic analysis and generation. *arXiv preprint [arXiv:2403.05822](https://arxiv.org/abs/2403.05822)*.
21. Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, 4765–4774.
22. Moustafa, N., & Slay, J. (2015). UNSW-NB15: A comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set). *Military Communications and Information Systems Conference (MilCIS)*, IEEE, pp. 1–6. [DOI](https://doi.org/10.1109/MilCIS.2015.7348942).

23. UNSW Sydney. [The UNSW-NB15 Dataset](https://research.unsw.edu.au/projects/unsw-nb15-dataset).
24. Geifman, Y., & El-Yaniv, R. (2019). [SelectiveNet: A Deep Neural Network with an Integrated Reject Option](https://proceedings.mlr.press/v97/geifman19a.html). ICML.
25. Chen, L., Zaharia, M., & Zou, J. (2023). [FrugalGPT](https://arxiv.org/abs/2305.05176). arXiv.
26. Guo, C., dkk. (2017). [On Calibration of Modern Neural Networks](https://proceedings.mlr.press/v70/guo17a.html). ICML.
27. Elkan, C. (2001). The Foundations of Cost-Sensitive Learning. [IJCAI](https://ijcai.org/proceedings/2001/133).
28. Lundberg, S. M., dkk. (2020). [From local explanations to global understanding with explainable AI for trees](https://www.nature.com/articles/s42256-019-0138-9). Nature Machine Intelligence.
29. Lewis, P., dkk. (2020). [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401). NeurIPS.
30. MITRE. [ATT&CK Enterprise](https://attack.mitre.org/matrices/enterprise/).
31. Yang, L., dkk. (2024). [True Attacks, Attack Attempts, or Benign Triggers?](https://www.usenix.org/conference/usenixsecurity24/presentation/yang-limin). USENIX Security.
32. NIST (2025). [Incident Response Recommendations and Considerations for Cybersecurity Risk Management](https://doi.org/10.6028/NIST.SP.800-61r3).
33. Liu, L., dkk. (2022). [Error Prevalence in NIDS Datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018](https://doi.org/10.1109/CNS56114.2022.9947235). IEEE CNS.
34. Cantone, M., dkk. (2024). [Machine Learning in Network Intrusion Detection: A Cross-Dataset Generalization Study](https://doi.org/10.1109/ACCESS.2024.3472907). IEEE Access.
35. Jeon, S., & Kim, A. (2026). [A Label-Efficient Adaptive Retraining Framework for Network Intrusion Detection Under Streaming Arrival Bias](https://www.mdpi.com/2079-9292/15/17/3812). Electronics.
36. Canadian Institute for Cybersecurity dan Communications Security Establishment. [CSE-CIC-IDS2018](https://www.unb.ca/cic/datasets/ids-2018.html). University of New Brunswick.
