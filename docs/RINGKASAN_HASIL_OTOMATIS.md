# Ringkasan hasil FlickSense — dihasilkan dari file proyek

Dibuat (UTC): 2026-12-09 15:24 UTC

> Catatan integritas: keberadaan CSV tidak membuktikan skrip sudah dijalankan ulang di komputer ini.
> Hasil baru hanya boleh diklaim setelah diperiksa log prosesnya.

## Baseline ALS 20% (hasil CSV yang tersedia)

- Training: **4,003,291** rating.
- Testing: **1,001,205** rating.
- Prediksi valid: **997,635**.
- Coverage: **99,6434%** (bukan akurasi).
- RMSE testing: **0,8674**.
- MAE testing: **0,6721**.

## EDA (dari JSON yang tersedia)

- Rating: 25000095
- Film: 62423
- Pengguna: 162541

## Eksperimen tambahan

### Tuning ALS

**3 baris hasil tersedia** pada `results/tuning_als.csv`.

| sample_fraction | rank | maxIter | regParam | train_count | validation_count | test_count | validation_valid_count | validation_coverage_pct | validation_rmse | validation_mae | train_seconds | selected_by_validation | test_valid_count | test_coverage_pct | test_rmse | test_mae |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.04 | 8 | 8 | 0.1 | 700139 | 149740 | 150404 | 140833 | 94.0517 | 1.1381 | 0.8859 | 6.61 | 0 |  |  |  |  |
| 0.04 | 10 | 10 | 0.1 | 700139 | 149740 | 150404 | 140833 | 94.0517 | 1.1277 | 0.8789 | 5.49 | 0 |  |  |  |  |
| 0.04 | 16 | 10 | 0.15 | 700139 | 149740 | 150404 | 140833 | 94.0517 | 1.0587 | 0.8307 | 6.41 | 1 | 141300 | 93.947 | 1.0576 | 0.8302 |

### Precision@10

**1 baris hasil tersedia** pada `results/precision_at_10.csv`.

| sample_fraction | users_evaluated | K | relevance_threshold | hits | recommendations_returned | precision_at_10 |
| --- | --- | --- | --- | --- | --- | --- |
| 0.04 | 100 | 10 | 4.0 | 0 | 1000 | 0.0 |

### Benchmark partisi Spark

**3 baris hasil tersedia** pada `results/benchmark_partisi.csv`.

| partisi | total_rating_sample | waktu_aggregate_detik |
| --- | --- | --- |
| 2 | 1000283 | 0.899 |
| 4 | 1000283 | 0.377 |
| 8 | 1000283 | 0.381 |

### Rekomendasi multiuser

**200 baris hasil tersedia** pada `results/rekomendasi_multiuser.csv`.

| userId | movieId | title | genres | prediksi_rating | model_version |
| --- | --- | --- | --- | --- | --- |
| 1 | 116586 | David Spade: Take the Hit (1998) | Comedy | 6.7809 | als-sample20-v1 |
| 1 | 99640 | Comedy Central Roast of Bob Saget (2008) | Comedy | 5.5938 | als-sample20-v1 |
| 1 | 170653 | Wild Field (2008) | Drama | 5.5416 | als-sample20-v1 |
| 1 | 117531 | Watermark (2014) | Documentary | 5.4893 | als-sample20-v1 |
| 1 | 7423 | Hitman Hart: Wrestling with Shadows (1998) | Documentary | 5.4761 | als-sample20-v1 |
| 1 | 86151 | Koko, a Talking Gorilla (1978) | Documentary | 5.4423 | als-sample20-v1 |
| 1 | 191129 | Alleluia! The Devil's Carnival (2016) | Horror | 5.3084 | als-sample20-v1 |
| 1 | 194160 | The Carrier (1988) | Drama|Horror|Thriller | 5.3015 | als-sample20-v1 |
(Menampilkan 8 dari 200 baris.)

## Hal yang masih memerlukan pemeriksaan manual

- Kesesuaian angka CSV dengan log training pada komputer anggota.
- Integrasi PostgreSQL: jalankan `python database/check_db.py` dan `python scripts/smoke_api.py --require-postgres`.
- Kontribusi Git, reviewer PR, izin dosen, tag milestone dan dokumen final tidak dapat disimpulkan dari ZIP.
- Verifikasi bahwa experiment tuning memakai split validasi terpisah; lihat kode `src/tuning_als.py`.
