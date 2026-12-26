param([switch]$AI)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$envPath = Join-Path $HOME 'forma-env'
$python = Join-Path $envPath 'Scripts\python.exe'
if (!(Test-Path $python)) {
    py -3.11 -m venv $envPath
    if ($LASTEXITCODE -ne 0) { throw 'Install Python 3.11 first' }
}
& $python -m pip install --upgrade '.[web]'
if ($LASTEXITCODE -ne 0) { throw 'Installation failed' }
& $python -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Dependency check failed' }
if ($AI) {
    & $python -m unified oneclick --yes
    if ($LASTEXITCODE -ne 0) { throw 'AI setup failed' }
    & $python -m launcher
}
