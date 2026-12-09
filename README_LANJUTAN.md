# FlickSense — Kode tambahan Mahadata Kelompok 5 (Minggu 9–13)

**Ini bukan ZIP submission final.** Ini tambahan untuk proyek lokal `Tubes` yang sudah punya `src/train_als*.py`, `results/*.csv`, `README.md`, dan dataset MovieLens lokal. Paket ini **tidak** menyertakan data MovieLens atau hasil eksperimen tambahan fiktif.

## Apa yang ditambahkan?

| Bagian | Berkas | Fungsi |
|---|---|---|
| Minggu 9 | `src/eda_lengkap.py` | Audit null, duplikasi, rating, genre, 3 grafik dan CSV hasil EDA |
| Minggu 10/11 | `src/tuning_als.py` | Tiga kombinasi ALS pada sample + test split yang sama |
| Minggu 11 | `src/precision_at_10.py` | Evaluasi ranking Top-10 berdasarkan holdout positif rating ≥4; nilai baru ada setelah dijalankan |
| Kinerja Spark | `src/benchmark_partisi.py` | Tiga konfigurasi jumlah partisi **untuk agregasi**, bukan training ALS |
| Demo multiuser | `src/export_multiuser.py` | Mengekspor rekomendasi untuk sampai 20 user (default) lewat training baru sampel 4% |
| PostgreSQL | `database/schema.sql`, `database/import_results.py`, `.env.example` | Skema usulan mandiri dan impor metadata/hasil model tanpa retraining baseline |
| Web | `web/index.html`, `web/assets/`, `web/api/` | Tetap bisa menggunakan CSV; pada server PHP dapat memakai PostgreSQL atau fallback CSV |
| Pemeriksaan | `tools/verifikasi_proyek.py` | Cek kehadiran file dan struktur CSV baseline tanpa training |

## Urutan wajib sebelum tenggat pengumpulan

1. **Backup website yang sekarang berhasil**, lalu ekstrak paket ke root folder `D:\Kuliah\Semester-7\Mahadata\Tubes`. Jangan ekstrak ke dalam subfolder `web/` atau `src/`.
2. Cek data sebelumnya masih ada: `results/hasil_baseline.csv`, `results/evaluasi_als_20persen.csv`, `results/rekomendasi_user1.csv`.
3. Jalankan `python tools\verifikasi_proyek.py`.
4. Jalankan demo dengan Python (tanpa PostgreSQL): dari root `Tubes`, `python -m http.server 8000 --bind 127.0.0.1`, buka `http://127.0.0.1:8000/web/`.
5. **Buat ulang ZIP coding final** karena ZIP lama tidak berisi berkas tambahan ini; periksa PPT dan serahkan sebelum deadline. Jangan menunggu pengujian berat atau PostgreSQL bila belum siap.

## Menjalankan kode analitik tambahan (bila ada waktu)

Jalankan dari root folder `Tubes` pada terminal CMD yang sudah memakai `.venv`:

```cmd
python src\eda_lengkap.py
python src\tuning_als.py
python src\precision_at_10.py
python src\benchmark_partisi.py
python src\export_multiuser.py
```

Masing-masing kode **belum dijalankan pada dataset asli di lingkungan pembuatan paket**, jadi hasil baru hanya sah jika kamu melihat eksekusi sukses. Menjalankan seluruhnya bersamaan tidak disarankan; lakukan satu per satu. Default untuk tuning, Precision@10, dan export multiuser memakai subset **4%** agar lebih mudah dicoba, bukan model baseline 20% yang sudah dievaluasi sebelumnya. Untuk memakai 20% di eksperimen lanjutan, set variabel lingkungan `ALS_SAMPLE=0.20` atau `MULTIUSER_SAMPLE=0.20` pada CMD sebelum run — **akan melakukan training baru**, bukan memuat model lama.

Hasil yang dihasilkan setelah eksekusi:
- `results/eda/ringkasan_eda.json`, `distribusi_rating.png`, `top_10_genre.png`, `aktivitas_pengguna.png` dan CSV pendukung.
- `results/tuning_als.csv`.
- `results/precision_at_10.csv`.
- `results/benchmark_partisi.csv`.
- `results/rekomendasi_multiuser.csv`.

**Batasan evaluasi**: Precision@10 menggunakan holdout positif pengguna dan kandidat semua item model, bukan prediksi rating biasa. Benchmark hanya mengukur agregasi Spark pada data yang sama, bukan latensi keseluruhan sistem maupun waktu pelatihan ALS. Perbandingan baseline 4% dan 20% historis menggunakan test set berbeda; tidak dapat dinyatakan perbandingan kausal akurasi model.

## PostgreSQL opsional (setelah koordinasi dengan teman)

**PENTING:** Jangan jalankan `database/schema.sql` pada database buatan teman tanpa membandingkan skema. Skrip ini mengasumsikan nama tabel `users`, `movies`, `recommendations`, `model_metrics` dan kolom sesuai skema usulan. Jika teman sudah punya database, sesuaikan pemetaan kolom terlebih dahulu.

1. Instal dan jalankan layanan PostgreSQL, buat database baru `flicksense` bila belum ada. Siapkan Python `psycopg2-binary` dan `python-dotenv` (yang sudah diinstal sebelumnya).
2. Copy `.env.example` ke `.env` di root `Tubes` dan masukkan password PostgreSQL lokal. Jangan upload `.env` ke GitHub atau ZIP.
3. Jalankan `python database\import_results.py`. Skrip memasukkan metadata film (±62 ribu) dan hasil rekomendasi yang sudah ada; **tidak** mengimpor 25 juta rating dan **tidak** melatih ulang ALS.
4. Pasang PHP minimal 8.1 beserta ekstensi `pdo_pgsql` (`php -m`). Untuk demo lokal, jalankan `php -S 127.0.0.1:8000 -t web` dari folder `Tubes` dan buka `http://127.0.0.1:8000/`. API membaca database jika terhubung, atau CSV jika tidak.

**Keamanan:** PHP built-in server adalah untuk demonstrasi lokal, bukan produksi publik. `users` dalam skema hanyalah ID pseudonim MovieLens, belum akun login, dan rekomendasi belum dihasilkan otomatis untuk setiap user baru. Untuk deploy publik, perlu autentikasi, pembatasan permintaan, konfigurasi server, dan peninjauan keamanan.

## Setelah teman push PostgreSQL ke GitHub

Cek `git status` dan `git pull origin main` hanya setelah pekerjaan lokal tersimpan. Tinjau file baru sebelum menggabungkan skema. Jika nama tabel/kolom berbeda, **jangan menimpa tabel teman**: sesuaikan `database/import_results.py`, `web/api/recommendations.php`, dan `web/api/metrics.php` ke skema yang sebenarnya.

## Catatan reproduksibilitas

Baseline 20% sebelumnya: testing RMSE **0,8674**, testing MAE **0,6721**, coverage **99,6434%**, dari screenshot/CSV hasil eksperimen pengguna. Penyimpanan model Spark masih bermasalah pada Windows, sehingga kode multiuser melatih **model lain** dan hasilnya tidak boleh diklaim berasal dari model 20% tadi. Skor ALS di atas 5 adalah skor prediksi mentah dan digunakan untuk ranking, bukan nilai rating sah pada rentang 0,5–5.
