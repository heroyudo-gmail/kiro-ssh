## TL;DR

Federated NIDS research combines personalized FL, adversarial training, and few-shot/meta-learning but remains fragmented: robust cross-dataset FL with explicit semantic feature mapping and production-grade cloud deployment (e.g., AWS) are underexplored. Propose semantically aligned, adversarial-aware federated few-shot pipeline as a novel direction. Tambahan: pelaporan **Matthews Correlation Coefficient (MCC)** hampir tidak ada pada literatur FL‑NIDS (hanya 3 dari 78 paper yang ditelaah melaporkannya secara eksplisit), sehingga tabel baseline MCC pada bagian "Tabel baseline MCC untuk eksperimen FL‑NIDS berikutnya" dan Gap f menjadi dasar protokol evaluasi terstandar untuk penelitian berikutnya [18] [19] [20].

----

## State of the art FL NIDS

Ringkasan singkat tentang kapabilitas terkini dan posisi relatifnya terhadap CICDDoS2018 dan UNSW‑NB15 datasets. Beberapa studi menggabungkan federated aggregation, personalisasi, dan evaluasi adversarial, sementara penelitian few‑shot dan graf/semantic alignment mulai muncul tetapi masih terbatas secara penerapan cross‑dataset.

- **Survey dan landasan**: Federated learning (FL) untuk IDS telah dirangkum secara komprehensif, menyorot tantangan non‑IID, privasi, dan kebutuhan robustness terhadap serangan pembaruan jahat pada skema federated [1].
- **Agregasi dan personalisasi**: Pendekatan untuk menangani non‑IID dan heterogenitas meliputi personalized FL dan klasterisasi client (mis. DBSCAN/PFL) yang diuji pada dataset CICDDoS, menunjukkan peningkatan stabilitas dan akurasi pada skenario DDoS terdistribusi [2] .
- **Adversarial robustness dalam FL**: Beberapa karya menggabungkan mekanisme ketahanan—mis. adversarial training berbasis GAN untuk meningkatkan deteksi DDoS dan mengurangi sukses evasion dalam setting non‑federated, serta agregasi robust dan mekanisme pembobotan untuk menahan pembaruan berbahaya pada skema FL [3] [4] [5].
- **Few‑shot dan meta‑learning terdistribusi**: Metode federated few‑shot/meta‑learning dan prototypical transfer dirancang untuk adaptasi cepat terhadap serangan baru (zero/low‑shot) dan telah dilaporkan efektif pada benchmark intrusion datasets dalam eksperimen terdistribusi [6] [7] [8].
- **Feature alignment dan semantic‑like mapping**: Ada pendekatan yang menekankan **feature alignment** lintas klien atau penggunaan priors perilaku/graph reference untuk mengatasi heterogenitas fitur (mis. entente untuk graph NIDS dan Sentinel untuk multi‑faceted feature alignment) meskipun istilah "semantic feature mapping" eksplisit jarang digunakan dalam literatur FL‑NIDS yang disediakan [9] [10] [11].
- **Evaluasi dataset yang dipakai**: Beberapa studi FL/DDoS mengeksekusi eksperimen pada varian CIC‑DDoS (2019) dan UNSW‑NB15 atau dataset IDS lain; namun kombinasi eksplisit CICDDoS2018 + UNSW‑NB15 dalam satu pipeline federated dengan adversarial few‑shot belum tampak dominan dalam corpus ini [12] [13] [14].

----

## Research gaps utama

Pembukaan singkat yang mengaitkan gap yang diminta dengan temuan SOTA dan menggarisbawahi area yang membutuhkan kontribusi integratif.

- Gap a Integrasi FL dengan adversarial robustness untuk cross‑dataset NIDS  
  Pendekatan terpisah menangani adversarial robustness (GAN/FGSM, agregasi robust) dan pendekatan FL untuk heterogenitas; bukti tentang integrasi menyeluruh yang diuji secara cross‑dataset (mis. dari CICDDoS2018 ke UNSW‑NB15) masih terbatas. Beberapa studi memasukkan adversarial‑aware mekanisme atau robust aggregation di setting FL, namun klaim cross‑dataset robustness yang dievaluasi lintas dataset NIDS skala berbeda jarang ditunjukkan [5] [4] [15] [3]. Insufficient evidence untuk adanya studi yang sistematis mengevaluasi transfer robustness antar dataset NIDS besar dalam skema federated.

