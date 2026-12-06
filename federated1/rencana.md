# Rencana Paper: Personalized Federated Learning for Heterogeneous Network Intrusion Detection across Distributed Networks

Sumber utama: `federated/paper6-federated.tex` (dan `paper6-isriti.tex`). Isi diambil sebagian dan ditulis ulang. Alur cerita baru, tujuan sama: menunjukkan kapan FL lintas-jaringan berhasil dan bagaimana membuatnya bekerja pada klien yang heterogen.

## 1. Perubahan alur cerita

| | Paper 6 (lama) | Paper baru |
|---|---|---|
| Pertanyaan | Kapan cross-dataset FL berhasil, dan mengapa tampak gagal? | Bagaimana membuat tiap jaringan mendapat model yang cocok untuk dirinya di tengah heterogenitas? |
| Posisi FedAvg | Subjek utama | Baseline global yang diuji kelemahannya |
| Peran normalisasi | Temuan utama (artefak evaluasi) | Prasyarat protokol evaluasi (satu bagian, bukan inti) |
| Adversarial | Dua klaim terpisah (R5, R6) | Satu pertanyaan: apakah personalisasi memperbaiki robustness per klien |
| Kontribusi | Bukti dan protokol | Studi terkontrol strategi personalisasi + rekomendasi per kondisi |

Alur baru:
1. Heterogenitas nyata ada di empat sumber: skema fitur, skala/normalisasi, proporsi kelas, dan kerentanan adversarial.
2. Satu model global standar (FedAvg) memihak sebagian klien dan menjatuhkan klien minoritas/berbeda (contoh: pada skema F76P di Paper 6, rata-rata 3 node FedAvg = 0.728 karena UNSW/15 hanya 0.456; sedangkan adversarial training seragam menaikkan CIC dan menghancurkan UNSW).
3. Model lokal sering sudah sebaik federated pada domain sendiri (0.870 vs maksimum 0.840 pada pengecekan 3 klien), namun gagal total saat dipakai lintas-node (*single local model* di *pooled test* maks 0.517). Jadi nilai federasi harus dibuktikan pada kondisi tertentu, bukan diasumsikan.
4. Strategi global lanjutan (FedProx, SCAFFOLD, FedNova, FedAdam) dan strategi personalisasi (FedPer, fine-tuning lokal, threshold per klien) dibandingkan pada protokol yang sama untuk menjawab: apakah 1 model global sudah cukup, atau kapan personalisasi wajib dipakai, untuk klien apa, dan dengan biaya berapa.

## 2. Pertanyaan riset (RQ)
- RQ1. Seberapa besar heterogenitas (fitur, skala, kelas) menurunkan model global per klien?
- RQ2. Sejauh mana metode global lanjutan (FedProx, SCAFFOLD, FedNova, FedAdam) dan strategi personalisasi (FedPer, fine-tuning lokal, threshold per klien, zero-padding + indikator) menutup celah tersebut, dan pada kondisi apa?
- RQ3. Pada kondisi apa federasi mengungguli model lokal (klien data sedikit, serangan yang hanya terlihat di klien lain)?
- RQ4. Apakah personalisasi memperbaiki ketahanan adversarial per klien, termasuk kasus UNSW yang rusak oleh adversarial training seragam?
- RQ5. Berapa biaya komunikasi dan latensi personalisasi di cloud?

## 3. Bagian yang bisa dipakai ulang dari paper6

| Bagian paper6 | Pemakaian di paper baru |
|---|---|
| Dua pasangan dataset, irisan 9 dan 76 fitur, tabel partisi | Setup eksperimen (ditulis ulang, dipadatkan) |
| Protokol normalisasi konsisten (0.65 vs 0.23) | Satu subbagian protokol evaluasi |
| Ablasi kekayaan fitur (0.85 vs 0.54) | Motivasi heterogenitas fitur (RQ1) |
| Probe backbone (signed-log + Adam) | Dasar memakai setup kuat sebagai default |
| Pengecekan 3 klien (FedPer, FedProx, zero-padding) | Cikal bakal RQ2, diperluas ke 5 seed dan strategi tambahan |
| R5 evasion, R6 adversarial training, pergeseran skor UNSW | Dasar RQ4 |
| R4 biaya cloud (300 KB, 16 s per ronde) | RQ5, ditambah biaya variasi personalisasi |
| Tabel SOTA dan related work | Related work diganti ke personalized FL dan FL-NIDS heterogen (ditambah temuan `soa_fl.md`: kelangkaan pelaporan MCC—hanya 3/78 paper 2020–2026, serta gap cross-dataset, adversarial, few-shot, dan cloud AWS) |

