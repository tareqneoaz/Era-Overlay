#!/usr/bin/env python3
"""
Era Overlay channel banner (2560x1440), artwork only: YouTube already shows the logo and channel name under
the banner. The films' "layer by layer" idea as a floating stack of four map sheets (terrain; rivers and roads;
armies at one scale; movement), beside a short headline, on deep navy with a warm glow.

Everything that matters sits in the strip every device shows (y 508..931); the headline and the stack stay
inside the 1546 px phone-safe width; the sheet labels and the faint clock ring are extras for desktop and TV.

Run:  .venv\\Scripts\\python.exe engine/brand_gen.py   (makes the logo and this banner)
"""
import math
import os

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from PIL import Image, ImageDraw, ImageFilter

from engine.brand_gen import (BRAND, PAL, CREAM, RED, _font, _field, _map, _river, _tapered_arrow,
                              SOLDIER, FIG_W, FIG_H, soldier_path)

W, H = 2560, 1440
BG = (17, 23, 37)
GOLD_RGB = (212, 168, 79)


def _sheet(draw_fn, px=1000, background=None):
    """One map layer on its own square sheet (0..1 data coords); transparent unless `background`."""
    fig = plt.figure(figsize=(px / 100, px / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    if background is not None:
        fig.patch.set_facecolor(background)
    tmp = os.path.join(BRAND, "_sheet.tmp.png")
    draw_fn(ax)
    fig.savefig(tmp, dpi=100, transparent=background is None, facecolor=background or "none")
    plt.close(fig)
    img = Image.open(tmp).convert("RGBA")
    img.load()
    os.remove(tmp)
    return img


def _iso(img, width):
    """Lays a square sheet flat in isometric view: turned 45 degrees, squashed to a 2:1 diamond."""
    img = img.rotate(45, resample=Image.BICUBIC, expand=True)
    return img.resize((width, width // 2), Image.LANCZOS)


def _diamond_mask(width):
    m = Image.new("L", (width * 4, width * 2))
    ImageDraw.Draw(m).polygon([(0, width), (width * 2, 0), (width * 4, width), (width * 2, width * 2)], fill=255)
    return m.resize((width, width // 2), Image.LANCZOS)


def _sheets():
    rivers = [[(-0.05, 0.62), (0.2, 0.55), (0.38, 0.6), (0.55, 0.45), (0.7, 0.42), (0.85, 0.25), (1.05, 0.2)],
              [(0.3, 1.05), (0.36, 0.85), (0.33, 0.62)]]
    terrain = _sheet(lambda ax: _map(ax, 500, 500, seed=21, contour_lw=2.2, rivers=[], scale=1.1),
                     background=PAL["parchment_land"])

    def water_roads(ax):
        for pts in rivers:
            _river(ax, pts, 16)
        for pts in ([(-0.05, 0.2), (0.3, 0.3), (0.6, 0.28), (1.05, 0.4)],
                    [(0.55, -0.05), (0.6, 0.3), (0.7, 0.7), (0.66, 1.05)]):
            q = np.array(pts)
            ax.plot(q[:, 0], q[:, 1], color=PAL["road_casing"], linewidth=13, solid_capstyle="round")
            ax.plot(q[:, 0], q[:, 1], color=PAL["road_fill"], linewidth=8, solid_capstyle="round")

    def armies(ax):
        fw = 0.036
        fh = fw * FIG_H / FIG_W

        def formation(x0, y0, cols, rows, color):
            spots = [(x0 + c * fw * 1.4, y0 + r * fh * 1.3) for r in range(rows) for c in range(cols)]
            ax.add_artist(PathPatch(soldier_path(spots, SOLDIER, fw, fh), facecolor=color, edgecolor=CREAM, linewidth=1.2))
        formation(0.12, 0.64, 5, 2, PAL["faction_primary_navy"])
        formation(0.16, 0.34, 4, 2, PAL["faction_primary_navy"])
        formation(0.66, 0.58, 5, 2, PAL["faction_tertiary_slate"])
        formation(0.70, 0.24, 4, 2, PAL["faction_tertiary_slate"])

    def moves(ax):
        _tapered_arrow(ax, [(0.32, 0.42), (0.46, 0.53), (0.62, 0.47)], 0.025, 0.06, 0.13, 0.09,
                       PAL["faction_primary_navy"], halo=CREAM)
        _tapered_arrow(ax, [(0.68, 0.72), (0.53, 0.82), (0.37, 0.77)], 0.025, 0.06, 0.13, 0.09, RED, halo=CREAM)
        for cx, cy in ((0.5, 0.64), (0.48, 0.3)):
            for sx in (-1, 1):
                ax.plot([cx - 0.03 * sx, cx + 0.03 * sx], [cy - 0.03, cy + 0.03], color=RED, linewidth=11,
                        solid_capstyle="round")

    return [("01", "TERRAIN", terrain), ("02", "RIVERS & ROADS", _sheet(water_roads)),
            ("03", "ARMIES AT ONE SCALE", _sheet(armies)), ("04", "MOVEMENT & TIME", _sheet(moves))]


def _background():
    img = Image.new("RGBA", (W, H), BG + (255,))
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, H / W)
    ax.axis("off")
    X, Y, Z = _field(640, 360, seed=3, blobs=30)
    ax.contour(X, Y, Z, levels=22, colors="#C9B98F", linewidths=1.1, alpha=0.10)
    tmp = os.path.join(BRAND, "_bg.tmp.png")
    fig.savefig(tmp, dpi=100, transparent=True)
    plt.close(fig)
    lines = Image.open(tmp).convert("RGBA")
    lines.load()
    os.remove(tmp)
    img.alpha_composite(lines)
    # Warm glow behind the stack, darker edges
    glow = Image.new("L", (W, H))
    ImageDraw.Draw(glow).ellipse((1200, 420, 2150, 1020), fill=125)
    img = Image.composite(Image.new("RGBA", (W, H), (122, 94, 54, 255)), img, glow.filter(ImageFilter.GaussianBlur(150)))
    edge = Image.new("L", (W, H))
    edge.putdata([int(150 * max(0.0, (max(abs(x - W / 2) / (W / 2) * 0.9, abs(y - H / 2) / (H / 2)) - 0.55) / 0.45) ** 1.6)
                  for y in range(H) for x in range(W)])
    img = Image.composite(Image.new("RGBA", (W, H), (6, 8, 14, 255)), img, edge)
    # A large faint clock ring on the far left (desktop and TV only): the channel's clock motif
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ring)
    cx, cy, r = 250, 720, 420
    dr.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD_RGB + (70,), width=4)
    for k in range(60):
        a = math.radians(k * 6)
        r0 = r - (46 if k % 5 == 0 else 20)
        dr.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + (r - 8) * math.cos(a), cy + (r - 8) * math.sin(a)),
                fill=GOLD_RGB + ((95,) if k % 5 == 0 else (45,)), width=5 if k % 5 == 0 else 2)
    img.alpha_composite(ring)
    return img


def generate_banner(out_png=os.path.join(BRAND, "banner_2560x1440.png")):
    img = _background()
    SW, cxs, top, gap = 560, 1680, 510, 48
    mask = _diamond_mask(SW)
    f_lab = _font(["GARABD.TTF"], 24)
    sheets = _sheets()
    for i, (num, name, sheet) in enumerate(sheets):
        y = top + (len(sheets) - 1 - i) * gap
        x = cxs - SW // 2
        # Soft shadow, a faint glass plate (layers above the terrain), the layer itself, a fine edge
        shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sh = Image.new("RGBA", (SW, SW // 2), (0, 0, 0, 255))
        sh.putalpha(mask.point(lambda v: int(v * (0.6 if i == 0 else 0.25))))
        shadow.alpha_composite(sh, (x + 8, y + 24))
        img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(14)))
        if i:
            plate = Image.new("RGBA", (SW, SW // 2), (247, 241, 223, 255))
            plate.putalpha(mask.point(lambda v: int(v * 0.07)))
            img.alpha_composite(plate, (x, y))
        flat = _iso(sheet, SW)
        flat.putalpha(Image.composite(flat.getchannel("A"), Image.new("L", flat.size), mask))
        img.alpha_composite(flat, (x, y))
        d = ImageDraw.Draw(img)
        pts = [(x, y + SW // 4), (x + SW // 2, y), (x + SW, y + SW // 4), (x + SW // 2, y + SW // 2)]
        d.line(pts + [pts[0]], fill=GOLD_RGB + (255,) if i == 0 else (247, 241, 223, 170), width=2)
        # Numbered label on a leader line, right of each sheet's corner
        lx, ly = x + SW, y + SW // 4
        d.line((lx + 14, ly, lx + 80, ly), fill=GOLD_RGB + (230,), width=2)
        d.text((lx + 92, ly), num, font=f_lab, fill=(214, 82, 76), anchor="lm")
        tx = lx + 92 + d.textlength(num, font=f_lab) + 14
        for ch in name:
            d.text((tx, ly), ch, font=f_lab, fill=(236, 228, 206), anchor="lm")
            tx += d.textlength(ch, font=f_lab) + 3

    # Headline, inside the phone-safe area
    d = ImageDraw.Draw(img)
    X0 = 585
    f = _font(["GARABD.TTF"], 30)
    x = X0
    for ch in "BATTLES  ·  CAMPAIGNS  ·  SIEGES":
        d.text((x, 590), ch, font=f, fill=(214, 82, 76), anchor="ls")
        x += d.textlength(ch, font=f) + 5
    d.line((X0, 614, X0 + 120, 614), fill=GOLD_RGB, width=3)
    big = _font(["GARABD.TTF"], 104)
    d.text((X0 - 4, 720), "History,", font=big, fill=CREAM, anchor="ls")
    d.text((X0 - 4, 824), "layer by layer.", font=big, fill=CREAM, anchor="ls")
    d.text((X0, 886), "Mapped on its real clock, hour by hour, on the real ground.", font=_font(["GARAIT.TTF"], 38),
           fill=(205, 196, 172), anchor="ls")
    img = img.convert("RGB")
    img.save(out_png)

    chk = img.copy()
    dc = ImageDraw.Draw(chk)
    dc.rectangle((507, 508, 2053, 931), outline=(255, 0, 0), width=5)
    dc.rectangle((0, 508, 2559, 931), outline=(0, 120, 255), width=5)
    chk.resize((1280, 720), Image.LANCZOS).save(os.path.join(BRAND, "checks", "banner_safe_area_check.png"))
    print(f"[Brand] Banner -> {out_png}")
