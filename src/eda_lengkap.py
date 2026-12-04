"""Audit EDA MovieLens 25M; simpan tabel/grafik lokal tanpa Hadoop write."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import StructType, StructField, IntegerType, DoubleType, LongType

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'ml-25m'
OUT = ROOT / 'results' / 'eda'
OUT.mkdir(parents=True, exist_ok=True)

schema = StructType([
    StructField('userId', IntegerType(), True),
    StructField('movieId', IntegerType(), True),
    StructField('rating', DoubleType(), True),
    StructField('timestamp', LongType(), True),
])

def save_csv(filename, headers, rows):
    with (OUT / filename).open('w', newline='', encoding='utf-8-sig') as f:
        wr = csv.writer(f)
        wr.writerow(headers)
        wr.writerows(rows)

spark = (SparkSession.builder.master('local[4]')
         .config('spark.app.name', 'Mahadata_EDA_Lengkap')  # pyright: ignore[reportAttributeAccessIssue]
         .config('spark.sql.shuffle.partitions', '16').getOrCreate())
spark.sparkContext.setLogLevel('ERROR')
try:
    if not (DATA / 'ratings.csv').is_file():
        raise FileNotFoundError(DATA / 'ratings.csv')
    ratings = spark.read.option('header', True).schema(schema).csv(str(DATA / 'ratings.csv'))
    if not (DATA / 'movies.csv').is_file():
        raise FileNotFoundError(DATA / 'movies.csv')
    movies = spark.read.option('header', True).option('inferSchema', False).csv(str(DATA / 'movies.csv'))

    print('Menghitung statistik EDA dari seluruh MovieLens 25M...')
    rating_total = ratings.count()
    movie_total = movies.count()
    null_counts = ratings.select(*[
        F.sum(F.when(F.col(c).isNull(), 1).otherwise(0)).alias(c)
        for c in ratings.columns
    ]).first().asDict()
    invalid = ratings.filter((F.col('rating') < 0.5) | (F.col('rating') > 5.0)).count()
    duplicated_pairs = (ratings.groupBy('userId', 'movieId').count()
                        .filter(F.col('count') > 1)
                        .agg(F.coalesce(F.sum(F.col('count') - 1), F.lit(0)).alias('extra'))
                        .first()['extra'])
    movie_missing_genre = movies.filter(
        F.col('genres').isNull() | (F.trim(F.col('genres')) == '') |
        (F.col('genres') == '(no genres listed)')
    ).count()

    rating_dist = [(float(r['rating']), int(r['count'])) for r in
                   ratings.groupBy('rating').count().orderBy('rating').collect()
                   if r['rating'] is not None]
    save_csv('distribusi_rating.csv', ['rating', 'jumlah'], rating_dist)
    plt.figure(figsize=(8, 4.5))
    plt.bar([str(r[0]) for r in rating_dist], [r[1] for r in rating_dist])
    plt.title('Distribusi Rating MovieLens 25M')
    plt.xlabel('Rating'); plt.ylabel('Jumlah'); plt.tight_layout()
    plt.savefig(OUT / 'distribusi_rating.png', dpi=150); plt.close()

    top_genres = (movies.select(F.explode(F.split(F.col('genres'), r'\|')).alias('genre'))
                  .filter(F.col('genre') != '(no genres listed)')
                  .groupBy('genre').count().orderBy(F.desc('count')).limit(10).collect())
    genres_rows = [(r['genre'], int(r['count'])) for r in top_genres]
    save_csv('top_10_genre.csv', ['genre', 'jumlah_film'], genres_rows)
    plt.figure(figsize=(9, 5))
    plt.barh([r[0] for r in genres_rows][::-1], [r[1] for r in genres_rows][::-1])
    plt.title('10 Genre Terbanyak'); plt.xlabel('Jumlah film'); plt.tight_layout()
    plt.savefig(OUT / 'top_10_genre.png', dpi=150); plt.close()

    user_counts = ratings.groupBy('userId').count()
    bands = (user_counts.withColumn('kelompok',
             F.when(F.col('count') < 10, '<10')
              .when(F.col('count') < 50, '10-49')
              .when(F.col('count') < 100, '50-99')
              .when(F.col('count') < 500, '100-499')
              .otherwise('>=500'))
             .groupBy('kelompok').count().collect())
    bins = ['<10', '10-49', '50-99', '100-499', '>=500']
    countmap = {r['kelompok']: int(r['count']) for r in bands}
    activity_rows = [(b, countmap.get(b, 0)) for b in bins]
    save_csv('aktivitas_pengguna.csv', ['rating_per_pengguna', 'jumlah_pengguna'], activity_rows)
    plt.figure(figsize=(8, 4.5))
    plt.bar([r[0] for r in activity_rows], [r[1] for r in activity_rows])
    plt.title('Aktivitas Pengguna Berdasarkan Jumlah Rating')
    plt.xlabel('Rating per pengguna'); plt.ylabel('Jumlah pengguna'); plt.tight_layout()
    plt.savefig(OUT / 'aktivitas_pengguna.png', dpi=150); plt.close()

    summary = {'jumlah_rating': rating_total, 'jumlah_film': movie_total,
               'null_ratings': null_counts, 'rating_di_luar_0_5_5': invalid,
               'duplikasi_ekstra_user_film': int(duplicated_pairs),
               'genre_kosong_atau_tidak_terdaftar': movie_missing_genre,
               'jumlah_pengguna_unik': sum(x[1] for x in activity_rows)}
    (OUT / 'ringkasan_eda.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print('EDA SELESAI:', json.dumps(summary, indent=2))
    print('Grafik tersimpan di', OUT)
finally:
    spark.stop()
