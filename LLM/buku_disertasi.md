# Pengembangan Arsitektur Pertahanan Siber Otonom Berbasis Kecerdasan Buatan untuk Deteksi, Analisis, Pengambilan Keputusan, dan Mitigasi Ancaman Siber

**Draf buku disertasi berbasis kumpulan artikel ilmiah**  
Bahasa Indonesia · Edisi kerja · 14 studi, Paper 0–13

## Prakata

Empat puluh tiga berkas berhasil dipulihkan. Dalam lingkungan uji Paper 0, proses itu memerlukan 4,3–5,3 detik. Dari sudut pandang sistem pencadangan, pengujian tersebut menjawab pertanyaan yang konkret. Salinan data masih dapat dipakai ketika sistem utama terganggu.

Bagi pengelola jaringan, pertanyaan berikutnya muncul lebih awal dalam urutan kejadian. Kapan tanda pertama gangguan sebenarnya terlihat? Jika sistem mengenalinya, apakah tersedia cukup bukti untuk bertindak? Dan jika tindakan otomatis justru menghentikan layanan yang sehat, siapa yang akan mendeteksi kesalahan itu dan membatalkan tindakan?

Disertasi ini mengikuti pertanyaan tersebut dari pemulihan data, mundur ke saat ancaman mulai teramati, lalu maju kembali sampai konsekuensi keputusan dapat dinilai. Pada akhir perjalanan, ukuran keberhasilan kembali pada persoalan yang membuka buku ini. Apa yang berhasil dilindungi, berapa lama gangguan berlangsung, dan apa bukti bahwa fungsi yang dilindungi telah pulih?

## Daftar isi

