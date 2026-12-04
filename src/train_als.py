
from pathlib import Path
from pyspark.sql import SparkSession
from pyspark.sql.types import (
    StructType, StructField, IntegerType, DoubleType, LongType
)
from pyspark.sql.functions import col
from pyspark.ml.recommendation import ALS
from pyspark.ml.evaluation import RegressionEvaluator

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "ml-25m"

spark = (
    SparkSession.builder
    .config("spark.app.name", "Mahadata_Kelompok5_ALS")  # pyright: ignore[reportAttributeAccessIssue]
    .master("local[4]")
    .config("spark.sql.shuffle.partitions", "16")
    .config("spark.driver.memory", "8g")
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
    ratings = (
        spark.read
        .option("header", True)
        .schema(schema)
        .csv(str(DATA / "ratings.csv"))
    )

    # Gunakan sebagian data untuk tes pertama
    ratings = ratings.sample(
        withReplacement=False,
        fraction=0.20,
        seed=42
    ).select("userId", "movieId", "rating")

    ratings = ratings.filter(
        col("userId").isNotNull()
        & col("movieId").isNotNull()
        & col("rating").between(0.5, 5.0)
    )

    training, testing = ratings.randomSplit([0.8, 0.2], seed=42)

    print("\n=== TRAINING MODEL ALS ===")
    print("Jumlah training:", training.count())
    print("Jumlah testing:", testing.count())

    als = ALS(
        userCol="userId",
        itemCol="movieId",
        ratingCol="rating",
        rank=10,
        maxIter=10,
        regParam=0.1,
        coldStartStrategy="drop",
        nonnegative=True,
        seed=42
    )

    model = als.fit(training)

    print("\n=== EVALUASI MODEL ===")
    for nama, dataset in [
        ("Training", training),
        ("Testing", testing)
    ]:
        prediksi = model.transform(dataset)

        evaluator_rmse = RegressionEvaluator(
            metricName="rmse",
            labelCol="rating",
            predictionCol="prediction"
        )

        evaluator_mae = RegressionEvaluator(
            metricName="mae",
            labelCol="rating",
            predictionCol="prediction"
        )

        print(f"{nama} RMSE: {evaluator_rmse.evaluate(prediksi):.4f}")
        print(f"{nama} MAE: {evaluator_mae.evaluate(prediksi):.4f}")

    print("\n=== TRAINING SELESAI ===")

finally:
    spark.stop()
