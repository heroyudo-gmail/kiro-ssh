# Federated SFM (FSFM) - dokumen desain

Status: **putaran 1 selesai (jG_00, jG_01); lihat bagian 9**. Semua angka hasil berasal dari eksekusi nyata di SageMaker.
Dokumen ini menetapkan kriteria keberhasilan SEBELUM melihat hasil, supaya klaim tidak disesuaikan setelahnya.

## 1. Ide singkat

SFM di `unswnb-15/paper2-jictra.tex` dijalankan terpusat: satu mesin melihat data dua dataset, memetakan fitur,
lalu menyisakan irisan 9 fitur. Pada FL data tidak boleh dikumpulkan, dan klien berbeda dalam jumlah fitur.
FSFM = pemetaan fitur semantik yang dijalankan terdistribusi, dengan **pemetaan bertingkat (tiered)**:

| Tingkat | Fitur | Dimiliki oleh | Cara agregasi |
|---|---|---|---|
| Inti (core) | 9 fitur hasil SFM | CIC2017, CIC2018, UNSW | rata-rata semua klien |
| Ekstensi (ext) | 67 fitur CICFlowMeter lain | CIC2017, CIC2018 saja | rata-rata hanya klien pemilik |

Intuisi: irisan 3 dataset tetap 9 fitur (UNSW yang memaksa), tapi dua klien CIC tidak perlu kehilangan 67 fitur lain.
Hasil sebelumnya menunjukkan kekayaan fitur menjelaskan jurang MCC (near@9 0,537 vs near@76 0,851).

## 2. Posisi terhadap literatur (hasil pencarian terbatas, belum tinjauan sistematis)

- Fitur heterogen di FL secara umum: Personalised FL on Heterogeneous Feature Spaces (arXiv 2301.11447),
  Global Layers untuk tabular non-IID (arXiv 2305.19290), Federated Imputation under Heterogeneous Feature Spaces (arXiv 2605.16099).
- FL deteksi ancaman pada skema berbeda tanpa padanan kolom: Split-parameter FL (Springer, 2026, doi 10.1007/s43926-026-00520-6).
- Fitur standar NIDS berbasis NetFlow (Sarhan dkk., arXiv 2101.11315). Reviewer akan bertanya kenapa tidak mengonversi semua
  dataset ke NetFlow. Jawaban: butuh pcap/ekspor ulang, tidak mungkin bila klien hanya punya fitur hasil ekspor.
- Celah yang diklaim (sempit): padanan semantik **sebagian yang bisa diaudit** antar alat ekspor aliran, ringkasan statistik
  saja yang dibagikan, dan agregasi sadar-tingkat. Klaim "FL untuk fitur heterogen" secara umum TIDAK boleh dipakai.
- Batasan jujur: pencarian baru tiga kueri. Sebelum submit, lakukan tinjauan literatur yang lebih menyeluruh.

## 3. Catatan penting tentang SFM terpusat (dari Paper 2)

- Keputusan memasukkan fitur terutama **semantik**: verifikasi dari dokumentasi alat, faktor satuan `c` yang terdokumentasi,
  dan label proksi. Rasio median/p99 berfungsi sebagai label (aligned / scale-mismatch); pasangan scale-mismatch tetap dipakai
  (skalanya dihilangkan z-score per dataset). Hanya pasangan "different-feature" (mis. TCP window) yang ditolak.
- Akibatnya bagian "audit terdistribusi" bersifat sekunder: ia mereproduksi label dari ringkasan statistik, bukan menemukan fitur
  baru secara otomatis. Kontribusi utama harus ada di pemetaan bertingkat + agregasi sadar-tingkat.
- Data partisi sebelumnya (`s01_fed_data_partition`) memakai 9 fitur tanpa faktor satuan (durasi CIC dalam mikrodetik, UNSW dalam detik).
  Normalisasi lokal log1p + z-score meredam sebagian, tidak seluruhnya. Dicatat sebagai batasan.

## 4. Protokol

1. **Audit ringkasan (jG_00).** Tiap klien mengirim median dan p99 per fitur (bukan data). Server memberi label tiap pasangan dengan aturan
   Paper 2 dan menetapkan tingkat fitur. Uji ketahanan: derau multiplikatif pada ringkasan. Ini BUKAN jaminan privasi diferensial formal.
2. **Pelatihan (jG_01).** MLP 128-64, preproses per klien: log1p bertanda lalu z-score dengan statistik train klien itu sendiri,
   Adam lr 1e-3 (hasil jF_01: z-score + SGD kurang terlatih), 30 ronde, 1 epoch lokal, tiga klien: cic2017, cic2018, unsw.
3. **Agregasi tingkat.** Lapisan pertama berukuran 77 masukan (9 inti, 67 ekstensi, 1 bendera "punya ekstensi").
   Baris ekstensi dan bendera dirata-rata hanya atas klien yang memilikinya; semua parameter lain dirata-rata atas semua klien.

## 5. Metode yang dibandingkan (semua dengan data, ronde, dan seed yang sama)

| Kode | Metode | Keterangan |
|---|---|---|
| M0 | local-only | tiap klien sendiri, fitur aslinya |
| M1 | centralized-pad | data digabung, batas atas, melanggar privasi (hanya acuan) |
| M2 | FedAvg-int9 | irisan 9 fitur (setara SFM Paper 2) |
| M3 | FedAvg-pad76 | semua fitur, klien tanpa ekstensi diisi nol, rata-rata biasa |
| M4 | FedPer-ownlayer | lapisan pertama lokal per klien, sisanya dirata-rata |
| M5 | FedAvg-FSFMtier | **usulan**: pad76 + agregasi tingkat |
| M6-M8 | FedProx (mu 0,01) untuk M2, M3, M5 | metode FL yang sudah ada |

