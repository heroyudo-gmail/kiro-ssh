# Presentasi Paper 7 untuk Promotor (13 slide, termasuk satu slide alternatif)

Sumber angka: [paper7.md](paper7.md). Rencana pengembangan dipindahkan ke [documentation_federated.md](documentation_federated.md), Bagian S. Gambar slide ada di folder [gambar/](gambar/).

---

## Slide 1 — Judul
**Cross-Dataset Federated Learning untuk Deteksi Intrusi Jaringan: Evaluasi Model Global dan Lokal pada Klien Heterogen**

- Penyaji: Hero Yudo Martono
- Promotor: Prof. Iwan Syarif dan Dr. Ferry Astika Saputra

> **Catatan penyaji (tidak ditampilkan di slide):**
> - Paper 7 dari rangkaian disertasi.
> - Posisi: Paper 7 menguji heterogenitas antar-klien (ruang). Paper 8 melanjutkan ke keadilan empat klien, dan Paper 9 ke evolusi waktu.
>
> **Narasi penyaji:**
> "Selamat pagi, Prof. Iwan dan Dr. Ferry. Hari ini saya melaporkan Paper 7: evaluasi federated learning untuk deteksi intrusi pada tiga jaringan yang berbeda. Pertanyaan besarnya sederhana: kapan FL benar-benar membantu, dan kapan model lokal sudah cukup."

## Slide 2 — Latar Belakang dan Masalah
- Organisasi tidak mau membagikan trafik mentah; FL menjadi jalan keluar.
- Hasil FL-NIDS sulit dibandingkan: dataset, normalisasi, dan metrik berbeda.
- Skor gabungan bisa menutupi klien yang gagal.
- Jarang ada pembanding model lokal per klien, padahal ini alternatif paling sederhana.

> **Narasi penyaji:**
> 1. "Organisasi tidak boleh atau tidak mau berbagi trafik mentah, jadi FL menjadi pilihan."
> 2. "Masalahnya, hasil FL-NIDS di literatur sulit dibandingkan karena dataset, normalisasi, dan metriknya berbeda-beda."
> 3. "Selain itu, kebanyakan studi melaporkan satu skor gabungan. Skor itu bisa tinggi walaupun ada satu klien yang gagal."
> 4. "Dan jarang ada yang membandingkan dengan pilihan paling sederhana: tiap organisasi memakai model lokalnya sendiri."

## Slide 3 — Tujuan dan Pertanyaan Penelitian
- Tujuan: menguji secara adil kapan FL bermanfaat untuk NIDS lintas-dataset dan kapan model lokal lebih tepat.
- **RQ1:** Bagaimana performa FL dibandingkan dengan model lokal pada data uji gabungan ketiga klien?
- **RQ2:** Di antara model global FL (FedAvg, FedProx), mana yang terbaik, seberapa jauh jaraknya dari pelatihan terpusat, dan apa tambahan dari personalisasi (FedPer)?
- **RQ3:** Bagaimana perbedaan ruang fitur dan normalisasi per klien memengaruhi model global?
- **RQ4:** Apakah skor gabungan yang tinggi menyembunyikan klien yang lemah?

> **Narasi penyaji:**
> "Dari masalah tadi, tujuan kami menguji secara adil kapan FL bermanfaat. Kami pecah menjadi empat pertanyaan. RQ1 membandingkan FL dengan model lokal. RQ2 membandingkan model FL satu sama lain dan dengan pelatihan terpusat. RQ3 melihat pengaruh perbedaan fitur dan normalisasi. RQ4 memeriksa apakah skor gabungan menyembunyikan klien yang lemah. Keempatnya akan saya jawab satu per satu di bagian hasil."

## Slide 4 — Alur Metodologi Penelitian (versi A)
- Delapan langkah: data mentah, praproses, pembersihan data, representasi fitur, pelatihan, evaluasi, uji ketahanan, dan jawaban RQ.
- Persiapan data (langkah 1–4) sama untuk semua metode, sehingga perbandingan adil.

![Alur metodologi penelitian, versi A](gambar/alur_metodologi_A.png)

