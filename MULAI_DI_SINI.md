# MULAI DI SINI — FlickSense M4, kerja teknis mandiri

1. Backup folder `Tubes`, kemudian extract ZIP langsung ke root Tubes.
2. Dari CMD VS Code, jalankan `python scripts/finalisasi_m4.py` (cek cepat).
3. Jika valid, jalankan `scripts/finalisasi_m4.cmd` untuk semua eksperimen pada MovieLens 25M.
4. Untuk PostgreSQL, isi `.env` lalu siapkan server DB (lokal atau Docker) dan jalankan
   `python scripts/finalisasi_m4.py --postgres`.
5. Baca hasil di `docs/RINGKASAN_HASIL_OTOMATIS.md` dan lakukan peninjauan di GitHub.

**Jangan lupa:** `data/ml-25m/` tidak dikemas dalam ZIP dan tetap di laptop.
Tugas ini tidak membuat riwayat kontribusi teman: perubahan baru harus di-commit oleh
akun yang benar-benar mengerjakannya. Aturan dosen mengharuskan review PR asli.

Petunjuk rinci dan semua perintah: `docs/FINALISASI_SENDIRI.md`.
