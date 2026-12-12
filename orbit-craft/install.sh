#!/usr/bin/env bash
set -euo pipefail

SOURCE_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
APP_DIR="$HOME/.local/share/orbit-craft"
DESKTOP_DIR="$HOME/.local/share/applications"
BIN_DIR="$HOME/.local/bin"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Erreur : Python 3 est requis."
  exit 1
fi

if ! python3 -c 'import tkinter' >/dev/null 2>&1; then
  echo "Erreur : Tkinter n'est pas installé."
  echo "Debian/Ubuntu/Mint : sudo apt install python3-tk"
  echo "Fedora : sudo dnf install python3-tkinter"
  echo "Arch : sudo pacman -S tk"
  exit 1
fi

mkdir -p "$APP_DIR" "$DESKTOP_DIR" "$BIN_DIR"
install -m 755 "$SOURCE_DIR/orbit-craft.py" "$APP_DIR/orbit-craft.py"
install -m 644 "$SOURCE_DIR/apps.json" "$APP_DIR/apps.json"

cat > "$BIN_DIR/orbit-craft" <<EOF
#!/usr/bin/env bash
exec python3 "$APP_DIR/orbit-craft.py" "\$@"
EOF
chmod 755 "$BIN_DIR/orbit-craft"

cat > "$DESKTOP_DIR/orbit-craft.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=ORBIT CRAFT
Comment=Creative tools for Linux
Exec=$BIN_DIR/orbit-craft
Terminal=false
Categories=Graphics;Office;AudioVideo;
StartupNotify=true
EOF

echo "ORBIT CRAFT Hub installé."
echo "Lance-le avec : $BIN_DIR/orbit-craft"
echo "Si ~/.local/bin n'est pas dans ton PATH, utilise le chemin complet."
