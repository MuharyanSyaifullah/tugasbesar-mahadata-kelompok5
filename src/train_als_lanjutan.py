import csv
import os
import sys
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F, Window
from pyspark.sql.types import (
    StructType, StructField,
    IntegerType, DoubleType, LongType
)
from pyspark.ml.recommendation import ALS
from pyspark.ml.evaluation import RegressionEvaluator

# =====================================
# 1. KONFIGURASI PROYEK
# =====================================

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "ml-25m"
RESULTS = ROOT / "results"
MODELS = ROOT / "models"

RESULTS.mkdir(exist_ok=True)
MODELS.mkdir(exist_ok=True)

SAMPLE = 0.20
SEED = 42

spark = (
    SparkSession.builder
    .config("spark.app.name", "Mahadata_Kelompok5_ALS_Final")  # pyright: ignore[reportAttributeAccessIssue]
    .master("local[4]")
    .config("spark.sql.shuffle.partitions", "16")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

schema = StructType([
    StructField("userId", IntegerType(), True),
    StructField("movieId", IntegerType(), True),
    StructField("rating", DoubleType(), True),
    StructField("timestamp", LongType(), True)
])

try:
    # =====================================
    # 2. MEMBACA DATASET
    # =====================================

    print("\n=== MEMBACA MOVIELENS 25M ===")

    ratings = (
        spark.read
        .option("header", True)
        .schema(schema)
        .csv(str(DATA / "ratings.csv"))
    )

    ratings = (
        ratings.sample(False, SAMPLE, SEED)
        .select("userId", "movieId", "rating")
        .filter(
            F.col("userId").isNotNull()
            & F.col("movieId").isNotNull()
            & F.col("rating").between(0.5, 5.0)
        )
    )

    training, testing = ratings.randomSplit(
        [0.8, 0.2], seed=SEED
    )

    train_count = training.count()
    test_count = testing.count()

    print("Jumlah training:", train_count)
    print("Jumlah testing:", test_count)

    # =====================================
    # 3. TRAINING ALS
    # =====================================

    print("\n=== TRAINING ALS ===")

    als = ALS(
        userCol="userId",
        itemCol="movieId",
        ratingCol="rating",
        rank=10,
        maxIter=10,
        regParam=0.1,
        nonnegative=True,
        coldStartStrategy="drop",
        seed=SEED
    )

    model = als.fit(training)

    print("Model berhasil dilatih!")

    # =====================================
    # 4. EVALUASI MODEL
    # =====================================

    rmse_evaluator = RegressionEvaluator(
        metricName="rmse",
        labelCol="rating",
        predictionCol="prediction"
    )

    mae_evaluator = RegressionEvaluator(
        metricName="mae",
        labelCol="rating",
        predictionCol="prediction"
    )

    hasil = {}

    for nama, dataset in [
        ("Training", training),
        ("Testing", testing)
    ]:
        prediksi = model.transform(dataset).cache()

        jumlah_prediksi = prediksi.count()

        if jumlah_prediksi == 0:
            raise RuntimeError(
                f"Tidak ada prediksi valid pada {nama}"
            )

        rmse = rmse_evaluator.evaluate(prediksi)
        mae = mae_evaluator.evaluate(prediksi)

        hasil[nama] = {
            "rmse": rmse,
            "mae": mae,
            "jumlah_prediksi": jumlah_prediksi
        }

        print(f"\n{nama} RMSE: {rmse:.4f}")
        print(f"{nama} MAE: {mae:.4f}")

        prediksi.unpersist()

    # =====================================
    # 5. PREDICTION COVERAGE
    # =====================================

    coverage = (
        hasil["Testing"]["jumlah_prediksi"]
        / test_count * 100
    )

    print(f"\nPrediction Coverage: {coverage:.2f}%")

    # =====================================
    # 6. SIMPAN METRIK
    # =====================================

    metrik_path = RESULTS / "evaluasi_als_20persen.csv"

    with metrik_path.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.writer(file)

        writer.writerow([
            "Sampel_Persen",
            "Jumlah_Training",
            "Jumlah_Testing",
            "Jumlah_Prediksi_Testing",
            "Coverage_Persen",
            "Training_RMSE",
            "Training_MAE",
            "Testing_RMSE",
            "Testing_MAE"
        ])

        writer.writerow([
            20,
            train_count,
            test_count,
            hasil["Testing"]["jumlah_prediksi"],
            round(coverage, 4),
            round(hasil["Training"]["rmse"], 4),
            round(hasil["Training"]["mae"], 4),
            round(hasil["Testing"]["rmse"], 4),
            round(hasil["Testing"]["mae"], 4)
        ])

    print("\nMetrik berhasil disimpan!")

    # =====================================
    # 7. SIMPAN MODEL ALS
    # =====================================

    print("\nPenyimpanan model Spark dilewati sementara.")
    print("Metrik evaluasi tetap disimpan dalam file CSV.")

    # =====================================
    # 8. REKOMENDASI TOP 10
    # =====================================

    print("\n=== REKOMENDASI UNTUK USER 1 ===")

    pengguna = (
    spark.range(1, 2)
    .select(F.col("id").cast("int").alias("userId"))
    )

    rekomendasi = model.recommendForUserSubset(
        pengguna, 100
    )

    rekomendasi = (
        rekomendasi
        .select(F.explode("recommendations").alias("rec"))
        .select(
            F.col("rec.movieId").alias("movieId"),
            F.col("rec.rating").alias("prediksi_rating")
        )
    )

    # Hindari merekomendasikan film yang
    # sudah diberi rating pada data training
    sudah_ditonton = (
        training.filter(F.col("userId") == 1)
        .select("movieId")
        .distinct()
    )

    rekomendasi = rekomendasi.join(
        sudah_ditonton, "movieId", "left_anti"
    )

    movies = (
        spark.read.option("header", True)
        .csv(str(DATA / "movies.csv"))
        .select(
            F.col("movieId").cast("int").alias("movieId"),
            "title",
            "genres"
        )
    )

    rekomendasi = (
        rekomendasi
        .join(movies, "movieId", "left")
        .orderBy(F.desc("prediksi_rating"))
        .limit(10)
    )

    daftar = rekomendasi.collect()

    output = RESULTS / "rekomendasi_user1.csv"

    with output.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.writer(file)

        writer.writerow([
            "userId", "movieId", "title",
            "genres", "prediksi_rating"
        ])

        for film in daftar:
            writer.writerow([
                1,
                film["movieId"],
                film["title"],
                film["genres"],
                round(film["prediksi_rating"], 4)
            ])

    for nomor, film in enumerate(daftar, 1):
        print(
            f"{nomor}. {film['title']} "
            f"({film['prediksi_rating']:.2f})"
        )

    # Opsi lengkap M4: ekspor rekomendasi multiuser dari MODEL 20% yang sama.
    # Untuk baseline lama, tetap tampilkan User 1 seperti semula.
    if os.environ.get('EXPORT_MULTIUSER', '0') == '1':
        users_to_export = int(os.environ.get('MULTIUSER_COUNT', '20'))
        if not 1 <= users_to_export <= 1000:
            raise ValueError('MULTIUSER_COUNT harus antara 1 dan 1000')
        print(f"\n=== EKSPOR REKOMENDASI {users_to_export} USER (ALS 20%) ===")
        users = training.select('userId').distinct().orderBy('userId').limit(users_to_export)
        candidates = (model.recommendForUserSubset(users, 300)
                      .select('userId', F.explode('recommendations').alias('rec'))
                      .select('userId', F.col('rec.movieId').alias('movieId'),
                              F.col('rec.rating').alias('prediksi_rating')))
        watched = (training.join(users, 'userId', 'inner')
                   .select('userId', 'movieId').distinct())
        candidates = candidates.join(watched, ['userId', 'movieId'], 'left_anti')
        top10 = (candidates.withColumn('urutan', F.row_number().over(
                 Window.partitionBy('userId').orderBy(F.desc('prediksi_rating'), F.asc('movieId'))))
                 .filter(F.col('urutan') <= 10).drop('urutan'))
        records = (top10.join(movies, 'movieId', 'inner')
                   .orderBy('userId', F.desc('prediksi_rating'), 'movieId').collect())
        if not records:
            raise RuntimeError('Tidak ada rekomendasi multiuser berhasil dihitung')
        with (RESULTS / 'rekomendasi_multiuser.csv').open(
                'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(['userId', 'movieId', 'title', 'genres', 'prediksi_rating', 'model_version'])
            for r in records:
                writer.writerow([r['userId'], r['movieId'], r['title'], r['genres'],
                                 round(float(r['prediksi_rating']), 4), 'als-sample20-v1'])
        print(f'Berhasil mengekspor {len(records)} rekomendasi untuk ' +
              f'{len(set(r["userId"] for r in records))} pengguna dari ALS 20%.')

    print("\n=== SINKRONISASI POSTGRESQL ===")
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from database.import_results import try_sync_to_postgres
    try_sync_to_postgres()

    print("\n=== SEMUA PROSES SELESAI ===")

finally:
    spark.stop()
