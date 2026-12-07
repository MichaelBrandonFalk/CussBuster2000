#!/bin/bash
set -euo pipefail

ROOT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT_DIR"

VERSION=$(python3 scripts/package_metadata.py version)
ARCH=$(dpkg --print-architecture)
test "$ARCH" = amd64
PACKAGE_ROOT="$ROOT_DIR/dist/CussBuster2000-linux-x64"
PORTABLE_ARCHIVE="$ROOT_DIR/dist/CussBuster2000-linux-x64.tar.gz"
DEB_ROOT="$ROOT_DIR/build/cussbuster2000-deb"
DEB_PATH="$ROOT_DIR/dist/cussbuster2000_${VERSION}_${ARCH}.deb"

python3 -m pip install --upgrade pip
python3 -m pip install pyinstaller

pyinstaller --noconfirm --windowed --onedir \
  --name "Cuss Buster 2000" \
  --icon assets/cussbuster-2000-icon-256.png \
  --add-data "src/cussbuster2000/assets/cussbuster-2000-icon-256.png:cussbuster2000/assets" \
  --paths src \
  app.py

rm -rf "$PACKAGE_ROOT" "$DEB_ROOT" "$PORTABLE_ARCHIVE" "$DEB_PATH"
mkdir -p "$PACKAGE_ROOT"
cp -R "$ROOT_DIR/dist/Cuss Buster 2000" "$PACKAGE_ROOT/app"
python3 scripts/package_metadata.py portable "$PACKAGE_ROOT/app/app-version.json"
cp packaging/linux/cussbuster2000 packaging/linux/cussbuster2000.desktop \
  packaging/linux/install.sh packaging/linux/uninstall.sh "$PACKAGE_ROOT/"
cp assets/cussbuster-2000-icon-256.png "$PACKAGE_ROOT/cussbuster2000.png"
chmod +x "$PACKAGE_ROOT/cussbuster2000" "$PACKAGE_ROOT/install.sh" "$PACKAGE_ROOT/uninstall.sh"
tar -C "$ROOT_DIR/dist" -czf "$PORTABLE_ARCHIVE" "$(basename "$PACKAGE_ROOT")"

mkdir -p \
  "$DEB_ROOT/DEBIAN" \
  "$DEB_ROOT/opt/cussbuster2000/app" \
  "$DEB_ROOT/usr/bin" \
  "$DEB_ROOT/usr/share/applications" \
  "$DEB_ROOT/usr/share/icons/hicolor/256x256/apps"
cp -R "$PACKAGE_ROOT/app/." "$DEB_ROOT/opt/cussbuster2000/app/"
cp packaging/linux/cussbuster2000 "$DEB_ROOT/opt/cussbuster2000/cussbuster2000"
cp packaging/linux/cussbuster2000.desktop "$DEB_ROOT/usr/share/applications/cussbuster2000.desktop"
cp assets/cussbuster-2000-icon-256.png \
  "$DEB_ROOT/usr/share/icons/hicolor/256x256/apps/cussbuster2000.png"
ln -s /opt/cussbuster2000/cussbuster2000 "$DEB_ROOT/usr/bin/cussbuster2000"
chmod +x "$DEB_ROOT/opt/cussbuster2000/cussbuster2000"

cat > "$DEB_ROOT/DEBIAN/control" <<EOF
Package: cussbuster2000
Version: $VERSION
Section: utils
Priority: optional
Architecture: $ARCH
Maintainer: Brandon Falk
Depends: libc6, libx11-6, libxext6, libxrender1, libxtst6
Description: Subtitle profanity checker for SRT and VTT files
 Cuss Buster 2000 scans subtitle files for configured words and phrases,
 displays masked matches with timecodes, and saves text reports.
EOF

dpkg-deb --build --root-owner-group "$DEB_ROOT" "$DEB_PATH"

echo "Created $PORTABLE_ARCHIVE"
echo "Created $DEB_PATH"
