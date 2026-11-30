#!/usr/bin/env python3
"""
Era Overlay (@EraOverlay) channel identity: logo (800x800, plus a 98 px check) and banner (2560x1440).

Logo: a clock face made of a map. Parchment terrain with contour lines and a river inside, hour ticks on a
navy rim, and the films' tapered red movement arrow as the clock hand: "history on its real clock".
Banner: see engine/brand_banner.py (artwork only; YouTube shows the logo and name under it).

Run:  .venv\\Scripts\\python.exe engine/brand_gen.py
"""
import json
import math
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
matplotlib.rcParams["hatch.linewidth"] = 1.2
from matplotlib.patches import Circle, PathPatch, Polygon
from matplotlib.path import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.renderer import SOLDIER, FIG_W, FIG_H, soldier_path  # noqa: E402

BRAND = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand")
PAL = json.load(open(os.path.join(BRAND, "channel.json"), encoding="utf-8"))["theme_palette"]
NAVY = "#1B2438"
INK = PAL["text_ink"]
CREAM = PAL["hud_card_bg"]
RED = PAL["loss_battle_red"]
GOLD = PAL["hud_accent_gold"]
FONT_DIR = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")


def _font(names, size):
    for n in names:
        p = os.path.join(FONT_DIR, n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


# ------------------------------------------------------------------ invented terrain
def _field(nx, ny, seed, blobs=26, scale=1.0):
    """Smooth random elevation on a 0..1 x 0..(ny/nx) grid: a sum of soft hills and ridges."""
    rng = np.random.default_rng(seed)
    x = np.linspace(0, 1, nx)
    y = np.linspace(0, ny / nx, ny)
    X, Y = np.meshgrid(x, y)
    Z = np.zeros_like(X)
    for _ in range(blobs):
        cx, cy = rng.uniform(-0.1, 1.1), rng.uniform(-0.1, ny / nx + 0.1)
        sx, sy = rng.uniform(0.05, 0.22) * scale, rng.uniform(0.04, 0.16) * scale
        a = rng.uniform(0, math.pi)
        dx, dy = (X - cx) * math.cos(a) + (Y - cy) * math.sin(a), -(X - cx) * math.sin(a) + (Y - cy) * math.cos(a)
        Z += rng.uniform(0.4, 1.0) * np.exp(-(dx ** 2 / (2 * sx ** 2) + dy ** 2 / (2 * sy ** 2)))
    return X, Y, Z


def _river(ax, pts, width, clip=None):
    """A cased river along a smooth curve through pts (data coords)."""
    p = np.array(pts, float)
    t = np.linspace(0, 1, len(p))
    tt = np.linspace(0, 1, 400)
    xs, ys = np.interp(tt, t, p[:, 0]), np.interp(tt, t, p[:, 1])
    k = np.ones(25) / 25
    xs = np.convolve(np.pad(xs, 12, mode="edge"), k, mode="valid")
    ys = np.convolve(np.pad(ys, 12, mode="edge"), k, mode="valid")
    for col, w in ((PAL["river_casing"], width * 1.45), (PAL["river_stroke"], width)):
        ln, = ax.plot(xs, ys, color=col, linewidth=w, solid_capstyle="round", zorder=3)
        if clip is not None:
            ln.set_clip_path(clip)


def _map(ax, nx, ny, seed, clip=None, contour_lw=1.0, river_w=6.0, rivers=None, woods=True, lakes=True, scale=1.0):
    X, Y, Z = _field(nx, ny, seed, scale=scale)
    arts = []
    if woods:
        matplotlib.rcParams["hatch.color"] = PAL["woods_dots"]
        _, _, Wd = _field(nx, ny, seed + 7, blobs=40, scale=0.6 * scale)
        arts.append(ax.contourf(X, Y, Wd, levels=[np.percentile(Wd, 72), Wd.max() + 1], colors=[PAL["woods_fill"]], zorder=1))
        arts.append(ax.contourf(X, Y, Wd, levels=[np.percentile(Wd, 72), Wd.max() + 1], colors="none",
                                hatches=["...."], zorder=1.1))
    arts.append(ax.contour(X, Y, Z, levels=14, colors=PAL["contour_stroke"], linewidths=contour_lw, alpha=0.75, zorder=2))
    if lakes:
        arts.append(ax.contourf(X, Y, -Z, levels=[np.percentile(-Z, 97.5), 0], colors=[PAL["water_fill"]], zorder=2.5))
    if clip is not None:
        for a in arts:
            a.set_clip_path(clip)
    for pts in rivers or []:
        _river(ax, pts, river_w, clip)


def _tapered_arrow(ax, pts, w0, w1, head_w, head_l, color, halo=None, zorder=6, clip=None):
    """The films' movement arrow: a curve that widens from w0 to w1, ending in a solid head."""
    p = np.array(pts, float)
    tt = np.linspace(0, 1, 200)
    # Quadratic Bezier through the three control points
    P = ((1 - tt) ** 2)[:, None] * p[0] + (2 * (1 - tt) * tt)[:, None] * p[1] + (tt ** 2)[:, None] * p[2]
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    nrm = np.stack([-d[:, 1], d[:, 0]], axis=1)
    L = np.cumsum(np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=1)])
    cut = np.searchsorted(L, L[-1] - head_l)
    w = (w0 + (w1 - w0) * tt[:cut])[:, None] / 2
    body = np.vstack([P[:cut] + nrm[:cut] * w, (P[:cut] - nrm[:cut] * w)[::-1]])
    tip, base, n = P[-1], P[cut], nrm[cut]
    head = np.array([base + n * head_w / 2, tip, base - n * head_w / 2])
    for poly in (body, head):
        if halo:
            hp = Polygon(poly, closed=True, facecolor="none", edgecolor=halo, linewidth=halo_w(ax), joinstyle="round", zorder=zorder - 0.1)
            ax.add_patch(hp)
            if clip is not None:
                hp.set_clip_path(clip)
        pp = Polygon(poly, closed=True, facecolor=color, edgecolor=color, linewidth=1, joinstyle="round", zorder=zorder)
        ax.add_patch(pp)
        if clip is not None:
            pp.set_clip_path(clip)


