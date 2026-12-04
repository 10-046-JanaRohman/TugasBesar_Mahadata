"""Latih kandidat MLlib dan pilih model hanya berdasarkan MAE validasi."""
from pyspark.ml import Pipeline
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import LinearRegression, RandomForestRegressor
from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.sql import functions as F

FEATURES = ['mean7', 'previous7', 'trend', 'coverage', 'log_population', 'day_index']


def metrics(frame):
    """MAE/RMSE dalam kasus per juta per hari; R2 tanpa satuan."""
    return {m: RegressionEvaluator(labelCol='label', predictionCol='prediction', metricName=m).evaluate(frame)
            for m in ['mae', 'rmse', 'r2']}


def fit_models(train, valid, test):
    """Test disentuh setelah pemilihan model. Semua kandidat memakai fitur/split sama."""
    candidates = {
        'LinearRegression': LinearRegression(regParam=0.1, elasticNetParam=0.0, maxIter=100),
        'RandomForest': RandomForestRegressor(numTrees=40, maxDepth=6, seed=42),
    }
    rows, fitted = [], {}
    for name, estimator in candidates.items():
        pipe = Pipeline(stages=[VectorAssembler(inputCols=FEATURES, outputCol='features'), estimator])
        model = pipe.fit(train)
        fitted[name] = (pipe, model)
        for split, data in [('train', train), ('validation', valid)]:
            pred = model.transform(data).withColumn('prediction', F.greatest(F.lit(0.0), F.col('prediction')))
            rows.append({'model': name, 'split': split, **metrics(pred)})
    selected = min([r for r in rows if r['split'] == 'validation'], key=lambda r: r['mae'])['model']
    # Refit pada train+validation saja; gap yang dipurge tetap tidak digunakan.
    final = fitted[selected][0].fit(train.unionByName(valid))
    pred = final.transform(test).withColumn('prediction', F.greatest(F.lit(0.0), F.col('prediction'))).cache()
    rows.append({'model': selected, 'split': 'test', **metrics(pred)})
    for split, data in [('train', train), ('validation', valid), ('test', test)]:
        rows.append({'model': 'Persistence', 'split': split, **metrics(data.withColumn('prediction', F.col('mean7')))})
    return rows, pred, selected
