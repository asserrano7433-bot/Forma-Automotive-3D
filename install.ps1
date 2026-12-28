param([switch]$AI)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
py -3 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw 'Python 3.10+ required' }
& .\.venv\Scripts\python.exe -m pip install .
if ($LASTEXITCODE -ne 0) { throw 'Installation failed' }
& .\.venv\Scripts\forma.exe doctor

if ($LASTEXITCODE -ne 0) { throw 'Diagnostics failed' }
if ($AI) { & .\.venv\Scripts\forma.exe oneclick --yes --launch; if ($LASTEXITCODE -ne 0) { throw 'AI setup failed' } }
