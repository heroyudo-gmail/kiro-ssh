# Presentasi Paper 8 untuk Promotor (13 slide)

Sumber angka: [paper8.md](paper8.md). Gambar slide ada di folder [gambar/](gambar/) dan dibuat oleh `gambar/make_gambar_p8.py` dari tabel di `paper8.md`. Rencana penelitian ada di [rencana8.md](rencana8.md).

---

## Slide 1 — Judul
**Worst-Client-Aware and Personalized Federated Learning for Heterogeneous Network Intrusion Detection**

*(Federated Learning Peka Klien Terlemah dan Terpersonalisasi untuk Deteksi Intrusi Jaringan Heterogen)*

- Penyaji: Hero Yudo Martono
- Promotor: Prof. Iwan Syarif dan Dr. Ferry Astika Saputra

> **Catatan penyaji (tidak ditampilkan di slide):**
> - Paper 8 dari rangkaian disertasi; lanjutan langsung dari Paper 7 (tiga klien).
> - Posisi: Paper 7 menunjukkan bahwa skor gabungan menyembunyikan klien lemah. Paper 8 mencoba memperbaikinya dengan dua metode usulan, pada empat klien. Paper 9 melanjutkan ke evolusi waktu.
>
> **Narasi penyaji:**
> "Selamat pagi, Prof. Iwan dan Dr. Ferry. Hari ini saya melaporkan Paper 8, lanjutan dari Paper 7. Di Paper 7 kami menemukan bahwa model FL global merugikan klien yang paling berbeda. Di Paper 8 kami mencoba memperbaikinya, dan menguji kapan federasi benar-benar lebih baik dari pelatihan lokal."

## Slide 2 — Latar Belakang dan Masalah
- Skor gabungan memberi pengaruh lebih besar pada klien dengan data uji banyak, sehingga kegagalan satu klien bisa tertutup.
- Heterogenitas klien punya empat sumber: fitur (ekstraktor berbeda), skala, label (rasio serangan), dan ketahanan.
- Pertanyaan operasional: apakah semua jaringan harus memakai bobot model yang sama?
- Kalau ya, seberapa besar klien terlemah bisa diangkat, dan klien mana yang dikorbankan?

> **Narasi penyaji:**
> 1. "Di Paper 7 kami melihat UNSW tertinggal jauh walaupun skor gabungan tampak baik."
> 2. "Masalahnya bukan hanya beda dataset. Ada empat sumber heterogenitas: fitur, skala, rasio serangan, dan ketahanan terhadap serangan."
> 3. "Pertanyaan praktisnya: kalau organisasi harus memakai satu model bersama, bagaimana melindungi klien yang paling lemah? Dan kalau tiap organisasi boleh punya model sendiri, kapan federasi masih berguna?"

## Slide 3 — Tujuan dan Pertanyaan Penelitian
- Tujuan: mengangkat kinerja klien terlemah dengan dua metode usulan (WCA-FedAvg dan FedPer-Cal), dan menguji kapan federasi lebih baik dari pelatihan lokal.
- **RQ1:** Bagaimana kinerja FedAvg di setiap klien dibandingkan dengan model lokal masing-masing?
- **RQ2:** Strategi global dan personalisasi mana yang menghasilkan MCC klien terlemah tertinggi, dan bagaimana dampaknya terhadap rata-rata antar-klien?
- **RQ3:** Bagaimana hasilnya berubah bila data latih dikurangi, atau bila satu klien tidak punya contoh serangan?
- **RQ4:** Bagaimana kinerja strategi pada data bersih dan saat diserang PGD di ruang fitur?
- **RQ5:** Berapa volume pertukaran parameter dan waktu transport melalui Amazon S3 untuk empat klien?

> **Narasi penyaji:**
> "Ada lima pertanyaan. RQ1 mengulang temuan Paper 7 di empat klien. RQ2 adalah inti paper: metode mana yang paling melindungi klien terlemah. RQ3 menguji kondisi di mana federasi diharapkan menang, yaitu data sedikit. RQ4 menguji ketahanan terhadap serangan, dan RQ5 mengukur biaya komunikasi."

## Slide 4 — Alur Metodologi Penelitian

![Alur metodologi penelitian](gambar/alur_metodologi.png)

- Persiapan data (langkah 1–4) sama untuk semua strategi.
- Satu benchmark utama (13 strategi) dan empat skenario uji: data dikurangi, klien tanpa serangan, PGD, dan transport S3.

