# Checklist final Mahadata IF25-40402

Sumber: dokumen dosen *Standar Pengumpulan Kode*, halaman 1–5.
`[ ]` berarti masih harus diverifikasi. ZIP ini bukan bukti semua item lengkap.

## Repositori & kontribusi
- [ ] Nama repo mengikuti pola `mahadata-if25-40402-kel05-flicksense`.
- [ ] Repositori **privat** dan dosen (akun resmi belum disediakan) ditambahkan sebagai kolaborator.
- [ ] Semua anggota memiliki akun sendiri dan commit bermakna.
- [ ] Setiap pekerjaan baru dilakukan pada feature branch dan PR direview minimal satu anggota lain.
- [ ] Tidak ada force push ke main / manipulasi sejarah.
- [ ] Tag historis `v0.1-m1`, `v0.2-m2`, `v0.3-m3` menunjuk commit milestone asli.
- [ ] `v1.0-final` dibuat setelah seluruh syarat M4 terpenuhi.

## Struktur & reproduksi
- [x] README 10 bagian dari template dosen; identitas anggota belum lengkap.
- [x] `data/README.md`, `data/sample/`, `scripts/`, `tests/`, `config/`, `docs/`.
- [x] `scripts/run_pipeline.sh`, `scripts/run_eval.sh`, dan padanan CMD Windows.
- [ ] Pipeline Spark berhasil diuji ulang di clone baru dengan data MovieLens asli.
- [ ] Durasi eksekusi, versi Java/Python/OS aktual dicatat pada README/laporan.
- [ ] Dataset raw tetap tidak di-Git; lisensi/izin MovieLens diperiksa.
- [x] PostgreSQL nyata tersambung dan `python database/check_db.py` serta `python scripts/smoke_api.py --require-postgres` lulus.
- [ ] Eksperimen kinerja paralel dan hasil CSV/analisis tersedia untuk M4.
- [ ] Slide M3 dan laporan M4 ditambahkan ke `docs/` sesuai milestone.
- [ ] Semua nama/NIM/akun Git asli dan kontribusi di README diisi lengkap.
- [ ] Pilihan LICENSE disepakati seluruh anggota dan dosen bila ada ketentuan khusus.
- [ ] Tidak ada `.env`, password, token, data pribadi, dan file sementara di Git.
- [ ] Hasil dalam laporan konsisten dengan CSV dan tidak menyebut coverage sebagai akurasi.

## Perintah pemeriksaan lokal
```bat
python tools\verifikasi_proyek.py
python -m unittest discover -s tests -v
python -m compileall -q src tools scripts database tests
git status
git branch -a
git tag -l
git log --all --oneline --decorate
```

## Tambahan untuk paket finalisasi mandiri

- [ ] `python scripts/finalisasi_m4.py` lulus di laptop dan bukti output disimpan.
- [ ] `scripts/finalisasi_m4.cmd` berhasil sampai akhir pada MovieLens 25M, atau tulis kegagalan aktual.
- [ ] `results/rekomendasi_multiuser.csv`, `results/benchmark_partisi.csv`,
      `results/tuning_als.csv`, `results/precision_at_10.csv` **benar-benar dihasilkan**.
- [ ] `python database/check_db.py` dan `python scripts/smoke_api.py --require-postgres` lulus.
- [ ] `docs/RINGKASAN_HASIL_OTOMATIS.md` sesuai hasil CSV terbaru.
- [ ] Final commit direview lalu ditag `v1.0-final` setelah semua syarat dipenuhi.
