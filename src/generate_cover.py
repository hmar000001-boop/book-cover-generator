#!/usr/bin/env python3
"""Reliable AI Agents — hardcover and paperback KDP cover generator.

Active artwork: Circuit only.
Active colorways: Olive & Parchment, Midnight, and Terracotta & Ink.
Both print bindings use the author's supplied 530-page measurements.

Use --dpi 120 --proof-matrix for both six-option review matrices.
Use --dpi 600 --print-candidates for all six full-wrap KDP exports.
Use --dpi 600 --leanpub-candidates for the paperback front-only Leanpub files.
Poppins may be supplied with --font-dir; otherwise the declared fallback is used.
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
# PRINT SPECIFICATIONS — user-supplied KDP measurements
# ---------------------------------------------------------------------------
MM_PER_IN = 25.4
REFERENCE_DPI = 600


@dataclass(frozen=True)
class CoverFormat:
    slug: str
    label: str
    trim_w_in: float
    trim_h_in: float
    spine_w_in: float
    page_w_in: float
    page_h_in: float
    wrap_x_in: float
    wrap_y_in: float
    board_extra_w_in: float
    board_extra_h_in: float
    safe_margin_in: float
    hinge_in: float
    barcode_w_in: float = 2.0
    barcode_h_in: float = 1.2


COVER_FORMATS: dict[str, CoverFormat] = {
    "hardcover": CoverFormat(
        slug="hardcover",
        label="Hardcover",
        trim_w_in=8.25,
        trim_h_in=11.0,
        spine_w_in=1.433,
        page_w_in=19.508,
        page_h_in=12.417,
        wrap_x_in=15.0 / MM_PER_IN,
        wrap_y_in=15.0 / MM_PER_IN,
        board_extra_w_in=5.0 / MM_PER_IN,
        board_extra_h_in=6.0 / MM_PER_IN,
        safe_margin_in=16.0 / MM_PER_IN,
        hinge_in=10.0 / MM_PER_IN,
    ),
    "paperback": CoverFormat(
        slug="paperback",
        label="Paperback",
        trim_w_in=8.5,
        trim_h_in=11.0,
        spine_w_in=1.194,
        page_w_in=18.444,
        page_h_in=11.250,
        wrap_x_in=0.125,
        wrap_y_in=0.125,
        board_extra_w_in=0.0,
        board_extra_h_in=0.0,
        safe_margin_in=0.125,
        hinge_in=0.0,
    ),
}
FORMAT_SLUGS = ("hardcover", "paperback")
DEFAULT_FORMAT = "paperback"


@dataclass(frozen=True)
class Layout:
    dpi: int
    binding: str = DEFAULT_FORMAT

    @property
    def spec(self) -> CoverFormat:
        try:
            return COVER_FORMATS[self.binding]
        except KeyError as exc:
            raise ValueError(f"Unknown binding format: {self.binding}") from exc

    def px(self, value_in: float) -> int:
        return round(value_in * self.dpi)

    @property
    def canvas_w(self) -> int:
        return self.px(self.spec.page_w_in)

    @property
    def canvas_h(self) -> int:
        return self.px(self.spec.page_h_in)

    @property
    def bleed(self) -> int:
        # Kept as a compatibility name for the outside wrap/bleed offset.
        return self.px(self.spec.wrap_y_in)

    @property
    def back_x0(self) -> int:
        return self.px(self.spec.wrap_x_in)

    @property
    def back_x1(self) -> int:
        return self.px(self.spec.wrap_x_in + self.spec.trim_w_in + self.spec.board_extra_w_in)

    @property
    def spine_x0(self) -> int:
        return self.back_x1

    @property
    def spine_x1(self) -> int:
        return self.px(
            self.spec.wrap_x_in + self.spec.trim_w_in
            + self.spec.board_extra_w_in + self.spec.spine_w_in
        )

    @property
    def front_x0(self) -> int:
        return self.spine_x1

    @property
    def front_x1(self) -> int:
        return self.px(
            self.spec.wrap_x_in + 2 * (self.spec.trim_w_in + self.spec.board_extra_w_in)
            + self.spec.spine_w_in
        )

    @property
    def back_width_px(self) -> int:
        return self.back_x1 - self.back_x0

    @property
    def spine_width_px(self) -> int:
        return self.spine_x1 - self.spine_x0

    @property
    def front_width_px(self) -> int:
        return self.front_x1 - self.front_x0

    @property
    def spine_center(self) -> int:
        return (self.spine_x0 + self.spine_x1) // 2

    @property
    def front_center(self) -> int:
        return (self.front_x0 + self.front_x1) // 2

    @property
    def back_face_x0(self) -> int:
        return self.px(self.spec.wrap_x_in + self.spec.board_extra_w_in / 2)

    @property
    def back_face_x1(self) -> int:
        return self.px(
            self.spec.wrap_x_in + self.spec.board_extra_w_in / 2 + self.spec.trim_w_in
        )

    @property
    def front_face_x0(self) -> int:
        return self.px(
            self.spec.wrap_x_in + self.spec.trim_w_in
            + self.spec.board_extra_w_in + self.spec.spine_w_in
            + self.spec.board_extra_w_in / 2
        )

    @property
    def front_face_x1(self) -> int:
        return self.px(
            self.spec.wrap_x_in + self.spec.trim_w_in
            + self.spec.board_extra_w_in + self.spec.spine_w_in
            + self.spec.board_extra_w_in / 2 + self.spec.trim_w_in
        )

    @property
    def trim_y0(self) -> int:
        return self.px(self.spec.wrap_y_in + self.spec.board_extra_h_in / 2)

    @property
    def trim_y1(self) -> int:
        return self.trim_y0 + self.px(self.spec.trim_h_in)

    @property
    def front_safe_x0(self) -> int:
        face_safe = self.front_face_x0 + self.px(self.spec.safe_margin_in)
        hinge_safe = self.front_x0 + self.px(self.spec.hinge_in)
        return max(face_safe, hinge_safe)

    @property
    def front_safe_x1(self) -> int:
        return self.front_face_x1 - self.px(self.spec.safe_margin_in)

    @property
    def front_safe_width_px(self) -> int:
        return self.front_safe_x1 - self.front_safe_x0

    @property
    def back_safe_x0(self) -> int:
        return self.back_face_x0 + self.px(self.spec.safe_margin_in)

    @property
    def back_safe_x1(self) -> int:
        hinge_safe = self.back_x1 - self.px(self.spec.hinge_in)
        face_safe = self.back_face_x1 - self.px(self.spec.safe_margin_in)
        return min(hinge_safe, face_safe)

    @property
    def back_safe_width_px(self) -> int:
        return self.back_safe_x1 - self.back_safe_x0

    @property
    def safe_y0(self) -> int:
        return self.trim_y0 + self.px(self.spec.safe_margin_in)

    @property
    def safe_y1(self) -> int:
        return self.trim_y1 - self.px(self.spec.safe_margin_in)

    @property
    def barcode_rect(self) -> tuple[int, int, int, int]:
        if self.binding == "hardcover":
            # KDP hardcover: barcode at least 0.25 in clear of the 0.4 in hinge
            # and at least 0.76 in above the bottom edge of the book.
            barcode_right = self.back_x1 - self.px(self.spec.hinge_in + 0.25)
            barcode_bottom = self.trim_y1 - self.px(0.76)
        else:
            # Reserve a 2 x 1.2 in lower-right back-cover zone for KDP's barcode.
            barcode_right = self.back_face_x1 - self.px(0.125)
            barcode_bottom = self.trim_y1 - self.px(0.125)
        return (
            barcode_right - self.px(self.spec.barcode_w_in),
            barcode_bottom - self.px(self.spec.barcode_h_in),
            barcode_right,
            barcode_bottom,
        )

    @property
    def back_text_bottom_limit(self) -> int:
        barcode_top = self.barcode_rect[1]
        return min(self.safe_y1, barcode_top - self.px(0.12))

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
    "olive-parchment": Palette(
        "olive-parchment", "Olive & Parchment",
        (48, 55, 36), (91, 104, 67), (213, 198, 151), (245, 240, 221),
        (183, 147, 87), (42, 42, 29), (145, 132, 81), (224, 216, 187),
        (111, 124, 79), (221, 205, 158), (226, 163, 120),
    ),
    "midnight": Palette(
        "midnight", "Midnight",
        (10, 24, 48), (0, 80, 160), (0, 210, 230), (245, 248, 252),
        (200, 160, 50), (15, 35, 65), (180, 140, 40), (200, 220, 240),
        (0, 153, 235), (200, 160, 60), (245, 165, 75),
    ),
    "terracotta-ink": Palette(
        "terracotta-ink", "Terracotta & Ink",
        (105, 48, 37), (151, 83, 66), (238, 185, 126), (250, 238, 220),
        (218, 159, 102), (54, 31, 26), (201, 132, 86), (238, 210, 181),
        (177, 105, 79), (244, 194, 137), (255, 207, 157),
    ),
}
PRODUCTION_PALETTE_SLUGS = ("olive-parchment", "midnight", "terracotta-ink")
DEFAULT_PALETTE = PALETTES["midnight"]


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
        return round(layout.safe_y0 + pad + visible_h / 2)
    if end == "bottom":
        return round(layout.safe_y1 - pad - visible_h / 2)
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
    "circuit": "Circuit Architecture",
}
DESIGN_SHORT = {
    "circuit": "Circuit Architecture",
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


def draw_background(img: Image.Image, design: str, p: Palette, layout: Layout) -> None:
    if design != "circuit":
        raise ValueError(f"Unknown design: {design}")
    d = ImageDraw.Draw(img)
    # Keep the established circuit-trace treatment; the same palette is used
    # consistently over the back, spine, front, and outer wrap background.
    draw_circuit(d, layout.front_x0, min(layout.front_x0 + u(750, layout.dpi), layout.front_x1),
                 layout.canvas_h, 1, p.circuit, layout.dpi)
    draw_circuit(d, max(layout.front_x1 - u(750, layout.dpi), layout.front_x0), layout.front_x1,
                 layout.canvas_h, 2, p.circuit, layout.dpi)
    draw_circuit(d, layout.back_x0, min(layout.back_x0 + u(600, layout.dpi), layout.back_x1),
                 layout.canvas_h, 3, p.circuit, layout.dpi)
    draw_circuit(d, max(layout.spine_x0 - u(600, layout.dpi), layout.back_x0), layout.spine_x0,
                 layout.canvas_h, 4, p.circuit, layout.dpi)



def build_leanpub_images(front: Image.Image, background: RGB) -> tuple[Image.Image, Image.Image, Image.Image]:
    """Return native 600-PPI PNG master, padded 2:3 600-PPI master, and upload JPEG source."""
    if front.size != (5100, 6600):
        raise ValueError(f"Expected exact 8.5x11-inch front at 600 PPI (5100x6600), got {front.size}")
    native = front.copy()
    padded = Image.new("RGB", (5100, 7650), background)
    padded.paste(native, (0, (7650 - 6600) // 2))
    upload = padded.resize((1800, 2700), Image.Resampling.LANCZOS)
    return native, padded, upload


def draw_cover(
    fonts: FontLoader,
    p: Palette,
    design: str,
    binding: str = DEFAULT_FORMAT,
) -> Image.Image:
    """Render a full-wrap cover for one binding, palette, and active design."""
    dpi = fonts.dpi
    layout = Layout(dpi, binding)
    img = Image.new("RGB", (layout.canvas_w, layout.canvas_h), p.background)
    draw_background(img, design, p, layout)
    draw = ImageDraw.Draw(img)

    # Keep the divider treatment aligned to the spine, across the full wrap.
    spine_divider = tuple(max(0, int(c * .72)) for c in p.circuit)
    draw.rectangle([layout.spine_x0, 0, layout.spine_x0 + u(4, dpi), layout.canvas_h], fill=spine_divider)
    draw.rectangle([layout.spine_x1 - u(4, dpi), 0, layout.spine_x1, layout.canvas_h], fill=spine_divider)

    # Spine typography stays inside the binding-specific safe vertical range.
    spine_font = fonts.get("Bold", 138)
    edition_img = rotated_text_image(SPINE_LABEL, spine_font, p.badge, dpi)
    author_img = rotated_text_image(AUTHOR, spine_font, p.primary, dpi)
    edition_y = spine_end_center_y(layout, edition_img, "top", dpi)
    title_y = (layout.safe_y0 + layout.safe_y1) // 2
    author_spine_y = spine_end_center_y(layout, author_img, "bottom", dpi)
    draw_rotated_text(img, SPINE_LABEL, spine_font, p.badge, layout.spine_center, edition_y, dpi)
    draw_rotated_text(img, SPINE_TITLE, spine_font, p.white, layout.spine_center, title_y, dpi)
    draw_rotated_text(img, AUTHOR, spine_font, p.primary, layout.spine_center, author_spine_y, dpi)

    # Front-cover hierarchy remains unchanged, but is constrained to the actual
    # binding-specific safe area (including the hardcover hinge clearance).
    fcx = layout.front_center
    front_safe_w = layout.front_safe_width_px
    title_target = int(front_safe_w * .90)
    badge_font = fonts.get("Bold", 138)
    badge_w, badge_h = text_size(draw, BADGE_LINE, badge_font)
    pill_pad_x = u(78, dpi)
    pill_pad_y = u(32, dpi)
    pill_w = badge_w + 2 * pill_pad_x
    pill_h = badge_h + 2 * pill_pad_y + u(8, dpi)
    pill_x = fcx - pill_w // 2
    pill_y = layout.safe_y0

    main_title_font = fit_font(draw, fonts, MAIN_TITLE_LINES[0], title_target, 720, 100)
    for test_line in MAIN_TITLE_LINES[1:]:
        candidate = fit_font(draw, fonts, test_line, title_target, 720, 100)
        if candidate.size < main_title_font.size:
            main_title_font = candidate
    main_size = main_title_font.size
    title_heights = [text_size(draw, line, main_title_font)[1] for line in MAIN_TITLE_LINES]
    title_gap = u(round(720 * .20), dpi)

    descriptor_font = fit_font(draw, fonts, TITLE_DESCRIPTOR, int(front_safe_w * .88), 188, 120)
    descriptor_size = descriptor_font.size
    descriptor_h = text_size(draw, TITLE_DESCRIPTOR, descriptor_font)[1]
    subtitle_font = fit_font(draw, fonts, max(SUBTITLE_LINES, key=len), int(front_safe_w * .90), 165, 150, "SemiBold")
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
    author_y = layout.safe_y1 - u(425, dpi)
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

    # Back-cover copy retains its wording and hierarchy. The lower-right
    # barcode area is reserved and intentionally contains no cover text.
    content_w = min(int(layout.back_safe_width_px * .75), u(3060, dpi))
    content_x0 = (layout.back_safe_x0 + layout.back_safe_x1 - content_w) // 2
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

    back_y = layout.safe_y0 + u(135, dpi)
    back_y = draw_zone(back_y, "ABOUT THIS BOOK", paragraph_lines(ABOUT_BOOK_PARAGRAPHS))
    back_y = separate_zone(back_y)
    back_y = draw_zone(back_y, "ABOUT THE AUTHOR", paragraph_lines(ABOUT_AUTHOR_PARAGRAPHS))
    back_y = separate_zone(back_y)
    back_y = draw_zone(back_y, "OTHER BOOKS BY THE AUTHOR", paragraph_lines(OTHER_BOOKS))

    if back_y > layout.back_text_bottom_limit:
        raise RuntimeError(
            f"Back-cover text overlaps the reserved barcode/safe area: "
            f"bottom={back_y}px, limit={layout.back_text_bottom_limit}px ({binding})"
        )
    if subtitle_bottom > contributor_y:
        raise RuntimeError("Front subtitle overlaps contributor line")
    if contributor_y + contributor_h > author_y - u(300, dpi):
        raise RuntimeError("Contributor line is too close to author line")
    if pill_y < layout.safe_y0:
        raise RuntimeError("Badge enters the front-cover safe margin")
    if pill_x < layout.front_safe_x0 or pill_x + pill_w > layout.front_safe_x1:
        raise RuntimeError("Badge exceeds the front-cover safe width")
    print(
        f"{binding} / {design} / {p.slug}: {layout.canvas_w}x{layout.canvas_h}px "
        f"at {dpi} DPI; fonts={main_size}/{descriptor_size}/{subtitle_font.size}; "
        f"back-bottom={back_y}; barcode-top={layout.barcode_rect[1]}"
    )
    return img


def validate_geometry(dpi: int, binding: str | None = None) -> None:
    selected = [binding] if binding else list(FORMAT_SLUGS)
    for slug in selected:
        if slug not in COVER_FORMATS:
            raise ValueError(f"Unknown binding format: {slug}")
        spec = COVER_FORMATS[slug]
        board_w = spec.trim_w_in + spec.board_extra_w_in
        board_h = spec.trim_h_in + spec.board_extra_h_in
        if slug == "paperback":
            computed_w = 2 * spec.trim_w_in + spec.spine_w_in + 2 * spec.wrap_x_in
            computed_h = spec.trim_h_in + 2 * spec.wrap_y_in
        else:
            computed_w = 2 * board_w + spec.spine_w_in + 2 * spec.wrap_x_in
            computed_h = board_h + 2 * spec.wrap_y_in
        if not math.isclose(spec.page_w_in, computed_w, abs_tol=0.001):
            raise ValueError(f"{slug} width mismatch: supplied {spec.page_w_in} vs computed {computed_w:.6f}")
        if not math.isclose(spec.page_h_in, computed_h, abs_tol=0.001):
            raise ValueError(f"{slug} height mismatch: supplied {spec.page_h_in} vs computed {computed_h:.6f}")
        layout = Layout(dpi, slug)
        if layout.spine_width_px != round(spec.spine_w_in * dpi):
            raise ValueError(f"{slug} spine pixel width mismatch")
        if layout.back_face_x1 - layout.back_face_x0 != round(spec.trim_w_in * dpi):
            raise ValueError(f"{slug} back trim width mismatch")
        if layout.front_face_x1 - layout.front_face_x0 != round(spec.trim_w_in * dpi):
            raise ValueError(f"{slug} front trim width mismatch")
        if layout.trim_y1 - layout.trim_y0 != round(spec.trim_h_in * dpi):
            raise ValueError(f"{slug} trim height mismatch")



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
    """Create a comparison sheet for one binding's active palette choices."""
    thumb_w = 650 if cols >= 3 else 960
    with Image.open(files[0][2]) as sample:
        aspect = sample.height / sample.width
    thumb_h = round(thumb_w * aspect)
    pad, label_h, gap = 24, 48, 18
    rows = math.ceil(len(files) / cols)
    sheet = Image.new(
        "RGB",
        (pad * 2 + cols * thumb_w + (cols - 1) * gap,
         pad * 2 + rows * (thumb_h + label_h) + (rows - 1) * gap),
        (21, 27, 37),
    )
    d = ImageDraw.Draw(sheet)
    title_font = ImageFont.truetype(FALLBACKS["Bold"][0], 18 if cols >= 3 else 25)
    detail_font = ImageFont.truetype(FALLBACKS["Regular"][0], 14 if cols >= 3 else 18)
    for i, (design, palette, path) in enumerate(files):
        with Image.open(path) as source:
            im = source.convert("RGB")
        im.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        x = pad + (i % cols) * (thumb_w + gap)
        y = pad + (i // cols) * (thumb_h + label_h + gap)
        d.text((x, y), DESIGN_SHORT[design], font=title_font, fill=(244, 246, 250))
        d.text((x, y + 25), PALETTES[palette].name, font=detail_font, fill=(204, 211, 222))
        sheet.paste(im, (x, y + label_h))
        im.close()
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, format="JPEG", quality=94, optimize=True, progressive=True)
    sheet.close()


