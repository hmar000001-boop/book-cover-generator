#!/usr/bin/env python3

import os
import random
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas as rl_canvas

# ── CONFIGURATION ──────────────────────────────────────────────────────────────

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.environ.get("FONT_DIR", os.path.join(PROJECT_DIR, "fonts"))
OUTPUT_DIR = os.path.join(PROJECT_DIR, "output")

# ── KDP TEMPLATE DIMENSIONS ───────────────────────────────────────────────────
# Supplied template:
#   Full cover spread : 18.698" x 11.250"
#   Spine            : 1.448"
#   Back / Front     : 8.5" x 11"
#   Outer bleed      : 0.125" on every outside edge

DPI = 600
FULL_W_IN = 18.698
FULL_H_IN = 11.250
SPINE_IN = 1.448
TRIM_W_IN = 8.5
TRIM_H_IN = 11.0
BLEED_IN = 0.125

# Pixel dimensions at 600 DPI. PIL requires integer dimensions.
W = round(FULL_W_IN * DPI)       # 11219 px
H = round(FULL_H_IN * DPI)       # 6750 px
BLEED = round(BLEED_IN * DPI)    # 75 px

# Back trim ends after the outer bleed + 8.5" trim width.
SPINE_X0 = round((BLEED_IN + TRIM_W_IN) * DPI)  # 5175 px
SPINE_X1 = SPINE_X0 + round(SPINE_IN * DPI)     # 6044 px
FRONT_X0 = SPINE_X1
FRONT_X1 = W - BLEED

# ── BOOK CONTENT ───────────────────────────────────────────────────────────────

SERIES_NAME = "From LLMs to Agent Ecosystems"

TITLE_LINE1 = "Reliable"
TITLE_LINE2 = "AI Agents"
TITLE_LINE3 = "Architecture and Implementation"

SUBTITLE_LINE1 = "Memory, Planning, and Recovery for Production Systems"
SUBTITLE_LINE2 = "Using Java, LangChain4j, and LangGraph4j"

SPINE_TITLE = "Reliable AI Agents"
AUTHOR = "HAYTHEM ABER"

# The original visual structure is retained; only the requested cover content
# is adapted for this book.
ABOUT_BOOK = [
    "A production engineering guide to reliable AI agents: how memory, planning, "
    "execution, observation, evaluation, and recovery work together as an engineered system.",

    "The book focuses on implementation rather than demos. It connects agent architecture "
    "to production software engineering concerns such as state, failure handling, recovery, "
    "tool execution, and dependable runtime behavior.",

    "Written for working software engineers. No ML research background required. "
    "The focus is practical architecture and implementation with Java, LangChain4j, and LangGraph4j.",
]

ABOUT_AUTHOR = (
    "Haythem Aber is a Tunisian software engineer based in Canada "
    "with over a decade of experience architecting production-grade systems. "
    "Having engaged with agentic AI since its earliest stages, he has explored "
    "the technology from the ground floor, moving beyond theory into "
    "hands-on implementation."
)

ABOUT_AUTHOR_2 = (
    "Haythem’s perspective is defined by a core engineering conviction: "
    "the architectural rigors required to maintain a distributed system in "
    "production are the same ones that determine the success of an agent "
    "ecosystem. By applying this engineering-first lens, he bridges the gap "
    "between emerging AI capabilities and the stability required for "
    "enterprise-scale software."
)

ALSO_TEXT = (
    "From LLMs to Agent Ecosystems — production-oriented architecture and implementation "
    "guides for modern agent systems."
)

# ── COLOR PALETTE — UNCHANGED STYLE ───────────────────────────────────────────

NAVY      = (10,  24, 48)
CIRCUIT_C = (0,   80, 160)
CYAN_BOLD = (0, 210, 230)
WHITE     = (245, 248, 252)
GOLD_PILL = (200, 160,  50)
GOLD_RULE = (180, 140,  40)
SUB_WHITE = (200, 220, 240)
BACK_CYAN = (0, 153, 235)
BACK_GOLD = (200, 160,  60)

# ── FONT LOADER ────────────────────────────────────────────────────────────────

STYLE_FILES = {
    "Regular": "Poppins-Regular.ttf",
    "Italic": "Poppins-Italic.ttf",
    "SemiBold": "Poppins-SemiBold.ttf",
    "Bold": "Poppins-Bold.ttf",
}


