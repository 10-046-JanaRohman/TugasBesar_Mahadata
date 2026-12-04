# Analisis COVID-19 dan Prediksi Kasus Global

Tugas Besar Mahadata IF25-40402, Teknik Informatika, Institut Teknologi Sumatera.
Kelompok **9**, kelas **R**, semester ganjil 2026/2027.
Dosen: Meida Cahyo Untoro, S.Kom., M.Kom.
Repositori: https://github.com/10-046-JanaRohman/TugasBesar_Mahadata

## 1. Ringkasan

Proyek melanjutkan topik Minggu 8 dan eksplorasi Minggu 9 menggunakan dua snapshot CSV COVID-19 dan vaksinasi. Spark SQL mengintegrasikan data berdasarkan ISO negara dan tanggal; Spark MLlib membandingkan regresi linear dan Random Forest untuk memprediksi rerata kasus per juta per hari pada tujuh hari berikutnya. Pemisahan waktu membuang origin yang labelnya melintasi batas subset. Dari 68.534 observasi eligible di 215 negara/teritori, 15.777 menjadi data uji. Regresi linear menghasilkan MAE uji 228,29, RMSE 533,55, dan R² 0,855; persistensi memiliki MAE uji 264,63 tetapi **lebih baik pada validasi**. Benchmark agregasi replikasi 10x mencapai speedup 2,45x pada empat core/delapan partisi dibanding satu core/dua partisi, seluruhnya pada satu komputer.

## 2. Anggota dan Peran

Pembagian berikut adalah pembagian materi untuk ditinjau dan dipresentasikan. Ini bukan klaim bahwa riwayat commit setiap anggota sudah tersedia.

| Nama | NIM | Materi yang dipelajari/dipresentasikan | Akun Git |
|---|---|---|---|
| Jana Rohman Wasiso | 123140046 | Masalah, keputusan, etika dan koordinasi | 10-046-JanaRohman |
| Adelia Ramadani | 123140183 | Fitur, model dan evaluasi temporal | Belum diberikan |
| Yuni Okta Safitri | 123140213 | Benchmark dan dasbor | Belum diberikan |
| Exaudi Amin Hutasoit | 123140161 | Ingesti, pembersihan, join dan serving | Belum diberikan |

## 3. Arsitektur Pipeline

![Arsitektur implementasi](docs/arsitektur.png)

CSV → validasi dan transformasi Spark SQL → evaluasi Spark MLlib → CSV hasil → dokumen TinyDB → dasbor lokal. Implementasi ini single-node; HDFS/MongoDB pada rancangan Minggu 13 belum diterapkan. TinyDB adalah penyimpanan dokumen untuk demo, bukan bukti sistem terdistribusi atau pengujian CAP.

| Tahap | Teknologi | Berkas utama |
|---|---|---|
| Ingesti dan validasi | Spark DataFrame | `src/ingest.py` |
| Pemrosesan | Spark SQL, calendar windows | `src/processing.py` |
| Analitik dan ML | Spark MLlib | `src/modeling.py`, `src/pipeline.py` |
| Penyimpanan hasil | CSV dan TinyDB | `src/serving.py` |
| Visualisasi | HTTP lokal, HTML | `src/dashboard.py` |
| Kinerja paralel | Spark local[1], [2], [4] | `src/benchmark.py` |

## 4. Data

| Berkas | Baris | Kolom | Ukuran |
|---|---:|---:|---:|
| `owid-covid-data.csv` | 320.272 | 68 | 87.495.372 byte |
| `country_vaccinations.csv` | 86.512 | 15 | 17.733.817 byte |

Sumber dan skema: [data/README.md](data/README.md). Data agregat negara, tanpa identitas pasien. Salin **dua snapshot model** ke `data/raw/`; WHO Minggu 9 bersifat opsional untuk EDA. Data mentah tidak dimasukkan ke Git/ZIP. Hash model dicatat pada `results/run_manifest.json`. Unduhan terbaru dapat berbeda sehingga tidak menjamin angka identik. `data/sample/` berisi data **sintetis**, untuk memeriksa alur dan bukan sumber hasil penelitian.

Periode analisis model 1 Januari 2021–29 Maret 2022. Kasus negatif/kosong dikeluarkan dari window valid. Cakupan vaksin kosong tidak dianggap nol; nilai terakhir hanya dibawa maju maksimal 28 hari. Nilai cakupan di luar 0–100 tidak dipakai sebagai fitur. `src/eda_week9.py` mereproduksi pemeriksaan WHO Minggu 9 pada periode 2021–2023, tetapi WHO tidak dijoin ke model. Carry-forward dimulai dari periode Januari 2021; observasi vaksin sebelum periode tersebut tidak dibawa ke awal panel.

## 5. Lingkungan dan Versi

| Komponen | Lingkungan yang diuji |
|---|---|
| OS | Windows 11 |
| Python | 3.12.16 |
| Java | Temurin/OpenJDK 17 |
| Spark / PySpark | 3.5.3 |
| matplotlib | 3.9.2 |
| TinyDB | 4.8.2 |

