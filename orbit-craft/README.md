# ORBIT CRAFT

**A Linux-first creative suite project.** Independent software inspired by the broad workflow coverage of creative suites such as ArtCraft. This project is not affiliated with ArtCraft.

## Goal

Build a family of native Linux applications with a shared launcher and consistent design. Target distributions include Debian/Ubuntu, Linux Mint, Fedora, openSUSE and Arch-based systems.

## Current status

This is the initial project scaffold, not a finished suite. The first deliverable is **ORBIT CRAFT Hub**, a lightweight Python/Tkinter launcher. The creative applications listed in the catalog are roadmap entries and are not implemented yet.

## Applications roadmap

- ORBIT Photo — raster image editing
- ORBIT Vector — vector illustration (SVG)
- ORBIT Film — video editing
- ORBIT Light — photo library and RAW workflow
- ORBIT PDF — PDF reading and page operations
- ORBIT Effects — motion graphics
- ORBIT Animate — 2D animation
- ORBIT Design — page layout and publishing
- ORBIT Fig — UI/UX mockups and prototyping
- ORBIT Texture — 3D texture painting
- ORBIT Material — procedural materials
- ORBIT Sound — audio recording and editing
- ORBIT Writer — documents
- ORBIT Slides — presentations
- ORBIT CAD — technical drawing
- ORBIT Grid — spreadsheets

## Compatibility strategy

- Prefer Rust for native applications.
- Keep application logic independent of a particular Linux distribution.
- Use standard file formats and documented import/export behavior.
- Publish portable AppImage builds where practical, plus Flatpak and native DEB/RPM packages.
- Avoid depending on Linux Mint-specific components.
- Build and test on x86_64 first; consider ARM64 after the first stable release.

## Run the Hub from source

Requirements: Python 3 and Tkinter.

```bash
python3 orbit-craft.py
```

On some distributions Tkinter is a separate package (for example `python3-tk` on Debian/Ubuntu).

## Install for the current user

```bash
chmod +x install.sh
./install.sh
```

This installs the Hub under `~/.local/share/orbit-craft` and creates a desktop launcher under `~/.local/share/applications`. It does not need root privileges.

## Installable Linux package

A Debian package can be built on Debian, Ubuntu or Linux Mint:

```bash
sudo apt install dpkg-dev
./build-deb.sh
sudo apt install ./dist/orbit-craft_0.1.0_all.deb
```

The package installs the Hub in `/usr/share/orbit-craft` and the command `orbit-craft`. It declares Python 3 and Tkinter as dependencies. GitHub Actions also builds the DEB package and publishes it as a workflow artifact.

The DEB is suitable for Debian-based distributions. RPM and portable AppImage packages are planned separately; they are not available yet.

## Development principles

- No copied third-party source code without checking its license and preserving required notices.
- No claims that roadmap applications are complete until they are implemented and tested.
- Keep the Hub usable even when individual applications are not installed.
- Track supported formats, dependencies, and tested distributions per application.

## License

The original ORBIT CRAFT scaffold is licensed under the MIT License. Third-party dependencies and future integrations retain their own licenses.