def halo_w(ax):
    return 9 if ax.figure.get_figwidth() < 20 else 10


# ------------------------------------------------------------------ logo
def generate_logo(out_png=os.path.join(BRAND, "logo_800x800.png"), px=800):
    S = 2  # draw at twice the size, then scale down for smooth edges
    fig = plt.figure(figsize=(px * S / 100, px * S / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-1, 1)
    ax.set_ylim(-1, 1)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor(NAVY)

    R_MAP, R_RIM = 0.80, 0.985
    ax.add_patch(Circle((0, 0), R_RIM, facecolor=NAVY, edgecolor="none", zorder=0))
    disc = Circle((0, 0), R_MAP, facecolor=PAL["parchment_land"], edgecolor="none", zorder=0.5)
    ax.add_patch(disc)
    clip = Circle((0, 0), R_MAP, transform=ax.transData)
    # Terrain inside the face: data coords -1..1 mapped from the field grid
    X, Y, Z = _field(220, 220, seed=11, blobs=12, scale=1.6)
    X, Y = X * 2 - 1, Y * 2 - 1
    cs = ax.contour(X, Y, Z, levels=9, colors=PAL["contour_stroke"], linewidths=4.0, alpha=0.9, zorder=2)
    cs.set_clip_path(clip)
    _river(ax, [(-1.0, -0.15), (-0.55, -0.32), (-0.1, -0.55), (0.35, -0.5), (0.7, -0.8), (1.0, -0.95)], 30, clip)

    # Rim: 60 minute ticks and 12 hour ticks, the four quarters longest
    for k in range(60):
        a = math.radians(90 - k * 6)
        if k % 15 == 0:
            r0, lw, col = 0.835, 16, CREAM
        elif k % 5 == 0:
            r0, lw, col = 0.865, 10, CREAM
        else:
            r0, lw, col = 0.915, 4, "#8D93A6"
        ax.plot([r0 * math.cos(a), 0.955 * math.cos(a)], [r0 * math.sin(a), 0.955 * math.sin(a)],
                color=col, linewidth=lw, solid_capstyle="butt", zorder=4)
    ax.add_patch(Circle((0, 0), R_MAP, facecolor="none", edgecolor=GOLD, linewidth=10, zorder=4.5))

    # Hands: a short ink hour hand, and the red movement arrow as the long hand (sweeping toward 2 o'clock)
    a = math.radians(90 + 62)
    ax.plot([0, 0.36 * math.cos(a)], [0, 0.36 * math.sin(a)], color=INK, linewidth=34, solid_capstyle="round", zorder=5)
    _tapered_arrow(ax, [(-0.32, -0.34), (0.00, 0.30), (0.54, 0.42)], 0.08, 0.20, 0.42, 0.30, RED, halo=CREAM, zorder=6)
    ax.add_patch(Circle((0, 0), 0.075, facecolor=INK, edgecolor=CREAM, linewidth=10, zorder=7))

    tmp = out_png + ".tmp.png"
    fig.savefig(tmp, dpi=100, facecolor=NAVY)
    plt.close(fig)
    img = Image.open(tmp).convert("RGB").resize((px, px), Image.LANCZOS)
    os.remove(tmp)
    img.save(out_png)
    # How it looks in YouTube's round crop at real sizes (98 px channel page, 36 px next to comments)
    preview = Image.new("RGB", (98 + 36 + 60, 120), (255, 255, 255))
    for size, x in ((98, 10), (36, 128)):
        small = img.resize((size, size), Image.LANCZOS)
        mask = Image.new("L", (size * 4, size * 4))
        ImageDraw.Draw(mask).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
        preview.paste(small, (x, 11), mask.resize((size, size), Image.LANCZOS))
    preview.save(os.path.join(BRAND, "checks", "logo_small_preview.png"))
    print(f"[Brand] Logo -> {out_png}")
    return img


if __name__ == "__main__":
    from engine.brand_banner import generate_banner
    generate_logo()
    generate_banner()
