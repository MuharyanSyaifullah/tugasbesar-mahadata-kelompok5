"""Offline tests: small fixtures, known results, and source artifact contracts.

These tests do not retrain ALS or require a running PostgreSQL server.
"""
import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    with (ROOT / path).open(newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


class ProjectArtifactTests(unittest.TestCase):
    def test_sample_has_correct_schema(self):
        sample = rows("data/sample/ratings.csv")
        self.assertGreater(len(sample), 3)
        self.assertEqual(set(sample[0]), {"userId", "movieId", "rating", "timestamp"})
        for row in sample:
            self.assertGreaterEqual(float(row["rating"]), 0.5)
            self.assertLessEqual(float(row["rating"]), 5.0)

    def test_known_evaluation_coverage_is_consistent(self):
        metrics = rows("results/evaluasi_als_20persen.csv")
        self.assertEqual(len(metrics), 1)
        row = metrics[0]
        total = int(row["Jumlah_Testing"])
        valid = int(row["Jumlah_Prediksi_Testing"])
        self.assertGreater(total, 0)
        self.assertLessEqual(valid, total)
        self.assertAlmostEqual(valid / total * 100, float(row["Coverage_Persen"]), delta=0.002)
        self.assertGreater(float(row["Testing_RMSE"]), 0)
        self.assertGreater(float(row["Testing_MAE"]), 0)

    def test_baseline_has_both_sample_sizes(self):
        baseline = rows("results/hasil_baseline.csv")
        self.assertEqual({int(x["Sampel_Persen"]) for x in baseline}, {4, 20})

    def test_user1_recommendations_are_numeric(self):
        recommendations = rows("results/rekomendasi_user1.csv")
        self.assertEqual(len(recommendations), 10)
        self.assertTrue(all(int(x["userId"]) == 1 for x in recommendations))
        self.assertTrue(all(x["title"] for x in recommendations))
        self.assertTrue(all(float(x["prediksi_rating"]) > 0 for x in recommendations))

    def test_eda_summary_matches_known_results(self):
        payload = json.loads((ROOT / "results/eda/ringkasan_eda.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["jumlah_rating"], 25000095)
        self.assertEqual(payload["jumlah_film"], 62423)
        self.assertEqual(payload["jumlah_pengguna_unik"], 162541)

    def test_database_schema_mirror(self):
        canonical = (ROOT / "database/schema.sql").read_text(encoding="utf-8")
        mirror = (ROOT / "db/schema.sql").read_text(encoding="utf-8")
        self.assertEqual(mirror.split("\n", 1)[1], canonical)
        for name in ("users", "movies", "recommendations", "model_metrics"):
            self.assertIn("CREATE TABLE IF NOT EXISTS " + name, canonical)

    def test_readme_sections_exist(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for name in ("Ringkasan", "Anggota dan Peran", "Arsitektur Pipeline",
                     "Lingkungan dan Versi", "Cara Menjalankan Ulang", "Hasil Utama",
                     "Struktur Repositori", "Etika, Keamanan, dan Lisensi",
                     "Pustaka dan Ucapan Terima Kasih"):
            self.assertIn(name, readme)


if __name__ == "__main__":
    unittest.main()
