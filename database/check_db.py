"""Verifikasi koneksi PostgreSQL, keberadaan tabel, dan jumlah data FlickSense."""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import psycopg2

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')

TABLES = ('users', 'movies', 'recommendations', 'model_metrics')


def main() -> int:
    try:
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST', '127.0.0.1'),
            port=int(os.getenv('DB_PORT', '5432')),
            dbname=os.getenv('DB_NAME', 'flicksense'),
            user=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', ''),
            connect_timeout=10,
        )
    except Exception as exc:
        print(f'GAGAL KONEKSI POSTGRESQL: {exc}')
        return 1

    try:
        with conn.cursor() as cur:
            cur.execute('SELECT current_database(), version()')
            db_name, version = cur.fetchone()
            print(f'Database aktif : {db_name}')
            print(f'Versi server   : {version.split(",")[0]}')

            missing = []
            for table in TABLES:
                cur.execute(
                    "SELECT to_regclass(%s)",
                    (f'public.{table}',),
                )
                if cur.fetchone()[0] is None:
                    missing.append(table)
                    print(f'TIDAK ADA      : tabel {table}')
                    continue
                cur.execute(f'SELECT COUNT(*) FROM {table}')
                count = cur.fetchone()[0]
                print(f'OK             : tabel {table} ({count} baris)')

            if missing:
                print('\nSTATUS: SKEMA BELUM LENGKAP — jalankan database/schema.sql atau import_results.py')
                return 1

        print('\nSTATUS: DATABASE FLICKSENSE SIAP DIGUNAKAN')
        return 0
    finally:
        conn.close()


if __name__ == '__main__':
    sys.exit(main())