Tidak dipakai: R1 (FedProx = FedAvg, setup lemah), R2 sweep non-IID sebagai klaim terpisah, argumen near vs far domain.

## 4. Desain eksperimen

Setup default: signed-log + z-score per klien, Adam, 30 ronde x 1 epoch, MLP 128-64 (setup kuat). Setup dasar dilaporkan hanya sebagai pembanding.

Klien: 2017 (CIC-IDS2017, 76 fitur), 2018 (CSE-CIC-IDS2018, 76 fitur), dan 15 (UNSW-NB15, 9 fitur terpetakan dari 42 fitur asli). 5 seed, CI 95%.

Protokol pengukuran — **4 Metrik MCC (mengukur 4 sisi yang berbeda dari rumus baku MCC, dengan $K=3$ dan *confusion matrix* $\mathbf{C}_k$ serta jumlah uji $N_k$):**
1. **Mean MCC:** $\frac{1}{K}\sum_{k=1}^{K}\text{MCC}(\mathbf{C}_k)$ — rata-rata aritmetika 3 node dengan hak suara setara 1:1:1 (sudut pandang organisasi/node).
2. **Worst-Client MCC:** $\min_{k}\text{MCC}(\mathbf{C}_k)$ — skor node terlemah sebagai batas aman keadilan (*fairness* / minimax).
3. **Balanced Pooled MCC:** $\text{MCC}(\sum_{k=1}^{K}\mathbf{C}_k / N_k)$ — performa gabungan seluruh jaringan setelah menormalkan porsi *confusion matrix* tiap node agar seimbang.
4. **Pooled MCC:** $\text{MCC}(\sum_{k=1}^{K}\mathbf{C}_k)$ — performa gabungan murni per *flow* (diagnostik pembanding studi FL konvensional, karena didominasi klien berdata besar).
*(Catatan: MCC per klien juga dicatat di tabel detail untuk analisis, sementara tabel ringkasan utama menonjolkan ke-4 metrik di atas.)*

Skema fitur (input view):
- F9 (irisan 9 fitur bersama)
- F76P (zero-padding ke 76 fitur + 1 fitur indikator klien = 77 input; skema terbaik sementara)
- F76 (opsional sebagai ablasi tanpa indikator untuk memisahkan efek fitur tambahan vs identitas klien)

Metode yang dibandingkan (semua sudah terpublikasi):
*A. Baseline non-FL & 1 model global untuk semua node (tidak butuh identitas klien saat inferensi):*
1. Local-only (satu model lokal tunggal diuji ke semua node — batas bawah lintas-node) & Local-routed (tiap node pakai model lokalnya sendiri)
2. Centralized (batas atas / upper bound, tidak boleh di FL nyata)
3. FedAvg (baseline global standar)
4. FedProx (koreksi client drift dengan proximal term)
5. SCAFFOLD (koreksi drift dengan control variate — rekomendasi `soa_fl.md`)
6. FedNova (normalisasi langkah pembaruan lokal — rekomendasi `soa_fl.md`)
7. FedAdam / FedYogi (agregasi adaptif di sisi server — rekomendasi `soa_fl.md`)

*B. Strategi personalisasi (tiap node mendapat model/operating point khusus):*
8. FedPer (lapisan awal lokal, lapisan atas dirata-ratakan)
9. FedAvg + fine-tuning lokal
10. FedAvg + threshold per klien / temperature scaling

*C. Calon metode usulan (kontribusi metode ringan — diuji keduanya, dipilih yang kontribusinya paling kuat):*
11. **WCA-FedAvg (*Worst-Client-Aware FedAvg* — jalur 1 model global):** Agregasi di server memberi bobot tambahan pada klien dengan MCC validasi terendah (misal klien 15) agar 1 model global tidak didominasi klien besar.
12. **FedPer-Cal (*Calibrated Soft-FedPer* — jalur personalisasi):** *Soft-mixing* lapisan pertama (campuran bobot lokal dan global) ditambah kalibrasi *threshold* keputusan $\tau_k$ otomatis berbasis MCC validasi lokal untuk menyembuhkan *score shift*.