- Gap b Penggunaan semantic feature mapping dalam federated setting  
  Tidak ada bukti eksplisit penggunaan istilah atau metode “semantic feature mapping” yang terintegrasi dengan FL untuk NIDS dalam corpus ini; ada pekerjaan terkait **feature alignment** dan behaviour priors yang berfungsi serupa (menyatukan representasi klien) namun belum memformalkan peta semantik fitur yang dapat dipertukarkan antar klien dengan proteksi privasi penuh [10] [11] [9] [4]. Dengan demikian, **insufficient evidence** bahwa semantic feature mapping telah diadopsi secara eksplisit dan dievaluasi pada CICDDoS/UNSW‑NB15 dalam setting federated.

- Gap c Few‑shot learning dalam distributed NIDS  
  Federated few‑shot / meta‑learning muncul dan menunjukkan janji untuk zero/low‑shot deteksi, termasuk prototypical transfer dan federated meta‑learning yang diuji pada beberapa IDS dataset; namun aplikasi few‑shot yang teruji lintas‑dataset (mis. episodic transfer antara CICDDoS dan UNSW‑NB15) dan dikombinasikan dengan adversarial training dalam FL masih terbatas [7] [8] [6] . Evaluasi few‑shot sering dilakukan pada dataset terpisah atau domain khusus, bukan pada skenario cross‑dataset federated yang menyertakan DDoS dan general NIDS bersama.

- Gap d Skalabilitas dan heterogenisitas data antar server/klien federated  
  Banyak solusi mengusulkan mekanisme hierarki, klasterisasi, normalisasi agregasi, dan distillation untuk heterogenitas; demo juga memperlihatkan konvergensi terdegradasi pada data non‑IID dan kehadiran adversary [16] [2] [10] [15]. Meski demikian, bukti empiris pada skala produksi (ribuan klien, trafik nyata, heterogenitas protokol/feature sets) masih terbatas dan jaminan konvergensi bersama robustness + personalization jarang lengkap [4] [16]. 

- Gap e Evaluasi online dan real‑world deployment termasuk AWS  
  Beberapa studi memvalidasi pada testbed IoT edge (Raspberry Pi/Jetson) atau skenario simulasi device‑level, namun tidak ada bukti eksplisit dalam corpus bahwa pipeline FL‑NIDS yang menggabungkan adversarial few‑shot dan semantic mapping telah dideploy dan dievaluasi pada cloud publik skala AWS atau ekivalen production cloud dalam publikasi yang disediakan [14] [4]. Oleh karena itu, **insufficient evidence** tentang studi deployment dan pengukuran metrik online real‑time pada AWS bagi solusi gabungan tersebut.

- Gap f Pelaporan MCC dan baseline kuantitatif yang belum terstandar pada FL‑NIDS  
  Mayoritas studi FL‑NIDS melaporkan accuracy, F1, atau ROC/PR‑AUC [21] [22] [23] [24] [25] [26] [2], padahal pada data NIDS yang sangat tidak seimbang accuracy dapat menyesatkan. Dari 78 paper (2020–2026) yang ditelaah, hanya tiga yang melaporkan MCC secara eksplisit, dengan dataset, partisi, dan model yang berbeda sehingga tidak dapat dibandingkan langsung [18] [19] [20]. **Insufficient evidence** untuk rentang MCC yang mapan pada CIC‑DDoS2019/CSE‑CIC‑IDS2018 maupun pada skenario cross‑dataset federated; belum ada baseline MCC yang menyandingkan FedAvg, FedProx, SCAFFOLD, dan FedNova pada protokol yang sama [27].

----

## Rekomendasi novelty dan kontribusi penelitian

Pembukaan singkat yang menjelaskan tujuan rekomendasi: mengisi gap (a)–(f) dengan kontribusi konkret yang membangun dari hasil terdahulu.

