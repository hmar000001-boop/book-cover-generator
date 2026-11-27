#!/usr/bin/env python3

import os
import math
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

W = round(FULL_W_IN * DPI)   # 11219 px
H = round(FULL_H_IN * DPI)   # 6750 px
BLEED = round(BLEED_IN * DPI) # 75 px
SPINE_X0 = round((BLEED_IN + TRIM_W_IN) * DPI)  # 5175 px
SPINE_X1 = SPINE_X0 + round(SPINE_IN * DPI)     # 6044 px
FRONT_X0 = SPINE_X1
FRONT_X1 = W - BLEED

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.environ.get("FONT_DIR", os.path.join(PROJECT_DIR, "fonts"))
OUTPUT_DIR = os.path.join(PROJECT_DIR, "output")

# =============================================================================
# BOOK CONTENT
# =============================================================================
SERIES_NAME = "PRODUCTION AI ENGINEERING"
TITLE = "Reliable AI Agents: Architecture and Implementation"
TITLE_LINES = ["Reliable", "AI Agents", "Architecture and Implementation"]
SUBTITLE_LINES = [
    "Memory, Planning, and Recovery",
    "for Production Systems",
    "Using Java, LangChain4j, and LangGraph4j",
]
SPINE_TITLE = "Reliable AI Agents"
AUTHOR = "HAYTHEM ABER"

ABOUT_BOOK = [
    "A practical engineering guide to reliable AI agents: memory, planning, execution, observation, evaluation, and recovery as parts of one production system.",
    "The focus is implementation rather than demos. The book applies production software engineering discipline to state, failures, tool execution, recovery, and dependable runtime behavior.",
    "Written for working software engineers. No ML research background required. Built around Java, LangChain4j, and LangGraph4j.",
]
ABOUT_AUTHOR = (
    "Haythem Aber is a Tunisian software engineer based in Canada with over a decade of experience architecting production-grade systems. "
    "He has explored agentic AI from the ground floor, moving beyond theory into hands-on implementation."
)
ABOUT_AUTHOR_2 = (
    "His engineering perspective is simple: the architectural rigor required to maintain distributed systems in production also determines whether an agent ecosystem can be dependable."
)
SERIES_TEXT = (
    "Production AI Engineering — practical books for designing, implementing, and operating reliable AI systems."
)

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
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    raise FileNotFoundError(
        f"Missing Poppins {style}. Expected {filename} in {FONT_DIR}."
    )


def text_box(draw, text, font):
    return draw.textbbox((0, 0), text, font=font)


def text_size(draw, text, font):
    bb = text_box(draw, text, font)
    return bb[2] - bb[0], bb[3] - bb[1]


