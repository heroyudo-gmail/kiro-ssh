# Paper 9 — Hasil eksperimen lanjutan lokal

Sumber: delapan berkas NPZ dari S3, empat domain berurutan, tiga subklien, lima seed (42, 13, 101, 202, 303), 15 ronde per fase, satu epoch lokal per ronde. Tidak ada data sintetis. Skema non-IID menyimulasikan perbedaan proporsi kelas, bukan organisasi nyata. SHA-256 data tersimpan di manifest.json setiap direktori hasil.

**Temuan utama.** Dalam simulasi replay lokal, tambahan manfaat FCL-PerCal atas FedReplay yang juga dikalibrasi belum meyakinkan. Pada partisi acak dan non-IID, interval selisih Mean MCC maupun Worst-Phase MCC mencakup nol. Ini tidak menunjukkan kesetaraan. Perbandingan terhadap FedReplay berambang tetap saja dapat melebihkan kesan manfaat komponen selain kalibrasi.

**Cara membaca.** Nilai adalah rata-rata lima seed. MCC fase terlemah memakai minimum antarfase sesudah merata-ratakan tiga subklien. MCC klien terlemah memakai minimum antarklien sesudah merata-ratakan empat fase. BWT mengukur perubahan dari akhir pelatihan tiap fase lama hingga akhir fase 4. Retensi adalah MCC akhir tiga fase lama. Interval selisih memakai uji berpasangan berbasis distribusi t dengan empat derajat kebebasan, tanpa koreksi multipel. Hasil bersifat eksploratif. Gunakan seed, bukan banyaknya baris matriks, sebagai unit ulangan.


## p8_04 — Ablasi dengan replay bersama

Semua model diuji pada set domain yang sama. FedReplay+Cal dan FedReplay memakai bobot identik, demikian pula FCL-PerCal dan FCL-noCal. B0 meniadakan replay. noMix mengganti pencampuran dengan agregasi penuh. noEWC meniadakan regularisasi Fisher. Minimum klien di sini menggambarkan variasi model pada data uji yang sama.

### shared · 100%

| Metode | Mean MCC | Fase terlemah | Klien terlemah | BWT | MCC baru | Retensi |
| --- | --- | --- | --- | --- | --- | --- |
| FCL-B0 | 0.4425 | 0.1999 | 0.4319 | -0.4948 | 0.8893 | 0.2936 |
| FCL-PerCal | 0.7716 | 0.5462 | 0.7674 | -0.0554 | 0.8838 | 0.7341 |
| FCL-noCal | 0.7369 | 0.4292 | 0.7346 | -0.0357 | 0.8867 | 0.6869 |
| FCL-noEWC | 0.7688 | 0.5346 | 0.7602 | -0.0581 | 0.8794 | 0.7319 |
| FCL-noMix | 0.7658 | 0.5217 | 0.7658 | -0.0622 | 0.8860 | 0.7258 |
| FedAvg | 0.3905 | 0.1173 | 0.3905 | -0.4979 | 0.8911 | 0.2237 |
| FedReplay | 0.7374 | 0.4288 | 0.7374 | -0.0322 | 0.8756 | 0.6913 |
| FedReplay+Cal | 0.7639 | 0.5254 | 0.7639 | -0.0600 | 0.8718 | 0.7279 |

Selisih FCL-PerCal dikurangi pembanding, dengan interval 95% per kontras.

