#!/usr/bin/env python3
"""Generate a full-wrap KDP cover for Reliable AI Agents.

The page dimensions and spine width are taken directly from the dimensions
provided for this project. The PDF page uses the exact inch dimensions;
the accompanying PNG is rasterized at 600 DPI.
"""

from __future__ import annotations

import argparse
import math
import os
import random
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas as rl_canvas


# ---------------------------------------------------------------------------
# KDP PRINT SPECIFICATION (user-supplied)
# ---------------------------------------------------------------------------
DPI = 600
TRIM_W_IN = 8.5
TRIM_H_IN = 11.0
SPINE_W_IN = 1.448
BLEED_IN = 0.125
PAGE_W_IN = 18.698
PAGE_H_IN = 11.250

# Round raster dimensions to whole pixels. The PDF itself remains exact.
CANVAS_W = round(PAGE_W_IN * DPI)  # 11,219 px
CANVAS_H = round(PAGE_H_IN * DPI)  # 6,750 px
BLEED = round(BLEED_IN * DPI)      # 75 px
BACK_X0 = BLEED
BACK_X1 = round((BLEED_IN + TRIM_W_IN) * DPI)
SPINE_X0 = BACK_X1
SPINE_X1 = round((BLEED_IN + TRIM_W_IN + SPINE_W_IN) * DPI)
FRONT_X0 = SPINE_X1
FRONT_X1 = CANVAS_W - BLEED
TRIM_Y0 = BLEED
TRIM_Y1 = CANVAS_H - BLEED


@dataclass(frozen=True)
class Layout:
    canvas_w: int = CANVAS_W
    canvas_h: int = CANVAS_H
    back_x0: int = BACK_X0
    back_x1: int = BACK_X1
    spine_x0: int = SPINE_X0
    spine_x1: int = SPINE_X1
    front_x0: int = FRONT_X0
    front_x1: int = FRONT_X1
    bleed: int = BLEED

    @property
    def spine_center(self) -> int:
        return (self.spine_x0 + self.spine_x1) // 2

    @property
    def front_center(self) -> int:
        return (self.front_x0 + self.front_x1) // 2

    @property
    def back_width_px(self) -> int:
        return self.back_x1 - self.back_x0

    @property
    def spine_width_px(self) -> int:
        return self.spine_x1 - self.spine_x0

    @property
    def front_width_px(self) -> int:
        return self.front_x1 - self.front_x0


LAYOUT = Layout()


# ---------------------------------------------------------------------------
# COLOR PALETTES
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Palette:
    slug: str
    name: str
    background: tuple[int, int, int]
    circuit: tuple[int, int, int]
    primary: tuple[int, int, int]
    white: tuple[int, int, int]
    badge: tuple[int, int, int]
    badge_text: tuple[int, int, int]
    rule: tuple[int, int, int]
    subtitle: tuple[int, int, int]
    back_rule: tuple[int, int, int]
    back_heading: tuple[int, int, int]
    technology: tuple[int, int, int]


PALETTES = {
    "midnight-circuit": Palette(
        "midnight-circuit", "Midnight Circuit (Current)",
        (10, 24, 48), (0, 80, 160), (0, 210, 230), (245, 248, 252),
        (200, 160, 50), (15, 35, 65), (180, 140, 40), (200, 220, 240),
        (0, 153, 235), (200, 160, 60), (245, 165, 75),
    ),
    "arctic-mint": Palette(
        "arctic-mint", "Arctic Mint",
        (8, 28, 40), (22, 91, 112), (83, 224, 202), (241, 249, 248),
        (223, 187, 102), (17, 39, 49), (204, 164, 83), (202, 229, 232),
        (57, 174, 173), (229, 197, 125), (255, 173, 99),
    ),
    "royal-voltage": Palette(
        "royal-voltage", "Royal Voltage",
        (18, 19, 48), (57, 62, 132), (151, 130, 255), (247, 246, 255),
        (245, 190, 84), (34, 28, 70), (218, 171, 76), (216, 215, 242),
        (111, 111, 213), (245, 196, 102), (255, 177, 111),
    ),
    "emerald-forge": Palette(
        "emerald-forge", "Emerald Forge",
        (13, 31, 28), (28, 103, 82), (79, 211, 154), (242, 249, 243),
        (205, 171, 102), (28, 43, 36), (184, 148, 82), (211, 231, 217),
        (65, 157, 123), (216, 184, 117), (255, 179, 112),
    ),
    "graphite-azure": Palette(
        "graphite-azure", "Graphite Azure",
        (24, 29, 41), (54, 78, 116), (91, 181, 255), (246, 248, 251),
        (202, 170, 105), (34, 42, 56), (184, 148, 83), (211, 225, 239),
        (79, 139, 196), (220, 190, 132), (255, 177, 104),
    ),
    "plum-orchid": Palette(
        "plum-orchid", "Plum Orchid",
        (34, 21, 40), (111, 61, 109), (225, 137, 202), (251, 245, 251),
        (218, 177, 107), (54, 32, 53), (192, 143, 99), (235, 216, 234),
        (170, 103, 166), (224, 186, 119), (255, 180, 119),
    ),
    "atlantic-coral": Palette(
        "atlantic-coral", "Atlantic Coral",
        (7, 31, 42), (18, 99, 119), (70, 211, 210), (241, 249, 249),
        (224, 157, 111), (33, 38, 45), (207, 137, 94), (205, 228, 232),
        (54, 154, 168), (228, 174, 126), (255, 174, 113),
    ),
    "forest-copper": Palette(
        "forest-copper", "Forest Copper",
        (20, 37, 29), (67, 98, 72), (190, 218, 133), (246, 248, 237),
        (205, 151, 91), (34, 47, 34), (180, 125, 70), (222, 231, 207),
        (120, 159, 102), (217, 170, 112), (247, 178, 111),
    ),
}

