# Penentuan Prioritas Insiden Jaringan Berdasarkan Korelasi Peringatan, Keandalan Sumber, dan Biaya Pemeriksaan

**Judul bahasa Inggris**

Cost-Aware Network Incident Prioritization under Limited Review Capacity: Alert Correlation and Dynamic Source Reliability

> **Status naskah** — Revisi material E20–E25. Bukti mencakup pemutaran ulang aliran, simulasi terkontrol, dan evaluasi temporal pada peringatan multisensor publik. Kepentingan aset diuji dalam simulasi.

## Abstrak

Pemeriksaan keamanan dibatasi oleh jumlah kejadian yang terlihat oleh detektor dan biaya membaca peringatan. Kami menguji kedua kendala itu pada CSE-CIC-IDS2018, CIC-DDoS2019, tujuh skenario simulasi dengan 30 pengulangan berpasangan, serta empat skenario uji AIT-ADS. Pada panel 700.000 aliran, peningkatan recall detektor dari 3,65% menjadi 68,35% tetap menghasilkan enam dari 17 episode tepat waktu untuk kebijakan skor per biaya. Pada simulasi dengan prevalensi sama dan diskriminasi detektor berbeda, penambahan faktor keandalan meningkatkan cakupan episode sebesar 0,54 poin persentase (interval 95% 0,28 hingga 0,82). Ketika kalibrasi berubah, faktor yang sama menurunkan cakupan sebesar 1,99 poin. Pembobotan aset meningkatkan cakupan dampak sebesar 3,10 poin dengan penurunan cakupan jumlah episode sebesar 3,48 poin pada skenario utama. Pada AIT-ADS, kebijakan berbobot keandalan menjangkau 24 dari 39 fase waktu dibandingkan 23 tanpa pembobotan. Kesesuaian waktu belum membuktikan keterkaitan kausal laporan dengan insiden. Hasil memperlihatkan bahwa manfaat keandalan sumber bergantung pada jenis perubahan, ketersediaan label, dan tujuan pemeriksaan.

**Kata kunci** — deteksi intrusi jaringan, korelasi peringatan, triase insiden, keandalan sumber, prioritas risiko.

## 1. Pendahuluan

Bayangkan seorang analis memiliki waktu untuk memeriksa dua laporan. Tiga peringatan pertama memiliki skor 0,99, 0,98, dan 0,97 serta berkaitan dengan aktivitas yang sama pada satu server. Peringatan keempat memiliki skor 0,87 dan menyangkut layanan penting pada aset lain. Jika antrean hanya diurutkan menurut skor, kedua kesempatan pemeriksaan dapat terserap oleh kejadian pertama. Jika tiga peringatan awal langsung digabungkan, analis berisiko melewatkan dua kejadian berbeda yang kebetulan berdekatan.

Contoh ilustratif ini menunjukkan bahwa ketepatan klasifikasi setiap aliran belum menjawab pertanyaan tentang penggunaan waktu analis. Penelitian ini membedakan **aliran**, **peringatan**, **kelompok kandidat**, dan **insiden acuan**. Detektor memberi skor pada aliran. Peringatan muncul ketika skor memenuhi ambang. Sistem korelasi membentuk kelompok kandidat dari informasi yang tersedia saat itu. Insiden acuan ditetapkan secara independen untuk menilai hasil.

Keandalan sumber menambah persoalan lain. Sebuah detektor dapat menghasilkan skor tinggi pada periode ketika kualitas probabilitasnya sedang menurun. Menurunkan prioritas semua laporan dari sumber tersebut berisiko mengabaikan ancaman yang hanya terlihat di satu lokasi. Karena itu, pengaruh keandalan perlu diuji terhadap metode yang memakai pengelompokan dan kepentingan aset yang sama.

### 1.1 Pertanyaan penelitian

| Kode | Pertanyaan | Perbandingan utama |
|---|---|---|
| RQ1 | Apakah korelasi peringatan memperluas cakupan insiden pada kuota tetap? | Skor per peringatan versus skor maksimum per kelompok |
| RQ2 | Apakah estimasi historis keandalan sumber memperbaiki urutan pemeriksaan setelah kepentingan aset diperhitungkan? | Kebijakan dengan dan tanpa keandalan pada kelompok identik |
| RQ3 | Kapan penggabungan menyembunyikan kejadian berbeda atau menunda temuan penting? | Variasi jendela waktu, kelengkapan bukti, dan mutu sumber |
| RQ4 | Apakah manfaatnya bertahan jika biaya membaca kelompok besar ikut dihitung? | Kuota jumlah tinjauan versus anggaran waktu |

### 1.2 Kontribusi penelitian

1. Memisahkan episode acuan, episode dengan alarm, episode yang terjangkau sebelum tenggat, dan episode yang benar-benar dijangkau kebijakan.
2. Mengukur hubungan antara mutu pengelompokan dan cakupan tepat waktu melalui simulasi dan uji tambahan berbasis fase pada log multisensor publik.
3. Mengisolasi kontribusi riwayat galat dari prevalensi dan presisi serta mengukur kesalahan estimasi ketika label terlambat atau selektif.
4. Menilai dua tujuan secara berpasangan, yaitu menjangkau lebih banyak episode dan menjangkau dampak yang lebih besar pada anggaran tetap.
5. Menguji kontribusi intensitas, biaya, keandalan dan kepentingan aset melalui ablasi serta pembanding kontekstual yang dilatih pada simulasi terpisah.

## 2. Penelitian terkait dan posisi penelitian

### 2.1 Korelasi peringatan

Penelitian korelasi mencakup integrasi beberapa tahap pemrosesan [1], penyusunan skenario dari bukti yang saling melengkapi [2], pencocokan probabilistik [3], serta pengelompokan untuk analisis akar penyebab [4]. Pengelolaan aliran peringatan berkecepatan tinggi [5] dan survei rancangan korelasi [6] menempatkan pengurangan volume sebagai salah satu tujuan. Korelasi kooperatif dan agregasi lintas detektor [7,8] juga memerlukan definisi entitas yang dapat dibandingkan. Pendekatan graf serangan [37] menambah konteks hubungan antarkejadian. Kami menilai konsekuensi yang berbeda, yaitu apakah kelompok yang lebih lengkap masih dapat dibaca sebelum tenggat.

### 2.2 Beban analis dan prioritas pemeriksaan

Studi empiris operasi keamanan membedakan serangan, percobaan dan pemicu normal [9]. Survei prioritas [10], penelitian beban kerja analis [11,12], dan kajian otomasi pusat operasi keamanan [13,36,38] memberi dasar untuk memisahkan jumlah alarm dari pekerjaan yang diperlukan. Kami memperlakukan biaya baca sebagai parameter sensitivitas. Konversi ke menit kerja membutuhkan observasi manusia.

Metode pemeringkatan berbasis pembelajaran [14], AlertPro [15], NoDoze [16], dan DeepCASE [17] memanfaatkan bentuk konteks yang berbeda. Penelitian berbasis teori permainan mempertimbangkan pemilihan peringatan dan alokasi sumber daya audit [18,19]. Pendekatan yang menyertakan umpan balik analis [20] juga menunjukkan perlunya menyatakan kapan label dapat digunakan. Kami mempertahankan aturan yang dapat dihitung ulang agar perubahan cakupan dapat dikaitkan dengan perubahan input prioritas.

### 2.3 Mutu sumber, risiko, dan perubahan distribusi

Kepercayaan dalam deteksi kolaboratif [21,22] dapat mencakup perilaku peserta. Di sini keandalan dibatasi pada galat probabilitas historis [23,24]. Perbedaan kalibrasi [25], perubahan distribusi [26] dan ketidakseimbangan kelas [27] memotivasi perbandingan dengan presisi dan prevalensi. Informasi tentang aset diperlakukan sebagai masukan yang dapat kedaluwarsa, sejalan dengan pemisahan risiko, respons insiden dan pengukuran kinerja [28–30]. Seleksi berbatas anggaran berkaitan dengan persoalan knapsack [31], tetapi kebijakan daring yang diuji tidak menyelesaikan optimasi seluruh horizon. Keterbatasan generalisasi NIDS dan mutu korpus [32,33] mendasari pemisahan hasil rekaman publik [34,35] dari simulasi.

### 2.4 Perbandingan pendekatan

