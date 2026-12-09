# Prompt lanjutan untuk VS Code Copilot — Finalisasi M4

Salin teks berikut ke Copilot Chat **Ask mode** apabila Agent sering macet pada konfirmasi:

> Kamu sedang membantu saya sendiri menyelesaikan seluruh bagian teknis FlickSense
> Mahadata IF25-40402 Kelompok 5. Project root:
> `D:\Kuliah\Semester-7\Mahadata\Tubes`.
>
> Baca terlebih dahulu `README.md`, `docs/FINALISASI_SENDIRI.md`,
> `docs/STATUS_UJI.md`, `docs/RINGKASAN_HASIL_OTOMATIS.md`, dan
> `docs/CHECKLIST_PENGUMPULAN.md`. Jangan buat project baru.
>
> 1. Periksa `git status`, branch aktif, dan file yang masih uncommitted.
> 2. Bantu saya menjalankan `python scripts/finalisasi_m4.py` dan memperbaiki error nyata.
> 3. Jalankan `scripts/finalisasi_m4.cmd` memakai MovieLens 25M di `data/ml-25m/`
>    **hanya setelah saya setuju**, karena perintah itu melakukan training/benchmark
>    dan menulis ulang CSV (skrip membuat backup dahulu).
> 4. Lanjutkan dengan PostgreSQL lokal atau Docker, isi `.env` sendiri (jangan cetak password),
>    lalu buktikan `python database/check_db.py` dan
>    `python scripts/smoke_api.py --require-postgres` lulus.
> 5. Periksa responsivitas web di 320, 768, dan 1440 px menggunakan browser **hanya jika izin
>    benar-benar tersedia**; jika izin browser macet, berikan langkah manual dan jangan ulangi tool call.
> 6. Periksa hasil tuning/Precision@10/benchmark yang nyata dan perbarui laporan hanya
>    dengan angka hasil CSV, jangan mengarang angka.
> 7. Periksa `git diff`, buat commit bertahap dan PR nyata, tanpa memalsukan kontribusi teman.
> 8. Jangan `git reset --hard`, `git push --force`, atau merge/tag tanpa persetujuan saya.
>
> Berikan satu langkah CMD yang bisa saya salin setiap kali. Laporkan hasil dan kegagalan
> dengan jujur. Tidak perlu menunggu kontribusi coding teman: seluruh coding baru saya lakukan sendiri.

## Perintah manual jika Agent bermasalah

```cmd
cd /d D:\Kuliah\Semester-7\Mahadata\Tubes
python scripts\finalisasi_m4.py
```
