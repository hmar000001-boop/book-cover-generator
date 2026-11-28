#!/usr/bin/env python3
"""Download the Poppins TTF family at build time; font binaries are not committed."""

from __future__ import annotations

import argparse
import urllib.request
from pathlib import Path

GOOGLE_FONTS_COMMIT = "7085eb89a950e85db5b166b7a58d414544b4140c"
FONT_BASE_URL = f"https://raw.githubusercontent.com/google/fonts/{GOOGLE_FONTS_COMMIT}/ofl/poppins"
FONT_URLS = {
    filename: f"{FONT_BASE_URL}/{filename}"
    for filename in (
        "Poppins-Regular.ttf",
        "Poppins-Bold.ttf",
        "Poppins-Italic.ttf",
        "Poppins-SemiBold.ttf",
    )
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path(".build/fonts"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    for filename, url in FONT_URLS.items():
        destination = args.output_dir / filename
        request = urllib.request.Request(url, headers={"User-Agent": "reliable-ai-agents-cover-builder/1.0"})
        with urllib.request.urlopen(request, timeout=45) as response, destination.open("wb") as target:
            target.write(response.read())
        if destination.stat().st_size < 10_000:
            raise RuntimeError(f"Downloaded font appears incomplete: {destination}")
        print(f"Downloaded {filename} ({destination.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
