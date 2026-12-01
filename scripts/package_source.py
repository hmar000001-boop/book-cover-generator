#!/usr/bin/env python3
"""Create a source-only ZIP: code, tests, documentation, and CI configuration."""
from __future__ import annotations

import argparse
import zipfile
from pathlib import Path

EXCLUDED_PARTS = {"OUTPUT", "previews", "__pycache__", ".pytest_cache", ".mypy_cache", ".venv"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".zip", ".pdf", ".png", ".jpg", ".jpeg"}


def source_files(root: Path) -> list[Path]:
    included_top_level = {
        ".github", "src", "tests", "scripts",
    }
    files: list[Path] = []
    for folder in included_top_level:
        directory = root / folder
        if not directory.is_dir():
            continue
        for path in directory.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(root)
            if any(part in EXCLUDED_PARTS for part in rel.parts):
                continue
            if path.suffix.lower() in EXCLUDED_SUFFIXES:
                continue
            files.append(path)

    for name in ("README.md", "CHANGELOG-2026-11-29.md", "CHANGELOG-2026-12-01.md", "THIRD_PARTY_NOTICES.md", "requirements.txt", ".gitignore"):
        path = root / name
        if path.is_file():
            files.append(path)
    return sorted(set(files))


def create_source_zip(root: Path, archive_path: Path) -> int:
    files = source_files(root)
    if not files:
        raise ValueError("No source files found")
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    prefix = root.name
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            archive.write(path, f"{prefix}/{path.relative_to(root).as_posix()}")
        names = archive.namelist()
        forbidden = ("/OUTPUT/", "/previews/", "__pycache__", ".pyc")
        if any(any(token in name for token in forbidden) for name in names):
            raise ValueError("Source ZIP contains generated output, previews, or Python cache files")
        bad = archive.testzip()
        if bad:
            raise ValueError(f"Source ZIP integrity failure: {bad}")
    return len(files)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--archive", type=Path, required=True)
    args = parser.parse_args()
    try:
        count = create_source_zip(args.root.resolve(), args.archive.resolve())
        print(f"Created source-only ZIP with {count} project files: {args.archive}")
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