- Arsitektur dan metode baru  
  - **Semantically aligned federated encoder**: Kembangkan encoder lokal yang memetakan fitur per‑paket/flow ke embedding semantik bersama via contrastive/graph alignment sehingga prototipe serangan bersifat interoperable antar klien tanpa berbagi data mentah; bangun alignment dengan secure contrastive loss dan privasi diferensial untuk melindungi representasi lokal. Ide ini menggabungkan konsep feature alignment dan graph reference dari Entente/Sentinel untuk membuat peta semantik lintas klien [9] [10] .  
  - **Adversarial‑aware prototypical federated meta‑learning**: Integrasikan prototypical knowledge transfer dengan adversarial training pada fase meta‑update server sehingga model cepat adaptif pada few‑shot serangan baru sambil tahan terhadap evasion (mis. gabungkan MAML/prototypical meta update dengan adversarial augmentation menggunakan GAN/FGSM) — membangun atas hasil prototypical/few‑shot federated dan GAN adversarial training [8] [6] [3] .  
  - **Semantically‑weighted robust aggregation**: Gunakan kesesuaian embedding semantik klien terhadap global prototipe untuk menimbang pembaruan saat agregasi, sehingga klien dengan representasi serupa berkontribusi lebih dan penyimpangan/pembaruan adversarial diminimalkan; pendekatan ini memadukan HADA‑style weighting dan similarity‑weighted aggregation [4] [11] .

- Eksperimen dan benchmark yang menjawab gap cross‑dataset dan deployment  
  - **Cross‑dataset evaluation protocol**: Rancang protokol leakage‑free cross‑dataset evaluation yang melatih pada subset klien berbasiskan CICDDoS2018 dan UNSW‑NB15 (mendukung heterogenitas fitur) untuk mengukur transferability, per‑client personalization, dan robustness terhadap adversarial evasion. Protokol ini memperluas ide validasi cross‑domain yang disarankan di beberapa studi meta/few‑shot [6] [7] .  
  - **Skenario adversarial terpadu**: Uji FGSM/PGD serta GAN‑generated evasive flows dalam setting federated, pada per‑client non‑IID split dan few‑shot episodes, untuk mengukur trade‑off accuracy vs robustness yang telah dikaji pada studi benchmarking adversarial namun belum dipadankan dengan cross‑dataset FL [17] [3] [4] .  
  - **Protokol evaluasi MCC terstandar (menjawab Gap f)**: Laporkan MCC bersama precision, recall, macro/weighted‑F1, dan ROC/PR‑AUC pada seluruh skenario (in‑dataset, cross‑dataset, adversarial, few‑shot) dengan baseline FedAvg/FedProx/SCAFFOLD/FedNova yang dijalankan ulang pada partisi dan preprocessing yang sama, sehingga menghasilkan tabel baseline MCC pertama untuk FL‑NIDS lintas dataset [18] [27].  
  - **Cloud testbed evaluation**: Deploy prototipe pada cloud testbed berskala (multi‑tenant instances) dan edge/testbed perangkat nyata untuk mengukur latency, komunikasi, dan sistemic robustness—membangun bukti yang melengkapi eksperimen testbed perangkat kecil yang ada [14] [16] .

- Metodologi pelindung privasi dan konvergensi  
  - **DP + similarity pruning**: Terapkan differential privacy pada update embedding dan tambahkan similarity pruning untuk menolak pembaruan outlier/adversarial, mengikuti filosofi HADA dan robust aggregation untuk menyeimbangkan privacy dan utility [4] .  
  - **Theoretical convergence under adversary + non‑IID**: Sediakan analisis konvergensi yang menggabungkan noise DP, pemilihan berbobot berbasis semantik, dan pembaruan adversarial, memperluas bukti konvergensi beberapa pendekatan yang ada [4] .

- Dampak dan kontribusi yang diharapkan  
  - **Novelty**: Pertama, formulasi eksplisit semantic feature mapping yang privasi‑preserving untuk FL‑NIDS; kedua, kombinasi adversarial training pada level meta/prototype untuk few‑shot cross‑dataset adaptation; ketiga, agregasi semantik‑berat yang mengurangi pengaruh pembaruan jahat sambil mendukung personalisasi. Pendekatan‑pendekatan ini menyintesiskan elemen yang ada (feature alignment, prototypical few‑shot, adversarial training) menjadi pipeline terpadu yang belum tampak lengkap dalam corpus [9] [7] [3] [4] [8] .  
  - **Kontribusi empiris**: Protokol cross‑dataset yang direkomendasikan dan public benchmark experimental suite (CICDDoS2018 ↔ UNSW‑NB15) untuk FL adversarial few‑shot akan mengisi kebutuhan evaluasi transferability dan robustness yang belum dipenuhi oleh studi yang ada [12] [13] [6] .

---- 

## Praktikal evaluasi dan langkah adopsi riset

Pembukaan singkat yang memetakan rencana evaluasi yang realistis untuk kontribusi di atas serta metrik yang prioritas.