| Studi | Fokus dan bukti | Pertanyaan pembeda dalam evaluasi ini |
|---|---|---|
| Valeur dkk. [1] dan korelasi kooperatif [7] | Penghubungan dan agregasi alarm | Apakah peningkatan F1 pasangan juga memperbaiki cakupan tepat waktu? |
| Pengukuran SOC [9] dan studi analis [12] | Komposisi antrean dan penilaian analis | Bagaimana biaya per laporan mengubah urutan yang paling bermanfaat? |
| NoDoze [16] dan DeepCASE [17] | Asal bukti dan konteks urutan kejadian | Seberapa jauh aturan sederhana bekerja bila anggaran terbatas? |
| Prioritas berbasis teori permainan [18,19] | Alokasi pemeriksaan | Apa konsekuensi mengutamakan skor per biaya, usia atau kandidat yang masih muat? |
| Kepercayaan kolaboratif [21,22] | Mutu informasi dari peserta | Apakah galat sumber memberi informasi tambahan setelah prevalensi dan presisi dibandingkan? |

Tabel ini menunjukkan posisi pertanyaan penelitian. Studi tersebut tidak dijalankan ulang sebagai pembanding algoritmik. Kontribusi yang diuji bersifat empiris dan tidak mencakup klaim bahwa rumus prioritas tertentu merupakan solusi pertama atau optimal.

### 2.5 Dimensi evaluasi pada sumber primer

| Studi | Unit dan informasi prioritas | Hubungan dengan sumber atau kendala | Pengujian yang ditambahkan di sini |
|---|---|---|---|
| NoDoze [16] | Kejadian pada graf dependensi dan frekuensi historis | Propagasi skor anomali dan agregasi subgraf untuk triase | Satu kredit per episode, perbandingan volume dan biaya tambahan tiap anggota |
| Prioritas berbasis teori permainan [18] | Pemilihan jenis peringatan untuk investigasi | Keterbatasan anggaran dan potensi penyalahgunaan | Antrean dinamis, dua tujuan cakupan, batas retrospektif dan pemeriksaan berbatas anggaran |
| Kepercayaan kolaboratif [21] | Kepercayaan terhadap detektor sejawat | Model Dirichlet dari pengalaman antarpeserta dalam simulasi | Pemisahan prevalensi dan diskriminasi, pembanding presisi historis, label tertunda serta kedaluwarsa |
| Studi ini | Kandidat kelompok dan episode proksi pada dua dataset | Simulasi multisumber dan uji waktu pada AIT-ADS | Ablasi biaya serta bobot dampak dan pembanding kontekstual terlatih. Belum ada validasi multisensor independen |

Perbandingan menggunakan fokus yang dapat diidentifikasi dari publikasi tersebut. Dimensi yang tidak disebutkan dalam tabel tidak otomatis dianggap tidak diteliti oleh penulis asal.

## 3. Data dan kelayakan eksperimen

### 3.1 Kontrak data

| Tabel | Kolom minimum | Penggunaan |
|---|---|---|
| Peringatan | alert_id, event_time, available_at, source_id, model_version, asset_id, peer_id, service, score | Membentuk antrean sesuai waktu kedatangan |
| Mutu sumber | source_id, model_version, issued_at, valid_until, latest_label, expected_brier | Mengambil prakiraan yang berlaku pada waktu keputusan |
| Aset | asset_id, criticality, effective_from | Menentukan kepentingan aset sebelum evaluasi |
| Acuan evaluasi | incident_id, alert_id atau flow_id, onset, severity, label_available_at | Mengukur temuan dan keterlambatan setelah keputusan dibekukan |

Identitas aset dan pihak yang berkomunikasi dapat dipseudonimkan secara konsisten. ID klien federatif, ID sensor, dan ID aset harus dibedakan. Dua sensor hanya boleh dianggap mengamati insiden yang sama bila pemetaan entitas dan waktu mendukung hubungan tersebut.

### 3.2 Audit awal dan batas pemakaian data

Berkas lokal `out_p9/source_records.csv` memuat skenario, seed, klien, fase, prakiraan B0–B5, batas label terakhir, dan masa berlaku. Setiap baris merangkum kualitas prediksi pada panel. Berkas tersebut tidak memuat identitas insiden, aset, atau waktu kedatangan peringatan individual. Prakiraan Brier tidak dapat ditafsirkan sebagai probabilitas bahwa suatu peringatan benar.

Dari sepuluh CSV harian CSE-CIC-IDS2018 lokal, hanya berkas 20 Februari yang memiliki alamat asal dan tujuan. Identitas ini diubah menjadi hash lokal. Semua aliran serangan pada hari tersebut memiliki satu label keluarga, satu alamat tujuan dan sepuluh alamat asal. Alamat asal tidak membuktikan identitas pelaku atau sensor. Karena tidak tersedia inventaris aset dan mutu beberapa sensor, P4–P6 diuji hanya dalam simulasi. Kami tidak memetakan nomor fase dari berkas prakiraan terdahulu ke waktu rekaman ini.

### 3.3 Pembentukan skor dan acuan retrospektif

Kami melatih HistGradientBoostingClassifier dengan 80 iterasi maksimum, 15 daun maksimum dan seed 42 pada sampel acak masing-masing 80.000 aliran tanggal 14 dan 15 Februari. Sebanyak 33.340 contoh latih berlabel serangan. Delapan masukan meliputi protokol, durasi, jumlah paket, total byte dan panjang paket maksimum pada kedua arah. Waktu, alamat, port dan label dikeluarkan dari prediktor. Tanggal 16 Februari dipakai untuk memilih ambang terendah pada kisi 0,50 hingga 0,999 dengan proporsi alarm palsu maksimal 0,2% di antara aliran normal. Ambang terpilih 0,70 menghasilkan FPR 0,0237% dan recall 21,16% pada validasi. Ambang yang sama dipakai sepanjang pengujian.

Waktu pada berkas uji tidak memuat penanda pagi dan sore. Kami menambahkan 12 jam pada pembacaan jam sebelum pukul 08.00 sebagai asumsi rekonstruksi waktu. Waktu tersedia dihitung dari waktu mulai ditambah durasi aliran nonnegatif yang dibulatkan ke atas dalam detik. Latensi pengiriman dan inferensi tidak dimodelkan. Semua rekaman dipertahankan tanpa deduplikasi sehingga pengulangan dapat mencerminkan karakteristik pengumpulan data.

Untuk evaluasi saja, kami mengurutkan aliran berlabel serangan per alamat asal dan memulai episode baru setelah jeda lebih dari 30 menit antara dua waktu mulai. Definisi ini terpisah dari jendela korelasi tetapi memakai sebagian identitas yang sama. Dua puluh episode tersebut merupakan proksi aktivitas dalam satu keluarga serangan. Kami juga menguji definisi alternatif per alamat asal dan blok sepuluh menit. Tidak ada label keparahan independen pada rekaman ini.

## 4. Metodologi

### 4.1 Pemutaran ulang

Antrean dimulai pukul 08.00 dan dievaluasi pada akhir setiap putaran lima menit hingga putaran kedatangan terakhir. Hanya bukti yang sudah tersedia yang boleh dipilih. Kandidat yang belum selesai tetap menunggu. Ketika pemeriksaan dimulai, anggota kelompok dibekukan dan peringatan berikutnya dapat membentuk kandidat baru. Tidak ada pengosongan paksa antrean pada akhir evaluasi.

### 4.2 Korelasi dan pemeringkatan

Pada rekaman uji, kunci pengelompokan terdiri atas alamat tujuan, alamat asal, port tujuan dan protokol. Jendela dihitung sejak kedatangan pertama dan tidak diperpanjang oleh laporan berikutnya. Jendela utama lima menit dibandingkan dengan satu dan 15 menit. Peringatan dengan skor tertinggi menjadi bukti utama. Jika skor sama, urutan kedatangan lalu urutan input menentukan prioritas.

### 4.3 Pemeringkatan yang dapat ditelusuri

Untuk kelompok g, gunakan skor tertinggi p(g), bobot kepentingan aset a(g), dan estimasi Brier historis e(s,t) dari sumber peringatan utama. Rancangan awal menggunakan bobot aset 1, 2, dan 3 untuk tingkat biasa, penting, dan kritis. Bobot tersebut adalah parameter skenario yang perlu diuji sensitivitasnya.

**Skor prioritas usulan**

$$
R(g,t)=a(g)\,p(g)\,[1-\lambda e(s,t)].
$$

Dalam simulasi, λ utama ditetapkan sebesar 1. Nilai 0, 0,25 dan 0,50 dipakai untuk sensitivitas. Nilai nol menghilangkan pengaruh mutu sumber. Skor R adalah indeks pengurutan. Skor ini tidak dikalibrasi sebagai probabilitas kejadian atau kerugian moneter.

### 4.4 Pembanding dan ablasi

| Kode | Unit tinjauan | Urutan prioritas |
|---|---|---|
| P0 | Peringatan | Waktu kedatangan |
| P1 | Peringatan | Skor detektor |
| P2 | Kelompok | Waktu kedatangan pertama |
| P3 | Kelompok | Skor maksimum |
| P4 | Kelompok | Skor maksimum × kepentingan aset |
| P5 | Kelompok | Skor maksimum × kepentingan aset × faktor keandalan |
| P6 | Kelompok | Sama dengan P5, dengan nilai keandalan diacak antarsumber yang tersedia pada putaran yang sama |

