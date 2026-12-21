# Paper 4 — perbandingan kebijakan adaptasi

Jalankan dari unswnb-15 dengan dependensi [lingkungan lokal](../notebook3/requirements-paper3.txt), termasuk River 0.27.0. Ikuti [prosedur awal](../revision4/focused/README.md) untuk menyediakan out_p3/c14.npz, tujuh panel revision4/cache dan revision4/focused/original.csv. Berkas mentah tidak disalin ke sini.

~~~powershell
python notebook3/p4_compare.py
python notebook3/p4_compare.py --plus
python notebook3/p4_alarm_check.py
python notebook3/p4_compare_report.py
python notebook3/p4_monitor_ablation.py
~~~

## Artefak

- baseline.csv memuat 1.890 baris, termasuk replikasi P3 dan tiga kuantil P8. Kebijakan tanpa label P8 dicantumkan untuk kedua kuota agar pemasangan mudah. Kedua baris merupakan pengulangan prediksi yang sama.
- plus.csv memuat 210 baris P3+. Setiap kombinasi metode dan kuota memuat tujuh hari, tiga pengklasifikasi dan lima benih. Kode 301 dan 302 berarti 1 dan 2 Maret.
- baseline_trace.csv dan plus_trace.csv mencatat waktu permintaan, sisa kuota, jumlah minimum yang dibutuhkan, tindakan dan penerimaan. P8 tidak meminta label dan tidak menghasilkan baris log. Untuk P9, candidates menghitung siklus evaluasi yang mencapai tahap pemilihan, bukan jumlah model internal yang dicoba.
- summary.csv memuat rerata metrik dan total siklus, pembaruan serta penghentian. days.csv merangkum tiap hari. paired.csv menyajikan selisih P3 dikurangi pembanding. without16 adalah selisih MCC₀ ketika 16 Februari dikeluarkan. Koreksi Holm berlaku pada keluarga eksploratif 18 uji dan terpisah dari 14 uji awal.
- alarm_check.csv memeriksa jumlah alarm dan peluang meminta label setelah jeda. Pemeriksaan sensitivitas ini tidak melatih ulang kandidat pada parameter lain.
- figure11.csv menambahkan P1 dan P2 dari revision4/focused/original.csv ke ringkasan Tabel 9, Tabel 10 dan Figure 11. Kedua kontrol sudah dilaporkan pada Tabel 5 dan tidak menambah jumlah uji statistik.
- [Figure 11](../figure-p4-focused/fig7_comparison.png) menampilkan MCC₀ dan rerata label per sesi.

## Ruang lingkup

P4 dan P5 memakai [ADWIN](https://riverml.xyz/latest/api/drift/ADWIN/) dan [Page-Hinkley](https://riverml.xyz/latest/api/drift/PageHinkley/) dari River. Deret masukan adalah persentil empiris jarak relatif terhadap 45 jendela kalibrasi sumber. Pemantau menerima deret sumber untuk pemanasan dan tetap diperbarui selama jeda. Peringatan berjarak kurang dari 1.250 aliran dari peringatan terpilih sebelumnya diabaikan. P7 memakai awal acak seragam dari 1.000 hingga 2.000 dengan langkah 250, kemudian setiap 1.250 aliran. Fase ditentukan dari benih dan hari sebelum sesi. P7 dihitung ulang terpisah untuk membuang rancangan awal yang bergantung pada jumlah alarm di akhir sesi. Perintah utama sudah menggunakan fase acak tersebut.

P8 mengadaptasi [Jin dan Lee](https://doi.org/10.3390/electronics15173761) pada jendela historis alih-alih seluruh target. P9 mengadaptasi [Jeon dan Kim](https://doi.org/10.3390/electronics15173812) untuk data biner dengan label tertunda. Batas FPR empiris 10% disesuaikan dengan Paper 4. Hitungan vektor serangan unik memakai sembilan fitur yang tersedia. Campuran memakai seluruh 30.000 baris sumber dan kelompok penyesuaian yang terkumpul. P9 memakai kelompok verifikasi untuk memilih tahap sehingga tidak memiliki verifikasi akhir independen. Tidak dilakukan validasi silang kronologis internal, penambahan buffer per jam, atau akses penuh ke label target. P8 dan P9 adalah adaptasi komponen, bukan replikasi semua kondisi publikasi.

Protokol dan hasil eksploratif bersyarat pada panel yang telah digunakan sebelumnya. Kode menguji matriks kebingungan, label, jumlah kandidat dan penerimaan P3 terhadap arsip, lalu memeriksa kuota, penundaan dan konsistensi log. Urutan baris dapat berbeda antareksekusi. Bandingkan melalui kunci day, model, seed, budget, method dan t untuk log.

## Kontrol dan sensitivitas fitur

Tabel 5(b) menggunakan baseline_deltas.csv. Setiap baris memasangkan P3 dengan kontrol pada 105 sesi dengan kombinasi hari, model dan benih identik. Angka positif pada kolom penghematan menunjukkan lebih sedikit label. Selisih kinerja memakai P3 dikurangi kontrol.

monitor_ablation.csv menyimpan 630 simulasi acuan yang dicocokkan dengan arsip dan 5.670 simulasi dengan satu fitur dikeluarkan dari pemantau. monitor_summary.csv merangkum proporsi jadwal alarm yang berubah (changed), MCC₀ P3, selisih MCC₀ terhadap P1 dan penghematan label terhadap P1 serta P2. Kolom excluded bernilai all saat semua fitur dipertahankan. Model klasifikasi selalu memakai sembilan fitur. Kode memakai ulang hasil hanya untuk jadwal alarm identik pada sesi dan kuota sama. Tabel 9, Tabel 10 dan Figure 11 menampilkan P1, P2, P7, P4, P5, P6, tiga kuantil P8, P9, P3+ dan P3.
