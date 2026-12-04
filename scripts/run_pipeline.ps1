$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
# DATA_DIR opsional untuk dua CSV asli pada folder selain data/raw.
$dataDir = if ($env:DATA_DIR) { $env:DATA_DIR } else { 'data/raw' }
python -m src.pipeline --raw-dir $dataDir
if ($LASTEXITCODE -ne 0) { throw 'Pipeline gagal; periksa pesan sebelumnya.' }
python -m src.serving
if ($LASTEXITCODE -ne 0) { throw 'Serving gagal.' }
