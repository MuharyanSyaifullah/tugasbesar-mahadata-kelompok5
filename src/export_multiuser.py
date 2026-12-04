"""Ekspor Top-10 beberapa MovieLens user ke CSV tanpa Spark Hadoop writer.
   Latih model baru pada subset (default 4%). Model ini BUKAN baseline 20%.
"""
import csv
import os
import sys
from pathlib import Path
from pyspark.sql import SparkSession, functions as F, Window
from pyspark.sql.types import StructType, StructField, IntegerType, DoubleType, LongType
from pyspark.ml.recommendation import ALS

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'data' / 'ml-25m'
OUT = ROOT / 'results' / 'rekomendasi_multiuser.csv'
SAMPLE = float(os.environ.get('MULTIUSER_SAMPLE', '0.04'))
MAX_USERS = int(os.environ.get('MULTIUSER_COUNT', '20'))
if not 0 < SAMPLE <= 1 or not 1 <= MAX_USERS <= 100:
    raise ValueError('MULTIUSER_SAMPLE harus (0,1] dan MULTIUSER_COUNT 1..100')
VERSION = f'als-sample{int(SAMPLE*100)}-multi-v1'
schema = StructType([
    StructField('userId', IntegerType(), True), StructField('movieId', IntegerType(), True),
    StructField('rating', DoubleType(), True), StructField('timestamp', LongType(), True)])
spark = (SparkSession.builder.master('local[4]')
         .config('spark.app.name', 'Mahadata_Export_Multiuser')  # pyright: ignore[reportAttributeAccessIssue]
         .config('spark.sql.shuffle.partitions', '16').getOrCreate())
spark.sparkContext.setLogLevel('ERROR')
try:
    sample = (spark.read.option('header', True).schema(schema).csv(str(SRC / 'ratings.csv'))
              .sample(False, SAMPLE, seed=42)
              .select('userId','movieId','rating')
              .filter(F.col('userId').isNotNull() & F.col('movieId').isNotNull()
                      & F.col('rating').between(0.5, 5.0))).cache()
    print('Total rating sampled:', sample.count())
    model = ALS(userCol='userId', itemCol='movieId', ratingCol='rating', rank=10,
                maxIter=10, regParam=0.1, coldStartStrategy='drop', nonnegative=True,
                seed=42).fit(sample)
    users = sample.select('userId').distinct().orderBy('userId').limit(MAX_USERS)
    recs = (model.recommendForUserSubset(users, 300)
            .select('userId', F.explode('recommendations').alias('rec'))
            .select('userId',F.col('rec.movieId').alias('movieId'),
                    F.col('rec.rating').alias('prediksi_rating')))
    already = sample.join(users, 'userId', 'inner').select('userId','movieId').distinct()
    recs = recs.join(already, ['userId','movieId'], 'left_anti')
    recs = (recs.withColumn('pos', F.row_number().over(
            Window.partitionBy('userId').orderBy(F.desc('prediksi_rating'),F.asc('movieId'))))
            .filter(F.col('pos') <= 10).drop('pos'))
    movies = (spark.read.option('header', True).csv(str(SRC / 'movies.csv'))
              .select(F.col('movieId').cast('int').alias('movieId'), 'title','genres'))
    rows = (recs.join(movies, 'movieId', 'inner')
            .orderBy('userId', F.desc('prediksi_rating')).collect())
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['userId','movieId','title','genres','prediksi_rating','model_version'])
        for r in rows:
            writer.writerow([r.userId,r.movieId,r.title,r.genres,
                             round(float(r.prediksi_rating),4),VERSION])
    print(f'EKSPOR MULTIUSER SELESAI: {len(rows)} rekomendasi, file {OUT}')
    print('Model berbeda dari baseline 20% dan RMSE/MAE baseline tidak berlaku untuk model ini.')
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from database.import_results import try_sync_to_postgres
    try_sync_to_postgres()
finally:
    spark.stop()
