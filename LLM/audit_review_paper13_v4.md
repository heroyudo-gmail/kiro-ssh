# Audit penilaian Paper 13 versi 4

Catatan penulis untuk revisi berikutnya. Skor reviewer 91/100 dan rekomendasi *Major Revision* mencerminkan penilaian atas naskah. Prioritas selanjutnya adalah menguji generalisasi dan membatasi klaim sesuai bukti. Pertahankan D1–D4 dan keluarga kebijakan yang ada.

## MC1 — Audit ROC-AUC untuk Section 5.7

Kami merekonstruksi skor XGBoost menggunakan pembagian data sumber yang sama. D3 dan D4 menerapkan dua fungsi isotonik secara terpisah pada vektor skor mentah yang identik. D3 menggunakan kalibrator UNSW, sedangkan D4 menggunakan 10.486 aliran CIC untuk kalibrasi. Evaluasi memakai 1.038.084 aliran lain dari 14 Februari 2018, terdiri atas 377.102 serangan dan 660.982 aliran normal. Seluruh hasil di bawah berlaku pada satu hari tersebut.

| Skor | ROC-AUC | AP | Skor unik | Pasangan seri | ECE (10 bin) | Brier |
|---|---:|---:|---:|---:|---:|---:|
| XGBoost mentah | 0,3616 | 0,3981 | 20.189 | 0,67% | 0,5782 | 0,5352 |
| D3 | 0,3927 | 0,3975 | 637 | 17,75% | 0,5919 | 0,5729 |
| D4 | 0,5746 | 0,4030 | 30 | 48,17% | 0,0094 | 0,2260 |
| Logistik pada skor mentah CIC | 0,6384 | 0,5005 | 20.189 | 0,67% | 0,2344 | 0,1787 |
| Prevalensi kalibrasi CIC | 0,5000 | 0,3633 | 1 | 100% | 0,0036 | 0,2313 |

Median skor mentah serangan hanya 0,0574, sedangkan median trafik normal mencapai 0,1322. Pada D3, persentil ke-95 skor serangan hanya 0,0035, sementara kuartil atas trafik normal mencapai 0,9458. Pola ini menjelaskan rendahnya kemampuan pemeringkatan pada hari uji. Penyebab pergeseran skor masih perlu diuji pada hari lain.

Dari 249.257.634.164 pasangan serangan–normal, pasangan dengan skor serangan lebih tinggi mendapat kredit 1, skor sama mendapat 0,5, dan skor lebih rendah mendapat 0. Kedua transformasi isotonik mempertahankan urutan lemah skor mentah tanpa membalik pasangan. Jika proporsi seluruh pasangan yang semula salah urut lalu seri adalah a dan yang semula benar lalu seri adalah b, perubahan AUC terhadap skor mentah sama dengan (a − b)/2.

| Kalibrator | Salah menjadi seri | Benar menjadi seri | Perubahan AUC terhadap skor mentah |
|---|---:|---:|---:|
| D3 | 11,6559% | 5,4230% | +0,031164 |
| D4 | 45,0507% | 2,4473% | +0,213017 |

Selisih AUC D4 terhadap D3 sebesar **+0,181853** terjelaskan seluruhnya oleh perbedaan pengelompokan pasangan. Keduanya dibandingkan dengan skor mentah karena D4 tidak menerima keluaran D3 sebagai masukan. Kenaikan ini belum menunjukkan kelayakan respons. Dalam pencarian B9 sebelumnya, seluruh ambang yang diuji pada D4 gagal memenuhi kendala gabungan.

Regresi logistik diagnostik menggunakan probabilitas mentah sebagai satu prediktor, C = 1 dan baris kalibrasi yang sama dengan D4. Koefisien −7,4623 dan intersep 0,4091 menghasilkan fungsi menurun. AUC menjadi 1 − AUC mentah karena seluruh pasangan yang semula berbeda skor berbalik urutan. Pembanding ini belum diuji sebagai kebijakan operasional. Prediktor konstan menunjukkan bahwa ECE rendah saja tidak cukup untuk menilai pemeringkatan.

### Reproduksi lokal

Jalankan `py LLM/notebook13/l12_22_auc_audit.py` dari akar proyek dengan data lokal dan keluaran tahap 14 serta 20 tersedia. Skrip memeriksa pemisahan indeks, monotonisitas, dekomposisi AUC, kesesuaian dengan scikit-learn dan hasil lama D3, D4 serta prediktor konstan. Hasil lengkap ada pada [ranking.csv](notebook13/out_l12_22/ranking.csv) dan [classes.csv](notebook13/out_l12_22/classes.csv).

## Keputusan dan pekerjaan terbuka

1. **MC2.** Bekukan model, kalibrator termasuk D4, ambang dan kebijakan sebelum menguji minimal dua hari CIC tambahan. Laporkan setiap hari terpisah. Dua ratus ulangan simulator hanya mengukur variasi bersyarat pada trafik yang tersedia.
2. **MC3.** Usulan RQ2 untuk bukti saat ini berbunyi “Pada panel aliran terpilih, bagaimana fusi selektif skor LLM mengubah kerugian simulasi, gangguan layanan dan jumlah permintaan tinjauan pada kebijakan berambang tetap?” Bandingkan B3 dengan B4 dan B10 dengan B9. Panel 366 aliran berdurasi 21,96 menit tidak mendukung estimasi puncak per jam. Jika mempertahankan RQ2 awal, perlukan trafik representatif, akses bukti setara, kalibrasi terpisah dan pencarian ulang kedua kebijakan dengan pengujian terpisah.
3. **MC4.** Ulangi pencarian pada B4 dan B6 untuk D1–D4. Pisahkan hasil pencarian dari evaluasi kebijakan beku. Periksa kebutuhan data kalibrasi B6 dan cegah penggunaan label uji untuk penetapan ambang. Bedakan pembanding selalu memantau dan oracle berakses label dari kebijakan yang dapat diterapkan.
4. **MC5.** Uji skenario hipotetis untuk batas kerugian, gangguan, tinjauan per jam dan toleransi risiko berturut-turut (500, 350, 150, 1%), (650, 500, 200, 5%) dan (800, 650, 250, 10%). Pada nol pelanggaran, batas atas satu sisi 95% adalah 1 − 0,05^(1/n). Untuk toleransi 1% diperlukan sedikitnya 299 ulangan independen bagi satu kandidat tetap. Pisahkan benih seleksi dan konfirmasi. Batas ini berlaku per kandidat.
5. **MC6.** Tunda CLOUD-01, 02, 03 dan 05 sampai tahap eksternal. Pengukuran layanan dan pemulihan aktual masih terbuka.
6. **Naskah.** Masukkan audit ke §5.7, selaraskan abstrak dan kesimpulan dengan RQ2 yang dipilih, tampilkan cakupan tindakan aktif dan margin pascaseleksi B4/B9, pisahkan efek rata-rata dan variasi bobot aset. Periksa checksum sumber, 73 referensi dan paket reproduksi sebelum pengiriman.
