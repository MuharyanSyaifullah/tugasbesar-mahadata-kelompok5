"""Pemeriksaan lokal Git sebelum tag/push. Tidak mengubah riwayat."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def command(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True,
                          text=True, encoding='utf-8', errors='replace')


def main():
    if command('rev-parse','--is-inside-work-tree').returncode != 0:
        print('INFO: folder ini bukan checkout Git; lewati pemeriksaan branch/commit.')
        return 0
    branch=command('branch','--show-current').stdout.strip()
    remotes=command('remote','-v').stdout.strip()
    status=command('status','--short').stdout.strip().splitlines()
    print('BRANCH AKTIF:', branch)
    print('REMOTE:',remotes or '(belum ada)')
    print('FILE LOKAL BELUM COMMIT:',len(status))
    for line in status[:16]: print(' ', line)
    if len(status)>16:print('  ...')
    tracked=command('ls-files','-z').stdout.split('\0')
    unsafe=[f for f in tracked if f=='.env' or f.startswith('data/ml-25m/') or
            f.startswith('.venv/') or f.endswith('.zip') or f.startswith('pengumpulan/')]
    if unsafe:
        print('GAGAL: ada file sensitif/besar yang DILACAK GIT:', unsafe[:15])
        return 1
    if branch=='main' and status:
        print('PERINGATAN: perubahan belum commit sedang berada pada main. Gunakan branch fitur.')
    print('OK: tidak ditemukan .env, data mentah, .venv, ZIP, atau backup lokal yang dilacak Git.')
    print('Tag lokal:',command('tag','-l').stdout.strip().replace('\n',', ') or '(belum ada)')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
