# Rencana Paper 8: Federated Continual Learning for Adaptive Network Intrusion Detection under Evolving Traffic and Emerging Attacks

Folder kerja: `federated2/`. Sumber fondasi diadopsi dari `federated1/paper7.md` dan `soa_fl.md`.

## 1. Posisi Paper 8 terhadap Paper 7
| Aspek | Paper 7 (`federated1/`) | Paper 8 (`federated2/`) |
|---|---|---|
| Fokus masalah | Heterogenitas statis lintas 4 node | Trafik berevolusi antar-waktu (*concept drift*) & serangan baru (*emerging attacks*) |
| Ancaman utama | Dominasi klien besar & *score shift* | ***Catastrophic forgetting*** pada trafik lama + lambat adaptasi di serangan baru |
| Metode kunci | `WCA-FedAvg` & `FedPer-Cal` | **`FCL-PerCal`** (*Federated Continual Learning*: Replay + EWC + Soft-FedPer + MCC Calibration) |
| Metrik evaluasi | 4 Metrik MCC (`Mean`, `Worst`, `Bal. Pooled`, `Pooled`) | 4 Metrik MCC + **Metrik Continual MCC** (*Average MCC*, *Backward Transfer / Forgetting*, *Forward Transfer*) |

## 2. Bagian dari Paper 7 yang Diadopsi
- **Dataset (dibingkai sebagai 4 fase evolusi waktu):**
  - $T_1$: **15** (UNSW-NB15, 2015 — Argus/Bro, 9 fitur selaras)
  - $T_2$: **2017** (CIC-IDS2017, 2017 — CICFlowMeter, 76 fitur)
  - $T_3$: **2018** (CSE-CIC-IDS2018, 2018 — CICFlowMeter, 76 fitur)
  - $T_4$: **2019** (CIC-DDoS2019, 2019: `01-12` $\to$ `03-11` yang memunculkan serangan baru *Portmap*)
- **Arsitektur & Setup:** MLP ($77 \to 128 \to 64 \to 1$), `F76P`, `signed-log + z-score`, `float32`, `BATCH=1024`, 5 seed `{13, 42, 101, 202, 303}`, pengaman `TIME_BUDGET_MIN = 25.0`, eksekusi di AWS SageMaker `ml.m5.2xlarge` + S3 (`federated2/`).
- **Baseline langsung dari Paper 7:** `FedAvg`, `WCA-FedAvg`, `FedPer`, dan `FedPer-Cal` (sebagai baseline *non-continual* untuk membuktikan terjadinya *forgetting*!).
- **Literatur (`soa_fl.md` & Paper 7):** 35 referensi awal diadopsi, ditambah referensi *Federated Continual Learning* (FedWeIT, CFeD, EWC, Experience Replay) setelah verifikasi DOI.

## 3. Pertanyaan Riset (RQ1–RQ4)
- **RQ1 (*Catastrophic Forgetting*):** Seberapa parah model FL statis (`FedAvg`, `WCA-FedAvg`, `FedPer`, `FedPer-Cal`) melupakan pola serangan fase lama ketika jaringan beradaptasi secara berurutan dari $T_1 \to T_2 \to T_3 \to T_4$?
- **RQ2 (*Continual FL Comparison*):** Sejauh mana metode FCL standar (`FedEWC`, `FedReplay`, `FedLwF`) dan metode usulan **`FCL-PerCal`** menekan *forgetting* (`BWT_MCC`) sekaligus menjaga *Average MCC* dan *Worst-Client MCC*?
- **RQ3 (*Emerging Attacks*):** Seberapa cepat `FCL-PerCal` beradaptasi terhadap serangan yang belum pernah muncul pada fase sebelumnya (misal transisi `2019/01-12` $\to$ `2019/03-11` atau serangan tersembunyi bertahap)?
- **RQ4 (*Memory, Compute & Cloud Cost*):** Berapa biaya ukuran *replay buffer*, waktu komputasi per fase, dan payload/latensi Amazon S3?

## 4. Rencana Percobaan (di `federated2/notebooks/`)
1. `p8_01.ipynb` (**RQ1 & RQ2**): Simulasi sekuensial 4 fase ($T_1 \to T_2 \to T_3 \to T_4$) + skenario multi-klien berevolusi; bandingkan `FedAvg`, `WCA-FedAvg`, `FedPer`, `FedPer-Cal` (non-CL) vs `FedEWC`, `FedReplay`, `FedLwF`, dan **`FCL-PerCal`**. Output ke `s3://ssh-detection-features-232032302717/federated2/out_p8_01/`.
2. `p8_02.ipynb` (**RQ3**): Uji *Emerging Attacks* (pergeseran `2019/01-12` $\to$ `03-11` dan kemunculan kelas serangan baru bertahap dengan 1%–5% sampel adaptasi).
3. `p8_03.ipynb` (**RQ4**): Ablasi ukuran *replay buffer* (`100`, `500`, `1000` sampel/fase), bobot EWC ($\lambda$), serta pengukuran payload/latensi S3.

## 5. Target Venue & Urutan Kerja
- **Target:** Jurnal internasional bereputasi (Scopus Q2/Q1, maks 12 halaman).
- **Urutan kerja:**
  1. Verifikasi & tambahkan referensi *Federated Continual Learning* ke `paper8.md`.
  2. Buat & uji kering `p8_01.ipynb` (`MOCK=1`), lalu jalankan di AWS SageMaker.
  3. Lanjut `p8_02.ipynb` dan `p8_03.ipynb`.
  4. Isi seluruh `[TBD]` di `paper8.md`, buat visualisasi kurva *forgetting* & *plasticity*, lalu konversi ke `.tex`.
