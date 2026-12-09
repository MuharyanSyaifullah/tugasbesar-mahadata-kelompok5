#!/usr/bin/env bash
# Jalankan dari fresh clone setelah memasang dependensi dan MovieLens 25M.
set -euo pipefail
cd "$(dirname "$0")/.."
python scripts/get_data.py
python src/eda_lengkap.py
python src/train_als_lanjutan.py
# Opsional: RUN_MULTIUSER=1 bash scripts/run_pipeline.sh
if [[ "${RUN_MULTIUSER:-0}" == "1" ]]; then python src/export_multiuser.py; fi
printf '\nPipeline selesai. CSV evaluasi/rekomendasi dan gambar EDA di results/.\n'