def save_leanpub_exports(
    img: Image.Image, root: Path, design: str, palette: Palette, source_dpi: int = 600
) -> tuple[Path, Path, Path]:
    """Write front-only paperback masters plus the 1800x2700 Leanpub upload JPEG."""
    layout = Layout(source_dpi, "paperback")
    expected_size = (layout.canvas_w, layout.canvas_h)
    if source_dpi != 600 or img.size != expected_size:
        raise ValueError("Leanpub master export requires the exact 600-DPI paperback full-wrap source")
    front = img.crop((layout.front_face_x0, layout.trim_y0, layout.front_face_x1, layout.trim_y1))
    native, padded, upload = build_leanpub_images(front, palette.background)
    out = root / "OUTPUT" / "LEANPUB" / design / palette.slug
    out.mkdir(parents=True, exist_ok=True)
    stem = f"reliable-ai-agents-{design}-{palette.slug}"
    native_path = out / f"{stem}-front-native-5100x6600-600ppi.png"
    padded_path = out / f"{stem}-front-2x3-master-5100x7650-600ppi.png"
    upload_path = out / f"{stem}-leanpub-upload-1800x2700.jpg"
    native.save(native_path, format="PNG", dpi=(600, 600), optimize=False, compress_level=1)
    padded.save(padded_path, format="PNG", dpi=(600, 600), optimize=False, compress_level=1)
    upload.save(upload_path, format="JPEG", quality=95, optimize=True, progressive=True, dpi=(300, 300))
    native.close(); padded.close(); upload.close(); front.close()
    return native_path, padded_path, upload_path


