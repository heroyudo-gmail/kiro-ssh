# Lima Judul dan Abstrak Penelitian Level 2

## Posisi Penelitian

Lima judul berikut dirancang sebagai kelanjutan penelitian Level 1 berbasis Federated Learning untuk Network Intrusion Detection Systems (FL-NIDS). Federated Learning, cross-dataset, adversarial training, dan peningkatan akurasi tidak dijadikan novelty utama karena telah tercakup pada Level 1. Fokus Level 2 digeser ke transformasi alert menjadi threat intelligence, penilaian risiko, kecerdasan keputusan, respons berbasis kebijakan, uncertainty-aware autonomy, serta ransomware recovery [37]–[50].

Kelima judul berada pada rentang kelayakan publikasi **minimal Q4**, dengan beberapa judul memiliki potensi dikembangkan menuju **Q3 atau Q2** apabila didukung eksperimen yang kuat, baseline yang relevan, analisis statistik, ablation study, validasi multi-skenario, dan evaluasi keselamatan. Status kuartil bukan jaminan penerimaan karena bergantung pada kualitas hasil, scope jurnal, kebaruan aktual, dan proses review.

---

# Judul 1 — Rekomendasi Utama

## Federated Threat Intelligence and Risk-Aware Decision Support with Grounded LLM Explanations for Network Intrusion Detection

### Padanan Bahasa Indonesia

**Kecerdasan Ancaman Federatif dan Dukungan Keputusan Berbasis Risiko dengan Penjelasan LLM Ter-grounding untuk Deteksi Intrusi Jaringan**

### Tema

Tema 3 — Analisis Ancaman dan Kecerdasan Keputusan.

### Paper yang menjadi dasar

Judul ini melanjutkan penelitian tentang FL dengan LLM-narrated explainability, federated LLM, federated LLM-based SIEM, serta integrasi FL–XAI [37], [39]–[41]. Survey FL–XAI dan AI cybersecurity digunakan untuk memperkuat posisi konseptual penelitian [47], [48].

### Abstrak

Federated Learning telah banyak digunakan untuk membangun Network Intrusion Detection System tanpa memusatkan data sensitif dari berbagai organisasi. Namun, keluaran FL-NIDS umumnya masih terbatas pada label serangan, probabilitas prediksi, dan peringatan yang belum memiliki konteks operasional yang memadai. Penelitian ini mengusulkan kerangka *Federated Threat Intelligence and Risk-Aware Decision Support* yang mengubah alert FL-NIDS menjadi objek threat intelligence terstruktur. Setiap objek ancaman memuat jenis kejadian, aset terdampak, evidence, taktik dan teknik serangan, tingkat keyakinan, dampak potensial, serta provenance. Large Language Model digunakan untuk menghasilkan penjelasan yang ter-grounding pada evidence lokal, metadata aset, knowledge base keamanan, dan taksonomi MITRE ATT&CK. Selanjutnya, modul risk assessment menghitung severity, likelihood, uncertainty, dan prioritas penanganan. Penelitian dievaluasi menggunakan dataset jaringan terkontrol dan skenario multi-klien non-IID dengan leakage-free split. Evaluasi mencakup kinerja deteksi, faithfulness dan stability penjelasan, ketepatan threat mapping, calibration error, kualitas risk ranking, latency, serta decision utility. Kontribusi penelitian adalah mekanisme yang menghubungkan deteksi federatif, penjelasan LLM, threat context, dan risk-aware decision support secara dapat diaudit, bukan sekadar menambahkan LLM sebagai classifier.

### Kontribusi utama yang ditargetkan

1. Schema threat object untuk menyatukan alert dari banyak klien federatif.
2. Grounded LLM explanation yang menyertakan evidence dan provenance.
3. Risk assessment yang menggabungkan severity, impact, confidence, dan uncertainty.
4. Evaluasi hubungan antara kualitas penjelasan dan kualitas prioritas keputusan.
5. Protokol leakage-free untuk pengujian lintas klien dan lintas domain.

### Target publikasi realistis

