## 12. Dataset dan Skenario Eksperimen

**Data penelitian**  
Studi deteksi menggunakan rekaman trafik, antara lain CIC-IDS2017, CSE-CIC-IDS2018, CIC-DDoS2019 dan UNSW-NB15. Simulator akan memodelkan dampak tindakan terhadap layanan.

| Skenario | Perbandingan utama | Pertanyaan yang diuji |
|---|---|---|
| Pertahanan lokal | Kebijakan dengan dan tanpa LLM serta dengan dan tanpa batas ketidakpastian | Kapan penundaan tindakan otomatis mengurangi kerugian pada kuota analis tetap? |
| Pertahanan kolaboratif | Detektor lokal dan federatif, masing-masing dengan dan tanpa bukti eksternal | Organisasi mana yang memperoleh manfaat atau mengalami kerugian setelah berbagi bukti? |

### Catatan penyaji halaman 12

**Hanya untuk penyaji. Jangan tampilkan di slide PPT.**

*Tunjuk baris pertahanan lokal.*

Saya akan memutar ulang kejadian yang sama dengan kondisi awal dan kapasitas analis yang setara. Hipotesis saya, menunda tindakan otomatis saat ketidakpastian tinggi dapat menurunkan kerugian. Pengujian lintas hari atau jaringan akan menunjukkan apakah hasilnya bertahan ketika trafik berubah.

*Tunjuk baris pertahanan kolaboratif.*

Selanjutnya, saya akan mempertahankan detektor yang sama dan mengubah akses ke bukti eksternal. Laporan yang melengkapi bukti lokal mungkin membantu satu organisasi, tetapi merugikan organisasi lain. Saya juga akan menguji laporan yang terlambat, berulang atau bertentangan. Kewenangan tetap berada di organisasi masing-masing.

**Rincian pembanding jika ditanyakan penguji**

- B0 dan B1 membandingkan ambang tetap dengan kebijakan berbasis skor terkalibrasi dan biaya aset.
- B3 dan B4 menguji manfaat tambahan LLM pada batas ketidakpastian yang sama.
- B3 dan B2 menguji manfaat pembatasan otonomi ketika kedua kebijakan menggunakan LLM.

| Model deteksi | Bukti lokal saja | Bukti lokal dan eksternal |
|---|---|---|
| Lokal | F0 | F2 |
| Federatif | F1 | F3 |

F1 dibandingkan dengan F0 mengukur manfaat pelatihan federatif. Perbandingan F3 dengan F1 serta F2 dengan F0 mengukur manfaat tambahan bukti eksternal pada masing-masing jenis detektor.

---

## 13. Skenario dan Parameter Evaluasi

| Skenario | Parameter evaluasi |
|---|---|
| Ancaman tanpa peringatan atau respons terlambat | Jumlah serangan tanpa respons tepat waktu dan dampak ancaman tersisa |
| Tindakan otomatis mengganggu layanan normal | Durasi gangguan, keberhasilan pembatalan dan waktu pemulihan |
| Laporan eksternal terlambat, berulang atau bertentangan | Perubahan keputusan dan selisih kerugian per organisasi |

**Ukuran utama**  
Kerugian simulasi per 1.000 aliran pada kuota tinjauan analis yang sama.

**Kerugian per 1.000 aliran = 1.000 × (biaya ancaman tersisa + biaya gangguan layanan + biaya tinjauan) / jumlah seluruh aliran**

- Perhitungan mencakup serangan yang tidak memicu peringatan. Satu gangguan layanan hanya dihitung sekali meskipun memengaruhi banyak aliran.
- Ukuran pendamping mencakup pelanggaran kebijakan dan proporsi keputusan otomatis.
- Evaluasi melaporkan hasil setiap organisasi, termasuk klien yang mengalami kerugian terbesar akibat kolaborasi.
- Penilai dampak terpisah dari pembuat kebijakan. Uji sensitivitas memeriksa pengaruh perubahan asumsi biaya.
