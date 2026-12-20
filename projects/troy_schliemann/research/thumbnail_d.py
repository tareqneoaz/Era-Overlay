"""Thumbnail option D for "The Businessman Who Dug Through the Ruins of Troy": the owner's own design brief
(20 Dec 2026): DUG TOO DEEP in Bangers across the top, the mound of Hisarlik sliced open as a 3D section, the red
wedge of Schliemann's trench down to the rock, HOMER'S TROY / DESTROYED on the Troy VI walls it cut, TROY II / WRONG
CITY! at the bottom, tiny workers with ladders, wheelbarrows and shovels, a 17m DEEP measure, Schliemann's portrait in
an oval brass frame top left, the plain of Troy running to the Aegean in late-afternoon light behind.

Drawn by code, not generated (house rule: no AI images): every label is the owner's text exactly as given.
  - the plain behind: Copernicus Sentinel-2 L2A true colour, 21 Aug 2025 (gis/tci.npy, gis/sea.npy, the film's own
    photo), seen in perspective looking west from Hisarlik to the Aegean, warm-graded; the sky and clouds are drawn;
  - the section: the film's layer order (T15-T16); thicknesses illustrative, adding up to the trench's about 17 m
    (T07); the trench about 30 m broad at the top (T08c), dug to the rock (T06); stones, walls and burnt debris drawn;
  - the portrait: Heinrich Schliemann, Ed. Schultze, Heidelberg (public domain; research/photos/schliemann_pd.jpg);
  - font: Bangers (SIL OFL 1.1, assets/fonts/bangers-400-normal.ttf).
Run: python projects/troy_schliemann/research/thumbnail_d.py   -> thumb_D.png (1280x720), previews/thumb_D_168.png
"""
import math
import os

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(PROJ))
GIS = os.path.join(PROJ, "gis")
W, H = 1280, 720
BANGERS = os.path.join(ROOT, "assets", "fonts", "bangers-400-normal.ttf")
RED, DRED, YEL = (206, 40, 36), (120, 18, 20), (255, 206, 38)
INK = (14, 12, 12)
GW, GS, GE, GN = 26.05, 39.85, 26.40, 40.08
TROY = (26.23852, 39.95744)

LAYERS = [("IX", 2.5, (206, 186, 148)), ("VIII", 1.5, (190, 166, 128)), ("VII", 2.0, (172, 146, 108)),
          ("VI", 3.0, (198, 158, 102)), ("V", 1.5, (150, 122, 92)), ("IV", 1.5, (138, 110, 84)),
          ("III", 1.5, (126, 100, 78)), ("II", 2.0, (148, 82, 58)), ("I", 1.5, (108, 84, 66))]
ROCK = (78, 76, 78)
RNG = np.random.default_rng(1872)


def bangers(size):
    return ImageFont.truetype(BANGERS, size)


# ------------------------------------------------------------------ sky and the plain
def sky(im, y1):
    top, mid, bot = np.array((70, 96, 136)), np.array((214, 160, 112)), np.array((250, 206, 150))
    a = np.zeros((y1, W, 3))
    for y in range(y1):
        f = y / y1
        c = top + (mid - top) * min(1, f / 0.7) if f < 0.7 else mid + (bot - mid) * ((f - 0.7) / 0.3)
        a[y] = c
    gx = np.linspace(-1, 1, W)                       # the sun low on the left: warmer there
    a[:, :, 0] += 18 * np.exp(-((gx + 0.6) ** 2) / 0.3)
    a[:, :, 1] += 8 * np.exp(-((gx + 0.6) ** 2) / 0.3)
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (0, 0))
    cl = Image.new("L", (W, y1), 0)                  # soft clouds, lit from below
    d = ImageDraw.Draw(cl)
    for _ in range(26):
        cx, cy = RNG.uniform(-100, W + 100), RNG.uniform(y1 * 0.18, y1 * 0.78)
        rw, rh = RNG.uniform(90, 260), RNG.uniform(14, 34)
        d.ellipse((cx - rw, cy - rh, cx + rw, cy + rh), fill=int(RNG.uniform(70, 150)))
    cl = cl.filter(ImageFilter.GaussianBlur(18))
    tint = Image.new("RGB", (W, y1), (255, 226, 196))
    base = im.crop((0, 0, W, y1))
    im.paste(Image.composite(tint, base, cl.point(lambda v: int(v * 0.55))), (0, 0))