Belum dimasukkan (tambahkan kemudian bila perlu): Global Layers, SCAFFOLD, konversi NetFlow (butuh pcap).

## 6. Kriteria dibaca (disepakati SEBELUM melihat angka)

Metrik: MCC ambang 0,5 pada test tiap klien, rata-rata tiga klien per seed; 5 seed (42, 13, 101, 202, 303); selang kepercayaan 95% t-paired.

- **H1 (tingkat berguna):** M5 - M2 >= 0,05 dan batas bawah CI > 0, serta MCC klien UNSW pada M5 tidak turun lebih dari 0,02 dibanding M2.
- **H2 (bukan sekadar pad/personalisasi):** M5 - M3 >= 0,02 dan M5 - M4 >= 0,02, kedua batas bawah CI > 0.
- **H3 (audit mereproduksi SFM):** label 7 pasangan satuan-eksak di jG_00 sama dengan Tabel 2 Paper 2; stabil terhadap derau ringkasan.

Pembacaan:
- H1 gagal: ide pemetaan bertingkat tidak layak untuk Q1. Berhenti, laporkan apa adanya.
- H1 lolos, H2 gagal: tingkat tidak lebih baik dari pad/FedPer. Klaim turun menjadi "setara, dengan biaya komunikasi/privasi lebih baik",
  kontribusi harus dipikirkan ulang.
- H1 dan H2 lolos: lanjut ke uji AWS online dan penulisan ulang Paper 7 dengan FSFM sebagai metode.

## 7. Ancaman validitas yang sudah diketahui

- Tiga klien saja, dua di antaranya dari alat yang sama (CICFlowMeter): keuntungan bertingkat bisa hanya mencerminkan itu.
- MLP numpy dengan satu konfigurasi; pohon gradient-boosting jauh lebih kuat di data ini (jF_01), jadi angka MLP bersifat setup-spesifik.
- Faktor satuan tidak diterapkan pada data pelatihan (lihat bagian 3).
- Simulasi FL dalam satu proses; bukti deployment nyata di AWS adalah tahap berikutnya.

## 8. Pengaruh ke Paper 7

`paper7.tex` saat ini sengaja TIDAK mengklaim SFM. Penulisan ulang menunggu hasil jG_00 dan jG_01. Bila H1 dan H2 lolos,
judul, abstrak, dan kontribusi berubah; sitasi paper SFM harus mencantumkan statusnya apa adanya.

## 9. Hasil putaran 1 (jG_00, jG_01; 5 seed, 30 ronde; data dari S3 `federated_journal/fsfm/`)

MCC rata-rata tiga klien (CI 95%): M0 local-only 0,870 [0,866-0,874]; M1 centralized-pad 0,864; M2 FedAvg-int9 0,608 [0,530-0,685];
M3 FedAvg-pad76 0,769; M4 FedPer 0,840; M5 FSFM-tier 0,764 [0,756-0,773]; M6 FedProx-int9 0,653; M7 FedProx-pad76 0,811; M8 FedProx-tier 0,802.

| Kriteria | Hasil | Status |
|---|---|---|
| H1: M5-M2 >= 0,05, CI bawah > 0, UNSW tidak turun > 0,02 | +0,157 [+0,084; +0,229]; UNSW +0,331 | lolos menurut aturan |
| H2: M5-M3 >= 0,02 dan M5-M4 >= 0,02 | M5-M3 = -0,005 [-0,026; +0,016]; M5-M4 = -0,076 [-0,094; -0,057] | **gagal** |
| H3: label 7 pasangan sama dengan Paper 2 | cic2018 vs unsw 5 dari 7 sama; cic2017 vs unsw 3 dari 7 | **gagal** |

Pembacaan jujur:
1. **Local-only mengalahkan semua metode federated** (0,870 vs maksimum 0,840 pada FedPer), bahkan centralized-pad (0,864). Dengan data lokal 100 ribu baris dan
   evaluasi dalam-domain, FL tidak memberi keuntungan akurasi. Nilai FL harus diperlihatkan di skenario lain (klien baru, data lokal sedikit).
2. **H1 lolos hanya terhadap pembanding lemah (irisan 9 fitur).** Ada perancu: varian pad memberi bendera "punya ekstensi" dan nol pada ekstensi, yang bisa
   berfungsi sebagai penanda klien. Keunggulan atas int9 mungkin berasal dari penanda itu, bukan dari fitur ekstensi. Perlu kontrol int9 + bendera.
3. **FSFM-tier tidak lebih baik dari pad biasa (M5 vs M3 sama) dan kalah dari FedPer.** Agregasi sadar-tingkat belum terbukti berguna.
4. **UNSW:** AUC federated 0,96-0,97 (sama dengan local-only 0,97) tetapi MCC pada ambang 0,5 hanya 0,66-0,70 vs 0,757. Peringkat baik, ambang bergeser.
   Kalibrasi ambang per klien kemungkinan menutup sebagian selisih. Irisan 9 fitur murni merusak UNSW (AUC 0,65-0,88).
5. **Audit:** 22 dari 76 fitur berlabel scale-mismatch antara cic2017 dan cic2018 meski alat sama (termasuk `flow bytes/s` di tingkat inti).
   Label sensitif terhadap subset data (rasio dekat batas satu orde). Stabilitas label terhadap derau lognormal sigma 0,2: 0,91 (cic2018-unsw), 0,99 (cic2017-cic2018).
   Biaya komunikasi ringkasan sekitar 2 x 10^-5 dari data mentah.