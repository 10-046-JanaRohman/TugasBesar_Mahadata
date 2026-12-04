$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
python -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Pengujian gagal.' }
$dataDir = if ($env:DATA_DIR) { $env:DATA_DIR } else { 'data/raw' }
python -m src.benchmark --raw-dir $dataDir
if ($LASTEXITCODE -ne 0) { throw 'Benchmark gagal.' }