def plain(im, horizon, y_near):
    """Today's plain from Hisarlik looking west to the Aegean (Sentinel-2), projected as a ground plane:
    each screen row is a distance west of the hill, each column a bearing either side of due west."""
    tci = np.load(os.path.join(GIS, "tci.npy"), mmap_mode="r")
    sea = np.load(os.path.join(GIS, "sea.npy"), mmap_mode="r")
    res = 0.0001
    out_h = y_near - horizon
    yy, xx = np.mgrid[0:out_h, 0:W].astype(np.float32)
    f = np.maximum((yy + 0.6) / out_h, 1e-3)
    dist = 0.006 / f                                                        # degrees west of the hill
    lon = TROY[0] - dist
    lat = TROY[1] + (xx - W / 2) / W * dist * 1.5
    r = ((GN - lat) / res).astype(np.int64)
    c = ((lon - GW) / res).astype(np.int64)
    ok = (r >= 0) & (r < tci.shape[1]) & (c >= 0) & (c < tci.shape[2])
    rr, cc = np.clip(r, 0, tci.shape[1] - 1), np.clip(c, 0, tci.shape[2] - 1)
    full = np.asarray(tci)
    a = np.moveaxis(full[:, rr, cc], 0, -1).astype(np.float32) * 1.15
    s = np.asarray(sea)[rr, cc] | ~ok
    a[s] = np.array((52, 104, 136))
    a = a * np.array((1.12, 1.0, 0.82)) + np.array((18, 8, -6))                # late-afternoon warmth
    haze = (1 - f) ** 3                                                        # haze toward the horizon
    a = a * (1 - 0.6 * haze[..., None]) + np.array((236, 196, 150)) * 0.6 * haze[..., None]
    band = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    im.paste(band, (0, horizon))


# ------------------------------------------------------------------ the mound in section
def surf(x):
    return 330 + 0.00019 * (x - 640) ** 2


def stones(d, x0, x1, ytop, ybot, col, n, size=(7, 16), dark=0.72):
    for _ in range(n):
        x = RNG.uniform(x0, x1)
        y = RNG.uniform(ytop(x) + 3, ybot(x) - 3)
        w, h = RNG.uniform(*size), RNG.uniform(size[0] * 0.6, size[1] * 0.6)
        f = RNG.uniform(dark, 1.12)
        d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 2,
                            fill=tuple(int(min(255, c * f)) for c in col), outline=tuple(int(c * 0.55) for c in col))


def wall(d, x0, x1, ybot, rows, col, bw=22, bh=11):
    """Courses of dressed stone, bottom at ybot, from x0 to x1 (ragged top: crumbled)."""
    for r in range(rows):
        y = ybot - (r + 1) * bh
        off = (r % 2) * bw / 2
        x = x0 - off
        while x < x1:
            if r < rows - 1 or RNG.random() > 0.35:
                f = RNG.uniform(0.85, 1.1)
                d.rectangle((max(x0, x), y, min(x1, x + bw - 2), y + bh - 2),
                            fill=tuple(int(min(255, c * f)) for c in col), outline=tuple(int(c * 0.5) for c in col))
            x += bw


