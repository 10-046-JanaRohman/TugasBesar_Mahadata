#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python -m src.eda_week9 --raw-dir "${DATA_DIR:-data/raw}"
