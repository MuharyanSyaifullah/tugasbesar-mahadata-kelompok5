-- Jalankan: psql -U postgres -d movierec -f schema.sql
CREATE TABLE IF NOT EXISTS movies (
    movie_id  INTEGER PRIMARY KEY,
    title     TEXT NOT NULL,
    year      SMALLINT,
    genres    TEXT[]
);

-- Opsional (25 juta baris). Boleh dilewati kalau cuma butuh rekomendasi.
CREATE TABLE IF NOT EXISTS ratings (
    user_id   INTEGER NOT NULL,
    movie_id  INTEGER NOT NULL,
    rating    NUMERIC(2,1) NOT NULL CHECK (rating BETWEEN 0.5 AND 5.0),
    ts        BIGINT,
    PRIMARY KEY (user_id, movie_id)
);

CREATE TABLE IF NOT EXISTS recommendations (
    user_id        INTEGER NOT NULL,
    movie_id       INTEGER NOT NULL REFERENCES movies(movie_id),
    rank           SMALLINT NOT NULL,
    score          REAL NOT NULL,
    model_version  TEXT NOT NULL DEFAULT 'als-v1',
    PRIMARY KEY (user_id, model_version, movie_id)
);
CREATE INDEX IF NOT EXISTS idx_rec_user_rank
    ON recommendations (user_id, model_version, rank);

CREATE TABLE IF NOT EXISTS experiments (
    id          SERIAL PRIMARY KEY,
    model       TEXT,
    rank        INT,
    reg_param   REAL,
    max_iter    INT,
    rmse        REAL,
    mae         REAL,
    precision10 REAL,
    train_secs  REAL,
    created_at  TIMESTAMP DEFAULT now()
);