def section(im):
    PXM = 20.5
    d = ImageDraw.Draw(im)
    x0, x1 = -30, W + 30
    xs = np.arange(x0, x1 + 1, 3)
    depth = sum(t for _, t, _ in LAYERS)
    # the cap: the grassy top seen from a little above, going back
    back = lambda x: surf(x) - 40 + 0.00004 * (x - 640) ** 2
    cap = [(x, surf(x)) for x in xs] + [(x, back(x)) for x in xs[::-1]]
    d.polygon(cap, fill=(104, 124, 62))
    for _ in range(1400):                                            # grass, brush and soil on the cap
        x = RNG.uniform(x0, x1)
        y = RNG.uniform(back(x), surf(x))
        c = [(82, 104, 48), (126, 142, 72), (150, 132, 88), (66, 84, 40)][RNG.integers(4)]
        r = RNG.uniform(1.2, 3.6)
        d.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=c)
    for (cx, cw) in ((250, 46), (1010, 60)):                         # small modern trenches on the top
        y = (surf(cx) + back(cx)) / 2
        d.polygon([(cx - cw / 2, y - 6), (cx + cw / 2, y - 8), (cx + cw / 2 - 6, y + 4), (cx - cw / 2 + 6, y + 6)],
                  fill=(92, 70, 48), outline=(60, 44, 30))
    # the face: the layers, each following the surface
    z0, bands = 0.0, {}
    for name, t, col in LAYERS:
        top = [(x, surf(x) + z0 * PXM) for x in xs]
        bot = [(x, surf(x) + (z0 + t) * PXM) for x in xs]
        d.polygon(top + bot[::-1], fill=col)
        bands[name] = (z0, z0 + t, col)
        z0 += t
    yb = lambda name, f: (lambda x: surf(x) + (bands[name][0] + (bands[name][1] - bands[name][0]) * f) * PXM)
    for name, (a, b, col) in bands.items():
        stones(d, x0, x1, yb(name, 0.0), yb(name, 1.0), col, int((b - a) * 110))
    for name, (a, b, col) in bands.items():                          # band lines on top of the stones
        d.line([(x, surf(x) + b * PXM) for x in xs], fill=tuple(int(c * 0.6) for c in col), width=2)
    for name in ("II", "VII"):                                       # burnt debris: char and ash
        a, b, col = bands[name]
        lo = yb(name, 0.0) if name == "II" else yb(name, 0.0)
        hi = yb(name, 1.0) if name == "II" else yb(name, 0.45)
        for _ in range(260):
            x = RNG.uniform(x0, x1)
            y = RNG.uniform(lo(x), hi(x))
            r = RNG.uniform(1.5, 5)
            d.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=[(24, 18, 16), (52, 34, 26), (180, 70, 30)][RNG.integers(3)])
    rock_top = [(x, surf(x) + depth * PXM) for x in xs]
    d.polygon(rock_top + [(x1, H), (x0, H)], fill=ROCK)
    for k in range(x0 - 200, x1, 40):
        d.line([(max(x0, k), H), (min(x1, k + 80), surf(k) + depth * PXM + 8)], fill=(62, 60, 62), width=3)
    # Troy VI's walls in the band, both sides of the cut
    cx = 560
    top_w, floor_w = 30 * PXM, 12 * PXM
    xl, xr = cx - top_w / 2, cx + top_w / 2
    fl, fr = cx - floor_w / 2, cx + floor_w / 2
    yfloor = surf(cx) + depth * PXM
    yvi = lambda x: surf(x) + bands["VI"][1] * PXM - 2
    wall(d, xl - 190, xl + 40, yvi(xl - 60), 5, (214, 196, 160))
    wall(d, xr - 40, xr + 200, yvi(xr + 60), 5, (214, 196, 160))
    # the face shades darker toward the bottom; warm light from the left
    sh = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(sh)
    for y in range(int(surf(640)), H):
        sd.line([(0, y), (W, y)], fill=int(120 * ((y - surf(640)) / (H - surf(640))) ** 1.4))
    im.paste(Image.new("RGB", (W, H), (10, 8, 10)), (0, 0), sh)
    # the cut: void, far wall in shadow, then the red edge
    cut = [(xl, surf(xl)), (fl, yfloor), (fr, yfloor), (xr, surf(xr))]
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(cut + [(xr - 18, back(xr) + 2), (xl + 18, back(xl) + 2)], fill=255)
    far = Image.new("RGB", (W, H), (0, 0, 0))
    fd = ImageDraw.Draw(far)
    ftop = back(cx) + 2
    z0 = 0.0
    for name, t, col in LAYERS:
        ya, yb_ = ftop + z0 * PXM * 0.93, ftop + (z0 + t) * PXM * 0.93
        dim = tuple(int(c * 0.62) for c in col)
        fd.rectangle((0, ya, W, yb_), fill=dim)
        stones(fd, xl - 20, xr + 20, lambda x, ya=ya: ya, lambda x, yb_=yb_: yb_, dim, int(t * 40))
        fd.line([(0, yb_), (W, yb_)], fill=tuple(int(c * 0.4) for c in col), width=2)
        z0 += t
    fd.rectangle((0, ftop + depth * PXM * 0.93, W, H), fill=(54, 52, 54))
    fd.polygon([(fl - 10, yfloor - 26), (fr + 10, yfloor - 26), (fr, yfloor), (fl, yfloor)], fill=(96, 80, 64))
    fsh = Image.new("L", (W, H), 0)
    fsd = ImageDraw.Draw(fsh)
    for y in range(int(ftop), H):                                        # deeper = darker; side walls cast shade
        fsd.line([(0, y), (W, y)], fill=int(150 * min(1.0, max(0.0, (y - ftop) / (yfloor - ftop + 1))) ** 1.6))
    far.paste(Image.new("RGB", (W, H), (6, 4, 6)), (0, 0), fsh)
    im.paste(far, (0, 0), mask)
    d = ImageDraw.Draw(im)
    # shade cast by the left wall onto the far face (sun low on the left)
    shd = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shd).polygon([(xl, surf(xl)), (fl, yfloor), (fl + 70, yfloor), (xl + 150, surf(xl))], fill=90)
    im.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), ImageChops.multiply(shd.filter(ImageFilter.GaussianBlur(20)), mask))
    # workers on the floor: ladders, a wheelbarrow, shovels and picks
    fig = 1.75 * PXM
    wallx = lambda y: fl + (xl - fl) * (yfloor - y) / (yfloor - surf(xl))
    for (bx, hm) in ((fl + 40, 6.5), (fr - 36, 5.0)):
        side = -1 if bx < cx else 1
        yt = yfloor - hm * PXM
        tx = (wallx(yt) + 30) if side < 0 else (2 * cx - wallx(yt) - 30)
        for o in (-8, 8):
            d.line([(bx + o, yfloor), (tx + o * 0.6 - side * 4, yt)], fill=(206, 160, 98), width=4)
        for k in range(1, 13):
            f = k / 13
            d.line([(bx - 8 + (tx - bx) * f, yfloor - hm * PXM * f), (bx + 8 + (tx - bx) * f, yfloor - hm * PXM * f)],
                   fill=(206, 160, 98), width=3)
    for k, xw in enumerate((fl + 78, fl + 118, fl + 196, fl + 232, fr - 100)):
        figure(d, xw, yfloor - 1, fig, tool=["pick", "shovel", "pick", "shovel", "pick"][k])
    lt = wallx(yfloor - 6.5 * PXM) + 30
    figure(d, fl + 40 + (lt - fl - 40) * (3.0 / 6.5) + 4, yfloor - 3.0 * PXM + 4, fig, tool="none")
    barrow(d, fl + 160, yfloor - 1, fig)
    d.line(cut, fill=(0, 0, 0), width=17, joint="curve")
    d.line(cut, fill=RED, width=10, joint="curve")
    return dict(PXM=PXM, cx=cx, xl=xl, xr=xr, fl=fl, fr=fr, yfloor=yfloor, bands=bands,
                yvi=yvi, yii=yb("II", 0.5), wallx=wallx, surf_xl=surf(xl))