> **Catatan penyaji (tidak ditampilkan di slide):**
> - Imputasi median dihitung sebelum split pada klien CIC; uji ulang dengan imputasi latih-saja (langkah 7) tidak mengubah kesimpulan.
>
> **Narasi penyaji:**
> 1. Tunjuk baris atas: "Empat langkah pertama menyiapkan data, dan langkahnya sama untuk semua metode supaya perbandingannya adil."
> 2. "Yang penting di sini: duplikat dibuang, data uji tidak boleh sama dengan data latih, dan normalisasi memakai statistik latih tiap klien sendiri."
> 3. Tunjuk baris bawah: "Lalu enam metode dilatih, dievaluasi dengan MCC, diuji ketahanannya, dan hasilnya dipakai menjawab keempat RQ."

## Slide 5 — Alur Metodologi Penelitian (versi B, alternatif untuk dipilih)
- Studi pendahuluan (langkah 0): eksperimen dua klien dan *probe* satu seed yang memilih log bertanda dan Adam; setelan lalu dibekukan.
- Delapan langkah studi tiga klien, dengan langkah 7 menjadi Analisis Tambahan yang juga memuat uji normalisasi bersama vs lokal (RQ3).

![Alur metodologi penelitian, versi B](gambar/alur_metodologi_B.png)

> **Catatan penyaji (tidak ditampilkan di slide):**
> - Pilih salah satu dari Slide 4 atau Slide 5. Versi B lebih lengkap: menjawab pertanyaan "dari mana setelan praproses dan optimizer berasal" dan memasukkan analisis normalisasi.
> - *Probe* dijalankan pada partisi uji yang sama sebelum pembersihan, sehingga pemilihan praproses dan optimizer tidak sepenuhnya bebas dari data uji (tercantum di keterbatasan naskah).
> - Langkah 6 dan 7 dijalankan sebagai notebook terpisah setelah studi utama (`jI_02`, `jI_03`, `jI_04`, `jJ_*`).
>
> **Narasi penyaji (bila versi B dipilih):**
> 1. Tunjuk pita kuning: "Sebelum studi tiga klien, kami menjalankan studi pendahuluan dua klien. Dari situ kami memilih praproses log bertanda dan optimizer Adam, lalu setelan itu dibekukan."
> 2. "Setelah itu alurnya sama dengan versi A, dengan tambahan analisis normalisasi bersama lawan lokal di langkah 7."

## Slide 6 — Desain Eksperimen
- Tiga klien: CIC-IDS2017, CSE-CIC-IDS2018 (CICFlowMeter, 76 fitur), UNSW-NB15 (Argus/Bro, hanya 9 fitur bersama).
- Data bersih latih: 78.189, 78.357, dan 38.992 aliran; UNSW hanya 15,5% data uji gabungan.
- Tiga trek fitur: F9 (9 fitur bersama), F76P (76 fitur, nol untuk UNSW, plus indikator CIC/UNSW), F76 (tanpa indikator).
- Enam metode: Local-only, Local-routed, FedAvg, FedProx, FedPer, Terpusat.
- MLP sama untuk semua, anggaran latih setara (30 lintasan data per klien).

![Skema desain eksperimen](gambar/skema_desain.png)

> **Catatan penyaji (tidak ditampilkan di slide):**
> - Gambar ini skema logis. Pada eksperimen, ketiga klien dan server agregasi disimulasikan dalam satu instans SageMaker; yang dipertukarkan hanya bobot model.
>
> **Narasi penyaji:**
> 1. Tunjuk tiga server bawah: "Ada tiga klien. Dua klien CIC memakai ekstraktor yang sama dengan 76 fitur. Klien UNSW memakai ekstraktor lain dan hanya berbagi sembilan fitur."
> 2. "UNSW juga paling kecil: datanya sekitar setengah klien CIC, dan rasio serangannya paling tinggi."
> 3. Tunjuk panah: "Tiap klien melatih model di datanya sendiri dan hanya mengirim bobot ke server agregasi. Data mentah tidak pernah keluar."
> 4. Tunjuk pita bawah: "Kami menguji tiga cara menyusun fitur, dan membandingkan FL dengan model lokal dan pelatihan terpusat."

## Slide 7 — Metrik dan Protokol Evaluasi

![Rumus MCC](gambar/rumus_mcc.png)

**Rumus (teks, untuk disalin bila perlu):**

$$\mathrm{MCC}=\frac{TP\cdot TN-FP\cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}}$$

$$\mathrm{MCC}_{\mathrm{gab}}=\mathrm{MCC}\Big(\sum_{k=1}^{3} C_k\Big)$$

$$\mathrm{MCC}_{\mathrm{seimbang}}=\mathrm{MCC}\Big(\sum_{k=1}^{3}\frac{n_{\min}}{n_k}\,C_k\Big)$$

