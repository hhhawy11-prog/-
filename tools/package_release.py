"""Create MonoCalendar-source.zip with a clean, reproducible subset of the repo."""

from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "MonoCalendar-source.zip"
TOP = "MonoCalendar-source"

ROOT_FILES = ["README.md", "LICENSE", ".gitignore"]
FULL_DIRS = [
    ".github",
    "MonoCalendar",
    "MonoCalendarTests",
    "MonoCalendar.xcodeproj",
    "scripts",
    "docs",
    "tools",
]
RESEARCH_FILES = [
    "README.md",
    "lunar-validation.txt",
    "remote_engine_check.py",
    "remote_engine_check_result.json",
]


def iter_files() -> list[Path]:
    files: list[Path] = []
    for name in ROOT_FILES:
        path = ROOT / name
        if path.exists():
            files.append(path)
    for directory in FULL_DIRS:
        for path in sorted((ROOT / directory).rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix not in {".pyc"}:
                files.append(path)
    for name in RESEARCH_FILES:
        path = ROOT / "research" / name
        if path.exists():
            files.append(path)
    lunar = ROOT / "research" / "_pydeps_extract" / "lunar_python-1.5.0"
    for path in sorted(lunar.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and path.suffix not in {".pyc"}:
            files.append(path)
    return sorted(set(files))


def main() -> None:
    files = iter_files()
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            arcname = f"{TOP}/{path.relative_to(ROOT).as_posix()}"
            archive.write(path, arcname)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    print(f"Wrote {OUT.name}: {OUT.stat().st_size:,} bytes, {len(files)} files")
    print(f"SHA-256: {digest}")


if __name__ == "__main__":
    main()