def figure(d, x, y, h, tool="pick", col=(244, 236, 214)):
    hd = h * 0.2
    d.ellipse((x - hd / 2, y - h, x + hd / 2, y - h + hd), fill=col)
    d.line([(x, y - h + hd), (x, y - h * 0.44)], fill=col, width=5)
    d.line([(x, y - h * 0.44), (x - h * 0.17, y)], fill=col, width=4)
    d.line([(x, y - h * 0.44), (x + h * 0.17, y)], fill=col, width=4)
    if tool == "none":
        d.line([(x, y - h * 0.72), (x + h * 0.2, y - h * 0.95)], fill=col, width=3)
    elif tool == "pick":
        d.line([(x, y - h * 0.74), (x + h * 0.32, y - h * 0.98)], fill=col, width=3)
        d.line([(x + h * 0.18, y - h * 1.08), (x + h * 0.46, y - h * 0.86)], fill=col, width=3)
    else:
        d.line([(x, y - h * 0.7), (x - h * 0.34, y - h * 0.18)], fill=col, width=3)
        d.polygon([(x - h * 0.34, y - h * 0.18), (x - h * 0.46, y - h * 0.06), (x - h * 0.28, y - h * 0.02)], fill=col)


def barrow(d, x, y, h, col=(244, 236, 214)):
    d.polygon([(x - h * 0.5, y - h * 0.5), (x + h * 0.3, y - h * 0.5), (x + h * 0.15, y - h * 0.2), (x - h * 0.4, y - h * 0.2)],
              fill=(150, 110, 70), outline=col)
    d.ellipse((x + h * 0.08, y - h * 0.2, x + h * 0.3, y + 0.02 * h), outline=col, width=3)
    d.line([(x - h * 0.5, y - h * 0.5), (x - h * 0.85, y - h * 0.62)], fill=col, width=3)
    d.line([(x - h * 0.42, y - h * 0.2), (x - h * 0.42, y)], fill=col, width=3)


