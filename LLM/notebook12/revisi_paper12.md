# Revisi Paper 12 — catatan eksperimen

Jalankan dari folder LLM/notebook12 dengan Python, pandas, NumPy, scikit-learn dan XGBoost. Ketiga skrip hanya memakai berkas lokal.

```
python l11_07_audit.py
python l11_08_paired.py
python l11_09_mapping.py
```

Skrip 07 membaca dua CSV di ../../unswnb-15/data dan panel terkompresi notebook 05. Skrip 08 memakai skor notebook 01 dan keluaran notebook 03. Skrip 09 membaca acuan kategori dari kode notebook 03 tanpa menjalankan sel notebook, lalu memakai sampel notebook 02 dan basis pengetahuan serta CSV hasil notebook 03. Hasil baru masuk ke out_l11_07.

| Paket | Bukti saat ini | Batas atau tindak lanjut |
|---|---|---|
| E1 | split.csv, dua orientasi UNSW dan satu CIC | Verifikasi identitas berkas rilis asli sebelum mengklaim pembagian resmi. |
| E2 | gate.csv, rasio 1, 5, 10, 20 dengan kuota yang sama | Gate D memakai pemeriksa ML. Uji alokasi antarcabang dan penundaan kepada analis pada data validasi. |
| E3 | baseline.csv, B0–B3 dan paired.csv | Pengujian LLM lama memakai panel berbeda dari B0–B3 baru. |
| E4 | Varian prompt eksploratif lama | Perlukan B4 LLM + XGB, B5 tambah SHAP, B6 tambah RAG, B7 tambah fusi. Ubah satu komponen per kontras. |
| E5 | Tiga manifest 1.000 baris unik per panel | Pilot lokal pada 25 kasus U dan 25 kasus K. Pisahkan ID ini dari pengujian konfirmatori. F hanya uji sensitivitas. |
| E6 | Kutipan nama fitur | Audit tanda, nilai, klaim tanpa bukti, kelengkapan dan kegunaan secara buta pada kasus yang sama. |
| E7 | mapping.csv, Hit@3, MRR@3, taktik dan teknik | Anotasi independen diperlukan untuk menilai dukungan bukti, daftar teknik relevan dan abstensi. |
| E8 | Hanya format rekomendasi | Tidak ada penerapan atau pengujian pada sistem produksi. |

## Rancangan inferensi berikutnya

Manifest berisi indeks nol pada tabel uji setelah deduplikasi dan hash prediktor. Sampel diundi seragam tanpa pengembalian dari Gate D pada rasio 5, seed 2026. Jangan gunakan manifest tersebut untuk menyimpulkan performa pada seluruh Gate C atau kuota lain. Untuk membandingkan gerbang dengan LLM, ambil sampel tambahan dari gabungan wilayah yang dipilih kedua gerbang dan catat probabilitas inklusi per strata. Jika parameter disesuaikan setelah memeriksa hasil ini, sediakan panel konfirmasi baru.

Bekukan prompt, ambang, bobot dan versi basis pengetahuan pada validasi terpisah. Jangan kirim ID, hash, label maupun kategori sebenarnya ke LLM. Gunakan dua model, tiga pengulangan per aliran, serta cache terpisah menurut model, varian prompt, pengulangan dan ID. B6 dan B7 dapat memakai respons yang sama bila hanya rumus fusi yang berbeda. Satu varian pada 2 × 1.000 aliran dan 2 model dengan 3 pengulangan membutuhkan 12.000 permintaan sebelum percobaan ulang. Estimasi biaya berdasarkan uji kecil dan tetapkan batas sebelum melakukan panggilan berbayar.
