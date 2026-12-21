# Pemetaan Fitur Semantik untuk Deteksi Intrusi Lintas Jaringan: Validasi pada Lingkungan Uji Awan Terkendali

**Judul bahasa Inggris**

Semantic Feature Mapping for Cross-Network Intrusion Detection: Validation on a Controlled Cloud Testbed

Hero Yudo Martono, Iwan Syarif, Ferry Astika Saputra\
*Departemen Teknik Informatika, Politeknik Elektronika Negeri Surabaya, Surabaya, Indonesia*\
`hero@pens.ac.id; iwanarif@pens.ac.id; ferryas@pens.ac.id`

## Abstrak

Sistem deteksi intrusi jaringan (NIDS) berbasis pembelajaran mesin mencapai akurasi tinggi ketika dilatih dan diuji pada jaringan yang sama, namun kemampuannya untuk digeneralisasi lintas-jaringan jarang dievaluasi secara sistematis. Makalah ini menyelidiki dua masalah yang saling berkaitan pada NIDS praktis: (1) ketidakmampuan generalisasi lintas-jaringan dan (2) ketidaksepadanan fitur antar-alat ekstraksi (*feature-extractor mismatch*). Menggunakan pasangan dataset CSE-CIC-IDS2018 (68 fitur, CICFlowMeter) dan UNSW-NB15 (42 fitur, Argus/Bro) yang diekstraksi dengan alat berbeda dari sumber trafik berbeda, kami menyusun *Semantic Feature Mapping* (SFM) yang divalidasi secara statistik untuk memperoleh himpunan fitur irisan yang benar-benar sepadan. Kami menemukan bahwa model XGBoost tunggal yang unggul di dalam-jaringan (MCC $`0{,}91`$ pada CIC; $`0{,}74`$ pada UNSW) *runtuh* lintas-jaringan (MCC $`\approx 0`$). Melalui serangkaian eksperimen terkontrol, kami menunjukkan bahwa (i) pelatihan gabungan menunjukkan bahwa sembilan fitur SFM mengandung informasi diskriminatif yang memadai untuk kedua domain — sehingga kegagalan *single-source* tidak dapat dijelaskan hanya oleh ketiadaan informasi diskriminatif pada fitur irisan — dan bukti gabungan mengindikasikan *distribution shift* pada ruang fitur bersama sebagai *kontributor utama* celah tersebut, sementara perbedaan distribusi kelas-kondisional dan taksonomi label turut berkontribusi; dan (ii) kalibrasi minimal — hanya *1%* label jaringan target, atau *mixup* lintas-dataset yang hanya memerlukan label *train* target (tanpa kalibrasi berlabel eksplisit pada *test* target) — memulihkan MCC lintas-jaringan ke rentang $`0{,}65`$–$`0{,}91`$. Kami memvalidasi temuan ini pada trafik nyata AWS: model *zero-shot* gagal (MCC $`\approx 0`$) namun kalibrasi *few-shot* dengan sedikit label domain memulihkan deteksi. Temuan-temuan ini, seluruhnya berbasis eksperimen nyata, memberikan bukti berorientasi-penyebaran untuk merancang dan mengevaluasi NIDS lintas-jaringan di bawah *distribution shift*.

**Kata kunci:** sistem deteksi intrusi jaringan, generalisasi lintas-jaringan, pemetaan fitur semantik, adaptasi domain, *few-shot*, validasi trafik nyata, XGBoost.

## Pendahuluan

<a id="sec:intro"></a>

Serangan siber menimbulkan kerugian ekonomi global yang ditaksir mencapai sekitar satu triliun dolar AS pada tahun 2020 — meningkat lebih dari 50% sejak 2018 \[1\] — sehingga sistem deteksi intrusi jaringan (NIDS) berbasis pembelajaran mesin menjadi lini pertahanan yang semakin penting \[2, 3, 4, 5, 6\]. Selama dua dekade, komunitas riset mengevaluasi NIDS pada dataset *benchmark* publik yang berturut-turut diperbarui untuk mengejar realisme: dari KDD Cup 99 \[7\] dan NSL-KDD, hingga UNSW-NB15 \[8, 9\] serta CIC-IDS2017/CSE-CIC-IDS2018 \[10\], dan varian yang lebih baru untuk lingkungan IoT dan DDoS \[12, 13, 14, 11, 15\]. Pada dataset-dataset ini, akurasi yang dilaporkan kian mendekati sempurna — seringkali menembus 99% pada berbagai metrik \[21\]. Namun performa akademik yang nyaris paripurna itu belum pernah benar-benar terwujud sebagai NIDS praktis yang sepadan di jaringan produksi nyata.

Kesenjangan antara janji *benchmark* dan kenyataan penyebaran ini berakar pada satu asumsi yang jarang teruji: bahwa data latih dan data operasional berasal dari distribusi yang sama. Bukti terbaru menunjukkan sebaliknya. Layeghy *et al.* \[21\] membandingkan distribusi statistik trafik jinak dari tiga dataset sintetik (UNSW-NB15, CIC-IDS2017, ToN-IoT) terhadap dua jaringan produksi nyata, dan menemukan bahwa jarak Wasserstein \[82\] antar-kelompok sintetik-versus-nyata jauh lebih besar daripada jarak intra-kelompok — misalnya, rata-rata *packet time* trafik jinak UNSW-NB15 hanya $`\sim`$<!-- -->0.02 s sementara jaringan ISP nyata mencapai $`\sim`$<!-- -->2.28 s. Dari sisi kinerja klasifikasi, Cantone *et al.* \[24\] mengukur secara sistematis penurunan lintas-dataset: *Matthews Correlation Coefficient* (MCC) rata-rata anjlok dari $`0{,}946`$ (*within-dataset*) menjadi hanya $`0{,}294`$ (*cross-dataset*) — praktis setara tebakan acak. Studi-studi ini \[24, 21, 25, 26\] menegaskan adanya masalah, namun umumnya berhenti pada *pengamatan* penurunan: mereka jarang mengisolasi *penyebab* (ketidakcukupan fitur versus pergeseran distribusi) maupun menawarkan solusi berbiaya-rendah yang tervalidasi secara terkontrol.

Makalah ini merupakan kelanjutan langsung dari penelitian NIDS sebelumnya pada CSE-CIC-IDS2018 (reduksi fitur XGBoost \[31\] + *adversarial training* berbasis *saliency map* \[49\] + validasi *real-traffic* AWS), yang mengakui tiga keterbatasan secara eksplisit. Ketiga keterbatasan itulah yang menjadi **gap inti** makalah ini:

1.  **Ketidakmampuan generalisasi lintas-jaringan.** Model kolaps saat menghadapi karakteristik trafik dari topologi jaringan berbeda.

2.  **Feature-extractor mismatch.** Perbedaan definisi fitur antar-alat ekstraksi (CICFlowMeter vs Argus/Bro) merusak akurasi pada inferensi nyata.

##### Kontribusi.

Kontribusi makalah ini adalah:

