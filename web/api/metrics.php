<?php
declare(strict_types=1);
require __DIR__ . '/_common.php';
$root = dirname(__DIR__, 2);
$baseline = csv_rows($root . '/results/hasil_baseline.csv');
$db = db_connection();
if ($db) {
    try {
        $stmt = $db->prepare('SELECT sample_percent AS "Sampel_Persen",
            train_count AS "Jumlah_Training", test_count AS "Jumlah_Testing",
            valid_count AS "Jumlah_Prediksi_Testing", coverage_percent AS "Coverage_Persen",
            train_rmse AS "Training_RMSE", train_mae AS "Training_MAE",
            test_rmse AS "Testing_RMSE", test_mae AS "Testing_MAE"
            FROM model_metrics WHERE model_version=:version LIMIT 1');
        $stmt->execute(['version'=>'als-sample20-v1']);
        $row = $stmt->fetch();
        if ($row) respond(['source'=>'postgresql','baseline'=>$baseline,'evaluation'=>[$row]]);
    } catch (Throwable $e) { error_log('FlickSense metrics query failed: '.$e->getMessage()); }
}
respond(['source'=>'csv','baseline'=>$baseline,
         'evaluation'=>csv_rows($root . '/results/evaluasi_als_20persen.csv')]);
