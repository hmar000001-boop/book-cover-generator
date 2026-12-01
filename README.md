# Reliable AI Agents — Hardcover and Paperback Cover Generator

This project generates full-wrap KDP covers for both editions of *Reliable AI Agents: Architecture and Implementation*. It retains one background treatment and three coordinated colorways only:

- **Design:** Circuit
- **Colorways:** Olive & Parchment, Midnight, and Terracotta & Ink

All covers are logo-free. The author credit remains text-only as `HAYTHEM ABER`.

## Print specifications

The generator uses the measurements supplied for the 530-page editions. PDF page boxes preserve the stated overall dimensions; PNG pixel sizes are rounded to whole pixels at 600 DPI.

| Specification | Hardcover | Paperback |
|---|---:|---:|
| Interior | Premium Color, white paper | Black & White, white paper |
| Trim | 8.25 × 11 in | 8.5 × 11 in |
| Spine | 1.433 in | 1.194 in |
| Full-wrap PDF | 19.508 × 12.417 in | 18.444 × 11.250 in |
| 600-DPI PNG | 11,705 × 7,450 px | 11,066 × 6,750 px |
| Barcode area | 2.000 × 1.200 in | 2.000 × 1.200 in |

### Hardcover layout

The hardcover is a case-laminate cover, not a paperback-style bleed layout. The file includes a 15 mm outer wrap on all sides, boards 5 mm wider and 6 mm taller than the trim, and the supplied 1.433 in spine. Important text stays at least 16 mm inside the book edge and outside the 10 mm hinge region next to the spine. The lower-right back-cover barcode area is left clear; no barcode artwork is embedded.

### Paperback layout

The paperback uses 0.125 in bleed on the top, bottom, and outside edges, with the supplied 1.194 in spine. The lower-right back-cover area is kept clear for the 2 × 1.2 in barcode. No barcode artwork is embedded.

These are single-page full-wrap PDFs, with a lossless 600-DPI RGB PNG master for each option. Review the files in KDP's Print Previewer before publishing.

## Install and test

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

## Generate previews

Preview both bindings across the three colorways at 120 DPI:

```bash
python src/generate_cover.py --dpi 120 --proof-matrix
```

Preview one binding only:

```bash
python src/generate_cover.py --dpi 120 --proof-matrix --binding hardcover
python src/generate_cover.py --dpi 120 --proof-matrix --binding paperback
```

Previews are written under `previews/<binding>/circuit/<palette>/`. Each variant includes a full-wrap review image and separate front/back face crops. A three-colorway comparison sheet is written for each binding under `previews/galleries/`.

## Generate print files

Generate all six KDP choices (two bindings × three colorways) at 600 DPI:

```bash
python src/generate_cover.py --dpi 600 --print-candidates
python scripts/package_ci_output.py --root . --archive ../reliable-ai-agents-cover-outputs-600dpi.zip
```

Generate a single KDP cover:

```bash
python src/generate_cover.py --dpi 600 --print-export \
  --binding hardcover --design circuit --palette olive-parchment
```

The paperback production run also creates front-only Leanpub outputs for each active colorway. Generate those separately at 600 DPI with:

```bash
python src/generate_cover.py --dpi 600 --leanpub-candidates
```

## Output organisation

- `OUTPUT/KDP/<binding>/circuit/<palette>/`: 600-DPI PNG, exact-size single-page PDF, and review JPEG.
- `OUTPUT/LEANPUB/circuit/<palette>/`: paperback front-only native 5100 × 6600 PNG, padded 5100 × 7650 PNG, and 1800 × 2700 JPEG.
- `previews/`: review images and comparison sheets; never included in the production ZIP.

The production ZIP contains only KDP PNG/PDF files, Leanpub front files, `manifest.json`, and `SHA256SUMS.txt`. It excludes previews and the `OUTPUT/` directory wrapper.

## Typography

Poppins is the intended family. The production GitHub Actions workflow downloads the four pinned static Poppins TTF files for rendering. For a local production build, supply Regular, Bold, Italic, and SemiBold Poppins TTF files with `--font-dir`. If they are not supplied, local previews use the declared DejaVu Sans fallback and print a notice.

## GitHub Actions

The workflow runs the unit tests and renders the six-option proof matrix on pushes and pull requests. A push to `main` or a manual **Actions → Cover Generator CI → Run workflow** also:

1. Downloads the pinned Poppins font files and license into the runner.
2. Generates all six KDP full-wrap designs at 600 DPI plus the three paperback Leanpub variants.
3. Validates image pixel sizes, DPI metadata, PDF page boxes, expected output counts, and ZIP integrity.
4. Uploads the production ZIP, checksum, and manifest as a workflow artifact.

Generated covers and font files are not committed to the source repository.

## Source-only ZIP

To create a source archive for GitHub upload, without generated artwork:

```bash
python scripts/package_source.py --archive ../reliable-ai-agents-cover-generator-source.zip
```
