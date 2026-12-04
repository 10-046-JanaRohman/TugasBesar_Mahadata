"""Uji fungsi produksi dengan tanggal hilang, nilai null, dan batas split."""
import unittest
from datetime import date
from pyspark.sql import SparkSession, functions as F
from src.processing import make_features, split_time


class TemporalContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spark = (SparkSession.builder.master('local[1]').appName('mahadata-tests')
                     .config('spark.ui.enabled', 'false')
                     .config('spark.sql.shuffle.partitions', '2').getOrCreate())
        cls.spark.sparkContext.setLogLevel('ERROR')
        # Dataset deterministik di JVM: nilai kasus sama dengan indeks hari.
        cls.cases = cls.spark.range(45).selectExpr(
            "'IDN' as iso_code", "'Indonesia' as location", "'Asia' as continent",
            "date_add(date'2021-01-01', cast(id as int)) as date",
            'cast(id as double) as new_cases_per_million',
            'cast(1 as double) as new_deaths_per_million', 'cast(1000000 as double) as population')
        cls.vax = cls.spark.sql("SELECT 'IDN' iso_code, date'2021-01-03' date, 20D coverage_raw")

    @classmethod
    def tearDownClass(cls):
        cls.spark.stop()

    def test_future_target_and_historical_features(self):
        daily, _ = make_features(self.cases, self.vax)
        row = daily.filter("date = '2021-01-15'").first()
        self.assertEqual(row.mean7, 11)      # indeks 8..14
        self.assertEqual(row.previous7, 4)   # indeks 1..7
        self.assertEqual(row.label, 18)      # indeks 15..21, origin tidak masuk
        self.assertEqual(row.target_end, date(2021, 1, 22))

    def test_gap_does_not_become_seven_observed_rows(self):
        daily, eligible = make_features(self.cases.filter("date != '2021-01-10'"), self.vax)
        self.assertIsNone(daily.filter("date = '2021-01-15'").first().mean7)
        self.assertEqual(eligible.filter("date = '2021-01-15'").count(), 0)

    def test_null_and_negative_cases_are_not_zero(self):
        altered = self.cases.withColumn('new_cases_per_million',
            F.when(F.col('date') == '2021-01-10', F.lit(-1.0))
             .when(F.col('date') == '2021-01-11', F.lit(None).cast('double'))
             .otherwise(F.col('new_cases_per_million')))
        daily, _ = make_features(altered, self.vax)
        self.assertIsNone(daily.filter("date = '2021-01-15'").first().mean7)
        self.assertIsNone(daily.filter("date = '2021-01-10'").first().cases)

    def test_carry_forward_has_no_future_leak_and_expires(self):
        daily, _ = make_features(self.cases, self.vax)
        rows = {r.date: r.coverage for r in daily.select('date','coverage').collect()}
        self.assertIsNone(rows[date(2021, 1, 2)])
        self.assertEqual(rows[date(2021, 1, 31)], 20)  # tepat 28 hari
        self.assertIsNone(rows[date(2021, 2, 1)])      # sudah 29 hari

    def test_split_purges_labels_crossing_boundary(self):
        origins = self.spark.sql("""SELECT explode(array(date'2021-09-23', date'2021-09-24',
            date'2021-10-01', date'2021-12-24', date'2021-12-25', date'2022-01-01',
            date'2022-03-22', date'2022-03-23')) date""")
        frame = origins.withColumn('target_end', F.date_add('date', 7))
        train, valid, test = split_time(frame)
        self.assertEqual([r.date for r in train.collect()], [date(2021,9,23)])
        self.assertEqual({r.date for r in valid.collect()}, {date(2021,10,1), date(2021,12,24)})
        self.assertEqual({r.date for r in test.collect()}, {date(2022,1,1), date(2022,3,22)})


if __name__ == '__main__':
    unittest.main()
