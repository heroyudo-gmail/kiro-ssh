# Rencana Penelitian Paper 7

**Judul Kerja:** *Cross-Dataset Federated Learning for Network Intrusion Detection: Evaluating Global and Local Models across Heterogeneous Clients*  
**Acuan utama** — [paper7.md](paper7.md)

**Berkas pendamping** — [LaTeX Inggris](paper7.tex), [LaTeX Indonesia](paper7id.tex), [Lampiran A dan B](paper7-supplementary.md)

## Cakupan naskah saat ini

Paper 7 menguji kapan model federatif lebih tepat daripada model lokal untuk deteksi intrusi lintas jaringan. Pelatihan melibatkan tiga klien, yaitu CIC-IDS2017, CSE-CIC-IDS2018, dan UNSW-NB15. CIC-DDoS2019 digunakan sebagai jaringan baru untuk evaluasi *zero-shot* dengan normalisasi tanpa label pada jaringan target.

Studi membandingkan FedAvg, FedProx, FedPer, Local-only, Local-routed, dan pelatihan terpusat. Evaluasi mencakup MCC gabungan, MCC per klien, dan MCC klien terendah. Eksperimen dua klien tersedia di lampiran.

## Rencana pengembangan

Bagian 1–5 menguraikan usulan eksperimen lanjutan. Jika CIC-DDoS2019 ikut dilatih sebagai klien keempat, hasilnya harus dilaporkan terpisah dari uji *zero-shot* di atas. SCAFFOLD dan FedNova juga merupakan usulan pembanding tambahan.

**Target Publikasi:**
* **Opsi Utama (Q2):** JOIV (*International Journal on Informatics Visualization*) — `https://joiv.org/index.php/joiv/index`
* **Opsi Alternatif (Q3):** JOIN (*Jurnal Online Informatika*, maks. 10 halaman) — `https://join.if.uinsgd.ac.id/index.php/join`

---

## 1. Fokus & Positioning Paper
* **Jenis Paper:** Studi evaluasi empiris dan protokol (*empirical evaluation & trade-off study*), **tanpa SFM** (Semantic Feature Mapping).
* **Pertanyaan Inti:** Sejauh mana model FL global mampu melayani klien-klien jaringan yang heterogen (beda distribusi & beda *feature extractor*), kapan model global mengorbankan klien tertentu, dan bagaimana perbandingannya melawan `Local-routed` dan `Centralized` serta strategi mitigasi ringan (*per-client threshold* / *aggregator* heterogen).
* **Target Kontribusi untuk Level Q2/Q3:**
  1. Evaluasi lintas-dataset **4 klien** dengan *pooled MCC*, *balanced pooled MCC*, *per-client MCC*, dan *min-client MCC*.
  2. Perbandingan adil **4 model FL global** (`FedAvg`, `FedProx`, `SCAFFOLD`, `FedNova`) terhadap `FedPer`, `Local-only`/`Local-best`, `Local-routed`, dan `Centralized`.
  3. Penutupan celah metodologi: *training-only median imputation*, konversi unit `duration`, ablasi tanpa fitur *proxy* (`F7` / `F74P`), serta deduplikasi & audit duplikat lintas-klien.
  4. Pengujian kapan FL unggul (skenario *few-label* / *unseen client*) serta solusi perbaikan klien lemah (**kalibrasi *threshold* per klien** berbasis validasi lokal).
  5. Visualisasi analitik lengkap (khususnya untuk JOIV Q2) dan perluasan Tabel SOTA terverifikasi *full-text* (tanpa `n.v.`).

---

## 2. Dataset (4 Klien Penuh — Opsi 2)

| Klien | Dataset | Ekstraktor | Fitur Asli / Selaras | Sumber Data | Catatan Khusus |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **Klien 1** | `CIC-IDS2017` | CICFlowMeter | 76 fitur | S3 / CSV mentah | Split 70/30 terstratifikasi, *cap* 100k latih |
| **Klien 2** | `CSE-CIC-IDS2018` | CICFlowMeter | 76 fitur | S3 / CSV mentah | Split 70/30 terstratifikasi, *cap* 100k latih |
| **Klien 3** | `CIC-DDoS2019` | CICFlowMeter | 76 fitur | `CICDDoS2019/data/cleaned_train.pkl` & `cleaned_test.pkl` | Official day-split; pertahankan **seluruh** baris `BENIGN` (`7.315` latih, `5.484` uji) lalu *subsample* serangan agar kelas normal tidak hilang |
| **Klien 4** | `UNSW-NB15` | Argus/Bro | 9 fitur inti | `unswnb-15/` / S3 | Official partition (`training-set`, `testing-set`) dengan *prior shift* |

**Jalur fitur yang diusulkan untuk diuji**
* `F9` (9 fitur inti bersama) dan `F7` (7 fitur inti tanpa 2 *proxy* `src_load`, `dst_load`).
* `F76P` (76 fitur *zero-padded* untuk UNSW + indikator klien), `F76` (tanpa indikator), dan `F74P` (tanpa 2 *proxy*).
* Varian satuan `duration` yang dikonversi seragam ke detik (`clean_u`) vs asli (`clean`).

---

## 3. Metode yang Dibandingkan

