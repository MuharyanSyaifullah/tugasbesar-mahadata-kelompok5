# Sistem Rekomendasi Film FlickSense

**Tugas Besar Mahadata (IF25-40402), Kelompok 5**  
Program Studi Teknik Informatika, Institut Teknologi Sumatera

Sistem rekomendasi film personal berbasis big data menggunakan **Apache Spark MLlib (Alternating Least Squares / ALS)** pada dataset MovieLens 25M, dilengkapi audit EDA, integrasi penyimpanan PostgreSQL, endpoint API PHP, serta dashboard web **FlickSense**.

## Anggota

| No | Nama | NIM |
|---:|---|---|
| 1 | Mulya Delani | 123140019 |
| 2 | Eka Putri Azhari Ritonga | 123140028 |
| 3 | Gian Ivander | 123140040 |
| 4 | Muharyan Syaifullah | 123140045 |

## Teknologi

| Komponen | Teknologi | Status |
|---|---|---|
| Pemrosesan dan model | Python 3.11, Apache Spark (PySpark), Spark MLlib ALS | Berjalan |
| Penyimpanan | PostgreSQL (`psycopg2-binary`, `.env`) | Berjalan (skema & impor hasil ALS selesai) |
| Backend API | PHP (`web/api/`) | Tersedia (dalam integrasi) |
| Dashboard | HTML, CSS, JavaScript | Berjalan (membaca CSV hasil ALS) |

## Fitur dan Isi Repository

- Verifikasi dan audit **EDA** penuh pada dataset MovieLens 25M (`results/eda/`).
- Eksperimen model **Spark MLlib ALS** pada sampel 4% dan 20%.
- Evaluasi model menggunakan **RMSE**, **MAE**, dan **prediction coverage**.
- Skrip tambahan untuk **tuning ALS**, **Precision@10**, **ekspor multi-user**, dan **benchmark partisi Spark**.
- Rekomendasi Top 10 yang menyaring film yang sudah diberi rating pengguna pada data training.
- Skema PostgreSQL (`database/` dan alternatif `db/`) serta skrip impor dan verifikasi tabel.
- Dashboard **FlickSense** untuk ringkasan dataset, metrik model, pencarian, dan Top 10 rekomendasi.
- Skrip verifikasi kelengkapan berkas proyek (`tools/verifikasi_proyek.py`).

## Struktur Repository

```text
.
├── README.md
├── requirements.txt
├── .env.example
├── src/
│   ├── cek_dataset.py          # Pemeriksaan dasar dataset MovieLens
│   ├── eda_lengkap.py          # Audit EDA penuh + grafik ke results/eda/
│   ├── train_als.py            # Eksperimen baseline ALS pada sampel 20%
│   ├── train_als_lanjutan.py   # Evaluasi lanjutan dan output CSV/rekomendasi
│   ├── tuning_als.py           # Tuning konfigurasi rank, maxIter, regParam
│   ├── precision_at_10.py      # Evaluasi Precision@10 berbasis holdout
│   ├── export_multiuser.py     # Ekspor rekomendasi Top 10 untuk banyak pengguna
│   └── benchmark_partisi.py    # Benchmark agregasi Spark berdasarkan jumlah partisi
├── database/
│   ├── schema.sql              # Skema utama FlickSense (users, movies, recommendations, model_metrics)
│   ├── import_results.py       # Impor skema, metadata film, rekomendasi, dan metrik ke PostgreSQL
│   └── check_db.py             # Verifikasi koneksi dan jumlah baris tabel PostgreSQL
├── db/
│   ├── schema.sql              # Skema alternatif movierec (movies, ratings, recommendations, experiments)
│   └── import_data.py          # Utilitas impor massal CSV via COPY
├── results/
│   ├── hasil_baseline.csv      # Perbandingan sampel 4% dan 20%
│   ├── evaluasi_als_20persen.csv
│   ├── rekomendasi_user1.csv
│   └── eda/                    # Ringkasan JSON, CSV, dan grafik distribusi EDA
├── tools/
│   └── verifikasi_proyek.py    # Verifikasi kelengkapan berkas proyek dan validitas CSV
├── web/
│   ├── index.html
│   ├── assets/
│   │   ├── styles.css
│   │   └── app.js
│   └── api/
│       ├── _common.php
│       ├── metrics.php
│       └── recommendations.php
└── data/                       # Dataset lokal (tidak disertakan di repository)
```

Folder `data/`, `models/`, `.venv/`, dan berkas `.env` sengaja tidak disertakan dan telah dimasukkan ke `.gitignore`.

## Dataset

