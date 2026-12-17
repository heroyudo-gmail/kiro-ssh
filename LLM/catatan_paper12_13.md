# Author Notes for Papers 12 and 13
Prioritas berikutnya adalah validasi lintas hari dengan kebijakan beku. Panel representatif dengan bukti setara diperlukan jika cakupan RQ2 diperluas kembali ke pergeseran batas maksimum. Validasi cloud dan kalibrasi simulator menyusul ketika pekerjaan eksternal dimulai. Tahap akhir mencakup audit referensi, finalisasi gambar dan penulisan bahasa Inggris.
**Khusus penulis. Seluruh file ini berada di luar naskah jurnal.**

Kedua artikel masih berupa draf studi empiris. Paper 12 telah mencakup simulasi utama dan audit tambahan. RQ1–RQ4 di masing-masing artikel adalah pertanyaan khusus studi tersebut. Kode RQ pada disertasi merujuk pada empat pertanyaan di [naskah proposal](Naskah.md).

Kedua uji awal memakai 366 ID aliran yang sama. Dalam naskah akhir, jelaskan penggunaan ulang data dan rujuk studi pendamping sesuai status publikasinya. Jangan menjumlahkan keduanya menjadi 732 pengamatan independen. Target Q1 adalah sasaran publikasi. Urutan penulis, afiliasi, penulis korespondensi, pendanaan, dan pernyataan ketersediaan data perlu dikonfirmasi sebelum pengiriman.

## [Paper 12](paper12.md)

**Paper 12 · T5 — Risk-Based Autonomous Decision Making**

**Status** — Revisi kelima. Sasaran utama adalah kerangka pengukuran batas otonomi. Judul dipertahankan. Hasil belum membuktikan perubahan batas maksimum oleh LLM pada trafik representatif atau keamanan layanan nyata.

Dalam [disertasi](roadmap_disertasi.md), Paper 12 menghubungkan analisis bukti dengan kewenangan respons lokal. Nomor RQ berikut khusus untuk Paper 12.

### Follow-up for the Promotor

| RQ | Estimasi reviewer | Bagian yang disarankan | Pesan utama |
|---|---:|---|---|
| RQ1 | 98% | 3.7–3.8, Tabel 5–6, Gambar 1 | B4 dapat lolos dengan penyaring batas atas. B9 tidak unggul di semua kondisi |
| RQ2 | 72% | 5.5, Tabel 8–9 | Nilai mengacu pada RQ lama. RQ baru membandingkan kerugian, gangguan dan jumlah tinjauan pada ambang tetap untuk 366 aliran terpilih |
| RQ3 | 94% | 5.4 dan 5.6, Tabel 7 dan 10–11, Gambar 2 | Margin rata-rata B9 turun dari +12,80% menjadi −29,79% saat kondisi berubah bersamaan |
| RQ4 | 90% | 5.7, Tabel 12–15, Gambar 3 | Kalibrasi menurunkan kerugian. Pencarian ulang B4, B6 dan B9 pada satu hari CIC juga tidak menemukan ambang layak |

**Nilai reviewer revisi keempat sebesar 91/100** (sebelumnya 88). Estimasi RQ di atas juga berasal dari revisi keempat. Revisi kelima belum dinilai. Status simulatif *Major Revision*. JISA tetap sasaran utama dan Computers & Security alternatif.

| Komponen | Skor revisi 4 |
|---|---:|
| Signifikansi | 10/10 |
| Kebaruan | 14/15 |
| Kajian terdahulu | 9/10 |
| Formulasi matematis | 15/15 |
| Metodologi | 15/15 |
| Eksperimen | 13/15 |
| Statistik | 9/10 |
| Validasi operasional | 1/5 |
| Penulisan dan reproduksibilitas | 5/5 |
| **Total** | **91/100** |

