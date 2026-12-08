# Survei Komprehensif Large Language Models (LLM) dalam Keamanan Siber: Taksonomi, Paradigma Pertahanan, Analisis Kerentanan, dan Arah Riset Masa Depan

## 1. Pendahuluan dan Evolusi Paradigma Keamanan Siber Berbasis AI

Perkembangan pesat kecerdasan buatan, khususnya kemunculan Large Language Models (LLM) yang dibangun di atas arsitektur *Transformer* dan mekanisme atensi mandiri (*self-attention*), telah menandai era baru dalam domain keamanan siber. Jaringan dan sistem komputasi modern menghadapi peningkatan eksponensial dalam kompleksitas dan frekuensi ancaman siber, mulai dari intrusi jaringan canggih hingga serangan perangkat lunak multi-tahap. Dalam konteks pertahanan jaringan, sistem deteksi intrusi (*Network Intrusion Detection Systems* atau NIDS) telah melalui transformasi bertahap selama lebih dari empat dekade yang mencerminkan adaptasi terhadap eskalasi kecanggihan serangan.

Lintasan evolusi NIDS dapat dikelompokkan ke dalam empat fase utama yang merefleksikan pergeseran kapabilitas deteksi:
- **Predefined NIDS (Era 1980-an)**: Sistem generasi pertama seperti Haystack dan Snort bertumpu pada pencocokan pola statis berbasis tanda tangan (*signature-based*) dan aturan deterministik. Meskipun sangat efisien dalam memitigasi serangan yang telah dipetakan, sistem ini tidak memiliki fleksibilitas terhadap ancaman baru (*zero-day*) tanpa intervensi pembaruan pustaka tanda tangan secara manual.
- **Statistical NIDS (Era 1990-an)**: Untuk mendeteksi deviasi anomali, sistem statistik seperti SPADE memperkenalkan pemodelan profil dasar (*baseline*) perilaku lalu lintas normal. Namun demikian, tingginya fluktuasi lalu lintas pada jaringan dinamis mengakibatkan laju positif palsu (*false positive rate*) yang luar biasa tinggi, yang memicu kelelahan peringatan (*alert fatigue*) pada analis keamanan.
- **Intelligent NIDS (Era 2000-an)**: Penerapan Machine Learning (ML) dan Deep Learning (DL)—sebagaimana diadopsi dalam arsitektur modern seperti Splunk dan Suricata—memperkenalkan deteksi berbasis pola adaptif melalui klasifikasi terawasi (*supervised*), klasterisasi tak terawasi (*unsupervised*), dan metode *ensemble*. Kendati memiliki akurasi yang lebih baik, sistem cerdas ini memiliki kelemahan mendasar: beroperasi sebagai kotak hitam (*black box*) yang minim transparansi keputusan, sangat bergantung pada fitur terstruktur seperti *packet headers*, dan memerlukan pelatihan ulang (*retraining*) berkala yang memakan sumber daya besar.
- **Cognitive NIDS (Era 2020-an hingga Kini)**: Kemunculan LLM memicu lahirnya sistem kognitif yang memadukan pemrosesan data jaringan terstruktur dengan korpora data tidak terstruktur yang masif, seperti catatan log sistem, laporan *Cyber Threat Intelligence* (CTI), percakapan email, dan basis pengetahuan kerentanan publik (CVE dan taksonomi MITRE ATT&CK). Sistem kognitif ini melampaui deteksi anomali titik tunggal dengan menawarkan penalaran kontekstual (*contextual reasoning*), rekonstruksi rantai serangan terdistribusi seperti *Advanced Persistent Threats* (APTs), penjelasan semantik yang dapat diverifikasi manusia (*explainability*), serta koordinasi respons otomatis.

Fleksibilitas semantik dan kemampuan penalaran LLM memunculkan dinamika dwiguna (*dual-use*). Di satu sisi, LLM menjadi benteng pertahanan yang tangguh (*The Good*), merevolusi siklus hidup rekayasa perangkat lunak yang aman, mempercepat investigasi insiden, dan mengotomatisasi perburuan ancaman. Di sisi lain, kapabilitas penalaran tingkat lanjut ini dieksploitasi oleh aktor jahat (*The Bad*) untuk mengotomatisasi pembuatan malware polimorfik, merancang kampanye rekayasa sosial adaptif, dan menargetkan infrastruktur siber secara presisi. Secara bersamaan, arsitektur internal LLM menyimpan kerentanan inheren (*The Ugly*), seperti keracunan korpora data latih, penyisipan pintu belakang (*backdoor*), injeksi perintah (*prompt injection*), dan pembobolan pembatas (*jailbreaking*).

Dokumen survei ini menyajikan sintesis komprehensif dari empat kajian otoritatif di bidang keamanan LLM: tinjauan evolusi dan implementasi Cognitive NIDS oleh Shuo Yang et al., evaluasi empiris model Hybrid-CNN dan LLM pada dataset IoT kontemporer oleh Saida Elouardi et al., telaah sistematis PRISMA mengenai domain aplikasi dan teknik pertahanan LLM oleh Niveen O. Jaffal et al., serta taksonomi tripartit komprehensif *The Good, The Bad, and The Ugly* oleh Yifan Yao et al.

---

## 2. Metodologi Penelaahan dan Kerangka Taksonomi Terpadu

Guna menjamin ketelitian akademis, ketertelusuran analitis, dan integrasi lintas-studi yang koheren, survei ini menerapkan sintesis metodologis yang memadukan protokol telaah sistematis internasional dengan taksonomi struktural sistem siber.

### 2.1 Protokol Tinjauan Sistematis dan Landasan Empiris
Sintesis literatur dalam survei ini didasarkan pada pedoman Preferred Reporting Items for Systematic Reviews and Meta-Analyses (PRISMA 2020), sebagaimana dioperasionalkan oleh Jaffal et al. Dalam protokol tersebut, pencarian sistematis dilakukan pada enam repositori ilmiah global terkemuka (IEEE Xplore, ACM Digital Library, SpringerLink, ScienceDirect, MDPI, dan arXiv) pada periode 2021 hingga 2025 dengan memfilter 1.021 rekaman awal. Melalui penyaringan ketat terhadap duplikasi, kesesuaian domain, kelengkapan metodologis, dan pengujian empiris, sebanyak 223 studi komprehensif berhasil diisolasi untuk dianalisis. Landasan ini diperkuat oleh pengujian eksperimental langsung oleh Elouardi et al., yang memanfaatkan akselerasi GPU perangkat keras (NVIDIA Tesla T4) untuk menguji komparasi performa algoritma secara kuantitatif pada aliran telemetri jaringan dunia nyata.

### 2.2 Taksonomi Tripartit Analitis
Mengadopsi kerangka kerja konseptual Yao et al. yang dipadukan dengan pemetaan delapan domain keamanan siber oleh Jaffal et al., kajian ini distrukturkan ke dalam tiga pilar analitis:
1. **Pilar Defensif ("The Good")**: Mengkaji peran LLM dalam memperkuat ekosistem pertahanan digital, mencakup siklus hidup rekayasa kode perangkat lunak aman, otomatisasi kasus uji dan *fuzzing*, orkestrasi Cognitive NIDS terpadu, analisis ancaman siber (CTI), serta mitigasi anomali pada lingkungan *cloud* dan *blockchain*.
2. **Pilar Ancaman Ofensif ("The Bad")**: Menganalisis eksploitasi kemampuan generatif LLM oleh aktor ancaman pada lima tingkatan infrastruktur: tingkat perangkat keras, sistem operasi, perangkat lunak/malware, jaringan, dan pengguna (*social engineering* dan penipuan digital).
3. **Pilar Kerentanan dan Ketahanan Model ("The Ugly")**: Menelaah kerentanan intrinsik model AI (*AI-inherent*) dan kerentanan integrasi sistem (*non-AI inherent*), yang dilanjutkan dengan pemetaan strategi mitigasi berlapis pada fase prapelatihan, pelatihan, inferensi, hingga tata kelola arsitektur.

---

## 3. "The Good": Peran Defensif dan Peningkatan Keamanan Siber Berbasis LLM

Penerapan LLM sebagai instrumen pertahanan siber mencatatkan lompatan kuantum dalam efektivitas operasional. Kemampuan model untuk mengontekstualisasikan informasi teks berskala besar memungkinkan otomatisasi tugas-tugas analisis kompleks yang sebelumnya bergantung sepenuhnya pada tenaga analis manusia.

### 3.1 Siklus Hidup Keamanan Perangkat Lunak dan Rekayasa Kode
Dalam rekayasa perangkat lunak, integrasi LLM mencakup seluruh tahapan siklus hidup kode:

