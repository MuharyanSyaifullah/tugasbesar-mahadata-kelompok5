"""Petunjuk data MovieLens 25M; tidak melakukan download tanpa izin eksplisit.

Jalankan `python scripts/get_data.py` untuk verifikasi file raw MovieLens.
Data resmi dapat diunduh manual dari https://grouplens.org/datasets/movielens/25m/
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "ml-25m"


def main() -> int:
    missing = [name for name in ("ratings.csv", "movies.csv") if not (DATA / name).is_file()]
    if missing:
        print("BELUM ADA DATA MOVIELENS 25M:", ", ".join(missing))
        print("Unduh paket resmi dari https://grouplens.org/datasets/movielens/25m/")
        print("Ekstrak sehingga file ada di data/ml-25m/ratings.csv dan data/ml-25m/movies.csv")
        print("Baca data/README.md untuk skema, izin penggunaan, dan langkah reproduksi.")
        return 1
    print("OK — ratings.csv dan movies.csv tersedia di", DATA)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