**Dua pencarian terpisah.** Tabel 9 menguji 404 kandidat pada subsampel 122 aliran panel LLM. Tabel 15 melaporkan 1.212 kombinasi nominal pada 20.000 aliran CIC. D3 dan D4 berbagi 101 hasil B6. Kedua pencarian tidak menemukan kandidat layak. Kesimpulan terbatas pada kisi dan data masing-masing.

**Urutan reproduksi tambahan.** Dari akar proyek, setelah skrip 10, 14 dan 15 selesai, jalankan skrip berikut.

1. [l12_19_feasibility.py](notebook12/l12_19_feasibility.py) menghasilkan [Gambar 2](figure12/l12_19_feasibility.png) dan [frekuensi pelanggaran](notebook12/out_l12_10/stress_limits.csv).
2. [l12_20_review.py](notebook12/l12_20_review.py) menghasilkan [margin](notebook12/out_l12_20/margin.csv), [pembanding kalibrasi](notebook12/out_l12_20/calibration.csv), [diagnosis panel](notebook12/out_l12_20/panel.csv) dan [pencarian ulang B9](notebook12/out_l12_20/target_b9.csv).
3. [l12_21_synthesis.py](notebook12/l12_21_synthesis.py) menghasilkan [Gambar 3](figure12/l12_21_reliability.png) dan [interaksi kerugian per benih](notebook12/out_l12_20/interaction.csv).
4. [l12_23_validation.py](notebook12/l12_23_validation.py) memanggil [audit ROC-AUC](notebook12/l12_22_auc_audit.py) dan menghasilkan [peringkat](notebook12/out_l12_22/ranking.csv), [distribusi kelas](notebook12/out_l12_22/classes.csv), [sensitivitas](notebook12/out_l12_23/local.csv) dan [pencarian CIC](notebook12/out_l12_23/target.csv). Hasil per ulangan tambahan tersimpan di local_runs.npz dan target_runs.npz pada direktori out_l12_23.

Bagian 2.7 menambahkan sumber metodologis [67]–[73]. Identitas publikasi perlu diseragamkan lagi sebelum pengiriman. Audit lengkap seluruh sumber belum dilakukan. Rincian pemeriksaan ada di [laporan audit](audit_review_paper12.md).

### Experiment Checklist

| ID | Status setelah revisi | Bukti atau pekerjaan berikutnya |
|---|---|---|
| EXP-01 | Teruji pada panel | B10 dibandingkan dengan B9 dan B3 pada skor tersimpan |
| EXP-02 | Sebagian | Empat keluarga dicari pada panel. Diperlukan data representatif terpisah untuk mengukur selisih batas |
| EXP-03 | Sebagian | Audit pengenal tersedia. Uji masukan setara dan verifikasi klaim masih tertunda |
| EXP-04 | Tertunda | Dua hari CIC tambahan dengan waktu dan asal yang jelas |
| EXP-05 | Sebagian | Checksum, kecocokan fitur dan pemetaan diperiksa. Verifikasi pemisahan sesi dan asal berkas masih terbuka |
| EXP-06 | Teruji dalam simulasi | Dua bobot dampak, durasi kumulatif per aliran dan kesalahan analis |
| EXP-07 | Teruji | Pemilihan berdasarkan batas atas risiko di Tabel 6 |
| EXP-08 | Teruji | D3 memakai adaptasi sembilan fitur. Kesetaraan pencatat masih perlu dikaji |
| EXP-09 | Rancangan | Enam skenario pada Tabel 16 |
| EXP-10 | Tertunda | Kalibrasi ulang parameter biaya dan durasi setelah pengukuran |
| EXP-11 | Tertunda | Data sesi, insiden, waktu henti dan permintaan gagal |
| EXP-12 | Opsional | Dua model dengan versi dan instruksi tercatat |
| EXP-13 | Sebagian | B11 sudah diuji. Pengendali kewenangan masih berupa usulan lanjutan |
| EXP-14 | Sebagian | Pemeriksaan lokal tersedia. Audit isi tiap referensi dan reproduksi independen belum selesai |