def save_print_export(
    img: Image.Image, root: Path, design: str, palette: Palette, binding: str
) -> tuple[Path, Path, Path]:
    """Write one 600-DPI KDP full-wrap PNG/PDF and review JPEG."""
    layout = Layout(600, binding)
    if img.size != (layout.canvas_w, layout.canvas_h):
        raise ValueError(f"{binding} print export requires --dpi 600 and its exact page dimensions")
    out = root / "OUTPUT" / "KDP" / binding / design / palette.slug
    out.mkdir(parents=True, exist_ok=True)
    stem = f"reliable-ai-agents-{binding}-{design}-{palette.slug}"
    png = out / f"{stem}.png"
    pdf_path = out / f"{stem}.pdf"
    preview_path = out / f"{stem}-preview.jpg"
    img.save(png, format="PNG", dpi=(600, 600), optimize=False, compress_level=1)
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas as rl_canvas
    page_w = layout.spec.page_w_in * 72
    page_h = layout.spec.page_h_in * 72
    pdf = rl_canvas.Canvas(str(pdf_path), pagesize=(page_w, page_h), pageCompression=1)
    pdf.setTitle(BOOK_TITLE)
    pdf.setAuthor(AUTHOR)
    pdf.setSubject(
        f"KDP {binding} full-wrap cover; {design}; {palette.name}; 600 DPI raster; "
        "barcode area reserved; no barcode artwork; no logo"
    )
    pdf.drawImage(ImageReader(img), 0, 0, width=page_w, height=page_h, preserveAspectRatio=False, mask="auto")
    pdf.showPage(); pdf.save()
    preview = img.copy()
    preview.thumbnail((2800, 1800), Image.Resampling.LANCZOS)
    preview.save(preview_path, format="JPEG", quality=94, optimize=True, progressive=True)
    preview.close()
    if binding == "paperback":
        save_leanpub_exports(img, root, design, palette, source_dpi=600)
    return png, pdf_path, preview_path


