#!/bin/sh
set -eu

PACKAGE_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
INSTALL_DIR="$HOME/.local/opt/cussbuster2000"
BIN_DIR="$HOME/.local/bin"
APPLICATIONS_DIR="$HOME/.local/share/applications"
ICON_DIR="$HOME/.local/share/icons/hicolor/256x256/apps"

mkdir -p "$INSTALL_DIR" "$BIN_DIR" "$APPLICATIONS_DIR" "$ICON_DIR"
rm -rf "$INSTALL_DIR/app"
cp -R "$PACKAGE_DIR/app" "$INSTALL_DIR/"
cp "$PACKAGE_DIR/cussbuster2000" "$INSTALL_DIR/cussbuster2000"
cp "$PACKAGE_DIR/cussbuster2000.png" "$ICON_DIR/cussbuster2000.png"
sed "s|^Exec=.*|Exec=\"$INSTALL_DIR/cussbuster2000\"|" \
  "$PACKAGE_DIR/cussbuster2000.desktop" > "$APPLICATIONS_DIR/cussbuster2000.desktop"
ln -sfn "$INSTALL_DIR/cussbuster2000" "$BIN_DIR/cussbuster2000"
chmod +x "$INSTALL_DIR/cussbuster2000"

if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database "$APPLICATIONS_DIR" >/dev/null 2>&1 || true
fi

echo "Cuss Buster 2000 is installed. Open it from the Mint application menu."
