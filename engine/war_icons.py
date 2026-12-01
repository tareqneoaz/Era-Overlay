"""Code-drawn war symbols: missile, drone, jet, warship, tanker, tank (flat top-view silhouettes in the army colour
with a white outline, like the channel's soldier figures). Added 1 Dec 2026 at the owner's request ("feel alive").

Two ways to use them in a story:
  vector "icon": "missile" | "drone" | "jet" | "warship" | "tanker" | "tank"
      The symbol rides the arrow head while the arrow grows, turned along it, with a short contrail for anything that
      flies. "salvo": n (default 1) sends n symbols one after another. Flying symbols end in a small impact burst on
      arrival (unless "impact": false); ships and tanks stay at the arrow's end.
  beat "icons": [{"type", "coordinates": [lon, lat], "heading": degrees (0 = east, 90 = north), "faction",
                  "drift": px moved along the heading during the beat (default 0), "hit": true (impact burst on it)}]
      Symbols placed at sourced positions: ships in a strait, a blockade line, a tank column. Civilian ships use
      "faction": "neutral" (grey); an optional "color" overrides.
They stand for the kind of weapon reported, at map scale, not real size, and never for exact numbers or routes:
say so in meta.loss_note.
"""
import math

import numpy as np
from matplotlib.patches import Circle, Polygon


def _mirror(top):
    """Closed outline from the upper half (x along the heading, y to the left), mirrored below."""
    top = np.asarray(top, float)
    bottom = top[::-1].copy()
    bottom[:, 1] *= -1
    return np.vstack([top, bottom])


# Unit outlines: length 1 along +x (nose at +0.5), drawn at the symbol's pixel length
SHAPES = {
    "missile": [_mirror([(0.50, 0), (0.32, 0.075), (-0.30, 0.075), (-0.46, 0.20), (-0.50, 0.20), (-0.44, 0.075),
                         (-0.50, 0.06)])],
    "drone": [_mirror([(0.50, 0), (0.26, 0.06), (-0.34, 0.45), (-0.46, 0.45), (-0.36, 0.06), (-0.50, 0.05)])],
    "jet": [_mirror([(0.50, 0), (0.38, 0.04), (0.10, 0.06), (-0.12, 0.42), (-0.22, 0.42), (-0.16, 0.07),
                     (-0.36, 0.08), (-0.46, 0.22), (-0.52, 0.22), (-0.48, 0.05), (-0.52, 0.03)])],
    "warship": [_mirror([(0.50, 0), (0.30, 0.10), (-0.46, 0.10), (-0.50, 0.07)]),
                np.array([(-0.16, 0.05), (0.10, 0.05), (0.10, -0.05), (-0.16, -0.05)])],
    "tanker": [_mirror([(0.50, 0), (0.40, 0.11), (-0.48, 0.11), (-0.50, 0.08)]),
               np.array([(-0.46, 0.08), (-0.33, 0.08), (-0.33, -0.08), (-0.46, -0.08)])],
    "tank": [np.array([(0.34, 0.20), (-0.36, 0.20), (-0.36, -0.20), (0.34, -0.20)]),
             np.array([(0.04, 0.025), (0.56, 0.025), (0.56, -0.025), (0.04, -0.025)])],
}
SIZE_PX = {"missile": 40, "drone": 34, "jet": 46, "warship": 58, "tanker": 64, "tank": 38}
FLYING = {"missile", "drone", "jet"}
BURST = "#FFB347"


def draw_icon(ax, kind, px, py, heading_rad, color, palette, alpha=1.0, scale=1.0, zorder=7.6):
    """One symbol centred on pixel (px, py), nose along `heading_rad` (screen angle, counter-clockwise from east)."""
    if kind not in SHAPES or alpha <= 0.01:
        return
    inv = ax.transData.inverted()
    L = SIZE_PX[kind] * scale * palette.get("arrow_scale", 1.0)
    c, s = math.cos(heading_rad), math.sin(heading_rad)
    rot = np.array([[c, -s], [s, c]])
    edge = palette.get("figure_edge", "#FFFFFF")
    for k, part in enumerate(SHAPES[kind]):
        pts = (part * L) @ rot.T + (px, py)
        detail = k > 0
        face = edge if (detail and kind in ("tanker", "warship")) else color
        ax.add_patch(Polygon(inv.transform(pts), closed=True, facecolor=face, edgecolor=edge,
                             linewidth=0.8 if detail else 1.3, alpha=0.95 * alpha, joinstyle="round", zorder=zorder + 0.01 * k))
    if kind == "tank":   # turret
        tx, ty = np.array([0.02, 0.0]) * L @ rot.T + (px, py)
        r = 0.13 * L
        cx, cy = inv.transform((tx, ty))
        rx = abs(inv.transform((tx + r, ty))[0] - cx)
        ry = abs(inv.transform((tx, ty + r))[1] - cy)
        from matplotlib.patches import Ellipse
        ax.add_patch(Ellipse((cx, cy), 2 * rx, 2 * ry, facecolor=color, edgecolor=edge, linewidth=1.0,
                             alpha=0.95 * alpha, zorder=zorder + 0.05))