Proyek menggunakan [MovieLens 25M](https://grouplens.org/datasets/movielens/25m/) dari GroupLens.

1. Unduh arsip `ml-25m.zip`.
2. Ekstrak isinya.
3. Letakkan pada struktur berikut:

```text
data/
└── ml-25m/
    ├── ratings.csv
    └── movies.csv
```

Ringkasan hasil audit EDA (`results/eda/ringkasan_eda.json`):
- Total rating: **25.000.095** (0 nilai null, 0 rating di luar rentang 0,5–5,0, 0 duplikasi pasangan user-film)
- Jumlah film: **62.423** (5.062 film tanpa genre terdaftar)
- Jumlah pengguna unik: **162.541**

## Instalasi

Disarankan menggunakan Python 3.11 dan Java JDK 17. Pastikan perintah `python` dan `java` tersedia di `PATH`.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Jika aktivasi PowerShell diblokir, jalankan:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Menjalankan Proyek

Jalankan seluruh perintah dari folder root repository.

### 1. Verifikasi kelengkapan proyek (tanpa dataset/DB)

```powershell
python tools/verifikasi_proyek.py
```

### 2. Pemeriksaan dataset & EDA

```powershell
python src/cek_dataset.py
python src/eda_lengkap.py
```

### 3. Training & evaluasi ALS

```powershell
# Baseline ALS (sampel 20%)
python src/train_als.py

# Evaluasi lanjutan -> menghasilkan results/evaluasi_als_20persen.csv & results/rekomendasi_user1.csv
python src/train_als_lanjutan.py
```

### 4. Eksperimen tambahan (opsional)

```powershell
python src/tuning_als.py
python src/precision_at_10.py
python src/export_multiuser.py
python src/benchmark_partisi.py
```

## Menjalankan Dashboard

Dashboard membaca berkas CSV pada folder `results/`; oleh karena itu, browser harus dilayani melalui HTTP server dari folder root repository (bukan membuka `web/index.html` langsung).

```powershell
python -m http.server 8000 --directory .
```

Buka di browser:

```text
http://localhost:8000/web/
```

Dashboard menyediakan:
- Ringkasan jumlah rating dan jumlah film MovieLens 25M.
- Testing RMSE dan prediction coverage pada subset 20%.
- Rekomendasi Top 10 untuk User 1 lengkap dengan pencarian judul dan genre.
- Grafik perbandingan RMSE dan MAE untuk sampel 4% dan 20%.

## Database (PostgreSQL)

Folder `database/` berisi skema utama FlickSense (`users`, `movies`, `recommendations`, `model_metrics`) yang terhubung dengan backend `web/api/`:

1. Salin `.env.example` menjadi `.env`, lalu isi `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, dan `DB_PASSWORD`.
2. Buat database `flicksense` di PostgreSQL.
3. Jalankan impor skema, metadata film, hasil rekomendasi, dan metrik evaluasi:
   ```powershell
   python database/import_results.py
   ```
   *(Jika `data/ml-25m/movies.csv` tidak tersedia di lokal, skrip otomatis mengambil metadata film dari berkas hasil rekomendasi di `results/`.)*
4. Verifikasi koneksi dan jumlah baris tabel:
   ```powershell
   python database/check_db.py
   ```

Folder `db/` juga tersedia sebagai skema alternatif (`movierec`) jika ingin melakukan impor massal via `COPY`.

Data yang dimasukkan ke database hanyalah daftar film, hasil rekomendasi, dan metrik evaluasi. Berkas dataset mentah tidak dimasukkan ke repository.

## Hasil Eksperimen

Hasil evaluasi yang tersimpan pada `results/evaluasi_als_20persen.csv`:

| Metrik | Nilai |
|---|---:|
| Sampel | 20% |
| Data training | 4.003.291 |
| Data testing | 1.001.205 |
| Prediksi testing valid | 997.635 |
| Prediction coverage | 99,6434% |
| Training RMSE | 0,7015 |
| Training MAE | 0,5436 |
| Testing RMSE | 0,8674 |
| Testing MAE | 0,6721 |

Perbandingan sampel pada `results/hasil_baseline.csv`:

| Sampel | Testing RMSE | Testing MAE |
|---:|---:|---:|
| 4% | 1,1002 | 0,8570 |
| 20% | 0,8674 | 0,6721 |

Eksperimen 4% dan 20% menggunakan sampel serta test set yang berbeda. Grafik dashboard menampilkan hasil masing-masing percobaan dan tidak dimaksudkan sebagai perbandingan pada test set yang identik.

### Interpretasi Skor Rekomendasi

Nilai `prediksi_rating` pada `rekomendasi_user1.csv` adalah **skor prediksi mentah ALS**, bukan rating bintang yang dibatasi 0,5–5,0. ALS dapat menghasilkan skor di atas 5 untuk pemeringkatan; skor tersebut digunakan untuk mengurutkan rekomendasi, bukan sebagai penilaian pengguna yang final.

## Catatan & Batasan Lingkungan

- Konfigurasi Spark berjalan pada `local[4]` dengan `spark.sql.shuffle.partitions=16` (skrip baseline juga mengatur `spark.driver.memory=8g`).
- Penyimpanan model Spark di Windows masih terkendala konfigurasi Hadoop/`winutils.exe`, sehingga penyimpanan model dilewati sementara.
- Integrasi hasil ALS ke PostgreSQL sudah berjalan melalui `database/import_results.py`, sedangkan frontend dashboard saat ini masih membaca CSV secara langsung (endpoint `web/api/` dalam tahap integrasi).
- Skrip evaluasi peringkat (`src/precision_at_10.py`), tuning (`src/tuning_als.py`), multi-user (`src/export_multiuser.py`), dan benchmark partisi (`src/benchmark_partisi.py`) sudah tersedia di `src/`, namun keluaran CSV-nya belum disertakan di `results/`.