
from pathlib import Path
from pyspark.sql import SparkSession
from pyspark.sql.types import (
    StructType, StructField,
    IntegerType, DoubleType, LongType
)

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "ml-25m"

ratings_path = DATA / "ratings.csv"
movies_path = DATA / "movies.csv"

spark = (
    SparkSession.builder
    .config("spark.app.name", "Mahadata_Kelompok5_EDA")  # pyright: ignore[reportAttributeAccessIssue]
    .master("local[4]")
    .config("spark.sql.shuffle.partitions", "16")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

ratings_schema = StructType([
    StructField("userId", IntegerType(), True),
    StructField("movieId", IntegerType(), True),
    StructField("rating", DoubleType(), True),
    StructField("timestamp", LongType(), True)
])

try:
    ratings = (
        spark.read.option("header", "true")
        .schema(ratings_schema)
        .csv(str(ratings_path))
    )

    movies = (
        spark.read.option("header", "true")
        .csv(str(movies_path))
    )

    print("\n=== DATASET MOVIELENS 25M ===")
    print("Jumlah rating:", ratings.count())
    print("Jumlah film:", movies.count())

    print("\nStruktur rating:")
    ratings.printSchema()

    print("\nContoh rating:")
    ratings.show(5, truncate=False)

    print("\nContoh film:")
    movies.show(5, truncate=50)

    print("\n=== PEMERIKSAAN SELESAI ===")

finally:
    spark.stop()
