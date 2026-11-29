# Change log — 2026-11-29

## Logo removal and encoded-data clipping fix

- Removed the prickly-pear logo from every cover rendering path.
- Removed logo placement variants and deleted the logo asset directory.
- Kept `HAYTHEM ABER` as the text author credit.
- Reworked encoded-data `01`/`10` rendering to measure actual glyph bounds and fit them within safe panel rectangles.
- Inset binary/hex data columns inside trim-safe areas to avoid accidental clipping at panel boundaries.
- Regenerated all 39 design/palette cover previews and all 78 Leanpub front-only JPEGs across three designs and 13 palettes.
- Added no-logo tests and trim-safe binary-glyph tests.

Validation: 10/10 unit tests pass; all 78 JPEGs have expected dimensions; manifest has 39 logo-free entries.
