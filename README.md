# FlickSense — Sistem Rekomendasi Film dengan PySpark ALS

**Tugas Besar Mahadata (IF25-40402)** · Teknik Informatika, Institut Teknologi Sumatera  
**Kelompok 5** · Dosen pengampu: **Meida Cahyo Untoro, S.Kom., M.Kom.**

> **Status hasil:** baseline, tuning ALS, Precision@10, benchmark partisi, dan ekspor rekomendasi
> multiuser memiliki artefak CSV di `results/`. Hasil yang tercatat dirangkum di bawah.
> **PostgreSQL belum dinyatakan teruji**; keberadaan kode/API bukan bukti koneksi database berhasil.

## 1. Ringkasan

FlickSense adalah prototipe **sistem rekomendasi film personal** menggunakan
**Collaborative Filtering / Alternating Least Squares (ALS)** dengan Apache Spark MLlib.
Dataset utama adalah **MovieLens 25M** (25.000.095 rating, 62.423 film, 162.541 pengguna).
Pipeline melakukan audit data, mengambil subset rating 4% dan 20%, membagi train/test 80:20,
melatih ALS, dan mengekspor rekomendasi Top 10 ke dashboard berbasis HTML/CSS/JS.

Pada eksperimen **sampel 20%** yang sudah tercatat, metrik **RMSE testing 0,8674**,
**MAE testing 0,6721**, dan **prediction coverage 99,6434%**.
**Coverage bukan akurasi.** Angka ini berasal dari CSV lokal dalam `results/`, bukan bukti bahwa
PostgreSQL sudah berhasil diuji. Nilai Precision@10 dari CSV hasil eksperimen dibahas
terpisah beserta keterbatasan prosedur kandidatnya.

## 2. Anggota dan Peran

