## 01. Pengembangan Arsitektur Pertahanan Siber Otonom Berbasis Kecerdasan Buatan untuk Deteksi, Analisis, Pengambilan Keputusan, dan Mitigasi Ancaman Siber

**Sidang Proposal Disertasi**

Hero Yudo Martono  
NIM 1026900012

**Promotor :**  
**Prof. Iwan Syarif, S.Kom. M.Kom, Ph.D**  
**Dr. Ferry Astika Saputra , ST, M.Sc**

---

## 02. Background and Motivation

**Evolving Cyber Threats and the Need for Adaptive, Autonomous Defense**

1. **Infrastruktur digital semakin kompleks.** Layanan awan, perangkat IoT dan jaringan terdistribusi memperluas permukaan serangan. Setiap jaringan memiliki pola trafik yang berbeda.
2. **Ancaman terus berubah.** Pola serangan baru dapat muncul setelah pelatihan model. Detektor yang andal di satu jaringan dapat melewatkan serangan di jaringan lain.
3. **Respons insiden dapat terlambat.** Ketika deteksi, analisis dan mitigasi berjalan terpisah, analis perlu menyatukan bukti sebelum bertindak. Selama itu, ancaman dapat menyebar.
4. **Pertahanan perlu adaptif dan otonom.** Organisasi dapat melatih detektor bersama untuk menghadapi perubahan trafik. Berdasarkan risiko bagi layanan, sistem menentukan kapan harus bertindak, membatalkan tindakan atau meminta tinjauan analis.

### Catatan penyaji halaman 02

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**

Bapak dan Ibu penguji, bayangkan tiba-tiba ada pengiriman data dalam jumlah besar dari sebuah server. Detektor memberi peringatan karena volume data jauh lebih tinggi dari biasanya. Apakah koneksi itu harus langsung diblokir? Bisa jadi server sedang menjalankan pencadangan rutin.

Kalau sistem langsung memblokir koneksi itu, pencadangan bisa gagal. Karena itu, sistem perlu memeriksa jadwal pencadangan dan tujuan pengiriman data. Jika buktinya masih meragukan, sistem perlu meminta analis meninjau kasus tersebut.

Jika sistem akhirnya memblokir koneksi berbahaya, tugasnya belum selesai. Sistem perlu memastikan pengiriman data yang berbahaya sudah berhenti dan layanan pencadangan kembali berjalan normal.

---

## 03. Research Questions and Objectives

| Research Question | Specific Objective | Themes |
|---|---|---|
| **RQ1. Intelligent and Reliable Threat Detection**<br>Bagaimana menjaga keandalan deteksi lintas jaringan saat trafik dan pola serangan berubah? | Mengembangkan detektor lintas jaringan serta menguji ketahanan, penjelasan, dan ketidakpastian prediksinya. | **T1:** Intelligent Threat Detection<br>**T2:** Explainable and Trustworthy AI |
| **RQ2. Collaborative and Adaptive Learning**<br>Bagaimana organisasi belajar bersama tanpa kehilangan kemampuan mengenali ancaman lama? | Mengembangkan pembelajaran federatif berkelanjutan dan mengukur retensi pengetahuan pada setiap klien. | **T3:** Collaborative and Adaptive Learning |
| **RQ3. Threat Analysis and Risk-Based Decision Making**<br>Bagaimana memilih prioritas insiden dan merekomendasikan respons berdasarkan bukti, risiko, dan ketidakpastian? | Menggabungkan penjelasan model dan konteks ancaman serta menguji kapan bantuan LLM memperbaiki rekomendasi. | **T4:** Threat Analysis and Intelligence<br>**T5:** Risk-Based Autonomous Decision Making |
| **RQ4. Safe Autonomous Mitigation and Recovery**<br>Kapan mitigasi otonom lokal dan kolaboratif mengurangi kerugian tanpa melampaui batas gangguan layanan? | Menentukan batas kewenangan otomatis dan mengukur dampak tindakan hingga layanan tiap organisasi pulih. | **T5:** Risk-Based Autonomous Decision Making<br>**T6:** Autonomous Mitigation and Recovery |

### Catatan penyaji halaman 03

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**

Tujuan saya adalah mengembangkan dan menguji arsitektur pertahanan siber otonom berbasis AI. Dalam contoh pencadangan tadi, sistem perlu mendeteksi lonjakan trafik, menganalisis penyebabnya, lalu menimbang risiko sebelum memutuskan apakah koneksi perlu diblokir. Setelah mengambil tindakan, sistem juga perlu memastikan layanan kembali berjalan normal.

Untuk mencapai tujuan itu, saya merumuskan empat pertanyaan penelitian. Dua pertanyaan pertama membahas keandalan deteksi dan cara organisasi belajar bersama. Dua pertanyaan berikutnya membahas cara menentukan prioritas insiden dan kapan sistem boleh bertindak sendiri.

---

## 04. Proposed Autonomous Cyber Defense Architecture

![T3 mendukung pembelajaran lintas organisasi. Siklus lokal menghubungkan T1, T2, T4, T5, dan T6 dengan umpan balik ke T1.](gambar/06_architecture_themes.png)

### Catatan penyaji halaman 04

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**  
Perkiraan durasi 60 detik.

*Tunjuk tiga organisasi di bagian atas, lalu ikuti panah Model & Evidence Sharing.*

Bapak dan Ibu penguji, T3 di bagian atas menunjukkan pembelajaran kolaboratif. Pertama, mereka berbagi pembaruan model agar detektor dapat mempelajari pola baru. Kedua, mereka dapat berbagi ringkasan bukti untuk membantu analisis di T4. Kedua mekanisme ini akan diuji secara terpisah.

