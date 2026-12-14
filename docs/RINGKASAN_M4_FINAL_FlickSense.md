# Ringkasan Milestone 4 (M4) — FlickSense

**Tugas Besar Mahadata IF25-40402 · Kelompok 5 · Institut Teknologi Sumatera**
**Tanggal pembaruan:** 9 Desember 2026
**Repositori:** https://github.com/MuharyanSyaifullah/tugasbesar-mahadata-kelompok5

## 1. Tujuan dan cakupan

FlickSense merupakan sistem rekomendasi film personal berbasis *collaborative filtering* dengan algoritma **Alternating Least Squares (ALS)** pada **Apache Spark MLlib / PySpark**. Proyek memanfaatkan MovieLens 25M, melaksanakan eksplorasi data, pelatihan dan evaluasi model, tuning hyperparameter, evaluasi Top-K, serta benchmark agregasi Spark. Website menampilkan rekomendasi dan hasil eksperimen dari PostgreSQL melalui API PHP (dengan *fallback* otomatis ke CSV bila database tidak tersedia).

## 2. Dataset dan persiapan

| Indikator | Nilai |
|---|---:|
| Jumlah rating | 25.000.095 |
| Film pada `movies.csv` | 62.423 |
| Pengguna unik dari EDA | 162.541 |

Dataset tidak disertakan seluruhnya di repository; pengguna dapat mengambil MovieLens 25M dari GroupLens. Sampel sintetis kecil disediakan untuk pengujian otomatis. Eksperimen ALS baseline dijalankan pada subset rating 4% dan 20%, bukan seluruh 25 juta rating secara bersamaan untuk training.

## 3. Hasil baseline ALS (subset 20%)

Berdasarkan `results/evaluasi_als_20persen.csv`:

| Indikator | Nilai |
|---|---:|
| Rating training | 4.003.291 |
| Rating testing | 1.001.205 |
| Prediksi testing valid | 997.635 |
| Testing RMSE | **0,8674** |
| Testing MAE | **0,6721** |
| Training RMSE | 0,7015 |
| Training MAE | 0,5436 |
| Prediction coverage | **99,6434%** |

**Catatan interpretasi:** Coverage 99,6434% adalah proporsi pasangan pengguna–film pada data uji yang berhasil diberi prediksi, **bukan akurasi 99,64%**. RMSE/MAE dihitung pada prediksi valid setelah penerapan `coldStartStrategy="drop"`.

## 4. Tuning hyperparameter ALS (subset 4%)

Berdasarkan `results/tuning_als.csv`, tiga konfigurasi diuji pada pembagian **train / validation / test**. Pemilihan konfigurasi dilakukan menggunakan RMSE *validation*, lalu hasilnya dilaporkan pada set *test* yang terpisah.

| rank | maxIter | regParam | Validation RMSE | Dipilih? |
|---:|---:|---:|---:|---|
| 8 | 8 | 0,10 | 1,1381 | Tidak |
| 10 | 10 | 0,10 | 1,1277 | Tidak |
| **16** | **10** | **0,15** | **1,0587** | **Ya** |

Konfigurasi terpilih memperoleh **test RMSE 1,0576**, **test MAE 0,8302**, dan **test coverage 93,947%** pada subset 4%. Hasil tuning ini **tidak dapat dibandingkan langsung** dengan RMSE baseline 20% karena menggunakan ukuran subset dan pembagian data berbeda.

## 5. Precision@10 dan keterbatasan ranking

Berdasarkan `results/precision_at_10.csv`:

| Indikator | Nilai |
|---|---:|
| Fraksi sampel | 4% |
| Pengguna dievaluasi | 100 |
| K | 10 |
| Ambang relevansi | Rating ≥ 4,0 |
| Jumlah rekomendasi dikembalikan | 1.000 |
| Hit terhadap item relevan pada holdout | 0 |
| **Precision@10** | **0,0000** |

Nilai nol harus dilaporkan secara terbuka sebagai hasil pengujian pada skenario ini. Hasil tersebut menunjukkan keterbatasan evaluasi ranking saat ini; tidak tepat diklaim sebagai hasil rekomendasi Top-K yang baik. Diperlukan diagnosis lebih lanjut pada pemilihan pengguna, kandidat item, dan protokol holdout untuk interpretasi yang lebih kuat.

## 6. Benchmark partisi Spark

