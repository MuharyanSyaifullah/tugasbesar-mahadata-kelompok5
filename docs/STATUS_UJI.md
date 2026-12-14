# Status pengujian dan batas klaim

**Terverifikasi dari artefak CSV dan kode yang disediakan:**
- `results/evaluasi_als_20persen.csv`: 4.003.291 training, 1.001.205 testing,
  997.635 prediksi testing valid, coverage 99,6434%, RMSE uji 0,8674, MAE uji 0,6721.
- `results/hasil_baseline.csv`: baseline 4% vs 20%.
- `results/rekomendasi_user1.csv`: 10 film User 1; skor ALS mentah dapat > 5.
- `results/tuning_als.csv`: sampel 4%, konfigurasi terpilih rank 16, `maxIter=10`,
  `regParam=0.15`, RMSE validation 1,0587 dan RMSE testing 1,0576.
- `results/precision_at_10.csv`: Precision@10 0,0 (100 pengguna, K=10, ambang relevansi 4,0).
- `results/benchmark_partisi.csv`: waktu agregasi 2/4/8 partisi masing-masing
  0,899/0,377/0,381 detik; angka ini bukan waktu training ALS.
- `results/rekomendasi_multiuser.csv`: 200 baris rekomendasi (tidak termasuk header).
- `results/eda/`: 3 PNG/CSV EDA serta ringkasan JSON.
- Website bisa berjalan pada mode CSV ketika berkas tersedia di root project.

**Wajib dieksekusi pada komputer anggota sebelum mengklaim selesai:**
- Training ulang PySpark, EDA ulang,
  keamanan konfigurasi, dan commit/PR/tag di GitHub.
  *(Catatan: koneksi PostgreSQL lokal dan uji API PHP `smoke_api.py --require-postgres` sudah lulus pada lingkungan uji.)*
- `src/precision_at_10.py` memakai 100 kandidat per pengguna dan kemudian
  menghapus item training; hasil perlu dilaporkan sebagai prosedur kandidat
  terbatas tersebut, bukan ranking seluruh katalog. Nilai 0,0 pada CSV tidak
  membuktikan kualitas ranking untuk seluruh katalog.
- Proyek ini tidak menyediakan artefak model Spark yang tersimpan. Re-training
  diperlukan untuk prediksi baru kecuali proses penyimpanan berhasil diperbaiki.

**Jenis data visual website:**
- CSS poster ilustratif, bukan artwork film asli atau bukti model.
- Data judul dan skor dari CSV ALS asli; tidak ada data film palsu pada web.
- Semua analitik berasal dari CSV hasil eksperimen asli.

## Paket gabungan M4

- Artefak CSV eksperimen lanjutan tersedia untuk tuning, Precision@10, benchmark,
  dan rekomendasi multiuser; angka-angkanya dicantumkan di bagian verifikasi di atas.
- Tuning menggunakan validation set, bukan memilih dari RMSE test.
- Integrasi PostgreSQL dan API PHP **sudah terverifikasi** pada lingkungan uji lokal:
  `python database/check_db.py` (20 pengguna, 73 film, 200 rekomendasi, 1 metrik) dan
  `python scripts/smoke_api.py --require-postgres` (`recommendations.php` & `metrics.php` bersumber `postgresql`) lulus.
- Artefak hasil ini **bukan** bukti eksperimen telah direproduksi ulang di komputer lain.
