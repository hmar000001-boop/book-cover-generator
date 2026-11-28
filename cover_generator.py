#!/usr/bin/env python3

import os
from dataclasses import dataclass
from typing import Tuple

from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas as rl_canvas

# =============================================================================
# KDP TEMPLATE — exact measurements supplied by the user
# =============================================================================
DPI = 600
FULL_W_IN = 18.698
FULL_H_IN = 11.250
SPINE_IN = 1.448
TRIM_W_IN = 8.5
TRIM_H_IN = 11.0
BLEED_IN = 0.125

W = round(FULL_W_IN * DPI)
H = round(FULL_H_IN * DPI)
BLEED = round(BLEED_IN * DPI)
SPINE_X0 = round((BLEED_IN + TRIM_W_IN) * DPI)
SPINE_X1 = SPINE_X0 + round(SPINE_IN * DPI)
FRONT_X0 = SPINE_X1
FRONT_X1 = W - BLEED

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.environ.get("FONT_DIR", os.path.join(PROJECT_DIR, "fonts"))
ASSET_DIR = os.path.join(PROJECT_DIR, "assets")
OUTPUT_DIR = os.path.join(PROJECT_DIR, "output")

# =============================================================================
# BOOK CONTENT
# =============================================================================
SERIES_NAME = "PRODUCTION AI ENGINEERING"
TITLE = "Reliable AI Agents: Architecture and Implementation"
TITLE_LINES = ["Reliable AI Agents", "Architecture and Implementation"]
SUBTITLE_LINES = [
    "Memory, Planning, and Recovery",
    "for Production Systems",
    "Using Java, LangChain4j, and LangGraph4j",
]
SPINE_TITLE = "Reliable AI Agents"
AUTHOR = "HAYTHEM ABER"

# Intentionally empty for now. Keep the back-cover structure unchanged;
# replace these paragraphs when the final book description is provided.
ABOUT_BOOK = []

ABOUT_AUTHOR = (
    "Haythem Aber is a Tunisian software engineer based in Canada with over a decade "
    "of experience architecting production-grade systems. Having engaged with agentic AI "
    "since its earliest stages, he has explored the technology from the ground floor, "
    "moving beyond theory into hands-on implementation."
)
ABOUT_AUTHOR_2 = (
    "Haythem’s perspective is defined by a core engineering conviction: the architectural "
    "rigors required to maintain a distributed system in production are the same ones that "
    "determine the success of an agent ecosystem."
)
SERIES_TEXT = "Production AI Engineering"

CONTRIBUTOR_LABEL = "with contributions by "
CONTRIBUTOR_NAME = "Jihen Fatnassi"

# =============================================================================
# OFFICIAL / CONFIGURABLE BRAND ASSETS
# =============================================================================
# LangGraph official light lockup, from LangChain's official brand-assets page.
LANGGRAPH_URL = (
    "https://cdn.prod.website-files.com/65b8cd72835ceeacd4449a53/"
    "6a994264a64b3afcdd880f6b_LangGraph_OSS%20Lockup_light%201.svg"
)
# Java: use Duke, the open-source Java mascot, rather than the Coffee Cup logo.
# Oracle's current Java branding guidance says the Coffee Cup requires a written
# commercial trademark license; Duke is the recommended open-source Java mark.
DUKE_URL = "https://cr.openjdk.org/~jeff/Duke/png/Thumbsup2.png"

# CI downloads these files. The generator also accepts user-supplied assets.
JAVA_ASSET = os.path.join(ASSET_DIR, "duke.png")
LANGGRAPH_ASSET = os.path.join(ASSET_DIR, "langgraph.svg")

# =============================================================================
# FONTS
# =============================================================================
STYLE_FILES = {
    "Regular": "Poppins-Regular.ttf",
    "Italic": "Poppins-Italic.ttf",
    "SemiBold": "Poppins-SemiBold.ttf",
    "Bold": "Poppins-Bold.ttf",
}


