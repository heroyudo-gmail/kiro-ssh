# Validasi temporal Paper 3

Paket lokal ini melengkapi [eksperimen utama](../hasil_paper3.md) dan [eksperimen eksploratif](../revision/README.md). Naskah [paper3-streaming.tex](../../paper3-streaming.tex) menggunakan ketiga kelompok hasil. Belum ada publikasi repositori eksternal.

## Reproduksi

Gunakan [urutan notebook](../../notebook3/README.md) dengan versi Python dan pustaka yang dicatat. Berkas masukan awal dicatat di [inputs.json](../inputs.json). Dua hari tambahan, hash CSV dan ukuran data dicatat di [sessions.csv](sessions.csv). Tidak diperlukan koneksi AWS. Notebook 34 membaca data dan menghasilkan ulang tabel di sini. Untuk mesin tanpa Jupyter, jalankan dari unswnb-15 setelah tahap 33:

    python -B notebook3/p3_holdout.py
    python -B notebook3/audit34.py

Protokol [protocol.json](protocol.json) dibuat sebelum evaluasi dengan opsi --freeze yang khusus untuk penguncian awal. Gunakan protokol yang disimpan untuk reproduksi. Jika pemeriksaan gagal, bandingkan hash kode dan masukan sebelum melanjutkan. Perubahan line ending saja dapat mengubah hash. [manifest.json](manifest.json) mencatat hash keluaran dan kode audit setelah evaluasi. Penguncian lokal ini bukan praregistrasi dengan stempel waktu pihak ketiga.

## Membaca hasil

- [Ringkasan](summary.csv) dan [per benih](runs.csv) mencakup CIC 16 sebagai pembanding eksploratif serta CIC 21 dan 28 sebagai validasi temporal. M0 dicatat ulang untuk memudahkan pemasangan per kuota. Jangan menghitungnya dua kali sebagai pengulangan independen.
- Kolom mcc memakai nilai terdefinisi, defined menghitung benih valid, zero memberi nol pada penyebut nol, dan gain membandingkan zero terhadap M0. Label adalah rata-rata per benih. Kolom cost adalah jumlah semua label dibagi total pembaruan diterima. Nilai kosong berarti tidak dapat dihitung.
- [Permintaan](queries.csv), [keputusan](decisions.csv), [blok](blocks.csv) dan [kontras berpasangan](paired.csv) menjelaskan biaya dan variasi hasil. Permintaan CIC 16 berasal dari [log awal](../queries.csv). Indeks prediksi dimulai dari nol. available adalah batas eksklusif data sebelum perubahan berlaku.
- [Orientasi](orientation_mean.csv) dan [nilai per benih](orientation.csv) dihitung setelah prediksi untuk diagnosis. Tidak ada pemilihan arah skor berdasarkan label uji dalam kebijakan operasional.
- [Irisan seluruh sumber awal](overlap.csv), [audit bagian CIC 14](splits.csv), [irisan CIC 16](c16_overlap.csv) dan [hasil penggantian 245 vektor](c16_clean.csv) membedakan irisan seluruh hari dan irisan aktual data latih. Uji penggantian bersifat eksploratif.
- [Sensitivitas kalibrasi](runs_sensitivity.csv) dan [pelatihan ulang](refit_runs_sensitivity.csv) menerapkan dua aturan pelaporan pada prediksi yang sama. Perubahan konvensi evaluasi tidak mengubah model.

Hari validasi berasal dari lingkungan CIC yang sama. Klaim lintas organisasi, waktu pemulihan operasional dan penerapan langsung AWS belum diuji.
