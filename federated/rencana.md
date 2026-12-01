# RENCANA — menyatukan pengetahuan dari tiga tempat hanya dengan mengirim bobot

> Dokumen ide, bukan hasil. Semua angka di bawah adalah hasil yang SUDAH ada (sumber disebut). Setiap ide
> ditandai sebagai **hipotesis** sampai diuji. Angka baru harus dari eksekusi nyata di SageMaker; sel yang
> belum dijalankan tetap `[TBD]`. SFM tidak dipakai sebagai rujukan atau fondasi.
> Catatan: nama metode dan sitasi di bawah ditulis dari ingatan saya, **belum diverifikasi** lewat pencarian.

## 1. Glosarium — istilah yang harus dipahami dulu

> Baca bagian ini sebelum bagian lain. Angka yang disebut adalah hasil yang sudah ada di proyek ini.
> Istilah pendukung (IID, ronde, z-score, MCC) dijelaskan singkat di dalam definisi.
> MCC = ukuran kualitas deteksi dari −1 sampai 1 (0 setara tebakan, 1 sempurna), tahan terhadap data tak seimbang.

| Kata | Definisi |
|---|---|
| **FedAvg** | *Federated Averaging*, cara paling dasar menyatukan model dari banyak klien. Satu **ronde**: (1) server mengirim bobot model ke semua klien; (2) tiap klien melatihnya sebentar pada datanya sendiri; (3) klien mengirim bobot hasilnya ke server, data tidak dikirim; (4) server merata-ratakan bobot itu, dibobot menurut jumlah data tiap klien, menjadi model global baru. Ulangi banyak ronde. Kelemahan: bila data antar klien sangat berbeda, bobot lokal saling menarik ke arah berlawanan dan rata-ratanya bisa lebih buruk daripada model lokal. |
| **FedPer** | *Federated Personalization*. Seperti FedAvg, tetapi sebagian lapisan model sengaja **tidak dikirim** dan tetap milik klien (dipersonalisasi); hanya sisanya yang dirata-ratakan. Di percobaan `jG_01` (kode M4) lapisan pertama, yang menerima fitur, tetap lokal di tiap klien, sedangkan lapisan dalam dibagi bersama. Ini metode federated terbaik di `jG_01` (MCC 0,840). Varian lain yang lazim justru menjaga lapisan terakhir tetap lokal. |
| **FedProx** | FedAvg dengan tambahan **penalti** saat pelatihan lokal: bobot lokal ditarik agar tidak menjauh dari bobot global (besar penalti = μ/2 × kuadrat jarak ke model global). **μ** (dibaca "mu") menentukan kekuatan tarikan: μ = 0 sama dengan FedAvg, μ besar membuat klien sangat patuh pada model global. Dibuat untuk meredam *client drift* pada data non-IID. Di proyek baru dicoba μ = 0,01. |
| **local-only** | Tiap klien melatih model **hanya dari datanya sendiri** dan tidak berbagi apa pun. Dipakai sebagai pembanding bawah ("tanpa kolaborasi"). Pada `jG_01` ia sangat baik di data klien sendiri (MCC 0,870), tetapi pada Paper 6 ia gagal diuji di data tempat lain (MCC 0,226 dan 0,010 pada gabungan test far). |
| **terpusat** (*centralized*) | Semua data klien **digabung di satu tempat** lalu satu model dilatih dari seluruhnya. Biasanya dianggap batas atas kinerja, tetapi melanggar tujuan federated (data mentah keluar dari klien), jadi hanya dipakai sebagai pembanding. Pada `jG_01` MCC-nya 0,864. |
| **far** | Pasangan dataset yang diekstrak dengan **alat berbeda**: CSE-CIC-IDS2018 (CICFlowMeter) dan UNSW-NB15 (Argus/Bro). Karena skemanya berbeda, hanya **9 fitur** yang punya padanan di keduanya. Jarak distribusi keduanya memang lebih besar (jarak Wasserstein 0,455 dibanding 0,235 pada pasangan near dengan 9 fitur), tetapi jarak itu tidak memprediksi kualitas hasil federated. |
| **near** | Pasangan CIC-IDS2017 dan CSE-CIC-IDS2018, diekstrak dengan **alat yang sama** (CICFlowMeter), sehingga **76 fitur** selaras. Disebut "dekat" karena alatnya sama, bukan karena distribusinya terbukti dekat: sebuah pengklasifikasi domain masih memisahkan keduanya hampir sempurna. **near-9** = pasangan near yang hanya memakai 9 fitur yang sama dengan far. |
| **seed** | Angka awal untuk pembangkit bilangan acak. Ia menentukan hal-hal acak dalam percobaan: nilai awal bobot, urutan data saat pelatihan, dan pembagian data. Seed sama menghasilkan hasil yang sama persis (terbukti: ulangan `jG_01` identik dengan run pertama); seed berbeda menghasilkan hasil sedikit berbeda. Karena itu percobaan diulang dengan 5 seed (42, 13, 101, 202, 303), lalu dilaporkan rata-rata dan selang kepercayaan 95% (CI), supaya hasilnya bukan kebetulan satu undian. |
| **prior label** | Proporsi tiap kelas pada data suatu klien; di sini persentase serangan dibanding trafik normal. Pada pasangan far: CIC sekitar 17% serangan, UNSW sekitar 55%. Pada pasangan near: sekitar 19% dan 24%. Bila proporsinya berbeda, model lokal condong ke arah yang berbeda, dan rata-rata bobot bisa kacau. |
| **fitur heterogen** | Klien memiliki **kolom fitur yang berbeda**: jumlah, nama, satuan, atau cara hitungnya, karena alat ekstraksinya berbeda. Contoh: CIC punya sekitar 76–80 kolom, UNSW 42, dan hanya 9 yang berpadanan. Rata-rata bobot menuntut bentuk bobot yang sama, sehingga perlu irisan fitur (membuang yang tidak sama) atau pengisian nol. Beda dengan **non-IID**: pada non-IID kolomnya sama tetapi distribusinya berbeda. |
| **MLP** | *Multi-Layer Perceptron*, jaringan saraf paling sederhana. Beberapa lapisan "neuron"; tiap neuron menghitung penjumlahan berbobot dari masukannya lalu menerapkan fungsi non-linear (ReLU di lapisan dalam). Masukan: fitur satu aliran trafik. Keluaran: peluang bahwa aliran itu serangan (fungsi sigmoid, nilai 0–1). Di proyek ditulis sendiri dengan numpy. |
| **MLP 128-64** | MLP dengan **dua lapisan tersembunyi**, berisi 128 dan 64 neuron. Bentuk lengkapnya d → 128 → 64 → 1, dengan d = jumlah fitur masukan (9 atau 76) dan 1 = peluang serangan. Jumlah parameter: 9.601 untuk d = 9 dan 18.177 untuk d = 76 (dihitung dari bentuknya). Bobot inilah yang dikirim ke server tiap ronde. |
| **SGD** | *Stochastic Gradient Descent*, cara paling dasar melatih jaringan. Tiap langkah: ambil satu **mini-batch** data (256 contoh), hitung **gradien** (arah yang menaikkan kesalahan), lalu geser bobot sedikit melawan arah itu dengan laju belajar tetap (0,003). Sederhana, tetapi lambat dan sensitif terhadap fitur yang skalanya sangat berbeda. Setelan "lemah" di Paper 6 memakai SGD dengan z-score. |
| **log bertanda** (*signed log*) | Transformasi tiap fitur: tanda asli × log(1 + nilai mutlak). Fitur trafik seperti jumlah byte atau durasi bisa berkisar dari 0 sampai jutaan (**berekor panjang**); log memampatkannya agar model tidak didominasi beberapa nilai ekstrem, dan "bertanda" menjaga agar nilai negatif tetap negatif. Dilanjutkan dengan **z-score** (kurangi rata-rata, bagi simpangan baku, dihitung dari data latih klien itu sendiri). |
| **Adam** | Cara melatih jaringan yang lebih canggih daripada SGD: laju belajar tiap bobot disesuaikan otomatis memakai rata-rata bergerak dari gradien dan kuadratnya. Umumnya lebih cepat dan lebih stabil. Di proyek memakai laju belajar 0,001. **Log bertanda + Adam** disebut **setelan kuat**, karena membuat MLP hampir setara model pohon (`jF_01`). |
| **L0** | Anak tangga 0, kondisi paling mudah. Satu dataset (CIC-2017) dibagi **acak** ke tiga klien, sehingga distribusi tiap klien sama (**IID** = *independent and identically distributed*). Pemeriksaan kewarasan: rata-rata bobot seharusnya mendekati terpusat. |
| **L1** | Masih satu dataset, tetapi tiap klien sengaja **tidak memiliki beberapa keluarga serangan** (misalnya klien A tidak pernah melihat serangan web). Ini menguji inti tujuan kita: apakah pengetahuan tentang serangan yang tidak dimiliki suatu klien bisa datang dari klien lain hanya lewat bobot. Bila gagal di sini, masalahnya ada pada cara penyatuan, bukan pada fitur. |
| **L2** | L1 ditambah **proporsi serangan dan normal yang berbeda** antar klien (prior label berbeda). Menguji apakah ketimpangan proporsi ikut merusak penyatuan. |
| **L3** | Pasangan **near**: CIC-2017 dan CIC-2018. Dua dataset berbeda, alat ekstraksi sama. |
| **L4** | Pasangan **far**: ditambah UNSW-NB15 yang skema fiturnya berbeda. Tingkat tersulit. |

