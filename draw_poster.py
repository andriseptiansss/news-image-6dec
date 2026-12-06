#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news poster (1024x1024 PNG) with PIL.

Layout: navy masthead with title + date, then a 2x3 grid of story panels,
each with a beat tag, a headline, a one-line summary and a small drawn icon.
Footer names the sources. All text is rendered by PIL, so it stays crisp.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 244, 236)
NAVY = (16, 32, 61)
NAVY2 = (24, 48, 88)
INK = (22, 26, 34)
MUTED = (90, 96, 110)
RED = (178, 34, 34)
GOLD = (198, 142, 32)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(), ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_icon(d, kind, cx, cy, r, color):
    """Small flat pictogram, drawn with PIL shapes only."""
    if kind == "target":  # Gaza: crosshair / strike
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=6)
        d.ellipse([cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2],
                  outline=color, width=4)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=color)
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            d.line([cx + dx * (r + 4), cy + dy * (r + 4),
                    cx + dx * (r + 16), cy + dy * (r + 16)], fill=color, width=5)
    elif kind == "mountain":  # Reko Diq mine: mountain + warning
        d.polygon([(cx - r, cy + r // 2), (cx, cy - r), (cx + r, cy + r // 2)],
                  outline=color, width=5)
        d.polygon([(cx - r // 3, cy + r // 2), (cx, cy - r // 4),
                   (cx + r // 3, cy + r // 2)], fill=color)
        d.line([cx - r, cy + r // 2, cx + r, cy + r // 2], fill=color, width=5)
    elif kind == "ship":  # Hormuz: tanker + flame
        d.polygon([(cx - r, cy + r // 4), (cx - r // 2, cy - r // 2),
                   (cx + r // 2, cy - r // 2), (cx + r, cy + r // 4),
                   (cx + r // 2, cy + r // 2), (cx - r // 2, cy + r // 2)],
                  outline=color, width=5)
        d.line([cx - r // 4, cy - r // 2, cx - r // 4, cy - r],
               fill=color, width=5)
        d.polygon([(cx - r // 5, cy - r - 6), (cx + r // 6, cy - r // 2 - 4),
                   (cx + r // 3, cy - r - 2), (cx + r // 8, cy - r // 2)],
                  fill=(214, 96, 32))
        d.line([cx - r - 8, cy + r // 2 + 12, cx + r + 8, cy + r // 2 + 12],
               fill=color, width=4)
    elif kind == "scales":  # Execution / justice
        d.line([cx, cy - r, cx, cy + r // 2], fill=color, width=5)
        d.line([cx - r, cy - r // 2, cx + r, cy - r // 2], fill=color, width=5)
        for s in (-1, 1):
            d.line([cx + s * r, cy - r // 2, cx + s * (r - 8), cy + r // 4],
                   fill=color, width=4)
            d.arc([cx + s * r - 16, cy + r // 4 - 6, cx + s * r + 16,
                   cy + r // 4 + 26], 0, 180, fill=color, width=4)
        d.line([cx - r // 2, cy + r // 2, cx + r // 2, cy + r // 2],
               fill=color, width=5)
    elif kind == "coin":  # Bitcoin crash: coin + down arrow
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=6)
        d.ellipse([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8],
                  outline=color, width=3)
        d.text((cx, cy - 4), "B", font=font(SANS_B, 44), fill=color,
               anchor="mm")
        d.line([cx + r // 2, cy + r - 2, cx + r // 2, cy + r + 22],
               fill=RED, width=6)
        d.polygon([(cx + r // 2 - 10, cy + r + 12), (cx + r // 2 + 10, cy + r + 12),
                   (cx + r // 2, cy + r + 28)], fill=RED)
    elif kind == "dome":  # Capitol: dome + columns
        d.arc([cx - r // 2, cy - r, cx + r // 2, cy], 180, 360,
              fill=color, width=6)
        d.line([cx, cy - r - 8, cx, cy - r], fill=color, width=4)
        d.line([cx - r, cy, cx + r, cy], fill=color, width=5)
        for i, x in enumerate((cx - r + 10, cx - r // 3, cx + r // 3, cx + r - 10)):
            d.line([x, cy + 4, x, cy + r - 6], fill=color, width=5)
        d.line([cx - r, cy + r - 2, cx + r, cy + r - 2], fill=color, width=5)


STORIES = [
    ("GAZA", RED, "target",
     "Israel says strike killed\nHamas chief",
     "Netanyahu says an overnight raid killed the armed wing's commander; a Gaza City strike killed four people."),
    ("PAKISTAN", (146, 90, 18), "mountain",
     "Eight hostages killed\nat Reko Diq mine",
     "Militants hit the Balochistan mining project; security forces rescued more than 1,000 staff."),
    ("STRAIT OF HORMUZ", (18, 110, 130), "ship",
     "Tankers ablaze, US jet\ndown near Hormuz",
     "Iran says five tankers caught fire after blasts; a US F-16 went down and its pilot was rescued."),
    ("UNITED STATES", NAVY2, "scales",
     "First US firing-squad\nexecution since 1961",
     "Nidal Hasan, convicted over the 2009 Fort Hood shooting, was executed in Texas."),
    ("MARKETS", (24, 120, 60), "coin",
     "Bitcoin sinks 25%\nin five days",
     "The crypto slide deepened to about $44,000 as security fears spread after new AI research."),
    ("US POLITICS", (96, 60, 140), "dome",
     "Schumer to retire\nin 2028",
     "The Senate's top Democrat will end a near-50-year run in Congress."),
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead ---
    d.rectangle([0, 0, W, 168], fill=NAVY)
    d.rectangle([0, 168, W, 174], fill=GOLD)
    d.text((512, 58), "THE WORLD IN ONE DAY", font=font(SERIF_B, 54),
           fill=(255, 255, 255), anchor="mm")
    d.text((512, 122), "Sunday, 6 December 2026  ·  The day's top stories",
           font=font(SANS, 26), fill=(205, 214, 228), anchor="mm")

    # --- story grid: 2 cols x 3 rows ---
    margin, gap = 24, 20
    top = 196
    pw = (W - 2 * margin - gap) // 2
    ph = (H - top - 56 - 2 * gap) // 3
    for i, (tag, color, icon, headline, summary) in enumerate(STORIES):
        x = margin + (i % 2) * (pw + gap)
        y = top + (i // 2) * (ph + gap)
        d.rounded_rectangle([x, y, x + pw, y + ph], radius=10,
                            fill=(255, 255, 255), outline=(210, 208, 198), width=2)
        d.rectangle([x, y, x + 8, y + ph], fill=color)
        # tag
        d.text((x + 26, y + 22), tag, font=font(SANS_B, 19), fill=color)
        # icon, top right
        draw_icon(d, icon, x + pw - 62, y + 56, 30, color)
        # headline (two lines, wrapped to leave room for icon on line 1)
        hf = font(SANS_B, 27)
        lines = wrap(d, headline.replace("\n", " "), hf, pw - 130)
        yy = y + 52
        for ln in lines[:2]:
            d.text((x + 26, yy), ln, font=hf, fill=INK)
            yy += 33
        # summary
        sf = font(SANS, 20)
        slines = wrap(d, summary, sf, pw - 52)
        yy += 6
        for ln in slines[:3]:
            d.text((x + 26, yy), ln, font=sf, fill=MUTED)
            yy += 26

    # --- footer ---
    d.text((512, H - 30),
           "Sources: BBC · The New York Times · Reuters · Al Jazeera  —  6 December 2026",
           font=font(SANS, 17), fill=MUTED, anchor="mm")

    img.save("entry.png", optimize=True)
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
