#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
VERSION="${1:-0.1.0}"
OUTPUT="$ROOT/dist/orbit-craft_${VERSION}_all.deb"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT

command -v dpkg-deb >/dev/null 2>&1 || { echo "ERREUR : installe dpkg-dev."; exit 1; }
for file in orbit-craft.py orbit-photo.py orbit-vector.py apps.json; do
  [[ -f "$ROOT/$file" ]] || { echo "ERREUR : fichier manquant : $ROOT/$file"; exit 1; }
done
mkdir -p "$STAGE/DEBIAN" "$STAGE/usr/share/orbit-craft" "$STAGE/usr/bin" "$STAGE/usr/share/applications" "$ROOT/dist"
install -m 644 "$ROOT/orbit-craft.py" "$ROOT/apps.json" "$STAGE/usr/share/orbit-craft/"
for app in photo vector; do
  install -m 755 "$ROOT/orbit-$app.py" "$STAGE/usr/share/orbit-craft/orbit-$app.py"
  printf '#!/bin/sh\nexec python3 /usr/share/orbit-craft/orbit-%s.py "$@"\n' "$app" > "$STAGE/usr/bin/orbit-$app"
  chmod 755 "$STAGE/usr/bin/orbit-$app"
done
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
for app in photo vector; do
  title="ORBIT $app"
  [[ "$app" == "photo" ]] && title="ORBIT Photo"
  [[ "$app" == "vector" ]] && title="ORBIT Vector"
  printf '[Desktop Entry]\nType=Application\nName=%s\nExec=orbit-%s\nTerminal=false\nCategories=Graphics;\nStartupNotify=true\n' "$title" "$app" > "$STAGE/usr/share/applications/orbit-$app.desktop"
done
cat > "$STAGE/DEBIAN/control" <<CONTROL
Package: orbit-craft
Version: $VERSION
Section: graphics
Priority: optional
Architecture: all
Depends: python3, python3-tk, python3-pil
Maintainer: ORBIT CRAFT Contributors
Description: ORBIT CRAFT creative applications
 Linux creative suite launcher with raster and SVG editors.
CONTROL
dpkg-deb --build --root-owner-group "$STAGE" "$OUTPUT"
dpkg-deb --info "$OUTPUT" >/dev/null
echo "Paquet créé et vérifié : $OUTPUT"