#### Pemrograman Aman (Secure Coding)
LLM bertindak sebagai asisten pengkodean interaktif yang meminimalkan introduksi celah keamanan sejak fase penulisan. Melalui kerangka kerja SVEN (He et al.), pemanfaatan *continuous prompts* terbukti mampu mengendalikan model bahasa (seperti CodeGen) untuk menghasilkan kode yang aman dari kerentanan umum, meningkatkan tingkat keberhasilan dari 59,1% menjadi 92,3%. Evaluasi empiris menggunakan *benchmark* SALLM (Siddiq et al.) dan pengujian terhadap platform ChatGPT pada kode perangkat keras Verilog (Nair et al.) menunjukkan bahwa pembatasan kontekstual yang ketat mampu menekan potensi kelemahan CWE secara signifikan.

#### Pembuatan Kasus Uji Otomatis dan Fuzzing Lintas Protokol
Pengujian keamanan berbasis *fuzzing* mengalami peningkatan efisiensi yang dramatis berkat pemahaman semantik LLM:
- **TitanFuzz & FuzzGPT**: Dikembangkan oleh Deng et al., teknik ini menggunakan LLM untuk menguji pustaka pembelajaran mendalam (*DL libraries*), mencapai cakupan kode sebesar 30,38% hingga 50,84% serta menemukan 41 *bug* baru yang sebelumnya tidak teridentifikasi pada pustaka populer seperti PyTorch dan TensorFlow.
- **Fuzz4All**: Xia et al. merancang kerangka kerja *universal fuzzing* berbasis *autoprompting* yang mampu menghasilkan masukan uji valid untuk berbagai bahasa pemrograman dan kompiler tanpa memerlukan definisi tata bahasa formal manual.
- **ChatAFL & WhiteFox**: Meng et al. dan Yang et al. mengintegrasikan LLM untuk memahami protokol jaringan kompleks dan kode optimasi kompiler, menghasilkan peningkatan penjelajahan status (*state space exploration*) hingga 50% lebih tinggi dibandingkan perkakas *state-of-the-art* seperti AFLNet dan NSFuzz.

#### Deteksi dan Perbaikan Kerentanan (Vulnerability Detection & Repair)
Analisis komparatif membuktikan keunggulan LLM dalam mendeteksi dan memperbaiki celah keamanan:
- **Deteksi Celah Keamanan**: Noever mendokumentasikan bahwa model GPT-4 mampu mengidentifikasi kerentanan kode hingga empat kali lebih banyak dibandingkan penganalisis statis komersial (seperti Snyk dan Fortify). Model DefectHunter (Wang et al.) memadukan LLM dengan arsitektur Conformer untuk mendeteksi kerentanan dengan akurasi 20,62% lebih tinggi dibanding model dasar, sementara perkakas LATTE (Liu et al.) memanfaatkan LLM untuk analisis *taint* biner statis berbiaya rendah pada *firmware* perangkat nyata.
- **Perbaikan Kode Otomatis**: Model VulRepair (Fu et al.) yang berbasis arsitektur T5, InferFix (Jin et al.), dan ChatRepair (Xia et al.) mendemonstrasikan perbaikan otomatis kerentanan perangkat lunak secara akurat. Melalui penggabungan umpan balik eksekusi dan verifikasi formal Bounded Model Checking (BMC), ChatRepair berhasil memperbaiki 162 dari 337 *bug* nyata dengan biaya inferensi rata-rata hanya \$0,42 per kasus perbaikan.

### 3.2 Cognitive Network Intrusion Detection Systems (NIDS) dan Keamanan IoT/IIoT
Evolusi menuju Cognitive NIDS mentransformasikan sistem deteksi intrusi dari sekadar pengklasifikasi aliran paket menjadi sistem kognitif terpadu. Berdasarkan formulasi Shuo Yang et al., pipeline umum NIDS bertenaga AI mengintegrasikan lima tahapan sistemik: Pengumpulan Data, Pemrosesan Data, Deteksi Intrusi, Analisis Peristiwa, dan Respons Insiden.

Dalam Cognitive NIDS, empat komponen utama berbasis LLM diimplementasikan melintasi tahapan tersebut:
1. **LLM-enhanced Processor**: Mengotomatisasi normalisasi data heterogen dan mengatasi kelangkaan dataset pelatihan melalui generasi lalu lintas sintetik (*synthetic traffic generation*). Sistem seperti NetGPT (Meng et al.), TrafficGPT (Qu et al.), dan PAC-GPT (Kholgh & Kostakos) memodelkan aliran paket PCAP yang realistis. Pada tingkat ekstraksi fitur, LLM mengekstrak representasi vektor (*embeddings*) dari muatan paket IoT (Wang et al.) dan mengklasifikasikan tingkat kepentingan fitur guna meminimalkan dimensi data (Zhang et al.).
2. **LLM-based Detector**: Melaksanakan klasifikasi intrusi melalui dua mekanisme:
   - *Non-tuned Methods*: Menggunakan model beku melalui *Zero-shot Prompting*, *In-Context Learning* (ICL) dengan contoh kontekstual terbatas yang mencapai akurasi lebih dari 90% (Zhang et al.), *Chain-of-Thought* (CoT), dan *Retrieval-Augmented Generation* (RAG) yang memadukan basis data vektor eksternal (Bui et al.).
   - *Tuned Methods*: Menerapkan *Parameter-Efficient Fine-Tuning* (PEFT)—seperti LoRA, Prefix Tuning, dan Adapter Tuning—yang meminimalkan beban parameter yang dapat dilatih sembari mengoptimalkan adaptasi pada karakteristik serangan jaringan spesifik.
3. **LLM-driven Explainer**: Menghadirkan interpretabilitas keputusan pada tiga lapisan:
   - *Tingkat Keputusan*: Menerjemahkan atribusi fitur matematis (seperti SHAP) ke dalam narasi bahasa alami manusia yang menjelaskan alasan suatu lalu lintas ditandai sebagai anomali (Khediri et al., Ziems et al.).
   - *Tingkat Strategi*: Menyusun rekomendasi mitigasi taktis, seperti isolasi node atau pembaruan konfigurasi firewall (ChatIDS oleh Jüttner et al.).
   - *Tingkat Pelaporan*: Menghasilkan visualisasi dasbor dan laporan investigasi insiden otomatis secara terstruktur untuk pemangku kepentingan (HuntGPT oleh Ali & Kostakos).
4. **LLM-centered Controller**: Berperan sebagai konduktor orkestrasi yang mengkoordinasikan berbagai perkakas keamanan (Wireshark, Splunk, firewall) dan basis data ancaman eksternal (MITRE ATT&CK, CVE, CTI). Arsitektur IDS-AGENT (Li et al.) mendemonstrasikan siklus penalaran dan tindakan iteratif dalam mengidentifikasi anomali jaringan IoT secara otonom.

Tabel di bawah menyajikan komparasi kapabilitas antara Intelligent NIDS tradisional dan Cognitive NIDS berbasis LLM:

| Dimensi Evaluasi | Intelligent NIDS (Tradisional ML/DL) | Cognitive NIDS (Berbasis LLM & AI Generatif) |
| :--- | :--- | :--- |
| **Modalitas Data** | Terbatas pada data berstruktur (aliran lalu lintas, *header* paket IP). | Multimodal: memadukan lalu lintas paket, log sistem, laporan CTI, dan email. |
| **Kemampuan Adaptasi** | Statis; membutuhkan pelatihan ulang (*retraining*) penuh untuk mendeteksi varian baru. | Adaptif secara dinamis melalui *in-context learning*, penyelarasan cepat, dan RAG. |
| **Penalaran Kontekstual** | Mengidentifikasi anomali terisolasi; gagal mengenali rantai serangan multi-tahap kompleks. | Mengkorelasikan anomali lintas-waktu dan multi-sumber, mengenali skenario serangan APT terdistribusi. |
| **Transparansi & *Explainability*** | Beroperasi sebagai *black box*; memberikan skor numerik atau label kelas tanpa justifikasi logis. | Menghasilkan justifikasi berbasis bahasa alami pada tingkat keputusan, strategi mitigasi, dan pelaporan. |
| **Tingkat Otomatisasi Alur Kerja** | Menuntut intervensi manual analis untuk korelasi insiden, penentuan prioritas, dan mitigasi. | Mengorkestrasi isolasi perangkat, pembaruan aturan keamanan, dan pembuatan tiket insiden secara otonom. |