*Sumber: `paper8.md` Bagian 3.3 dan 5.1; notebook `p7_00` sampai `p7_04`.*

> **Catatan penyaji (tidak ditampilkan di slide):**
> - Imputasi median klien 2017 dan 2018 dihitung sebelum split latih/uji (warisan persiapan Paper 7); klien 2019 sudah latih-saja. Uji ulang belum dilakukan pada empat klien ini.
> - Tumpang tindih lintas klien (misalnya 2017 dengan 2018) belum diaudit.
>
> **Narasi penyaji:**
> 1. Tunjuk baris atas: "Empat dataset disiapkan dengan langkah yang sama: label biner, batas 30.000 aliran latih, duplikat dibuang, validasi 10%, lalu representasi F76P dengan normalisasi lokal."
> 2. Tunjuk baris bawah: "Lalu 13 strategi dilatih dengan MLP yang sama dan lima seed, dievaluasi dengan empat ukuran MCC, dan diuji di empat skenario tambahan."

## Slide 5 — Desain Eksperimen

![Skema desain eksperimen empat klien](gambar/skema_desain.png)

- Empat klien: tiga CIC (CICFlowMeter, 76 fitur) dan UNSW-NB15 (Argus/Bro, 9 fitur bersama).
- Data latih bersih: 24.096, 24.476, 10.930, dan 15.245 aliran; rasio serangan uji 0,132 sampai 0,588.
- 13 strategi: 3 non-FL (Local-routed, Local-best, Terpusat), 5 FL global (FedAvg, FedProx, SCAFFOLD, FedNova, FedAdam), 3 personalisasi (FedPer, FedAvg+FT, FedAvg+Thresh), dan 2 usulan.
- MLP 77→128→64→1, Adam, 30 ronde, 5 seed.

*Sumber: `paper8.md` Tabel 2 dan Tabel 4.*

> **Catatan penyaji (tidak ditampilkan di slide):**
> - Gambar ini skema logis. Pelatihan dan agregasi disimulasikan dalam satu proses di satu instans SageMaker; S3 hanya dipakai untuk mengukur transport (RQ5).
>
> **Narasi penyaji:**
> 1. Tunjuk empat server: "Dibanding Paper 7 ada klien keempat, CIC-DDoS2019, yang datanya paling sedikit dan rasio serangannya paling tinggi."
> 2. "UNSW tetap satu-satunya klien dengan ekstraktor berbeda dan hanya sembilan fitur bersama."
> 3. "Kami membandingkan 13 strategi dengan arsitektur, praproses, dan anggaran latih yang sama."

## Slide 6 — Metrik dan Dua Metode Usulan

![Empat ukuran MCC dan dua metode usulan](gambar/rumus_dan_usulan.png)

- Metrik fokus: **Worst-Client MCC** (klien terlemah), didampingi Mean MCC dan dua ukuran gabungan.
- **WCA-FedAvg** (satu model global): klien dengan MCC validasi rendah mendapat bobot agregasi lebih besar.
- **FedPer-Cal** (personalisasi): lapisan masukan dicampur 70% lokal + 30% global, lalu ambang keputusan dipilih per klien dari 33 nilai antara 0,1 dan 0,9.
- 5 seed; uji t berpasangan dengan koreksi Holm pada 11 kontras.

*Sumber: `paper8.md` Bagian 3.2 dan 4.3.*

> **Catatan penyaji (tidak ditampilkan di slide):**
> - "Cal" berarti pemilihan ambang, bukan kalibrasi probabilitas.
> - WCA-FedAvg adalah heuristik tanpa jaminan teoretis.
>
> **Narasi penyaji:**
> 1. Tunjuk empat rumus atas: "Kami memakai empat ukuran MCC. Yang paling penting di paper ini adalah Worst-Client MCC: skor klien terlemah."
> 2. Tunjuk rumus WCA-FedAvg: "Usulan pertama mengubah bobot agregasi. Klien yang kinerjanya masih rendah di data validasi diberi suara lebih besar, dikalikan akar jumlah datanya."
> 3. Tunjuk rumus FedPer-Cal: "Usulan kedua untuk kondisi tiap klien boleh punya model sendiri. Lapisan pertama dicampur lokal dan global, lalu tiap klien memilih ambang keputusannya sendiri."

## Slide 7 — Hasil RQ1: FedAvg vs Model Lokal

![RQ1 per klien](gambar/hasil_rq1_per_klien.png)