P3 terhadap P1 mengukur pengaruh pengelompokan. P4 terhadap P3 mengukur pengaruh kepentingan aset. P5 terhadap P4 adalah perbandingan utama untuk nilai tambahan keandalan. P6 memeriksa apakah manfaat bergantung pada kesesuaian sumber. Jika hanya satu sumber tersedia, kontrol P6 tidak informatif dan harus ditandai.

### 4.5 Simulasi multisumber

Untuk memisahkan pengaruh keandalan dari korelasi, kami menghasilkan 30 aliran simulasi independen (seed 0–29), masing-masing 100 putaran dengan tiga sumber dan lima kejadian dasar per sumber per putaran. Proporsi kejadian positif yang diharapkan adalah 85%, 50% dan 15%. Sumber pertama dan ketiga bertukar proporsi setelah 50 putaran. Kontrol homogen menggunakan 50% pada semua sumber. Perbedaan mutu di sini timbul dari perbedaan prevalensi dengan mekanisme pembentukan skor yang sama.

Setiap kejadian menghasilkan satu laporan ditambah jumlah acak Poisson dengan rerata empat. Skor dasar diambil dari Beta(5,2) untuk kejadian positif dan Beta(4,2) untuk kejadian negatif, ditambah galat normal bersimpangan baku 0,05 per laporan, dibatasi pada [0,1], lalu dipetakan secara linear ke rentang 0,5 hingga 1. Tingkat aset 1–3 diambil seragam. Status penting dipilih secara independen dengan peluang 40% untuk mencegah keuntungan otomatis bagi kebijakan berbobot aset.

Kandidat simulasi menggunakan kombinasi sumber, tingkat aset, satu dari empat identitas pihak lawan dan satu dari dua layanan. Pengelompokan dimulai ulang setiap putaran agar seluruh pemeringkat menerima kelompok yang identik. Beberapa kejadian dapat berbagi kunci. Keandalan menggunakan rerata Brier per putaran dari maksimal sepuluh putaran terakhir dengan label tersedia sampai t−2. Dua putaran pertama memakai nilai awal 0,25. P6 mengacak ketiga nilai tersebut pada putaran yang sama. Ini adalah pemantau riwayat sederhana yang dihitung ulang untuk setiap simulasi.

### 4.6 Anggaran dan analisis

Saat c=0, K membatasi jumlah kandidat yang dapat diperiksa. Saat c positif, K adalah anggaran unit biaya dan jumlah kandidat selesai dapat lebih kecil. Simulasi awal membandingkan K=5 dengan 1, 2 dan 10. Tenggat utama adalah 15 menit sejak awal episode sampai akhir putaran penyelesaian pemeriksaan. Kuota, tenggat dan jendela ini merupakan pilihan desain eksploratif. Biaya kandidat beranggota n adalah 1 + c(n−1) unit, dengan c sebesar 0, 0,1, 0,5 atau 1. Pekerjaan tersisa menggunakan anggaran putaran berikutnya terlebih dahulu. Satuan biaya tidak berasal dari pengamatan waktu kerja analis.

Satu pemeriksaan hanya memberi kredit kepada episode dari bukti utama. Cakupan menghitung episode unik yang ditemukan tepat waktu dibagi seluruh episode acuan, termasuk yang tidak menghasilkan peringatan. Pada simulasi, ukuran utama dibatasi pada episode penting. Kelompok campuran memuat lebih dari satu episode positif. Presisi dan recall pasangan dihitung pada pasangan laporan positif yang memiliki anotasi kejadian sintetis.

Untuk simulasi kami menghitung rerata selisih berpasangan dan interval persentil 95% dari 10.000 pengambilan ulang seed utuh. Pengambilan ulang ini mempertahankan urutan dan ketergantungan dalam satu simulasi. Untuk rekaman satu hari, kami melaporkan jumlah deskriptif tanpa memperlakukan episode sebagai pengulangan independen. Pemeriksaan dengan memotong riwayat setelah 50 putaran menghasilkan jejak keputusan awal yang identik untuk P3–P6 pada seluruh seed.

### 4.7 Pemisahan prevalensi dan kemampuan detektor

Simulasi awal pada Bagian 4.5 dipertahankan sebagai diagnosis awal. Perluasan menggunakan generator berbeda agar setiap sumber dapat mengamati kejadian yang sama dan label tersedia juga untuk observasi yang tidak memicu alarm. Seluruh hasil baru menggunakan 30 seed berpasangan, masing-masing 60 putaran dengan 24 kejadian dasar per putaran. Setiap kejadian mempunyai satu sumber utama acak dan peluang 45% untuk diamati juga oleh sumber berikutnya secara siklis. ID kejadian dipakai hanya untuk evaluasi. Enam aset virtual memiliki identitas bersama pada tiga sumber.

Peluang label positif ditentukan oleh sumber utama. Prevalensi homogen adalah 0,5 dan vektor heterogen adalah (0,8, 0,5, 0,2). Pengamatan bersama menyebabkan prevalensi efektif pengamat sekunder bercampur. Untuk label y, logit sensor adalah d[Z + (y − 0,5)d] + b, dengan Z normal baku independen per pengamatan. Parameter d mengatur pemisahan kelas. Nilai homogen adalah 1,5 dan vektor heterogen adalah (2,8, 1,5, 0,35). Probabilitas diperoleh melalui sigmoid. Pergeseran b mengubah kalibrasi serta jumlah alarm pada ambang tetap, tanpa mengubah urutan skor dalam satu sensor pada periode yang sama.

| Kode | Prevalensi sumber utama | Diskriminasi dan perubahan |
|---|---|---|
| S0 | Sama | Sama |
| S1 | Berbeda | Sama |
| S2 | Sama | Berbeda |
| S3 | Berbeda | Berbeda |
| S4 | Sama | Sama, bias logit berubah dari nol menjadi (3, 0, −3) setelah putaran 30 |
| S5 | Berbeda, urutan dibalik setelah putaran 30 | Sama |
| S6 | Seperti S5 | Berbeda, urutan juga dibalik setelah putaran 30 |

Observasi dengan probabilitas minimal 0,5 menghasilkan 1 + Poisson(2) laporan, dibatasi 12. Setiap laporan diberi gangguan normal bersimpangan baku 0,035 dengan skor dibatasi antara 0,5 dan 1. Untuk seluruh laporan dari satu pengamatan, label, sumber dan entitas tetap sama. Atribut layanan dapat bergeser satu kategori dengan peluang 12% per pengamatan.

Riwayat diukur satu kali per pengamatan sebelum penggandaan laporan. Semua pemantau memakai maksimal sepuluh putaran hingga t−2. Jika N observasi memiliki Y label positif, A alarm dan T alarm benar, estimasi prevalensi adalah (Y+1)/(N+2), presisi (T+1)/(A+2), dan Brier (jumlah galat kuadrat + 0,5)/(N+2). Nilai awal masing-masing 0,5, 0,5 dan 0,25. P14 dan P15 mengalikan P4 masing-masing dengan prevalensi dan presisi. P16 dan P17 mengalikan kedua pembanding tersebut dengan faktor 1−Brier. P6 tetap mengacak identitas sumber untuk menguji manfaat pemetaan yang benar.

### 4.8 Korelasi lintas sumber dan metadata aset

Kelompok baru dibentuk pada setiap putaran dan dibekukan sebelum antrean diproses agar seluruh kebijakan pada konfigurasi yang sama menerima kandidat identik. C0 mempertahankan laporan individual. C1 mencocokkan sumber, aset, pihak lawan dan layanan secara persis. C2 mengelompokkan laporan per sumber per menit. C3 mewajibkan kecocokan sumber, aset dan pihak lawan serta toleransi 30 detik dari laporan pertama, dengan mengizinkan perbedaan layanan. C5 mencocokkan aset, pihak lawan dan layanan lintas sumber. Tidak ada evaluasi graf C4. Semua kandidat menggunakan sumber laporan dengan skor maksimum untuk mengambil riwayat mutu.

Presisi dan recall pasangan dihitung hanya pada laporan positif. Tingkat salah gabung adalah bagian kelompok yang memuat lebih dari satu kejadian positif. Fragmentasi adalah bagian kejadian positif yang menghasilkan alarm dan tersebar pada lebih dari satu kelompok. Cakupan mencakup pula kejadian yang tidak pernah terlihat.

Pada A0, peluang dampak berat tetap 40% untuk semua kelas aset. Pada A1, peluangnya 10%, 40% dan 70% menurut kelas sebenarnya. A2 menggunakan dampak yang sama dengan A1 tetapi peringkat aset yang terlihat dibalik. Dampak diberi bobot 3 untuk kejadian berat dan 1 untuk lainnya. Recall aset kritis menggunakan kelas sebenarnya. A2 adalah uji ekstrem salah klasifikasi metadata.

