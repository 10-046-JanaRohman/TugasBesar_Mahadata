"""Benchmark agregasi identik pada tiga konfigurasi Spark local, bukan cluster."""
import argparse
import json
import statistics
import time
from pathlib import Path
from pyspark.sql import SparkSession, functions as F


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--raw-dir', type=Path, default=Path('data/raw'))
    args = parser.parse_args()
    output = []
    for cores, partitions in [(1, 2), (2, 4), (4, 8)]:
        spark = (SparkSession.builder.master(f'local[{cores}]').appName('covid-benchmark')
                 .config('spark.sql.shuffle.partitions', partitions)
                 .config('spark.sql.adaptive.enabled', 'false')
                 .config('spark.ui.enabled', 'false').getOrCreate())
        spark.sparkContext.setLogLevel('ERROR')
        base = spark.read.option('header', True).csv(str(args.raw_dir / 'owid-covid-data.csv')).select(
            'iso_code', F.substring('date',1,7).alias('month'), F.col('new_cases').cast('double').alias('cases'))
        # Replikasi hanya untuk beban benchmark. Tidak digunakan untuk EDA atau ML.
        workload = base.crossJoin(spark.range(10).withColumnRenamed('id','replica')).repartition(partitions)
        def action():
            return workload.groupBy('iso_code','month','replica').agg(F.sum('cases').alias('cases')).collect()
        action()  # Warm-up JVM; dilaporkan terpisah dari tiga pengulangan terukur.
        durations = []
        for _ in range(3):
            start = time.perf_counter()
            rows = action()  # collect memastikan lazy plan benar-benar dieksekusi.
            durations.append(time.perf_counter() - start)
        output.append({'cores':cores,'partitions':partitions,'replication':10,'repeats_seconds':durations,
                       'median_seconds':statistics.median(durations),'output_groups':len(rows)})
        spark.stop()
    for row in output:
        row['speedup'] = output[0]['median_seconds'] / row['median_seconds']
    Path('results').mkdir(exist_ok=True)
    Path('results/benchmark.json').write_text(json.dumps(output, indent=2))
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