def fnt(style: str, size: int):
    filename = STYLE_FILES[style]
    candidates = [
        os.path.join(FONT_DIR, filename),
        f"/usr/share/fonts/truetype/poppins/{filename}",
        f"/usr/share/fonts/opentype/poppins/{filename}",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf" if style != "Italic" else "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    raise FileNotFoundError(f"Font not found: {filename}")


def text_size(draw, text, font):
    bb = draw.textbbox((0, 0), text, font=font)
    return bb[2] - bb[0], bb[3] - bb[1]


def center_text(draw, text, font, y, color, cx):
    w, _ = text_size(draw, text, font)
    draw.text((cx - w // 2, y), text, font=font, fill=color)


def fit_font(draw, text, style, max_width, start, stop=70, step=4):
    for size in range(start, stop - 1, -step):
        font = fnt(style, size)
        if text_size(draw, text, font)[0] <= max_width:
            return font, size
    return fnt(style, stop), stop


def rotated_text(img, text, font, color, cx, cy):
    tmp = Image.new("RGBA", (4200, 420), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    w, h = text_size(td, text, font)
    td.text(((4200 - w) // 2, (420 - h) // 2), text, font=font, fill=color)
    rot = tmp.rotate(-90, expand=True)
    img.paste(rot, (cx - rot.width // 2, cy - rot.height // 2), rot)


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines, current = [], []
    for word in words:
        trial = " ".join(current + [word])
        if current and text_size(draw, trial, font)[0] > max_width:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    return lines


@dataclass(frozen=True)
class Theme:
    name: str
    background: Tuple[int, int, int]
    main: Tuple[int, int, int]
    muted: Tuple[int, int, int]
    accent: Tuple[int, int, int]
    accent2: Tuple[int, int, int]
    rule: Tuple[int, int, int]
    back_label: Tuple[int, int, int]
    back_rule: Tuple[int, int, int]


# Three visual treatments. Same original margins / padding / information layout;
# only typography treatment and color language change.
THEMES = [
    Theme(
        "01_graphite_mint",
        (9, 14, 18), (245, 248, 250), (163, 174, 184),
        (55, 231, 195), (255, 121, 73), (43, 58, 67),
        (55, 231, 195), (43, 58, 67),
    ),
    Theme(
        "02_deep_blue_cyan",
        (8, 22, 39), (246, 249, 252), (170, 191, 207),
        (75, 201, 255), (245, 184, 70), (39, 72, 98),
        (75, 201, 255), (39, 72, 98),
    ),
    Theme(
        "03_charcoal_coral",
        (18, 18, 20), (248, 246, 240), (180, 177, 173),
        (255, 106, 91), (242, 190, 82), (57, 57, 61),
        (255, 106, 91), (57, 57, 61),
    ),
]


def load_brand_assets():
    assets = {}
    if os.path.exists(JAVA_ASSET):
        try:
            assets["java"] = Image.open(JAVA_ASSET).convert("RGBA")
        except Exception as exc:
            print(f"Warning: could not load Java/Duke asset: {exc}")
    if os.path.exists(LANGGRAPH_ASSET):
        assets["langgraph_svg"] = LANGGRAPH_ASSET
    return assets


def draw_brand_strip(draw, theme, cx, y, max_width, assets):
    """Small technology strip; no graphs or illustrations beyond official marks."""
    label_font = fnt("SemiBold", 44)
    small_font = fnt("Regular", 34)

    # Technology names are always explicit so the stack is readable even if an
    # asset is unavailable in a local run.
    java_text = "JAVA"
    lang_text = "LANGGRAPH4J"
    lc4j_text = "LANGCHAIN4J"

    # Render as a restrained row with clear spacing and a thin rule.
    total_text = f"{java_text}   ·   {lc4j_text}   ·   {lang_text}"
    tw, th = text_size(draw, total_text, label_font)
    x = cx - min(tw, max_width) // 2
    draw.text((x, y), total_text, font=label_font, fill=theme.main)

    # Logos sit above the names, aligned to the same visual center.
    logo_y = y - 118
    if "java" in assets:
        logo = assets["java"].copy()
        logo.thumbnail((120, 100), Image.Resampling.LANCZOS)
        draw_x = cx - 440
        draw.bitmap((draw_x, logo_y), logo, fill=None)
    else:
        draw.rounded_rectangle([cx - 440, logo_y, cx - 340, logo_y + 80], radius=12, outline=theme.accent2, width=4)

    # LangGraph SVG is converted to PNG in CI; keep the text fallback if a local
    # environment does not have the conversion dependency.
    lg_png = os.path.join(ASSET_DIR, "langgraph.png")
    if os.path.exists(lg_png):
        logo = Image.open(lg_png).convert("RGBA")
        logo.thumbnail((260, 90), Image.Resampling.LANCZOS)
        draw.bitmap((cx + 225, logo_y), logo, fill=None)
    else:
        draw.rounded_rectangle([cx + 225, logo_y, cx + 485, logo_y + 80], radius=12, outline=theme.accent, width=4)
        draw.text((cx + 245, logo_y + 18), "LangGraph", font=small_font, fill=theme.accent)

    # A small LangChain4j text lockup is deliberately retained because the book
    # uses LangChain4j, while the official LangGraph mark identifies the runtime.
    draw.line([(cx - 480, y + th + 35), (cx + 480, y + th + 35)], fill=theme.rule, width=4)


def draw_front(draw, theme, proposal, assets):
    # These are the same safe margins/padding logic as the original submitted
    # cover: 0.125in bleed plus generous 0.45in-ish internal front margins.
    fc_cx = (FRONT_X0 + FRONT_X1) // 2
    front_inner_x0 = FRONT_X0 + 270
    front_inner_x1 = FRONT_X1 - 270
    target_w = int((front_inner_x1 - front_inner_x0) * 0.90)

    # Series — replaces VOLUME X, same upper hierarchy position.
    series_font = fnt("Bold", 70)
    center_text(draw, SERIES_NAME, series_font, 190, theme.accent, fc_cx)

    # Title: two strong lines for much better visibility at thumbnail size.
    title_font, title_size = fit_font(draw, TITLE_LINES[0], "Bold", target_w, 650, 320, 4)
    second_font, second_size = fit_font(draw, TITLE_LINES[1], "Bold", target_w, 520, 260, 4)
    title_y = 850
    center_text(draw, TITLE_LINES[0], title_font, title_y, theme.main, fc_cx)
    title_h = text_size(draw, TITLE_LINES[0], title_font)[1]
    second_y = title_y + title_h + 38
    center_text(draw, TITLE_LINES[1], second_font, second_y, theme.accent, fc_cx)
    title_bottom = second_y + text_size(draw, TITLE_LINES[1], second_font)[1]

    # Strong separator and subtitle block — same generous vertical breathing room
    # as the original design, but with larger and clearer subtitle typography.
    rule_y = title_bottom + 175
    draw.rectangle([fc_cx - 310, rule_y, fc_cx + 310, rule_y + 12], fill=theme.accent2)

    sub_font, _ = fit_font(draw, SUBTITLE_LINES[0], "SemiBold", target_w, 120, 68, 2)
    sub2_font, _ = fit_font(draw, SUBTITLE_LINES[1], "SemiBold", target_w, 120, 68, 2)
    sub3_font, _ = fit_font(draw, SUBTITLE_LINES[2], "SemiBold", target_w, 110, 62, 2)
    sy = rule_y + 95
    for line, font in zip(SUBTITLE_LINES, [sub_font, sub2_font, sub3_font]):
        center_text(draw, line, font, sy, theme.muted, fc_cx)
        sy += text_size(draw, line, font)[1] + 24

    # Technology marks / names, with no graph or decorative illustration.
    draw_brand_strip(draw, theme, fc_cx, sy + 125, target_w, assets)

    # Contributor — retained from original layout.
    label_font = fnt("Regular", 58)
    name_font = fnt("Bold", 58)
    lw, lh = text_size(draw, CONTRIBUTOR_LABEL, label_font)
    nw, _ = text_size(draw, CONTRIBUTOR_NAME, name_font)
    total = lw + nw
    cy = sy + 430
    draw.text((fc_cx - total // 2, cy), CONTRIBUTOR_LABEL, font=label_font, fill=theme.muted)
    draw.text((fc_cx - total // 2 + lw, cy), CONTRIBUTOR_NAME, font=name_font, fill=theme.accent)

    # Author — original bottom placement.
    author_font = fnt("Bold", 110)
    aw, _ = text_size(draw, AUTHOR, author_font)
    draw.text((fc_cx - aw // 2, H - BLEED - 500), AUTHOR, font=author_font, fill=theme.accent)


def draw_spine(img, theme):
    draw = ImageDraw.Draw(img)
    spine_cx = (SPINE_X0 + SPINE_X1) // 2
    draw.rectangle([SPINE_X0, 0, SPINE_X0 + 4, H], fill=theme.rule)
    draw.rectangle([SPINE_X1 - 4, 0, SPINE_X1, H], fill=theme.rule)
    rotated_text(img, SERIES_NAME, fnt("Bold", 62), theme.accent, spine_cx, int(H * 0.11))
    rotated_text(img, SPINE_TITLE, fnt("Bold", 140), theme.main, spine_cx, int(H * 0.50))
    rotated_text(img, AUTHOR, fnt("Bold", 90), theme.accent2, spine_cx, int(H * 0.89))


def draw_back_cover(draw, theme):
    # Kept intentionally close to the original submitted back-cover geometry.
    CONTENT_W = int((SPINE_X0 - BLEED) * 0.60)
    CONTENT_X0 = BLEED + ((SPINE_X0 - BLEED) - CONTENT_W) // 2
    CONTENT_X1 = CONTENT_X0 + CONTENT_W

    f_blabel = fnt("Bold", 90)
    f_body = fnt("Regular", 66)
    LH = 90
    LBH = 72
    RH = 5
    GAL = 45
    GAR = 40
    GZ = 140

    def draw_zone(y, label, lines):
        draw.text((CONTENT_X0, y), label, font=f_blabel, fill=theme.back_label)
        y += LBH + GAL
        draw.rectangle([CONTENT_X0, y, CONTENT_X1, y + RH], fill=theme.accent)
        y += RH + GAR
        for line in lines:
            draw.text((CONTENT_X0, y), line, font=f_body, fill=theme.main)
            y += LH
        return y

    def zone_separator(y):
        y += GZ
        draw.rectangle([CONTENT_X0, y, CONTENT_X1, y + 2], fill=theme.back_rule)
        return y + 2 + GZ

    desc_lines = []
    for i, para in enumerate(ABOUT_BOOK):
        desc_lines += wrap_text(draw, para, f_body, CONTENT_W)
        if i < len(ABOUT_BOOK) - 1:
            desc_lines += [""]

    bio_lines = (
        wrap_text(draw, ABOUT_AUTHOR, f_body, CONTENT_W)
        + [""]
        + wrap_text(draw, ABOUT_AUTHOR_2, f_body, CONTENT_W)
    )

    series_lines = wrap_text(draw, SERIES_TEXT, f_body, CONTENT_W)

    start_y = BLEED + 300
    y = start_y
    y = draw_zone(y, "ABOUT THIS BOOK", desc_lines)
    y = zone_separator(y)
    y = draw_zone(y, "ABOUT THE AUTHOR", bio_lines)
    y = zone_separator(y)
    y = draw_zone(y, "SERIES", series_lines)

    # Barcode location/size from supplied template: 2.000 x 1.200 inches.
    barcode_w = round(2.000 * DPI)
    barcode_h = round(1.200 * DPI)
    barcode_x = SPINE_X0 - BLEED - barcode_w - 180
    barcode_y = H - BLEED - barcode_h - 120
    draw.rectangle([barcode_x, barcode_y, barcode_x + barcode_w, barcode_y + barcode_h], fill=theme.main)


def build_cover(theme, proposal, assets):
    print(f"Building proposal {proposal}: {theme.name}")
    img = Image.new("RGB", (W, H), theme.background)
    draw = ImageDraw.Draw(img)

    # No graphs / circuit boards / dashboard illustrations. Only restrained rules.
    # Keep the original breathing room and cover margins.
    if proposal == 1:
        # Minimal graphite: one thin edge rule.
        draw.rectangle([FRONT_X0 + 45, 45, FRONT_X1 - 45, H - 45], outline=theme.rule, width=3)
    elif proposal == 2:
        # Blueprint-inspired color treatment without a graph: fine border + top rule.
        draw.rectangle([FRONT_X0 + 45, 45, FRONT_X1 - 45, H - 45], outline=theme.rule, width=3)
        draw.rectangle([FRONT_X0 + 270, 360, FRONT_X1 - 270, 366], fill=theme.accent)
    else:
        # Charcoal/coral: framed title area only.
        draw.rectangle([FRONT_X0 + 270, 430, FRONT_X1 - 270, 3550], outline=theme.rule, width=5)
        draw.rectangle([FRONT_X0 + 270, 430, FRONT_X0 + 282, 3550], fill=theme.accent)

    draw_front(draw, theme, proposal, assets)
    draw_spine(img, theme)
    draw_back_cover(draw, theme)
    return img


def save_png(img, path):
    img.save(path, dpi=(DPI, DPI))
    print(f"PNG: {path}  size={os.path.getsize(path)/1024/1024:.1f} MB")


def save_pdf(png_path, pdf_path):
    c = rl_canvas.Canvas(pdf_path, pagesize=(FULL_W_IN * 72, FULL_H_IN * 72))
    c.setPageCompression(0)
    c.drawImage(png_path, 0, 0, width=FULL_W_IN * 72, height=FULL_H_IN * 72)
    c.save()
    print(f"PDF: {pdf_path}  size={os.path.getsize(pdf_path)/1024/1024:.1f} MB")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    assets = load_brand_assets()
    for name in os.listdir(OUTPUT_DIR):
        if name.endswith((".png", ".pdf")):
            os.remove(os.path.join(OUTPUT_DIR, name))

    for idx, theme in enumerate(THEMES, 1):
        img = build_cover(theme, idx, assets)
        stem = f"reliable_ai_agents_proposal_{idx}"
        png = os.path.join(OUTPUT_DIR, stem + ".png")
        pdf = os.path.join(OUTPUT_DIR, stem + ".pdf")
        save_png(img, png)
        save_pdf(png, pdf)
        del img

    print(f"Dimensions: {W} x {H} px @ {DPI} DPI")
    print("Generated 3 text-focused cover proposals.")


if __name__ == "__main__":
    main()