Urutan kerja berikutnya mengikuti ketergantungan data. Dahulukan penyiapan panel dengan bukti setara serta pengujian lintas hari. Validasi cloud dan kalibrasi simulator menyusul ketika pekerjaan eksternal dimulai. Tahap terakhir mencakup audit, finalisasi gambar dan penulisan bahasa Inggris. Perkiraan lima minggu dari reviewer bergantung pada ketersediaan data dan infrastruktur.

Dalam disertasi, Paper 12 menghubungkan deteksi dan analisis bukti dengan batas kewenangan keputusan lokal pada tema kelima. Pelaksanaan tindakan, pembatalan dan pengujian pengendali kewenangan dapat diteruskan pada tema keenam tanpa memperluas klaim Paper 12.

### Third Review and Local Replication

Bagian 3.10–3.12 memuat perubahan rumus, Bagian 4.3–4.5 protokol tambahan, dan Tabel 6–9 serta 12–15 hasilnya. Tabel 16 hanya rencana. Hasil lokal cukup untuk membahas desain dengan promotor. Klaim manfaat LLM atau keamanan di lingkungan produksi belum didukung.

| Masukan | Hasil atau batasan |
|---|---|
| MC1 | B10 menurunkan kerugian terhadap B3 dan menaikkannya terhadap B9. Semua kandidat pada pencarian panel gagal. Selisih batas maksimum tidak terdefinisi. |
| MC2 | B11 memperhitungkan kapasitas saat ini. Pada lonjakan, 200 dari 200 ulangan masih gagal. |
| MC3 | D3 mengadaptasi pemetaan sembilan fitur, dengan laju per arah dihitung ulang. D4 hanya mengganti kalibrator. ECE turun tetapi deteksi belum pulih. |
| MC4 | Bagian 6.5 menjelaskan rancangan pengendali kewenangan. Belum ada uji intervensi pengendali. |
| MC5 | Bagian 6.6 menjabarkan enam skenario cloud tanpa mengikat penyedia. Belum dijalankan. |
| MC6 | Pemeriksaan berpasangan pada benih 9000–9199 sudah dilakukan. Hari dan sesi independen tetap dibutuhkan. |
| MC7 | Dua bobot dampak dan penalti gangguan akibat kesalahan analis sudah diuji. Satu menit-aliran tidak identik dengan satu menit waktu henti layanan. |
| MC8 | Audit pengenal SHAP dan CVE tersedia. Ablasi konteks, verifikasi makna klaim, biaya aktual dan dua model memerlukan keluaran baru. |

Jalankan skrip berikut dari folder LLM/notebook12 setelah skrip 10 dan 11. Gunakan Python yang sama dengan tahap sebelumnya. Seluruhnya membaca data lokal.

1. [l12_14_transfer.py](notebook12/l12_14_transfer.py) menghasilkan [seleksi](notebook12/out_l12_14/selection.csv), [transfer](notebook12/out_l12_14/transfer.csv), indeks adaptasi dan ringkasan skala. Gunakan nomor parameter dibagi 100 pada kolom i.
2. [l12_15_b10.py](notebook12/l12_15_b10.py) menghasilkan [efek berpasangan](notebook12/out_l12_14/paired_effects.csv) dan [hasil pencarian panel](notebook12/out_l12_14/panel_selected.csv). Pengambilan ulang 122 aliran bersifat sintetis, bukan tambahan kejadian independen.
3. [l12_16_capacity.py](notebook12/l12_16_capacity.py) menghasilkan [perbandingan B9 dan B11](notebook12/out_l12_14/capacity.csv) dan menguji penalti kesalahan analis.
4. [l12_17_mapping.py](notebook12/l12_17_mapping.py) memeriksa [kontribusi kelompok fitur](notebook12/out_l12_14/mapping.csv) dan reproduksi probabilitas D1 serta D2.
5. [l12_18_evidence.py](notebook12/l12_18_evidence.py) mengaudit [pengenal yang dikutip](notebook12/out_l12_14/evidence.csv).