### 4.9 Kebijakan biaya, umur dan anggaran

Dengan skor maksimum p, ukuran n, bobot aset a, galat sumber e dan biaya C = 1 + c(n−1), kebijakan berikut melengkapi pembanding sebelumnya.

| ID | Skor atau aturan |
|---|---|
| P7 | p log₂(1+n) |
| P8 | p/C |
| P9 | p log₂(1+n)/C |
| P10 | a p (1−e) log₂(1+n)/C |
| P11 | P10 ditambah 0,1 per putaran menunggu |
| P12 | Pilih skor P10 terbesar yang masih muat dalam sisa anggaran tanpa mencicil pekerjaan |
| P13 | Batas retrospektif dengan satu unit per episode positif yang muncul sebagai bukti utama, satu kredit per episode dan tenggat terdekat lebih dahulu |

P13 mengabaikan laporan palsu dan biaya tambahan sehingga hanya membatasi cakupan pada himpunan kandidat tersebut. P12 dapat melewatkan kandidat yang lebih mahal daripada kapasitas satu putaran. P10 dan P12 adalah heuristik. Seluruh kebijakan lain dapat melanjutkan pemeriksaan ke putaran berikutnya.

Kontras utama perluasan menggunakan S2, A1, C5, K=5 dan c=0,1. Kami melaporkan cakupan semua episode tepat waktu, cakupan berbobot dampak, jumlah tinjauan selesai, proporsi penyelesaian yang menghasilkan temuan unik tepat waktu, keterlambatan, proporsi duplikasi, sisa antrean dan biaya per temuan tepat waktu. Karena jumlah pekerjaan selesai dapat berbeda dari K, proporsi temuan per penyelesaian tidak setara dengan Precision@K. Precision@5 pada lampiran menghitung episode positif unik dalam lima posisi teratas kandidat baru dibagi lima untuk setiap putaran tidak kosong. NDCG@5 diagnostik membandingkan lima skor teratas kandidat baru setiap putaran dengan urutan ideal menurut bobot dampak, memberi kredit sekali per kejadian dan melewatkan putaran tanpa keuntungan ideal. Metrik ini tidak mencakup antrean lama. Interval persentil memakai 10.000 bootstrap seed berpasangan tanpa koreksi perbandingan berganda.

### 4.10 Protokol transfer P7

Sebelum menghitung hasil transfer, kami menyimpan [protokol evaluasi](notebook10/protocol.md). Tujuh berkas CIC-DDoS2019 [34] dalam direktori 03-11 masing-masing menyumbang 100.000 baris melalui sampling acak tanpa pengembalian. Panel disatukan berdasarkan jam rekaman. Delapan fitur diselaraskan menurut makna kolom. Bobot detektor, ambang 0,70, formula P7, tambahan biaya, dan tenggat tidak disetel ulang pada panel ini. Episode menggunakan alamat asal, tujuan, keluarga dan jeda lebih dari 30 menit. Berkas berbeda tidak diperlakukan sebagai sensor berbeda. Bobot aset dan faktor keandalan dinetralkan. Jendela diselaraskan dengan putaran untuk semua kebijakan, berbeda dari jendela bergulir pada analisis awal. Pengujian ini mengukur transfer formula dan detektor secara bersama.

### 4.11 Pengembangan detektor target dan dekomposisi triase

Kami mempertahankan D0 dan mengembangkan dua konfigurasi tambahan setelah pengujian awal. Pemisahan hari mengikuti direktori koleksi CIC-DDoS2019 [34], yaitu 01-12 untuk pengembangan dan 03-11 untuk pengujian. Penanda tanggal yang tersimpan dalam CSV dapat tertukar antara bulan dan hari. Kami menggunakan identitas direktori koleksi untuk memisahkan hari dan jam dalam berkas untuk mengurutkan aliran di dalam hari. D1 mempertahankan model D0 dan menyesuaikan ambang saja. D2 memakai jenis model dan delapan fitur yang sama dengan D0, tetapi dilatih ulang dengan 14.000 aliran per kelas dari DrDoS_NTP yang selesai sebelum pukul 12.00 pada hari pengembangan. Sampel diambil tanpa pengembalian dengan seed 42.

Validasi menggunakan 1.953.286 aliran UDPLag dan Syn yang dimulai sejak pukul 13.00 pada hari pengembangan. Kami memilih ambang dengan recall maksimum pada FPR validasi paling tinggi 1%, dengan preferensi pada ambang lebih tinggi saat seri. Batas ini berbeda dari batas awal D0. D1 dan D2 mengubah ambang keputusan tanpa mengalibrasi ulang probabilitas. Panel uji tidak terlibat dalam pelatihan atau pemilihan ambang. Karena hasil D0 telah dilihat, perluasan merupakan evaluasi retrospektif.

Selain panel sampel awal, kami menggunakan semua baris dalam dua berkas uji, Portmap dan UDPLag, dengan antrean terpisah. Kedua berkas dipilih agar evaluasi tanpa sampling dapat dijalankan secara lokal. Keduanya beririsan dengan sampel awal dan tidak diperlakukan sebagai replikasi independen. Untuk setiap panel, kami menghitung jumlah episode acuan, episode yang menghasilkan alarm, episode yang terjangkau oleh P13 dan episode yang dijangkau kebijakan aktual. Protokol tetap menggunakan lima unit per putaran, jendela lima menit, tenggat 15 menit dan biaya tambahan 0,1. Tidak tersedia tingkat aset atau identitas sensor terverifikasi. Akibatnya P10 identik dengan P9 dan P20 identik dengan P8 jika faktor aset dan keandalan dinetralkan.

### 4.12 Ablasi dan dua tujuan pemeriksaan

Kami memakai skor dasar p/C dan mengaktifkan tiga faktor secara terpisah maupun bersama. Faktor tersebut adalah intensitas I = log₂(1+n), kepentingan aset A = a, serta keandalan H = 1−e. Delapan kombinasi diuji pada S2, A1, C5, dengan K sebesar 2, 5 dan 10 serta c sebesar 0, 0,1, 0,5 dan 1. Cakupan biasa menghitung kejadian unik yang ditemukan tepat waktu. Cakupan dampak membagi jumlah bobot kejadian yang ditemukan tepat waktu dengan total bobot seluruh kejadian positif. Kami memakai bobot kejadian ringan sebesar 1 dan bobot kejadian berat sebesar 1, 3, 5 atau 10. Perubahan bobot hanya memengaruhi evaluasi.

Untuk setiap kombinasi K dan c, suatu kebijakan berada pada batas Pareto jika tidak ada varian lain dengan rerata setidaknya sama pada kedua tujuan dan lebih tinggi pada salah satunya. Analisis ini terbatas pada delapan varian dan rasio dampak 1 banding 3. Kami menghitung interval persentil 95% menggunakan 10.000 bootstrap berpasangan atas 30 seed. Uji dua sisi menggunakan 100.000 pengacakan tanda selisih per seed dan koreksi Holm pada delapan kontras, yaitu P10 terhadap P8 pada empat bobot, serta P10 terhadap P20 dan P20 terhadap P8 masing-masing pada bobot 1 dan 3. Interval merupakan interval marginal. Koreksi Holm hanya berlaku pada nilai p dalam keluarga tersebut.

### 4.13 Umpan balik, tenggat dan pembanding berbasis konteks

P20 diuji pada S2 dan S6 dengan variasi satu faktor dari kondisi acuan, yaitu jeda dua putaran, ketersediaan label 100%, dan jendela sepuluh putaran. Kami menguji jeda 0, 2, 5 dan 10 putaran, ketersediaan 10%, 25%, 50% dan 100%, serta jendela 5, 10 dan 20 putaran. Satu kondisi gabungan menggunakan jeda 10, ketersediaan 10% dan jendela 5. Jeda nol merupakan acuan optimistis yang mengizinkan label putaran berjalan.

Pada mekanisme acak, semua pengamatan berpeluang memperoleh label. Pada mekanisme selektif, hanya pengamatan utama dari pemeriksaan P8 yang selesai berpeluang memperoleh label. Jeda dihitung sejak pengamatan atau penyelesaian tinjauan sesuai mekanisme. P8 berfungsi sebagai penghasil riwayat tetap. P20 tidak mengubah riwayat tersebut. Riwayat Brier bergulir memakai waktu penerimaan label. Saat kedaluwarsa diaktifkan, nilai kembali ke 0,25 jika label terbaru berasal dari pengamatan lebih dari lima putaran sebelumnya atau belum ada label. Ini mengukur estimasi historis, tanpa model prakiraan keandalan masa depan.

