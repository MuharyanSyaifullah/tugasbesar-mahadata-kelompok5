"""Backup keluaran eksperimen sebelum training berat yang dapat menimpa CSV lama."""
import argparse
from datetime import datetime
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results'


def backup() -> Path:
    target = ROOT / 'pengumpulan' / 'backup_results' / datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    target.mkdir(parents=True, exist_ok=False)
    for item in OUT.rglob('*'):
        if item.is_file():
            dest = target / item.relative_to(OUT)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, dest)
    print('Backup hasil tersimpan:', target)
    return target


if __name__ == '__main__':
    backup()
