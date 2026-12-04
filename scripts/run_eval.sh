#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python -m unittest discover -s tests
python -m src.benchmark --raw-dir "${DATA_DIR:-data/raw}"
