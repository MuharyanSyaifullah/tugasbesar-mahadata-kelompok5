# Git & kolaborasi — sesuai standar Mahadata IF25-40402

Dokumen standar dosen mensyaratkan:

- Satu repositori **privat**, akun dosen sebagai kolaborator, semua anggota menggunakan akun Git sendiri.
- Nama repo berpola `mahadata-if25-40402-kel05-flicksense` (ubah bila disepakati).
- `main` harus dapat dijalankan; perubahan dibuat pada **feature branch**, bukan commit langsung ke main.
- **Pull Request** direview minimal **1 anggota lain** sebelum merge.
- Commit kecil, bermakna, dan nama commit konsisten: `fitur: ...`, `perbaikan: ...`,
  `uji: ...`, `dokumen: ...`, atau `refaktor: ...`.
- Tidak ada force push ke `main` dan tidak membuat ulang riwayat demi penilaian.

## Contoh pekerjaan nyata

```bash
git status
git switch main
git pull --ff-only origin main
git switch -c fitur/perbaikan-database
# edit file nyata / jalankan tes
git add database/ db/
git commit -m "perbaikan: samakan skema PostgreSQL"
git push -u origin fitur/perbaikan-database
```

Buka GitHub → Pull Requests → New Pull Request → base: `main`, compare: branch fitur.
Mintalah **anggota lain** membaca diff dan menyetujui; setelah review dan tes, merge PR.

Jangan membuat branch kosong hanya untuk memberi kesan pernah bekerja kolaboratif.
Riwayat Git menyimpan penulis dan waktu sebenarnya. Jika pekerjaan lama sudah
ditulis bersama di `main`, jelaskan secara transparan dan gunakan workflow ini
untuk perbaikan nyata ke depan.

## Tag rilis wajib

| Milestone | Tag yang diminta | Isi |
|---|---|---|
| M1 | `v0.1-m1` | Arsitektur & rancangan |
| M2 | `v0.2-m2` | Pipeline awal & sampel |
| M3 | `v0.3-m3` | Demo end-to-end, evaluasi, slide |
| M4 | `v1.0-final` | Laporan akhir & eksperimen paralel |

Tag **hanya** boleh menunjuk commit yang memang menjadi versi milestone itu.
Jangan menaruh semua tag pada commit baru untuk menyamarkan pekerjaan lama.

Untuk tag final **setelah** semua syarat final dipenuhi:

```bash
git switch main
git pull --ff-only origin main
git tag -a v1.0-final -m "Rilis final M4 Mahadata Kelompok 5"
git push origin v1.0-final
```

Periksa dulu apakah `v1.0-final` sudah ada; jangan menimpa tag yang dipakai dosen.
Jika M1/M2/M3 sudah terlewat, lihat riwayat asli dan konfirmasikan ketentuan keterlambatan ke dosen.

## Hal yang harus diverifikasi di GitHub, bukan dari ZIP

1. GitHub → Settings → General → repository private.
2. Settings → Collaborators: anggota masing-masing dan akun dosen (akun dosen belum diberikan).
3. GitHub → Insights/Contributors dan commit history: kontribusi nyata setiap orang.
4. Tab Pull Requests: bukti PR, review, dan merge.
5. Releases/Tags: setiap tag milestone sesuai commit aktual.
6. Link repo adalah berkas pengumpulan, bukan ZIP semata.

## Jaga pekerjaan anggota lain

Sebelum melakukan `git pull`, `git rebase`, atau merge, cek `git status`.
Jangan overwrite file rekan tanpa review. Untuk database, bandingkan skema
dan lakukan migration yang disepakati bersama; jangan mereset DB mereka.
