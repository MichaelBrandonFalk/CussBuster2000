#!/bin/sh
set -eu

INSTALL_DIR="$HOME/.local/opt/cussbuster2000"
BIN_PATH="$HOME/.local/bin/cussbuster2000"
DESKTOP_PATH="$HOME/.local/share/applications/cussbuster2000.desktop"
ICON_PATH="$HOME/.local/share/icons/hicolor/256x256/apps/cussbuster2000.png"

rm -rf "$INSTALL_DIR"
rm -f "$BIN_PATH" "$DESKTOP_PATH" "$ICON_PATH"

if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database "$HOME/.local/share/applications" >/dev/null 2>&1 || true
fi

echo "Cuss Buster 2000 has been removed. Saved word settings were left in place."