### 3.3 Cyber Threat Intelligence (CTI), Threat Hunting, dan Manajemen Insiden
Dalam operasional *Security Operations Center* (SOC), LLM mentransformasikan penanganan banjir data intelijen:
- **Prioritisasi Peringatan Keamanan**: Model seperti SEVENLLM (Ji et al.) memanfaatkan pembelajaran multi-tugas bilingual untuk mengekstrak *Indicators of Compromise* (IoCs) dan memprioritaskan peringatan keamanan SIEM berdasarkan keparahan dampak riil, mereduksi alarm palsu secara signifikan.
- **Perburuan Ancaman Cerdas (Threat Hunting)**: Kerangka LLMCloudHunter (Schwartz et al.) memanfaatkan model penalaran tingkat tinggi untuk menerjemahkan laporan intelijen ancaman terbuka menjadi aturan deteksi SIEM dengan presisi 92% dan *recall* 98%. Sistem LOCALINTEL (Mitra et al.) menggabungkan intelijen global (CVE, CWE) dengan konteks jaringan lokal melalui arsitektur RAG, meringankan beban kerja analis SOC secara terukur.
- **Rekayasa Balik Malware (Malware Reverse Engineering)**: Alat DISASLLM (Rong et al.) melatih LLM pada kode perakitan untuk menentukan batas instruksi sah pada biner yang terobfuskasi, mengungguli disassembler konvensional. MALSIGHT (Lu et al.) menerjemahkan kode biner berbahaya dan *pseudocode* dekompilasi menjadi ikhtisar perilaku malware yang koheren, mempercepat analisis forensik terhadap kampanye serangan siber skala besar.

### 3.4 Keamanan Komputasi Awan, Kontainer, dan Blockchain
Infrastruktur awan terdistribusi dan sistem terdesentralisasi memperoleh perlindungan proaktif melalui pemodelan bahasa:
- **Deteksi Miskonfigurasi Awan & Kontainer**: Perkakas GenKubeSec (Malul et al.) mendeteksi dan merekomendasikan perbaikan miskonfigurasi manifes Kubernetes dengan presisi 0,990 dan *recall* 0,999. Platform DevSec-GPT (Bandara et al.) menggabungkan LLM dengan buku besar terdistribusi untuk melacak *Pipeline Bills of Materials* (PBOMs) kontainer, mencegah serangan injeksi dependensi perangkat lunak.
- **Kepatuhan Regulasi dan Zero Trust**: Sistem seperti OllaBench dan PRADA (Henze et al.) memanfaatkan LLM untuk mengotomatisasi penegakan regulasi kepatuhan data (seperti GDPR dan NIST) melalui routing kebijakan *Attribute-Based Access Control* (ABAC) dalam arsitektur *Zero Trust*.
- **Audit Kontrak Pintar dan Transaksi Rantai Blok**: Model seperti GPTScan (Sun et al.) dan GPTLENS memadukan penalaran skenario kerentanan berbasis LLM dengan verifikasi kode biner Solidity, mendeteksi kerentanan logika kritis pada kontrak pintar (seperti *re-entrancy* dan manipulasi harga) dengan tingkat positif palsu yang terkendali.

---

## 4. "The Bad": Eksploitasi Ofensif dan Vektor Ancaman Siber Generatif

Kendati menghadirkan kapabilitas defensif yang revolusioner, kemampuan generatif dan penalaran semantik LLM secara inheren memperluas permukaan serangan (*attack surface*). Aktor ancaman memanfaatkan model bahasa sebagai alat otomatisasi ofensif (*offensive force multiplier*) yang mampu menurunkan hambatan teknis penyerangan sekaligus meningkatkan skala dan kecanggihan serangan siber.

Sebagaimana dipetakan dalam taksonomi Yao et al., ancaman siber berbasis LLM terdistribusi pada lima tingkatan hierarki sistem:

```
[Spektrum Serangan Siber Berbasis LLM]
├── 1. Tingkat Pengguna (User-Level)       -> Spear Phishing Terkontekstualisasi, Rekayasa Sosial, FraudGPT, WormGPT
├── 2. Tingkat Perangkat Lunak (Software)   -> Generasi Malware Polimorfik Mutatif, Ransomware Otomatis, Obfuskasi Biner
├── 3. Tingkat Jaringan (Network-Level)     -> Bypass CAPTCHA, Pemindaian Sidik Jari Jaringan Cerdas, Pemetaan Topologi
├── 4. Tingkat Sistem Operasi (OS-Level)    -> Otomatisasi Eskalasi Hak Akses (Privilege Escalation), Scripting Serangan
└── 5. Tingkat Perangkat Keras (Hardware)   -> Analisis Saluran Samping (Side-Channel Analysis) Berbantuan LLM
```

### 4.1 Serangan Tingkat Pengguna dan Rekayasa Sosial Tingkat Lanjut
Tinjauan pustaka Yao et al. mengidentifikasi bahwa serangan tingkat pengguna merupakan kategori yang paling banyak dipublikasikan dalam literatur (mencapai lebih dari 33 studi mandiri). Hal ini didorong oleh kemampuan LLM dalam meniru gaya komunikasi manusia secara fasih:
- **Spear Phishing Terskalakan**: Model bahasa mampu menyusun surel penipuan yang sangat terpersonalisasi dengan mengekstrak konteks profil digital korban. Hazell mendemonstrasikan bagaimana ChatGPT dapat diotomatisasi untuk menyusun pesan *spear phishing* realistis yang menargetkan lebih dari 600 anggota parlemen Inggris secara efisien. Studi Heiding et al. mengonfirmasi bahwa surel penipuan yang dirancang dengan bantuan AI mencapai rasio keberhasilan klik (*click-through rate*) yang melampaui surel buatan manusia non-ahli.
- **Model Kriminal Khusus (FraudGPT & WormGPT)**: Di pasar gelap digital (*dark web*), varian LLM tanpa pembatas etika diperjualbelikan secara komersial. FraudGPT memfasilitasi pembuatan surel penipuan perbankan dan penyusunan kode eksploitasi, sedangkan WormGPT dilatih khusus menggunakan korpora malware untuk memandu penyerang dalam mengeksekusi serangan kompromi email bisnis (*Business Email Compromise* [BEC]).

### 4.2 Rekayasa Malware Otomatis dan Penghindaran Deteksi
Di ranah rekayasa perangkat lunak berbahaya, LLM memberikan fleksibilitas tinggi bagi pembuat malware:
- **Pembuatan Malware Modular dan Polimorfik**: Eksperimen Botacin mengungkapkan bahwa LLM sangat adaptif dalam merakit komponen kode berbahaya (seperti modul enkripsi, penyuntik *shellcode*, dan manipulasi memori) berdasarkan instruksi fungsi tingkat tinggi. Melalui teknik parafrase semantik kode, model mampu menghasilkan ribuan varian biner yang mempertahankan fungsi serangan serupa namun memiliki struktur sintaksis yang sama sekali berbeda, menghasilkan variasi tingkat deteksi mesin antivirus VirusTotal antara 4% hingga 55%.
- **Varian Serangan RatGPT dan Ransomware**: Studi oleh Beckerich et al. (RatGPT) serta Monje et al. membuktikan bahwa LLM dapat dikonfigurasi sebagai perantara kendali serangan siber (*proxies for malware attacks*) serta mampu merekayasa logika *ransomware* fungsional yang mengenkripsi berkas pengguna secara otomatis.

### 4.3 Ancaman Tingkat Jaringan dan Infrastruktur Operasional
Pada lapisan infrastruktur jaringan dan sistem operasi:
- **Otomatisasi Eskalasi Hak Akses (Privilege Escalation)**: Happe et al. membangun kerangka pengujian otomatis yang menghubungkan LLM ke mesin virtual rentan melalui SSH. Model secara iteratif membedah konfigurasi sistem operasi lokal, mengidentifikasi kecacatan izin akses, dan merancang perintah eskalasi hak akses (*Linux privilege escalation*) hingga meraih hak akses administratif tertinggi (*root*).
- **Pembobolan Mekanisme CAPTCHA**: Kemampuan pemrosesan multimodal dan teks terdistorsi pada LLM generasi baru menantang keandalan uji tantangan-tanggapan publik (CAPTCHA), mereduksi efektivitas mekanisme penyaring bot pada gerbang masuk aplikasi web (Wang et al.).
- **Analisis Saluran Samping Perangkat Keras**: Penelitian oleh Yaman et al. menunjukkan bahwa agen berbasis LLM dapat digunakan untuk menganalisis jejak kebocoran fisik perangkat keras kriptografi (seperti analisis saluran samping pada implementasi akselerator pembelajaran mendalam dan algoritma AES), mempercepat ekstraksi kunci enkripsi rahasia.

---

## 5. "The Ugly": Analisis Kerentanan Model LLM dan Strategi Mitigasi Terstruktur