*Tunjuk kotak deteksi di kiri bawah, lalu ikuti panah ke kanan dan ke bawah.*

Bagian bawah memperlihatkan sistem di satu organisasi. Misalnya, trafik penyimpanan tiba-tiba meningkat. Detektor menilai kemungkinan ancaman. Sistem kemudian menjelaskan faktor yang memengaruhi prediksi dan menilai ketidakpastiannya. Pada kasus terpilih, model bahasa membantu memeriksa bukti yang tersedia. Apakah lonjakan itu terkait pencadangan yang sah? Kebijakan lokal menentukan apakah sistem boleh bertindak atau perlu meminta tinjauan analis.

*Ikuti panah jingga dari T6 kembali ke T1.*

Dalam simulasi, saya akan memeriksa apakah ancaman berkurang dan layanan kembali berfungsi. Setelah diverifikasi, hasil ini dapat membantu mengevaluasi kembali detektor. Selanjutnya, saya akan menjelaskan cara menguji arsitektur ini dan mengukur keberhasilannya.

---

## 05A. Research Methodology and Experimental Design

![Lima tahap penelitian dari persiapan data hingga validasi statistik, disertai metrik untuk keandalan deteksi, pembelajaran kolaboratif, keputusan berbasis risiko, dan respons otonom.](gambar/08a_experimental_design.png)

### Catatan penyaji halaman 05A

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**

Perkiraan durasi 60 detik.

*Tunjuk alur di kiri. Gunakan satu contoh untuk menjelaskan cara memisahkan pengaruh dua bentuk kolaborasi.*

Bagaimana kita tahu apakah manfaat kolaborasi berasal dari pelatihan bersama atau dari laporan mitra? Dalam simulasi, saya membandingkan detektor lokal dan federatif pada kejadian yang sama. Masing-masing diuji dengan dan tanpa laporan mitra. Dengan empat konfigurasi ini, saya bisa melihat apakah laporan mitra membantu ketika model yang digunakan tetap sama.

*Tunjuk metrik di kanan. Jelaskan mengapa kinerja rata-rata saja belum cukup.*

Untuk RQ1, saya memeriksa ketepatan deteksi dan apakah tingkat keyakinan model sesuai dengan frekuensi prediksi yang benar. Untuk RQ2, saya melihat klien dengan kinerja terendah dan mengukur penurunan kinerja pada domain lama setelah model diperbarui.

Pada RQ3, saya menilai biaya kesalahan dan beban analis. Pada RQ4, saya mengukur seberapa sering sistem dapat bertindak sendiri tanpa melampaui batas risiko. Saya juga memeriksa apakah laporan mitra justru menambah kerugian bagi organisasi tertentu.

*Beralih ke 05B untuk menunjukkan dataset dan lingkungan pengujian. Jika ditanya, bedakan gangguan layanan yang dimodelkan dalam simulasi dari waktu pemulihan layanan nyata yang masih perlu diverifikasi.*

---

## 05B. Research Datasets and Experimental Environment

![Empat dataset publik, simulasi empat klien yang bertukar pembaruan model dengan server pusat, dan eksperimen AWS terpisah dengan empat mesin penyerang, satu target, dan satu mesin analisis.](gambar/08b_datasets_aws.png)

### Catatan penyaji halaman 05B

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**

Perkiraan durasi 60 detik.

*Tunjuk empat dataset di atas, lalu empat klien di kiri. Jelaskan satu putaran FedAvg dengan mengikuti panah hijau, biru, lalu hijau kembali.*

Dalam simulasi ini, setiap klien mewakili satu organisasi dan menggunakan satu dataset dengan karakteristik trafik yang berbeda. Pada awal putaran, server pusat membagikan model global yang sama kepada keempat klien. Setiap klien kemudian melatih model dengan data lokal sehingga parameternya bisa berbeda.

Panah biru menunjukkan pembaruan model yang dikirim ke pusat. Data trafik mentah tetap di masing-masing klien. Server menggabungkan pembaruan dengan rata-rata berbobot. Panah hijau menunjukkan model global terbaru yang menjadi titik awal bersama untuk putaran berikutnya.

*Beralih ke diagram kanan. Tegaskan bahwa ini eksperimen terpisah.*

Di AWS, empat mesin menyimulasikan serangan ke satu server target. Mesin keenam menganalisis rekaman trafik. Di sini saya menguji kemampuan detektor mengenali ancaman pada trafik yang dihasilkan dalam lingkungan cloud terkontrol.

Setelah menjelaskan rancangan eksperimen, saya akan meninjau penelitian terdahulu yang mendasari keenam tema dalam arsitektur ini.

*Jika ditanya tentang Paper 8, WCA-FedAvg menentukan bobot agregasi berdasarkan MCC validasi dan ukuran data lokal. Pada metode personalisasi seperti FedPer-Cal, sebagian parameter tetap spesifik untuk tiap klien.*

*Jika ditanya tentang jumlah mesin, jelaskan bahwa konfigurasi bergantung pada eksperimen. Naskah IJ-AI untuk Paper 3 menjelaskan tiga instans EC2 dengan peran terpisah sebagai pengirim trafik uji, target, dan penganalisis.*

---

## 06A. State of the Art: Detection, Trustworthy AI, and Collaborative Learning

