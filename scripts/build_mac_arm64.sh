#!/bin/sh
set -eu

python3 -m pip install --upgrade pip
python3 -m pip install pyinstaller
python3 -m PyInstaller --noconfirm scripts/macos.spec

cd dist
ditto -c -k --sequesterRsrc --keepParent "Cuss Buster 2000.app" "CussBuster2000-macos-arm64.zip"
echo "Created dist/CussBuster2000-macos-arm64.zip"
