"""Tuning ALS memakai VALIDATION untuk memilih model; TEST hanya untuk final.

Tidak menggunakan angka RMSE test untuk memilih hyperparameter.
Data MovieLens asli tetap diperlukan. Hasil ditulis ke results/tuning_als.csv.
"""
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
         .config('spark.app.name', 'Mahadata_Tuning_ALS')
         .config('spark.sql.shuffle.partitions', '16').getOrCreate())
spark.sparkContext.setLogLevel('ERROR')
train = val = test = None
try:
    if not SRC.is_file():
        raise FileNotFoundError(SRC)
    ratings = (spark.read.option('header', True).schema(schema).csv(str(SRC))
               .sample(False, SAMPLE, SEED)
               .select('userId', 'movieId', 'rating')
               .filter(F.col('userId').isNotNull() & F.col('movieId').isNotNull()
                       & F.col('rating').between(0.5, 5.0)))
    # Set 70:15:15 berbeda dari baseline 80:20. Jangan membandingkan langsung angkanya.
    train, val, test = ratings.randomSplit([0.7, 0.15, 0.15], seed=SEED)
    train, val, test = train.cache(), val.cache(), test.cache()
    train_count, val_count, test_count = train.count(), val.count(), test.count()
    if min(train_count, val_count, test_count) == 0:
        raise RuntimeError('Split train/validation/test kosong')
    rmse = RegressionEvaluator(metricName='rmse', labelCol='rating', predictionCol='prediction')
    mae = RegressionEvaluator(metricName='mae', labelCol='rating', predictionCol='prediction')
    trials = []
    best = None
    for rank, iterations, reg in CONFIGS:
        print(f'Validasi rank={rank} maxIter={iterations} regParam={reg}')
        start = perf_counter()
        model = ALS(userCol='userId', itemCol='movieId', ratingCol='rating', rank=rank,
                    maxIter=iterations, regParam=reg, seed=SEED,
                    coldStartStrategy='drop', nonnegative=True).fit(train)
        seconds = perf_counter() - start
        pred = model.transform(val).cache()
        valid = pred.count()
        if valid == 0:
            pred.unpersist()
            raise RuntimeError('Tidak ada prediksi validation untuk konfigurasi ini')
        validation_rmse = float(rmse.evaluate(pred))
        validation_mae = float(mae.evaluate(pred))
        pred.unpersist()
        row = dict(sample_fraction=SAMPLE, rank=rank, maxIter=iterations, regParam=reg,
                   train_count=train_count, validation_count=val_count, test_count=test_count,
                   validation_valid_count=valid, validation_coverage_pct=round(valid/val_count*100,4),
                   validation_rmse=round(validation_rmse,4), validation_mae=round(validation_mae,4),
                   train_seconds=round(seconds,2), selected_by_validation=0,
                   test_valid_count='', test_coverage_pct='', test_rmse='', test_mae='')
        trials.append(row)
        if best is None or validation_rmse < best[0]:
            best = (validation_rmse, (rank, iterations, reg), row)
        print('RMSE validation:', round(validation_rmse,4))
    assert best is not None
    rank, iterations, reg = best[1]
    print('Konfigurasi terbaik berdasar VALIDATION:', best[1])
    # Data test tidak disentuh saat memilih hyperparameter.
    selected_model = ALS(userCol='userId', itemCol='movieId', ratingCol='rating',
                         rank=rank, maxIter=iterations, regParam=reg,
                         seed=SEED, coldStartStrategy='drop', nonnegative=True).fit(train)
    test_predictions = selected_model.transform(test).cache()
    test_valid = test_predictions.count()
    if test_valid == 0:
        raise RuntimeError('Tidak ada prediksi untuk test')
    bestrow = best[2]
    bestrow.update(selected_by_validation=1, test_valid_count=test_valid,
                   test_coverage_pct=round(test_valid/test_count*100,4),
                   test_rmse=round(float(rmse.evaluate(test_predictions)),4),
                   test_mae=round(float(mae.evaluate(test_predictions)),4))
    test_predictions.unpersist()
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(trials[0]))
        writer.writeheader(); writer.writerows(trials)
    print('TUNING SELESAI:', OUT)
    print('RMSE TEST hanya dilaporkan pada konfigurasi terpilih:', bestrow['test_rmse'])
finally:
    for df in (train, val, test):
        if df is not None:
            df.unpersist()
    spark.stop()