**Q4:** realistis dengan prototipe dan evaluasi dasar. **Q3:** realistis dengan validasi multi-dataset, ablation, calibration, dan evaluasi decision utility. **Q2:** memungkinkan apabila menghasilkan temuan mekanistik yang kuat mengenai hubungan explanation, threat context, dan risk ranking.

### Tingkat kompleksitas

Sedang. Judul ini merupakan pilihan paling seimbang antara kesinambungan dengan Level 1, novelty, keamanan eksperimen, dan ketersediaan metrik.

---

# Judul 2

## Policy- and Uncertainty-Constrained Autonomous Cyber Response over Federated NIDS Alerts

### Padanan Bahasa Indonesia

**Respons Siber Otonom Berbasis Kebijakan dan Kendala Ketidakpastian atas Alert Federated NIDS**

### Tema

Tema 4 — Respons Siber yang Aman dan Otonom.

### Paper yang menjadi dasar

Judul ini melanjutkan paper mengenai respons otomatis berbasis reinforcement learning, autonomous SOC, policy-grounded incident response, dan uncertainty-aware ransomware response [42], [43], [45], [46].

### Abstrak

Deteksi intrusi berbasis Federated Learning dapat mengidentifikasi ancaman tanpa memindahkan data mentah antarorganisasi, tetapi sistem tersebut belum secara otomatis menjawab tindakan mitigasi yang aman dan proporsional. Penelitian ini mengusulkan mekanisme *Policy- and Uncertainty-Constrained Autonomous Cyber Response* yang menggunakan alert, threat context, risk score, dan uncertainty dari FL-NIDS sebagai dasar pemilihan tindakan. Sebelum tindakan dijalankan, policy gate memeriksa severity, confidence, uncertainty budget, jenis aset, blast radius, peran pengguna, serta batas kewenangan. Tindakan berisiko rendah, seperti pembuatan tiket atau pembatasan sesi pada simulator, dapat dijalankan secara otomatis. Tindakan berisiko tinggi, seperti isolasi host kritis atau perubahan aturan jaringan, harus melalui dry-run, simulasi dampak, atau persetujuan analis. Eksperimen dilakukan pada testbed terisolasi dengan skenario serangan sintetis dan replay aman. Kinerja dievaluasi berdasarkan response latency, containment success, false-action rate, unsafe-action rate, policy violation rate, escalation precision, serta kelengkapan audit trail. Penelitian ini diharapkan menghasilkan mekanisme respons yang tidak hanya cepat, tetapi juga dapat menjelaskan mengapa suatu tindakan dijalankan, ditolak, atau dieskalasikan kepada manusia.

### Kontribusi utama yang ditargetkan

1. Policy gate formal sebagai pembatas tindakan agen otonom.
2. Uncertainty budget sebagai pengendali tingkat otonomi.
3. Matriks keputusan untuk autonomous action, human approval, dry-run, dan escalation.
4. Evaluasi keselamatan tindakan selain metrik deteksi.
5. Audit trail yang menghubungkan alert, risk score, kebijakan, dan tindakan.

### Target publikasi realistis

**Q4:** realistis dengan simulator dan policy gate dasar. **Q3:** memungkinkan dengan beberapa skenario tindakan, uncertainty calibration, dan perbandingan human-in-the-loop. **Q2:** memungkinkan apabila terdapat formulasi kebijakan yang kuat, evaluasi end-to-end, dan bukti pengurangan tindakan tidak aman.

### Tingkat kompleksitas

Tinggi. Diperlukan simulator atau testbed, model risiko, policy engine, dan prosedur keselamatan yang konsisten.

---

# Judul 3

## Cross-Client Explainability and Threat-Context Consistency in Federated Network Intrusion Detection

### Padanan Bahasa Indonesia

**Konsistensi Explainability Lintas Klien dan Threat Context pada Federated Network Intrusion Detection**

### Tema

Tema 3 — Analisis Ancaman dan Kecerdasan Keputusan.

### Paper yang menjadi dasar

Judul ini melanjutkan integrasi FL–XAI, LLM-narrated explainability, Zero-Trust Federated IDS, dan kajian privacy-preserving explainability [37], [38], [41], [47].

### Abstrak