- **Semantic Feature Mapping (SFM)** lintas-dataset yang divalidasi secara statistik, termasuk temuan *feature-extractor mismatch* pada fitur TCP window (Bagian [sec:sfm](#sec:sfm)).

- **Bukti kuantitatif** bahwa NIDS single-source runtuh lintas-jaringan (Bagian [sec:baseline](#sec:baseline)).

- **Diagnosis** yang menunjukkan — via pelatihan gabungan — bahwa fitur irisan mengandung informasi diskriminatif memadai untuk kedua domain (sehingga ketidakcukupan fitur bukan penjelasan tunggal), dan mengidentifikasi *distribution shift* terukur-langsung sebagai *kontributor utama* celah lintas-jaringan (dengan perbedaan kelas-kondisional/taksonomi diakui turut berkontribusi), disertai **solusi berbiaya-rendah**: kalibrasi minimal $`1\%`$ label target atau *mixup* lintas-dataset (Bagian [sec:align](#sec:align), [sec:da](#sec:da)).

- **Validasi trafik nyata** pada infrastruktur cloud (AWS): mengukur *False Alarm Rate*, mendiagnosis *distribution shift* tiga-domain secara kuantitatif, dan memulihkan deteksi melalui kalibrasi *few-shot* (Bagian [sec:realtraffic](#sec:realtraffic)).

##### Pertanyaan penelitian.

Makalah ini menjawab lima pertanyaan penelitian:

- **RQ1.** Dapatkah fitur *flow* yang ekuivalen-semantik namun diekstraksi oleh alat heterogen diidentifikasi secara andal untuk NIDS lintas-jaringan?

- **RQ2.** Sejauh mana NIDS *single-source* menggeneralisasi ke jaringan tak-terlihat setelah penyelarasan fitur semantik?

- **RQ3.** Bukti apa yang membedakan *ketidakcukupan representasi* dari *distribution shift* sebagai kontributor degradasi lintas-jaringan?

- **RQ4.** Berapa banyak pelabelan domain-target yang dibutuhkan untuk memulihkan performa deteksi lintas-jaringan?

- **RQ5.** Apakah strategi adaptasi tersebut ber-transfer dari dataset *benchmark* ke trafik nyata AWS?

##### Transparansi eksperimental dan reproduksibilitas.

Seluruh angka pada makalah ini bersumber dari eksperimen nyata yang dapat direproduksi; tidak ada angka ilustratif yang disamarkan sebagai hasil.

## Karya Terkait

<a id="sec:related"></a>

##### NIDS berbasis pembelajaran mesin.

Model berbasis pohon (mis. XGBoost \[31, 32, 33\]) dan jaringan saraf dalam \[34, 35, 36, 37, 38\] banyak dipakai pada dataset *benchmark* \[8, 10\]. Mayoritas melaporkan hasil *in-domain* (latih-uji pada dataset sama) dengan akurasi tinggi, tetapi kondisi ini tidak menjamin ketangguhan pada trafik jaringan yang berbeda dari data latih. Kami sengaja memilih XGBoost sebagai pengklasifikasi karena efisiensinya yang tinggi, kemampuan menangani data tabular tak-seimbang, dan jejak sumber daya yang ringan — sifat-sifat yang relevan untuk penyebaran *edge*.

##### Generalisasi lintas-dataset.

Sejumlah studi mengukur seberapa buruk NIDS bergeneralisasi antar-jaringan. D’Hooge *et al.* \[25\] mengevaluasi banyak pengklasifikasi terawasi lintas CIC-IDS2017 dan CSE-CIC-IDS2018 serta menyimpulkan model gagal bekerja pada jaringan yang tak terlihat saat latih. Verkerken *et al.* \[26\] melaporkan penurunan AUROC rata-rata $`30{,}45\%`$ pada eksperimen lintas-dataset dengan model tak-terawasi. Cantone *et al.* \[24\] memperluas analisis ini ke empat dataset dan mendokumentasikan jatuhnya MCC dari $`0{,}946`$ (*within*) ke $`0{,}294`$ (*cross*), sekaligus menunjukkan bahwa hanya beberapa fitur sering cukup untuk memisahkan kelas *dalam* satu dataset — gejala *over-correlation* spesifik-dataset yang justru merusak generalisasi. Untuk menstandarkan perbandingan, Sarhan *et al.* \[22, 23\] mengusulkan himpunan fitur NetFlow terpadu. Studi-studi ini menegaskan adanya masalah, namun umumnya berhenti pada pengamatan penurunan — belum memisahkan kontribusi *ketidakcukupan fitur* versus *pergeseran distribusi*, dan belum menawarkan pemulihan berbiaya-rendah. Makalah kami mempersempit celah ini: diagnosis terkontrol yang *menunjukkan fitur irisan cukup informatif* (sehingga ketidakcukupan fitur bukan penjelasan tunggal) dan *mengukur langsung* pergeseran distribusi (dengan perbedaan taksonomi-label didokumentasikan melalui eksperimen multi-kelas), disertai solusi kalibrasi minimal.

##### Integritas dan realisme dataset.

Sebagian penurunan lintas-dataset sesungguhnya bersumber dari cacat konstruksi dataset itu sendiri. Engelen *et al.* \[16\] merekonstruksi CIC-IDS2017 dan menemukan lebih dari $`20\%`$ alir perlu diperbaiki/dilabel-ulang; Rosay *et al.* \[17\] mengidentifikasi duplikasi fitur, salah-hitung, dan kesalahan deteksi protokol pada CICFlowMeter (senada dengan Lanvin *et al.* \[18\]); sedangkan Liu *et al.* \[19\] melaporkan tingkat kesalahan pelabelan $`6{,}67\%`$ dan $`7{,}53\%`$ masing-masing pada CIC-IDS2017 dan CSE-CIC-IDS2018. Catillo *et al.* \[20\] bahkan mempertanyakan apakah kemajuan NIDS pada dataset publik mencerminkan kemajuan nyata atau sekadar euforia akademik. Pada arah komplementer, Layeghy *et al.* \[21\] menunjukkan bahwa distribusi statistik trafik jinak dataset sintetik berbeda signifikan (jarak Wasserstein besar) dari jaringan produksi nyata, sehingga mempertanyakan sejauh mana kinerja model yang dilatih pada data sintetik dapat ditransfer. Temuan-temuan ini memperkuat motivasi kami untuk (i) menyusun pemetaan fitur yang sepadan secara semantik antar-alat ekstraksi, dan (ii) memvalidasi model pada trafik nyata (Bagian [sec:conclusion](#sec:conclusion)).

##### Adaptasi domain dan pembelajaran kolaboratif.

CORAL \[40\] menyelaraskan statistik orde-2 (kovarians) antar-domain, sedangkan pendekatan berbasis MMD menyelaraskan momen distribusi; pada data *tabular* jaringan penerapan dan evaluasinya masih terbatas. Pendekatan *few-shot* juga mulai dieksplorasi untuk NIDS data-terbatas \[45\]. Sebagai alternatif, *federated learning* berupaya meningkatkan generalisasi dengan melatih model global lintas beberapa organisasi tanpa berbagi data mentah \[30, 27, 28, 29\], meski umumnya model tetap terpapar data dari seluruh sumber saat evaluasi, yang dapat membiaskan pengukuran generalisasi sejati \[24\]. Kami mengevaluasi CORAL, pelatihan gabungan (*joint*), *few-shot*, dan *mixup* lintas-dataset secara langsung pada pasangan CIC-IDS2018 dan UNSW-NB15.

##### NIDS domain-invariant dan generalisasi lintas-domain.

Sejalan dengan temuan celah lintas-jaringan, sejumlah karya belakangan menargetkan representasi *domain-invariant* secara eksplisit. Layeghy *et al.* \[42\] mengukur generalisabilitas tujuh model pada empat dataset NIDS dan menemukan bahwa tak satu pun bergeneralisasi menyeluruh, sekaligus melaporkan *asimetri arah* yang kuat (menukar sumber–target mengubah kinerja secara signifikan) — konsisten dengan asimetri yang kami analisis (§[sec:asymmetry](#sec:asymmetry)). Sebagai solusi, *DI-NIDS* \[41\] mengekstraksi fitur *domain-invariant* melalui *adversarial domain adaptation* (bergaya DANN dengan *gradient reversal*) lintas beberapa domain jaringan, lalu mendeteksi anomali secara tak-terawasi. Pada arah serupa, pendekatan berbasis *domain confusion* \[43\] dan adaptasi domain berbasis transfer pengetahuan seimbang-kelas serta penyelarasan multi-struktur \[44\] memetakan trafik lintas-lingkungan ke ruang fitur bersama untuk menekan diskrepansi distribusi. Berbeda dari pendekatan ini yang umumnya menuntut *backbone* neural dalam (pelatihan adversarial atau penyelarasan momen) sehingga kurang selaras dengan kendala *edge*, kami menempuh jalur komplementer: menyepadankan fitur *by design* melalui SFM tervalidasi-statistik, mendiagnosis pergeseran secara langsung, lalu memulihkan performa dengan kalibrasi berbiaya-rendah pada *backbone* pohon yang ringan. Untuk menempatkan pendekatan ringan kami dalam konteks metode *domain-invariant*, kami membandingkannya terhadap *baseline* bergaya adversarial (DANN) pada tugas transfer CIC$`\leftrightarrow`$UNSW (§[sec:align](#sec:align)).

## Data dan Semantic Feature Mapping

<a id="sec:sfm"></a>

### Dataset

Kami memakai pasangan yang sengaja *berbeda sumber*:

- **CSE-CIC-IDS2018**: trafik *testbed* CIC (2018), diekstraksi dengan CICFlowMeter, 68 fitur bersih. Label multi-kelas (Benign + 14 jenis serangan); untuk tahap ini digabung menjadi biner (attack/normal).

- **UNSW-NB15**: trafik dibangkitkan IXIA PerfectStorm (2015), diekstraksi dengan Argus & Bro/Zeek, 42 fitur, 10 kelas. Berkas partisi: $`175{.}341`$ record (dipakai sebagai data latih) dan $`82{.}332`$ record (data uji).[^1]

Perbedaan alat ekstraksi dan sumber trafik ini bukan kelemahan, melainkan justru prasyarat untuk menguji tiga gap inti secara realistis.

##### Komposisi serangan multi-kelas.

Meski tugas deteksi pada makalah ini biner, kedua dataset tetap menyimpan taksonomi serangan aslinya (label CIC tersimpan di CSV mentah; UNSW menyediakan `attack_cat`). Kami laporkan komposisi per-kategori pada populasi *serangan* di Tabel [tab:attackcomp](#tab:attackcomp) dan Gambar [fig:attackcomp](#fig:attackcomp) agar ketidakseimbangan antar-jenis-serangan terlihat eksplisit. Kedua dataset didominasi segelintir kategori — CIC oleh DDoS ($`46{,}0\%`$) dan DoS ($`23{,}8\%`$), UNSW oleh Generic ($`41{,}7\%`$) dan Exploits ($`24{,}6\%`$) — sementara jenis minoritas (UNSW Analysis, Backdoor, Shellcode) masing-masing $`<1{,}5\%`$. Ketimpangan per-kategori yang tajam inilah alasan anggaran *few-shot* $`1\%`$ yang seragam akan menyisakan terlalu sedikit sampel bagi kategori langka untuk adaptasi multi-kelas yang andal (Bagian [sec:conclusion](#sec:conclusion)).

<div id="tab:attackcomp">

<table>
<caption>Komposisi awal label serangan multi-kelas (hanya alir serangan, cacah nyata dari populasi tersampel). Kategori CIC mengelompokkan label asli 2018 (mis. DoS = Hulk/GoldenEye/Slowloris/SlowHTTPTest); UNSW memakai <code>attack_cat</code>.</caption>
<thead>
<tr>
<th colspan="3" style="text-align: center;">CSE-CIC-IDS2018</th>
<th colspan="3" style="text-align: center;">UNSW-NB15</th>
</tr>
</thead>
<tbody>
<tr>
<td style="text-align: left;"><span>1-3</span>(lr)<span>4-6</span> Kategori</td>
<td style="text-align: right;"><span class="math inline"><em>n</em></span></td>
<td style="text-align: right;">%</td>
<td style="text-align: left;">Kategori</td>
<td style="text-align: right;"><span class="math inline"><em>n</em></span></td>
<td style="text-align: right;">%</td>
</tr>
<tr>
<td style="text-align: left;">DDoS</td>
<td style="text-align: right;"><span class="math inline">126.389</span></td>
<td style="text-align: right;"><span class="math inline">46, 0</span></td>
<td style="text-align: left;">Generic</td>
<td style="text-align: right;"><span class="math inline">18.860</span></td>
<td style="text-align: right;"><span class="math inline">41, 7</span></td>
</tr>
<tr>
<td style="text-align: left;">DoS</td>
<td style="text-align: right;"><span class="math inline">65.426</span></td>
<td style="text-align: right;"><span class="math inline">23, 8</span></td>
<td style="text-align: left;">Exploits</td>
<td style="text-align: right;"><span class="math inline">11.125</span></td>
<td style="text-align: right;"><span class="math inline">24, 6</span></td>
</tr>
<tr>
<td style="text-align: left;">BruteForce</td>
<td style="text-align: right;"><span class="math inline">38.174</span></td>
<td style="text-align: right;"><span class="math inline">13, 9</span></td>
<td style="text-align: left;">Fuzzers</td>
<td style="text-align: right;"><span class="math inline">6.048</span></td>
<td style="text-align: right;"><span class="math inline">13, 4</span></td>
</tr>
<tr>
<td style="text-align: left;">Botnet</td>
<td style="text-align: right;"><span class="math inline">28.618</span></td>
<td style="text-align: right;"><span class="math inline">10, 4</span></td>
<td style="text-align: left;">DoS</td>
<td style="text-align: right;"><span class="math inline">4.086</span></td>
<td style="text-align: right;"><span class="math inline">9, 0</span></td>
</tr>
<tr>
<td style="text-align: left;">Infiltration</td>
<td style="text-align: right;"><span class="math inline">16.047</span></td>
<td style="text-align: right;"><span class="math inline">5, 8</span></td>
<td style="text-align: left;">Recon</td>
<td style="text-align: right;"><span class="math inline">3.494</span></td>
<td style="text-align: right;"><span class="math inline">7, 7</span></td>
</tr>
<tr>
<td style="text-align: left;"></td>
<td style="text-align: right;"></td>
<td style="text-align: right;"></td>
<td style="text-align: left;">Analysis</td>
<td style="text-align: right;"><span class="math inline">677</span></td>
<td style="text-align: right;"><span class="math inline">1, 5</span></td>
</tr>
<tr>
<td style="text-align: left;"></td>
<td style="text-align: right;"></td>
<td style="text-align: right;"></td>
<td style="text-align: left;">Backdoor</td>
<td style="text-align: right;"><span class="math inline">583</span></td>
<td style="text-align: right;"><span class="math inline">1, 3</span></td>
</tr>
<tr>
<td style="text-align: left;"></td>
<td style="text-align: right;"></td>
<td style="text-align: right;"></td>
<td style="text-align: left;">Shellcode</td>
<td style="text-align: right;"><span class="math inline">378</span></td>
<td style="text-align: right;"><span class="math inline">0, 8</span></td>
</tr>
<tr>
<td style="text-align: left;">Total serangan</td>
<td style="text-align: right;"><span class="math inline">274.654</span></td>
<td style="text-align: right;"><span class="math inline">100</span></td>
<td style="text-align: left;">Total serangan</td>
<td style="text-align: right;"><span class="math inline">45.251</span></td>
<td style="text-align: right;"><span class="math inline">100</span></td>
</tr>
</tbody>
</table>

</div>

<figure id="fig:attackcomp" data-latex-placement="h">
<p><a href="figure-tikz-p1/tikz-attack-composition.tex">Diagram TikZ</a></p>
<figcaption>Komposisi serangan multi-kelas awal per dataset. Keduanya didominasi segelintir kategori bervolume tinggi, dengan ekor panjang jenis serangan minoritas — ketimpangan per-kategori yang relevan bagi adaptasi <em>few-shot</em> multi-kelas.</figcaption>
</figure>

### Penyusunan dan Validasi Pemetaan

<a id="sec:sfmmap"></a>

SFM memetakan fitur berfungsi-sama antar-dataset meski bernama kolom berbeda (mis. `Flow Duration`$`\leftrightarrow`$`dur`). Karena alat ekstraksi berbeda (CICFlowMeter vs Argus/Bro), setiap pasangan kandidat *tidak* diterima berdasarkan kemiripan nama, melainkan *divalidasi* secara berjenjang: (L1) kesamaan *definisi semantik* dari dokumentasi resmi kedua alat; (L2) *kompatibilitas satuan* yang dapat dikonversi deterministik (byte vs bit, $`\mu`$s vs ms, paket/s vs byte/s); (L3) *sanity distribusional* — setelah fitur CIC dikembalikan ke skala asli ($`x_{\text{orig}} = x_{\text{scaled}}\cdot\sigma + \mu`$), kami bandingkan statistik ringkas (median, p99, maksimum) untuk menilai kesetaraan *orde skala*; dan (L4) *konsistensi perilaku* antar-fitur (mis. $`\mathtt{sload}\approx\mathtt{sbytes}/\mathtt{dur}`$). Pada L3, pasangan dinyatakan *selaras* bila rasio median dan p99 seorde, *scale-mismatch* bila berbeda $`1`$–$`3`$ orde (perlu konversi satuan), dan *beda-fitur* bila $`>3`$ orde. Ambang orde-magnitudo ini adalah *heuristik penyaring* (hanya melayani L3), bukan kriteria universal; keputusan akhir tetap bersandar pada penalaran domain.

Tabel [tab:sfm](#tab:sfm) merangkum hasil pemetaan. Sembilan pasangan lolos sebagai irisan kuat (Model A), dua pasangan IAT dipertahankan sebagai tambahan opsional (Model B), dan dua pasangan “TCP window” *dibuang* karena terbukti tidak sepadan meski bernama mirip.

<div class="table*">

<a id="tab:sfm"></a>

| Fitur CIC | Fitur UNSW | Makna | Median CIC | Median UNSW | Catatan kesepadanan |
|:---|:---|:---|---:|---:|:---|
| `Flow Duration` | `dur` | Durasi alir | $`20761`$ | $`0{,}0016`$ | Model A; beda satuan ($`\mu`$s vs detik) |
| `Tot Fwd Pkts` | `spkts` | Paket maju | $`2`$ | $`2`$ | Model A; selaras |
| `Tot Bwd Pkts` | `dpkts` | Paket balik | $`1`$ | $`2`$ | Model A; orde sama |
| `TotLen Fwd Pkts` | `sbytes` | Byte maju | $`43`$ | $`430`$ | Model A; orde sebanding |
| `TotLen Bwd Pkts` | `dbytes` | Byte balik | $`101`$ | $`164`$ | Model A; selaras |
| `Fwd Pkt Len Mean` | `smean` | Rerata paket maju | $`36`$ | $`73`$ | Model A; selaras |
| `Bwd Pkt Len Mean` | `dmean` | Rerata paket balik | $`66`$ | $`44`$ | Model A; selaras |
| `Flow Byts/s` | `sload` | Laju byte sumber | $`787{,}5`$ | $`8{,}80{\times}10^{5}`$ | Model A; beda satuan (byte/s vs bit/s)$`^\dagger`$ |
| `Bwd Pkts/s` | `dload` | Laju paket tujuan | $`3{,}70`$ | $`1447`$ | Model A; beda skala (paket/detik)$`^\dagger`$ |
| `Fwd IAT Mean` | `sinpkt` | Antar-paket maju | $`3544`$ | $`0{,}28`$ | Model B; beda satuan ($`\mu`$s vs ms) |
| `Bwd IAT Mean` | `dinpkt` | Antar-paket balik | $`0`$ | $`0{,}006`$ | Model B; opsional |
| `Init Fwd Win Byts` | `swin` | TCP window (maju) | $`953`$ | $`0`$ | *Dibuang*: UNSW biner $`\{0,255\}`$ vs CIC kontinu |
| `Init Bwd Win Byts` | `dwin` | TCP window (balik) | $`-1`$ | $`0`$ | *Dibuang*: UNSW biner $`\{0,255\}`$ vs CIC kontinu |

$`^\dagger`$Fitur laju ditangani terpisah sesuai definisi masing-masing. `sload`: UNSW (Argus) dilaporkan *bit/detik* sedangkan CIC `Flow Byts/s` *byte/detik* — disepadankan via faktor $`8`$. `dload`: dipetakan ke CIC `Bwd Pkts/s` yang berdimensi *paket/detik*; penyelarasan lintas-*extractor* untuk fitur ini dilakukan dengan *menghitung ulang* laju dari jumlah paket ($`\mathtt{dpkts}/\text{durasi}`$), bukan konversi bit$`\rightarrow`$byte. Koreksi satuan ini diterapkan eksplisit pada validasi trafik nyata (§[sec:rt-shift](#sec:rt-shift)). Median UNSW dihitung pada berkas latih $`175{.}341`$ record; median CIC pada nilai yang telah dikembalikan ke skala asli.

</div>

##### Temuan kunci: TCP window mismatch.

Pemeriksaan nilai unik menunjukkan `swin`/`dwin` pada UNSW bersifat praktis biner ($`\{0, 255\}`$), sedangkan `Init Fwd/Bwd Win Byts` pada CIC kontinu ($`0`$–$`65535`$). Meski deskripsi resmi menyebut keduanya “TCP window”, datanya tidak sepadan. Kami *membuang* pasangan ini dan melaporkannya sebagai studi kasus *feature-extractor mismatch* (gap \#2). Kasus ini menegaskan pentingnya validasi statistik: tanpa pemeriksaan distribusi, pasangan bernama-mirip ini akan lolos dan menyuntikkan derau lintas-jaringan.

### Himpunan Fitur Final dan Pra-pemrosesan

Kami memakai StandardScaler (z-score) *per dataset terpisah* sehingga perbedaan satuan/skala ternormalisasi tanpa mengarang konversi. Fitur final (**Model A**, 9 fitur irisan kuat): `dur, spkts, dpkts, sbytes, dbytes, smean, dmean, sload, dload`. **Model B** menambahkan `sinpkt, dinpkt` (Fwd/Bwd IAT). Model A dipilih sebagai basis karena setara Model B namun lebih ringkas.

##### Normalisasi lintas-domain (statistik target, tanpa label).

Pada evaluasi lintas-jaringan, fitur domain target dinormalisasi memakai statistiknya sendiri, $`z_T = (x_T - \mu_T)/\sigma_T`$, dengan $`\mu_T,\sigma_T`$ di-*fit* pada *train* target — bukan statistik sumber $`(\mu_S,\sigma_S)`$. Ini adalah *unsupervised target normalization*: memakai distribusi *marginal* target tanpa satu pun *label* target. Konsekuensinya, protokol kami bukan *zero-shot* dalam arti paling ketat (yang akan memakai $`\mu_S,\sigma_S`$ pada trafik target), melainkan adaptasi tak-berlabel. Penting dicatat: normalisasi ini *tidak* menutup celah lintas-jaringan — baseline single-source tetap runtuh (MCC $`\approx -0{,}07`$) — sehingga justru menegaskan bahwa penyelarasan skala semata tidak memadai dan pergeseran bersifat distribusional, bukan sekadar perbedaan satuan. (Pada *deployment* trafik nyata, hanya tersedia satu penskala sumber; audit satuan lintas-ekstraktor untuk kondisi itu dibahas di §[sec:rt-shift](#sec:rt-shift).)

##### Tanpa kebocoran data pada penskalaan.

Untuk mencegah kontaminasi latih–uji, statistik penskala (rata-rata $`\mu`$ dan simpangan baku $`\sigma`$ per-fitur) diestimasi *hanya pada data latih*, lalu *diterapkan* (hanya *transform*) ke data uji tertahan dan ke trafik AWS; artinya kami memanggil `fit` pada data latih dan `transform` pada data evaluasi — tidak pernah `fit_transform` pada gabungan. Pada skenario *few-shot*, saat sebagian kecil label target ditambahkan ke data latih, $`\mu,\sigma`$ diestimasi ulang hanya pada data latih yang telah diperbesar itu, dan data uji target yang tetap tidak pernah disentuh. Analisis Wasserstein pun mem-*fit* ruang-$`z`$-nya hanya pada data *latih* target. Dengan demikian tidak ada informasi waktu-uji yang memengaruhi penskalaan maupun pemilihan model.

### Pilihan Model Tunggal XGBoost: Perspektif *Edge* dan *Green AI*

<a id="sec:edge"></a>

Kami sengaja mempertahankan **model tunggal XGBoost** alih-alih *ensemble* berat atau *deep learning* kompleks. Pilihan ini menjaga *comparability* dengan penelitian sebelumnya, mengisolasi variabel kontribusi (SFM dan adaptasi lintas-jaringan, bukan kapasitas model), dan selaras dengan kebutuhan **penyebaran *edge*** serta prinsip ***Green AI***. Pada perangkat *edge* nyata (*smart router*, *IoT gateway*, sensor *inline*), *ensemble* multi-algoritma atau jaringan dalam kurang realistis karena konsumsi memori/CPU/energi tinggi dan latensi yang dapat melampaui laju kedatangan *flow*. XGBoost tunggal $`9`$ fitur menghasilkan model ringan dengan inferensi bertingkat-pohon yang cepat, sesuai untuk sumber daya terbatas.

<div id="tab:efficiency">

| Metrik | Nilai |
|:---|:--:|
| Ukuran model biner (Model A, 9 fitur, 200 pohon) | $`2{,}9`$ MB |
| Rata-rata latensi inferensi per *flow* (batch$`=1`$) | $`\approx 439\ \mu`$s |
| *Throughput* inferensi (1 vCPU, inkremental) | $`\approx 2\,276`$ *flow*/detik |

Profil efisiensi Model A (9 fitur), diukur nyata pada satu inti CPU (*single-thread*, meniru *edge* 1 vCPU).

</div>

Angka pada Tabel [tab:efficiency](#tab:efficiency) berasal dari pengukuran nyata (XGBoost *single-thread*, batch$`=1`$; median $`434\ \mu`$s, std $`23\ \mu`$s atas $`\sim`$<!-- -->2000 *flow*). Model $`2{,}9`$ MB (200 pohon, kedalaman 8) ringkas untuk *edge*, dan laju $`>2\,000`$ *flow*/detik per inti memadai untuk banyak titik pemantauan. Kami melaporkan angka apa adanya: latensi berorde ratusan mikrodetik (bukan puluhan), dan menghindari *throughput* *batch* yang menyesatkan akibat optimasi vektorisasi.

##### Konteks penyebaran dan skalabilitas.

Angka $`\approx 2\,276`$ *flow*/detik pada *satu* inti sengaja ditujukan untuk skenario *edge*/*branch* — *smart router*, *IoT gateway*, atau *CPE* perbatasan — yang menangani agregat *flow* sedang, bukan *core network* berkecepatan tinggi. Untuk trafik *line-rate* (mis. $`10`$ Gbps yang dapat mencapai puluhan ribu *flow*/detik), inferensi XGBoost bersifat *embarrassingly parallel* pada tingkat *flow*: tiap *flow* dinilai independen, sehingga pemrosesan *multi-thread* pada CPU $`8`$–$`16`$ inti diperkirakan mengeskalasi *throughput* secara hampir linier. Ekstrapolasi linier sederhana memberikan sekitar $`18\,000`$–$`35\,000`$ *flow*/detik untuk $`8`$–$`16`$ inti; estimasi penskalaan ini *tidak diukur langsung* (*not directly benchmarked*) dan disajikan sebagai perkiraan, bukan hasil terukur. Dengan demikian angka satu-inti adalah *batas-bawah* konservatif per-inti, bukan plafon sistem.

## Baseline Lintas-Dataset: Celah Generalisasi

<a id="sec:baseline"></a>

Kami melatih XGBoost (`max_depth`=8, `lr`=0,1, `n_estimators`=200, `subsample`/`colsample`=0,8) dan mengevaluasi empat skenario menggunakan *scikit-learn* \[83\] dengan pembagian latih/uji berstrata \[84\]. Metrik utama adalah *Matthews Correlation Coefficient* (MCC) \[80, 81\], yang lebih informatif dan tahan terhadap *class imbalance* dibanding akurasi.

Verifikasi label dilakukan: pada CIC `Benign`$`=0`$; konversi biner menghasilkan tepat $`1{.}348{.}453`$ normal dan $`274{.}808`$ attack, sehingga MCC negatif lintas-jaringan adalah fenomena nyata, bukan artefak label.

##### Penanganan ketidakseimbangan kelas.

Data NIDS bersifat tak-seimbang secara inheren, dan rasionya berbeda antar-dataset (CIC $`\approx 83\%`$ benign; UNSW $`\approx 55\%`$ benign; AWS-*test* $`\approx 99\%`$ serangan). Kami menanganinya di tiga tingkat, bukan mengandalkan satu mekanisme. *Pertama, di tingkat metrik*: kami memakai *Matthews Correlation Coefficient* (MCC) sebagai metrik utama karena MCC memakai keempat sel matriks kebingungan dan memberi skor tinggi hanya bila kedua kelas diprediksi baik — tahan terhadap imbalans, tak seperti akurasi/F1 yang dapat tampak tinggi secara menyesatkan \[81\]. *Kedua, di tingkat pelatihan*: pengklasifikasi XGBoost menyetel `scale_pos_weight` $`= n_{\text{neg}}/n_{\text{pos}}`$ sehingga fungsi galat menimbang ulang kelas minoritas secara proporsional (diaktifkan hanya bila kedua kelas hadir, untuk menghindari bobot tak-terdefinisi). *Ketiga, di tingkat protokol sampling*: kalibrasi *few-shot* mengambil sampel secara *stratified per kelas* dengan jaminan minimal satu sampel per kelas (Algoritma [alg:fewshot](#alg:fewshot)), sehingga kelas langka tidak terhapus oleh anggaran label yang kecil. Kami *tidak* memakai oversampling sintetik (mis. SMOTE) agar distribusi fitur yang diukur (Wasserstein, §[sec:wass](#sec:wass)) tetap mencerminkan trafik asli, bukan artefak sampel buatan.

<div id="tab:baseline">

| Skenario                     |        Model A        |        Model B        |
|:-----------------------------|:---------------------:|:---------------------:|
| Same-CIC (latih & uji CIC)   |      $`0{,}913`$      |      $`0{,}914`$      |
| Same-UNSW (latih & uji UNSW) |      $`0{,}745`$      |      $`0{,}743`$      |
| CIC$`\rightarrow`$UNSW       |     $`-0{,}072`$      |      $`0{,}004`$      |
| UNSW$`\rightarrow`$CIC       |     $`-0{,}061`$      |     $`-0{,}046`$      |
| *Generalization gap*         | $`0{,}81`$–$`0{,}99`$ | $`0{,}79`$–$`0{,}91`$ |

Baseline lintas-dataset (MCC). Performa in-domain tinggi namun lintas-jaringan runtuh. Nilai *cross-network* Model A stabil lintas $`5`$ *seed*: CIC$`\rightarrow`$UNSW $`-0{,}074`$ (CI$`95\%`$ $`[-0{,}18,0{,}04]`$), UNSW$`\rightarrow`$CIC $`-0{,}094`$ (CI$`95\%`$ $`[-0{,}13,-0{,}06]`$) — keduanya tak dapat dibedakan dari nol (lihat §[sec:da](#sec:da)).

</div>

<figure id="fig:gap" data-latex-placement="h">
<img src="figure-q1/fig1_generalization_gap.png" style="width:72.0%" />
<figcaption>Deteksi in-domain vs lintas-dataset. Model yang unggul di dalam-jaringan jatuh ke MCC <span class="math inline"> ≈ 0</span> lintas-jaringan.</figcaption>
</figure>

Tabel [tab:baseline](#tab:baseline) dan Gambar [fig:gap](#fig:gap) menunjukkan bahwa MCC $`\approx 0`$ (setara tebakan acak) hingga negatif lintas-jaringan. Ini bukti empiris gap \#1.

## Diagnosis: Celah Didominasi *Distribution Shift*

<a id="sec:align"></a>

##### Motivasi konseptual: batas adaptasi domain Ben-David.

Sebelum bukti empiris, kami merujuk kerangka teoretis — *sebagai motivasi konseptual, bukan sebagai dekomposisi empiris* — yang membantu menjelaskan *mengapa* kalibrasi minimal dapat memulihkan performa. Menurut teori batas generalisasi adaptasi domain \[39\], galat pada domain target $`R_T(h)`$ dibatasi oleh:
``` math
\begin{equation}
\label{eq:bendavid}
R_T(h) \;\le\; R_S(h) \;+\; \tfrac{1}{2}\, d_{\mathcal{H}\Delta\mathcal{H}}(\mathcal{D}_S, \mathcal{D}_T) \;+\; \lambda^\ast,
\end{equation}
```
dengan $`R_S(h)`$ galat pada domain sumber, $`d_{\mathcal{H}\Delta\mathcal{H}}`$ *diskrepansi* distribusi sumber–target yang didefinisikan pada ruang hipotesis $`\mathcal{H}`$, dan $`\lambda^\ast`$ galat gabungan-ideal (*error* pengklasifikasi terbaik yang berlaku di kedua domain). Kami memakai kerangka ini hanya untuk memaknai peran tiap komponen metode secara *kualitatif*, dengan tiga pembatasan yang kami tegaskan demi kehati-hatian: (i) **SFM membangun representasi input yang sepadan secara semantik antar-domain** — dengan menyamakan definisi/satuan fitur antar-alat ekstraksi, SFM membuat perbandingan distribusi antar-domain menjadi *bermakna* dan memungkinkan eksperimen adaptasi yang terkontrol; kami *tidak* mengklaim SFM dengan sendirinya menyelaraskan ruang hipotesis $`\mathcal{H}`$ atau langsung memperkecil $`d_{\mathcal{H}\Delta\mathcal{H}}`$; (ii) diskrepansi distribusi input kami ukur *sebagai proksi* via jarak Wasserstein $`W_1`$ (§[sec:wass](#sec:wass)) dan *domain-classifier* (§[sec:rt-shift](#sec:rt-shift)) — $`W_1`$ **bukanlah** $`d_{\mathcal{H}\Delta\mathcal{H}}`$ (yang terakhir didefinisikan pada ruang hipotesis dan bergantung pengklasifikasi), melainkan ukuran jarak distribusi yang dapat dihitung dan mengindikasikan besarnya *covariate shift*; (iii) few-shot $`1\%`$ dan mixup dapat dipahami sebagai menyediakan informasi tentang pengklasifikasi ideal target (terkait $`\lambda^\ast`$) dan menggeser distribusi latih mendekati target, sehingga *secara konseptual* konsisten dengan menurunkan suku-suku kanan Persamaan <a href="#eq:bendavid" data-reference-type="eqref" data-reference="eq:bendavid">[eq:bendavid]</a>. Kami menekankan bahwa pemulihan MCC yang kami amati (Bab [sec:da](#sec:da)) adalah bukti *empiris* dari eksperimen terkontrol; kerangka Ben-David dipakai untuk memotivasinya, *bukan* sebagai pengukuran langsung atas suku-suku bound.

Kami membandingkan tiga strategi (Tabel [tab:align](#tab:align), Gambar [fig:align](#fig:align)): *baseline* single-source, *CORAL* (*unsupervised domain adaptation*, penyelarasan kovarians source$`\rightarrow`$ target), dan *joint training* (gabungan CIC+UNSW, uji test masing-masing).

<div id="tab:align">

<table>
<caption>Strategi penyelarasan lintas-jaringan (MCC pada target; rata-rata <span class="math inline">±</span> selang kepercayaan <span class="math inline">95%</span> atas <span class="math inline">5</span> <em>seed</em>). Baseline dan CORAL berkisar di sekitar nol dengan CI yang <em>melintasi</em> nol — keduanya gagal andal; <em>joint</em> sangat stabil (CI sempit).</caption>
<thead>
<tr>
<th style="text-align: left;">Strategi</th>
<th style="text-align: center;">CIC<span class="math inline">→</span>UNSW</th>
<th style="text-align: center;">UNSW<span class="math inline">→</span>CIC</th>
</tr>
</thead>
<tbody>
<tr>
<td style="text-align: left;">Baseline single-source</td>
<td style="text-align: center;"><span class="math inline">−0, 074</span> <span class="math inline">[−0, 18, 0, 04]</span></td>
<td style="text-align: center;"><span class="math inline">−0, 094</span> <span class="math inline">[−0, 13,  − 0, 06]</span></td>
</tr>
<tr>
<td style="text-align: left;">CORAL (unsup. DA)</td>
<td style="text-align: center;"><span class="math inline">−0, 118</span> <span class="math inline">[−0, 30, 0, 06]</span></td>
<td style="text-align: center;"><span class="math inline">−0, 032</span> <span class="math inline">[−0, 23, 0, 16]</span></td>
</tr>
<tr>
<td style="text-align: left;">Joint training (uji test)</td>
<td colspan="2" style="text-align: center;">UNSW <span class="math inline">0, 730</span> <span class="math inline">[0, 73, 0, 73]</span> CIC <span class="math inline">0, 913</span> <span class="math inline">[0, 91, 0, 91]</span></td>
</tr>
</tbody>
</table>

</div>

<figure id="fig:align" data-latex-placement="h">
<img src="figure-q1/fig3_alignment.png" style="width:72.0%" />
<figcaption>Strategi penyelarasan. Joint training mencapai <span class="math inline">≈</span> in-domain pada kedua jaringan; CORAL membantu asimetris.</figcaption>
</figure>

Temuan terpenting: *joint training* mencapai MCC $`0{,}912`$ (CIC) dan $`0{,}732`$ (UNSW) *serentak*, hampir setara in-domain. Ini menunjukkan **SFM valid** — 9 fitur irisan cukup ekspresif merepresentasikan kedua jaringan. Dengan kata lain, hasil ini menunjukkan bahwa *ketidakcukupan informasi diskriminatif pada fitur irisan bukan satu-satunya penjelasan utama* atas kegagalan *single-source*: himpunan fitur yang sama memisahkan attack/benign di *kedua* jaringan ketika model melihat keduanya saat latih, meski variabilitas spesifik-domain (mis. selisih UNSW $`0{,}732`$ vs CIC $`0{,}912`$) masih tersisa. Kontributor utama yang tersisa adalah *distribution shift* pada distribusi fitur — model single-source tak pernah melihat distribusi target — dan pergeseran ini kami *ukur secara langsung*: jarak Wasserstein antar-domain (§[sec:wass](#sec:wass)) dan *domain-classifier* yang memisahkan asal *flow* dengan akurasi $`\approx 0{,}99`$ (§[sec:rt-shift](#sec:rt-shift)). CORAL *tidak* memberi pemulihan yang andal: rata-rata $`5`$ *seed* tetap negatif pada kedua arah ($`-0{,}118`$ dan $`-0{,}032`$) dengan selang kepercayaan yang lebar dan *melintasi nol* (Tabel [tab:align](#tab:align)) — artinya efeknya tak dapat dibedakan dari nol dan sangat bergantung *seed*. Penyelarasan kovarians orde-2 global karenanya belum memadai untuk pergeseran distribusi NIDS yang non-linier dan tak-seimbang; kontras dengan *few-shot* (§[sec:da](#sec:da)) yang stabil lintas-*seed* (CI sempit).

##### Cakupan klaim kausal.

Kami menyatakan klaim ini secara tepat terhadap bukti yang telah dihasilkan, tanpa melebih-lebihkan. Klaim *distribution shift sebagai kontributor utama* berdiri di atas tiga bukti yang saling melengkapi, seluruhnya sudah ada dalam makalah ini: (i) *joint training* menunjukkan bahwa fitur irisan mengandung informasi diskriminatif yang *memadai* untuk kedua domain, sehingga ketidakcukupan fitur bukan satu-satunya penjelasan atas kegagalan *single-source* (Tabel [tab:align](#tab:align)); (ii) *feature-extractor mismatch* telah dinetralkan *by design* oleh SFM — definisi/satuan fitur disamakan lintas-alat, dan sisa ketidaksepadanan (TCP-window `swin`/`dwin`) *dibuang serta dilaporkan* sebagai temuan (§[sec:sfm](#sec:sfm)); dan (iii) di atas dasar itu, jarak Wasserstein (§[sec:wass](#sec:wass)) dan *domain-classifier* $`\approx 0{,}99`$ (§[sec:rt-shift](#sec:rt-shift)) mengukur langsung *covariate shift* (pergeseran $`P(X)`$) yang besar. Perbedaan taksonomi/label serangan antar-jaringan ($`P(Y)`$ dan $`P(X\mid Y)`$ per-kategori) pun tidak kami abaikan: gejalanya kami tampilkan langsung pada eksperimen multi-kelas (§[sec:multiclass](#sec:multiclass)), yang menunjukkan pergeseran per-kategori yang sama turut membatasi transfer multi-kelas lintas-jaringan. XGBoost sengaja dikunci sebagai *backbone* ringan lagi reprodusibel agar setiap efek terukur dapat diatribusikan pada metodologi, bukan kapasitas model (§[sec:intro](#sec:intro)).

##### Mengapa CORAL gagal, sedangkan few-shot dan mixup berhasil.

Perbedaan hasil ini bukan kebetulan, melainkan konsekuensi cara tiap metode memodifikasi distribusi. *CORAL* menyelaraskan statistik momen orde-2 (matriks kovarians) secara *linier dan global* di seluruh ruang fitur. Pada data tabular NIDS yang *sangat tak-seimbang* dan berbatas-keputusan *non-linier*, penyelarasan kovarians global memperlakukan seluruh massa data secara seragam — didominasi kelas jinak mayoritas — sehingga *diduga* menggeser batas keputusan di sekitar kluster serangan minoritas. *Penjelasan yang masuk akal* (belum diukur langsung sebagai geometri batas keputusan) adalah bahwa efek inilah yang membuat CORAL gagal memperbaiki arah CIC$`\rightarrow`$UNSW (rata-rata $`5`$ *seed* $`-0{,}118`$, CI melintasi nol). Sebaliknya, *few-shot* $`1\%`$ menyediakan *informasi terbimbing* (*supervised anchor points*) berupa sedikit label target yang *dapat menyesuaikan* batas keputusan terhadap contoh domain target — secara konseptual selaras dengan peran $`\lambda^\ast`$ pada Persamaan <a href="#eq:bendavid" data-reference-type="eqref" data-reference="eq:bendavid">[eq:bendavid]</a>. Sementara *mixup* menginterpolasi struktur *manifold* secara *lokal* antar-*flow* kedua dataset, menggeser distribusi latih mendekati target *tanpa* memaksakan asumsi linieritas kovarians global. Singkatnya, *diduga* CORAL memaksakan koreksi statistik-global yang salah-sasaran pada data non-linier tak-seimbang, sedangkan few-shot/mixup mengoreksi secara *lokal* dengan menghormati struktur kelas-minoritas — krusial pada NIDS. Perlu ditegaskan, penjelasan mekanistik ini *interpretatif*: kami belum mengukur langsung pergeseran batas keputusan maupun kovarians per-kelas sebelum/sesudah kalibrasi, sehingga disajikan sebagai hipotesis yang konsisten dengan bukti, bukan mekanisme terbukti.

## Solusi Berbiaya-Rendah: Kalibrasi Minimal dan *Mixup*

<a id="sec:da"></a>

Karena celah bersifat *distribution shift*, kami menguji *few-shot target adaptation*: melatih pada source ditambah fraksi kecil label target ($`0/1/5/10\%`$; fraksi diambil dari *train* target, uji di *test* target tanpa kebocoran). Sebagai pembanding yang hanya memakai label *train* target, kami menguji *cross-dataset mixup* (interpolasi Beta antar-*flow* kedua dataset).

##### Definisi “few-shot” dalam makalah ini.

Kami memakai istilah *few-shot* dalam pengertian *fraksi-persen* (*percentage-shot*): sebuah pecahan $`k\%`$ (mis. $`1\%`$) dari data *train* domain target ditambahkan ke data sumber. Ini *berbeda* dari formulasi $`k`$-*shot* klasik pada *meta-learning* yang menetapkan tepat $`k`$ sampel *per kelas* (mis. $`5`$-shot). Pilihan berbasis-fraksi ini disengaja karena dua alasan: (i) selaras dengan pertanyaan penyebaran “berapa *proporsi* trafik target berlabel yang dibutuhkan?”, dan (ii) menghormati ketidakseimbangan kelas alami NIDS — menetapkan $`k`$ seragam per kelas justru akan mengoversampel kelas langka dan menyembunyikan biaya pelabelan sebenarnya. Untuk keterbandingan, kami laporkan pula ukuran absolutnya: $`1\%`$ setara $`1{.}753`$ *flow* UNSW atau $`11{.}362`$ *flow* CIC (§di bawah). Prosedur pengambilan sampel bersifat *stratified per kelas* dan *deterministik* (Algoritma [alg:fewshot](#alg:fewshot)): proporsi kelas dipertahankan dan setiap kelas dijamin terwakili minimal satu sampel, sehingga anggaran kecil tidak menghapus kelas minoritas.

<div class="algorithm">

<a id="alg:fewshot"></a>

<div class="algorithmic">

Masukan: sumber berlabel $`\mathcal{S}`$; target $`\mathcal{T}`$ (9 fitur SFM); fraksi $`k`$; *seed* $`r`$

**Split berlapis:** $`\mathcal{T} \to (\mathcal{T}_{\text{train}},
\mathcal{T}_{\text{test}})`$ dengan stratifikasi kelas, *seed* $`r`$; $`\mathcal{T}_{\text{test}}`$ *dibekukan* (tak pernah dilatih)

$`\mathcal{A} \gets \emptyset`$

? kolam sampel few-shot

Untuk tiap kelas $`c \in \{`$benign, attack$`\}`$

$`G_c \gets \{x \in \mathcal{T}_{\text{train}} : y(x)=c\}`$

$`n_c \gets \max\!\bigl(1,\ \mathrm{round}(|G_c|\cdot k)\bigr)`$

ambil $`n_c`$ sampel dari $`G_c`$ tanpa pengembalian (RNG ber-*seed* $`r`$); tambahkan ke $`\mathcal{A}`$

Akhir perulangan.

**Fit penskala** $`(\mu,\sigma)`$ pada $`\mathcal{S}\cup\mathcal{A}`$ saja

? tanpa menyentuh $`\mathcal{T}_{\text{test}}`$

latih XGBoost pada $`\mathcal{S}\cup\mathcal{A}`$ (ter-*z-score*)

Kembalikan evaluasi pada $`\mathcal{T}_{\text{test}}`$ (MCC)

</div>

</div>

##### *Mixup* lintas-dataset pada fitur tabular NIDS.

Karena *mixup* awalnya diusulkan untuk citra, kami nyatakan secara tepat penerapannya pada *flow* tabular kami. Kesembilan fitur SFM seluruhnya bersifat *kontinu dan ter-z-score* (tidak ada fitur kategorikal yang di-*mix*), sehingga kombinasi konveks tetap berada di ruang fitur yang valid. Diberikan sebuah *flow* sumber $`(x_S, y_S)`$ dan sebuah *flow* target $`(x_T, y_T)`$, masing-masing satu dari tiap dataset, serta koefisien pencampuran $`\lambda \sim \mathrm{Beta}(\alpha,\alpha)`$ (kami pakai $`\alpha=0{,}2`$ sehingga massa terkonsentrasi di dekat $`0`$ dan $`1`$, menghasilkan interpolasi ringan), kami sintesiskan
``` math
\begin{equation}
\tilde{x} = \lambda\, x_S + (1-\lambda)\, x_T,
\qquad
\tilde{y} = \lambda\, y_S + (1-\lambda)\, y_T,
\label{eq:mixup}
\end{equation}
```
diterapkan pada kesembilan fitur ter-standardisasi; label lunak $`\tilde{y}\in[0,1]`$ dipakai langsung sebagai target probabilitas XGBoost. Yang krusial, kedua *induk* diambil dari *dataset berbeda* (satu sumber, satu target), sehingga tiap *flow* sintetik adalah interpolasi *melintasi celah domain* — inilah yang menggeser distribusi latih mendekati target. Metode ini tergolong *supervised cross-dataset mixup*: label induk-target $`y_T`$ (diambil dari *train* target, bukan *test*) dipakai untuk membentuk label lunak $`\tilde{y}`$. Dengan demikian mixup memerlukan label *train* target sebagaimana *few-shot*, sehingga keduanya sebanding secara adil; yang dihindari adalah kebocoran ke *test* target. Varian sepenuhnya bebas-label — memakai *pseudo-label* $`\hat{y}_T = f_S(x_T)`$ dari model sumber alih-alih $`y_T`$ — beserta analisis sensitivitas terhadap galat pseudo-label kami tinggalkan sebagai arah lanjutan. Algoritma [alg:mixup](#alg:mixup) merangkum prosedurnya.

<div class="algorithm">

<a id="alg:mixup"></a>

<div class="algorithmic">

Masukan: himpunan sumber $`\mathcal{S}`$, target $`\mathcal{T}`$ (9 fitur ter-z-score), bentuk $`\alpha`$, jumlah $`M`$

$`\mathcal{M} \gets \emptyset`$

Untuk $`i = 1`$ hingga $`M`$

ambil $`(x_S,y_S)\sim\mathcal{S}`$, $`(x_T,y_T)\sim\mathcal{T}`$

ambil $`\lambda \sim \mathrm{Beta}(\alpha,\alpha)`$

$`\tilde{x} \gets \lambda x_S + (1-\lambda) x_T`$; $`\tilde{y} \gets \lambda y_S + (1-\lambda) y_T`$

$`\mathcal{M} \gets \mathcal{M} \cup \{(\tilde{x},\tilde{y})\}`$

Akhir perulangan.

Kembalikan latih XGBoost pada $`\mathcal{S}\cup\mathcal{M}`$

</div>

</div>

<div id="tab:fewshot">

| Fraksi label target | CIC$`\rightarrow`$UNSW | UNSW$`\rightarrow`$CIC |
|:---|:--:|:--:|
| $`0\%`$ (baseline) | $`-0{,}074`$ $`[-0{,}18,0{,}04]`$ | $`-0{,}094`$ $`[-0{,}13,-0{,}06]`$ |
| $`1\%`$ | $`0{,}659`$ $`[0{,}64,0{,}68]`$ | $`0{,}900`$ $`[0{,}90,0{,}90]`$ |
| $`5\%`$ | $`0{,}689`$ $`[0{,}67,0{,}71]`$ | $`0{,}909`$ $`[0{,}91,0{,}91]`$ |
| $`10\%`$ | $`0{,}691`$ $`[0{,}67,0{,}71]`$ | $`0{,}911`$ $`[0{,}91,0{,}91]`$ |
| Mixup (label *train* target, *seed* $`42`$) | $`0{,}680`$ | $`0{,}798`$ |

Few-shot target adaptation (MCC lintas-jaringan; rata-rata $`\pm`$ CI $`95\%`$ atas $`5`$ *seed*). Pemulihan sangat stabil: CI sempit, terutama UNSW$`\rightarrow`$CIC. *Mixup* dilaporkan pada *seed* tunggal ($`42`$).

</div>

<figure id="fig:fewshot" data-latex-placement="h">
<img src="figure-q1/fig2_fewshot_curve.png" style="width:72.0%" />
<figcaption>Kurva few-shot. Hanya <span class="math inline">1%</span> label target memulihkan MCC dari negatif ke <span class="math inline">0, 65</span>–<span class="math inline">0, 90</span>; kurva mendatar setelahnya.</figcaption>
</figure>

Tabel [tab:fewshot](#tab:fewshot) dan Gambar [fig:fewshot](#fig:fewshot) menunjukkan lompatan dramatis: hanya $`1\%`$ label target ($`1{.}753`$ *flow* UNSW atau $`11{.}362`$ *flow* CIC) membalik MCC dari negatif menjadi $`0{,}659`$ (CIC$`\rightarrow`$UNSW) dan $`0{,}900`$ (UNSW$`\rightarrow`$CIC, mendekati in-domain $`0{,}913`$), rata-rata atas $`5`$ *seed* dengan CI sempit (Tabel [tab:fewshot](#tab:fewshot)). Setelah $`1\%`$ kurva mendatar, sehingga *kalibrasi minimal sudah cukup*. *Mixup* (memakai label *train* target, tanpa kalibrasi berlabel pada *test* target) pun mencapai $`0{,}680`$ dan $`0{,}798`$. Pesan praktis: berkat SFM, NIDS lintas-jaringan dapat dibuat berfungsi dengan *sedikit* label dari jaringan baru.

### Verifikasi Kuantitatif Pergeseran Distribusi (Jarak Wasserstein)

<a id="sec:wass"></a>

Kenaikan MCC pada Tabel [tab:fewshot](#tab:fewshot) menunjukkan pemulihan performa, namun belum membuktikan secara langsung bahwa kalibrasi *menggeser distribusi fitur* mendekati jaringan target. Mengikuti standar yang ditetapkan Layeghy *et al.* \[21\], kami mengukur jarak statistik secara kuantitatif dengan *jarak Wasserstein orde-1* ($`W_1`$, *Earth Mover’s Distance*) \[82\] pada ke-9 fitur SFM, sebelum dan sesudah kalibrasi domain. Untuk tiap fitur, $`W_1`$ dihitung antara distribusi himpunan-latih (pada tiga kondisi: *baseline* tanpa kalibrasi, *few-shot* $`1\%`$, dan *mixup*) terhadap distribusi *test* target yang tetap. Perhitungan dilakukan di ruang *z-score* yang di-*fit* pada *train* target (`scipy.stats.wasserstein_distance`, *seed* $`42`$). Sebagai *batas-bawah* acuan, kami sertakan $`W_1`$ intra-target (*train* vs *test* target yang sama), yaitu jarak minimum yang dapat dicapai.

<div id="tab:wass">

| Kondisi | CIC$`\rightarrow`$UNSW | UNSW$`\rightarrow`$CIC |
|:---|:--:|:--:|
| *Baseline* (tanpa kalibrasi) | $`208{.}757`$ | $`3{,}339`$ |
| Few-shot $`1\%`$ | $`208{.}436`$ ($`-0{,}2\%`$) | $`3{,}136`$ ($`-6{,}1\%`$) |
| Mixup | $`200{.}120`$ ($`-4{,}1\%`$) | $`2{,}725`$ ($`-18{,}4\%`$) |
| Batas-bawah (intra-target) | $`0{,}031`$ | $`0{,}005`$ |

Jarak Wasserstein $`W_1`$ (rata-rata 9 fitur SFM) himpunan-latih terhadap *test* target. Nilai lebih kecil = lebih dekat ke distribusi target; persentase = reduksi relatif terhadap *baseline*.

</div>

<div id="tab:wassfeat">

| Fitur       | CIC$`\rightarrow`$UNSW | UNSW$`\rightarrow`$CIC |
|:------------|:----------------------:|:----------------------:|
| `duration`  |      $`-4{,}1\%`$      |     $`-16{,}8\%`$      |
| `fwd_pkts`  |      $`-5{,}3\%`$      |     $`-14{,}7\%`$      |
| `bwd_pkts`  |      $`-4{,}9\%`$      |     $`-18{,}1\%`$      |
| `fwd_bytes` |      $`-4{,}2\%`$      |     $`-20{,}1\%`$      |
| `bwd_bytes` |      $`-5{,}7\%`$      |     $`-16{,}9\%`$      |
| `fwd_mean`  |      $`-3{,}9\%`$      |     $`-18{,}4\%`$      |
| `bwd_mean`  |      $`-2{,}9\%`$      |     $`-25{,}0\%`$      |
| `src_load`  |      $`-4{,}7\%`$      |     $`-18{,}3\%`$      |
| `dst_load`  |      $`-4{,}3\%`$      |     $`-18{,}3\%`$      |

Reduksi $`W_1`$ per fitur SFM oleh *mixup* (% terhadap *baseline*). Seluruh fitur mengecil pada kedua arah.

</div>

Tabel [tab:wass](#tab:wass) memberikan bukti kuantitatif yang diminta: kalibrasi domain *secara konsisten memperkecil* jarak Wasserstein ke distribusi target pada kedua arah dan kedua metode. *Mixup* paling efektif menutup jarak distribusi — turun $`18{,}4\%`$ pada UNSW$`\rightarrow`$CIC dan $`4{,}1\%`$ pada CIC$`\rightarrow`$UNSW — dan Tabel [tab:wassfeat](#tab:wassfeat) menegaskan reduksi ini terjadi pada *seluruh* 9 fitur, bukan artefak satu fitur saja. Menarik dicermati, meski *few-shot* $`1\%`$ mengungguli *mixup* pada MCC (Tabel [tab:fewshot](#tab:fewshot)), *mixup* justru lebih besar memperkecil jarak distribusi; ini konsisten dengan sifat *mixup* yang menginterpolasi langsung antar-*flow* kedua dataset sehingga menggeser statistik fitur secara global, sedangkan *few-shot* menyuntik sedikit sampel target yang lebih menolong batas keputusan ketimbang seluruh sebaran fitur.

Dua catatan transparansi. Pertama, skala absolut $`W_1`$ pada arah CIC$`\rightarrow`$UNSW didominasi fitur `duration`: distribusi durasi UNSW-NB15 (dalam detik, berekor sangat panjang) berjarak $`W_1 \approx
1{,}88\times10^{6}`$ dari CIC di ruang z-score target, sehingga rata-rata 9 fitur membengkak dan menyamarkan reduksi pada delapan fitur lain; bila `duration` dikeluarkan, reduksi rata-rata *mixup* arah ini menjadi $`4{,}3\%`$ (selaras dengan reduksi per-fitur pada Tabel [tab:wassfeat](#tab:wassfeat)). Kami memilih tetap melaporkan rata-rata penuh dan mengungkap dominasi fitur ini secara eksplisit, bukan memangkas fitur agar angka tampak lebih baik. Kedua, jarak inter-domain tetap jauh di atas batas-bawah intra-target ($`0{,}031`$ dan $`0{,}005`$), menegaskan — selaras temuan Layeghy *et al.* bahwa jarak sintetik-versus-nyata jauh melampaui jarak intra-kelompok — bahwa kalibrasi memperkecil celah namun tidak menghapusnya sepenuhnya; inilah alasan sedikit label target (*few-shot*) masih memberi manfaat tambahan pada keputusan klasifikasi.

##### Hubungan $`W_1`$ dengan $`d_{\mathcal{H}\Delta\mathcal{H}}`$ dan keterbatasan sebagai *proxy*.

Kami memakai jarak Wasserstein $`W_1`$ sebagai *ukuran teramati* pergeseran distribusi, bukan sebagai pengukuran langsung diskrepansi $`d_{\mathcal{H}\Delta\mathcal{H}}`$ pada batas Ben-David (Pers. <a href="#eq:bendavid" data-reference-type="eqref" data-reference="eq:bendavid">[eq:bendavid]</a>). Keduanya berkaitan namun tidak identik: $`d_{\mathcal{H}\Delta\mathcal{H}}`$ didefinisikan pada *ruang hipotesis* $`\mathcal{H}`$ dan mengukur seberapa berbeda dua domain *dapat dibedakan oleh pengklasifikasi*, sedangkan $`W_1`$ adalah jarak antar-distribusi *marginal* $`P(X)`$ yang *agnostik terhadap label maupun pengklasifikasi*. Hubungan formalnya: untuk kelas hipotesis *Lipschitz*-terbatas, $`d_{\mathcal{H}\Delta\mathcal{H}}`$ dapat *dibatasi di atas* oleh $`W_1`$ (via dualitas Kantorovich–Rubinstein), sehingga $`W_1`$ yang besar *mengindikasikan* potensi diskrepansi besar — tetapi $`W_1`$ kecil *tidak menjamin* $`d_{\mathcal{H}\Delta\mathcal{H}}`$ kecil, karena pergeseran *kelas-kondisional* $`P(Y\mid X)`$ dapat tetap besar meski $`P(X)`$ mirip. Karena itu $`W_1`$ kami perlakukan sebagai *proxy covariate-shift* yang perlu, bukan cukup: ia melengkapi — bukan menggantikan — bukti *domain-classifier* (§[sec:rt-shift](#sec:rt-shift)) dan eksperimen multi-kelas per-kategori (§[sec:multiclass](#sec:multiclass)) yang menyorot komponen kelas-kondisional. Interpretasi ini menjaga klaim kami tetap konservatif: kalibrasi memperkecil $`W_1`$ (terukur), dan *secara konsisten* dengan menurunnya suku diskrepansi pada Pers. <a href="#eq:bendavid" data-reference-type="eqref" data-reference="eq:bendavid">[eq:bendavid]</a>, namun kami tidak mengklaim mengukur suku bound itu secara langsung.

### Ablasi Jumlah Fitur SFM

<a id="sec:ablation"></a>

Untuk menguji apakah sembilan fitur Model A berlebihan atau tiap fitur berkontribusi, kami melakukan ablasi: fitur diurutkan menurut *importance* pada model *joint* (CIC$`+`$UNSW), lalu XGBoost dilatih ulang pada subset *top-*$`k`$ fitur ($`k\in\{3,5,7,9\}`$) dengan protokol identik (z-score per-dataset, *seed* $`42`$). Tiga fitur terpenting adalah `fwd_bytes`, `dst_load`, `duration`. Tabel [tab:ablation](#tab:ablation) melaporkan MCC in-domain dan *joint*.

<div id="tab:ablation">

| $`k`$ |   in-CIC    |   in-UNSW   | joint (CIC) | joint (UNSW) |
|:-----:|:-----------:|:-----------:|:-----------:|:------------:|
| $`3`$ | $`0{,}900`$ | $`0{,}702`$ | $`0{,}899`$ | $`0{,}646`$  |
| $`5`$ | $`0{,}912`$ | $`0{,}728`$ | $`0{,}911`$ | $`0{,}719`$  |
| $`7`$ | $`0{,}913`$ | $`0{,}739`$ | $`0{,}913`$ | $`0{,}728`$  |
| $`9`$ | $`0{,}913`$ | $`0{,}744`$ | $`0{,}913`$ | $`0{,}731`$  |

Ablasi jumlah fitur SFM (MCC, *top-*$`k`$ menurut *importance* *joint*). Performa in-domain/*joint* *jenuh* pada $`\sim`$$`5`$ fitur; tambahan fitur ke-$`6`$–$`9`$ hanya menambah marginal.

</div>

Dua temuan. *Pertama*, hanya *tiga* fitur sudah memberi MCC in-domain $`0{,}90`$ (CIC) dan $`0{,}70`$ (UNSW); kurva *mendatar* setelah $`\sim`$$`5`$ fitur (kenaikan $`k{=}5\!\to\!9`$ hanya $`+0{,}002`$ pada CIC dan $`+0{,}016`$ pada UNSW). Ini menunjukkan himpunan sembilan fitur *tidak berlebihan* namun kontribusi marginal fitur ke-$`6`$–$`9`$ kecil — konsisten dengan pilihan Model A yang ringkas. *Kedua*, ablasi ini bersifat *in-domain/joint*; MCC *lintas-jaringan* tetap $`\approx 0`$ pada semua $`k`$ (bahkan dengan sembilan fitur), menegaskan kembali bahwa celah lintas-jaringan *bukan* soal jumlah/representasi fitur melainkan *distribution shift* — selaras dengan diagnosis §[sec:align](#sec:align). Dengan kata lain, menambah fitur tidak menutup celah generalisasi; kalibrasi domain yang menutupnya.

## Klasifikasi Serangan Multi-Kelas

<a id="sec:multiclass"></a>

Meski studi inti sengaja dibuat biner untuk mengisolasi variabel generalisasi lintas-jaringan, NIDS operasional kerap perlu menamai *kategori* serangan untuk penanganan yang tepat. Karena itu kami menambahkan eksperimen multi-kelas (ini *melengkapi*, bukan menggantikan, hasil biner). Kami memulihkan taksonomi serangan asli tiap dataset (Tabel [tab:attackcomp](#tab:attackcomp)) dan melatih pengklasifikasi XGBoost dengan objektif `multi:softprob` pada sembilan fitur SFM yang sama, dengan protokol tanpa-kebocoran yang sama (penskala di-*fit* hanya pada data latih). Kategori dengan $`<200`$ alir digabung ke kelas `Other-rare` agar estimasi per-kelas tetap stabil.

##### Multi-kelas in-domain.

Tabel [tab:mc-indomain](#tab:mc-indomain) melaporkan macro-F1, weighted-F1, MCC multi-kelas, dan balanced accuracy per dataset; Gambar [fig:mc-cm](#fig:mc-cm) menampilkan confusion matrix ternormalisasi-baris (tiap sel = fraksi kategori sebenarnya yang diprediksi ke tiap kelas). Sesuai ketimpangan per-kategori yang tajam, kategori bervolume tinggi (CIC DDoS/DoS; UNSW Generic/Exploits) terklasifikasi baik, sedangkan kategori minoritas lebih sulit — cerminan langsung dari dukungan kelas, bukan kegagalan model.

<div id="tab:mc-indomain">

| Dataset         | \#kelas |  macro-F1   | weighted-F1 |     MCC     | balanced acc. |
|:----------------|:-------:|:-----------:|:-----------:|:-----------:|:-------------:|
| CSE-CIC-IDS2018 |    7    | $`0{,}591`$ | $`0{,}943`$ | $`0{,}834`$ |  $`0{,}605`$  |
| UNSW-NB15       |   10    | $`0{,}505`$ | $`0{,}827`$ | $`0{,}774`$ |  $`0{,}482`$  |

Klasifikasi multi-kelas in-domain pada sembilan fitur SFM (XGBoost `multi:softprob`, split $`70/30`$, penskala fit pada train saja).

</div>

<figure id="fig:mc-cm" data-latex-placement="h">
<p><img src="figure-q1/confusion_CIC.png" style="width:48.0%" alt="image" /> <img src="figure-q1/confusion_UNSW.png" style="width:48.0%" alt="image" /></p>
<figcaption>Confusion matrix multi-kelas ternormalisasi-baris (in-domain). Kiri: CSE-CIC-IDS2018; kanan: UNSW-NB15. Tiap baris berjumlah <span class="math inline">1</span>; diagonal = recall per-kategori.</figcaption>
</figure>

Perilaku per-kelas persis seperti diprediksi komposisi (Tabel [tab:attackcomp](#tab:attackcomp)). Kategori bervolume tinggi dikenali baik — pada CIC: Benign (recall $`0{,}99`$), Botnet ($`0{,}97`$), DDoS ($`0{,}94`$), BruteForce ($`0{,}89`$); pada UNSW: Generic ($`0{,}98`$), Benign ($`0{,}97`$), Reconnaissance ($`0{,}78`$). Kategori minoritas jatuh tajam: CIC Infiltration hanya $`0{,}01`$ recall; UNSW Analysis $`0{,}00`$, Shellcode $`0{,}13`$. Inilah sebabnya weighted-F1 agregat tetap tinggi ($`0{,}94`$ CIC, $`0{,}83`$ UNSW) sementara macro-F1 jauh lebih rendah ($`0{,}59`$ dan $`0{,}51`$): rata-rata makro menyingkap kesulitan kelas langka yang disembunyikan rata-rata terbobot. Kami melaporkan kedua metrik tersebut.

##### Multi-kelas lintas-dataset pada kelas sepadan.

Studi multi-kelas lintas-jaringan penuh terkendala taksonomi yang berbeda (hanya *Benign* dan *DoS* muncul di keduanya). Latih di satu dataset dan uji di dataset lain pada kelas sepadan ini menghasilkan macro-F1 $`=0{,}47`$ (CIC$`\rightarrow`$UNSW, MCC $`0{,}00`$) dan $`0{,}40`$ (UNSW$`\rightarrow`$CIC, MCC $`-0{,}12`$): model gagal mentransfer kategori DoS lintas-jaringan (memprediksi hampir semuanya Benign), kolaps persis seperti kasus biner. Ini menegaskan bahwa pergeseran distribusi per-kategori menurunkan transfer multi-kelas sebagaimana kasus biner, dan *memotivasi* perlunya kalibrasi yang mempertimbangkan kelas (bukan koreksi global tunggal) sebagai arah penelitian lanjutan.

##### Cakupan pada trafik AWS nyata.

Eksperimen multi-kelas di atas dilakukan pada dataset benchmark yang tiap alirnya berlabel kategori andal. Pada penyebaran AWS, jadwal serangan kami menjalankan satu jenis serangan per selang waktu (Benign, Brute-Force, DoS, DDoS berurutan), sehingga label kategori pada prinsipnya dapat diturunkan dari timeline; namun rekonstruksinya menuntut pemrosesan ulang tangkapan mentah, dan kami menjaga validasi trafik nyata (Bagian [sec:realtraffic](#sec:realtraffic)) pada tingkat biner agar tidak berlebihan mengklaim dari pelabelan multi-kelas berbasis timeline. Deteksi multi-kelas pada trafik cloud nyata karenanya kami tetapkan sebagai langkah lanjutan konkret (Bagian [sec:conclusion](#sec:conclusion)).

## Validasi Trafik Nyata pada AWS: Dari Paket ke Keputusan

<a id="sec:realtraffic"></a>

Bagian ini menjelaskan alur penyebaran AWS ujung-ke-ujung, dari penangkapan paket hingga inferensi tingkat-*flow*. Seluruh prosedur bersifat dapat-direproduksi.

##### Ringkasan pengumpulan trafik AWS.

Tabel [tab:awscollect](#tab:awscollect) merangkum protokol pengumpulan agar transparan dan dapat direproduksi: jenis serangan, perkakas, jumlah *flow*, rasio benign/attack, dan definisi episode. Seluruh trafik dikumpulkan pada VPC terisolasi (region `ap-southeast-1`); Fase 1 (FAR) memakai trafik benign-saja pada durasi bertingkat, sedangkan Fase 2 (deteksi) memakai skenario serangan berfase $`\sim`$<!-- -->7 menit per varian. Sebuah *episode* didefinisikan sebagai satu sub-fase berlabel-seragam dalam lini masa terkendali (mis. episode *SSH brute-force* menit $`1`$–$`3`$), dipakai untuk pelabelan otomatis berbasis-*timeline* (§[sec:rt-fewshot](#sec:rt-fewshot)) dan untuk *split* tingkat-episode (§[sec:rt-robust](#sec:rt-robust)).

<div id="tab:awscollect">

| Aspek | Rincian |
|:---|:---|
| Lingkungan | AWS EC2, VPC terisolasi, `ap-southeast-1` |
| Ekstraktor | NFStream ($`9`$ fitur SFM), antarmuka `ens5` |
| Fase 1 (FAR) | Trafik *benign*-saja; durasi bertingkat S0 ($`\sim`$<!-- -->3 mnt, $`203`$ *flow*), D1 ($`1`$ jam, $`3687`$), D2 ($`6`$ jam, $`22{.}644`$) |
| Fase 2 varian | *clean* (SSH *brute-force* + Slowloris + SYN *flood* $`200`$/s; $`434`$ *flow*); *volumetric* (SYN $`5000`$/s + HTTP + UDP *flood*; $`17{.}319`$ *flow*) |
| Perkakas serangan | `hydra`, `slowloris`, `nping` |
| Rasio kelas (few-shot) | Gabungan berlabel $`17{.}753`$ *flow* ($`17{.}620`$ serangan; $`133`$ jinak $`\approx 0{,}75\%`$) |
| Definisi episode | Sub-fase berlabel-seragam dalam lini masa: *benign* $`\to`$ *brute-force* $`\to`$ *Slowloris* $`\to`$ *SYN flood* $`\to`$ *benign* |
| Pelabelan | Otomatis dari *ground-truth timeline* (`bidirectional_first_seen_ms`) |

Protokol pengumpulan trafik AWS (region `ap-southeast-1`). Periode kalender pengumpulan: <span class="smallcaps">\[diisi: tanggal mulai–selesai\]</span>. Semua serangan dilancarkan hanya ke korban milik sendiri di dalam VPC terisolasi.

</div>

### Gambaran Umum: Tiga Tahap Sederhana

Untuk menguji model pada trafik nyata, kami menjalankan tiga tahap berurutan pada sebuah mesin di jaringan cloud (AWS): (i) **menangkap** paket jaringan mentah, (ii) **mengubah** paket-paket itu menjadi ringkasan per-*flow* berisi $`9`$ angka fitur, dan (iii) **menilai** tiap *flow* dengan model XGBoost apakah tergolong normal atau serangan. Analogi sederhananya: sebuah kamera CCTV merekam lalu-lintas (tahap i), petugas meringkas tiap kendaraan yang lewat menjadi beberapa catatan angka (tahap ii), lalu sistem menilai apakah tiap kendaraan mencurigakan atau tidak (tahap iii).

### Tahap 1 — Menangkap Paket (*Packet Capture*)

Trafik jaringan yang lewat pada antarmuka mesin (`ens5`) direkam apa adanya menggunakan `tcpdump` ke dalam berkas `.pcap` (*packet capture*). Satu poin teknis penting: penangkapan **wajib** pada antarmuka spesifik (`-i ens5`), *bukan* `-i any`. Bila memakai `any`, sistem operasi menyisipkan lapisan tautan semu (*Linux cooked capture*/SLL) yang membuat pustaka ekstraksi *flow* gagal mengenali paket sehingga menghasilkan *nol* *flow*. Berkas `.pcap` inilah bahan mentah untuk tahap berikutnya.

### Tahap 2 — Ekstraksi 9 Fitur per *Flow*

Sebuah *flow* adalah satu percakapan jaringan — rangkaian paket antara sepasang alamat/porta dalam satu arah bolak-balik (mis. satu unduhan berkas atau satu sesi permintaan HTTP). Alat *NFStream* membaca `.pcap`, mengelompokkan paket menjadi *flow*, lalu menghitung statistik per-*flow*. Dari statistik ini kami memetakannya menjadi **9 fitur SFM** yang sama persis dengan fitur latih Model A (Bagian [sec:sfm](#sec:sfm)), sehingga model tak perlu diubah. Kesembilan fitur beserta maknanya ringkas pada Tabel [tab:9feat](#tab:9feat).

<div id="tab:9feat">

| Fitur | Makna | Asal (NFStream) |
|:---|:---|:---|
| `duration` | lama *flow* | `bidirectional_duration_ms` |
| `fwd_pkts` | jumlah paket arah maju | `src2dst_packets` |
| `bwd_pkts` | jumlah paket arah balik | `dst2src_packets` |
| `fwd_bytes` | total byte arah maju | `src2dst_bytes` |
| `bwd_bytes` | total byte arah balik | `dst2src_bytes` |
| `fwd_mean` | rata-rata ukuran paket maju | `src2dst_mean_ps` |
| `bwd_mean` | rata-rata ukuran paket balik | `dst2src_mean_ps` |
| `src_load` | laju byte/detik (maju) | `src2dst_bytes`$`/`$durasi(detik) |
| `dst_load` | laju paket/detik (balik) | `dst2src_packets`$`/`$durasi(detik) |

Sembilan fitur SFM (Model A) dan asal kolom NFStream. Nama fitur di kolom kiri identik dengan fitur latih agar model dapat langsung dipakai.

</div>

##### Satu jebakan satuan yang krusial (*feature-extractor mismatch* dalam praktik).

Model dilatih pada fitur dari CICFlowMeter, yang mengukur `Flow Duration` dalam **mikrodetik**. Namun NFStream memberi durasi dalam **milidetik**. Bila perbedaan ini diabaikan, nilai fitur `duration` akan meleset $`\sim`$$`10^6`$ kali lipat dari yang diharapkan *scaler* model — akibatnya seluruh *flow* salah dinilai (mis. FAR melonjak ke $`100\%`$). Karena itu ekstraktor mengubah durasi menjadi mikrodetik untuk fitur (`dur_feat_us` $`=`$ ms $`\times 1000`$), *tetapi* pembagi laju (`src_load`, `dst_load`) tetap memakai satuan detik karena padanan CIC-nya (byte/detik, paket/detik) memang per-detik. Kedua satuan sengaja berbeda dan keduanya benar. Ini contoh konkret dari isu *feature-extractor mismatch* yang dibahas di Bagian [sec:sfm](#sec:sfm), kini muncul saat penyebaran nyata.

Setelah 9 fitur terbentuk, tiap fitur dinormalisasi dengan *z-score* memakai *mean* dan *scale* dari data latih (disimpan di `deploy_meta_9feat.json`), lalu dinilai oleh model (`modelA_9feat.json`). Keluaran model per-*flow*: probabilitas kelas *attack*; ambang $`0{,}5`$ menetapkan label akhir (attack/normal).

### Tahap 3 — Dua Jenis Evaluasi yang Sengaja Dipisah

Model yang sama diuji pada dua situasi berbeda, dengan tujuan berbeda, dan metrik berbeda. Pemisahan ini penting agar tiap angka bersih dan tidak saling mencemari.

##### Fase 1 — *False Alarm Rate* (FAR): “tenang saat damai”.

FAR (*False Alarm Rate*, laju alarm palsu) mengukur seberapa sering sistem keliru menuduh trafik *normal* sebagai serangan. Secara umum FAR identik dengan *False Positive Rate*:
``` math
\begin{equation}
\label{eq:far}
\mathrm{FAR} \;=\; \frac{FP}{FP + TN}
\;=\; \frac{\text{jumlah \emph{flow} normal yang salah ditandai serangan}}
{\text{total \emph{flow} normal}} .
\end{equation}
```
Pada Fase 1 kami *tidak* menjalankan serangan sama sekali (mesin penyerang dimatikan), sehingga *semua* *flow* pasti normal. Akibatnya $`TP=FN=0`$ dan Persamaan <a href="#eq:far" data-reference-type="eqref" data-reference="eq:far">[eq:far]</a> menyederhana menjadi $`\mathrm{FAR} = n_{\text{alarm-palsu}} / n_{\text{flow}}`$. Nilai FAR yang *rendah* berarti sistem tidak “cerewet”; nilai $`\mathrm{FAR}=1`$ hampir selalu menandakan *bug* satuan/skala (seperti jebakan mikrodetik di atas), bukan model yang buruk.

Agar FAR kredibel, ia harus dihitung dari *banyak* *flow* dan *stabil seiring waktu*, bukan dari cuplikan pendek yang kebetulan sepi. Karena itu Fase 1 dijalankan bertahap dengan durasi yang meningkat (Tabel [tab:ramp](#tab:ramp)); tiap tahap menghasilkan satu titik perbandingan FAR. Trafik normal dibangkitkan sendiri oleh mesin (permintaan HTTP lokal, pencarian DNS, unduhan kecil, akses situs publik via NAT) agar tersedia ribuan *flow* benign yang beragam.

<div id="tab:ramp">

| Tahap | Durasi | Peran |
|:---|:---|:---|
| S0 | $`\sim`$<!-- -->3 menit | uji-asap: pastikan pipeline hidup & satuan benar (terukur) |
| D1 | 1 jam | titik FAR ke-1 + pemeriksaan skala fitur (terukur) |
| D2 | 6 jam | FAR lintas beberapa jam + uji rotasi/unggah berkas per jam (terukur) |
| D3 | 24 jam | FAR satu siklus harian penuh (siang/malam) — *direncanakan* |
| D4 | 3 hari | eskalasi opsional: variasi antar-hari kerja — *direncanakan* |
| D5 | 7 hari | eskalasi opsional: variasi hari kerja vs akhir pekan — *direncanakan* |

Ramp durasi Fase 1 (FAR). Semua tahap memakai trafik *normal saja*; yang berubah hanya lama pengamatan. Tahap S0–D2 (3 menit, 1 jam, 6 jam) telah diukur; tahap D3–D5 (24 jam, 3–7 hari) *direncanakan* sebagai lanjutan. Tujuannya memberikan bukti FAR rendah bersifat *stabil* pada durasi yang telah diukur, bukan artefak cuplikan sangat pendek.

</div>

Kenaikan durasi bertahap ini juga berfungsi sebagai *pengendalian risiko biaya*: bila ada kesalahan (mis. salah satuan, gagal unggah), ia terdeteksi pada tahap pendek sebelum menghabiskan biaya komputasi berjam-jam. Setiap tahap punya *gate* (syarat lolos): jumlah *flow* $`>0`$, satuan durasi berorde mikrodetik, dan $`\mathrm{FAR}\neq 1`$. Bila gate gagal, tahap dihentikan, diperbaiki, lalu diulang — tanpa naik ke durasi berikutnya.

##### Fase 2 — Deteksi: “sigap saat diserang”.

Pada Fase 2, mesin penyerang dinyalakan dan melancarkan serangan nyata ke mesin target, sementara target merekam dan menilai. Berbeda dengan Fase 1, di sini durasi *tidak* divariasikan; yang divariasikan adalah *varian* serangan. Satu skenario berlangsung $`\sim`$<!-- -->7 menit dan berisi rangkaian berfase — normal (1 menit) $`\rightarrow`$ *SSH brute-force* (2 menit) $`\rightarrow`$ *Slowloris* (2 menit) $`\rightarrow`$ *SYN flood* (1 menit) $`\rightarrow`$ normal (1 menit) — sehingga rekaman memuat campuran *flow* normal dan serangan. Durasi $`\sim`$<!-- -->7 menit bukan angka keramat, melainkan jumlah durasi tiap sub-fase yang dikalibrasi agar tiap jenis serangan menghasilkan cukup *flow* untuk metrik yang stabil, sambil menjaga eksperimen ringkas dan mudah diulang. Skenario dijalankan sekali per varian: `clean` (SSH *brute-force* + Slowloris + SYN *flood* laju sedang) dan `volumetric` (*flood* berlaju tinggi), keduanya *tanpa* manipulasi adversarial. Metrik yang dihitung adalah MCC, F1, *Precision*, dan *Recall* — membandingkan label prediksi terhadap kebenaran-dasar (*ground truth*) yang diketahui dari lini masa serangan.

Perlu ditegaskan bahwa dua fase ini mengukur hal berbeda: Fase 1 menjawab “apakah sistem tenang saat tidak ada serangan, dan tetap tenang seiring waktu?” sedangkan Fase 2 menjawab “apakah sistem mengenali serangan saat benar-benar terjadi?”. Keduanya berasal dari *model yang sama*, sehingga bila keduanya baik, sistem *mempertahankan *false-alarm rate* rendah sambil tetap memiliki kemampuan deteksi serangan* — kombinasi yang sulit dan berharga, sebab banyak detektor mencapai *recall* tinggi dengan mengorbankan FAR.

##### Perluasan di masa depan.

Karena Fase 2 bersifat modular, menambah jenis serangan baru dilakukan dengan menambahkan sub-fase pada skenario (durasi total otomatis memanjang) *dan* memperbarui lini masa kebenaran-dasar agar label cocok. Namun manfaatnya hanya terasa bila model juga mengenal pola serangan tersebut; menguji serangan yang sama sekali baru justru dapat menjadi uji generalisasi yang menarik, selama dilaporkan apa adanya.

### Hasil Fase 2 di Trafik Nyata: Deteksi Gagal karena *Distribution Shift*

<a id="sec:rt-phase2"></a>

*Catatan: hasil awal ini dilaporkan apa adanya sebagai temuan; angka bersumber dari eksperimen AWS nyata (region `ap-southeast-1`).*

Kami menjalankan Fase 2 pada infrastruktur AWS: penyerang melancarkan serangan sungguhan ke korban, trafik ditangkap, lalu dinilai oleh Model A (9 fitur, dilatih pada UNSW-NB15) *tanpa* kalibrasi ulang. Dua varian diuji: *clean* (SSH *brute-force* + Slowloris + SYN *flood* $`200`$/s) dan *volumetric* (SYN *flood* $`5000`$/s + HTTP *flood* + UDP *flood*, dirancang agar laju alir mendekati kelas DoS/Generic UNSW). Hasilnya pada Tabel [tab:rt-detect](#tab:rt-detect).

<div id="tab:rt-detect">

| Varian     | $`n`$ *flow* |     MCC      |      F1      | Precision |    Recall    |
|:-----------|:------------:|:------------:|:------------:|:---------:|:------------:|
| clean      |   $`434`$    | $`0{,}0265`$ | $`0{,}006`$  | $`1{,}0`$ | $`0{,}003`$  |
| volumetric | $`17{.}319`$ | $`0{,}0007`$ | $`0{,}0006`$ | $`1{,}0`$ | $`0{,}0003`$ |

Deteksi Fase 2 di AWS (Model A UNSW, tanpa kalibrasi). Model gagal mengenali serangan nyata (*recall* $`\approx 0`$) pada kedua varian.

</div>

##### Diagnosis.

Kegagalan ini *bukan* akibat *feature-extractor mismatch* atau kesalahan satuan (*z-score* ke-9 fitur wajar; SFM dan konversi satuan sudah benar, sebagaimana dikonfirmasi Fase 1 dengan $`|z|\le 1{,}22`$). Penyebabnya adalah *distribution shift* pada distribusi fitur *laju* (`src_load`, `dst_load`). Alir di AWS berdurasi *panjang* (median `duration` $`\approx 64`$ detik pada varian *volumetric*), sehingga laju $`=`$ byte$`/`$durasi menjadi kecil (`src_load` median $`15{,}6`$ vs rerata latih $`\approx 2{,}55\times10^{5}`$; `dst_load` $`0{,}12`$ vs $`\approx 1{,}53\times10^{4}`$). Sebaliknya, serangan DoS pada UNSW-NB15 berupa alir *pendek* ber-laju *tinggi*. Memperbesar volume serangan (*volumetric*) *tidak* menutup celah ini karena akar masalahnya adalah karakteristik durasi/laju alir, bukan volume.

##### Makna.

Temuan ini memperkuat tesis utama makalah: keunggulan pada *benchmark* tidak otomatis mentransfer ke trafik nyata akibat *distribution shift*, dan pemulihannya menuntut *kalibrasi domain* (mis. *few-shot* dengan sedikit label dari domain target) — bukan sekadar memperbaiki fitur/satuan atau mengubah bentuk serangan. Sebagai kelanjutan, sampel alir berlabel dari domain AWS dapat dipakai untuk kalibrasi *few-shot* dan diuji ulang pada trafik AWS yang sama; ini menutup lingkaran validasi lintas-jaringan langsung di trafik nyata.

### Verifikasi Kuantitatif *Shift* Tiga Domain: Sintetik vs Nyata

<a id="sec:rt-shift"></a>

Untuk menegaskan bahwa kegagalan zero-shot berakar pada pergeseran distribusi — bukan artefak alat ukur — kami membandingkan distribusi ke-9 fitur SFM pada tiga domain sekaligus: dua dataset sintetik (CIC-IDS2018, disingkat *CIC*; UNSW-NB15, disingkat *UNS*) dan trafik nyata AWS (*AWS-real*), memakai $`1{,}62`$ juta, $`172{.}684`$, dan $`44{.}287`$ *flow* berturut-turut. Mengikuti protokol Layeghy *et al.* \[21\], kami menghitung jarak Wasserstein $`W_1`$ (rata-rata 9 fitur, ruang $`z`$-score gabungan) dan sebuah *domain-classifier* (*random forest*, validasi silang 5-lipat) yang akurasinya mendekati $`1`$ menandakan domain terpisah sempurna (proxy $`\mathcal{A}`$-distance $`\to 2`$).

##### Koreksi satuan lintas-ekstraktor.

Sebelum perbandingan, kedua fitur laju diselaraskan sesuai audit SFM, namun dengan penanganan berbeda. Untuk `src_load`: UNSW (Argus) *bit/detik* dikonversi ke *byte/detik* agar setara CIC `Flow Byts/s` — yakni `src_load` dibagi $`8`$. Untuk `dst_load`: padanannya CIC `Bwd Pkts/s` berdimensi *paket/detik*, sehingga nilai diselaraskan dengan *menghitung ulang* sebagai `dpkts`$`/`$durasi (bukan konversi bit$`\rightarrow`$byte). Tanpa koreksi ini, $`W_1`$ pada `dst_load` membengkak palsu (mis. median UNS $`1{.}447`$ menjadi $`4{,}8`$ setelah koreksi, sebanding CIC $`3{,}7`$), yang akan salah-diinterpretasi sebagai *shift* padahal semata perbedaan satuan.

<div id="tab:rt-shift">

| Pasangan | $`W_1`$ rata-rata | Akurasi pembeda | Proxy $`\mathcal{A}`$-dist. |
|:---|:--:|:--:|:--:|
| CIC vs UNS | $`0{,}317`$ | $`0{,}990`$ | $`1{,}961`$ |
| CIC vs AWS-real | $`0{,}230`$ | $`0{,}994`$ | $`1{,}975`$ |
| UNS vs AWS-real | $`0{,}372`$ | $`0{,}998`$ | $`1{,}993`$ |

Jarak Wasserstein $`W_1`$ (rata-rata 9 fitur SFM, ruang $`z`$) dan *domain-classifier* antar tiga domain, setelah koreksi satuan. $`W_1`$ kecil = distribusi mirip; akurasi pembeda $`\to 1`$ dan $`\mathcal{A}`$-distance $`\to 2`$ = domain terpisah.

</div>

<figure id="fig:rt-shift" data-latex-placement="h">
<img src="figure-q1/fig_shift_wasserstein.png" style="width:78.0%" />
<figcaption>Jarak Wasserstein rata-rata antar-domain (setelah koreksi satuan). Ketiga domain saling berjauhan; AWS-real paling dekat ke CIC pada fitur laju byte, namun berbeda pada ukuran paket balik (<code>bwd_mean</code>).</figcaption>
</figure>

Tiga temuan menonjol. *Pertama*, *domain-classifier* membedakan asal *flow* dengan akurasi $`0{,}99`$ pada *semua* pasangan — ketiga domain praktis terpisah total di ruang 9 fitur, bukti kuat *distribution shift* yang independen dari model deteksi. *Kedua*, setelah koreksi satuan, fitur *volume* (`fwd_pkts`, `bwd_pkts`, `fwd_bytes`, `bwd_bytes`, `duration`) selaras di semua pasangan ($`W_1<0{,}1`$), menunjukkan SFM berhasil menyamakan representasi volume; *shift* tersisa terkonsentrasi pada fitur *laju* dan *bentuk paket* (`src_load`, `fwd_mean`, `bwd_mean`). *Ketiga*, AWS-real menonjol pada `bwd_mean` (median $`351`$ byte vs CIC $`66`$, UNS $`44`$; $`W_1\approx 1{,}16`$ terhadap keduanya) — konsisten dengan respons layanan nyata (HTTP/SSH) yang mengirim muatan balik lebih besar daripada trafik sintetik. Inilah akar residual *shift* yang membuat model gagal zero-shot dan yang menjadi sasaran kalibrasi *few-shot* berikutnya.

### *Repair* via Few-Shot: Memulihkan Deteksi di Trafik Nyata AWS

<a id="sec:rt-fewshot"></a>

Setelah mendiagnosis *shift*, kami menutup lingkaran validasi: memulihkan deteksi di AWS memakai kalibrasi *few-shot* dengan sedikit label domain target.

##### Asal-usul label domain AWS.

Label alir AWS *tidak* diperoleh melalui pelabelan manual per-alir, melainkan secara *otomatis* dari *ground-truth timeline* skenario serangan terkontrol. Karena mesin penyerang kami sendiri yang menjalankan serangan pada jendela waktu yang *diketahui* (urutan berfase: *benign* $`\rightarrow`$ *SSH brute-force* $`\rightarrow`$ *Slowloris* $`\rightarrow`$ *SYN flood* $`\rightarrow`$ *benign*), tiap alir dilabeli *attack*/*benign* berdasarkan waktu-kemunculannya (*elapsed* relatif terhadap alir pertama, memakai `bidirectional_first_seen_ms` agar bebas dari selisih jam absolut antar-mesin). Sub-fase *benign* eksplisit di awal dan akhir menyediakan kelas jinak. Perlu ditegaskan bahwa pelabelan berbasis-*timeline* ini *murah* justru karena eksperimen terkontrol; pada penyebaran nyata — di mana waktu serangan tak diketahui — pelabelan menuntut mekanisme lain (analis SOC, tanda-tangan IDS pendamping, atau *active learning*). Keterbatasan ini kami akui secara eksplisit dan kami tetapkan sebagai arah lanjutan (kalibrasi berkelanjutan otonom), bukan bagian dari klaim makalah ini.

Dari alir AWS berlabel (gabungan *clean*+*volumetric*: $`17{.}753`$ alir; $`17{.}620`$ serangan, $`133`$ jinak), kami melakukan *split* berlapis (*stratified*) menjadi *train* ($`60\%`$) dan *test* tetap ($`40\%`$: $`7{.}049`$ serangan, $`53`$ jinak; *test* ini tak pernah dilatih). Model XGBoost dilatih pada *source* (UNS atau CIC) ditambah fraksi $`k\%`$ label AWS-*train* ($`k\in\{0,1,5,10,20\}`$), lalu diuji pada AWS-*test*. Sebagai acuan-atas, model dilatih hanya dari AWS-*train* (*AWS-only*). Hasil pada Tabel [tab:rt-fewshot](#tab:rt-fewshot) dan Gambar [fig:rt-fewshot](#fig:rt-fewshot).

##### Batasan: *split* tingkat-*flow* vs generalisasi temporal.

*Split* di atas bersifat *stratified* pada tingkat *flow*, sehingga *flow* dari episode serangan temporal yang sama dapat muncul baik di *train* maupun *test*. Dengan demikian evaluasi ini mengukur *adaptasi di dalam sesi penyebaran yang teramati*, bukan generalisasi temporal yang ketat; angka pemulihan *few-shot* berpotensi lebih optimistis daripada skenario *split* berbasis episode/waktu. Evaluasi dengan *split* tingkat-episode atau berbasis-waktu kami tetapkan sebagai pengujian ketahanan lanjutan (*future work*).

<div id="tab:rt-fewshot">

<table>
<caption>Few-shot domain calibration ke AWS (MCC pada AWS-<em>test</em>). <span class="math inline"><em>k</em> = 0</span> adalah <em>zero-shot</em> (source saja). Sedikit label AWS memulihkan MCC secara dramatis; <span class="math inline">10</span>–<span class="math inline">20%</span> menyamai acuan-atas AWS-only.</caption>
<thead>
<tr>
<th style="text-align: left;"><span class="math inline"><em>k</em>%</span> label AWS</th>
<th style="text-align: center;">UNS<span class="math inline">+</span>AWS</th>
<th style="text-align: center;">CIC<span class="math inline">+</span>AWS</th>
</tr>
</thead>
<tbody>
<tr>
<td style="text-align: left;"><span class="math inline">0</span> (<em>zero-shot</em>)</td>
<td style="text-align: center;"><span class="math inline">0, 074</span></td>
<td style="text-align: center;"><span class="math inline">−0, 217</span></td>
</tr>
<tr>
<td style="text-align: left;"><span class="math inline">1</span></td>
<td style="text-align: center;"><span class="math inline">0, 490</span></td>
<td style="text-align: center;"><span class="math inline">0, 132</span></td>
</tr>
<tr>
<td style="text-align: left;"><span class="math inline">5</span></td>
<td style="text-align: center;"><span class="math inline">0, 479</span></td>
<td style="text-align: center;"><span class="math inline">0, 370</span></td>
</tr>
<tr>
<td style="text-align: left;"><span class="math inline">10</span></td>
<td style="text-align: center;"><span class="math inline">0, 588</span></td>
<td style="text-align: center;"><span class="math inline">0, 207</span></td>
</tr>
<tr>
<td style="text-align: left;"><span class="math inline">20</span></td>
<td style="text-align: center;"><span class="math inline">0, 596</span></td>
<td style="text-align: center;"><span class="math inline">0, 456</span></td>
</tr>
<tr>
<td style="text-align: left;"><em>AWS-only</em> (acuan-atas)</td>
<td colspan="2" style="text-align: center;"><span class="math inline">0, 598</span></td>
</tr>
</tbody>
</table>

</div>

<figure id="fig:rt-fewshot" data-latex-placement="h">
<img src="figure-q1/aws_fewshot_curve.png" style="width:78.0%" />
<figcaption>Kurva few-shot ke AWS. UNS<span class="math inline">+</span>AWS memulihkan MCC dari <span class="math inline"> ≈ 0</span> ke <span class="math inline"> ∼ 0, 59</span> (mendekati AWS-only) hanya dengan <span class="math inline">10</span>–<span class="math inline">20%</span> label AWS; CIC<span class="math inline">+</span>AWS memulihkan pula namun lebih berisik, konsisten dengan asimetri domain (§<a href="#sec:asymmetry">sec:asymmetry</a>).</figcaption>
</figure>

Tiga observasi. *Pertama*, *zero-shot* gagal pada kedua *source* (UNS $`0{,}074`$; CIC bahkan $`-0{,}217`$, prediksi berlawanan arah dengan kebenaran), menegaskan bahwa keunggulan *benchmark* tak mentransfer ke trafik nyata. *Kedua*, kalibrasi *few-shot* memulihkan deteksi secara efisien: hanya $`1\%`$ label AWS ($`107`$ alir) melompatkan MCC UNS$`+`$AWS ke $`0{,}49`$, dan $`10`$–$`20\%`$ mencapai $`\sim 0{,}59`$ — setara *AWS-only* ($`0{,}598`$) yang dilatih penuh. *Ketiga*, arah UNS secara konsisten mencapai MCC lebih tinggi daripada CIC di semua fraksi yang diuji, sejalan dengan analisis asimetri domain (§[sec:asymmetry](#sec:asymmetry)). Interpretasi yang konsisten dengan bukti (namun belum kami buktikan secara kausal): *source* dengan dispersi fitur lebih besar (UNSW) *diduga* lebih mudah dikalibrasi ke trafik nyata yang beragam.

##### Perilaku non-monoton kurva CIC$`+`$AWS.

Berbeda dari kurva UNS$`+`$AWS yang naik cukup teratur, kurva CIC$`+`$AWS bersifat *non-monoton* ($`-0{,}22 \to 0{,}13 \to 0{,}37 \to 0{,}21 \to 0{,}46`$ pada $`k=0,1,5,10,20\%`$). Kami tidak memoles pola ini dan menjelaskannya apa adanya. Tiga faktor konsisten dengan bukti: (i) *titik awal negatif* — *zero-shot* CIC memprediksi berlawanan arah (MCC $`-0{,}22`$), sehingga penambahan sedikit label target menggeser batas keputusan secara *tidak stabil* sebelum menetap; (ii) *kelas jinak sangat langka* pada AWS ($`53`$ alir uji), sehingga sedikit perubahan pada segelintir *false positive* mengubah MCC secara relatif besar — variansi antar-fraksi tinggi; dan (iii) *asimetri domain* (§[sec:asymmetry](#sec:asymmetry)): memindahkan model dari CIC (dispersi rendah) ke trafik nyata yang beragam secara inheren lebih sulit dan lebih sensitif terhadap komposisi sampel few-shot yang terambil. Fluktuasi ini memperkuat — bukan melemahkan — pesan kami: pada *source* yang sulit (CIC), kalibrasi few-shot tetap memulihkan MCC ke arah positif, namun besarannya lebih berisik dan menuntut pemilihan fraksi yang lebih hati-hati. Bukti adaptasi berbiaya-rendah yang paling kokoh tetap berada pada eksperimen *offline* lintas-jaringan (§[sec:da](#sec:da)), tempat kelas jinak jauh lebih banyak sehingga kurva few-shot mendatar secara stabil.

##### Catatan metrik: mengapa MCC, bukan F1.

AWS-*test* sangat tak-seimbang: $`7{.}049`$ alir serangan vs hanya $`53`$ alir jinak ($`\approx 99{,}2\%`$ serangan). Pada rasio seekstrem ini, F1 tetap tinggi ($`\approx 0{,}99`$) bahkan saat *zero-shot* — karena F1 tidak memperhitungkan *true negative* dan karenanya menyesatkan. Kami memakai **MCC** sebagai metrik utama justru karena MCC memakai keempat sel matriks kebingungan (TP, TN, FP, FN) dan memberi *penalti berat* pada *false positive* meski kelas jinak hanya $`0{,}8\%`$ populasi. Bukti bahwa kenaikan MCC bukan artefak imbalans: pada *few-shot* UNS$`+1\%`$, *precision* mencapai $`0{,}9972`$ (dari $`53`$ alir jinak, praktis tak ada yang salah-ditandai serangan), dan pada *AWS-only* *precision* $`0{,}9999`$. Artinya MCC $`\approx 0{,}49`$–$`0{,}60`$ murni berasal dari ketepatan klasifikasi dua kelas sekaligus (recall serangan tinggi *dan* false alarm mendekati nol pada kelas jinak minoritas), bukan dari dominasi populasi serangan. Perlu dicatat pula bahwa angka *zero-shot* di Tabel [tab:rt-fewshot](#tab:rt-fewshot) berbeda dari Tabel [tab:rt-detect](#tab:rt-detect): yang pertama memakai model dilatih-ulang dari fitur *source* yang telah dikoreksi satuan (§[sec:rt-shift](#sec:rt-shift)) dengan penyeimbangan kelas, sedangkan Tabel [tab:rt-detect](#tab:rt-detect) memakai model tersebar apa adanya; keduanya sama-sama menunjukkan kegagalan *zero-shot* namun tidak dibandingkan langsung.

##### Implikasi.

Temuan ini melengkapi narasi *diagnosis*$`\to`$*repair*: SFM menyelaraskan ruang fitur antar-lingkungan (§[sec:rt-shift](#sec:rt-shift)), dan kalibrasi *few-shot* menyerap sisa *shift* spesifik-lingkungan dengan biaya label yang minim. Prosedur ini dapat *diulang* pada setiap lingkungan baru (SFM$`+`$few-shot), menjadikannya prosedur adaptasi berorientasi-penyebaran (*deployment-oriented adaptation procedure*), bukan klaim model universal yang terbukti rapuh. Namun besaran manfaat *few-shot* pada AWS perlu dikualifikasi: di bawah *split* tingkat-episode yang lebih ketat (§[sec:rt-robust](#sec:rt-robust)), pemulihan tidak seuniversal Tabel [tab:rt-fewshot](#tab:rt-fewshot), menandakan sebagian keuntungan terkait komposisi *test*. Bukti terkuat untuk adaptasi berbiaya-rendah tetap pada eksperimen *offline* lintas-jaringan (§[sec:da](#sec:da)).

### Analisis Ketahanan: Protokol *Split* dan Selang Kepercayaan

<a id="sec:rt-robust"></a>

Klaim pemulihan *few-shot* pada AWS (§[sec:rt-fewshot](#sec:rt-fewshot)) memakai *split* tingkat-*flow* berlapis, yang *test*-nya didominasi serangan. Untuk menguji apakah pemulihan itu mencerminkan adaptasi lintas-episode yang sesungguhnya — bukan sekadar komposisi *test* — kami menambah dua evaluasi ketahanan yang lebih ketat, disertai selang kepercayaan *bootstrap* $`95\%`$ ($`1000`$ *resample*) untuk MCC.

##### *Split* tingkat-episode.

Kami memisahkan berdasarkan *jenis episode* serangan: model dikalibrasi pada episode {*BruteForce*, *DoS*} $`+`$ separuh trafik jinak, lalu diuji pada episode *DDoS* yang *tak pernah dilihat* $`+`$ separuh jinak sisanya ($`204`$ alir: $`121`$ DDoS, $`83`$ jinak). Tidak ada alir episode-yang-sama di kedua sisi, sehingga kekhawatiran *memorization* dalam-episode tersingkir. Hasilnya (Tabel [tab:rt-robust](#tab:rt-robust)) berbeda dari pola *split* berlapis: model sumber-UNSW sudah *zero-shot* kuat pada DDoS (MCC $`0{,}579`$, CI $`[0{,}46,0{,}70]`$, bahkan melampaui acuan *AWS-only* $`0{,}418`$), dan penambahan label *few-shot* dari episode lain *tidak* menaikkannya lebih jauh. Model sumber-CIC tetap negatif ($`-0{,}22`$), konsisten dengan asimetri arah yang teramati sepanjang makalah.

##### *Split* temporal.

Pemotongan berbasis waktu ($`60\%`$ awal untuk kalibrasi, $`40\%`$ akhir untuk uji) kurang informatif pada sesi ini karena penjadwalan serangan memusatkan seluruh serangan pada menit $`1`$–$`5`$ dan menyisakan menit berikutnya nyaris sepenuhnya jinak; komposisi kelas yang timpang antar-blok menyulitkan interpretasi MCC. Kami melaporkannya sebagai keterbatasan desain, bukan bukti utama.

<div id="tab:rt-robust">

| Sumber   | Mode                |     MCC      |       CI $`95\%`$       |
|:---------|:--------------------|:------------:|:-----------------------:|
| UNSW     | *zero-shot*         | $`0{,}579`$  |  $`[0{,}46,\,0{,}70]`$  |
| UNSW     | *few-shot* $`5\%`$  | $`0{,}523`$  |  $`[0{,}40,\,0{,}64]`$  |
| UNSW     | *few-shot* $`20\%`$ | $`0{,}420`$  |  $`[0{,}29,\,0{,}54]`$  |
| CIC      | *zero-shot*         | $`-0{,}220`$ | $`[-0{,}34,\,-0{,}08]`$ |
| AWS-only | (acuan atas)        | $`0{,}418`$  |  $`[0{,}29,\,0{,}54]`$  |

Ketahanan evaluasi AWS: *split* tingkat-episode (kalibrasi *BruteForce*$`+`$*DoS*, uji *DDoS* tak-terlihat) dengan MCC dan selang kepercayaan *bootstrap* $`95\%`$.

</div>

##### Interpretasi.

Kedua evaluasi ketat ini menunjukkan bahwa pemulihan *few-shot* yang tajam pada *split* berlapis *sebagian bergantung pada komposisi *test**, dan generalisasi lintas-episode memiliki dinamika berbeda: untuk episode tertentu (DDoS), model sumber-UNSW sudah memadai tanpa kalibrasi. Temuan ini *tidak* membatalkan kontribusi adaptasi berbiaya-rendah — yang buktinya paling kuat pada eksperimen *offline* lintas-jaringan (§[sec:da](#sec:da): MCC $`-0{,}07\to0{,}65`$ dan $`-0{,}06\to0{,}90`$ dengan $`1\%`$ label) — melainkan *mengkualifikasi* klaim AWS: manfaat *few-shot* di lapangan bergantung karakteristik episode dan protokol evaluasi. Evaluasi episode-*aware* multi-sesi menjadi arah lanjutan.

## Diskusi

<a id="sec:discussion"></a>

Rangkaian temuan membentuk narasi yang koheren: (1) NIDS single-source runtuh lintas-jaringan; (2) ketidakcukupan informasi diskriminatif pada fitur irisan bukan satu-satunya penjelasan atas kegagalan *single-source* (via pelatihan gabungan), dan *distribution shift* terukur-langsung merupakan kontributor utama, dengan perbedaan taksonomi-label didokumentasikan sebagai faktor tambahan melalui eksperimen multi-kelas; (3) kalibrasi minimal atau *mixup* memulihkan performa secara efisien berkat SFM yang tervalidasi, dengan bukti terkuat pada eksperimen *offline* lintas-jaringan; pemulihan ini juga terkonfirmasi pada trafik nyata AWS via *few-shot*, meski besaran manfaatnya bergantung protokol evaluasi (§[sec:rt-robust](#sec:rt-robust)).

### Analisis Asimetri Performa Adaptasi

<a id="sec:asymmetry"></a>

Sebuah pola konsisten muncul di seluruh eksperimen adaptasi: arah CIC$`\rightarrow`$UNSW memulihkan MCC lebih rendah ($`\sim 0{,}66`$–$`0{,}69`$ pada few-shot, stabil lintas-*seed*) dibandingkan arah UNSW$`\rightarrow`$CIC ($`\sim 0{,}90`$ pada few-shot) pada seluruh fraksi yang diuji (CORAL tak dipakai sebagai bukti asimetri karena tak andal lintas-*seed*). Kami menganalisis asimetri ini dari sudut **dispersi/heterogenitas domain** pada ruang fitur SFM.

CSE-CIC-IDS2018 dibangkitkan pada infrastruktur *testbed* yang relatif terstruktur, sedangkan UNSW-NB15 dibangkitkan dengan generator IXIA PerfectStorm yang menyuntikkan variasi serangan lebih beragam (sembilan kelas: *Fuzzers, Analysis, Backdoors, DoS, Exploits, Generic, Reconnaissance, Shellcode, Worms*) dengan tingkat *noise* lebih tinggi. Akibatnya, distribusi UNSW-NB15 pada ruang fitur irisan lebih “lebar” dan heterogen. Memindahkan model dari domain *sederhana* (CIC) ke domain *kompleks* (UNSW) secara inheren lebih sulit: model sumber tidak pernah melihat mode-mode distribusi kaya milik target. Sebaliknya, memindahkan dari domain kompleks (UNSW) ke domain lebih terstruktur (CIC) lebih mudah karena target merupakan himpunan bagian perilaku yang sebagian sudah tercakup.

Interpretasi ini konsisten dengan dua bukti internal: (i) CORAL — yang menyelaraskan kovarians orde-2 — *gagal* memperbaiki transfer (rata-rata $`5`$ *seed* negatif pada kedua arah, CI melintasi nol; Tabel [tab:align](#tab:align)), konsisten dengan sumber sempit yang sulit menutupi ruang target lebih luas; dan (ii) pelatihan gabungan (*joint*) tetap menyisakan selisih (UNSW $`0{,}732`$ vs CIC $`0{,}912`$), menandakan sebagian kompleksitas UNSW sulit direpresentasikan oleh $`9`$ fitur irisan meskipun kedua domain terlihat saat pelatihan. Asimetri ini karena itu merupakan properti struktural pasangan dataset, bukan artefak metode.

##### Bukti kuantitatif dispersi domain.

Agar klaim asimetri tidak sekadar mengutip spesifikasi generator IXIA, kami mengukurnya secara langsung. Untuk ke-9 fitur SFM, kami menghitung *variansi* pada ruang $`z`$-score gabungan (agar skala setara antar-domain) dan *entropi Shannon* histogram (log1p, 30 bin) pada masing-masing dataset (Tabel [tab:complexity](#tab:complexity), dihitung atas $`1{,}62`$ juta alir CIC dan $`175{.}341`$ alir UNSW). Hasilnya jelas: **variansi fitur rata-rata UNSW $`3{,}64`$ versus CIC $`0{,}68`$** — sekitar $`5{,}3\times`$ lebih besar — menunjukkan bahwa distribusi UNSW jauh lebih *tersebar* (*dispersi/ heterogenitas* lebih besar) pada ruang fitur SFM bersama. Perlu dicatat: dispersi yang lebih besar pada representasi terpilih ini *tidak* serta-merta berarti kompleksitas semantik jaringan yang lebih tinggi secara universal; ia mengukur sebaran pada ruang fitur yang diamati. Kenaikan variansi terkonsentrasi pada fitur *laju* dan *ukuran paket* (`Flow Byts/s` $`0{,}003\rightarrow 9{,}0`$; `Bwd Pkts/s` $`0{,}01\rightarrow 9{,}5`$; `Fwd Pkt Len Mean` $`0{,}45\rightarrow 5{,}23`$), yakni dimensi yang paling banyak divariasikan oleh generator serangan UNSW. Entropi rata-rata relatif setara ($`3{,}26`$ CIC vs $`3{,}01`$ UNSW), menandakan perbedaan bukan pada *kemerataan* okupansi bin melainkan pada *rentang* nilai yang jauh lebih lebar — konsisten dengan sebaran yang lebih heterogen. Temuan ini *dapat menjelaskan* arah asimetri: memindahkan model dari domain ber-variansi rendah (CIC) ke domain ber-variansi tinggi (UNSW) menuntut menutupi mode-mode distribusi yang tak pernah dilihat model sumber, sehingga secara inheren lebih sulit — secara konseptual selaras dengan diskrepansi distribusi yang lebih besar pada arah tersebut (lih. Persamaan <a href="#eq:bendavid" data-reference-type="eqref" data-reference="eq:bendavid">[eq:bendavid]</a> sebagai motivasi).

<div id="tab:complexity">

<table>
<caption>Kuantifikasi dispersi/heterogenitas domain: variansi (ruang <span class="math inline"><em>z</em></span> gabungan) dan entropi Shannon per fitur SFM. Variansi UNSW jauh lebih tinggi (rata-rata <span class="math inline">3, 64</span> vs <span class="math inline">0, 68</span>), menunjukkan dispersi/heterogenitas UNSW yang lebih besar pada ruang fitur SFM (bukan klaim kompleksitas semantik universal).</caption>
<thead>
<tr>
<th style="text-align: left;">Fitur SFM</th>
<th colspan="2" style="text-align: center;">Variansi (<span class="math inline"><em>z</em></span>)</th>
<th colspan="2" style="text-align: center;">Entropi (bit)</th>
</tr>
</thead>
<tbody>
<tr>
<td style="text-align: left;"><span>2-3</span>(lr)<span>4-5</span></td>
<td style="text-align: right;">CIC</td>
<td style="text-align: right;">UNSW</td>
<td style="text-align: right;">CIC</td>
<td style="text-align: right;">UNSW</td>
</tr>
<tr>
<td style="text-align: left;"><code>Flow Duration</code></td>
<td style="text-align: right;"><span class="math inline">1, 11</span></td>
<td style="text-align: right;"><span class="math inline">0, 00</span></td>
<td style="text-align: right;"><span class="math inline">4, 60</span></td>
<td style="text-align: right;"><span class="math inline">2, 36</span></td>
</tr>
<tr>
<td style="text-align: left;"><code>Tot Fwd Pkts</code></td>
<td style="text-align: right;"><span class="math inline">1, 11</span></td>
<td style="text-align: right;"><span class="math inline">0, 01</span></td>
<td style="text-align: right;"><span class="math inline">2, 34</span></td>
<td style="text-align: right;"><span class="math inline">2, 65</span></td>
</tr>
<tr>
<td style="text-align: left;"><code>Tot Bwd Pkts</code></td>
<td style="text-align: right;"><span class="math inline">1, 05</span></td>
<td style="text-align: right;"><span class="math inline">0, 51</span></td>
<td style="text-align: right;"><span class="math inline">2, 71</span></td>
<td style="text-align: right;"><span class="math inline">2, 75</span></td>
</tr>
<tr>
<td style="text-align: left;"><code>TotLen Fwd Pkts</code></td>
<td style="text-align: right;"><span class="math inline">0, 47</span></td>
<td style="text-align: right;"><span class="math inline">5, 90</span></td>
<td style="text-align: right;"><span class="math inline">3, 07</span></td>
<td style="text-align: right;"><span class="math inline">3, 42</span></td>
</tr>
<tr>
<td style="text-align: left;"><code>TotLen Bwd Pkts</code></td>
<td style="text-align: right;"><span class="math inline">1, 06</span></td>
<td style="text-align: right;"><span class="math inline">0, 42</span></td>
<td style="text-align: right;"><span class="math inline">2, 95</span></td>
<td style="text-align: right;"><span class="math inline">2, 78</span></td>
</tr>
<tr>
<td style="text-align: left;"><code>Fwd Pkt Len Mean</code></td>
<td style="text-align: right;"><span class="math inline">0, 45</span></td>
<td style="text-align: right;"><span class="math inline">5, 23</span></td>
<td style="text-align: right;"><span class="math inline">3, 14</span></td>
<td style="text-align: right;"><span class="math inline">3, 49</span></td>
</tr>
<tr>
<td style="text-align: left;"><code>Bwd Pkt Len Mean</code></td>
<td style="text-align: right;"><span class="math inline">0, 87</span></td>
<td style="text-align: right;"><span class="math inline">2, 17</span></td>
<td style="text-align: right;"><span class="math inline">3, 10</span></td>
<td style="text-align: right;"><span class="math inline">2, 69</span></td>
</tr>
<tr>
<td style="text-align: left;"><code>Flow Byts/s</code></td>
<td style="text-align: right;"><span class="math inline">0, 00</span></td>
<td style="text-align: right;"><span class="math inline">9, 00</span></td>
<td style="text-align: right;"><span class="math inline">3, 63</span></td>
<td style="text-align: right;"><span class="math inline">3, 87</span></td>
</tr>
<tr>
<td style="text-align: left;"><code>Bwd Pkts/s</code></td>
<td style="text-align: right;"><span class="math inline">0, 01</span></td>
<td style="text-align: right;"><span class="math inline">9, 50</span></td>
<td style="text-align: right;"><span class="math inline">3, 74</span></td>
<td style="text-align: right;"><span class="math inline">3, 06</span></td>
</tr>
<tr>
<td style="text-align: left;"><strong>Rata-rata</strong></td>
<td style="text-align: right;"><span class="math inline"><strong>0</strong><strong>,</strong> <strong>68</strong></span></td>
<td style="text-align: right;"><span class="math inline"><strong>3</strong><strong>,</strong> <strong>64</strong></span></td>
<td style="text-align: right;"><span class="math inline">3, 26</span></td>
<td style="text-align: right;"><span class="math inline">3, 01</span></td>
</tr>
</tbody>
</table>

</div>

##### Keterbatasan.

Asimetri arah CIC$`\rightarrow`$UNSW ($`\sim 0{,}65`$–$`0{,}70`$) vs UNSW$`\rightarrow`$CIC ($`\sim 0{,}91`$) belum sepenuhnya teratasi (dianalisis pada §[sec:asymmetry](#sec:asymmetry)). Evaluasi masih terbatas pada tugas biner. Penggunaan model tunggal XGBoost adalah *pilihan desain* yang disengaja demi efisiensi *edge* (§[sec:edge](#sec:edge)), bukan sekadar keterbatasan; eksplorasi *ensemble* robust ditinggalkan sebagai arah lanjutan yang harus tetap mempertimbangkan anggaran komputasi penyebaran.

##### Dari biner menuju adaptasi multi-kelas.

Evaluasi kami sengaja dibuat biner (serangan vs. benign) untuk mengisolasi variabel generalisasi lintas-jaringan pada dua dataset yang *taksonomi serangannya berbeda* (14 jenis serangan di CIC vs. sembilan kelas di UNSW), sehingga ruang label multi-kelas bersama tidak sepele untuk didefinisikan. Meski demikian, adaptasi *few-shot* multi-kelas secara substansial lebih sulit karena tiga hal. Pertama, di bawah kalibrasi *few-shot* dukungan *per-kategori* menjadi sangat tipis: anggaran $`1\%`$ label target yang cukup untuk kelas serangan biner bisa hanya menyisakan segelintir — atau nol — sampel untuk kategori langka, sehingga sinyal kalibrasi didominasi kategori yang sering muncul. Kedua, pergeseran distribusi residual bersifat *bergantung kategori*. Ketiga, batas Ben-David (Pers. <a href="#eq:bendavid" data-reference-type="eqref" data-reference="eq:bendavid">[eq:bendavid]</a>) berlaku per sub-masalah biner; dekomposisi *one-vs-rest* mewarisi suku diskrepansi per-kelas $`d_{\mathcal{H}\Delta\mathcal{H}}`$ dan galat ideal $`\lambda^\ast`$, dan kelas terburuk mendominasi galat multi-kelas keseluruhan.

Untuk mengonkretkan poin kedua, kami menghitung *matriks pergeseran fitur per-kategori* lintas kedua dataset. Untuk tiap dataset kami memulihkan taksonomi serangan aslinya (label CIC tersimpan pada CSV mentah; UNSW menyediakan `attack_cat`), mengelompokkan label ke kategori kasar yang sepadan, menstandardisasi kesembilan fitur SFM per-dataset, lalu mengukur jarak Wasserstein $`W_1`$ tiap kategori serangan terhadap trafik benign-nya sendiri. Tabel [tab:catshift](#tab:catshift) dan Gambar [fig:catshift](#fig:catshift) melaporkan hasilnya.

<div id="tab:catshift">

| Data | Kategori | $`n`$ | <span class="smallcaps">Rata</span> | Fitur utama | $`W_1`$ | Fitur ke-2 |
|:---|:---|---:|---:|---:|---:|---:|
| CIC | DDoS | 126.389 | 0,182 | fwd_mean | **0,702** | dst_load (0,42) |
| CIC | DoS | 65.426 | 0,270 | dst_load | **0,806** | fwd_mean (0,78) |
| CIC | BruteForce | 38.174 | 0,554 | dst_load | **3,631** | fwd_mean (0,59) |
| CIC | Botnet | 28.618 | 0,158 | bwd_mean | **0,657** | fwd_mean (0,53) |
| CIC | Infiltration | 16.047 | 0,101 | dst_load | **0,392** | fwd_mean (0,30) |
| UNSW | DoS | 4.086 | 0,269 | duration | **0,294** | bwd_pkts (0,27) |
| UNSW | Exploits | 11.125 | 0,151 | fwd_bytes | **0,172** | duration (0,14) |
| UNSW | Generic | 18.860 | 0,273 | bwd_mean | **0,674** | src_load (0,44) |
| UNSW | Fuzzers | 6.048 | 0,225 | bwd_mean | **0,575** | src_load (0,38) |
| UNSW | Recon | 3.494 | 0,220 | bwd_mean | **0,620** | src_load (0,26) |

Matriks pergeseran fitur per-kategori ($`W_1`$ ke benign, sembilan fitur SFM ter-standardisasi $`z`$ per-dataset). Makin besar = makin jauh dari benign. Kolom <span class="smallcaps">Rata</span> me-rata-rata kesembilan fitur; tebal menandai fitur paling bergeser per baris. Kategori dengan $`<200`$ aliran diabaikan.

</div>

<figure id="fig:catshift" data-latex-placement="h">
<img src="figure-q1/fig_category_shift_matrix.png" style="width:92.0%" />
<figcaption>Matriks pergeseran fitur per-kategori, lintas-dataset (<span class="math inline"><em>W</em><sub>1</sub></span> ke benign). Tiap baris satu kategori serangan dari CIC atau UNSW; tiap kolom satu dari sembilan fitur SFM. Pola panas jelas tak-seragam, baik antar-fitur dalam satu kategori maupun antar-dataset untuk kategori yang nominalnya sepadan.</figcaption>
</figure>

Dua pengamatan menegaskan argumen kualitatif di atas. (i) Fitur pendorong pergeseran bersifat *spesifik-kategori*: CIC BruteForce didominasi fitur laju-tujuan ($`W_1\!=\!3{,}63`$, jauh di atas sel mana pun), sedangkan CIC DDoS didorong rata-rata panjang paket maju dan Botnet oleh rata-rata mundur — jadi tak ada satu penyelarasan fitur yang melayani semua kategori. (ii) Kategori yang nominalnya sepadan bergeser *berbeda antar-jaringan*: CIC DoS dan UNSW DoS punya rata-rata pergeseran hampir identik ($`0{,}270`$ vs $`0{,}269`$) namun terkonsentrasi pada fitur berbeda (laju-tujuan untuk CIC vs. durasi aliran dan cacah paket untuk UNSW), sehingga kalibrasi yang disetel pada DoS satu jaringan belum tentu bertransfer ke jaringan lain. Ini secara empiris menegaskan mengapa *penganggaran few-shot sadar-kelas* — bukan kalibrasi global tunggal — dibutuhkan untuk penyebaran multi-kelas lintas-jaringan yang ketat, yang kami kembangkan pada kerja mendatang.

## Kesimpulan dan Kerja Mendatang

<a id="sec:conclusion"></a>

Kami menyajikan studi lintas-jaringan yang sistematis pada pasangan CSE-CIC-IDS2018 dan UNSW-NB15. *Semantic Feature Mapping* yang tervalidasi memungkinkan pelatihan lintas-dataset; bukti gabungan mengindikasikan bahwa celah generalisasi *terutama dikontribusikan* oleh *distribution shift* pada ruang fitur bersama (bukan ketiadaan informasi diskriminatif pada fitur irisan), sementara perbedaan distribusi kelas-kondisional dan taksonomi label turut berkontribusi; celah ini dapat ditutup dengan kalibrasi berbiaya-rendah ($`1\%`$ label target) atau *supervised cross-dataset mixup* berbasis label *train* target, dengan konfirmasi pada trafik nyata AWS melalui kalibrasi *few-shot* (besaran manfaatnya bergantung protokol evaluasi; lihat §[sec:rt-robust](#sec:rt-robust)).

##### Ringkasan validasi trafik nyata (AWS).

Eksperimen cloud memberi tiga kesimpulan yang konsisten. *Pertama*, pada trafik benign-saja detektor *tenang dan stabil*: *False Alarm Rate* tetap di bawah $`0{,}5\%`$ dan tidak menyimpang seiring durasi observasi ($`0{,}00\%`$ pada 3 menit $`\rightarrow`$ $`0{,}38\%`$ pada 1 jam $`\rightarrow`$ $`0{,}42\%`$ pada $`22{.}644`$ alir benign selama 6 jam), yang sekaligus menepis dugaan *bug* satuan/skala (yang khasnya melonjakkan FAR ke $`\approx 100\%`$). *Kedua*, *keunggulan benchmark tidak mentransfer secara zero-shot*: model yang unggul di dataset publik gagal mendeteksi serangan AWS nyata (MCC $`\approx 0`$; $`-0{,}22`$ untuk sumber CIC), dan analisis tiga-domain mengaitkannya pada *distribution shift* yang terukur (akurasi domain-classifier $`\approx 0{,}99`$ antar CIC/UNSW/AWS), terkonsentrasi pada fitur laju (`src_load`/`dst_load`) dan ukuran paket balik (`bwd_mean`) — bukan pada kesalahan fitur atau satuan. *Ketiga*, pergeseran itu *memerlukan pelabelan domain-target yang terbatas*: hanya $`1\%`$ label AWS ($`\sim`$$`107`$ alir) menaikkan MCC dari $`\approx 0`$ ke $`0{,}49`$, dan $`10`$–$`20\%`$ mencapai $`\sim 0{,}59`$, setara model yang dilatih penuh pada AWS ($`0{,}598`$). Singkatnya, SFM plus kalibrasi *few-shot* bekerja pada trafik cloud nyata, dan resep ini dapat diulang di tiap lingkungan baru dengan biaya pelabelan minimal; kami memakai MCC sebagai metrik utama karena AWS-test $`\approx 99\%`$ serangan, di mana F1 akan menyesatkan (tampak tinggi). *Catatan ketahanan:* angka pemulihan ini memakai *split* tingkat-*flow*; di bawah *split* tingkat-episode yang lebih ketat (§[sec:rt-robust](#sec:rt-robust)) pola pemulihan tidak seuniversal — untuk episode *DDoS*, model sumber-UNSW bahkan sudah *zero-shot* kuat (MCC $`0{,}58`$) — sehingga besaran manfaat *few-shot* di lapangan bergantung karakteristik episode dan protokol evaluasi.

##### Desain skenario pengujian *real-traffic*.

Agar pembaca memahami ragam percobaan, kami jelaskan asal-usul skenario. Skenario serangan pada fase deteksi mengikuti urutan *benign* $`\rightarrow`$ *SSH brute-force* $`\rightarrow`$ *Slowloris* $`\rightarrow`$ *SYN flood* $`\rightarrow`$ *benign*. Ide skenario dipilih dengan dua pertimbangan sekaligus. *Pertama, selaras secara kategori serangan* dengan ruang label yang dikenal model: brute-force, *denial-of-service* (Slowloris), dan *flooding* (SYN) memiliki padanan pada kategori UNSW-NB15 (mis. *DoS*, aktivitas *Exploits*/brute-force, *Generic*), sehingga evaluasi MCC/F1 bermakna; skenario ini juga sengaja *mereplikasi pola percobaan paper NIDS pertama* demi keterbandingan (*comparability*) antar-studi. *Kedua, sengaja berbeda dari kondisi pembangkitan dataset* pada aspek lingkungan: dataset UNSW-NB15 dibangkitkan generator perangkat keras (IXIA PerfectStorm, 2015), sedangkan pengujian ini adalah trafik nyata di AWS EC2 (perkakas serangan asli: `hydra`, `slowloris`, `nping`) yang diekstraksi dengan NFStream—berbeda tahun, topologi, dan alat ekstraksi. Perbedaan yang disengaja inilah yang menguji ketiga gap secara realistis (generalisasi lintas-jaringan dan *feature-extractor mismatch*), bukan sekadar mengonfirmasi diri sendiri. Fase FAR sepenuhnya *benign* (tanpa serangan) untuk mengukur *False Alarm Rate* pada trafik normal dunia nyata.

##### Validasi *real-traffic* bertahap (AWS, multi-durasi).

Sebagai validasi kesiapan penyebaran, NIDS di-*deploy* pada trafik nyata di AWS dan FAR diukur pada **durasi observasi yang bertambah bertahap**. Pada versi ini kami melaporkan *evaluasi multi-durasi awal* **3 menit $`\rightarrow`$ 1 jam $`\rightarrow`$ 6 jam**; tahap **24 jam** (satu siklus harian penuh) dan eskalasi **3 hari $`\rightarrow`$ 7 hari** (variasi hari kerja/akhir pekan) *direncanakan* sebagai lanjutan. Tujuan pentahapan ini bukan sekadar validasi teknis, melainkan *membandingkan FAR antar-durasi*: FAR agregat yang rendah dan konsisten pada durasi yang telah diukur *memberikan bukti* bahwa hasil bukan artefak *snapshot* sangat pendek, meski belum menegakkan klaim operasi kontinu berhari-hari. Gambar [fig:deploy](#fig:deploy) menyajikan arsitektur yang dipakai di semua durasi: trafik ditangkap pada antarmuka sensor (EC2 + NFStream), fitur *flow* diekstraksi, diselaraskan via SFM dan *z-score* (memakai parameter latih *offline*), lalu diinferensikan oleh model XGBoost ringan untuk deteksi *real-time* sekaligus pencatatan FAR.

<div id="tab:far">

| Durasi observasi | Total *flow* benign | *False alarm* | FAR (%) | CI $`95\%`$ (%) |
|:---|---:|---:|---:|:--:|
| S0 (uji-asap, $`\sim`$<!-- -->3 menit) | $`203`$ | $`0`$ | $`0{,}0000`$ | $`[0{,}00,\,1{,}86]`$ |
| D1 (1 jam) | $`3687`$ | $`14`$ | $`0{,}3797`$ | $`[0{,}23,\,0{,}64]`$ |
| D2 (6 jam) | $`22{.}644`$ | $`94`$ | $`0{,}4152`$ | $`[0{,}34,\,0{,}51]`$ |

Perbandingan FAR antar-durasi observasi (deployment AWS, trafik normal). Infrastruktur identik; hanya durasi capture berbeda. Angka berasal dari eksekusi nyata (`far_log.jsonl`). Selang kepercayaan $`95\%`$ dihitung dengan metode *Wilson score* untuk proporsi.

</div>

Tabel [tab:far](#tab:far) diisi dari log *deployment* nyata (`far_log.jsonl`). FAR tetap *rendah dan stabil* seiring bertambahnya durasi observasi (S0 $`0{,}00\%`$ $`\rightarrow`$ D1 $`0{,}38\%`$ $`\rightarrow`$ D2 $`0{,}42\%`$ pada $`22{.}644`$ alir benign), *memberikan bukti* bahwa hasil tidak semata-mata berasal dari *snapshot* yang sangat pendek (walau belum menegakkan klaim operasi kontinu berhari-hari). Selang kepercayaan *Wilson* $`95\%`$ (Tabel [tab:far](#tab:far)) saling tumpang-tindih antar-durasi dan seluruhnya berada di bawah $`0{,}7\%`$, menegaskan stabilitas FAR pada durasi yang telah diukur. Nilai FAR $`<0{,}5\%`$ ini juga menepis dugaan *bug* satuan/skala (yang khasnya melonjakkan FAR ke $`\approx 100\%`$). Perpanjangan jendela observasi ke operasi kontinu multi-hari menjadi bagian kampanye *real-traffic* lanjutan kami (Bagian [sec:conclusion](#sec:conclusion)).

##### Ketahanan adversarial dan evasion (arah lanjutan).

Makalah ini sengaja *membatasi ruang lingkup* pada generalisasi lintas-jaringan dan kalibrasi domain, serta *tidak* membahas ketahanan terhadap serangan *adversarial*/*evasion*. Alasannya, keduanya adalah persoalan yang *terpisah secara empiris* dari generalisasi lintas-jaringan: dalam eksperimen pendahuluan kami, *adversarial training* memperbaiki ketahanan *evasion* di dalam-jaringan namun *tidak* menutup celah lintas-jaringan — menegaskan bahwa *adversarial-robustness* dan *cross-network robustness* menuntut solusi berbeda. Karena itu, evaluasi ketahanan yang menyeluruh — meliputi *functional-preserving evasion* (serangan yang menjaga validitas protokol) dan *adaptive white-box* (penyerang yang mengetahui model pertahanan) — kami tetapkan sebagai **arah lanjutan** yang akan dilaporkan pada studi terpisah, di atas fondasi SFM dan kalibrasi domain yang divalidasi di sini. Setelah memperluas studi ke klasifikasi multi-kelas in-domain (Bagian [sec:multiclass](#sec:multiclass)), arah lanjutan lain: (i) *deteksi multi-kelas pada trafik cloud nyata* dengan label per-kategori dari timeline serangan dan penganggaran *few-shot* sadar-kelas untuk kategori langka; (ii) *adaptasi online/streaming berkelanjutan* dengan deteksi *concept drift* agar model mengalibrasi diri sepanjang penyebaran multi-hari tanpa latih-ulang penuh; (iii) *ensemble* robust dan adaptasi domain lebih kuat untuk asimetri arah.

<figure id="fig:deploy" data-latex-placement="h">
<img src="figure-q1/fig6_deployment_blueprint.png" style="width:98.0%" />
<figcaption>Arsitektur penyebaran di AWS untuk validasi FAR <em>real-traffic</em>: pipeline sensor<span class="math inline">→</span>SFM<span class="math inline">→</span>XGBoost robust. Percobaan dijalankan bertahap 1 jam <span class="math inline">→</span> 6 jam <span class="math inline">→</span> 24 jam, dapat diperpanjang ke multi-hari (3–7 hari).</figcaption>
</figure>

## Ketersediaan Kode dan Data

Implementasi *Semantic Feature Mapping* (SFM), skrip validasi pemetaan fitur, *notebook* eksperimen (baseline lintas-dataset, CORAL, *joint*, few-shot, mixup, analisis Wasserstein, dan pipeline validasi AWS), berkas konfigurasi, serta berkas hasil ringkas ($`*.json`$ — termasuk metrik mentah tiap eksperimen) tersedia publik di <https://github.com/heroyudo-gmail/kiro-ssh> (subfolder `unswnb-15/`). Repositori memuat kode pemetaan SFM beserta ambang validasi statistik sehingga pemetaan dapat direproduksi dan diperiksa ulang. Dataset *benchmark* (CSE-CIC-IDS2018, UNSW-NB15) tidak disertakan karena lisensi dan ukuran, namun tersedia dari sumber resmi masing-masing; tangkapan trafik AWS dan berkas fitur turunannya disertakan dalam bentuk ringkas agar hasil dapat ditelusuri.

## Pernyataan Etika

Seluruh trafik serangan dibangkitkan di dalam *lingkungan cloud terisolasi milik sendiri* (AWS, *Virtual Private Cloud* khusus pada region `ap-southeast-1`) yang kami kendalikan penuh. Serangan (*SSH brute-force*, Slowloris, SYN/HTTP/UDP *flood*) diarahkan *hanya* ke mesin korban milik kami sendiri di dalam VPC tersebut; tidak ada sistem pihak ketiga, layanan publik, atau pengguna nyata yang menjadi sasaran atau terdampak. Trafik *benign* dibangkitkan secara sintetik oleh mesin kami (permintaan HTTP lokal, pencarian DNS, unduhan kecil) dan *tidak* memuat data pribadi atau lalu-lintas pengguna nyata. Perkakas serangan yang dipakai (`hydra`, `slowloris`, `nping`) bersifat sumber-terbuka dan lazim dalam riset keamanan; kami memakainya semata untuk mengukur perilaku detektor pada trafik terkontrol. Dengan demikian eksperimen tidak menimbulkan risiko terhadap pihak lain dan mematuhi prinsip riset keamanan yang bertanggung jawab.

## Daftar Pustaka

\[1\] F. Cremer, B. Sheehan, M. Fortmann, A. N. Kia, M. Mullins, F. Murphy, and S. Materne, “Cyber risk and cybersecurity: A systematic review of data availability,” *Geneva Papers Risk Insurance — Issues Pract.*, vol. 47, no. 3, pp. 698–736, 2022.

\[2\] J. M. Torres, C. I. Comesaña, and P. J. García-Nieto, “Machine learning techniques applied to cybersecurity,” *Int. J. Mach. Learn. Cybern.*, vol. 10, no. 10, pp. 2823–2836, 2019.

\[3\] I. H. Sarker, A. S. M. Kayes, S. Badsha, H. Alqahtani, P. Watters, and A. Ng, “Cybersecurity data science: An overview from machine learning perspective,” *J. Big Data*, vol. 7, no. 1, pp. 1–29, 2020.

\[4\] A. Khraisat, I. Gondal, P. Vamplew, and J. Kamruzzaman, “Survey of intrusion detection systems: Techniques, datasets and challenges,” *Cybersecurity*, vol. 2, no. 1, pp. 1–22, 2019.

\[5\] A. L. Buczak and E. Guven, “A survey of data mining and machine learning methods for cyber security intrusion detection,” *IEEE Commun. Surveys Tuts.*, vol. 18, no. 2, pp. 1153–1176, 2016.

\[6\] M. H. Bhuyan, D. K. Bhattacharyya, and J. K. Kalita, “Network anomaly detection: Methods, systems and tools,” *IEEE Commun. Surveys Tuts.*, vol. 16, no. 1, pp. 303–336, 2014.

\[7\] M. Tavallaee, E. Bagheri, W. Lu, and A. A. Ghorbani, “A detailed analysis of the KDD Cup 99 data set,” in *Proc. IEEE Symp. Computational Intelligence for Security and Defense Applications (CISDA)*, 2009, pp. 1–6.

\[8\] N. Moustafa and J. Slay, “UNSW-NB15: A comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set),” in *Proc. Military Communications and Information Systems Conf. (MilCIS)*, Canberra, Australia, 2015, pp. 1–6.

\[9\] N. Moustafa and J. Slay, “The evaluation of network anomaly detection systems: Statistical analysis of the UNSW-NB15 data set and the comparison with the KDD99 data set,” *Inf. Secur. J.*, vol. 25, no. 1–3, pp. 18–31, 2016.

\[10\] I. Sharafaldin, A. H. Lashkari, and A. A. Ghorbani, “Toward generating a new intrusion detection dataset and intrusion traffic characterization,” in *Proc. 4th Int. Conf. Information Systems Security and Privacy (ICISSP)*, Funchal, Portugal, 2018, pp. 108–116.

\[11\] I. Sharafaldin, A. H. Lashkari, S. Hakak, and A. A. Ghorbani, “Developing realistic distributed denial of service (DDoS) attack dataset and taxonomy,” in *Proc. Int. Carnahan Conf. Security Technology (ICCST)*, 2019, pp. 1–8.

\[12\] N. Koroniotis, N. Moustafa, E. Sitnikova, and B. Turnbull, “Towards the development of realistic botnet dataset for IoT networks,” *IEEE Access*, vol. 7, pp. 94529–94541, 2019.

\[13\] A. Alsaedi, N. Moustafa, Z. Tari, A. N. Mahmood, and A. Anwar, “TON_IoT telemetry dataset: A new generation dataset of IoT and IIoT for data-driven intrusion detection systems,” *IEEE Access*, vol. 8, pp. 165130–165150, 2020.

\[14\] E. C. P. Neto, S. Dadkhah, R. Ferreira, A. Zohourian, R. Lu, and A. A. Ghorbani, “CICIoT2023: A real-time dataset and benchmark for large-scale attacks in IoT environment,” *Sensors*, vol. 23, no. 13, art. 5941, 2023.

\[15\] M. Ring, S. Wunderlich, D. Scheuring, D. Landes, and A. Hotho, “A survey of network-based intrusion detection data sets,” *Comput. Secur.*, vol. 86, pp. 147–167, 2019.

\[16\] G. Engelen, V. Rimmer, and W. Joosen, “Troubleshooting an intrusion detection dataset: The CICIDS2017 case study,” in *Proc. IEEE Security and Privacy Workshops (SPW)*, 2021, pp. 7–12.

\[17\] A. Rosay, E. Cheval, F. Carlier, and P. Leroux, “Network intrusion detection: A comprehensive analysis of CIC-IDS2017,” in *Proc. 8th Int. Conf. Information Systems Security and Privacy (ICISSP)*, 2022, pp. 25–36.

\[18\] M. Lanvin, P.-F. Gimenez, Y. Han, F. Majorczyk, L. Mé, and É. Totel, “Errors in the CICIDS2017 dataset and the significant differences in detection performances it makes,” in *Proc. Int. Conf. Risks and Security of Internet and Systems (CRiSIS)*. Cham, Switzerland: Springer, 2022, pp. 18–33.

\[19\] L. Liu, G. Engelen, T. Lynar, D. Essam, and W. Joosen, “Error prevalence in NIDS datasets: A case study on CIC-IDS-2017 and CSE-CIC-IDS-2018,” in *Proc. IEEE Conf. Communications and Network Security (CNS)*, 2022, pp. 254–262.

\[20\] M. Catillo, A. Pecchia, and U. Villano, “Machine learning on public intrusion datasets: Academic hype or concrete advances in NIDS?” in *Proc. 53rd Annu. IEEE/IFIP Int. Conf. Dependable Systems and Networks (DSN-S)*, 2023, pp. 132–136.

\[21\] S. Layeghy, M. Gallagher, and M. Portmann, “Benchmarking the benchmark — Comparing synthetic and real-world network IDS datasets,” *J. Inf. Secur. Appl.*, vol. 80, art. 103689, 2024.

\[22\] M. Sarhan, S. Layeghy, and M. Portmann, “Towards a standard feature set for network intrusion detection system datasets,” *Mobile Netw. Appl.*, vol. 27, no. 1, pp. 357–370, 2022.

\[23\] M. Sarhan, S. Layeghy, N. Moustafa, and M. Portmann, “NetFlow datasets for machine learning-based network intrusion detection systems,” in *Big Data Technologies and Applications*. Cham, Switzerland: Springer, 2021, pp. 117–135.

\[24\] M. Cantone, C. Marrocco, and A. Bria, “Machine learning in network intrusion detection: A cross-dataset generalization study,” *IEEE Access*, vol. 12, pp. 144491–144509, 2024.

\[25\] L. D’Hooge, T. Wauters, B. Volckaert, and F. De Turck, “Inter-dataset generalization strength of supervised machine learning methods for intrusion detection,” *J. Inf. Secur. Appl.*, vol. 54, art. 102564, 2020.

\[26\] M. Verkerken, L. D’Hooge, T. Wauters, B. Volckaert, and F. De Turck, “Towards model generalization for intrusion detection: Unsupervised machine learning techniques,” *J. Netw. Syst. Manage.*, vol. 30, no. 1, pp. 1–25, 2022.

\[27\] S. I. Popoola, G. Gui, B. Adebisi, M. Hammoudeh, and H. Gacanin, “Federated deep learning for collaborative intrusion detection in heterogeneous networks,” in *Proc. IEEE 94th Vehicular Technology Conf. (VTC-Fall)*, 2021, pp. 1–6.

\[28\] G. de Carvalho Bertoli, L. A. Pereira Jr., O. Saotome, and A. L. dos Santos, “Generalizing intrusion detection for heterogeneous networks: A stacked-unsupervised federated learning approach,” *Comput. Secur.*, vol. 127, art. 103106, 2023.

\[29\] S. Agrawal, S. Sarkar, O. Aouedi, G. Yenduri, K. Piamrat, M. Alazab, S. Bhattacharya, P. K. R. Maddikunta, and T. R. Gadekallu, “Federated learning for intrusion detection system: Concepts, challenges and future directions,” *Comput. Commun.*, vol. 195, pp. 346–361, 2022.

\[30\] J. Wang, K. Yang, and M. Li, “NIDS-FGPA: A federated learning network intrusion detection algorithm based on secure aggregation of gradient similarity models,” *PLoS ONE*, vol. 19, no. 10, art. e0308639, 2024.

\[31\] T. Chen and C. Guestrin, “XGBoost: A scalable tree boosting system,” in *Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining (KDD)*, San Francisco, CA, USA, 2016, pp. 785–794.

\[32\] A. Husain, A. Salem, C. Jim, and G. Dimitoglou, “Development of an efficient network intrusion detection model using extreme gradient boosting (XGBoost) on the UNSW-NB15 dataset,” in *Proc. IEEE Int. Symp. Signal Processing and Information Technology (ISSPIT)*, 2019, pp. 1–7.

\[33\] Y. Zhou, G. Cheng, S. Jiang, and M. Dai, “Building an efficient intrusion detection system based on feature selection and ensemble classifier,” *Comput. Netw.*, vol. 174, art. 107247, 2020.

\[34\] N. Shone, T. N. Ngoc, V. D. Phai, and Q. Shi, “A deep learning approach to network intrusion detection,” *IEEE Trans. Emerg. Topics Comput. Intell.*, vol. 2, no. 1, pp. 41–50, 2018.

\[35\] H. Liu and B. Lang, “Machine learning and deep learning methods for intrusion detection systems: A survey,” *Appl. Sci.*, vol. 9, no. 20, art. 4396, 2019.

\[36\] S. Mahdavifar and A. A. Ghorbani, “Application of deep learning to cybersecurity: A survey,” *Neurocomputing*, vol. 347, pp. 149–176, 2019.

\[37\] Z. Wu, H. Zhang, P. Wang, and Z. Sun, “RTIDS: A robust transformer-based approach for intrusion detection system,” *IEEE Access*, vol. 10, pp. 64375–64387, 2022.

\[38\] G. Duan, H. Lv, H. Wang, and G. Feng, “Application of a dynamic line graph neural network for intrusion detection with semisupervised learning,” *IEEE Trans. Inf. Forensics Security*, vol. 18, pp. 699–714, 2023.

\[39\] S. Ben-David, J. Blitzer, K. Crammer, A. Kulesza, F. Pereira, and J. W. Vaughan, “A theory of learning from different domains,” *Mach. Learn.*, vol. 79, no. 1–2, pp. 151–175, 2010.

\[40\] B. Sun, J. Feng, and K. Saenko, “Return of frustratingly easy domain adaptation,” in *Proc. 30th AAAI Conf. Artificial Intelligence (AAAI)*, Phoenix, AZ, USA, 2016, pp. 2058–2065.

\[41\] S. Layeghy, M. Baktashmotlagh, and M. Portmann, “DI-NIDS: Domain invariant network intrusion detection system,” *Knowledge-Based Systems*, vol. 273, art. 110626, 2023.

\[42\] S. Layeghy and M. Portmann, “On generalisability of machine learning-based network intrusion detection systems,” *arXiv:2205.04112*, 2022.

\[43\] Y. Yang, H. Wang, and Z. Yuan, “A network intrusion detection method based on domain confusion,” *Electronics*, vol. 12, no. 5, art. 1255, 2023.

\[44\] Q. Wang, H. Liu, M. Zhang, Y. Cheng, and B. Zhang, “A domain adaptation network intrusion detection algorithm based on class-balanced knowledge transfer and multi-structure domain alignment,” *Cluster Computing*, 2026, doi:10.1007/s10586-026-06374-5.

\[45\] C. Xu, Y. Zhan, G. Chen, Z. Wang, S. Liu, and W. Hu, “Elevated few-shot network intrusion detection via self-attention mechanisms and iterative refinement,” *PLoS ONE*, vol. 20, no. 1, art. e0317713, 2025.

\[46\] C. Szegedy, W. Zaremba, I. Sutskever, J. Bruna, D. Erhan, I. Goodfellow, and R. Fergus, “Intriguing properties of neural networks,” in *Proc. Int. Conf. Learning Representations (ICLR)*, 2014.

\[47\] I. J. Goodfellow, J. Shlens, and C. Szegedy, “Explaining and harnessing adversarial examples,” in *Proc. Int. Conf. Learning Representations (ICLR)*, 2015.

\[48\] A. Mądry, A. Makelov, L. Schmidt, D. Tsipras, and A. Vladu, “Towards deep learning models resistant to adversarial attacks,” in *Proc. Int. Conf. Learning Representations (ICLR)*, 2018.

\[49\] K. Simonyan, A. Vedaldi, and A. Zisserman, “Deep inside convolutional networks: Visualising image classification models and saliency maps,” in *Workshop at Int. Conf. Learning Representations (ICLR)*, 2014.

\[50\] A. Athalye, N. Carlini, and D. Wagner, “Obfuscated gradients give a false sense of security: Circumventing defenses to adversarial examples,” in *Proc. 35th Int. Conf. Machine Learning (ICML)*, Stockholm, Sweden, 2018, pp. 274–283.

\[51\] F. Tramèr, N. Carlini, W. Brendel, and A. Mądry, “On adaptive attacks to adversarial example defenses,” in *Proc. 34th Conf. Neural Information Processing Systems (NeurIPS)*, Vancouver, Canada, 2020, pp. 1633–1645.

\[52\] I. Goodfellow, J. Pouget-Abadie, M. Mirza, B. Xu, D. Warde-Farley, S. Ozair, A. Courville, and Y. Bengio, “Generative adversarial nets,” in *Advances in Neural Information Processing Systems (NeurIPS)*, 2014, pp. 2672–2680.

\[53\] M. Mirza and S. Osindero, “Conditional generative adversarial nets,” *arXiv:1411.1784*, 2014.

\[54\] M. Arjovsky, S. Chintala, and L. Bottou, “Wasserstein GAN,” *arXiv:1701.07875*, 2017.

\[55\] A. Radford, L. Metz, and S. Chintala, “Unsupervised representation learning with deep convolutional generative adversarial networks,” *arXiv:1511.06434*, 2015.

\[56\] H. Zhang, I. Goodfellow, D. Metaxas, and A. Odena, “Self-attention generative adversarial networks,” in *Proc. 36th Int. Conf. Machine Learning (ICML)*, PMLR, vol. 97, 2019, pp. 7354–7363.

\[57\] A. Odena, C. Olah, and J. Shlens, “Conditional image synthesis with auxiliary classifier GANs,” in *Proc. 34th Int. Conf. Machine Learning (ICML)*, PMLR, vol. 70, 2017, pp. 2642–2651.

\[58\] L. Xu, M. Skoularidou, A. Cuesta-Infante, and K. Veeramachaneni, “Modeling tabular data using conditional GAN,” in *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 32, 2019.

\[59\] M. Alauthman, N. Aslam, A. Al-Qerem, A. Aldweesh, and P. Sureephong, “Generative adversarial networks for intrusion detection systems: A comprehensive survey of applications, challenges, and research directions,” *Arabian J. Sci. Eng.*, vol. 51, pp. 179–203, 2026.

\[60\] M. Al-Ajlan and M. Ykhlef, “A review of generative adversarial networks for intrusion detection systems: Advances, challenges, and future directions,” *Comput. Mater. Continua*, vol. 81, no. 2, pp. 2053–2076, 2024.

\[61\] A. Dunmore, J. Jang-Jaccard, F. Sabrina, and J. Kwak, “Generative adversarial networks for malware detection: A survey,” *arXiv:2302.08558*, 2023.

\[62\] G. Aceto, F. Giampaolo, C. Guida, S. Izzo, A. Pescapè, F. Piccialli, and E. Prezioso, “Synthetic and privacy-preserving traffic trace generation using generative AI models for training network intrusion detection systems,” *J. Netw. Comput. Appl.*, vol. 229, art. 103926, 2024.

\[63\] V. Kumar and D. Sinha, “Synthetic attack data generation model applying generative adversarial network for intrusion detection,” *Comput. Secur.*, vol. 125, art. 103054, 2023.

\[64\] X. Zhao, K. W. Fok, and V. L. L. Thing, “Enhancing network intrusion detection performance using generative adversarial networks,” *Comput. Secur.*, vol. 145, art. 104005, 2024.

\[65\] H. Ding, Y. Sun, N. Huang, Z. Shen, and X. Cui, “TMG-GAN: Generative adversarial networks-based imbalanced learning for network intrusion detection,” *IEEE Trans. Inf. Forensics Security*, vol. 19, pp. 1156–1167, 2024.

\[66\] Y. Yang, X. Liu, D. Wang, Q. Sui, C. Yang, H. Li, Y. Li, and T. Luan, “A CE-GAN based approach to address data imbalance in network intrusion detection systems,” *Sci. Rep.*, vol. 15, no. 1, art. 7916, 2025.

\[67\] B. A. Alabsi, M. Anbar, and S. D. A. Rihan, “Conditional tabular generative adversarial based intrusion detection system for detecting DDoS and DoS attacks on the internet of things networks,” *Sensors*, vol. 23, no. 12, art. 5644, 2023.

\[68\] P. F. de Araujo-Filho, M. Naili, G. Kaddoum, E. T. Fapi, and Z. Zhu, “Unsupervised GAN-based intrusion detection system using temporal convolutional networks and self-attention,” *IEEE Trans. Netw. Serv. Manage.*, vol. 20, no. 4, pp. 4951–4963, 2023.

\[69\] C. Park, J. Lee, Y. Kim, J.-G. Park, H. Kim, and D. Hong, “An enhanced AI-based network intrusion detection system using generative adversarial networks,” *IEEE Internet Things J.*, vol. 10, no. 3, pp. 2330–2345, 2023.

\[70\] S. Zhao, J. Li, J. Wang, Z. Zhang, L. Zhu, and Y. Zhang, “attackGAN: Adversarial attack against black-box IDS using generative adversarial networks,” *Procedia Comput. Sci.*, vol. 187, pp. 128–133, 2021.

\[71\] S. Aldhaheri and A. Alhuzali, “SGAN-IDS: Self-attention-based generative adversarial network against intrusion detection systems,” *Sensors*, vol. 23, no. 18, art. 7796, 2023.

\[72\] D. Wang, X. Wang, and J. Fei, “IDS-GAN: Adversarial attack against intrusion detection based on generative adversarial networks,” in *Proc. 5th Int. Conf. Computer Vision, Image and Deep Learning (CVIDL)*, 2024, pp. 1130–1134.

\[73\] R. H. Randhawa, N. Aslam, M. Alauthman, and H. Rafiq, “Evasion generative adversarial network for low data regimes,” *IEEE Trans. Artif. Intell.*, vol. 4, no. 5, pp. 1076–1088, 2023.

\[74\] D. Xu, Y. Lv, M. Wang, B. Zheng, J. Zhao, and J. Yu, “DEMGAN: A machine learning-based intrusion detection system evasion scheme,” *Comput. Mater. Continua*, vol. 84, no. 1, pp. 1731–1746, 2025.

\[75\] M. Mbow, R. Roman, T. Takahashi, and K. Sakurai, “Evading IoT intrusion detection systems with GAN,” in *Proc. 19th Asia Joint Conf. Information Security (AsiaJCIS)*, 2024, pp. 48–55.

\[76\] D. M. Trung, N. H. Khoa, P. T. Duy, V.-H. Pham, and N. T. Cam, “AAGAN: Android malware generation system based on generative adversarial network,” *Int. J. Semant. Comput.*, vol. 14, no. 1, 2024.

\[77\] D. Devadiga, G. Jin, B. Potdar, H. Koo, A. Han, A. Shringi, A. Singh, K. Chaudhari, and S. Kumar, “GLEAM: GAN and LLM for evasive adversarial malware,” in *Proc. 14th Int. Conf. Information and Communication Technology Convergence (ICTC)*, 2023, pp. 53–58.

\[78\] R. Riaz, G. Han, K. Shaukat, N. U. Khan, H. Zhu, and L. Wang, “A novel ensemble Wasserstein GAN framework for effective anomaly detection in industrial internet of things environments,” *Sci. Rep.*, vol. 15, no. 1, art. 26786, 2025.

\[79\] Y. Yang, X. Tang, Z. Liu, J. Cheng, H. Fang, and C. Zhang, “Diff-IDS: A network intrusion detection model based on diffusion model for imbalanced data samples,” *Comput. Mater. Continua*, vol. 82, no. 3, pp. 4389–4408, 2025.

\[80\] B. W. Matthews, “Comparison of the predicted and observed secondary structure of T4 phage lysozyme,” *Biochim. Biophys. Acta — Protein Structure*, vol. 405, no. 2, pp. 442–451, 1975.

\[81\] D. Chicco and G. Jurman, “The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation,” *BMC Genomics*, vol. 21, no. 1, art. 6, 2020.

\[82\] A. Ramdas, N. G. Trillos, and M. Cuturi, “On Wasserstein two-sample testing and related families of nonparametric tests,” *Entropy*, vol. 19, no. 2, art. 47, 2017.

\[83\] F. Pedregosa *et al.*, “Scikit-learn: Machine learning in Python,” *J. Mach. Learn. Res.*, vol. 12, pp. 2825–2830, 2011.

\[84\] R. Kohavi, “A study of cross-validation and bootstrap for accuracy estimation and model selection,” in *Proc. 14th Int. Joint Conf. Artificial Intelligence (IJCAI)*, 1995, pp. 1137–1143.

[^1]: Penamaan berkas rilis UNSW tertukar dengan isinya; kami memakai berkas berdasarkan jumlah record, bukan nama.