| Research Theme | Prior Studies | Key Methods and Findings |
|---|---|---|
| **T1. Intelligent Threat Detection** | Sommer & Paxson (2010) [1]; Engelen dkk. (2021) [2]; Liu dkk. (2022) [3]; Cantone dkk. (2024) [4]; Fathima A H dkk. (2025) [5] | Audit ekstraksi fitur aliran (CICFlowMeter), evaluasi GBDT/DNN lintas-dataset, dan *adaptive memory replay* membuktikan bahwa artefak pelabelan, pergeseran kovariat, serta perubahan trafik menurunkan F1/MCC secara tajam di luar domain latih. |
| **T2. Explainable and Trustworthy AI** | Guo dkk. (2017) [6]; Geifman & El-Yaniv (2019) [7]; Lundberg dkk. (2020) [8]; Arreche dkk. (2024) [9]; Talpini dkk. (2024) [10] | Atribusi *TreeSHAP* dan kerangka XAI-IDS memetakan kontribusi fitur lokal-ke-global, sementara *temperature scaling*, *selective classification* (*SelectiveNet*), dan kuantifikasi ketidakpastian menekan *overconfidence* pada distribusi tetap. |
| **T3. Collaborative and Adaptive Learning** | McMahan dkk. (2017) [11]; Li dkk. (2020) [12]; Li dkk. (2021) [13]; Sarhan dkk. (2023) [14]; Carillo dkk. (2026) [15] | Agregasi *FedAvg*, regularisasi proksimal (*FedProx*), personalisasi (*Ditto*), dan *federated incremental learning* melatih detektor lintas-jaringan tanpa berbagi data mentah, namun rata-rata global kerap menyamarkan degradasi klien *non-IID* terlemah. |

Nomor [1]–[15] merujuk pada publikasi di Lampiran A.

---

## 06B. State of the Art: Threat Analysis, Decision-Making, and Recovery

| Research Theme | Prior Studies | Key Methods and Findings |
|---|---|---|
| **T4. Threat Analysis and Intelligence** | Hassan dkk. (2019) [16]; van Ede dkk. (2022) [17]; Yang dkk. (2024) [18]; Jalalvand dkk. (2024) [19]; Cai dkk. (2026) [20] | Studi empiris SOC mengungkap dominasi pemicu jinak; triase graf *provenance* (*NoDoze*), korelasi kontekstual (*DEEPCASE*), pemeringkatan multikriteria, dan ekstraksi aturan berbasis LLM mereduksi beban alarm tetapi sensitif terhadap kualitas konteks bukti. |
| **T5. Risk-Based Autonomous Decision Making** | Kheir dkk. (2010) [21]; Stakhanova dkk. (2012) [22]; Mozannar & Sontag (2020) [23]; Foley dkk. (2024) [24]; Popa dkk. (2026) [25] | Pemodelan ketergantungan layanan, seleksi respons sensitif-biaya, kerangka *learning-to-defer* ke pakar, serta agen RL/MARL otonom mengoptimalkan kebijakan mitigasi di simulator tanpa batas keselamatan eksplisit saat bukti meragukan. |
| **T6. Autonomous Mitigation and Recovery** | Continella dkk. (2016) [26]; Bartock dkk. (2016) [27]; Bouwman dkk. (2022) [28]; Wang dkk. (2024) [29]; Marchioro dkk. (2026) [30] | Penyimpanan *self-healing* (*ShieldFS*, *DeftPunk*) memulihkan integritas data pasca-ransomware, sedangkan panduan pemulihan NIST, pengukuran komunitas CTI, dan evaluasi NIRS menyoroti duplikasi laporan mitra serta gangguan kolateral layanan. |

Nomor [16]–[30] merujuk pada publikasi di Lampiran B.

---

## 07A. Research Gaps and Research Positioning: Detection, Trustworthy AI, and Collaborative Learning

| Research Theme | Research Gap | Proposed Approach |
|---|---|---|
| **T1. Intelligent Threat Detection**<br>*(RQ1)* | Evaluasi detektor umumnya mengasumsikan distribusi stasioner pada satu jaringan; belum memisahkan degradasi akibat ketidakselarasan fitur lintas-jaringan, kerentanan perturbasi adversarial terarah, serta kegagalan adaptasi ketika jumlah label untuk memverifikasi pembaruan terbatas. [1]–[5] | • **Paper 2:** [Semantic Feature Mapping for Cross-Network Intrusion Detection: Validation on a Controlled Cloud Testbed](../unswnb-15/paper2.md)<br>• **Paper 3:** [Strengthening network intrusion detection resilience through feature reduction and adversarial training against evasion attacks](../unswnb-15/paper3.md)<br>• **Paper 4:** Diagnosing Model Adaptation Failures and Assessing Verification Feasibility in Network Intrusion Detection under Limited Label Budgets |
| **T2. Explainable and Trustworthy AI**<br>*(RQ1)* | Penjelasan fitur pasca-pelatihan belum menguji stabilitas atribusi lintas kondisi jaringan, belum mendeteksi kegagalan prediksi berkeyakinan tinggi (*high-confidence failures*) pada cakupan selektif yang setara, serta belum mengukur konsistensi penjelasan pada model federatif berkelanjutan. [6]–[10] | • **Paper 5:** Condition-Aware Explainable AI for Cross-Dataset Network Intrusion Detection: Failure Diagnosis and Label-Efficient Adaptation<br>• **Paper 6:** Beyond Confidence Calibration: Evaluating High-Confidence Failures and Selective Prediction in Cross-Network Intrusion Detection<br>• **Paper 10:** Trust and Explanation Consistency in Federated Continual Network Intrusion Detection under Distribution Shift |
| **T3. Collaborative and Adaptive Learning**<br>*(RQ2)* | Agregasi federatif standar berfokus pada kenaikan rata-rata global tanpa menjamin generalisasi lintas-dataset maupun perlindungan bagi klien *non-IID* terlemah (*worst-off client*), serta belum mengisolasi kompromi antara personalisasi dan retensi pengetahuan saat muncul serangan baru. [11]–[15] | • **Paper 7:** Cross-Dataset Federated Learning for Network Intrusion Detection: Evaluating Global and Local Models across Heterogeneous Clients<br>• **Paper 8:** Worst-Client-Aware and Personalized Federated Learning for Heterogeneous Network Intrusion Detection<br>• **Paper 9:** Federated Continual Learning for Network Intrusion Detection: Disentangling the Effects of Replay, Calibration, and Personalization |