def generate_matrix(
    root: Path,
    dpi: int,
    font_dir: Path | None,
    bindings: list[str],
    designs: list[str],
    palettes: list[str],
    print_export: bool = False,
    leanpub_only: bool = False,
) -> list[Path]:
    fonts = FontLoader(dpi, font_dir)
    outputs: list[Path] = []
    entries_by_binding: dict[str, list[tuple[str, str, Path]]] = {binding: [] for binding in bindings}
    for binding in bindings:
        layout = Layout(dpi, binding)
        for design in designs:
            for palette_slug in palettes:
                palette = palette_for_proof(palette_slug)
                image = draw_cover(fonts, palette, design, binding)
                if leanpub_only:
                    native_path, padded_path, upload_path = save_leanpub_exports(
                        image, root, design, palette, source_dpi=dpi
                    )
                    outputs.extend((native_path, padded_path, upload_path))
                    image.close()
                    continue
                if print_export:
                    png_path, pdf_path, preview_path = save_print_export(
                        image, root, design, palette, binding
                    )
                    outputs.extend((png_path, pdf_path, preview_path))
                    image.close()
                    continue

                folder = root / "previews" / binding / design / palette_slug
                folder.mkdir(parents=True, exist_ok=True)
                full = folder / "full-wrap.jpg"
                save_preview(image, full)
                front = image.crop((layout.front_face_x0, layout.trim_y0, layout.front_face_x1, layout.trim_y1))
                front.save(folder / "front.jpg", format="JPEG", quality=94, optimize=True)
                front.close()
                back = image.crop((layout.back_face_x0, layout.trim_y0, layout.back_face_x1, layout.trim_y1))
                back.save(folder / "back.jpg", format="JPEG", quality=94, optimize=True)
                back.close()
                image.close()
                outputs.append(full)
                entries_by_binding[binding].append((design, palette_slug, full))

    if not print_export and not leanpub_only:
        gallery = root / "previews" / "galleries"
        for binding, entries in entries_by_binding.items():
            if entries:
                create_contact_sheet(
                    entries,
                    gallery / f"{binding}-circuit-three-palettes.jpg",
                    cols=3,
                )
    if fonts.fallback_used:
        print("NOTICE: Poppins TTFs were not supplied; rendered with the first declared system fallback (DejaVu Sans).")
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate logo-free KDP hardcover and paperback covers.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--dpi", type=int, default=120, help="Preview DPI; KDP print exports require 600 DPI.")
    parser.add_argument("--font-dir", type=Path, default=None, help="Folder containing the four Poppins TTF files.")
    parser.add_argument("--binding", choices=FORMAT_SLUGS, default=None, help="Select hardcover or paperback; otherwise both for proof/production.")
    parser.add_argument("--design", choices=tuple(DESIGNS), default=None)
    parser.add_argument("--palette", choices=PRODUCTION_PALETTE_SLUGS, default=None)
    parser.add_argument("--proof-matrix", action="store_true", help="Preview both bindings across the three active palettes.")
    parser.add_argument("--print-export", action="store_true", help="Generate one selected binding/design/palette at 600 DPI.")
    parser.add_argument("--print-candidates", action="store_true", help="Generate both KDP bindings across the three active palettes at 600 DPI.")
    parser.add_argument("--leanpub-candidates", action="store_true", help="Generate paperback front-only Leanpub images; no back or spine.")
    args = parser.parse_args()
    try:
        validate_geometry(args.dpi, args.binding)
        validate_palette_contrast()
        if sum(bool(x) for x in (args.print_export, args.print_candidates, args.leanpub_candidates)) > 1:
            raise ValueError("Choose only one print or Leanpub export mode")
        print_export = args.print_export or args.print_candidates
        if print_export and args.dpi != 600:
            raise ValueError("KDP print exports require --dpi 600")
        if args.leanpub_candidates and args.dpi < 180:
            raise ValueError("Leanpub exports require --dpi >= 180")
        if (args.print_candidates or args.leanpub_candidates) and args.proof_matrix:
            raise ValueError("Candidate export modes cannot be combined with --proof-matrix")
        if args.leanpub_candidates and args.binding == "hardcover":
            raise ValueError("Leanpub front-only output is derived from the paperback format")

        if args.print_export:
            if not args.binding or not args.design or not args.palette:
                raise ValueError("For --print-export specify --binding, --design, and --palette")
            bindings = [args.binding]
        elif args.leanpub_candidates:
            bindings = ["paperback"]
        elif args.proof_matrix or args.print_candidates:
            bindings = [args.binding] if args.binding else list(FORMAT_SLUGS)
        else:
            bindings = [args.binding or DEFAULT_FORMAT]

        designs = [args.design] if args.design else list(DESIGNS)
        palettes = [args.palette] if args.palette else list(PRODUCTION_PALETTE_SLUGS)
        outputs = generate_matrix(
            args.root, args.dpi, args.font_dir, bindings, designs, palettes,
            print_export, args.leanpub_candidates,
        )
        if args.leanpub_candidates:
            print(f"Front-only Leanpub files: {len(outputs)} in {args.root / 'OUTPUT' / 'LEANPUB'}")
        elif print_export:
            print(f"KDP print files written under {args.root / 'OUTPUT' / 'KDP'}")
            if "paperback" in bindings:
                print("Matching paperback Leanpub front files were generated for the selected colorways.")
        print(
            f"Geometry validated for {', '.join(bindings)}; DPI={args.dpi}; "
            f"designs={len(designs)}; palettes={len(palettes)}; author-logo=disabled"
        )
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__=="__main__":
    raise SystemExit(main())
