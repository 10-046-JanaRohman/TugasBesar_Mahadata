# Data proyek

Snapshot pengguna, akses 2026. OWID COVID: 320.272 baris, 68 kolom, 87.495.372 byte.
Vaksinasi: 86.512 baris, 15 kolom, 17.733.817 byte.

Sumber: https://www.kaggle.com/datasets/thedevastator/global-covid-19-data
dan https://www.kaggle.com/datasets/gpreda/covid-world-vaccination-progress.
Sumber asal vaksinasi: Our World in Data. Metadata API Kaggle diperiksa 4 Desember 2026:
mirror global COVID-19 berlabel "Data files © Original Authors"; vaksinasi berlabel
"CC0: Public Domain". Label mirror pertama bukan pemberian lisensi mandiri atas seluruh
isinya. Ikuti atribusi dan ketentuan sumber asli; MIT proyek tidak berlaku pada data sumber.
Data mentah tidak dibundel. Salin dua CSV asli ke data/raw lalu jalankan scripts/get_data.sh.
Checksum run berada di results/run_manifest.json. Unduhan terbaru mungkin berbeda dan
tidak menjamin reproduksi angka historis.

Kunci: iso_code + date. Variabel penting: new_cases_per_million,
new_deaths_per_million, population, people_fully_vaccinated_per_hundred.
Tanggal ISO yyyy-MM-dd; numerik dikonversi ke double. Data agregat, tanpa identitas pasien.
Agregat OWID dikeluarkan menggunakan continent. Kasus kosong tetap null. Cakupan kumulatif
di-forward-fill paling jauh 28 hari; nilai awal kosong tetap kosong. Cakupan di luar 0–100
dikeluarkan dari sampel model, nilai sumber dipertahankan. Semua window memakai hari kalender.
Target rerata tujuh hari masa depan memerlukan tujuh observasi valid.

Replikasi 10 kali hanya dipakai pada benchmark dan diberi kolom replica. Analisis dan ML
tetap memakai observasi asli. Data WHO dari Minggu 9 dipakai oleh `src/eda_week9.py` sebagai
pembanding EDA. Salin `WHO-COVID-19-global-data.csv` ke `data/raw/` bila ingin mereproduksi
ringkasan tersebut. WHO tidak dijoin ke fitur/label model final karena datanya mingguan dan
rentangnya berbeda; model tetap memakai OWID dan vaksinasi.

`sample/` adalah contoh sintetis dua lokasi selama 2021 sampai 29 Maret 2022. Struktur
kolom minimal mengikuti yang dibaca pipeline; angka bukan observasi COVID-19 nyata.
Lisensi sampel sintetis: MIT. Jalankan dengan `--results results_sample` agar tidak
menimpa hasil penelitian. Sampel untuk uji alur, bukan untuk meniru akurasi penelitian.
