# Data — MovieLens 25M

- **Sumber:** GroupLens Research, *MovieLens 25M Dataset*.
- **Halaman sumber:** https://grouplens.org/datasets/movielens/25m/
- **Cara mengakses:** unduh `ml-25m.zip` dari situs resminya dan baca berkas `README.txt` yang menyertai dataset untuk ketentuan penggunaan dan sitasi. Tahun akses proyek: 2026.
- **Jumlah pada audit EDA asli:** 25.000.095 rating; 62.423 film; 162.541 pengguna unik.
- **Lisensi/persyaratan penggunaan:** ikuti ketentuan `README.txt` resmi MovieLens yang menyertai ZIP; jangan asumsikan dataset otomatis bebas untuk redistribusi.
- **Data pribadi:** data MovieLens menggunakan userId pseudonim, tanpa nama asli dalam berkas yang dipakai proyek.

## Jalur file lokal

Ekstrak data hingga diperoleh struktur:

```text
data/ml-25m/ratings.csv
data/ml-25m/movies.csv
```

File raw berukuran besar **jangan di-commit**. Jalur `data/ml-25m/` dikecualikan `.gitignore`.

## Skema input

**ratings.csv:** `userId` (integer), `movieId` (integer), `rating` (float 0,5–5,0), `timestamp` (Unix epoch, integer).

**movies.csv:** `movieId` (integer), `title` (string), `genres` (string dengan pemisah `|`).

## Preprocessing dan eksperimen

- EDA: validasi nilai kosong, duplikasi (userId, movieId), rentang rating, genre, distribusi, dan aktivitas pengguna.
- Training: sampel rating acak tanpa replacement menggunakan seed `42`; baseline 4% dan 20%.
- Data tiap sampel dibagi dengan `randomSplit([0.8, 0.2], seed=42)`.
- `coldStartStrategy="drop"` mengeluarkan prediksi untuk ID yang tidak dikenal.
- Tidak ada data sintetis yang digunakan untuk *hasil training atau metrik* yang dilaporkan.

## Dataset kecil untuk uji struktur

`data/sample/{ratings,movies}.csv` berisi **data sintetis kecil**, hanya untuk smoke test format CSV dan pengujian kode. **Jangan** menggunakannya untuk mengklaim nilai RMSE/coverage pada dataset MovieLens.