Prioritas data berikutnya mencakup trafik hari lain dengan identitas sesi, panel representatif yang terpisah untuk kalibrasi dan pemilihan serta pengujian, dan keluaran dua model dengan konteks yang dikendalikan. Sebelum pengukuran eksternal, sepakati kriteria pemulihan dan bobot biaya bersama promotor.

### Second Review and Local Replication

Baca Bagian 3.7–3.11, 4.3–4.5 dan 5.2–5.7 terlebih dahulu. Pada analisis risiko gabungan, D1–B9 mencapai 89,63% pada pemeriksaan kondisi dasar dengan nol pelanggaran dari 200 ulangan. Batas atas 1,49% hanya berlaku pada pengacakan simulator. D2–B6 mencapai 92,08% tetapi juga gagal pada uji transfer. [Peta kelayakan](figure12/l12_12_map.png) menggunakan kelompok benih tersendiri.

Jalankan skrip berurutan dengan Python di folder LLM/notebook12 menggunakan versi pada [manifest](notebook12/out_l12_09/versions.csv) ditambah Numba 0.65.1. Tidak diperlukan akses API.

1. [l12_09_review_audit.py](notebook12/l12_09_review_audit.py) memeriksa [checksum UNSW](notebook12/out_l12_09/local_files.csv) dan [tumpang tindih fitur](notebook12/out_l12_09/overlap.csv). Asal resmi berkas masih perlu verifikasi.
2. [l12_10_joint.py](notebook12/l12_10_joint.py) menghasilkan [hasil D1](notebook12/out_l12_10/D1_fixed.csv), [hasil D2](notebook12/out_l12_10/D2_fixed.csv) dan [checksum CIC](notebook12/out_l12_10/cic_sha256.txt). Kolom i dibagi 100 untuk memperoleh parameter. Kolom set_hit hanya bermakna untuk B6 dan conformal05.
3. [l12_11_panel.py](notebook12/l12_11_panel.py) membaca keluaran tersimpan. Prompt ada di l12_03.ipynb. Versi model saat inferensi tidak dipastikan dari nama berkas. Estimasi biaya satu panggilan belum dikalibrasi. Lihat [hasil panel](notebook12/out_l12_10/panel_runs.csv).
4. [l12_12_map.py](notebook12/l12_12_map.py) menggambar peta. Sel kosong pada [CSV](notebook12/out_l12_10/map.csv) berarti tidak ada kandidat saat pencarian.
5. [l12_13_checks.py](notebook12/l12_13_checks.py) memeriksa hasil dan menghitung [efek berpasangan](notebook12/out_l12_10/B9_minus_B4.csv).

Dua pertanyaan untuk promotor adalah apakah parameter skenario layanan cukup representatif dan apakah perluasan fitur D2 perlu diganti dengan pemetaan yang lebih ketat. Kinerja D2 pada CIC memburuk tajam. Panel LLM menguji efek perubahan skor dan ambang tetap. Untuk mengukur selisih batas teroptimasi, masih diperlukan bukti yang setara dan dua sampel independen.

### Reading the Initial Results

Tabel 4 dan A1 menyajikan detektor tiga fitur dan simulasi awal. B4 mencapai 91,79% saat pemilihan, lalu gagal memenuhi kendala gangguan pada kedua pengujian. Tabel B1 menguji pemeringkatan secara terpisah. E4 dan E5 memberikan NDCG@20 yang sama ketika komponen lain dipertahankan.

Jalankan dari akar proyek secara berurutan.

1. `py LLM/notebook12/l12_06_boundary.py` untuk simulasi, pemilihan dan transfer.
2. `py LLM/notebook12/l12_07_stability.py` untuk frekuensi pelanggaran dan pemeriksaan kepekaan ambang.
3. `py LLM/notebook12/l12_08_loss.py` untuk sensitivitas biaya pada Bagian A.3. Lihat [hasil per tarif](notebook12/out_l12_06/cost_sensitivity.csv). Tarif 8 tidak menghasilkan kandidat layak sehingga tidak ada baris pengujian untuk tarif itu.