P23 mendahulukan tenggat terdekat yang ditentukan oleh kedatangan pertama ditambah 15 menit. Dengan SLA seragam, urutannya sama dengan urutan kedatangan. P24 mengalikan P8 dengan satu ditambah proporsi waktu SLA yang telah digunakan dan memberi skor nol setelah tenggat. P25 memindahkan kandidat yang kedaluwarsa ke antrean tindak lanjut terpisah. Pekerjaan yang sudah dimulai tetap diselesaikan. Antrean terpisah tidak dilayani dalam horizon ini. Awal episode acuan hanya dipakai untuk evaluasi.

Pembanding P26 memakai regresi logistik multikelas terstandardisasi untuk memperkirakan dampak bukti utama (0, 1 atau 3) lalu mengurutkan ekspektasi dampak per biaya. Prediktornya meliputi skor, jumlah laporan, tingkat aset, Brier, prevalensi, presisi serta interaksi skor dengan presisi dan aset. Model memakai 35 simulasi pengembangan terpisah (seed 1000–1034 dengan lima simulasi per skenario), tanpa penyesuaian pada seed evaluasi. P26 merupakan pembanding kontekstual terawasi, bukan optimasi langsung urutan peringkat.

### 4.14 Uji tambahan pada AIT Alert Data Set

AIT-ADS [39–41] menyediakan peringatan hasil pemrosesan log lingkungan laboratorium oleh Wazuh, Suricata, dan AMiner. Kami memeriksa checksum arsip dan berkas label. Dari 2.655.821 laporan di delapan skenario, kami mengecualikan 306.723 catatan Suricata berformat fast.log untuk mengurangi kemungkinan satu keluaran dihitung dua kali. Kanal Suricata ditentukan dari lokasi log, AMiner dari berkas tersendiri, dan Wazuh dari catatan lain. Penyaringan berdasarkan kanal tidak menjamin deduplikasi sempurna.

Kami mengurutkan skenario menurut waktu fase pertama. Santos, Fox, Wardbeck dan Russellmitchell dipakai untuk pengembangan, lalu Shaw, Wheeler, Wilson dan Harrison untuk pengujian. Waktu deteksi AMiner dan timestamp Wazuh dinyatakan dalam detik Unix. ID AMiner dan alamat IP agen Wazuh dipakai sebagai identitas host pencatat di dalam skenario. Kami membandingkan pengelompokan lima menit menurut host dan sensor dengan pengelompokan menurut host saja. Identitas ini tidak menetapkan aset korban.

Label positif proksi diberikan bila waktu laporan berada dalam interval fase yang disediakan terpisah di labels.csv, termasuk awal dan tidak termasuk akhir. Untuk setiap sensor dan jenis aturan, skor adalah frekuensi kesesuaian fase pada data pengembangan dengan penghalusan setara 20 observasi menurut frekuensi sensor. Frekuensi sensor memakai tambahan satu positif dan satu negatif. Aturan baru menggunakan frekuensi sensor. P19 memperbarui galat Brier terhadap label proksi dari sepuluh putaran hingga t−2, dengan nilai awal 0,25 dan penghalusan dua observasi. Umpan balik tertunda ini disimulasikan. Label fase baru dipakai setelah jeda dan untuk evaluasi. Tidak ada pembobotan kepentingan aset pada panel ini.

Satu fase dijangkau bila pemeriksaan laporan utama yang waktunya jatuh di dalam fase selesai paling lambat 15 menit sejak awal fase. Kami memakai K=5 unit dan c=0,1, serta menyisakan horizon hingga sedikitnya 15 menit setelah fase terakhir. Uji ini menilai kesesuaian waktu pada skenario yang terpisah. Alarm normal yang bertepatan dengan fase dapat ikut memperoleh kredit.

### 4.15 Uji lintas skenario dan akurasi riwayat

Perbandingan P8, P18, P19, P20, P10 dan P26 diperluas ke S0–S6 pada A1, C5, K=5 dan c=0,1. Generator, seed evaluasi dan pelatihan P26 dipertahankan. Empat kontras tambahan adalah P19−P8, P20−P18, P20−P19 dan P20−P26. Pemilihan dilakukan setelah hasil awal tersedia sehingga bersifat eksploratif. Kami memakai 10.000 bootstrap berpasangan dan 100.000 pengacakan tanda. Koreksi Holm mencakup seluruh 56 uji tambahan sekaligus (empat kontras, tujuh skenario, dua tujuan). Keluarga delapan uji sebelumnya tetap terpisah. Semua interval adalah interval marginal.

Pada S4 dan S6, acuan retrospektif adalah Brier tanpa penghalusan dari seluruh observasi sepuluh putaran terakhir sampai putaran berjalan. Estimator hanya menggunakan label yang tersedia, dengan penghalusan yang sama seperti pada Bagian 4.7 tanpa penggantian kedaluwarsa. MAE dan RMSE dihitung pada putaran 11–60 untuk ketiga sumber. Korelasi Spearman dihitung di antara tiga sumber pada setiap putaran dan dirata-ratakan hanya jika terdefinisi. Jeda adaptasi dihitung untuk sumber pertama dan ketiga ketika perbedaan mutlak rerata acuan putaran 21–30 dan 41–60 minimal 0,03. Kami menghitung jumlah putaran dari putaran 31 sampai awal tiga putaran berturut-turut pada sisi baru titik tengah kedua rerata. Estimasi yang sudah berada pada sisi baru sebelum transisi atau tidak mencapai kriteria tidak masuk rerata jeda. Jumlah yang memenuhi kriteria dilaporkan bersama jedanya.

### 4.16 Pengukuran komputasi

Lingkungan pengukuran menggunakan Intel Core i7-12700, RAM yang terbaca sistem 15,77 GiB, Windows 11, Python 3.14.0, NumPy 2.5.1, pandas 3.0.3, SciPy 1.18.0, scikit-learn 1.9.0 dan psutil 7.2.2. Setiap konfigurasi berjalan dalam proses terpisah dengan satu pemanasan dan 30 pengulangan. Kami mengukur inti pengelompokan C5, pemeringkatan dan pemilihan lima kandidat P20 melalui antrean prioritas, lalu penghitungan pasangan, kelompok campuran dan temuan unik. Pengujian ini mengisolasi operasi inti tanpa penjadwalan biaya lintas putaran, inferensi, komunikasi atau penulisan berkas.

Setiap putaran berisi 1.000 kandidat, masing-masing dengan satu atau empat laporan. Variasi 3, 5, 10 dan 20 sumber mengubah identitas dan faktor galat masukan tanpa mengubah jumlah kelompok atau menambah proses sensor. Puncak working set proses diambil melalui psutil sebelum pengukuran tracemalloc terpisah. Alokasi Python terlacak mengecualikan pembuatan input. Kedua ukuran memori tidak dijumlahkan.

## 5. Hasil

### 5.1 Dari deteksi menuju pemeriksaan tepat waktu

Pada CSE-CIC-IDS2018, pengelompokan mengurangi 302.871 alarm menjadi 61.926 kandidat (79,55%). Meski demikian, P0–P3 tidak menemukan episode tepat waktu pada kuota satu hingga sepuluh pemeriksaan. Dari 20 episode, hanya sepuluh memicu alarm. Aturan intensitas P7 yang dirumuskan setelah analisis awal menemukan sembilan episode pada kuota lima, tetapi hanya satu bila setiap anggota tambahan menghabiskan 0,1 unit biaya. [Lampiran A](notebook10/pendahuluan.md) memuat rincian diagnosis dan sensitivitas awal.

Ambang D1 sebesar 0,052036 menghasilkan recall validasi 1,65% dengan FPR 0,95%. D2 menggunakan ambang 0,009923 dengan recall validasi 17,87% dan FPR 0,93%. Perbedaan distribusi skor antarmodel membuat nilai ambang tidak dapat ditafsirkan sebagai tingkat keyakinan yang setara.

| Panel | Detektor | Recall aliran | FPR | Alarm | Acuan | Ada alarm | P13 | P3 | P7 | P8 | P9 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Sampel | D0 | 0,082% | 0,56% | 591 | 17 | 4 | 1 | 1 | 1 | 1 | 1 |
| Sampel | D1 | 3,65% | 1,87% | 25.501 | 17 | 11 | 9 | 6 | 6 | 6 | 6 |
| Sampel | D2 | 68,35% | 2,43% | 475.635 | 17 | 17 | 17 | 5 | 2 | 6 | 5 |
| Portmap | D0 | 0,002% | 0,32% | 18 | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
| Portmap | D1 | 0,046% | 1,23% | 144 | 2 | 2 | 1 | 1 | 1 | 1 | 1 |
| Portmap | D2 | 99,73% | 1,12% | 186.505 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| UDPLag | D0 | 0,26% | 1,03% | 1.898 | 6 | 1 | 1 | 1 | 1 | 1 | 1 |
| UDPLag | D1 | 4,33% | 2,48% | 31.293 | 6 | 5 | 5 | 3 | 3 | 3 | 3 |
| UDPLag | D2 | 16,14% | 5,41% | 116.581 | 6 | 6 | 6 | 4 | 2 | 4 | 1 |

