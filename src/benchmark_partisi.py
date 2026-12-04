"""Benchmark biaya AGREGASI Spark, bukan benchmark waktu training ALS."""
import csv
import os
from pathlib import Path
from time import perf_counter
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import StructType, StructField, IntegerType, DoubleType, LongType

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 'benchmark_partisi.csv'
SAMPLE = float(os.environ.get('BENCHMARK_SAMPLE', '0.04'))
if not 0 < SAMPLE <= 1:
    raise ValueError('BENCHMARK_SAMPLE harus dalam rentang (0, 1].')
schema = StructType([
    StructField('userId', IntegerType(), True), StructField('movieId', IntegerType(), True),
    StructField('rating', DoubleType(), True), StructField('timestamp', LongType(), True)])
spark = (SparkSession.builder.master('local[4]')
         .config('spark.app.name', 'Mahadata_Benchmark_Partisi')  # pyright: ignore[reportAttributeAccessIssue]
         .getOrCreate())
spark.sparkContext.setLogLevel('ERROR')
try:
    data = (spark.read.option('header', True).schema(schema)
            .csv(str(ROOT / 'data' / 'ml-25m' / 'ratings.csv'))
            .sample(False, SAMPLE, 42)
            .filter(F.col('userId').isNotNull() & F.col('movieId').isNotNull())).cache()
    sample_count = data.count()  # Materialisasikan sekali sebelum stopwatch dimulai
    print('Jumlah rating dalam sampel yang sama:', sample_count)
    rows = []
    for partitions in (2, 4, 8):
        spark.conf.set('spark.sql.shuffle.partitions', str(partitions))
        start = perf_counter()
        # Paksa full aggregate agar waktu tidak sekadar mencerminkan lazy evaluation.
        result = (data.repartition(partitions, 'userId').groupBy('userId')
                  .agg(F.count('*').alias('n')).agg(F.sum('n').alias('total')).first())
        seconds = perf_counter() - start
        rows.append((partitions, int(result['total']), round(seconds, 3)))
        print('Partisi:', partitions, 'rating:', result['total'], 'detik:', round(seconds, 3))
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['partisi', 'total_rating_sample', 'waktu_aggregate_detik'])
        writer.writerows(rows)
    print('BENCHMARK SELESAI:', OUT)
finally:
    if 'data' in locals():
        data.unpersist()
    spark.stop()