- Rencana evaluasi eksperimental  
  - **Split dan skenario**: Buat skenario klien heterogen dengan fitur yang dipilih dari CICDDoS2018 dan UNSW‑NB15 (non‑IID flows, per‑client feature subset) dan definisikan few‑shot episodes untuk kelas serangan langka; bandingkan FedAvg, personalized FL, dan prototypical federated meta‑learner dengan/ tanpa semantic alignment [2] [6] [7] .  
  - **Adversarial suite**: Gunakan kombinasi serangan evasive: FGSM/PGD untuk perturbasi numerik dan GAN‑based sample generation untuk distribusi evasion realistis; ukur deteksi, false positive, dan attack success rate sebelum/ sesudah adversarial training seperti pada studi GADoT dan benchmarking adversarial [3] [17] .  
  - **Metrik operasional**: Laporkan global/client accuracy, **MCC**, macro‑F1, PR‑AUC, attack success rate, personalization gain per client, komunikasi per round, dan ketahanan terhadap poisoning/Byzantine updates mirip evaluasi pada HADA, Sentinel, dan Entente [4] [10] [9]; MCC wajib dilaporkan karena kelas serangan sangat tidak seimbang [18] [19] [20] .

- Validasi produksi dan deployment  
  - **Tahapan deployment**: Validasi pada testbed edge (Raspberry Pi/Jetson) untuk resource constraints, lalu skala ke cloud testbed untuk mengukur latensi/throughput dan pengelolaan multi‑tenant—studi serupa telah menggunakan kombinasi testbed nyata dan simulasi untuk mendemonstrasikan efisiensi dan ketahanan [14] [16] .  
  - **Observabilitas dan XAI**: Integrasikan XAI/feature stability (mis. SHAP) untuk menilai apakah semantic mapping mempertahankan interpretabilitas dan membantu operator menilai pembaruan klien, membangun praktik pelaporan yang dipakai HADA dan studi explainable FL IDS [4] [14] .

Jika Anda ingin, saya bisa menyusun sketsa arsitektur eksperimen (data splits, model stacks, loss functions) dan mock‑API per‑komponen untuk implementasi prototipe yang menggabungkan semantic mapping + adversarial prototypical federated meta‑learner.

----

## Tabel baseline MCC untuk eksperimen FL‑NIDS berikutnya

Bagian ini menjawab kebutuhan baseline kuantitatif berbasis MCC bagi Paper #3 (FL arsitektur paralel multi‑server) dan penelitian lanjutan. Hasil penelusuran 78 paper (2020–2026) menunjukkan bahwa **hanya tiga paper yang melaporkan MCC secara eksplisit**; nilai di bawah ini hanya yang dinyatakan dalam paper tersebut dan tidak diekstrapolasi.

### Tabel 1. Baseline MCC yang dilaporkan pada literatur FL‑NIDS

| No | Paper | Dataset | Metode FL | Skenario | MCC | Metrik pendamping | Ref. |
|---|---|---|---|---|---|---|---|
| 1 | Ali & Basulaim (2026), FedGCN‑BiLSTM | Gabungan ±2,5 juta sampel (UNSW‑NB15, IoT2025, EdgeIIoT, Extra) | FedProx + FedNova | 20 klien, 3 tingkat performa, non‑IID | 0,986 (terpusat); 0,79 → 0,90 (adaptive recovery) | Akurasi terpusat 99,12%; akurasi global 99,08%; macro‑F1 0,9456; AUC 99,88% | [18] |
| 2 | Khan & Naif, FL‑IDS ringan untuk IoT pertanian (RF feature selection + TCN) | UNSW‑NB15 | Tidak dirinci | Partisi non‑IID | 0,90–0,95 | Tidak dilaporkan | [19] |
| 3 | Deep & Arri, hybrid ML–DL–FL ber‑trust‑audit (multikelas IoT/IIoT) | Tidak jelas | FedProx | Non‑IID | 0,974396 | Tidak dilaporkan | [20] |

Catatan interpretasi:

- Nilai MCC pada Tabel 1 **tidak dapat dibandingkan langsung** karena perbedaan dataset, preprocessing, jumlah klien, skema partisi, dan arsitektur model. Tabel ini berfungsi sebagai **pembanding orde besaran** (MCC ≈ 0,79–0,99 pada skenario non‑IID), bukan sebagai target absolut.
- Nilai Khan & Naif [19] dan Deep & Arri [20] diperoleh dari ekstraksi teks lengkap dan sebaiknya diverifikasi ulang terhadap naskah asli sebelum dikutip sebagai angka pembanding dalam publikasi.
- **Insufficient evidence** untuk rentang MCC pada CIC‑DDoS2019 dan CSE‑CIC‑IDS2018; tidak ada paper pada corpus yang melaporkan MCC pada dataset tersebut dalam setting federated.

