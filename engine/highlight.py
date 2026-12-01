"""Animated country / area highlight (beat key "highlight"): the border draws itself on, flashes with a glow,
then the area fills with a soft tint; optionally a real flag image fades in clipped to the border and out again.

Adopted from a map-explainer reference Short (https://www.youtube.com/shorts/J23wym4IMmM, studied 1 Dec 2026):
a bright line traces the country's border in one continuous move (~3 s, ease in-out), the closed outline pulses,
a warm fill ramps up (~1 s, ease-out), a flag crossfades inside the border, then a place marker pops in.
Era Overlay draws it in its own colours (gold line, red tint) and from real Natural Earth borders.

Story format (one dict or a list of them, on any beat):
    "highlight": {"country": "Iran"}                       # Natural Earth admin-0 name (gis/minimap.geojson)
    "highlight": {"area": [[lon, lat], ...], "name": "..."} # any sourced polygon instead of a country
    optional: "color" (line, default gold), "fill" (default red), "fill_alpha" (0.22), "draw_sec" (2.6),
              "flag" (path to a licensed flag PNG, clipped to the border), "persist": true (stays faintly after
              its beat instead of fading out), "start" (seconds after the clock arrives, default 0)
Timing is driven by `t`, seconds since the highlight started (engine/timeline.py sets it from the beat clock);
held frames and previews get the finished state (outline + fill, no flag).
"""
import json
import math
import os

import matplotlib.patheffects as pe
import numpy as np
from matplotlib.patches import PathPatch
from matplotlib.path import Path

GOLD = "#F2C14E"          # the brand gold (#D4A84F) lifted so it reads on satellite imagery
FILL = "#C83E3B"          # the channel red
PULSE_SEC = 0.6
FILL_SEC = 1.0
FLAG_IN, FLAG_HOLD, FLAG_OUT = 0.5, 1.5, 0.8

_GEOMS = {}