Penerapan LLM dalam infrastruktur keamanan siber menghadirkan risiko keamanan internal. Sebagai model jaringan saraf berparameter masif, LLM memiliki permukaan kerentanan unik yang dapat dieksploitasi untuk memanipulasi keluaran, membocorkan data rahasia, atau meruntuhkan sistem. Yao et al. dan Jaffal et al. mengelompokkan kerentanan ini menjadi Kerentanan Intrinsik AI (*AI-Inherent*) dan Kerentanan Non-Intrinsik AI (*Non-AI Inherent*).

### 5.1 Kerentanan Intrinsik AI (AI-Inherent Vulnerabilities)
Kerentanan intrinsik bersumber langsung dari sifat stokastik dan dependensi korpora data latih:
- **Keracunan Data (Data Poisoning)**: Penyerang menyusupkan sampel manipulatif ke dalam korpora prapelatihan atau penyetelan instruksi. Penelitian Alexander et al. serta Wan et al. membuktikan bahwa penyisipan sesedikit 100 sampel racun ke dalam dataset masif sudah cukup untuk menginduksi bias negatif yang konsisten atau merusak performa model pada tugas tertentu. Serangan canggih seperti TrojanPuzzle (Aghakhani et al.) menyamarkan data racun dari deteksi pemfilter berbasis teks sederhana, memastikan pemicu bahaya tetap tertanam di dalam bobot model.
- **Serangan Pintu Belakang (Backdoor Attacks)**: Berbeda dari peracunan acak, serangan pintu belakang menanamkan pemicu (*trigger*) spesifik ke dalam model. Selama kueri normal, model beroperasi dengan akurasi optimal; namun ketika masukan memuat token atau sintaksis pemicu tertentu, model beralih mengeksekusi perilaku tersembunyi yang menguntungkan penyerang (misalnya, meloloskan lalu lintas berbahaya atau mengekstrak kunci rahasia).
- **Serangan Inferensi dan Kebocoran Privasi**:
  - *Membership Inference Attacks (MIA)*: Mengevaluasi apakah suatu rekaman data privat tertentu pernah menjadi bagian dari korpora pelatihan model (Carlini et al., Shokri et al.).
  - *Attribute Inference Attacks*: Menginferensikan karakteristik privat pengguna (seperti lokasi, gender, atau pendapatan) berdasarkan analisis semantik kueri masukan (Staab et al.).
- **Ekstraksi Data Latih (Training Data Extraction)**: Carlini et al. mendemonstrasikan bahwa kueri terstruktur yang dieksekusi secara berulang dapat memicu *memorization leakage*, memaksa LLM membocorkan informasi identitas pribadi (PII) atau cuplikan kode sumber rahasia yang tersimpan di dalam bobot parameternya.

### 5.2 Manipulasi Prompt dan Eksploitasi Penyelarasan (Instruction & Prompt Attacks)
Ketergantungan LLM pada instruksi bahasa alami menjadikannya rentan terhadap manipulasi semantik langsung:
- **Pembobolan Pembatas (Jailbreaking)**: Merancang konteks kueri adversial yang memaksa model mengabaikan protokol keamanan dan pembatas etika (*safety guardrails*). Kerangka otomatisasi Masterkey (Deng et al.) memanfaatkan analisis perbedaan latensi respons model untuk merekayasa pola *jailbreak* adaptif dengan tingkat keberhasilan tinggi. Pendekatan lain melibatkan manipulasi demonstrasi kontekstual (Wei et al.) atau optimasi gradien masukan (*universal adversarial triggers* oleh Zou et al.).
- **Injeksi Perintah Langsung dan Tidak Langsung (Prompt Injection)**: Penyerang menyusupkan instruksi berbahaya ke dalam prompt masukan pengguna atau menanamkannya ke dalam dokumen eksternal (seperti situs web atau basis data) yang dirangkum oleh model. Ketika LLM memproses data tersebut, instruksi berbahaya tersebut menimpa instruksi asli sistem (*system prompt*), memicu tindakan liar atau kebocoran data sensitif.
- **Serangan Konsumsi Energi dan Latensi (Sponge / DoS Attacks)**: Shumailov et al. mengidentifikasi vektor serangan penolakan layanan pada arsitektur Transformer, di mana urutan token masukan direkayasa untuk memaksimalkan kompleksitas komputasi dimensi atensi, meningkatkan latensi inferensi dan konsumsi daya sebesar 10 hingga 200 kali lipat, melumpuhkan pemrosesan sistem deteksi intrusi waktu nyata.

### 5.3 Kerentanan Non-AI Inherent dan Risiko Rantai Pasok (Supply Chain)
Kerentanan yang timbul dari integrasi LLM dengan arsitektur perangkat lunak konvensional:
- **Remote Code Execution (RCE) pada Integrasi Aplikasi**: Evaluasi Tong et al. terhadap ekosistem aplikasi terintegrasi LLM mengungkap belasan kerentanan RCE kritis. Celah ini muncul ketika aplikasi mengeksekusi keluaran skrip atau kode yang dihasilkan oleh LLM secara langsung tanpa isolasi lingkungan (*sandbox*) yang ketat.
- **Kerentanan Komponen Plugin dan Manajemen Kunci OAuth**: Penggunaan modul ekstensi (*plugins*) pihak ketiga dengan otorisasi OAuth yang longgar membuka risiko pencurian data riwayat percakapan dan manipulasi perintah sistem (sebagaimana ditegaskan dalam OWASP Top 10 for LLMs).

### 5.4 Arsitektur Pertahanan Berlapis (Defense-in-Depth for LLMs)
Guna menjamin keamanan dan keandalan operasional LLM, literatur menetapkan strategi mitigasi terpadu yang diterapkan melintasi tiga fase sistemik:

```
[Arsitektur Pertahanan Berlapis Siklus Hidup LLM]
├── 1. Pertahanan Fase Pelatihan (Training-Phase Defenses)
│   ├── Pembersihan Korpora: De-identifikasi PII, Detoksifikasi, Deduplikasi
│   └── Optimasi Parameter: Adversarial Training, Safe Instruction-Tuning, Differential Privacy (DP-SGD)
├── 2. Pertahanan Fase Inferensi (Inference-Phase Defenses)
│   ├── Pra-pemrosesan Masukan: Parafrase, Re-tokenisasi, Isolasi Prompt
│   ├── Deteksi Malisius In-Process: Analisis Entropi, Konsistensi Semantik, Evaluasi Gradien
│   └── Pasca-pemrosesan Keluaran: Majority Voting, LLM Self-Defense/Critique
└── 3. Tata Kelola Model & Ketahanan Struktural (Structural Governance)
    ├── Pengujian Stres Red Teaming Otomatis
    ├── Model Merging & Certified Unlearning
    └── Eksekusi Sandboxing dan Validasi Zero-Trust
```

1. **Pertahanan Fase Pelatihan (Training-Phase Defenses)**:
   - *Pembersihan Korpora*: Menerapkan pipeline kurasi ketat yang mencakup eliminasi duplikasi data (*deduplication* oleh Kandpal et al.) untuk mencegah kebocoran memorisasi data sensitif, penapisan toksisitas dan bias, serta penghapusan data PII.
   - *Optimasi Parameter Tahan Manipulasi*: Mengintegrasikan pelatihan adversial (*adversarial training* oleh Liu et al. dan Ivgi et al.) pada ruang representasi kontinu, menyertakan sampel data keselamatan (*safety fine-tuning* oleh Bianchi et al.) ke dalam proses adaptasi instruksi, serta menerapkan privasi diferensial (*DP-SGD*) guna menjamin batasan matematis terhadap kebocoran informasi keanggotaan.
2. **Pertahanan Fase Inferensi (Inference-Phase Defenses)**:
   - *Pra-pemrosesan Masukan*: Mengacaukan struktur serangan injeksi perintah melalui teknik parafrase (*paraphrasing*), penataan ulang token (*re-tokenization* oleh Jain et al.), atau penyembunyian token masukan (*token masking* oleh Li et al.).
   - *Deteksi Malisius In-Process*: Mengawasi dinamika internal model saat inferensi berlangsung. Upaya manipulasi dideteksi melalui anomali nilai entropi informasi, sensitivitas *masking* (Xi et al.), atau inkonsistensi semantik di antara beberapa variasi keluaran stokastik (Wang et al., Duan et al.).
   - *Pasca-pemrosesan Keluaran*: Memverifikasi keluaran sebelum dikirimkan ke pengguna menggunakan model verifikator independen (*LLM Self-Defense* oleh Helbling et al.) atau mekanisme konsensus berbasis suara mayoritas (*majority voting*).
