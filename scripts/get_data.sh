#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python scripts/get_data.py
