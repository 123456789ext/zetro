#!/usr/bin/env bash
set -euo pipefail
[[ $EUID -eq 0 ]] || { echo "Lance en root dans le chroot Cubic."; exit 1; }
D="$(cd -- "$(dirname -- "$0")" && pwd)"
BG=/usr/share/backgrounds/orbit-os
THEME=/usr/share/plymouth/themes/orbit-os
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y lightdm-slick-greeter plymouth plymouth-themes
install -d "$BG" "$THEME" /etc/lightdm/lightdm.conf.d
install -m 0644 "$D/orbit-wallpaper.svg" "$BG/orbit-wallpaper.svg"
# Slick Greeter uses the same Orbit background.
cat >/etc/lightdm/lightdm.conf.d/60-orbit-os.conf <<'EOF'
[Seat:*]
greeter-session=slick-greeter
EOF
cat >/etc/lightdm/slick-greeter.conf <<EOF
[Greeter]
background=$BG/orbit-wallpaper.svg
draw-user-backgrounds=false
draw-grid=false
show-clock=true
show-hostname=false
show-power=true
show-a11y=true
show-keyboard=true
show-quit=true
theme-name=Mint-Y-Dark
icon-theme-name=Mint-Y
font-name=Sans 11
EOF
# Plymouth needs a raster image; convert SVG to PNG.
if command -v convert >/dev/null 2>&1; then
  convert -background black "$D/orbit-wallpaper.svg" -resize 1920x1080^ -gravity center -extent 1920x1080 "$THEME/orbit-wallpaper.png"
elif command -v rsvg-convert >/dev/null 2>&1; then
  rsvg-convert -w 1920 -h 1080 "$D/orbit-wallpaper.svg" >"$THEME/orbit-wallpaper.png"
else
  apt-get install -y imagemagick
  convert -background black "$D/orbit-wallpaper.svg" -resize 1920x1080^ -gravity center -extent 1920x1080 "$THEME/orbit-wallpaper.png"
fi
cat >"$THEME/orbit-os.plymouth" <<EOF
[Plymouth Theme]
Name=ORBIT OS
Description=ORBIT OS boot splash
ModuleName=script
[script]
ImageDir=$THEME
ScriptFile=$THEME/orbit-os.script
EOF
cat >"$THEME/orbit-os.script" <<'EOF'
bg = Image("orbit-wallpaper.png");
bg = bg.Scale(Window.GetWidth(), Window.GetHeight());
s = Sprite(bg); s.SetX(0); s.SetY(0); s.SetZ(-100);
EOF
if command -v plymouth-set-default-theme >/dev/null 2>&1; then
  plymouth-set-default-theme orbit-os -R
else
  update-alternatives --install /usr/share/plymouth/themes/default.plymouth default.plymouth "$THEME/orbit-os.plymouth" 100
  update-alternatives --set default.plymouth "$THEME/orbit-os.plymouth"
fi
if [[ -f /etc/default/grub ]]; then
  sed -i 's/^GRUB_CMDLINE_LINUX_DEFAULT=.*/GRUB_CMDLINE_LINUX_DEFAULT="quiet splash"/' /etc/default/grub
  update-grub
fi
update-initramfs -u -k all
echo "ORBIT OS : configuration LightDM + Plymouth terminée. Teste l'ISO avant installation."