| Pembanding | Mean MCC | Fase terlemah | MCC baru | Retensi |
| --- | --- | --- | --- | --- |
| FCL-B0 | +0.3290 [+0.2786, +0.3794] | +0.3463 [+0.2365, +0.4561] | -0.0054 [-0.0189, +0.0080] | +0.4405 [+0.3726, +0.5084] |
| FCL-noCal | +0.0347 [+0.0099, +0.0595] | +0.1171 [+0.0362, +0.1980] | -0.0028 [-0.0093, +0.0037] | +0.0472 [+0.0137, +0.0807] |
| FCL-noEWC | +0.0028 [-0.0110, +0.0167] | +0.0116 [-0.0421, +0.0653] | +0.0045 [+0.0009, +0.0080] | +0.0023 [-0.0157, +0.0202] |
| FCL-noMix | +0.0057 [-0.0261, +0.0375] | +0.0245 [-0.0775, +0.1266] | -0.0021 [-0.0196, +0.0153] | +0.0083 [-0.0296, +0.0463] |
| FedAvg | +0.3810 [+0.3456, +0.4165] | +0.4290 [+0.3536, +0.5043] | -0.0073 [-0.0255, +0.0109] | +0.5105 [+0.4599, +0.5610] |
| FedReplay | +0.0342 [+0.0020, +0.0664] | +0.1174 [+0.0253, +0.2095] | +0.0083 [-0.0183, +0.0348] | +0.0428 [+0.0074, +0.0783] |
| FedReplay+Cal | +0.0077 [-0.0206, +0.0360] | +0.0208 [-0.0631, +0.1047] | +0.0120 [-0.0084, +0.0324] | +0.0062 [-0.0253, +0.0377] |

[Notebook](p8_04.ipynb) · [Matriks setiap tahap](out_p8_04/p8_04_matrix_mean.csv) · [Hasil per seed](out_p8_04/p8_04_per_seed.csv) · [Seluruh kontras](out_p8_04/p8_04_contrasts.csv)

## p8_05 — Replay lokal dengan partisi acak dan non-IID

Pemilik data menyimpan 167/167/166 sampel per fase. Statistik normalisasi, validasi, estimasi Fisher dan pengujian dilakukan per subklien. Partisi local_skew mengalokasikan kelas normal 55/30/15 persen dan kelas serangan 15/30/55 persen. Beberapa aspek berubah bersamaan dibanding p8_04. Jangan menafsirkan selisih antarnotebook sebagai efek lokasi buffer saja.

### local_iid · 100%

| Metode | Mean MCC | Fase terlemah | Klien terlemah | BWT | MCC baru | Retensi |
| --- | --- | --- | --- | --- | --- | --- |
| FCL-PerCal | 0.7586 | 0.5326 | 0.7398 | -0.0605 | 0.8927 | 0.7139 |
| FCL-noCal | 0.7257 | 0.4177 | 0.7208 | -0.0493 | 0.8878 | 0.6717 |
| FedReplay | 0.7274 | 0.4183 | 0.7253 | -0.0474 | 0.8869 | 0.6742 |
| FedReplay+Cal | 0.7604 | 0.5352 | 0.7446 | -0.0617 | 0.8910 | 0.7169 |

Selisih FCL-PerCal dikurangi pembanding, dengan interval 95% per kontras.

| Pembanding | Mean MCC | Fase terlemah | MCC baru | Retensi |
| --- | --- | --- | --- | --- |
| FCL-noCal | +0.0329 [+0.0136, +0.0521] | +0.1148 [+0.0423, +0.1873] | +0.0049 [-0.0121, +0.0219] | +0.0422 [+0.0143, +0.0701] |
| FedReplay | +0.0312 [+0.0040, +0.0584] | +0.1142 [+0.0334, +0.1951] | +0.0058 [-0.0202, +0.0318] | +0.0397 [+0.0078, +0.0715] |
| FedReplay+Cal | -0.0019 [-0.0192, +0.0154] | -0.0026 [-0.0564, +0.0512] | +0.0017 [-0.0072, +0.0106] | -0.0031 [-0.0245, +0.0183] |

### local_skew · 100%

| Metode | Mean MCC | Fase terlemah | Klien terlemah | BWT | MCC baru | Retensi |
| --- | --- | --- | --- | --- | --- | --- |
| FCL-PerCal | 0.7312 | 0.5376 | 0.6677 | -0.0609 | 0.8268 | 0.6994 |
| FCL-noCal | 0.6910 | 0.4237 | 0.6432 | -0.0126 | 0.8343 | 0.6432 |
| FedReplay | 0.6614 | 0.4448 | 0.5788 | -0.0165 | 0.8072 | 0.6128 |
| FedReplay+Cal | 0.7279 | 0.5328 | 0.6688 | -0.0595 | 0.8322 | 0.6931 |

