<?php
// Hanya untuk server lokal / demo. Jangan ekspos detail error DB ke client.
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

function csv_rows(string $filename): array {
    if (!is_file($filename)) { return []; }
    $f = fopen($filename, 'rb');
    if ($f === false) { return []; }
    $headers = fgetcsv($f, 0, ",", '"', "");
    if ($headers === false) { fclose($f); return []; }
    $headers[0] = preg_replace('/^\xEF\xBB\xBF/', '', $headers[0]);
    $rows = [];
    while (($values = fgetcsv($f, 0, ",", '"', "")) !== false) {
        if (count($values) !== count($headers)) { continue; }
        $rows[] = array_combine($headers, $values);
    }
    fclose($f);
    return $rows;
}
function db_connection(): ?PDO {
    $env = dirname(__DIR__, 2) . '/.env'; // Root Tubes; di luar root web server
    if (!is_file($env)) { return null; }
    $vars = parse_ini_file($env, false, INI_SCANNER_RAW);
    if (!is_array($vars) || !extension_loaded('pdo_pgsql')) { return null; }
    try {
        $host = $vars['DB_HOST'] ?? '127.0.0.1';
        $port = $vars['DB_PORT'] ?? '5432';
        $name = $vars['DB_NAME'] ?? 'flicksense';
        return new PDO("pgsql:host={$host};port={$port};dbname={$name}",
            $vars['DB_USER'] ?? 'postgres', $vars['DB_PASSWORD'] ?? '', [
                PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC
            ]);
    } catch (Throwable $e) { error_log('FlickSense DB connection unavailable: '.$e->getMessage()); return null; }
}
function respond(array $payload): never {
    echo json_encode($payload, JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE);
    exit;
}
