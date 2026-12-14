# Related Work dan Strategi Publikasi Q1: Generative AI/LLM untuk NIDS

## Ringkasan Eksekutif

Penelitian Level 2 harus diposisikan sebagai **kenaikan tingkat masalah**, bukan pengulangan Level 1. Pada Level 1, penggunaan machine learning/deep learning telah dieksplorasi pada: (i) satu dataset, (ii) transfer dua arah antar-dataset, (iii) adversarial training/evasion, dan (iv) federated learning. Oleh karena itu, keempat hal tersebut tidak lagi dapat menjadi klaim kebaruan utama.

Level 2 diarahkan pada pertanyaan yang lebih fundamental: **bagaimana variasi serangan yang dirancang, dipersonalisasi, atau dimodifikasi dengan bantuan Generative AI/LLM mengubah ruang ancaman, validitas data, distribusi fitur, dan ketahanan NIDS; serta bagaimana fenomena tersebut dapat diukur melalui benchmark yang leakage-free, dapat diaudit, dan dapat direplikasi?**

Literatur terbaru menunjukkan bahwa penggunaan LLM untuk klasifikasi, augmentasi data, explainability, dan federated intrusion detection sudah mulai berkembang [27]–[32], sehingga integrasi LLM secara sederhana tidak cukup untuk target Q1. Kebaruan harus berada pada **mekanisme, protokol evaluasi, atau temuan ilmiah** yang tidak tersedia pada Level 1 maupun literatur pembanding. Potensi publikasi tidak dapat dijamin hanya dari judul; kualitas data, validitas generator, baseline kuat, ablation, multi-seed, analisis statistik, dan keterbukaan protokol akan menjadi penentu.

## 1. Batas Tegas antara Level 1 dan Level 2

| Aspek | Level 1 yang telah dikerjakan | Level 2 yang diusulkan | Implikasi terhadap kebaruan |
|---|---|---|---|
| Peran AI | ML/DL sebagai mesin klasifikasi NIDS | GenAI/LLM sebagai pembentuk skenario, variasi, atau transformasi serangan | LLM bukan sekadar classifier tambahan |
| Dataset | Single-dataset dan dua arah cross-dataset | Generator shift, unseen generative variant, dan validitas lintas-domain | Cross-dataset menjadi instrumen, bukan kontribusi tunggal |
| Adversarial | Adversarial training dan evasion konvensional | Variasi yang dirancang/dioptimalkan secara generatif dengan provenance yang dapat diaudit | Harus dibedakan dari perturbasi adversarial biasa |
| Federated learning | Federated NIDS dan data non-IID | Federated NIDS yang merespons provenance, ketidakpastian, dan risiko variasi generatif | FedAvg/FedProx saja tidak bernilai kebaruan |
| XAI | Penjelasan model dan fitur penting | Diagnosis attribution drift akibat proses generatif | XAI menjadi alat untuk menguji mekanisme kegagalan |
| Evaluasi | Metrik deteksi | Benchmark validitas, robustness, transfer, biaya, dan auditabilitas | Kontribusi bergeser dari skor akurasi ke bukti ilmiah |

### 1.1 Definisi Operasional Level 2

**Serangan yang dihasilkan atau dimodifikasi GenAI/LLM** adalah variasi skenario atau representasi trafik yang proses pembentukan, pemilihan atribut, personalisasi, atau modifikasinya dibantu model generatif. LLM tidak harus menghasilkan paket jaringan mentah. Dalam rancangan yang lebih aman dan dapat direproduksi, LLM menghasilkan **rencana transformasi semantik tingkat tinggi** atau parameter terstruktur, kemudian penerjemah berbasis skema mengubahnya menjadi variasi fitur/flow yang dibatasi.

GenAI dapat mencakup LLM, GAN, VAE, diffusion model, model generatif tabular, atau kombinasi LLM dengan generator terstruktur. LLM tidak digunakan untuk mengeksekusi serangan nyata, membuat malware operasional, atau memberi instruksi ofensif. Semua keluaran melewati validator jaringan, dan eksperimen dilakukan pada data sintetis, simulator, atau replay terisolasi.

## 2. Bukti Literatur dan Risiko Overlap

Penelitian tentang foundation model dan LLM untuk intrusion detection telah mulai mengevaluasi klasifikasi few-shot pada data tabular dan jaringan [27], [28]. LLM-based augmentation juga telah dikaji dalam kaitannya dengan stabilitas temporal dan skala data [29]. Artinya, “menggunakan LLM untuk augmentasi” saja berisiko dianggap incremental.

Pada sisi federated learning, penelitian telah membahas synthetic-data explainability, federated GAN pada data non-IID, dan federated framework yang menggunakan explainability berbasis LLM [30], [31], [36]. Selain itu, arah zero-shot federated IDS dengan semantic disagreement dan trust-aware aggregation juga telah muncul [32]. Karena itu, Judul 3 tidak boleh berhenti pada kombinasi “LLM + federated learning + non-IID”; perlu ada mekanisme baru, misalnya **provenance-conditioned trust gate**, **uncertainty-guided client quarantine**, atau **verifiable guardrail**.

