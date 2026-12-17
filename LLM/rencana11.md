# Rencana Paper 11: Hybrid Cognitive NIDS: Combining Lightweight Anomaly Detectors with On-Demand LLM Reasoning for Explainable Intrusion Detection and Mitigation

Folder kerja: `LLM/`. Sumber literatur & *gap*: `LLM/llm_survey.md` (Bagian 3.2 & Bagian 6).

---

## 1. Masalah & Celah Riset (dari `llm_survey.md`)
- **Kelemahan Intelligent NIDS (ML/DL ringan seperti XGBoost, MLP, CNN-RNN):** Sangat cepat (`3.8–20 detik` pada benchmark `llm_survey.md`) dan akurat untuk kelas mayoritas, tetapi beroperasi sebagai *black box* tanpa penjelasan semantik, lemah di kasus perbatasan/minoritas, dan tidak menghasilkan rekomendasi mitigasi.
- **Kelemahan Cognitive NIDS murni berbasis LLM:** Sangat kuat dalam penalaran kontekstual dan penjelasan (*explainability*), tetapi latensi inferensinya terlalu tinggi (`166–688 detik` untuk BERT pada benchmark `llm_survey.md`) sehingga tidak layak memproses seluruh trafik jaringan secara *real-time*.
- **Solusi yang Diajukan (`Hybrid Cognitive NIDS`):** Arsitektur **dua tahap (*triage* + *on-demand reasoning*)**—detektor cepat menyaring 100% trafik secara *real-time*, sementara LLM hanya dipanggil secara selektif (*on-demand*) untuk aliran mencurigakan dan zona abu-abu (*ambiguous alerts*).

---

## 2. Arsitektur 2-Tahap yang Dirancang
1. **Tahap 1 — *Real-Time Fast Detector + Triage Gate*:**
   - Model ringan (`XGBoost` / `MLP` / `CNN-LSTM`) memprediksi probabilitas serangan $p(x)$ secara cepat.
   - *Triage Gate* membagi trafik menjadi tiga jalur:
     - $p(x) < \tau_{\text{low}}$: **Normal yakin** $\to$ lolos langsung (0 panggilan LLM).
     - $\tau_{\text{low}} \le p(x) \le \tau_{\text{high}}$: **Zona abu-abu (*ambiguous*)** $\to$ eskalasi ke LLM untuk verifikasi ulang.
     - $p(x) > \tau_{\text{high}}$: **Serangan yakin** $\to$ blokir cepat + eskalasi ke LLM untuk *explainability*, pemetaan **MITRE ATT&CK**, dan pembuatan aturan mitigasi.
2. **Tahap 2 — *On-Demand Cognitive LLM Reasoner*:**
   - Mengonversi fitur terpenting aliran + nilai **SHAP** (*top-k feature attribution*) menjadi *prompt* terstruktur (*Flow-to-Text*).
   - Memanggil LLM (dengan konteks basis pengetahuan **MITRE ATT&CK / CVE** via RAG ringan) untuk menghasilkan output JSON terstruktur:
     1. **Verifikasi Klasifikasi** (*Benign* vs *Attack* + kategori serangan),
     2. **Penjelasan Semantik (*Explainability*)** yang konsisten dengan fitur SHAP,
     3. **Pemetaan MITRE ATT&CK** (Taktik & Teknik) dan **Rekomendasi Mitigasi** (mis. aturan *iptables* / *Suricata* / isolasi port).

---

## 3. Pertanyaan Riset (RQ1–RQ4)
- **RQ1 (*Accuracy & Minority Refinement*):** Seberapa besar verifikasi *on-demand* oleh LLM pada zona abu-abu memperbaiki **MCC** dan *recall* kelas minoritas dibanding detektor ringan saja?
- **RQ2 (*Latency & Cost Savings*):** Seberapa besar penghematan waktu komputasi dan biaya API/token (*escalation rate* vs latensi total) pada arsitektur *hybrid* dibanding menjalankan LLM pada seluruh lalu lintas?
- **RQ3 (*Explainability & Faithfulness*):** Seberapa akurat dan setia (*faithful*) penjelasan LLM terhadap fitur SHAP teratas serta pemetaan **MITRE ATT&CK**?
- **RQ4 (*Actionable Mitigation*):** Seberapa valid dan relevan aturan mitigasi yang dihasilkan LLM untuk insiden nyata?

---

