# Rencana Paper 12: Context-Aware Threat Intelligence and Risk Assessment for Network Intrusion Detection Using Explainable AI and Large Language Models

Folder kerja: `LLM/`. Kelanjutan langsung dari `LLM/paper12.md` (*Hybrid Cognitive NIDS*). Sumber literatur & *gap*: `LLM/llm_survey.md` (Bagian 3.2, 3.3, & Bagian 6).

---

## 1. Masalah & Celah Riset (Lanjutan dari Paper 11)
- **Batasan Paper 11 (*Single-Flow Blindness*):** Pada `UNSW-NB15`, evaluasi *single-flow* menunjukkan kategori serangan dengan profil paket searah yang mirip (`Backdoor` `0.0000`, `Reconnaissance` `0.0417`, `Shellcode` `0.1818`) sering tertukar ke `DoS` (`T1498`) atau `Exploits` (`T1190`), sehingga akurasi MITRE ATT&CK khusus serangan (*Attack-Only*) tertahan di `0.3142`. Selain itu, di pita probabilitas `[0.45, 0.90]`, aliran `Normal` dan `Attack` hampir identik secara *single-flow*, yang memicu fenomena ***RAG over-anchoring***.
- **Ketiadaan Konteks CTI & Penilaian Risiko (*Risk Assessment*):** Paper 11 berhenti pada verifikasi biner/kategori dan aturan mitigasi dasar tanpa mengkorelasikan jendela waktu (*multi-flow*), konteks aset/layanan target, referensi kerentanan (CVE/CWE), maupun perhitungan skor risiko terkalibrasi untuk prioritisasi insiden di SOC.
- **Solusi yang Diajukan:** Memperluas *Hybrid Cognitive NIDS* menjadi kerangka **Context-Aware Threat Intelligence and Risk Assessment** yang hanya mengagregasi konteks *multi-flow* secara *on-demand* pada aliran yang lolos *Triage Gate*, memperkaya penalaran dengan CTI RAG terfilter, dan menghasilkan skor risiko terjelaskan $R(s) \in [0, 100]$.

---

## 2. Arsitektur 4-Tahap yang Dirancang
1. **Tahap 1 — *Fast Detector + Triage Gate* (Warisan Paper 11):**
   - `XGBoost` menyaring 100% trafik; `Gate_C_UncDisagree` (`15%` eskalasi) memisahkan zona yakin (`0` panggilan LLM) dari zona abu-abu & serangan.
2. **Tahap 2 — *On-Demand Multi-Flow Context Window Aggregator*:**
   - Untuk setiap aliran tereskalasi, sistem mengekstrak jendela konteks (*sliding window* $\Delta t$ atau $N$ aliran terakhir berdasarkan `src_ip`/`dst_ip`/`dst_port`/`service` atau blok urutan kronologis pada `UNSW-NB15` & `CSE-CIC-IDS2018`) guna menghitung fitur agregat sesi: jumlah aliran dalam jendela, variasi port/layanan tujuan, rasio paket searah vs dua arah, dan tren probabilitas `p_xgb`.
3. **Tahap 3 — *TreeSHAP + CTI-Grounded RAG + LLM Threat Reasoner*:**
   - Menggabungkan **Top-5 TreeSHAP** aliran, **ringkasan konteks *multi-flow***, dan **3 kandidat CTI (MITRE ATT&CK + CVE/CWE terkait layanan)** tanpa kebocoran label (*anti-leakage*).
   - Menerapkan *confidence-gated RAG* agar korpora CTI tidak memicu *over-anchoring* pada trafik normal perbatasan.
4. **Tahap 4 — *Explainable Risk Assessment Engine*:**
   - Menghitung skor risiko komposit:
     $$R(s) = 100 \times \Big( \alpha \cdot P_{\text{hyb}}(s) + \beta \cdot S_{\text{chain}}(s) + \gamma \cdot C_{\text{asset}}(s) \Big)$$
   - Menghasilkan JSON terstruktur berisi: `verdict`, `predicted_category`, `kill_chain_stage`, `mitre_tactic_id`, `mitre_technique_id`, `cve_references`, `risk_score`, `risk_level` (`Low`/`Medium`/`High`/`Critical`), `shap_cited_features`, dan `risk_rationale`.

---

