"""Thumbnails for "Battle of Thermopylae on the Map: Where Did the Sea Go?" around the owner's words "THE SEA WAS HERE"
(changed from "SEA TO FIELDS" by the owner, 18 Dec 2026, DIRECTIONS #69)
(layout lock 18 Dec 2026, DIRECTIONS #64: all three layouts in a thumbnail test under the one title).

Every element is drawn by code from data (no AI images, no stock):
  - today: Copernicus Sentinel-2 L2A true colour, July/Aug 2025 (gis/tci.npy), its water class for today's sea
    (gis/sea.npy), Copernicus DEM 30 m (gis/dem.npy), all on a lon/lat grid 22.30-22.80 E, 38.68-38.98 N at 0.0001 deg
    (made by research/fetch_s2.py);
  - the 480 BC, 1830 and 1876 shorelines traced from Kraft et al. 1987 via Rapp (2013) Fig. 6
    (research/shorelines_kraft.json, see its "_about");
  - the cross-section (C) redrawn from Rapp Fig. 1 (after Kraft et al.): cores TP-4, TP-2, TP-3 at the middle gate.

  A  "Zoom circle"  today's plain with the 480 BC gulf painted back; a circle on the middle gate: cliff, wall, sea
  B  "Coast walks"  480 BC -> 1830 -> 1876 -> today, one red arrow from the pass to today's sea
  C  "Buried pass"  the ground at the middle gate cut open: up to 20 m laid down on the 480 BC shore

Rules (CLAUDE.md section 4, era-overlay-engine THUMB): the owner's words exactly, heavy block type with a black stroke
at 15-25% of the height; series look of Tyre (white words, slate, chips); mid-tone, hairline light edge; at most three
main things and two labels; bottom-right 15% empty; check at 168 px and in grayscale.
Run: python projects/thermopylae_480bc/research/thumbnail_design.py
Writes thumb_A.png, thumb_B.png, thumb_C.png (1280x720) in the project and previews/thumbs_168.png.
"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
GIS = os.path.join(PROJ, "gis")
W, H = 1280, 720
WORDS = "THE SEA WAS HERE"
SLATE = (58, 70, 84)
EDGE = (226, 222, 210)
RED = (200, 62, 59)
TEAL = (24, 92, 124)
GOLD = (232, 185, 74)
# the Sentinel-2 grid
GW, GS, GE, GN = 22.30, 38.68, 22.80, 38.98
KOLONOS = (22.53829, 38.79651)          # Pleiades 541140 (DARE), the hill of the last stand (ledger T31-T32)


def font(size, kind="black"):
    paths = {"black": ["/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", "C:/Windows/Fonts/ariblk.ttf"],
             "bold": ["/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", "C:/Windows/Fonts/seguisb.ttf"]}[kind]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def words(d, xy, size, anchor="mm", text=WORDS, fill=(255, 255, 255), max_w=W - 90):
    while size > 40 and d.textbbox((0, 0), text, font=font(size))[2] > max_w:
        size -= 2
    d.text(xy, text, font=font(size), fill=fill, anchor=anchor, stroke_width=max(4, size // 14),
           stroke_fill=(0, 0, 0))


def chip(d, xy, text, bg, fg=(255, 255, 255), size=34, anchor="la"):
    f = font(size, "bold")
    l, t, r, b = d.textbbox(xy, text, font=f, anchor=anchor)
    d.rounded_rectangle((l - 14, t - 9, r + 14, b + 9), 8, fill=bg)
    d.text(xy, text, font=f, fill=fg, anchor=anchor)


def finish(im, name):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=EDGE, width=2)
    out = os.path.join(PROJ, f"thumb_{name}.png")
    im.save(out)
    return out


class View:
    """A lon/lat window of the Sentinel-2 grid drawn into a w x h box (equirectangular, true aspect at 38.85 N)."""

    def __init__(self, lon0, lat0, lon1, lat1, w, h):
        self.lon0, self.lat0, self.lon1, self.lat1, self.w, self.h = lon0, lat0, lon1, lat1, w, h
        tci = np.load(os.path.join(GIS, "tci.npy"), mmap_mode="r")
        gh, gw = tci.shape[1:]
        x0 = int((lon0 - GW) / (GE - GW) * gw); x1 = int((lon1 - GW) / (GE - GW) * gw)
        y0 = int((GN - lat1) / (GN - GS) * gh); y1 = int((GN - lat0) / (GN - GS) * gh)
        self.crop = (x0, y0, x1, y1)
        img = Image.fromarray(np.moveaxis(np.asarray(tci[:, y0:y1, x0:x1]), 0, 2))
        img = Image.eval(img, lambda v: int(255 * (v / 255) ** 0.85))          # lift shadows to mid-tone
        self.img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.15)).enhance(1.12).resize((w, h), Image.LANCZOS)
        sea = np.load(os.path.join(GIS, "sea.npy"), mmap_mode="r")[y0:y1, x0:x1]
        self.sea = Image.fromarray((np.asarray(sea) * 255).astype(np.uint8)).resize((w, h), Image.NEAREST)

    def px(self, lon, lat):
        return ((lon - self.lon0) / (self.lon1 - self.lon0) * self.w, (self.lat1 - lat) / (self.lat1 - self.lat0) * self.h)

    def line(self, pts):
        return [self.px(a, b) for a, b in pts]


def shorelines():
    return json.load(open(os.path.join(HERE, "shorelines_kraft.json")))


def old_sea_mask(v, L480):
    """Ground that was sea in 480 BC and is land now: inside the 480 BC line, closed through today's sea."""
    pts = v.line(L480)
    poly = pts + [v.px(22.627, 38.845)]                                       # close straight across today's gulf
    m = Image.new("L", (v.w, v.h), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    m = np.minimum(np.asarray(m), 255 - np.asarray(v.sea))
    return Image.fromarray(m)


def dashed(d, pts, fill, width, dash=26, gap=14, outline=None):
    seg = []
    acc = 0.0
    on = True
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        L = max(1e-6, np.hypot(x1 - x0, y1 - y0))
        t = 0.0
        while t < L:
            step = min(L - t, (dash if on else gap) - acc)
            xa, ya = x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L
            t += step; acc += step
            xb, yb = x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L
            if on:
                seg.append(((xa, ya), (xb, yb)))
            if acc >= (dash if on else gap) - 1e-6:
                on = not on; acc = 0.0
    if outline:
        for a, b in seg:
            d.line([a, b], fill=outline, width=width + 6)
    for a, b in seg:
        d.line([a, b], fill=fill, width=width)


def coast_edge(v):
    """Today's coastline as a white line (edge of the Sentinel-2 water class)."""
    s = np.asarray(v.sea) > 0
    e = s ^ np.asarray(Image.fromarray(s.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(5))) .astype(bool)
    return e


def option_a():
    L = shorelines()["480 BC"]
    v = View(22.355, 38.770, 22.735, 38.9367, W, H)         # 32.9 x 18.5 km, true 16:9 at this latitude
    base = v.img.convert("RGBA")
    m = old_sea_mask(v, L)
    teal = Image.new("RGBA", (W, H), TEAL + (0,))
    teal.putalpha(m.point(lambda a: int(a * 0.74)))
    im = Image.alpha_composite(base, teal)
    d = ImageDraw.Draw(im)
    dashed(d, v.line(L), (255, 255, 255), 6, outline=(10, 20, 30))
    # zoom circle on the middle gate (a drawn reconstruction, not a photo): cliff, wall, strip, sea
    kx, ky = v.px(*KOLONOS)
    cx, cy, r = 250, 480, 170                                                       # bottom-left: keep bottom-right empty
    d.line([(kx, ky), (cx + r * 0.80, cy + r * 0.55)], fill=(255, 255, 255), width=4)
    d.ellipse((kx - 12, ky - 12, kx + 12, ky + 12), outline=(255, 255, 255), width=4)
    zoom = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    z = ImageDraw.Draw(zoom)
    z.rectangle((0, 0, 2 * r, 2 * r), fill=TEAL + (255,))                          # the 480 BC sea (north, up)
    z.polygon([(0, 2 * r), (0, 236), (90, 222), (170, 238), (250, 226), (2 * r, 240), (2 * r, 2 * r)],
              fill=(236, 220, 176, 255))                                            # the strip of shore
    z.polygon([(0, 2 * r), (0, 276), (80, 266), (150, 282), (230, 270), (2 * r, 284), (2 * r, 2 * r)],
              fill=(96, 92, 80, 255))                                               # Kallidromon cliff
    for k in range(0, 2 * r, 22):
        z.line([(k, 2 * r), (k + 30, 280)], fill=(70, 66, 58, 255), width=3)
    z.line([(150, 230), (150, 276)], fill=RED + (255,), width=18)                   # the Phocian wall across the strip
    mask = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    im.paste(zoom, (cx - r, cy - r), mask)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255), width=7)
    chip(d, (cx, cy - r + 58), "480 BC", RED, anchor="mm", size=30)
    words(d, (W // 2, 92), 112)
    chip(d, (v.px(22.505, 38.872)), "TODAY: FIELDS", (20, 24, 30), size=28, anchor="mm")
    return finish(im.convert("RGB"), "A")


def option_b():
    S = shorelines()
    v = View(22.40, 38.7745, 22.64, 38.880, W, H)          # 20.8 x 11.7 km, true 16:9
    im = v.img.convert("RGBA")
    d = ImageDraw.Draw(im)
    e = coast_edge(v)
    ys, xs = np.nonzero(e)
    for x, y in zip(xs, ys):
        d.ellipse((x - 2.5, y - 2.5, x + 2.5, y + 2.5), fill=(255, 255, 255))
    for key in ("1830", "1876"):                                                   # the coast stepping out, unlabelled
        dashed(d, v.line(S[key]), (235, 235, 235), 5, dash=14, gap=10, outline=(10, 14, 20))
    dashed(d, v.line(S["480 BC"]), RED, 11, outline=(255, 255, 255))
    kx, ky = v.px(*KOLONOS)
    tx, ty = v.px(22.5555, 38.833)                 # today's nearest sea from Kolonos (Sentinel-2, 2025): about 4.3 km
    ang = np.arctan2(ty - ky, tx - kx)
    hx, hy = tx - 34 * np.cos(ang), ty - 34 * np.sin(ang)
    d.line([(kx, ky), (hx, hy)], fill=(0, 0, 0), width=26)
    d.line([(kx, ky), (hx, hy)], fill=RED, width=18)
    head = [(tx, ty), (hx + 30 * np.cos(ang + 2.2), hy + 30 * np.sin(ang + 2.2)),
            (hx + 30 * np.cos(ang - 2.2), hy + 30 * np.sin(ang - 2.2))]
    d.polygon(head, fill=RED, outline=(0, 0, 0))
    chip(d, (kx - 10, ky + 46), "480 BC", RED, anchor="mm", size=30)
    chip(d, (tx + 70, ty - 40), "TODAY", (20, 24, 30), anchor="mm", size=30)
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for y in range(0, 190):
        sd.line([(0, y), (W, y)], fill=(30, 36, 44, int(170 * (1 - y / 190))))
    im = Image.alpha_composite(im, shade)
    d = ImageDraw.Draw(im)
    words(d, (W // 2, 92), 112)
    return finish(im.convert("RGB"), "B")


def option_c():
    """Cross-section at the middle gate, redrawn from Rapp Fig. 1 (after Kraft et al.): 0-1250 m south to north,
    +40 to -30 m. Today's surface on the travertine fan; the 480 BC shore at about sea level near the cliff."""
    im = Image.new("RGB", (W, H), SLATE)
    d = ImageDraw.Draw(im)
    X0, X1, Y0, Y1 = 40, 1240, 190, 700                 # drawing box
    def P(xm, zm):                                       # metres along, metres above sea level
        return (X0 + xm / 1250 * (X1 - X0), Y0 + (40 - zm) / 70 * (Y1 - Y0))
    surface = [(0, 40), (180, 36), (250, 26), (330, 21), (500, 17), (640, 13), (720, 9), (800, 7), (1000, 5), (1250, 3)]
    old = [(0, 40), (180, 36), (250, 26), (285, 4), (300, 0.5), (1250, 0.5)]       # cliff foot and the 480 BC shore
    # older seabed (marine sands and muds laid down before 480 BC), then the shallow sea of 480 BC on top of it
    d.polygon([P(290, 0.5), P(1250, -4), P(1250, -30), P(295, -30)], fill=(120, 112, 98))
    d.polygon([P(300, 0.5), P(1250, 0.5), P(1250, -4), P(300, 0.3)], fill=TEAL)
    # mountain (Mesozoic limestone) on the left
    d.polygon([P(0, 40), P(180, 36), P(250, 26), P(285, 4), P(300, -30), P(0, -30)], fill=(92, 88, 80))
    # sediment laid down since 480 BC: travertine near the mountain, silt and fields further out
    top = [P(*p) for p in surface]
    d.polygon(top + [P(1250, 0.5), P(300, 0.5), P(285, 4), P(250, 26)], fill=(214, 196, 150))
    sx, sz = zip(*surface)
    for f in (0.35, 0.7):                                # bedding lines inside the wedge, following the surface
        xs = np.linspace(310, 1250, 40)
        d.line([P(x, 0.5 + f * (np.interp(x, sx, sz) - 0.5)) for x in xs], fill=(190, 170, 122), width=3)
    # today's fields on top
    d.line(top, fill=(96, 140, 60), width=14)
    # 480 BC shore line, dashed, and a row of hoplites on it
    dashed(d, [P(250, 26), P(285, 4), P(300, 0.5), P(1250, 0.5)], (255, 255, 255), 5, outline=(10, 14, 20))
    for k in range(6):                                   # hoplites about 1.8 m tall at the section's scale
        x, y = P(292 + k * 3.2, 0.6)
        d.rectangle((x - 2, y - 13, x + 2, y), fill=(20, 20, 24))
        d.ellipse((x - 2, y - 17, x + 2, y - 13), fill=(20, 20, 24))
        d.ellipse((x + 1, y - 12, x + 6, y - 5), fill=RED)
    x, y = P(296, 0.5)
    d.ellipse((x - 26, y - 34, x + 30, y + 8), outline=RED, width=5)                # ring the men on the buried shore
    # depth bracket: up to 20 m
    bx = P(420, 0)[0]
    d.line([P(420, 19), P(420, 0.8)], fill=(255, 255, 255), width=5)
    for zz in (19, 0.8):
        x, y = P(420, zz); d.line([(x - 14, y), (x + 14, y)], fill=(255, 255, 255), width=5)
    chip(d, (bx + 24, P(0, 12)[1]), "UP TO 20 M", (20, 24, 30), size=30, anchor="lm")
    chip(d, P(560, -9), "480 BC SHORE", RED, size=30, anchor="mm")
    d.line([P(470, -6.5), P(330, 0.2)], fill=RED, width=5)
    words(d, (W // 2, 92), 112)
    return finish(im, "C")


def contact_sheet(paths):
    os.makedirs(os.path.join(PROJ, "previews"), exist_ok=True)
    ims = [Image.open(p) for p in paths]
    small = [i.resize((168, 94), Image.LANCZOS) for i in ims]
    gray = [s.convert("L").convert("RGB") for s in small]
    sheet = Image.new("RGB", (3 * 180 + 10, 2 * 104 + 10), (40, 40, 40))
    for k, (s, g) in enumerate(zip(small, gray)):
        sheet.paste(s, (10 + k * 180, 10)); sheet.paste(g, (10 + k * 180, 114))
    out = os.path.join(PROJ, "previews", "thumbs_168.png")
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(out)
    return out


if __name__ == "__main__":
    ps = [option_a(), option_b(), option_c()]
    print("\n".join(ps + [contact_sheet(ps)]))
