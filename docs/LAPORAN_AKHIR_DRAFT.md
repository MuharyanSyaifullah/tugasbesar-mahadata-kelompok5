# Draf Laporan Akhir — FlickSense Kelompok 5

**Tugas Besar Mahadata IF25-40402 — Teknik Informatika ITERA**

> DRAF BERBASIS KODE DAN FILE HASIL. Sebelum dikumpulkan, isi nama/NIM semua anggota,
> pemeriksaan dosen, bukti eksperimen lanjutan terbaru, kontribusi Git aktual, dan format PDF.

## Abstrak

FlickSense adalah prototipe sistem rekomendasi film personal menggunakan *Collaborative Filtering*
dengan algoritma Alternating Least Squares (ALS) pada Apache Spark MLlib. Data yang digunakan
adalah MovieLens 25M yang berisi 25.000.095 rating untuk 62.423 film dari 162.541 pengguna.
Analisis eksploratif mencakup audit data dan distribusi rating/genre/aktivitas pengguna.
Pada eksperimen baseline yang tersimpan di `results/evaluasi_als_20persen.csv`,
sampel rating 20% menghasilkan RMSE
pengujian 0,8674, MAE 0,6721, dan prediction coverage 99,6434%. Angka coverage
adalah persentase pasangan uji yang memperoleh prediksi, bukan akurasi model.
Artefak eksperimen lanjutan juga mencatat hasil tuning ALS, Precision@10,
benchmark agregasi partisi, dan 200 rekomendasi multiuser. Integrasi PostgreSQL dan API PHP
telah teruji melalui `database/check_db.py` dan `scripts/smoke_api.py --require-postgres`.

**Kata kunci:** Big Data, MovieLens 25M, PySpark, ALS, sistem rekomendasi, PostgreSQL.

## 1. Pendahuluan

Banyaknya film menyulitkan pengguna menemukan konten yang sesuai preferensinya.
Rekomendasi personal membantu mengurutkan kandidat film berdasarkan pola penilaian pengguna.
Penelitian ini bertujuan (1) membangun pipeline analitik di Apache Spark, (2) melatih model
ALS untuk rating film, (3) mengevaluasi prediksi rating dengan RMSE/MAE/coverage, dan
(4) menyajikan hasil melalui antarmuka web FlickSense.

## 2. Data dan Arsitektur

Dataset MovieLens 25M berasal dari GroupLens Research. Input utama:
`ratings.csv` (userId, movieId, rating, timestamp) dan `movies.csv` (movieId, title, genres).
Dataset mentah tidak dimasukkan ke GitHub; pembaca mengunduhnya dari sumber resmi.

Arsitektur:

1. Ingesti data CSV MovieLens.
2. Audit kualitas dan EDA pada Spark DataFrame.
3. Sampling tanpa replacement, random split train/test 80:20 dengan seed 42 pada baseline.
4. Model ALS `rank=10`, `maxIter=10`, `regParam=0.1`, nonnegative.
5. Prediksi rating menggunakan Spark; drop cold-start yang tidak dapat diprediksi.
6. Ekspor CSV dan opsional impor ke PostgreSQL.
7. Penyajian top-10 film serta metrik di FlickSense.

Lihat diagram `docs/arsitektur.png` dan file sumber di `src/`, `database/`, `web/`.

## 3. Metode

### 3.1 EDA

Pemeriksaan jumlah baris, kolom null, rating di luar [0,5;5,0], duplikasi pasangan
(userId, movieId), distribusi rating, genre, dan aktivitas pengguna.
Hasil EDA lama menunjukkan nol null rating, nol rating di luar batas, nol duplikasi ekstra,
dan 5.062 film memiliki genre kosong/tidak terdaftar menurut pemeriksaan skrip.

### 3.2 ALS

Alternating Least Squares mempelajari faktor laten pengguna dan item dari matriks rating.
Pengaturan baseline tidak diklaim optimal tanpa tuning. Sampel 4% digunakan sebagai uji awal,
kemudian diperbesar menjadi 20%; test set keduanya tidak identik.

### 3.3 Evaluasi

MAE menghitung rata-rata kesalahan absolut, sedangkan RMSE lebih kuat memberi penalti
pada prediksi yang sangat meleset. Prediction coverage dihitung sebagai jumlah prediksi
valid dibagi jumlah baris test. Pengukuran Precision@10 pada kode tambahan memakai
holdout dengan relevansi rating >= 4, pengguna terbatas dan pemilihan kandidat Top 100,
sehingga tidak boleh diklaim sebagai evaluasi seluruh katalog.

Tuning versi terbaru memakai split 70% train / 15% validation / 15% test.
Model terbaik dipilih berdasarkan RMSE validation; test dipakai hanya sesudah pemilihan.

### 3.4 Kinerja paralel

