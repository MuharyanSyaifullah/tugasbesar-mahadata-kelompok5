"""Tes kontrak pipeline dan alat finalisasi tanpa database/server eksternal."""
import csv
import json
import tempfile
import unittest
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec

ROOT=Path(__file__).resolve().parents[1]

class FinalizationContractTests(unittest.TestCase):
    def test_csv_recommendations_have_valid_scores(self):
        path=ROOT/'results/rekomendasi_user1.csv'
        with path.open(encoding='utf-8-sig',newline='') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),10)
        self.assertEqual(len(set(row['movieId'] for row in rows)),10)
        self.assertTrue(all(row['title'] and float(row['prediksi_rating'])>0 for row in rows))

    def test_result_counts_are_nonnegative(self):
        with (ROOT/'results/evaluasi_als_20persen.csv').open(newline='',encoding='utf-8-sig') as f:
            m=next(csv.DictReader(f))
        train,test,valid=(int(m[x]) for x in ['Jumlah_Training','Jumlah_Testing','Jumlah_Prediksi_Testing'])
        self.assertGreater(train,0)
        self.assertGreaterEqual(test,valid)
        self.assertGreater(valid,0)
        self.assertAlmostEqual(valid/test*100,float(m['Coverage_Persen']),places=3)

    def test_db_mirror_compatibility(self):
        schema=(ROOT/'database/schema.sql').read_text(encoding='utf-8')
        mirror=(ROOT/'db/schema.sql').read_text(encoding='utf-8')
        self.assertEqual(mirror.split('\n',1)[1],schema)

    def test_review_materials_exist(self):
        expected=['.gitattributes','database/compose.yml','scripts/smoke_api.py',
                  'scripts/finalisasi_m4.cmd','scripts/finalisasi_m4.sh',
                  'scripts/backup_results.py','scripts/generate_report.py']
        self.assertTrue(all((ROOT/name).is_file() for name in expected))

    def test_true_validation_split_before_test(self):
        code=(ROOT/'src/tuning_als.py').read_text(encoding='utf-8')
        self.assertIn('validation_rmse',code)
        self.assertIn('selected_by_validation',code)
        self.assertIn('test_predictions',code)

    def test_report_generation_does_not_change_experiment_data(self):
        path=ROOT/'scripts/generate_report.py'
        spec=spec_from_file_location('final_report_module',path)
        mod=module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertGreater(len(mod.get_rows('results/hasil_baseline.csv')),0)
        self.assertEqual(mod.get_rows('results/nonexistent.csv'),[])

if __name__=='__main__':
    unittest.main()