def _candidate_font_paths(style: str):
    filename = STYLE_FILES[style]
    candidates = [
        os.path.join(FONT_DIR, filename),
        f"/usr/share/fonts/truetype/poppins/{filename}",
        f"/usr/share/fonts/opentype/poppins/{filename}",
    ]
    return candidates


def fnt(style, size):
    for path in _candidate_font_paths(style):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)

    searched = "\n".join(f"  - {p}" for p in _candidate_font_paths(style))
    raise FileNotFoundError(
        f"Poppins {style} font not found. Searched:\n{searched}\n"
        "Install Poppins or place the font files in the fonts/ directory."
    )


# ── TEXT WRAP ──────────────────────────────────────────────────────────────────

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines, line = [], []
    for word in words:
        test = " ".join(line + [word])
        bb = draw.textbbox((0, 0), test, font=font)
        if bb[2] - bb[0] > max_width and line:
            lines.append(" ".join(line))
            line = [word]
        else:
            line.append(word)
    if line:
        lines.append(" ".join(line))
    return lines


# ── ROTATED SPINE TEXT ─────────────────────────────────────────────────────────

def draw_rotated_text(img, text, font, color, cx, cy):
    tmp = Image.new("RGBA", (4500, 300), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    bb = td.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    td.text(((4500 - tw) // 2, (300 - th) // 2), text, font=font, fill=color)
    rot = tmp.rotate(-90, expand=True)
    img.paste(rot, (cx - rot.width // 2, cy - rot.height // 2), rot)


# ── CIRCUIT BOARD PATTERN ──────────────────────────────────────────────────────

def draw_circuit(draw, x0, x1, height, seed):
    random.seed(seed)
    cc = CIRCUIT_C
    lw = 4
    zw = x1 - x0

    for _ in range(10):
        tx = x0 + random.randint(20, max(20, zw - 20))
        y = random.randint(-100, 300)
        while y < height + 100:
            seg = random.randint(80, 500)
            draw.line([(tx, y), (tx, min(y + seg, height + 100))], fill=cc, width=lw)
            y += seg + random.randint(10, 80)
            if random.random() > 0.35:
                d = 1 if tx < (x0 + x1) // 2 else -1
                blen = random.randint(50, min(280, max(50, zw // 2))) * d
                by = y - random.randint(5, 40)
                ex = tx + blen
                draw.line([(tx, by), (ex, by)], fill=cc, width=lw)
                draw.ellipse([ex - 7, by - 7, ex + 7, by + 7], fill=cc)
                if random.random() > 0.5:
                    vl = random.randint(40, 200) * random.choice([-1, 1])
                    draw.line([(ex, by), (ex, by + vl)], fill=cc, width=lw)

    for _ in range(22):
        bx = x0 + random.randint(10, max(10, zw - 90))
        by = random.randint(50, max(50, height - 80))
        bw = random.randint(35, 90)
        bh = random.randint(18, 40)
        draw.rectangle([bx, by, bx + bw, by + bh], outline=cc, width=3)
        for px in [bx - 15, bx + bw + 15]:
            draw.line(
                [(bx if px < bx else bx + bw, by + bh // 2), (px, by + bh // 2)],
                fill=cc,
                width=3,
            )

    for _ in range(35):
        nx = x0 + random.randint(0, zw)
        ny = random.randint(0, height)
        r = random.choice([5, 7, 9])
        draw.ellipse([nx - r, ny - r, nx + r, ny + r], outline=cc, width=3)


# ── FIT FONT TO WIDTH ─────────────────────────────────────────────────────────

def fit_font_to_width(draw, text, style, target_w, start_size=600):
    for sz in range(start_size, 100, -4):
        font = fnt(style, sz)
        bb = draw.textbbox((0, 0), text, font=font)
        if bb[2] - bb[0] <= target_w:
            return font, sz
    return fnt(style, 100), 100


# ── CENTERED TEXT ──────────────────────────────────────────────────────────────

def center_text(draw, text, font, y, color, cx):
    bb = draw.textbbox((0, 0), text, font=font)
    draw.text((cx - (bb[2] - bb[0]) // 2, y), text, font=font, fill=color)


# ══════════════════════════════════════════════════════════════════════════════
# COVER BUILDER
# ══════════════════════════════════════════════════════════════════════════════

def build_cover():
    print("Building Reliable AI Agents cover")
    print(f"Canvas: {W} x {H} px at {DPI} DPI")
    print(f"Template: {FULL_W_IN}\" x {FULL_H_IN}\"")
    print(f"Spine: {SPINE_IN}\"  ({SPINE_X0}..{SPINE_X1}px)")

    FC_CX = (FRONT_X0 + FRONT_X1) // 2
    spine_cx = (SPINE_X0 + SPINE_X1) // 2

    img = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(img)

    # ── CIRCUIT PATTERNS — unchanged ─────────────────────────────────────────
    draw_circuit(draw, FRONT_X0, FRONT_X0 + 750, H, seed=1)
    draw_circuit(draw, FRONT_X1 - 750, FRONT_X1, H, seed=2)
    draw_circuit(draw, BLEED, BLEED + 600, H, seed=3)
    draw_circuit(draw, SPINE_X0 - 600, SPINE_X0, H, seed=4)

    # ── SPINE DIVIDER LINES ───────────────────────────────────────────────────
    draw.rectangle([SPINE_X0, 0, SPINE_X0 + 4, H], fill=(30, 60, 110))
    draw.rectangle([SPINE_X1 - 4, 0, SPINE_X1, H], fill=(30, 60, 110))

    # ── SPINE ─────────────────────────────────────────────────────────────────
    draw_rotated_text(img, SERIES_NAME, fnt("Bold", 90), GOLD_PILL, spine_cx, int(H * 0.10))
    draw_rotated_text(img, SPINE_TITLE, fnt("Bold", 150), WHITE, spine_cx, int(H * 0.48))
    draw_rotated_text(img, AUTHOR, fnt("Bold", 110), CYAN_BOLD, spine_cx, int(H * 0.88))

    # ── FRONT COVER — existing layout/style retained ──────────────────────────

    pill_f = fnt("Bold", 70)
    pt = SERIES_NAME.upper()
    pbb = draw.textbbox((0, 0), pt, font=pill_f)
    ptw, pth = pbb[2] - pbb[0], pbb[3] - pbb[1]
    ppx, ppy = 90, 34
    pw = ptw + ppx * 2
    ph = pth + ppy * 2 + 10
    px = FC_CX - pw // 2
    py = 150
    draw.rounded_rectangle([px, py, px + pw, py + ph], radius=20, fill=GOLD_PILL)
    tx_ = px + (pw - ptw) // 2 - pbb[0]
    ty_ = py + (ph - pth) // 2 - pbb[1]
    draw.text((tx_, ty_), pt, font=pill_f, fill=(15, 35, 65))

    f_series = fnt("Italic", 95)
    series_txt = "Production AI Engineering"
    series_y = py + ph + 55
    sbb = draw.textbbox((0, 0), series_txt, font=f_series)
    series_h = sbb[3] - sbb[1]
    center_text(draw, series_txt, f_series, series_y, SUB_WHITE, FC_CX)

    # 3-line title block — same size / gap behavior as the source script.
    target_w = int((FRONT_X1 - FRONT_X0) * 0.90)
    _, sz_l1 = fit_font_to_width(draw, TITLE_LINE1, "Bold", target_w, 600)
    _, sz_l2 = fit_font_to_width(draw, TITLE_LINE2, "Bold", target_w, 600)
    _, sz_l3 = fit_font_to_width(draw, TITLE_LINE3, "Bold", target_w, 600)
    sz_title = min(sz_l1, sz_l2, sz_l3)
    f_title = fnt("Bold", sz_title)

    bb_l1 = draw.textbbox((0, 0), TITLE_LINE1, font=f_title)
    h_l1 = bb_l1[3] - bb_l1[1]
    bb_l2 = draw.textbbox((0, 0), TITLE_LINE2, font=f_title)
    h_l2 = bb_l2[3] - bb_l2[1]
    bb_l3 = draw.textbbox((0, 0), TITLE_LINE3, font=f_title)
    h_l3 = bb_l3[3] - bb_l3[1]

    gap_title = int(sz_title * 0.36)

    y_t1 = series_y + series_h + 728
    y_t2 = y_t1 + h_l1 + gap_title
    y_t3 = y_t2 + h_l2 + gap_title
    title_bottom = y_t3 + h_l3

    center_text(draw, TITLE_LINE1, f_title, y_t1, WHITE, FC_CX)
    center_text(draw, TITLE_LINE2, f_title, y_t2, CYAN_BOLD, FC_CX)
    center_text(draw, TITLE_LINE3, f_title, y_t3, WHITE, FC_CX)

    # Subtitle — same 2-line arrangement.
    f_sub = fnt("SemiBold", 76)
    sy = title_bottom + 696
    center_text(draw, SUBTITLE_LINE1, f_sub, sy, SUB_WHITE, FC_CX)
    center_text(draw, SUBTITLE_LINE2, f_sub, sy + 132, SUB_WHITE, FC_CX)

    subtitle_top = sy
    rule_y = ((title_bottom + subtitle_top) // 2) - 8
    draw.rectangle([FC_CX - 280, rule_y, FC_CX + 280, rule_y + 16], fill=GOLD_RULE)

    # Contributor line retained from original visual system.
    label_txt = "with contributions by "
    name_txt = "Jihen Fatnassi"
    f_clabel = fnt("Regular", 85)
    f_cname = fnt("Bold", 85)
    lb_box = draw.textbbox((0, 0), label_txt, font=f_clabel)
    nm_box = draw.textbbox((0, 0), name_txt, font=f_cname)
    lb_w = lb_box[2] - lb_box[0]
    nm_w = nm_box[2] - nm_box[0]
    total_cw = lb_w + nm_w
    cx_cont = FC_CX - total_cw // 2
    cy_cont = sy + 360
    draw.text((cx_cont, cy_cont), label_txt, font=f_clabel, fill=SUB_WHITE)
    draw.text((cx_cont + lb_w, cy_cont), name_txt, font=f_cname, fill=CYAN_BOLD)

    # Author
    sep_y = H - BLEED - 450
    f_auth = fnt("Bold", 118)
    bau = draw.textbbox((0, 0), AUTHOR, font=f_auth)
    draw.text((FC_CX - (bau[2] - bau[0]) // 2, sep_y + 55), AUTHOR, font=f_auth, fill=CYAN_BOLD)

    # ── BACK COVER — same zones / typography ──────────────────────────────────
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
        draw.text((CONTENT_X0, y), label, font=f_blabel, fill=BACK_GOLD)
        y += LBH + GAL
        draw.rectangle([CONTENT_X0, y, CONTENT_X1, y + RH], fill=BACK_CYAN)
        y += RH + GAR
        for line in lines:
            draw.text((CONTENT_X0, y), line, font=f_body, fill=WHITE)
            y += LH
        return y

    def zone_separator(y):
        y += GZ
        draw.rectangle([CONTENT_X0, y, CONTENT_X1, y + 2], fill=(35, 65, 105))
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

    also_lines = wrap_text(draw, ALSO_TEXT, f_body, CONTENT_W)

    start_y = BLEED + 300
    y = start_y
    y = draw_zone(y, "ABOUT THIS BOOK", desc_lines)
    y = zone_separator(y)
    y = draw_zone(y, "ABOUT THE AUTHOR", bio_lines)
    y = zone_separator(y)
    y = draw_zone(y, "SERIES", also_lines)

    print(f"Title font size: {sz_title}")
    print(f"Title y: {y_t1}, {y_t2}, {y_t3}")
    print(f"Subtitle y: {sy}")
    print(f"Back content end: {y}")

    return img


# ── EXPORT ─────────────────────────────────────────────────────────────────────

def save_png(img, path):
    img.save(path, dpi=(DPI, DPI))
    size_mb = os.path.getsize(path) / 1024 / 1024
    print(f"PNG saved: {path} ({size_mb:.1f} MB)")


def save_pdf(png_path, pdf_path):
    w_pt = FULL_W_IN * 72
    h_pt = FULL_H_IN * 72
    c = rl_canvas.Canvas(pdf_path, pagesize=(w_pt, h_pt))
    c.setPageCompression(0)
    c.drawImage(png_path, 0, 0, width=w_pt, height=h_pt)
    c.save()
    size_mb = os.path.getsize(pdf_path) / 1024 / 1024
    print(f"PDF saved: {pdf_path} ({size_mb:.1f} MB)")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    img = build_cover()
    png_path = os.path.join(OUTPUT_DIR, "reliable_ai_agents_cover.png")
    pdf_path = os.path.join(OUTPUT_DIR, "reliable_ai_agents_cover.pdf")
    save_png(img, png_path)
    save_pdf(png_path, pdf_path)
    print("Done.")
    print(f"PNG: {png_path}")
    print(f"PDF: {pdf_path}")


if __name__ == "__main__":
    main()