Skrip `src/benchmark_partisi.py` menghitung waktu **agregasi Spark** untuk 2, 4, dan
8 partisi pada sampel rating yang sama. Hasil agregasi ini bukan waktu pelatihan ALS.
Catat CPU/RAM, sample fraction, Java/Python, ukuran data, dan nilai waktu dari CSV aktual.

## 4. Hasil dan Pembahasan

### 4.1 Hasil baseline yang sudah disimpan

| Eksperimen | Testing RMSE | Testing MAE |
|---|---:|---:|
| ALS sampel 4% | 1,1002 | 0,8570 |
| ALS sampel 20% | 0,8674 | 0,6721 |

Untuk ALS sampel 20%: training 4.003.291 baris, testing 1.001.205 baris,
997.635 prediksi uji valid, coverage 99,6434%, training RMSE 0,7015,
training MAE 0,5436, testing RMSE 0,8674, testing MAE 0,6721.

Gap RMSE training–testing menunjukkan performa pada data training lebih baik
namun belum cukup untuk menyimpulkan derajat overfitting tanpa validasi tambahan.
Perubahan hasil 4% ke 20% tidak membuktikan secara kausal pengaruh sampel
karena kedua uji memakai subset/split berbeda.

### 4.2 Hasil eksperimen lanjutan

Angka berikut tercatat pada artefak CSV di `results/`:

| Eksperimen | Hasil |
|---|---|
| Tuning ALS sampel 4% | Konfigurasi terbaik: rank 16, `maxIter=10`, `regParam=0.15`; RMSE validation 1,0587 dan RMSE testing 1,0576 |
| Precision@10 | 0,0; 100 pengguna dievaluasi, K=10, ambang relevansi 4,0, 0 hit dari 1.000 rekomendasi |
| Benchmark agregasi | 2 partisi: 0,899 detik; 4 partisi: 0,377 detik; 8 partisi: 0,381 detik |
| Rekomendasi multiuser | 200 baris rekomendasi |

Tuning memilih konfigurasi berdasarkan RMSE validation sebelum mengukur test set.
Precision@10 menggunakan prosedur kandidat terbatas pada skrip, sehingga nilai ini
bukan pengukuran ranking atas seluruh katalog. Benchmark mengukur agregasi Spark,
bukan durasi training ALS. Nilai-nilai tersebut merangkum artefak hasil yang tersedia,
bukan klaim bahwa eksperimen telah direproduksi di setiap komputer anggota.

### 4.3 Website dan basis data

Frontend v2 menyediakan mode CSV untuk kartu film, pencarian, filter genre, sorting,
rekomendasi pengguna dan metrik/EDA. Backend PHP mempunyai mode query PostgreSQL ketika
konfigurasi benar, serta fallback CSV. Koneksi PostgreSQL dan endpoint API PHP telah teruji
melalui `check_db.py` dan `smoke_api.py --require-postgres` (`source: postgresql`).

## 5. Kesimpulan dan Saran

Dari artefak baseline yang tersedia, model ALS mampu memprediksi sebagian besar
pasangan pengguna–film pada test set dengan coverage 99,6434% dan RMSE 0,8674.
Artefak tuning mencatat RMSE testing 1,0576 pada sampel 4%; Precision@10 tercatat 0,0,
benchmark agregasi 2/4/8 partisi tercatat 0,899/0,377/0,381 detik, dan ekspor
multiuser berisi 200 rekomendasi. Hasil ini mengikuti prosedur dan konfigurasi masing-masing,
sehingga tidak seluruhnya dapat dibandingkan langsung. Integrasi PostgreSQL dan API PHP
telah teruji lokal (`check_db.py` dan `smoke_api.py --require-postgres` lulus).

Pengembangan yang layak: pengujian ranking dengan kandidat yang lebih representatif,
evaluasi cold-start, perbandingan model pada split yang sama, validasi waktu/temporal,
dan peningkatan proses persistensi model di Windows.

## 6. Reproduksi dan bukti kontribusi

- Jalankan `scripts/finalisasi_m4.cmd` dari clone baru setelah menyiapkan MovieLens 25M.
- Laporan otomatis: `docs/RINGKASAN_HASIL_OTOMATIS.md`.
- Bukti Git: commit, PR yang ditinjau, dan tag rilis sesuai milestone sebenarnya.
- Bukti lingkungan lokal: `python --version`, `java -version`, `php -v`, `git log`.
- Nama, NIM, peran, akun dan pembagian kontribusi harus sesuai aktivitas nyata.

## 7. Daftar Pustaka

1. Harper, F. M., & Konstan, J. A. (2015). The MovieLens Datasets: History and Context.
   *ACM Transactions on Interactive Intelligent Systems*, 5(4), 19.
   https://doi.org/10.1145/2827872
2. GroupLens Research. MovieLens 25M dataset.
   https://grouplens.org/datasets/movielens/25m/
3. Apache Spark MLlib. Collaborative Filtering.
   https://spark.apache.org/docs/3.5.0/ml-collaborative-filtering.html