3. **Tata Kelola Model dan Ketahanan Struktural**:
   - *Red Teaming Skala Besar*: Mengotomatisasi pengujian stres adversial menggunakan agen AI khusus guna menemukan celah penyelarasan sebelum model diluncurkan (Ganguli et al.).
   - *Model Merging & Certified Unlearning*: Menggabungkan bobot parameter dari beberapa model terspesialisasi untuk meningkatkan ketahanan terhadap masukan manipulatif tanpa menimbulkan perilaku *over-defensiveness* (Zou et al., Kadhe et al.). Kerangka *certified unlearning* (Koloskova et al.) memberikan garansi formal untuk menghapus representasi pengetahuan berbahaya atau berhak cipta dari jaringan saraf tanpa melatih ulang model dari nol.

---

## 6. Sintesis Komparatif dan Evaluasi Kritis Benchmarking Empiris

Untuk memahami efektivitas operasional model kecerdasan buatan dalam skenario deteksi intrusi nyata, penelaahan mendalam terhadap evaluasi empiris Saida Elouardi et al. memberikan wawasan kuantitatif yang sangat berharga. Studi tersebut membandingkan performa arsitektur *Recurrent Neural Networks* (RNN, LSTM, GRU), arsitektur hibrida konvolusional-rekuren (CNN_RNN, CNN_LSTM, CNN_GRU), serta model bahasa berbasis Transformer (BERT) melintasi tiga dataset telemetri IoT kontemporer: TON_IoT, CICIoT2023, dan X-IIoTID.

Tabel berikut menyajikan rekapitulasi komparatif metrik performa klasifikasi multikelas (*multiclass*) dan biaya komputasi hasil eksperimen pada lingkungan perangkat keras berakselerasi GPU (NVIDIA Tesla T4):

| Model Arsitektur | Dataset Evaluasi | Akurasi Uji (ACC %) | Presisi Rata-rata (PR %) | Recall Rata-rata (R %) | F1-Score (F1-S %) | Waktu Latih (Menit) | Waktu Uji (Detik) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **RNN** | TON_IoT | 96.94 | 95.90 | 98.44 | 96.94 | 14.32 | 10.32 |
|  | CICIoT2023 | 86.27 | 58.49 | 58.24 | 56.86 | 47.95 | 10.32 |
|  | X-IIoTID | 99.96 | 97.97 | 99.98 | 98.87 | 48.51 | 41.16 |
| **LSTM** | TON_IoT | 98.25 | 98.25 | 98.25 | 98.25 | 27.68 | 4.03 |
|  | CICIoT2023 | 86.21 | 58.62 | 58.26 | 56.66 | 58.43 | 5.17 |
|  | X-IIoTID | 99.94 | 95.78 | 96.43 | 96.09 | 122.13 | 41.12 |
| **GRU** | TON_IoT | 98.31 | 98.31 | 98.31 | 98.31 | 16.93 | 4.30 |
|  | CICIoT2023 | 86.19 | 58.55 | 58.21 | 56.59 | 57.12 | 5.18 |
|  | X-IIoTID | 99.96 | 96.88 | 98.54 | 97.51 | 67.68 | 20.79 |
| **CNN_RNN** | TON_IoT | 99.98 | 99.97 | 99.98 | 99.97 | 4.29 | 3.88 |
|  | CICIoT2023 | 99.09 | 85.72 | 98.94 | 91.23 | 7.04 | 10.30 |
|  | X-IIoTID | 99.99 | 99.99 | 99.99 | 99.99 | 18.24 | 20.65 |
| **CNN_LSTM** | TON_IoT | 99.97 | 99.96 | 99.96 | 99.96 | 8.17 | 4.77 |
|  | CICIoT2023 | 99.16 | 86.64 | 98.82 | 91.81 | 14.89 | 5.20 |
|  | X-IIoTID | 99.98 | 99.98 | 99.98 | 99.98 | 33.40 | 16.58 |
| **CNN_GRU** | TON_IoT | 99.98 | 99.97 | 99.98 | 99.97 | 7.74 | 4.02 |
|  | CICIoT2023 | 99.13 | 86.24 | 98.76 | 91.52 | 13.78 | 5.03 |
|  | X-IIoTID | 99.99 | 99.99 | 99.99 | 99.99 | 30.40 | 20.68 |
| **BERT (LLM)** | TON_IoT | 99.99 | 99.98 | 99.99 | 99.99 | 39.53 | 166.25 |
|  | CICIoT2023 | 85.78 | 87.41 | 88.68 | 88.03 | 55.47 | 171.99 |
|  | X-IIoTID | 99.94 | 99.99 | 99.99 | 99.99 | 108.15 | 688.68 |

### Analisis Kritis Temuan Eksperimental
1. **Keunggulan Semantik BERT pada Deteksi Kelas Minoritas**: Pada dataset TON_IoT dan X-IIoTID, model Transformer BERT mencapai akurasi hampir sempurna (99,94% - 99,99%) dengan presisi dan *recall* yang seimbang merata di seluruh kategori serangan. Kekuatan utama mekanisme *self-attention* multi-kepala pada BERT terletak pada kemampuannya menangkap korelasi inter-token fitur jaringan, sehingga unggul dalam mengenali serangan langka (*minority classes*) seperti *False Data Injection* atau *Reverse Shell* yang kerap diabaikan oleh arsitektur rekuren konvensional akibat dominasi kelas mayoritas.
2. **Dilema Ketidakseimbangan Ekstrem pada CICIoT2023**: Pada dataset CICIoT2023 yang memuat lebih dari 33 jenis serangan dengan ketimpangan jumlah sampel yang masif, performa seluruh model mengalami degradasi tajam. Model rekuren tradisional (RNN, LSTM, GRU) mengalami keruntuhan pada metrik makro (*macro average F1-score* berkisar antara 56,59% - 56,86%), di mana serangan dengan sampel minimal seperti *Command Injection*, *Browser Hijacking*, dan *XSS* mencatatkan skor F1 sebesar 0,000. Meskipun BERT menunjukkan presisi yang lebih baik pada beberapa kelas langka, akurasi umumnya terkoreksi menjadi 85,78% dengan nilai *loss* pengujian yang relatif tinggi (38,75%).
3. **Efisiensi Superior Model Hibrida CNN-Rekuren**: Model hibrida (khususnya CNN_RNN dan CNN_LSTM) mendominasi efisiensi operasional. Integrasi lapisan konvolusional 1D mengekstraksi hierarki spasial lokal dari vektor fitur sebelum diproses oleh lapisan rekuren temporal. Pendekatan ini mempercepat konvergensi pelatihan secara signifikan (CNN_RNN hanya memerlukan 4,29 menit pada TON_IoT, dibandingkan 39,53 menit untuk BERT) dan menghasilkan latensi inferensi pengujian yang sangat rendah (3,88 detik vs 166,25 detik untuk BERT).
4. **Hambatan Latensi Komputasi Inferensi LLM**: Keterbatasan paling mendasar dari penerapan model bahasa besar murni (seperti BERT) dalam NIDS lingkungan IoT terletak pada waktu pengujian (*testing time*). Waktu inferensi BERT yang mencapai 688,68 detik pada set pengujian X-IIoTID menjadi hambatan kritis bagi penyebaran langsung pada gerbang jaringan (*edge gateway*) atau sistem dengan kendala daya dan latensi ketat (*real-time constraints*).

---

## 7. Usulan 5 Judul dan Roadmap Penelitian Masa Depan (Standar Scopus Q2+)

Berdasarkan sintesis terhadap kesenjangan penelitian (*research gaps*) yang diidentifikasi dari keempat sumber—yakni tingginya latensi inferensi LLM, kerentanan terhadap manipulasi adversial, degradasi akurasi pada dataset terdistribusi timpang (*imbalanced data*), serta keterbatasan interpretasi keputusan—berikut diusulkan lima judul dan rancangan penelitian orisinal yang memenuhi standar kebaruan ilmiah jurnal internasional bereputasi (minimal Scopus Q2, seperti *IEEE Transactions on Information Forensics and Security*, *IEEE Internet of Things Journal*, *Computers & Security*, atau *Journal of Information Security and Applications*):