$$\mathrm{MCC}_{\min}=\min_k \mathrm{MCC}(C_k)$$

dengan $C_k=(TP_k,FP_k,TN_k,FN_k)$ confusion matrix klien $k$ pada ambang 0,5 dan $n_k$ jumlah aliran uji klien $k$.

- MCC bernilai −1 sampai +1 dan tetap adil saat data serangan dan normal tidak seimbang.
- MCC gabungan adalah metrik utama; MCC seimbang dan minimum menunjukkan nasib klien kecil dan klien terlemah.
- Ambang 0,5 untuk semua metode; 5 seed; selisih berpasangan dengan CI 95%.
- 54 kontras: 24 primer (Holm), 9 sekunder (Holm per trek), 21 eksploratif.

> **Catatan penyaji (tidak ditampilkan di slide):**
> - MCC gabungan bukan rata-rata MCC per klien. Contoh di naskah: dua klien dengan MCC 0,889 dan 0,333 memberi rata-rata 0,611, MCC gabungan 0,751, dan MCC seimbang 0,473.
>
> **Narasi penyaji:**
> 1. Tunjuk rumus pertama: "Kami memakai MCC karena data serangan dan normal tidak seimbang. Akurasi bisa tinggi hanya dengan menebak kelas mayoritas, MCC tidak."
> 2. Tunjuk rumus kedua: "Metrik utama adalah MCC gabungan: confusion matrix ketiga klien dijumlahkan dulu, baru MCC dihitung."
> 3. Tunjuk rumus ketiga dan keempat: "Karena skor gabungan didominasi klien besar, kami juga melaporkan MCC seimbang dan MCC klien terlemah."
> 4. "Semua metode memakai ambang 0,5, dijalankan dengan lima seed, dan dibandingkan berpasangan dengan koreksi Holm."

## Slide 8 — Hasil 1: FL vs Model Lokal vs Terpusat (RQ1, RQ2)

**Tabel MCC gabungan, data bersih (rata-rata 5 seed ± setengah lebar CI 95%):**

| Metode | F9 | F76P | F76 |
|---|---|---|---|
| Local-best (satu model lokal untuk semua klien) | 0,517 ± 0,022 | 0,356 ± 0,025 | 0,331 ± 0,053 |
| FedAvg | 0,628 ± 0,023 | 0,744 ± 0,017 | 0,762 ± 0,015 |
| FedProx | 0,639 ± 0,010 | 0,778 ± 0,034 | 0,780 ± 0,015 |
| FedPer (butuh identitas klien) | 0,820 ± 0,015 | 0,819 ± 0,013 | 0,818 ± 0,016 |
| Local-routed (model per klien) | 0,832 ± 0,005 | 0,856 ± 0,006 | 0,857 ± 0,003 |
| Terpusat (acuan, melanggar privasi) | 0,825 ± 0,015 | 0,850 ± 0,013 | 0,851 ± 0,014 |

![MCC gabungan per metode dan trek fitur](gambar/hasil_mcc_gabungan.png)

- Satu model lokal untuk semua klien gagal (MCC gabungan maksimal 0,517).
- FedAvg/FedProx jauh lebih baik, hingga 0,78 pada F76P/F76.
- Local-routed sebanding dengan Terpusat dan di atas FL global.
- FedProx hanya sedikit di atas FedAvg; FedPer mendekati Terpusat tetapi butuh identitas klien.

> **Catatan penyaji (tidak ditampilkan di slide):**
> - Pilih tabel atau grafik untuk slide; keduanya berisi angka yang sama. Grafik lebih mudah dibaca dari jauh.
> - "Sebanding" artinya tidak ada selisih yang terdeteksi (Local-routed − Terpusat, Holm p 0,56–0,62), bukan setara yang terbukti.
> - FedProx − FedAvg hanya signifikan pada F76 setelah Holm.
>
> **Narasi penyaji:**
> 1. Tunjuk area kiri: "Kalau satu organisasi memakai model lokalnya untuk semua jaringan, hasilnya buruk: paling tinggi 0,52."
> 2. Tunjuk area tengah: "FL jauh lebih baik, FedAvg dan FedProx sampai 0,78. Jadi untuk RQ1, FL unggul atas satu model lokal."
> 3. Tunjuk area kanan: "Tetapi kalau tiap klien memakai model lokalnya sendiri, hasilnya 0,83 sampai 0,86, sebanding dengan pelatihan terpusat dan di atas FL global."
> 4. "Untuk RQ2: FedProx hanya sedikit di atas FedAvg, keduanya masih di bawah terpusat. FedPer mendekati terpusat, tetapi ia butuh tahu identitas klien saat dipakai."
> 5. Kalimat transisi: "Skor 0,74 untuk FedAvg terlihat lumayan. Slide berikutnya menunjukkan apa yang tersembunyi di balik angka itu."

