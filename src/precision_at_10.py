"""Precision@10 berbasis holdout rating >= 4, 100 pengguna; kandidat item seluruh model.
   Sampling rating bisa menghasilkan precision kecil; tidak dibandingkan silang dataset.
"""
import csv
import os
from pathlib import Path
from pyspark.sql import SparkSession, functions as F, Window
from pyspark.sql.types import StructType, StructField, IntegerType, DoubleType, LongType
from pyspark.ml.recommendation import ALS

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'data' / 'ml-25m' / 'ratings.csv'
OUT = ROOT / 'results' / 'precision_at_10.csv'
SAMPLE = float(os.environ.get('ALS_SAMPLE', '0.04'))
MAX_USERS = int(os.environ.get('PRECISION_USERS', '100'))
if not 0 < SAMPLE <= 1 or MAX_USERS < 1:
    raise ValueError('Parameter salah')
schema = StructType([
    StructField('userId', IntegerType(), True), StructField('movieId', IntegerType(), True),
    StructField('rating', DoubleType(), True), StructField('timestamp', LongType(), True)])
spark = (SparkSession.builder.master('local[4]')
         .config('spark.app.name', 'Mahadata_Precision10')  # pyright: ignore[reportAttributeAccessIssue]
         .config('spark.sql.shuffle.partitions', '16').getOrCreate())
spark.sparkContext.setLogLevel('ERROR')
try:
    ratings = (spark.read.option('header', True).schema(schema).csv(str(SRC))
               .sample(False, SAMPLE, 42).select('userId', 'movieId', 'rating')
               .filter(F.col('userId').isNotNull() & F.col('movieId').isNotNull()
                       & F.col('rating').between(0.5, 5)))
    train, test = ratings.randomSplit([0.8, 0.2], seed=42)
    train = train.cache(); train.count()
    model = ALS(userCol='userId', itemCol='movieId', ratingCol='rating', rank=10,
                maxIter=10, regParam=0.1, seed=42, coldStartStrategy='drop',
                nonnegative=True).fit(train)
    relevant = test.filter(F.col('rating') >= 4.0).select('userId','movieId').distinct()
    users = (relevant.select('userId').distinct().join(train.select('userId').distinct(),
             'userId', 'inner').orderBy('userId').limit(MAX_USERS)).cache()
    user_ids = [r.userId for r in users.collect()]
    if not user_ids:
        raise RuntimeError('Tidak ada pengguna evaluasi yang memiliki interaksi train dan test relevan')
    # Ambil kandidat lebih banyak karena item yang sudah ditonton harus dikeluarkan.
    recommended = (model.recommendForUserSubset(users, 100)
                   .select('userId', F.explode('recommendations').alias('rec'))
                   .select('userId', F.col('rec.movieId').alias('movieId'),
                           F.col('rec.rating').alias('score')))
    seen = train.join(users, 'userId', 'inner').select('userId','movieId').distinct()
    unseen = recommended.join(seen, ['userId','movieId'], 'left_anti')
    ranking = (unseen.withColumn('rank', F.row_number().over(
               Window.partitionBy('userId').orderBy(F.desc('score'), F.asc('movieId'))))
               .filter(F.col('rank') <= 10))
    hit = ranking.join(relevant, ['userId','movieId'], 'inner').groupBy('userId').count()
    total_hits = sum(int(r['count']) for r in hit.collect())
    total_recs = ranking.count()
    user_count = len(user_ids)
    # Precision@10 dihitung termasuk pengguna dengan <10 rekomendasi (missing count=0).
    precision = total_hits / (10 * user_count)
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['sample_fraction', 'users_evaluated', 'K', 'relevance_threshold',
                         'hits', 'recommendations_returned', 'precision_at_10'])
        writer.writerow([SAMPLE, user_count, 10, 4.0, total_hits, total_recs, round(precision, 6)])
    print('PRECISION@10:', round(precision, 6), 'pengguna:', user_count, 'hasil:', OUT)
finally:
    spark.stop()
