# Lampiran A

## Pemutaran ulang awal CSE-CIC-IDS2018

Dari 7.372.557 aliran normal, 65.131 memicu peringatan (FPR 0,88%). Dari 576.191 aliran serangan, 237.740 memicu peringatan (recall 41,26%). Hanya sepuluh dari 20 episode memiliki setidaknya satu peringatan. Dengan demikian, batas atas cakupan episode untuk semua pemeringkat pada ambang ini adalah 50%.

| Kebijakan | Kandidat | Selesai diperiksa | Sisa pada akhir antrean | Episode tepat waktu |
|---|---:|---:|---:|---:|
| P0 · Urutan kedatangan | 302.871 | 616 | 302.255 | 0/20 |
| P1 · Skor | 302.871 | 616 | 302.255 | 0/20 |
| P2 · Kelompok menurut waktu | 61.926 | 616 | 61.310 | 0/20 |
| P3 · Kelompok menurut skor | 61.926 | 616 | 61.310 | 0/20 |

Korelasi mengurangi jumlah kandidat sebesar 79,55%. Meski demikian, sebelum episode pertama dimulai, P3 sudah memiliki 12.990 kandidat tertunda. Sepanjang hari, 11.049 peringatan normal memiliki skor lebih besar dari 0,945325, sedangkan skor serangan tertinggi hanya 0,945324 setelah pembulatan. Pada semua kuota utama, P0–P3 gagal menemukan episode. Peningkatan kapasitas eksploratif ke 100 pemeriksaan per putaran masih menghasilkan nol temuan tepat waktu. Pada 250 pemeriksaan, P1 dan P3 menjangkau sepuluh episode, sedangkan P0 dan P2 belum menjangkau satu pun tepat waktu.

Setelah mengamati kegagalan P0–P3, kami menguji P7 dengan skor maksimum dikalikan logaritma basis dua dari satu ditambah jumlah anggota kelompok. Aturan ini memberi bobot pada intensitas laporan. P7 dikembangkan setelah melihat hari uji dan memerlukan validasi pada data terpisah.

| Kuota per putaran | Episode P7 tepat waktu | Median tunggu episode yang akhirnya ditemukan |
|---:|---:|---:|
| 1 | 2/20 | 28,48 menit |
| 2 | 5/20 | 13,28 menit |
| 5 | 9/20 | 3,56 menit |
| 10 | 10/20 | 0,93 menit |

Pada kuota lima, P7 juga menghabiskan 123 pemeriksaan untuk episode yang sebelumnya sudah ditemukan. Jendela satu, lima dan 15 menit menghasilkan 8, 9 dan 10 temuan tepat waktu. Definisi alternatif berdasarkan blok sepuluh menit menghasilkan 50 temuan tepat waktu dari 90 episode, dengan 70 episode yang menghasilkan peringatan. Sebanyak 65 kelompok yang ditinjau memuat beberapa episode menurut definisi alternatif. Angka ini menunjukkan sensitivitas terhadap batas episode.

![Pengaruh kuota dan biaya membaca terhadap P7](../figure-p10/episode.png)

Dengan biaya tambahan 0,1 unit per anggota, P7 hanya menjangkau satu episode tepat waktu pada kuota lima. Ketika biaya tambahan naik menjadi 0,5 atau 1, tidak ada episode yang dijangkau tepat waktu. Mengutamakan kelompok besar dapat menghabiskan anggaran sebelum bukti selesai dibaca.

## Simulasi awal dan biaya

| Kebijakan | Cakupan episode penting, K=5 | Cakupan semua episode, K=5 |
|---|---:|---:|
| P0 | 0,20% | 0,28% |
| P1 | 15,06% | 14,86% |
| P2 | 1,23% | 1,25% |
| P3 | 32,86% | 33,60% |
| P4 | 32,17% | 31,22% |
| P5 | 42,58% | 41,69% |
| P6 | 31,22% | 30,90% |

Pada biaya tetap, korelasi P3 terhadap P1 memberi tambahan 17,80 poin persentase dengan interval 95% [17,12, 18,48]. Pembobotan aset P4 terhadap P3 menghasilkan −0,69 poin [−1,78, 0,41]. Status penting sengaja dipilih independen dari tingkat aset. Perbandingan ini hanya berfungsi sebagai kontrol.

P5 terhadap P4 memberi tambahan 10,42 poin persentase [9,70, 11,15]. Terhadap P6 yang mengacak mutu sumber, tambahannya 11,36 poin [10,64, 12,07]. Ketika prevalensi ketiga sumber disamakan, perbedaan P5 terhadap P4 menjadi −0,22 poin [−0,68, 0,23]. Manfaat pada simulasi pertama bergantung pada perbedaan antarsumber yang dibangun ke dalam data.