Pada 700.000 aliran, D0 kehilangan 13 episode sebelum pembentukan antrean dan tiga lainnya tidak terjangkau sebelum tenggat. Pada D2, semua episode tersedia tepat waktu bagi P13. P8 hanya menjangkau enam. Selisih sebelas episode mencakup biaya kelompok, duplikasi dan pemilihan kandidat karena P13 juga melonggarkan biaya. D1 dan D2 menghasilkan jumlah temuan P8 yang sama meskipun jumlah alarm meningkat sekitar 18,6 kali. FPR uji keduanya melampaui batas validasi 1%.

Pada dua rekaman utuh, Portmap berisi 191.694 aliran dan UDPLag 725.165 aliran. Perbedaan P8 dan P7 tampak pada UDPLag dengan D2, tetapi tidak pada Portmap. Jumlah episode terlalu sedikit untuk menyatakan keunggulan lintas jaringan. Label keluarga berasal dari setiap baris, bukan nama berkas.

### 5.2 Efektivitas korelasi peringatan

| Metode | Presisi pasangan | Recall pasangan | F1 | Salah gabung | Fragmentasi | Cakupan P3 |
|---|---:|---:|---:|---:|---:|---:|
| C0 | — | 0 | 0 | 0% | 90,64% | 18,39% |
| C1 | 0,959 | 0,659 | 0,781 | 1,51% | 29,82% | 28,90% |
| C2 | 0,477 | 0,642 | 0,547 | 34,33% | 31,90% | 23,55% |
| C3 | 0,976 | 0,659 | 0,787 | 0,93% | 29,89% | 29,05% |
| C5 | 0,919 | 0,926 | 0,923 | 3,41% | 6,40% | 27,05% |

Pada S2, sebanyak 21,45% kelompok C5 memuat laporan lebih dari satu sumber. C5 memiliki F1 pasangan tertinggi, tetapi cakupan tepat waktunya di bawah C3. Ukuran kelompok dan biaya membaca perlu dipertimbangkan bersama mutu pengelompokan.

**Uji tambahan AIT-ADS.** Empat skenario uji memuat 1.697.306 laporan setelah penyaringan. Pengelompokan per sensor menghasilkan 19.181 kandidat. Pengelompokan lintas sensor menghasilkan 18.755 kandidat, dengan 404 kelompok (2,15%) berisi lebih dari satu sensor. Seluruh 39 fase memiliki setidaknya satu laporan yang waktunya beririsan.

| Skenario | Fase | P8 per sensor | P19 per sensor | P8 lintas sensor | P19 lintas sensor | P13 lintas sensor |
|---|---:|---:|---:|---:|---:|---:|
| Shaw | 10 | 5 | 5 | 6 | 7 | 8 |
| Wheeler | 9 | 5 | 5 | 5 | 5 | 7 |
| Wilson | 10 | 5 | 5 | 5 | 5 | 7 |
| Harrison | 10 | 4 | 4 | 7 | 7 | 9 |
| Total | 39 | 19 | 19 | 23 | 24 | 31 |

Selisih satu fase antara P19 dan P8 lintas sensor seluruhnya berasal dari Shaw. Pada tiga skenario lain keduanya sama. Jumlah fase ini belum memberi bukti yang kuat untuk mengunggulkan P19. Tidak ada anotasi per alarm yang membuktikan bahwa dua laporan yang beririsan waktunya berasal dari satu insiden. Karena itu, F1 pasangan pada simulasi tidak dihitung ulang dengan menyamakan seluruh laporan dalam satu fase.

### 5.3 Keandalan sumber dan prevalensi

Tabel berikut melaporkan persentase seluruh episode positif yang ditemukan tepat waktu. Hasil tidak dapat dibandingkan langsung dengan simulasi awal di Lampiran A karena generator, unit pengukuran dan penyebut berubah.

| Kondisi | P4 aset | P5 Brier | P6 acak | P14 prevalensi | P15 presisi | P17 presisi dan Brier |
|---|---:|---:|---:|---:|---:|---:|
| S0 | 22,20 | 22,46 | 22,31 | 22,05 | 22,47 | 22,50 |
| S1 | 22,13 | 22,50 | 22,40 | 23,34 | 23,24 | 23,12 |
| S2 | 22,34 | 24,58 | 24,02 | 22,97 | 24,74 | 25,20 |
| S3 | 23,27 | 24,84 | 24,47 | 24,73 | 24,98 | 25,02 |
| S4 | 20,83 | 21,19 | 20,57 | 20,79 | 20,12 | 18,00 |
| S5 | 22,33 | 22,65 | 22,66 | 23,05 | 23,18 | 23,08 |
| S6 | 23,65 | 25,03 | 24,82 | 24,37 | 24,31 | 24,21 |

Pada S2, P5 melampaui P4 sebesar 2,24 poin persentase [1,86, 2,63]. Namun, P5 hanya melampaui kontrol acak P6 sebesar 0,56 poin [0,27, 0,86]. Dengan demikian, seluruh kenaikan terhadap P4 tidak dapat dikaitkan dengan ketepatan identitas sumber.

Terhadap P14, selisih P5 mencapai 1,61 poin [1,11, 2,17]. Terhadap P15, selisihnya −0,16 poin [−0,45, 0,14]. Penambahan faktor Brier pada P14 (P16) dan P15 (P17) meningkatkan cakupan sebesar 1,03 poin [0,66, 1,44] dan 0,46 poin [0,32, 0,60]. Perbaikan ini bersyarat. Pada S4 kombinasi presisi dan Brier justru memberi cakupan lebih rendah daripada penggunaan presisi saja.

### 5.4 Prioritas berbasis biaya dan kontribusi setiap komponen

| Kebijakan | Faktor di atas p/C | Cakupan episode | Cakupan dampak |
|---|---|---:|---:|
| P8 | Tanpa tambahan | 28,73% | 28,90% |
| P9 | I | 23,26% | 23,52% |
| P18 | A | 24,90% | 31,76% |
| P19 | H | **29,27%** | 29,42% |
| P20 | A × H | 25,79% | **32,51%** |
| P21 | I × A | 22,93% | 29,48% |
| P22 | I × H | 24,32% | 24,57% |
| P10 | I × A × H | 23,76% | 30,02% |

