#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "$0")" && pwd)"
VERSION="${1:-0.1.0}"
PKG="orbit-craft_${VERSION}_all"
STAGE="$ROOT/dist/$PKG"

command -v dpkg-deb >/dev/null 2>&1 || {
  echo "dpkg-deb manque. Installe dpkg (Debian, Ubuntu ou Linux Mint)."
  exit 1
}

rm -rf "$STAGE"
mkdir -p "$STAGE/DEBIAN" "$STAGE/usr/share/orbit-craft" \
         "$STAGE/usr/bin" "$STAGE/usr/share/applications"

install -m 755 "$ROOT/orbit-craft.py" "$STAGE/usr/share/orbit-craft/orbit-craft.py"
install -m 644 "$ROOT/apps.json" "$STAGE/usr/share/orbit-craft/apps.json"

cat > "$STAGE/usr/bin/orbit-craft" <<'LAUNCHER'
#!/bin/sh
exec python3 /usr/share/orbit-craft/orbit-craft.py "$@"
LAUNCHER
chmod 755 "$STAGE/usr/bin/orbit-craft"

cat > "$STAGE/usr/share/applications/orbit-craft.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=ORBIT CRAFT
Comment=Creative tools for Linux
Exec=orbit-craft
Terminal=false
Categories=Graphics;Office;AudioVideo;
StartupNotify=true
DESKTOP

cat > "$STAGE/DEBIAN/control" <<CONTROL
Package: orbit-craft
Version: $VERSION
Section: graphics
Priority: optional
Architecture: all
Depends: python3, python3-tk
Maintainer: ORBIT CRAFT Contributors
Description: ORBIT CRAFT creative suite launcher
 Lightweight launcher for the ORBIT CRAFT Linux creative suite.
CONTROL

mkdir -p "$ROOT/dist"
dpkg-deb --root-owner-group --build "$STAGE" "$ROOT/dist/orbit-craft_${VERSION}_all.deb"
echo "Paquet créé : $ROOT/dist/orbit-craft_${VERSION}_all.deb"
