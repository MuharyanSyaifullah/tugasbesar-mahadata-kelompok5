"""Uji endpoint HTTP PHP lokal tanpa bergantung pada PostgreSQL.

Jalankan: python scripts/smoke_api.py
Jalankan: python scripts/smoke_api.py --require-postgres
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, build_opener

ROOT = Path(__file__).resolve().parents[1]
_NO_PROXY_OPENER = build_opener(ProxyHandler({}))


def get_json(url: str, expect_status: int = 200) -> dict:
    try:
        with _NO_PROXY_OPENER.open(url, timeout=3) as response:
            if response.status != expect_status:
                raise AssertionError(f'{url}: HTTP {response.status}, diharapkan {expect_status}')
            return json.load(response)
    except HTTPError as exc:
        if exc.code != expect_status:
            raise AssertionError(f'{url}: HTTP {exc.code}, diharapkan {expect_status}') from exc
        return json.load(exc)


def _find_php_command() -> list[str]:
    php = shutil.which('php')
    if php:
        return [php]
    candidates = [
        (
            Path(r'C:\php-8.5.12-Win32-vs17-x64\php.exe'),
            ['-d', r'extension_dir=C:\php-8.5.12-Win32-vs17-x64\ext', '-d', 'extension=pdo_pgsql'],
        ),
        (Path(r'C:\xampp\php\php.exe'), ['-d', 'extension=pdo_pgsql']),
    ]
    for exe, args in candidates:
        if exe.is_file():
            return [str(exe), *args]
    raise RuntimeError('PHP CLI belum terpasang/masuk PATH; pasang PHP beserta pdo_pgsql jika ingin PostgreSQL.')


def smoke(require_postgres: bool = False) -> None:
    php_cmd = _find_php_command()
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    base = f'http://127.0.0.1:{port}/api/'
    proc = subprocess.Popen([*php_cmd, '-S', f'127.0.0.1:{port}', '-t', str(ROOT/'web')],
                            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(40):
            if proc.poll() is not None:
                raise RuntimeError('Server PHP berhenti sebelum pengujian. Periksa php -v.')
            try:
                rec = get_json(base + 'recommendations.php?user_id=1')
                break
            except (URLError, ConnectionError):
                time.sleep(0.15)
        else:
            raise RuntimeError('Tidak berhasil terhubung ke server PHP lokal')
        assert rec.get('source') in ('csv', 'postgresql'), rec
        assert rec.get('user_id') == 1, rec
        assert 1 <= len(rec.get('items', [])) <= 10, 'User 1 harus memiliki daftar rekomendasi'
        for row in rec['items']:
            assert row.get('title'), row
            float(row['prediksi_rating'])
        metrics = get_json(base + 'metrics.php')
        assert metrics.get('source') in ('csv', 'postgresql'), metrics
        assert metrics.get('evaluation'), 'Data evaluasi tidak tersedia'
        eda = get_json(base + 'eda.php')
        assert eda.get('ratings') and eda.get('genres'), 'Hasil EDA tidak terbaca'
        invalid = get_json(base + 'recommendations.php?user_id=not-a-number', 400)
        assert invalid.get('source') == 'error', 'Validasi input tidak berjalan'
        if require_postgres:
            assert rec['source'] == 'postgresql' and metrics['source'] == 'postgresql', (
                'Mode PostgreSQL gagal/masih fallback CSV: periksa .env, PHP pdo_pgsql dan DB aktif')
        print('API SMOKE LULUS:', len(rec['items']), 'rekomendasi; sumber:', rec['source'])
        print('Metrik:', metrics['source'], '| EDA: tersedia | input tidak valid: HTTP 400')
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=3)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-postgres', action='store_true')
    args = parser.parse_args()
    try:
        smoke(args.require_postgres)
        return 0
    except Exception as exc:
        print('API SMOKE GAGAL:', exc, file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