**Kesimpulan di slide:** FedAvg di bawah model lokal di keempat klien; penurunan terbesar di CIC-DDoS2019 (−0,17), skor terendah di UNSW (0,43).

*Sumber: `paper8.md` Tabel 5; notebook `p7_01` (F76P, 5 seed).*

> **Narasi penyaji:**
> 1. Tunjuk batang oranye: "Satu model lokal yang dipaksa ke semua klien gagal total, rata-rata hanya 0,24."
> 2. Tunjuk pasangan biru: "FedAvg jauh lebih baik, tetapi tetap di bawah model lokal di keempat klien."
> 3. Tunjuk label merah: "Penurunan terbesar justru di CIC-DDoS2019, 0,17. Tetapi skor paling rendah di UNSW, 0,43. Jadi klien yang paling dirugikan belum tentu klien yang skornya paling rendah."

## Slide 8 — Hasil RQ2: Klien Terlemah vs Rata-rata

![RQ2 Mean vs Worst-Client](gambar/hasil_rq2_mean_worst.png)

| Strategi | Mean MCC | Worst-Client MCC | Catatan |
|---|---|---|---|
| FedAvg | 0,7343 | 0,4311 | baseline |
| FedNova | 0,7415 | 0,4523 | FL global terbaik sebelumnya |
| **WCA-FedAvg (usulan 1)** | 0,7442 | **0,4899** | +0,0589 atas FedAvg (p Holm 0,031); atas FedNova p Holm 0,050 |
| FedPer | 0,8016 | 0,4855 | Mean MCC tertinggi di FL |
| **FedPer-Cal (usulan 2)** | 0,7848 | **0,5017** | Worst-Client tertinggi di FL; atas FedPer tidak signifikan (p 0,29) |
| Local-routed | 0,8308 | 0,5524 | acuan non-FL |
| Terpusat | 0,8265 | 0,5631 | acuan non-FL |

**Kesimpulan di slide:** Kedua usulan mengangkat klien terlemah di kelompoknya masing-masing, tetapi pada data penuh model lokal dan terpusat masih di atas semua metode FL.

*Sumber: `paper8.md` Tabel 6, 7, dan 12; notebook `p7_01`.*

> **Catatan penyaji (tidak ditampilkan di slide):**
> - SCAFFOLD (Mean 0,29) dan Local-best (Mean 0,24) di luar skala grafik. Hasil SCAFFOLD eksploratif: kemungkinan karena dipasangkan dengan Adam, bukan SGD.
> - WCA-FedAvg menurunkan CIC-IDS2017 (−0,039) dan CSE-CIC-IDS2018 (−0,011) untuk menaikkan UNSW (+0,059) dan CIC-DDoS2019 (+0,031).
> - Sumber kenaikan WCA-FedAvg (bobot MCC atau akar ukuran data) belum diablasi.
>
> **Narasi penyaji:**
> 1. "Sumbu datar adalah rata-rata empat klien, sumbu tegak adalah klien terlemah. Makin ke kanan atas makin baik."
> 2. Tunjuk titik biru: "Metode FL global berkumpul di kiri bawah, Worst-Client sekitar 0,43 sampai 0,45."
> 3. Tunjuk bintang WCA-FedAvg: "Usulan pertama naik ke 0,49, signifikan dibanding FedAvg, tetapi belum signifikan dibanding FedNova."
> 4. Tunjuk bintang FedPer-Cal: "Usulan kedua punya klien terlemah tertinggi di antara metode FL, 0,50, tetapi selisihnya dengan FedPer belum signifikan."
> 5. Tunjuk titik abu-abu: "Dengan data penuh, model lokal dan terpusat masih di atas semuanya. Jadi manfaat usulan ini perlu dilihat pada kondisi data sedikit, di slide berikutnya."

## Slide 9 — Hasil RQ3: Kapan Federasi Mengungguli Pelatihan Lokal?

![RQ3 data latih dikurangi](gambar/hasil_rq3_data_langka.png)

| Klien target tanpa serangan pada data latih | Recall tertinggi | Strategi |
|---|---|---|
| CIC-IDS2017, CSE-CIC-IDS2018, CIC-DDoS2019, UNSW-NB15 | 0,0482 | FedPer-Cal (CIC-DDoS2019) |

**Kesimpulan di slide:** Saat data latih tinggal 1% atau 20%, FedPer-Cal jauh lebih baik dari model lokal pada klien terlemah (0,51 vs 0,22 dan 0,64 vs 0,40). Tetapi bila satu klien tidak punya contoh serangan, tidak ada strategi yang berhasil.

