# Integrasi Large Language Models dalam Sistem Deteksi Intrusi: Analisis Deteksi, Penjelasan, dan Respons Adaptif

## Ringkasan Eksekutif

Laporan ini menyajikan sintesis komprehensif mengenai penerapan *Large Language Models* (LLM) dalam bidang *Intrusion Detection System* (IDS). Berdasarkan literatur terbaru antara tahun 2022 hingga 2026, penggunaan LLM telah berevolusi dari sekadar alat pembantu analisis log menjadi komponen inti dalam sistem deteksi hibrida yang cerdas. Temuan utama menunjukkan bahwa LLM mampu meningkatkan deteksi serangan *zero-day* melalui penalaran kontekstual, memberikan eksplanabilitas (XAI) melalui integrasi dengan metode seperti TreeSHAP, dan mengotomatisasi respons adaptif dalam lingkungan kritis seperti *Industrial Control Systems* (ICS) dan jaringan IoT. Kerangka kerja seperti LlamaIDS menunjukkan efisiensi deteksi *real-time*, sementara pendekatan kognitif hibrida memungkinkan mitigasi serangan yang lebih tepat dengan menggabungkan kecepatan klasifikator tradisional dan kedalaman penalaran LLM.

## Daftar Isi

1. [Pendahuluan](#pendahuluan)
2. [Metodologi: Pendekatan Hibrida ML-LLM dan Analisis Log](#metodologi-pendekatan-hibrida-ml-llm-dan-analisis-log)
3. [Deteksi Khusus: Zero-Day dan Industrial Control Systems (ICS)](#deteksi-khusus-zero-day-dan-industrial-control-systems-ics)
4. [Intelijen Ancaman Berbasis Konteks dan Penjelasan AI (XAI)](#intelijen-ancaman-berbasis-konteks-dan-penjelasan-ai-xai)
5. [Pengambilan Keputusan Pertahanan Siber yang Sadar Risiko](#pengambilan-keputusan-pertahanan-siber-yang-sadar-risiko)
6. [Keterbatasan dan Celah Penelitian](#keterbatasan-dan-celah-penelitian)
7. [Kesimpulan](#kesimpulan)

---

## Pendahuluan

Eskalasi ancaman siber yang semakin kompleks menuntut sistem deteksi yang tidak hanya akurat tetapi juga mampu memberikan penjelasan mendalam tentang karakteristik serangan. *Network Intrusion Detection System* (NIDS) tradisional sering kali menghadapi kendala dalam mendeteksi serangan baru (*zero-day*) dan menghasilkan beban analisis manual yang tinggi bagi operator SOC. Munculnya LLM menawarkan paradigma baru dalam analisis keamanan dengan kemampuan pemrosesan bahasa alami yang dapat menginterpretasikan log terstruktur maupun tidak terstruktur secara semantik [9], [13]. Laporan ini merangkai berbagai tema utama, mulai dari deteksi anomali dasar hingga sistem pertahanan kognitif yang adaptif.

## Metodologi: Pendekatan Hibrida ML-LLM dan Analisis Log

Pendekatan hibrida menggabungkan kekuatan klasifikasi cepat dari *Machine Learning* (ML) tradisional dengan kemampuan penalaran tingkat tinggi dari LLM [9]. Dalam metodologi ini, LLM sering digunakan untuk memperkaya log keamanan dengan konteks semantik, yang memungkinkan deteksi anomali yang lebih akurat pada data yang tidak stabil atau heterogen [10], [21].

Sebagai contoh, framework yang mengintegrasikan LLM dengan log sistem memungkinkan transformasi peristiwa teknis mentah menjadi deskripsi yang dapat dipahami manusia, mempermudah identifikasi pola serangan yang sebelumnya tersembunyi [10]. Selain itu, teknik seperti *Fine-Tuning* pada model Llama3 telah terbukti efektif dalam melakukan analisis terintegrasi antara paket jaringan dan data log sistem [18]. Penggunaan agen multi-layanan juga memungkinkan korelasi ancaman yang lebih baik dengan memanfaatkan kemampuan LLM dalam melakukan penalaran rekursif terhadap data telemetri [1], [37].

## Deteksi Khusus: Zero-Day dan Industrial Control Systems (ICS)

Deteksi serangan *zero-day* merupakan salah satu keunggulan utama LLM karena model ini tidak hanya bergantung pada tanda tangan serangan yang sudah ada. Model **LlamaIDS** mendemonstrasikan deteksi *real-time* terhadap intrusi *zero-day* dengan memanfaatkan kemampuan representasi fitur yang mendalam [15]. Selain itu, kerangka kerja seperti ZeroDay-LLM menggunakan penalaran berbasis prompt untuk mengidentifikasi vektor serangan baru dalam jaringan IoT [7], [8].

Di sektor industri, penerapan LLM pada *Industrial Control Systems* (ICS) fokus pada deteksi anomali yang dapat mengganggu proses fisik. Studi pendahuluan menunjukkan bahwa LLM dapat secara efektif mengidentifikasi perilaku abnormal dalam protokol komunikasi industri yang spesifik [19], [16]. Untuk mengatasi kelangkaan data pada lingkungan ICS, penggunaan LLM dalam menghasilkan data sintetis yang diinfus dengan pengetahuan domain telah menjadi solusi untuk melatih model deteksi yang lebih tangguh [3]. Selain itu, integrasi dengan *Graph Neural Networks* (GNN) membantu dalam memodelkan interdependensi entitas dalam jaringan infrastruktur kritis [20], [36].

## Intelijen Ancaman Berbasis Konteks dan Penjelasan AI (XAI)

Pentingnya aspek penjelasan dalam keamanan siber diwujudkan melalui integrasi LLM dengan teknik *Explainable AI* (XAI). Konsep NIDS Kognitif Hibrida menggabungkan klasifikator cepat dengan TreeSHAP dan LLM untuk memberikan interpretasi visual dan tekstual terhadap alasan di balik klasifikasi serangan tertentu [26], [27]. Hal ini memungkinkan analis keamanan untuk memahami fitur mana yang paling berkontribusi terhadap deteksi ancaman.

Sistem yang sadar konteks (*context-aware*) menggunakan LLM untuk memetakan peringatan keamanan secara otomatis ke kerangka kerja intelijen ancaman seperti MITRE ATT&CK [6], [11], [30]. Dengan menggabungkan ontologi domain dan grafik pengetahuan (*Knowledge Graphs*), LLM dapat mensintesis informasi dari berbagai sumber untuk menilai kredibilitas ancaman dan memberikan narasi serangan yang komprehensif [31], [34], [35]. Pendekatan ini tidak hanya mengidentifikasi anomali, tetapi juga menjelaskan niat musuh (*adversarial intent*) di balik aktivitas tersebut [2].

## Pengambilan Keputusan Pertahanan Siber yang Sadar Risiko

Level tertinggi dari integrasi LLM adalah dalam intelijen keputusan untuk respons adaptif. Kerangka kerja otonom berbasis LLM mampu melakukan penilaian risiko secara dinamis dan memilih strategi respons yang paling sesuai berdasarkan kebijakan keamanan yang berlaku [14], [12]. Hal ini mencakup otomatisasi orkestrasi kebijakan di perangkat *host* dan penanganan insiden yang aman melalui agen cerdas [12], [29].

Framework seperti **Risk-Aware Cyber Defense Decision Intelligence** memanfaatkan kemampuan penalaran LLM untuk menyeimbangkan antara tindakan mitigasi (seperti isolasi host) dan kelangsungan operasional bisnis [14]. Dengan menggunakan sistem multi-agen, LLM dapat mensimulasikan berbagai skenario serangan dan respons, yang pada gilirannya menginformasikan pemilihan tindakan defensif yang paling optimal secara *real-time* [28], [32], [33].

## Keterbatasan dan Celah Penelitian

Meskipun menunjukkan potensi besar, terdapat beberapa tantangan yang masih perlu diatasi:
- **Interpretabilitas dan Keandalan**: Meskipun LLM memberikan penjelasan, risiko "halusinasi" atau penjelasan yang tidak akurat tetap ada, terutama pada data teknis yang sangat spesifik [24], [25].
- **Risiko Ganda (Dual-Use)**: LLM yang sama yang digunakan untuk pertahanan juga dapat dieksploitasi oleh penyerang untuk menghasilkan malware atau mengotomatisasi eksploitasi kerentanan *zero-day* [22], [23], [38].
- **Efisiensi Sumber Daya**: Model bahasa yang besar memerlukan sumber daya komputasi yang signifikan, yang menjadi kendala untuk penerapan langsung pada perangkat *edge* atau IoT dengan sumber daya terbatas [5], [6].
- **Kualitas Data**: Efektivitas deteksi sangat bergantung pada kualitas data log dan representasi teks yang digunakan untuk melatih atau memberikan konteks kepada model [4], [17].

## Kesimpulan

Integrasi *Large Language Models* dalam sistem deteksi intrusi menandai pergeseran dari deteksi berbasis pola sederhana ke arah analisis keamanan yang kognitif, sadar konteks, dan adaptif. Melalui penggabungan dengan metode ML tradisional, XAI (seperti TreeSHAP), dan grafik pengetahuan, LLM memungkinkan deteksi serangan yang lebih cerdas, penjelasan yang transparan, dan pengambilan keputusan respons yang sadar risiko. Implementasi masa depan harus fokus pada pengembangan model yang lebih ringan dan tangguh terhadap manipulasi adverserial untuk memastikan keamanan infrastruktur digital yang berkelanjutan.

<!--SCISPACE_REFERENCES

Below are the references cited in this file, each containing the author names, title, journal, volume, issue, pages, publication date, DOI and link.
Every entry is complete, untruncated field data - not a formatted citation: one "label: value" per line, authors as "Family, Given" separated by "; " in citation order, and issued as an ISO date (YYYY-MM-DD, YYYY-MM or YYYY).



These are the papers cited in the insights:

[1]
  authors: Kong, Weiyi; Saber, Ahmad Mohammad; Youssef, Amr; Kundur, Deepa
  title: Large Language Models as Explainable Cyberattack Detectors for Energy Industrial Control Systems
  issued: 2026-04-28
  doi: 10.48550/arxiv.2604.26079
  url: https://scispace.com/papers/large-language-models-as-explainable-cyberattack-detectors-pjew93xm3jrj

[2]
  authors: Tejero-Fern'andez, Jorge J.; S'anchez-Maci'an, Alfonso
  title: Evaluating Language Models For Threat Detection in IoT Security Logs
  journal: arXiv.org
  volume: abs/2507.02390
  issued: 2025-07-03
  doi: 10.48550/arxiv.2507.02390
  url: https://scispace.com/papers/evaluating-language-models-for-threat-detection-in-iot-ed4ponqmmls1

[3]
  authors: Ann, Seokhyun; Kim, Hongeun; Park, Suhyeon; Cho, Seong-je; Cho, Harksu
  title: Domain Knowledge-Infused Synthetic Data Generation for LLM-Based ICS Intrusion Detection: Mitigating Data Scarcity and Imbalance
  journal: Electronics
  issued: 2026-01-14
  doi: 10.3390/electronics15020371
  url: https://scispace.com/papers/domain-knowledge-infused-synthetic-data-generation-for-llm-opymnmy0cbkw

[4]
  authors: Lai, Hsiaofan
  title: Intrusion Detection Technology Based on Large Language Models
  pages: 1-5
  issued: 2023-10-20
  doi: 10.1109/easct59475.2023.10393509
  url: https://scispace.com/papers/intrusion-detection-technology-based-on-large-language-3x49owx84z

[5]
  authors: Sudasinghe, Piyumi Bhagya; Liyanage, Kushan Sudheera Kalupahana; Pussewalage, Harsha S. Gardiyawasam
  title: Lightweight LLMs for Network Attack Detection in IoT Networks
  pages: 395-400
  issued: 2025-12-14
  doi: 10.1109/comcomap68359.2025.11353200
  url: https://scispace.com/papers/lightweight-llms-for-network-attack-detection-in-iot-dg4cjyk6v9o4

[6]
  authors: Abdennebi, Anes; Kara, Nadjia; Lahlou, Laaziz; Younis, Mohamed; Ould‐Slimane, Hakima
  title: Sec-Llama: a Compact Fine-Tuned LLM for Network Intrusion Detection in Kubernetes Clusters
  pages: 1-7
  issued: 2025-05-26
  doi: 10.1109/icmlcn64995.2025.11140090
  url: https://scispace.com/papers/sec-llama-a-compact-fine-tuned-llm-for-network-intrusion-o5nwn67l6aw2

[7]
  authors: Alsuwaiket, Mohammed Abdullah
  title: ZeroDay-LLM: A Large Language Model Framework for Zero-Day Threat Detection in Cybersecurity
  journal: Information
  volume: 16
  issue: 11
  pages: 939-939
  issued: 2025-10-28
  doi: 10.3390/info16110939
  url: https://scispace.com/papers/zeroday-llm-a-large-language-model-framework-for-zero-day-anrodztwk3bt

[8]
  authors: Al-hammouri, Mohammad F.; Otoum, Yazan; Atwa, R.; Nayak, Amiya
  title: Hybrid LLM-Enhanced Intrusion Detection for Zero-Day Threats in IoT Networks
  journal: arXiv.org
  volume: abs/2507.07413
  issued: 2025-07-09
  doi: 10.48550/arxiv.2507.07413
  url: https://scispace.com/papers/hybrid-llm-enhanced-intrusion-detection-for-zero-day-threats-y9mgs5zaatae

[9]
  authors: Yang, Shuo; Zheng, Xinran; Zhang, Xinchen; Xu, Jinfeng; Li, Jinze; Xie, Donglin; Long, Weicai; Ngai, Edith C. H.
  title: Large Language Models for Network Intrusion Detection Systems: Foundations, Implementations, and Future Directions
  journal: arXiv.org
  volume: abs/2507.04752
  issued: 2025-07-07
  doi: 10.48550/arxiv.2507.04752
  url: https://scispace.com/papers/large-language-models-for-network-intrusion-detection-fhl8cz3w2002

[10]
  authors: He, Minghua; Jia, Tong; Duan, Chiming; Cai, Huaqian; Li, Ying; Huang, Gang
  title: LLMeLog: An Approach for Anomaly Detection based on LLM-enriched Log Events
  pages: 132-143
  issued: 2024-10-28
  doi: 10.1109/issre62328.2024.00023
  url: https://scispace.com/papers/llmelog-an-approach-for-anomaly-detection-based-on-llm-4d8x6x41q0vb

[11]
  authors: Daniel, Nir; Kaiser, Florian Klaus; Giladi, Shay; Sharabi, Sapir; Moyal, Raz; Shpolyansky, Shalev; Murillo, Andres; Elyashar, Aviad; Puzis, Rami
  title: Labeling NIDS Rules with MITRE ATT&CK Techniques: Machine Learning vs.
  Large Language Models
  issued: 2024-12-14
  doi: 10.48550/arxiv.2412.10978
  url: https://scispace.com/papers/labeling-nids-rules-with-mitre-att-ck-techniques-machine-19439jr2oim1

[12]
  authors: Karunanayake, Binod; Khalil, Ibrahim; Lam, Kwok-Yan
  title: Toward LLM-driven Adaptive Policy Orchestration for Host-based Intrusion Detection Systems in IoT Environments
  journal: IEEE Network
  doi: 10.1109/mnet.2025.3579532
  url: https://scispace.com/papers/toward-llm-driven-adaptive-policy-orchestration-for-host-2tae3qobshp5

[13]
  authors: Ferrag, Mohamed Amine; Ndhlovu, Mthandazo; Tihanyi, Norbert; Cordeiro, Lucas C.; Debbah, Merouane; Lestable, Thierry
  title: Revolutionizing Cyber Threat Detection with Large Language Models
  journal: arXiv.org
  volume: abs/2306.14263
  issued: 2023-06-25
  doi: 10.48550/arXiv.2306.14263
  url: https://scispace.com/papers/revolutionizing-cyber-threat-detection-with-large-language-to1xhdnp

[14]
  authors: Alsubait, Tahani
  title: A Large Language Model-Driven Autonomous Framework for Intelligent Cyber Threat Detection and Response
  journal: Cmc-computers Materials & Continua
  volume: 89
  issue: 1
  pages: 1-10
  issued: 2026-01-01
  doi: 10.32604/cmc.2026.083550
  url: https://scispace.com/papers/a-large-language-model-driven-autonomous-framework-for-763eml5u074l

[15]
  authors: Wang, Faqiang; Weng, Qun; Zhang, Manman; Shao, Yunlong; Alomari, Zakaria; Makanju, Adetokunbo; Li, Zhida
  title: LlamaIDS: Real-Time Detection Model of Zero-Day Intrusions Using Large Language Models
  pages: 768-769
  issued: 2025-05-26
  doi: 10.1109/ccece64018.2025.11364487
  url: https://scispace.com/papers/llamaids-real-time-detection-model-of-zero-day-intrusions-vkenuf5qf1w0

[16]
  authors: Curtò, J. de; Zarzà, I. de; Cano, Juan‐Carlos; Calafate, Carlos T.
  title: A Comparative Study of Large Language Models for Industrial Cyber-Physical Security
  journal: Electronics
  volume: 15
  issue: 13
  pages: 2779-2779
  issued: 2026-06-24
  doi: 10.3390/electronics15132779
  url: https://scispace.com/papers/a-comparative-study-of-large-language-models-for-industrial-tz1x63x8s81w

[17]
  authors: Nguyen, Bao-Phong; Pham, Gia-Khanh; Do, Thai-Duong; Trang, Mai Xuan; Le, Minh-Tuan; Tran, Xuan-Nam; Vu, Huan; Nguyen, Tien-Cuong; Ngo, Vu-Duc; Luong, Thien Van
  title: AutoDP-LLM: Automating Data Pre-processing for Intrusion Detection Systems using Large Language Models
  source: arXiv
  issued: 2026-10-04
  doi: 10.1007/s11227-026-08894-8
  url: https://arxiv.org/abs/2610.05369v1

[18]
  authors: Choi, Hyun-Min; Lee, Youngseok
  title: Fine-tuning Llama3 for Integrated Analysis of Network Packet and System Log Data
  pages: 1-6
  issued: 2025-11-26
  doi: 10.23919/apcc64555.2025.11279921
  url: https://scispace.com/papers/fine-tuning-llama3-for-integrated-analysis-of-network-packet-fxinqpeeozr1

[19]
  authors: Ann, SeokHyun; Cho, Seong-Je; Kim, Hongeun
  title: A Preliminary Study on an Intrusion Detection Method using Large Language Models in Industrial Control Systems
  pages: 600-602
  issued: 2024-07-02
  doi: 10.1109/icufn61752.2024.10625633
  url: https://scispace.com/papers/a-preliminary-study-on-an-intrusion-detection-method-using-7fjgkrlgkneg

[20]
  authors: Liu, Junyi; Wang, Jiarong; Yan, Tian; Qi, Fazhi; Chen, Gang; Liu, Junyi; Wang, Jiarong; Yan, Tian; Qi, Fazhi; Chen, Gang
  title: DLG–IDS: Dynamic Graph and LLM–Semantic Enhanced Spatiotemporal GNN for Lightweight Intrusion Detection in Industrial Control Systems
  journal: Electronics
  volume: 14
  issue: 19
  pages: 3952-3952
  issued: 2025-10-07
  doi: 10.3390/electronics14193952
  url: https://scispace.com/papers/dlg-ids-dynamic-graph-and-llm-semantic-enhanced-ihxx9k27qnj4

[21]
  authors: Hadadi, Fatemeh; Xu, Qinghua; Bianculli, Domenico; Briand, Lionel
  title: LLM meets ML: Data-efficient Anomaly Detection on Unstable Logs
  journal: ACM Transactions on Software Engineering and Methodology
  issued: 2025-10-09
  doi: 10.1145/3771283
  url: https://scispace.com/papers/llm-meets-ml-data-efficient-anomaly-detection-on-unstable-e5whaoru4jzr

[22]
  authors: Zhu, Yuxuan; Kellermann, Antony; Gupta, Akul; Li, Philip; Fang, Richard; Bindu, Rohan; Kang, Daniel
  title: Teams of LLM Agents can Exploit Zero-Day Vulnerabilities
  source: arXiv
  issued: 2024-06-02
  url: https://arxiv.org/abs/2406.01637v2

[23]
  authors: Ferrag, Mohamed Amine; Alwahedi, Fatima; Battah, Ammar; Cherif, Bilel; Mechri, Abdechakour; Tihanyi, Norbert; Bisztray, Tamas; Debbah, Merouane
  title: Generative AI in Cybersecurity: A Comprehensive Review of LLM Applications and Vulnerabilities
  source: arXiv
  issued: 2024-05-21
  url: https://arxiv.org/abs/2405.12750v2

[24]
  authors: Ahi, Kiarash; Valizadeh, Saeed
  title: Large Language Models (LLMs) and Generative AI in Cybersecurity and Privacy: A Survey of Dual-Use Risks, AI-Generated Malware, Explainability, and Defensive Strategies
  source: arXiv
  issued: 2026-07-08
  doi: 10.1109/SVCC65277.2025.11133642
  url: https://arxiv.org/abs/2607.06963v1

[25]
  authors: Xu, Huilin; Wang, S.; Li, N.; Wang, K. C.; Zhao, Yanjie; Chen, Kai; Yu, Tao; Lei, Yang; Wang, HaoYu
  title: Large Language Models for Cyber Security: A Systematic Literature Review
  issued: 2024-05-07
  doi: 10.48550/arxiv.2405.04760
  url: https://scispace.com/papers/large-language-models-for-cyber-security-a-systematic-25p9y0nia3

[26]
  authors: Student, Sona A S; M.Tech, CS; Student, Samarth Bhat; Student, Madhu A S; Shreekumar, T.
  title: CRRTE: Cognitive AI for Cyber Defense
  pages: 71-76
  issued: 2025-11-20
  doi: 10.1109/inspire67328.2025.11300587
  url: https://scispace.com/papers/crrte-cognitive-ai-for-cyber-defense-xs3545efc52q

[27]
  authors: B, THANGARAJU S; Dr.S.Bharathiraja
  title: Explainable ai for autonomous cyber threat detection using graph neural networks and large language models
  journal: Journal of Optoelectronics·laser
  issued: 2026-09-18
  doi: 10.22020/jol-46.2.3
  url: https://scispace.com/papers/explainable-ai-for-autonomous-cyber-threat-detection-using-sanqpazi0y1j

[28]
  authors: Chinnachamy, Tinakaran
  title: X-masir: an explainable multi-agent large language model framework for automated security incident response
  volume: 5
  issue: 2
  pages: 139-175
  issued: 2026-09-26
  doi: 10.34218/ijaiml_05_02_007
  url: https://scispace.com/papers/x-masir-an-explainable-multi-agent-large-language-model-dhj9rdwih69o

[29]
  authors: Cherukuri, Milind
  title: Advancing Autonomous Cyber Threat Detection and Incident Response Using Explainable Artificial Intelligence and Large Language Models in Enterprise Computer Networks
  issued: 2023-01-10
  doi: 10.21590/ijtmh.2023090111
  url: https://scispace.com/papers/advancing-autonomous-cyber-threat-detection-and-incident-zr2g6oojevpn

[30]
  authors: Daniel, Nir; Kaiser, Florian Klaus; Giladi, Shay; Sharabi, Sapir; Moyal, Raz; Shpolyansky, Shalev; Murillo, Andres; Elyashar, Aviad; Puzis, Rami
  title: Labeling NIDS Rules with MITRE ATT&CK Techniques: Machine Learning vs.
  Large Language Models
  issued: 2024-12-14
  doi: 10.48550/arxiv.2412.10978
  url: https://scispace.com/papers/labeling-nids-rules-with-mitre-att-ck-techniques-machine-19439jr2oim1

[31]
  authors: Cotti, Luca; Rula, Anisa; Bianchini, Devis; Cerutti, Federico
  title: Enabling Transparent Cyber Threat Intelligence Combining Large Language Models and Domain Ontologies
  source: arXiv
  issued: 2025-08-26
  url: https://arxiv.org/abs/2509.00081v2

[32]
  authors: Falade, A. A.; Agarwal, Gaurav; Sanghi, Akash; Gupta, Amit Kumar
  title: An Intelligent Cognitive Framework Integrating SOAR Architecture with Large Language Models and AI Agents for Cyber Defence
  pages: 1-6
  issued: 2025-12-05
  doi: 10.1109/rcsm67767.2025.11506691
  url: https://scispace.com/papers/an-intelligent-cognitive-framework-integrating-soar-4bxu3i0q2ttb

[33]
  authors: Sardar, Tanvir Habib; Pandey, Bishwajeet; Aldasheva, Laura
  title: LLM-Powered Autonomous Security Agents for Next-Generation Cyber Defence
  pages: 1-5
  issued: 2026-02-18
  doi: 10.1109/icaic67076.2026.11395792
  url: https://scispace.com/papers/llm-powered-autonomous-security-agents-for-next-generation-zdyff3v8ezpn

[34]
  authors: Yang, Lirong; Zhu, Hongliang; Li, Qi
  title: KGAgent4CTI: unlocking the power of LLM in threat intelligence
  journal: Cybersecurity
  volume: 9
  issue: 1
  issued: 2026-05-06
  doi: 10.1186/s42400-025-00458-2
  url: https://scispace.com/papers/kgagent4cti-unlocking-the-power-of-llm-in-threat-okxgt1dp4ulx

[35]
  authors: Wu, Zongzong; Tang, Fengxiao; Zhao, Ming; Li, Yufeng
  title: KGV: Integrating Large Language Models with Knowledge Graphs for Cyber Threat Intelligence Credibility Assessment
  journal: arXiv.org
  volume: abs/2408.08088
  issued: 2024-08-15
  doi: 10.48550/arxiv.2408.08088
  url: https://scispace.com/papers/kgv-integrating-large-language-models-with-knowledge-graphs-3dz9kp029390

[36]
  authors: Nandiya, Padmeswari; Mohsin, Ahmad; Ibrahim, Ahmed; Sarker, Iqbal H.; Janicke, Helge
  title: BRIDG-ICS: AI-Grounded Knowledge Graphs for Intelligent Threat Analytics in Industry~5.0 Cyber-Physical Systems
  source: arXiv
  issued: 2025-12-13
  url: https://arxiv.org/abs/2512.12112v2

[37]
  authors: Hmimou, Yasser; Tabaa, Mohamed; Khiat, Azeddine; Hidila, Zineb
  title: A Multi-Agent System for Cybersecurity Threat Detection and Correlation using Large Language Models
  journal: IEEE Access
  pages: 1-1
  issued: 2025-01-01
  doi: 10.1109/access.2025.3602681
  url: https://scispace.com/papers/a-multi-agent-system-for-cybersecurity-threat-detection-and-v6uo85j474bh

[38]
  authors: Ahi, Kiarash; Valizadeh, Saeed
  title: Large Language Models (LLMs) and Generative AI in Cybersecurity and Privacy: A Survey of Dual-Use Risks, AI-Generated Malware, Explainability, and Defensive Strategies
  source: arXiv
  issued: 2026-07-08
  doi: 10.1109/SVCC65277.2025.11133642
  url: https://arxiv.org/abs/2607.06963v1
-->