Tarif, waktu layanan dan dampak tindakan adalah asumsi sintetis. Hasil ini belum mengukur kerugian bisnis aktual.

- [Keluaran detektor sebelumnya](notebook11/), [perhitungan risiko](notebook12/l12_03.ipynb), dan [evaluasi pemeringkatan](notebook12/l12_04.ipynb).
- [Ringkasan lokal](notebook12/out_l12_04/l12_04_summary_gemini.json) dan [data per aliran](notebook12/out_l12_03/results_366_gemini.jsonl).
- Simpan konfigurasi dan hasil pemilihan kebijakan untuk Paper 13. Periksa kembali kelayakan pada setiap klien.

### Reviewer Follow-up

Ulasan simulatif menilai potensi topik 90/100 dan kesiapan naskah 48/100 sebelum revisi. Rekomendasinya *Reject — Encourage Resubmission*. Ini masukan kerja internal, bukan keputusan jurnal. JISA dan Computers & Security merupakan kandidat yang disarankan. Periksa kembali indeks, kategori, dan tahun kuartil menjelang pengiriman.

- Tabel 1 membandingkan pendekatan metodologis yang relevan. Referensi [66] mengikuti edisi Maret 2027 yang sudah tercantum pada laman penerbit.
- Tabel B2 menggunakan skor XGBoost tersimpan pada 82.332 aliran. Tabel B3 memakai 366 aliran dari himpunan yang sama. Jalankan `py LLM/notebook12/l12_05_coverage.py` dari akar repositori untuk memeriksa kedua tabel tanpa API. Skrip mencetak semua kuota termasuk baris tambahan yang tidak ditampilkan pada Tabel B3.
- Pada panel 366 aliran, biaya kesalahan XGBoost adalah 86 + 3r, sedangkan biaya fusi 57 + 21r. Titik impas 29/18 berlaku hanya pada panel ini sebelum biaya tinjauan dan inferensi.
- Hindari menyebut 80% sebagai batas otonomi. Itu proporsi aliran yang tetap diklasifikasikan setelah pemilihan kasus secara retrospektif. Kapasitas analis dan dampak layanan hanya dimodelkan dalam simulasi terpisah.

### Reviewer Scorecard and Novelty

Skor simulatif sebelum revisi, skala 0–10. Relevansi topik 9,5, potensi kebaruan 8,5, celah riset 7,5, pendahuluan 8,0, kajian pustaka 7,5, metode 7,0, formulasi matematis 4,5, kontribusi LLM 3,5, eksperimen 3,0, validasi lintas dataset 2,0, statistik 2,0, dan reproduksibilitas 3,0. Belum ada penilaian ulang. Istilah Level 5 mengikuti masukan reviewer dan tidak digunakan sebagai skala baku di artikel.

| Usulan kontribusi | Lokasi | Bukti yang masih dibutuhkan |
|---|---|---|
| Batas otonomi dengan tiga kendala | 3.7–3.8 dan 3.11, RQ1 | Konfirmasi pada skenario biaya dan layanan yang disepakati |
| Dampak tambahan LLM | 3.9, RQ2 | Selisih batas B3–B4 dan kelayakan keduanya pada pengujian |
| Keandalan keputusan | 3.4–3.6 dan 3.10, RQ3 | Audit mutu bukti dan perilaku saat rekomendasi tidak tersedia |
| Transfer kebijakan | 3.8, RQ4 | Pengulangan lintas hari dan domain independen |

Tabel B4 dapat direplikasi dari akar repositori dengan `py LLM/notebook12/l12_05_paired.py` (Python 3.14, NumPy 2.4.6). Masukan lokal `results_366_gemini.jsonl` memiliki SHA-256 `adeb36b060aeb90c834c2bf837b594a96b84614d9a275c482e0ca8cdb60e25c8`. Skrip mempertahankan 12 strata dan pasangan antarmetode. Interval tidak mengukur variasi lintas jaringan. Perbandingan XGBoost dengan fusi belum mengisolasi efek LLM pada batas otonomi.

