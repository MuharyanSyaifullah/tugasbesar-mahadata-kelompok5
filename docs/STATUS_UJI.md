# Status pengujian dan batas klaim

**Terverifikasi dari artefak CSV dan kode yang disediakan:**
- `results/evaluasi_als_20persen.csv`: 4.003.291 training, 1.001.205 testing,
  997.635 prediksi testing valid, coverage 99,6434%, RMSE uji 0,8674, MAE uji 0,6721.
- `results/hasil_baseline.csv`: baseline 4% vs 20%.
- `results/rekomendasi_user1.csv`: 10 film User 1; skor ALS mentah dapat > 5.
- `results/eda/`: 3 PNG/CSV EDA serta ringkasan JSON.
- Website bisa berjalan pada mode CSV ketika berkas tersedia di root project.

**Wajib dieksekusi pada komputer anggota sebelum mengklaim selesai:**
- Training ulang PySpark, EDA ulang, uji API PHP end-to-end, PostgreSQL nyata,
  rekomendasi multiuser, Precision@10, tuning ALS, benchmark partisi,
  keamanan konfigurasi, dan commit/PR/tag di GitHub.
- `src/precision_at_10.py` memakai 100 kandidat per pengguna dan kemudian
  menghapus item training; hasil perlu dilaporkan sebagai prosedur kandidat
  terbatas tersebut, bukan ranking seluruh katalog.
- Proyek ini tidak menyediakan artefak model Spark yang tersimpan. Re-training
  diperlukan untuk prediksi baru kecuali proses penyimpanan berhasil diperbaiki.

**Jenis data visual website:**
- CSS poster ilustratif, bukan artwork film asli atau bukti model.
- Data judul dan skor dari CSV ALS asli; tidak ada data film palsu pada web.
- Semua analitik berasal dari CSV hasil eksperimen asli.

## Paket gabungan M4

- Tes offline terbaru mencakup 13 unittest, verifikasi struktur, pemeriksaan sintaks,
  serta smoke API PHP lokal jika tersedia.
- Tuning menggunakan validation set, bukan memilih dari RMSE test.
- Ekspor multiuser dilakukan dari model ALS 20% yang sama jika menjalankan skrip finalisasi penuh.
- Integrasi PostgreSQL dapat diuji melalui `database/compose.yml`, import Python,
  pemeriksaan skema, dan smoke API wajib `source=postgresql`.
- Catatan pengujian lokal paket ini **bukan** bukti pengujian ulang Spark, Docker,
  koneksi PostgreSQL, dan fitur web pada laptop pemilik proyek.
