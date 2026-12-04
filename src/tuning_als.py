"""Tuning 3 konfigurasi ALS pada SPLIT YANG SAMA. Standar uji coba subset 4%."""
import csv
import os
from pathlib import Path
from time import perf_counter
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import StructType, StructField, IntegerType, DoubleType, LongType
from pyspark.ml.recommendation import ALS
from pyspark.ml.evaluation import RegressionEvaluator

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'data' / 'ml-25m' / 'ratings.csv'
OUT = ROOT / 'results' / 'tuning_als.csv'
SAMPLE = float(os.environ.get('ALS_SAMPLE', '0.04'))
if not 0 < SAMPLE <= 1:
    raise ValueError('ALS_SAMPLE harus dalam rentang (0, 1].')
SEED = 42
CONFIGS = [(8, 8, 0.1), (10, 10, 0.1), (16, 10, 0.15)]
schema = StructType([
    StructField('userId', IntegerType(), True), StructField('movieId', IntegerType(), True),
    StructField('rating', DoubleType(), True), StructField('timestamp', LongType(), True),
])
spark = (SparkSession.builder.master('local[4]')
         .config('spark.app.name', 'Mahadata_Tuning_ALS')  # pyright: ignore[reportAttributeAccessIssue]
         .config('spark.sql.shuffle.partitions', '16').getOrCreate())
spark.sparkContext.setLogLevel('ERROR')
train = test = None
try:
    ratings = (spark.read.option('header', True).schema(schema).csv(str(SRC))
               .sample(False, SAMPLE, SEED)
               .select('userId', 'movieId', 'rating')
               .filter(F.col('userId').isNotNull() & F.col('movieId').isNotNull()
                       & F.col('rating').between(0.5, 5.0)))
    train, test = ratings.randomSplit([0.8, 0.2], SEED)
    train, test = train.cache(), test.cache()
    train_count, test_count = train.count(), test.count()
    rmse = RegressionEvaluator(metricName='rmse', labelCol='rating', predictionCol='prediction')
    mae = RegressionEvaluator(metricName='mae', labelCol='rating', predictionCol='prediction')
    rows = []
    for rank, iterations, reg in CONFIGS:
        print(f'Latih rank={rank} maxIter={iterations} regParam={reg}')
        start = perf_counter()
        model = ALS(userCol='userId', itemCol='movieId', ratingCol='rating', rank=rank,
                    maxIter=iterations, regParam=reg, seed=SEED,
                    coldStartStrategy='drop', nonnegative=True).fit(train)
        seconds = perf_counter() - start
        pred = model.transform(test).cache()
        matched = pred.count()
        if matched == 0:
            pred.unpersist()
            raise RuntimeError('Tak ada prediksi valid pada konfigurasi ini')
        row = [SAMPLE, rank, iterations, reg, train_count, test_count, matched,
               round(matched / test_count * 100, 4), round(rmse.evaluate(pred), 4),
               round(mae.evaluate(pred), 4), round(seconds, 2)]
        rows.append(row)
        print('RMSE, MAE, coverage:', row[8:10], row[7])
        pred.unpersist()
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['sample_fraction', 'rank', 'maxIter', 'regParam', 'train_count',
                    'test_count', 'valid_count', 'coverage_pct', 'rmse', 'mae', 'train_seconds'])
        w.writerows(rows)
    print('TUNING SELESAI:', OUT)
finally:
    if train is not None:
        train.unpersist()
    if test is not None:
        test.unpersist()
    spark.stop()
