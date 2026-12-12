# ORBIT OS — visuels
Ce dossier contient les sources graphiques du projet ORBIT OS.

- orbit-wallpaper.svg : fond d'écran spatial vectoriel 1920×1080.
- install-orbit-visuals.sh : configuration de base LightDM Slick Greeter et Plymouth pour Linux Mint XFCE / Ubuntu.

## Installation
Dans le chroot Cubic, place ces fichiers dans /root/orbit-os-visuals puis exécute :
```bash
chmod +x install-orbit-visuals.sh
./install-orbit-visuals.sh
```
Le script installe les paquets nécessaires depuis les dépôts configurés (connexion réseau requise).
Teste l'ISO en machine virtuelle avant toute installation sur un disque réel.

Note : le SVG est le fond de bureau / connexion. Plymouth peut nécessiter un PNG converti depuis le SVG avec ImageMagick ou Inkscape.