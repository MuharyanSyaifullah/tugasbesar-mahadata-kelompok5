#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python scripts/finalisasi_m4.py --all "$@"
