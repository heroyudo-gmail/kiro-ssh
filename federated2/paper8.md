# Federated Continual Learning for Adaptive Network Intrusion Detection under Evolving Traffic and Emerging Attacks

> Status: **Kerangka Awal Paper 8** (Folder `federated2/`). Rencana lengkap: `rencana8.md`.
> Mengadopsi fondasi protokol MCC, 4 dataset heterogen, dan baseline FL dari Paper 7, lalu diperluas ke skenario *Continual Learning* ($T_1 \to T_2 \to T_3 \to T_4$).

**Penulis:** Hero Yudo Martono, Iwan Syarif, Ferry Astika Saputra (Politeknik Elektronika Negeri Surabaya).

---

## Abstrak

Sistem deteksi intrusi jaringan (*Network Intrusion Detection System*, NIDS) terdistribusi tidak hanya menghadapi perbedaan skema fitur dan skala antar-jaringan, tetapi juga menghadapi lalu lintas yang terus berevolusi (*concept drift*) serta kemunculan serangan baru (*emerging attacks*). Ketika model *Federated Learning* (FL) diperbarui secara berurutan mengikuti fase waktu baru, model konvensional maupun model *personalized FL* statis mengalami *catastrophic forgetting* terhadap pola serangan lama. Makalah ini meneliti **Federated Continual Learning (FCL)** pada empat fase evolusi jaringan (`UNSW-NB15` $\to$ `CIC-IDS2017` $\to$ `CSE-CIC-IDS2018` $\to$ `CIC-DDoS2019`) menggunakan protokol empat metrik MCC yang diperluas dengan metrik *continual learning* (*Average MCC*, *Backward Transfer / Forgetting*, dan *Forward Transfer*). Kami membandingkan baseline non-continual (`FedAvg`, `WCA-FedAvg`, `FedPer`, `FedPer-Cal`) dengan metode FCL standar (`FedEWC`, `FedReplay`, `FedLwF`) serta metode usulan **`FCL-PerCal`** yang memadukan *experience replay* ringkas, regularisasi *Elastic Weight Consolidation* (EWC), *soft-mixing* lapisan fitur, dan kalibrasi *threshold* MCC. Hasil: **[TBD]**.

**Kata kunci:** federated continual learning; network intrusion detection; evolving traffic; emerging attacks; catastrophic forgetting; personalized federated learning; MCC.

---

## 1. Introduction

Lalu lintas jaringan dan teknik serangan siber terus berubah dari waktu ke waktu. Meskipun *Federated Learning* (FL) memungkinkan organisasi melatih NIDS secara kolaboratif tanpa membagikan data mentah [1–4], sebagian besar studi FL-NIDS mengasumsikan distribusi trafik bersifat statis (*one-shot training*). Di sisi lain, sebagian besar studi juga hanya melaporkan akurasi atau F1 gabungan pada data yang tidak seimbang—dari 78 makalah FL-NIDS periode 2020–2026 yang ditelaah, hanya tiga makalah yang melaporkan *Matthews Correlation Coefficient* (MCC) secara eksplisit.

Pada studi kami sebelumnya (Paper 7), metode agregasi global berkeadilan (`WCA-FedAvg`) dan personalisasi terkalibrasi (`FedPer-Cal`) berhasil mengatasi heterogenitas statis lintas empat dataset. Namun, ketika jaringan dihadapkan pada **aliran waktu yang berurutan** ($T_1 \to T_2 \to T_3 \to T_4$) dan **kemunculan serangan baru** (*emerging attacks*), pelatihan berulang pada data baru berisiko menyebabkan *catastrophic forgetting* terhadap serangan lama, sedangkan pembekuan model menghambat adaptasi pada serangan baru.