Explainable AI pada Network Intrusion Detection umumnya dievaluasi pada satu model dan satu distribusi data, sedangkan lingkungan Federated Learning terdiri atas banyak klien dengan karakteristik jaringan, aset, dan distribusi serangan yang berbeda. Perbedaan tersebut dapat menyebabkan penjelasan model tidak konsisten walaupun model federatif memiliki kinerja klasifikasi yang tinggi. Penelitian ini mengusulkan kerangka evaluasi *Cross-Client Explainability and Threat-Context Consistency* untuk mengukur stabilitas penjelasan, kesesuaian evidence, dan konsistensi konteks ancaman pada FL-NIDS. Metode SHAP, attribution analysis, counterfactual explanation, dan narasi berbasis LLM dibandingkan pada tingkat lokal, global, antar-klien, dan antar-round federatif. Penelitian juga mengukur apakah attribution drift, semantic disagreement, dan predictive uncertainty dapat digunakan untuk memprediksi penurunan kualitas keputusan. Eksperimen dilakukan menggunakan pembagian klien non-IID dan skenario domain shift yang leakage-free. Metrik yang digunakan meliputi detection performance, explanation faithfulness, explanation stability, cross-client consistency, attribution drift, semantic agreement, calibration error, dan risk-ranking consistency. Kontribusi utama penelitian adalah protokol evaluasi yang membedakan model yang hanya akurat dari model yang penjelasannya stabil, faithful, dan dapat digunakan untuk mendukung analisis ancaman lintas organisasi.

### Kontribusi utama yang ditargetkan

1. Metrik konsistensi explanation lintas klien dan lintas ronde FL.
2. Pengukuran attribution drift sebagai indikator kegagalan generalisasi keputusan.
3. Perbandingan penjelasan SHAP, counterfactual, attribution, dan LLM.
4. Analisis hubungan semantic disagreement, uncertainty, dan risk ranking.
5. Protokol untuk menguji apakah narasi LLM faithful terhadap evidence model.

### Target publikasi realistis

**Q4:** sangat realistis sebagai studi evaluasi dan benchmark. **Q3:** memungkinkan dengan metrik baru, multi-seed, dan validasi beberapa dataset. **Q2:** memungkinkan apabila penelitian menemukan hubungan mekanistik yang dapat digeneralisasi antara attribution drift dan kegagalan keputusan.

### Tingkat kompleksitas

Sedang. Judul ini paling realistis apabila fokus utama penelitian adalah XAI, analisis kegagalan, dan evaluasi FL-NIDS.

---

# Judul 4

## Federated LLM-SIEM for MITRE ATT&CK-Grounded Threat Correlation and Risk Prioritization in Multi-Tenant Networks

### Padanan Bahasa Indonesia

**Federated LLM-SIEM untuk Korelasi Ancaman Ter-grounding MITRE ATT&CK dan Prioritisasi Risiko pada Jaringan Multi-Tenant**

### Tema

Tema 3 — Analisis Ancaman dan Kecerdasan Keputusan.

### Paper yang menjadi dasar

Judul ini melanjutkan federated LLM-based SIEM, FL dengan LLM-narrated explainability, federated LLM untuk klasifikasi serangan, dan agentic cyber-resilience pada lingkungan multi-cloud [37], [39], [40], [44].

### Abstrak

Sistem deteksi intrusi pada lingkungan multi-tenant menghasilkan alert dari berbagai domain dengan format, tingkat sensitivitas, dan konteks operasional yang berbeda. Federated Learning dapat menjaga data mentah tetap berada pada domain asal, tetapi mekanisme tersebut belum cukup untuk melakukan korelasi event lintas tenant dan menentukan prioritas risiko secara terstruktur. Penelitian ini mengusulkan *Federated LLM-SIEM* yang menerima ringkasan alert, evidence yang disanitasi, event metadata, serta provenance dari beberapa klien FL-NIDS. Large Language Model digunakan sebagai komponen semantic correlation yang ter-grounding pada MITRE ATT&CK, asset criticality, attack path, dan knowledge base keamanan. Sistem menghasilkan threat graph yang menghubungkan alert berdasarkan waktu, aset, teknik serangan, dan tingkat keyakinan. Risk engine kemudian menyusun prioritas insiden dengan mempertimbangkan severity, confidence, uncertainty, criticality aset, dan potensi lateral movement. Eksperimen dilakukan pada lingkungan multi-tenant sintetis dengan skenario event fragmentation, missing telemetry, dan non-IID distribution. Evaluasi mencakup detection performance, event-correlation precision, ATT&CK mapping accuracy, unsupported-claim rate, risk-ranking quality, latency, communication overhead, dan audit completeness. Kontribusi penelitian adalah rancangan SIEM federatif yang tidak hanya mengklasifikasikan alert, tetapi juga membentuk korelasi ancaman dan prioritas risiko yang dapat diverifikasi.

