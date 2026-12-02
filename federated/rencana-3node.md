# Rencana Paper 6 v2: eksperimen utama tiga node, MCC gabungan sebagai metrik utama

Status: rencana, belum ada angka. Disusun dari saran reviewer (target Q3) dan pertimbangan tambahan di bawah.
Notebook: `notebooks/02_survey-tanpaSFM/jI_01_threenode_pooled.ipynb` (RQ1, RQ2, RQ3 bagian fitur, RQ4).
`notebooks/02_survey-tanpaSFM/jI_02_threenode_norm.ipynb`: normalisasi lokal vs bersama pada tiga node (RQ3 bagian normalisasi). Urutan jalan: `jI_01` dulu, lalu `jI_02` (ada pemeriksaan kewajaran terhadap `jI_01`). `notebooks/02_survey-tanpaSFM/jI_03_crossclient_dup_audit.ipynb`: audit duplikasi lintas-klien (uji satu klien vs latih klien lain), tanpa melatih model; ambang material 5% dikunci sebelum angka. Hasil: tidak material pada data bersih (maks. 4.16%), material pada data asli (maks. 14.23%). `notebooks/02_survey-tanpaSFM/jI_04_f9_crossclient_sensitivity.ipynb`: latih ulang identik dengan `jI_01` (F9, bersih) dan hitung ulang metrik tanpa aliran uji yang identik dengan latih klien lain (`excl_other`) dan klien mana pun (`excl_any`); kriteria (perubahan material > 0.02, sembilan kontras kunci kokoh, reproduksi `jI_01` persis) dikunci sebelum angka.

## 1. Tujuan

Mencari metode FL yang memberi **MCC gabungan tertinggi** pada gabungan test set tiga node (CIC-IDS2017, CSE-CIC-IDS2018, UNSW-NB15),
tanpa memusatkan data mentah, dibandingkan model lokal dan model terpusat.

- RQ1: FL vs model lokal pada test gabungan.
- RQ2: metode FL mana terbaik (FedAvg, FedProx, FedPer)?
- RQ3: pengaruh heterogenitas fitur (9 fitur vs zero-padded 76) dan normalisasi per node.
- RQ4: apakah metode terbaik menjaga kinerja tiap node, bukan hanya angka gabungan?

## 2. Desain eksperimen (jI_01)

| No | Metode | Latih | Uji |
|---|---|---|---|
| 1-3 | Local-only A/B/C | satu node | A+B+C (model yang sama, tidak dilatih ulang) |
| 4 | FedAvg | federasi A+B+C | A+B+C |
| 5 | FedProx (mu 0,01 dan 0,1; dipilih di validasi) | federasi | A+B+C |
| 6 | FedPer (lapisan pertama lokal) | federasi | A+B+C |
| 7 | Terpusat | data gabungan | A+B+C |
| turunan | Local-best (dipilih di validasi), Local-routed (tiap node memakai model lokalnya sendiri) | - | - |

Tiga trek fitur, supaya model lokal bisa diuji di node lain: **F9** (irisan 9 fitur), **F76P** (zero-padded 76 + indikator klien),
**F76** (zero-padded tanpa indikator; kontrol perancu indikator). Dua varian data: **clean** (utama) dan **orig** (sensitivitas).
Lima seed (42, 13, 101, 202, 303). Anggaran sebanding: FedAvg 30 ronde x 1 epoch lokal; local-only 30 epoch; terpusat 30 epoch.

## 3. Metrik

- **Utama:** MCC gabungan = MCC dari prediksi dan label ketiga test set digabung (dihitung dari jumlah confusion matrix; bukan rata-rata MCC node).
- **Sekunder:** MCC tiap node, precision, recall, F1, confusion matrix tiap node, MCC minimum antar node, AUC.
- **Tambahan saya (dikunci sebelum angka):** MCC gabungan *seimbang* (tiap node diberi bobot sama). Alasannya: bila test UNSW jauh lebih kecil dari test CIC,
  MCC gabungan alami hampir sepenuhnya mencerminkan CIC dan bisa menutupi kegagalan di UNSW. Kedua ukuran dilaporkan; ukuran alami tetap yang utama.

## 4. Keputusan desain dan alasannya

1. **Model lokal diuji di node lain** butuh ruang fitur bersama. Karena itu semua metode memakai tampilan fitur yang sama per trek. Pada trek zero-padded,
   model lokal yang tidak punya fitur ekstensi (UNSW) menerima nol pada kolom itu, dan indikatornya dipasang pada nilai node latihnya.
2. **Normalisasi:** tiap node memakai statistik latih miliknya sendiri, juga saat model lokal menguji data node lain ("site"). Ini pilihan konservatif
   (lebih menguntungkan model lokal daripada memakai statistik pemilik model). Varian "own" tidak dijalankan di sini; dicatat sebagai batasan.
3. **FedPer pada test gabungan** memakai identitas node: tiap baris diproses lapisan pertama node asalnya. Jadi FedPer bukan satu model global murni; ini ditulis di naskah.
4. **Data clean sebagai utama.** Bagian 4.6 naskah menunjukkan 13-53% duplikat dan hingga 48% baris uji identik dengan data latih, serta jurang ke model terpusat
   menyempit setelah dibersihkan. Pembersihan memakai seluruh fitur asli tiap node (76 untuk CIC, 9 untuk UNSW) dan sama untuk semua trek.
5. **Pemilihan tanpa menyentuh test:** 10% data latih tiap node disisihkan sebagai validasi (tetap untuk semua seed). Validasi dipakai untuk memilih mu FedProx
   dan model lokal terbaik. Hiperparameter lain tetap dari setelan kuat sebelumnya (dipilih pada jF_01 memakai test dalam-domain satu seed; ini batasan yang dicatat).
6. **Hasil tiap klien dan gabungan** disimpan sebagai jumlah TP/FP/TN/FN, sehingga semua metrik bisa dihitung ulang tanpa melatih lagi.

## 5. Analisis (dikunci sebelum angka)

- RQ1: selisih MCC gabungan tiap metode FL terhadap Local-best dan Local-routed, CI 95% berpasangan antar-seed.
- RQ2: tiga kontras berpasangan (FedProx-FedAvg, FedPer-FedAvg, FedPer-FedProx), koreksi Holm; jurang tiap metode ke terpusat.
- RQ3: F76P - F9 per metode, dan F76P - F76 (efek indikator).
- RQ4: MCC minimum antar node dan selisih maksimum-minimum per metode.
- Pemeriksaan kewajaran (varian orig, F76P): MCC local-only pada node sendiri harus dalam 0,03 dari `jG_01` (0,970; 0,883; 0,757).
- Tidak ada aturan berhenti: ini studi evaluasi. Hasil negatif dilaporkan apa adanya.

## 6. Posisi eksperimen lama di naskah

Eksperimen dua node (near-76, near-9, far-9) tetap sebagai analisis pendukung. Eksperimen tiga node menjadi hasil utama. Bagian adversarial tetap sekunder.
Naskah (`.tex`, lalu `.md` dan `.txt`) ditulis ulang setelah angka `jI_01` ada. Kekurangan referensi (FedAvg, FedProx, FedPer, Adam, dataset) diperbaiki saat itu.

## 7. Batasan yang sudah diketahui

- Hanya tiga node, satu MLP, uji pada node yang ikut pelatihan (tidak mengukur node baru).
- Perbandingan dengan paper lain: yang dibandingkan adalah metodenya (dijalankan ulang di data kita), bukan angka MCC mereka.
- Pooled MCC alami berbobot menurut ukuran test tiap node.
