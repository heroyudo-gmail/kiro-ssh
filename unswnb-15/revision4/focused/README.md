# Reproduksi revisi terfokus Paper 4

Jalankan dari direktori unswnb-15. Eksperimen menggunakan Python lokal dan CPU. Gunakan [versi dependensi](../../notebook3/requirements-paper3.txt), [protokol satu pembaruan](../README.md) dan [protokol berulang](../stage2/README.md) untuk menghasilkan cache dan pembanding awal. Kode historis menggunakan nomor lama. Simpan hasil lama sebelum mengulang. Perintah di bawah menghasilkan ulang keluaran di direktori ini.

```powershell
python notebook3/p4_r3_data.py
python notebook3/p4_r3_cost.py
python notebook3/p4_r3_policy.py
python notebook3/p4_r3_policy.py --within
python notebook3/p4_r3_audit.py
```

## Masukan

- Cache sumber 14 Februari 2018 di out_p3/c14.npz dan cache acuan lain mengikuti p3_data.py. Berkas mentah ada di ../CICDDoS2018/data. Dua sesi AWS dan UNSW diperlukan saat membangun ulang acuan. Data mentah tidak disalin ke paket ini.
- Kode tanggal 16, 21, 22, 23, 28 adalah Februari. Kode 301 dan 302 menunjukkan 1 dan 2 Maret 2018. Tanggal 0 pada tabel sensitivitas berarti seluruh hari.
- [Komposisi dan hash sumber](traffic.csv) menghubungkan label serangan asli dengan vektor yang digunakan. Kontrol deduplikasi membuang vektor dalam cache acuan tetapi mengizinkan kemunculan lintas hari target. [Profil](profile.csv) menyajikan rerata lintas benih, termasuk AUC diagnostik pada seluruh sesi.
- [Manifest](manifest.json) mencatat SHA-256 pada eksekusi lokal. Hash berkas biaya dapat berubah karena pengukuran ulang waktu. Pencocokan metrik tidak mensyaratkan waktu identik. Eksekusi di mesin bersih dan SageMaker belum dilakukan.

## Kebijakan berulang

[Ringkasan](summary.csv) dan [hasil per simulasi](original.csv) mencakup 13 konfigurasi pada tujuh hari, tiga model, lima benih dan dua kuota. Setiap sel rerata memuat 105 kombinasi. Tambahan [kontrol deduplikasi](within.csv) memuat 210 kombinasi. Angka-angka tersebut tidak mewakili sesi independen.

- P1 setara dengan fixed dan P2 setara dengan full dalam [eksperimen sebelumnya](../stage2/runs.csv). Audit memeriksa seluruh matriks kebingungan, jumlah label, kandidat dan pembaruan kedua metode.
- P3 memakai jumlah kekurangan per kelas di masing-masing kelompok. Jika dua kali nilai terbesar dari kedua jumlah kekurangan melampaui sisa kuota, tidak ada lagi permintaan dalam sesi tersebut. Tidak ada label tertunda pada titik pemeriksaan. Kesimpulan ini bergantung pada alokasi berpasangan, kuota tetap dan larangan menggunakan kembali sampel.
- impossible_requests menghitung permintaan yang tetap dikirim padahal sisa kuota sudah tidak cukup secara matematis. stops menghitung penghentian sebelum permintaan. Metrik ini tidak memasukkan kasus yang hanya diketahui kekurangan kelas sesudah anotasi. [Jejak utama](original_trace.csv) mencatat P1, P2, P3 dan skor aktif. [Jejak kontrol](within_trace.csv) mencatat P3.
- A30, A35 dan A45 mengubah batas AUC bawah dengan batas atas simetris. K2 dan K6 mengubah faktor pengali defisit. F05 dan F20 mengubah batas FPR beserta jumlah normal minimum. R30 dan R70 mengubah syarat recall. active menggunakan skor terakhir yang diterima. Hanya satu faktor yang diubah relatif terhadap P3.
- [Sensitivitas penghapusan hari](lodo.csv) memakai rerata per hari P2 dikurangi statis, tanpa pelatihan ulang. [Uji Holm](../stage2/paired.csv) hanya mencakup 14 perbandingan sebelumnya. Varian baru dinilai deskriptif.

## Pembanding satu pembaruan

[Pengukuran](cost.csv) berisi 600 baris, termasuk konfigurasi tanpa kandidat. Ambang ditetapkan pada skor unik. Target berarti pelatihan khusus target, joint menggabungkan sumber dan target dan weighted memberi bobot total setara tiap domain. Tiga model memiliki 17 konfigurasi layak masing-masing untuk setiap tindakan. [Ringkasan waktu](timing.csv) hanya memakai konfigurasi itu. Waktu milidetik mengecualikan perakitan data dan prediksi. CPU dan sistem operasi dicatat di [cpu.txt](cpu.txt). Proses lain yang berjalan bersamaan dapat memengaruhi waktu.

## Batas audit

Skrip memeriksa kesesuaian dua pembanding dengan keluaran terdahulu, hitungan berdasarkan matriks kebingungan, kepatuhan kuota, syarat penghentian, waktu ketersediaan label, serta pencocokan kandidat ambang dan pelatihan target dengan protokol sebelumnya pada sampel layak. [Tanggapan review](tanggapan.md) mencatat keterbatasan dan hal yang belum diuji.