## Slide 9 — Hasil 2: Klien Lemah Tersembunyi di Skor Gabungan (RQ4)

![MCC per klien, trek F76P](gambar/hasil_per_klien.png)

![Skor gabungan tinggi, klien UNSW tertinggal](gambar/hasil_klien_lemah.png)

**Kesimpulan di slide:** Skor gabungan tampak baik, tetapi klien UNSW tertinggal 0,20 sampai 0,38 poin MCC; MCC per klien wajib dilaporkan.

*Sumber: `paper7.md` Tabel 8a dan 8b (MCC per klien); data `threenode_summary.csv` dari notebook `jI_01` (5 seed, data bersih).*

> **Narasi penyaji:**
> 1. Panel (a): "Di dua klien CIC semua metode tinggi dan hampir sama. Di UNSW, yang diberi warna, FL global jatuh: FedAvg 0,46, padahal model lokal UNSW sendiri 0,66."
> 2. Panel (b): "Titik biru adalah skor gabungan, titik oranye skor UNSW. Panjang garis adalah seberapa jauh UNSW tertinggal dari skor yang dilaporkan."
> 3. "Pada FedAvg dengan sembilan fitur, skor gabungan 0,63 tetapi UNSW hanya 0,26. Garis paling pendek ada di Local-routed dan Terpusat."
> 4. "Ini terjadi karena 84,5% data uji berasal dari klien CIC, jadi kegagalan UNSW tertutup oleh keberhasilan CIC."
> 5. "Karena itu kami selalu melaporkan MCC per klien dan MCC minimum, bukan skor gabungan saja."
>
> **Bila ditanya penyebab UNSW lemah:** kesalahannya berat sebelah. Pada F76P, FedAvg melewatkan 58,7% serangan UNSW, walaupun AUC-nya 0,915. Jadi sebagian masalahnya ada di ambang keputusan 0,5 yang sama untuk semua klien. Faktor lain yang konsisten dengan data: ekstraktor berbeda (hanya 9 fitur bersama), dua fitur proksi, *prior shift* pada split resmi UNSW, dan bobot agregasi UNSW yang kecil (sekitar 20%). Faktor-faktor itu tidak kami pisahkan satu per satu.

## Slide 10 — Hasil 3: Fitur dan Normalisasi (RQ3)

![Efek representasi fitur dan normalisasi](gambar/hasil_fitur_normalisasi.png)

**Kesimpulan di slide:** Zero-padding membantu FL global, tetapi tidak bisa dipisahkan dari pengenalan klien; statistik normalisasi saat uji harus sama dengan saat latih.

*Sumber: `paper7.md` Tabel 9 (trek fitur) dan Tabel 14 (normalisasi); data `threenode_contrasts.csv` (`jI_01`) dan `norm_contrasts.csv` (`jI_02`).*

> **Narasi penyaji:**
> 1. Tunjuk tiga batang biru teratas: "Menambah 67 fitur CIC dengan nol untuk UNSW menaikkan FedAvg 0,12 dan FedProx 0,14. FedPer tidak berubah."
> 2. "Tetapi pola nol itu juga memberi tahu model bahwa data berasal dari UNSW. Menghapus indikator klien (batang biru muda) tidak mengubah apa-apa, karena pola nolnya tetap ada. Jadi kami tidak bisa mengatakan kenaikan itu karena fiturnya lebih kaya."
> 3. Tunjuk batang hijau: "Statistik normalisasi bersama tidak lebih baik dari statistik lokal."
> 4. Tunjuk batang merah: "Yang paling penting dari sisi praktik: kalau statistik saat uji berbeda dengan saat latih, MCC jatuh 0,35 pada F9 dan 0,18 pada F76P. Jadi yang dipasang adalah normalisasi lokal plus model global, bukan model global saja."

## Slide 11 — Hasil 4: Seberapa Kuat Hasilnya?