- [Ringkasan dan kedudukan bukti](#ringkasan)
- [Bab I — Pendahuluan](#bab1)
  - 1.1 Latar Belakang Penelitian
  - 1.2 Tantangan Penelitian
  - 1.3 Motivasi Penelitian
  - 1.4 Rumusan Masalah
  - 1.5 Tujuan, ruang lingkup, dan manfaat penelitian
- [Bab II — State of the Art dan arah penelitian disertasi](#bab2)
  - 2.1 Perkembangan pertahanan siber berbasis AI
  - 2.2 Perbandingan penelitian terdahulu
  - 2.3 Research Gaps • Arah Penelitian Disertasi
  - 2.4 Posisi dan kebaruan yang diuji
- [Bab III — Arsitektur dan metodologi lintas studi](#bab3)
  - 3.1 Arsitektur usulan dan batas kewenangan
  - 3.2 Satu kejadian dari deteksi hingga pemulihan
  - 3.3 Unit analisis, data, dan protokol evaluasi
  - 3.4 Cara membaca hasil lintas paper
- [Bab IV — Pemulihan sebagai titik berangkat](#bab4)
  - 4.1 Paper 0 — Menjaga ketersediaan dan integritas data
  - 4.2 Dari pemulihan berkas ke pertahanan jaringan
- [Bab V — Membangun detektor yang dapat dipercaya](#bab5)
  - 5.1 Paper 1 — Generalisasi lintas jaringan
  - 5.2 Paper 2 — Ketahanan terhadap perubahan masukan
  - 5.3 Paper 3 — Adaptasi ketika trafik berubah
  - 5.4 Paper 4 — Diagnosis keputusan yang keliru
  - 5.5 Paper 5 — Kesalahan Berkeyakinan Tinggi dan Prediksi Selektif Lintas Jaringan
- [Bab VI — Belajar bersama tanpa mengabaikan klien](#bab6)
  - 6.1 Paper 6 — Nilai tambah pembelajaran federatif
  - 6.2 Paper 7 — Personalisasi dan klien berkinerja terendah
  - 6.3 Paper 8 — Mempertahankan pengetahuan lama
  - 6.4 Paper 9 — Keandalan bukti lintas klien dan waktu
- [Bab VII — Mengubah peringatan menjadi intelijen ancaman](#bab7)
  - 7.1 Paper 10 — Korelasi dan prioritas risiko tanpa LLM
  - 7.2 Paper 11 — Analisis ancaman dengan LLM berbasis bukti
  - 7.3 Dari rekomendasi menuju kewenangan bertindak
- [Bab VIII — Keputusan dan mitigasi otonom dalam satu organisasi](#bab8)
  - 8.1 Paper 12 — Batas otonomi
  - 8.2 Pembanding, ukuran keselamatan, dan pengujian
  - 8.3 Verifikasi dampak dan pemulihan
- [Bab IX — Pertahanan otonom kolaboratif](#bab9)
  - 9.1 Paper 13 — Nilai informasi lintas organisasi
  - 9.2 Pemisahan efek model bersama dan pertukaran bukti
  - 9.3 Evaluasi arsitektur secara menyeluruh
- [Bab X — Sintesis, kontribusi, dan batas kesimpulan](#bab10)
  - 10.1 Jawaban sementara atas rumusan masalah
  - 10.2 Kontribusi dan ancaman terhadap validitas
  - 10.3 Penutup
- [Daftar pustaka inti](#pustaka)
- [Lampiran — Peta artikel dan urutan pengerjaan](#lampiran)

<a id="ringkasan"></a>

## Ringkasan dan kedudukan bukti

Disertasi ini mengembangkan arsitektur pertahanan siber yang menghubungkan empat fungsi. Detektor menghasilkan skor ancaman. Komponen analisis menyusun bukti dan menjelaskan ketidakpastian. Pengambil keputusan mempertimbangkan risiko serta kewenangan. Komponen mitigasi memeriksa dampak tindakan dan menentukan apakah layanan perlu dipulihkan. Setiap fungsi mewariskan bukti sekaligus sumber kesalahan kepada fungsi berikutnya.

Tiga hasil terdahulu menjelaskan mengapa keseluruhan rangkaian ini perlu diuji. Dalam satu arah transfer pada Paper 4, detektor mampu mengurutkan skor dengan ROC-AUC 0,964 tetapi hanya mengenali 1,3% serangan pada ambang baku. Pada Paper 7, strategi dengan rerata terbaik berbeda dari strategi yang ditujukan untuk memperbaiki kinerja klien terlemah. Pada Paper 11, proyeksi peningkatan ukuran klasifikasi secara keseluruhan disertai penurunan proporsi serangan yang terdeteksi. Karena itu, rancangan evaluasi akhir mengikuti dampak keputusan pada setiap layanan dan organisasi.

**Cara membaca status penelitian.** Paper 0–4, 6–8 dan 11 mempunyai naskah yang melaporkan hasil. Angka dalam buku ini dirangkum dari naskah tersebut. Paper 5, 9 dan 10 adalah usulan studi penghubung. Paper 12 dan 13 adalah rancangan studi penutup dengan target jurnal Q1. Kinerja arsitektur terintegrasi belum diketahui. Urutan bab menunjukkan hubungan gagasan, sedangkan urutan pelaksanaan dapat berbeda.

<a id="bab1"></a>

## BAB I — PENDAHULUAN

### 1.1 LATAR BELAKANG PENELITIAN

Ketika sebuah layanan berhenti, pengelola perlu memastikan bahwa data yang dipulihkan benar, layanan dapat dipakai, dan penyebab gangguan telah ditangani. Penelitian pendahuluan dalam disertasi ini memeriksa bagian pertama melalui pencadangan terisolasi dan verifikasi integritas. Namun, dua organisasi yang memiliki kemampuan pemulihan berkas yang sama dapat mengalami kerugian sangat berbeda jika salah satunya terlambat mengenali gangguan atau mengambil tindakan yang keliru.

Untuk memahami perbedaan itu, perhatian beralih ke sistem deteksi intrusi jaringan (*network intrusion detection system*, NIDS). Sistem ini mengamati karakteristik aliran jaringan dan menghasilkan skor atau label. Skor yang sama dapat menghasilkan konsekuensi berbeda. Peringatan pada layanan uji yang mudah dipulihkan memiliki implikasi berbeda dari peringatan pada layanan yang menopang transaksi penting.

Hubungan antara peringatan dan insiden juga tidak selalu satu banding satu. Studi lapangan Yang dan rekan-rekan membedakan serangan yang berhasil, upaya serangan, dan aktivitas wajar yang memicu peringatan [1]. Sebuah organisasi dapat menerima banyak peringatan untuk satu kejadian. Sebaliknya, kejadian penting dapat tidak pernah sampai ke analis jika detektor gagal mengenalinya.

Penggunaan kecerdasan buatan memperluas pilihan penanganan. Model klasifikasi dapat menyaring trafik. Penjelasan fitur dapat menunjukkan alasan prediksi. Model bahasa besar (*large language model*, LLM) dapat menyusun bukti menjadi uraian yang dapat diperiksa. Namun, keluaran yang fasih dan terstruktur masih dapat memuat simpulan yang keliru. Kesalahan itu menjadi lebih penting ketika keluaran model ikut menentukan tindakan yang memengaruhi layanan.

Rangkaian penelitian ini menempatkan pemulihan sebagai bagian dari evaluasi keputusan. Panduan respons insiden NIST SP 800-61 Rev. 3 mengaitkan persiapan, deteksi, respons, dan pemulihan dengan pengelolaan risiko organisasi [2]. Dalam disertasi ini, kaitan tersebut diterjemahkan menjadi pertanyaan eksperimental tentang manfaat bertindak, biaya menunggu, dan kemampuan memperbaiki keputusan yang salah.

### 1.2 TANTANGAN PENELITIAN

**Perubahan lingkungan.** Dua jaringan dapat mencatat perilaku yang sebanding menggunakan definisi fitur berbeda. Bahkan ketika skemanya sama, komposisi trafik dapat berubah dari satu hari ke hari berikutnya. Jika kinerja turun, peneliti perlu membedakan masalah representasi, kualitas skor, dan ambang keputusan.

**Ketidakpastian bukti.** Kontribusi fitur menjelaskan bagaimana model menghasilkan skor. Kontribusi itu belum membuktikan penyebab kejadian. Risiko bertambah ketika LLM mengubah petunjuk yang terbatas menjadi pernyataan yang terdengar pasti.

**Perbedaan kepentingan antarorganisasi.** Model bersama dapat menghasilkan rerata tinggi sambil merugikan klien tertentu. Dua laporan yang tampak saling menguatkan juga dapat berasal dari satu sumber. Arsitektur perlu mempertahankan asal dan waktu setiap bukti.

**Keterbatasan kapasitas manusia.** Menyerahkan semua kasus sulit kepada analis dapat menurunkan jumlah keputusan otomatis yang salah, tetapi memperpanjang antrean. Evaluasi perlu menghitung keterlambatan penanganan dan kasus yang tidak pernah ditinjau.

**Ketiadaan dampak pembanding dalam data rekaman.** Rekaman trafik memperlihatkan apa yang pernah terjadi. Rekaman itu tidak memperlihatkan apa yang akan terjadi seandainya sistem memilih respons lain. Penilaian dampak mitigasi memerlukan simulator dengan asumsi yang jelas dan pengujian sensitivitas.

### 1.3 MOTIVASI PENELITIAN

Motivasi ilmiah penelitian ini berasal dari kemungkinan bahwa keberhasilan satu komponen justru menyembunyikan kelemahan pada komponen berikutnya. Model dengan pemeringkatan baik bisa melewatkan serangan pada ambang yang dipakai. Sistem yang mengurangi alarm palsu dapat sekaligus mengurangi sensitivitas. Peningkatan kolaborasi dapat menyebarkan kesalahan yang sebelumnya terbatas pada satu organisasi.

Motivasi praktisnya adalah memberi pengelola layanan dasar yang dapat ditelusuri ketika mendelegasikan sebagian kewenangan. Untuk setiap keputusan, pengelola perlu mengetahui bukti yang tersedia saat itu, sumber ketidakpastian, alasan pemilihan tindakan, serta keadaan layanan sesudahnya. Rekam jejak ini memungkinkan pengujian ulang ketika hasil menyimpang dari tujuan.

### 1.4 RUMUSAN MASALAH

**Pertanyaan utama.** Dalam kondisi apa arsitektur pertahanan siber berbasis AI dapat mengubah bukti jaringan menjadi tindakan otonom yang mengurangi dampak ancaman dengan tetap menjaga keberlangsungan layanan di setiap organisasi?

| Kode | Pertanyaan turunan | Studi pendukung |
|---|---|---|
| RM1 | Bagaimana mengukur dan mempertahankan keandalan deteksi ketika fitur, jaringan, waktu, dan distribusi klien berubah? | 1–9 |
| RM2 | Bagaimana mengubah prediksi menjadi bukti ancaman yang dapat ditelusuri, diprioritaskan, dan diperiksa kebenarannya? | 4, 5, 9–11 |
| RM3 | Kapan sistem boleh bertindak, menunggu, atau meminta tinjauan manusia pada kapasitas analis yang terbatas? | 5, 10–12 |
| RM4 | Bagaimana mengukur dampak mitigasi dan pemulihan serta memisahkan manfaat pembelajaran bersama dari manfaat pertukaran bukti? | 0, 6–9, 12–13 |

### 1.5 Tujuan, ruang lingkup, dan manfaat penelitian

Penelitian ini bertujuan mengembangkan dan mengevaluasi arsitektur yang menghubungkan skor deteksi, asal bukti, pilihan respons, dan kondisi layanan setelah tindakan. Tujuan khususnya mengikuti RM1–RM4, yaitu mengukur keandalan detektor, menilai mutu analisis, menentukan batas otonomi, dan mengukur dampak pertahanan lokal serta kolaboratif.

Ruang lingkup empiris setiap artikel mengikuti data dan rancangan artikel tersebut. Paper 0 memberi bukti dari pengujian pemulihan berkas terkendali. Studi NIDS menggunakan data aliran jaringan dan skenario evaluasi yang beragam. Paper 12 dan 13 dirancang untuk menilai konsekuensi respons dalam simulasi terisolasi. Validasi operasional pada jaringan produksi berada di luar klaim draf ini.

Bagi peneliti, keluaran yang dituju adalah protokol untuk melacak perpindahan kesalahan antarbagian sistem. Bagi pengelola layanan, keluarannya berupa dasar untuk menetapkan kewenangan otomatis sesuai risiko dan kapasitas tinjauan.

<a id="bab2"></a>

## BAB II — STATE OF THE ART DAN ARAH PENELITIAN DISERTASI

### 2.1 Perkembangan pertahanan siber berbasis AI

Penelitian lintas dataset menggeser perhatian dari kinerja pada satu himpunan data ke kemampuan model menggunakan pola yang sama di lingkungan lain. Cantone dan rekan-rekan membandingkan pengujian dalam dan lintas dataset [3]. Di sisi lain, Liu dan rekan-rekan menunjukkan pentingnya kualitas data pada CIC-IDS2017 dan CSE-CIC-IDS2018 [4]. Keduanya memberi alasan untuk memeriksa desain pemisahan data sebelum menafsirkan perubahan skor.

Pada sisi interpretasi, TreeSHAP menghubungkan penjelasan prediksi individual dengan pola perilaku model secara global [5]. Dalam konteks NIDS, Arreche dan rekan-rekan menggabungkan analisis fitur dan penjelasan lokal [6]. Disertasi ini menguji pertanyaan lanjutan. Apakah fitur yang sering dianggap penting membantu mendeteksi serangan pada jaringan baru, dan bagaimana kontribusinya berubah pada kejadian yang sama setelah model diperbarui?

Pembelajaran federatif memperluas unit analisis dari satu model ke sejumlah klien. FedAvg menyediakan dasar agregasi pembaruan lokal [7]. Dalam konteks pertahanan, kemampuan membentuk model bersama perlu dipisahkan dari manfaat bertukar laporan ketika keputusan diambil. Keduanya menggunakan informasi lintas organisasi pada waktu dan dengan risiko yang berbeda.

### 2.2 Perbandingan penelitian terdahulu

Tabel ini merupakan telaah terarah untuk merumuskan eksperimen. Cakupannya belum setara dengan tinjauan sistematis seluruh publikasi.

| Penelitian atau pedoman | Fokus yang relevan | Pertanyaan lanjutan dalam disertasi |
|---|---|---|
| Yang dkk. [1] | Hubungan antara peringatan dan kejadian dalam operasi keamanan | Berapa insiden penting yang sampai kepada analis dengan kuota tetap? |
| NIST [2] | Respons dan pemulihan dalam manajemen risiko | Bagaimana perubahan kondisi layanan diuji setelah tindakan? |
| Cantone dkk. [3] dan Liu dkk. [4] | Generalisasi dan kualitas data NIDS | Apakah penurunan berasal dari komposisi data, peringkat skor, atau ambang? |
| Lundberg dkk. [5] dan Arreche dkk. [6] | Penjelasan individual dan global | Apakah penjelasan yang konsisten juga berguna untuk mengambil keputusan? |
| McMahan dkk. [7] | Agregasi pembelajaran terdistribusi | Apakah model bersama membantu setiap klien jika tersedia pembanding lokal yang layak? |
| Jeon dan Kim [8] | Pengaruh waktu kedatangan data terhadap adaptasi dengan label terbatas | Bagaimana biaya kalibrasi, peninjauan dan keterlambatan memengaruhi pilihan respons? |

### 2.3 RESEARCH GAPS • ARAH PENELITIAN DISERTASI

| Celah yang perlu diuji | Arah penelitian | Bukti yang dapat menggugurkan dugaan awal |
|---|---|---|
| G1. Kinerja rata-rata belum menunjukkan keandalan keputusan per kondisi. | Ukur risiko pada beberapa cakupan prediksi, hari dan klien. | Risiko tetap tinggi walaupun kasus yang dinilai tidak pasti sudah ditunda. |
| G2. Kualitas narasi belum menunjukkan manfaat analisis. | Bandingkan prioritas insiden dengan dan tanpa LLM pada bukti yang sama. | Aturan terstruktur menangkap insiden penting dalam jumlah setara dengan biaya lebih rendah. |
| G3. Validitas usulan respons belum menunjukkan keamanan tindakan. | Bandingkan dampak tindakan, pemantauan dan tinjauan manusia dalam kondisi awal yang sama. | Otomasi mempercepat keputusan tetapi memperpanjang gangguan layanan. |
| G4. Manfaat federasi dan pertukaran bukti dapat tercampur. | Variasikan model bersama dan bukti eksternal secara terpisah. | Setelah model dibekukan, informasi eksternal tidak memberi manfaat atau merugikan klien tertentu. |

### 2.4 Posisi dan kebaruan yang diuji

Usulan kontribusi disertasi adalah metode evaluasi dan arsitektur yang mempertahankan hubungan antara bukti awal dan konsekuensi akhir. Setiap klaim manfaat harus memiliki pembanding yang dapat memisahkan sumber perbaikannya. Paper 12 menguji nilai tambahan penalaran LLM dan pembatasan otonomi. Paper 13 menguji nilai tambahan informasi eksternal ketika mekanisme lokal dipertahankan.

Ketiga studi penghubung menyediakan pengujian yang lebih sempit. Paper 5 menilai kapan suatu skor layak dipercaya. Paper 9 menilai keandalan sumber lintas waktu. Paper 10 menilai manfaat prioritas terstruktur tanpa LLM. Klaim kebaruan akhir memerlukan pemutakhiran literatur dan hasil pengujian, termasuk bila pembanding sederhana justru lebih baik.

<a id="bab3"></a>

## BAB III — ARSITEKTUR DAN METODOLOGI LINTAS STUDI

### 3.1 Arsitektur usulan dan batas kewenangan

Otonomi dalam penelitian ini berarti kewenangan terbatas untuk memilih dan menjalankan respons tertentu tanpa persetujuan manusia pada setiap kejadian. Kewenangan itu hanya berlaku selama bukti, kondisi layanan, dan kebijakan memenuhi syarat yang ditentukan sebelumnya.

| Fungsi | Informasi yang diterima | Keluaran yang diteruskan | Pemeriksaan |
|---|---|---|---|
| Deteksi | Aliran jaringan dan versi model | ID, waktu, skor dan ketidakpastian | Apakah skor masih terkalibrasi pada lingkungan ini? |
| Analisis | Skor, atribusi, konteks aset dan riwayat laporan | Dugaan kejadian, bukti pendukung, bukti bertentangan dan informasi yang belum diketahui | Dapatkah setiap klaim ditelusuri ke sumbernya? |
| Pengambilan keputusan | Ringkasan bukti, batas kewenangan, biaya tindakan dan antrean analis | Pantau, tinjau, atau lakukan respons terbatas | Apakah tindakan diizinkan dan dapat dibatalkan? |
| Mitigasi | Keputusan yang lolos pemeriksaan dan keadaan awal layanan | Perubahan keadaan, waktu gangguan dan hasil pemulihan | Apakah ancaman berkurang dan fungsi layanan kembali? |

LLM mengusulkan interpretasi dan respons. Pemeriksaan kewenangan dilakukan oleh komponen kebijakan yang terpisah. Informasi yang hilang dicatat sebagai ketidakpastian. Jika hasil tindakan menyimpang dari batas yang diizinkan, simulator menguji pembatalan atau peninjauan manusia. Umpan balik baru dapat memengaruhi keputusan berikutnya setelah informasi tersebut benar-benar tersedia.

### 3.2 Satu kejadian dari deteksi hingga pemulihan

**Ilustrasi konseptual.** Sebuah layanan penyimpanan mengalami pola aktivitas yang tidak biasa ketika proses pencadangan terjadwal berlangsung. Dua detektor memberi skor tinggi, tetapi berbeda pendapat mengenai kategorinya. Seorang analis perlu mengetahui apakah kenaikan aktivitas sesuai dengan jadwal yang sah. Contoh ini digunakan untuk menjelaskan rancangan, bukan sebagai hasil eksperimen.

Pada tahap deteksi, sistem merekam skor dan versi model. Pada tahap analisis, sistem membandingkan waktu kejadian dengan jadwal yang tersedia. Jika jadwal tidak dapat diperiksa, LLM harus menyatakan keterbatasan itu. Dalam skenario kolaboratif, dua laporan yang mengutip satu kejadian asal dihitung sebagai bukti yang saling bergantung.

Pada tahap keputusan, sistem mempertimbangkan kerugian jika layanan normal terhenti dan kerugian jika ancaman dibiarkan. Simulator kemudian membandingkan beberapa pilihan dari keadaan awal yang sama. Setelah tindakan, pengamat memeriksa apakah layanan tetap dapat digunakan dan apakah pencadangan berhasil. Status peringatan yang berubah menjadi selesai belum membuktikan kedua hal tersebut.

Contoh ini menghubungkan bab-bab berikutnya. Paper 0 menjelaskan mengapa salinan yang dapat dipulihkan penting. Paper 1–5 menilai keandalan skor. Paper 6–9 menilai keandalan bukti lintas organisasi. Paper 10–11 menguji cara menyusun bukti. Paper 12–13 menguji konsekuensi penggunaannya.

### 3.3 Unit analisis, data, dan protokol evaluasi

Satu baris data dapat mewakili aliran jaringan, sedangkan satu insiden dapat mencakup banyak aliran. Satu respons dapat berdampak pada lebih dari satu layanan. Karena itu, jumlah aliran, peringatan, insiden, keputusan, klien, serta layanan terdampak harus dilaporkan secara terpisah.

Pada studi integrasi, setiap keputusan menyimpan waktu, ID kejadian, sumber bukti, versi model, usulan LLM, hasil pemeriksaan kebijakan, tindakan akhir dan kondisi layanan sesudahnya. Label kebenaran dasar disimpan untuk evaluasi. Akses model dibatasi pada bukti yang tersedia pada waktu keputusan. Hubungan antarinsiden yang dibuat secara sintetis diberi penanda agar tidak dianggap sebagai hubungan yang teramati di jaringan nyata.

Data pelatihan, kalibrasi dan pengujian dipisahkan menurut tujuan studi. Untuk evaluasi temporal, penyesuaian keputusan hanya memakai masa lalu. Untuk evaluasi lintas klien, laporan dari kejadian asal yang sama tidak boleh tersebar secara tidak terkendali antara pelatihan dan pengujian. Estimasi ketidakpastian harus mengikuti unit independen yang tersedia. Lima pengulangan model pada data yang sama tidak sama dengan lima organisasi independen.

### 3.4 Cara membaca hasil lintas paper

| Ukuran | Pertanyaan yang dijawab | Batas penafsiran |
|---|---|---|
| ROC-AUC | Seberapa sering serangan diberi skor lebih tinggi daripada trafik normal? | Belum menentukan ambang tindakan. |
| MCC atau koefisien korelasi Matthews | Seberapa selaras keputusan biner dengan label sebenarnya? | Tidak membedakan biaya kesalahan pada aset berbeda. |
| Sensitivitas dan tingkat alarm palsu | Berapa proporsi serangan yang terdeteksi dan trafik normal yang keliru ditandai? | Tidak menunjukkan jumlah insiden unik. |
| Cakupan otomatis | Berapa proporsi kasus yang diputuskan tanpa analis? | Harus dibaca bersama risiko dan beban tinjauan. |
| Gangguan dan pemulihan | Berapa lama fungsi layanan terganggu dan apakah integritas terjaga? | Bergantung pada cara mengukur keadaan layanan dan asumsi simulasi. |

Angka antarartikel tidak digunakan untuk menyusun peringkat tunggal. Paper 1 menyelaraskan fitur dari alat ekstraksi berbeda. Paper 4 memilih irisan fitur dalam keluarga ekstraktor yang sama. Perbedaan skor di antara keduanya tidak mengukur dampak satu perubahan metode. Penarikan simpulan didasarkan pada perbandingan yang setara di dalam studi masing-masing.

<a id="bab4"></a>

## BAB IV — PEMULIHAN SEBAGAI TITIK BERANGKAT

### 4.1 Paper 0 — Menjaga ketersediaan dan integritas data

[Naskah Paper 0](../ransomware/ijece.tex) meneliti pencadangan awan untuk mitigasi ransomware. Titik rawannya terletak pada hubungan antara sistem utama dan repositori cadangan. Jika keduanya dapat dijangkau melalui jalur yang sama ketika terjadi gangguan, keberadaan salinan saja belum memberi jaminan bahwa data dapat dikembalikan.

Rancangan menggabungkan isolasi repositori, pemilihan algoritma kompresi sesuai karakteristik berkas dan verifikasi integritas. Ketiga unsur itu menjawab persoalan berbeda. Isolasi membatasi keterpaparan salinan. Kompresi memengaruhi efisiensi penyimpanan. Verifikasi memberi dasar untuk menyatakan bahwa data yang dikembalikan sesuai dengan data yang dilindungi.

Dalam pengujian terkendali, seluruh 43 berkas dipulihkan tanpa kesalahan dalam 4,3–5,3 detik. Angka tersebut berlaku pada kumpulan berkas dan lingkungan uji yang dilaporkan. Pemulihan layanan produksi dapat mencakup dependensi aplikasi, pemeriksaan konsistensi transaksi, dan verifikasi akses pengguna yang tidak diukur oleh waktu pemulihan berkas.

### 4.2 Dari pemulihan berkas ke pertahanan jaringan

Pelajaran metodologis Paper 0 adalah perlunya memeriksa hasil akhir. Keberhasilan proses menulis cadangan perlu dibuktikan dengan membaca kembali dan memeriksa isinya. Prinsip yang sama berlaku pada keputusan pertahanan. Sistem perlu mengamati fungsi yang hendak dilindungi sesudah bertindak.

Namun, kemampuan memulihkan data belum menjelaskan kapan gangguan dapat dikenali. Untuk menjawabnya, Bab V bergerak ke awal rangkaian peristiwa, ketika sistem baru menerima bukti berupa aliran jaringan.

<a id="bab5"></a>

## BAB V — MEMBANGUN DETEKTOR YANG DAPAT DIPERCAYA

### 5.1 Paper 1 — Generalisasi lintas jaringan

[Paper 1](../unswnb-15/paper1-generalisasi.tex) mempertemukan CSE-CIC-IDS2018 dan UNSW-NB15. Kedua sumber menggunakan alat ekstraksi berbeda. Langkah awalnya adalah menentukan apakah dua kolom yang tampak sejenis benar-benar mengukur hal yang sepadan. Pemetaan semantik menghasilkan sembilan fitur bersama yang digunakan untuk pengujian.

Naskah melaporkan MCC XGBoost sekitar 0,91 pada CIC dan 0,74 pada UNSW ketika model dievaluasi dalam jaringan masing-masing. Pada transfer langsung, MCC mendekati nol. Eksperimen pelatihan gabungan menunjukkan bahwa fitur bersama masih memuat informasi pembeda. Kegagalan model sumber tunggal dengan demikian memerlukan penjelasan lain di samping jumlah fitur yang terbatas.

Temuan itu memunculkan dua arah pengujian. Pertama, apakah model yang memperoleh contoh dari lingkungan baru juga lebih tahan terhadap gangguan pada masukan? Kedua, apa yang terjadi jika perubahan lingkungan berlangsung terus-menerus?

### 5.2 Paper 2 — Ketahanan terhadap perubahan masukan

[Paper 2](../unswnb-15/paper2-adversarial.tex) memisahkan ketahanan lintas jaringan dari ketahanan terhadap perubahan masukan yang disengaja. Dengan mempertahankan representasi fitur yang sama, studi ini membandingkan pelatihan dasar, adaptasi menggunakan sedikit label target, pelatihan untuk meningkatkan ketahanan, dan kombinasi keduanya.

Pada skenario yang dilaporkan, adaptasi dengan contoh target memulihkan MCC target ke kisaran 0,65–0,90. Pelatihan untuk ketahanan masukan saja belum menutup kesenjangan lintas jaringan. Implikasinya bagi arsitektur adalah perlunya memeriksa jenis perubahan yang dihadapi sebelum memilih intervensi. Pengujian pada representasi fitur juga memiliki batas ketika diterjemahkan ke trafik operasional.

### 5.3 Paper 3 — Adaptasi ketika trafik berubah

[Paper 3](../unswnb-15/paper3.md) memindahkan persoalan ke urutan waktu. Ketika distribusi trafik berubah, sistem dapat meminta label, menyesuaikan ambang, atau mempertahankan konfigurasi lama. Ketersediaan label yang tertunda membuat waktu pengambilan keputusan penting.

Pada data CIC tanggal 16 Februari, skor berada di bawah rentang awal pencarian ambang. Setelah rentang dan prosedur verifikasi diperbaiki, salah satu konfigurasi mencapai MCC 0,6300 tanpa pelatihan ulang. Pengujian berikutnya pada dua hari terpisah membatasi kesimpulan itu. Pada 21 Februari semua metode memprediksi kelas normal. Pada 28 Februari, salah satu konfigurasi mencapai sensitivitas hanya 0,0148 meskipun meminta rata-rata 456 label.

Perbaikan pada satu hari dapat berasal dari kecocokan prosedur dengan karakteristik hari tersebut. Untuk mengetahui mengapa hasilnya berbeda, perlu diperiksa keputusan individual yang benar maupun yang keliru.

### 5.4 Paper 4 — Diagnosis keputusan yang keliru

[Paper 4](../unswnb-15/paper4-xai.tex) membedakan kemampuan mengurutkan skor dari kemampuan mengenali serangan pada ambang operasi. Dalam transfer CIC-IDS2017 ke CSE-CIC-IDS2018, XGBoost menghasilkan ROC-AUC 0,964. Namun pada ambang 0,5, sensitivitas hanya 0,013. Dalam arah sebaliknya, ROC-AUC turun menjadi 0,386. Kedua kegagalan memerlukan diagnosis berbeda.

Analisis kontribusi bertanda memperlihatkan sesuatu yang hilang pada rerata global. Pada arah 2018 ke 2017, ukuran segmen minimum arah maju memberi kontribusi rata-rata positif pada alarm palsu dan negatif pada serangan yang terlewat. Pelacakan ID yang sama juga menunjukkan bahwa pelatihan ulang dapat memulihkan sebagian serangan sekaligus menghilangkan deteksi yang sebelumnya benar.

Audit data memberi batas tambahan. Dari 139.890 baris SlowHTTPTest, 8.059 masuk sampel. Deduplikasi menyisakan 45 pola, pemeriksaan irisan menyisakan 10, dan pembatasan ukuran panel menyisakan lima. Sebanyak 9.321 dari 9.326 serangan uji adalah Hulk. Angka keseluruhan terutama mencerminkan keluarga tersebut.

Studi ini menjelaskan kesalahan setelah label tersedia. Saat sistem beroperasi, label sering belum tersedia. Di sinilah peran studi penghubung berikutnya.

### 5.5 Paper 5 — Kesalahan Berkeyakinan Tinggi dan Prediksi Selektif Lintas Jaringan

**Usulan penelitian.** Detektor diberi pilihan menunda prediksi yang meragukan untuk ditinjau. Pada kapasitas tinjauan yang sama, penelitian membandingkan skor terkalibrasi, ketidaksepakatan antarmodel dan informasi atribusi. Keputusan untuk menunda dibuat tanpa akses ke label uji.

Ukuran utamanya adalah risiko pada kasus yang tetap diputuskan otomatis. Ukuran pendamping mencakup serangan yang terlewat, distribusi waktu tunggu dan komposisi kasus yang diserahkan kepada analis. Jika ketidakpastian yang diperkirakan rendah justru sering menyertai kesalahan di jaringan baru, aturan penundaan perlu dikaji kembali.

Sebuah pertanyaan yang lebih luas kemudian muncul. Bila skor dari dua jaringan tidak sama andalnya, apa yang terjadi ketika keduanya menyumbang pembaruan kepada satu model bersama?

<a id="bab6"></a>

## BAB VI — BELAJAR BERSAMA TANPA MENGABAIKAN KLIEN

### 6.1 Paper 6 — Nilai tambah pembelajaran federatif

[Paper 6](../federated/paper6-federated.md) menguji kapan model bersama bermanfaat pada tiga klien heterogen. Hasilnya sangat bergantung pada pembanding. Ketika satu model lokal harus melayani semua jaringan, model federatif dapat memberi keuntungan. Ketika jaringan asal diketahui dan setiap kasus dapat diarahkan ke model lokal yang sesuai, keuntungan tersebut berubah.

Pada pengujian yang dilaporkan, MCC gabungan mencapai sekitar 0,78 untuk model federatif dibanding paling tinggi sekitar 0,52 untuk satu model lokal tunggal. Namun, penggunaan model lokal sesuai asal jaringan dapat mengungguli model global. Maka pertanyaan yang relevan bagi pengelola adalah apakah bergabung memberi manfaat dibanding pilihan terbaik yang sudah tersedia di organisasinya.

### 6.2 Paper 7 — Personalisasi dan klien berkinerja terendah

[Paper 7](../federated1/paper7.md) membandingkan 13 strategi pada empat klien. Perhatian bergeser dari rerata menuju distribusi manfaat. Pada data latih penuh, WCA-FedAvg meningkatkan MCC klien terlemah dari 0,4311 menjadi 0,4899 dibanding FedAvg. Pelatihan lokal per klien justru menghasilkan rerata MCC tertinggi, yaitu 0,8308.

Kedua angka itu menjawab tujuan yang berbeda. Memperbaiki keadaan klien terlemah dan memaksimalkan rerata dapat mengarah pada pilihan model berbeda. Naskah juga belum mengisolasi kontribusi pembobotan berbasis kinerja dari pengaruh ukuran sampel. Karena itu, hasil ini tidak cukup untuk menetapkan satu aturan pembobotan sebagai pilihan universal.

### 6.3 Paper 8 — Mempertahankan pengetahuan lama

[Paper 8](../federated2/paper8.md) menambahkan urutan domain ke dalam evaluasi. Sebuah model dapat membaik pada domain terbaru sambil kehilangan kemampuan pada domain lama. Perbandingan juga menjadi tidak seimbang bila hanya satu metode memperoleh kesempatan menyesuaikan ambang.

Dalam ablasi dengan sampel historis bersama, penghapusan mekanisme pemutaran ulang data menurunkan rata-rata MCC akhir dari 0,7716 menjadi 0,4425. Ketika penyimpanan lokal dan kalibrasi pembanding diperhitungkan, selisih antara FCL-PerCal dan FedReplay terkalibrasi pada tiga urutan domain berkisar dari −0,0048 sampai −0,0019. Ketiga interval kepercayaan mencakup nol.

Hasil tersebut menunjukkan pentingnya memisahkan efek akses data historis, pelatihan dan kalibrasi. Bagi pengambil keputusan, informasi mengenai riwayat model sama pentingnya dengan skor terakhir yang dihasilkan.

### 6.4 Paper 9 — Keandalan bukti lintas klien dan waktu

**Usulan penelitian.** Dua klien dapat memiliki penjelasan berbeda karena kondisi jaringan memang berbeda. Paper 9 akan menguji apakah perubahan peringkat dan arah kontribusi fitur pada kasus acuan yang sama mendahului penurunan kualitas keputusan. Pengujian mencakup ketidaksepakatan prediksi, kalibrasi, dan kesalahan yang baru diketahui setelah umpan balik diterima.

Identitas klien harus bertahan antarfase bila penelitian ingin menyatakan bahwa keandalan satu organisasi berubah. Jika data hanya mendukung partisi sementara, kesimpulan dibatasi pada perbandingan kelompok atau fase. Keluaran yang dituju adalah catatan keandalan sumber beserta waktu dan kondisi berlakunya.

Kini detektor dapat memberikan skor dan informasi tentang sumbernya. Analis masih harus menentukan laporan mana yang menyangkut kejadian yang sama dan mana yang perlu diperiksa lebih dahulu.

<a id="bab7"></a>

## BAB VII — MENGUBAH PERINGATAN MENJADI INTELIJEN ANCAMAN

### 7.1 Paper 10 — Korelasi dan prioritas risiko tanpa LLM

**Usulan penelitian.** Misalkan seorang analis hanya dapat meninjau sepuluh kasus dalam satu periode. Jika delapan peringatan teratas ternyata merujuk pada kejadian yang sama, pemeringkatan berdasarkan skor individual dapat menghabiskan sebagian besar kapasitasnya pada satu insiden.

Paper 10 akan menguji cara mengelompokkan laporan berdasarkan waktu, konteks aset dan asal bukti. Setiap kelompok tetap menyimpan tautan ke laporan pembentuknya. Aturan terstruktur menyusun prioritas dengan mempertimbangkan keandalan sumber, potensi dampak, dan ketidakpastian. Metode ini dapat bekerja tanpa LLM sehingga menyediakan pembanding yang dapat diperiksa secara langsung.

Pada kuota yang sama, prioritas berbasis risiko dibandingkan dengan urutan kedatangan dan skor detektor. Keberhasilan dinilai dari jumlah insiden penting yang diperiksa tepat waktu, beban akibat laporan berulang dan insiden berbeda yang keliru digabung. Jika ID insiden tidak tersedia, evaluasi korelasi memerlukan anotasi tersendiri atau skenario sintetis yang diberi penanda.

### 7.2 Paper 11 — Analisis ancaman dengan LLM berbasis bukti

[Paper 11](paper11.md) menguji pembagian kerja antara klasifikator cepat dan LLM. XGBoost menilai seluruh aliran. Gerbang triase menggunakan ketidakpastian serta ketidaksepakatan model untuk memilih kasus. TreeSHAP menghitung kontribusi fitur sesuai kebutuhan. Pencarian pengetahuan menyediakan konteks MITRE ATT&CK, lalu LLM menghasilkan penilaian, penjelasan dan usulan mitigasi.

Pada UNSW-NB15, pemilihan 15% aliran menangkap 80,89% kesalahan detektor cepat. Angka ini menyembunyikan ketimpangan. Gerbang menangkap 86,17% alarm palsu, tetapi hanya 4,98% serangan yang terlewat. Dengan demikian, banyak serangan yang gagal dikenali pada tahap pertama tidak pernah memperoleh analisis lanjutan.

Naskah melaporkan proyeksi dari satu kali inferensi LLM pada 366 aliran terstratifikasi. Penggabungan skor meningkatkan MCC dari 0,7635 menjadi 0,8157, sementara sensitivitas turun dari 0,9854 menjadi 0,9438. Hasil proyeksi ini harus dibedakan dari pengukuran inferensi langsung pada seluruh 82.332 aliran uji. Pembanding tanpa LLM juga perlu dipertahankan karena kontribusi khusus LLM masih belum terisolasi sepenuhnya.

### 7.3 Dari rekomendasi menuju kewenangan bertindak

Sebanyak 99,18% aturan mitigasi yang dinilai memenuhi pemeriksaan sintaks pada Paper 11. Namun, pemeriksaan sintaks tidak memberi informasi tentang kerugian jika usulan diterapkan pada layanan yang salah. Bahkan jika klasifikasi serangan benar, pilihan respons masih dapat tidak proporsional.

Evaluasi agen LLM juga perlu dibedakan menurut tugasnya. Sebagai contoh, prapublikasi *Cyber Defense Benchmark* menguji kemampuan agen menyelidiki log kejadian [9]. Dalam disertasi ini, pertanyaan berlanjut sampai dampak usulan terhadap layanan. Pada titik inilah peran LLM perlu dibatasi oleh bukti, kebijakan dan mekanisme pemeriksaan hasil.

<a id="bab8"></a>

## BAB VIII — KEPUTUSAN DAN MITIGASI OTONOM DALAM SATU ORGANISASI

### 8.1 Paper 12 — Batas otonomi

[Rancangan Paper 12](paper12.md) menempatkan satu organisasi sebagai pengambil keputusan. Tujuannya adalah menentukan kapan respons otomatis memberikan hasil lebih baik dibanding menunggu atau meminta tinjauan. Tindakan otomatis dibatasi pada pilihan yang diizinkan dan dapat dibatalkan dalam simulasi.

Bayangkan dua peringatan dengan skor yang sama. Pada layanan pertama, penundaan berpotensi memperluas kerugian dan pemulihan relatif mudah. Pada layanan kedua, penghentian singkat dapat mengganggu banyak pengguna. Sistem yang hanya membaca skor tidak dapat membedakan kedua keadaan ini. Penelitian akan menguji apakah konteks aset, bukti yang dapat ditelusuri dan ketidakpastian membantu memilih tindakan yang sesuai.

### 8.2 Pembanding, ukuran keselamatan, dan pengujian

Dua perbandingan utama memisahkan manfaat LLM dari manfaat aturan keselamatan. B3 dan B4 menggunakan kebijakan dan batas ketidakpastian yang setara, dengan perbedaan pada penggunaan LLM. B3 dan B2 menguji dampak pembatasan otonomi ketika LLM tetap digunakan. Definisi seluruh konfigurasi tersedia pada rancangan artikel.

Ukuran utama yang diusulkan adalah kerugian simulasi per 1.000 aliran pada kuota tinjauan tetap. Jika satu tindakan memengaruhi banyak aliran, biaya gangguan dicatat satu kali pada tingkat kejadian atau layanan yang terdampak. Nilainya kemudian dinormalisasi terhadap jumlah aliran yang diamati.

$$
L_{1000} = \frac{1000}{N}\sum_{i=1}^{M}
\left(C_{i,\mathrm{ancaman}}+C_{i,\mathrm{gangguan}}+C_{i,\mathrm{tinjauan}}\right).
$$

Di sini $N$ adalah jumlah seluruh aliran yang masuk, termasuk aliran yang tidak memicu peringatan. $M$ adalah jumlah kejadian evaluasi yang sudah melalui pemeriksaan penghitungan ganda. Ketiga biaya mencerminkan sisa dampak ancaman, gangguan akibat tindakan, dan sumber daya untuk peninjauan. Biaya dinyatakan dalam satuan yang disepakati sebelum pengujian. Waktu tunggu yang telah diperhitungkan dalam dampak ancaman tidak dibebankan ulang sebagai biaya tinjauan.

Satu nilai gabungan tetap perlu diurai. Laporkan jumlah tindakan merugikan pada layanan normal, serangan tanpa respons tepat waktu, proporsi kasus yang ditinjau, pelanggaran kebijakan, dan waktu pemulihan. Uji apakah pilihan metode berubah ketika asumsi biaya diubah. Penilai dampak dipisahkan dari fungsi yang digunakan sistem untuk memilih tindakan.

### 8.3 Verifikasi dampak dan pemulihan

Rancangan simulasi memutar ulang kejadian dari keadaan awal yang sama. Cabang pertama memantau tanpa tindakan otomatis. Cabang kedua mengikuti kebijakan yang sedang diuji. Kapasitas analis dan kondisi gangguan dari luar dipertahankan sebanding. Setelah tindakan, sistem memeriksa keadaan ancaman, ketersediaan layanan dan, bila relevan, integritas data.

Hasil yang penting mencakup tindakan yang harus dibatalkan dan pemulihan yang gagal. Jika respons menekan ancaman tetapi mengganggu layanan lebih lama daripada pilihan pembanding, hasil tersebut harus terlihat dalam laporan. Jika LLM tidak memperbaiki keputusan, pembanding tanpa LLM tetap menjadi kandidat untuk penelitian kolaboratif.

Paper 12 menghasilkan acuan lokal untuk pertanyaan berikutnya. Apa yang terjadi bila organisasi menerima bukti tambahan yang belum dimilikinya ketika keputusan awal dibuat?

<a id="bab9"></a>

## BAB IX — PERTAHANAN OTONOM KOLABORATIF

### 9.1 Paper 13 — Nilai informasi lintas organisasi

[Rancangan Paper 13](paper13.md) menguji kondisi ketika informasi dari pihak lain dapat mengubah hasil pertahanan. Dua organisasi mungkin melaporkan pola yang sama karena keduanya menerima informasi dari satu sumber. Menghitung laporan itu sebagai dua konfirmasi independen dapat menaikkan keyakinan tanpa menambah bukti.

Setiap laporan memuat penanda asal, waktu, tingkat ketidakpastian dan ringkasan bukti yang diizinkan. Organisasi penerima menilai relevansi serta usia laporan dan tetap memegang kewenangan atas layanan lokal. Penghilangan alamat atau data mentah belum membuktikan privasi formal. Evaluasi perlu mencatat atribut yang dapat terungkap dan manfaat tambahan setiap tingkat perincian.

### 9.2 Pemisahan efek model bersama dan pertukaran bukti

| Konfigurasi | Model deteksi | Informasi saat keputusan | Pertanyaan |
|---|---|---|---|
| F0 | Lokal | Lokal | Bagaimana hasil organisasi mandiri? |
| F1 | Federatif | Lokal | Apa manfaat perubahan model saja? |
| F2 | Lokal | Lokal dan eksternal | Apakah laporan membantu tanpa model bersama? |
| F3 | Federatif | Lokal dan eksternal | Bagaimana kedua bentuk kolaborasi bekerja bersama? |

Kontras utama F3 terhadap F1 mempertahankan detektor federatif yang sama. F2 terhadap F0 mengulang pertanyaan pada detektor lokal. F4 dan F5 dalam rancangan artikel menguji pembobotan sumber dan manfaat LLM secara terpisah. Semua konfigurasi hanya boleh memakai laporan yang telah tiba sebelum keputusan.

Untuk klien $k$, manfaat pertukaran bukti didefinisikan sebagai

$$
\Delta_k = L_{1000,k}(\mathrm{F1}) - L_{1000,k}(\mathrm{F3}).
$$

Nilai positif menyatakan kerugian berkurang setelah pertukaran bukti. Selain rerata dengan bobot sama per klien, laporkan nilai terendah dan jumlah klien dengan nilai negatif. Jika satu organisasi mengalami gangguan yang jauh lebih lama, keuntungan rata-rata perlu dibaca bersama kerugian tersebut.

### 9.3 Evaluasi arsitektur secara menyeluruh

Evaluasi akhir dimulai dari aliran yang masuk, termasuk ancaman yang tidak pernah memicu peringatan. Selanjutnya, setiap kejadian ditelusuri melalui penjelasan, perubahan keputusan setelah menerima bukti, tindakan, pembatalan bila diperlukan, serta status layanan pada akhir periode pengamatan.

| Skenario | Perubahan yang diuji | Bukti yang dicari |
|---|---|---|
| Bukti saling melengkapi | Sumber tambahan mengetahui kondisi yang belum terlihat lokal | Penanganan lebih tepat waktu tanpa peningkatan gangguan yang tidak dapat diterima |
| Laporan berulang | Jumlah laporan meningkat dengan sumber asal tetap | Keputusan tidak berubah hanya karena pengulangan |
| Informasi terlambat atau keliru | Bukti tiba setelah keputusan atau bertentangan dengan pengamatan lokal | Kemampuan mempertahankan keputusan lokal atau membatalkan tindakan |
| Kebijakan berbeda | Organisasi memiliki biaya gangguan berbeda | Keputusan dapat berbeda sambil tetap sesuai dengan batas lokal |

Rekaman dari tahun berbeda tidak diperlakukan sebagai bukti bahwa beberapa organisasi mengalami satu insiden bersama. Bila keterkaitan kejadian dibuat untuk simulator, hubungan tersebut dicatat sebagai asumsi. Validasi pada trafik teramati dan eksperimen kolaborasi sintetis dilaporkan terpisah.

Skenario paling informatif untuk sintesis adalah ketika satu laporan yang keliru berdampak pada beberapa organisasi. Pelacakan asal bukti memungkinkan peneliti membedakan kesalahan deteksi awal, penghitungan bukti berulang, dan kegagalan kebijakan lokal. Pemisahan itu menentukan komponen mana yang perlu diperbaiki.

<a id="bab10"></a>

## BAB X — SINTESIS, KONTRIBUSI, DAN BATAS KESIMPULAN

### 10.1 Jawaban sementara atas rumusan masalah

| Rumusan | Bukti yang sudah tersedia | Hal yang masih harus dibuktikan |
|---|---|---|
| RM1 — Keandalan deteksi | Hasil lintas domain, hari dan klien menunjukkan bahwa skor agregat dapat menutupi kegagalan pada kondisi tertentu. | Apakah risiko kegagalan dapat diketahui sebelum label tersedia dan tetap berlaku pada klien baru? |
| RM2 — Analisis ancaman | Atribusi bertanda memperlihatkan perbedaan pola kesalahan. Triase Paper 11 lebih banyak menjangkau alarm palsu daripada serangan yang terlewat. | Apakah penjelasan memperbaiki prioritas insiden dibanding aturan terstruktur yang setara? |
| RM3 — Kewenangan bertindak | Keluaran mitigasi Paper 11 dapat diperiksa sintaksnya. | Apakah respons yang dipilih mengurangi kerugian dengan beban analis tetap? |
| RM4 — Pemulihan dan kolaborasi | Paper 0 menunjukkan pemulihan berkas terkendali. Paper 6–8 menunjukkan manfaat model bersama bergantung pada klien serta pembanding. | Apakah tambahan bukti lintas organisasi memperbaiki pemulihan layanan setelah efek pelatihan bersama dipisahkan? |

### 10.2 Kontribusi dan ancaman terhadap validitas

Kontribusi yang telah mempunyai dasar empiris mencakup diagnosis perbedaan antara pemeringkatan dan ambang, pemeriksaan atribusi berdasarkan jenis kesalahan, serta evaluasi pembelajaran bersama pada tingkat klien. Kontribusi integratif yang masih dituju adalah penelusuran dampak keputusan dari bukti awal sampai kondisi akhir layanan.

Ada tiga batas utama. Pertama, distribusi hasil dapat dipengaruhi pemilihan hari dan proses deduplikasi. Kedua, penggunaan ulang data dalam sejumlah artikel berarti hasilnya tidak selalu merupakan replikasi independen. Ketiga, simulasi dapat menguntungkan kebijakan tertentu jika model dampaknya memakai asumsi yang sama dengan pembuat keputusan. Setiap artikel penutup perlu menyatakan data yang dipakai ulang, hasil yang benar-benar baru, dan asumsi yang paling memengaruhi kesimpulan.

Untuk menguji sumbangan arsitektur, pilih sedikitnya tiga jenis kejadian yang dapat ditelusuri penuh, yaitu kejadian yang berhasil ditangani, ancaman yang luput, dan layanan normal yang terganggu akibat tindakan. Sajikan bukti yang tersedia pada setiap waktu, pilihan alternatif, serta dampak yang teramati atau disimulasikan. Pemilihan contoh harus melengkapi statistik seluruh kasus.

### 10.3 Penutup

Pada awal buku, pertanyaan tentang 43 berkas memiliki jawaban yang bisa diperiksa. Berkas dikembalikan dan integritasnya diuji. Pada akhir rangkaian penelitian, pertanyaannya lebih luas. Ketika sebuah peringatan diterima, apakah sistem memiliki bukti yang cukup untuk mengambil keputusan, dan apakah layanan menjadi lebih terlindungi setelah keputusan dijalankan?

Jawabannya masih membutuhkan pengujian Paper 12 dan 13. Jika pengujian menunjukkan bahwa pada kondisi tertentu menunggu, mempertahankan keputusan lokal, atau meminta bantuan manusia memberikan hasil lebih baik, batas tersebut merupakan temuan penting. Arsitektur pertahanan otonom perlu menjelaskan kapan kewenangannya layak digunakan dan kapan kewenangan itu perlu dikembalikan kepada manusia.

<a id="pustaka"></a>

## Daftar pustaka inti

1. Yang, L., dkk. (2024). [True Attacks, Attack Attempts, or Benign Triggers? An Empirical Measurement of Network Alerts in a Security Operations Center](https://www.usenix.org/conference/usenixsecurity24/presentation/yang-limin). USENIX Security.
2. NIST (2025). [Incident Response Recommendations and Considerations for Cybersecurity Risk Management](https://doi.org/10.6028/NIST.SP.800-61r3). Special Publication 800-61 Rev. 3.
3. Cantone, M., Marrocco, C., & Bria, A. (2024). [Machine Learning in Network Intrusion Detection: A Cross-Dataset Generalization Study](https://doi.org/10.1109/ACCESS.2024.3472907). IEEE Access.
4. Liu, L., dkk. (2022). [Error Prevalence in NIDS Datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018](https://doi.org/10.1109/CNS56114.2022.9947235). IEEE CNS.
5. Lundberg, S. M., dkk. (2020). [From local explanations to global understanding with explainable AI for trees](https://www.nature.com/articles/s42256-019-0138-9). Nature Machine Intelligence.
6. Arreche, O., Guntur, T., & Abdallah, M. (2024). [XAI-IDS: Toward Proposing an Explainable Artificial Intelligence Framework for Enhancing Network Intrusion Detection Systems](https://www.mdpi.com/2076-3417/14/10/4170). Applied Sciences.
7. McMahan, B., dkk. (2017). [Communication-Efficient Learning of Deep Networks from Decentralized Data](https://proceedings.mlr.press/v54/mcmahan17a.html). ICML.
8. Jeon, S., & Kim, A. (2026). [A Label-Efficient Adaptive Retraining Framework for Network Intrusion Detection Under Streaming Arrival Bias](https://www.mdpi.com/2079-9292/15/17/3812). Electronics.
9. Chona, A., Kozlov, I., & Kumar, A. (2026). [Cyber Defense Benchmark: Agentic Threat Hunting Evaluation for LLMs in SecOps](https://arxiv.org/abs/2604.19533). Prapublikasi arXiv.

<a id="lampiran"></a>

## Lampiran — Peta artikel dan urutan pengerjaan

| Bab | Artikel | Bahan utama | Keluaran untuk bab berikutnya |
|---|---|---|---|
| IV | 0 | Naskah pencadangan dan pemulihan | Ukuran keberhasilan pemulihan |
| V | 1–5 | Empat naskah deteksi dan usulan prediksi selektif | Skor, pola kesalahan dan ketidakpastian |
| VI | 6–9 | Tiga naskah federatif dan usulan penilaian keandalan | Bukti beserta asal dan kondisi berlakunya |
| VII | 10–11 | Usulan prioritas risiko serta naskah NIDS hibrida | Dugaan insiden dan rekomendasi yang dapat ditinjau |
| VIII | 12 | Rancangan evaluasi lokal | Kebijakan lokal dan pengukuran konsekuensi |
| IX | 13 | Rancangan evaluasi kolaboratif | Dampak per klien dan bukti untuk sintesis |

Prioritas pengerjaan mengikuti [roadmap disertasi](roadmap_disertasi.md). Audit Paper 11 mendahului pembangunan simulator bersama. Paper 12 menetapkan pembanding lokal. Paper 13 menguji kolaborasi dengan mempertahankan pembanding tersebut. Paper 5, 9 dan 10 dapat dikembangkan kemudian dari bukti yang telah dicatat, dengan pengujian tambahan jika diperlukan. Sebelum ujian disertasi, perbarui status tiap artikel, metadata publikasi, rincian kontribusi penulis, serta ketentuan penggunaan ulang naskah sesuai pedoman perguruan tinggi.
