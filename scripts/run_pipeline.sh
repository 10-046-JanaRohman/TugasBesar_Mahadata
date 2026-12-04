#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python -m src.pipeline --raw-dir "${DATA_DIR:-data/raw}"
python -m src.serving
