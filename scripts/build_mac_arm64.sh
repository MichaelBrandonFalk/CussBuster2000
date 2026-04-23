#!/bin/sh
set -eu

python3 -m pip install --upgrade pip
python3 -m pip install pyinstaller
pyinstaller --noconfirm --windowed --onedir \
  --name "Cuss Buster 2000" \
  --icon Contents/Resources/AppIcon.icns \
  --paths src \
  app.py

cd dist
ditto -c -k --sequesterRsrc --keepParent "Cuss Buster 2000.app" "CussBuster2000-macos-arm64.zip"
echo "Created dist/CussBuster2000-macos-arm64.zip"