Gunakan Python 3.12 dan Java 17. Atur `JAVA_HOME` ke folder JDK dan tambahkan bin-nya ke PATH. Pada Windows, letakkan proyek dan JDK di jalur sederhana tanpa karakter non-ASCII, misalnya `C:\Mahadata`. Peringatan winutils pada pengujian ini tidak menghalangi operasi yang dipakai; penulisan HDFS/Parquet belum diuji. Linux/WSL dapat dipakai bila instalasi Spark Windows bermasalah. Versi dependensi langsung dipatok pada `requirements.txt`; detail lingkungan hasil ada di manifest.

## 6. Cara Menjalankan Ulang

Jalankan semua perintah dari folder yang memuat README ini. Jika memakai ZIP, ekstrak terlebih dahulu. Jika memakai Git:

```bash
git clone https://github.com/10-046-JanaRohman/TugasBesar_Mahadata.git
cd TugasBesar_Mahadata
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

**Demo cepat dari hasil yang sudah disertakan** (tidak memerlukan CSV mentah atau Java):

```bash
python -m pip install tinydb==4.8.2
python -m src.serving
python -m src.dashboard
```

Buka http://127.0.0.1:8765, pilih ISO negara, tekan Tampilkan. Hentikan dengan Ctrl+C. Tanggal origin adalah tanggal ketika prediksi dibuat secara retrospektif; aktual adalah rerata t+1 hingga t+7. Dasbor menampilkan hasil eksperimen, bukan prediksi kondisi saat ini.

**Reproduksi penuh** setelah menyalin dua CSV asli ke `data/raw/`:

```bash
python -m src.check_data
python -m unittest discover -s tests -v
python -m src.pipeline --raw-dir data/raw
python -m src.serving
python -m src.benchmark --raw-dir data/raw
python -m src.plot_results
# opsional, jika WHO Minggu 9 sudah disalin ke data/raw
python -m src.eda_week9 --raw-dir data/raw
```

Alternatif Linux: `bash scripts/run_pipeline.sh` lalu `bash scripts/run_eval.sh`.
Alternatif PowerShell: `./scripts/run_pipeline.ps1` lalu `./scripts/run_eval.ps1`.
Data pada folder lain: `python -m src.pipeline --raw-dir "C:\lokasi\data"`.
Pipeline penuh yang tercatat memerlukan sekitar **138 detik** pada mesin pengujian; waktu instalasi dependensi dan benchmark terpisah. Waktu dapat berubah menurut mesin. Seed model 42.

Uji alur menggunakan sampel sintetis, simpan terpisah agar hasil resmi tidak tertimpa:

```bash
python -m src.pipeline --raw-dir data/sample --results results_sample
```

Keluaran utama: `metrics.csv`, `predictions.csv`, `monthly.csv`, `associations.csv`, `errors_by_country.csv`, `run_manifest.json`. Benchmark menghasilkan `benchmark.json`. Serving membuat `data/processed/serving.json` dari hasil prediksi yang disertakan. Notebook `notebooks/demo_dan_eksplorasi.ipynb` menjelaskan hasil tanpa memerlukan Spark untuk membuka tabel; keluaran sel dibersihkan. Untuk notebook, pasang Jupyter secara opsional (`python -m pip install notebook`) atau buka melalui VS Code/Jupyter yang sudah tersedia; ini tidak diperlukan untuk pipeline `.py`.

**Buka di Google Colab:** [demo dan eksplorasi hasil](https://colab.research.google.com/github/10-046-JanaRohman/TugasBesar_Mahadata/blob/main/notebooks/demo_dan_eksplorasi.ipynb). Sel pertama akan mengambil repositori publik secara otomatis sehingga tabel dan gambar pada `results/` tersedia.

Notebook prototipe Spark MLlib Minggu 10 juga disertakan dan di-commit ke GitHub: [Mahadata_COVID19_Baseline_Spark.ipynb](https://colab.research.google.com/github/10-046-JanaRohman/TugasBesar_Mahadata/blob/main/notebooks/Mahadata_COVID19_Baseline_Spark.ipynb). Notebook ini memerlukan Java/PySpark dan dua CSV di `/content` atau Google Drive. Minggu 11 didokumentasikan sebagai kebutuhan keputusan; tidak ada notebook Colab Minggu 12 terpisah pada berkas kelompok yang tersedia.

## 7. Hasil Utama

| Model | MAE validasi | MAE uji | RMSE uji | R² uji |
|---|---:|---:|---:|---:|
| Persistensi (mean7) | 53,20 | 264,63 | 595,91 | 0,819 |
| Linear Regression | 57,33 | 228,29 | 533,55 | 0,855 |
| Random Forest | 59,42 | Tidak dievaluasi | Tidak dievaluasi | Tidak dievaluasi |

MAE/RMSE memiliki satuan kasus per juta per hari. R² bukan persentase akurasi. Linear dipilih **di antara kandidat ML**, bukan sebagai pemenang seluruh baseline pada validasi. Kandidat terpilih di-refit dengan train+validation; data test tidak digunakan untuk menentukan parameter. Penurunan MAE uji terhadap persistensi 13,73% hanya berlaku pada periode uji ini.

Split: train 33.641, validasi 16.402, test 15.777; 2.714 baris eligible tidak dipakai karena purge/batas horizon. Tidak ada label train memasuki origin validasi atau label validasi memasuki origin test. Fitur: mean7, previous7, trend, cakupan vaksin, log1p populasi, indeks hari. Trend berkorelasi sempurna dengan selisih dua rerata; regularisasi digunakan, koefisien tidak ditafsirkan kausal.

| Core / partisi | Median 3 run (detik) | Speedup |
|---|---:|---:|
| 1 / 2 | 11,435 | 1,000x |
| 2 / 4 | 6,635 | 1,723x |
| 4 / 8 | 4,667 | 2,450x |

Benchmark memakai 3.202.720 baris hasil replikasi 10x OWID, bukan data baru. Setiap konfigurasi memakai satu warm-up dan tiga run, tanpa cache Spark. Timer mencakup action agregasi hingga collect, tidak termasuk startup JVM dan pembentukan awal DataFrame. Core dan partisi berubah bersama; efek masing-masing tidak dapat dipisahkan. Cache OS dan urutan konfigurasi dapat memengaruhi waktu. ML memakai data asli, tanpa replikasi.

Korelasi pooled vaksinasi terhadap kasus pada lag 0/14/28 hari berturut-turut 0,307/0,317/0,325. Terhadap kematian: −0,003/0,001/0,007. Sampel berbeda menurut ketersediaan pasangan. Angka ini **tidak mengukur efektivitas vaksin secara kausal**, tidak mengendalikan gelombang, pengujian, negara, atau waktu. Detail `results/associations.csv`.

## 8. Struktur Repositori

```text
README.md, LICENSE, requirements.txt, .gitignore
config/project.json       identitas kelompok dan seed
data/README.md            sumber, lisensi, skema dan cara memperoleh data
data/sample/              CSV sintetis untuk uji alur
src/                      modul pipeline, model, serving, dasbor dan benchmark
notebooks/                notebook penjelasan, tanpa output sel
scripts/                  perintah Linux dan PowerShell
tests/                    uji implementasi window, null dan split waktu
results/                  tabel/gambar hasil eksekusi asli
docs/                     panduan presentasi dan diagram
```

Sesuai pengumuman terbaru, pengumpulan hanya **PPTX dan kode**, tanpa laporan tertulis. Presentasi diserahkan sebagai `Tubes_Mahadata_R_9.pptx`; paket kode `Tubes_Mahadata_R_9.zip`. Folder laporan lama tidak termasuk paket final.

## 9. Etika, Keamanan, dan Lisensi

Data historis agregat rentan bias pengujian, keterlambatan pelaporan, revisi snapshot, dan seleksi complete-case. Tidak tersedia evaluasi rolling-origin, interval prediksi, atau validasi negara baru. Jangan gunakan untuk diagnosis atau keputusan klinis. Server demo hanya bind localhost. Tidak ada password/API key yang diperlukan. Lisensi MIT berlaku pada kode proyek dan data sintetis, tidak mengubah hak atas data sumber atau template kampus. Paket tidak menyertakan CSV mentah.

**Pernyataan bantuan AI:** kode, dokumentasi, dan slide disusun dengan bantuan OpenAI Codex. Angka berasal dari eksekusi Spark pada dua CSV pengguna; bukan angka contoh. Kelompok bertanggung jawab meninjau, menjalankan ulang, memahami, dan menjelaskan hasil. Riwayat kontribusi asli tidak digantikan oleh pembagian materi atau commit yang mengatasnamakan anggota lain.

## 10. Pustaka dan Ucapan Terima Kasih

- Apache Software Foundation. (2024). *MLlib: Main guide, Spark 3.5.3*. https://downloads.apache.org/spark/docs/3.5.3/ml-guide.html (Apache License 2.0).
- Mathieu et al. (2021). *A global database of COVID-19 vaccinations*. Nature Human Behaviour, 5, 947–953. https://doi.org/10.1038/s41562-021-01122-8
- Hasell et al. (2020). *A cross-country database of COVID-19 testing*. Scientific Data, 7, 345. https://doi.org/10.1038/s41597-020-00688-8
- Our World in Data. *Coronavirus pandemic: cases*. https://ourworldindata.org/covid-cases
- Sumber Kaggle dan metadata lisensi dijelaskan di `data/README.md`.
- TinyDB (MIT), matplotlib (Matplotlib/PSF license). Template presentasi: mata kuliah Mahadata IF25-40402.

Lihat `docs/PANDUAN_PRESENTASI.md` untuk pembagian penjelasan dan jawaban pertanyaan yang mungkin diajukan.