# ------------------------------------------------------------------ type and badges
def title(im, text, cx, cy, size):
    f = bangers(size)
    l, t, r, b = ImageDraw.Draw(im).textbbox((cx, cy), text, font=f, anchor="mm")
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).text((cx, cy), text, font=f, anchor="mm", fill=255, stroke_width=22, stroke_fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(16))
    im.paste(Image.new("RGB", (W, H), (255, 150, 20)), (0, 0), glow.point(lambda v: int(v * 0.95)))
    shadow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shadow).text((cx + 7, cy + 9), text, font=f, anchor="mm", fill=255, stroke_width=12, stroke_fill=255)
    im.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), shadow.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.8)))
    ImageDraw.Draw(im).text((cx, cy), text, font=f, anchor="mm", fill=INK, stroke_width=12, stroke_fill=INK)
    fill = Image.new("L", (W, H), 0)                                  # textured off-white letters
    ImageDraw.Draw(fill).text((cx, cy), text, font=f, anchor="mm", fill=255)
    tex = np.full((H, W, 3), (246, 238, 220), np.float32)
    tex -= RNG.uniform(0, 26, (H, W, 1))
    tex[:, :, 2] -= np.linspace(0, 30, H)[:, None]                      # warmer toward the bottom of the letters
    im.paste(Image.fromarray(np.clip(tex, 0, 255).astype(np.uint8)), (0, 0), fill)
    return (l, t, r, b)


def badge(d, xy, text, bg, fg, size, anchor="mm", tilt_shadow=True):
    f = bangers(size)
    l, t, r, b = d.textbbox(xy, text, font=f, anchor=anchor)
    pad = (int(size * 0.32), int(size * 0.14))
    box = (l - pad[0], t - pad[1], r + pad[0], b + pad[1])
    d.rounded_rectangle((box[0] + 5, box[1] + 6, box[2] + 5, box[3] + 6), 10, fill=(0, 0, 0))
    d.rounded_rectangle(box, 10, fill=bg, outline=INK, width=5)
    d.text(xy, text, font=f, fill=fg, anchor=anchor, stroke_width=2 if fg != INK else 0, stroke_fill=INK)
    return box


def arrow(d, p0, p1, col=(255, 255, 255), w=7):
    d.line([p0, p1], fill=INK, width=w + 6)
    d.line([p0, p1], fill=col, width=w)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    hd = 26
    pts = [p1, (p1[0] - hd * math.cos(ang - 0.45), p1[1] - hd * math.sin(ang - 0.45)),
           (p1[0] - hd * math.cos(ang + 0.45), p1[1] - hd * math.sin(ang + 0.45))]
    d.polygon(pts, fill=col, outline=INK)


