$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path vendor\ffmpeg.exe)) { throw "Put ffmpeg.exe in the vendor folder first. See README." }
if (-not (Test-Path vendor\ffmpeg.zip)) { python -m zipfile -c vendor\ffmpeg.zip vendor\ffmpeg.exe }
if (-not (Test-Path .venv)) { python -m venv .venv }
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install -r requirements.txt pyinstaller

.\.venv\Scripts\pyinstaller --noconfirm --clean --onefile --windowed `
  --name FrFrShrink `
  --icon assets\icon.ico `
  --add-data "web;web" `
  --add-data "assets;assets" `
  --add-data "vendor\ffmpeg.zip;." `
  main.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed. Close FrFrShrink.exe if it is open and run build.ps1 again." }

$hash = (Get-FileHash dist\FrFrShrink.exe -Algorithm SHA256).Hash
"$hash  FrFrShrink.exe" | Set-Content dist\SHA256.txt -Encoding ascii
Write-Host ""
Write-Host "dist\FrFrShrink.exe"
Write-Host "SHA-256: $hash"