### Priorities Before Submission

1. Periksa asal pembagian data UNSW-NB15, duplikasi lintas berkas, skor seri, dan alasan kesalahan nol pada cakupan 50%. Pastikan hasil lintas hari hanya diklaim jika waktu kejadian tersedia.
2. Validasi biaya, pemulihan dan waktu pemeriksaan dengan data layanan yang dapat dipertanggungjawabkan.
3. Lengkapi pengujian B3 dan B4 pada pemilihan dan pengujian terpisah dengan akses bukti setara.
4. Ulangi uji transfer pada hari lain dengan ambang beku. Audit referensi sebelum pengiriman.

### Open Research Tasks

- [ ] Periksa apakah ID hasil inferensi Paper 11 dapat dipasangkan dengan seluruh aliran uji.
- [ ] Tentukan sumber konteks aset, biaya respons dan kapasitas analis bersama promotor.
- [ ] Pilih model lokal dan model pembanding yang dapat direplikasi.
- [ ] Verifikasi literatur dan perbedaan metode sebelum menyatakan kebaruan.

**Scope Relative to [Paper 13](paper13.md)** — Seluruh keputusan di sini memakai informasi satu organisasi. Manfaat pertukaran bukti antarklien diuji secara terpisah.

**Research Notes** — [Judul 1 dan 2](referensi/judul.md), [survei LLM](referensi/llm_survey.md), [integrasi LLM dan IDS](referensi/referensi2.md).

## [Paper 13](paper13.md)

**Paper 13 · T6 — Autonomous Mitigation and Recovery**

**Target minimal 90 tercapai.** Nilai keseluruhan dari promotor meningkat dari 76 menjadi 88 lalu **92/100**. Penulis menjeda revisi setelah ulasan ketiga. Simulasi keputusan reviewer tetap *Major Revision*. Proyeksi 96–97/100 setelah revisi akhir merupakan estimasi subjektif kesiapan ilmiah. [Paket promotor](paper13_review_r3.zip) dan [paket reproduksi](paper13_reproduction_r3.zip).

Judul dipertahankan. Tabel 15 memakai 100 partisi lama. Tabel 18 memakai audit baru terhadap 20 partisi awal dan sidik terpisah untuk sertifikasi dan evaluasi akhir. Angka kelulusannya tidak dapat dibandingkan langsung.

| Komponen | Pertama | Kedua | Ketiga | Maksimum |
|---|---:|---:|---:|---:|
| Signifikansi | 9,5 | 9,6 | 9,7 | 10 |
| Kebaruan | 12 | 13,7 | 14,0 | 15 |
| State of the art | 8 | 8,4 | 9,0 | 10 |
| Formulasi matematis | 12 | 13,7 | 14,3 | 15 |
| Metodologi | 12 | 13,5 | 14,1 | 15 |
| Eksperimen | 11 | 13,5 | 14,3 | 15 |
| Statistik | 7 | 8,8 | 9,3 | 10 |
| Validasi operasional | 1 | 1,8 | 2,0 | 5 |
| Penulisan dan reproduksi | 4 | 4,4 | 4,7 | 5 |
| **Jumlah berbobot** | **76,5** | **87,4** | **91,4** | **100** |

Promotor menetapkan nilai keseluruhan 92/100 untuk Paper 13(2). Jumlah komponen berbobot mencapai 91,4/100. Generalisasi lintas jaringan mendapat 85/100 dalam penilaian terpisah. Validasi operasional nyata mendapat nilai terendah, 40/100.

### Reading the Results

Paper 12 mengukur cakupan keputusan otomatis. Paper 13 mengukur seberapa sering bukti mitra boleh mengubah tindakan setelah federasi. Lima RQ artikel ini tidak mengubah empat RQ disertasi. Kaitan dengan tema keenam terletak pada konsekuensi mitigasi dan pemulihan simulasi.