Presisi pasangan positif mencapai 89,66% dan recall pasangan 99,99% pada simulasi. P5 meninjau rata-rata 21,93 kelompok campuran per simulasi pada K=5. Recall pasangan yang tinggi perlu dibaca bersama risiko menggabungkan beberapa kejadian.

![Cakupan episode penting pada simulasi multisumber](../figure-p10/simulasi.png)

| Biaya tambahan per anggota | P4 | P5 | Selisih dalam poin persentase, IK 95% |
|---:|---:|---:|---|
| 0 | 32,17% | 42,58% | 10,42 [9,70, 11,15] |
| 0,1 | 21,62% | 29,00% | 7,38 [6,70, 8,14] |
| 0,5 | 8,44% | 12,49% | 4,05 [3,47, 4,59] |
| 1 | 4,21% | 5,78% | 1,57 [1,16, 1,99] |

Pada K=5 dan biaya tetap, kenaikan λ dari 0 ke 0,25, 0,50 dan 1 menghasilkan cakupan berturut-turut 32,17%, 33,53%, 35,79% dan 42,58%. Urutan tersebut berlaku untuk mekanisme simulasi ini. Kami tidak menganggap λ=1 optimal di jaringan lain.

## Transfer awal D0

Dari 700.000 aliran sampel, 695.723 berlabel serangan. Detektor menghasilkan 591 peringatan termasuk 567 positif benar. Recall aliran serangan hanya 0,082%. Pengelompokan menyisakan 587 kandidat. Dari 17 episode acuan, empat menghasilkan peringatan dan hanya satu terjangkau tepat waktu. Seluruh kebijakan P0–P13 memperoleh satu temuan tepat waktu (5,88%) pada keempat tingkat biaya.

P7 tidak mengulangi keunggulan eksploratif dari hari pengembangan. Karena P13 juga mencapai satu temuan, panel transfer tidak cukup informatif untuk mengurutkan kebijakan. Sampling membatasi kepadatan laporan dan dapat menggeser awal episode. Validasi ini berlaku pada panel sampel, bukan keseluruhan trafik asli.

# Lampiran B

## Pembanding biaya dan tenggat

| Kebijakan | Cakupan | Cakupan berbobot | NDCG@5 kandidat baru | Median waktu selesai pertama (menit) | Biaya per temuan | Selisih dari batas atas (poin) |
|---|---:|---:|---:|---:|---:|---:|
| P7 | 21,44% | 21,79% | 0,643 | 4,57 | 1,95 | 20,28 |
| P8 | 28,73% | 28,90% | 0,644 | 3,96 | 1,45 | 12,99 |
| P9 | 23,26% | 23,52% | 0,662 | 4,40 | 1,80 | 18,46 |
| P10 | 23,76% | 30,02% | 0,737 | 4,19 | 1,76 | 17,96 |
| P11 | 9,86% | 12,70% | 0,737 | 51,33 | 4,25 | 31,86 |
| P12 | 21,81% | 27,99% | 0,737 | 3,79 | 1,77 | 19,91 |
| P13 | 41,72% | — | — | — | — | 0 |

Pada S2, P8 melampaui P7 sebesar 7,30 poin [6,86, 7,72]. Kontras ini sekaligus menghilangkan faktor intensitas dan menambahkan biaya. Untuk mengisolasi pembagian dengan biaya, bandingkan P9 dengan P7 yang sama-sama memakai intensitas. Cakupan meningkat dari 21,44% menjadi 23,26%. Pada biaya tambahan satu unit, P7 hanya mencapai 1,53%, sedangkan P8 dan P9 mencapai 17,66% dan 16,38%.

P10 menjangkau lebih sedikit episode daripada P8 tetapi lebih banyak dampak tertimbang. P11 mengutamakan kandidat lama termasuk yang telah melewati tenggat. Hasilnya memperlihatkan bahwa skor kandidat baru yang sama tidak menjamin kinerja antrean yang sama. Pada P8 rata-rata sisa antrean mencapai 573,77 kandidat, dibandingkan 614,63 pada P10. [Lampiran perluasan](revisi.md) menyajikan perbandingan biaya, duplikasi dan proporsi melewati tenggat.

![Perbandingan skenario mutu sumber dan biaya pemeriksaan](../figure-p10/faktorial.png)

Pada kondisi utama, cakupan P23 hanya 1,26%, dengan rerata median waktu penyelesaian pertama 111,29 menit. P24 dan P25 sama-sama menjangkau 28,42% episode, sedikit di bawah P8 (28,73%). P25 memindahkan rata-rata 539,1 kandidat per simulasi ke antrean lanjutan. Pemindahan ini tidak menghilangkan kewajiban pemeriksaan. Median yang dirata-ratakan antar-seed untuk P24 dan P25 adalah 12,50 menit, dibandingkan 51,33 menit untuk P11.