## 3. Pertanyaan Riset (RQ1–RQ4)
- **RQ1 (*Multi-Flow Disambiguation*):** Seberapa besar agregasi konteks *multi-flow* memperbaiki akurasi pemetaan MITRE ATT&CK pada kategori serangan yang sebelumnya tertukar (`Backdoor`, `Reconnaissance`, `Shellcode`, `Fuzzers`) dibanding *single-flow* (Paper 11)?
- **RQ2 (*Mitigating RAG Over-Anchoring*):** Apakah *confidence-gated CTI RAG* bersama ringkasan *multi-flow* mampu menghilangkan penurunan spesifisitas `Normal` yang ditemukan pada Paper 11?
- **RQ3 (*Risk Score Calibration & Prioritization*):** Seberapa baik kalibrasi dan daya pisah skor risiko $R(s)$ dalam memprioritaskan serangan berisiko tinggi (mis. `Backdoor`/`Exploits`/`Worms` pada layanan kritis) dibanding urutan probabilitas ML mentah (`p_xgb`)?
- **RQ4 (*Efficiency & Faithfulness*):** Berapa *overhead* latensi/token tambahan dari *multi-flow context* dan bagaimana *SHAP Faithfulness* dibanding Paper 11?

---

## 4. Dataset, Lingkungan & Metrik Evaluasi
- **Dataset:**
  - **Dataset Utama:** `UNSW-NB15` (`unswnb-15/data/UNSW_NB15_testing-set.csv` `175,341` aliran latih/val & `UNSW_NB15_training-set.csv` `82,332` aliran uji) — untuk perbandingan langsung *apple-to-apple* dengan Paper 11.
  - **Dataset Kedua (Validasi Lintas-Topologi):** `CSE-CIC-IDS2018` (`CICDDoS2018/data/`) atau `CIC-IDS2017` (`CICDDoS2017/dataset_ISCX_2017.csv`) yang memiliki *timestamp* dan identitas sesi lebih kaya untuk jendela waktu $\Delta t$.
- **Metrik Evaluasi:**
  - **Deteksi & Disambiguasi:** `MCC`, `Macro-F1`, `Per-Category Recall` (`Backdoor`, `Reconnaissance`, `Shellcode`).
  - **Kualitas CTI:** `MITRE ATT&CK Accuracy` (*Overall* & *Attack-Only*), ketepatan fase *kill-chain*.
  - **Kualitas Risk Assessment:** `NDCG@k` prioritas insiden kritis, pemisahan distribusi skor risiko (`Normal` vs `Low/Medium/High/Critical Attack`), serta `Brier Score` / kalibrasi risiko.
  - **Kognitif & Efisiensi:** `SHAP Faithfulness`, `JSON Parse (%)`, panjang token & latensi per *flow*.

---

## 5. Tahapan Kerja Lengkap (`Step 1` – `Step 6`)

| Tahap | Notebook / Output | Aktivitas Utama |
|---|---|---|
| **Tahap 1 — Multi-Flow Window Builder** | `LLM/notebook12/l12_01.ipynb` | Muat `UNSW-NB15` (+ `CSE-CIC-IDS2018`), bangun jendela konteks *multi-flow* (berbasis jendela waktu / *sliding flow window* & profil layanan), latih baseline `XGBoost` *single-flow* vs *multi-flow*, dan simpan sampel tereskalasi `Gate_C`. |
| **Tahap 2 — CTI & CVE Knowledge Base** | `LLM/notebook12/l12_02.ipynb` | Bangun indeks RAG lokal ringan (MITRE ATT&CK + pemetaan CVE/CWE berbasis layanan/port tanpa kebocoran label) dan uji *confidence-gated retrieval* pada zona `[0.45, 0.90]`. |
| **Tahap 3 — Context-Aware LLM & Risk Engine** | `LLM/notebook12/l12_03.ipynb` | Jalankan LLM (`Gemini` / SLM *open-weights*) pada sampel benchmark terstratifikasi dengan *Session-to-Text + Top-5 TreeSHAP + CTI RAG*, lalu hitung skor risiko $R(s)$ lintas profil kekritisan aset. |
| **Tahap 4 — Evaluasi Gabungan (RQ1–RQ4)** | `LLM/notebook12/l12_04.ipynb` | Bandingkan *Single-Flow Paper 11* vs *Multi-Flow ML-Only* vs *Multi-Flow Hybrid (No CTI)* vs *Context-Aware Hybrid (Full)* pada MCC, MITRE *Attack-Only*, `NDCG@k` risiko, *SHAP Faithfulness*, dan biaya token. |
| **Tahap 5 — Visualisasi & Draf Naskah** | `LLM/paper13.md` & `LLM/figure12/` | Lengkapi tabel hasil riil, buat grafik perbandingan MITRE *Attack-Only* dan kurva prioritas risiko di `LLM/paper13.md`. |
| **Tahap 6 — Konversi LaTeX & Submit** | `LLM/paper12id.tex` / `paper12.tex` | Konversi ke templat LaTeX 1 kolom / target jurnal Scopus Q3/Q2 dan kompilasi via Overleaf. |