Selisih FCL-PerCal dikurangi pembanding, dengan interval 95% per kontras.

| Pembanding | Mean MCC | Fase terlemah | MCC baru | Retensi |
| --- | --- | --- | --- | --- |
| FCL-noCal | +0.0402 [+0.0217, +0.0588] | +0.1138 [+0.0597, +0.1680] | -0.0075 [-0.0298, +0.0148] | +0.0561 [+0.0348, +0.0775] |
| FedReplay | +0.0698 [+0.0412, +0.0984] | +0.0927 [+0.0128, +0.1727] | +0.0196 [-0.0082, +0.0474] | +0.0865 [+0.0530, +0.1200] |
| FedReplay+Cal | +0.0033 [-0.0043, +0.0109] | +0.0048 [-0.0155, +0.0250] | -0.0054 [-0.0166, +0.0058] | +0.0062 [-0.0040, +0.0165] |

[Notebook](p8_05.ipynb) · [Matriks setiap tahap](out_p8_05/p8_05_matrix_mean.csv) · [Hasil per seed](out_p8_05/p8_05_per_seed.csv) · [Seluruh kontras](out_p8_05/p8_05_contrasts.csv)

## p8_06 — Anggaran label yang sama untuk domain terakhir

Pada 1% ada 109 baris latih + 12 validasi. Pada 5% ada 546 latih + 61 validasi. Pada 100% ada 10.930 latih + 1.215 validasi. Fraksi dipilih secara berstrata sebelum normalisasi. Pada 1%, satu dari tiga subklien per seed hanya memiliki satu kelas di validasi dan kembali ke ambang 0,5. Central-Replay+Cal menggabungkan data yang dinormalisasi per klien dan buffer lokal, lalu melatih satu model. Jumlah contoh per epoch setara, tetapi jumlah pembaruan Adam dapat berbeda. Hasil 100% lokal yang sama dengan p8_05 merupakan kontrol replikasi, bukan seed tambahan.

### local_iid · 1%

| Metode | Mean MCC | Fase terlemah | Klien terlemah | BWT | MCC baru | Retensi |
| --- | --- | --- | --- | --- | --- | --- |
| Central-Replay+Cal | 0.7201 | 0.5032 | 0.6958 | -0.0431 | 0.6721 | 0.7361 |
| FCL-PerCal | 0.6972 | 0.4979 | 0.6669 | -0.0539 | 0.6274 | 0.7204 |
| FCL-noCal | 0.6830 | 0.4365 | 0.6595 | -0.0232 | 0.6387 | 0.6977 |
| FedReplay | 0.6712 | 0.4330 | 0.6480 | -0.0230 | 0.5891 | 0.6986 |
| FedReplay+Cal | 0.7041 | 0.5160 | 0.6759 | -0.0508 | 0.6328 | 0.7279 |

Selisih FCL-PerCal dikurangi pembanding, dengan interval 95% per kontras.

| Pembanding | Mean MCC | Fase terlemah | MCC baru | Retensi |
| --- | --- | --- | --- | --- |
| Central-Replay+Cal | -0.0229 [-0.0380, -0.0079] | -0.0053 [-0.0704, +0.0597] | -0.0447 [-0.0801, -0.0092] | -0.0157 [-0.0389, +0.0076] |
| FCL-noCal | +0.0142 [-0.0140, +0.0424] | +0.0614 [+0.0284, +0.0944] | -0.0112 [-0.1139, +0.0915] | +0.0227 [+0.0146, +0.0308] |
| FedReplay | +0.0259 [+0.0004, +0.0515] | +0.0649 [+0.0358, +0.0940] | +0.0384 [-0.0620, +0.1387] | +0.0218 [+0.0133, +0.0303] |
| FedReplay+Cal | -0.0070 [-0.0169, +0.0030] | -0.0181 [-0.0776, +0.0414] | -0.0053 [-0.0548, +0.0442] | -0.0075 [-0.0245, +0.0095] |

### local_iid · 5%

