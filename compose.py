#!/usr/bin/env python3
"""Compose the 1024x1024 front-page news graphic for 26 November 2026."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Iterable, Tuple

from PIL import Image, ImageDraw, ImageFont

# Canvas geometry
CANVAS_W = 1024
CANVAS_H = 1024
MARGIN = 30
INNER_W = CANVAS_W - 2 * MARGIN

# Editorial palette
PAPER_BG = (246, 242, 232)
STRIP_BG = (234, 227, 212)
DARK_BAR = (26, 30, 36)
INK_PRIMARY = (18, 20, 24)
INK_BODY = (42, 46, 52)
INK_LIGHT = (246, 242, 232)
INK_MUTED_LIGHT = (196, 192, 182)
ACCENT_RED = (168, 28, 28)
RULE_DARK = (32, 35, 40)
RULE_SOFT = (198, 190, 174)
PHOTO_BORDER = (52, 54, 58)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
FONT_SERIF_BOLD = FONT_DIR / "DejaVuSerif-Bold.ttf"
FONT_SERIF = FONT_DIR / "DejaVuSerif.ttf"
FONT_SANS_BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"
FONT_SANS = FONT_DIR / "DejaVuSans.ttf"

# Verified 26 November 2026 front-page copy
MASTHEAD = "THE WORLD TODAY"
DATE_LINE = "THURSDAY 26 NOVEMBER 2026"

HERO_KICKER = "KUWAIT · GULF ESCALATION"
HERO_HEADLINE = "IRAN DRONE STRIKE KILLS TWO ITALIANS IN KUWAIT"
HERO_SUBLINE = (
    "Drones blamed on Iran hit a Kuwaiti air-defence station; two Rheinmetall "
    "Italia technicians were killed and two others wounded. Tehran denies any role."
)

LEFT_KICKER = "GENEVA · WORLD CHESS CHAMPIONSHIP"
LEFT_HEADLINE = "GAME 3: 60-MOVE DRAW — STILL 1.5–1.5"
LEFT_BODY = (
    "Gukesh's Rio de Janeiro Variation surprise put Sindarov down to six seconds "
    "at move 40; a near five-hour fight ended in a draw. Rest day Friday; Game 4 "
    "on Saturday, Gukesh White."
)

RIGHT_KICKER = "BOGOR · GOLD MINE FLOOD"
RIGHT_HEADLINE = "PONGKOR TOLL RISES: 13 DEAD, 13 STILL TRAPPED"
RIGHT_BODY = (
    "The toll from Monday's flood at the illegal gold mine rose to 13 dead with "
    "13 still trapped 100 metres underground; heavy rain forced rescuers to pause "
    "the search on Thursday."
)

BRIEF_ONE = "ECB PICKS SPAIN'S DE COS TO SUCCEED LAGARDE"
BRIEF_TWO = "EU SPLIT OVER $49BN UKRAINE LOAN"
FOOTER_LINE = "HOUTHIS HIT ARAMCO'S JAZAN REFINERY — ONE WORKER KILLED"


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size=size)


def text_metrics(
    draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont
) -> Tuple[int, int, int, int]:
    """Return (width, height, x_offset, y_offset) from exact glyph bounds."""
    x0, y0, x1, y1 = draw.textbbox((0, 0), text, font=font)
    return x1 - x0, y1 - y0, x0, y0


def draw_centered_in_box(
    draw: ImageDraw.ImageDraw,
    text: str,
    box: Tuple[int, int, int, int],
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int],
) -> None:
    """Draw text optically centered inside (left, top, right, bottom)."""
    left, top, right, bottom = box
    w, h, x0, y0 = text_metrics(draw, text, font)
    tx = left + (right - left - w) // 2 - x0
    ty = top + (bottom - top - h) // 2 - y0
    draw.text((tx, ty), text, font=font, fill=fill)


def draw_vcentered(
    draw: ImageDraw.ImageDraw,
    text: str,
    x: int,
    top: int,
    bottom: int,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int],
) -> None:
    """Draw left-aligned text vertically centered between top and bottom."""
    _, h, x0, y0 = text_metrics(draw, text, font)
    ty = top + (bottom - top - h) // 2 - y0
    draw.text((x - x0, ty), text, font=font, fill=fill)


def wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = word if not current else f"{current} {word}"
        width, _, _, _ = text_metrics(draw, candidate, font)
        if width <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def wrap_balanced_two_lines(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
) -> list[str]:
    """Split a headline across two clean lines, preferring punctuation breaks."""
    words = text.split()
    best_split: list[str] | None = None
    best_score: tuple[int, int] = (2, 10**9)
    for idx in range(1, len(words)):
        first = " ".join(words[:idx])
        second = " ".join(words[idx:])
        w1, _, _, _ = text_metrics(draw, first, font)
        w2, _, _, _ = text_metrics(draw, second, font)
        if w1 <= max_width and w2 <= max_width:
            ends_punct = words[idx - 1].endswith((":", "—", "–", ";"))
            priority = 0 if ends_punct else 1
            score = (priority, abs(w1 - w2))
            if score < best_score:
                best_score = score
                best_split = [first, second]
    if best_split is not None:
        return best_split
    return wrap_text(draw, text, font, max_width)


def draw_lines(
    draw: ImageDraw.ImageDraw,
    lines: Iterable[str],
    xy: Tuple[int, int],
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int],
    line_height: int,
) -> int:
    x, y = xy
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += line_height
    return y


def crop_and_fit(
    img_path: Path,
    target_w: int,
    target_h: int,
    focal_x: float = 0.5,
    focal_y: float = 0.5,
    jpeg_quality: int = 80,
) -> Image.Image:
    """Resize and crop a photo around a focal point, with deterministic smoothing."""
    with Image.open(img_path) as raw:
        img = raw.convert("RGB")

    src_w, src_h = img.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h

    if src_ratio > target_ratio:
        crop_h = src_h
        crop_w = int(round(src_h * target_ratio))
    else:
        crop_w = src_w
        crop_h = int(round(src_w / target_ratio))

    cx = int(round(src_w * focal_x))
    cy = int(round(src_h * focal_y))

    left = max(0, min(src_w - crop_w, cx - crop_w // 2))
    top = max(0, min(src_h - crop_h, cy - crop_h // 2))
    cropped = img.crop((left, top, left + crop_w, top + crop_h))
    resized = cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)

    if jpeg_quality < 100:
        buf = io.BytesIO()
        resized.save(buf, format="JPEG", quality=jpeg_quality, subsampling=2)
        buf.seek(0)
        with Image.open(buf) as compressed:
            resized = compressed.convert("RGB")

    return resized


def draw_kicker(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
) -> None:
    draw.rectangle((x, y + 3, x + 7, y + 10), fill=ACCENT_RED)
    draw.text((x + 13, y), text, font=font, fill=ACCENT_RED)


def draw_photo_frame(
    canvas: Image.Image,
    draw: ImageDraw.ImageDraw,
    photo: Image.Image,
    x: int,
    y: int,
) -> None:
    canvas.paste(photo, (x, y))
    w, h = photo.size
    draw.rectangle((x, y, x + w - 1, y + h - 1), outline=PHOTO_BORDER, width=1)


def render_front_page(assets_dir: Path, jpeg_quality: int = 80) -> Image.Image:
    canvas = Image.new("RGB", (CANVAS_W, CANVAS_H), PAPER_BG)
    draw = ImageDraw.Draw(canvas)

    # Fonts
    f_masthead = load_font(FONT_SERIF_BOLD, 42)
    f_dateline = load_font(FONT_SANS_BOLD, 14)
    f_dateline_side = load_font(FONT_SANS, 10)
    f_hero_kicker = load_font(FONT_SANS_BOLD, 12)
    f_hero_head = load_font(FONT_SERIF_BOLD, 28)
    f_hero_sub = load_font(FONT_SANS, 15)
    f_panel_kicker = load_font(FONT_SANS_BOLD, 11)
    f_panel_head = load_font(FONT_SERIF_BOLD, 20)
    f_panel_body = load_font(FONT_SANS, 14)
    f_brief_tag = load_font(FONT_SANS_BOLD, 11)
    f_brief_text = load_font(FONT_SANS_BOLD, 12)
    f_footer = load_font(FONT_SANS_BOLD, 12)

    # 1. Top masthead and dateline band
    draw.rectangle((MARGIN, 18, CANVAS_W - MARGIN, 22), fill=RULE_DARK)
    draw.line((MARGIN, 25, CANVAS_W - MARGIN, 25), fill=RULE_DARK, width=1)

    draw_centered_in_box(
        draw, MASTHEAD, (MARGIN, 27, CANVAS_W - MARGIN, 76), f_masthead, INK_PRIMARY
    )

    # Dark dateline strip
    bar_top, bar_bot = 78, 106
    draw.rectangle((MARGIN, bar_top, CANVAS_W - MARGIN, bar_bot), fill=DARK_BAR)
    draw_centered_in_box(
        draw, DATE_LINE, (MARGIN, bar_top, CANVAS_W - MARGIN, bar_bot), f_dateline, INK_LIGHT
    )
    draw_vcentered(
        draw, "INTERNATIONAL EDITION", MARGIN + 12, bar_top, bar_bot, f_dateline_side, INK_MUTED_LIGHT
    )
    right_label = "WORLD NEWS FRONT PAGE"
    rw, _, _, _ = text_metrics(draw, right_label, f_dateline_side)
    draw_vcentered(
        draw,
        right_label,
        CANVAS_W - MARGIN - rw - 12,
        bar_top,
        bar_bot,
        f_dateline_side,
        INK_MUTED_LIGHT,
    )

    # 2. Hero section
    hero_y = 116
    hero_h = 304
    hero_img = crop_and_fit(
        assets_dir / "hero-kuwait.jpg",
        INNER_W,
        hero_h,
        focal_x=0.50,
        focal_y=0.46,
        jpeg_quality=jpeg_quality,
    )
    draw_photo_frame(canvas, draw, hero_img, MARGIN, hero_y)

    # Hero text block
    y_cursor = hero_y + hero_h + 11
    draw_kicker(draw, MARGIN, y_cursor, HERO_KICKER, f_hero_kicker)
    y_cursor += 19

    hero_lines = wrap_text(draw, HERO_HEADLINE, f_hero_head, INNER_W)
    y_cursor = draw_lines(draw, hero_lines, (MARGIN, y_cursor), f_hero_head, INK_PRIMARY, 33)
    y_cursor += 6

    sub_lines = wrap_text(draw, HERO_SUBLINE, f_hero_sub, INNER_W)
    y_cursor = draw_lines(draw, sub_lines, (MARGIN, y_cursor), f_hero_sub, INK_BODY, 20)

    # Divider between hero and side panels
    divider_y = 536
    draw.line((MARGIN, divider_y, CANVAS_W - MARGIN, divider_y), fill=RULE_DARK, width=2)
    draw.line((MARGIN, divider_y + 4, CANVAS_W - MARGIN, divider_y + 4), fill=RULE_SOFT, width=1)

    # 3. Two side panels
    gutter = 24
    col_w = (INNER_W - gutter) // 2
    left_x = MARGIN
    right_x = MARGIN + col_w + gutter
    panel_top = divider_y + 14
    panel_img_h = 194

    # Vertical hairline between columns
    mid_x = MARGIN + col_w + gutter // 2
    draw.line((mid_x, panel_top, mid_x, 892), fill=RULE_SOFT, width=1)

    panels = [
        (
            left_x,
            assets_dir / "panel-chess.jpg",
            0.50,
            0.56,
            LEFT_KICKER,
            LEFT_HEADLINE,
            LEFT_BODY,
        ),
        (
            right_x,
            assets_dir / "panel-mine.jpg",
            0.52,
            0.48,
            RIGHT_KICKER,
            RIGHT_HEADLINE,
            RIGHT_BODY,
        ),
    ]

    for px, img_path, fx, fy, kicker, headline, body in panels:
        photo = crop_and_fit(
            img_path, col_w, panel_img_h, focal_x=fx, focal_y=fy, jpeg_quality=jpeg_quality
        )
        draw_photo_frame(canvas, draw, photo, px, panel_top)

        cy = panel_top + panel_img_h + 11
        draw_kicker(draw, px, cy, kicker, f_panel_kicker)
        cy += 18

        h_lines = wrap_balanced_two_lines(draw, headline, f_panel_head, col_w)
        cy = draw_lines(draw, h_lines, (px, cy), f_panel_head, INK_PRIMARY, 25)
        cy += 6

        b_lines = wrap_text(draw, body, f_panel_body, col_w)
        draw_lines(draw, b_lines, (px, cy), f_panel_body, INK_BODY, 19)

    # 4. Briefs strip
    brief_top = 906
    brief_bot = 948
    draw.rectangle((MARGIN, brief_top, CANVAS_W - MARGIN, brief_bot), fill=STRIP_BG)
    draw.line((MARGIN, brief_top, CANVAS_W - MARGIN, brief_top), fill=RULE_DARK, width=2)
    draw.line((MARGIN, brief_bot, CANVAS_W - MARGIN, brief_bot), fill=RULE_SOFT, width=1)

    tag_w = 78
    draw.rectangle((MARGIN, brief_top, MARGIN + tag_w, brief_bot), fill=ACCENT_RED)
    draw_centered_in_box(
        draw, "BRIEFS", (MARGIN, brief_top, MARGIN + tag_w, brief_bot), f_brief_tag, INK_LIGHT
    )

    brief_area_x = MARGIN + tag_w + 18
    brief_area_w = (CANVAS_W - MARGIN) - brief_area_x - 14
    split_x = brief_area_x + int(brief_area_w * 0.56)

    dot_y = (brief_top + brief_bot) // 2
    draw.ellipse((brief_area_x, dot_y - 3, brief_area_x + 6, dot_y + 3), fill=ACCENT_RED)
    draw_vcentered(
        draw, BRIEF_ONE, brief_area_x + 13, brief_top, brief_bot, f_brief_text, INK_PRIMARY
    )

    draw.line((split_x, brief_top + 9, split_x, brief_bot - 9), fill=RULE_SOFT, width=1)

    b2_x = split_x + 18
    draw.ellipse((b2_x, dot_y - 3, b2_x + 6, dot_y + 3), fill=ACCENT_RED)
    draw_vcentered(
        draw, BRIEF_TWO, b2_x + 13, brief_top, brief_bot, f_brief_text, INK_PRIMARY
    )

    # 5. Footer line
    foot_top = 960
    foot_bot = 998
    draw.rectangle((MARGIN, foot_top, CANVAS_W - MARGIN, foot_bot), fill=DARK_BAR)
    fw, _, _, _ = text_metrics(draw, FOOTER_LINE, f_footer)
    fx_start = (CANVAS_W - fw) // 2 + 6
    f_mid_y = (foot_top + foot_bot) // 2
    draw.rectangle((fx_start - 15, f_mid_y - 3, fx_start - 8, f_mid_y + 4), fill=ACCENT_RED)
    draw_vcentered(draw, FOOTER_LINE, fx_start, foot_top, foot_bot, f_footer, INK_LIGHT)

    return canvas


def main() -> None:
    repo_root = Path(__file__).resolve().parent
    assets_dir = repo_root / "assets"
    out_path = repo_root / "entry.png"

    max_bytes = 1_048_576
    for quality in (82, 74, 66, 58, 50):
        img = render_front_page(assets_dir, jpeg_quality=quality)
        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True, compress_level=9)
        data = buf.getvalue()
        if len(data) < max_bytes:
            out_path.write_bytes(data)
            print(f"Wrote {out_path} ({img.size[0]}x{img.size[1]}, {len(data)} bytes, quality={quality})")
            return

    raise RuntimeError("Unable to compress entry.png below 1 MiB")


if __name__ == "__main__":
    main()
