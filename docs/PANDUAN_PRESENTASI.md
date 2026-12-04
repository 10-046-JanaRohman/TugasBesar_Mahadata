# Panduan memahami kode

Pembagian penjelasan mengikuti peran Minggu 8. Ini rencana pembagian, bukan bukti kontribusi Git.

1. Jana: latar masalah, pemangku kepentingan, etika, batasan data. Jelaskan bahwa hubungan
   vaksinasi dan kasus di tingkat negara tidak membuktikan efek kausal individu.
2. Exaudi: `ingest.py`, `processing.py`, `serving.py`. Kunci join adalah ISO dan tanggal,
   bukan nama negara. Missing tidak sama dengan nol. Window range memakai hari kalender.
3. Adelia: `modeling.py`. Persistence mengulang mean7 terakhir. Regresi linear dan random
   forest dibandingkan berdasarkan MAE validasi, kemudian kandidat ML terbaik di-refit.
4. Yuni: `benchmark.py`, `dashboard.py`. Action collect memicu lazy execution. Speedup
   adalah median waktu konfigurasi satu core dibagi median konfigurasi lain.

## Pertanyaan yang mungkin muncul

**Mengapa target berubah dari Minggu 10?** Target final rerata tujuh hari mengurangi
ketidakstabilan pelaporan harian. Angka evaluasi sebelumnya tidak dapat dibandingkan langsung.

**Bagaimana mencegah leakage?** Fitur hanya memakai tanggal <= origin. Target memakai t+1
sampai t+7. Origin akhir split dibuang bila target_end masuk split berikutnya. Parameter
model tidak ditentukan dari test. Purge terjadi di batas September/Oktober dan Desember/Januari.

**Apakah model kompleks selalu lebih baik?** Tidak. MAE validasi persistence 53,20 lebih rendah
dari Linear Regression 57,33 dan Random Forest 59,42. Linear dipilih sebagai kandidat ML
terbaik, sedangkan untuk penerapan berbasis bukti validasi persistence tetap pilihan konservatif.
Pada test linear mencapai MAE 228,29 versus persistence 264,63, tetapi ini bukan alasan
untuk mengklaim model selalu lebih baik di masa depan.

**Apa arti R2 0,855?** Model menjelaskan sekitar 85,5% variasi label relatif terhadap prediksi
konstan mean label test. Angka ini bukan persentase akurasi dan bukan bukti kausal vaksin.

**Apakah ini Big Data produksi?** Dataset asli sekitar 100 MiB. Spark dipakai untuk pembelajaran
komputasi paralel. Benchmark 10x adalah data replikasi, terpisah dari model. Semua pengukuran
berasal dari satu komputer, bukan klaim performa cluster.

**Mengapa TinyDB?** Serving dokumen lokal memudahkan demo tanpa server. TinyDB bukan pengganti
MongoDB terdistribusi; CAP tidak dievaluasi di deployment single-node. Migrasi cluster merupakan
pekerjaan lanjutan dan harus disetujui bila dosen mensyaratkan MongoDB/HDFS secara khusus.

**Apakah kontribusi sudah terbukti?** Riwayat commit asli harus dilengkapi kelompok. Jangan
membuat commit historis palsu atau mengatasnamakan anggota atas pekerjaan yang belum mereka tinjau.

## Urutan demo

Jalankan tes; tunjukkan manifest dan metrics.csv; jalankan src.serving; jalankan src.dashboard;
buka localhost:8765; ubah negara; jelaskan tanggal origin, akhir target, aktual dan prediksi.