### Tabel 2. Paper FL‑NIDS relevan yang tidak melaporkan MCC (baseline non‑MCC)

| Paper | Dataset / setting | Metrik yang dilaporkan | Ref. |
|---|---|---|---|
| CALM‑FedIDS (Soomro & Siddiqui, 2025) | Data heterogen | ROC‑AUC, PR‑AUC, macro‑F1, kalibrasi | [21] |
| Alayed dkk. (2026) | WSN non‑IID; FedAvg/FedProx/SCAFFOLD | Akurasi, biaya komunikasi | [22] |
| Nayak dkk. (2026), hybrid FL | Lingkungan jaringan heterogen | Akurasi, F1, ROC/PR | [23] |
| Mahadik dkk. (2024), Edge‑FL | CIC‑DDoS2019 | Akurasi | [24] |
| Kartadie dkk. (2026), federated heterogeneous ensemble | CICDDoS2019, low‑rate DDoS | Akurasi, F1 | [25] |
| Tillu dkk. (2026), GAT + FL | Graf trafik jaringan | Akurasi, macro‑F1 | [26] |
| FedDB (Lee dkk., 2024) | CICDDoS2019 | Akurasi | [2] |

Paper‑paper pada Tabel 2 dapat dijadikan baseline arsitektur dan dataset, tetapi MCC‑nya harus **dihitung ulang** (replikasi) bila ingin dibandingkan pada metrik yang sama.

### Algoritma FL yang direkomendasikan sebagai baseline

Johnsson dkk. (2026) membandingkan algoritma FL untuk deteksi intrusi dan tidak menemukan satu algoritma yang unggul pada semua kondisi [27]. Baseline yang disarankan untuk Paper #3:

- **FedAvg**: referensi dasar.
- **FedProx**: penanganan client drift pada data non‑IID (juga dipakai oleh [18] dan [20]).
- **SCAFFOLD**: koreksi drift dengan control variate [22] [27].
- **FedNova**: normalisasi jumlah langkah lokal [18] [27].
- **FedAdam/FedYogi**: agregasi dengan optimizer adaptif di sisi server [27].

### Protokol pelaporan MCC yang diusulkan (penghubung dengan Paper #1 dan #2)

