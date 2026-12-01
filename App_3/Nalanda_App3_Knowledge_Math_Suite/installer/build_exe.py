"""Build Nalanda-Oxford Studio.exe with Krishna.ico embedded via PyInstaller."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image


def convert_png_to_ico(png_path: Path, ico_path: Path) -> None:
    if not png_path.is_file():
        raise FileNotFoundError(f"Source icon not found: {png_path}")
    ico_path.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(png_path) as img:
        rgba = img.convert("RGBA")
        rgba.save(
            ico_path,
            format="ICO",
            sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
        )


def build() -> Path:
    repo_root = Path(__file__).resolve().parent.parent
    installer_dir = repo_root / "installer"
    png_path = repo_root / "assets" / "Krishna.png"
    ico_path = repo_root / "assets" / "Krishna.ico"
    convert_png_to_ico(png_path, ico_path)

    meta_path = installer_dir / "_build_meta.py"
    meta_path.write_text(f"DEFAULT_APP_ROOT = {str(repo_root)!r}\n", encoding="utf-8")

    dist_dir = repo_root / "dist"
    build_dir = installer_dir / "build"
    spec_dir = installer_dir

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--noconsole",
        "--name",
        "Nalanda-Oxford Studio",
        "--icon",
        str(ico_path),
        "--paths",
        str(installer_dir),
        "--hidden-import",
        "_build_meta",
        "--distpath",
        str(dist_dir),
        "--workpath",
        str(build_dir),
        "--specpath",
        str(spec_dir),
        str(installer_dir / "launcher.py"),
    ]
    subprocess.run(cmd, cwd=str(repo_root), check=True)

    built_exe = dist_dir / "Nalanda-Oxford Studio.exe"
    root_exe = repo_root / "Nalanda-Oxford Studio.exe"
    shutil.copy2(built_exe, root_exe)
    print(f"Built executable: {built_exe}")
    print(f"Copied executable: {root_exe}")
    return root_exe


if __name__ == "__main__":
    build()