### Kontribusi utama yang ditargetkan

1. Korelasi event lintas tenant tanpa pertukaran raw telemetry.
2. Threat graph berbasis keluaran FL-NIDS dan metadata terstruktur.
3. LLM grounding untuk mencegah pemetaan ancaman tanpa evidence.
4. Risk prioritization berbasis aset, attack path, severity, dan uncertainty.
5. Pengukuran unsupported-claim rate sebagai indikator keamanan keluaran LLM.

### Target publikasi realistis

**Q4:** realistis dengan prototipe federated SIEM dan satu skenario korelasi. **Q3:** memungkinkan dengan threat graph, beberapa skenario missing telemetry, dan evaluasi terhadap baseline SIEM. **Q2:** memungkinkan apabila terdapat kontribusi algoritmik atau arsitektur yang kuat serta validasi multi-tenant yang meyakinkan.

### Tingkat kompleksitas

Sedang hingga tinggi. Diperlukan pipeline event correlation, schema metadata, knowledge base, LLM grounding, dan evaluasi SIEM.

---

# Judul 5

## A Safe Agentic Framework for Federated NIDS-Based Ransomware Containment and Recovery with Policy Gates

### Padanan Bahasa Indonesia

**Kerangka Agentic yang Aman untuk Containment dan Recovery Ransomware Berbasis Federated NIDS dengan Policy Gate**

### Tema

Tema 4 — Respons Siber yang Aman dan Otonom.

### Paper yang menjadi dasar

Judul ini melanjutkan respons otomatis berbasis FL, agentic cyber-resilience, policy-grounded SecOps-Agent, dan Agentic SABRE yang menggunakan uncertainty-aware ransomware triage [42], [44]–[46].

### Abstrak

Sebagian besar Network Intrusion Detection System berhenti pada proses klasifikasi atau pemberian peringatan, sementara ransomware memerlukan tindakan cepat yang mencakup triage, containment, validasi backup, pemulihan layanan, dan verifikasi pascainsiden. Penelitian ini mengusulkan *Safe Agentic Framework* yang menghubungkan keluaran Federated NIDS dengan mekanisme ransomware containment dan recovery yang dibatasi kebijakan. Sistem menerima threat object, risk score, uncertainty, criticality aset, dan provenance alert dari klien federatif. Agen respons kemudian menyusun kandidat playbook, tetapi setiap tindakan diperiksa oleh policy gate berdasarkan severity, uncertainty threshold, blast radius, role, dan tingkat persetujuan yang diperlukan. Containment dan recovery diuji pada testbed terisolasi menggunakan artefak sintetis, replay perilaku, checkpoint, serta backup yang dapat diverifikasi; ransomware operasional tidak digunakan. Eksperimen membandingkan respons manual, respons berbasis aturan, respons reinforcement learning, dan respons agentic yang policy-constrained. Metrik evaluasi meliputi containment success, recovery success, recovery time, service disruption, false isolation, unsafe-action rate, policy violation rate, escalation precision, dan audit completeness. Kontribusi penelitian adalah integrasi deteksi FL, respons agentic, policy gate, dan pemulihan terverifikasi dalam satu siklus pertahanan yang aman dan dapat diaudit.

### Kontribusi utama yang ditargetkan

1. Integrasi FL-NIDS dengan ransomware containment dan recovery.
2. Risk- and uncertainty-aware action selection.
3. Policy gate untuk membatasi tindakan agentic.
4. Validasi backup atau checkpoint sebelum rollback.
5. Evaluasi end-to-end dari deteksi hingga pemulihan layanan.

### Target publikasi realistis

