#!/usr/bin/env python3
"""Reliable AI Agents — cover concept generator.

Faithful design-proof implementation of the user's supplied stable script:
- identical KDP inch geometry and print text
- identical front title hierarchy, spine wording/placement, and back-cover copy
- the original eight production palettes, all exported for each active design
- three active background directions (the minimalist option has been removed)
- no author-logo artwork on any cover; author name remains text-only
- five additional non-blue palettes alongside the original eight
- front-only Leanpub exports in both native 8.5:11 ratio and 1800x2700 upload format

Use --dpi 120 --proof-matrix for comparison previews across all 13 palettes.
Use --dpi 240 --leanpub-candidates for front-only Leanpub options.
Use --dpi 600 --print-candidates for full-wrap print outputs. All variants are logo-free.
Poppins may be supplied with
--font-dir; otherwise the declared system fallback is used and disclosed.
"""
from __future__ import annotations

import argparse
import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# PRINT SPECIFICATION — preserved from the user's stable script
# ---------------------------------------------------------------------------
TRIM_W_IN = 8.5
TRIM_H_IN = 11.0
SPINE_W_IN = 1.448
BLEED_IN = 0.125
PAGE_W_IN = 18.698
PAGE_H_IN = 11.250
REFERENCE_DPI = 600


@dataclass(frozen=True)
class Layout:
    dpi: int

    @property
    def canvas_w(self) -> int:
        return round(PAGE_W_IN * self.dpi)

    @property
    def canvas_h(self) -> int:
        return round(PAGE_H_IN * self.dpi)

    @property
    def bleed(self) -> int:
        return round(BLEED_IN * self.dpi)

    @property
    def back_x0(self) -> int:
        return self.bleed

    @property
    def back_x1(self) -> int:
        return round((BLEED_IN + TRIM_W_IN) * self.dpi)

    @property
    def spine_x0(self) -> int:
        return self.back_x1

    @property
    def spine_x1(self) -> int:
        return round((BLEED_IN + TRIM_W_IN + SPINE_W_IN) * self.dpi)

    @property
    def front_x0(self) -> int:
        return self.spine_x1

    @property
    def front_x1(self) -> int:
        return self.canvas_w - self.bleed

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


def u(value: float, dpi: int) -> int:
    """Scale a coordinate/size authored in the stable script's 600-DPI units."""
    return max(1, round(value * dpi / REFERENCE_DPI))


# ---------------------------------------------------------------------------
# COLOUR SYSTEM — existing eight palettes retained, plus five additional non-blue palettes
# ---------------------------------------------------------------------------
RGB = tuple[int, int, int]


@dataclass(frozen=True)
class Palette:
    slug: str
    name: str
    background: RGB
    circuit: RGB
    primary: RGB
    white: RGB
    badge: RGB
    badge_text: RGB
    rule: RGB
    subtitle: RGB
    back_rule: RGB
    back_heading: RGB
    technology: RGB


PALETTES: dict[str, Palette] = {
    "midnight-circuit": Palette(
        "midnight-circuit", "Midnight Circuit (Current)",
        (10, 24, 48), (0, 80, 160), (0, 210, 230), (245, 248, 252),
        (200, 160, 50), (15, 35, 65), (180, 140, 40), (200, 220, 240),
        (0, 153, 235), (200, 160, 60), (245, 165, 75),
    ),
    "arctic-mint": Palette(
        "arctic-mint", "Arctic Mint",
        (5, 53, 65), (22, 91, 112), (83, 224, 202), (241, 249, 248),
        (223, 187, 102), (17, 39, 49), (204, 164, 83), (202, 229, 232),
        (57, 174, 173), (229, 197, 125), (255, 173, 99),
    ),
    "royal-voltage": Palette(
        "royal-voltage", "Royal Voltage",
        (29, 17, 68), (57, 62, 132), (151, 130, 255), (247, 246, 255),
        (245, 190, 84), (34, 28, 70), (218, 171, 76), (216, 215, 242),
        (111, 111, 213), (245, 196, 102), (255, 177, 111),
    ),
    "emerald-forge": Palette(
        "emerald-forge", "Emerald Forge",
        (8, 42, 27), (28, 103, 82), (79, 211, 154), (242, 249, 243),
        (205, 171, 102), (28, 43, 36), (184, 148, 82), (211, 231, 217),
        (65, 157, 123), (216, 184, 117), (255, 179, 112),
    ),
    "graphite-azure": Palette(
        "graphite-azure", "Graphite Azure",
        (29, 36, 50), (54, 78, 116), (91, 181, 255), (246, 248, 251),
        (202, 170, 105), (34, 42, 56), (184, 148, 83), (211, 225, 239),
        (79, 139, 196), (220, 190, 132), (255, 177, 104),
    ),
    "plum-orchid": Palette(
        "plum-orchid", "Plum Orchid",
        (52, 20, 51), (111, 61, 109), (225, 137, 202), (251, 245, 251),
        (218, 177, 107), (54, 32, 53), (192, 143, 99), (235, 216, 234),
        (170, 103, 166), (224, 186, 119), (255, 180, 119),
    ),
    "atlantic-coral": Palette(
        "atlantic-coral", "Atlantic Coral",
        (4, 37, 78), (18, 99, 119), (70, 211, 210), (241, 249, 249),
        (224, 157, 111), (33, 38, 45), (207, 137, 94), (205, 228, 232),
        (54, 154, 168), (228, 174, 126), (255, 174, 113),
    ),
    "forest-copper": Palette(
        "forest-copper", "Forest Copper",
        (39, 48, 15), (67, 98, 72), (190, 218, 133), (246, 248, 237),
        (205, 151, 91), (34, 47, 34), (180, 125, 70), (222, 231, 207),
        (120, 159, 102), (217, 170, 112), (247, 178, 111),
    ),
    # Controlled visual-study palettes. They do not replace the eight original palettes.
    "ivory-oxblood": Palette(
        "ivory-oxblood", "Ivory & Oxblood (Study)",
        (244, 240, 229), (207, 196, 178), (151, 43, 51), (39, 43, 48),
        (151, 43, 51), (249, 244, 234), (171, 83, 74), (74, 79, 84),
        (177, 153, 128), (136, 39, 49), (151, 62, 54),
    ),
    "forest-copper-study": Palette(
        "forest-copper-study", "Forest & Copper (Study)",
        (24, 43, 37), (59, 98, 78), (197, 153, 96), (243, 241, 230),
        (197, 153, 96), (27, 43, 36), (177, 132, 81), (208, 218, 207),
        (89, 130, 106), (220, 185, 132), (228, 177, 111),
    ),
    # Five additional palettes deliberately move beyond blue/teal families.
    "oxblood-ivory": Palette(
        "oxblood-ivory", "Oxblood & Ivory",
        (242, 236, 222), (199, 181, 157), (130, 35, 48), (42, 39, 36),
        (130, 35, 48), (250, 244, 232), (166, 88, 76), (65, 58, 51),
        (174, 145, 116), (120, 32, 45), (153, 54, 54),
    ),
    "terracotta-ink": Palette(
        "terracotta-ink", "Terracotta & Ink",
        (105, 48, 37), (151, 83, 66), (238, 185, 126), (250, 238, 220),
        (218, 159, 102), (54, 31, 26), (201, 132, 86), (238, 210, 181),
        (177, 105, 79), (244, 194, 137), (255, 207, 157),
    ),
    "aubergine-gold": Palette(
        "aubergine-gold", "Aubergine & Gold",
        (48, 25, 43), (100, 60, 82), (221, 174, 191), (248, 239, 240),
        (190, 143, 91), (45, 25, 37), (183, 125, 116), (230, 204, 213),
        (135, 83, 108), (231, 192, 151), (242, 180, 156),
    ),
    "ochre-ink": Palette(
        "ochre-ink", "Ochre & Ink",
        (190, 151, 81), (160, 119, 58), (43, 35, 27), (45, 39, 31),
        (53, 39, 27), (248, 236, 211), (119, 79, 42), (58, 48, 37),
        (130, 91, 49), (52, 38, 26), (70, 36, 24),
    ),
    "olive-parchment": Palette(
        "olive-parchment", "Olive & Parchment",
        (48, 55, 36), (91, 104, 67), (213, 198, 151), (245, 240, 221),
        (183, 147, 87), (42, 42, 29), (145, 132, 81), (224, 216, 187),
        (111, 124, 79), (221, 205, 158), (226, 163, 120),
    ),
}
PRODUCTION_PALETTE_SLUGS = (
    "midnight-circuit", "arctic-mint", "royal-voltage", "emerald-forge",
    "graphite-azure", "plum-orchid", "atlantic-coral", "forest-copper",
    "oxblood-ivory", "terracotta-ink", "aubergine-gold", "ochre-ink", "olive-parchment",
)
DEFAULT_PALETTE = PALETTES["midnight-circuit"]