> L0 sampai L4 adalah **tangga kesulitan** (rencana Tahap 1 di bawah): tiap anak tangga hanya mengubah satu hal, supaya terlihat di anak tangga mana penyatuan mulai rusak.

## 2. Tujuan

Tiga tempat (klien), masing-masing punya data sendiri. Tiap tempat melatih model lokal, lalu hanya **bobot**
yang dikirim. Hasil penyatuan harus membawa pengetahuan dari ketiganya, tanpa memindahkan data mentah.

**Status jujur:** tujuan ini belum tercapai dalam bentuk yang ketat. Bukti yang ada:

| Temuan | Angka | Sumber |
|---|---|---|
| Pada test klien sendiri, local-only setara terpusat | 0,870 vs 0,864 | `jG_01` (setelan kuat, 3 klien) |
| Tidak ada metode federated yang mengalahkan local-only di domain sendiri | terbaik FedPer 0,840 | `jG_01` |
| Terpusat lebih baik dari FedAvg | +0,095 (CI 0,062–0,129) | `jG_01` |
| Pada gabungan test, federated mengalahkan local-only | far 0,647 vs 0,226/0,010; near 0,851 vs 0,433/0,598 | Paper 6, setelan lemah |
| Irisan 9 fitur tidak stabil untuk UNSW | MCC 0,10–0,52 antar seed | `jG_01` |
| Agregasi bertingkat tidak lebih baik dari isi-nol | −0,005 (CI −0,026; +0,016) | `jG_01` |