### Usulan 1: Arsitektur Small Language Models (SLM) Terdistribusi pada Edge Gateway IoT
- **Judul Riset**: *"Edge-SLM: Collaborative Lightweight Small Language Models with Knowledge Distillation for Real-Time Intrusion Detection in Edge-Enabled Industrial IoT"*
- **Latar Belakang & Gap Penelitian**: Model LLM parameter masif (seperti BERT dan GPT) terbukti memiliki latensi inferensi tinggi (mencapai ratusan detik) yang tidak kompatibel dengan perangkat *edge* IIoT berdaya komputasi terbatas. Di sisi lain, metode kompresi sederhana kerap mengorbankan kemampuan pemahaman serangan multi-tahap.
- **Metodologi yang Diusulkan**: Mengembangkan kerangka kerja distilasi pengetahuan (*knowledge distillation*) bertingkat di mana LLM berparameter besar (guru) mentransfer pemahaman representasi semantik lalu lintas jaringan ke model bahasa skala kecil (*Small Language Model*, misalnya turunan TinyLLaMA 1.1B terkuantisasi 4-bit) yang disematkan langsung pada *edge gateway*. Mengintegrasikan optimasi *pruning* terarah untuk mempertahankan deteksi anomali protokol SCADA/Modbus.
- **Target Dataset & Metrik**: Dataset X-IIoTID dan CICIoT2023; metrik evaluasi mencakup latensi inferensi per-aliran paket (*throughput latency* dalam milidetik), efisiensi energi perangkat, serta F1-score pada kelas serangan minoritas.
- **Justifikasi Standar Scopus Q2/Q1**: Menyelesaikan *trade-off* fundamental antara akurasi penalaran semantik dan kendala latensi fisik *edge computing*, relevan untuk jurnal seperti *IEEE Internet of Things Journal* atau *Ad Hoc Networks*.

### Usulan 2: Pertahanan NIDS Berbasis Federated Multi-View Learning dan Privasi Diferensial
- **Judul Riset**: *"Privacy-Preserving Cognitive NIDS: A Multi-View Federated Learning Framework with Certified Unlearning for Zero-Day Attack Detection across Heterogeneous Networks"*
- **Latar Belakang & Gap Penelitian**: Pelatihan model deteksi intrusi terpusat menghadapi regulasi ketat perlindungan privasi data (GDPR) dan keengganan institusi membagikan data lalu lintas mentah. Sementara itu, model *Federated Learning* (FL) konvensional rentan terhadap serangan inversi gradien (*gradient leakage*) dan tidak memiliki mekanisme formal untuk melupakan data keracunan (*poisoned data unlearning*).
- **Metodologi yang Diusulkan**: Merancang kerangka kerja Multi-View Federated Learning yang menggabungkan fitur aliran jaringan lokal dari berbagai organisasi tanpa pertukaran data mentah. Memadukan mekanisme perturbasi berbasis *Differential Privacy* (DP-SGD) adaptif dengan protokol *Certified Machine Unlearning* untuk memungkinkan agregator pusat menghapus representasi serangan termanipulasi atau data usang secara matematis tanpa melatih ulang model global.
- **Target Dataset & Metrik**: TON_IoT, CSE-CIC-IDS2018, dan dataset sintetis terdistribusi; metrik berupa akurasi deteksi *zero-day*, konsumsi *bandwidth* komunikasi federasi, dan garansi pembuktian unlearning ($\epsilon$-differential privacy).
- **Justifikasi Standar Scopus Q2/Q1**: Memberikan jaminan privasi formal sekaligus ketahanan adaptif terhadap serangan rantai pasok federasi, selaras dengan cakupan *IEEE Transactions on Dependable and Secure Computing*.

### Usulan 3: Sistem Multi-Agent LLM Otonom untuk Penyelarasan Mitigasi Serangan APT
- **Judul Riset**: *"Autonomous Cyber Defense via Multi-Agent LLM Orchestration: Dynamic Attack Graph Reconstruction and Automated Incident Response in Critical Infrastructures"*
- **Latar Belakang & Gap Penelitian**: Pendekatan deteksi saat ini terfragmentasi antara pendeteksi anomali paket dan analis log SIEM, mengakibatkan kegagalan korelasi pada serangan berdurasi panjang (*Advanced Persistent Threats* [APTs]). Belum ada kerangka kerja multi-agen LLM yang memadukan penalaran graf serangan dinamis dengan eksekusi mitigasi terverifikasi.
- **Metodologi yang Diusulkan**: Mengembangkan arsitektur Multi-Agent System (MAS) berbasis LLM yang terdiri dari agen terspesialisasi: *Ingestion Agent* (memproses telemetri jaringan), *Correlation Agent* (merekonstruksi graf dependensi serangan berbasis taksonomi MITRE ATT&CK), *Strategy Agent* (merumuskan kebijakan isolasi mikrosegmentasi jaringan), dan *Verification Agent* (memvalidasi ketiadaan efek samping mitigasi menggunakan *model checking*).
- **Target Dataset & Metrik**: Dataset DARPA TC (Transparent Computing), UNSW-NB15, dan simulasi testbed SCADA; dievaluasi melalui *Mean Time to Detect* (MTTD), *Mean Time to Respond* (MTTR), dan akurasi rekonstruksi rantai serangan multi-tahap.
- **Justifikasi Standar Scopus Q2/Q1**: Mengintegrasikan konsep mutakhir *agentic AI* ke dalam automasi pertahanan infrastruktur kritis, sangat cocok untuk *Computers & Security* atau *IEEE Transactions on Network and Service Management*.

### Usulan 4: Mitigasi Halusinasi dan XAI Multimodal pada Analisis Kerentanan Kode dan Biner
- **Judul Riset**: *"Neuro-Symbolic Explainable AI for Binary Vulnerability Attribution: Mitigating LLM Hallucinations via Program Semantics Verification"*
- **Latar Belakang & Gap Penelitian**: Pemanfaatan LLM dalam deteksi kerentanan kode biner perangkat lunak (*binary reverse engineering*) kerap menghasilkan tingkat positif palsu yang tinggi akibat halusinasi model. Keputusan model sering kali tidak dapat diverifikasi oleh analis keamanan karena ketiadaan justifikasi berbasis semantik eksekusi.
- **Metodologi yang Diusulkan**: Membangun pendekatan hibrida *neuro-symbolic* yang menggabungkan representasi *embeddings* kode biner dari model bahasa (seperti DexBERT/CodeBERT) dengan mesin eksekusi simbolik (*symbolic execution engine*) dan *Graph Neural Networks* (GNN) berbasis *Control Flow Graphs* (CFG). Setiap hipotesis kerentanan yang diajukan oleh LLM wajib divalidasi silang oleh pemecah kendala logika (*SMT solver*) sebelum menghasilkan laporan atribusi yang memetakan kode ke nomor CWE/CVE terkait.
- **Target Dataset & Metrik**: Juliet Test Suite, FormAI Dataset, dan biner IoT nyata; diukur menggunakan tingkat reduksi *False Discovery Rate* (FDR), persentase verifikasi kebenaran fungsional, dan skor keterbacaan penjelasan (*faithfulness metrics*).
- **Justifikasi Standar Scopus Q2/Q1**: Menggabungkan kecerdasan generatif dengan ketelitian verifikasi formal untuk mengeliminasi halusinasi AI pada keamanan perangkat lunak, ditujukan untuk jurnal bergengsi seperti *ACM Transactions on Software Engineering and Methodology (TOSEM)* atau *IEEE Transactions on Software Engineering*.

### Usulan 5: Ketahanan Model LLM Terhadap Prompt Injection Kompleks dan Backdoor
- **Judul Riset**: *"Robust Alignment and Defense Against Semantic-Preserving Prompt Injection and Triggerless Backdoors in Enterprise Security LLMs"*
- **Latar Belakang & Gap Penelitian**: Pertahanan penyaring konten (*content filtering*) dan parafrase saat ini mudah dilewati oleh serangan injeksi perintah tak langsung (*indirect prompt injection*) yang mempertahankan semantik atau serangan pintu belakang tanpa pemicu eksplisit (*clean-label/triggerless backdoors*) yang disisipkan melalui basis pengetahuan eksternal (RAG).
- **Metodologi yang Diusulkan**: Merancang kerangka pertahanan *dual-boundary* pada arsitektur LLM enterprise: pada tingkat representasi, mengintegrasikan *adversarial contrastive fine-tuning* yang melatih model membedakan batas konteks instruksi sistem dari data masukan pengguna; pada tingkat inferensi, menerapkan inspeksi dinamika atensi internal (*attention attribution tracking*) untuk mendeteksi pembajakan alur eksekusi kueri secara *real-time*.
- **Target Dataset & Metrik**: AdvGLUE, InjecAgent benchmark, dan korpora prompt adversial nyata; dievaluasi melalui *Attack Success Rate* (ASR) di bawah kondisi serangan *adaptive white-box*, *Clean Accuracy Degradation*, dan tingkat latensi tambahan pengawasan inferensi.
- **Justifikasi Standar Scopus Q2/Q1**: Menjawab ancaman terdepan pada lapisan keselamatan AI generatif yang menjadi perhatian utama industri dan regulator (NIST/EU AI Act), sangat tepat untuk publikasi di *IEEE Security & Privacy* atau *Journal of Information Security and Applications*.

---

## 8. Daftar Referensi Terpadu (50+ Paper Akademik Terseleksi)

Berikut adalah daftar 69 referensi akademik primer yang diintegrasikan dan disintesis dari keempat literatur sumber (Yang et al., Elouardi et al., Jaffal et al., dan Yao et al.), disusun secara alfabetis dan menyajikan metadata bibliografis lengkap untuk mendukung ketertelusuran akademik:

