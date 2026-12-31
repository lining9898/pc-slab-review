param([string]$Python="python", [switch]$DxfOnly)
$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
if (!(Test-Path .venv/Scripts/python.exe)) {
    & $Python -m venv .venv
    if ($LASTEXITCODE) {throw "Python 3.10+ with venv required"}
}
$p=".venv/Scripts/python.exe"
& $p -m pip install -r requirements.txt
if ($LASTEXITCODE) {throw "pip failed"}
if (!$DxfOnly -and !$env:DWG2DXF -and !(Get-Command dwg2dxf -ErrorAction SilentlyContinue) -and !(Test-Path .tools/dwg2dxf.exe)) {
    New-Item -ItemType Directory -Force .tools | Out-Null
    $zip=".tools/libredwg.zip"
    Invoke-WebRequest https://github.com/LibreDWG/libredwg/releases/download/0.15/libredwg-0.15-win64.zip -OutFile $zip -UseBasicParsing
    if ((Get-FileHash $zip).Hash -ne 'd1470a554df855d6adc6423e6e6dc564ff1ac64506d552c34816ce6b454e23da') {throw "LibreDWG SHA256 mismatch"}
    Expand-Archive $zip .tools -Force
}
& $p scripts/check.py
if ($LASTEXITCODE) {throw "rules failed"}
& $p -m unittest discover -s tests
if ($LASTEXITCODE) {throw "tests failed"}
if (!$DxfOnly) {
    & $p scripts/dwg_convert.py
    if ($LASTEXITCODE) {throw "DWG converter unavailable"}
}