Skenario kunci agar nilai federasi terlihat (RQ3):
- Data lokal dikurangi (1%, 5%, 20% dari training lokal).
- Satu jenis serangan dihapus dari data lokal satu klien tetapi ada di klien lain.

Adversarial (RQ4): FGSM/PGD (ruang fitur, white-box, worst-case). Bandingkan adversarial training seragam, hanya satu klien, dan personalisasi dengan threshold per klien. Lapor MCC bersih, MCC di bawah serangan, recall, dan pergeseran skor.

Biaya (RQ5): bytes per ronde dan detik per ronde untuk tiap strategi, pada EC2 yang sama (jalan nyata) atau simulasi yang sudah terbukti setara.

Validitas: dedup flow, cek overlap CIC2017/CIC2018, split waktu bila ada timestamp, koreksi Holm.

## 5. Kerangka naskah
1. Abstract
2. Introduction (masalah heterogenitas, celah, RQ, kontribusi)
3. Related Work (personalized FL, FL-NIDS heterogen, adversarial FL)
4. Problem Setting and Evaluation Protocol (empat sumber heterogenitas, protokol normalisasi)
5. Personalization Strategies Under Study
6. Experimental Setup
7. Results (RQ1 sampai RQ5)
8. Discussion (rekomendasi per kondisi, threats to validity)
9. Conclusion

Target venue: **JOIV (*International Journal on Informatics Visualization*, Scopus Q2 / SINTA 1)** di `https://joiv.org/index.php/joiv/index` (dengan penekanan pada visualisasi hasil yang jelas dan konversi ke template resmi JOIV saat submit).

## 6. Urutan kerja
1. Validitas data (dedup, overlap) dan lihat apakah angka lama bergeser.
2. Jalankan matriks metode x klien dengan setup kuat.
3. Skenario data sedikit dan serangan tersembunyi (RQ3).
4. Eksperimen adversarial dan threshold per klien (RQ4).
5. Ukur biaya (RQ5).
6. Tulis `.tex` baru di `federated1/`.
7. Verifikasi DOI, konversi ke template.

## 7. Risiko dan hal yang harus diputuskan
- **Tumpang tindih dengan Paper 4 (SFM + FedPer).** Catatan lama menyebut Paper 4 sudah memakai FedPer dan menutup celah cross-dataset. Paper baru juga memakai FedPer. Perlu diputuskan: FedPer dibingkai sebagai satu pembanding dari literatur, dan kontribusi baru ada pada perbandingan terkontrol, skenario data sedikit, serta robustness per klien. Jangan memakai SFM. Sitasi Paper 4 bila sudah terbit.
- **Model lokal sudah kuat (0.870).** Jika skenario data sedikit dan serangan tersembunyi tidak menunjukkan keunggulan federasi, klaim paper harus diubah menjadi "kapan federasi tidak perlu". Ini tetap temuan yang sah, asal dilaporkan jujur.
- **Hanya tiga klien.** Klaim generalisasi harus dibatasi, atau tambah klien dengan membagi dataset.
- **Judul menjanjikan "distributed networks".** Pastikan hasil cloud mendukung, minimal tiga klien di EC2.
- **Sitasi (`soa_fl.md`).** Tambah referensi personalized FL, FL-NIDS heterogen, dan MCC baseline dari `soa_fl.md` hanya setelah DOI diverifikasi. Catatan: di `soa_fl.md`, referensi `[1]`–`[17]` sudah ada DOI/tautannya, sedangkan `[18]`–`[27]` (termasuk tabel baseline MCC dan Johnsson dkk.) masih harus dicari dan diverifikasi DOI-nya sebelum masuk `.tex`.

## 8. Pertanyaan terbuka
- Boleh tidak FedPer dipakai sebagai pembanding, mengingat Paper 4?
- Apakah ada timestamp untuk split waktu?
- Eksperimen utama di EC2 atau simulasi?
- Tenggat submit?
