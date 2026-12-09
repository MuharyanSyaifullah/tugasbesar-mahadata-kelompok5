#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python tools/verifikasi_proyek.py
python -m unittest discover -s tests -v
# Eksperimen berat tidak dijalankan secara otomatis:
if [[ "${RUN_PRECISION:-0}" == "1" ]]; then
  python scripts/get_data.py
  python src/precision_at_10.py
fi
if [[ "${RUN_BENCHMARK:-0}" == "1" ]]; then
  python scripts/get_data.py
  python src/benchmark_partisi.py
fi
if [[ "${RUN_TUNING:-0}" == "1" ]]; then
  python scripts/get_data.py
  python src/tuning_als.py
fi