| Nama | NIM | Peran | Akun Git |
|---|---|---|---|
| Muharyan Syaifullah | 123140045 | Eksperimen ALS / integrasi tampilan, Pengembang Pemodelan PySpark, Aplikasi Web & Finalisasi  | [MuharyanSyaifullah](https://github.com/MuharyanSyaifullah) |
| Mulya Delani | 123140019 | Inisiator Repositori & Dokumentasi Teknis  | [mulyadelani ](https://github.com/mulyadelani)|
| Eka Putri Azhari Ritonga | 123140028 | Pengelola Struktur Basis Data & Dokumentasi Awal  | [EkaPutriAzhari13](https://github.com/EkaPutriAzhari13) |
| Gian Ivander | 123140040 | Pengembang Integrasi Basis Data & Pipeline Sinkronisasi | [Iyann134](https://github.com/Iyann134) |

**Wajib diisi sebelum pengumpulan.** Setiap anggota harus commit dengan akunnya sendiri,
bekerja melalui *feature branch*, dan melakukan Pull Request yang diperiksa anggota lain.
Jangan mengubah penulis/tanggal commit untuk membuat kontribusi yang tidak terjadi.

## 3. Arsitektur Pipeline

![Arsitektur FlickSense](docs/arsitektur.png)

| Tahap | Teknologi | Berkas utama |
|---|---|---|
| Ingesti | CSV MovieLens / Spark | `scripts/get_data.py`, `src/cek_dataset.py` |
| Pemrosesan & EDA | PySpark DataFrame, matplotlib | `src/eda_lengkap.py` |
| Pelatihan & prediksi | Spark MLlib ALS | `src/train_als.py`, `src/train_als_lanjutan.py` |
| Evaluasi | RegressionEvaluator, CSV | `src/train_als_lanjutan.py`, `results/` |
| Ekspor rekomendasi | PySpark / CSV | `src/export_multiuser.py`, `results/rekomendasi_user1.csv` |
| Penyimpanan opsional | PostgreSQL  | `database/schema.sql`, `database/import_results.py` |
| Visualisasi | HTML, CSS, JS, API PHP opsional | `web/index.html`, `web/api/` |

Website **tidak otomatis melakukan training**. Ia menampilkan file hasil yang sudah dihitung.
Saat PHP dijalankan dan PostgreSQL dikonfigurasi, API mencoba query database lalu
fallback ke CSV jika DB tidak tersedia. Buktikan DB melalui `database/check_db.py`.

## 4. Data

- **Sumber:** GroupLens Research — [MovieLens 25M](https://grouplens.org/datasets/movielens/25m/); akses proyek 2026.
- **Format:** CSV dengan `userId`, `movieId`, `rating` (0,5–5,0), `timestamp`; metadata `movieId`, `title`, `genres`.
- **Ukuran:** 25.000.095 baris rating dan 62.423 film pada audit EDA.
- **Cara memperoleh:** unduh dataset resmi, ekstrak ke `data/ml-25m/`, lihat [`data/README.md`](data/README.md).
- **Hak penggunaan:** baca ketentuan dalam `README.txt` yang menyertai dataset MovieLens resmi. Dataset raw tidak didistribusikan ulang di GitHub.
- **Privasi:** `userId` MovieLens adalah pengenal pseudonim; hindari mengunggah data pengguna asli.
- `data/sample/` hanya **fixture sintetis** untuk uji format; bukan sumber angka training.

## 5. Lingkungan
- **Python:** rekomendasi Python 3.11; cek versi aktual dengan `python --version`.
- **Apache Spark / PySpark:** baca nilai terkunci pada `requirements.txt` dan verifikasi dengan `python -c "import pyspark; print(pyspark.__version__)"`.
- **Java JDK:** cocokkan dengan versi yang didukung Spark yang digunakan.
- **OS, seed, hardware:** harus dicatat menurut lingkungan eksperimen sebenarnya; jangan mengisi versi atau seed hasil dugaan.

*Versi Windows dan Java pada komputer anggota tidak dapat diverifikasi dari arsip.
Tulis keluaran `ver`, `python --version`, `java -version`, `php --version`
dalam laporan setelah uji aktual.*

## 6. Cara Menjalankan Ulang

### Persiapan (CMD Windows)

```bat
git clone https://github.com/MuharyanSyaifullah/tugasbesar-mahadata-kelompok5.git
cd tugasbesar-mahadata-kelompok5
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python scripts\get_data.py
```

Perintah terakhir memverifikasi data. Jika belum ada, unduh MovieLens 25M dari situs resmi
dan letakkan `ratings.csv` serta `movies.csv` di `data/ml-25m/`.

### Jalankan pipeline eksperimen

```bat
scripts\run_pipeline.cmd
```

Untuk Bash / Git Bash:

```bash
bash scripts/get_data.sh
bash scripts/run_pipeline.sh
```

Output yang diharapkan:
`results/evaluasi_als_20persen.csv`, `results/rekomendasi_user1.csv`,
`results/eda/ringkasan_eda.json`, serta grafik PNG EDA. Waktu eksekusi tergantung
CPU/RAM/Java dan ukuran data; **catat waktu aktual** saat menjalankan, jangan menebak.

### Evaluasi ringan & pengujian

```bat
scripts\run_eval.cmd
```

Atau:

```bash
bash scripts/run_eval.sh
```

Hasil uji ini hanya memeriksa struktur CSV dan fungsi dasar **tanpa mengulang training**.
Eksperimen ekstra memerlukan data lengkap dan waktu komputasi:

```bat
set RUN_TUNING=1
set RUN_PRECISION=1
set RUN_BENCHMARK=1
scripts\run_eval.cmd
```

Hasil eksperimen lanjutan yang tersimpan:

| Eksperimen | Hasil tercatat |
|---|---|
| Tuning ALS sampel 4% | Rank 16, `maxIter=10`, `regParam=0.15`; RMSE testing 1,0576 |
| Precision@10 | 0,0 (100 pengguna, K=10, ambang relevansi 4,0) |
| Benchmark agregasi | 2 partisi: 0,899 dtk; 4 partisi: 0,377 dtk; 8 partisi: 0,381 dtk |
| Rekomendasi multiuser | 200 baris rekomendasi |

Tuning memilih konfigurasi berdasarkan validation set, lalu mengevaluasi konfigurasi terpilih
pada test set. Benchmark mengukur waktu agregasi Spark, bukan waktu training ALS.
Kode Precision@10 memakai pemilihan kandidat terbatas; nilai 0,0 harus dijelaskan sebagai
hasil dengan prosedur kandidat tersebut, bukan evaluasi ranking seluruh katalog.

### Jalankan website (mode CSV, paling mudah)

```bat
scripts\run_web.cmd
```

Lalu buka **http://127.0.0.1:8000/web/**. Jangan membuka HTML langsung memakai `file://`.

### Jalankan website dengan PHP API

Jika PHP CLI tersedia:

```bat
scripts\run_web_php.cmd
```

Buka **http://127.0.0.1:8000/**.

Endpoint:
`api/recommendations.php?user_id=1`,
`api/metrics.php`, `api/eda.php`. API memakai PostgreSQL bila koneksi benar,
selain itu fallback ke hasil CSV yang sudah ada.

### PostgreSQL (opsional, perlu database baru yang kompatibel)

1. Buat database kosong bernama `flicksense` melalui pgAdmin atau PostgreSQL CLI.
2. Salin `.env.example` ke `.env` dan isi kredensial lokal; jangan commit.
3. Jalankan dari root proyek:
   ```bat
   python database\import_results.py
   python database\check_db.py
   ```
4. Jalankan website mode PHP untuk menggunakan PostgreSQL.

**Jangan** jalankan `schema.sql` secara membabi buta pada database anggota lain;
`CREATE TABLE IF NOT EXISTS` tidak menyelaraskan skema lama yang berbeda.
Struktur resmi sekarang ada di `database/schema.sql`; `db/schema.sql` adalah salinan kompatibilitas.

### Reproduksibilitas

- `SAMPLE=0.20` dan `SEED=42` untuk `src/train_als_lanjutan.py`.
- `randomSplit([0.8, 0.2], seed=42)`, model ALS rank=10, maxIter=10,
  regParam=0.1, nonnegative=True, coldStartStrategy='drop'.
- Simpan keluaran per eksperimen dan **jangan menimpa CSV asli tanpa backup**.
- Model ALS tidak disimpan dalam hasil eksperimen lama karena kendala Windows/Hadoop;
  untuk inferensi baru diperlukan pelatihan atau penyimpanan model yang sudah diperbaiki.

## 7. Hasil Utama

|## 7. Hasil utama
| Eksperimen | Metrik | Hasil |
|---|---|---:|
| Baseline ALS, sampel 20% | RMSE / MAE uji | 0,8674 / 0,6721 |
| Baseline ALS, sampel 20% | Prediction coverage | 99,6434% |
| Baseline sampel 4% | RMSE / MAE uji | 1,1002 / 0,8570 |
| Tuning sampel 4%, rank 16, iter 10, reg 0,15 | RMSE / MAE uji | 1,0576 / 0,8302 |
| Evaluasi ranking 100 pengguna | Precision@10 | 0,0 |
| Benchmark agregasi, 2 partisi | Waktu | 0,899 detik |
| Benchmark agregasi, 4 partisi | Waktu / speedup dari 2 | 0,377 detik / 2,38× |
| Benchmark agregasi, 8 partisi | Waktu / speedup dari 2 | 0,381 detik / 2,36× |
| Ekspor rekomendasi multiuser | Jumlah keluaran | 200 baris / 20 pengguna |

**Batas interpretasi:** hasil baseline dan tuning menggunakan sampel/pemisahan berbeda sehingga tidak boleh diklaim perbandingan peningkatan langsung. Benchmark adalah **operasi agregasi**, bukan durasi training model ALS; hanya satu pengukuran yang dilaporkan. Precision@10 bernilai nol merupakan keterbatasan, bukan hasil ranking yang baik.

Lihat `results/` dan bukti grafik dalam `results/eda/`.

## 8. Struktur Repositori

```text
.
├── README.md                    # Templat resmi 10 bagian
├── LICENSE                      # Pernyataan hak kode, perlu persetujuan kelompok
├── requirements.txt             # Dependensi inti dengan versi
├── .gitignore                   # Data mentah, model, password tidak terunggah
├── .env.example                 # Contoh konfigurasi tanpa kredensial
├── config/                      # Konfigurasi dan petunjuk
├── data/README.md               # Sumber, izin, kolom, preprocessing
├── data/sample/                 # Fixture kecil sintetis
├── src/                         # EDA, training, tuning, evaluasi, ekspor
├── notebooks/                   # Belum digunakan, dijaga oleh .gitkeep
├── scripts/                     # .cmd Windows, .sh Bash, petunjuk data
├── tests/                       # Unit test offline hasil dan skema
├── results/                     # CSV dan grafik yang sudah diverifikasi
├── docs/                        # Diagram, panduan Git, checklist laporan
├── database/                    # Skema utama PostgreSQL dan importer
├── db/                          # Shim kompatibilitas skema lama
└── web/                         # Website FlickSense dan API PHP
```

## 9. Etika, Keamanan, dan Lisensi

- **Jangan commit** `.env`, password, token, data mentah MovieLens besar, data pribadi,
  atau model besar. Jika rahasia terunggah, cabut dan rotasi kredensial.
- Raw dataset mengikuti izin penggunaan GroupLens; reproduksi dilakukan melalui unduhan resmi.
- Model Collaborative Filtering memiliki *cold-start*, bias popularitas, serta
  keterbatasan evaluasi pada split acak.
- **Penggunaan AI:** alat bantu AI digunakan untuk mendukung penulisan, perapian
  kode, dokumentasi, dan desain frontend. Setiap anggota wajib memeriksa,
  menguji, dan dapat menjelaskan kode yang dikontribusikannya.
- **Lisensi kode:** berkas `LICENSE` menyatakan hak cipta dilindungi sementara.
  Kelompok perlu menyetujui lisensi akhir sesuai ketentuan dosen sebelum pengumpulan.

## 10. Pustaka dan Ucapan Terima Kasih

- Harper, F. M., & Konstan, J. A. (2015). *The MovieLens Datasets: History and Context.*
  ACM Transactions on Interactive Intelligent Systems, 5(4), Article 19.
  https://doi.org/10.1145/2827872
- [GroupLens Research: MovieLens Datasets](https://grouplens.org/datasets/movielens/)
- [Apache Spark MLlib — Collaborative Filtering](https://spark.apache.org/docs/3.5.0/ml-collaborative-filtering.html)
- Apache Spark, Python, Matplotlib, PostgreSQL, PHP, dan komunitas open-source sesuai lisensinya.

**Git workflow dan persyaratan milestone:** lihat [`docs/GIT_WORKFLOW.md`](docs/GIT_WORKFLOW.md)
dan [`docs/CHECKLIST_PENGUMPULAN.md`](docs/CHECKLIST_PENGUMPULAN.md).

---

## Alur finalisasi mandiri M4 (versi paket gabungan)

Paket ini menyatukan **frontend, backend/API, PostgreSQL, ALS, evaluasi, benchmark,
script, dan test**. Semua coding lanjutan boleh dikerjakan oleh satu anggota yang
benar-benar mengerjakannya; sejarah kontribusi dan persetujuan reviewer tetap asli.

- **Cek cepat tanpa Spark/DB:** `python scripts/finalisasi_m4.py`.
- **Eksperimen M4 penuh:** `scripts/finalisasi_m4.cmd` (MovieLens 25M + JDK + PySpark).
- **PostgreSQL opsional dengan Docker:** `docker compose --env-file .env -f database/compose.yml up -d`.
- **Uji database nyata:** `python database/check_db.py`, lalu `python scripts/smoke_api.py --require-postgres`.
- **Hasil dan klaim:** baca `docs/RINGKASAN_HASIL_OTOMATIS.md` dan periksa setiap CSV.
- **Instruksi CMD dan Git lengkap:** [`docs/FINALISASI_SENDIRI.md`](docs/FINALISASI_SENDIRI.md).

**Pembaruan metodologi:** `src/tuning_als.py` sekarang memilih konfigurasi dari
validation set (70% train / 15% validation / 15% test), lalu menguji model terbaik
sekali pada test set. Hasil tuning tersebut tidak dapat dibandingkan langsung dengan
baseline lama 80:20. `scripts/finalisasi_m4.cmd` mengekspor rekomendasi multiuser
menggunakan *model ALS 20% yang sama* dengan metrik baseline dari proses ulang tersebut.

**Kejujuran status:** hasil eksperimen yang tercatat dalam `results/` diringkas pada tabel
di atas; angka tersebut adalah hasil artefak CSV dan tidak membuktikan eksperimen dapat
direproduksi pada komputer lain. PostgreSQL belum dinyatakan teruji. Kepatuhan Git dan
pengujian ulang pada perangkat anggota tetap perlu dibuktikan secara terpisah.
