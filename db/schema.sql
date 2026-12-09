-- Salinan kompatibilitas dari database/schema.sql (KANONIK). Jangan edit terpisah.
-- SCHEMA KANONIK FlickSense / PostgreSQL.
-- Jalankan pada database baru atau skema yang kompatibel saja.
-- CREATE IF NOT EXISTS tidak memigrasikan tabel lama dengan struktur berbeda.
-- Periksa struktur menggunakan `python database/check_db.py`.
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    source VARCHAR(30) NOT NULL DEFAULT 'MovieLens'
);
CREATE TABLE IF NOT EXISTS movies (
    movie_id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    genres TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS movies_title_idx ON movies (lower(title));
CREATE TABLE IF NOT EXISTS recommendations (
    user_id INTEGER NOT NULL REFERENCES users(user_id),
    movie_id INTEGER NOT NULL REFERENCES movies(movie_id),
    predicted_score DOUBLE PRECISION NOT NULL,
    model_version TEXT NOT NULL DEFAULT 'als-sample20-v1',
    generated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, movie_id, model_version)
);
CREATE INDEX IF NOT EXISTS recommendations_user_rank_idx
  ON recommendations (user_id, predicted_score DESC);
CREATE TABLE IF NOT EXISTS model_metrics (
    model_version TEXT PRIMARY KEY,
    sample_percent DOUBLE PRECISION,
    train_count INTEGER,
    test_count INTEGER,
    valid_count INTEGER,
    coverage_percent DOUBLE PRECISION,
    train_rmse DOUBLE PRECISION,
    train_mae DOUBLE PRECISION,
    test_rmse DOUBLE PRECISION,
    test_mae DOUBLE PRECISION,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