### A. Model FL Global (Fokus Utama — 1 Model Tunggal Tanpa Identitas Klien)
1. **FedAvg** — agregasi rata-rata berbobot ukuran data latih bersih.
2. **FedProx** — FedAvg + suku proksimal $\mu(w - w_g)$, $\mu \in \{0.01, 0.1\}$ dipilih lewat validasi.
3. **SCAFFOLD** — *control variates* untuk mengoreksi *client drift* pada klien heterogen.
4. **FedNova** — normalisasi langkah pembaruan lokal untuk mengatasi ketimpangan jumlah *batch* antar-klien (UNSW vs CIC).

### B. FL Terpersonalisasi & Kalibrasi
5. **FedPer** — lapisan pertama lokal per klien, lapisan sisanya dirata-ratakan (butuh identitas klien saat inferensi).
6. **Per-Client Threshold Calibration** *(analisis diagnostik/solusi)* — memilih *threshold* optimal per klien di *validation split* untuk mengatasi FNR tinggi pada klien lemah (seperti UNSW pada *threshold* 0.5).

### C. Baseline Non-FL
7. **Local-only / Local-best** — 1 model lokal dipaksakan ke seluruh klien.
8. **Local-routed** — tiap klien memakai model lokalnya sendiri untuk trafiknya sendiri (butuh identitas klien).
9. **Centralized** — batas atas dari penggabungan seluruh data latih (melanggar privasi).

*(Opsional penguat JOIV Q2: uji 1 arsitektur tambahan selain MLP $d\to128\to64\to1$, mis. 1D-CNN atau Residual MLP).*

---

## 4. Aturan Eksekusi Server (Maksimal 30 Menit & Anti-Hilang)
Menghindari masalah eksekusi sebelumnya (8 jam tanpa hasil karena loop NumPy CPU tunggal & upload S3 di akhir):
1. **Mesin Latih Cepat:** Ganti loop mini-batch NumPy berurutan menjadi **PyTorch (GPU jika tersedia, atau paralel multi-core CPU)** dengan logika matematika yang 100% identik (MLP $d\to128\to64\to1$, ReLU, BCE, Adam $\text{lr}=10^{-3}$, batch 256, reset momen Adam tiap awal *round*, 5 *seed*).
2. **Incremental S3 Checkpointing:** Simpan dan unggah CSV hasil **setiap selesai 1 *job*** `(variant, track, seed)`, bukan menunggu seluruh *loop* selesai.
3. **Time Guard Otomatis (25 Menit):** Skrip memantau waktu berjalan. Jika mencapai menit ke-25, eksekusi berhenti rapi, menghitung ringkasan dari hasil yang sudah terkumpul, dan mengunggahnya ke S3. Target total waktu di server **$\le 30$ menit**.
4. **Uji Kering Lokal:** Jalankan uji cepat (`FSFM_FAST=1`) sebelum eksekusi penuh di server.

---

## 5. Tahapan Pekerjaan

1. **Tahap 1 — Persiapan Data Bersih 4 Klien**
   * Konversi `CICDDoS2019/data/cleaned_train.pkl` & `cleaned_test.pkl` ke format partisi standar 76 fitur (buang 6 kolom non-76, pertahankan seluruh `BENIGN`).
   * Terapkan **training-only median imputation** pada seluruh klien (menutup cacat Step 4).
   * Jalankan deduplikasi eksak per klien dan **audit duplikat lintas-klien** (`CIC2017`, `CIC2018`, `CICDDoS2019`, `UNSW`).

2. **Tahap 2 — Penyusunan Skrip Cepat 4 Klien (< 30 Menit)**
   * Gabungkan logika `jI_01`, `jJ_01`, `jJ_02` + `SCAFFOLD` + `FedNova` + *per-client threshold calibration* ke pipeline PyTorch cepat dengan *checkpoint* S3 per *job* dan *time guard* 25 menit.
   * Tambahkan skenario pendukung: **few-label client** (mis. 1%, 5%, 10% data lokal) dan/atau **leave-one-dataset-out** (klien ke-4 *unseen*).

3. **Tahap 3 — Eksekusi di Server**
   * Eksekusi batch terukur ($\le 30$ menit per sesi) sesuai spesifikasi server (GPU/CPU).
   * Tarik semua CSV hasil dari S3 dan verifikasi angka serta uji statistik (koreksi Holm).

4. **Tahap 4 — Visualisasi & Pembaruan Naskah (`paper7.tex` & `paper7.md`)**
   * Buat grafik analitik baru: kurva konvergensi per *round*, distribusi skor / *threshold calibration* klien lemah (UNSW & CIC2019), serta kurva *few-label*.
   * Perluas **Tabel 1 (SOTA)** menjadi 7–10 studi FL-NIDS yang diverifikasi *full-text* (hapus `n.v.`).
   * Perbarui Abstrak, Metodologi, Tabel Hasil, Diskusi, dan pangkas poin *Limitations* yang sudah ditutup.

5. **Tahap 5 — Finalisasi Format Jurnal**
   * Konversi `paper7.tex` ke template resmi **JOIV (Q2)** atau **JOIN (Q3, maks. 10 halaman)** sesuai keputusan akhir sebelum *submit*.
