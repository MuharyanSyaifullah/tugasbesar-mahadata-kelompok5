"""Verifikasi berkas proyek FlickSense tanpa training atau koneksi database."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    'src/cek_dataset.py',
    'src/train_als.py',
    'src/train_als_lanjutan.py',
    'src/eda_lengkap.py',
    'src/tuning_als.py',
    'src/precision_at_10.py',
    'src/benchmark_partisi.py',
    'database/schema.sql',
    'database/import_results.py',
    'database/check_db.py',
    'results/hasil_baseline.csv',
    'results/evaluasi_als_20persen.csv',
    'results/rekomendasi_user1.csv',
    'web/index.html',
    'web/assets/app.js',
    'web/assets/styles.css',
    'web/api/_common.php',
    'web/api/recommendations.php',
    'web/api/metrics.php',
    '.env.example',
    'requirements.txt',
]
missing = [rel for rel in REQUIRED if not (ROOT / rel).is_file()]
print('=== VERIFIKASI FLICKSENSE ===')
for rel in REQUIRED:
    print(('TIDAK ADA' if rel in missing else 'OK') + ': ' + rel)

checks = {
    'results/evaluasi_als_20persen.csv': {
        'Jumlah_Training', 'Jumlah_Testing', 'Jumlah_Prediksi_Testing',
        'Coverage_Persen', 'Testing_RMSE', 'Testing_MAE',
    },
    'results/hasil_baseline.csv': {'Sampel_Persen', 'Testing_RMSE', 'Testing_MAE'},
    'results/rekomendasi_user1.csv': {'userId', 'movieId', 'title', 'genres', 'prediksi_rating'},
}
for filename, expected in checks.items():
    path = ROOT / filename
    if not path.is_file():
        continue
    with path.open('r', encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        cols = set(reader.fieldnames or [])
        n_rows = sum(1 for _ in reader)
    invalid = expected - cols
    if invalid or not n_rows:
        print(f'MASALAH CSV: {filename}; kolom hilang={sorted(invalid)}; baris={n_rows}')
        missing.append(filename)
    else:
        print(f'CSV VALID: {filename}; {n_rows} baris data')

print('\nSTATUS:', 'LENGKAP UNTUK DEMO CSV' if not missing else 'BELUM LENGKAP')
print('Catatan: verifikasi ini tidak menjalankan Spark, PHP, atau PostgreSQL.')
sys.exit(1 if missing else 0)
