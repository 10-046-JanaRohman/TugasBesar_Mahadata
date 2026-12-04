"""Hitung ulang metrik uji dari prediksi tersimpan dengan pustaka standar."""
import csv
import math
import unittest
from datetime import date, timedelta
from pathlib import Path


class SavedResults(unittest.TestCase):
    def test_reported_metrics_match_predictions(self):
        root = Path(__file__).resolve().parents[1]
        with (root/'results/predictions.csv').open(encoding='utf-8') as f:
            rows = list(csv.DictReader(f))
        with (root/'results/metrics.csv').open(encoding='utf-8') as f:
            metrics = {r['model']: r for r in csv.DictReader(f) if r['split']=='test'}
        self.assertEqual(len(rows), 15777)
        actual = [float(r['label']) for r in rows]
        mean = sum(actual)/len(actual)
        for model, column in [('LinearRegression','prediction'), ('Persistence','mean7')]:
            errors = [float(r[column])-y for r,y in zip(rows, actual)]
            mae = sum(abs(e) for e in errors)/len(errors)
            rmse = math.sqrt(sum(e*e for e in errors)/len(errors))
            r2 = 1-sum(e*e for e in errors)/sum((y-mean)**2 for y in actual)
            for name, value in [('mae',mae),('rmse',rmse),('r2',r2)]:
                self.assertAlmostEqual(value, float(metrics[model][name]), places=8)
        for r in rows:
            self.assertEqual(date.fromisoformat(r['date'])+timedelta(days=7), date.fromisoformat(r['target_end']))
            self.assertLessEqual(r['target_end'], '2022-03-29')
            self.assertGreaterEqual(r['date'], '2022-01-01')


if __name__ == '__main__':
    unittest.main()