Artinya, manfaat penyatuan baru terlihat pada setelan lemah dan pada gabungan test. Pada setelan kuat, manfaatnya
**belum diukur dengan benar**, karena `jG_01` hanya menilai tiap klien pada datanya sendiri.

## 3. Diagnosis: kenapa belum berhasil (hipotesis, urut kecurigaan)

1. **Yang diukur tidak sama dengan tujuan.** Tujuannya "membawa pengetahuan dari tempat lain". Di domain sendiri,
   local-only wajar sudah cukup baik, jadi manfaat penyatuan tidak terlihat. Yang harus diukur: kinerja pada data
   tempat lain dan pada jenis serangan yang tidak dimiliki tempat itu. Dukungan: tabel di atas.
2. **Dua penyebab tercampur.** Percobaan kita sekaligus mengubah skema fitur, prior label (0,17 vs 0,55), dan domain.
   Kalau gagal, tidak tahu sebabnya. Dukungan: naskah Paper 6 sendiri tidak bisa memisahkan faktor-faktor ini.
3. **Fitur heterogen merusak rata-rata bobot.** Irisan 9 fitur membuang informasi dan mengacaukan UNSW; isi-nol
   memperbaiki (+0,161) tetapi mencampur fitur tambahan dengan penanda klien. Dukungan: `jG_01`.