### Catatan penyaji halaman 07A

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**

**Central Research Gap**

Penelitian terdahulu sering menguji deteksi, penjelasan prediksi, penentuan prioritas peringatan, dan pemilihan respons secara terpisah. Yang masih perlu kita ukur adalah dampak kesalahan deteksi terhadap keputusan dan pemulihan layanan di tiap organisasi.

Misalnya, ketika jadwal pencadangan berubah, pola trafik juga berubah. Detektor bisa sangat yakin bahwa trafik itu berbahaya, padahal pencadangan tersebut sah. Jika sistem langsung memblokir koneksi, berapa lama layanan akan terganggu? Apakah dampaknya sama di setiap organisasi? Inilah hubungan yang ingin saya teliti.

---

## 07B. Research Gaps and Research Positioning: Threat Analysis, Decision-Making, and Recovery

| Research Theme | Research Gap | Proposed Approach |
|---|---|---|
| **T4. Threat Analysis and Intelligence**<br>*(RQ3)* | Korelasi peringatan konvensional sering mengabaikan batas kuota tinjauan analis dan dinamika keandalan sumber, sementara konsultasi LLM belum dievaluasi secara berpasangan terhadap detektor terkalibrasi di bawah rasio biaya *false positive* dan *false negative* yang asimetris. [16]–[20] | • **Paper 11:** Cost-Aware Network Incident Prioritization under Limited Review Capacity: Alert Correlation and Dynamic Source Reliability<br>• **Paper 12:** Quantifying the Impact of Selective LLM Consultation on Network Intrusion Detection under Asymmetric Error Costs |
| **T5. Risk-Based Autonomous Decision Making**<br>*(RQ3 / RQ4)* | Model respons sensitif-biaya dan agen RL otonom meminimalkan kerugian harapan di simulator, tetapi belum menetapkan batas cakupan otonomi maksimum yang secara simultan mengendalikan risiko kerugian ekor, gangguan kumulatif pada trafik sah, dan kapasitas eskalasi analis. [21]–[25] | • **Paper 13:** Quantifying the Limits of Autonomous Network Intrusion Response under Prediction Uncertainty and Operational Risk |
| **T6. Autonomous Mitigation and Recovery**<br>*(RQ4)* | Pemulihan penyimpanan berfokus pada integritas berkas lokal pasca-ransomware, sedangkan pertahanan kolaboratif belum memisahkan efek pelatihan model federatif dari pertukaran bukti mitra saat keputusan maupun membatasi risiko kerugian tambahan pada penerima terburuk hingga layanan pulih. [26]–[30] | • **Paper 1:** Design of a cloud backup system based on multi-compression algorithms for ransomware attack mitigation<br>• **Paper 14:** Quantifying Collaboration Safety Boundaries in Federated Autonomous Cyber Defense under Heterogeneous Operational Risks |

---

<!-- Halaman 08 disembunyikan sementara. Pemetaan paper sudah ada di 07A dan 07B.
## 08. Mapping the 14 Papers to Research Themes

![Paper 1 — T6, Design of a cloud backup system based on multi-compression algorithms for ransomware attack mitigation. Paper 2 — T1, Semantic Feature Mapping for Cross-Network Intrusion Detection: Validation on a Controlled Cloud Testbed. Paper 3 — T1, Strengthening network intrusion detection resilience through feature reduction and adversarial training against evasion attacks. Paper 4 — T1, Diagnosing Model Adaptation Failures and Assessing Verification Feasibility in Network Intrusion Detection under Limited Label Budgets. Paper 5 — T2, Condition-Aware Explainable AI for Cross-Dataset Network Intrusion Detection. Paper 6 — T2, Confidence Calibration and Selective Prediction in Cross-Network Intrusion Detection. Paper 7 — T3, Cross-Dataset Federated Learning for Network Intrusion Detection. Paper 8 — T3, Worst-Client-Aware and Personalized Federated Learning. Paper 9 — T3, Federated Continual Learning for Network Intrusion Detection. Paper 10 — T2, Trust and Explanation Consistency in Federated Continual Intrusion Detection. Paper 11 — T4, Cost-Aware Incident Prioritization under Limited Review Capacity. Paper 12 — T4, Selective LLM Consultation under Asymmetric Error Costs. Paper 13 — T5, Limits of Autonomous Network Intrusion Response under Operational Risk. Paper 14 — T6, Collaboration Safety Boundaries in Federated Autonomous Cyber Defense](gambar/07_papers_by_theme.png)

### Catatan penyaji halaman 08

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**  
Perkiraan durasi 50 detik.

