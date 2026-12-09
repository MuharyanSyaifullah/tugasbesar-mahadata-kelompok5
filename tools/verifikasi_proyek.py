"""Periksa struktur standar dosen dan file hasil; tidak melatih model/akses database."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    'README.md', 'LICENSE', 'requirements.txt', '.gitignore',
    '.env.example', 'config/contoh.env', 'data/README.md', 'data/sample/ratings.csv',
    'data/sample/movies.csv', 'src/train_als_lanjutan.py', 'src/eda_lengkap.py',
    'src/benchmark_partisi.py', 'src/precision_at_10.py', 'src/tuning_als.py',
    'scripts/get_data.sh', 'scripts/run_pipeline.sh', 'scripts/run_eval.sh',
    'scripts/run_pipeline.cmd', 'scripts/run_eval.cmd',
    'database/schema.sql', 'database/import_results.py', 'database/check_db.py',
    'tests/test_project.py', 'docs/arsitektur.png', 'docs/GIT_WORKFLOW.md',
    'results/hasil_baseline.csv', 'results/evaluasi_als_20persen.csv',
    'results/rekomendasi_user1.csv', 'web/index.html', 'web/assets/app.js',
    'web/assets/styles.css', 'web/api/_common.php', 'web/api/recommendations.php',
    'web/api/metrics.php', 'web/api/eda.php',
]
CSV_CONTRACT = {
    'results/hasil_baseline.csv': {'Sampel_Persen', 'Testing_RMSE', 'Testing_MAE'},
    'results/evaluasi_als_20persen.csv': {'Jumlah_Training', 'Jumlah_Testing',
        'Jumlah_Prediksi_Testing', 'Coverage_Persen', 'Testing_RMSE', 'Testing_MAE'},
    'results/rekomendasi_user1.csv': {'userId', 'movieId', 'title', 'genres', 'prediksi_rating'},
}
issues = []
print('=== VERIFIKASI STRUKTUR MAHADATA ===')
for path in REQUIRED:
    ok = (ROOT / path).is_file()
    print(('OK   ' if ok else 'KURANG') + '  ' + path)
    if not ok:
        issues.append(path)

for path, columns in CSV_CONTRACT.items():
    if not (ROOT / path).is_file():
        continue
    with (ROOT / path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        got = set(reader.fieldnames or [])
        count = sum(1 for _ in reader)
    if not columns <= got or count == 0:
        issues.append(path + ' format/baris tidak lengkap')
    else:
        print(f'CSV OK {path} ({count} baris)')
print('\nSTATUS:', 'STRUKTUR PROYEK VALID' if not issues else 'MASIH ADA BERKAS KURANG')
print('Catatan: riwayat commit, PR, tag milestone, PostgreSQL, dan training Spark harus diuji terpisah.')
if issues:
    print('Masalah:', ', '.join(issues))
sys.exit(1 if issues else 0)
