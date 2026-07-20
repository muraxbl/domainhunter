$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

python -m pip install --upgrade pip
python -m pip install ".[build]"
python -m PyInstaller --noconfirm --clean DomainHunter.spec

$PackageDir = Join-Path $Root "dist/DomainHunter-Windows"
$ZipPath = Join-Path $Root "dist/DomainHunter-Windows-x64.zip"

if (Test-Path $PackageDir) {
    Remove-Item -Recurse -Force $PackageDir
}
if (Test-Path $ZipPath) {
    Remove-Item -Force $ZipPath
}

New-Item -ItemType Directory -Path $PackageDir | Out-Null
Copy-Item "dist/DomainHunter.exe" $PackageDir
Copy-Item "README.md" $PackageDir
Copy-Item "LICENSE" $PackageDir
Copy-Item "THIRD_PARTY_NOTICES.md" $PackageDir
Compress-Archive -Path "$PackageDir/*" -DestinationPath $ZipPath

Write-Host "Ejecutable: dist/DomainHunter.exe"
Write-Host "Paquete distribuible: dist/DomainHunter-Windows-x64.zip"
