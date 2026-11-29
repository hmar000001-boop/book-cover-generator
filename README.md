# Reliable AI Agents — Logo-Free KDP + Leanpub Cover Generator

This version removes the permanent prickly-pear logo completely from all cover artwork and generated outputs. The author's name remains as cover typography. There are no logo-placement variants and no logo asset dependencies.

## Background designs

- `circuit`: the established circuit-trace pattern, unchanged in character.
- `encoded-data`: binary/hexadecimal typographic treatment. The large front `01` and back `10` marks are measured and drawn wholly inside their trim-safe panel rectangles. Supporting data columns are inset so no digits are clipped by panel edges or bleed.
- `precision-material`: restrained brushed/machined surface.

## Palettes

Thirteen coordinated palettes are supported:

- Existing eight: Midnight Circuit, Arctic Mint, Royal Voltage, Emerald Forge, Graphite Azure, Plum Orchid, Atlantic Coral, Forest Copper.
- Five additional non-blue choices: Oxblood & Ivory, Terracotta & Ink, Aubergine & Gold, Ochre & Ink, Olive & Parchment.

The pattern and colour system are independent. Every palette updates the front, back, spine, type, badge, separators and background details together. Key text/background pairs are contrast-checked at 4.5:1 or greater.

## Geometry

The physical KDP wrap remains exactly as provided:

- Front and back trim: 8.5 × 11 in each.
- Spine: 1.448 in.
- Outer bleed: 0.125 in.
- Full PDF page: 18.698 × 11.250 in.
- At 600 DPI: 11,219 × 6,750 px (whole-pixel rounding); PDF physical dimensions remain exact.
- Barcode artwork is not included.

## Install and tests

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

## Commands

Preview all 3 designs × all 13 palettes at 120 DPI:

```bash
python src/generate_cover.py --dpi 120 --proof-matrix
```

Generate every front-only Leanpub file at 240 DPI (no back, spine or bleed):

```bash
python src/generate_cover.py --dpi 240 --leanpub-candidates
```

Generate all 39 KDP full wraps at 600 DPI, plus paired Leanpub exports:

```bash
python src/generate_cover.py --dpi 600 --print-candidates
```

Generate one selected KDP design/palette:

```bash
python src/generate_cover.py --dpi 600 --print-export --design encoded-data --palette terracotta-ink
```

## Output organisation

- `previews/<design>/<palette>/`: complete spread, front and back review images.
- `previews/galleries/`: comparison sheets.
- `OUTPUT/LEANPUB/<design>/<palette>/`: front-only native-ratio (1800 × 2329) and 2:3 (1800 × 2700) JPEGs.
- `OUTPUT/KDP/<design>/<palette>/`: 600-DPI lossless PNG, exact-size single-page PDF, preview JPEG.

Leanpub image dimensions are theme-dependent; check your Leanpub book's Book Cover settings before upload. The 1800 × 2700 image is available as the padded 2:3 version.

## Typography

Poppins is the intended family. Poppins TTF files were not present in this environment, so local renderings use the declared DejaVu Sans fallback. Supply the original Regular, Bold, Italic and SemiBold Poppins TTF files with `--font-dir` for typography-exact output.

## GitHub Actions CI and production artifacts

The repository includes `.github/workflows/cover-production.yml`.

- Pull requests and pushes to `main` install the pinned-compatible Python dependencies, run all unit tests, and render the complete design/palette proof matrix at 120 DPI into the runner's temporary directory.
- A push to `main` and a manual **Actions → Cover Generator CI → Run workflow** both run the production build for all 3 active designs × 13 palettes at **600 DPI**.
- Production builds download the four Poppins static TTFs and their upstream SIL Open Font License from a pinned Google Fonts repository commit. The font files are downloaded only in the runner; they are not included in the source ZIP.
- Before upload, `scripts/package_ci_output.py` validates all 39 lossless PNGs, all 39 exact-size single-page PDFs and all 78 Leanpub JPEGs. It verifies pixel dimensions, DPI metadata, PDF MediaBoxes, output counts and ZIP integrity.
- The uploaded workflow artifact is a ZIP containing only `KDP/`, `LEANPUB/`, `manifest.json` and `SHA256SUMS.txt`. It excludes previews and excludes an `OUTPUT/` directory wrapper.

The workflow artifact is the production output. It is not committed back into the source repository.

## Source-only ZIP

To create a source archive for upload to GitHub, with only code, tests, documentation, requirements and CI configuration:

```bash
python scripts/package_source.py --archive ../reliable-ai-agents-cover-generator-source.zip
```

The packager has an explicit source-file allowlist and rejects generated `OUTPUT/`, `previews/`, Python caches, images, PDFs and nested ZIPs. The project `.gitignore` also excludes generated art and local caches.

## Local production run

Install the requirements, obtain the four Poppins TTF files plus the upstream `OFL.txt`, then run:

```bash
python src/generate_cover.py --dpi 600 --font-dir /path/to/poppins --print-candidates
python scripts/package_ci_output.py --root . --archive ../reliable-ai-agents-cover-outputs-600dpi.zip
```

The KDP raster is lossless RGB PNG at 11,219 × 6,750 pixels with 600-DPI metadata. The PDF has an exact 18.698 × 11.250 inch page box. These are raster-based full-wrap designs; the PDF preserves the exact physical page size but the text/artwork is not vector content.


### Leanpub high-resolution masters

For each design and palette, the 600-DPI production build writes three front-only files under `OUTPUT/LEANPUB`: a native 5100x6600 PNG (8.5x11 in at 600 PPI), a padded 5100x7650 PNG (2:3 at 600 PPI), and an 1800x2700 JPEG for Leanpub's Upload writing mode. The PNG masters are lossless; the smaller JPEG is derived from the padded master.