DEFAULT_PALETTE = PALETTES["midnight-circuit"]
# Compatibility aliases for tests and downstream scripts; rendering uses the
# selected Palette object so all surfaces change together.
JAVA_ACCENT = DEFAULT_PALETTE.technology
LANGCHAIN_ACCENT = JAVA_ACCENT
LANGGRAPH_ACCENT = JAVA_ACCENT

# Typography and placement. The cover returns to a fixed, top-anchored layout;
# the title/subtitle hierarchy is spaced manually rather than globally centred.
BADGE_TEXT_SIZE = 138
SPINE_TEXT_SIZE = 138
MAIN_TITLE_START_SIZE = 720
TITLE_DESCRIPTOR_START_SIZE = 188
SUBTITLE_START_SIZE = 165
FRONT_BADGE_TOP_Y = 150
BADGE_TO_TITLE_GAP = 760
TITLE_TO_DESCRIPTOR_GAP = 360
DESCRIPTOR_TO_SUBTITLE_GAP = 230
SUBTITLE_TO_CONTRIBUTOR_GAP = 200
SPINE_END_PADDING = 250
BACK_BODY_TEXT_SIZE = 68
BACK_BODY_LINE_HEIGHT = 96

FONT_FILES = {
    "Regular": "Poppins-Regular.ttf",
    "Bold": "Poppins-Bold.ttf",
    "Italic": "Poppins-Italic.ttf",
    "SemiBold": "Poppins-SemiBold.ttf",
}

FALLBACK_FONT_FILES = {
    "Regular": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/lato/Lato-Regular.ttf",
    ],
    "Bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/lato/Lato-Bold.ttf",
    ],
    "Italic": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
        "/usr/share/fonts/truetype/lato/Lato-Italic.ttf",
    ],
    "SemiBold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/lato/Lato-Semibold.ttf",
    ],
}


class FontLoader:
    def __init__(self, font_dir: Path | None):
        self.font_dir = font_dir
        self._cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}
        self.fallback_used = False

    def get(self, style: str, size: int) -> ImageFont.FreeTypeFont:
        key = (style, size)
        if key in self._cache:
            return self._cache[key]

        candidates: list[Path] = []
        if self.font_dir:
            candidates.append(self.font_dir / FONT_FILES[style])
        candidates.extend(Path(p) for p in FALLBACK_FONT_FILES[style])

        for candidate in candidates:
            if candidate.is_file():
                try:
                    font = ImageFont.truetype(str(candidate), size)
                    if self.font_dir is None or candidate.parent != self.font_dir:
                        self.fallback_used = True
                    self._cache[key] = font
                    return font
                except OSError:
                    continue

        raise FileNotFoundError(
            f"No usable {style} font found. Expected {FONT_FILES[style]} in "
            f"{self.font_dir or '<font-dir>'} or a supported system fallback."
        )


# ---------------------------------------------------------------------------
# TYPOGRAPHY / DRAW HELPERS
# ---------------------------------------------------------------------------
def text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0], box[3] - box[1]


def center_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    y: int,
    color: tuple[int, int, int],
    center_x: int,
) -> None:
    box = draw.textbbox((0, 0), text, font=font)
    x = center_x - (box[2] - box[0]) // 2 - box[0]
    draw.text((x, y - box[1]), text, font=font, fill=color)


