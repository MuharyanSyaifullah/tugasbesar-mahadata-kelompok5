<?php
declare(strict_types=1);
require __DIR__ . '/_common.php';
$userId = filter_input(INPUT_GET, 'user_id', FILTER_VALIDATE_INT);
if (!$userId || $userId < 1) {
    http_response_code(400); respond(['source'=>'error','items'=>[], 'message'=>'user_id harus bilangan positif']);
}
$db = db_connection();
if ($db) {
    try {
        // Pilih satu versi model saja per pengguna agar skor model berbeda tidak tercampur.
        $versionQuery = $db->prepare("SELECT model_version FROM recommendations
            WHERE user_id = :id
            ORDER BY CASE WHEN model_version LIKE '%multi%' THEN 0 ELSE 1 END,
                     generated_at DESC LIMIT 1");
        $versionQuery->execute(['id' => $userId]);
        $version = $versionQuery->fetchColumn();
        if ($version === false) {
            respond(['source'=>'postgresql', 'items'=>[], 'user_id'=>$userId]);
        }
        $query = $db->prepare('SELECT r.user_id AS "userId", r.movie_id AS "movieId",
            m.title, m.genres, r.predicted_score AS prediksi_rating,
            r.model_version AS model_version
            FROM recommendations r JOIN movies m ON m.movie_id = r.movie_id
            WHERE r.user_id = :id AND r.model_version = :version
            ORDER BY r.predicted_score DESC, r.movie_id ASC LIMIT 10');
        $query->execute(['id'=>$userId, 'version'=>$version]);
        respond(['source'=>'postgresql','items'=>$query->fetchAll(), 'user_id'=>$userId]);
    } catch (Throwable $e) { error_log('FlickSense query failed: '.$e->getMessage()); }
}
$root = dirname(__DIR__, 2);
$multi = $root . '/results/rekomendasi_multiuser.csv';
$single = $root . '/results/rekomendasi_user1.csv';
$data = csv_rows(is_file($multi) ? $multi : $single);
$filtered = array_values(array_filter($data, fn($r) => (int)($r['userId'] ?? 0) === $userId));
if (!$filtered && $userId === 1 && is_file($multi)) {
    $data = csv_rows($single);
    $filtered = array_values(array_filter($data, fn($r) => (int)($r['userId'] ?? 0) === $userId));
}
usort($filtered, fn($a,$b)=> (float)$b['prediksi_rating'] <=> (float)$a['prediksi_rating']);
respond(['source'=>'csv','items'=>array_slice($filtered, 0, 10),'user_id'=>$userId]);
