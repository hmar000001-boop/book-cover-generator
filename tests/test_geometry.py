import sys
import unittest
from pathlib import Path
from PIL import Image, ImageDraw

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))
import generate_cover as module  # noqa: E402


class KdpGeometryTests(unittest.TestCase):
    def test_supplied_dimensions_reconcile(self):
        module.validate_print_geometry()

    def test_trim_panels_and_spine(self):
        layout = module.LAYOUT
        self.assertEqual(layout.back_width_px, 5100)
        self.assertEqual(layout.front_width_px, 5100)
        self.assertEqual(layout.spine_width_px, 869)
        self.assertEqual(layout.bleed, 75)

    def test_production_category_remains_on_front_and_edition_is_on_spine(self):
        self.assertEqual(module.BADGE_LINE, "PRODUCTION AI ENGINEERING")
        self.assertEqual(module.SPINE_LABEL, "FIRST EDITION")

    def test_old_series_and_technology_section_are_removed(self):
        self.assertFalse(hasattr(module, "SERIES_LINE"))
        source = (SCRIPT_DIR / "generate_cover.py").read_text(encoding="utf-8")
        self.assertNotIn("From LLMs to Agent Ecosystems", source)
        self.assertNotIn('"TECHNOLOGIES"', source)

    def test_author_other_book_and_marketplaces_share_two_lines(self):
        self.assertEqual(
            module.OTHER_BOOKS,
            [
                "Architecting AI Agent Systems",
                "Paperback edition on Amazon  |  Digital PDF edition on Leanpub",
            ],
        )
        fonts = module.FontLoader(None)
        image = Image.new("RGB", (20, 20))
        draw = ImageDraw.Draw(image)
        body_font = fonts.get("Regular", 64)
        availability_width = module.text_size(draw, module.OTHER_BOOKS[1], body_font)[0]
        content_width = int(module.LAYOUT.back_width_px * 0.60)
        self.assertLess(availability_width, content_width)
        image.close()

    def test_spine_lines_share_one_font_size(self):
        self.assertEqual(module.SPINE_TEXT_SIZE, 138)

    def test_spine_edition_and_author_use_equal_side_padding(self):
        layout = module.LAYOUT
        text_width = 144
        left = module.spine_side_center(layout, "left", text_width)
        right = module.spine_side_center(layout, "right", text_width)
        left_margin = left - text_width // 2 - layout.spine_x0
        right_margin = layout.spine_x1 - (right + text_width // 2)
        self.assertEqual(left_margin, module.SPINE_SIDE_PADDING)
        self.assertEqual(right_margin, module.SPINE_SIDE_PADDING)
        self.assertEqual(left_margin, right_margin)
        self.assertLess(left, layout.spine_center)
        self.assertGreater(right, layout.spine_center)

    def test_front_layout_is_restored_to_fixed_top_anchor_with_extra_title_gap(self):
        self.assertEqual(module.FRONT_BADGE_TOP_Y, 150)
        self.assertGreaterEqual(module.TITLE_TO_DESCRIPTOR_GAP, 500)
        self.assertGreater(module.TITLE_DESCRIPTOR_START_SIZE, module.BADGE_TEXT_SIZE)
        self.assertGreater(module.MAIN_TITLE_START_SIZE, 560)
        self.assertNotIn("available_h = author_y", (SCRIPT_DIR / "generate_cover.py").read_text(encoding="utf-8"))

    def test_eight_named_palettes_include_the_current_palette(self):
        self.assertEqual(len(module.PALETTES), 8)
        self.assertEqual(next(iter(module.PALETTES)), "midnight-circuit")
        self.assertEqual(module.DEFAULT_PALETTE.name, "Midnight Circuit (Current)")
        self.assertEqual(len({palette.name for palette in module.PALETTES.values()}), 8)

    def test_java_and_agent_frameworks_share_one_palette_specific_accent(self):
        for palette in module.PALETTES.values():
            runs = module.subtitle_runs_for(palette)
            self.assertEqual(len(runs), 3)
            all_runs = [run for line in runs for run in line]
            accent_colours = {
                color for text, color in all_runs
                if text in {"Java", "LangChain4j", "LangGraph4j"}
            }
            self.assertEqual(accent_colours, {palette.technology})

    def test_complete_user_description_is_present(self):
        description = " ".join(module.ABOUT_BOOK_PARAGRAPHS)
        self.assertIn("connecting a language model to a prompt and a collection of tools", description)
        self.assertIn("CoALA architecture and the mechanisms studied by Fan and Lan", description)
        self.assertIn("substantial supply-chain agent application", description)
        self.assertIn("production environments", description)

    def test_no_barcode_artwork_is_requested(self):
        source = (SCRIPT_DIR / "generate_cover.py").read_text(encoding="utf-8")
        self.assertNotIn("draw_barcode", source)


if __name__ == "__main__":
    unittest.main()
