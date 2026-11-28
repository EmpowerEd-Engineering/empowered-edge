$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (-not (Test-Path -LiteralPath '.venv/Scripts/python.exe')) {
    throw 'Install Python 3.11+ and run: py -3 -m venv .venv; then .venv/Scripts/python.exe -m pip install -r requirements.txt'
}
& '.venv/Scripts/python.exe' manage.py serve