![Uji ketahanan dan zero-shot](gambar/hasil_ketahanan_zeroshot.png)

**Kesimpulan di slide:** Peringkat metode tidak berubah di semua pemeriksaan; tetapi tidak ada model yang bisa dipakai langsung di jaringan baru.

*Sumber: `paper7.md` Bagian 5.3 (duplikat, `jI_03`/`jI_04`), 5.4 (imputasi `jJ_01`; proksi dan satuan `jJ_02`), dan 5.5 dengan tabel zero-shot (`run_unseen_2019.py`). Angka panel (a) adalah perubahan terbesar yang dilaporkan di naskah, bukan dihitung ulang dari CSV, karena CSV `jJ_*` dan zero-shot tidak tersimpan di repositori lokal.*

> **Narasi penyaji:**
> 1. Panel (a): "Kami mengulang dengan empat perubahan: imputasi latih-saja, tanpa fitur proksi, tanpa aliran uji yang sama dengan latih klien lain, dan satuan durasi dikonversi ke detik."
> 2. "Garis merah adalah batas 0,02 yang kami tetapkan sebelum melihat hasil. Imputasi dan duplikat ada di bawah batas. Fitur proksi tepat di batas (0,0204), dan selang kepercayaannya memuat nol."
> 3. "Konversi satuan pada sembilan fitur menurunkan MCC 0,04 sampai 0,07. Itu di atas batas, tetapi urutan metode tetap sama dan UNSW tetap tertinggal. Jadi kesimpulan kami tidak berubah."
> 4. Panel (b): "Terakhir, kami pakai model ke jaringan keempat yang tidak pernah dilihat, CIC-DDoS2019. Semua MCC di bawah nol, termasuk Terpusat. Ini batas penting dari studi ini."
>
> **Bila ditanya mengapa zero-shot gagal padahal AUC 0,65–0,68:** peringkat skornya masih memuat sedikit sinyal, tetapi normalisasi dengan statistik trafik target yang didominasi serangan membuat recall jatuh ke 0,01–0,02 pada ambang 0,5. Jaringan baru butuh kalibrasi ambang atau sedikit data berlabel.

## Slide 12 — Kesimpulan: Apakah Tujuan Tercapai?

**Penyajian:** satu tabel status. Tabel lebih tepat daripada grafik di sini, karena isinya jawaban dan status, bukan angka yang dibandingkan.

| RQ | Jawaban singkat | Status |
|---|---|---|
| RQ1: FL vs model lokal | FL jauh di atas satu model lokal (0,78 lawan 0,52), tetapi di bawah Local-routed (0,83–0,86) | Tercapai |
| RQ2: model global FL vs terpusat | FedProx hanya sedikit di atas FedAvg; keduanya di bawah terpusat; FedPer mendekati terpusat tetapi butuh identitas klien | Tercapai |
| RQ3: fitur dan normalisasi | Zero-padding membantu, tetapi penyebabnya tidak terpisah dari pengenalan klien; salah statistik normalisasi merusak (−0,354) | Sebagian |
| RQ4: klien lemah tersembunyi | Ya: UNSW 0,26–0,51 di bawah FL global, padahal model lokalnya 0,66 | Tercapai |
| **Tujuan besar** | Batas FL terlihat jelas; kondisi di mana FL menang (label sedikit) belum diuji, dan zero-shot ke jaringan baru gagal | **Sebagian** |

**Keterbatasan utama:** tiga klien, satu dataset per klien, satu MLP kecil, lima seed, ambang tunggal 0,5, dan split UNSW dengan *prior shift*.

> **Narasi penyaji:**
> 1. "Sebagai ringkasan, tiga dari empat RQ terjawab penuh dan satu terjawab sebagian."
> 2. Tunjuk baris RQ1 dan RQ2: "FL lebih baik dari satu model lokal, tetapi model lokal per klien sudah sebanding dengan terpusat."
> 3. Tunjuk RQ4: "Temuan terkuat kami: skor gabungan bisa menyembunyikan klien yang gagal, jadi per-klien wajib dilaporkan."
> 4. Tunjuk RQ3: "RQ3 hanya sebagian, karena kenaikan dari zero-padding tidak bisa kami pisahkan dari efek pengenalan klien."
> 5. Tunjuk baris tujuan besar, dengan jujur: "Untuk tujuan besarnya, kami berhasil menunjukkan kapan FL tidak membantu. Tetapi kondisi di mana FL diharapkan menang, yaitu klien dengan label sedikit, belum kami uji."
> 6. Sebut keterbatasan singkat, lalu transisi: "Ini yang ingin saya diskusikan di slide terakhir."