- **RQ1 dan RQ5.** Tabel 6 dan 10–12 menunjukkan bahwa interaksi bergantung pada profil biaya dan komposisi federasi. Jangan menyatakan bahwa kolaborasi selalu merugikan.
- **RQ2.** Tabel 13–14 membandingkan gerbang dengan fusi langsung dan detektor tanpa laporan. Gerbang membantu dibandingkan fusi langsung, tetapi gagal mengungguli detektor saja pada transfer.
- **RQ3 dan RQ4.** Gambar 3 serta Tabel 15 membedakan kebijakan aktif dan kembali ke F1. Dari 100 pembagian tambahan, 56 aktif. Sebanyak 48 kebijakan aktif lolos di UNSW dan empat di CIC. Durasi sintetis tidak mengukur pemulihan infrastruktur.
- **Pilot lama.** [Arsip 366 keputusan](notebook13/out_l13_02/decisions_366_gemini.jsonl) tetap tersedia di luar naskah. Keberhasilan penguraian hanya 99/140 pada aliran normal dan 31/226 pada serangan. Penyebab kegagalan belum dapat dibedakan. Eksperimen utama tidak memanggil LLM.

### First Review Checklist

| ID | Status revisi kedua |
|---|---|
| EXP-01 | Logistik lokal, FedAvg dan terpusat, metrik dan MCC terburuk pada Tabel 10. Kurva konvergensi dan XGBoost lokal belum tersedia. |
| EXP-02 | Seluruh 24 permutasi biaya selesai. |
| EXP-03 | MLP lokal, FedAvg dan FedProx selesai untuk kontras faktorial. |
| EXP-04 | Gerbang berdasarkan riwayat penerima dan ketidakpastian manfaat. Kompatibilitas domain langsung belum diukur. |
| EXP-05 | Batas kolaborasi, pemeriksaan beku dan CVaR selesai untuk empat kebijakan logistik. |
| EXP-06 | Federasi campuran dua dataset. CIC2017 belum tersedia sebagai data mentah yang dapat dipetakan. |
| EXP-07 | Uji utama satu hari dan uji tambahan pada korpus CIC multi-hari. Agregasi lintas hari belum menggantikan validasi per hari independen. |
| EXP-08–10 | Sebagian. Fusi seragam, berbobot dan tersaring serta kontrol asal dan usia. Median, stacking, skenario kepercayaan tambahan serta 8–16 klien belum diuji. |
| EXP-11–13 | Model keadaan layanan, AWS dan pengukuran komunikasi aktual masih terbuka. |
| EXP-14 | Dikeluarkan dari naskah sesuai saran promotor. |

### Second Review Checklist

| ID | Pekerjaan revisi ketiga dan keterbatasan |
|---|---|
| EXP-15 | Sertifikasi per kandidat beku dan per skenario. Batas atas Clopper–Pearson dan batas bawah Cantelli berlaku bersyarat pada kumpulan empiris. |
| EXP-16 | Pengendali adaptif dan keras pada histogram skor yang sama. Risiko tambahan tetap ada pada transfer aktif. |
| EXP-17 | SFM-FedAvg dan XGBoost lokal. Uji belum mengulangi sertifikasi dengan SFM. |
| EXP-18 | Arah perubahan tindakan, Brier, ECE, informasi bersyarat diskret dengan koreksi permutasi. Belum membuktikan penyebab tunggal. |
| EXP-19 | Median, stacking logistik, gerbang belajar berbobot biaya dan oracle. Gerbang belajar unggul dalam manfaat UNSW. |
| EXP-20 | Bootstrap sepuluh blok jam pada 14 Februari. Berkas gabungan tidak memuat hari dan ID sesi. Dibutuhkan metadata untuk validasi temporal independen. |
| EXP-21 | Empat, delapan dan enam belas peserta dengan pelatihan ulang. Tidak mencakup semua kombinasi kualitas sumber. |
| EXP-22 | Sensitivitas untuk tiga toleransi risiko, empat batas kerugian dan tiga ukuran resampling. |
| EXP-23 | Ditunda sampai tahap eksternal. Belum ada hasil layanan nyata. |
| EXP-24 | Ukuran pesan aktual serta waktu serialisasi lokal. Belum ada latensi transportasi. |
| EXP-25 | SHA-256 empat sumber, versi lingkungan, pemeriksaan identitas aritmetis dan paket kode. Reproduksi independen dan audit bibliografi menyeluruh masih terbuka. |