*Tunjuk kolom tengah dan kaitkan dengan arsitektur halaman 04. Cukup soroti hubungan antarbagian. Judul ditampilkan dalam versi ringkas. Paper 13 dan 14 masih berupa rancangan.*

Paper 1 memberi saya titik awal untuk menilai keberhasilan pemulihan data. Paper 2 sampai 6 membahas dua pertanyaan yang saling terkait. Bisakah detektor mengenali ancaman di jaringan yang berbeda? Seberapa jauh kita dapat mempercayai hasilnya?

*Tunjuk Paper 10. Setiap paper memiliki satu tema utama. Paper 10 menggunakan pembelajaran federatif dari T3, tetapi fokus evaluasinya adalah keandalan prediksi dan penjelasan pada T2.*

Pada Paper 7 sampai 10, saya meneliti bagaimana organisasi belajar bersama dan apakah penjelasan model tetap konsisten ketika trafik berubah. Paper 11 dan 12 membahas prioritas insiden dan kapan bantuan LLM bermanfaat.

*Tunjuk dua baris terakhir. Paper 13 berfokus pada kewenangan keputusan di T5. Paper 14 masuk T6 karena dampak kolaborasi diukur hingga layanan pulih.*

Pada Paper 13, saya akan menguji kapan satu organisasi boleh bertindak secara otonom. Pada Paper 14, saya akan menguji apakah berbagi model dan bukti dengan mitra memperbaiki hasil pertahanan hingga layanan pulih. Selanjutnya, saya akan menjelaskan jadwal penelitian dan pengajuan naskah per semester.
-->

## 09. Research Roadmap

![Semester 1 dan 2 mencakup tiga paper yang sudah diajukan. Semester 3 menargetkan pengajuan Paper 4, 5, 6, 7, 8, 9, termasuk paper untuk persyaratan disertasi. Semester 4 menargetkan Paper 10, 11, 12, 13, 14 dan awal penulisan disertasi. Revisi berlanjut hingga presentasi akhir pada semester 5.](gambar/09_roadmap_semesters.png)

### Catatan penyaji halaman 09

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**  
Perkiraan durasi 45 detik.

*Tunjuk dua kolom hijau, lalu soroti semester 3.*

Bapak dan Ibu penguji, tiga naskah sudah saya ajukan ke jurnal. Dalam roadmap ini, saya menempatkan Paper 1 pada semester pertama serta Paper 2 dan Paper 3 pada semester kedua.

Pada semester ketiga, saya menargetkan pengajuan enam naskah. Semester ini penting karena paper yang digunakan untuk memenuhi persyaratan disertasi harus diajukan pada semester ketiga.

*Tunjuk semester 4 dan 5.*

Pada semester keempat, saya menargetkan pengajuan lima naskah tersisa dan mulai menulis disertasi. Saya juga akan menindaklanjuti masukan reviewer dan mengajukan kembali naskah bila diperlukan. Pada semester kelima, saya menargetkan penyelesaian naskah dan presentasi akhir disertasi.

Selanjutnya, saya akan menjelaskan kontribusi ilmiah yang menghubungkan seluruh penelitian ini.

---

## 10A. Proposed Novelty and Scientific Contributions: Reliable Threat Detection

| RQ | Proposed Novelty | Kontribusi ilmiah |
|---|---|---|
| **RQ1**<br>Bagaimana menjaga keandalan deteksi lintas jaringan saat trafik dan pola serangan berubah? | **Paper 2**<br>Cross-Network Semantic Feature Mapping | Menyelaraskan fitur lintas jaringan dan memvalidasi detektor pada lingkungan uji AWS yang terkendali. |
|  | **Paper 3**<br>Feature Reduction and Adversarial Training | Menguji ketahanan detektor XGBoost terhadap serangan pengelakan setelah reduksi dari 68 menjadi 10 fitur dan pelatihan adversarial. |
|  | **Paper 4**<br>Diagnosing Model Adaptation Failures and Assessing Verification Feasibility in Network Intrusion Detection under Limited Label Budgets | Membedakan masalah pemeringkatan, orientasi skor, dan ambang keputusan dari kekurangan bukti verifikasi. Menghitung jumlah minimum label tambahan untuk menilai apakah sisa anggaran memungkinkan verifikasi pembaruan. |
|  | **Paper 5**<br>Condition-Aware Explainable AI | Mengusulkan metode diagnosis berbasis perubahan atribusi TreeSHAP untuk menelusuri penyebab kegagalan deteksi lintas dataset. |
|  | **Paper 6**<br>High-Confidence Failures and Selective Prediction | Menyajikan perbandingan tiga cara memilih kasus untuk ditinjau saat detektor sangat yakin bahwa trafik serangan adalah normal dan kuota tinjauan hanya 10%. |

### Catatan penyaji halaman 10A

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**

Perkiraan durasi 30 detik.

*Gunakan contoh lonjakan trafik pencadangan. Tunjuk Paper 4 dan Paper 6.*

Saat trafik pencadangan melonjak, detektor bisa salah membedakan aktivitas normal dari serangan. Paper 4 membantu menilai apakah ambang keputusan perlu disesuaikan atau kemampuan model mengurutkan risiko menurun. Sebelum meminta label tambahan, sistem memeriksa apakah sisa anggaran masih memungkinkan pengujian pembaruan. Paper 6 membahas kesalahan yang sulit terlihat ketika model sangat yakin. Jika analis hanya sanggup memeriksa 10% kasus, kasus mana yang perlu didahulukan?

---

## 10B. Proposed Novelty and Scientific Contributions: Collaborative and Adaptive Learning