## Slide 13 — Rencana Lanjutan dan Keputusan yang Dibutuhkan

**Penyajian:** tabel keputusan, berisi pilihan dan usulan penyaji, supaya diskusi langsung menghasilkan arahan.

| Keputusan | Pilihan | Usulan saya | Alasan |
|---|---|---|---|
| Jurnal target | JOIV (Q2) atau JOIN (Q3, maks. 10 halaman) | Mohon arahan | JOIV butuh visual dan cakupan lebih luas; JOIN butuh naskah dipadatkan |
| Batas dengan Paper 8 | Perluas Paper 7 ke 4 klien, SCAFFOLD, FedNova, ambang per klien; atau cukup dirujuk ke Paper 8 | Dirujuk ke Paper 8 | Hal itu sudah dikerjakan di Paper 8; mengulanginya berisiko dianggap *salami slicing* |
| Eksperimen tambahan (≤ 30 menit) | Ambang per klien dari data validasi; atau skenario label sedikit | Ambang per klien | Paling murah dan langsung menjawab kelemahan UNSW (AUC 0,915 tetapi FNR 0,587) |

> **Narasi penyaji:**
> 1. "Ada tiga hal yang perlu keputusan Bapak."
> 2. "Pertama, jurnal target. JOIV Q2 lebih tinggi tetapi butuh cakupan dan visual lebih luas; JOIN Q3 membatasi 10 halaman."
> 3. "Kedua, batas dengan Paper 8. Perluasan ke empat klien dan metode tambahan sudah ada di Paper 8, jadi usul saya Paper 7 cukup merujuknya agar tidak tumpang tindih."
> 4. "Ketiga, satu eksperimen kecil yang masih layak. Usul saya kalibrasi ambang per klien, karena masalah UNSW sebagian besar ada di ambang keputusan, dan percobaannya cukup sekitar 30 menit."
> 5. Penutup: "Demikian laporan saya. Mohon arahan dan masukan Bapak."

---

## Lampiran: versi pertama Slide 9 dan 10 (untuk dibandingkan)

Versi ini memakai grafik `hasil_per_klien.png` dan satu slide gabungan untuk RQ3 dan uji ketahanan. Hapus bagian ini setelah versi final dipilih.

### Alternatif Slide 9 (versi pertama) — Hasil 2: Klien Lemah Tersembunyi di Skor Gabungan (RQ4)

**Penyajian:** grafik batang per klien sebagai visual utama, ditambah tabel kecil yang membandingkan skor gabungan dengan skor UNSW.

![MCC per klien, trek F76P](gambar/hasil_per_klien.png)

| Metode | MCC gabungan | MCC UNSW | Selisih |
|---|---|---|---|
| FedAvg (F9) | 0,628 | 0,256 | −0,372 |
| FedAvg (F76P) | 0,744 | 0,456 | −0,288 |
| FedProx (F76P) | 0,778 | 0,508 | −0,270 |
| Local-routed (F76P) | 0,856 | 0,659 | −0,197 |

- Klien CIC tetap tinggi di semua metode (0,94–0,98 dan 0,78–0,86).
- UNSW jatuh di bawah FL global (0,26–0,51), padahal model lokalnya 0,66.
- Skor gabungan tetap tampak baik karena klien CIC mengisi 84,5% data uji.
- Pelajaran: selalu laporkan MCC per klien dan MCC minimum.

> **Narasi penyaji:**
> 1. "Di slide sebelumnya FedAvg tampak cukup baik, sekitar 0,74. Sekarang kita lihat nilainya per klien."
> 2. Tunjuk dua kelompok kiri: "Di CIC-IDS2017 dan CSE-CIC-IDS2018 semua metode tinggi dan hampir sama."
> 3. Tunjuk area berwarna: "Di UNSW-NB15 polanya berbeda. FedAvg hanya 0,46, padahal model lokal UNSW sendiri 0,66."
> 4. Arahkan ke tabel: "Jarak antara skor gabungan dan skor UNSW paling besar pada FedAvg dengan sembilan fitur: 0,63 lawan 0,26."
> 5. Jelaskan sebabnya: "Ini terjadi karena 84,5% data uji berasal dari klien CIC, jadi kegagalan UNSW tertutup oleh keberhasilan CIC."
> 6. Tutup dengan pesan: "Karena itu kami selalu melaporkan MCC per klien dan MCC minimum, bukan skor gabungan saja."
>
> **Bila ditanya penyebab UNSW lemah:** kesalahannya berat sebelah. Pada F76P, FedAvg melewatkan 58,7% serangan UNSW, walaupun AUC-nya 0,915. Jadi sebagian masalahnya ada di ambang keputusan 0,5 yang sama untuk semua klien. Faktor lain yang konsisten dengan data: ekstraktor berbeda (hanya 9 fitur bersama), dua fitur proksi, *prior shift* pada split resmi UNSW, dan bobot agregasi UNSW yang kecil (sekitar 20%). Faktor-faktor itu tidak kami pisahkan satu per satu.

