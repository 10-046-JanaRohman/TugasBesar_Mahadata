"""Fitur berdasarkan hari kalender, tanpa mengisi kasus kosong dengan nol."""
from pyspark.sql import functions as F, Window


def make_features(cases, vaccines):
    """Target adalah rerata kasus harian per juta selama t+1 hingga t+7."""
    # continent null menandai agregat OWID; Kosovo memiliki continent dan dipertahankan.
    cases = cases.filter(F.col('continent').isNotNull() &
                         F.col('date').between('2021-01-01', '2022-03-29'))
    vaccines = vaccines.filter(F.col('date') <= '2022-03-29')
    joined = cases.join(vaccines, ['iso_code', 'date'], 'left')
    joined = joined.withColumn('day', F.datediff('date', F.lit('1970-01-01')))
    w = Window.partitionBy('iso_code').orderBy('day')
    # Carry-forward dibatasi 28 hari. Nilai awal yang belum pernah tercatat tetap null.
    joined = joined.withColumn('coverage', F.last('coverage_raw', ignorenulls=True).over(w.rangeBetween(-28, 0)))
    joined = joined.withColumn('coverage_flag', (F.col('coverage') > 100).cast('int'))
    # Simpan nilai mentah; eksklusi nilai di luar 0-100 untuk model, bukan pemotongan diam-diam.
    joined = joined.withColumn('coverage', F.when(F.col('coverage').between(0, 100), F.col('coverage')))
    joined = joined.withColumn('cases', F.when(F.col('new_cases_per_million') >= 0, F.col('new_cases_per_million')))
    for name, lo, hi in [('mean7', -6, 0), ('previous7', -13, -7), ('label', 1, 7)]:
        window = w.rangeBetween(lo, hi)
        joined = joined.withColumn(name, F.when(F.count('cases').over(window) == 7, F.avg('cases').over(window)))
    joined = joined.withColumn('target_end', F.date_add('date', 7))
    joined = joined.withColumn('log_population', F.log1p('population'))
    joined = joined.withColumn('trend', F.col('mean7') - F.col('previous7'))
    joined = joined.withColumn('day_index', F.datediff('date', F.lit('2021-01-01')))
    # Tidak memakai label masa depan sebagai fitur. Null target/fitur dikeluarkan secara eksplisit.
    eligible = joined.dropna(subset=['mean7', 'previous7', 'label', 'coverage', 'log_population'])
    return joined, eligible


def split_time(frame):
    """Purge horizon tujuh hari di perbatasan agar label tidak memasuki split berikutnya."""
    train = frame.filter(F.col('target_end') <= '2021-09-30')
    valid = frame.filter((F.col('date') >= '2021-10-01') & (F.col('target_end') <= '2021-12-31'))
    test = frame.filter((F.col('date') >= '2022-01-01') & (F.col('target_end') <= '2022-03-29'))
    return train, valid, test