# ---------------------------------------------------------------------------
# TYPE AND PLACEMENT — stable script values, scaled for proof renders
# ---------------------------------------------------------------------------
FONT_FILES = {
    "Regular": "Poppins-Regular.ttf",
    "Bold": "Poppins-Bold.ttf",
    "Italic": "Poppins-Italic.ttf",
    "SemiBold": "Poppins-SemiBold.ttf",
}
FALLBACKS = {
    "Regular": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/lato/Lato-Regular.ttf"],
    "Bold": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/lato/Lato-Bold.ttf"],
    "Italic": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf", "/usr/share/fonts/truetype/lato/Lato-Italic.ttf"],
    "SemiBold": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/lato/Lato-Semibold.ttf"],
}


class FontLoader:
    def __init__(self, dpi: int, font_dir: Path | None = None):
        self.dpi = dpi
        self.scale = dpi / REFERENCE_DPI
        self.font_dir = font_dir
        self.cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}
        self.fallback_used = False

    def get(self, style: str, reference_size: int) -> ImageFont.FreeTypeFont:
        size = max(1, round(reference_size * self.scale))
        key = (style, size)
        if key in self.cache:
            return self.cache[key]
        paths = []
        if self.font_dir:
            paths.append(self.font_dir / FONT_FILES[style])
        paths.extend(Path(p) for p in FALLBACKS[style])
        for path in paths:
            if path.is_file():
                try:
                    font = ImageFont.truetype(str(path), size)
                    if self.font_dir is None or path.parent != self.font_dir:
                        self.fallback_used = True
                    self.cache[key] = font
                    return font
                except OSError:
                    continue
        raise FileNotFoundError(f"Missing usable font for {style}; expected {FONT_FILES[style]}.")


def text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> tuple[int, int]:
    b = draw.textbbox((0, 0), text, font=font)
    return b[2] - b[0], b[3] - b[1]


def center_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont,
                y: int, color: RGB, cx: int) -> None:
    b = draw.textbbox((0, 0), text, font=font)
    x = cx - (b[2] - b[0]) // 2 - b[0]
    draw.text((x, y - b[1]), text, font=font, fill=color)


def centered_runs(draw: ImageDraw.ImageDraw, runs: Iterable[tuple[str, RGB]],
                  font: ImageFont.FreeTypeFont, y: int, cx: int) -> None:
    runs = list(runs)
    measured = [(s, c, text_size(draw, s, font)[0]) for s, c in runs]
    total = sum(w for _, _, w in measured)
    full = "".join(s for s, _ in runs)
    bfull = draw.textbbox((0, 0), full, font=font)
    ty = y - bfull[1]
    x = cx - total // 2
    for s, color, width in measured:
        b = draw.textbbox((0, 0), s, font=font)
        draw.text((x - b[0], ty), s, font=font, fill=color)
        x += width


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    result: list[str] = []
    current: list[str] = []
    for word in text.split():
        candidate = " ".join(current + [word])
        if current and text_size(draw, candidate, font)[0] > max_w:
            result.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        result.append(" ".join(current))
    return result


def fit_font(draw: ImageDraw.ImageDraw, fonts: FontLoader, text: str, target_w: int,
             start_ref: int, min_ref: int = 100, style: str = "Bold") -> ImageFont.FreeTypeFont:
    start = u(start_ref, fonts.dpi)
    minimum = max(1, u(min_ref, fonts.dpi))
    step = max(1, u(4, fonts.dpi))
    for size in range(start, minimum - 1, -step):
        font = ImageFont.truetype(str(FALLBACKS[style][0]), size)
        if fonts.font_dir and (fonts.font_dir / FONT_FILES[style]).is_file():
            font = ImageFont.truetype(str(fonts.font_dir / FONT_FILES[style]), size)
        if text_size(draw, text, font)[0] <= target_w:
            return font
    return fonts.get(style, min_ref)


