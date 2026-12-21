"""Run from the project root with NSIS 3.11 and PySide6 installed."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path.cwd()))
from studio import QApplication, Studio

build = Path("build/windows")
build.mkdir(parents=True, exist_ok=True)
dest = build / "payload"
if dest.exists():
    shutil.rmtree(dest)
dest.mkdir()
python = build / "py.zip"
if not python.exists():
    subprocess.run(["curl", "-fsSL", "https://api.nuget.org/v3-flatcontainer/python/3.12.10/python.3.12.10.nupkg",
                    "-o", python], check=True)
subprocess.run([sys.executable, "-m", "pip", "download", "--platform", "win_amd64",
                "--only-binary=:all:", "-d", build, "PySide6-Essentials==6.12.1"], check=True)
files = {
    python: "0eb85c2dfccccf1b17352de4c397f69194035b7d37149eacc16f1147d93de3b8",
    build/"pyside6_essentials-6.12.1-cp310-abi3-win_amd64.whl": "b5b31abbf2d5c64e8b756d81b198744ef62b0a3c47f0e33ca87523fdd369a9ea",
    build/"shiboken6-6.12.1-cp310-abi3-win_amd64.whl": "2f1946526681a6b18c5cb9bc3dd40c30d1eb1e074d5ae092ab05ecdd9b50b8ff",
}
for archive, digest in files.items():
    if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Checksum mismatch for {archive}")
    with ZipFile(archive) as package:
        for item in package.namelist():
            if item.endswith("/"):
                continue
            if archive == python:
                if not item.startswith("tools/") or item.startswith(("tools/include/", "tools/libs/")):
                    continue
                item_path = item[6:]
            else:
                item_path = item
                if item.startswith("PySide6/") and not (
                    item in ("PySide6/plugins/platforms/qwindows.dll", "PySide6/plugins/platforms/qoffscreen.dll")
                    or (item.count("/") == 1 and (item.endswith(".py") or
                        item.startswith(("PySide6/msvcp", "PySide6/vcruntime", "PySide6/concrt",
                                         "PySide6/pyside6.abi3", "PySide6/QtCore.pyd",
                                         "PySide6/QtGui.pyd", "PySide6/QtWidgets.pyd",
                                         "PySide6/Qt6Core.dll", "PySide6/Qt6Gui.dll", "PySide6/Qt6Widgets.dll"))))):
                    continue
            target = dest / item_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(package.read(item))

(dest/"python312._pth").write_text(".\nLib\nDLLs\n")
shutil.copy("studio.py", dest)
app = QApplication([])
if not Studio().windowIcon().pixmap(64,64).save(str(dest/"pine.ico")):
    raise RuntimeError("Icon creation failed")
with (build/"remove.nsh").open("w") as out:
    for path in sorted(dest.rglob("*"), reverse=True):
        command = "RMDir" if path.is_dir() else "Delete"
        print(f'{command} "$INSTDIR\\{path.relative_to(dest).as_posix().replace("/",chr(92))}"',file=out)
Path("dist").mkdir(exist_ok=True)
subprocess.run(["makensis", "-V2", "windows/setup.nsi"],check=True)
