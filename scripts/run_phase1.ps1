param(
    [Parameter(Mandatory=$true)]
    [ValidateSet('setup','tests','models','chat','json','serve')]
    [string]$Step,
    [string]$ModelId = ''
)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw '找不到既有 .venv；未重建環境。' }
# Real invocation of the existing venv only; never fall back to global Python/pip.
$version = & $python --version 2>&1
if ($LASTEXITCODE -ne 0) { throw '此終端無法啟動專案 .venv，請使用一般 Windows PowerShell。' }
if (($version -join '') -notmatch '^Python 3\.11\.9$') { throw '正式環境需使用既有 Python 3.11.9。' }
switch ($Step) {
    'setup' {
        & $python -m pip install -r requirements.txt
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        & $python -m pip check
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        New-Item -ItemType Directory -Force outputs/phase1 | Out-Null
        & $python -m pip list --format=json | Set-Content -Encoding utf8 outputs/phase1/installed_packages.json
    }
    'tests' {
        New-Item -ItemType Directory -Force outputs/phase1 | Out-Null
        & $python -m pytest --junitxml=outputs/phase1/unit_tests.xml
    }
    'serve' { & $python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-proxy-headers --no-access-log }
    default {
        $arguments = @('scripts/probe_iai.py','--step',$Step)
        if ($ModelId) { $arguments += @('--model',$ModelId) }
        & $python @arguments
    }
}
exit $LASTEXITCODE
