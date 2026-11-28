# Reliable AI Agents — KDP Cover Generator

This repository generates a full-wrap paperback cover for:

**Reliable AI Agents: Architecture and Implementation**  
*Memory, Planning, and Recovery for Production Systems Using Java, LangChain4j, and LangGraph4j*

The design keeps the original dark technical/circuit-board direction, restores the top-anchored front-cover composition, and provides eight selectable colour palettes for review.

## Current cover composition

- Front badge: **PRODUCTION AI ENGINEERING**.
- Main title: **Reliable AI Agents**, deliberately dominant.
- Secondary title: **Architecture and Implementation**, enlarged and separated from the main title with more vertical breathing room.
- Subtitle: *Memory, Planning, and Recovery for Production Systems Using Java, LangChain4j, and LangGraph4j*. Java and both Java frameworks share one palette-specific technology accent.
- Spine: **FIRST EDITION**, **Reliable AI Agents**, and **HAYTHEM ABER** share one vertical centreline across the spine width. FIRST EDITION and the author sit at opposite ends with the same 250 px visible margin from the trimmed top and bottom edges; the book title is centred along the spine.
- Contributor: Jihen Fatnassi.
- Back cover: the supplied two-paragraph description, author biography, and **OTHER BOOKS BY THE AUTHOR**.
- Other-book listing: *Architecting AI Agent Systems*. The paperback/Amazon and digital PDF/Leanpub availability notes share one line.
- No barcode, barcode placeholder, or barcode box is drawn.

The front layout is intentionally top-anchored rather than vertically centring every element as one group. Main title, descriptor, subtitle, and contributor remain horizontally centred on the front panel. The descriptor sits closer to the main title; the subtitle is reduced from the previous draft; and the contributor line has a larger gap below the subtitle.

## Colour palette options

The default print-ready output uses **Midnight Circuit**, the current navy/cyan/gold/orange palette. Seven alternatives are included for comparison:

| # | Palette | Direction |
|---:|---|---|
| 1 | **Midnight Circuit (Current)** | Deep navy, electric cyan, antique gold, warm orange |
| 2 | **Arctic Mint** | Deep blue-green, mint, pale gold, warm amber |
| 3 | **Royal Voltage** | Dark indigo, violet, golden yellow, warm amber |
| 4 | **Emerald Forge** | Forest-black green, emerald, muted brass, warm copper |
| 5 | **Graphite Azure** | Graphite, bright azure, silver-gold, warm amber |
| 6 | **Plum Orchid** | Aubergine, orchid pink, champagne, warm coral |
| 7 | **Atlantic Coral** | Deep ocean teal, aqua, coral, warm peach |
| 8 | **Forest Copper** | Dark forest, soft lime, copper, warm amber |

Each palette changes the background, circuit pattern, title accent, badge, divider, subtitle tone, and back-cover headings/rules. Java, LangChain4j, and LangGraph4j share the selected palette's technology-accent colour.

Back-cover body copy uses 68 px type with 96 px line spacing, a small increase from the previous 64 px draft.

The generated comparison files are:

- `dist/palette-gallery.jpg` — front-cover-only comparison of all eight palettes.
- `dist/palette-full-wrap-gallery.jpg` — complete back/spine/front comparison of all eight palettes.
- `dist/palette-previews/<palette>.jpg` — individual full-wrap preview for each palette.

The full-resolution print PDF/PNG default to Midnight Circuit. Select another palette with `--palette <slug>` to make that palette the print-ready output.

## KDP dimensions used

All measurements are taken from the dimensions supplied for this project:

| Item | Inches |
|---|---:|
| Trim size (back and front) | 8.5 × 11.0 |
| Spine width | 1.448 |
| Bleed | 0.125 on each outside edge |
| Full spread | **18.698 × 11.250** |
| Raster resolution | 600 DPI |

The full-wrap PNG is rasterized at 600 DPI (11,219 × 6,750 px). The PDF page uses the exact supplied physical dimensions of 18.698 × 11.250 inches. The supplied spine width is treated as authoritative; before uploading, confirm it still matches the final interior page count and paper choice in the KDP cover calculator.

## Generated files

The default build writes:

- `dist/reliable-ai-agents-cover.pdf` — full-wrap PDF at the exact physical page size.
- `dist/reliable-ai-agents-cover.png` — full-resolution 600-DPI image.
- `dist/reliable-ai-agents-cover-preview.jpg` — full-wrap preview.

The all-palettes build also writes the two comparison galleries and eight individual palette previews listed above.

## Run locally

Python 3.12 is used in CI. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Download the Poppins TTF files to a local build directory (the font binaries are intentionally not committed):

```bash
python scripts/download_fonts.py --output-dir .build/fonts
```

Generate the default print files and all eight palette previews:

```bash
python scripts/generate_cover.py \
  --font-dir .build/fonts \
  --output-dir dist \
  --stem reliable-ai-agents-cover \
  --palette midnight-circuit \
  --all-palette-previews
```

Generate a print-ready cover with a different palette by changing `--palette`, for example:

```bash
python scripts/generate_cover.py --font-dir .build/fonts --palette arctic-mint
```

If Poppins is unavailable, the script uses an installed DejaVu Sans or Lato fallback. The GitHub Actions workflow downloads the pinned Poppins files before rendering.

Run print-dimension checks and tests:

```bash
python scripts/generate_cover.py --check-only
python -m unittest discover -s tests -v
```

## GitHub Actions

The workflow is `.github/workflows/generate-covers.yml`. On qualifying pushes, pull requests, or manual runs it:

1. Installs the pinned Python dependencies.
2. Downloads Poppins into the ephemeral runner workspace.
3. Validates the supplied trim, bleed, spine, and total-spread dimensions.
4. Runs the automated tests for the cover geometry, spine centreline alignment and matched end margins, revised title/subtitle spacing, back-cover typography, descriptions, marketplaces, and palette set.
5. Generates the default full-resolution PDF/PNG/preview plus all eight palette comparison previews.
6. Uploads the complete `dist/` folder as a 30-day GitHub Actions artifact.

Open the repository's **Actions** tab, select **Generate KDP cover**, open a successful run, and download the artifact from the run summary.

## Print-preflight note

The output is a visual cover build using the supplied KDP geometry. It does not replace final KDP template validation. In particular, confirm the spine width against the exact final interior page count and paper type before publication.
