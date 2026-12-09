# Cara memasang FlickSense versi final gabungan di folder Tubes (Windows CMD / VS Code)

Paket ZIP dibuat **tanpa folder pembungkus**. Ekstrak isi ZIP langsung ke folder
`D:\Kuliah\Semester-7\Mahadata\Tubes` sehingga `README.md`, `src`, `web` sejajar.

## 1. Backup dahulu (WAJIB!)

Tutup server lokal, buka terminal CMD di VS Code:

```cmd
cd /d D:\Kuliah\Semester-7\Mahadata\Tubes
git status
```

Jika ada perubahan belum disimpan, simpan/commit sesuai branch pemiliknya.
Lalu backup frontend dan README lama:

```cmd
mkdir pengumpulan\backup_flicksense_lama
copy /Y README.md pengumpulan\backup_flicksense_lama\
xcopy web pengumpulan\backup_flicksense_lama\web\ /E /I /Y
```

Cara aman lainnya: copy seluruh folder `Tubes` menjadi `Tubes-backup` di Windows Explorer.
Jika ada pekerjaan teman yang belum di-push, jangan overwrite sembarangan.

## 2. Download dan ekstrak ZIP

Download ZIP dari ChatGPT, lalu **salin file ZIP ke root folder `Tubes`**
melalui File Explorer (jangan langsung mengandalkan lokasi Downloads Windows).
Di CMD VS Code:

```cmd
cd /d D:\Kuliah\Semester-7\Mahadata\Tubes
tar -xf FlickSense_Mahadata_FULL_M4.zip -C .
```

Ekstrak/izinkan replace untuk berkas proyek lama **hanya setelah backup dan
koordinasi dengan teman yang sedang mengedit file tersebut**.
Folder `data/ml-25m` lokal berukuran besar tidak disentuh paket ZIP.

## 3. Verifikasi struktur

```cmd
python tools\verifikasi_proyek.py
python -m unittest discover -s tests -v
python -m compileall -q src tools scripts database tests
```

## 4. Jalankan website terbaru

```cmd
scripts\run_web.cmd
```

Buka http://127.0.0.1:8000/web/ dan refresh keras `Ctrl + F5` untuk menghindari
cache CSS/JS lama.

Mode API PHP:

```cmd
scripts\run_web_php.cmd
```

Buka http://127.0.0.1:8000/.

## 5. Cek Git dengan aman

```cmd
git status
git branch -a
git remote -v
```

Perubahan perlu di-commit pada **branch fitur yang sebenarnya** dan digabung via Pull
Request review minimal satu anggota lain (aturan dosen). JANGAN force-push `main`.
ZIP ini bukan riwayat Git dan tidak otomatis menciptakan PR/commit tiap anggota.

## 6. Finalisasi M4 yang dikerjakan sendiri

Baca `docs/FINALISASI_SENDIRI.md`. Jalankan cek cepat dengan
`python scripts\finalisasi_m4.py`, dan semua eksperimen memakai
`scripts\finalisasi_m4.cmd`. Untuk database opsional, gunakan
`database/compose.yml` dan `python scripts\finalisasi_m4.py --postgres`.

## 7. Masih perlu dilakukan sebelum submit

- Isi semua identitas anggota/NIM/akun Git di README.
- Konfirmasi pilihan LICENSE dengan anggota kelompok dan dosen.
- Tambahkan slide presentasi dan laporan akhir yang sebenarnya ke `docs/`.
- Periksa nama repository, visibilitas private, dan dosen sebagai kolaborator.
- Jalankan benchmark paralel dan simpan hasil nyata untuk M4.
- Uji PostgreSQL secara nyata bila diklaim aktif.
- Buat tag rilis sesuai commit milestone, tanpa mengarang riwayat.