4. **Pelatihan dan praproses lemah.** MLP dengan z-score dan SGD kurang terlatih; log bertanda dan Adam menutup
   hampir seluruh jarak ke pohon (dalam 0,025). Dukungan: `jF_01`. Semua hasil federated Paper 6 memakai setelan lemah.
5. **Terlalu sedikit klien dan terlalu sedikit celah pengetahuan.** Dengan 3 klien yang jenis seranganya banyak
   tumpang tindih, tidak ada yang "ditambahkan" oleh klien lain. Belum diuji.
6. **Satuan fitur berbeda antar alat** (misalnya durasi dalam mikrodetik vs detik). Normalisasi lokal hanya
   meredam sebagian. Dukungan: catatan di `fsfm-design.md`. Belum diuji terpisah.

## 4. Prinsip percobaan berikutnya

- Satu pertanyaan per notebook; sebelum menjalankan, tulis kriteria lolos/gagal (seperti H1–H3 di `fsfm-design.md`).
- Bangun bertahap dari kondisi paling mudah, supaya terlihat di anak tangga mana penyatuan mulai rusak.
- Pakai mesin `jG_01` (log bertanda, Adam, MLP 128-64) sebagai dasar, dan **simpan bobot model** supaya bisa dievaluasi silang.
- Laporkan hasil negatif apa adanya.

## 5. Ide percobaan (urut dari murah dan informatif)

### Tahap 0 — Perbaiki pengukuran (wajib dulu)

**Ide 0.1 — Evaluasi silang-tempat pada setelan kuat.** Untuk setiap model (local-only, FedAvg, FedPer, FedProx,
terpusat), ukur MCC pada test **semua** tempat, bukan hanya tempatnya sendiri. Hitung *transfer gain* =
MCC pada tempat lain dikurangi MCC local-only pada tempat itu. Ini ukuran yang sesuai tujuan.
Biaya: kecil (ulang `jG_01` dengan penyimpanan bobot dan evaluasi silang).

**Ide 0.2 — Recall per jenis serangan.** Label biner menyembunyikan jenis serangan yang hilang di suatu tempat.
Perlu ekstraksi ulang dari CSV mentah dengan label jenis serangan (dugaan: CIC-2017/2018 per hari dan UNSW
dengan `attack_cat`; **perlu diverifikasi** di S3). Biaya: sedang.

### Tahap 1 — Tangga kesulitan (mencari titik patah)

Satu dataset (CIC-2017), tiga klien, ekstraktor sama, fitur sama. Hanya satu hal yang diubah per anak tangga:

| Anak tangga | Partisi tiga klien | Pertanyaan |
|---|---|---|
| L0 | IID | Apakah rata-rata bobot mendekati terpusat? (sanity check) |
| L1 | Tiap klien kehilangan beberapa **keluarga serangan** | Apakah pengetahuan serangan yang hilang bisa ditransfer lewat bobot saja? |
| L2 | L1 + prior label berbeda | Apakah prior label merusak? |
| L3 | Pasangan near (CIC-2017 + CIC-2018) | Dampak dataset berbeda, ekstraktor sama |
| L4 | Pasangan far (+ UNSW, fitur beda) | Dampak skema fitur berbeda |

