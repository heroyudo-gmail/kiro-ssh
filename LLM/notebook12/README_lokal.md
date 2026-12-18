# Paper 12 — Uji inferensi di localhost

## Revisi lanjutan

Untuk mereproduksi Bagian 4.12–4.13 setelah langkah 1–5 di bawah, jalankan `python -B l11_13_validation.py` lalu `python -B l11_13_cost.py`. Lingkungan analisis memakai Python 3.14.0, scikit-learn 1.9.0, pandas 3.0.3, NumPy 2.5.1 dan XGBoost 3.3.0. Skrip pertama melatih ulang model ML seed 42 dan memeriksa kecocokan skor. Skrip kedua membaca hasil lokal, tanpa panggilan LLM. Simpan artefak out_l11_10, out_l11_11 dan out_l11_12 karena log inferensi tidak disertakan dalam Git.

Folder out_l11_13 memuat thresholds.csv (validasi), events.csv (transisi relatif terhadap B0 per ID dan ulangan), paired_cost.csv (selisih dan interval), sensitivity.csv (termasuk SD dan perubahan kelas), serta rows.md (tabel biaya). Tiga baris per metode deterministik pada setiap ID dipertahankan untuk penyandingan saja. Bootstrap menggunakan ID sebagai unit analisis.

Setelah pilot dan pemetaan notebook 09 selesai, jalankan dari folder ini.

1. `python -B l11_12_cost.py` melatih ulang dua panel pada seed 42–46. Hasil mencakup rasio 1, 5, 10 dan 20.
2. `python -B l11_12_summary.py` membuat diagram reliabilitas, ringkasan biaya, audit teks pilot dan simulasi abstensi.
3. `python -B l11_11_report.py --pilot` memeriksa pasangan prompt pilot kedua dan menghitung interval bootstrap.
4. `python -B l11_11_final.py` menjalankan 9.000 permintaan. Bila proses terputus, jalankan kembali setelah memastikan proses sebelumnya berhenti. Hasil disimpan per baris dan permintaan yang sudah tersimpan dengan hash sama dilewati. Jangan menjalankan dua penulis serentak.
5. `python -X utf8 -B l11_11_publish.py` memverifikasi semua hasil dan menulis tabel ke `out_l11_11/results.md`. Opsi `--wait` menunggu selama berkas hasil terus bertambah. Jika draf tidak berubah selama proses dan penanda L11_RESULTS_PENDING tersedia, tabel juga dimasukkan ke Bagian 4.11. Untuk laporan CSV tanpa mengubah naskah gunakan `python -B l11_11_report.py`.

Setiap pengulangan memakai pembagian ML yang sama. Angka rata-rata per pengulangan dan selisih berpasangan dihitung dengan mengambil ulang ID dalam setiap panel. Biaya memakai FP + 5 FN. Latensi permintaan mencakup antrean, tanpa waktu ekstraksi fitur dan pelatihan.

Skrip memakai Windows, Python 3.14, pandas, NumPy, scikit-learn, XGBoost dan llama.cpp Vulkan. Jalankan dari LLM/notebook12. Model dan executable bersifat lokal dan tidak disertakan dalam Git. Tidak diperlukan AWS, kunci API atau pembacaan .env.

| Komponen | Lokasi relatif terhadap LLM | SHA-256 |
|---|---|---|
| [llama.cpp b13171 Windows Vulkan](https://github.com/ggml-org/llama.cpp/releases/download/b13171/llama-b13171-bin-win-vulkan-x64.zip) | local_runtime/llama/llama-server.exe | Arsip 71436f810fce3195ce5f90603184cc14da31f5401c60d1624ef8c723ff74a0cd |
| [Qwen2.5-3B-Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF) | local_runtime/qwen3b.gguf | 626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d |

## Replikasi

Setelah eksperimen 07 tersedia, jalankan urutan berikut atau gunakan l11_10_local.ipynb.

```powershell
python -B l11_10_prepare.py
python -B l11_10_local.py --per-domain 25 --repeats 1 --slots 3
python -B l11_10_report.py 25 1
```

Skrip pertama memeriksa ulang hash dan keanggotaan Gate D pada rasio 5, lalu menyimpan input serta label terpisah di out_l11_10. Sampel pertama mengikuti urutan undian dari manifest, tanpa pemilihan berdasarkan label. Skrip kedua memulai server offline pada alamat loopback dengan port sementara dan menutupnya di akhir. Hasil disimpan per respons. Menjalankan ulang dengan konfigurasi sama melewati hasil yang sudah ada. Jangan mencampur hasil dari versi model atau runtime berbeda dalam satu folder.

## Batas interpretasi

- B4 memakai skor XGB/RF dan sepuluh fitur teratas menurut kepentingan XGB di data latih. B5 menambah lima nama, nilai dan kontribusi SHAP lokal. Ada kemungkinan B5 memperkenalkan nilai fitur baru, sehingga efeknya adalah efek tambahan satu paket bukti.
- B6 mencari sampai tiga kandidat teknik melalui kecocokan kata kunci dengan basis pengetahuan lokal notebook 03. Sebagian nama fitur CIC dipadankan secara heuristik. Kandidat kosong dipertahankan bila tidak ada kecocokan. B6 tidak menguji kebenaran teknik karena keluarannya hanya keputusan, skor dan alasan singkat.
- B7 memakai rerata skor XGB dan probabilitas serangan dari B6 dengan ambang 0,5. Keluaran tidak valid menggunakan prediksi XGB. Skor LLM belum dikalibrasi. Skema JSON dibatasi saat decoding, sehingga validitas format tidak sebanding langsung dengan sistem tanpa pembatasan skema.
- Latensi per permintaan mencakup antrean lokal pada tiga slot. Waktu batch di runs.jsonl tidak mencakup pemuatan awal model. Durasi aktual untuk skala penuh perlu diukur terpisah. Tidak ada eksekusi aturan mitigasi.
- Pilot dipakai untuk menguji kelayakan dan kualitas data. Jika prompt disesuaikan berdasarkan kasus ini, pisahkan ID pilot dari evaluasi konfirmatori.

### Uji kedua dengan bukti terstruktur

Setelah laporan pilot pertama tersedia, jalankan `python -B l11_10_control.py --per-domain 25` lalu `python -B l11_10_control.py --report`. Laporan khusus 25 kasus per domain memeriksa pasangan ID, konfigurasi dan pengulangan, serta kecocokan bukti dengan input. Hasil tersimpan di `out_l11_10/extractive`. Kelas berasal dari skor ≥ 50%. Konsistensi kelas dengan skor dijamin oleh kode. Kecocokan indeks tidak mengukur relevansi bukti.
