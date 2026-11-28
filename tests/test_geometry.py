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

    def test_all_spine_elements_share_one_centreline_and_balanced_end_padding(self):
        layout = module.LAYOUT
        fonts = module.FontLoader(None)
        spine_font = fonts.get("Bold", module.SPINE_TEXT_SIZE)
        edition = module.rotated_text_image(module.SPINE_LABEL, spine_font, module.DEFAULT_PALETTE.badge)
        author = module.rotated_text_image(module.AUTHOR, spine_font, module.DEFAULT_PALETTE.primary)

        edition_y = module.spine_end_center_y(layout, edition, "top")
        author_y = module.spine_end_center_y(layout, author, "bottom")
        title_y = (layout.bleed + (layout.canvas_h - layout.bleed)) // 2

        def visible_bounds(image, center_y):
            left, top, right, bottom = module.visible_alpha_bbox(image)
            paste_y = round(center_y - (top + bottom) / 2)
            return paste_y + top, paste_y + bottom

        edition_top, _ = visible_bounds(edition, edition_y)
        _, author_bottom = visible_bounds(author, author_y)
        top_margin = edition_top - layout.bleed
        bottom_margin = (layout.canvas_h - layout.bleed) - author_bottom

        self.assertEqual(module.SPINE_END_PADDING, 250)
        self.assertLessEqual(abs(top_margin - module.SPINE_END_PADDING), 1)
        self.assertLessEqual(abs(bottom_margin - module.SPINE_END_PADDING), 1)
        self.assertLessEqual(abs(top_margin - bottom_margin), 1)
        self.assertEqual(title_y, layout.canvas_h // 2)

        source = (SCRIPT_DIR / "generate_cover.py").read_text(encoding="utf-8")
        self.assertNotIn("spine_side_center", source)
        self.assertEqual(source.count("layout.spine_center,"), 3)

    def test_front_layout_uses_revised_title_subtitle_hierarchy_and_spacing(self):
        self.assertEqual(module.FRONT_BADGE_TOP_Y, 150)
        self.assertLess(module.SUBTITLE_START_SIZE, 195)
        self.assertEqual(module.TITLE_TO_DESCRIPTOR_GAP, 360)
        self.assertEqual(module.SUBTITLE_TO_CONTRIBUTOR_GAP, 200)
        self.assertGreater(module.TITLE_DESCRIPTOR_START_SIZE, module.BADGE_TEXT_SIZE)
        self.assertGreater(module.MAIN_TITLE_START_SIZE, 560)
        self.assertNotIn("available_h = author_y", (SCRIPT_DIR / "generate_cover.py").read_text(encoding="utf-8"))

    def test_back_cover_body_copy_is_slightly_larger(self):
        self.assertEqual(module.BACK_BODY_TEXT_SIZE, 68)
        self.assertGreater(module.BACK_BODY_TEXT_SIZE, 64)
        self.assertLess(module.BACK_BODY_TEXT_SIZE, 72)
        self.assertEqual(module.BACK_BODY_LINE_HEIGHT, 96)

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