*Sumber: `paper8.md` Tabel 8 dan 9, Tabel 12 untuk uji Holm; notebook `p7_02`. Titik 100% dari Tabel 6.*

> **Catatan penyaji (tidak ditampilkan di slide):**
> - Perbandingan ini mencampur tiga faktor: personalisasi lapisan masukan, pemilihan ambang dari label validasi (Local-routed memakai ambang tetap 0,5), dan pembelajaran bersama. Pembanding setara (Local-routed dengan pemilihan ambang) belum dijalankan.
> - Validasi tetap penuh: pada 1%, CIC-IDS2017 memakai sekitar 241 aliran latih tetapi 2.677 aliran validasi berlabel.
> - Pada 5%, Mean MCC FedPer-Cal lebih rendah dari Local-routed (0,6376 vs 0,6949); polanya tidak monoton.
>
> **Narasi penyaji:**
> 1. "Ini skenario yang kami harapkan menunjukkan nilai federasi: data latih tiap klien dikurangi menjadi 1%, 5%, dan 20%."
> 2. Tunjuk garis merah: "FedPer-Cal menjaga klien terlemah tetap tinggi. Pada 1%, 0,51 dibanding 0,22 untuk model lokal, dan pada 20%, 0,64 dibanding 0,40. Keduanya signifikan setelah Holm."
> 3. Catatan jujur: "Tetapi sebagian keunggulan ini bisa datang dari pemilihan ambang, karena model lokal memakai ambang tetap. Pembanding yang adil belum kami jalankan."
> 4. Tunjuk tabel: "Pada skenario klien tanpa contoh serangan, semua strategi gagal. Recall tertinggi hanya 0,05. Federasi tidak bisa menggantikan label serangan lokal."

## Slide 10 — Hasil RQ4: Ketahanan terhadap Serangan PGD

![RQ4 adversarial](gambar/hasil_rq4_adversarial.png)

**Kesimpulan di slide:** Hanya FedPer-Cal + Adv yang menjaga klien terlemah tetap positif di bawah PGD (+0,20), dengan Clean Mean MCC tertinggi (0,78).

*Sumber: `paper8.md` Tabel 10 dan Tabel 12; notebook `p7_03` (PGD white-box, ε = 0,25, 5 langkah).*

> **Catatan penyaji (tidak ditampilkan di slide):**
> - Serangan dilakukan di ruang fitur terstandardisasi, bukan pada paket jaringan nyata.
> - Pada UNSW saja, FedAvg + Uniform Adv + Thresh punya recall lebih tinggi (0,33 vs 0,30), tetapi klien terlemahnya negatif.
>
> **Narasi penyaji:**
> 1. Tunjuk kelompok pertama: "Tanpa pertahanan, PGD menghancurkan FedAvg: MCC rata-rata turun ke −0,04."
> 2. "Adversarial training seragam menaikkan ketahanan rata-rata, tetapi klien terlemah tetap negatif, batang merah di bawah nol."
> 3. Tunjuk kelompok terakhir: "Hanya FedPer-Cal dengan adversarial training yang klien terlemahnya positif, 0,20, dan skor bersihnya juga tertinggi, 0,78. Selisihnya signifikan dibanding adversarial training seragam."

## Slide 11 — Hasil RQ5: Biaya Komunikasi melalui Amazon S3

![RQ5 transport S3](gambar/hasil_rq5_transport.png)

**Kesimpulan di slide:** Kedua usulan tidak menambah volume komunikasi dibanding FedAvg (534,65 KiB per ronde untuk empat klien, sekitar 0,23 detik transport S3); FedPer paling hemat (245,99 KiB) karena hanya mengirim lapisan atas.

*Sumber: `paper8.md` Tabel 11; notebook `p7_04` (S3 ap-southeast-1, 5 ronde).*

> **Catatan penyaji (tidak ditampilkan di slide):**
> - Ini benchmark transport S3 saja, bukan waktu ronde FL terdistribusi: pelatihan, agregasi, dan latensi antar-lokasi tidak termasuk.
> - WCA-FedAvg memakai arsip yang sama dengan FedAvg; pesan skor validasi belum dihitung.
>
> **Narasi penyaji:**
> 1. Panel (a): "Volume per ronde untuk empat klien sekitar 535 KiB. Kedua usulan sama dengan FedAvg. FedPer paling kecil karena lapisan pertamanya tidak dikirim."
> 2. Panel (b): "Waktu transport melalui S3 sekitar 0,23 detik per ronde untuk semua strategi. Jadi biaya komunikasi bukan penghalang."

