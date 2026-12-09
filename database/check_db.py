"""Periksa skema PostgreSQL yang benar; tidak cukup hanya tabelnya ada."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
import psycopg2

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {
    'users': {'user_id', 'source'},
    'movies': {'movie_id', 'title', 'genres'},
    'recommendations': {'user_id', 'movie_id', 'predicted_score', 'model_version', 'generated_at'},
    'model_metrics': {'model_version', 'sample_percent', 'train_count', 'test_count',
                      'valid_count', 'coverage_percent', 'train_rmse', 'train_mae',
                      'test_rmse', 'test_mae'},
}


def check() -> int:
    load_dotenv(ROOT / '.env')
    try:
        connection = psycopg2.connect(
            host=os.getenv('DB_HOST', '127.0.0.1'),
            port=int(os.getenv('DB_PORT', '5432')),
            dbname=os.getenv('DB_NAME', 'flicksense'),
            user=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', ''),
            connect_timeout=8,
        )
    except Exception as exc:
        print(f'ERROR: Tidak dapat tersambung ke PostgreSQL: {exc}')
        return 1
    problems = []
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT current_database()')
            print('Database:', cursor.fetchone()[0])
            for table, expected in REQUIRED.items():
                cursor.execute(
                    "SELECT column_name FROM information_schema.columns "
                    "WHERE table_schema='public' AND table_name=%s",
                    (table,),
                )
                actual = {row[0] for row in cursor.fetchall()}
                missing = expected - actual
                if missing:
                    problems.append(f'{table}: kolom tidak ada {sorted(missing)}')
                    print('TIDAK COCOK', table, sorted(missing))
                    continue
                # Nama tabel berasal dari konstanta REQUIRED, bukan input pengguna.
                cursor.execute(f'SELECT COUNT(*) FROM public.{table}')
                total = int(cursor.fetchone()[0])
                print(f'OK {table}: {total} baris')
                if table in ('recommendations', 'model_metrics') and total == 0:
                    problems.append(f'{table}: tabel kosong')
    finally:
        connection.close()
    if problems:
        print('BELUM SIAP:', '; '.join(problems))
        print('Bandingkan skema dengan database/schema.sql dan jalankan database/import_results.py.')
        return 1
    print('DATABASE SIAP: skema cocok, rekomendasi dan metrik tersedia.')
    return 0


if __name__ == '__main__':
    sys.exit(check())
