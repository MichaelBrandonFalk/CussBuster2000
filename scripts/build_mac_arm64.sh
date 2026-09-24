#!/bin/sh
set -eu

python3 -m pip install --upgrade pip
python3 -m pip install pyinstaller
pyinstaller --noconfirm --windowed --onedir \
  --name "Cuss Buster 2000" \
  --icon assets/CussBuster2000.icns \
  --add-data "src/cussbuster2000/assets/cussbuster-2000-icon-256.png:cussbuster2000/assets" \
  --paths src \
  app.py

cd dist
ditto -c -k --sequesterRsrc --keepParent "Cuss Buster 2000.app" "CussBuster2000-macos-arm64.zip"
echo "Created dist/CussBuster2000-macos-arm64.zip"
