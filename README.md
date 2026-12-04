# Sistem Rekomendasi Film Personal Berbasis Big Data

**Tugas Besar Mahadata (IF25-40402), Kelompok 5**
Program Studi Teknik Informatika, Institut Teknologi Sumatera

Pengembangan sistem rekomendasi film personal berbasis big data menggunakan Apache Spark MLlib (ALS), dengan PostgreSQL sebagai penyimpanan hasil dan dashboard web sebagai penyajian.

## Anggota

| No | Nama | NIM |
|----|------|-----|
| 1 | Mulya Delani | 123140019 |
| 2 | Eka Putri Azhari Ritonga | 123140028 |
| 3 | Gian Ivander | 123140040 |
| 4 | Muharyan Syaifullah | 123140045 |

## Teknologi

| Komponen | Teknologi | Status |
|----------|-----------|--------|
| Pemrosesan dan model | Python 3.11, Apache Spark (PySpark), Spark MLlib ALS | Berjalan |
| Penyimpanan | PostgreSQL | Berjalan (skema & impor hasil ALS selesai) |
| Dashboard | PHP, HTML, CSS, JavaScript | Rencana |

## Dataset

[MovieLens 25M](https://grouplens.org/datasets/movielens/25m/) dari GroupLens.

Dataset **tidak disertakan** di repository karena ukurannya besar. Unduh dari tautan di atas, lalu ekstrak ke folder `data/ml-25m/`.

## Struktur Repository

```
.
├── src/        # skrip Python (cek dataset, training ALS)
├── database/   # skema FlickSense, impor hasil ALS, dan verifikasi DB
├── db/         # skema alternatif movierec dan impor COPY
├── web/        # backend PHP dan frontend dashboard
├── results/    # keluaran evaluasi dan rekomendasi (CSV)
└── data/       # dataset lokal (tidak di-push)
```

## Implementasi Saat Ini

- Pembacaan data MovieLens 25M
- Training ALS pada sampel 4% dan 20%
- Evaluasi RMSE dan MAE
- Pengukuran prediction coverage
- Rekomendasi Top 10 film
- Skema database PostgreSQL (`movies`, `ratings`, `recommendations`, `experiments`)

## Menjalankan

Aktifkan virtual environment, lalu instal dependensi:

```bash
pip install -r requirements.txt
```

Verifikasi dataset:

```bash
python src/cek_dataset.py
```

Training baseline ALS:

```bash
python src/train_als.py
```

Eksperimen lanjutan:

```bash
python src/train_als_lanjutan.py
```

## Database (PostgreSQL)

Folder `database/` berisi skema utama FlickSense (`users`, `movies`, `recommendations`, `model_metrics`) yang terhubung dengan backend `web/api/`:

1. Salin `.env.example` menjadi `.env`, lalu isi `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, dan `DB_PASSWORD`.
2. Buat database `flicksense` di PostgreSQL.
3. Jalankan impor skema, metadata film, hasil rekomendasi, dan metrik evaluasi:
   ```bash
   python database/import_results.py
   ```
   *(Jika `data/ml-25m/movies.csv` tidak tersedia di lokal, skrip otomatis mengambil metadata film dari berkas hasil rekomendasi di `results/`.)*
4. Verifikasi koneksi dan jumlah baris tabel:
   ```bash
   python database/check_db.py
   ```

Folder `db/` juga tersedia sebagai skema alternatif (`movierec`) jika ingin melakukan impor massal via `COPY`.

Data yang dimasukkan ke database hanyalah daftar film, hasil rekomendasi, dan metrik evaluasi. Berkas dataset mentah tidak dimasukkan ke repository.

## Hasil Eksperimen

Sampel 20% data:

| Metrik | Nilai |
|--------|-------|
| Testing RMSE | 0.8674 |
| Testing MAE | 0.6721 |
| Prediction coverage | 99.6434% |

Berkas hasil lengkap ada di folder `results/`.

## Catatan

- Penyimpanan model Spark di Windows masih terkendala konfigurasi Hadoop.
- Integrasi hasil ALS ke PostgreSQL sudah berjalan melalui `database/import_results.py` (dashboard PHP dalam pengembangan).
- Metrik lain (misalnya Precision@10) belum dihitung.
