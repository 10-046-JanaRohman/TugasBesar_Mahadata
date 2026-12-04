$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$dataDir = if ($env:DATA_DIR) { $env:DATA_DIR } else { 'data/raw' }
python -m src.eda_week9 --raw-dir $dataDir