def rotated_text_image(text: str, font: ImageFont.FreeTypeFont, color: RGB, dpi: int) -> Image.Image:
    probe = ImageDraw.Draw(Image.new("L", (1, 1)))
    b = probe.textbbox((0, 0), text, font=font)
    pw, ph = u(24, dpi), u(22, dpi)
    tmp = Image.new("RGBA", (max(1, b[2] - b[0] + 2 * pw), max(1, b[3] - b[1] + 2 * ph)), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((pw - b[0], ph - b[1]), text, font=font, fill=color)
    return tmp.rotate(-90, expand=True, resample=Image.Resampling.BICUBIC)


def visible_alpha_bbox(image: Image.Image) -> tuple[int, int, int, int]:
    bbox = image.getchannel("A").getbbox()
    if bbox is None:
        raise ValueError("Rotated text has no visible pixels")
    return bbox


def draw_rotated_text(img: Image.Image, text: str, font: ImageFont.FreeTypeFont, color: RGB,
                      cx: int, cy: int, dpi: int) -> None:
    rotated = rotated_text_image(text, font, color, dpi)
    l, t, r, b = visible_alpha_bbox(rotated)
    img.paste(rotated, (round(cx - (l + r) / 2), round(cy - (t + b) / 2)), rotated)


def spine_end_center_y(layout: Layout, image: Image.Image, end: str, dpi: int) -> int:
    _, top, _, bottom = visible_alpha_bbox(image)
    visible_h = bottom - top
    pad = u(250, dpi)
    if end == "top":
        return round(layout.bleed + pad + visible_h / 2)
    if end == "bottom":
        return round(layout.canvas_h - layout.bleed - pad - visible_h / 2)
    raise ValueError("end must be top or bottom")


# ---------------------------------------------------------------------------
# COVER TEXT — unchanged from the user's stable script
# ---------------------------------------------------------------------------
BOOK_TITLE = "Reliable AI Agents: Architecture and Implementation"
SPINE_TITLE = "Reliable AI Agents"
AUTHOR = "HAYTHEM ABER"
CONTRIBUTOR = "Jihen Fatnassi"
BADGE_LINE = "PRODUCTION AI ENGINEERING"
SPINE_LABEL = "FIRST EDITION"
MAIN_TITLE_LINES = ("Reliable AI", "Agents")
TITLE_DESCRIPTOR = "Architecture and Implementation"
SUBTITLE_LINES = (
    "Memory, Planning, and Recovery for",
    "Production Systems Using Java,",
    "LangChain4j, and LangGraph4j",
)

ABOUT_BOOK_PARAGRAPHS = [
    ("Building reliable AI agents for production requires much more than connecting a language model to a prompt and a collection of tools. It demands a carefully designed architecture for memory, reasoning, planning, action, control, and recovery. This book takes you inside the engineering of stateful cognitive agents, connecting the CoALA architecture and the mechanisms studied by Fan and Lan to practical software design. You will explore how working, episodic, semantic, and procedural memory support agent behavior; how decision procedures guide planning; and how authority, resource constraints, persistence, and feedback shape the execution of complex agent workflows."),
    ("Using Java, LangChain4j, and LangGraph4j, the book develops these ideas through a substantial supply-chain agent application. You will examine how cognitive mechanisms and decision algorithms are implemented separately from workflow orchestration, and how they work together across retrieval, planning, approval, execution, observation, learning, and recovery. The simulated supply-chain environment provides a concrete setting for exploring business constraints, durable state, failure handling, testing, and traceability. Whether you are an experienced Java developer or an engineer moving into agentic systems, this book will help you move beyond experimental LLM workflows toward disciplined engineering practices for building more reliable AI agents intended for production environments."),
]
ABOUT_AUTHOR_PARAGRAPHS = [
    "Haythem Aber is a Tunisian software engineer based in Canada with over a decade of experience architecting production-grade systems. Having engaged with agentic AI since its earliest stages, he has explored the technology from the ground floor, moving beyond theory into hands-on implementation.",
    "Haythem's perspective is defined by a core engineering conviction: the architectural rigors required to maintain a distributed system in production are the same ones that determine the success of an agent ecosystem. By applying this engineering-first lens, he bridges the gap between emerging AI capabilities and the stability required for enterprise-scale software.",
]
OTHER_BOOKS = [
    "Architecting AI Agent Systems",
    "Paperback edition on Amazon  |  Digital PDF edition on Leanpub",
]


def subtitle_runs(p: Palette) -> tuple[tuple[tuple[str, RGB], ...], ...]:
    return (
        (("Memory, Planning, and Recovery for", p.subtitle),),
        (("Production Systems Using ", p.subtitle), ("Java", p.technology), (",", p.subtitle)),
        (("LangChain4j", p.technology), (", and ", p.subtitle), ("LangGraph4j", p.technology)),
    )

# ---------------------------------------------------------------------------
# BACKGROUND ART DIRECTIONS — original circuit plus three active alternatives
# ---------------------------------------------------------------------------
DESIGNS = {
    "circuit": "01 — Circuit Architecture (existing stable design)",
    "encoded-data": "02 — Encoded Information (CODE-inspired)",
    "precision-material": "03 — Precision-Machined Material",
}
DESIGN_SHORT = {
    "circuit": "Circuit Architecture",
    "encoded-data": "Encoded Information",
    "precision-material": "Precision-Machined Material",
}



def draw_circuit(draw: ImageDraw.ImageDraw, x0: int, x1: int, height: int,
                 seed: int, color: RGB, dpi: int) -> None:
    rng = random.Random(seed)
    width = x1 - x0
    if width < u(100, dpi):
        return
    lw = u(4, dpi)
    for _ in range(10):
        tx = x0 + rng.randint(u(20, dpi), max(u(20, dpi), width - u(20, dpi)))
        y = rng.randint(-u(100, dpi), u(300, dpi))
        while y < height + u(100, dpi):
            segment = rng.randint(u(80, dpi), u(500, dpi))
            draw.line([(tx, y), (tx, min(y + segment, height + u(100, dpi)))], fill=color, width=lw)
            y += segment + rng.randint(u(10, dpi), u(80, dpi))
            if rng.random() > 0.35:
                direction = 1 if tx < (x0 + x1) // 2 else -1
                branch = rng.randint(u(50, dpi), max(u(50, dpi), min(u(280, dpi), width // 2))) * direction
                by = y - rng.randint(u(5, dpi), u(40, dpi))
                ex = tx + branch
                draw.line([(tx, by), (ex, by)], fill=color, width=lw)
                draw.ellipse([ex-u(7,dpi), by-u(7,dpi), ex+u(7,dpi), by+u(7,dpi)], fill=color)
                if rng.random() > 0.5:
                    vl = rng.randint(u(40,dpi),u(200,dpi))*rng.choice([-1,1])
                    draw.line([(ex,by),(ex,by+vl)],fill=color,width=lw)
    for _ in range(22):
        bx=x0+rng.randint(u(10,dpi),max(u(10,dpi),width-u(90,dpi)))
        by=rng.randint(u(50,dpi),max(u(51,dpi),height-u(80,dpi)))
        bw=rng.randint(u(35,dpi),u(90,dpi)); bh=rng.randint(u(18,dpi),u(40,dpi))
        draw.rectangle([bx,by,bx+bw,by+bh],outline=color,width=u(3,dpi))
        for px in (bx-u(15,dpi),bx+bw+u(15,dpi)):
            ex=bx if px<bx else bx+bw
            draw.line([(ex,by+bh//2),(px,by+bh//2)],fill=color,width=u(3,dpi))
    for _ in range(35):
        nx=x0+rng.randint(0,width); ny=rng.randint(0,height); rad=rng.choice([u(5,dpi),u(7,dpi),u(9,dpi)])
        draw.ellipse([nx-rad,ny-rad,nx+rad,ny+rad],outline=color,width=u(3,dpi))


def blend_rgb(foreground: RGB, background: RGB, alpha: int) -> RGB:
    """Pre-blend a translucent design colour against the uniform base field."""
    a = max(0, min(255, alpha)) / 255.0
    return tuple(round(f * a + b * (1.0 - a)) for f, b in zip(foreground, background))  # type: ignore[return-value]


def draw_fitted_text_in_rect(
    draw: ImageDraw.ImageDraw,
    text: str,
    font_path: Path,
    requested_size: int,
    rect: tuple[int, int, int, int],
    color: RGB,
    align: str = "left",
) -> tuple[int, int, int, int]:
    """Draw text fully inside rect; return its visible glyph bounds.

    Pillow's draw.text position is not the visible glyph top-left, so this
    helper compensates for the font bbox and checks the actual visible bounds.
    It is used for the large binary `01`/`10` marks and the edge data columns.
    """
    left, top, right, bottom = rect
    if right <= left or bottom <= top:
        raise ValueError("Text containment rectangle must have positive dimensions")
    size = requested_size
    font = ImageFont.truetype(str(font_path), size)
    bbox = draw.textbbox((0, 0), text, font=font)
    glyph_w, glyph_h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    available_w, available_h = right - left, bottom - top
    scale = min(1.0, available_w / max(1, glyph_w), available_h / max(1, glyph_h))
    if scale < 1.0:
        size = max(1, int(size * scale))
        font = ImageFont.truetype(str(font_path), size)
        bbox = draw.textbbox((0, 0), text, font=font)
        glyph_w, glyph_h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    if align == "left":
        glyph_left = left
    elif align == "right":
        glyph_left = right - glyph_w
    elif align == "center":
        glyph_left = left + (available_w - glyph_w) // 2
    else:
        raise ValueError("align must be left, center, or right")
    glyph_top = top + (available_h - glyph_h) // 2
    draw_x = glyph_left - bbox[0]
    draw_y = glyph_top - bbox[1]
    draw.text((draw_x, draw_y), text, font=font, fill=color)
    visible = (glyph_left, glyph_top, glyph_left + glyph_w, glyph_top + glyph_h)
    if visible[0] < left or visible[1] < top or visible[2] > right or visible[3] > bottom:
        raise RuntimeError(f"Text '{text}' escaped its safe drawing rectangle: {visible} vs {rect}")
    return visible


def draw_encoded_data(img: Image.Image, p: Palette, layout: Layout, fonts: FontLoader) -> None:
    """Draw an encoded-data composition with all front-cover digits fully visible.

    The previous oversized `01` was anchored too close to the front trim edge,
    so Pillow clipped the second digit. Both large binary groups are now placed
    by measured glyph bounds inside trim-safe rectangles. The supporting data
    columns are also inset from panel edges, so no token is accidentally cut.
    """
    d = ImageDraw.Draw(img)
    dpi = layout.dpi
    mono_path = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")
    if not mono_path.is_file():
        mono_path = Path(FALLBACKS["Regular"][0])
    small_size = u(17, dpi)
    small = ImageFont.truetype(str(mono_path), small_size)
    data_color = blend_rgb(p.circuit, p.background, 48 if p.background[0] > 100 else 62)
    front_number = blend_rgb(p.primary, p.background, 58)
    back_number = blend_rgb(p.primary, p.background, 43)
    register_color = blend_rgb(p.circuit, p.background, 70)

    # The large binary identifier sits in the lower-right negative space of
    # the front, away from the title/subtitle stack and author line. The helper
    # measures the visible glyphs and keeps both 0 and 1 inside the front trim.
    front_safe = (
        layout.front_x0 + layout.bleed + u(220, dpi),
        layout.bleed + u(4550, dpi),
        layout.front_x1 - layout.bleed - u(220, dpi),
        layout.canvas_h - layout.bleed - u(1050, dpi),
    )
    draw_fitted_text_in_rect(
        d, "01", mono_path, u(620, dpi), front_safe, front_number, align="right"
    )

    # A quieter `10` balances the back panel but is fully contained as well.
    back_safe = (
        layout.back_x0 + layout.bleed + u(220, dpi),
        layout.bleed + u(1150, dpi),
        layout.back_x1 - layout.bleed - u(220, dpi),
        layout.bleed + u(2050, dpi),
    )
    draw_fitted_text_in_rect(
        d, "10", mono_path, u(620, dpi), back_safe, back_number, align="left"
    )

    rng = random.Random(20261129)
    tokens = ("0101 1010", "0011 0110", "0110 1001", "1100 0101", "1010 0011")
    # Two inset columns per trim panel. The text is no longer drawn into bleed
    # or allowed to run through the front/back/spine cut boundaries.
    panel_columns = [
        (layout.front_x0 + layout.bleed + u(32, dpi), layout.front_x0 + layout.bleed + u(190, dpi)),
        (layout.front_x1 - layout.bleed - u(190, dpi), layout.front_x1 - layout.bleed - u(32, dpi)),
        (layout.back_x0 + layout.bleed + u(32, dpi), layout.back_x0 + layout.bleed + u(190, dpi)),
        (layout.back_x1 - layout.bleed - u(190, dpi), layout.back_x1 - layout.bleed - u(32, dpi)),
    ]
    for col_left, col_right in panel_columns:
        y = layout.bleed + u(360, dpi)
        while y + u(28, dpi) < layout.canvas_h - layout.bleed - u(210, dpi):
            token = rng.choice(tokens)
            draw_fitted_text_in_rect(
                d, token, mono_path, small_size,
                (col_left, y, col_right, y + u(30, dpi)), data_color, align="left"
            )
            y += u(72, dpi)

    for j in range(8):
        y = layout.bleed + u(240 + j * 86, dpi)
        register = f"{j:02X} : 0{j} 1A"
        draw_fitted_text_in_rect(
            d, register, mono_path, small_size,
            (layout.back_x1 - layout.bleed - u(210, dpi), y,
             layout.back_x1 - layout.bleed - u(24, dpi), y + u(30, dpi)),
            register_color, align="right"
        )


def draw_precision_material(img: Image.Image, p: Palette, layout: Layout) -> None:
    """Subtle brushed/machined field with direct pre-blended drawing."""
    d = ImageDraw.Draw(img)
    dpi = layout.dpi
    rng = random.Random(6172026)
    # Low-contrast horizontal grain; pre-blending avoids a full-size RGBA layer.
    for y in range(0, layout.canvas_h, u(9,dpi)):
        alpha = rng.choice([7,9,11,14,18])
        d.line([(0,y),(layout.canvas_w,y)], fill=blend_rgb(p.circuit,p.background,alpha), width=1)
    x0 = layout.front_x0+u(135,dpi); x1 = layout.front_x1-u(105,dpi)
    y0 = layout.bleed+u(850,dpi); y1 = layout.canvas_h-layout.bleed-u(650,dpi)
    d.rounded_rectangle(
        [x0,y0,x1,y1], radius=u(34,dpi),
        outline=blend_rgb(p.primary,p.background,45), width=u(5,dpi)
    )
    d.line(
        [(x0+u(28,dpi),y0+u(20,dpi)),(x1-u(28,dpi),y0+u(20,dpi))],
        fill=blend_rgb(p.white,p.background,18), width=u(3,dpi)
    )
    for i in range(24):
        x = layout.front_x1-u(40+i*14,dpi)
        alpha = max(2,18-i//2)
        d.line(
            [(x,layout.bleed+u(500,dpi)),(x,layout.canvas_h-layout.bleed-u(500,dpi))],
            fill=blend_rgb(p.white,p.background,alpha), width=1
        )


def draw_background(img: Image.Image, design: str, p: Palette, layout: Layout, fonts: FontLoader) -> None:
    d = ImageDraw.Draw(img)
    if design == "circuit":
        # Preserve the existing stable script's four narrow circuit bands.
        draw_circuit(d, layout.front_x0, min(layout.front_x0 + u(750, layout.dpi), layout.front_x1),
                     layout.canvas_h, 1, p.circuit, layout.dpi)
        draw_circuit(d, max(layout.front_x1 - u(750, layout.dpi), layout.front_x0), layout.front_x1,
                     layout.canvas_h, 2, p.circuit, layout.dpi)
        draw_circuit(d, layout.back_x0, min(layout.back_x0 + u(600, layout.dpi), layout.back_x1),
                     layout.canvas_h, 3, p.circuit, layout.dpi)
        draw_circuit(d, max(layout.spine_x0 - u(600, layout.dpi), layout.back_x0), layout.spine_x0,
                     layout.canvas_h, 4, p.circuit, layout.dpi)
    elif design == "encoded-data":
        draw_encoded_data(img, p, layout, fonts)
    elif design == "precision-material":
        draw_precision_material(img, p, layout)
    else:
        raise ValueError(f"Unknown design: {design}")



def build_leanpub_images(front: Image.Image, background: RGB) -> tuple[Image.Image, Image.Image, Image.Image]:
    """Return native 600-PPI PNG master, padded 2:3 600-PPI master, and upload JPEG source."""
    if front.size != (5100, 6600):
        raise ValueError(f"Expected exact 8.5x11-inch front at 600 PPI (5100x6600), got {front.size}")
    native = front.copy()
    padded = Image.new("RGB", (5100, 7650), background)
    padded.paste(native, (0, (7650 - 6600) // 2))
    upload = padded.resize((1800, 2700), Image.Resampling.LANCZOS)
    return native, padded, upload


def draw_cover(fonts: FontLoader, p: Palette, design: str) -> Image.Image:
    """Render a logo-free full-wrap cover while preserving the stable layout."""
    dpi = fonts.dpi
    layout = Layout(dpi)
    img = Image.new("RGB", (layout.canvas_w, layout.canvas_h), p.background)
    draw_background(img, design, p, layout, fonts)
    draw = ImageDraw.Draw(img)

    # Spine divider lines remain as in the user's stable script.
    spine_divider = tuple(max(0, int(c * .72)) for c in p.circuit)
    draw.rectangle([layout.spine_x0, 0, layout.spine_x0 + u(4, dpi), layout.canvas_h], fill=spine_divider)
    draw.rectangle([layout.spine_x1 - u(4, dpi), 0, layout.spine_x1, layout.canvas_h], fill=spine_divider)

    # Spine text: same centreline and trim-safe end margins.
    spine_font = fonts.get("Bold", 138)
    edition_img = rotated_text_image(SPINE_LABEL, spine_font, p.badge, dpi)
    author_img = rotated_text_image(AUTHOR, spine_font, p.primary, dpi)
    edition_y = spine_end_center_y(layout, edition_img, "top", dpi)
    title_y = (layout.bleed + (layout.canvas_h - layout.bleed)) // 2
    author_spine_y = spine_end_center_y(layout, author_img, "bottom", dpi)
    draw_rotated_text(img, SPINE_LABEL, spine_font, p.badge, layout.spine_center, edition_y, dpi)
    draw_rotated_text(img, SPINE_TITLE, spine_font, p.white, layout.spine_center, title_y, dpi)
    draw_rotated_text(img, AUTHOR, spine_font, p.primary, layout.spine_center, author_spine_y, dpi)

    # Front title composition is unchanged. The series badge is centred alone;
    # the permanent author logo is intentionally absent from every output.
    fcx = layout.front_center
    front_w = layout.front_width_px
    title_target = int(front_w * .90)
    badge_font = fonts.get("Bold", 138)
    badge_w, badge_h = text_size(draw, BADGE_LINE, badge_font)
    pill_pad_x = u(78, dpi)
    pill_pad_y = u(32, dpi)
    pill_w = badge_w + 2 * pill_pad_x
    pill_h = badge_h + 2 * pill_pad_y + u(8, dpi)
    pill_x = fcx - pill_w // 2
    pill_y = u(150, dpi)

    main_title_font = fit_font(draw, fonts, MAIN_TITLE_LINES[0], title_target, 720, 100)
    for test_line in MAIN_TITLE_LINES[1:]:
        candidate = fit_font(draw, fonts, test_line, title_target, 720, 100)
        if candidate.size < main_title_font.size:
            main_title_font = candidate
    main_size = main_title_font.size
    title_heights = [text_size(draw, line, main_title_font)[1] for line in MAIN_TITLE_LINES]
    title_gap = u(round(720 * .20), dpi)

    descriptor_font = fit_font(draw, fonts, TITLE_DESCRIPTOR, int(front_w * .88), 188, 120)
    descriptor_size = descriptor_font.size
    descriptor_h = text_size(draw, TITLE_DESCRIPTOR, descriptor_font)[1]
    subtitle_font = fit_font(draw, fonts, max(SUBTITLE_LINES, key=len), int(front_w * .90), 165, 150, "SemiBold")
    subtitle_h = max(text_size(draw, line, subtitle_font)[1] for line in SUBTITLE_LINES)
    subtitle_gap = u(48, dpi)
    subtitle_block_h = 3 * subtitle_h + 2 * subtitle_gap

    label_font = fonts.get("Regular", 78)
    contributor_name_font = fonts.get("Bold", 78)
    contributor_label = "with contributions by "
    label_w, label_h = text_size(draw, contributor_label, label_font)
    name_w, name_h = text_size(draw, CONTRIBUTOR, contributor_name_font)
    contributor_h = max(label_h, name_h)
    author_font = fonts.get("Bold", 116)
    author_w, author_h = text_size(draw, AUTHOR, author_font)
    author_y = layout.canvas_h - layout.bleed - u(500, dpi)
    author_x = fcx - author_w // 2

    draw.rounded_rectangle([pill_x, pill_y, pill_x + pill_w, pill_y + pill_h], radius=u(22, dpi), fill=p.badge)
    center_text(draw, BADGE_LINE, badge_font, pill_y + (pill_h - badge_h) // 2, p.badge_text, fcx)

    main_y = pill_y + pill_h + u(760, dpi)
    title_ys = [main_y, main_y + title_heights[0] + title_gap]
    for idx, (line, y) in enumerate(zip(MAIN_TITLE_LINES, title_ys)):
        center_text(draw, line, main_title_font, y, p.white if idx == 0 else p.primary, fcx)
    main_bottom = title_ys[-1] + title_heights[-1]

    descriptor_y = main_bottom + u(360, dpi)
    center_text(draw, TITLE_DESCRIPTOR, descriptor_font, descriptor_y, p.white, fcx)
    descriptor_bottom = descriptor_y + descriptor_h
    subtitle_y = descriptor_bottom + u(230, dpi)
    for i, runs in enumerate(subtitle_runs(p)):
        centered_runs(draw, runs, subtitle_font, subtitle_y + i * (subtitle_h + subtitle_gap), fcx)
    subtitle_bottom = subtitle_y + subtitle_block_h
    rule_y = (descriptor_bottom + subtitle_y) // 2 - u(8, dpi)
    draw.rectangle([fcx - u(280, dpi), rule_y, fcx + u(280, dpi), rule_y + u(16, dpi)], fill=p.rule)

    contributor_y = subtitle_bottom + u(200, dpi)
    contributor_x = fcx - (label_w + name_w) // 2
    draw.text((contributor_x, contributor_y), contributor_label, font=label_font, fill=p.subtitle)
    draw.text((contributor_x + label_w, contributor_y), CONTRIBUTOR, font=contributor_name_font, fill=p.primary)
    draw.text((author_x, author_y), AUTHOR, font=author_font, fill=p.primary)

    # Back-cover copy: the original central column and wording remain unchanged.
    content_w = int(layout.back_width_px * .60)
    content_x0 = layout.back_x0 + (layout.back_width_px - content_w) // 2
    content_x1 = content_x0 + content_w
    section_font = fonts.get("Bold", 86)
    body_font = fonts.get("Regular", 68)
    line_h = u(96, dpi)
    label_h = u(72, dpi)
    rule_h = u(5, dpi)
    after_label = u(45, dpi)
    after_rule = u(40, dpi)
    zone_gap = u(112, dpi)

    def draw_zone(y: int, label: str, lines: Iterable[str]) -> int:
        draw.text((content_x0, y), label, font=section_font, fill=p.back_heading)
        y += label_h + after_label
        draw.rectangle([content_x0, y, content_x1, y + rule_h], fill=p.back_rule)
        y += rule_h + after_rule
        for line in lines:
            if line:
                draw.text((content_x0, y), line, font=body_font, fill=p.white)
            y += line_h
        return y

    def separate_zone(y: int) -> int:
        y += zone_gap
        sep = tuple(max(0, int(c * .62)) for c in p.circuit)
        draw.rectangle([content_x0, y, content_x1, y + u(2, dpi)], fill=sep)
        return y + u(2, dpi) + zone_gap

    def paragraph_lines(paragraphs: list[str]) -> list[str]:
        lines: list[str] = []
        for i, paragraph in enumerate(paragraphs):
            lines.extend(wrap_text(draw, paragraph, body_font, content_w))
            if i < len(paragraphs) - 1:
                lines.append("")
        return lines

    back_y = u(285, dpi)
    back_y = draw_zone(back_y, "ABOUT THIS BOOK", paragraph_lines(ABOUT_BOOK_PARAGRAPHS))
    back_y = separate_zone(back_y)
    back_y = draw_zone(back_y, "ABOUT THE AUTHOR", paragraph_lines(ABOUT_AUTHOR_PARAGRAPHS))
    back_y = separate_zone(back_y)
    back_y = draw_zone(back_y, "OTHER BOOKS BY THE AUTHOR", paragraph_lines(OTHER_BOOKS))

    if back_y > layout.canvas_h - layout.bleed - u(100, dpi):
        raise RuntimeError(f"Back-cover text exceeds trim-safe area: {back_y}px")
    if subtitle_bottom > contributor_y:
        raise RuntimeError("Front subtitle overlaps contributor line")
    if contributor_y + contributor_h > author_y - u(300, dpi):
        raise RuntimeError("Contributor line is too close to author line")
    if pill_y < layout.bleed:
        raise RuntimeError("Badge enters the top bleed area")
    print(f"{design} / {p.slug}: {layout.canvas_w}x{layout.canvas_h}px at {dpi} DPI; fonts={main_size}/{descriptor_size}/{subtitle_font.size}; back-bottom={back_y}")
    return img

def validate_geometry(dpi: int) -> None:
    expected_w=2*TRIM_W_IN+SPINE_W_IN+2*BLEED_IN
    expected_h=TRIM_H_IN+2*BLEED_IN
    if not math.isclose(PAGE_W_IN,expected_w,abs_tol=.0005): raise ValueError(f"Width mismatch: {PAGE_W_IN} vs {expected_w}")
    if not math.isclose(PAGE_H_IN,expected_h,abs_tol=.0005): raise ValueError(f"Height mismatch: {PAGE_H_IN} vs {expected_h}")
    l=Layout(dpi)
    if l.back_width_px!=round(TRIM_W_IN*dpi): raise ValueError("Back trim width mismatch")
    if l.front_width_px!=round(TRIM_W_IN*dpi): raise ValueError("Front trim width mismatch")
    if l.spine_width_px!=round(SPINE_W_IN*dpi): raise ValueError("Spine width mismatch")



def relative_luminance(rgb: RGB) -> float:
    channels=[]
    for component in rgb:
        value=component/255.0
        channels.append(value/12.92 if value<=0.04045 else ((value+0.055)/1.055)**2.4)
    return 0.2126*channels[0]+0.7152*channels[1]+0.0722*channels[2]


def contrast_ratio(foreground: RGB, background: RGB) -> float:
    lighter,darker=sorted((relative_luminance(foreground),relative_luminance(background)),reverse=True)
    return (lighter+0.05)/(darker+0.05)


def validate_palette_contrast() -> None:
    """Require legible text roles in every selectable production palette."""
    for slug in PRODUCTION_PALETTE_SLUGS:
        palette=PALETTES[slug]
        pairs={
            "title accent":(palette.primary,palette.background),
            "body text":(palette.white,palette.background),
            "subtitle":(palette.subtitle,palette.background),
            "technology names":(palette.technology,palette.background),
            "back headings":(palette.back_heading,palette.background),
            "badge text":(palette.badge_text,palette.badge),
        }
        for label,(fg,bg) in pairs.items():
            ratio=contrast_ratio(fg,bg)
            if ratio<4.5:
                raise ValueError(f"Palette '{slug}' has low contrast for {label}: {ratio:.2f}:1")

def palette_for_proof(slug: str) -> Palette:
    return PALETTES[slug]


def save_preview(img: Image.Image, path: Path) -> None:
    """Save a review JPEG capped at 2800 px; print PNG/PDF remain untouched."""
    path.parent.mkdir(parents=True,exist_ok=True)
    preview=img.copy()
    preview.thumbnail((2800,1700),Image.Resampling.LANCZOS)
    preview.save(path,format="JPEG",quality=93,optimize=True,progressive=True)
    preview.close()


def create_contact_sheet(files: list[tuple[str, str, Path]], out: Path, cols: int = 2) -> None:
    """Create a comparison sheet for design/palette candidates."""
    thumb_w = 650 if cols >= 3 else 960
    pad, label_h, gap = 24, 48, 18
    thumb_h = round(thumb_w * PAGE_H_IN / PAGE_W_IN)
    rows = math.ceil(len(files) / cols)
    sheet = Image.new("RGB", (pad*2 + cols*thumb_w + (cols-1)*gap,
                               pad*2 + rows*(thumb_h+label_h) + (rows-1)*gap), (21,27,37))
    d = ImageDraw.Draw(sheet)
    title_font = ImageFont.truetype(FALLBACKS["Bold"][0], 18 if cols >= 3 else 25)
    detail_font = ImageFont.truetype(FALLBACKS["Regular"][0], 14 if cols >= 3 else 18)
    for i, (design, palette, path) in enumerate(files):
        im = Image.open(path).convert("RGB")
        im.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        x = pad + (i % cols) * (thumb_w + gap)
        y = pad + (i // cols) * (thumb_h + label_h + gap)
        d.text((x,y), DESIGN_SHORT[design], font=title_font, fill=(244,246,250))
        d.text((x,y+25), PALETTES[palette].name, font=detail_font, fill=(204,211,222))
        sheet.paste(im, (x,y+label_h))
        im.close()
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, format="JPEG", quality=94, optimize=True, progressive=True)
    sheet.close()

def save_leanpub_exports(
    img: Image.Image, root: Path, design: str, palette: Palette, source_dpi: int = 600
) -> tuple[Path, Path, Path]:
    """Write lossless native/padded 600-PPI masters plus the 1800x2700 upload JPEG."""
    if source_dpi != 600 or img.width != round(PAGE_W_IN * source_dpi) or img.height != round(PAGE_H_IN * source_dpi):
        raise ValueError("Leanpub master export requires the exact 600-DPI full-wrap source")
    layout = Layout(source_dpi)
    front = img.crop((layout.front_x0, layout.bleed, layout.front_x1, layout.canvas_h-layout.bleed))
    native, padded, upload = build_leanpub_images(front, palette.background)
    out = root / "OUTPUT" / "LEANPUB" / design / palette.slug
    out.mkdir(parents=True, exist_ok=True)
    stem = f"reliable-ai-agents-{design}-{palette.slug}"
    native_path = out / f"{stem}-front-native-5100x6600-600ppi.png"
    padded_path = out / f"{stem}-front-2x3-master-5100x7650-600ppi.png"
    upload_path = out / f"{stem}-leanpub-upload-1800x2700.jpg"
    native.save(native_path, format="PNG", dpi=(600,600), optimize=False, compress_level=1)
    padded.save(padded_path, format="PNG", dpi=(600,600), optimize=False, compress_level=1)
    upload.save(upload_path, format="JPEG", quality=95, optimize=True, progressive=True, dpi=(300,300))
    native.close(); padded.close(); upload.close(); front.close()
    return native_path, padded_path, upload_path

def save_print_export(
    img: Image.Image, root: Path, design: str, palette: Palette
) -> tuple[Path, Path, Path]:
    """Write one logo-free 600-DPI full-wrap PNG/PDF and preview under OUTPUT/KDP."""
    if img.width != round(PAGE_W_IN * 600) or img.height != round(PAGE_H_IN * 600):
        raise ValueError("Print export requires --dpi 600")
    out = root / "OUTPUT" / "KDP" / design / palette.slug
    out.mkdir(parents=True, exist_ok=True)
    stem = f"reliable-ai-agents-{design}-{palette.slug}"
    png = out / f"{stem}.png"
    pdf_path = out / f"{stem}.pdf"
    preview_path = out / f"{stem}-preview.jpg"
    img.save(png, format="PNG", dpi=(600,600), optimize=False, compress_level=1)
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas as rl_canvas
    page_w, page_h = PAGE_W_IN * 72, PAGE_H_IN * 72
    pdf = rl_canvas.Canvas(str(pdf_path), pagesize=(page_w,page_h), pageCompression=1)
    pdf.setTitle(BOOK_TITLE)
    pdf.setAuthor(AUTHOR)
    pdf.setSubject(f"Full-wrap KDP cover; {design}; {palette.name}; 600 DPI raster; no barcode; no logo")
    pdf.drawImage(ImageReader(img), 0, 0, width=page_w, height=page_h, preserveAspectRatio=False, mask="auto")
    pdf.showPage(); pdf.save()
    preview = img.copy()
    preview.thumbnail((2800,1700), Image.Resampling.LANCZOS)
    preview.save(preview_path, format="JPEG", quality=94, optimize=True, progressive=True)
    preview.close()
    save_leanpub_exports(img, root, design, palette, source_dpi=600)
    return png, pdf_path, preview_path

def generate_matrix(
    root: Path, dpi: int, font_dir: Path | None, designs: list[str], palettes: list[str],
    print_export: bool = False, leanpub_only: bool = False,
) -> list[Path]:
    fonts = FontLoader(dpi, font_dir)
    outputs: list[Path] = []
    entries: list[tuple[str,str,Path]] = []
    for design in designs:
        for palette_slug in palettes:
            palette = palette_for_proof(palette_slug)
            leanpub_dir = root / "OUTPUT" / "LEANPUB" / design / palette_slug
            leanpub_stem = f"reliable-ai-agents-{design}-{palette_slug}"
            leanpub_expected = (
                leanpub_dir / f"{leanpub_stem}-front-native-5100x6600-600ppi.png",
                leanpub_dir / f"{leanpub_stem}-front-2x3-master-5100x7650-600ppi.png",
                leanpub_dir / f"{leanpub_stem}-leanpub-upload-1800x2700.jpg",
            )
            if leanpub_only and all(path.is_file() and path.stat().st_size > 0 for path in leanpub_expected):
                print(f"SKIP existing Leanpub exports: {design}/{palette_slug}")
                continue
            if print_export:
                out_dir = root / "OUTPUT" / "KDP" / design / palette_slug
                expected = (out_dir / f"{leanpub_stem}.png", out_dir / f"{leanpub_stem}.pdf", out_dir / f"{leanpub_stem}-preview.jpg")
                if all(path.is_file() and path.stat().st_size > 0 for path in expected + leanpub_expected):
                    print(f"SKIP existing KDP/Leanpub exports: {design}/{palette_slug}")
                    continue

            image = draw_cover(fonts, palette, design)
            if leanpub_only:
                native_path, padded_path, upload_path = save_leanpub_exports(image, root, design, palette, source_dpi=dpi)
                outputs.extend((native_path, padded_path, upload_path))
                image.close()
                continue
            if print_export:
                png_path, pdf_path, preview_path = save_print_export(image, root, design, palette)
                outputs.extend((png_path, pdf_path, preview_path))
                image.close()
                continue

            folder = root / "previews" / design / palette_slug
            folder.mkdir(parents=True, exist_ok=True)
            full = folder / "full-wrap.jpg"
            save_preview(image, full)
            layout = Layout(dpi)
            front = image.crop((layout.front_x0, layout.bleed, layout.front_x1, layout.canvas_h-layout.bleed))
            front.save(folder / "front.jpg", format="JPEG", quality=94, optimize=True)
            front.close()
            back = image.crop((layout.back_x0, layout.bleed, layout.back_x1, layout.canvas_h-layout.bleed))
            back.save(folder / "back.jpg", format="JPEG", quality=94, optimize=True)
            back.close(); image.close()
            outputs.append(full)
            entries.append((design, palette_slug, full))

    if not print_export and not leanpub_only and entries:
        gallery = root / "previews" / "galleries"
        gallery.mkdir(parents=True, exist_ok=True)
        create_contact_sheet(entries, gallery / f"all-{len(designs)}-designs-{len(palettes)}-palettes.jpg", cols=4)
        for design in designs:
            design_entries = [entry for entry in entries if entry[0] == design]
            create_contact_sheet(design_entries, gallery / f"{design}-all-palettes.jpg", cols=3)
        front_entries = []
        for design in designs:
            front_entries.append((design, palettes[0], root / "previews" / design / palettes[0] / "full-wrap.jpg"))
        create_contact_sheet(front_entries, gallery / "designs-first-palette.jpg", cols=max(1,len(front_entries)))

    if fonts.fallback_used:
        print("NOTICE: Poppins TTFs were not supplied; rendered with the first declared system fallback (DejaVu Sans).")
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate logo-free Reliable AI Agents KDP and Leanpub covers.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--dpi", type=int, default=120, help="Preview DPI (120); use 240 for Leanpub and 600 for print exports.")
    parser.add_argument("--font-dir", type=Path, default=None, help="Folder containing the four Poppins TTF files.")
    parser.add_argument("--design", choices=tuple(DESIGNS), default=None)
    parser.add_argument("--palette", choices=PRODUCTION_PALETTE_SLUGS, default=None)
    parser.add_argument("--proof-matrix", action="store_true", help="Generate previews for all selected designs and palettes.")
    parser.add_argument("--print-export", action="store_true", help="Generate one selected design/palette at 600 DPI.")
    parser.add_argument("--print-candidates", action="store_true", help="Generate all 39 design/palette KDP full-wrap exports and Leanpub fronts at 600 DPI.")
    parser.add_argument("--leanpub-candidates", action="store_true", help="Generate front-only Leanpub images; no back, spine or bleed.")
    args = parser.parse_args()
    try:
        validate_geometry(args.dpi)
        validate_palette_contrast()
        if sum(bool(x) for x in (args.print_export,args.print_candidates,args.leanpub_candidates)) > 1:
            raise ValueError("Choose only one print or Leanpub export mode")
        print_export = args.print_export or args.print_candidates
        if print_export and args.dpi != 600:
            raise ValueError("KDP print exports require --dpi 600")
        if args.leanpub_candidates and args.dpi < 180:
            raise ValueError("Leanpub exports require --dpi >= 180")
        if (args.print_candidates or args.leanpub_candidates) and args.proof_matrix:
            raise ValueError("Candidate export modes cannot be combined with --proof-matrix")
        if args.print_candidates or args.leanpub_candidates or args.proof_matrix:
            designs = [args.design] if args.design else list(DESIGNS)
            palettes = [args.palette] if args.palette else list(PRODUCTION_PALETTE_SLUGS)
        elif args.print_export:
            if not args.design or not args.palette:
                raise ValueError("For --print-export specify one --design and one --palette")
            designs = [args.design]; palettes = [args.palette]
        else:
            designs = [args.design or "circuit"]
            palettes = [args.palette or DEFAULT_PALETTE.slug]
        outputs = generate_matrix(args.root,args.dpi,args.font_dir,designs,palettes,print_export,args.leanpub_candidates)
        if args.leanpub_candidates:
            print(f"Front-only Leanpub files: {len(outputs)} in {args.root/'OUTPUT'/'LEANPUB'}")
        if print_export:
            print(f"KDP and Leanpub exports written under {args.root/'OUTPUT'}")
        print(f"Geometry validated: {PAGE_W_IN:.3f} x {PAGE_H_IN:.3f} in; DPI={args.dpi}; designs={len(designs)}; palettes={len(palettes)}; author-logo=disabled")
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__=="__main__":
    raise SystemExit(main())
