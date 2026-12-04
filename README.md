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
| Penyimpanan | PostgreSQL | Skema selesai, data lengkap menyusul |
| Dashboard | PHP, HTML, CSS, JavaScript | Rencana |

## Dataset

[MovieLens 25M](https://grouplens.org/datasets/movielens/25m/) dari GroupLens.

Dataset **tidak disertakan** di repository karena ukurannya besar. Unduh dari tautan di atas, lalu ekstrak ke folder `data/ml-25m/`.

## Struktur Repository

```
.
├── src/        # skrip Python (cek dataset, training ALS)
├── db/         # skema dan skrip import PostgreSQL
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

Folder `db/` berisi skema dan skrip import.

1. Buat database: `createdb -U postgres movierec`
2. Buat tabel: `psql -U postgres -d movierec -f db/schema.sql`
3. Isi data mengikuti petunjuk di `db/README.md`

Data yang dimasukkan ke database hanyalah daftar film dan hasil rekomendasi. Berkas dataset mentah tidak dimasukkan ke repository.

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
- Integrasi hasil ALS ke PostgreSQL dan dashboard belum selesai.
- Metrik lain (misalnya Precision@10) belum dihitung.