Hipotesis: L1 sudah cukup untuk melihat apakah "kirim bobot saja" bisa menyatukan pengetahuan. Kalau gagal di L1,
masalahnya algoritmik, bukan soal fitur. Kriteria lolos (**usulan, belum disepakati**): MCC pada serangan yang tidak dimiliki
klien ≥ local-only + 0,10, dan MCC di domain sendiri turun ≤ 0,02.

### Tahap 2 — Kandidat metode yang tetap hanya mengirim bobot

Dibandingkan dengan baris dasar yang sama (local-only, FedAvg, FedProx, FedPer, terpusat):

| Ide | Mekanisme | Mengapa mungkin berhasil | Risiko |
|---|---|---|---|
| **A. Lapisan masuk per tempat + badan bersama** | Lapisan pertama lokal (menangani skema fitur sendiri), lapisan dalam dirata-rata. Ini mirip M4 di `jG_01`, yang terbaik di antara metode federated (0,840) | Sudah terbukti paling baik di data kita | Kalah dari local-only di domain sendiri (0,030) |
| **B. FedAvg lalu fine-tune lokal** | Model global dilatih ulang beberapa langkah di tiap tempat | Murah; menjaga spesialisasi lokal | Bisa melupakan pengetahuan tempat lain; harus diukur dengan Ide 0.1 |
| **C. Personalisasi ala Ditto** | Model pribadi dilatih dengan penalti mendekati model global | Menyeimbangkan lokal dan global tanpa memisah lapisan | Perlu penyetelan penalti |
| **D. Kumpulan model, bukan rata-rata bobot** | Tiap tempat menerima bobot tempat lain dan menggabungkan **probabilitasnya** saat inferensi | Menghindari interferensi rata-rata bobot; tidak perlu pelatihan baru (model lokal sudah ada) | Bukan satu model tunggal; inferensi K kali. Perlu disepakati apakah ini masih "menyatukan" |
| **E. Rata-rata dengan pencocokan neuron** (FedMA, fusi berbasis transport optimal) | Menyelaraskan urutan neuron sebelum rata-rata | Menangani ketidakselarasan bobot saat inisialisasi atau lintasan berbeda | Kompleks; manfaat pada MLP kecil tidak pasti |
| **F. Bobot agregasi sadar-konflik** | Update yang bertentangan dengan arah global diberi bobot lebih kecil | Menjawab konflik lokal-global (celah 3 dari reviewer) | Mirip metode yang sudah ada; perlu pembanding yang adil |
| **G. Pohon sebagai pembelajar dasar** | Tiap tempat melatih pohon, model (aturan pohon) dikirim dan digabung sebagai ensemble | Pohon jauh lebih kuat pada 9 fitur (0,84–0,95 vs MLP 0,59–0,65 di setelan lemah) | Ambang pohon bergantung satuan; skema fitur berbeda bisa merusak. Harus diuji, bukan diasumsikan |

Yang saya sarankan diuji lebih dulu: **D** (tanpa pelatihan baru), lalu **B** dan **C** (murah), lalu **A**.
E dan F dikerjakan hanya kalau A sampai D menunjukkan celah yang bisa diperbaiki.

### Tahap 3 — Dinamika (hanya bila Tahap 1–2 menunjukkan ada celah)

Pergeseran distribusi antar-waktu dan pelupaan (celah 2 dan 3 dari reviewer). Butuh data temporal (urutan hari
atau jenis serangan). Partisi kita sekarang acak dan tidak membawa waktu, jadi perlu ekstraksi ulang. Bagian dari
pergeseran akan dikonstruksi (simulasi) dan harus diakui. Jangan dimulai sebelum Tahap 0–2 selesai.

## 6. Kriteria keberhasilan (usulan, harus disepakati SEBELUM melihat angka)

