# Paper 12 — Kapan NIDS Boleh Merespons secara Mandiri?

**Judul kerja** — Pertahanan Jaringan Otonom Berbasis Risiko dengan Model Bahasa Besar yang Mengacu pada Bukti dan Batas Ketidakpastian

**Status** — Draf ide berbahasa Indonesia. Target pengembangan Scopus Q1. Seluruh metode dan hipotesis di bawah ini masih berupa rancangan.

## Posisi dalam disertasi

Paper ini merupakan paper penutup pertama dalam [roadmap disertasi](roadmap_disertasi.md). Fokusnya adalah membuktikan kapan satu organisasi layak mendelegasikan keputusan kepada sistem dan bagaimana hasil mitigasinya diperiksa.

## 1. Masalah penelitian

Sebuah NIDS memberi skor ancaman yang sama untuk dua aliran. Aliran pertama menuju perangkat uji, sedangkan aliran kedua menuju layanan penting. Jika tindakan yang salah bisa mengganggu layanan, apakah sistem boleh memberikan respons yang sama?

[Paper 11](paper11.md) melaporkan validitas sintaks aturan mitigasi sebesar 99,18%, tetapi efektivitas operasionalnya belum diuji. Pada proyeksi fusi dengan bobot 0,5, MCC membaik sementara recall serangan turun dari 0,9854 menjadi 0,9438. Temuan itu memotivasi pemisahan tiga hal yang perlu dinilai sendiri-sendiri, yaitu ketepatan deteksi, dukungan bukti untuk penjelasan, dan konsekuensi keputusan.

Paper ini berfokus pada **satu organisasi**. Detektor menghasilkan peringatan, LLM menafsirkan bukti, dan mesin kebijakan menentukan apakah usulan layak dijalankan dalam simulator. Nilai tambah LLM harus diukur terhadap pembanding yang menerima bukti dan anggaran tinjauan yang sama.

## 2. Pertanyaan riset

| RQ | Pertanyaan | Pengujian utama |
|---|---|---|
| RQ1 | Apakah LLM memperbaiki keputusan setelah skor detektor, konteks aset, dan kebijakan disamakan? | Bandingkan kerugian rata-rata dengan pengambil keputusan tanpa LLM. |
| RQ2 | Kapan sistem perlu menyerahkan keputusan kepada analis? | Ukur risiko pada beberapa tingkat cakupan keputusan otomatis dan kapasitas analis. |
| RQ3 | Apakah penjelasan yang didukung bukti menghasilkan keputusan lebih aman? | Hilangkan SHAP atau sumber pengetahuan secara bergantian dan audit klaim yang tidak didukung. |
| RQ4 | Apakah batas otonomi yang dipilih pada data validasi tetap aman di hari atau domain baru? | Bekukan ambang sebelum pengujian lintas hari dan lintas dataset. |

## 3. Mekanisme yang diusulkan

1. **Deteksi.** Gunakan keluaran detektor Paper 11 sebagai titik awal. Simpan ID aliran, skor, ketidaksetujuan antarmodel dan atribusi fitur. Pisahkan label asli dari masukan pengambil keputusan.
2. **Penyusunan bukti.** Tambahkan tingkat kepentingan aset, biaya gangguan, dan kebijakan organisasi. Jika metadata tidak tersedia, gunakan skenario sintetis yang ditetapkan sebelum melihat hasil uji.
3. **Penalaran LLM.** Minta keluaran terstruktur berisi usulan respons, ID bukti pendukung, informasi yang belum diketahui, dan alasan meminta tinjauan. Catat versi model, prompt, serta sumber pengetahuan.
4. **Pemeriksaan kebijakan.** Komponen terpisah memeriksa izin, kelengkapan bukti dan batas risiko. Ketidakpastian dihitung dari data validasi, termasuk kalibrasi skor dan ketidaksetujuan model. Keyakinan yang dilaporkan LLM hanya menjadi sinyal tambahan.
5. **Simulasi.** Pilihan akhir mencakup pemantauan, permintaan tinjauan, atau pembatasan sementara yang dapat dibatalkan dalam simulasi. Catat usulan awal, keputusan akhir, alasan perubahan, dan dampak simulasi. Tidak ada perubahan pada jaringan produksi.

### Contoh kasus untuk diskusi

Jika model mendeteksi ancaman dengan skor tinggi tetapi bukti tidak lengkap pada layanan kritis, mesin kebijakan dapat meminta tinjauan. Eksperimen perlu menghitung biaya waktu tunggu dan risiko serangan yang dibiarkan selama menunggu. Mengalihkan semua kasus ke analis juga memiliki konsekuensi.

## 4. Eksperimen awal

Mulai dari [notebook Paper 11](notebooks/) dan hasil UNSW-NB15. Gunakan CSE-CIC-IDS2018 sebagai kandidat validasi eksternal setelah memeriksa kesetaraan fitur dan ketersediaan hasil. Evaluasi seluruh aliran uji, termasuk yang tidak diteruskan ke LLM. Jika hanya tersedia sampel eskalasi, laporkan hasilnya secara terpisah dan tandai setiap proyeksi.