Makalah ini menjembatani kesenjangan tersebut dengan kontribusi utama:
1. **Protokol Evaluasi Continual MCC:** memperluas protokol 4-metrik MCC (`Mean`, `Worst-Client`, `Balanced Pooled`, `Pooled`) dengan *Average MCC*, *Backward Transfer* ($\text{BWT}_{\text{MCC}}$), dan *Forward Transfer* ($\text{FWT}_{\text{MCC}}$) pada empat dataset lintas-tahun (`2015` $\to$ `2017` $\to$ `2018` $\to$ `2019`).
2. **Audit *Catastrophic Forgetting* pada FL Statis:** mengukur secara kuantitatif seberapa besar `FedAvg`, `WCA-FedAvg`, `FedPer`, dan `FedPer-Cal` kehilangan kemampuan deteksi pada fase lama setelah beradaptasi ke fase baru.
3. **Metode Usulan `FCL-PerCal`:** menggabungkan *compact replay buffer* dan penalti EWC dengan *soft-mixing* lapisan pertama serta kalibrasi *threshold* MCC untuk menjaga stabilitas (*retention*) sekaligus plastisitas terhadap *emerging attacks*.
4. **Analisis Biaya Memori & Cloud S3:** mengukur jejak memori *buffer*, waktu komputasi, dan biaya pertukaran bobot di AWS.

---

## 2. Related Work

*FL untuk deteksi intrusi dan kelangkaan metrik MCC.* FL memungkinkan kolaborasi NIDS menjaga privasi data lokal [1–4], dengan berbagai perbaikan optimasi sejak FedAvg [30] untuk trafik DDoS dan IoT [7–10], [28], [29]. Namun mayoritas studi memakai metrik akurasi/F1 pada data *imbalanced*, dengan hanya 3 dari 78 makalah (2020–2026) yang melaporkan MCC.

*Heterogenitas, personalisasi, dan adaptasi serangan langka.* Pergeseran antar-dataset menurunkan performa model global [5], yang ditangani oleh FedProx [31], SCAFFOLD [32], FedNova [33], FedAdam [34], klasterisasi/penyelarasan [6], [12–14], serta personalisasi seperti FedPer [35] dan Sentinel [11]. Untuk serangan baru dan data terbatas, *federated meta-learning* dan *few-shot* [25–27] menunjukkan hasil menjanjikan, namun belum dirancang untuk pembaruan berkelanjutan multi-fase tanpa melupakan tugas lama.

*Federated Continual Learning (FCL).* Pada *continual learning*, metode seperti *Elastic Weight Consolidation* (EWC), *Experience Replay*, dan *Learning without Forgetting* (LwF) mencegah *catastrophic forgetting* saat belajar sekuensial. **[TODO: tambahkan 5–8 sitasi FCL & Continual NIDS setelah verifikasi DOI, misal FedWeIT, CFeD, EWC]**.

*Muara ke penelitian ini.* Belum ada studi FL-NIDS yang mengevaluasi mekanisme FCL bersama personalisasi (`FCL-PerCal`) di bawah protokol MCC terstandar pada evolusi empat dataset lintas-ekstraktor (`2015` $\to$ `2017` $\to$ `2018` $\to$ `2019`) serta skenario *emerging attacks*.

---

## 3. Problem Setting and Evaluation Protocol

### 3.1 Evolving Network Phases & Heterogeneous Clients