## 4. Dataset, Lingkungan Eksekusi & Metrik Evaluasi
- **Dataset:** Memanfaatkan dataset lokal yang sudah tersedia di workspace:
  - **Dataset Utama:** `UNSW-NB15` (`unswnb-15/data/UNSW_NB15_testing-set.csv` 175.341 *flow* untuk *train* dan `UNSW_NB15_training-set.csv` 82.332 *flow* untuk *test*, dengan label famili serangan `attack_cat` mencakup kelas minoritas seperti `Analysis`, `Backdoor`, `Shellcode`, dan `Worms`).
  - **Dataset Kedua (Validasi Lintas Dataset):** `CSE-CIC-IDS2018` (`CICDDoS2018/data/`) / `CIC-IDS2017` (`CICDDoS2017/dataset_ISCX_2017.csv`).
- **Pilihan Model LLM (Tahap 3):**
  - **Pilihan 1 (Utama / *Reproducible*):** LLM *Open-Source / Open-Weights* (`Qwen2.5` / `Llama-3.1` / `Gemma`).
  - **Pembanding Komersial / Google LLM:** `Gemini` melalui **Google AI Studio API (Free Tier)** untuk membandingkan performa kognitif dengan model *open-weights*.
- **Lingkungan Eksekusi:** Notebook dirancang *hybrid*—**Tahap 1 & 2** dapat langsung dijalankan cepat di **lokal Windows** (atau di **AWS SageMaker** dengan S3 backup jika ingin disinkronkan/diperluas ke dataset besar & GPU pada Tahap 3).
- **Metrik Teknis & Kognitif:**
  - **Deteksi:** **MCC**, Macro-F1, Recall kelas serangan minoritas.
  - **Efisiensi:** *Escalation Rate* (% aliran ke LLM), *End-to-End Latency* (detik/1.000 flow), dan estimasi biaya token.
  - **Kualitas Kognitif:** *SHAP Faithfulness Score* (apakah alasan LLM menyebut fitur top-k SHAP), *MITRE ATT&CK Mapping Accuracy* (terhadap *ground-truth* `attack_cat`), dan *Mitigation Rule Validity* (cek sintaks aturan).

---

## 5. Tahapan Kerja Lengkap (`Step 1` – `Step 6`)

| Tahap | Notebook / Output | Aktivitas Utama |
|---|---|---|
| **Tahap 1 — Setup & Fast Detector** | `LLM/notebook11/l11_01.ipynb` | Muat `UNSW-NB15` (+ `CIC-IDS2017`), latih & bandingkan detektor cepat (`XGBoost`, `MLP`, `Random Forest`), hitung skor probabilitas $p(x)$ dan nilai **SHAP** per aliran uji, lalu simpan baseline MCC + latensi Tahap 1. |
| **Tahap 2 — Kalibrasi Triage Gate** | `LLM/notebook11/l11_02.ipynb` | Uji beberapa ambang batas $(\tau_{\text{low}}, \tau_{\text{high}})$ untuk mengukur persentase aliran yang masuk zona abu-abu & *alert* (misal target *escalation rate* `5%`, `10%`, `15%`) serta jumlah kasus salah-klasifikasi yang berpotensi diselamatkan oleh Tahap 2. |
| **Tahap 3 — Flow-to-Text + LLM Reasoner** | `LLM/notebook11/l11_03.ipynb` | Bangun modul *Flow-to-Text + SHAP* dan *prompt* RAG MITRE ATT&CK; uji LLM (misal via API / SLM lokal) pada sampel *triage* untuk menghasilkan verifikasi label, narasi penjelasan, ID MITRE ATT&CK, dan aturan mitigasi (*JSON output*). |
| **Tahap 4 — Evaluasi Gabungan (RQ1–RQ4)** | `LLM/notebook11/l11_04.ipynb` | Hitung komparasi lengkap: *Fast-Only* vs *Full-LLM (estimasi/sampel)* vs *Hybrid Cognitive NIDS* (MCC, Macro-F1, penghematan latensi, *SHAP faithfulness*, akurasi MITRE ATT&CK, dan validitas aturan mitigasi). |
| **Tahap 5 — Visualisasi & Draf Naskah** | `LLM/paper11.md` & `LLM/figure11/` | Buat grafik *trade-off* Akurasi (MCC) vs Latensi serta grafik *Faithfulness/MITRE*, lalu tulis draf lengkap di `LLM/paper11.md`. |
| **Tahap 6 — Konversi LaTeX & Submit** | `LLM/paper11.tex` | Verifikasi seluruh sitasi dari `llm_survey.md` (69 referensi), konversi ke template jurnal target (**Scopus Q2/Q1**, mis. *Computers & Security* / *JISA* / *JOIV*), dan compile di Overleaf. |
