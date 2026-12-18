# Replikasi Paper 11

## Revisi akhir E20–E25

Lihat [hasil tambahan](akhir.md), [audit AIT](ait.md) dan [lampiran pendahuluan](pendahuluan.md). Untuk replikasi dari nol, urutan tahap pada notebook adalah RUN_ALL, RUN_REVISION, RUN_FOLLOWUP lalu RUN_FINAL. RUN_AIT dapat diaktifkan terpisah untuk E20. Unduh ait_ads.zip dan labels.csv dari [Zenodo AIT-ADS](https://zenodo.org/records/8263181) ke ../out_p11/ sebelum menjalankan E20. Skrip memeriksa MD5 kedua berkas dan membaca JSON langsung dari arsip. Keluaran log per sensor tetap lokal.

```powershell
python -B ait20.py
python -B phase20.py
python -B context.py
python -B stats22.py
python -B accuracy23.py
python -B profile24.py
python -B report25.py
```

context.py kini menghasilkan 1.260 baris. final11.py tetap menyajikan subset studi awal untuk S2 dan S6. report25.py memeriksa konsistensi dengan ablation.csv dari tahap sebelumnya. Pengukuran peak_wset pada profile24.py memerlukan Windows. Pengukuran ulang dapat berbeda karena beban mesin. Angka waktu di naskah mengacu pada pengukuran awal dengan 30 pengulangan.

## E12–E19

Lihat [hasil lanjutan](lanjutan.md). Notebook memakai RUN_FOLLOWUP untuk tahap ini. Jika mulai dari nol, jalankan dulu studi awal dan revisi faktorial agar detector.joblib dan external.pkl tersedia. Jangan aktifkan pemrosesan untuk sekadar membaca hasil.

Masukan tambahan adalah DrDoS_NTP.csv, UDPLag.csv dan Syn.csv di ../../CICDDoS2019/data/CIC-DDoS2019-Dataset/01-12/. Periksa [checksum pengembangan](dev2019.sha256) dan [tujuh berkas uji](panel2019.csv). Penanda direktori digunakan sebagai identitas hari pengumpulan. Karena data 03-11 telah dianalisis sebelumnya, studi ini dilaporkan retrospektif.

```powershell
$env:OMP_NUM_THREADS='1'
python -B panels12.py dev
python -B panels12.py test
python -B detect12.py
python -B triage12.py
python -B ablation.py
python -B feedback.py
python -B context.py
python -B benchmark.py
python -B final11.py
```

panels12.py memeriksa urutan waktu dan label terhadap sampel awal. detect12.py memisahkan data pengembangan berdasarkan waktu. triage12.py mengevaluasi panel dan dua berkas utuh. ablation.py menghitung batas Pareto, interval dan koreksi Holm. feedback.py membandingkan label acak dan label dari daftar pemeriksaan P8. context.py memakai seed pelatihan terpisah. benchmark.py mengukur waktu dan memori terlacak, yang bergantung pada perangkat. final11.py memeriksa konsistensi P20 lintas modul dan menulis lampiran serta grafik. Hasil E15 multisensor nyata belum tersedia. Tidak ada proses yang membuat sumber daya AWS.

## Revisi faktorial dan validasi transfer

Untuk membaca hasil, buka [lampiran](revisi.md). Kode perluasan dijalankan dengan RUN_REVISION pada notebook. Langkah ini terpisah dari RUN_ALL yang menjalankan studi awal. Replikasi dari awal memerlukan keduanya. Gunakan berkas model lokal hasil detector.py dan tujuh CSV di ../../CICDDoS2019/data/CIC-DDoS2019-Dataset/03-11/. Cocokkan ukuran dan checksum external_manifest.csv yang dihasilkan di out_p11 dengan [manifest acuan](panel2019.csv).

```powershell
$env:OMP_NUM_THREADS='1'
python -B external.py
python -B ranking.py
python -B factor.py
python -B revision.py
```

external.py memilih panel tanpa memakai label. ranking.py mengevaluasi panel dengan konfigurasi dalam [protokol](protocol.md). factor.py menghasilkan simulasi multisumber dan kontrol. revision.py memeriksa konsistensi kontras dan batas oracle, menulis revisi.md serta membuat faktorial.png. Pemeriksaan hitungan tetap berlaku untuk panel dengan checksum yang tercatat.

Kolom precision menghitung temuan unik tepat waktu per tinjauan selesai. Kolom top5 adalah Precision@5 kandidat baru, yaitu jumlah episode positif berbeda yang diwakili lima bukti utama teratas dibagi lima pada setiap putaran berisi kandidat. Posisi kosong tidak mendapat kredit. NDCG mengabaikan putaran tanpa kandidat positif. Kedua kolom ini mengukur kualitas peringkat awal sebelum kelayakan anggaran dan antrean lama dipertimbangkan. Angka P13 hanya dipakai untuk batas cakupan.

## Eksperimen awal

Buka paper11.ipynb dengan direktori kerja notebook11. Mode bawaan membaca tabel dan gambar. Aktifkan RUN_ALL hanya untuk regenerasi dari CSV asli. Seluruh proses dijalankan di CPU dan dapat memerlukan beberapa menit. Gunakan lingkungan Python 3.14 dengan dependensi pada requirements.txt.

## Masukan

Empat berkas CSE-CIC-IDS2018 di ../../CICDDoS2018/data/ untuk tanggal 14, 15, 16 dan 20 Februari. Berkas 20 Februari mengikuti ejaan asli Thesday. File masukan lain di direktori tersebut hanya diaudit untuk keberadaan kolom. Bandingkan digest dengan sumber.sha256. Jangan memuat pickle atau joblib dari pihak luar. File antara mengandung informasi aliran yang dipseudonimkan, bukan data anonim.

## Urutan terminal

Jalankan dari folder ini. Hentikan jika salah satu perintah gagal. Gunakan direktori keluaran terpisah saat mempertahankan hasil lama.

```powershell
$env:OMP_NUM_THREADS='1'
python -B audit.py
python -B detector.py
python -B score.py
python -B real.py
python -B stress.py
python -B extra.py
python -B synthetic.py
python -B check.py
python -B report.py
```

audit.py menyimpan potongan lokal di ../out_p11/ dan daftar kelengkapan skema. detector.py melatih detektor dan memilih ambang dari hari validasi. score.py menyimpan seluruh serangan dan aliran normal berskor minimal 0,5 untuk pemutaran ulang. traffic.csv merangkum semua aliran. real.py menghasilkan real.csv dan trace.csv. stress.py memeriksa kapasitas tambahan. extra.py menjalankan P7 yang dirumuskan setelah hasil awal diketahui.

synthetic.py dan check.py memakai queue11.py untuk simulasi, pengujian kontrol homogen dan verifikasi urutan waktu. report.py menulis hasil.md serta dua grafik di ../figure-p11/. Pemeriksaan jumlah pada report.py khusus edisi data penelitian ini. Naskah tidak ditimpa secara otomatis.

ID kandidat dan bukti utama pada jejak adalah indeks berbasis nol dalam urutan peringatan setelah ambang dan pengurutan menurut waktu tersedia. Nilai eid nol berarti bukti utama berlabel normal. Interval bootstrap hanya mengukur variasi antar-seed simulasi. Rekaman uji tidak memiliki label insiden independen atau inventaris aset.