Empat dataset dari Paper 7 ditata sebagai empat fase evolusi berurutan ($T_1 \to T_2 \to T_3 \to T_4$) menggunakan skema input **F76P** ($d = 77$: 9 fitur inti + 67 fitur CIC/*zero-pad* + 1 indikator):

*Tabel 1. Empat fase evolusi lalu lintas dan serangan.*

| Phase | Node / Year | Dataset | Extractor | Features (Raw $\to$ Used) | Role in Continual Learning |
|---|---|---|---|---|---|
| $T_1$ | **15** (2015) | UNSW-NB15 | Argus/Bro | 42 $\to$ 9 | Fase awal (general intrusion, skala berbeda) |
| $T_2$ | **2017** | CIC-IDS2017 | CICFlowMeter | 76 $\to$ 76 | Evolusi ekstraktor & serangan web/brute-force |
| $T_3$ | **2018** | CSE-CIC-IDS2018 | CICFlowMeter | 76 $\to$ 76 | Pergeseran skala & distribusi trafik baru |
| $T_4$ | **2019** | CIC-DDoS2019 (`01-12` $\to$ `03-11`) | CICFlowMeter | 76 $\to$ 76 | *Emerging attacks* (DDoS refleksi & `Portmap` baru) |

### 3.2 Continual MCC Evaluation Protocol

Berdasarkan rumus baku MCC dari *confusion matrix* $\mathbf{C} = (\text{TP}, \text{TN}, \text{FP}, \text{FN})$:

$$\text{MCC}(\mathbf{C}) = \frac{\text{TP}\cdot\text{TN} - \text{FP}\cdot\text{FN}}{\sqrt{(\text{TP}+\text{FP})(\text{TP}+\text{FN})(\text{TN}+\text{FP})(\text{TN}+\text{FN})}}$$

Jika $M_{i,j}$ menyatakan MCC pada data uji fase $j$ setelah model selesai dilatih pada fase $i$ ($i, j \in \{1,\dots,T\}$), kami melaporkan:
1. **Average MCC ($\bar{M}_T$):** $\frac{1}{T}\sum_{j=1}^{T} M_{T,j}$ — performa rata-rata pada seluruh fase setelah fase terakhir $T$.
2. **Worst-Phase / Worst-Client MCC:** $\min_{j \le T} M_{T,j}$ — menjamin tidak ada fase/klien lama yang hancur.
3. **Backward Transfer / Forgetting ($\text{BWT}_{\text{MCC}}$):** $\frac{1}{T-1}\sum_{j=1}^{T-1} (M_{T,j} - M_{j,j})$ — nilai negatif menunjukkan seberapa besar model melupakan fase lama (*catastrophic forgetting*).
4. **Forward Transfer ($\text{FWT}_{\text{MCC}}$):** kemampuan model beradaptasi pada fase/serangan baru $j$ dibanding baseline awal.

---

## 4. Baseline, Continual FL, and Proposed Strategy

Seluruh strategi memakai arsitektur MLP identik ($77 \to 128 \to 64 \to 1$), pra-pemrosesan *signed-log* + *z-score* lokal, Adam ($\text{lr}=10^{-3}$), 30 ronde (1 epoch lokal/ronde) per fase **[TBD]**.

### 4.1 Non-Continual FL Baselines (dari Paper 7)
1. **FedAvg [30]:** rata-rata bobot standar tiap fase tanpa memori masa lalu.
2. **WCA-FedAvg:** agregasi global berbasis validasi klien terburuk.
3. **FedPer [35]:** lapisan pertama lokal, lapisan atas global (tanpa proteksi antar-fase).
4. **FedPer-Cal:** *soft-mixing* lapisan pertama ($\alpha=0.7$) + kalibrasi *threshold* MCC.

### 4.2 Standard Continual FL Baselines
5. **FedEWC:** menambahkan penalti kuadratik *Elastic Weight Consolidation* $\frac{\lambda}{2}\sum_i F_i (\theta_i - \theta_{i, t-1}^*)^2$ pada bobot penting fase sebelumnya.
6. **FedReplay:** setiap klien menyimpan *replay buffer* ringkas berisi $B$ sampel berstrata dari fase lama untuk dicampur saat melatih fase baru.
7. **FedLwF (*Learning without Forgetting*):** menambahkan *knowledge distillation loss* terhadap keluaran model fase sebelumnya.

### 4.3 Proposed Strategy: `FCL-PerCal`
8. **FCL-PerCal (*Federated Continual Personalized & Calibrated Learning*):** menggabungkan mekanisme memori jangka panjang (*compact replay buffer* + regularisasi EWC ringan pada lapisan berbagi $W_2, W_3$) dengan adaptasi cepat *soft-mixing* pada $W_1$ serta kalibrasi *threshold* $\tau_k^*$ berbasis MCC pada fase baru maupun lama—sehingga tahan terhadap *forgetting* sekaligus responsif pada *emerging attacks*.

---

## 5. Experimental Setup and Results

### 5.1 Experimental Setup
Lima *seed* `{13, 42, 101, 202, 303}` pada **AWS SageMaker `ml.m5.2xlarge`** (`float32`, `BATCH=1024`, pengaman waktu `25` menit, transport & penyimpanan hasil di Amazon S3 `federated2/`). **[TBD]**

### 5.2 RQ1: Seberapa Parah *Catastrophic Forgetting* pada FL Statis?
*Tabel 2. Evaluasi sekuensial $T_1 \to T_2 \to T_3 \to T_4$ untuk baseline non-continual (rata-rata ± 95% CI, 5 seed).*

| Method | Average MCC ($\bar{M}_T$) | Worst-Phase MCC | $\text{BWT}_{\text{MCC}}$ (Forgetting) |
|---|---|---|---|
| FedAvg | 0.3918 ± 0.0283 | 0.1260 ± 0.0097 | -0.4895 ± 0.0412 |
| WCA-FedAvg | 0.3909 ± 0.0308 | 0.1208 ± 0.0140 | -0.4908 ± 0.0451 |
| FedPer | 0.3890 ± 0.0276 | 0.1156 ± 0.0221 | -0.4931 ± 0.0389 |
| FedPer-Cal | 0.4300 ± 0.0301 | 0.1814 ± 0.0127 | -0.5041 ± 0.0346 |

Seluruh metode FL statis dari Paper 7 mengalami *catastrophic forgetting* berat ($\text{BWT}_{\text{MCC}} \approx -0.49$ hingga $-0.50$): begitu selesai beradaptasi ke `2019` ($T_4$), performa pada fase lama `2017` dan `2018` anjlok ke `0.12–0.24`.

### 5.3 RQ2: Perbandingan Metode Continual FL pada *Evolving Traffic*
*Tabel 3. Perbandingan Continual FL vs `FCL-PerCal` (rata-rata ± 95% CI, 5 seed).*

| Method | Average MCC ($\bar{M}_T$) | Worst-Phase MCC | $\text{BWT}_{\text{MCC}}$ | $\text{FWT}_{\text{MCC}}$ |
|---|---|---|---|---|
| FedEWC | 0.4122 ± 0.0195 | 0.1184 ± 0.0204 | -0.4646 ± 0.0309 | -0.1213 |
| FedLwF | 0.5151 ± 0.0234 | 0.3761 ± 0.0266 | -0.2831 ± 0.0273 | **-0.0879** |
| FedReplay | 0.7417 ± 0.0149 | 0.4115 ± 0.0432 | **-0.0276 ± 0.0186** | -0.0996 |
| **FCL-PerCal *(Proposed)*** | **0.7851 ± 0.0116** | **0.5726 ± 0.0569** | -0.0299 ± 0.0140 | -0.0979 |

**FCL-PerCal** unggul secara statistik atas seluruh pembanding pada *Average MCC* (`0.7851`, $p=0.0160$ vs `FedReplay`, $p \le 2\times 10^{-5}$ vs `FedLwF`/`FedEWC`/`FedAvg`) dan *Worst-Phase MCC* (`0.5726`, $+0.161$ di atas `FedReplay`, $p=0.0113$), sambil menekan *forgetting* hingga mendekati nol ($\text{BWT}_{\text{MCC}} = -0.0299$).

### 5.4 RQ3: Adaptasi pada *Emerging Attacks*
*Tabel 4. Deteksi serangan baru (`cic2019` dengan 1\% dan 5\% sampel adaptasi) serta retensi fase lama (rata-rata 5 seed).*

| Adapt Fraction & Method | Emerging Recall | Emerging MCC | Old-Phase Retention MCC |
|---|---|---|---|
| **1% (`~109` sampel):** FedPer-Cal (non-CL) | 0.8817 | **0.7098** | 0.3434 |
| **1%:** FedEWC | **0.8954** | 0.6891 | 0.2646 |
| **1%:** FedReplay | 0.6077 | 0.5327 | 0.7025 |
| **1%:** **FCL-PerCal *(Proposed)*** | 0.8360 | 0.6925 | **0.7587** |
| **5% (`~546` sampel):** FedPer-Cal (non-CL) | 0.8727 | 0.7550 | 0.3174 |
| **5%:** FedEWC | **0.8885** | 0.7482 | 0.2688 |
| **5%:** FedReplay | 0.8563 | 0.7977 | 0.6950 |
| **5%:** **FCL-PerCal *(Proposed)*** | 0.8801 | **0.8109** | **0.7258** |

Temuan RQ3 membuktikan keunggulan ganda **FCL-PerCal** (*stability–plasticity balance*): pada adaptasi **1%**, `FedPer-Cal` dan `FedEWC` melupakan fase lama (`0.3434` dan `0.2646`), sedangkan `FedReplay` gagal beradaptasi cepat (`Emerging MCC 0.5327`). **FCL-PerCal** mempertahankan *Emerging MCC* tinggi (`0.6925`, $+0.160$ atas `FedReplay`) sekaligus meraih retensi fase lama tertinggi (**`0.7587`**). Pada adaptasi **5%**, **FCL-PerCal** unggul terbaik pada *Emerging MCC* (**`0.8109`**) dan retensi fase lama (**`0.7258`**) secara bersamaan.

### 5.5 RQ4: Biaya Memori Buffer, Komputasi, dan Cloud S3
*Tabel 5. Ablasi ukuran replay buffer ($B \in \{100, 500, 1000\}$) dan biaya S3.*

| Configuration | Buffer RAM (KB) | Time / Phase (s) | S3 Payload (KB/round) | Average MCC |
|---|---|---|---|---|
| FedReplay ($B=500$) | [TBD] | [TBD] | [TBD] | [TBD] |
| **FCL-PerCal ($B=500$)** | **[TBD]** | **[TBD]** | **[TBD]** | **[TBD]** |

---

## 6. Discussion and Conclusion

**[TBD]** Disusun setelah eksperimen `p8_01`–`p8_03` selesai dijalankan dan dianalisis.

---

## References

> Referensi awal `[1]–[35]` diadopsi dari Paper 7 & `soa_fl.md`. Tambahkan sitasi *Federated Continual Learning* (`[36]+`) setelah verifikasi DOI.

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

[27] K. Yin, J. Zhang, Z. Xia, dan C. Yu, "FedPKT: robust cross-domain few-shot intrusion detection via prototypical knowledge transfer," *IEEE Xplore* (Doc. 11360061).

[28] A. F. I. M. Zainudin, R. Akter, D.-S. Kim, dan J.-M. Lee, "FedDDoS: an efficient federated learning-based DDoS attacks classification in SDN-enabled IIoT networks," *Proc. IEEE ICTC*, Oct. 2022, pp. 1279–1283, doi: 10.1109/ICTC55196.2022.9952610.

[29] K. S., V. Malathi, B. J. Lakshmi, A. V. Sriharsha, T. D. Kumar, dan T. Lakshmibai, "Federated and explainable intrusion detection systems for large-scale heterogeneous networks using ensemble deep learning," *Proc. IEEE ICACRS*, Dec. 2025, pp. 1133–1139, doi: 10.1109/icacrs67045.2025.11324277.

[30] H. B. McMahan, E. Moore, D. Ramage, S. Hampson, dan B. Agüera y Arcas, "Communication-efficient learning of deep networks from decentralized data," *Proc. AISTATS (PMLR 54)*, 2017, pp. 1273–1282, doi: 10.48550/arXiv.1602.05629.

[31] T. Li, A. K. Sahu, M. Zaheer, M. Sanjabi, A. Talwalkar, dan V. Smith, "Federated optimization in heterogeneous networks," *Proc. MLSys*, vol. 2, 2020, pp. 429–450, doi: 10.48550/arXiv.1812.06127.

[32] S. P. Karimireddy, S. Kale, M. Mohri, S. J. Reddi, S. U. Stich, dan A. T. Suresh, "SCAFFOLD: stochastic controlled averaging for federated learning," *Proc. ICML (PMLR 119)*, 2020, pp. 5132–5143, doi: 10.48550/arXiv.1910.06378.

[33] J. Wang, Q. Liu, H. Liang, G. Joshi, dan H. V. Poor, "Tackling the objective inconsistency problem in heterogeneous federated optimization," *Proc. NeurIPS*, vol. 33, 2020, doi: 10.48550/arXiv.2007.07481.

[34] S. J. Reddi *et al.*, "Adaptive federated optimization," *Proc. ICLR*, 2021, doi: 10.48550/arXiv.2003.00295.

[35] M. G. Arivazhagan, V. Aggarwal, A. K. Singh, dan S. Choudhary, "Federated learning with personalization layers," *arXiv:1912.00818*, 2019, doi: 10.48550/arXiv.1912.00818.
