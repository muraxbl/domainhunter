#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

python3 -m pip install --upgrade pip
python3 -m pip install ".[build]"
python3 -m PyInstaller --noconfirm --clean DomainHunter.spec
codesign --force --deep --sign - dist/DomainHunter.app

ARCH="$(uname -m)"
if [[ "$ARCH" == "arm64" ]]; then
    PLATFORM="Apple-Silicon"
else
    PLATFORM="Intel"
fi

PACKAGE_NAME="DomainHunter-macOS-${PLATFORM}"
PACKAGE_DIR="dist/${PACKAGE_NAME}"
ZIP_PATH="dist/${PACKAGE_NAME}.zip"

rm -rf "$PACKAGE_DIR" "$ZIP_PATH"
mkdir -p "$PACKAGE_DIR"
cp -R dist/DomainHunter.app "$PACKAGE_DIR/"
cp README.md LICENSE THIRD_PARTY_NOTICES.md "$PACKAGE_DIR/"
ditto -c -k --sequesterRsrc --keepParent "$PACKAGE_DIR" "$ZIP_PATH"

printf 'Aplicación: dist/DomainHunter.app\n'
printf 'Paquete distribuible: %s\n' "$ZIP_PATH"
