from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import generate_cover as gen  # noqa: E402


class CoverGeometryTests(unittest.TestCase):
    def test_user_supplied_cover_geometry_reconciles_for_both_bindings(self):
        gen.validate_geometry(120)
        gen.validate_geometry(600)

        hardcover = gen.Layout(600, "hardcover")
        self.assertEqual((hardcover.canvas_w, hardcover.canvas_h), (11705, 7450))
        self.assertEqual(hardcover.front_face_x1 - hardcover.front_face_x0, 4950)
        self.assertEqual(hardcover.back_face_x1 - hardcover.back_face_x0, 4950)
        self.assertEqual(hardcover.trim_y1 - hardcover.trim_y0, 6600)
        self.assertEqual(hardcover.spine_width_px, 860)

        paperback = gen.Layout(600, "paperback")
        self.assertEqual((paperback.canvas_w, paperback.canvas_h), (11066, 6750))
        self.assertEqual(paperback.front_face_x1 - paperback.front_face_x0, 5100)
        self.assertEqual(paperback.back_face_x1 - paperback.back_face_x0, 5100)
        self.assertEqual(paperback.trim_y1 - paperback.trim_y0, 6600)
        self.assertEqual(paperback.spine_width_px, 716)

    def test_only_circuit_design_and_three_requested_palettes_are_active(self):
        self.assertEqual(set(gen.DESIGNS), {"circuit"})
        self.assertEqual(
            gen.PRODUCTION_PALETTE_SLUGS,
            ("olive-parchment", "midnight", "terracotta-ink"),
        )
        self.assertEqual(set(gen.PALETTES), set(gen.PRODUCTION_PALETTE_SLUGS))
        self.assertEqual(gen.FORMAT_SLUGS, ("hardcover", "paperback"))

    def test_palette_contrast_passes_for_every_active_palette(self):
        gen.validate_palette_contrast()

    def test_barcode_zone_is_inside_back_face_and_outside_back_text_limit(self):
        for binding in gen.FORMAT_SLUGS:
            layout = gen.Layout(600, binding)
            left, top, right, bottom = layout.barcode_rect
            self.assertEqual(right - left, 1200)
            self.assertEqual(bottom - top, 720)
            self.assertGreaterEqual(left, layout.back_face_x0)
            self.assertLessEqual(right, layout.back_face_x1)
            self.assertLessEqual(bottom, layout.trim_y1)
            self.assertLess(layout.back_text_bottom_limit, top)

    def test_logo_remains_removed(self):
        self.assertFalse((ROOT / "assets" / "author-logo").exists())
        self.assertFalse(hasattr(gen, "load_logo"))
        self.assertFalse(hasattr(gen, "badge_logo_positions"))
        self.assertFalse(hasattr(gen, "footer_signature_positions"))
        self.assertFalse(hasattr(gen, "LAYOUT_VARIANTS"))

    def test_both_bindings_render_all_requested_palette_variants(self):
        fonts = gen.FontLoader(72)
        fingerprints: set[bytes] = set()
        for binding in gen.FORMAT_SLUGS:
            layout = gen.Layout(72, binding)
            for slug in gen.PRODUCTION_PALETTE_SLUGS:
                image = gen.draw_cover(fonts, gen.PALETTES[slug], "circuit", binding)
                self.assertEqual(image.size, (layout.canvas_w, layout.canvas_h))
                fingerprints.add(image.resize((24, 14)).tobytes())
                image.close()
        self.assertEqual(len(fingerprints), 6)

    def test_cover_text_is_kept_inside_the_hardcover_safe_zones(self):
        for binding in gen.FORMAT_SLUGS:
            layout = gen.Layout(600, binding)
            self.assertGreater(layout.front_safe_x0, layout.front_x0)
            self.assertLess(layout.front_safe_x1, layout.front_x1)
            self.assertGreater(layout.back_safe_x0, layout.back_x0)
            self.assertLess(layout.back_safe_x1, layout.back_x1)
            self.assertGreater(layout.safe_y0, layout.trim_y0)
            self.assertLess(layout.safe_y1, layout.trim_y1)

    def test_leanpub_exports_are_front_only_and_keep_two_valid_aspects(self):
        from PIL import Image

        front = Image.new("RGB", (5100, 6600), (12, 34, 56))
        native, padded, upload = gen.build_leanpub_images(front, (90, 80, 70))
        self.assertEqual(native.size, (5100, 6600))
        self.assertEqual(padded.size, (5100, 7650))
        self.assertEqual(upload.size, (1800, 2700))
        self.assertEqual(padded.getpixel((2550, 0)), (90, 80, 70))
        top_pad = (7650 - 6600) // 2
        self.assertEqual(padded.getpixel((2550, top_pad + 100)), (12, 34, 56))
        native.close()
        padded.close()
        upload.close()
        front.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