| Metode | Mean MCC | Fase terlemah | Klien terlemah | BWT | MCC baru | Retensi |
| --- | --- | --- | --- | --- | --- | --- |
| Central-Replay+Cal | 0.7440 | 0.4906 | 0.7359 | -0.0512 | 0.7919 | 0.7280 |
| FCL-PerCal | 0.7184 | 0.5047 | 0.6893 | -0.0624 | 0.7377 | 0.7120 |
| FCL-noCal | 0.7130 | 0.4489 | 0.7070 | -0.0306 | 0.7808 | 0.6904 |
| FedReplay | 0.7144 | 0.4559 | 0.7098 | -0.0288 | 0.7791 | 0.6928 |
| FedReplay+Cal | 0.7189 | 0.4929 | 0.6950 | -0.0681 | 0.7436 | 0.7106 |

Selisih FCL-PerCal dikurangi pembanding, dengan interval 95% per kontras.

| Pembanding | Mean MCC | Fase terlemah | MCC baru | Retensi |
| --- | --- | --- | --- | --- |
| Central-Replay+Cal | -0.0255 [-0.0360, -0.0150] | +0.0141 [-0.0412, +0.0694] | -0.0542 [-0.0941, -0.0143] | -0.0160 [-0.0347, +0.0027] |
| FCL-noCal | +0.0055 [-0.0064, +0.0173] | +0.0558 [+0.0067, +0.1049] | -0.0431 [-0.0730, -0.0132] | +0.0216 [+0.0048, +0.0385] |
| FedReplay | +0.0040 [-0.0097, +0.0177] | +0.0488 [-0.0019, +0.0995] | -0.0413 [-0.0673, -0.0154] | +0.0191 [-0.0017, +0.0400] |
| FedReplay+Cal | -0.0004 [-0.0138, +0.0129] | +0.0117 [-0.0342, +0.0577] | -0.0059 [-0.0118, -0.0001] | +0.0014 [-0.0146, +0.0174] |

### local_iid · 100%

| Metode | Mean MCC | Fase terlemah | Klien terlemah | BWT | MCC baru | Retensi |
| --- | --- | --- | --- | --- | --- | --- |
| Central-Replay+Cal | 0.7731 | 0.5288 | 0.7576 | -0.0440 | 0.8871 | 0.7351 |
| FCL-PerCal | 0.7586 | 0.5326 | 0.7398 | -0.0605 | 0.8927 | 0.7139 |
| FCL-noCal | 0.7257 | 0.4177 | 0.7208 | -0.0493 | 0.8878 | 0.6717 |
| FedReplay | 0.7274 | 0.4183 | 0.7253 | -0.0474 | 0.8869 | 0.6742 |
| FedReplay+Cal | 0.7604 | 0.5352 | 0.7446 | -0.0617 | 0.8910 | 0.7169 |

Selisih FCL-PerCal dikurangi pembanding, dengan interval 95% per kontras.

| Pembanding | Mean MCC | Fase terlemah | MCC baru | Retensi |
| --- | --- | --- | --- | --- |
| Central-Replay+Cal | -0.0146 [-0.0384, +0.0092] | +0.0038 [-0.0766, +0.0842] | +0.0055 [-0.0135, +0.0246] | -0.0213 [-0.0531, +0.0105] |
| FCL-noCal | +0.0329 [+0.0136, +0.0521] | +0.1148 [+0.0423, +0.1873] | +0.0049 [-0.0121, +0.0219] | +0.0422 [+0.0143, +0.0701] |
| FedReplay | +0.0312 [+0.0040, +0.0584] | +0.1142 [+0.0334, +0.1951] | +0.0058 [-0.0202, +0.0318] | +0.0397 [+0.0078, +0.0715] |
| FedReplay+Cal | -0.0019 [-0.0192, +0.0154] | -0.0026 [-0.0564, +0.0512] | +0.0017 [-0.0072, +0.0106] | -0.0031 [-0.0245, +0.0183] |

[Notebook](p8_06.ipynb) · [Matriks setiap tahap](out_p8_06/p8_06_matrix_mean.csv) · [Hasil per seed](out_p8_06/p8_06_per_seed.csv) · [Seluruh kontras](out_p8_06/p8_06_contrasts.csv)
