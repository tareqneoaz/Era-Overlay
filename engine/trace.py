"""Glowing line traces (beat key "trace"): a sourced line on the map draws itself on with a soft glow while the
narrator names it (a river, a mountain line, a border, a front line, a ceasefire line), and its name pops in once
the line is complete. Optional "fire" style: a live, flickering front (glowing core with a slight jitter, redrawn
every frame), for contested lines only.

Adopted 1 Dec 2026 from a map-explainer reference Short (https://www.youtube.com/shorts/uQLT5aDBjIA: the Urals
and the Ural River traced point by point with an under-glow, the Iron Curtain as a fiery glowing line). Drawn in
Era Overlay's own colours, from real data only.

Story format (one dict or a list, on any beat):
    "trace": {"river": "Litani"}                     # every Natural Earth river segment of that name
    "trace": {"line": [[lon, lat], ...], "label": "Line of Control", "kind": "border"}
    kinds and default colours: "river" (blue #4FC3F7), "border" (gold #F2C14E), "front" (red #F0473E),
             "mountains" (amber #E8A33C); "style": "fire" for a live front; "draw_sec" (default 1.8),
             "label" (default: the river's name), "persist": true (stays faintly), "start" (seconds after the clock
             arrives), "label_at": [lon, lat] (fixed spot for the name), "label_side": "left" (name to the left)
Timed by `t` (seconds since it started; engine/timeline.py); held frames get the finished line.
"""
import json
import math
import os

import matplotlib.patheffects as pe
import numpy as np

from engine.highlight import _prefix, _ease_in_out_sine, ease_out_back

COLORS = {"river": "#4FC3F7", "border": "#F2C14E", "front": "#F0473E", "mountains": "#E8A33C"}
_RIVERS = {}


def _lines(tr, gis_dir):
    if tr.get("line"):
        return [np.asarray(tr["line"], float)]
    key = (gis_dir, tr["river"])
    if key not in _RIVERS:
        segs = []
        path = os.path.join(gis_dir or "", "natural_earth.geojson")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for feat in json.load(f)["features"]:
                    p = feat.get("properties", {})
                    if p.get("layer") == "river" and p.get("name") == tr["river"]:
                        g = feat["geometry"]
                        parts = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
                        segs += [np.asarray(s, float) for s in parts if len(s) >= 2]
        if not segs:
            print(f"[Layout QA] Trace: no river named {tr['river']!r} in gis/natural_earth.geojson")
        segs.sort(key=lambda s: -len(s))
        _RIVERS[key] = segs
    return _RIVERS[key]


def draw_trace(ax, tr, palette, gis_dir, frame_seed=0):
    alpha = float(tr.get("alpha", 1.0))
    if alpha <= 0.01:
        return
    lines = _lines(tr, gis_dir)
    if not lines:
        return
    t = float(tr.get("t", 1e9))
    draw_sec = float(tr.get("draw_sec", 1.8))
    kind = tr.get("kind", "river" if tr.get("river") else "border")
    col = tr.get("color", COLORS.get(kind, COLORS["border"]))
    frac = _ease_in_out_sine(t / draw_sec)
    if frac <= 0.001:
        return
    fire = tr.get("style") == "fire"
    inv = ax.transData.inverted()
    after = t - draw_sec
    pulse = math.exp(-max(0.0, after) / 0.25) if after > 0 else 0.0
    for seg in _prefix(lines, frac):
        if len(seg) < 2:
            continue
        if fire:
            # a live front: soft red glow, then an orange core and a pale centre, both with a slight jitter
            px = ax.transData.transform(seg)
            rng = np.random.default_rng(int(frame_seed * 1000) % (2 ** 31) + len(seg))
            for lw, c, a, jit in ((14, "#FF2200", 0.30, 0.0), (3.2, "#FFAA00", 0.95, 2.2), (1.4, "#FFF3B0", 0.95, 1.2)):
                pts = px + rng.normal(0, jit, px.shape) if jit else px
                ax.plot(*inv.transform(pts).T, color=c, linewidth=lw, alpha=a * alpha, solid_capstyle="round",
                        solid_joinstyle="round", zorder=6.6)
            continue
        glow = [pe.Stroke(linewidth=12 + 8 * pulse, foreground=col, alpha=(0.16 + 0.3 * pulse) * alpha),
                pe.Stroke(linewidth=6, foreground=col, alpha=0.35 * alpha), pe.Normal()]
        ax.plot(seg[:, 0], seg[:, 1], color="#FFFFFF" if kind == "river" else col, linewidth=3.4, alpha=0.95 * alpha,
                zorder=6.6, solid_capstyle="round", solid_joinstyle="round", path_effects=glow)
    # moving head while drawing
    if frac < 0.999:
        segs = _prefix(lines, frac)
        if segs and len(segs[-1]):
            hx, hy = segs[-1][-1]
            ax.plot(hx, hy, marker="o", markersize=10, color="#FFFFFF", markeredgecolor=col, markeredgewidth=2,
                    alpha=alpha, zorder=6.65)
    # the name pops in (scale overshoot) once the line is complete, beside the middle of the longest piece
    label = tr.get("label", tr.get("river"))
    if label and after > 0:
        pop = ease_out_back(min(1.0, after / 0.3))
        # anchor: the point of the line nearest the middle of the view (never hidden behind the edge cards)
        x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + (y1 - y0) * 0.08
        pts = np.vstack(lines)
        if tr.get("label_at"):           # a fixed spot for the name (two traces side by side keep apart)
            mid = np.asarray(tr["label_at"], float)
        else:
            mid = pts[int(np.argmin(np.hypot(pts[:, 0] - cx, pts[:, 1] - cy)))]
        left = tr.get("label_side") == "left"
        fam = {"family": palette["label_font"]} if "label_font" in palette else {}
        shadow = palette.get("label_shadow") or [pe.withStroke(linewidth=4, foreground="#000000", alpha=0.6)]
        ax.text(mid[0], mid[1], label.upper() + "  " if left else "  " + label.upper(), fontsize=max(1.0, 20 * pop),
                fontweight="bold", style="italic",
                color=col if kind != "river" else "#BFE9FF", alpha=min(1.0, after / 0.2) * alpha, ha="right" if left else "left",
                va="center", zorder=8.4, path_effects=shadow, **fam)