Kajian stress test LLM versus ML di bawah distribution shift dan adversarial evasion juga memperlihatkan bahwa perbandingan model saja tidak memadai [33]. Kontribusi Q1 harus menguji penyebab kegagalan, bukan sekadar melaporkan bahwa satu model memiliki F1 lebih tinggi.

## 3. Peringkat Potensi Q1

| Peringkat | Arah | Potensi bersyarat | Risiko utama | Keputusan |
|---|---|---:|---|---|
| 1 | Judul 3: provenance-aware robust federated NIDS | Sangat tinggi | Overlap dengan federated GAN, trust-aware FL, dan zero-shot federated IDS | **Go bersyarat** jika mekanisme trust/uncertainty benar-benar baru |
| 2 | Judul 1: generative-aware leakage-free benchmark dan XAI diagnosis | Tinggi | Berisiko dianggap hanya pipeline evaluasi jika tidak menghasilkan temuan mekanistik | **Go paling aman** bila benchmark dan diagnosis menjadi kontribusi utama |
| 3 | Judul 2: LLM robustness benchmark dan few-shot adaptation | Menengah–tinggi | Overlap dengan LLM classification/augmentation dan biaya validasi skenario | **Go bersyarat** setelah digeser dari “generator” menjadi benchmark robustness |

Peringkat tersebut adalah penilaian strategis, bukan jaminan penerimaan. Untuk tesis atau proyek dengan sumber daya terbatas, Judul 1 paling realistis. Untuk peluang novelty tertinggi dengan risiko implementasi lebih besar, Judul 3 lebih agresif. Judul 2 paling cocok sebagai studi benchmark atau komponen eksperimen pendukung Judul 1.

## 4. Kriteria Minimum agar Layak Ditargetkan ke Q1

1. **Kontribusi ilmiah eksplisit:** jelaskan mekanisme baru atau temuan baru, bukan hanya integrasi library/model.
2. **Generator yang dapat diaudit:** simpan prompt template, schema, seed, versi model, aturan validator, dan provenance setiap variasi.
3. **Leakage-free sejak awal:** split berdasarkan grup/sesi/waktu sebelum normalisasi, augmentasi, pemetaan fitur, dan pembentukan variasi.
4. **Benchmark multi-kondisi:** data asli, variasi aturan tetap, variasi GenAI, variasi tervalidasi, dan unseen generative variants.
5. **Baseline kuat:** ML/DL Level 1, robust baseline, model foundation/LLM pembanding jika relevan, dan metode yang paling dekat dari literatur.
6. **Ablation lengkap:** lepaskan generator, validator, provenance, semantic mapping, trust gate, atau uncertainty gate satu per satu.
7. **Replikasi:** minimal lima seed, beberapa prompt/template, beberapa episode few-shot, serta interval kepercayaan dan ukuran efek.
8. **Validasi eksternal:** dua dataset bukan lagi klaim novelty, tetapi bukti robustness; bila memungkinkan tambahkan dataset ketiga, data temporal, atau simulator terkontrol.
9. **Metrik lebih luas dari akurasi:** Macro-F1, balanced accuracy, FPR/FNR, AUPRC, robustness gap, validity rate, novelty/diversity, attribution drift, latency, komunikasi, dan biaya komputasi.
10. **Analisis kegagalan:** identifikasi kapan variasi generatif valid secara statistik tetapi tidak valid secara jaringan, dan kapan NIDS gagal karena pergeseran semantik.

## 5. Arah Kontribusi yang Direkomendasikan

### 5.1 Judul 1 — Benchmark dan Diagnosis

Kebaruan utama diarahkan pada **Generative-Aware Leakage-Free NIDS Benchmark**: protokol untuk mengisolasi pengaruh generator, validitas jaringan, provenance, dan domain shift. XAI tidak hanya menampilkan fitur penting, tetapi digunakan untuk menguji apakah attribution drift memprediksi kegagalan transfer.

### 5.2 Judul 2 — Robustness Benchmark, Bukan Sekadar Generator

Kebaruan utama diarahkan pada **LLM-driven robustness stress test** dengan zero-shot dan few-shot adaptation pada skenario yang belum pernah dilihat. Fokusnya bukan membuktikan bahwa LLM dapat menghasilkan teks atau data, melainkan mengukur hubungan antara kualitas semantic mapping, validitas variasi, jumlah label, dan pemulihan deteksi.

### 5.3 Judul 3 — Mekanisme Trust dan Uncertainty

Kebaruan utama diarahkan pada **provenance-aware trust-gated federated NIDS**. Setiap klien tidak hanya dinilai berdasarkan update model, tetapi juga berdasarkan sumber variasi generatif, validitas trafik, ketidakpastian prediksi, dan konsistensi penjelasan. Agregasi menjadi adaptif terhadap risiko variasi, bukan sekadar FedAvg atau trimmed mean.

## 6. Tiga Judul yang Telah Dipertajam

### Judul 1

**Generative-Aware Leakage-Free Benchmark dan XAI Diagnosis untuk Menguji Generalisasi NIDS terhadap Variasi Serangan Siber Berbasis LLM**

### Judul 2

