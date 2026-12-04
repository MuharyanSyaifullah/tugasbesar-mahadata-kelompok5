"""Import data ke PostgreSQL pakai COPY (cepat).
Pakai: python import_data.py movies data/movies.csv
       python import_data.py recs   data/recommendations.csv
       python import_data.py ratings data/ratings.csv   (opsional, lama)
Koneksi lewat env: PGHOST PGPORT PGDATABASE PGUSER PGPASSWORD
pip install psycopg2-binary pandas
"""
import sys, io, re
import pandas as pd
import psycopg2

def conn():
    return psycopg2.connect()  # baca dari env PG*

def load_movies(path):
    df = pd.read_csv(path)  # movieId,title,genres
    df["year"] = df["title"].str.extract(r"\((\d{4})\)\s*$")[0]
    df["genres"] = df["genres"].apply(
        lambda g: "{}" if g == "(no genres listed)"
        else "{" + ",".join('"%s"' % x for x in g.split("|")) + "}")
    out = df[["movieId", "title", "year", "genres"]]
    buf = io.StringIO(); out.to_csv(buf, index=False, header=False)
    buf.seek(0)
    with conn() as c, c.cursor() as cur:
        cur.copy_expert("COPY movies (movie_id,title,year,genres) FROM STDIN WITH CSV", buf)

def load_csv(path, table, cols):
    with conn() as c, c.cursor() as cur, open(path, encoding="utf-8") as f:
        cur.copy_expert(f"COPY {table} ({cols}) FROM STDIN WITH CSV HEADER", f)

if __name__ == "__main__":
    kind, path = sys.argv[1], sys.argv[2]
    if kind == "movies":
        load_movies(path)
    elif kind == "recs":
        # CSV: userId,movieId,rank,score  (model_version default als-v1)
        load_csv(path, "recommendations", "user_id,movie_id,rank,score")
    elif kind == "ratings":
        load_csv(path, "ratings", "user_id,movie_id,rating,ts")
    print("selesai:", kind)
