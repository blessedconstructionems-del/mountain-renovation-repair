from PIL import Image, ImageDraw, ImageFont
import os, sys, math

def draw_star(draw, cx, cy, size, color):
    pts = []
    for i in range(10):
        angle = math.pi / 2 - (i * math.pi / 5)
        r = size if i % 2 == 0 else size * 0.42
        pts.append((cx + r * math.cos(angle), cy - r * math.sin(angle)))
    draw.polygon(pts, fill=color)

OUT = sys.argv[1] if len(sys.argv) > 1 else "og.jpg"
BG_PATH = "/tmp/og_bg.jpg"

# Brand config
BRAND_NAME_TOP = "MOUNTAIN"
BRAND_NAME_BOT = "RENOVATION"
EYEBROW = "TREASURE VALLEY · IDAHO"
TAGLINE = "Kitchen · Bath · Additions · Decks · Exteriors"
STARS_TEXT = "5.0  ·  Locally Owned · 5-Star Rated"
FOOTLINE = "Call (208) 725-9852  ·  Licensed  ·  Free On-Site Estimates"
ACCENT = (249, 115, 22, 255)
DARK = (10, 10, 12, 255)
TEXT = (250, 250, 247)
MUTED = (180, 180, 175)

W, H = 1200, 630

def load_font(*paths_with_size):
    for path, size in paths_with_size:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()

# Background prep
bg = Image.open(BG_PATH).convert("RGB")
bw, bh = bg.size
target_ratio = W / H
src_ratio = bw / bh
if src_ratio > target_ratio:
    new_w = int(bh * target_ratio)
    left = (bw - new_w) // 2
    bg = bg.crop((left, 0, left + new_w, bh))
else:
    new_h = int(bw / target_ratio)
    top = (bh - new_h) // 2
    bg = bg.crop((0, top, bw, top + new_h))
bg = bg.resize((W, H), Image.LANCZOS).convert("RGBA")

# Dark gradient overlay (stronger on left where text lives)
overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
o = ImageDraw.Draw(overlay)
for x in range(W):
    a = max(120, int(225 - (x / W) * 110))
    o.line([(x, 0), (x, H)], fill=(8, 8, 12, a))

# Solid dark band at bottom for footline contrast
for y in range(H - 100, H):
    a = int(180 + ((y - (H - 100)) / 100) * 60)
    if a > 240: a = 240
    o.line([(0, y), (W, y)], fill=(8, 8, 12, a))

img = Image.alpha_composite(bg, overlay)
draw = ImageDraw.Draw(img)

# Left accent bar
draw.rectangle([(0, 0), (14, H)], fill=ACCENT)

# Brand mark — composite the real logo PNG (with alpha)
import os.path
_logo_path = os.path.expanduser("~/trades-sites/mountain-renovation-repair/logo.png")
if os.path.exists(_logo_path):
    logo = Image.open(_logo_path).convert("RGBA")
    # Resize to ~110px tall preserving aspect
    target_h = 120
    logo_w = int(logo.size[0] * target_h / logo.size[1])
    logo = logo.resize((logo_w, target_h), Image.LANCZOS)
    img.paste(logo, (60, 60), logo)
else:
    # Fallback: red rounded square with DR text
    mx, my, ms = 70, 75, 84
    draw.rounded_rectangle([(mx, my), (mx + ms, my + ms)], radius=16, fill=ACCENT)
    mark_font = load_font(("/System/Library/Fonts/Helvetica.ttc", 42),
                           ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 42))
    dr_text = "DR"
    dr_bbox = draw.textbbox((0, 0), dr_text, font=mark_font)
    dr_w = dr_bbox[2] - dr_bbox[0]
    dr_h = dr_bbox[3] - dr_bbox[1]
    draw.text((mx + (ms - dr_w) / 2, my + (ms - dr_h) / 2 - 4), dr_text,
              fill=(10, 10, 12), font=mark_font)

# Eyebrow
eyebrow_font = load_font(("/System/Library/Fonts/Helvetica.ttc", 22),
                          ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 22))
draw.text((70, 200), EYEBROW, fill=ACCENT, font=eyebrow_font)

# Main title
title_font = load_font(("/System/Library/Fonts/Supplemental/Arial Black.ttf", 96),
                        ("/System/Library/Fonts/Helvetica.ttc", 96))
draw.text((70, 220), BRAND_NAME_TOP, fill=TEXT, font=title_font)
draw.text((70, 320), BRAND_NAME_BOT, fill=TEXT, font=title_font)

# Tagline
tag_font = load_font(("/System/Library/Fonts/Helvetica.ttc", 28),
                      ("/System/Library/Fonts/Supplemental/Arial.ttf", 28))
draw.text((70, 435), TAGLINE, fill=(235, 235, 230), font=tag_font)

# Star rating — draw 5 polygon stars then text
star_font = load_font(("/System/Library/Fonts/Helvetica.ttc", 28),
                       ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 28))
sx = 78
for i in range(5):
    draw_star(draw, sx + i * 40, 487, 16, ACCENT)
draw.text((sx + 5 * 40 + 22, 472), STARS_TEXT, fill=(255, 255, 250), font=star_font)

# Footline (on the dark band)
foot_font = load_font(("/System/Library/Fonts/Helvetica.ttc", 24),
                       ("/System/Library/Fonts/Supplemental/Arial.ttf", 24))
draw.text((70, 555), FOOTLINE, fill=(225, 225, 220), font=foot_font)

img.convert("RGB").save(OUT, quality=88, optimize=True)
print(f"wrote {OUT}  ({os.path.getsize(OUT)} bytes)")
