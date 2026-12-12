#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
VERSION="${1:-0.1.0}"
PACKAGE="orbit-craft"
OUTPUT="$ROOT/dist/${PACKAGE}_${VERSION}_all.deb"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT

if ! command -v dpkg-deb >/dev/null 2>&1; then
  echo "ERREUR : dpkg-deb est absent."
  echo "Installe-le avec : sudo apt install dpkg-dev"
  exit 1
fi

for file in orbit-craft.py apps.json; do
  if [[ ! -f "$ROOT/$file" ]]; then
    echo "ERREUR : fichier manquant : $ROOT/$file"
    exit 1
  fi
done

mkdir -p "$STAGE/DEBIAN" "$STAGE/usr/share/orbit-craft" \
         "$STAGE/usr/bin" "$STAGE/usr/share/applications" "$ROOT/dist"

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

dpkg-deb --build --root-owner-group "$STAGE" "$OUTPUT"
dpkg-deb --info "$OUTPUT" >/dev/null
echo
echo "SUCCES : paquet Debian créé et vérifié :"
echo "$OUTPUT"