**Q4:** realistis dengan testbed sederhana dan skenario containment. **Q3:** memungkinkan dengan recovery verification, beberapa tipe aset, dan pembanding respons yang kuat. **Q2:** memungkinkan apabila terdapat formulasi baru untuk safe autonomy, evaluasi multi-skenario, dan bukti kuat mengenai pengurangan kerusakan atau waktu pemulihan.

### Tingkat kompleksitas

Sangat tinggi. Judul ini memerlukan testbed aman, simulator atau replay, mekanisme backup/checkpoint, policy engine, dan prosedur pemulihan.

---

# Perbandingan Lima Judul

| Peringkat | Judul singkat | Tema | Target minimal | Potensi lebih tinggi | Kompleksitas | Rekomendasi |
|---:|---|---|---|---|---:|---|
| 1 | Federated Threat Intelligence and Risk-Aware Decision Support | 3 | Q4 | Q3–Q2 | Sedang | Pilihan utama untuk kelanjutan Level 1 |
| 2 | Policy- and Uncertainty-Constrained Autonomous Cyber Response | 4 | Q4 | Q3–Q2 | Tinggi | Pilihan utama untuk respons otonom |
| 3 | Cross-Client Explainability and Threat-Context Consistency | 3 | Q4 | Q3–Q2 | Sedang | Paling realistis untuk fokus XAI |
| 4 | Federated LLM-SIEM for Threat Correlation and Risk Prioritization | 3 | Q4 | Q3–Q2 | Sedang–tinggi | Cocok untuk fokus SIEM dan threat intelligence |
| 5 | Safe Agentic Ransomware Containment and Recovery | 4 | Q4 | Q3–Q2 | Sangat tinggi | Cocok untuk tahap lanjutan dengan testbed aman |

# Rekomendasi Pemilihan

## Pilihan paling seimbang: Judul 1

Judul 1 paling direkomendasikan karena langsung melanjutkan FL-NIDS Level 1 tanpa mengulang novelty federated learning. Penelitian dapat dilakukan secara bertahap mulai dari alert schema, explanation grounding, threat context, hingga risk assessment. Respons otomatis tidak wajib menjadi komponen awal sehingga risiko implementasi lebih rendah.

## Pilihan paling realistis untuk XAI: Judul 3

Judul 3 dipilih apabila kontribusi utama diarahkan pada explainability, attribution drift, konsistensi lintas klien, dan analisis kegagalan model. Judul ini dapat mencapai target Q4 dengan desain eksperimen yang baik dan berpotensi menuju Q3 apabila menghasilkan metrik atau temuan mekanistik baru.

## Pilihan paling kuat untuk Tema 4: Judul 2

Judul 2 paling tepat apabila penelitian ingin menonjolkan autonomous response. Policy gate dan uncertainty budget harus menjadi kontribusi inti, bukan sekadar komponen tambahan. Tanpa evaluasi unsafe-action rate, policy violation, dan human escalation, klaim autonomous response akan sulit dipertahankan.

## Pilihan paling ambisius: Judul 5

Judul 5 memiliki potensi novelty paling tinggi karena mencakup containment dan recovery. Namun, judul ini tidak disarankan sebagai eksperimen awal apabila testbed, simulator, atau mekanisme backup terverifikasi belum tersedia.

# Batasan Keselamatan dan Validitas

LLM atau agen tidak digunakan untuk menghasilkan malware, menjalankan ransomware, atau mengeksekusi serangan terhadap sistem nyata. Seluruh eksperimen respons dilakukan menggunakan data sintetis, simulator, replay terisolasi, sandbox, validator kebijakan, checkpoint, dan provenance log. Status kuartil, indeksasi, peer review, dan venue paper pembanding harus diverifikasi kembali melalui penerbit serta basis data resmi sebelum manuskrip dikirim.

# Referensi Dasar

[37]–[46] Paper primer dan framework FL–LLM–XAI–autonomous response yang menjadi dasar lima judul; lihat daftar lengkap pada `referensi.md`.

[47]–[50] Paper survey/review dan framework pendukung FL–XAI, AI cybersecurity, serta threat-intelligence sharing; lihat daftar lengkap pada `referensi.md`.
