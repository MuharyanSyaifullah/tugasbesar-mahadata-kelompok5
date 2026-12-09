<?php
declare(strict_types=1);
require __DIR__ . '/_common.php';
$root = dirname(__DIR__, 2);
respond([
    'source' => 'csv',
    'genres' => csv_rows($root . '/results/eda/top_10_genre.csv'),
    'ratings' => csv_rows($root . '/results/eda/distribusi_rating.csv'),
]);
