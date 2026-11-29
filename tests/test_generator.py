from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import generate_cover as gen  # noqa: E402


class CoverGeometryTests(unittest.TestCase):
    def test_print_dimensions_reconcile_at_preview_and_print_dpi(self):
        gen.validate_geometry(120)
        gen.validate_geometry(600)
        layout = gen.Layout(600)
        self.assertEqual((layout.canvas_w, layout.canvas_h), (11219, 6750))
        self.assertEqual(layout.back_width_px, 5100)
        self.assertEqual(layout.front_width_px, 5100)
        self.assertEqual(layout.spine_width_px, 869)

    def test_original_eight_and_five_non_blue_palettes_are_active(self):
        original = {
            "midnight-circuit", "arctic-mint", "royal-voltage", "emerald-forge",
            "graphite-azure", "plum-orchid", "atlantic-coral", "forest-copper",
        }
        added = {
            "oxblood-ivory", "terracotta-ink", "aubergine-gold", "ochre-ink", "olive-parchment",
        }
        self.assertEqual(set(gen.PRODUCTION_PALETTE_SLUGS), original | added)
        self.assertEqual(len(gen.PRODUCTION_PALETTE_SLUGS), 13)

    def test_only_three_accepted_art_directions_are_active(self):
        self.assertEqual(set(gen.DESIGNS), {"circuit", "encoded-data", "precision-material"})
        self.assertNotIn("minimal-icons", gen.DESIGNS)
        self.assertNotIn("engineering-illustration", gen.DESIGNS)
        self.assertNotIn("abstract-domain", gen.DESIGNS)

    def test_logo_is_removed_from_generator_and_project_assets(self):
        self.assertFalse((ROOT / "assets" / "author-logo").exists())
        self.assertFalse(hasattr(gen, "load_logo"))
        self.assertFalse(hasattr(gen, "badge_logo_positions"))
        self.assertFalse(hasattr(gen, "footer_signature_positions"))
        self.assertFalse(hasattr(gen, "LAYOUT_VARIANTS"))

    def test_palette_contrast_passes_for_all_thirteen_palettes(self):
        gen.validate_palette_contrast()

    def test_encoded_binary_glyph_is_drawn_within_front_trim(self):
        from PIL import Image, ImageDraw
        dpi = 120
        layout = gen.Layout(dpi)
        canvas = Image.new("RGB", (layout.canvas_w, layout.canvas_h), (20, 30, 40))
        captured = []
        real = gen.draw_fitted_text_in_rect

        def capture(draw, text, font_path, requested_size, rect, color, align="left"):
            bbox = real(draw, text, font_path, requested_size, rect, color, align)
            captured.append((text, rect, bbox))
            return bbox

        with patch.object(gen, "draw_fitted_text_in_rect", side_effect=capture):
            gen.draw_encoded_data(canvas, gen.PALETTES["midnight-circuit"], layout, gen.FontLoader(dpi))

        front_left = layout.front_x0 + layout.bleed
        front_right = layout.front_x1 - layout.bleed
        large_front = [item for item in captured if item[0] == "01"]
        self.assertEqual(len(large_front), 1)
        _, rect, bbox = large_front[0]
        self.assertGreaterEqual(bbox[0], front_left)
        self.assertLessEqual(bbox[2], front_right)
        self.assertGreaterEqual(bbox[1], layout.bleed)
        self.assertLessEqual(bbox[3], layout.canvas_h - layout.bleed)
        # The full two-glyph group must be visible, not just its first glyph.
        self.assertGreater(bbox[2] - bbox[0], gen.u(300, dpi))
        canvas.close()

    def test_contained_text_helper_shrinks_and_positions_glyph_inside_box(self):
        from PIL import Image, ImageDraw
        image = Image.new("RGB", (300, 150), (0, 0, 0))
        draw = ImageDraw.Draw(image)
        font_path = Path(gen.FALLBACKS["Regular"][0])
        rect = (40, 30, 140, 90)
        bbox = gen.draw_fitted_text_in_rect(draw, "01", font_path, 200, rect, (255,255,255), "right")
        self.assertGreaterEqual(bbox[0], rect[0])
        self.assertGreaterEqual(bbox[1], rect[1])
        self.assertLessEqual(bbox[2], rect[2])
        self.assertLessEqual(bbox[3], rect[3])
        image.close()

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
        native.close(); padded.close(); upload.close(); front.close()

    def test_leanpub_direct_export_uses_logo_free_paths(self):
        from tempfile import TemporaryDirectory
        from PIL import Image
        dpi = 600
        layout = gen.Layout(dpi)
        source = Image.new("RGB", (round(gen.PAGE_W_IN*dpi), round(gen.PAGE_H_IN*dpi)), (18,31,45))
        with TemporaryDirectory() as temp:
            native_path, padded_path, upload_path = gen.save_leanpub_exports(
                source, Path(temp), "circuit", gen.PALETTES["midnight-circuit"], source_dpi=dpi
            )
            self.assertIn("LEANPUB/circuit/midnight-circuit", str(native_path))
            self.assertTrue(native_path.is_file() and padded_path.is_file() and upload_path.is_file())
            with Image.open(native_path) as native:
                self.assertEqual(native.size, (5100,6600))
                self.assertAlmostEqual(native.info["dpi"][0], 600, delta=1)
            with Image.open(padded_path) as padded:
                self.assertEqual(padded.size, (5100,7650))
            with Image.open(upload_path) as upload:
                self.assertEqual(upload.size, (1800,2700))
        source.close()

    def test_all_active_designs_render_without_logo(self):
        fonts = gen.FontLoader(72)
        fingerprints = set()
        for design in gen.DESIGNS:
            image = gen.draw_cover(fonts, gen.PALETTES["midnight-circuit"], design)
            self.assertEqual(image.size, (1346,810))
            fingerprints.add(image.resize((24,14)).tobytes())
            image.close()
        self.assertEqual(len(fingerprints), len(gen.DESIGNS))


if __name__ == "__main__":
    unittest.main(verbosity=2)