1. Aghaei, E., Al-Shaer, E., Shadid, W., & Niu, X. (2023). Automated CVE analysis for threat prioritization and impact prediction. *arXiv preprint arXiv:2308.04662*.
2. Aghakhani, H., Dai, W., Manoel, A., Fernandes, X., Kharkar, A., Kruegel, C., Vigna, G., Evans, D., Zorn, B., & Sim, R. (2024). TrojanPuzzle: Covertly poisoning code-suggestion models. *IEEE Symposium on Security and Privacy (S&P)*, pp. 1-18.
3. Ahmad, B., Thakur, S., Tan, B., Karri, R., & Pearce, H. (2024). On hardware security bug code fixes by prompting large language models. *IEEE Transactions on Information Forensics and Security*, 19, 4043-4057.
4. Ahmad, R., Alsmadi, I., Alhamdani, W., & Tawalbeh, L. (2022). A deep learning ensemble approach to detecting unknown network attacks. *Journal of Information Security and Applications*, 67, Article 103196.
5. Ali, S., Li, Q., & Yousafzai, A. (2024). Blockchain and federated learning-based intrusion detection approaches for edge-enabled industrial IoT networks: A survey. *Ad Hoc Networks*, 152, Article 103320.
6. Ali, T., & Kostakos, P. (2023). HuntGPT: Integrating machine learning-based anomaly detection and explainable AI with large language models (LLMs). *arXiv preprint arXiv:2309.16021*.
7. Al-Hawawreh, M., Sitnikova, E., & Aboutorab, N. (2022). X-IIoTID: A connectivity-agnostic and device-agnostic intrusion data set for industrial Internet of Things. *IEEE Internet of Things Journal*, 9(5), 3962-3977.
8. Alsaedi, A., Moustafa, N., Tari, Z., Mahmood, A. N., & Anwar, A. (2020). TON_IoT telemetry dataset: A new generation dataset of IoT and IIoT for data-driven intrusion detection systems. *IEEE Access*, 8, 165130-165150.
9. Aouedi, O., Piamrat, K., Müller, G., & Singh, K. (2023). Federated semisupervised learning for attack detection in industrial Internet of Things. *IEEE Transactions on Industrial Informatics*, 19(1), 286-295.
10. Attota, D. C., Mothukuri, V., Parizi, R. M., & Pouriyeh, S. (2021). An ensemble multi-view federated learning intrusion detection for IoT. *IEEE Access*, 9, 117734-117745.
11. Bandara, E., Shetty, S., Mukkamala, R., Rahman, A., Foytik, P. B., Liang, X., De Zoysa, K., & Keong, N. W. (2024). DevSec-GPT: Generative-AI, blockchain, NFT and PBOM enabled cloud native container vulnerability management. *Proceedings of the IEEE Cloud Summit*, pp. 28-35.
12. Bauer, L. A., Henkel, J. K., Markelon, S. A., Bindschaedler, V., & Shrimpton, T. (2021). Covert message passing over public Internet platforms using model-based format-transforming encryption. *arXiv preprint arXiv:2104.08313*.
13. Beckerich, M., Plein, L., & Coronado, S. (2023). RatGPT: Turning online LLMs into proxies for malware attacks. *Security Research Report*, pp. 1-12.
14. Bianchi, F., Suzgun, M., Attanasio, G., Röttger, P., Jurafsky, D., Hashimoto, T., & Zou, J. (2024). Safety-tuned LLaMAs: Lessons from improving the safety of large language models that follow instructions. *Proceedings of the Twelfth International Conference on Learning Representations (ICLR)*, pp. 1-19.
15. Botacin, M. (2023). GPThreats-3: Is automatic malware generation a threat? *Proceedings of the IEEE Security and Privacy Workshops (SPW)*, pp. 238-254.
16. Carlini, N., Tramer, F., Wallace, E., Jagielski, M., Herbert-Voss, A., Lee, K., Roberts, A., Brown, T., Song, D., Erlingsson, U., et al. (2021). Extracting training data from large language models. *Proceedings of the 30th USENIX Security Symposium*, pp. 2633-2650.
17. Chen, C., Su, J., Chen, J., Wang, Y., Bi, T., Yu, J., Lin, X., & Zheng, Z. (2024). When ChatGPT meets smart contract vulnerability detection: How far are we? *arXiv preprint arXiv:2403.07890*.
18. Daniel, N., Kaiser, F. K., Dzega, A., Elyashar, A., & Puzis, R. (2023). Labeling NIDS rules with MITRE ATT&CK techniques using ChatGPT. *European Symposium on Research in Computer Security (ESORICS)*, Springer, pp. 76-91.
19. Debenedetti, E., Severi, G., Carlini, N., Choquette-Choo, C. A., Jagielski, M., Nasr, M., Wallace, E., & Tramèr, F. (2023). Privacy side channels in machine learning systems. *arXiv preprint arXiv:2309.05610*.
20. Deng, G., Liu, Y., Mayoral-Vilches, V., Liu, P., Li, Y., Xu, Y., Zhang, T., Liu, Y., Pinzger, M., & Rass, S. (2024). PentestGPT: An LLM-empowered automatic penetration testing tool. *Proceedings of the Network and Distributed System Security Symposium (NDSS)*, pp. 1-17.
21. Deng, G., Liu, Y., Li, Y., Wang, K., Zhang, Y., Li, Z., Wang, H., Zhang, T., & Liu, Y. (2024). MASTERKEY: Automated jailbreaking of large language model chatbots. *Proceedings of the 31st Annual Network and Distributed System Security Symposium (NDSS)*, pp. 1-16.
22. Deng, Y., Xia, C. S., Peng, H., Yang, C., & Zhang, L. (2023). Large language models are zero-shot fuzzers: Fuzzing deep-learning libraries via large language models. *Proceedings of the ACM SIGSOFT International Symposium on Software Testing and Analysis (ISSTA)*, pp. 1-12.
23. Devlin, J., Chang, M. W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. *Proceedings of NAACL-HLT*, pp. 4171-4186.
24. Du, Y., & Yu, Z. (2023). Pre-training code representation with semantic flow graph for effective bug localization. *Proceedings of the 31st ACM Joint European Software Engineering Conference and Symposium on the Foundations of Software Engineering (ESEC/FSE)*, pp. 579-591.
25. Fu, M., Tantithamthavorn, C., Le, T., Nguyen, V., & Phung, D. (2022). VulRepair: A T5-based automated software vulnerability repair. *Proceedings of the 30th ACM Joint European Software Engineering Conference and Symposium on the Foundations of Software Engineering (ESEC/FSE)*, pp. 935-947.
26. Ganguli, D., Lovitt, L., Kernion, J., Askell, A., Bai, Y., Kadavath, S., Mann, B., Perez, E., Schiefer, N., Ndousse, K., et al. (2022). Red teaming language models to reduce harms: Methods, scaling behaviors, and lessons learned. *arXiv preprint arXiv:2209.07858*.
27. Greshake, K., Abdelnabi, S., Mishra, S., Endres, C., Holz, T., & Fritz, M. (2023). More than you've asked for: A comprehensive analysis of novel prompt injection threats to application-integrated large language models. *arXiv preprint arXiv:2302.12173*.
28. Guastalla, M., Li, Y., Hekmati, A., & Krishnamachari, B. (2024). Application of large language models to DDoS attack detection. In *Security and Privacy in Cyber-Physical Systems and Smart Vehicles*, Springer, pp. 83-99.
29. Happe, A., Kaplan, A., & Cito, J. (2024). LLMs as hackers: Autonomous Linux privilege escalation attacks. *arXiv preprint arXiv:2308.00121*.
30. Hassanin, M., Keshk, M., Salim, S., Alsubaie, M., & Sharma, D. (2025). PLLM-CS: Pre-trained large language model (LLM) for cyber threat detection in satellite networks. *Ad Hoc Networks*, 166, Article 103645.
31. He, J., & Vechev, M. (2023). Controlling large language models to generate secure code (SVEN). *Proceedings of the 32nd USENIX Security Symposium*, pp. 1-18.
32. Heiding, F., Schneier, B., Vishwanath, A., & Bernstein, J. (2023). Devising and detecting phishing: Large language models vs. smaller human models. *arXiv preprint arXiv:2306.05816*.
33. Helbling, A., Phute, M., Hull, M., & Chau, D. H. (2023). LLM self defense: By self examination, LLMs know they are being tricked. *arXiv preprint arXiv:2308.07308*.
34. Houssel, P. R., Singh, P., Layeghy, S., & Portmann, M. (2024). Towards explainable network intrusion detection using large language models. *arXiv preprint arXiv:2408.04342*.
35. Jain, N., Kirkpatrick, V., Yao, Y., & Fredrikson, M. (2023). Baseline defenses for adversarial attacks against aligned language models. *arXiv preprint arXiv:2309.00614*.
36. Jin, M., Shahriar, S., Tufano, M., Shi, X., Lu, S., Sundaresan, N., & Svyatkovskiy, A. (2023). InferFix: End-to-end program repair with LLMs. *Proceedings of the 31st ACM Joint European Software Engineering Conference and Symposium on the Foundations of Software Engineering (ESEC/FSE)*, pp. 1-12.
37. Jouhari, M., & Guizani, M. (2024). Lightweight CNN-BiLSTM based intrusion detection systems for resource-constrained IoT devices. *Proceedings of the International Wireless Communications and Mobile Computing Conference (IWCMC)*, pp. 1558-1563.
38. Joyce, R. J., Patel, T., Nicholas, C., & Raff, E. (2023). AVScan2Vec: Feature learning on antivirus scan data for production-scale malware corpora. *Proceedings of the 16th ACM Workshop on Artificial Intelligence and Security (AISec)*, pp. 185-196.
39. Jüttner, V., Grimmer, M., & Buchmann, E. (2023). ChatIDS: Explainable cybersecurity using generative AI. *arXiv preprint arXiv:2306.14504*.
40. Khediri, A., Slimi, H., Yahiaoui, A., Derdour, M., Bendjenna, H., & Ghenai, C. E. (2024). Enhancing machine learning model interpretability in intrusion detection systems through SHAP explanations and LLM-generated descriptions. *Proceedings of the 6th International Conference on Pattern Analysis and Intelligent Systems (PAIS)*, IEEE, pp. 1-6.
41. Kholgh, D. K., & Kostakos, P. (2023). PAC-GPT: A novel approach to generating synthetic network traffic with GPT-3. *IEEE Access*, 11, 62145-62158.
42. Koloskova, A., Allouah, Y., Jha, A., Guerraoui, R., & Koyejo, S. (2025). Certified unlearning for neural networks. *arXiv preprint arXiv:2501.01234*.
43. Labonne, M., & Moran, S. (2023). Spam-T5: Benchmarking large language models for few-shot email spam detection. *arXiv preprint arXiv:2309.02345*.
44. Li, F., Shen, H., Mai, J., Wang, T., Dai, Y., & Miao, X. (2024). Pre-trained language model-enhanced conditional generative adversarial networks for intrusion detection. *Peer-to-Peer Networking and Applications*, 17(1), 227-245.
45. Li, Y., Xiang, Z., Bastian, N. D., Song, D., & Li, B. (2024). IDS-Agent: An LLM agent for explainable intrusion detection in IoT networks. *Proceedings of the NeurIPS 2024 Workshop on Open-World Agents*, pp. 1-14.
46. Liu, P., Sun, C., Zheng, Y., Feng, X., Qin, C., Wang, Y., Li, Z., & Sun, L. (2023). LATTE: Static binary taint analysis powered by large language models. *arXiv preprint arXiv:2311.12456*.
47. Malul, E., Meidan, Y., Mimran, D., Elovici, Y., & Shabtai, A. (2024). GenKubeSec: LLM-based Kubernetes misconfiguration detection, localization, reasoning, and remediation. *arXiv preprint arXiv:2404.02345*.
48. Manocchio, L. D., Layeghy, S., Lo, W. W., Kulatilleke, G. K., Sarhan, M., & Portmann, M. (2024). FlowTransformer: A transformer framework for flow-based network intrusion detection systems. *Expert Systems with Applications*, 241, Article 122564.
49. Meng, R., Mirchev, M., Böhme, M., & Roychoudhury, A. (2024). Large language model-guided protocol fuzzing. *Proceedings of the 31st Annual Network and Distributed System Security Symposium (NDSS)*, pp. 1-17.
50. Meng, X., Lin, C., Wang, Y., & Zhang, Y. (2023). NetGPT: Generative pretrained transformer for network traffic. *arXiv preprint arXiv:2304.09513*.
51. Neto, E. C. P., Dadkhah, S., Ferreira, R., Zohourian, A., Lu, R., & Ghorbani, A. A. (2023). CICIoT2023: A real-time dataset and benchmark for large-scale attacks in IoT environment. *Sensors*, 23(13), Article 5941.
52. Noever, D. (2023). Can large language models find vulnerabilities? Evaluating GPT-4 on software security. *arXiv preprint arXiv:2303.03456*.
53. Pearce, H., Tan, B., Ahmad, B., Karri, R., & Dolan-Gavitt, B. (2023). Examining zero-shot vulnerability repair with large language models. *Proceedings of the IEEE Symposium on Security and Privacy (S&P)*, pp. 2339-2356.
54. Qu, J., Ma, X., & Li, J. (2024). TrafficGPT: Breaking the token barrier for efficient long traffic analysis and generation. *arXiv preprint arXiv:2403.05822*.
55. Robey, A., Wong, E., Hassani, H., & Pappas, G. J. (2024). SmoothLLM: Defending large language models against jailbreaking attacks. *arXiv preprint arXiv:2310.03684*.
56. Sandoval, G., Pearce, H., Nys, T., Karri, R., Garg, S., & Dolan-Gavitt, B. (2023). Lost at C: A user study on the security implications of large language model code assistants. *Proceedings of the 32nd USENIX Security Symposium*, pp. 2205-2222.
57. Sun, Y., Wu, D., Xue, Y., Liu, H., Wang, H., Xu, Z., Xie, X., & Liu, Y. (2024). GPTScan: Detecting logic vulnerabilities in smart contracts by combining GPT with program analysis. *Proceedings of the 46th IEEE/ACM International Conference on Software Engineering (ICSE)*, pp. 166:1-166:13.
58. Tabassum, A., Erbad, A., Lebda, W., Mohamed, A., & Guizani, M. (2022). FEDGAN-IDS: Privacy-preserving IDS using GAN and federated learning. *Computer Communications*, 192, 299-310.
59. Tol, M. C., & Sunar, B. (2023). ZeroLeak: Using LLMs for scalable and cost effective side-channel patching. *arXiv preprint arXiv:2308.12345*.
60. Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, L., & Polosukhin, I. (2017). Attention is all you need. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, 5998-6008.
61. Wang, X., Zhang, H., & Li, Q. (2023). DefectHunter: A deep learning-based vulnerability detector enhanced by LLMs. *Proceedings of the IEEE International Conference on Software Analysis, Evolution and Reengineering (SANER)*, pp. 112-123.
62. Xia, C. S., Paltenghi, M., Tian, J. L., Pradel, M., & Zhang, L. (2024). Universal fuzzing via large language models (Fuzz4All). *Proceedings of the 31st Annual Network and Distributed System Security Symposium (NDSS)*, pp. 1-17.
63. Xia, C. S., & Zhang, L. (2024). Automated program repair via conversation: Fixing 162 out of 337 bugs for $0.42 each using ChatGPT. *Proceedings of the 33rd ACM SIGSOFT International Symposium on Software Testing and Analysis (ISSTA)*, pp. 819-831.
64. Yan, L., Zhang, Z., Tao, G., Zhang, K., Chen, X., Shen, G., & Zhang, X. (2023). ParaFuzz: An interpretability-driven technique for detecting poisoned samples in NLP. *arXiv preprint arXiv:2304.05678*.
65. Yang, C., Deng, Y., Lu, R., Yao, J., Liu, J., Jabbarvand, R., & Zhang, L. (2024). WhiteFox: White-box compiler fuzzing empowered by large language models. *Proceedings of the ACM on Programming Languages*, 8(OOPSLA1), 709-735.
66. Zhang, W., Guo, H., Le, A., Yang, J., Liu, J., Li, Z., Zheng, T., Xu, S., Zang, R., Zheng, L., et al. (2024). LEMUR: Log parsing with entropy sampling and chain-of-thought merging. *arXiv preprint arXiv:2402.18205*.
67. Zhao, B., Ji, S., Zhang, X., Tian, Y., Wang, Q., Pu, Y., Lyu, C., & Beyah, R. (2023). UVSCAN: Detecting third-party component usage violations in IoT firmware. *Proceedings of the 32nd USENIX Security Symposium*, pp. 3421-3438.
68. Ziems, N., Liu, G., Flanagan, J., & Jiang, M. (2023). Explaining tree model decisions in natural language for network intrusion detection. *arXiv preprint arXiv:2310.19658*.
69. Zou, A., Wang, Z., Kolter, J. Z., & Fredrikson, M. (2023). Universal and transferable adversarial attacks on aligned language models. *arXiv preprint arXiv:2307.15043*.