Pada S2, A1, C5, K=5 dan c=0,1, P19 menghasilkan cakupan episode tertinggi di antara delapan varian, sedangkan P20 menghasilkan cakupan dampak tertinggi. Penghapusan intensitas dari P10 meningkatkan kedua tujuan. [Lampiran B](notebook10/pendahuluan.md#lampiran-b) menyajikan kebijakan berbasis umur, tenggat dan sensitivitas biaya.

| Kontras eksploratif S2 | Tujuan | Selisih (poin persentase) | IK 95% | p Holm |
|---|---|---:|---|---:|
| P19 − P8 | Episode | +0,54 | [0,28, 0,82] | 0,00896 |
| P20 − P18 | Dampak | +0,75 | [0,45, 1,06] | 0,00155 |
| P20 − P19 | Episode | −3,48 | [−3,85, −3,13] | 0,00056 |
| P20 − P19 | Dampak | +3,10 | [2,61, 3,60] | 0,00056 |
| P20 − P26 | Episode | −0,25 | [−0,43, −0,06] | 0,39696 |
| P20 − P26 | Dampak | −0,06 | [−0,26, 0,15] | 1,00000 |

Perbaikan P19 terhadap P8 di S2 relatif kecil. Hasil positif juga muncul pada S3 (+0,68 poin), sedangkan pada S4 pengaruhnya berbalik menjadi −1,99 poin (p Holm 0,00056). Pada S0, S1, S5 dan S6, tidak ada bukti perbedaan cakupan episode setelah koreksi. Untuk cakupan dampak P20 terhadap P18, perbaikan terdeteksi pada S2, S3 dan S6. Pada S1 dan S5, P26 mengungguli P20 untuk kedua tujuan. Pada S2, interval marginal P20−P26 untuk cakupan episode tidak mencakup nol tetapi uji terkoreksi Holm tidak mendukung klaim perbedaan. Tidak ada uji ekuivalensi.

![Selisih dan interval marginal 95% per skenario. Hijau dan merah menunjukkan hasil positif dan negatif dengan p Holm di bawah 0,05. Abu-abu menunjukkan hasil lainnya.](figure-p10/reliability.png)

### 5.5 Dua tujuan dan batas Pareto

Pada K=5 dan c=0,1, penghapusan intensitas dari P10 menghasilkan P20 dan meningkatkan kedua tujuan. Perbandingan P10 dengan P8 saja mengaburkan hasil tersebut karena tiga komponen berubah sekaligus. P19 dan P20 membentuk batas Pareto pada sembilan dari 12 konfigurasi. Pada K=2 tanpa biaya tambahan terdapat P18 dan P22, pada K=10 tanpa biaya tambahan hanya P19, dan pada K=10 dengan c=1 terdapat P18, P19 dan P20. Keanggotaan batas berdasarkan rerata tidak membuktikan dominasi statistik.

| Kontras | Bobot dampak berat | Selisih poin persentase | IK 95% | p Holm |
|---|---:|---:|---|---:|
| P10 − P8 | 1 | −4,97 | [−5,39, −4,56] | 0,00008 |
| P10 − P8 | 3 | +1,12 | [0,57, 1,68] | 0,00069 |
| P10 − P8 | 5 | +3,49 | [2,84, 4,13] | 0,00008 |
| P10 − P8 | 10 | +5,82 | [5,06, 6,55] | 0,00008 |
| P10 − P20 | 1 | −2,03 | [−2,47, −1,60] | 0,00008 |
| P10 − P20 | 3 | −2,49 | [−3,04, −1,96] | 0,00008 |
| P20 − P8 | 1 | −2,94 | [−3,29, −2,57] | 0,00008 |
| P20 − P8 | 3 | +3,61 | [3,14, 4,14] | 0,00008 |

![Batas Pareto delapan varian dan dekomposisi transfer](figure-p10/pareto-transfer.png)

Pada A0, cakupan berbobot P3 dan P4 berturut-turut 27,27% dan 22,53%. Ketika kepentingan aset berkorelasi dengan dampak (A1), nilainya menjadi 27,35% dan 29,45%. Pada A2, P4 turun menjadi 15,62%. Recall aset kritis P4 berubah dari 61,73% pada A1 menjadi nol pada A2. Pembalikan peringkat merupakan kondisi ekstrem dan tidak mengukur frekuensi kesalahan inventaris operasional.

### 5.6 Ketahanan terhadap label yang terlambat dan tidak lengkap

Pada S2, dengan jeda dua putaran dan jendela sepuluh putaran tanpa aturan kedaluwarsa, cakupan P20 berubah dari 25,79% menjadi 25,53% ketika peluang menerima label acak turun dari 100% menjadi 10%. Pada peluang 10% setelah seleksi P8, hanya 1,14% dari seluruh observasi yang memperoleh label selama horizon evaluasi. Sebanyak 69,02% pasangan sumber–putaran tidak memiliki label segar. Cakupan berubah dari 25,44% menjadi 25,28% ketika penggantian Brier kedaluwarsa diaktifkan.

Pada S6 dengan label acak lengkap, cakupan pada jeda 0, 2, 5 dan 10 putaran berturut-turut 26,95%, 26,93%, 26,70% dan 26,51%. Pada seleksi P8 dengan peluang 10% dan jeda dua putaran, penggantian nilai kedaluwarsa mengubah cakupan dari 26,95% menjadi 26,53%. Perubahan kecil pada cakupan agregat tidak menunjukkan bahwa estimasi Brier tetap akurat. Lampiran melaporkan seluruh konfigurasi, termasuk jendela lima dan dua puluh putaran.

**Akurasi Brier historis.** Tabel berikut memakai jeda dua putaran. Persentase pada kolom label adalah peluang bersyarat di antara pengamatan yang memenuhi syarat. Kolom adaptasi menyatakan jumlah pasangan sumber dan seed yang mencapai kriteria dari 60 yang diperiksa.

| Skenario | Label | MAE | RMSE | Spearman | Adaptasi | Jeda rata-rata (putaran) |
|---|---|---:|---:|---:|---:|---:|
| S4 | Acak 100% | 0,0151 | 0,0210 | 0,767 | 60/60 | 6,62 |
| S4 | Acak 10% | 0,0542 | 0,0711 | 0,486 | 53/60 | 7,58 |
| S4 | Seleksi P8 100% | 0,0652 | 0,0804 | 0,459 | 50/60 | 8,04 |
| S4 | Seleksi P8 10% | 0,0793 | 0,1023 | 0,230 | 33/60 | 8,18 |
| S6 | Acak 100% | 0,0110 | 0,0159 | 0,922 | 60/60 | 6,52 |
| S6 | Acak 10% | 0,0349 | 0,0476 | 0,802 | 57/60 | 6,98 |
| S6 | Seleksi P8 100% | 0,0516 | 0,0681 | 0,818 | 60/60 | 7,83 |
| S6 | Seleksi P8 10% | 0,0448 | 0,0689 | 0,747 | 54/60 | 6,93 |

Pada S4, seleksi P8 dengan label 10% menghasilkan MAE lebih dari lima kali nilai pada label acak lengkap. Hanya 33 dari 60 pasangan memenuhi kriteria adaptasi. Nilai 8,18 putaran tidak mewakili 27 pasangan lainnya. Karena setiap korelasi hanya membandingkan tiga sumber, koefisien per putaran memiliki resolusi rendah. Acuan memakai label lengkap dalam jendela historis yang sama dan tidak mengukur kemampuan meramalkan masa depan.

### 5.7 Efisiensi komputasi

| Kandidat | Laporan per kelompok | Korelasi median / P95 (ms) | Peringkat median / P95 (ms) | Metrik median / P95 (ms) | Python / proses (MiB) |
|---:|---:|---:|---:|---:|---:|
| 1.000 | 1 | 0,27 / 0,32 | 0,18 / 0,19 | 0,98 / 1,12 | 0,13 / 74,70 |
| 10.000 | 1 | 3,42 / 6,67 | 1,91 / 2,15 | 10,09 / 11,01 | 1,18 / 77,79 |
| 10.000 | 4 | 7,05 / 11,13 | 2,09 / 2,40 | 11,59 / 12,36 | 1,18 / 85,17 |
| 100.000 | 1 | 51,37 / 56,31 | 22,41 / 23,53 | 101,13 / 104,82 | 10,75 / 112,00 |
| 100.000 | 4 | 104,06 / 110,55 | 24,89 / 25,82 | 118,67 / 120,97 | 10,75 / 181,88 |

Nilai tabel adalah waktu seluruh rangkaian dengan tiga sumber. Untuk 400.000 laporan, pengelompokan saja memproses sekitar 3,84 juta laporan per detik. Median waktu total pemeringkatan dibagi 100 putaran adalah 0,249 ms per putaran. Pada 10.000 kandidat dengan empat laporan, perubahan dari tiga menjadi 20 sumber menghasilkan median korelasi 7,05 dan 6,96 ms. Kunci C5 tidak memuat ID sumber sehingga pengujian ini tidak mengukur biaya integrasi sensor fisik. Pengukuran terpisah ini menggantikan tolok ukur awal lima pengulangan yang mencakup pekerjaan berbeda.

## 6. Pembahasan dan ancaman terhadap validitas

**Validitas internal.** Perubahan prevalensi dapat menjelaskan sebagian hasil simulasi awal. S2 menunjukkan informasi tambahan Brier terhadap prevalensi ketika distribusi label sama secara desain, tetapi keunggulan atas riwayat presisi belum terbukti. Kenaikan kecil P17 terhadap P15 perlu diuji kembali pada periode perubahan kalibrasi. S4 mengubah probabilitas, sehingga komposisi laporan yang melewati ambang ikut berubah.

**Validitas pengukuran.** Episode proksi bergantung pada waktu, keluarga, dan identitas jaringan. Perubahan definisi episode dapat mengubah penyebut. Satu kredit per kelompok menjaga agar salah gabung tidak diberi kredit ganda, tetapi tidak mewakili seluruh bukti yang dapat dibaca manusia. Waktu selesai hanya dihitung untuk episode yang ditemukan dan harus ditafsirkan bersama tingkat kegagalan memenuhi tenggat.

**Validitas eksternal.** Kedua dataset aliran tidak menyediakan pemetaan multisensor yang independen. AIT-ADS menambah bukti dari peringatan laboratorium dengan tiga kanal, tetapi identitas host pencatat tidak menetapkan identitas aset terdampak. Label waktu dapat mencakup aktivitas normal. Ketiadaan dampak independen menghalangi evaluasi penuh P20 pada sumber publik. Validasi lanjutan memerlukan tautan peringatan ke insiden yang diverifikasi serta metadata aset dari luar pemeringkat. Belum ada bukti penghematan waktu analis manusia.

**Validitas statistik.** Replikasi seed mengukur ketidakpastian generator. Tiga puluh seed tidak mewakili tiga puluh organisasi. Kontras dan interval bersifat eksploratif. P7 dirumuskan setelah melihat CSE-CIC-IDS2018. Formula dibekukan untuk transfer, tetapi D0 hanya menjangkau satu episode. D1 dan D2 memperbaiki keteramatan dengan konsekuensi peningkatan alarm palsu. Berkas lengkap masih berasal dari hari uji yang sama. Hasil transfer tidak setara dengan replikasi prospektif di organisasi lain.

## 7. Kesimpulan

Peningkatan recall detektor tidak selalu menghasilkan lebih banyak episode yang ditinjau tepat waktu. Pada panel sampel, P8 menjangkau enam episode baik dengan D1 maupun D2 meskipun jumlah alarm berbeda jauh. Pada simulasi utama, P19 dan P20 memberi dua pilihan yang tidak saling mendominasi. P19 mengutamakan jumlah kejadian, sedangkan P20 mengutamakan dampak tertimbang. P20 juga melampaui P10 pada kedua tujuan. Intensitas laporan perlu diuji manfaatnya sebelum digunakan untuk menaikkan prioritas. Hasil ini mendukung pemilihan kebijakan menurut biaya dan tujuan operasi, dengan dua batas penting. Pada perubahan kalibrasi S4, faktor keandalan menurunkan cakupan P19 dibanding P8. Pada AIT-ADS, tambahan satu fase hanya terjadi di satu dari empat skenario uji, sehingga manfaat operasional P19 dan P20 belum dapat disimpulkan.

## Reproduksibilitas

[Notebook](notebook10/paper10.ipynb), [petunjuk lokal](notebook10/README.md), [hasil awal](notebook10/hasil.md), [protokol transfer](notebook10/protocol.md), dan [lampiran perluasan](notebook10/revisi.md) menyertai naskah. [Hasil validasi lanjutan](notebook10/lanjutan.md) memuat dekomposisi D0–D2, sensitivitas, interval, kontrol dan pengukuran komputasi. Keluaran per aliran berada di `out_p10/`. Eksperimen menggunakan pemutaran ulang dan simulasi tanpa mitigasi aktif.

[Lampiran E21–E24](notebook10/akhir.md) memuat rerata per kebijakan, seluruh 56 kontras dan profil komputasi. [Audit AIT-ADS](notebook10/ait.md) memuat jumlah laporan serta hasil per skenario. [Lampiran awal](notebook10/pendahuluan.md) mempertahankan analisis pendahuluan.

## Referensi kerja

1. [A comprehensive approach to intrusion detection alert correlation](https://escholarship.org/uc/item/3r33v62n)
2. [Building Attack Scenarios through Integration of Complementary Alert Correlation Methods](https://cs.fit.edu/~pkc/id/related/ning04ndss.pdf#page=1)
3. [Probabilistic Alert Correlation](https://wenke.gtisc.gatech.edu/ids-readings/Valdes_Alert_Correlation.pdf#page=1)
4. [Clustering intrusion detection alarms to support root cause analysis](https://research.ibm.com/publications/clustering-intrusion-detection-alarms-to-support-root-cause-analysis)
5. [Intrusion detection alert management for high-speed networks: current researches and applications](https://doi.org/10.1002/sec.1366)
6. [A Survey of Intrusion Alert Correlation and Its Design Considerations](https://www.tandfonline.com/doi/full/10.1080/02564602.2014.906864)
7. [Alert Correlation in a Cooperative Intrusion Detection Framework](https://cs.fit.edu/~pkc/id/related/cuppens-ieeesp02.pdf#page=1)
8. [Aggregation and correlation of intrusion-detection alerts](https://researchportal.ip-paris.fr/en/publications/aggregation-and-correlation-of-intrusion-detection-alerts/)
9. [True Attacks, Attack Attempts, or Benign Triggers? An Empirical Measurement of Network Alerts in a Security Operations Center](https://www.usenix.org/conference/usenixsecurity24/presentation/yang-limin)
10. [Alert Prioritisation in Security Operations Centres: A Systematic Survey on Criteria and Methods](https://doi.org/10.1145/3695462)
11. [A Human Capital Model for Mitigating Security Analyst Burnout](https://www.usenix.org/sites/default/files/soups15_full_proceedings.pdf#page=369)
12. [99% False Positives: A Qualitative Study of SOC Analysts’ Perspectives on Security Alarms](https://files.usenix.org/s3fs-public/cdn/sec22summer_alahmadi.pdf#page=1)
13. [Humans and Automation: Augmenting Security Operation Centers](https://www.mdpi.com/2624-800X/4/3/20)
14. [Learning to Rank for Alert Triage](https://www.osti.gov/servlets/purl/1365098#page=1)
15. [Combating alert fatigue with AlertPro: Context-aware alert prioritization using reinforcement learning for multi-step attack detection](https://www.sciencedirect.com/science/article/pii/S0167404823004935)
16. [NoDoze: Combatting Threat Alert Fatigue with Automated Provenance Triage](https://sts.cs.illinois.edu/papers/paper/NoDozeCombattingThre20190224.html)
17. [DEEPCASE: Semi-Supervised Contextual Analysis of Security Events](https://research.utwente.nl/en/publications/deepcase-semi-supervised-contextual-analysis-of-security-events/)
18. [A game-theoretic approach for alert prioritization](https://pure.psu.edu/en/publications/a-game-theoretic-approach-for-alert-prioritization/)
19. [Database Audit Workload Prioritization via Game Theory](https://www.aronlaszka.com/publications/yan2019database/)
20. [AI²: Training a big data machine to defend](https://people.csail.mit.edu/kalyan/AI2_Paper.pdf#page=1)
21. [Robust and Scalable Trust Management for Collaborative Intrusion Detection](https://cs.uwaterloo.ca/research/tr/2008/CS-2008-21.pdf#page=1)
22. [Design and Management of Collaborative Intrusion Detection Networks](https://rboutaba.cs.uwaterloo.ca/Papers/Conferences/2013/CarolIM13.pdf#page=1)
23. [Brier. Verification of Forecasts Expressed in Terms of Probability](https://viterbi-web.usc.edu/~shaddin/teaching/cs699fa17/docs/Brier50.pdf#page=1)
24. [Gneiting & Raftery. Strictly Proper Scoring Rules, Prediction, and Estimation](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf)
25. [On Calibration of Modern Neural Networks](https://proceedings.mlr.press/v70/guo17a)
26. [Can you trust your model's uncertainty?  Evaluating predictive uncertainty under dataset shift](https://proceedings.neurips.cc/paper_files/paper/2019/hash/8558cb408c1d76621371888657d2eb1d-Abstract.html)
27. [The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets.](https://pubmed.ncbi.nlm.nih.gov/25738806/)
28. [Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile](https://csrc.nist.gov/pubs/sp/800/61/r3/final)
29. [Guide for Conducting Risk Assessments](https://csrc.nist.gov/pubs/sp/800/30/r1/final)
30. [Measurement Guide for Information Security: Volume 2 — Developing an Information Security Measurement Program](https://csrc.nist.gov/pubs/sp/800/55/v2/final)
31. [Knapsack Problems](https://link.springer.com/book/10.1007/978-3-540-24777-7)
32. [Sommer & Paxson. Outside the Closed World: On Using Machine Learning for Network Intrusion Detection](https://ieeexplore.ieee.org/document/5504793)
33. [Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study](https://intrusion-detection.distrinet-research.be/WTMC2021/tools_datasets.html)
34. [UNB. CIC-DDoS2019](https://www.unb.ca/cic/datasets/ddos-2019.html)
35. [UNB. CSE-CIC-IDS2018](https://www.unb.ca/cic/datasets/ids-2018.html)
36. [11 Strategies of a World-Class Cybersecurity Operations Center](https://www.mitre.org/sites/default/files/2022-04/11-strategies-of-a-world-class-cybersecurity-operations-center.pdf?trk=public_post_comment-text#page=41)
37. [Using attack graphs for correlating, hypothesizing, and predicting intrusion alerts](https://www.sciencedirect.com/science/article/pii/S014036640600137X)
38. [From alert fatigue to autonomous defense: A systematic literature review of AI-driven SIEM–SOAR integration in security operations centers](https://www.sciencedirect.com/science/article/pii/S2590005626006909)
39. Landauer, M., Skopik, F., & Wurzenberger, M. [AIT Alert Data Set](https://zenodo.org/records/8263181). Zenodo.
40. Landauer, M., Skopik, F., & Wurzenberger, M. (2024). [Introducing a New Alert Data Set for Multi-Step Attack Analysis](https://doi.org/10.1145/3675741.3675748). CSET.
41. Landauer, M., Skopik, F., Frank, M., Hotwagner, W., Wurzenberger, M., & Rauber, A. (2023). [Maintainable Log Datasets for Evaluation of Intrusion Detection Systems](https://doi.org/10.1109/TDSC.2022.3201582). IEEE Transactions on Dependable and Secure Computing, 20(4), 3466–3482.
