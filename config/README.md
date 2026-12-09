# Konfigurasi lokal
Salin `.env.example` di root menjadi `.env` lalu isi koneksi PostgreSQL
di komputer sendiri. `.env` dikecualikan dari Git.

Jangan commit kata sandi, token atau data pribadi. Sebelum push, cek `git status`.
Aplikasi menggunakan jalur relatif terhadap root proyek, bukan path pengguna.