**LLM-Driven Robustness Stress Testing dan Few-Shot Adaptation NIDS terhadap Variasi Serangan Generatif yang Belum Terlihat**

### Judul 3

**Provenance-Aware Trust-Gated Federated NIDS untuk Menghadapi Variasi Serangan Berbasis LLM pada Distribution Shift Non-IID**

## 7. Rekomendasi Keputusan Riset

Rekomendasi utama adalah menjadikan Judul 1 sebagai jalur publikasi paling realistis karena langsung memanfaatkan aset Level 1 tanpa mengulang klaimnya. Dataset CIC-DDoS2018 dan UNSW-NB15 dipertahankan sebagai domain uji, tetapi kontribusinya harus berupa benchmark generative-aware dan diagnosis mekanistik.

Judul 2 digunakan apabila tersedia akses ke LLM/generator dan validator yang memadai. Judul ini sebaiknya tidak diposisikan sebagai “LLM membuat serangan”, melainkan sebagai **benchmark defensif terhadap distribution shift yang dipicu proses generatif**.

Judul 3 dapat menjadi target dengan upside tertinggi, tetapi harus dikerjakan setelah mekanisme provenance, trust, dan uncertainty dirumuskan secara formal. Federated learning, non-IID, dan adversarial training dari Level 1 hanya menjadi baseline atau lingkungan pengujian.

## 8. Pergeseran Fokus Level 2: Tema 3 dan Tema 4

Berdasarkan hasil penyaringan literatur yang telah dilakukan, fokus Level 2 digeser dari sekadar meningkatkan akurasi deteksi menuju dua lapisan lanjutan. **Tema 3** mengubah keluaran deteksi berbasis Federated Learning (FL) menjadi informasi ancaman yang memiliki konteks, penjelasan, penilaian risiko, dan rekomendasi keputusan. **Tema 4** menggunakan keluaran tersebut untuk menjalankan mitigasi atau pemulihan secara otomatis, tetapi tetap dibatasi kebijakan keamanan, tingkat risiko, ketidakpastian, serta batas kewenangan manusia.

Pergeseran ini penting karena Level 1 telah mencakup single-dataset, cross-dataset, adversarial training/evasion, dan Federated Learning. Dengan demikian, FL pada Level 2 diperlakukan sebagai **lapisan deteksi dan pembelajaran kolaboratif yang sudah tersedia**, bukan sebagai satu-satunya novelty. Novelty berikutnya harus terletak pada transformasi alert menjadi keputusan yang dapat diaudit dan pada mekanisme respons otonom yang aman.

### 8.1 Posisi penelitian terhadap Level 1

| Lapisan | Fungsi | Keluaran utama | Peran FL dari Level 1 |
|---|---|---|---|
| 1. Deteksi terdistribusi | Mengidentifikasi anomali atau serangan pada tiap domain/klien | Label, probabilitas, dan telemetry teragregasi | Fondasi yang dipertahankan |
| 2. Explainable threat analysis | Menjelaskan alasan alert dan fitur/kejadian yang berkontribusi | Explanation, attribution, attack type, dan confidence | Masukan untuk interpretasi lintas klien |
| 3. Threat context | Menghubungkan alert dengan aset, waktu, taktik, teknik, dan indikator kompromi | Threat context dan event correlation | Memanfaatkan pengetahuan lokal tanpa membuka data mentah |
| 4. Risk assessment | Menilai dampak, kemungkinan, ketidakpastian, dan prioritas insiden | Risk score, severity, dan confidence interval | Menggunakan keluaran model dan konteks global |
| 5. Policy gate | Memeriksa apakah tindakan diizinkan, proporsional, dan aman | Allow, deny, simulate, atau escalate | Menjadi batas sebelum tindakan otonom |
| 6. Autonomous response/recovery | Menjalankan containment, orchestration, atau recovery terkontrol | Playbook, aksi mitigasi, rollback, dan audit trail | Menutup siklus dari deteksi ke tindakan |

Alur konseptual yang direkomendasikan adalah:

**FL-NIDS → XAI/LLM threat interpretation → threat-context enrichment → risk assessment → policy and authority gate → human approval atau autonomous response → recovery and feedback.**

LLM tidak ditempatkan sebagai pelaksana serangan. LLM hanya menghasilkan interpretasi, pemetaan semantik, ringkasan, atau kandidat playbook yang kemudian diperiksa oleh validator berbasis skema, aturan kebijakan, simulator, dan mekanisme audit. Prinsip ini konsisten dengan batas keselamatan yang telah ditetapkan pada rancangan Level 2 sebelumnya.

## 9. Sepuluh Paper yang Paling Dekat dengan Tema 3 dan Tema 4

Shortlist berikut disusun dari korpus pencarian Tema 3, Tema 4, dan pencarian tambahan untuk survey/review. Paper dibedakan menjadi **primer langsung**, **primer sebagai jembatan metodologis**, dan **survey/review pendukung**. Sepuluh paper utama di bawah ini merupakan paper primer atau framework; daftar survey/review dipisahkan pada Bagian 10 agar statusnya tidak tercampur.