- **S1 (transfer):** MCC model gabungan pada data tempat lain ≥ local-only + 0,10 (CI 95% t-berpasangan, 5 seed, batas bawah > 0).
- **S2 (tidak merusak lokal):** MCC pada data tempat sendiri turun ≤ 0,02 dari local-only.
- **S3 (hanya bobot):** tidak ada data atau statistik per-sampel yang dikirim. Statistik ringkasan, bila dipakai, dilaporkan terpisah.
- Bila S1 gagal di Tahap 1 (L1), berhenti dan laporkan: penyatuan lewat bobot saja tidak menambah pengetahuan pada setelan ini.

## 7. Hal yang belum diketahui

- Apakah CIC-2017, CIC-2018, dan UNSW di S3 menyimpan jenis serangan (untuk Tahap 0.2 dan Tahap 1).
- Kebaruan: belum ada pencarian literatur untuk federated continual / personalisasi NIDS. Jangan klaim kebaruan sebelum itu.
- Apakah gabungan probabilitas (Ide D) dianggap sah sebagai "penyatuan pengetahuan" untuk tujuan paper.
- Hasil `01_belajar` (L0) di SageMaker: belum ada yang saya lihat.

## 8. Hubungan dengan Paper 6

Rencana ini terpisah. `paper6-federated.tex` tetap berupa bukti dan protokol evaluasi tanpa SFM. Temuan Tahap 0.1
(evaluasi silang pada setelan kuat) juga mengisi butir terbuka teratas Paper 6, jadi hasilnya berguna untuk keduanya.

---

## 9. Ide dari literatur (bukan SFM)

> Dicari dari web pada sesi ini. Yang saya baca hanya **abstrak dan cuplikan**, bukan isi lengkap. Kebanyakan masih
> preprint (beberapa menyebut "under review"), jadi mekanisme rinci, angka, dan kualitasnya harus dibaca dan
> diverifikasi sebelum dipakai atau dikutip. Parafrase dari sumber asli.