def portrait(im, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    p = Image.open(os.path.join(HERE, "photos", "schliemann_pd.jpg")).convert("L")
    p = ImageOps.fit(p, (w - 24, h - 24), centering=(0.5, 0.28))
    p = ImageOps.autocontrast(p, cutoff=1)
    sep = ImageOps.colorize(p, (34, 22, 12), (240, 222, 186))
    m = Image.new("L", sep.size, 0)
    ImageDraw.Draw(m).ellipse((0, 0, sep.size[0] - 1, sep.size[1] - 1), fill=255)
    d = ImageDraw.Draw(im)
    d.ellipse((x0 + 6, y0 + 8, x1 + 6, y1 + 8), fill=(0, 0, 0))                          # shadow
    d.ellipse((x0, y0, x1, y1), fill=(150, 112, 52), outline=INK, width=4)                 # brass ring
    ring = Image.new("L", (W, H), 0)
    ImageDraw.Draw(ring).ellipse((x0, y0, x1, y1), fill=255)
    tex = np.clip(np.asarray(Image.new("RGB", (W, H), (176, 134, 64))).astype(np.float32)
                  + RNG.normal(0, 22, (H, W, 1)), 0, 255).astype(np.uint8)              # distressed brass
    ringtex = Image.fromarray(tex)
    inner = Image.new("L", (W, H), 0)
    ImageDraw.Draw(inner).ellipse((x0 + 12, y0 + 12, x1 - 12, y1 - 12), fill=255)
    im.paste(ringtex, (0, 0), ImageChops.subtract(ring, inner))
    d = ImageDraw.Draw(im)
    d.ellipse((x0 + 4, y0 + 4, x1 - 4, y1 - 4), outline=(230, 196, 120), width=2)
    im.paste(sep, (x0 + 12, y0 + 12), m)
    d.ellipse((x0 + 12, y0 + 12, x1 - 12, y1 - 12), outline=INK, width=3)


def main():
    im = Image.new("RGB", (W, H))
    horizon = 262
    sky(im, horizon + 2)
    plain(im, horizon, 470)
    g = section(im)
    d = ImageDraw.Draw(im)
    # 17 m measure inside the cut, on the left wall's side
    mx = g["xr"] - 120
    ytop, ybot = surf(g["xr"]) + 6, g["yfloor"] - 4
    for p0, p1 in (((mx, ytop + 30), (mx, ytop)), ((mx, ybot - 30), (mx, ybot))):
        arrow(d, p0, p1, col=(255, 255, 255), w=5)
    d.line([(mx, ytop + 26), (mx, ybot - 26)], fill=INK, width=11)
    d.line([(mx, ytop + 26), (mx, ybot - 26)], fill=(255, 255, 255), width=5)
    for y in (ytop, ybot):
        d.line([(mx - 16, y), (mx + 16, y)], fill=(255, 255, 255), width=4)
    lab = bangers(40)
    d.text((mx - 22, (ytop + ybot) / 2 - 30), "17m DEEP", font=lab, fill=(255, 255, 255), anchor="rm",
           stroke_width=5, stroke_fill=INK)
    # HOMER'S TROY on the cut Troy VI walls (right side), DESTROYED beside it
    tip = (g["xr"] + 30, g["yvi"](g["xr"] + 30) - 24)
    b1 = badge(d, (g["xr"] + 250, 455), "HOMER'S TROY", RED, (255, 255, 255), 52)
    arrow(d, (b1[0] + 20, (b1[1] + b1[3]) / 2 + 6), tip)
    badge(d, (g["xr"] + 250, 520), "DESTROYED", YEL, INK, 38)
    # TROY II / WRONG CITY! at the bottom of the cut (left side, clear of the bottom-right corner)
    b2 = badge(d, (215, 560), "TROY II", DRED, YEL, 50)
    b3 = badge(d, (215, 624), "WRONG CITY!", YEL, INK, 44)
    yt2 = g["surf_xl"] + (g["bands"]["II"][0] + 1.0) * g["PXM"]
    yt2 = g["yfloor"] - (g["yfloor"] - yt2) * 1.0
    arrow(d, (b2[2] - 4, (b2[1] + b2[3]) / 2 + 4), (g["wallx"](g["yii"](g["fl"])) - 26, g["yii"](g["fl"])))
    # the title across the top, the portrait top left
    portrait(im, (26, 16, 226, 252))
    d = ImageDraw.Draw(im)
    badge(d, (126, 262), "SCHLIEMANN", (176, 134, 64), INK, 34)
    title(im, "DUG TOO DEEP", 752, 118, 190)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(226, 222, 210), width=2)
    out = os.path.join(PROJ, "thumb_D.png")
    im.save(out)
    small = im.resize((168, 94), Image.LANCZOS)
    sheet = Image.new("RGB", (168 * 2 + 30, 94 + 20), (40, 40, 44))
    sheet.paste(small, (10, 10))
    sheet.paste(ImageOps.grayscale(small).convert("RGB"), (188, 10))
    os.makedirs(os.path.join(PROJ, "previews"), exist_ok=True)
    sheet.save(os.path.join(PROJ, "previews", "thumb_D_168.png"))
    print("[Thumb D]", out)


if __name__ == "__main__":
    main()