def _ease_in_out_sine(x):
    x = min(1.0, max(0.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def _ease_out_quad(x):
    x = min(1.0, max(0.0, x))
    return 1.0 - (1.0 - x) ** 2


def ease_out_back(x, s=1.70158):
    """Overshoot ease (0 -> ~1.1 -> 1) for pop-in markers."""
    x = min(1.0, max(0.0, x))
    return 1.0 + (s + 1.0) * (x - 1.0) ** 3 + s * (x - 1.0) ** 2


def _rings(hl, gis_dir):
    """Exterior rings [(N,2) arrays] of the highlighted country or area, largest first."""
    if hl.get("area"):
        return [np.asarray(hl["area"], float)]
    key = (gis_dir, hl["country"])
    if key not in _GEOMS:
        rings = []
        path = os.path.join(gis_dir or "", "minimap.geojson")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for feat in json.load(f)["features"]:
                    p = feat.get("properties", {})
                    if p.get("layer") == "country" and p.get("name") == hl["country"]:
                        g = feat["geometry"]
                        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
                        rings += [np.asarray(poly[0], float) for poly in polys]
        if not rings:
            print(f"[Layout QA] Highlight: no border found for {hl['country']!r} in gis/minimap.geojson")
        rings.sort(key=lambda r: -len(r))
        _GEOMS[key] = rings
    return _GEOMS[key]


def _prefix(rings, frac):
    """The first `frac` of the total border length, as a list of partial rings (the line drawing itself on)."""
    lens = [np.r_[0, np.cumsum(np.hypot(*np.diff(r, axis=0).T))] for r in rings]
    total = sum(l[-1] for l in lens)
    left = total * frac
    out = []
    for r, l in zip(rings, lens):
        if left <= 0:
            break
        if left >= l[-1]:
            out.append(r)
            left -= l[-1]
            continue
        k = int(np.searchsorted(l, left))
        a = (left - l[k - 1]) / max(1e-12, l[k] - l[k - 1])
        out.append(np.vstack([r[:k], r[k - 1] + a * (r[k] - r[k - 1])]))
        left = 0
    return out


def draw_highlight(ax, hl, palette, gis_dir):
    """Draws one highlight at its moment `hl["t"]` (seconds since it started) with overall opacity `hl["alpha"]`."""
    alpha = float(hl.get("alpha", 1.0))
    if alpha <= 0.01:
        return
    rings = _rings(hl, gis_dir)
    if not rings:
        return
    t = float(hl.get("t", 1e9))
    draw_sec = float(hl.get("draw_sec", 2.6))
    line_col = hl.get("color", palette.get("highlight_line", GOLD))
    fill_col = hl.get("fill", palette.get("highlight_fill", FILL))
    after = t - draw_sec

    # Fill (and the optional flag), clipped to the closed border, once the outline is complete
    fill_a = _ease_out_quad(after / FILL_SEC) * float(hl.get("fill_alpha", 0.22)) * alpha if after > 0 else 0.0
    verts, codes = [], []
    for r in rings:
        verts += list(r) + [r[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(r) - 1) + [Path.CLOSEPOLY]
    area = Path(np.asarray(verts), codes)
    if hl.get("lift") and fill_a > 0.005:
        # the territory lifts off the map: a soft dark shadow offset down-right under it (three stacked layers
        # stand in for a blur), a brighter fill and a thin white rim (reference Short, 1 Dec 2026)
        from matplotlib.transforms import Affine2D
        k = fill_a / max(1e-6, float(hl.get("fill_alpha", 0.22)) * alpha)
        for off, sa in ((6, 0.20), (11, 0.14), (16, 0.08)):
            sh = PathPatch(area, facecolor="#0A1826", edgecolor="none", alpha=sa * k * alpha, zorder=3.25,
                           transform=ax.transData + Affine2D().translate(off * 0.6, -off))
            ax.add_patch(sh)
        fill_a = min(0.6, fill_a * 1.5)
        ax.add_patch(PathPatch(area, facecolor="none", edgecolor="#FFFFFF", linewidth=1.2, alpha=0.6 * k * alpha,
                               zorder=3.55))
    if fill_a > 0.005:
        ax.add_patch(PathPatch(area, facecolor=fill_col, edgecolor="none", alpha=fill_a, zorder=3.3))
    flag = hl.get("flag")
    if flag and after > PULSE_SEC and os.path.exists(flag):
        ft = after - PULSE_SEC
        fa = (min(1.0, ft / FLAG_IN) if ft < FLAG_IN + FLAG_HOLD
              else max(0.0, 1.0 - (ft - FLAG_IN - FLAG_HOLD) / FLAG_OUT))
        if fa > 0.01:
            from PIL import Image
            img = np.asarray(Image.open(flag).convert("RGB"))
            xs, ys = np.concatenate([r[:, 0] for r in rings]), np.concatenate([r[:, 1] for r in rings])
            im = ax.imshow(img, extent=(xs.min(), xs.max(), ys.min(), ys.max()), alpha=0.85 * fa * alpha,
                           zorder=3.35, aspect="auto", interpolation="bilinear")
            clip = PathPatch(area, transform=ax.transData, facecolor="none", edgecolor="none")
            ax.add_patch(clip)
            im.set_clip_path(clip)

    # The border drawing itself on, with a soft glow; it flashes brighter the moment it closes
    frac = _ease_in_out_sine(t / draw_sec)
    if frac <= 0.001:
        return
    pulse = math.exp(-max(0.0, after) / (PULSE_SEC / 3)) if after > 0 else 0.0
    glow = [pe.Stroke(linewidth=12 + 10 * pulse, foreground=line_col, alpha=(0.10 + 0.25 * pulse) * alpha),
            pe.Stroke(linewidth=6 + 4 * pulse, foreground=line_col, alpha=(0.25 + 0.35 * pulse) * alpha),
            pe.Normal()]
    for seg in _prefix(rings, frac):
        if len(seg) >= 2:
            ax.plot(seg[:, 0], seg[:, 1], color=line_col, linewidth=3.4, alpha=alpha, zorder=3.6,
                    solid_capstyle="round", solid_joinstyle="round", path_effects=glow)
    # A bright head on the moving end of the line while it draws
    if frac < 0.999:
        segs = _prefix(rings, frac)
        if segs and len(segs[-1]):
            hx, hy = segs[-1][-1]
            ax.plot(hx, hy, marker="o", markersize=10, color="#FFFFFF", markeredgecolor=line_col, markeredgewidth=2,
                    alpha=alpha, zorder=3.65)
