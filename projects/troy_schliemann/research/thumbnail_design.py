"""Thumbnails for "The Businessman Who Dug Through the Ruins of Troy" around the owner's words "DUG TOO DEEP"
(layout lock 19 Dec 2026, DIRECTIONS #90: all three layouts in a thumbnail test under the one title).

Every element is drawn by code from data (no AI images, no stock):
  - today: Copernicus Sentinel-2 L2A true colour, 21 Aug 2025 (gis/tci.npy) and its water class (gis/sea.npy) on a
    lon/lat grid 26.05-26.40 E, 39.85-40.08 N at 0.0001 deg (research/fetch_s2.py);
  - the bay about 5000-4500 years ago traced from Kayan 2023 Fig. 17 (research/kayan_bay.py, gis/bay_4500bp.npy);
  - Troy at Pleiades 550595; the mound and trench sizes from the ledger: mound about 31 m above the plain (T05),
    trench about 17 m deep (T07) and "98 feet broad at the top" (about 30 m, T08c), dug to the rock (T06).

  A  "Cut through nine cities"  the mound as a section; one wedge down to the rock, outlined red; TROY VI, TROY II
  B  "Scar on the hill"         the plain today with the old bay painted back; a circle on the hill with the trench
  C  "The hill, then cut"       1868 and 1873 side views at the same scale

Illustrative parts (go into loss_note if the film uses them): the layer thicknesses in A, the trench's floor width in A
and C, the mound's shape in B and C, the vertical exaggeration in C (2.5 times).
Rules (CLAUDE.md section 4, era-overlay-engine THUMB): the owner's words exactly, heavy block type with a black stroke
at 15-25% of the height; mid-tone, hairline light edge; at most three main things and two labels; bottom-right 15%
empty; check at 168 px and in grayscale.
Run: python projects/troy_schliemann/research/thumbnail_design.py
Writes thumb_A.png, thumb_B.png, thumb_C.png (1280x720) in the project and previews/thumbs_168.png.
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
GIS = os.path.join(PROJ, "gis")
W, H = 1280, 720
WORDS = "DUG TOO DEEP"
SLATE = (58, 70, 84)
SKY_TOP, SKY_BOT = (52, 64, 80), (96, 110, 124)
EDGE = (226, 222, 210)
RED = (200, 62, 59)
TEAL = (24, 92, 124)
DARK = (20, 24, 30)
GW, GS, GE, GN = 26.05, 39.85, 26.40, 40.08
TROY = (26.23852, 39.95744)              # Pleiades 550595

# Troy's layers, top to bottom: (name, thickness in m, colour). Thicknesses are illustrative and add up to the
# trench's depth of about 17 m (T07); the order and names follow the ledger (T15-T16).
LAYERS = [("IX", 2.5, (206, 192, 162)), ("VIII", 1.5, (192, 174, 142)), ("VII", 2.0, (178, 156, 122)),
          ("VI", 3.0, (196, 160, 112)), ("V", 1.5, (156, 130, 100)), ("IV", 1.5, (144, 118, 90)),
          ("III", 1.5, (132, 106, 82)), ("II", 2.0, (150, 88, 64)), ("I", 1.5, (114, 90, 70))]
ROCK = (88, 88, 90)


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
    d.rounded_rectangle((l - 14, t - 9, r + 14, b + 9), 8, fill=bg, outline=(0, 0, 0), width=2)
    d.text(xy, text, font=f, fill=fg, anchor=anchor)


def finish(im, name):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=EDGE, width=2)
    out = os.path.join(PROJ, f"thumb_{name}.png")
    im.save(out)
    return out


def sky(im, y1):
    d = ImageDraw.Draw(im)
    for y in range(int(y1) + 1):
        f = y / max(1, y1)
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * f) for a, b in zip(SKY_TOP, SKY_BOT)))


def workman(d, x, y, h, col=(18, 18, 22)):
    """A code-drawn digger, feet at (x, y), h px tall, with a pick raised."""
    hd = h * 0.17
    d.ellipse((x - hd / 2, y - h, x + hd / 2, y - h + hd), fill=col)
    d.line([(x, y - h + hd), (x, y - h * 0.42)], fill=col, width=max(3, int(h * 0.16)))
    d.line([(x, y - h * 0.42), (x - h * 0.16, y)], fill=col, width=max(2, int(h * 0.11)))
    d.line([(x, y - h * 0.42), (x + h * 0.16, y)], fill=col, width=max(2, int(h * 0.11)))
    d.line([(x, y - h * 0.72), (x + h * 0.30, y - h * 0.95)], fill=col, width=max(2, int(h * 0.09)))
    d.line([(x + h * 0.18, y - h * 1.05), (x + h * 0.44, y - h * 0.82)], fill=col, width=max(2, int(h * 0.08)))


# ---------------------------------------------------------------- A: the cut through nine cities
def option_a():
    im = Image.new("RGB", (W, H), SLATE)
    PXM = 21.0                                                    # px per metre (true scale, both axes)
    surf = lambda x: 232 + 0.000055 * (x - 520) ** 2               # the mound's top, a gentle hump
    xs = np.arange(0, W + 1, 4)
    sky(im, 300)
    d = ImageDraw.Draw(im)
    depth = sum(t for _, t, _ in LAYERS)
    # bands, each following the surface
    z0 = 0.0
    bands = {}
    for name, t, col in LAYERS:
        top = [(x, surf(x) + z0 * PXM) for x in xs]
        bot = [(x, surf(x) + (z0 + t) * PXM) for x in xs]
        d.polygon(top + bot[::-1], fill=col)
        d.line(bot, fill=tuple(int(c * 0.8) for c in col), width=2)
        bands[name] = (z0, z0 + t)
        z0 += t
    rock_top = [(x, surf(x) + depth * PXM) for x in xs]
    d.polygon(rock_top + [(W, H), (0, H)], fill=ROCK)
    for k in range(-200, W + 200, 46):                            # rock hatching
        d.line([(k, H), (k + 90, surf(k) + depth * PXM + 10)], fill=(74, 74, 76), width=3)
    d.line([(x, surf(x)) for x in xs], fill=(120, 140, 84), width=8)   # grass on top
    # the trench: about 30 m broad at the top, about 17 m deep, down to the rock; floor width illustrative
    cx, top_w, floor_w = 800, 30 * PXM, 13 * PXM
    xl, xr = cx - top_w / 2, cx + top_w / 2
    fl, fr = cx - floor_w / 2, cx + floor_w / 2
    yfloor = surf(cx) + depth * PXM
    wall_l = [(x, surf(x)) for x in np.arange(xl - 40, xl, 4)]
    cut = [(xl, surf(xl)), (fl, yfloor), (fr, yfloor), (xr, surf(xr))]
    void = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(void)
    vd.polygon(cut + [(xr, 0), (xl, 0)], fill=(0, 0, 0, 255))
    mask = void.split()[3]
    # inside the cut: the far wall in shadow (the same layers, dimmed), sky above the hill line
    far = Image.new("RGB", (W, H), (0, 0, 0))
    fd = ImageDraw.Draw(far)
    z0 = 0.0
    for name, t, col in LAYERS:
        y0, y1 = surf(cx) + z0 * PXM, surf(cx) + (z0 + t) * PXM
        fd.rectangle((0, y0, W, y1), fill=tuple(int(c * 0.42) for c in col))
        z0 += t
    fd.rectangle((0, yfloor, W, H), fill=(40, 40, 42))
    sky_img = im.copy()
    far_sky = Image.new("L", (W, H), 0)
    ImageDraw.Draw(far_sky).polygon([(x, max(surf(x), surf(xl))) for x in xs] + [(W, H), (0, H)], fill=255)
    far = Image.composite(far, sky_img, far_sky)
    im.paste(far, (0, 0), mask)
    d = ImageDraw.Draw(im)
    for k in range(6):                                            # diggers on the floor, about 1.7 m tall
        workman(d, fl + 40 + k * (floor_w - 80) / 5, yfloor - 2, 1.7 * PXM, col=(235, 228, 210))
    d.line(cut, fill=(0, 0, 0), width=16, joint="curve")
    d.line(cut, fill=RED, width=10, joint="curve")
    # labels on the band itself, left of the cut
    for name, bg in (("VI", DARK), ("II", RED)):
        a, b = bands[name]
        y = surf(200) + (a + b) / 2 * PXM
        chip(d, (60, y), f"TROY {name}", bg, size=32, anchor="lm")
    words(d, (W // 2 - 40, 112), 128)
    return finish(im, "A")


# ---------------------------------------------------------------- B: the scar on the hill
class View:
    """A lon/lat window of the Sentinel-2 grid drawn into a w x h box (equirectangular, true aspect at 39.96 N)."""

    def __init__(self, lon0, lat0, lon1, lat1, w, h):
        self.lon0, self.lat0, self.lon1, self.lat1, self.w, self.h = lon0, lat0, lon1, lat1, w, h
        tci = np.load(os.path.join(GIS, "tci.npy"), mmap_mode="r")
        gh, gw = tci.shape[1:]
        x0 = int((lon0 - GW) / (GE - GW) * gw); x1 = int((lon1 - GW) / (GE - GW) * gw)
        y0 = int((GN - lat1) / (GN - GS) * gh); y1 = int((GN - lat0) / (GN - GS) * gh)
        img = Image.fromarray(np.moveaxis(np.asarray(tci[:, y0:y1, x0:x1]), 0, 2))
        img = Image.eval(img, lambda v: int(255 * (v / 255) ** 0.8))
        self.img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.1)).enhance(1.1).resize((w, h), Image.LANCZOS)

        def load(name):
            a = np.load(os.path.join(GIS, name), mmap_mode="r")[y0:y1, x0:x1]
            return Image.fromarray((np.asarray(a) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
        self.sea, self.bay = load("sea.npy"), load("bay_4500bp.npy")

    def px(self, lon, lat):
        return ((lon - self.lon0) / (self.lon1 - self.lon0) * self.w, (self.lat1 - lat) / (self.lat1 - self.lat0) * self.h)


def edge_points(mask, step=1):
    m = np.asarray(mask) > 127
    e = m ^ np.asarray(Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(3))).astype(bool)
    ys, xs = np.nonzero(e)
    return xs[::step], ys[::step]


def option_b():
    lat0, lat1 = 39.905, 40.032
    lon_span = (lat1 - lat0) * 110.99 * 16 / 9 / (111.32 * np.cos(np.radians(39.96)))
    lon0 = 26.075
    v = View(lon0, lat0, lon0 + lon_span, lat1, W, H)
    im = v.img.convert("RGBA")
    # the sea of today: lifted from near-black to the brand's deep sea, mid-tone
    sea = Image.new("RGBA", (W, H), (30, 66, 92, 0))
    sea.putalpha(v.sea.point(lambda a: int(a * 0.55)))
    im = Image.alpha_composite(im, sea)
    old = np.minimum(np.asarray(v.bay), 255 - np.asarray(v.sea))
    teal = Image.new("RGBA", (W, H), TEAL + (0,))
    teal.putalpha(Image.fromarray(old).point(lambda a: int(a * 0.78)))
    im = Image.alpha_composite(im, teal)
    d = ImageDraw.Draw(im)
    # the old shore, dashed white (dots along the edge of the traced bay, on land only)
    xs, ys = edge_points(Image.fromarray(old))
    seam = np.asarray(v.sea.filter(ImageFilter.MaxFilter(9))) > 127
    for k, (x, y) in enumerate(zip(xs, ys)):
        if not seam[y, x] and (x // 9 + y // 9) % 3 != 0:
            d.ellipse((x - 2.2, y - 2.2, x + 2.2, y + 2.2), fill=(255, 255, 255))
    # today's coast, a thin white line
    xs, ys = edge_points(v.sea)
    for x, y in zip(xs, ys):
        d.point((x, y), fill=(235, 240, 245))
    # Troy, ringed, with a leader to the zoom circle
    tx, ty = v.px(*TROY)
    cx, cy, r = 300, 470, 190
    ang = np.arctan2(ty - cy, tx - cx)
    d.line([(cx + r * np.cos(ang), cy + r * np.sin(ang)), (tx - 16 * np.cos(ang), ty - 16 * np.sin(ang))],
           fill=(0, 0, 0), width=9)
    d.line([(cx + r * np.cos(ang), cy + r * np.sin(ang)), (tx - 16 * np.cos(ang), ty - 16 * np.sin(ang))],
           fill=(255, 255, 255), width=5)
    d.ellipse((tx - 16, ty - 16, tx + 16, ty + 16), outline=(0, 0, 0), width=9)
    d.ellipse((tx - 16, ty - 16, tx + 16, ty + 16), outline=(255, 255, 255), width=5)
    # the zoom circle: the hill from above (drawn plan, north up): mound, terraces, the north-south trench in red
    zoom = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    z = ImageDraw.Draw(zoom)
    z.rectangle((0, 0, 2 * r, 2 * r), fill=(150, 156, 104, 255))                     # fields around the hill
    for k in range(0, 2 * r, 34):
        z.line([(0, k), (2 * r, k + 10)], fill=(138, 146, 96, 255), width=2)
    rings = [(0.88, (186, 168, 128)), (0.70, (200, 182, 140)), (0.52, (212, 196, 154)), (0.34, (222, 208, 166))]
    for f, col in rings:                                                             # the mound, about 200 x 150 m
        z.ellipse((r - r * f, r - r * f * 0.75, r + r * f, r + r * f * 0.75), fill=col + (255,),
                  outline=(150, 132, 96, 255), width=3)
    tw = 46                                                                          # trench, not to a measured width
    z.rectangle((r - tw / 2, r - r * 0.88 * 0.75 - 10, r + tw / 2, r + r * 0.88 * 0.75 + 10), fill=(64, 52, 44, 255))
    z.rectangle((r - tw / 2, r - r * 0.88 * 0.75 - 10, r + tw / 2, r + r * 0.88 * 0.75 + 10), outline=RED + (255,),
                width=9)
    mask = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    im.paste(zoom, (cx - r, cy - r), mask)
    d = ImageDraw.Draw(im)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(0, 0, 0), width=11)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255), width=6)
    chip(d, (cx, cy + r - 2), "TROY", RED, anchor="mm", size=34)
    chip(d, (300, 222), "TODAY'S COAST", DARK, size=28, anchor="mm")
    lx, ly = 452, 262                                                             # pointer to the Aegean shore (checked on the render)
    d.line([(390, 236), (lx, ly)], fill=(255, 255, 255), width=4)
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for y in range(0, 200):
        sd.line([(0, y), (W, y)], fill=(30, 36, 44, int(150 * (1 - y / 200))))
    im = Image.alpha_composite(im, shade)
    d = ImageDraw.Draw(im)
    words(d, (W // 2, 96), 120)
    return finish(im.convert("RGB"), "B")


# ---------------------------------------------------------------- C: the hill, then cut
def option_c():
    im = Image.new("RGB", (W, H), SLATE)
    sky(im, H)
    d = ImageDraw.Draw(im)
    PXM, VEX = 3.3, 2.5                         # px per metre across; heights exaggerated 2.5 times
    plain_y = 600
    panels = [(0, 640, "1868", False), (640, 1280, "1873", True)]
    for x0, x1, label, cut in panels:
        cxm = (x0 + x1) / 2
        half = 85 * PXM                         # about 170 m across the hill (ledger: about 200 x 150 m)
        prof = []
        for x in np.arange(x0, x1 + 1, 3):
            u = (x - cxm) / half
            hgt = 31.0 * max(0.0, 1 - abs(u) ** 2.6) if abs(u) < 1 else 0.0
            prof.append((x, plain_y - hgt * PXM * VEX))
        ground = prof + [(x1, H), (x0, H)]
        d.polygon(ground, fill=(186, 164, 124))
        for k, f in enumerate((0.25, 0.5, 0.75)):                          # bedding in the hill
            d.line([(x, plain_y - (plain_y - y) * (1 - f)) for x, y in prof], fill=(160, 138, 102), width=3)
        d.rectangle((x0, plain_y, x1, H), fill=(120, 132, 84))             # the plain
        d.line(prof, fill=(110, 136, 76), width=7)
        if cut:
            top_w, depth, floor_w = 30 * PXM, 17 * PXM * VEX, 13 * PXM
            ytop = min(y for _, y in prof)
            cl, cr = cxm - top_w / 2, cxm + top_w / 2
            ytl = np.interp(cl, [p[0] for p in prof], [p[1] for p in prof])
            ytr = np.interp(cr, [p[0] for p in prof], [p[1] for p in prof])
            yf = ytop + depth
            poly = [(cl, ytl), (cxm - floor_w / 2, yf), (cxm + floor_w / 2, yf), (cr, ytr)]
            sky_strip = [(cl, ytl), (cl, 0), (cr, 0), (cr, ytr)]
            # sky shows through the cut
            band = Image.new("L", (W, H), 0)
            ImageDraw.Draw(band).polygon(poly, fill=255)
            sk = Image.new("RGB", (W, H)); sky(sk, H)
            dark = Image.new("RGB", (W, H), (44, 46, 52))
            fill = Image.composite(dark, sk, Image.new("L", (W, H), 90))
            im.paste(fill, (0, 0), band)
            d = ImageDraw.Draw(im)
            # spoil heaps beside the hill
            for sx in (cxm - half + 10, cxm + half - 10):
                d.polygon([(sx - 70, plain_y), (sx, plain_y - 46), (sx + 70, plain_y)], fill=(170, 148, 110))
            d.line(poly, fill=(0, 0, 0), width=15, joint="curve")
            d.line(poly, fill=RED, width=9, joint="curve")
            for k in range(3):
                workman(d, cxm - floor_w / 2 + 12 + k * (floor_w - 24) / 2, yf - 2, 1.7 * PXM * VEX, col=(240, 232, 214))
        chip(d, (cxm, 238), label, RED if cut else DARK, size=36, anchor="mm")
    d.line([(640, 200), (640, H)], fill=(235, 232, 222), width=4)
    words(d, (W // 2, 100), 128)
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