1. **Metrik inti**: MCC (biner dan multikelas), macro‑F1, weighted‑F1, precision, recall per kelas, ROC‑AUC/PR‑AUC; accuracy hanya sebagai metrik pelengkap.
2. **Konfigurasi wajib dicatat**: jumlah klien/server, skema partisi (IID vs non‑IID, parameter Dirichlet bila dipakai), jumlah round, preprocessing, serta pemisahan data bebas kebocoran.
3. **Skenario**: (i) in‑dataset federated, (ii) cross‑dataset CICDDoS2018 ↔ UNSW‑NB15 dengan semantic feature mapping (kontinuitas Paper #1), (iii) di bawah serangan evasion dengan dan tanpa adversarial training (kontinuitas Paper #2), (iv) few‑shot episodik, dan (v) arsitektur paralel multi‑server (Paper #3).
4. **Pembanding**: baseline terpusat (upper bound, seperti MCC 0,986 pada [18]) dan baseline FL pada bagian sebelumnya; laporkan rerata ± simpangan baku dari beberapa seed.
5. **Penilaian kontribusi**: gunakan selisih MCC terhadap baseline FedAvg/FedProx dan MCC retention di bawah serangan (MCC adversarial / MCC bersih) sebagai metrik utama klaim novelty.

Keterbatasan: basis bukti MCC kecil (3 paper), nilai bukan hasil replikasi, dan tidak ada MCC yang terverifikasi pada CIC‑DDoS2019/CSE‑CIC‑IDS2018. Kelangkaan pelaporan ini sendiri merupakan celah yang dapat dijadikan kontribusi (Gap f).

## References

[1]A. Khraisat, A. Alazab, T. Jan, and A. Jr. Gopez, “Survey on Federated Learning for Intrusion Detection System: Concept, Architectures, Aggregation Strategies, Challenges, and Future Directions,” ACM Computing Surveys, Aug. 2024, doi: 10.1145/3687124.

[2]Y.-C. Lee, W.-C. Chien, and Y.-C. Chang, “FedDB: A Federated Learning Approach Using DBSCAN for DDoS Attack Detection,” Applied Sciences, Nov. 2024, doi: 10.3390/app142210236.

[3]“GADoT: GAN-based Adversarial Training for Robust DDoS Attack Detection,” Jan. 2022, doi: 10.48550/arxiv.2201.13102.

[4]G. Chandu, T. S. Karthik, and B. Parag, “Federated Learning for Distributed IoT Security: A Privacy-Preserving Approach to Intrusion Detection,” IEEE Access, pp. 1–1, Jan. 2025, doi: 10.1109/access.2025.3592481.

[5]A. Mazroa, “FORT-IDS: a federated, optimized, robust and trustworthy intrusion detection system for IIoT security: A. Al Mazroa”, [Online]. Available: https://www.nature.com/articles/s41598-025-31025-x

[6]Y. Hu, J. Wu, G. Li, J. Li, and J. Cheng, “Privacy-Preserving Few-Shot Traffic Detection Against Advanced Persistent Threats via Federated Meta Learning,” IEEE Transactions on Network Science and Engineering, vol. 11, pp. 2549–2560, May 2024, doi: 10.1109/tnse.2023.3304556.

[7]Q. Mao, X. Lin, G. Li, and J. Li, “FeCoGraph: Label-aware federated graph contrastive learning for few-shot network intrusion detection,” IEEE Transactions on Information Forensics and Security, doi: 10.1109/tifs.2025.3541890.

[8]K. Yin, J. Zhang, Z. Xia, and C. Yu, “FedPKT: Robust Cross-Domain Few-Shot Intrusion Detection via Prototypical Knowledge Transfer”, [Online]. Available: https://ieeexplore.ieee.org/abstract/document/11360061/

[9]J. Xu, C. Li, Y. Zheng, and Z. Li, “Entente: Cross-silo Intrusion Detection on Network Log Graphs with Federated Learning,” arXiv.org, vol. abs/2503.14284, Mar. 2025, doi: 10.48550/arxiv.2503.14284.

[10]S. Gurpreet, S. Keshav, Rajalakshmi. P. Rajalakshmi. P, and X. Yong, “Sentinel: Dynamic Knowledge Distillation for Personalized Federated Intrusion Detection in Heterogeneous IoT Networks,” Oct. 2025, doi: 10.48550/arxiv.2510.23019.

[11]M. Khalid, U. Zukaib, M. Al-Rakhami, and A. M. Alamri, “Fedcross‐VAN: Federated Cross‐Domain Behavior Alignment for VANET Intrusion Detection,” Transactions on emerging telecommunications technologies, vol. 37, Dec. 2025, doi: 10.1002/ett.70309.

[12]A. F. I. M. Zainudin, R. Akter, D.-S. Kim, and J.-M. Lee, “FedDDoS: An Efficient Federated Learning-based DDoS Attacks Classification in SDN-Enabled IIoT Networks,” pp. 1279–1283, Oct. 2022, doi: 10.1109/ICTC55196.2022.9952610.

[13]S. Saha, M. I. Sayed, M. Faezipour, and S. Bhatt, “Resilient Federated Learning for DDoS Detection with Multi-Krum Aggregation and Anomaly Detection,” July 2025, doi: 10.1109/smartnets65254.2025.11106859.

[14]K. S, V. Malathi, B. J. Lakshmi, A.V.Sriharsha, T. D. Kumar, and T. Lakshmibai, “Federated and Explainable Intrusion Detection Systems for Large-Scale Heterogeneous Networks using Ensemble Deep Learning,” pp. 1133–1139, Dec. 2025, doi: 10.1109/icacrs67045.2025.11324277.

[15]L. Lavaur, Y. Busnel, and F. Autrel, “Demo: Highlighting the Limits of Federated Learning in Intrusion Detection,” pp. 1416–1419, July 2024, doi: 10.1109/icdcs60910.2024.00135.

[16]S. Ali, R. Alireza, and A. Mahmood, “Mist-Assisted Federated Learning for Intrusion Detection in Heterogeneous IoT Networks,” Nov. 2025, doi: 10.48550/arxiv.2511.00271.

[17]H. Dadhwal, M. de Abreu, N. Parvizi, and S. Saha, “Benchmarking the adversarial resilience of machine learning models for DDoS detection,” Array, vol. 29, pp. 100664–100664, Jan. 2026, doi: 10.1016/j.array.2025.100664.