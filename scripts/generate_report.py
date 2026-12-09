"""Buat laporan ringkas terukur dari CSV (tanpa mengarang hasil eksperimen)."""
from datetime import datetime, timezone
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'RINGKASAN_HASIL_OTOMATIS.md'


def get_rows(path: str) -> list[dict[str, str]]:
    source = ROOT / path
    if not source.exists():
        return []
    with source.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def fmt(v: str | float | int, n: int = 4) -> str:
    return f'{float(v):.{n}f}'.replace('.', ',')


def generate() -> Path:
    lines = [
        '# Ringkasan hasil FlickSense — dihasilkan dari file proyek', '',
        'Dibuat (UTC): ' + datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), '',
        '> Catatan integritas: keberadaan CSV tidak membuktikan skrip sudah dijalankan ulang di komputer ini.',
        '> Hasil baru hanya boleh diklaim setelah diperiksa log prosesnya.', '',
    ]
    metrics = get_rows('results/evaluasi_als_20persen.csv')
    if metrics:
        m = metrics[0]
        lines += ['## Baseline ALS 20% (hasil CSV yang tersedia)', '',
            f"- Training: **{int(m['Jumlah_Training']):,}** rating.",
            f"- Testing: **{int(m['Jumlah_Testing']):,}** rating.",
            f"- Prediksi valid: **{int(m['Jumlah_Prediksi_Testing']):,}**.",
            f"- Coverage: **{fmt(m['Coverage_Persen'])}%** (bukan akurasi).",
            f"- RMSE testing: **{fmt(m['Testing_RMSE'])}**.",
            f"- MAE testing: **{fmt(m['Testing_MAE'])}**.", '']
    else:
        lines += ['## Baseline', '', 'Belum ada CSV evaluasi.', '']
    eda_path = ROOT / 'results/eda/ringkasan_eda.json'
    if eda_path.exists():
        payload = json.loads(eda_path.read_text(encoding='utf-8'))
        lines += ['## EDA (dari JSON yang tersedia)', '',
                  f"- Rating: {payload.get('jumlah_rating', '—')}",
                  f"- Film: {payload.get('jumlah_film', '—')}",
                  f"- Pengguna: {payload.get('jumlah_pengguna_unik', '—')}", '']
    specs = [
        ('Tuning ALS', 'results/tuning_als.csv'),
        ('Precision@10', 'results/precision_at_10.csv'),
        ('Benchmark partisi Spark', 'results/benchmark_partisi.csv'),
        ('Rekomendasi multiuser', 'results/rekomendasi_multiuser.csv'),
    ]
    lines += ['## Eksperimen tambahan', '']
    for title, filename in specs:
        rows = get_rows(filename)
        lines += [f'### {title}', '',
                  f'**{len(rows)} baris hasil tersedia** pada `{filename}`.' if rows else 'Belum ada CSV hasil pada paket ini.', '']
        if rows:
            keys = list(rows[0])
            lines += ['| ' + ' | '.join(keys) + ' |', '| ' + ' | '.join(['---'] * len(keys)) + ' |']
            for row in rows[:8]:
                lines += ['| ' + ' | '.join(str(row.get(key,'')) for key in keys) + ' |']
            if len(rows)>8:lines += [f'(Menampilkan 8 dari {len(rows)} baris.)']
            lines += ['']
    lines += ['## Hal yang masih memerlukan pemeriksaan manual', '',
        '- Kesesuaian angka CSV dengan log training pada komputer anggota.',
        '- Integrasi PostgreSQL: jalankan `python database/check_db.py` dan `python scripts/smoke_api.py --require-postgres`.',
        '- Kontribusi Git, reviewer PR, izin dosen, tag milestone dan dokumen final tidak dapat disimpulkan dari ZIP.',
        '- Verifikasi bahwa experiment tuning memakai split validasi terpisah; lihat kode `src/tuning_als.py`.', '']
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text('\n'.join(lines),encoding='utf-8')
    print('Laporan dihasilkan:', OUT)
    return OUT


if __name__ == '__main__':
    generate()
