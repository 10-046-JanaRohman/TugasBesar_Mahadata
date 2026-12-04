#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p data/raw
echo 'Tempatkan owid-covid-data.csv dan country_vaccinations.csv pada data/raw.'
echo 'Gunakan snapshot sesuai checksum results/run_manifest.json; lihat data/README.md.'
test -f data/raw/owid-covid-data.csv
test -f data/raw/country_vaccinations.csv
