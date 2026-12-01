# Change log — 2026-12-01

## Dual-binding KDP generation and reduced design selection

- Added independent hardcover and paperback geometry based on the supplied 530-page measurements.
- Preserved the exact supplied full-wrap PDF dimensions for both formats.
- Added hardcover 15 mm outer wrap, enlarged board face, safe margins, and hinge exclusions.
- Kept the lower-right barcode area clear on both formats; barcode artwork is not embedded.
- Reduced the selectable design system to Circuit only.
- Reduced active colorways to Olive & Parchment, Midnight, and Terracotta & Ink.
- Added six KDP export variants: three colorways for each binding.
- Kept Leanpub front-only exports derived from the paperback trim.
- Updated tests, validation, packaging manifest, documentation, and CI production steps.

Validation: unit tests pass; both binding proof matrices render at 120 DPI.
