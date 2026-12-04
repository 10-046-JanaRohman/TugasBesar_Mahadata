"""Entry point: python -m src.pipeline --raw-dir data/raw."""
import argparse
import csv
import hashlib
import json
import platform
import time
from pathlib import Path
from pyspark.sql import SparkSession, functions as F
from .ingest import read_sources
from .processing import make_features, split_time
from .modeling import fit_models


def write_csv(path, records):
    """Tabel kecil saja dibawa ke driver, bukan seluruh data mentah."""
    if not records:
        return
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--raw-dir', type=Path, default=Path('data/raw'))
    parser.add_argument('--results', type=Path, default=Path('results'))
    parser.add_argument('--master', default='local[2]')
    args = parser.parse_args()
    args.results.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    spark = (SparkSession.builder.master(args.master).appName('Kelompok9-COVID19-final')
             .config('spark.sql.shuffle.partitions', '8').config('spark.driver.memory', '4g')
             .config('spark.ui.enabled', 'false').getOrCreate())
    spark.sparkContext.setLogLevel('ERROR')
    cases, vaccines = read_sources(spark, args.raw_dir)
    daily, features = make_features(cases, vaccines)
    features = features.cache()
    train, valid, test = split_time(features)
    summary = {'python': platform.python_version(), 'os': platform.platform(), 'spark': spark.version,
               'seed': 42, 'master': args.master, 'raw_cases': cases.count(), 'raw_vaccines': vaccines.count(),
               'daily_rows': daily.count(), 'eligible_rows': features.count(),
               'countries': features.select('iso_code').distinct().count(),
               'train': train.count(), 'validation': valid.count(), 'test': test.count(),
               'target': 'mean new cases per million, t+1 through t+7'}
    print(json.dumps(summary), flush=True)
    # Asersi temporal merupakan pemeriksaan utama kebocoran target.
    assert train.agg(F.max('target_end')).first()[0] < valid.agg(F.min('date')).first()[0]
    assert valid.agg(F.max('target_end')).first()[0] < test.agg(F.min('date')).first()[0]
    rows, pred, selected = fit_models(train, valid, test)
    summary['selected_model'] = selected
    write_csv(args.results / 'metrics.csv', rows)
    predictions = [r.asDict() for r in pred.select('iso_code','location','date','target_end','coverage','mean7','label','prediction').orderBy('iso_code','date').collect()]
    write_csv(args.results / 'predictions.csv', predictions)
    # Agregat panel memakai mean antarnegara, bukan klaim rerata penduduk dunia.
    monthly = daily.groupBy(F.date_format('date','yyyy-MM').alias('month')).agg(
        F.avg('cases').alias('mean_cases_pm'), F.avg('coverage').alias('mean_coverage'),
        F.count('cases').alias('observed_cases'), F.count('coverage').alias('observed_vax'))
    write_csv(args.results / 'monthly.csv', [r.asDict() for r in monthly.orderBy('month').collect()])
    associations = []
    for lag in [0, 14, 28]:
        exposure = daily.select('iso_code', F.date_add('date', lag).alias('date'), F.col('coverage').alias('exposure'))
        panel = daily.select('iso_code','date','cases','new_deaths_per_million').join(exposure, ['iso_code','date'])
        for outcome in ['cases','new_deaths_per_million']:
            paired = panel.dropna(subset=['exposure',outcome])
            associations.append({'lag_days': lag, 'outcome': outcome, 'n': paired.count(),
                                 'pearson': paired.stat.corr('exposure',outcome)})
    write_csv(args.results / 'associations.csv', associations)
    error = pred.withColumn('abs_error', F.abs(F.col('prediction') - F.col('label')))
    write_csv(args.results / 'errors_by_country.csv', [r.asDict() for r in error.groupBy('location').agg(
        F.count('*').alias('n'), F.avg('abs_error').alias('mae')).orderBy(F.desc('mae')).collect()])
    summary['pearson_coverage_cases'] = features.stat.corr('coverage','mean7')
    summary['elapsed_seconds'] = time.perf_counter() - start
    summary['source_sha256'] = {name: hashlib.sha256((args.raw_dir / name).read_bytes()).hexdigest()
                                for name in ['owid-covid-data.csv', 'country_vaccinations.csv']}
    (args.results / 'run_manifest.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(rows, indent=2), flush=True)
    spark.stop()


if __name__ == '__main__':
    main()
