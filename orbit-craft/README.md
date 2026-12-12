# ORBIT CRAFT

Linux-first suite of independent desktop applications.

## Applications

- **ORBIT Photo** — early raster editor.
- **ORBIT Vector** — early basic SVG editor.
- **ORBIT Converter** — inspect Windows PE executables and rebuild supported projects from source into Debian packages.

## ORBIT Converter: limitations

A Windows `.exe` is compiled for Windows APIs and cannot generally be converted into a native Linux executable from the EXE alone. ORBIT Converter has two workflows:

1. **EXE analysis:** reads PE headers, architecture, sections, probable .NET/PyInstaller markers and DLL names. It does not convert the binary.
2. **Native rebuild:** compiles supplied source projects using CMake, Meson, Make or Cargo, then packages the resulting Linux executable into a `.deb`.

The source rebuild targets Debian/Ubuntu/Linux Mint x86_64. The user must provide the exact relative path to the compiled executable. Windows-only APIs may need manual porting; development dependencies may be required. Review unknown source code before compiling it.

## Run from source

```bash
python3 orbit-craft.py
python3 orbit-converter.py
```

Install build tools as needed: `cmake`, `meson`, `make`, `cargo`, and `dpkg-dev`.

## Build and install the Debian package

```bash
sudo apt install dpkg-dev python3-tk python3-pil
./build-deb.sh
sudo apt install ./dist/orbit-craft_0.1.0_all.deb
```

The DEB contains the Hub, Photo, Vector and Converter launchers. RPM and AppImage builds are not included yet.

## License

The original ORBIT CRAFT scaffold is MIT licensed. Third-party dependencies and future integrations retain their own licenses.
