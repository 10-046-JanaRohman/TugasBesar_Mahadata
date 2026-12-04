"""Reproduksi ringkas EDA Minggu 9 dengan WHO sebagai pembanding.

WHO hanya dipakai untuk pemeriksaan kualitas dan pola deskriptif. Dataset ini
tidak masuk ke fitur atau label model final karena frekuensinya mingguan dan
rentangnya berbeda dari snapshot vaksinasi.
"""
import argparse
import json
from pathlib import Path
from pyspark.sql import SparkSession, functions as F


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--raw-dir', type=Path, default=Path('data/raw'))
    parser.add_argument('--results', type=Path, default=Path('results'))
    args = parser.parse_args()
    who_path = args.raw_dir / 'WHO-COVID-19-global-data.csv'
    if not who_path.is_file():
        raise FileNotFoundError(f'{who_path} tidak ditemukan; salin snapshot WHO Minggu 9 ke data/raw.')
    spark = (SparkSession.builder.master('local[2]').appName('Kelompok9-EDA-Minggu9')
             .config('spark.sql.shuffle.partitions', '4').config('spark.ui.enabled', 'false').getOrCreate())
    spark.sparkContext.setLogLevel('ERROR')
    # File WHO Minggu 9 memakai delimiter titik koma dan tanggal dd/MM/yyyy.
    who = (spark.read.option('header', True).option('sep', ';').csv(str(who_path))
           .withColumn('date', F.to_date('Date_reported', 'dd/MM/yyyy')))
    period = who.filter(F.col('date').between('2021-01-01', '2023-12-31'))
    nulls = period.select(
        (F.sum(F.col('New_cases').isNull().cast('int')) / F.count('*') * 100).alias('pct_null_cases'),
        (F.sum(F.col('New_deaths').isNull().cast('int')) / F.count('*') * 100).alias('pct_null_deaths')).first()
    by_country = period.groupBy('Country').agg(
        F.count('*').alias('n'), F.sum(F.col('New_cases').isNull().cast('int')).alias('null_cases'),
        F.sum(F.col('New_deaths').isNull().cast('int')).alias('null_deaths'))
    empty = by_country.filter((F.col('null_cases') == F.col('n')) & (F.col('null_deaths') == F.col('n')))
    empty_names = [r['Country'] for r in empty.select('Country').collect()]
    cleaned_rows = period.filter(~F.col('Country').isin(*empty_names)).count() if empty_names else period.count()
    duplicate_keys = period.groupBy('Country', 'date').count().filter('count > 1').count()
    output = {
        'source': 'WHO-COVID-19-global-data.csv', 'raw_rows': who.count(),
        'period_rows': period.count(), 'cleaned_rows': cleaned_rows,
        'period_start': '2021-01-01', 'period_end': '2023-12-31',
        'pct_null_cases': float(nulls['pct_null_cases']), 'pct_null_deaths': float(nulls['pct_null_deaths']),
        'all_null_entities_removed': len(empty_names), 'duplicate_country_date_keys': duplicate_keys,
        'role': 'EDA pembanding; tidak masuk model final',
    }
    args.results.mkdir(parents=True, exist_ok=True)
    (args.results / 'eda_week9_summary.json').write_text(json.dumps(output, indent=2), encoding='utf-8')
    print(json.dumps(output, indent=2))
    spark.stop()


if __name__ == '__main__':
    main()