Untuk promotor, soroti Tabel 18–20 dan Gambar 5. Bedakan manfaat terhadap F1 dari manfaat terhadap F3. Pada uji CIC satu hari, varian adaptif mengurangi kerugian tambahan tetapi belum melampaui F1. Pada CIC gabungan, rerata CVaR 24,18 tidak berarti semua pembagian lolos risiko.

### Reproduction

Gunakan data lokal sesuai [manifest](notebook13/out_l13_04/manifest.json). Jalankan dari akar proyek dengan NumPy, pandas, SciPy, scikit-learn, threadpoolctl Matplotlib dan XGBoost. Gunakan direktori keluaran baru untuk reproduksi penuh karena tahap 11 melanjutkan hasil per benih yang sudah ada.

```powershell
py LLM/notebook13/l13_04_factorial.py
py LLM/notebook13/l13_05_summary.py
py LLM/notebook13/l13_06_checks.py
py LLM/notebook13/l13_07_models.py
py LLM/notebook13/l13_08_recipient.py
py LLM/notebook13/l13_09_nonlinear.py
py LLM/notebook13/l13_10_review.py
py LLM/notebook13/l13_11_replication.py
py LLM/notebook13/l13_12_frontier_multiday.py
py LLM/notebook13/l13_13_decouple_mlp_boundary.py
py LLM/notebook13/l13_14_q1_figures.py
py LLM/notebook13/l13_15_certify.py
py LLM/notebook13/l13_16_adaptive.py
py LLM/notebook13/l13_17_sfm.py
py LLM/notebook13/l13_18_scale.py
py LLM/notebook13/l13_19_audit.py
py LLM/notebook13/l13_20_payload.py
```

[Hasil awal](notebook13/out_l13_04/outcomes.csv), [permutasi](notebook13/out_l13_07/permutations.csv), [kebijakan beku](notebook13/out_l13_07/frozen.csv), [MLP](notebook13/out_l13_07/mlp.csv), [replikasi](notebook13/out_l13_07/replication.csv), [uji Holm](notebook13/out_l13_07/replication_holm.csv). Nama mean_gate dan strict mewakili margin 0 dan 0,5. Paket reproduksi tidak menyertakan trafik mentah, cache atau arsip LLM. Audit isi dan metadata 68 referensi tetap terbuka.

Berkas CIC tambahan berada di LLM/data/cic2018/cic2018_test.csv.gz. [Manifest audit](notebook13/out_l13_15/audit.json), [hasil sertifikasi](notebook13/out_l13_15/certification.csv), [perbandingan gerbang](notebook13/out_l13_15/benchmarks.csv), [SFM](notebook13/out_l13_15/sfm.csv), [blok jam](notebook13/out_l13_15/clock_blocks.csv), [skala](notebook13/out_l13_15/scale.csv) dan [pesan](notebook13/out_l13_15/payload.csv). Revisi ini menggunakan kembali keluaran tahap 04–13 dan menjalankan tahap 14–20. Referensi 65–68 berasal dari pustaka lokal Paper 12.

**Research Notes** — [Judul 1–4](referensi/judul.md), [pemetaan penelitian Level 2](referensi/referensi.md), [integrasi LLM dan IDS](referensi/referensi2.md), [daftar awal jurnal](referensi/daftar_jurnal.md).
