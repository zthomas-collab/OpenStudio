# OpenStudio

A native desktop poster editor built with PySide6. Edit the three lines of text,
adjust the title size and choose Cedar, Clay or Dusk. Export a 1200 × 1500 PNG
with Ctrl+Shift+S. Long text shrinks to fit. Export before closing because the
editor does not save editable projects.

## Develop and package

Tested with Python 3.12 on Debian 13 x86-64. Run from the repository root.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python studio.py
```

For headless testing and a local Linux build run

```sh
QT_QPA_PLATFORM=offscreen .venv/bin/python -m unittest -v
.venv/bin/pyinstaller --name OpenStudio --windowed studio.py
```

Keep the entire dist/OpenStudio directory together. Launch its OpenStudio
executable from a desktop session. For a rendering check run the executable
with QT_QPA_PLATFORM=offscreen and --smoke in an empty writable directory.
It writes studio-preview.png and exits. The Linux build uses system fonts
and Qt desktop libraries. Build separately on each target operating system.

## Windows x64 installer

Run OpenStudio-Setup-x64.exe on Windows 11 x64, then open OpenStudio
from Start. The unsigned installer bundles Python and Qt for offline use
and installs under the current user's LocalAppData folder. Windows may
display an unknown publisher warning. Close the editor before updating
or removing OpenStudio Woodland from Settings → Apps → Installed apps.

To cross-build from Linux, activate the Python environment above and put
NSIS 3.11 (with amd64-unicode support), curl and pip on PATH. Run
`python windows/build.py` from the repository root. The script downloads
checksum-pinned Windows packages from NuGet and PyPI, recreates
build/windows/payload and writes dist/OpenStudio-Setup-x64.exe.

For native validation use a clean Windows test account. Install, launch
from Start, change the poster title and export a PNG. Verify the image
is 1200 × 1500, then uninstall and check that the shortcut disappears
and the exported PNG remains.
