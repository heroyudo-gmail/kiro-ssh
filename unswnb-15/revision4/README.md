# Paper 4 — eksperimen lanjutan lokal

Gunakan Python dengan dependensi di [requirements-paper3.txt](../notebook3/requirements-paper3.txt) dari direktori unswnb-15. Penomoran lama pada folder data dipertahankan untuk menjaga protokol historis.

```powershell
python notebook3/p4_prepare.py
python notebook3/p4_revision.py
python notebook3/p4_check.py
python notebook3/p4_audit.py
python notebook3/p4_source.py
```

Tahap pertama memerlukan cache c14, c15, uns, a0, a1 di out_p3 dan lima berkas CSV CSE-CIC-IDS2018 di ../CICDDoS2018/data. Tahap kedua dapat diulang dengan cache lokal. Perintah ini mengganti hasil di revision4, tanpa menulis ulang eksperimen historis. Periksa [input dan hash](inputs.csv) serta [lingkungan eksekusi](run.json).

## Desain

Unit evaluasi ialah hari, dengan lima pengulangan pada rekaman yang sama. Gunakan tanggal 16, 21, 28, 22, 23 Februari 2018 dalam urutan prioritas deduplikasi itu. Ambil kemunculan pertama tiap vektor valid tanpa melihat kelas. Sisihkan vektor yang sudah ada di cache acuan dan berkas terdahulu. Pilih 18.000 aliran per hari tanpa pengembalian dengan benih 310. Urutkan menurut estimasi waktu selesai. Ini pengujian per sesi terpisah, bukan pelatihan berurutan antarhari. Urutan eliminasi duplikat dan pemilihan berkas dilakukan secara luring.

- Sumber tetap 30.000 contoh acak dari cache 14 Februari per benih. Cache sumber mengikuti prapengolahan lama. XGBoost memakai 100 pohon, kedalaman 5, laju 0,1 dan histogram. Random Forest memakai 100 pohon. Regresi logistik memakai standardisasi data latih dan maksimum 1.000 iterasi.
- Jadwal tetap satu pembaruan. Pilih 90 atau 450 label dari 9.000 aliran awal, bagi rata untuk penyesuaian dan verifikasi, tunggu 250 aliran. Evaluasi pada 8.750 aliran berikutnya. Biaya 1% atau 5% mengacu pada awalan. Ini mengisolasi keputusan pembaruan dari pemicu drift.
- T1 memakai 0,5. T2–T5 memaksimalkan MCC₀ pada data penyesuaian melalui 99 nilai linear, 99 nilai geometrik dari 1e-9 sampai 1, persentil 1–99 atau semua skor unik. Pilih ambang terkecil jika seri. Bila satu kelas, gunakan T1. T6 memaksimalkan MCC₀ pada skor unik bagian uji. T6 hanya diagnostik.
- O2 membalik skor dengan ambang 0,5. O3raw memilih pembalikan bila AUC penyesuaian di bawah 0,4, kemudian mencari ambang pada skor unik. O3 menambahkan verifikasi. O4 memilih orientasi berdasarkan AUC uji lalu memaksimalkan MCC₀ pada orientasi itu. O4 bukan batas maksimum global untuk kedua orientasi.
- refit melatih model baru dengan contoh penyesuaian target saja, bobot seragam dan ambang 0,5. O3raw dan refit kembali ke T1 bila kelas terkecil kurang dari 10 pada penyesuaian. Untuk policy, AUC 0,4–0,6 memicu refit, nilai lain memicu O3raw. Semua kandidat kebijakan melewati verifikasi. Tidak ada penggabungan label penyesuaian dan verifikasi.
- Verifikasi memerlukan sedikitnya 10 contoh tiap kelas, perbaikan MCC₀, batas atas Wilson 95% untuk FPR paling tinggi 10% dan batas bawah untuk recall minimal 50%. Ini asumsi eksploratif. Interval binomial hanya alat penyaring karena aliran dapat berkorelasi. Dengan 20 contoh verifikasi, bahkan 0 kesalahan dari 10 normal belum dapat memenuhi batas FPR. Jangan menafsirkan penolakan otomatis sebagai bukti keamanan.
- [Hasil setiap pengulangan](runs.csv) dan [rerata](means.csv) memakai MCC₀ saat penyebut nol. MCC asli, recall dan FPR yang tidak terdefinisi tetap kosong. Kolom action dan gate menunjukkan keputusan policy untuk skenario yang sama, bukan keputusan tiap pembanding. Kolom labels menunjukkan jumlah label yang dialokasikan protokol, termasuk cadangan verifikasi yang tidak digunakan oleh pembanding tanpa verifikasi. T6 dan O4 melihat seluruh label evaluasi.
- [Sensitivitas](prevalence.csv) memakai 50 pengulangan untuk tiap kombinasi benih, model, anggaran dan prevalensi pada CIC 21. Jumlah serangan diundi secara binomial. Aliran dipilih tanpa pengembalian per ulangan, dengan panel evaluasi tetap dalam tiap benih berisi 3.000 contoh per kelas. Ini simulasi perubahan komposisi label untuk penyesuaian ambang, tanpa urutan temporal. Nilai 99,77% meniru proporsi AWS, bukan fitur AWS. Jangan menganggap pengulangan atau classifier sebagai populasi independen.

[Audit keputusan](decision_audit.csv) membandingkan tindakan terpilih sebelum dan setelah verifikasi pada ID evaluasi yang sama. Kolom helped dan hurt menghitung perubahan MCC₀ terhadap tindakan tanpa verifikasi. Gain per 100 label membandingkan kebijakan dengan T1.

[Kontrol sumber](source.csv) membaca CSV asli tanggal 14 Februari. Setelah bagian uji pada pemisahan 70% ternyata hanya memuat satu kelas, pengujian diperluas menjadi 30%, 50% dan 70%. Ketiga hasil dilaporkan. Kontrol ini tidak mengubah model pada percobaan utama.