def draw_centered_rich_line(
    draw: ImageDraw.ImageDraw,
    runs: Iterable[tuple[str, tuple[int, int, int]]],
    font: ImageFont.FreeTypeFont,
    y: int,
    center_x: int,
) -> None:
    """Draw a centred line composed of independently coloured text runs."""
    measured_runs = [(text, color, text_size(draw, text, font)[0]) for text, color in runs]
    total_width = sum(width for _, _, width in measured_runs)
    full_line = "".join(text for text, _ in runs)
    full_line_box = draw.textbbox((0, 0), full_line, font=font)
    text_y = y - full_line_box[1]
    x = center_x - total_width // 2
    for text, color, width in measured_runs:
        box = draw.textbbox((0, 0), text, font=font)
        # Use one shared line baseline for every run. Aligning each run by its
        # own top bound would lift punctuation such as commas into apostrophes.
        draw.text((x - box[0], text_y), text, font=font, fill=color)
        x += width


def wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
) -> list[str]:
    lines: list[str] = []
    current: list[str] = []
    for word in text.split():
        candidate = " ".join(current + [word])
        if current and text_size(draw, candidate, font)[0] > max_width:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    return lines


def fit_font_to_width(
    draw: ImageDraw.ImageDraw,
    fonts: FontLoader,
    text: str,
    target_w: int,
    start_size: int = 520,
    min_size: int = 100,
) -> tuple[ImageFont.FreeTypeFont, int]:
    for size in range(start_size, min_size - 1, -4):
        font = fonts.get("Bold", size)
        if text_size(draw, text, font)[0] <= target_w:
            return font, size
    return fonts.get("Bold", min_size), min_size


def rotated_text_image(
    text: str,
    font: ImageFont.FreeTypeFont,
    color: tuple[int, int, int],
) -> Image.Image:
    """Build a tightly cropped rotated text image for precise spine alignment."""
    measure = ImageDraw.Draw(Image.new("L", (1, 1)))
    box = measure.textbbox((0, 0), text, font=font)
    text_w, text_h = box[2] - box[0], box[3] - box[1]
    pad_x, pad_y = 24, 22
    temp = Image.new("RGBA", (max(1, text_w + 2 * pad_x), max(1, text_h + 2 * pad_y)), (0, 0, 0, 0))
    td = ImageDraw.Draw(temp)
    td.text((pad_x - box[0], pad_y - box[1]), text, font=font, fill=color)
    return temp.rotate(-90, expand=True, resample=Image.Resampling.BICUBIC)


def visible_alpha_bbox(image: Image.Image) -> tuple[int, int, int, int]:
    """Return the visible glyph bounds, excluding transparent rotation padding."""
    bbox = image.getchannel("A").getbbox()
    if bbox is None:
        raise ValueError("Rotated text image contains no visible glyphs")
    return bbox


def draw_rotated_text(
    img: Image.Image,
    text: str,
    font: ImageFont.FreeTypeFont,
    color: tuple[int, int, int],
    center_x: int,
    center_y: int,
) -> tuple[int, int]:
    """Place rotated text by its visible glyph bounds, not transparent padding."""
    rotated = rotated_text_image(text, font, color)
    left, top, right, bottom = visible_alpha_bbox(rotated)
    visible_center_x = (left + right) / 2
    visible_center_y = (top + bottom) / 2
    paste_x = round(center_x - visible_center_x)
    paste_y = round(center_y - visible_center_y)
    img.paste(rotated, (paste_x, paste_y), rotated)
    return right - left, bottom - top


def spine_end_center_y(
    layout: Layout,
    rotated_image: Image.Image,
    end: str,
    padding: int = SPINE_END_PADDING,
) -> int:
    """Place a spine label with a specified visible margin from a trimmed end."""
    _, top, _, bottom = visible_alpha_bbox(rotated_image)
    visible_height = bottom - top
    trim_top = layout.bleed
    trim_bottom = layout.canvas_h - layout.bleed
    if end == "top":
        return round(trim_top + padding + visible_height / 2)
    if end == "bottom":
        return round(trim_bottom - padding - visible_height / 2)
    raise ValueError("end must be 'top' or 'bottom'")


