"""Impor film, hasil rekomendasi, dan metrik KE PostgreSQL tanpa retraining."""
import csv
import os
from pathlib import Path
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import execute_values

ROOT = Path(__file__).resolve().parents[1]


def read_csv(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open('r', encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def import_to_postgres():
    """Impor metadata film, rekomendasi ALS, dan metrik evaluasi ke PostgreSQL."""
    load_dotenv(ROOT / '.env')
    conn = psycopg2.connect(
        host=os.getenv('DB_HOST', '127.0.0.1'), port=int(os.getenv('DB_PORT', '5432')),
        dbname=os.getenv('DB_NAME', 'flicksense'), user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', ''), connect_timeout=10
    )
    try:
        with conn:
            with conn.cursor() as cur:
                # Jalankan pada database BARU / kompatibel saja.
                cur.execute((ROOT / 'database' / 'schema.sql').read_text(encoding='utf-8'))
                # Multiuser kalau sudah ada; kalau belum gunakan 10 film User 1.
                multi = ROOT / 'results' / 'rekomendasi_multiuser.csv'
                single = ROOT / 'results' / 'rekomendasi_user1.csv'
                rec_file = multi if multi.is_file() else single
                rows = list(read_csv(rec_file))

                movies_csv = ROOT / 'data' / 'ml-25m' / 'movies.csv'
                movie_source = movies_csv if movies_csv.is_file() else rec_file
                batch = []
                seen_movies = set()
                for row in (read_csv(movies_csv) if movies_csv.is_file() else rows):
                    mid = int(row['movieId'])
                    if mid in seen_movies:
                        continue
                    seen_movies.add(mid)
                    batch.append((mid, row['title'], row.get('genres', '')))
                    if len(batch) >= 1000:
                        execute_values(cur, '''INSERT INTO movies(movie_id,title,genres) VALUES %s
                            ON CONFLICT(movie_id) DO UPDATE SET title=EXCLUDED.title,
                            genres=EXCLUDED.genres''', batch)
                        batch.clear()
                if batch:
                    execute_values(cur, '''INSERT INTO movies(movie_id,title,genres) VALUES %s
                        ON CONFLICT(movie_id) DO UPDATE SET title=EXCLUDED.title,
                        genres=EXCLUDED.genres''', batch)
                print(f'Metadata {len(seen_movies)} film dari {movie_source.name} berhasil diimpor.')

                user_ids = sorted({int(r['userId']) for r in rows})
                if user_ids:
                    execute_values(cur, 'INSERT INTO users(user_id) VALUES %s ON CONFLICT DO NOTHING',
                                   [(i,) for i in user_ids])
                recs = [(int(r['userId']), int(r['movieId']), float(r['prediksi_rating']),
                         r.get('model_version') or 'als-sample20-v1') for r in rows]
                if recs:
                    execute_values(cur, '''INSERT INTO recommendations
                        (user_id,movie_id,predicted_score,model_version) VALUES %s
                        ON CONFLICT(user_id,movie_id,model_version)
                        DO UPDATE SET predicted_score=EXCLUDED.predicted_score,
                        generated_at=CURRENT_TIMESTAMP''', recs)
                print(f'Rekomendasi {len(recs)} baris dari {rec_file.name} berhasil diimpor.')

                metrics_rows = list(read_csv(ROOT / 'results' / 'evaluasi_als_20persen.csv'))
                if metrics_rows:
                    r = metrics_rows[0]
                    cur.execute('''INSERT INTO model_metrics
                        (model_version,sample_percent,train_count,test_count,valid_count,
                         coverage_percent,train_rmse,train_mae,test_rmse,test_mae)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                        ON CONFLICT(model_version) DO UPDATE SET
                         sample_percent=EXCLUDED.sample_percent, train_count=EXCLUDED.train_count,
                         test_count=EXCLUDED.test_count, valid_count=EXCLUDED.valid_count,
                         coverage_percent=EXCLUDED.coverage_percent,
                         train_rmse=EXCLUDED.train_rmse, train_mae=EXCLUDED.train_mae,
                         test_rmse=EXCLUDED.test_rmse, test_mae=EXCLUDED.test_mae,
                         recorded_at=CURRENT_TIMESTAMP''',
                        ('als-sample20-v1', float(r['Sampel_Persen']), int(r['Jumlah_Training']),
                         int(r['Jumlah_Testing']), int(r['Jumlah_Prediksi_Testing']),
                         float(r['Coverage_Persen']), float(r['Training_RMSE']),
                         float(r['Training_MAE']), float(r['Testing_RMSE']), float(r['Testing_MAE'])))
        print('IMPORT BERHASIL — database FlickSense siap dipakai.')
    finally:
        conn.close()


def try_sync_to_postgres():
    """Sinkronisasi opsional ke PostgreSQL setelah training/ekspor selesai."""
    env_file = ROOT / '.env'
    if not env_file.is_file() and not os.getenv('DB_PASSWORD'):
        print('Sinkronisasi PostgreSQL dilewati (.env belum dikonfigurasi).')
        return False
    try:
        import_to_postgres()
        return True
    except Exception as exc:
        print(f'Peringatan: gagal sinkronisasi ke PostgreSQL ({exc}). Hasil CSV tetap tersimpan.')
        return False


if __name__ == '__main__':
    import_to_postgres()