| No. | Tema | Paper | Status awal | Hubungan dengan FL-NIDS | Kontribusi yang relevan |
|---:|---|---|---|---|---|
| 1 | Tema 3 | [An adaptive federated learning framework with tenant-aware non-IID partitioning and LLM-narrated explainability for multi-tenant cloud intrusion detection](https://doi.org/10.1007/s10791-026-10366-9) | Primer; metadata berasal dari hasil pencarian SciSpace, DOI belum ditemukan pada pemeriksaan Crossref | Langsung | Menggabungkan FL, tenant-aware non-IID, dan narasi LLM untuk menjelaskan alert pada cloud multi-tenant | Menjadi contoh paling dekat untuk lapisan interpretasi alert, tetapi novelty Level 2 harus melampaui sekadar narasi |
| 2 | Tema 3 | [ZTA-FedIDS: A Zero-Trust Architecture-Integrated Federated Intrusion Detection System with Explainable AI for Enterprise Network Cybersecurity](https://doi.org/10.5281/zenodo.19533865) | Primer/preprint atau record repository; status venue perlu diverifikasi sebelum sitasi jurnal | Langsung | Menghubungkan Zero Trust, FL, XAI, dan analisis ancaman enterprise | Menunjukkan bahwa penjelasan dan trust posture dapat dipasang setelah deteksi terdistribusi |
| 3 | Tema 3 | [Federated Large Language Models for Distributed Cyber Attack Classification](https://doi.org/10.1109/icaiset66439.2026.11541717) | Primer konferensi; metadata berasal dari hasil pencarian, DOI belum ditemukan pada pemeriksaan Crossref | Langsung | Memanfaatkan LLM federatif dan retrieval-augmented context untuk klasifikasi serangan | Relevan untuk semantic threat mapping, tetapi klasifikasi saja belum sama dengan decision intelligence |
| 4 | Tema 3 | [Federated LLM-Based SIEM with Meta-Model Aggregation: Enabling Collaborative, Scalable, and Privacy-Preserving Threat Detection](https://doi.org/10.1109/iicai70155.2026.11620661) | Primer konferensi; metadata berasal dari hasil pencarian, DOI belum ditemukan pada pemeriksaan Crossref | Langsung | Mengarahkan keluaran deteksi federatif ke SIEM berbasis LLM dan taksonomi MITRE ATT&CK | Menjadi jembatan menuju korelasi event, threat context, dan interoperabilitas SIEM |
| 5 | Tema 3 | [Synergizing Explainable AI and Federated Learning for Proactive Information Security: A Novel Framework for Zero-Day Threat Detection](https://doi.org/10.56334/ecosbankfincyber/8.1.1) | Primer jurnal; metadata dan abstrak terdaftar pada Crossref | Langsung | Menggabungkan FL, transformer, SHAP, dan feedback loop untuk alert yang dapat dijelaskan | Mendukung rancangan XAI dan feedback, tetapi klaim kinerja perlu diuji ulang secara independen |
| 6 | Tema 4 | [A Federated Deep Learning Framework for Precise IoT Intrusion Detection and Reinforcement-based Automated Cyber Response](https://doi.org/10.22266/ijies2026.0930.32) | Primer jurnal; metadata terdaftar pada Crossref | Langsung | Menghubungkan deteksi federatif IoT dengan respons otomatis berbasis reinforcement learning | Paper paling dekat untuk rantai deteksi FL → tindakan otomatis; celahnya adalah policy gate, uncertainty, dan auditabilitas |
| 7 | Tema 4 | [Autonomous AI-Driven Security Operations Centers (Autonomous SOC): Agentic Orchestration, Real-Time Incident Response, and Multi-Agent Defensive Playbooks](https://doi.org/10.5281/zenodo.23340239) | Primer/framework repository; DOI belum ditemukan pada pemeriksaan Crossref | Jembatan metodologis | Menggunakan agentic orchestration dan multi-agent playbook untuk respons insiden | Menyediakan konsep orchestration, tetapi perlu dihubungkan dengan keluaran FL-NIDS dan pembatas kebijakan yang terukur |
| 8 | Tema 4 | [Agentic AI for Proactive Cyber-Resilience in Multi-Cloud Environments: Autonomous Threat Detection, Response, and Adaptive Defense Posturing](https://doi.org/10.38124/ijisrt/25jul1821) | Primer jurnal; halaman jurnal resmi memuat judul, penulis, volume/issue, DOI, dan abstrak | Langsung/jembatan | Mengusulkan federated agentic AI, threat hunting, dynamic playbooks, RL, XAI, dan adaptive defense pada multi-cloud | Sangat dekat dengan integrasi FL dan respons; hasil numerik pada abstrak harus dianggap klaim penulis sampai direplikasi |
| 9 | Tema 4 | [SecOps-Agent: Policy-Grounded LLM-Assisted Security Incident Response for Production Environments](https://doi.org/10.1109/ccsb71176.2026.11716348) | Primer konferensi; metadata berasal dari hasil pencarian, DOI belum ditemukan pada pemeriksaan Crossref | Jembatan metodologis | Menempatkan policy-grounding engine, RBAC, dan validasi playbook sebelum tindakan LLM | Sangat penting untuk merumuskan policy gate dan batas kewenangan pada Tema 4 |
| 10 | Tema 4 | [Agentic SABRE: An Uncertainty-Aware Neuro-Symbolic Multi-Agent Framework for Adaptive Ransomware Detection](https://doi.org/10.48550/arXiv.2607.04292) | Preprint arXiv; record arXiv terverifikasi dan dikirim 5 Juli 2026 | Jembatan metodologis | Menggabungkan bukti semantik dan perilaku, Monte Carlo Dropout, risk threshold, uncertainty budget, containment, dan eskalasi manusia | Menjadi referensi paling dekat untuk ransomware response yang mempertimbangkan uncertainty dan human-in-the-loop |

### 9.1 Interpretasi shortlist

Tema 3 menunjukkan pola bahwa FL mulai dipasangkan dengan XAI, LLM, SIEM, Zero Trust, dan pemetaan MITRE ATT&CK. Namun, sebagian besar kontribusi masih berada pada interpretasi atau klasifikasi alert. Masih terbuka ruang untuk menguji apakah explanation yang dihasilkan benar-benar faithful, stabil antar-klien, berguna bagi risk assessment, dan mampu memperbaiki keputusan analis [37]–[41].

Tema 4 memperlihatkan pergeseran dari deteksi menuju tindakan: reinforcement-based response, agentic SOC, cyber-resilience, policy-grounded response, dan ransomware triage. Akan tetapi, pendekatan tersebut belum otomatis menyelesaikan integrasi dengan FL-NIDS. Masalah yang harus dijawab adalah bagaimana mengubah probabilitas dan explanation dari klien federatif menjadi aksi yang aman ketika telemetry tidak lengkap, model tidak pasti, kebijakan antar-domain berbeda, atau tindakan memiliki dampak operasional yang tinggi [42]–[46].

## 10. Paper Survey/Review yang Dapat Menjadi Landasan

Survey/review berikut tidak dihitung sebagai pengganti sepuluh paper utama, tetapi digunakan untuk membangun kerangka teori dan memetakan gap.

| No. | Paper survey/review | Status dan kegunaan |
|---:|---|---|
| 1 | [Federated Learning Meets Explainable AI: A Comprehensive Review and Roadmap for Privacy-Preserving Cybersecurity](https://doi.org/10.1109/ic3ecsbhi67834.2026.11469080) | Review/proceedings article; metadata Crossref terverifikasi sebagai paper IEEE IC3ECSBHI 2026, pp. 911–916. Berguna untuk hubungan FL–XAI dan privacy-preserving cybersecurity [47]. |
| 2 | [Emerging Artificial Intelligence Models in Cybersecurity: A Systematic Analysis of Applications, Challenges and Future Directions](https://doi.org/10.21275/sr26711182324) | Artikel systematic analysis; metadata Crossref terverifikasi sebagai artikel IJSR 2026, pp. 933–946. Berguna untuk cakupan LLM, XAI, threat intelligence, dan tantangan implementasi [48]. |
| 3 | [Post-quantum Federated Learning: Secure And Scalable Threat Intelligence For Collaborative Cyber Defense](https://arxiv.org/abs/2603.07726v1) | Preprint arXiv; digunakan sebagai jembatan untuk privacy-preserving threat-intelligence sharing, bukan sebagai bukti kesiapan operasional [49]. |
| 4 | [Orchestrating Collaborative Cybersecurity: A Secure Framework for Distributed Privacy-Preserving Threat Intelligence Sharing](https://arxiv.org/abs/2209.02676) | Preprint/framework; relevan untuk mekanisme kolaborasi dan berbagi threat intelligence, tetapi tidak secara langsung menyelesaikan autonomous response berbasis FL-NIDS [50]. |

Catatan penting: hasil pencarian sebelumnya juga menemukan beberapa judul review lain, seperti *From CNNs to LLMs* dan *Federated Explainable AI–Driven Cybersecurity Decision Support Architecture*. Karena metadata venue, tahun, atau DOI-nya belum lengkap pada sumber yang tersedia, judul tersebut sebaiknya dipakai sebagai petunjuk pencarian lanjutan, bukan sebagai referensi final tanpa verifikasi tambahan.

## 11. Research Gap dari FL-Based Detection menuju Tema 3 dan Tema 4

| Gap | Kondisi literatur yang ditemukan | Arah kontribusi penelitian |
|---|---|---|
| Alert belum menjadi threat intelligence terstruktur | Sebagian paper menggunakan LLM untuk narasi atau klasifikasi, tetapi belum selalu membentuk objek ancaman yang konsisten, ter-grounding, dan dapat diaudit | Rancang schema threat object yang memuat asset, event, tactic/technique, evidence, confidence, impact, dan provenance |
| Explanation belum terhubung formal dengan risk assessment | XAI umumnya dipakai untuk feature attribution atau justifikasi alert | Uji apakah faithfulness, stability, dan attribution drift dapat memengaruhi risk score dan prioritas tindakan |
| Konteks lintas klien belum terintegrasi aman | FL menjaga data lokal, tetapi keputusan global membutuhkan korelasi lintas domain | Gunakan federated context aggregation atau secure summary exchange tanpa berbagi raw telemetry |
| Respons otomatis belum memiliki batas kewenangan yang eksplisit | Reinforcement learning dan agentic AI dapat memilih tindakan, tetapi risiko runaway action tetap ada | Bangun policy gate berbasis RBAC/ABAC, severity, uncertainty budget, blast radius, dan approval level |
| Ketidakpastian belum menjadi pengendali otonomi | Beberapa framework mulai memakai uncertainty untuk triage, tetapi belum terhubung dengan FL-NIDS | Jadikan uncertainty dan calibration sebagai syarat autonomous action, bukan hanya metrik tambahan |
| Recovery ransomware belum menutup loop pembelajaran | Ransomware response sering berhenti pada detection atau containment | Tambahkan checkpoint, immutable backup validation, rollback, recovery verification, dan post-incident feedback |
| Evaluasi masih terfragmentasi | Deteksi, explanation, response, dan recovery sering diukur secara terpisah | Bangun evaluasi end-to-end: detection utility, explanation quality, decision utility, response safety, latency, recovery success, dan audit completeness |
| Validasi keselamatan dan auditabilitas masih terbatas | LLM/agent dapat menghasilkan playbook yang tidak sesuai kebijakan atau konteks | Gunakan structured output, deterministic validator, sandbox/simulator, provenance log, dan human override |

Gap utama yang paling layak dijadikan kontribusi tesis adalah **belum matangnya rantai end-to-end dari keluaran FL-NIDS menuju keputusan respons yang ter-grounding, risk-aware, policy-constrained, uncertainty-aware, dan dapat diaudit**. Pernyataan ini harus dipahami sebagai gap pada korpus yang ditemukan, bukan klaim absolut bahwa tidak ada penelitian lain di seluruh literatur.

## 12. Rancangan Arah Penelitian yang Direkomendasikan

### 12.1 Opsi utama: Tema 3 sebagai inti kontribusi

Judul kerja yang direkomendasikan:

**Federated Threat Intelligence and Risk-Aware Decision Support with LLM-Enhanced Explainability for Network Intrusion Detection**

Input sistem adalah alert, probabilitas, explanation, metadata aset, dan ringkasan lokal dari FL-NIDS. Modul LLM tidak menerima kebebasan penuh untuk mengarang konteks; ia harus menghasilkan objek terstruktur yang dipetakan ke taksonomi serangan, evidence, tingkat keyakinan, dan kandidat risiko. Threat context kemudian diperkaya menggunakan knowledge base yang dapat dilacak, misalnya MITRE ATT&CK atau taxonomy internal. Risk engine menghitung severity dan uncertainty, sedangkan analis dapat memeriksa evidence sebelum tindakan diteruskan ke Tema 4.

Metrik minimum meliputi Macro-F1 atau balanced accuracy pada lapisan deteksi, faithfulness dan stability pada XAI, ketepatan threat mapping, calibration error, risk-ranking quality, analyst decision utility, latency, dan audit completeness. Novelty tidak boleh diklaim dari penggunaan LLM semata, tetapi dari mekanisme grounding, evaluasi explanation-to-risk, dan pengukuran manfaat keputusan.

### 12.2 Opsi lanjutan: Tema 4 sebagai respons aman

Judul kerja yang direkomendasikan:

**Policy- and Uncertainty-Constrained Autonomous Cyber Response over Federated NIDS Alerts**

Modul respons menerima threat object dan risk score dari Tema 3. Policy gate memeriksa jenis aksi, target, severity, uncertainty, blast radius, role, serta kebutuhan human approval. Aksi berisiko rendah dapat dilakukan otomatis pada simulator atau sandbox; aksi berisiko tinggi harus di-*dry-run*, disimulasikan, atau dieskalasikan. Untuk ransomware, eksperimen dapat menguji containment, host isolation, backup verification, rollback, dan pemulihan layanan pada lingkungan terisolasi, tanpa menjalankan ransomware nyata.

Metrik minimum meliputi response latency, containment success, false action rate, unsafe-action rate, policy violation rate, escalation precision, recovery success, recovery time, service disruption, dan kelengkapan audit trail. Uncertainty budget harus menjadi variabel eksperimen utama, bukan hanya deskripsi arsitektur.

### 12.3 Urutan pengerjaan yang realistis

1. Pertahankan FL-NIDS Level 1 sebagai baseline deteksi dan keluaran probabilistik.
2. Bangun schema alert dan threat object yang konsisten.
3. Tambahkan XAI dan LLM untuk interpretasi yang ter-grounding serta dapat dilacak.
4. Validasi threat context, risk score, calibration, dan manfaat keputusan sebelum mengaktifkan respons.
5. Implementasikan policy gate dan simulator tindakan.
6. Uji autonomous response pada tindakan low-risk, kemudian uji high-risk hanya melalui approval atau sandbox.
7. Tambahkan skenario ransomware recovery dengan backup/checkpoint terisolasi dan evaluasi pemulihan.
8. Laporkan ablation: tanpa XAI, tanpa grounding, tanpa policy gate, tanpa uncertainty gate, dan tanpa human-in-the-loop.

## 13. Catatan Verifikasi Bibliografis

Pemeriksaan metadata menunjukkan bahwa paper [41] dan [42] memiliki record Crossref yang memuat judul, penulis, tanggal publikasi, dan venue. Paper [46] memiliki record arXiv publik yang memuat judul, penulis, tanggal pengiriman, abstrak, kategori keamanan komputer, serta DOI arXiv. Paper [44] memiliki halaman jurnal resmi yang memuat metadata publikasi dan abstrak. Untuk paper [37]–[40], [43], dan [45], DOI tercantum pada hasil pencarian atau record SciSpace, tetapi tidak ditemukan pada pemeriksaan Crossref yang dilakukan pada tahap ini; status venue dan versi finalnya harus diverifikasi kembali melalui penerbit sebelum digunakan sebagai sitasi final dalam manuskrip.

Oleh karena itu, sepuluh paper tersebut layak dipakai sebagai **shortlist kerja untuk merancang state of the art**, tetapi tidak semuanya boleh langsung disebut sebagai paper jurnal bereputasi, paper Scopus, atau paper Q1/Q2. Status indeksasi, peer review, kuartil, dan versi publikasi harus diperiksa terpisah pada sumber resmi penerbit dan Scopus/SCImago.

## References

[27] P. García, J. de Curtò, and I. de Zarzà, “Foundation Models for Tabular Intrusion Detection: Evaluating TabPFN and LLM Few-Shot Classification on IoT Network Security,” 2025, doi: 10.1109/fllm67465.2025.11391169.

[28] N. Ibrahim and R. Kashef, “Evaluating Few-Shot Large Language Models for Intrusion Detection in Smart Grid Communication Systems,” 2026, doi: 10.1109/syscon66367.2026.11503561.

[29] J. Lee and H.-C. Kim, “Scale, Structure, and Stability: When Does LLM-Based Data Augmentation Improve Temporal Robustness in Web Intrusion Detection?,” *Electronics*, vol. 15, no. 7, 2026, doi: 10.3390/electronics15071344.

[30] R. Kalakoti, H. Bahşi, and S. Nõmm, “Synthetic Data-Driven Explainability for Federated Learning-Based Intrusion Detection System,” *IEEE Internet of Things Journal*, vol. 13, no. 4, pp. 5918–5944, 2025, doi: 10.1109/jiot.2025.3633946.

[31] Z. Sharmin *et al.*, “Divergence-Regularized Federated GANs for Effective Cyber-Attack Detection on Non-IID and Unlabeled Edge Activity Data,” *IEEE Transactions on Industrial Informatics*, vol. 22, no. 6, pp. 5004–5014, 2026, doi: 10.1109/tii.2026.3666264.

[32] S. Jamshidi *et al.*, “Tri-LLM Cooperative Federated Zero-Shot Intrusion Detection with Semantic Disagreement and Trust-Aware Aggregation,” 2026, doi: 10.48550/arXiv.2602.00219.

[33] M. E. Atif and M. Ali, “A Three-Axis Stress Test of LLM vs Classical ML for Network Intrusion Detection under Distribution Shift and Adversarial Evasion,” 2026, doi: 10.48550/arXiv.2609.13511.

[34] R. Shettar, R. Coelho, and S. S. Veerasagar, “Synapse: Synthetic Network-Traffic Agent Pipeline for Federated Edge Security,” 2026, doi: 10.1109/access.2026.3718464.

[35] J. Liu *et al.*, “Generative AI and Federated Learning for Intrusion Detection Systems: A Survey,” 2026, doi: 10.48550/arXiv.2607.01305.

[36] S. L. Done and S. R. K. Tummalapalli, “An Adaptive Federated Learning Framework with Tenant-Aware Non-IID Partitioning and LLM-Narrated Explainability for Multi-Tenant Cloud Intrusion Detection,” 2026, doi: 10.1007/s10791-026-10366-9.

[7] M. A. Ferrag *et al.*, “Generative AI and Large Language Models for Cyber Security: All Insights You Need,” 2024, doi: 10.48550/arXiv.2405.12750.

[13] S. Girhepuje, A. Verma, and G. Raina, “A Survey on Offensive AI Within Cybersecurity,” 2024, doi: 10.48550/arXiv.2410.03566.

[22] Y. Yiğit *et al.*, “Review of Generative AI Methods in Cybersecurity,” 2024, doi: 10.48550/arXiv.2403.08701.

[37] S. L. Done and S. R. K. Tummalapalli, “An adaptive federated learning framework with tenant-aware non-IID partitioning and LLM-narrated explainability for multi-tenant cloud intrusion detection,” vol. 29, no. 1, 2026, doi: 10.1007/s10791-026-10366-9. Metadata berasal dari record pencarian SciSpace; DOI belum ditemukan pada pemeriksaan Crossref tahap ini.

[38] S. R. P. R. Baddipadiga, “ZTA-FedIDS: A Zero-Trust Architecture-Integrated Federated Intrusion Detection System with Explainable AI for Enterprise Network Cybersecurity,” 2026, doi: 10.5281/zenodo.19533865. Record repository/DOI perlu diverifikasi kembali untuk status venue dan peer review.

[39] S. Abbas and A. Sultana, “Federated Large Language Models for Distributed Cyber Attack Classification,” pp. 1–6, 2026, doi: 10.1109/icaiset66439.2026.11541717. Metadata berasal dari hasil pencarian; DOI belum ditemukan pada pemeriksaan Crossref tahap ini.

[40] M. GanjKhani and A. Shameli-Sendi, “Federated LLM-Based SIEM with Meta-Model Aggregation: Enabling Collaborative, Scalable, and Privacy-Preserving Threat Detection,” pp. 1–6, 2026, doi: 10.1109/iicai70155.2026.11620661. Metadata berasal dari hasil pencarian; DOI belum ditemukan pada pemeriksaan Crossref tahap ini.

[41] J. A. Al-Mohamad, “Synergizing Explainable AI and Federated Learning for Proactive Information Security: A Novel Framework for Zero-Day Threat Detection,” *ECOSOCIAL Studies: banking, finance and cybersecurity*, vol. 8, no. 1, pp. 1–13, 2026, doi: 10.56334/ecosbankfincyber/8.1.1. Metadata judul, penulis, tanggal, venue, halaman, dan ISSN tercatat pada Crossref.

[42] A. G. Hilal and N. T. Obeis, “A Federated Deep Learning Framework for Precise IoT Intrusion Detection and Reinforcement-based Automated Cyber Response,” *International Journal of Intelligent Engineering and Systems*, vol. 19, no. 9, pp. 628–644, 2026, doi: 10.22266/ijies2026.0930.32. Metadata judul, penulis, venue, halaman, dan ISSN tercatat pada Crossref.

[43] Shashank, R. Kumar, E. R. Babu Buri, V. Shrivastava, and A. Pandey, “Autonomous AI-Driven Security Operations Centers (Autonomous SOC): Agentic Orchestration, Real-Time Incident Response, and Multi-Agent Defensive Playbooks,” 2026, doi: 10.5281/zenodo.23340239. Metadata berasal dari hasil pencarian; DOI belum ditemukan pada pemeriksaan Crossref tahap ini.

[44] R. K. Pal, T. Desai, J. Singh, and H. R. T. Karatapu, “Agentic AI for Proactive Cyber-Resilience in Multi-Cloud Environments: Autonomous Threat Detection, Response, and Adaptive Defense Posturing,” *International Journal of Innovative Science and Research Technology*, vol. 10, no. 7, 2025, doi: 10.38124/ijisrt/25jul1821. Metadata dan abstrak diperiksa pada halaman jurnal resmi.

[45] W.-R. Ma, W.-R. Cai, T.-Y. Yu, S.-R. Pi, and H.-Y. Wang, “SecOps-Agent: Policy-Grounded LLM-Assisted Security Incident Response for Production Environments,” pp. 344–350, 2026, doi: 10.1109/ccsb71176.2026.11716348. Metadata berasal dari hasil pencarian; DOI belum ditemukan pada pemeriksaan Crossref tahap ini.

[46] H. Kabuye, B. Issac, and J. Neera, “Agentic SABRE: An Uncertainty-Aware Neuro-Symbolic Multi-Agent Framework for Adaptive Ransomware Detection,” arXiv preprint arXiv:2607.04292, 2026, doi: 10.48550/arXiv.2607.04292. Record arXiv memuat tanggal pengiriman 5 Juli 2026, abstrak, kategori cs.AI dan cs.CR, serta versi publik v1.

[47] A. Ghosh, S. Jaiswal, G. Bhatnagar, R. Dobriyal, N. Tyagi, and R. S. Kurmi, “Federated Learning Meets Explainable AI: A Comprehensive Review and Roadmap for Privacy-Preserving Cybersecurity,” in *2026 2nd International Conference on Cognitive Computing in Engineering, Communications, Sciences and Biomedical Health Informatics (IC3ECSBHI)*, pp. 911–916, 2026, doi: 10.1109/ic3ecsbhi67834.2026.11469080. Crossref mencatatnya sebagai proceedings article IEEE.

[48] A. K. Srivastava, A. Verma, and R. Kumar, “Emerging Artificial Intelligence Models in Cybersecurity: A Systematic Analysis of Applications, Challenges and Future Directions,” *International Journal of Science and Research (IJSR)*, pp. 933–946, 2026, doi: 10.21275/sr26711182324. Metadata judul, penulis, venue, halaman, ISSN, dan tipe journal-article tercatat pada Crossref.

[49] P. Nayak, G. Thiyagarajan, R. Mishra, and V. Bist, “Post-quantum Federated Learning: Secure And Scalable Threat Intelligence For Collaborative Cyber Defense,” arXiv preprint, 2026, available: https://arxiv.org/abs/2603.07726v1.

[50] “Orchestrating Collaborative Cybersecurity: A Secure Framework for Distributed Privacy-Preserving Threat Intelligence Sharing,” arXiv preprint arXiv:2209.02676, 2022, doi: 10.48550/arXiv.2209.02676.
