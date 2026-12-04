"""Baca CSV dengan tipe eksplisit agar hasil tidak tergantung inferensi tipe."""
from pyspark.sql import functions as F


def read_sources(spark, raw_dir):
    """Kembalikan kasus dan vaksinasi; tanggal invalid ditolak lewat quality gate."""
    owid = spark.read.option('header', True).csv(str(raw_dir / 'owid-covid-data.csv'))
    vax = spark.read.option('header', True).csv(str(raw_dir / 'country_vaccinations.csv'))
    cases = owid.select('iso_code', 'location', 'continent', F.to_date('date').alias('date'),
                        *[F.col(c).cast('double').alias(c) for c in
                          ['new_cases_per_million', 'new_deaths_per_million', 'population']])
    vaccines = vax.select('iso_code', F.to_date('date').alias('date'),
                         F.col('people_fully_vaccinated_per_hundred').cast('double').alias('coverage_raw'))
    for name, frame in [('cases', cases), ('vaccines', vaccines)]:
        if frame.filter('iso_code IS NULL OR date IS NULL').count():
            raise ValueError(f'{name}: kunci kosong atau tanggal invalid')
        if frame.groupBy('iso_code', 'date').count().filter('count > 1').count():
            raise ValueError(f'{name}: duplikasi kunci ISO-tanggal')
    return cases, vaccines