| Sumber | Ide | Relevansi untuk kita |
|---|---|---|
| Transferable Federated NIDS ([arXiv 2508.09060](https://arxiv.org/abs/2508.09060), under review) | Tujuannya membekali model terhadap serangan yang belum dikenal memakai pengetahuan serangan yang sudah dikenal. Mengusulkan CNN, praproses dua langkah, dan agregasi *Block-Based Smart Aggregation* (BBSA) yang memaksimalkan jumlah hubungan transfer antar-klien | Persis tujuan kita ("bawa pengetahuan dari tempat lain"), dan **mengukurnya dengan benar**. Mekanisme BBSA belum saya baca |
| Adaptive and Proximal Federated Optimization for Transferable NIDS ([arXiv 2610.19808](https://arxiv.org/abs/2610.19808), 5 halaman) | Pada CIC-IDS2017 dengan 11 klien, metrik utamanya adalah **jumlah pasangan klien** yang model hasil transfernya melewati akurasi 70%. Optimizer proximal dengan regularisasi kuat memberi 48 pasangan vs 42 untuk FedAvg; optimizer adaptif ala FedAdam 46. SMOTE menaikkan akurasi per pasangan tetapi mengurangi cakupan | (1) Kita hanya mencoba FedProx dengan μ = 0,01; μ besar belum diuji. (2) Metrik pasangan klien dapat kita pakai dengan MCC, bukan akurasi |
| Global Layers ([arXiv 2305.19290](https://arxiv.org/abs/2305.19290), under review) | Personalisasi parsial untuk data tabular yang menangani pergeseran P(X,Y) **dan ruang masukan/keluaran yang berbeda antar-klien** (fitur dan kelas eksklusif milik klien). Dilaporkan lebih baik dari FedAvg dan local-only, dan beberapa klien melampaui baseline terpusat. Diuji pada Covertype dan data jantung, **bukan NIDS** | Versi formal dari ide A kita (lapisan masuk per tempat), yang memang metode federated terbaik di `jG_01`. Tidak memakai pemetaan fitur semantik |
| Stacked-unsupervised FL ([arXiv 2209.00721](https://arxiv.org/abs/2209.00721), terbit di *Computers & Security* 2023) | Autoencoder dalam ditambah pengklasifikasi energi dalam ensemble, untuk NIDS berbasis flow lintas-silo. Dilaporkan lebih baik dari pembelajaran lokal dan evaluasi silang naif, dan baik pada silo non-IID | Mendukung gagasan menggabungkan model (ensemble) daripada merata-ratakan bobot. Hati-hati: percobaan autoencoder satu-kelas kita gagal bahkan secara terpusat |
| Federated Imputation under Heterogeneous Feature Spaces ([arXiv 2605.16099](https://arxiv.org/abs/2605.16099)) | Menyatakan bahwa rata-rata parameter (FedAvg) hanya memindahkan sedikit informasi antar kelompok fitur yang tumpang tindihnya lemah atau terpisah | Mendukung diagnosis kita nomor 3 (rata-rata bobot tidak menyatukan pengetahuan lintas fitur yang berbeda) |
| FLEKD ([arXiv 2401.11968](https://arxiv.org/abs/2401.11968)) | Distilasi pengetahuan berbasis ensemble untuk IDS pada IoT heterogen, sebagai agregasi yang lebih fleksibel daripada fusi model biasa | Bisa menggabungkan model tanpa merata-ratakan bobot, tetapi **perlu dicek** apakah butuh data tambahan di server; jika ya, melanggar syarat "hanya bobot" |

Yang sengaja tidak dipakai: pendekatan penyelarasan semantik fitur berbasis LLM (mis. [arXiv 2510.00065](https://arxiv.org/abs/2510.00065)),
karena secara semangat sama dengan SFM.

### Ide baru yang diturunkan (hipotesis, belum diuji)

| Kode | Ide | Biaya | Kriteria |
|---|---|---|---|
| **J** | **Matriks transfer.** Untuk setiap model, ukur MCC pada test semua tempat dan hitung jumlah pasangan yang melewati ambang (misalnya MCC ≥ 0,5). Sama dengan Ide 0.1, tetapi memakai bentuk yang dipakai literatur transferability | kecil | Laporkan matriks lengkap, bukan satu angka |
| **I** | **Sapuan regularisasi proximal dan optimizer server.** FedProx dengan μ ∈ {0,01; 0,1; 1; 10} dan satu varian server adaptif. Di `jG_01` FedProx 0,01 sudah +0,042 atas FedAvg, jadi μ lebih besar masuk akal diuji | kecil (mesin `jG_01`) | Dibaca dengan matriks transfer J, bukan hanya MCC di domain sendiri |
| **H** | **Personalisasi parsial ala Global Layers** untuk klien dengan fitur eksklusif, sebagai pengganti pemetaan fitur | sedang | Harus mengalahkan M4 (0,840) di `jG_01` dan menang pada J |
| **K** | **Ensemble berbobot (stacking sederhana)** dari model lokal, dengan penimbang ringan dilatih di tiap tempat | kecil | Sama dengan Ide D |
| **L** | **Agregasi yang memilih blok bobot** (arah BBSA) | besar | Baca makalah dulu; jangan dibangun sebelum I, H, dan K diuji |

### Urutan yang saya sarankan (menggantikan prioritas Tahap 2 di atas)

1. **J** lebih dulu: tanpa ukuran yang benar, semua ide lain tidak bisa dinilai.
2. **I**: paling murah dan sudah ada alasan dari data kita sendiri.
3. **H** dan **K**: dua cara berbeda menyatukan pengetahuan (personalisasi parsial vs ensemble).
4. **L** hanya bila ada celah yang tersisa.

### Batas klaim
- Dari cuplikan, tidak satu pun karya di atas yang terlihat mengevaluasi NIDS lintas-ekstraktor dengan skema fitur berbeda seperti pasangan far kita. Itu **belum diverifikasi** dan tidak boleh dijadikan klaim kebaruan sebelum tinjauan literatur yang lebih menyeluruh.
- Beberapa metrik di literatur memakai akurasi dengan ambang tetap (70%), yang lemah pada data tak seimbang. Kita tetap memakai MCC.