| RQ | Proposed Novelty | Kontribusi ilmiah |
|---|---|---|
| **RQ2**<br>Bagaimana organisasi belajar bersama tanpa kehilangan kemampuan mengenali ancaman lama? | **Paper 7**<br>Cross-Dataset Federated Learning | Mengusulkan protokol perbandingan model federatif dan lokal berdasarkan MCC gabungan, MCC tiap klien, dan MCC klien terlemah. |
|  | **Paper 8**<br>Worst-Client-Aware Personalized Learning | Mengusulkan WCA-FedAvg untuk membobot pembaruan model berdasarkan kinerja validasi dan ukuran data, serta FedPer-Cal untuk personalisasi dan kalibrasi ambang tiap klien. |
|  | **Paper 9**<br>Federated Continual Learning | Mengusulkan metode FCL-PerCal yang memadukan replay berstrata, regularisasi selektif, personalisasi, dan kalibrasi per fase untuk pembelajaran federatif berkelanjutan. |
|  | **Paper 10**<br>Trust and Explanation Consistency | Menyajikan evaluasi nilai tambah perubahan atribusi Integrated Gradients dalam memperkirakan kinerja model federatif pada fase berikutnya. |

### Catatan penyaji halaman 10B

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**

Perkiraan durasi 30 detik.

*Tunjuk Paper 8 dan Paper 9. Hubungkan Paper 10 dengan keandalan deteksi pada RQ1 melalui tema T2.*

Ketika beberapa organisasi melatih model bersama, kenaikan kinerja rata-rata bisa menutupi penurunan di satu organisasi. Karena itu, Paper 8 memberi perhatian khusus pada klien dengan kinerja terendah. Paper 9 menguji apakah model masih mengenali ancaman lama setelah mempelajari trafik baru. Paper 10 menilai apakah perubahan penjelasan model membantu memperkirakan kinerja pada fase berikutnya.

---

## 10C. Proposed Novelty and Scientific Contributions: Incident Prioritization and Autonomous Response

| RQ | Proposed Novelty | Kontribusi ilmiah |
|---|---|---|
| **RQ3**<br>Bagaimana memilih prioritas insiden dan merekomendasikan respons berdasarkan bukti, risiko, dan ketidakpastian? | **Paper 11**<br>Cost-Aware Incident Prioritization | Mengusulkan kerangka evaluasi prioritas insiden yang memperhitungkan keterbatasan detektor dan biaya pemeriksaan peringatan oleh analis. |
|  | **Paper 12**<br>Selective LLM Consultation | Menyajikan analisis biaya alarm palsu dan serangan terlewat untuk menentukan kapan konsultasi LLM selektif dan fusi keputusan bermanfaat. |
| **RQ4**<br>Kapan mitigasi otonom lokal dan kolaboratif mengurangi kerugian tanpa melampaui batas gangguan layanan? | **Paper 1**<br>Cloud Backup for Ransomware Mitigation | Mengusulkan sistem pencadangan awan terisolasi dengan kompresi adaptif dan verifikasi integritas berkas hasil pemulihan. |
|  | **Paper 13**<br>Limits of Autonomous Intrusion Response | Mengusulkan metode untuk mengestimasi cakupan maksimum respons otonom dengan membatasi peluang terlampauinya ambang kerugian, gangguan trafik sah, atau beban analis. |
|  | **Paper 14**<br>Collaboration Safety Boundaries | Mengusulkan metode estimasi proporsi maksimum keputusan yang boleh berubah karena laporan mitra dengan membatasi risiko kerugian tambahan bagi penerima paling terdampak. |

### Catatan penyaji halaman 10C

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**

Perkiraan durasi 40 detik.

*Mulai dari RQ3, lalu tunjuk dua batas pada RQ4. Paper 13 juga mendukung RQ3 melalui tema T5.*

Pada RQ3, saya menilai insiden mana yang perlu diperiksa lebih dahulu dan kapan bantuan LLM mengurangi biaya kesalahan. Pada RQ4, Paper 13 mengukur seberapa sering sistem boleh bertindak sendiri. Paper 14 mengukur seberapa sering laporan mitra boleh mengubah keputusan itu tanpa menimbulkan risiko tambahan yang berlebihan bagi penerima paling terdampak.

Kembali ke contoh pencadangan, Paper 1 memeriksa apakah berkas dapat dipulihkan secara utuh. Dampak keputusan mitigasi terhadap pemulihan layanan masih perlu diuji pada layanan nyata.

---

## 11. Research Paper Publication Status

| Paper | Judul | Nama Publisher | Status |
|---:|---|---|---|
|  | A Feature-Reduced SSH Brute-Force Detection Method Using XGBoost on AWS Infrastructure | IES, 2026 | **Published** |
| 1 | Design of a cloud backup system based on multi-compression algorithms for ransomware attack mitigation | Institute of Advanced Engineering and Science (IAES)<br>**IJECE**<br>February 2027 | **Published** |
| 2 | [Semantic Feature Mapping for Cross-Network Intrusion Detection: Validation on a Controlled Cloud Testbed](../unswnb-15/paper2.md) | Institut Teknologi Bandung (ITB)<br>**JICTRA** | **Submitted** |
| 3 | [Strengthening network intrusion detection resilience through feature reduction and adversarial training against evasion attacks](../unswnb-15/paper3.md) | Institute of Advanced Engineering and Science (IAES)<br>**IJ-AI** | **Submitted** |

### Catatan penyaji halaman 11

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**

Perkiraan durasi 25 detik.