Berdasarkan `results/benchmark_partisi.csv`, semua konfigurasi memproses **1.000.283 rating** dalam uji agregasi.

| Partisi | Waktu agregasi |
|---:|---:|
| 2 | 0,899 detik |
| **4** | **0,377 detik** |
| 8 | 0,381 detik |

Empat partisi menjadi yang tercepat **pada satu rangkaian pengukuran ini** (sekitar 2,38× lebih cepat daripada dua partisi). Ini adalah **benchmark agregasi Spark, bukan benchmark waktu pelatihan ALS**. Pengukuran berulang diperlukan sebelum menarik kesimpulan umum tentang konfigurasi optimal.

## 7. Rekomendasi multiuser dan website

File `results/rekomendasi_multiuser.csv` berisi **200 baris**, yakni Top 10 untuk 20 pengguna. Website FlickSense telah diuji berjalan pada **mode CSV** dan menampilkan daftar rekomendasi, pencarian judul/genre, serta metrik model. Skor prediksi ALS untuk beberapa film dapat **melebihi 5**; angka tersebut adalah **skor mentah model untuk pemeringkatan**, bukan rating pengguna pada skala 0,5–5,0. Keluaran rekomendasi merupakan batch yang telah diekspor, bukan inferensi ALS secara langsung setiap kali halaman dibuka.

## 8. Implementasi database dan status pengujian

- **Sudah tersedia dalam source:** `database/schema.sql`, `database/import_results.py`, `database/check_db.py`, `database/compose.yml`, dan endpoint PHP pada `web/api/`.
- **Tervalidasi (PostgreSQL & API PHP):** `python database/import_results.py` dan `python database/check_db.py` berhasil memverifikasi database `flicksense` (20 `users`, 73 `movies`, 200 `recommendations`, 1 `model_metrics`). Uji `python scripts/smoke_api.py --require-postgres` juga lulus dengan `recommendations.php` dan `metrics.php` mengembalikan `source: postgresql` (sedangkan `eda.php` tetap memakai CSV).
- **Yang telah berhasil lainnya:** `python scripts/finalisasi_m4.py` melaporkan struktur proyek valid; 13 dari 13 unit test lulus; pemeriksaan sintaks Python dan JavaScript lulus.

## 9. Keterbatasan dan langkah lanjutan

1. Precision@10 = 0 pada protokol evaluasi saat ini dan perlu dianalisis lebih lanjut.
2. Persistensi model ALS pada lingkungan Windows belum dipastikan berhasil; CSV hasil batch telah dihasilkan.
3. `api/eda.php` tetap membaca CSV hasil EDA, sedangkan rekomendasi dan metrik model sudah membaca PostgreSQL saat dijalankan lewat `scripts/run_web_php.cmd`.
4. Eksperimen subset 4% dan 20% memakai set pengujian berbeda; perbandingan tidak boleh diklaim sebagai uji kausal yang terkontrol.
5. Benchmark hanya mencakup satu pengukuran waktu agregasi per jumlah partisi.

## 10. Reproduksibilitas dan bukti

Perintah pemeriksaan cepat dari root repository:

```cmd
python scripts\finalisasi_m4.py
python -m unittest discover -s tests -v
```

Bukti numerik tersimpan di:

- `results/evaluasi_als_20persen.csv`
- `results/hasil_baseline.csv`
- `results/tuning_als.csv`
- `results/precision_at_10.csv`
- `results/benchmark_partisi.csv`
- `results/rekomendasi_multiuser.csv`
- `results/eda/`

Pemeriksaan cepat membuktikan konsistensi struktur, output dan unit test yang tersedia; **bukan** bukti bahwa semua eksperimen Spark telah dilatih ulang pada setiap komputer. Untuk verifikasi eksekusi, lihat log training masing-masing eksperimen.

## 11. Kesimpulan M4

FlickSense telah menghasilkan pipeline rekomendasi film dengan ALS, evaluasi prediksi rating, hasil tuning hyperparameter, uji ranking Top-K, benchmark partisi agregasi, dan keluaran rekomendasi multiuser. Eksperimen baseline subset 20% mencapai RMSE 0,8674, MAE 0,6721, dan prediction coverage 99,6434%. Integrasi PostgreSQL dan API PHP (`recommendations.php`, `metrics.php`) telah terverifikasi end-to-end melalui `check_db.py` dan `smoke_api.py --require-postgres`, sementara website juga tetap mendukung mode CSV sebagai fallback.
