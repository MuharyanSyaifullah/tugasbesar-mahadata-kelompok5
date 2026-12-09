# Finalisasi M4 FlickSense — Dikerjakan Sendiri (Windows CMD)

Dokumen ini menyatukan pekerjaan teknis yang sebelumnya dibagi ke beberapa anggota.
**Penanggung jawab perubahan baru adalah akun yang benar-benar mengerjakannya.**
Tidak ada perintah yang membuat riwayat kontribusi palsu.

## A. Instal kode final dengan aman

1. Berhenti dari server web dan agent VS Code. Backup seluruh folder `Tubes` melalui Explorer.
2. Pindahkan `FlickSense_Mahadata_FULL_M4.zip` ke folder `Tubes`.
3. Di terminal CMD root `Tubes`, jalankan:

```cmd
cd /d D:\Kuliah\Semester-7\Mahadata\Tubes
git status
tar -xf FlickSense_Mahadata_FULL_M4.zip -C .
```

ZIP **tidak** mengandung folder pembungkus; isi ZIP langsung berdampingan dengan `README.md`, `src/`, `web/`.
Tidak menyentuh `data/ml-25m/` milik laptop dan tidak mengandung `.git` atau `.env`.
Jika dokumen lokal berubah sejak ZIP terakhir diunggah, tinjau `git diff` sebelum melakukan commit.

## B. Verifikasi ringan — tidak melatih ulang model

```cmd
python scripts\finalisasi_m4.py
```

Perintah ini memeriksa folder/CSV, kondisi Git, 13 unit test, sintaks Python/JS/PHP jika tersedia,
API PHP lokal jika PHP tersedia, lalu menghasilkan `docs/RINGKASAN_HASIL_OTOMATIS.md`.
Jika ada tool yang tidak terpasang, akan muncul catatan. Jangan menganggap catatan itu sebagai uji yang sudah lulus.

## C. Jalankan semua eksperimen analitik (butuh MovieLens 25M dan Spark)

Sebelum ini pastikan `data/ml-25m/ratings.csv`, `data/ml-25m/movies.csv`, Java JDK,
Python 3.11, PySpark, dan ruang disk cukup. Jalankan:

```cmd
python -m pip install -r requirements.txt
scripts\finalisasi_m4.cmd
```

Yang dikerjakan secara berurutan:
- backup semua `results/` lama ke `pengumpulan/backup_results/<timestamp>` (diabaikan Git);
- EDA lengkap seluruh MovieLens;
- training ALS subset 20% + RMSE/MAE/coverage + Top 10 User 1;
- rekomendasi 20 pengguna dari **model 20% yang sama**;
- tuning dengan train-validation-test terpisah;
- Precision@10 kandidat terbatas, 100 pengguna;
- benchmark agregasi Spark pada 2, 4, 8 partisi;
- laporan ringkas aktual pada `docs/RINGKASAN_HASIL_OTOMATIS.md`.

**Wajib:** amati output sampai selesai; satu perintah gagal menghentikan rangkaian.
Jangan memasukkan hasil baru dalam PPT/laporan sebelum setiap CSV berhasil dibuat dan dicek.
Tuning bukan pembanding langsung RMSE baseline karena split yang digunakan berbeda.
Benchmark yang tersedia mengukur agregasi Spark, **bukan waktu pelatihan ALS**.

## D. PostgreSQL — kini dapat kamu jalankan sendiri

### Opsi 1: PostgreSQL lokal sudah terpasang

Buat database kosong `flicksense` melalui pgAdmin/psql. Salin `.env.example` menjadi `.env`
dan isi `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`.
Simpan kredensial hanya di laptop; jangan commit `.env`.

### Opsi 2: Docker Desktop tersedia

Salin `.env.example` → `.env` lalu isi password sendiri. Dari root proyek:

```cmd
docker compose --env-file .env -f database\compose.yml up -d
```

Jika port 5432 terpakai oleh PostgreSQL lain, atur `DB_PORT` dan sesuaikan.
Skema hanya dibuat di database baru atau skema yang telah dibandingkan; jangan menimpa database lama milik anggota lain.

### Impor dan uji

```cmd
python database\import_results.py
python database\check_db.py
php -m
python scripts\smoke_api.py --require-postgres
```

Perintah terakhir wajib menunjukkan sumber `postgresql`, bukan `csv`.
PHP harus memuat ekstensi `pdo_pgsql` agar API benar-benar memakai PostgreSQL.

Jika eksperimen analytics sudah selesai dan database aktif, kamu juga dapat menjalankan:

```cmd
python scripts\finalisasi_m4.py --postgres
```

## E. Uji tampilan website

Mode CSV:

```cmd
scripts\run_web.cmd
```

Buka `http://127.0.0.1:8000/web/`. Jika PHP+PostgreSQL sudah lulus:

```cmd
scripts\run_web_php.cmd
```

Buka `http://127.0.0.1:8000/`. Hentikan salah satu server sebelum memulai server lain.
Periksa filter genre, pencarian, sorting, rekomendasi User 1/multiuser, mobile, EDA, dan error console.

## F. Git dan pengumpulan

Sebelum commit, lihat:

```cmd
git status
git diff --check
git diff --stat
python scripts\check_git.py
```

Branch lama dari percakapan: `chore/standar-pengumpulan`; mungkin masih aktif dan berisi
perubahan belum di-commit. **Jangan** pakai `git reset --hard` / `git push --force`.
Buat branch baru dari kondisi saat ini hanya setelah memeriksa commit dan PR sebelumnya,
misalnya `git switch -c feature/finalisasi-m4` (jika belum ada).

Commit pekerjaan sendiri secara wajar menurut file yang diubah. Jangan mengubah penulis commit
atau mengatasnamakan teman. Minta minimal satu anggota lain review PR bila memang disyaratkan dosen.

Tag final setelah perubahan masuk `main`, pengujian dan dokumen resmi lengkap:

```cmd
git switch main
git pull --ff-only origin main
git tag -l
git tag -a v1.0-final -m "Rilis final M4 FlickSense Kelompok 5"
git push origin v1.0-final
```

**Jangan tag bila tag sudah ada, PR belum merge, atau syarat dosen belum terpenuhi.**
Tag M1/M2/M3 harus ditempatkan pada commit historis yang benar, bukan disamakan dengan final.

## G. Yang tidak bisa dipalsukan oleh ZIP

- Persetujuan reviewer PR dari akun rekan;
- undangan dosen sebagai kolaborator dan konfigurasi privat repo (ikut instruksi terbaru dosen);
- NIM/identitas anggota lain yang belum tersedia;
- pengujian PostgreSQL nyata dan benchmark di komputer anggota sebelum dijalankan;
- slide M3 dan laporan akhir M4 yang memang harus dibuat dan diunggah kelompok.

Jika tidak ada hasil uji, tulis **belum diuji**. 99,6434% adalah prediction coverage, bukan akurasi.
