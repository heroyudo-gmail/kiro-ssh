# Evaluasi daring Paper 4 di AWS EC2

Gunakan [sesi.csv](sesi.csv) sebagai templat kosong untuk Tabel 9–11 di [lampiran Paper 4](../../paper4.md). Isian awal hanya rancangan. Tidak ada hasil EC2 dalam templat.

## Sebelum pengukuran

1. Buat salinan lokal per skenario, asal model (localhost atau SageMaker), dan ulangan. Satu rangkaian lengkap memuat 15 baris model statis dan 90 baris adaptif. Setiap baris mewakili satu konfigurasi. Isi hanya yang dijalankan. Gunakan ID sesi yang sama untuk semua konfigurasi pada urutan aliran yang sama.
2. Bedakan trafik normal langsung di lingkungan uji terisolasi, pemutaran ulang rekaman berlabel, dan campuran keduanya. Catat sumber dan rentang waktu setiap segmen. Pisahkan evaluasi langsung dari evaluasi ulang urutan aliran yang direkam. Gunakan objek S3 yang sudah ada tanpa menyalin dataset ke prefix baru.
3. Cocokkan urutan sembilan fitur, satuan, arah aliran, pemrosesan nilai hilang, versi pustaka dan identitas model dengan manifest pelatihan. Periksa kesamaan prediksi pada sampel acuan sebelum mulai. Gunakan label independen dari detektor. Jangan menetapkan label normal hanya karena alarm tidak muncul.
4. Tetapkan batas penghentian otomatis di lingkungan eksekusi sebelum uji. Hentikan pengumpulan pada menit ke-28, sisakan dua menit untuk penutupan, dan batasi setiap eksekusi hingga 30 menit. Templat ini tidak mengendalikan EC2. Periksa penghentian komputasi setelah uji.

## Selama pengukuran

- Untuk pembandingan utama, gunakan 18.000 aliran per sesi, jeda 250 aliran, kuota 180 atau 900 label, model awal dan urutan yang sama. Bekukan rancangan sebelum melihat hasil. Hitung prediksi sebelum label dapat digunakan. Pertahankan label evaluasi terpisah dari kuota anotasi. Pada model statis, kuota 0 menyatakan adaptasi dinonaktifkan.
- Isi status dengan complete, timeout atau incomplete. Simpan alasan di notes. Jika waktu habis lebih awal, laporkan jumlah aliran aktual dan jangan gabungkan dengan sesi lengkap. Pisahkan uji paralel dari uji satu konfigurasi saat membandingkan beban.
- Catat received, processed, labeled (prediksi dengan label evaluasi), dan dropped. Rekonsiliasi aliran yang belum selesai secara terpisah. Jumlah TN + FP + FN + TP harus sama dengan labeled. Catat labels_requested untuk anotasi adaptasi, impossible_requests untuk permintaan buntu yang benar-benar dikirim, stops untuk penghentian dini, candidates untuk kandidat diuji, dan updates untuk pembaruan diterima.
- Simpan catatan waktu monoton untuk penerimaan aliran, fitur tersedia, keputusan, awal dan akhir verifikasi serta penerapan pembaruan. Catat CPU proses sebagai persentase kapasitas vCPU yang dialokasikan dan puncak memori residen dalam MiB dengan interval pemantauan tetap. Catat interval, versi perangkat lunak, dan lokasi log di notes. Jangan memasukkan kredensial atau muatan trafik ke lembar ini.

## Rekapitulasi

- Gunakan titik desimal di CSV. Kosong berarti belum diukur. NA berarti tidak terdefinisi, misalnya recall tanpa serangan atau latensi pembaruan tanpa pembaruan. Nilai nol harus berasal dari pengukuran.
- Tabel 9 memakai baris static. Recall = TP/(TP+FN), FPR = FP/(FP+TN). Hitung MCC₀ sesuai Bagian 4.5. Throughput = processed/duration_s. Latensi inferensi dihitung dari fitur tersedia hingga keputusan. Laporkan jumlah sesi valid per metrik jika berbeda.
- Tabel 10 memakai sesi lengkap yang dipasangkan menurut skenario, ID, asal model, model, benih dan kuota. Rata-ratakan metrik per sesi dengan bobot sama. Jumlahkan kejadian. Hitung penghematan dari rerata P2 dikurangi rerata P3, dibagi rerata P2 untuk persentase jika penyebut positif. Bandingkan keempat hitungan matriks dan updates untuk setiap pasangan. Jangan mengisi pasangan yang hilang dengan nol.
- Tabel 11 memakai baris adaptif. Laporkan rerata CPU berbobot durasi, RAM maksimum, total processed dibagi total durasi dan total dropped dibagi total received. Hitung persentil gabungan dari catatan waktu per kejadian. Bila hanya tersedia ringkasan per sesi, tampilkan per sesi dan jangan merata-ratakan persentil sebagai persentil gabungan.
- Sebelum publikasi, laporkan sesi gagal dan data tanpa label. Pindahkan hanya tabel terukur ke bagian hasil, jelaskan keterbatasannya, lalu sesuaikan abstrak dan kesimpulan. Hindari menyebut pemutaran ulang sebagai serangan langsung.