def draw_burst(ax, px, py, palette, alpha=1.0, size=16, zorder=7.7):
    """Impact: a small eight-point starburst with a soft ring, where a strike lands."""
    if alpha <= 0.01:
        return
    inv = ax.transData.inverted()
    ang = np.linspace(0, 2 * math.pi, 17)[:-1]
    rad = np.where(np.arange(16) % 2 == 0, size, size * 0.45)
    pts = np.stack([px + rad * np.cos(ang + 0.2), py + rad * np.sin(ang + 0.2)], axis=1)
    ax.add_patch(Polygon(inv.transform(pts), closed=True, facecolor=BURST,
                         edgecolor=palette.get("loss_battle_red", "#C83E3B"), linewidth=1.2, alpha=0.9 * alpha, zorder=zorder))
    ax.plot(*inv.transform((px, py)), marker="o", markersize=size * 1.6, markerfacecolor="none",
            markeredgecolor=BURST, markeredgewidth=1.5, alpha=0.45 * alpha, zorder=zorder - 0.01)


def ride_arrow(ax, vec, route, color, palette, cut):
    """Symbols on a growing arrow (vector key "icon"). `route` is the arrow's full pixel polyline and `cut` the
    renderer's polyline cutter. Flying symbols trail a contrail and burst on arrival; ships and tanks stay at the end."""
    kind = vec.get("icon")
    if kind not in SHAPES:
        return
    progress = float(vec.get("progress", 1.0))
    inv = ax.transData.inverted()
    n = max(1, int(vec.get("salvo", 1)))
    for k in range(n):
        f = progress - 0.07 * k
        if f <= 0.03:
            continue
        if kind in FLYING and f >= 0.995:
            if k == 0 and vec.get("impact", True):
                draw_burst(ax, *route[-1], palette)
            continue
        part, _ = cut(route, min(f, 1.0))
        if len(part) < 2:
            continue
        head = part[-1]
        d = part[-1] - part[max(0, len(part) - 4)]
        heading = math.atan2(d[1], d[0])
        if kind in FLYING:
            # contrail: the last stretch behind the symbol, fading out backwards
            tail = part[-min(len(part), 14):]
            for j in range(len(tail) - 1):
                ax.plot(*inv.transform(tail[j:j + 2]).T, color="#FFFFFF", linewidth=2.2,
                        alpha=0.55 * (j + 1) / len(tail), solid_capstyle="round", zorder=7.55)
        if kind not in FLYING:
            ahead = SIZE_PX[kind] * 0.7 * palette.get("arrow_scale", 1.0)
            head = head + ahead * np.array([math.cos(heading), math.sin(heading)])
        draw_icon(ax, kind, head[0], head[1], heading, color, palette)


def draw_beat_icons(ax, icons, faction_colors, palette):
    """Placed symbols (beat key "icons"), each nudged along its heading by `drift` px as the beat plays."""
    for ic in icons:
        a = float(ic.get("alpha", 1.0))
        if a <= 0.01:
            continue
        px, py = ax.transData.transform(ic["coordinates"])
        h = math.radians(float(ic.get("heading", 0.0)))
        m = float(ic.get("drift", 0.0)) * float(ic.get("move", 1.0))
        px, py = px + m * math.cos(h), py + m * math.sin(h)
        # civilian ships take a neutral grey ("faction": "neutral"), never an army colour
        color = ic.get("color") or ("#B9B2A3" if ic.get("faction") == "neutral" else
                                    faction_colors.get(ic.get("faction", "primary"), "#283868"))
        draw_icon(ax, ic["type"], px, py, h, color, palette, alpha=a, scale=float(ic.get("scale", 1.0)))
        if ic.get("hit") and float(ic.get("hit_alpha", a)) > 0.01:
            draw_burst(ax, px, py, palette, alpha=float(ic.get("hit_alpha", a)), size=14)