## Slide 12 — Kesimpulan: Apakah Tujuan Tercapai?

| RQ | Jawaban singkat | Status |
|---|---|---|
| RQ1: FedAvg vs lokal | FedAvg di bawah model lokal di keempat klien | Tercapai |
| RQ2: klien terlemah | WCA-FedAvg terbaik di FL global (signifikan atas FedAvg, belum atas FedNova); FedPer-Cal tertinggi di FL (belum signifikan atas FedPer); model lokal dan terpusat masih di atas semua FL pada data penuh | Sebagian |
| RQ3: kapan FL menang | FedPer-Cal unggul pada data 1% dan 20%, tetapi tercampur efek pemilihan ambang; klien tanpa serangan tidak tertolong | Sebagian |
| RQ4: ketahanan PGD | Hanya FedPer-Cal + Adv yang klien terlemahnya positif (ruang fitur) | Tercapai |
| RQ5: biaya S3 | Sekitar 535 KiB dan 0,23 detik per ronde; usulan tidak menambah volume | Tercapai |
| **Tujuan besar** | Klien terlemah terangkat dan ada kondisi di mana FL unggul; sumber keunggulan belum diablasi | **Sebagian** |

**Keterbatasan utama:** ablasi kedua usulan belum ada; pembanding peka-keadilan (q-FedAvg) dan personalisasi (Ditto, FedRep) belum dijalankan; Local-routed dengan pemilihan ambang belum dibandingkan; SCAFFOLD dipasangkan dengan Adam; imputasi 2017/2018 belum latih-saja; hanya F76P dan lima seed.

*Sumber: `paper8.md` Bagian 6.1–6.3 dan Tabel 12 (8 dari 11 kontras signifikan setelah Holm).*

> **Narasi penyaji:**
> 1. "Tiga RQ terjawab penuh dan dua sebagian."
> 2. "Kedua usulan memang mengangkat klien terlemah. Tetapi kami belum bisa memastikan dari komponen mana kenaikannya berasal, dan belum membandingkannya dengan metode keadilan dan personalisasi terbaru."
> 3. "Temuan paling praktis: kalau data latih sedikit dan validasi berlabel tersedia, FedPer-Cal paling melindungi klien terlemah. Kalau satu klien tidak punya contoh serangan sama sekali, belum ada strategi yang memadai."

## Slide 13 — Rencana Lanjutan dan Keputusan yang Dibutuhkan

| Keputusan | Pilihan | Usulan saya | Alasan |
|---|---|---|---|
| Ablasi usulan | WCA: bobot MCC saja vs akar ukuran data saja; FedPer-Cal: pencampuran saja vs pemilihan ambang saja | Dikerjakan lebih dulu | Tanpa ini kebaruan kedua metode belum bisa diklaim |
| Pembanding adil | Local-routed + pemilihan ambang, dengan anggaran label yang disamakan | Dikerjakan | Memisahkan efek ambang dari efek personalisasi pada RQ3 |
| Baseline tambahan | q-FedAvg, Ditto atau FedRep | Mohon arahan | Diminta reviewer untuk metode peka-keadilan dan personalisasi |
| Perbaikan protokol | Imputasi latih-saja 2017/2018, audit lintas klien, SCAFFOLD dengan SGD, 10 seed | Dikerjakan bertahap | Menutup ancaman validitas yang sudah ditulis di naskah |
| Jurnal target | JOIV (Q2, maks. 12 halaman) sesuai `rencana8.md` | Mohon konfirmasi | Hasil cukup banyak; perlu dipadatkan |

*Setiap eksperimen tambahan dirancang selesai ≤ 30 menit per sesi di SageMaker.*

> **Narasi penyaji:**
> 1. "Ada lima hal yang perlu keputusan Bapak."
> 2. "Prioritas pertama adalah ablasi kedua usulan dan pembanding Local-routed dengan pemilihan ambang, karena tanpa itu kebaruan belum terbukti."
> 3. "Untuk baseline q-FedAvg, Ditto, dan FedRep, saya mohon arahan apakah semuanya perlu, atau cukup satu dari tiap keluarga."
> 4. "Perbaikan protokol akan saya kerjakan bertahap, masing-masing tidak lebih dari 30 menit per eksperimen."
> 5. Penutup: "Demikian laporan saya. Mohon arahan dan masukan Bapak."