| Kode | Pembanding | Tujuan |
|---|---|---|
| B0 | Detektor dengan ambang tetap | Acuan keputusan sederhana |
| B1 | Skor terkalibrasi, biaya aset dan kebijakan tanpa LLM | Acuan utama untuk mengukur manfaat LLM |
| B2 | Bukti dan kebijakan yang sama dengan B1, ditambah LLM | Mengukur perubahan keputusan akibat LLM |
| B3 | B2 dengan penolakan otomatis atas keputusan yang terlalu tidak pasti | Mengukur manfaat pembatasan otonomi |
| B4 | B1 dengan batas ketidakpastian yang sama seperti B3 | Mengisolasi manfaat LLM pada sistem lengkap |

Kontras utama adalah B3 terhadap B4. Berikan akses yang sama ke informasi terstruktur, termasuk hasil pencarian pengetahuan. Uji B3 tanpa SHAP dan tanpa pencarian pengetahuan secara terpisah. Samakan kuota analis, jumlah kasus yang diproses dan kebijakan. Laporkan juga biaya token, latensi persentil ke-95 dan variasi antarulangan LLM.

## 5. Bagaimana menentukan keputusan yang baik?

Dataset deteksi menyediakan label trafik. Label itu belum menentukan respons terbaik. Sebelum eksperimen, susun matriks kerugian berdasarkan jenis kejadian, kepentingan aset, tindakan dan waktu tunggu. Gunakan skenario biaya rendah, sedang dan tinggi. Minta penilai independen menelaah sebagian kasus tanpa mengetahui metode yang mengusulkan respons.

**Ukuran utama** adalah rata-rata kerugian simulasi per 1.000 aliran pada kuota tinjauan tetap. Laporkan juga jumlah tindakan merugikan per 1.000 aliran normal, serangan tanpa respons tepat waktu, pelanggaran kebijakan yang diusulkan dan yang lolos, serta proporsi keputusan otomatis. Tampilkan kurva risiko terhadap cakupan otomatis agar penurunan risiko akibat meningkatnya penolakan terlihat.

Pisahkan data pelatihan, kalibrasi dan uji. Bandingkan keputusan pada ID yang sama. Gunakan interval kepercayaan berpasangan dengan pengelompokan menurut sesi atau hari bila jumlah kelompok memadai. Laporkan variasi antarhari secara terpisah jika jumlah hari terlalu sedikit.

### 5.1 Verifikasi setelah tindakan

Putar ulang kejadian yang sama pada dua cabang simulasi, yaitu kebijakan yang diuji dan pemantauan tanpa tindakan otomatis. Samakan kondisi awal, waktu kedatangan, dan gangguan acak. Catat dampak ancaman tersisa, waktu gangguan layanan normal, waktu pemulihan serta keberhasilan pembatalan tindakan. Jika kondisi layanan memburuk atau bukti tetap tidak memadai, simulator menguji pembatalan atau eskalasi kepada analis.

Label trafik tidak menunjukkan apa yang akan terjadi setelah tindakan. Laporkan asumsi perubahan kondisi layanan dan uji sensitivitas terhadap efektivitas mitigasi, durasi gangguan serta keterlambatan analis. Pisahkan dampak simulasi dari metrik deteksi teramati. Serahkan kebijakan lokal yang dibekukan dan rekam jejak keputusan sebagai acuan Paper 13.

## 6. Kontribusi yang ingin dibuktikan

- Prosedur untuk memilih batas otonomi dengan mempertimbangkan risiko dan kapasitas analis.
- Evaluasi hubungan antara dukungan bukti, perubahan keputusan dan dampak terhadap layanan.
- Pengukuran manfaat tambahan LLM terhadap kebijakan tanpa LLM yang setara. Jika manfaatnya kecil atau negatif, identifikasi kondisi ketika LLM lebih berguna sebagai penjelas bagi analis.

## 7. Catatan terbuka

- [ ] Periksa apakah ID hasil inferensi Paper 11 dapat dipasangkan dengan seluruh aliran uji.
- [ ] Tentukan sumber konteks aset, biaya respons dan kapasitas analis bersama promotor.
- [ ] Pilih model lokal dan model pembanding yang dapat direplikasi.
- [ ] Verifikasi literatur dan perbedaan metode sebelum menyatakan kebaruan.

**Batas dengan [Paper 13](paper13.md)** — Seluruh keputusan di sini memakai informasi satu organisasi. Manfaat pertukaran bukti antarklien diuji secara terpisah.

**Bahan ide** — [Judul 1 dan 2](referensi/judul.md), [survei LLM](referensi/llm_survey.md), [integrasi LLM dan IDS](referensi/referensi2.md).