def center_text(draw, text, font, y, color, cx):
    w, _ = text_size(draw, text, font)
    draw.text((cx - w // 2, y), text, font=font, fill=color)


def fit_font(draw, text, style, max_width, start, stop=80, step=4):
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


def rounded_box(draw, xy, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


@dataclass(frozen=True)
class Theme:
    name: str
    background: Tuple[int, int, int]
    panel: Tuple[int, int, int]
    main: Tuple[int, int, int]
    muted: Tuple[int, int, int]
    accent: Tuple[int, int, int]
    accent2: Tuple[int, int, int]
    grid: Tuple[int, int, int]
    good: Tuple[int, int, int]
    warning: Tuple[int, int, int]
    body_back: Tuple[int, int, int]
    back_rule: Tuple[int, int, int]
    back_label: Tuple[int, int, int]


THEMES = [
    Theme(
        "midnight_runtime",
        (8, 13, 18), (15, 23, 29), (244, 247, 248), (137, 149, 160),
        (55, 231, 195), (255, 121, 73), (31, 43, 51), (55, 231, 195), (255, 121, 73),
        (8, 13, 18), (38, 54, 63), (55, 231, 195),
    ),
    Theme(
        "blueprint",
        (7, 27, 45), (11, 41, 63), (241, 247, 249), (139, 173, 194),
        (64, 211, 239), (248, 191, 73), (28, 73, 98), (64, 211, 239), (248, 191, 73),
        (7, 27, 45), (35, 80, 106), (64, 211, 239),
    ),
    Theme(
        "control_room",
        (15, 16, 18), (25, 28, 32), (245, 245, 241), (151, 158, 164),
        (139, 227, 139), (255, 145, 69), (49, 53, 57), (139, 227, 139), (255, 145, 69),
        (15, 16, 18), (59, 65, 71), (139, 227, 139),
    ),
]


def draw_runtime_graph(draw, theme: Theme, x0, x1, y0, y1, compact=False):
    """Proposal 1 hero: runtime / failure / recovery graph."""
    cx = (x0 + x1) // 2
    width = x1 - x0
    node_w = int(width * 0.24)
    node_h = 165 if not compact else 130
    gap = int(width * 0.055)
    nodes = {
        "MEMORY": (cx - node_w // 2, y0),
        "PLAN": (x0 + 80, y0 + 360),
        "ACT": (x1 - 80 - node_w, y0 + 360),
        "OBSERVE": (x0 + 80, y0 + 760),
        "RECOVER": (x1 - 80 - node_w, y0 + 760),
    }
    mono = fnt("Bold", 44 if not compact else 36)
    tiny = fnt("Regular", 31 if not compact else 25)
    for label, (x, y) in nodes.items():
        rounded_box(draw, [x, y, x + node_w, y + node_h], 18, fill=theme.panel, outline=theme.grid, width=4)
        label_w, label_h = text_size(draw, label, mono)
        draw.text((x + (node_w - label_w) // 2, y + 47), label, font=mono, fill=theme.main)
        if label == "MEMORY":
            draw.text((x + 28, y + node_h - 52), "state · history · context", font=tiny, fill=theme.muted)
        elif label == "PLAN":
            draw.text((x + 28, y + node_h - 52), "propose · evaluate", font=tiny, fill=theme.muted)
        elif label == "ACT":
            draw.text((x + 28, y + node_h - 52), "tools · execution", font=tiny, fill=theme.muted)
        elif label == "OBSERVE":
            draw.text((x + 28, y + node_h - 52), "signals · outcomes", font=tiny, fill=theme.muted)
        else:
            draw.text((x + 28, y + node_h - 52), "retry · repair · re-plan", font=tiny, fill=theme.warning)

    def arrow(a, b, color, width=8):
        draw.line([a, b], fill=color, width=width)
        # simple arrowhead
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        length = 28
        p1 = (b[0] - length * math.cos(ang - 0.45), b[1] - length * math.sin(ang - 0.45))
        p2 = (b[0] - length * math.cos(ang + 0.45), b[1] - length * math.sin(ang + 0.45))
        draw.polygon([b, p1, p2], fill=color)

    mem_x, mem_y = nodes["MEMORY"]
    plan_x, plan_y = nodes["PLAN"]
    act_x, act_y = nodes["ACT"]
    obs_x, obs_y = nodes["OBSERVE"]
    rec_x, rec_y = nodes["RECOVER"]
    arrow((mem_x + node_w // 2, mem_y + node_h), (plan_x + node_w // 2, plan_y), theme.accent)
    arrow((plan_x + node_w, plan_y + node_h // 2), (act_x, act_y + node_h // 2), theme.accent)
    arrow((act_x + node_w // 2, act_y + node_h), (obs_x + node_w // 2, obs_y), theme.warning)
    arrow((obs_x + node_w, obs_y + node_h // 2), (rec_x, rec_y + node_h // 2), theme.warning)
    arrow((rec_x, rec_y + node_h // 2), (plan_x + 10, plan_y + node_h + 80), theme.accent, width=6)

    fail_x = act_x + node_w // 2
    fail_y = act_y + node_h + 95
    draw.ellipse([fail_x - 16, fail_y - 16, fail_x + 16, fail_y + 16], fill=theme.warning)
    draw.text((fail_x + 35, fail_y - 30), "FAILURE DETECTED", font=tiny, fill=theme.warning)


def draw_blueprint(draw, theme: Theme, x0, x1, y0, y1):
    """Proposal 2 hero: technical blueprint / architecture sheet."""
    # grid
    step = 110
    for x in range(x0, x1 + 1, step):
        draw.line([(x, y0), (x, y1)], fill=theme.grid, width=2)
    for y in range(y0, y1 + 1, step):
        draw.line([(x0, y), (x1, y)], fill=theme.grid, width=2)

    fw = x1 - x0
    cx = (x0 + x1) // 2
    box_w = int(fw * 0.24)
    box_h = 170
    center_y = y0 + 500
    labels = [
        ("MEMORY", cx - box_w // 2, center_y - 300),
        ("PLANNER", x0 + 110, center_y),
        ("RUNTIME", cx - box_w // 2, center_y),
        ("TOOLS", x1 - 110 - box_w, center_y),
        ("RECOVERY", cx - box_w // 2, center_y + 300),
    ]
    lab = fnt("Bold", 40)
    small = fnt("Regular", 27)
    for name, x, y in labels:
        draw.rectangle([x, y, x + box_w, y + box_h], outline=theme.accent, width=4)
        draw.text((x + 30, y + 42), name, font=lab, fill=theme.main)
        descriptor = {
            "MEMORY": "state / context",
            "PLANNER": "propose / evaluate",
            "RUNTIME": "execute / observe",
            "TOOLS": "validated actions",
            "RECOVERY": "repair / re-plan",
        }[name]
        draw.text((x + 30, y + 106), descriptor, font=small, fill=theme.muted)

    # architectural connectors
    pts = {
        "MEMORY": (cx, center_y - 130),
        "PLANNER": (x0 + 110 + box_w, center_y + box_h // 2),
        "RUNTIME": (cx, center_y + box_h // 2),
        "TOOLS": (x1 - 110 - box_w, center_y + box_h // 2),
        "RECOVERY": (cx, center_y + 300),
    }
    for a, b in [(pts["MEMORY"], pts["RUNTIME"]), (pts["PLANNER"], pts["RUNTIME"]), (pts["RUNTIME"], pts["TOOLS"]), (pts["RUNTIME"], pts["RECOVERY"]), (pts["RECOVERY"], pts["PLANNER"])]:
        draw.line([a, b], fill=theme.accent, width=5)

    note = fnt("Regular", 27)
    notes = [
        (x0 + 30, y1 - 110, "STATE / FAILURE / RECOVERY"),
        (x1 - 480, y1 - 110, "JAVA · LANGCHAIN4J · LANGGRAPH4J"),
    ]
    for x, y, txt in notes:
        draw.text((x, y), txt, font=note, fill=theme.muted)


def draw_control_room(draw, theme: Theme, x0, x1, y0, y1):
    """Proposal 3 hero: production control room / runtime dashboard."""
    panel_font = fnt("Bold", 36)
    value_font = fnt("Bold", 70)
    small = fnt("Regular", 26)
    label = fnt("SemiBold", 30)

    outer = [x0, y0, x1, y1]
    draw.rectangle(outer, fill=theme.panel, outline=theme.grid, width=5)
    draw.text((x0 + 40, y0 + 28), "AGENT RUNTIME", font=panel_font, fill=theme.main)
    status_x = x1 - 230
    draw.ellipse([status_x, y0 + 30, status_x + 18, y0 + 48], fill=theme.good)
    draw.text((status_x + 32, y0 + 19), "LIVE", font=small, fill=theme.good)

    # left metrics column
    row_y = y0 + 125
    metrics = [
        ("MEMORY", "READY", theme.good),
        ("PLANNER", "READY", theme.good),
        ("TOOLS", "GUARDED", theme.accent),
        ("RECOVERY", "ACTIVE", theme.good),
    ]
    for name, status, color in metrics:
        draw.text((x0 + 40, row_y), name, font=label, fill=theme.main)
        draw.text((x0 + 360, row_y), status, font=small, fill=color)
        row_y += 75

    # right big values
    bx = x0 + int((x1 - x0) * 0.57)
    by = y0 + 140
    cards = [("EXECUTIONS", "18,421"), ("FAILURES", "127"), ("RECOVERED", "121")]
    for name, value in cards:
        rounded_box(draw, [bx, by, x1 - 40, by + 150], 16, fill=theme.background, outline=theme.grid, width=3)
        draw.text((bx + 25, by + 22), name, font=small, fill=theme.muted)
        draw.text((bx + 25, by + 55), value, font=value_font, fill=theme.main if name != "FAILURES" else theme.warning)
        by += 175

    # incident timeline
    line_y = y1 - 150
    draw.text((x0 + 40, line_y - 55), "EXECUTION / RECOVERY PATH", font=small, fill=theme.muted)
    pts = [(x0 + 70, line_y), (x0 + 280, line_y), (x0 + 495, line_y), (x0 + 710, line_y), (x1 - 90, line_y)]
    for a, b in zip(pts, pts[1:]):
        draw.line([a, b], fill=theme.grid, width=7)
    for i, p in enumerate(pts):
        color = theme.warning if i == 2 else theme.good
        draw.ellipse([p[0] - 15, p[1] - 15, p[0] + 15, p[1] + 15], fill=color)
    draw.text((pts[2][0] - 85, line_y + 28), "FAIL", font=small, fill=theme.warning)
    draw.text((pts[4][0] - 100, line_y + 28), "RECOVER", font=small, fill=theme.good)


def draw_title_block(draw, theme: Theme, cx, area_x0, area_x1, top_y, proposal):
    # Three deliberately different title layouts, all larger and more visible than the previous version.
    max_w = area_x1 - area_x0
    if proposal == 1:
        # Left-aligned, bold, highly visible.
        title_font, _ = fit_font(draw, TITLE_LINES[0], "Bold", int(max_w * 0.88), 720)
        title2_font, _ = fit_font(draw, TITLE_LINES[1], "Bold", int(max_w * 0.88), 720)
        title3_font, _ = fit_font(draw, TITLE_LINES[2], "Bold", int(max_w * 0.88), 430)
        x = area_x0
        y = top_y
        draw.text((x, y), TITLE_LINES[0], font=title_font, fill=theme.main)
        y += text_size(draw, TITLE_LINES[0], title_font)[1] + 12
        draw.text((x, y), TITLE_LINES[1], font=title2_font, fill=theme.accent)
        y += text_size(draw, TITLE_LINES[1], title2_font)[1] + 22
        draw.text((x, y), TITLE_LINES[2], font=title3_font, fill=theme.main)
        y += text_size(draw, TITLE_LINES[2], title3_font)[1] + 52
        sub_font, _ = fit_font(draw, SUBTITLE_LINES[0], "SemiBold", int(max_w * 0.92), 170, 70, 2)
        sub2_font, _ = fit_font(draw, SUBTITLE_LINES[2], "SemiBold", int(max_w * 0.92), 150, 70, 2)
        for line in SUBTITLE_LINES:
            font = sub_font if line == SUBTITLE_LINES[0] else sub2_font
            color = theme.muted
            draw.text((x, y), line, font=font, fill=color)
            y += text_size(draw, line, font)[1] + 16
        return y

    if proposal == 2:
        # Centered stacked title, with a cyan architectural bracket.
        title_font, _ = fit_font(draw, TITLE_LINES[0], "Bold", int(max_w * 0.92), 690)
        title2_font, _ = fit_font(draw, TITLE_LINES[1], "Bold", int(max_w * 0.92), 690)
        title3_font, _ = fit_font(draw, TITLE_LINES[2], "Bold", int(max_w * 0.92), 390)
        y = top_y
        center_text(draw, TITLE_LINES[0], title_font, y, theme.main, cx)
        y += text_size(draw, TITLE_LINES[0], title_font)[1] + 2
        center_text(draw, TITLE_LINES[1], title2_font, y, theme.accent, cx)
        y += text_size(draw, TITLE_LINES[1], title2_font)[1] + 4
        center_text(draw, TITLE_LINES[2], title3_font, y, theme.main, cx)
        y += text_size(draw, TITLE_LINES[2], title3_font)[1] + 42
        draw.line([(cx - 310, y), (cx + 310, y)], fill=theme.accent, width=8)
        y += 35
        for i, line in enumerate(SUBTITLE_LINES):
            font, _ = fit_font(draw, line, "SemiBold", int(max_w * 0.90), 145 if i == 2 else 155, 65, 2)
            center_text(draw, line, font, y, theme.muted, cx)
            y += text_size(draw, line, font)[1] + 12
        return y

    # proposal 3: title integrated with dashboard-like framing.
    card_x0 = area_x0
    card_x1 = area_x1
    draw.rectangle([card_x0, top_y, card_x1, top_y + 1270], outline=theme.grid, width=4)
    draw.rectangle([card_x0, top_y, card_x0 + 23, top_y + 1270], fill=theme.accent)
    x = card_x0 + 60
    y = top_y + 60
    label_font = fnt("Bold", 28)
    draw.text((x, y), "SYSTEM / AGENTIC AI", font=label_font, fill=theme.accent)
    y += 85
    title_font, _ = fit_font(draw, TITLE_LINES[0], "Bold", int(max_w * 0.90), 680)
    title2_font, _ = fit_font(draw, TITLE_LINES[1], "Bold", int(max_w * 0.90), 680)
    title3_font, _ = fit_font(draw, TITLE_LINES[2], "Bold", int(max_w * 0.90), 375)
    for idx, (line, font) in enumerate([(TITLE_LINES[0], title_font), (TITLE_LINES[1], title2_font), (TITLE_LINES[2], title3_font)]):
        draw.text((x, y), line, font=font, fill=theme.main if idx != 1 else theme.accent)
        y += text_size(draw, line, font)[1] + 10
    y += 22
    draw.line([(x, y), (card_x1 - 60, y)], fill=theme.grid, width=4)
    y += 35
    for line in SUBTITLE_LINES:
        font, _ = fit_font(draw, line, "SemiBold", int(max_w * 0.82), 140, 65, 2)
        draw.text((x, y), line, font=font, fill=theme.muted)
        y += text_size(draw, line, font)[1] + 13
    return y


def draw_common_spine(img, theme, proposal):
    draw = ImageDraw.Draw(img)
    spine_cx = (SPINE_X0 + SPINE_X1) // 2
    draw.rectangle([SPINE_X0, 0, SPINE_X0 + 4, H], fill=theme.grid)
    draw.rectangle([SPINE_X1 - 4, 0, SPINE_X1, H], fill=theme.grid)
    rotated_text(img, SERIES_NAME, fnt("Bold", 70), theme.accent, spine_cx, int(H * 0.12))
    rotated_text(img, SPINE_TITLE, fnt("Bold", 145), theme.main, spine_cx, int(H * 0.50))
    rotated_text(img, AUTHOR, fnt("Bold", 90), theme.accent2, spine_cx, int(H * 0.89))


def draw_back_cover(draw, theme: Theme, proposal: int):
    bx0, bx1 = BLEED + 260, SPINE_X0 - 260
    width = bx1 - bx0
    heading = fnt("Bold", 82)
    body = fnt("Regular", 58)
    label = fnt("Bold", 28)
    y = BLEED + 250

    draw.text((bx0, y), "ABOUT THIS BOOK", font=heading, fill=theme.back_label)
    y += 120
    draw.rectangle([bx0, y, bx1, y + 5], fill=theme.back_rule)
    y += 55
    for i, para in enumerate(ABOUT_BOOK):
        for line in wrap_text(draw, para, body, width):
            draw.text((bx0, y), line, font=body, fill=theme.main)
            y += 82
        if i != len(ABOUT_BOOK) - 1:
            y += 35
    y += 95
    draw.rectangle([bx0, y, bx1, y + 2], fill=theme.back_rule)
    y += 80

    draw.text((bx0, y), "ABOUT THE AUTHOR", font=heading, fill=theme.back_label)
    y += 120
    draw.rectangle([bx0, y, bx1, y + 5], fill=theme.back_rule)
    y += 55
    for para in [ABOUT_AUTHOR, ABOUT_AUTHOR_2]:
        for line in wrap_text(draw, para, body, width):
            draw.text((bx0, y), line, font=body, fill=theme.main)
            y += 82
        y += 30
    y += 80
    draw.rectangle([bx0, y, bx1, y + 2], fill=theme.back_rule)
    y += 70
    draw.text((bx0, y), "SERIES", font=heading, fill=theme.back_label)
    y += 120
    draw.rectangle([bx0, y, bx1, y + 5], fill=theme.back_rule)
    y += 55
    for line in wrap_text(draw, SERIES_TEXT, body, width):
        draw.text((bx0, y), line, font=body, fill=theme.main)
        y += 82

    # Technical footer
    footer_y = H - 520
    draw.text((bx0, footer_y), "JAVA  ·  LANGCHAIN4J  ·  LANGGRAPH4J", font=label, fill=theme.muted)
    # Reserve barcode area on lower-left-ish part of back cover.
    barcode_w = round(2.0 * DPI)
    barcode_h = round(1.2 * DPI)
    barcode_x = bx1 - barcode_w
    barcode_y = H - BLEED - barcode_h - 30
    draw.rectangle([barcode_x, barcode_y, barcode_x + barcode_w, barcode_y + barcode_h], fill=theme.main)


def build_cover(theme: Theme, proposal: int):
    print(f"Building proposal {proposal}: {theme.name}")
    img = Image.new("RGB", (W, H), theme.background)
    draw = ImageDraw.Draw(img)
    fc_cx = (FRONT_X0 + FRONT_X1) // 2
    fx0 = FRONT_X0 + 270
    fx1 = FRONT_X1 - 270

    # BACKGROUND STYLE
    if proposal == 1:
        # Subtle vertical data columns and runtime marks.
        for x in range(FRONT_X0 + 40, FRONT_X1, 170):
            draw.line([(x, 0), (x, H)], fill=theme.grid, width=2)
        for x in [FRONT_X0 + 250, FRONT_X1 - 250]:
            for y in range(350, H, 420):
                draw.ellipse([x - 7, y - 7, x + 7, y + 7], outline=theme.accent, width=3)
        series_font = fnt("Bold", 30)
        draw.text((fx0, 170), SERIES_NAME, font=series_font, fill=theme.accent)
        draw_runtime_graph(draw, theme, fx0, fx1, 2750, 5900, compact=True)
        end_y = draw_title_block(draw, theme, fc_cx, fx0, fx1, 420, proposal)
    elif proposal == 2:
        # Blueprint grid on front.
        grid_step = 135
        for x in range(FRONT_X0 + 20, FRONT_X1, grid_step):
            draw.line([(x, 0), (x, H)], fill=theme.grid, width=2)
        for y in range(0, H, grid_step):
            draw.line([(FRONT_X0, y), (FRONT_X1, y)], fill=theme.grid, width=2)
        draw.text((fx0, 165), SERIES_NAME, font=fnt("Bold", 30), fill=theme.accent)
        end_y = draw_title_block(draw, theme, fc_cx, fx0, fx1, 430, proposal)
        draw_blueprint(draw, theme, fx0, fx1, max(end_y + 190, 3000), 6050)
    else:
        # Control-room title card and dashboard underneath.
        draw.text((fx0, 165), SERIES_NAME, font=fnt("Bold", 30), fill=theme.accent)
        end_y = draw_title_block(draw, theme, fc_cx, fx0, fx1, 390, proposal)
        dashboard_y = max(end_y + 120, 3600)
        draw_control_room(draw, theme, fx0, fx1, dashboard_y, 6050)

    # Front footer / author
    author_font = fnt("Bold", 95)
    aw, ah = text_size(draw, AUTHOR, author_font)
    draw.text((fc_cx - aw // 2, H - BLEED - 230), AUTHOR, font=author_font, fill=theme.accent2)

    draw_common_spine(img, theme, proposal)
    draw_back_cover(draw, theme, proposal)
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
    # Clean previous generated artifacts.
    for name in os.listdir(OUTPUT_DIR):
        if name.endswith((".png", ".pdf")):
            os.remove(os.path.join(OUTPUT_DIR, name))

    for idx, theme in enumerate(THEMES, 1):
        img = build_cover(theme, idx)
        stem = f"reliable_ai_agents_proposal_{idx}"
        png = os.path.join(OUTPUT_DIR, stem + ".png")
        pdf = os.path.join(OUTPUT_DIR, stem + ".pdf")
        save_png(img, png)
        save_pdf(png, pdf)
        del img

    print("Generated 3 cover proposals.")


if __name__ == "__main__":
    main()