Dari 14 paper yang saya rencanakan, tiga sudah saya ajukan ke jurnal. Paper 1 membahas pemulihan data setelah serangan ransomware dan sudah terbit di IJECE. Paper 2 membahas pemetaan fitur lintas jaringan dan validasinya di AWS. Paper 3 menguji apakah reduksi fitur dan pelatihan adversarial dapat memperkuat ketahanan detektor terhadap serangan pengelakan. Keduanya sudah saya ajukan, masing-masing ke JICTRA dan IJ-AI.

*Judul lengkap Paper 1 sampai 14 tercantum di bagian 07A dan 07B. Untuk target jurnal dan kuartil tiap paper, gunakan [daftar judul dan target publikasi di roadmap](roadmap_disertasi.md#daftar-judul-paper-disertasi). Nama singkat pada diagram dan tabel kontribusi merangkum fokus penelitian.*

*Gunakan empat status untuk memperbarui tabel ini, yaitu Submitted, Revised, Accepted, dan Published. Tambahkan Paper 4 sampai 14 setelah masing-masing diajukan.*

*Status Paper 1 mengikuti informasi terbaru penulis. Edisi yang tercatat adalah Februari 2027. Sebelum sidang, cocokkan status dengan halaman artikel atau DOI. Jika baru ada surat penerimaan dan artikel belum terbit daring, gunakan Accepted.*

*Laman jurnal untuk rujukan penyaji tersedia di [IJECE](https://ijece.iaescore.com/index.php/IJECE), [IJ-AI](https://ijai.iaescore.com/index.php/IJAI), dan [JICTRA](https://journals.itb.ac.id/index.php/jictra).*

---

## 12. Research Summary and Expected Outcomes

| Aspek | Target penelitian |
|---|---|
| **Research Objective** | Mengembangkan arsitektur pertahanan siber otonom berbasis AI untuk mendeteksi dan menganalisis ancaman, mengambil keputusan, serta melakukan mitigasi. |
| **Research Scope** | Menjawab 4 pertanyaan penelitian melalui 6 tema yang menghubungkan pertahanan lokal dan kolaborasi antarorganisasi. |
| **Expected Scientific Contributions** | Mengembangkan metode deteksi dan pembelajaran adaptif serta kerangka untuk menentukan kapan sistem dapat bertindak sendiri, menggunakan bukti mitra, atau meminta tinjauan analis. |
| **Expected Research Outputs** | Menghasilkan 14 paper ilmiah yang bersama-sama mendukung satu arsitektur pertahanan siber otonom terintegrasi. |
| **Research Timeline** | Memulai penulisan disertasi pada semester 4 dan menargetkan penyelesaian naskah serta sidang akhir pada semester 5. |

> **Toward Intelligent, Adaptive, Collaborative, and Risk-Constrained Autonomous Cyber Defense.**

### Catatan penyaji halaman 12

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**

Perkiraan durasi 30 detik.

*Gunakan kembali contoh trafik pencadangan untuk menghubungkan keempat pertanyaan penelitian.*

Saat trafik pencadangan melonjak, sistem perlu mengenali ancaman meskipun pola trafik berubah. Pengalaman organisasi lain dapat membantu, tetapi sistem tetap perlu menilai bukti dan risiko sebelum bertindak. Jika penghentian trafik justru mengganggu pencadangan yang sah, kapan keputusan perlu diserahkan kepada analis? Keempat belas paper ini mendukung satu tujuan, yaitu merancang arsitektur yang menghubungkan deteksi hingga mitigasi dengan batas kewenangan yang terukur.

---

## 13. Thank You — Questions and Discussion

**Terima kasih.**

Hero Yudo Martono

### Catatan penyaji halaman 13

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**

Terima kasih atas perhatian Bapak dan Ibu penguji. Saya siap menjawab pertanyaan dan menerima masukan untuk menyempurnakan rancangan penelitian ini.

---

## Appendix A. State of the Art References for T1–T3

**T1. Intelligent Threat Detection**

[1] Sommer, R., & Paxson, V. (2010). [Outside the Closed World: On Using Machine Learning for Network Intrusion Detection](https://doi.org/10.1109/SP.2010.25). IEEE Symposium on Security and Privacy (S&P).

[2] Engelen, G., Rimmer, V., & Joosen, W. (2021). [Troubleshooting an Intrusion Detection Dataset: The CICIDS2017 Case Study](https://doi.org/10.1109/SPW53761.2021.00009). IEEE Security and Privacy Workshops (SPW).

[3] Liu, L., dkk. (2022). [Error Prevalence in NIDS Datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018](https://doi.org/10.1109/CNS56114.2022.9947235). IEEE CNS.

[4] Cantone, M., Marrocco, C., & Bria, A. (2024). [Machine Learning in Network Intrusion Detection: A Cross-Dataset Generalization Study](https://doi.org/10.1109/ACCESS.2024.3472907). IEEE Access.

[5] Fathima A H, N., Khraisat, A., Ibrahim S P, S., & Li, G. (2025). [Adaptive memory replay for network intrusion detection: Tackling data drift and catastrophic forgetting](https://doi.org/10.1016/j.comnet.2025.111712). Computer Networks.

**T2. Explainable and Trustworthy AI**

[6] Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). [On Calibration of Modern Neural Networks](https://proceedings.mlr.press/v70/guo17a.html). ICML.

[7] Geifman, Y., & El-Yaniv, R. (2019). [SelectiveNet: A Deep Neural Network with an Integrated Reject Option](https://proceedings.mlr.press/v97/geifman19a.html). ICML.

[8] Lundberg, S. M., dkk. (2020). [From local explanations to global understanding with explainable AI for trees](https://www.nature.com/articles/s42256-019-0138-9). Nature Machine Intelligence.

[9] Arreche, O., Guntur, T., & Abdallah, M. (2024). [XAI-IDS: Toward Proposing an Explainable Artificial Intelligence Framework for Enhancing Network Intrusion Detection Systems](https://www.mdpi.com/2076-3417/14/10/4170). Applied Sciences.

[10] Talpini, J., Sartori, F., & Savi, M. (2024). [Enhancing trustworthiness in ML-based network intrusion detection with uncertainty quantification](https://doi.org/10.1007/s40860-024-00238-8). Journal of Reliable Intelligent Environments.

**T3. Collaborative and Adaptive Learning**

[11] McMahan, B., dkk. (2017). [Communication-Efficient Learning of Deep Networks from Decentralized Data](https://proceedings.mlr.press/v54/mcmahan17a.html). AISTATS.

[12] Li, T., Sahu, A. K., Zaheer, M., Sanjabi, M., Talwalkar, A., & Smith, V. (2020). [Federated Optimization in Heterogeneous Networks](https://arxiv.org/abs/1812.06127). MLSys.

[13] Li, T., Hu, S., Beirami, A., & Smith, V. (2021). [Ditto: Fair and Robust Federated Learning Through Personalization](https://proceedings.mlr.press/v139/li21h.html). ICML.

[14] Sarhan, M., Layeghy, S., Moustafa, N., & Portmann, M. (2023). [Cyber Threat Intelligence Sharing Scheme Based on Federated Learning for Network Intrusion Detection](https://doi.org/10.1007/s10922-022-09691-3). Journal of Network and Systems Management.

[15] Carillo, R., dkk. (2026). [A Federated and Incremental Network Intrusion Detection System for IoT Emerging Threats](https://doi.org/10.1109/TNSM.2026.3675031). IEEE Transactions on Network and Service Management.

---

## Appendix B. State of the Art References for T4–T6

**T4. Threat Analysis and Intelligence**

[16] Hassan, W. U., dkk. (2019). [NoDoze: Combatting Threat Alert Fatigue with Automated Provenance Triage](https://doi.org/10.14722/ndss.2019.23349). NDSS.

[17] van Ede, T., dkk. (2022). [DEEPCASE: Semi-Supervised Contextual Analysis of Security Events](https://doi.org/10.1109/SP46214.2022.9833671). IEEE Symposium on Security and Privacy (S&P).

[18] Yang, L., dkk. (2024). [True Attacks, Attack Attempts, or Benign Triggers? An Empirical Measurement of Network Alerts in a Security Operations Center](https://www.usenix.org/conference/usenixsecurity24/presentation/yang-limin). USENIX Security.

[19] Jalalvand, F., dkk. (2024). [Alert Prioritisation in Security Operations Centres: A Systematic Survey on Criteria and Methods](https://doi.org/10.1145/3695462). ACM Computing Surveys.

[20] Cai, Y., dkk. (2026). [From Texts to Rules: Generating Sigma Rules with Large Language Models from Cyber Threat Reports](https://www.usenix.org/conference/usenixsecurity26/presentation/cai). USENIX Security.

**T5. Risk-Based Autonomous Decision Making**

[21] Kheir, N., dkk. (2010). [A Service Dependency Model for Cost-Sensitive Intrusion Response](https://doi.org/10.1007/978-3-642-15497-3_38). ESORICS.

[22] Stakhanova, N., dkk. (2012). [Towards Cost-Sensitive Assessment of Intrusion Response Selection](https://doi.org/10.3233/JCS-2011-0436). Journal of Computer Security.

[23] Mozannar, H., & Sontag, D. (2020). [Consistent Estimators for Learning to Defer to an Expert](https://proceedings.mlr.press/v119/mozannar20b.html). ICML.

[24] Foley, M., dkk. (2024). [Autonomous Network Defence using Reinforcement Learning](https://arxiv.org/abs/2409.18197). Versi arXiv 2409.18197.

[25] Popa, A., Taylor, A., & Al Mallah, R. (2026). [Learning Communication Between Heterogeneous Agents in Multi-Agent Reinforcement Learning for Autonomous Cyber Defence](https://arxiv.org/abs/2603.20279). Versi arXiv 2603.20279.

**T6. Autonomous Mitigation and Recovery**

[26] Continella, A., dkk. (2016). [ShieldFS: A Self-healing, Ransomware-aware Filesystem](https://doi.org/10.1145/2991079.2991110). ACSAC.

[27] Bartock, M., dkk. (2016). [Guide for Cybersecurity Event Recovery](https://csrc.nist.gov/pubs/sp/800/184/final). NIST Special Publication 800-184.

[28] Bouwman, X., dkk. (2022). [Helping Hands: Measuring the Impact of a Large Threat Intelligence Sharing Community](https://www.usenix.org/conference/usenixsecurity22/presentation/bouwman). USENIX Security.

[29] Wang, Z., dkk. (2024). [Ransom Access Memories: Achieving Practical Ransomware Protection in Cloud with DeftPunk](https://www.usenix.org/conference/osdi24/presentation/wang-zhongyu). USENIX OSDI.

[30] Marchioro, T., Saroui, B., & Olivereau, A. (2026). [Network Intrusion Response Systems: Towards Standardized Evaluation of Intrusion Response](https://doi.org/10.1007/978-3-032-16092-8_7). Lecture Notes in Computer Science.
