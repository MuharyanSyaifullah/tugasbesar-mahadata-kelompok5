"""Orkestrasi mandiri tanpa tindakan Git atau kredensial tersembunyi.

Mode verifikasi ringan (default):
  python scripts/finalisasi_m4.py

Mode seluruh eksperimen M4, memerlukan data MovieLens, Java, PySpark:
  python scripts/finalisasi_m4.py --all

Pengujian PostgreSQL opsional, hanya jika sudah diinstal dan .env benar:
  python scripts/finalisasi_m4.py --all --postgres
"""
from __future__ import annotations
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import os

ROOT = Path(__file__).resolve().parents[1]


def run(*args: str, env: dict[str,str] | None=None) -> None:
    print('\n' + '='*68, flush=True)
    print('JALANKAN:', ' '.join(args), flush=True)
    subprocess.run(args, check=True, cwd=ROOT, env=env)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all', action='store_true', help='Jalankan ulang EDA, ALS 20%, tuning, Precision@10, benchmark')
    parser.add_argument('--postgres', action='store_true', help='Import dan uji PostgreSQL, termasuk API nyata')
    parser.add_argument('--skip-php', action='store_true', help='Lewati smoke HTTP PHP bila PHP tidak terpasang')
    args = parser.parse_args()
    py = sys.executable
    try:
        run(py, 'tools/verifikasi_proyek.py')
        run(py, 'scripts/check_git.py')
        run(py, '-m', 'unittest', 'discover', '-s', 'tests', '-v')
        run(py, '-m', 'compileall', '-q', 'src', 'database', 'db', 'scripts', 'tools', 'tests')
        if shutil.which('node'):
            run('node', '--check', 'web/assets/app.js')
        else:
            print('CATATAN: Node.js tidak tersedia; sintaks JS belum diuji di perangkat ini.')
        if shutil.which('php'):
            for php in sorted((ROOT/'web/api').glob('*.php')):
                run('php', '-l', str(php))
            if not args.postgres:
                run(py, 'scripts/smoke_api.py')
        elif not args.skip_php:
            print('CATATAN: PHP tidak tersedia, smoke API PHP tidak dijalankan.')
        if args.all:
            run(py, 'scripts/get_data.py')
            run(py, 'scripts/backup_results.py')
            run(py, 'src/eda_lengkap.py')
            # Multiuser dibuat dari model ALS 20% yang SAMA, bukan model berbeda.
            fullenv=os.environ.copy()
            fullenv['EXPORT_MULTIUSER']='1'
            run(py, 'src/train_als_lanjutan.py', env=fullenv)
            run(py, 'src/tuning_als.py')
            run(py, 'src/precision_at_10.py')
            run(py, 'src/benchmark_partisi.py')
        if args.postgres:
            run(py, 'database/import_results.py')
            run(py, 'database/check_db.py')
            if shutil.which('php'):
                run(py, 'scripts/smoke_api.py', '--require-postgres')
            else:
                raise RuntimeError('PHP CLI wajib untuk verifikasi API PostgreSQL')
        run(py, 'scripts/generate_report.py')
    except (subprocess.CalledProcessError, RuntimeError) as exc:
        print('\nFINALISASI BELUM LULUS:', exc, file=sys.stderr)
        print('File lama aman: backup dari eksperimen --all berada di pengumpulan/backup_results/.')
        return 1
    print('\nFINALISASI: semua pemeriksaan yang DIMINTA dalam sesi ini lulus.')
    print('Git/PR/tag, PPT/laporan akhir, versi OS/Java, serta izin dosen tetap perlu diperiksa terpisah.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