### Alternatif Slide 10–11 (versi pertama, satu slide) — Hasil 3: Fitur, Normalisasi, dan Uji Ketahanan (RQ3)

**Penyajian:** grafik selisih (efek fitur dan normalisasi) di kiri, dan dua tabel ringkas di kanan (uji ketahanan dan uji jaringan baru).

![Efek representasi fitur dan normalisasi](gambar/hasil_fitur_normalisasi.png)

**Uji ketahanan (apakah kesimpulan berubah?):**

| Pemeriksaan | Perubahan MCC gabungan | Kesimpulan berubah? |
|---|---|---|
| Imputasi median dari data latih saja | paling besar 0,015 | Tidak |
| Buang dua fitur proksi (F7, F74P) | −0,019 sampai +0,020 | Tidak |
| Konversi satuan durasi ke detik | ≤ 0,0002 (76 fitur); −0,042 sampai −0,073 (F9/F7) | Tidak (urutan metode tetap) |
| Buang aliran uji yang sama dengan latih klien lain (F9) | paling besar +0,016 | Tidak |

**Uji jaringan baru, CIC-DDoS2019 (zero-shot, trek F76P):**

| Metode | MCC | AUC |
|---|---|---|
| Local-best | −0,007 | 0,508 |
| FedAvg | −0,124 | 0,654 |
| FedProx | −0,121 | 0,530 |
| Terpusat | −0,062 | 0,680 |

- Zero-padding menaikkan FedAvg +0,116 dan FedProx +0,139, tetapi tidak bisa dipisahkan dari pengenalan klien lewat pola nol.
- Normalisasi bersama tidak lebih baik dari normalisasi lokal; salah memakai statistik saat uji menjatuhkan MCC hingga −0,354.
- Hasil utama tahan terhadap empat pemeriksaan.
- Tidak ada model yang bisa dipakai langsung di jaringan baru (MCC ≤ 0).

> **Narasi penyaji:**
> 1. "Slide ini menjawab RQ3 dan sekaligus menguji apakah hasil kami rapuh."
> 2. Tunjuk tiga batang biru teratas di grafik: "Menambah 67 fitur CIC dengan nol untuk UNSW menaikkan FedAvg dan FedProx sekitar 0,12 sampai 0,14."
> 3. Beri catatan jujur: "Tetapi pola nol itu juga memberi tahu model bahwa data berasal dari UNSW. Jadi kami tidak bisa mengatakan kenaikan itu karena fiturnya lebih kaya."
> 4. Tunjuk batang merah: "Yang paling penting dari sisi praktik: kalau statistik normalisasi saat uji berbeda dengan saat latih, MCC jatuh 0,35. Artinya yang dipasang adalah normalisasi lokal plus model global, bukan model global saja."
> 5. Pindah ke tabel uji ketahanan: "Kami mengulang dengan imputasi latih-saja, tanpa fitur proksi, satuan yang dikonversi, dan tanpa duplikat lintas-klien. Perubahannya kecil dan kesimpulan tidak berubah."
> 6. Tutup dengan tabel zero-shot: "Terakhir, kami coba model ke jaringan keempat yang tidak pernah dilihat. Semua model gagal, termasuk Terpusat. Ini batas penting dari studi ini."
>
> **Bila ditanya mengapa zero-shot gagal padahal AUC 0,65–0,68:** peringkat skornya masih ada sedikit sinyal, tetapi normalisasi dengan statistik trafik target yang didominasi serangan membuat recall jatuh ke 0,01–0,02 pada ambang 0,5. Jaringan baru butuh kalibrasi ambang atau sedikit data berlabel.
