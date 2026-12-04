"""Simpan prediksi sebagai dokumen TinyDB dan buat ringkasan hasil."""
import csv
from pathlib import Path
from tinydb import TinyDB, Query


def main():
    Path('data/processed').mkdir(parents=True, exist_ok=True)
    with open('results/predictions.csv', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    # Database lokal untuk demo satu pengguna; tidak mengklaim cluster MongoDB/HDFS.
    with TinyDB('data/processed/serving.json') as db:
        table = db.table('predictions')
        table.truncate()  # Hanya mengganti hasil turunan yang dapat diregenerasi.
        table.insert_multiple(rows)
        assert len(table) == len(rows)
        assert table.search(Query().iso_code == 'IDN')
    print(f'Tersimpan {len(rows)} dokumen prediksi pada TinyDB.')


if __name__ == '__main__':
    main()