def draw_circuit(
    draw: ImageDraw.ImageDraw,
    x0: int,
    x1: int,
    height: int,
    seed: int,
    line_color: tuple[int, int, int],
) -> None:
    """Draw the existing circuit motif deterministically in a vertical band."""
    rng = random.Random(seed)
    width = x1 - x0
    if width < 100:
        return
    line_width = 4

    for _ in range(10):
        tx = x0 + rng.randint(20, max(20, width - 20))
        y = rng.randint(-100, 300)
        while y < height + 100:
            segment = rng.randint(80, 500)
            draw.line([(tx, y), (tx, min(y + segment, height + 100))], fill=line_color, width=line_width)
            y += segment + rng.randint(10, 80)
            if rng.random() > 0.35:
                direction = 1 if tx < (x0 + x1) // 2 else -1
                max_branch = max(50, min(280, width // 2))
                branch_len = rng.randint(50, max_branch) * direction
                branch_y = y - rng.randint(5, 40)
                end_x = tx + branch_len
                draw.line([(tx, branch_y), (end_x, branch_y)], fill=line_color, width=line_width)
                draw.ellipse([end_x - 7, branch_y - 7, end_x + 7, branch_y + 7], fill=line_color)
                if rng.random() > 0.5:
                    vertical_len = rng.randint(40, 200) * rng.choice([-1, 1])
                    draw.line([(end_x, branch_y), (end_x, branch_y + vertical_len)], fill=line_color, width=line_width)

    for _ in range(22):
        bx = x0 + rng.randint(10, max(10, width - 90))
        by = rng.randint(50, height - 80)
        bw = rng.randint(35, 90)
        bh = rng.randint(18, 40)
        draw.rectangle([bx, by, bx + bw, by + bh], outline=line_color, width=3)
        for px in (bx - 15, bx + bw + 15):
            edge_x = bx if px < bx else bx + bw
            draw.line([(edge_x, by + bh // 2), (px, by + bh // 2)], fill=line_color, width=3)

    for _ in range(35):
        nx = x0 + rng.randint(0, width)
        ny = rng.randint(0, height)
        radius = rng.choice([5, 7, 9])
        draw.ellipse([nx - radius, ny - radius, nx + radius, ny + radius], outline=line_color, width=3)


# ---------------------------------------------------------------------------
# COVER CONTENT
# ---------------------------------------------------------------------------
BOOK_TITLE = "Reliable AI Agents: Architecture and Implementation"
SPINE_TITLE = "Reliable AI Agents"
AUTHOR = "HAYTHEM ABER"
CONTRIBUTOR = "Jihen Fatnassi"
BADGE_LINE = "PRODUCTION AI ENGINEERING"
SPINE_LABEL = "FIRST EDITION"

# The core title is deliberately dominant. The descriptor is a separate,
# smaller line so it cannot force the main title to shrink to the same size.
MAIN_TITLE_LINES = (
    "Reliable AI",
    "Agents",
)
TITLE_DESCRIPTOR = "Architecture and Implementation"
SUBTITLE_LINES = (
    "Memory, Planning, and Recovery for",
    "Production Systems Using Java,",
    "LangChain4j, and LangGraph4j",
)
def subtitle_runs_for(palette: Palette) -> tuple[tuple[tuple[str, tuple[int, int, int]], ...], ...]:
    """Build the subtitle with one shared accent for Java and both frameworks."""
    return (
        (("Memory, Planning, and Recovery for", palette.subtitle),),
        (("Production Systems Using ", palette.subtitle), ("Java", palette.technology), (",", palette.subtitle)),
        (("LangChain4j", palette.technology), (", and ", palette.subtitle), ("LangGraph4j", palette.technology)),
    )


SUBTITLE_RUNS = subtitle_runs_for(DEFAULT_PALETTE)

ABOUT_BOOK_PARAGRAPHS = [
    (
        "Building reliable AI agents for production requires much more than "
        "connecting a language model to a prompt and a collection of tools. "
        "It demands a carefully designed architecture for memory, reasoning, "
        "planning, action, control, and recovery. This book takes you inside "
        "the engineering of stateful cognitive agents, connecting the CoALA "
        "architecture and the mechanisms studied by Fan and Lan to practical "
        "software design. You will explore how working, episodic, semantic, "
        "and procedural memory support agent behavior; how decision procedures "
        "guide planning; and how authority, resource constraints, persistence, "
        "and feedback shape the execution of complex agent workflows."
    ),
    (
        "Using Java, LangChain4j, and LangGraph4j, the book develops these "
        "ideas through a substantial supply-chain agent application. You will "
        "examine how cognitive mechanisms and decision algorithms are "
        "implemented separately from workflow orchestration, and how they "
        "work together across retrieval, planning, approval, execution, "
        "observation, learning, and recovery. The simulated supply-chain "
        "environment provides a concrete setting for exploring business "
        "constraints, durable state, failure handling, testing, and "
        "traceability. Whether you are an experienced Java developer or an "
        "engineer moving into agentic systems, this book will help you move "
        "beyond experimental LLM workflows toward disciplined engineering "
        "practices for building more reliable AI agents intended for "
        "production environments."
    ),
]

ABOUT_AUTHOR_PARAGRAPHS = [
    "Haythem Aber is a Tunisian software engineer based in Canada with over a decade of experience architecting production-grade systems. Having engaged with agentic AI since its earliest stages, he has explored the technology from the ground floor, moving beyond theory into hands-on implementation.",
    "Haythem's perspective is defined by a core engineering conviction: the architectural rigors required to maintain a distributed system in production are the same ones that determine the success of an agent ecosystem. By applying this engineering-first lens, he bridges the gap between emerging AI capabilities and the stability required for enterprise-scale software.",
]

OTHER_BOOKS = [
    "Architecting AI Agent Systems",
    "Paperback edition on Amazon  |  Digital PDF edition on Leanpub",
]


def draw_cover(fonts: FontLoader, palette: Palette = DEFAULT_PALETTE) -> Image.Image:
    layout = LAYOUT
    img = Image.new("RGB", (layout.canvas_w, layout.canvas_h), palette.background)
    draw = ImageDraw.Draw(img)

    # Existing circuit motif: restrained strips at the outside edges and around the spine.
    draw_circuit(draw, layout.front_x0, min(layout.front_x0 + 750, layout.front_x1), layout.canvas_h, seed=1, line_color=palette.circuit)
    draw_circuit(draw, max(layout.front_x1 - 750, layout.front_x0), layout.front_x1, layout.canvas_h, seed=2, line_color=palette.circuit)
    draw_circuit(draw, layout.back_x0, min(layout.back_x0 + 600, layout.back_x1), layout.canvas_h, seed=3, line_color=palette.circuit)
    draw_circuit(draw, max(layout.spine_x0 - 600, layout.back_x0), layout.spine_x0, layout.canvas_h, seed=4, line_color=palette.circuit)

    # Spine boundaries.
    spine_divider = tuple(max(0, int(component * 0.72)) for component in palette.circuit)
    draw.rectangle([layout.spine_x0, 0, layout.spine_x0 + 4, layout.canvas_h], fill=spine_divider)
    draw.rectangle([layout.spine_x1 - 4, 0, layout.spine_x1, layout.canvas_h], fill=spine_divider)

    # Spine typography uses one shared centreline across the spine width.
    # FIRST EDITION and the author sit at opposite ends with identical visible
    # margins from the trimmed top and bottom edges; the book title is centred.
    spine_font = fonts.get("Bold", SPINE_TEXT_SIZE)
    edition_image = rotated_text_image(SPINE_LABEL, spine_font, palette.badge)
    author_image = rotated_text_image(AUTHOR, spine_font, palette.primary)
    edition_y = spine_end_center_y(layout, edition_image, "top")
    title_y = (layout.bleed + (layout.canvas_h - layout.bleed)) // 2
    author_y_spine = spine_end_center_y(layout, author_image, "bottom")
    draw_rotated_text(img, SPINE_LABEL, spine_font, palette.badge, layout.spine_center, edition_y)
    draw_rotated_text(img, SPINE_TITLE, spine_font, palette.white, layout.spine_center, title_y)
    draw_rotated_text(img, AUTHOR, spine_font, palette.primary, layout.spine_center, author_y_spine)

    # Front cover layout. The original anchored hierarchy is retained; text is
    # horizontally centred, but the full composition is not vertically centred.
    front_cx = layout.front_center
    front_w = layout.front_width_px
    title_target_w = int(front_w * 0.90)

    badge_font = fonts.get("Bold", BADGE_TEXT_SIZE)
    badge_w, badge_h = text_size(draw, BADGE_LINE, badge_font)
    pill_pad_x, pill_pad_y = 78, 32
    pill_w = badge_w + pill_pad_x * 2
    pill_h = badge_h + pill_pad_y * 2 + 8
    pill_x = front_cx - pill_w // 2

    main_title_size = min(
        fit_font_to_width(draw, fonts, line, title_target_w, start_size=MAIN_TITLE_START_SIZE)[1]
        for line in MAIN_TITLE_LINES
    )
    main_title_font = fonts.get("Bold", main_title_size)
    main_title_heights = [text_size(draw, line, main_title_font)[1] for line in MAIN_TITLE_LINES]
    main_title_gap = int(main_title_size * 0.20)
    title_block_h = sum(main_title_heights) + main_title_gap

    descriptor_size = fit_font_to_width(
        draw, fonts, TITLE_DESCRIPTOR, int(front_w * 0.88),
        start_size=TITLE_DESCRIPTOR_START_SIZE, min_size=120
    )[1]
    descriptor_font = fonts.get("Bold", descriptor_size)
    descriptor_h = text_size(draw, TITLE_DESCRIPTOR, descriptor_font)[1]

    subtitle_size = fit_font_to_width(
        draw, fonts, max(SUBTITLE_LINES, key=len), int(front_w * 0.90),
        start_size=SUBTITLE_START_SIZE, min_size=150
    )[1]
    subtitle_font = fonts.get("SemiBold", subtitle_size)
    subtitle_line_h = max(text_size(draw, line, subtitle_font)[1] for line in SUBTITLE_LINES)
    subtitle_gap = 48
    subtitle_block_h = 3 * subtitle_line_h + 2 * subtitle_gap

    # Contributor line retained from the supplied layout/content.
    contributor_label = "with contributions by "
    label_font = fonts.get("Regular", 78)
    name_font = fonts.get("Bold", 78)
    label_w, label_h = text_size(draw, contributor_label, label_font)
    name_w, name_h = text_size(draw, CONTRIBUTOR, name_font)
    contributor_h = max(label_h, name_h)

    # Restore the earlier top-anchored composition: the badge remains near the
    # top, while generous fixed gaps create a deliberate title/subtitle rhythm.
    author_font = fonts.get("Bold", 116)
    author_w, _ = text_size(draw, AUTHOR, author_font)
    author_y = layout.canvas_h - layout.bleed - 500
    pill_y = FRONT_BADGE_TOP_Y

    draw.rounded_rectangle([pill_x, pill_y, pill_x + pill_w, pill_y + pill_h], radius=22, fill=palette.badge)
    center_text(draw, BADGE_LINE, badge_font, pill_y + (pill_h - badge_h) // 2, palette.badge_text, front_cx)

    main_title_y = pill_y + pill_h + BADGE_TO_TITLE_GAP
    main_title_ys = [main_title_y, main_title_y + main_title_heights[0] + main_title_gap]
    for idx, (line, y) in enumerate(zip(MAIN_TITLE_LINES, main_title_ys)):
        center_text(draw, line, main_title_font, y, palette.white if idx == 0 else palette.primary, front_cx)
    main_title_bottom = main_title_ys[-1] + main_title_heights[-1]

    descriptor_y = main_title_bottom + TITLE_TO_DESCRIPTOR_GAP
    center_text(draw, TITLE_DESCRIPTOR, descriptor_font, descriptor_y, palette.white, front_cx)
    descriptor_bottom = descriptor_y + descriptor_h

    subtitle_y = descriptor_bottom + DESCRIPTOR_TO_SUBTITLE_GAP
    palette_subtitle_runs = subtitle_runs_for(palette)
    for i, runs in enumerate(palette_subtitle_runs):
        draw_centered_rich_line(
            draw, runs, subtitle_font,
            subtitle_y + i * (subtitle_line_h + subtitle_gap), front_cx
        )
    subtitle_bottom = subtitle_y + subtitle_block_h

    # Gold separator between the descriptor and subtitle block.
    rule_y = (descriptor_bottom + subtitle_y) // 2 - 8
    draw.rectangle([front_cx - 280, rule_y, front_cx + 280, rule_y + 16], fill=palette.rule)

    contributor_y = subtitle_bottom + SUBTITLE_TO_CONTRIBUTOR_GAP
    contributor_x = front_cx - (label_w + name_w) // 2
    draw.text((contributor_x, contributor_y), contributor_label, font=label_font, fill=palette.subtitle)
    draw.text((contributor_x + label_w, contributor_y), CONTRIBUTOR, font=name_font, fill=palette.primary)

    # Author at the bottom, inside the trim-safe area.
    draw.text((front_cx - author_w // 2, author_y), AUTHOR, font=author_font, fill=palette.primary)

    # Back cover: description, author biography, and the author's other book.
    content_w = int(layout.back_width_px * 0.60)
    content_x0 = layout.back_x0 + (layout.back_width_px - content_w) // 2
    content_x1 = content_x0 + content_w
    label_font = fonts.get("Bold", 86)
    body_font = fonts.get("Regular", BACK_BODY_TEXT_SIZE)
    line_h = BACK_BODY_LINE_HEIGHT
    label_h = 72
    rule_h = 5
    gap_after_label = 45
    gap_after_rule = 40
    zone_gap = 112

    def draw_zone(y: int, label: str, lines: Iterable[str]) -> int:
        draw.text((content_x0, y), label, font=label_font, fill=palette.back_heading)
        y += label_h + gap_after_label
        draw.rectangle([content_x0, y, content_x1, y + rule_h], fill=palette.back_rule)
        y += rule_h + gap_after_rule
        for line in lines:
            if line:
                draw.text((content_x0, y), line, font=body_font, fill=palette.white)
            y += line_h
        return y

    def separate_zone(y: int) -> int:
        y += zone_gap
        separator = tuple(max(0, int(component * 0.62)) for component in palette.circuit)
        draw.rectangle([content_x0, y, content_x1, y + 2], fill=separator)
        return y + 2 + zone_gap

    def paragraph_lines(paragraphs: list[str]) -> list[str]:
        lines: list[str] = []
        for idx, paragraph in enumerate(paragraphs):
            lines.extend(wrap_text(draw, paragraph, body_font, content_w))
            if idx < len(paragraphs) - 1:
                lines.append("")
        return lines

    about_lines = paragraph_lines(ABOUT_BOOK_PARAGRAPHS)
    bio_lines = paragraph_lines(ABOUT_AUTHOR_PARAGRAPHS)
    other_book_lines = paragraph_lines(OTHER_BOOKS)

    back_y = layout.bleed + 285
    back_y = draw_zone(back_y, "ABOUT THIS BOOK", about_lines)
    back_y = separate_zone(back_y)
    back_y = draw_zone(back_y, "ABOUT THE AUTHOR", bio_lines)
    back_y = separate_zone(back_y)
    back_y = draw_zone(back_y, "OTHER BOOKS BY THE AUTHOR", other_book_lines)

    # Helpful internal diagnostic in CI logs.
    print(f"Canvas: {layout.canvas_w} x {layout.canvas_h} px at {DPI} DPI")
    print(f"Back / spine / front widths: {layout.back_width_px} / {layout.spine_width_px} / {layout.front_width_px} px")
    print(f"Spine edition label: {SPINE_LABEL}")
    print(f"Palette: {palette.name}")
    print(f"Front main title font: {main_title_size}px; descriptor font: {descriptor_size}px; subtitle font: {subtitle_size}px")
    print(f"Front top-anchored stack: badge y={pill_y}; title y={main_title_y}; descriptor y={descriptor_y}; subtitle y={subtitle_y}")
    print(f"Front stack bottom: {contributor_y + contributor_h}px; author y={author_y}px")
    print(f"Back-cover content bottom: {back_y}px (trim bottom: {layout.canvas_h - layout.bleed}px)")

    if back_y > layout.canvas_h - layout.bleed - 100:
        raise RuntimeError("Back-cover text exceeds the trim-safe area; reduce text or adjust typography.")
    if subtitle_bottom > contributor_y:
        raise RuntimeError("Front subtitle overlaps the contributor line.")
    if contributor_y + contributor_h > author_y - 300:
        raise RuntimeError("Front contributor line is too close to the author area.")
    if pill_y < layout.bleed:
        raise RuntimeError("Front badge enters the top bleed area.")

    return img


# ---------------------------------------------------------------------------
# EXPORT / PREFLIGHT
# ---------------------------------------------------------------------------
def save_outputs(img: Image.Image, output_dir: Path, stem: str) -> tuple[Path, Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    png_path = output_dir / f"{stem}.png"
    pdf_path = output_dir / f"{stem}.pdf"
    preview_path = output_dir / f"{stem}-preview.jpg"

    img.save(png_path, format="PNG", dpi=(DPI, DPI), optimize=True)

    # Exact KDP physical page size (inches x 72 points), independent of raster rounding.
    page_w_pt = PAGE_W_IN * 72
    page_h_pt = PAGE_H_IN * 72
    pdf = rl_canvas.Canvas(str(pdf_path), pagesize=(page_w_pt, page_h_pt), pageCompression=1)
    pdf.setTitle(BOOK_TITLE)
    pdf.setAuthor(AUTHOR)
    pdf.setSubject("Full-wrap KDP paperback cover; no barcode artwork included")
    pdf.drawImage(ImageReader(img), 0, 0, width=page_w_pt, height=page_h_pt, preserveAspectRatio=False, mask="auto")
    pdf.showPage()
    pdf.save()

    # Convenient screen preview; the print PNG/PDF above remain full resolution.
    preview = img.copy()
    preview.thumbnail((2800, 1700), Image.Resampling.LANCZOS)
    preview.save(preview_path, format="JPEG", quality=92, optimize=True, progressive=True)

    for path in (png_path, pdf_path, preview_path):
        print(f"Created: {path} ({path.stat().st_size / (1024 * 1024):.2f} MiB)")

    return png_path, pdf_path, preview_path


def save_palette_previews(fonts: FontLoader, output_dir: Path) -> tuple[Path, Path]:
    """Render all palette options as individual previews and comparison sheets."""
    preview_dir = output_dir / "palette-previews"
    preview_dir.mkdir(parents=True, exist_ok=True)

    # Four columns by two rows, using front panels for direct colour comparison.
    front_cell_w = 520
    front_cell_h = round(front_cell_w * LAYOUT.canvas_h / LAYOUT.front_width_px)
    label_h, gap, margin = 42, 24, 24
    front_cols, front_rows = 4, math.ceil(len(PALETTES) / 4)
    front_sheet = Image.new(
        "RGB",
        (margin * 2 + front_cols * front_cell_w + (front_cols - 1) * gap,
         margin * 2 + front_rows * (label_h + front_cell_h) + (front_rows - 1) * gap),
        (24, 29, 40),
    )
    front_draw = ImageDraw.Draw(front_sheet)
    label_font = fonts.get("Bold", 32)

    # Two columns by four rows keep each complete wrap large enough to assess.
    wrap_cell_w = 1120
    wrap_cell_h = round(wrap_cell_w * LAYOUT.canvas_h / LAYOUT.canvas_w)
    wrap_cols, wrap_rows = 2, math.ceil(len(PALETTES) / 2)
    wrap_sheet = Image.new(
        "RGB",
        (margin * 2 + wrap_cols * wrap_cell_w + (wrap_cols - 1) * gap,
         margin * 2 + wrap_rows * (label_h + wrap_cell_h) + (wrap_rows - 1) * gap),
        (24, 29, 40),
    )
    wrap_draw = ImageDraw.Draw(wrap_sheet)

    for index, palette in enumerate(PALETTES.values()):
        print(f"Generating palette preview: {palette.name}")
        cover = draw_cover(fonts, palette)

        # Individual full-wrap preview.
        full_preview = cover.copy()
        full_preview.thumbnail((1600, 1000), Image.Resampling.LANCZOS)
        full_preview.save(preview_dir / f"{palette.slug}.jpg", format="JPEG", quality=91, optimize=True)
        full_preview.close()

        # Front-panel comparison sheet.
        front = cover.crop((LAYOUT.front_x0, 0, LAYOUT.front_x1, LAYOUT.canvas_h))
        front.thumbnail((front_cell_w, front_cell_h), Image.Resampling.LANCZOS)
        front_x = margin + (index % front_cols) * (front_cell_w + gap)
        front_y = margin + (index // front_cols) * (label_h + front_cell_h + gap)
        front_draw.text((front_x, front_y + 9), f"{index + 1}. {palette.name}", fill=(244, 246, 250), font=label_font)
        front_sheet.paste(front, (front_x, front_y + label_h))
        front.close()

        # Complete-spread comparison sheet.
        full_thumb = cover.copy()
        full_thumb.thumbnail((wrap_cell_w, wrap_cell_h), Image.Resampling.LANCZOS)
        wrap_x = margin + (index % wrap_cols) * (wrap_cell_w + gap)
        wrap_y = margin + (index // wrap_cols) * (label_h + wrap_cell_h + gap)
        wrap_draw.text((wrap_x, wrap_y + 9), f"{index + 1}. {palette.name}", fill=(244, 246, 250), font=label_font)
        wrap_sheet.paste(full_thumb, (wrap_x, wrap_y + label_h))
        full_thumb.close()
        cover.close()

    front_path = output_dir / "palette-gallery.jpg"
    wrap_path = output_dir / "palette-full-wrap-gallery.jpg"
    front_sheet.save(front_path, format="JPEG", quality=93, optimize=True)
    wrap_sheet.save(wrap_path, format="JPEG", quality=93, optimize=True)
    front_sheet.close()
    wrap_sheet.close()
    print(f"Created: {front_path}")
    print(f"Created: {wrap_path}")
    return front_path, wrap_path


def validate_print_geometry() -> None:
    expected_w = 2 * TRIM_W_IN + SPINE_W_IN + 2 * BLEED_IN
    expected_h = TRIM_H_IN + 2 * BLEED_IN
    if not math.isclose(expected_w, PAGE_W_IN, abs_tol=0.0005):
        raise ValueError(f"Provided width does not reconcile: calculated {expected_w:.3f} in, configured {PAGE_W_IN:.3f} in")
    if not math.isclose(expected_h, PAGE_H_IN, abs_tol=0.0005):
        raise ValueError(f"Provided height does not reconcile: calculated {expected_h:.3f} in, configured {PAGE_H_IN:.3f} in")
    if LAYOUT.back_width_px != round(TRIM_W_IN * DPI):
        raise ValueError("Back panel raster width does not match the supplied trim size")
    if LAYOUT.front_width_px != round(TRIM_W_IN * DPI):
        raise ValueError("Front panel raster width does not match the supplied trim size")
    if LAYOUT.spine_width_px != round(SPINE_W_IN * DPI):
        raise ValueError("Spine raster width does not match the supplied spine width")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate the Reliable AI Agents KDP full-wrap cover.")
    parser.add_argument("--font-dir", type=Path, default=None, help="Directory containing Poppins TTF files. System fallback fonts are used if omitted.")
    parser.add_argument("--output-dir", type=Path, default=Path("dist"), help="Directory for PNG, PDF, and preview JPG outputs.")
    parser.add_argument("--stem", default="reliable-ai-agents-cover", help="Output file stem.")
    parser.add_argument("--palette", choices=tuple(PALETTES), default=DEFAULT_PALETTE.slug, help="Palette to use for the print-ready cover.")
    parser.add_argument("--all-palette-previews", action="store_true", help="Also generate individual previews and two comparison galleries for all eight palettes.")
    parser.add_argument("--check-only", action="store_true", help="Validate print dimensions without generating images.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        validate_print_geometry()
        if args.check_only:
            print("Print geometry: OK")
            return 0

        fonts = FontLoader(args.font_dir)
        palette = PALETTES[args.palette]
        image = draw_cover(fonts, palette)
        if fonts.fallback_used:
            print("NOTICE: One or more Poppins files were unavailable; a system fallback font was used.")
        save_outputs(image, args.output_dir, args.stem)
        image.close()
        if args.all_palette_previews:
            save_palette_previews(fonts, args.output_dir)
        return 0
    except Exception as exc:  # make CI failures visible and actionable
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
