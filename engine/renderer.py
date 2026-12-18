#!/usr/bin/env python3
"""
Era Overlay (@EraOverlay) 5-Layer Cartographic Frame & Video Renderer.
Supports:
  --preview : Renders 5 key beat PNGs into projects/<slug>/previews/ for Claude Vision QA.
  --worker <id> <total> : Renders assigned beat chunk into MP4 segments at 60fps.
"""
import os
import sys
import json
import math
import random
import argparse
import subprocess
from PIL import Image, ImageDraw
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle, Polygon
from matplotlib.colors import to_rgba
import matplotlib.patheffects as pe
import textwrap
from matplotlib.path import Path
from matplotlib.patches import PathPatch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from engine.geo import fit_aspect, minimap_bbox
from engine.basemap import (load_gis, draw_base_relief, draw_base_geometry, draw_river_labels, draw_minimap,
                            draw_scale_and_credits, HUD_KEEP_OUT)
from engine.timeline import prepare_story, state_at

# Frame size: the landscape film (1920x1080) or a native vertical Short (1080x1920, set_frame(1080, 1920))
FW, FH = 1920, 1080
VERTICAL = False
# Vertical Shorts: places the map labels keep clear of (pixels, y up): the Short's headline band and clock chip,
# the caption band and YouTube's title area, and the button column on the right
# (designed for 1080x1920; a Short drawn smaller and scaled up gets them scaled by set_frame)
_VERTICAL_KEEP_OUT_1080 = [(0, 1440, 1080, 1920), (0, 0, 1080, 470), (950, 0, 1080, 980)]
VERTICAL_KEEP_OUT = list(_VERTICAL_KEEP_OUT_1080)
VS = 1.0          # vertical layout scale: frame width / 1080
_LANDSCAPE_KEEP_OUT = list(HUD_KEEP_OUT)


def set_frame(w, h):
    """Switches the renderer between the landscape film frame and a vertical Short frame."""
    global FW, FH, VERTICAL, VS
    import engine.geo as _geo
    import engine.basemap as _bm
    FW, FH, VERTICAL = int(w), int(h), h > w
    VS = FW / 1080.0
    VERTICAL_KEEP_OUT[:] = [tuple(v * VS for v in r) for r in _VERTICAL_KEEP_OUT_1080]
    _geo.FRAME_ASPECT = FW / FH
    _bm.FRAME_W, _bm.FRAME_H = FW, FH
    _bm.HUD_KEEP_OUT[:] = VERTICAL_KEEP_OUT if VERTICAL else _LANDSCAPE_KEEP_OUT
    _LABEL_MEMORY.clear()


def draw_vertical_clock(story, beat, fit, card_box, palette, ink, muted, sans_b):
    """Vertical Shorts: a compact clock card under the Short's headline (date, day and time, figure scale)."""
    x, top = 40 * VS, FH - 330 * VS
    main, sub = beat["clock_main_label"], beat["clock_sub_label"]
    from engine.explainer import current_step
    h = current_step(beat)              # the big date stepped to another moment (Tyre: TODAY / 332 BC in one scene)
    if h is not None:
        main, sub = h["main"], h.get("sub", "")
    fit.text(x + 20 * VS, top - 14 * VS, main, 440 * VS, 30 * VS, 20 * VS, fontweight="bold", color=ink, va="top")
    fit.text(x + 20 * VS, top - 68 * VS, sub, 440 * VS, 21 * VS, 14 * VS, color=muted, va="top")
    if not story["meta"].get("unit_legend", True):      # explainer films without troops: no figure-scale row
        card_box(x, top - 108 * VS, x + 480 * VS, top)
        return
    unit = beat.get("unit_label") or story["meta"].get("unit_label", f"1 figure = {story['meta'].get('unit_scale', 2000):,} men")
    fit.text(x + 20 * VS, top - 106 * VS, unit, 440 * VS, 16 * VS, 12 * VS, color=ink, va="top", **sans_b)
    card_box(x, top - 142 * VS, x + 480 * VS, top)


# Book serif for every label; falls back gracefully on PCs without Garamond. Machines without the Windows fonts
# (the cloud) use open look-alikes shipped in assets/fonts (SIL OFL): EB Garamond for Garamond, Microsoft's
# Selawik (metric-compatible with Segoe UI) for Segoe UI; on the owner's PC the Windows fonts are found first.
from matplotlib import font_manager as _fm
_FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")
if os.path.isdir(_FONT_DIR):
    for _f in sorted(os.listdir(_FONT_DIR)):
        if _f.endswith(".ttf"):
            _fm.fontManager.addfont(os.path.join(_FONT_DIR, _f))
SANS = ["Segoe UI", "Selawik", "DejaVu Sans"]
SANS_FONTS = SANS                                   # module-level name (render_beat_frame has a local SANS)
matplotlib.rcParams["font.family"] = ["Garamond", "EB Garamond", "Palatino Linotype", "DejaVu Serif"]

# Which candidate spot each label used on the previous frame, so labels hold still while the camera moves
_LABEL_MEMORY = {}


def _split_groups(groups, n_lines):
    """Splits list items into n_lines contiguous lines, as even in length as possible."""
    import itertools
    best = None
    for cuts in itertools.combinations(range(1, len(groups)), n_lines - 1):
        bounds = (0,) + cuts + (len(groups),)
        lines = [" · ".join(groups[a:b]) for a, b in zip(bounds, bounds[1:])]
        score = max(len(ln) for ln in lines)
        if best is None or score < best[0]:
            best = (score, lines)
    return best[1]


class TextFitter:
    """Draws HUD text that never leaves its card: shrinks the font, or wraps onto more lines, to fit max_w px."""

    def __init__(self, fig, hud):
        self.renderer = fig.canvas.get_renderer()
        self.hud = hud

    def _width(self, t):
        return t.get_window_extent(self.renderer).width

    def text(self, x, y, s, max_w, size, min_size, max_lines=1, **kw):
        t = self.hud.text(x, y, s, fontsize=size, **kw)
        for n_lines in range(1, max_lines + 1):
            if n_lines > 1 and len(s.split(" · ")) >= n_lines:
                # A "·"-separated list breaks between its items and drops the dot at the break, so no line
                # starts or ends with a stray "·" (Six-Day War casualty card, Dec 2026)
                lines = _split_groups(s.split(" · "), n_lines)
            elif n_lines > 1:
                width = max(8, math.ceil(len(s) / n_lines))
                lines = textwrap.wrap(s, width)
                while len(lines) > n_lines:
                    width += 2
                    lines = textwrap.wrap(s, width)
            if n_lines > 1:
                t.set_text("\n".join(lines))
                t.set_linespacing(1.15)
            # Wrapping is preferred to shrinking below 80% of the design size
            floor = min_size if n_lines == max_lines else max(min_size, size * 0.8)
            fs = size
            while fs >= floor:
                t.set_fontsize(fs)
                if self._width(t) <= max_w:
                    return t
                fs -= 0.5
        t.set_fontsize(min_size)
        print(f"[Layout QA] Text too long for its card even at minimum size: {s[:60]}")
        return t


def _overlap(a, b):
    """Overlap area of two (x0, y0, x1, y1) pixel rectangles."""
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


class LabelPlacer:
    """Tries candidate positions for each label and keeps the first one that touches nothing
    already on the frame (unit grids, arrows, town dots, HUD cards, earlier labels)."""

    def __init__(self, fig, ax, blocked):
        self.renderer = fig.canvas.get_renderer()
        self.ax = ax
        self.occupied = list(blocked)

    def block(self, rect):
        self.occupied.append(rect)

    def block_artist(self, artist):
        self.occupied.append(self._extent(artist))

    def _extent(self, artist):
        bb = artist.get_window_extent(self.renderer)
        return (bb.x0 - 2, bb.y0 - 2, bb.x1 + 2, bb.y1 + 2)

    def place(self, artist, spots, only_if_clean=False, key=None):
        """spots: [((x_px, y_px), ha, va), ...] in preference order. Returns True if placed cleanly.
        With only_if_clean, a label that cannot be placed cleanly is left unplaced (returns False).
        With key, the spot used on the previous frame is tried first so the label does not hop."""
        inv = self.ax.transData.inverted()
        best = None
        order = list(range(len(spots)))
        last = _LABEL_MEMORY.get(key)
        if last is not None and last < len(spots):
            order.remove(last)
            order.insert(0, last)
        for idx in order:
            (x, y), ha, va = spots[idx]
            artist.set_position(inv.transform((x, y)))
            artist.set_ha(ha)
            artist.set_va(va)
            r = self._extent(artist)
            m = 8                                  # labels keep a small margin from the frame edge
            off_frame = r[0] < m or r[1] < m or r[2] > FW - m or r[3] > FH - m
            cost = sum(_overlap(r, o) for o in self.occupied) + (1e6 if off_frame else 0)
            if best is None or cost < best[0]:
                best = (cost, (x, y), ha, va, r, idx)
            if cost == 0:
                break
        cost, (x, y), ha, va, r, idx = best
        if only_if_clean and cost > 0:
            return False
        if key is not None:
            _LABEL_MEMORY[key] = idx
        artist.set_position(inv.transform((x, y)))
        artist.set_ha(ha)
        artist.set_va(va)
        self.occupied.append(r)
        return cost == 0

def load_palette():
    with open("brand/channel.json", "r", encoding="utf-8") as f:
        return json.load(f)["theme_palette"]


def satellite_palette(palette):
    """Colours for films on aerial imagery: bright armies with white outlines, cream labels on dark halos,
    pale fallen figures. HUD cards keep the parchment look."""
    p = dict(palette)
    p.update({"faction_primary_navy": "#1D3F9E", "faction_tertiary_slate": "#A11D23", "faction_secondary_crimson": "#FFB703",
              # Dark-glass HUD: translucent charcoal cards, hairline edges, white and soft-grey type
              "hud_card_bg": "#2A323D", "hud_card_alpha": 0.66, "hud_card_border": "#FFFFFF", "hud_border_alpha": 0.16,
              "hud_border_w": 1.0, "hud_radius": 10, "hud_rule": "#FFFFFF", "hud_rule_alpha": 0.18,
              "text_ink": "#F4F1EA", "text_muted": "#CDD3DA", "hud_track": "#2B333D", "hud_track2": "#38414C",
              "card_accent": "#FF8A7E",
              "minimap_water": "#10171E", "minimap_edge": "#4A545E", "minimap_focus": "#56636E",
              "minimap_focus_edge": "#E8E4DA", "minimap_halo": "#0C1117", "minimap_label": "#7F8992",
              "minimap_tints": {1: "#2B3238", 2: "#2E353B", 3: "#2A3036", 4: "#30373D", 5: "#2C3339", 6: "#2F363C", 7: "#2D343A"},
              # Broadcast-style map lettering: clean sans in off-white with a soft dark shadow (no coloured glows)
              "label_font": SANS, "label_ink": "#F5F3EE",
              "label_shadow": [pe.withSimplePatchShadow(offset=(1.2, -1.2), shadow_rgbFace="#000000", alpha=0.55),
                               pe.withStroke(linewidth=2.6, foreground="#0B0F14", alpha=0.55)],
              "fallen_alpha": 0.5, "vignette": 0.24, "bottom_style": "fade", "fig_scale": 1.65, "figure_edge_w": 1.3, "bottom_scrim": 0.86, "unit_plate": False, "bottom_plain": True,
              "map_halo": "#0E1116", "map_ink": "#F6F1E3", "map_muted": "#E2DAC6", "figure_edge": "#FFFFFF",
              # soldier figures: solid army colour with a thin dark outline (owner, 5 Dec 2026: white outlines
              # made the armies look "too white"); arrows and symbols keep their white edge
              "unit_edge": "#0A0F18", "unit_edge_w": 1.1,
              "town_dot": "#F6F1E3", "fallen_color": "#F2EFE8", "river_label": "#A8D8FF",
              "river_stroke": "#4FA3E8", "river_casing": "#173F63"})
    return p

# Soldier figure designed in a 15 x 24 px box (y up): legs, coat, head, shako and shouldered musket
FIG_W, FIG_H = 15.0, 24.0
FIG_SCALE = 1.3   # on-screen size of each figure relative to its design box
_HEAD = [(7.4 + 2.3 * math.cos(a), 18.6 + 2.3 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]
_SOLDIER_PX = [
    [(4.0, 0), (6.5, 0), (7.2, 9), (4.3, 9)],                         # left leg
    [(8.3, 0), (10.8, 0), (10.5, 9), (7.8, 9)],                       # right leg
    [(3.6, 8.5), (11.2, 8.5), (11.4, 16.6), (3.4, 16.6)],             # coat
    _HEAD,                                                            # head
    [(5.2, 20.3), (9.6, 20.3), (10.0, 24.0), (4.8, 24.0)],            # shako
    [(11.7, 5.5), (12.7, 5.5), (13.7, 24.0), (12.9, 24.0)],           # musket
]
SOLDIER = [[(x / FIG_W, y / FIG_H) for x, y in poly] for poly in _SOLDIER_PX]
# Fallen soldier: the same figure lying down, scaled to sit along the bottom of the box
FALLEN = [[(y / FIG_H, (FIG_W - x) / FIG_H * 0.95) for x, y in poly] for poly in _SOLDIER_PX]


def soldier_path(origins, glyph, w, h):
    """One compound Path holding a glyph stamped at every (x, y) origin, scaled to w x h."""
    verts, codes = [], []
    for ox, oy in origins:
        for poly in glyph:
            pts = [(ox + gx * w, oy + gy * h) for gx, gy in poly]
            verts += pts + [pts[0]]
            codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 1) + [Path.CLOSEPOLY]
    return Path(verts, codes) if verts else None


def _hollow_square_spots(n, x_center, y_center, step_x, step_y):
    """Positions for n figures arranged as 3-4 small hollow squares (infantry squares against cavalry)."""
    k = 4 if n >= 12 else 3
    per = [n // k + (1 if j < n % k else 0) for j in range(k)]
    side = 2
    while 4 * (side - 1) < max(per):
        side += 1
    # Perimeter slots of one square, walked round the edge so partly filled squares stay closed-looking
    ring = ([(c, side - 1) for c in range(side)] + [(side - 1, r) for r in range(side - 2, -1, -1)]
            + [(c, 0) for c in range(side - 2, -1, -1)] + [(0, r) for r in range(1, side - 1)])
    pitch = side + 1.5                                       # gap between squares, in figure steps
    centres = ([(-0.5, 0.5), (0.5, 0.5), (-0.5, -0.5), (0.5, -0.5)] if k == 4
               else [(-1.0, 0.25), (0.0, -0.25), (1.0, 0.25)])
    out = []
    for (gx, gy), m in zip(centres, per):
        ox = x_center + gx * pitch * step_x - (side - 1) * step_x / 2.0
        oy = y_center + gy * pitch * step_y - (side - 1) * step_y / 2.0
        out += [(ox + c * step_x, oy + r * step_y) for c, r in ring[:m]]
    return out


def draw_unit_matrix(ax, x_center, y_center, active_sq, garrison_sq, lost_sick_sq, lost_battle_sq, color_hex, dx_unit, dy_unit,
                     opacity=1.0, edge_color="#F5F1E6", squares=0.0, rout=0.0, seed="", fallen_color="#C83E3B",
                     fig_scale=1.0, plate=None, edge_w=0.5):
    """Draws the signature fixed-scale formation: one soldier figure per unit of men (e.g., 1 figure = 2,000 men).
    Garrisons are outlined figures, sickness losses amber figures, battle losses red fallen figures.
    `squares` (0..1) regroups the figures into hollow infantry squares; `rout` (0..1) scatters them southward
    with staggered speeds. Returns the drawn area as (x0, y0, x1, y1) in map coordinates."""
    items = (["active"] * int(active_sq) + ["garrison"] * int(garrison_sq)
             + ["sick"] * int(lost_sick_sq) + ["battle"] * int(min(12, lost_battle_sq)))
    total = len(items)
    if total == 0:
        return None
    # A formation wider than it is deep, like a line of battle
    cols = max(4, min(12, int(math.ceil(math.sqrt(total * 1.8)))))
    sq_w = dx_unit / FW * FIG_W * FIG_SCALE * fig_scale
    sq_h = dy_unit / FH * FIG_H * FIG_SCALE * fig_scale
    gap_x = sq_w * 0.12
    gap_y = sq_h * 0.08

    rows = int(math.ceil(total / cols))
    start_x = x_center - (cols * (sq_w + gap_x)) / 2.0
    start_y = y_center - (rows * (sq_h + gap_y)) / 2.0
    line = [(start_x + (idx % cols) * (sq_w + gap_x), start_y + (rows - 1 - idx // cols) * (sq_h + gap_y))
            for idx in range(total)]
    if squares > 0.001:
        n_standing = int(active_sq) + int(garrison_sq)
        sq = _hollow_square_spots(n_standing, x_center - sq_w / 2, y_center - sq_h / 2, sq_w + gap_x, sq_h + gap_y)
        line = [(lx + (sx - lx) * squares, ly + (sy - ly) * squares) for (lx, ly), (sx, sy) in zip(line, sq)] + line[n_standing:]
    if rout > 0.001:
        # Each figure flees south at its own pace, drifting a little sideways
        moved = []
        for idx, (x, y) in enumerate(line):
            rng = random.Random(f"{seed}-{idx}")
            moved.append((x + rout * rng.uniform(-0.4, 0.4) * dx_unit * 0.05,
                          y - rout * rng.uniform(0.35, 1.0) * dy_unit * 0.30))
        line = moved

    spots = {"active": [], "garrison": [], "sick": [], "battle": []}
    for idx, kind in enumerate(items):
        spots[kind].append(line[idx])

    styles = {
        "active": (SOLDIER, dict(facecolor=color_hex, edgecolor=edge_color, linewidth=edge_w)),
        "garrison": (SOLDIER, dict(facecolor="none", edgecolor=color_hex, linewidth=0.9)),
        "sick": (SOLDIER, dict(facecolor="#D98A3C", edgecolor=edge_color, linewidth=0.4)),
        "battle": (FALLEN, dict(facecolor=fallen_color, edgecolor=edge_color, linewidth=0.4)),
    }
    xs, ys = [p[0] for p in line], [p[1] for p in line]
    if plate and opacity > 0.05 and rout < 0.5:
        # Aerial maps: a dark rounded plate edged in the army's colour, so each formation reads as one block
        px, py = sq_w * 0.45, sq_h * 0.25
        x0, y0, x1, y1 = min(xs) - px, min(ys) - py, max(xs) + sq_w + px, max(ys) + sq_h + py
        ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle=f"round,pad=0,rounding_size={sq_w * 0.6}",
                                    mutation_aspect=(y1 - y0) / max(1e-12, x1 - x0) * 1.6,
                                    facecolor=(0.05, 0.07, 0.09, 0.62 * opacity), edgecolor=color_hex,
                                    linewidth=1.8, alpha=opacity, zorder=5.8))
    for kind, (glyph, style) in styles.items():
        path = soldier_path(spots[kind], glyph, sq_w, sq_h)
        if path is not None:
            ax.add_artist(PathPatch(path, alpha=opacity, zorder=6, **style))

    xs, ys = [p[0] for p in line], [p[1] for p in line]
    return min(xs), min(ys), max(xs) + sq_w, max(ys) + sq_h

def _arrow_route_px(ax, coords, curve):
    """Screen-pixel polyline for a vector: given waypoints, or a gentle arc between two points."""
    pts = ax.transData.transform(np.asarray(coords, dtype=float))
    if len(pts) == 2:
        a, b = pts
        mid = (a + b) / 2.0
        d = b - a
        normal = np.array([-d[1], d[0]]) / max(1e-9, np.hypot(*d))
        ctrl = mid + normal * curve * np.hypot(*d)
        t = np.linspace(0, 1, 60)[:, None]
        return (1 - t) ** 2 * a + 2 * (1 - t) * t * ctrl + t ** 2 * b
    # Densify waypoint routes so the taper and the growth are smooth
    out = [pts[0]]
    for p, q in zip(pts[:-1], pts[1:]):
        n = max(2, int(np.hypot(*(q - p)) / 6))
        out += [p + (q - p) * k / n for k in range(1, n + 1)]
    return np.array(out)


def _cut_polyline(route, frac):
    seg = np.hypot(*np.diff(route, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    target = cum[-1] * frac
    k = int(np.searchsorted(cum, target))
    if k <= 0:
        return route[:1], cum[-1]
    if k >= len(route):
        return route, cum[-1]
    t = (target - cum[k - 1]) / max(1e-9, cum[k] - cum[k - 1])
    return np.vstack([route[:k], route[k - 1] + (route[k] - route[k - 1]) * t]), cum[-1]


def draw_arrow(ax, placer, vec, color, palette):
    """Bold tapered campaign arrow that grows along its route with vec['progress'] (0..1). An optional
    vec['label'] is written along the arrow and fades in as it grows; a repulsed attack ends in a red X."""
    progress = float(vec.get("progress", 1.0))
    route = _arrow_route_px(ax, vec["coordinates"], vec.get("curve", 0.12))
    inv = ax.transData.inverted()

    # Reserve the whole route (and the X) for labels from the first frame, so other labels never shift as it grows
    for qx, qy in route[::4]:
        placer.block((qx - 7, qy - 7, qx + 7, qy + 7))
    if vec.get("repulsed", False):
        placer.block((route[-1][0] - 16, route[-1][1] - 16, route[-1][0] + 16, route[-1][1] + 16))

    flying = vec.get("icon") in ("missile", "drone", "jet", "plane", "glider", "shell", "landing_craft")
    if flying:
        # Anything that flies is animated in real seconds: waves of projectiles with contrails, animated impacts,
        # and a faint trail that keeps launch point and target linked (engine/war_icons.py)
        from engine.war_icons import animate_flight
        animate_flight(ax, vec, route, color, palette, _cut_polyline)
    elif progress > 0.02:
        part, total_len = _cut_polyline(route, progress)
        if len(part) >= 2:
            head_len = min(34.0, 0.45 * total_len * progress) * palette.get("arrow_scale", 1.0) * float(vec.get("scale", 1.0))
            head_w = head_len * 0.95
            seg = np.hypot(*np.diff(part, axis=0).T)
            cum = np.concatenate([[0], np.cumsum(seg)])
            body = part[cum <= cum[-1] - head_len * 0.8]
            if len(body) < 2:
                body = part[:2]
            tang = np.gradient(body, axis=0)
            tang /= np.maximum(1e-9, np.hypot(*tang.T))[:, None]
            normal = np.stack([-tang[:, 1], tang[:, 0]], axis=1)
            width = (np.linspace(3.0, 7.5, len(body))[:, None] * palette.get("arrow_scale", 1.0)   # tapers tail to head
                     * float(vec.get("scale", 1.0)))             # vector "scale": a bolder arrow on a wide view
            left, right = body + normal * width, body - normal * width
            tip = part[-1]
            d = tip - body[-1]
            d /= max(1e-9, np.hypot(*d))
            n = np.array([-d[1], d[0]])
            base = tip - d * head_len
            outline = np.vstack([left, base + n * head_w / 2, tip, base - n * head_w / 2, right[::-1]])
            poly = Polygon(inv.transform(outline), closed=True, facecolor=color, alpha=0.92 * float(vec.get("alpha", 1.0)),
                           edgecolor=palette.get("figure_edge", palette["parchment_land"]), linewidth=1.6, joinstyle="round", zorder=7)
            ax.add_patch(poly)

    # War symbols riding the arrow (vector key "icon": missile, drone, jet, warship, tanker, tank; engine/war_icons.py)
    if vec.get("icon"):
        from engine.war_icons import ride_arrow
        ride_arrow(ax, vec, route, color, palette, _cut_polyline)

    if vec.get("repulsed", False) and progress >= 0.999:
        ex, ey = inv.transform(route[-1])
        ax.plot(ex, ey, marker="X", markersize=20, markeredgewidth=1.5, markeredgecolor=palette.get("figure_edge", palette["parchment_land"]),
                color="#C83E3B", zorder=9)

    label = vec.get("label")
    if label:
        # Fixed spot beside the middle of the full route (outside of the arc), so it does not drift as the arrow grows
        mid = len(route) // 2
        p0, p1 = route[max(0, mid - 3)], route[min(len(route) - 1, mid + 3)]
        ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        if ang > 90:
            ang -= 180
        elif ang < -90:
            ang += 180
        a = math.radians(ang)
        out = route[mid] - (route[0] + route[-1]) / 2.0      # direction the arc bulges
        if np.hypot(*out) < 2:
            out = np.array([-math.sin(a), math.cos(a)])
        out = out / np.hypot(*out)
        fade = float(np.clip((progress - 0.35) / 0.35, 0.0, 1.0))
        if "label_font" in palette:       # aerial maps: off-white italic sans with a soft shadow
            style = dict(fontsize=19, style="italic", family=palette["label_font"], color=palette["label_ink"],
                         alpha=fade, zorder=8.5, path_effects=palette["label_shadow"])
        else:
            style = dict(fontsize=17, style="italic", color=color, alpha=fade, zorder=8.5,
                         path_effects=[pe.withStroke(linewidth=4, foreground=palette.get("map_halo", palette["parchment_land"]), alpha=fade)])
        key = ("arrow", label)
        if abs(ang) <= 35:
            # Shallow arrow: caption runs along it, outside the arc if that side is clear, else inside
            txt = ax.text(0, 0, label, rotation=ang, rotation_mode="anchor", **style)
            spots = [(tuple(route[mid] + out * 26), "center", "center"), (tuple(route[mid] - out * 26), "center", "center"),
                     (tuple(route[mid] + out * 46), "center", "center"), (tuple(route[mid] - out * 46), "center", "center")]
        else:
            # Steep arrow: level caption beside the arrow, trying its outer side first, then the inner side
            txt = ax.text(0, 0, label, **style)
            side = 1.0 if out[0] >= 0 else -1.0
            spots = []
            for frac in (0.5, 0.35, 0.65):
                p = route[int(len(route) * frac)]
                for s in (side, -side):
                    spots.append(((p[0] + 18 * s, p[1]), "left" if s > 0 else "right", "center"))
        placer.place(txt, spots, key=key)


def draw_battle_marker(ax, placer, marker, palette):
    """Crossed swords at a fought-over place, with its time or date in red; stays for the rest of the film."""
    a = float(marker.get("alpha", 1.0))
    if a <= 0.01:
        return
    inv = ax.transData.inverted()
    cx, cy = ax.transData.transform(marker["coordinates"])
    red = palette["loss_battle_red"]
    if marker.get("style") == "damage" and marker.get("small"):
        # an earlier hit: a small faint dot, so a harbour hit hours ago does not shout over the scene now
        ax.plot(*inv.transform((cx, cy)), marker="o", markersize=7, color=red, markeredgecolor="#FFFFFF",
                markeredgewidth=1.0, alpha=min(1.0, 1.6 * a), zorder=3.5)
        return
    if marker.get("style") == "damage":
        # A restrained damage marker (Pearl Harbor, Dec 2026: "restrained damage markers", no swords for ships
        # hit at their moorings): a red dot with a white rim inside a soft ring
        ax.plot(*inv.transform((cx, cy)), marker="o", markersize=26, markerfacecolor="none", markeredgecolor=red,
                markeredgewidth=2.0, alpha=0.5 * a, zorder=7.4)
        ax.plot(*inv.transform((cx, cy)), marker="o", markersize=12, color=red, markeredgecolor="#FFFFFF",
                markeredgewidth=1.8, alpha=a, zorder=7.5)
        placer.block((cx - 14, cy - 14, cx + 14, cy + 14))
        return
    if marker.get("small"):
        # An earlier fight: a small faint X under everything else, never blocking newer labels
        for sx in (-1, 1):
            ax.plot(*inv.transform(np.array([[cx - 5 * sx, cy - 5], [cx + 5 * sx, cy + 5]])).T, color=red,
                    linewidth=1.8, alpha=a, solid_capstyle="round", zorder=3.5)
        return
    halo = [pe.withStroke(linewidth=4.5, foreground=palette.get("map_halo", palette["parchment_land"]), alpha=a)]
    for sx in (-1, 1):
        blade = np.array([[cx - 10 * sx, cy - 10], [cx + 10 * sx, cy + 10]])
        ax.plot(*inv.transform(blade).T, color=red, linewidth=2.6, alpha=a, solid_capstyle="round", zorder=7.5, path_effects=halo)
        hilt = np.array([[cx - 10 * sx - 4, cy - 10 + 4 * sx], [cx - 10 * sx + 4, cy - 10 - 4 * sx]])
        ax.plot(*inv.transform(hilt).T, color=red, linewidth=2.2, alpha=a, zorder=7.5)
    placer.block((cx - 14, cy - 14, cx + 14, cy + 14))


def place_marker_label(ax, placer, marker, palette):
    """The marker's time label, placed once troops, arrows and captions are on the map; left out if no clear spot."""
    a = float(marker.get("alpha", 1.0))
    label = marker.get("label")
    if not label or a <= 0.01 or marker.get("small"):
        return
    cx, cy = ax.transData.transform(marker["coordinates"])
    txt = ax.text(0, 0, label, fontsize=16, style="italic", color=palette.get("label_ink", palette["loss_battle_red"]), alpha=a, zorder=7.6,
                  **({"family": palette["label_font"]} if "label_font" in palette else {}),
                  path_effects=[pe.withStroke(linewidth=3, foreground=palette.get("map_halo", palette["parchment_land"]), alpha=a)])
    if not placer.place(txt, [((cx + 16, cy), "left", "center"), ((cx - 16, cy), "right", "center"),
                              ((cx, cy - 16), "center", "top"), ((cx, cy + 16), "center", "bottom"),
                              ((cx + 16, cy + 14), "left", "bottom"), ((cx - 16, cy - 14), "right", "top")],
                        key=("marker", tuple(marker["coordinates"]))):
        txt.remove()


def draw_callout(ax, placer, co, palette):
    """Event caption on the map: a small card (bold claim + italic detail) placed clear of everything else,
    with a leader line to the exact place it describes."""
    a = float(co.get("alpha", 1.0))
    inv = ax.transData.inverted()
    px, py = ax.transData.transform(co["coordinates"])
    rend = placer.renderer
    # the title pops in with a small overshoot as the caption arrives (reference Short, 1 Dec 2026)
    from engine.highlight import ease_out_back
    pop = 0.7 + 0.3 * ease_out_back(a)
    title = ax.text(0, 0, co["text"].upper() if "label_font" in palette else co["text"], fontsize=19 * pop,
                    fontweight="semibold" if "label_font" in palette else "bold",
                    **({"family": palette["label_font"]} if "label_font" in palette else {}),
                    color=palette.get("label_ink", palette.get("map_ink", palette["text_ink"])), alpha=a, zorder=9.2,
                    ha="left", va="top")
    detail = ax.text(0, 0, co.get("detail", ""), fontsize=16, style="italic", color=palette.get("map_muted", palette["text_muted"]), alpha=a,
                     zorder=9.2, ha="left", va="top")
    tb, db = title.get_window_extent(rend), detail.get_window_extent(rend)
    pad = 9
    w = max(tb.width, db.width) + 2 * pad
    h = tb.height + (db.height + 4 if co.get("detail") else 0) + 2 * pad

    best, key = None, ("callout", co["text"])
    # The card always sits at least ~70 px from the point it describes, linked by a leader line
    offsets = [(70, 55), (-70 - w, 55), (70, -55 - h), (-70 - w, -55 - h), (-w / 2, 80), (-w / 2, -80 - h)]
    order = list(range(len(offsets)))
    if key in _LABEL_MEMORY:
        order.remove(_LABEL_MEMORY[key])
        order.insert(0, _LABEL_MEMORY[key])
    for idx in order:
        ox, oy = offsets[idx]
        rect = (px + ox, py + oy, px + ox + w, py + oy + h)
        off = rect[0] < 4 or rect[1] < 4 or rect[2] > FW - 4 or rect[3] > FH - 4
        cost = sum(_overlap(rect, o) for o in placer.occupied) + (1e7 if off else 0)
        if best is None or cost < best[0]:
            best = (cost, idx, rect)
        if cost == 0:
            break
    _, idx, (x0, y0, x1, y1) = best
    _LABEL_MEMORY[key] = idx

    # Leader line from the place to the nearest corner of the card, then the card itself
    corner = (x0 if px < x0 else x1 if px > x1 else (x0 + x1) / 2, y0 if py < y0 else y1 if py > y1 else (y0 + y1) / 2)
    ax.plot(*inv.transform(np.array([[px, py], corner])).T, color=palette.get("map_ink", palette["text_ink"]), linewidth=1.1, alpha=a, zorder=9.0)
    ax.plot(*inv.transform((px, py)), marker="o", markersize=5, color=palette.get("map_ink", palette["text_ink"]), alpha=a, zorder=9.0)
    # No frame: the caption is lettered straight onto the map with a soft parchment halo (fewer boxes on screen)
    halo = [pe.withStroke(linewidth=5, foreground=palette.get("map_halo", palette["parchment_land"]), alpha=0.9 * a)]
    title.set_path_effects(halo)
    detail.set_path_effects(halo)
    title.set_position(inv.transform((x0 + pad, y1 - pad)))
    detail.set_position(inv.transform((x0 + pad, y1 - pad - tb.height - 4)))
    placer.block((x0, y0, x1, y1))
    placer.block((min(px, corner[0]) - 4, min(py, corner[1]) - 4, max(px, corner[0]) + 4, max(py, corner[1]) + 4))


def draw_route(ax, route_vec, color, palette, line="#FFFFFF"):
    """Route trail (vector key "route": true): a glowing dashed line along the move that draws itself with the
    arrow and then stays on the map for the rest of the film, so the whole campaign's path builds up."""
    a = float(route_vec.get("alpha", 1.0))
    prog = float(route_vec.get("progress", 1.0))
    if a <= 0.01 or prog <= 0.02:
        return
    route = _arrow_route_px(ax, route_vec["coordinates"], route_vec.get("curve", 0.12))
    part, _ = _cut_polyline(route, prog)
    if len(part) < 2:
        return
    xy = ax.transData.inverted().transform(part)
    glow = to_rgba(color)[:3]
    for lw, al in ((14, 0.12), (7, 0.30)):          # soft glow under the line
        ax.plot(xy[:, 0], xy[:, 1], color=glow, linewidth=lw, alpha=al * a, solid_capstyle="round", zorder=6.2)
    if line != "#FFFFFF":                            # a coloured dashed route: a thin white casing under it
        ax.plot(xy[:, 0], xy[:, 1], color="#FFFFFF", linewidth=6.0, alpha=0.55 * a, linestyle=(0, (3.2, 2.6)),
                dash_capstyle="round", zorder=6.25)
    ax.plot(xy[:, 0], xy[:, 1], color=line, linewidth=2.8 if line == "#FFFFFF" else 4.2, alpha=0.95 * a,
            linestyle=(0, (5, 4)) if line == "#FFFFFF" else (0, (3.2, 2.6)), dash_capstyle="round", zorder=6.3)
    if route_vec.get("live"):                        # the leading point while the move is under way
        ax.plot(*xy[-1], marker="o", markersize=7, color="#FFFFFF", markeredgecolor=glow, markeredgewidth=2,
                alpha=a, zorder=6.4)


def _best_rect(placer, px, py, w, h, offsets, key):
    """Lowest-overlap position for a w x h block among offsets from (px, py); remembered per key so it holds still."""
    best = None
    order = list(range(len(offsets)))
    if key in _LABEL_MEMORY and _LABEL_MEMORY[key] < len(offsets):
        order.remove(_LABEL_MEMORY[key])
        order.insert(0, _LABEL_MEMORY[key])
    for idx in order:
        ox, oy = offsets[idx]
        rect = (px + ox, py + oy, px + ox + w, py + oy + h)
        off = rect[0] < 4 or rect[1] < 4 or rect[2] > FW - 4 or rect[3] > FH - 4
        cost = sum(_overlap(rect, o) for o in placer.occupied) + (1e7 if off else 0)
        if best is None or cost < best[0]:
            best = (cost, idx, rect)
        if cost == 0:
            break
    _LABEL_MEMORY[key] = best[1]
    return best[2], best[0]


def _fmt_coord(lon, lat, approx=False):
    lon = lon - 360.0 if lon > 180.0 else lon            # Pacific films (meta "lon360") keep longitudes in 0..360
    s = f"{abs(lat):.2f}° {'N' if lat >= 0 else 'S'}  ·  {abs(lon):.2f}° {'E' if lon >= 0 else 'W'}"
    return ("approx. " + s) if approx else s


def draw_stamp(ax, placer, stamp, palette):
    """Location stamp (beat key "stamp": {name, coordinates, detail?, approx?}): a pin with a ring that opens as
    the camera lands, the place name in bold capitals with a red rule drawing under it, and its latitude and
    longitude (two decimals, about 1 km; "approx." for places placed approximately)."""
    a = float(stamp.get("alpha", 1.0))
    if a <= 0.01:
        return
    inv = ax.transData.inverted()
    px, py = ax.transData.transform(stamp["coordinates"])
    if not (0 <= px <= FW and 0 <= py <= FH):
        return
    red = palette.get("loss_battle_red", "#C83E3B")
    ink = palette.get("label_ink", palette.get("map_ink", palette["text_ink"]))
    fam = {"family": palette["label_font"]} if "label_font" in palette else {}
    shadow = palette.get("label_shadow") or [pe.withStroke(linewidth=4, foreground=palette.get("map_halo", palette["parchment_land"]))]
    # pin: a ring that opens as the stamp lands, a solid dot
    ax.plot(*inv.transform((px, py)), marker="o", markersize=10 + 16 * a, markerfacecolor="none", markeredgecolor=red,
            markeredgewidth=2.0, alpha=0.55 * a, zorder=9.3)
    # the dot pops in with a small overshoot (ease-out-back), as in the reference Short of 1 Dec 2026
    from engine.highlight import ease_out_back
    ax.plot(*inv.transform((px, py)), marker="o", markersize=9 * max(0.0, ease_out_back(a)), color=red,
            markeredgecolor="#FFFFFF", markeredgewidth=2.0, alpha=min(1.0, a * 2), zorder=9.4)
    rend = placer.renderer
    name = ax.text(0, 0, stamp["name"].upper(), fontsize=26 * (0.7 + 0.3 * ease_out_back(a)), fontweight="bold", color=ink, alpha=a, zorder=9.4,
                   ha="left", va="top", path_effects=shadow, **fam)
    sub = _fmt_coord(*stamp["coordinates"], approx=stamp.get("approx", False))
    if stamp.get("detail"):
        sub = f"{stamp['detail']}   {sub}"
    coord = ax.text(0, 0, sub, fontsize=16, color=ink, alpha=0.88 * a, zorder=9.4, ha="left", va="top",
                    path_effects=shadow, **fam)
    nb, cb = name.get_window_extent(rend), coord.get_window_extent(rend)
    w, h = max(nb.width, cb.width) + 4, nb.height + cb.height + 14
    offsets = [(34, 26), (-34 - w, 26), (34, -26 - h), (-34 - w, -26 - h), (-w / 2, 40), (-w / 2, -40 - h)]
    (x0, y0, x1, y1), _ = _best_rect(placer, px, py, w, h, offsets, ("stamp", stamp["name"]))
    name.set_position(inv.transform((x0, y1)))
    rule_y = y1 - nb.height - 5
    coord.set_position(inv.transform((x0, rule_y - 6)))
    ax.plot(*inv.transform(np.array([[x0, rule_y], [x0 + (w - 4) * min(1.0, a * 1.25), rule_y]])).T, color=red,
            linewidth=2.2, alpha=a, solid_capstyle="butt", zorder=9.4)
    corner = (x0 if px < x0 else x1, y0 if py < y0 else y1)
    ax.plot(*inv.transform(np.array([[px, py], corner])).T, color=ink, linewidth=1.0, alpha=0.8 * a, zorder=9.3)
    placer.block((x0, y0, x1, y1))
    placer.block((px - 14, py - 14, px + 14, py + 14))


AMBER = "#E8A33C"


def draw_dead_ground(ax, gis_dir, alpha):
    """Dead ground (beat "dead_ground": true): slope the crest cannot see, computed from the elevation data
    (engine/terrain_sight.py), as amber hatching with a soft amber wash."""
    from engine import terrain_sight
    dg = terrain_sight.cached(gis_dir, "dead", lambda: terrain_sight.load_dead_ground(gis_dir))
    if dg is None or alpha <= 0.01:
        return
    m = dg["dead"].astype(float)
    ax.contourf(dg["lons"], dg["lats"], m, levels=[0.5, 1.5], colors=[AMBER], alpha=0.30 * alpha, zorder=0.9)
    cs = ax.contourf(dg["lons"], dg["lats"], m, levels=[0.5, 1.5], colors="none", hatches=["////"], zorder=0.91)
    for coll in (cs.collections if hasattr(cs, "collections") else [cs]):
        coll.set_edgecolor(to_rgba(AMBER, 0.85 * alpha))
        coll.set_linewidth(0.0)


def draw_profile_card(hud, fit, gis_dir, prof, alpha, palette, card_box, sans):
    """Ridge profile panel (beat "profile": {from, to, label, stage}): the real ground across the ridge, the
    actual crest with the top trenches, the military crest, the base rifle pits and, at stage "dead", the
    crest's line of sight and the stretches of slope hidden from the crest (amber)."""
    from engine import terrain_sight
    key = ("profile", tuple(prof["from"]), tuple(prof["to"]))
    p = terrain_sight.cached(gis_dir, key, lambda: terrain_sight.profile(gis_dir, prof["from"], prof["to"]))
    x0, y0, x1, y1 = tuple(v * VS for v in (30, 500, 690, 820)) if VERTICAL else (30, 150, 690, 470)
    card_box(x0, y0, x1, y1, alpha=alpha)
    ink, muted = palette["text_ink"], palette["text_muted"]
    fit.text(x0 + 22, y1 - 18, prof.get("label", "Across the ridge").upper(), x1 - x0 - 44, 17, 13, va="top",
             color=ink, alpha=alpha, fontweight="semibold", **sans)
    d, z = p["d"], p["z"]
    zf = float(z[p["foot"]])
    gx0, gx1, gy0, gy1 = x0 + 24, x1 - 24, y0 + 58, y1 - 100
    sx = (gx1 - gx0) / d[-1]
    sy = (gy1 - gy0) / max(1.0, float(z.max()) - zf + 8)
    exag = sy / sx
    X, Y = gx0 + d * sx, gy0 + (z - zf) * sy
    Y = np.maximum(Y, gy0 - 6)
    hud.fill_between(X, gy0 - 8, Y, color=to_rgba("#3B4352", 0.95 * alpha), zorder=1, linewidth=0)
    hud.plot(X, Y, color=to_rgba("#D9E2EE", alpha), linewidth=2.0, zorder=2)
    ic, im = p["crest"], p["military"]
    red = palette.get("loss_battle_red", "#C83E3B")
    lab = dict(fontsize=16, color=ink, alpha=alpha, zorder=4, **sans)   # 22 px: the "secondary" level
    if prof.get("stage") == "dead":
        hid = p["hidden"]
        runs = np.split(np.arange(len(hid)), np.where(np.diff(hid.astype(int)) != 0)[0] + 1)
        for r in runs:
            if len(r) > 1 and hid[r[0]]:
                hud.plot(X[r], Y[r], color=to_rgba(AMBER, alpha), linewidth=6, solid_capstyle="round", zorder=3)
        if p["tangent"] is not None:
            ex, ey = X[ic], Y[ic] + p["eye"] * sy
            tx, ty = X[p["tangent"]], Y[p["tangent"]]
            k = (ey - ty) / max(1.0, ex - tx)
            lx = gx0 + 30
            hud.plot([ex, lx], [ey, ey - k * (ex - lx)], color=to_rgba(red, alpha), linewidth=1.6,
                     linestyle=(0, (6, 3)), zorder=3.5)
        hud.text(gx0 + 4, gy0 + (gy1 - gy0) * 0.62, "HIDDEN FROM\nTHE CREST", ha="left", va="center", linespacing=1.05,
                 **dict(lab, color=AMBER))
    # base rifle pits, military crest, actual crest with the top trenches
    ib = int(np.argmin(np.abs(d - (d[ic] - 380.0))))
    hud.plot([X[ib]], [Y[ib] + 3], marker="s", markersize=8, color=to_rgba(red, alpha), zorder=4)
    hud.text(X[ib], Y[ib] + 16, "BASE RIFLE PITS", ha="center", va="bottom", **lab)
    if im is not None:
        hud.plot([X[im], X[im]], [Y[im] - 4, Y[im] + 40], color=to_rgba("#9FD0FF", alpha), linewidth=1.6,
                 linestyle=(0, (3, 3)), zorder=3.6)
        hud.text(X[im] - 16, Y[im] + 30, "MILITARY CREST", ha="right", va="bottom", **dict(lab, color="#9FD0FF"))
    hud.plot([X[ic]], [Y[ic] + 4], marker="s", markersize=10, color=to_rgba(red, alpha), zorder=4)
    hud.text(X[ic] + 10, Y[ic] + 8, "TOP TRENCHES\nON THE ACTUAL CREST", ha="left", va="bottom", linespacing=1.05, **lab)
    rise_ft = (float(z[ic]) - zf) * 3.281
    hud.text(x1 - 24, y0 + 18, f"about {int(round(rise_ft / 10.0) * 10)} ft  ·  heights ×{exag:.0f}  ·  modern terrain",
             ha="right", va="bottom", fontsize=13, color=muted, alpha=alpha, zorder=4, **sans)


def draw_roads(ax, story, palette):
    """Main (paved) roads as a cased double line; tracks and lanes dashed."""
    for road in story.get("roads", []):
        pts = np.array(road["coordinates"])
        if road.get("style") == "main":
            ax.plot(pts[:, 0], pts[:, 1], color=palette.get("road_casing", "#7D7262"), linewidth=4.2,
                    solid_capstyle="round", solid_joinstyle="round", zorder=2)
            ax.plot(pts[:, 0], pts[:, 1], color=palette.get("road_fill", "#F3EBD3"), linewidth=2.0,
                    solid_capstyle="round", solid_joinstyle="round", zorder=2.1)
        elif road.get("style") == "border":
            # a de facto frontier (e.g. the Line of Control): dashed off-white over a soft dark halo
            ax.plot(pts[:, 0], pts[:, 1], color="#101418", alpha=0.45, linewidth=4.0,
                    solid_capstyle="round", solid_joinstyle="round", zorder=2)
            ax.plot(pts[:, 0], pts[:, 1], color="#F5F3EE", alpha=0.9, linestyle=(0, (6, 3.5)), linewidth=1.8, zorder=2.1)
        else:
            ax.plot(pts[:, 0], pts[:, 1], color=palette["road_stroke"], linestyle=(0, (5, 4)), linewidth=1.6, zorder=2)


class BaseMosaic:
    """The film's unchanging map layers (terrain, woods, water, roads) drawn once as one large image at the
    scale of the closest camera view; every frame just cuts out and resizes its view instead of redrawing."""

    def __init__(self, png, meta):
        img = Image.open(png).convert("RGB")
        self.levels = [img]
        for _ in range(3):                         # half-size copies so wide views downscale cleanly
            img = img.reduce(2)
            self.levels.append(img)
        self.bbox = meta["bbox"]
        self.style_view = meta["style_view"]

    def view_image(self, view):
        x0e, y0e, x1e, y1e = self.bbox
        full_w, full_h = self.levels[0].size
        sx = (view[2] - view[0]) / (x1e - x0e) * full_w / FW
        level = int(min(len(self.levels) - 1, max(0, math.floor(math.log2(max(sx, 1.0))))))
        img = self.levels[level]
        w, h = img.size
        box_px = ((view[0] - x0e) / (x1e - x0e) * w, (y1e - view[3]) / (y1e - y0e) * h,
                  (view[2] - x0e) / (x1e - x0e) * w, (y1e - view[1]) / (y1e - y0e) * h)
        return img.resize((FW, FH), resample=Image.BICUBIC, box=box_px)


_MOSAICS = {}


def load_base_mosaic(path):
    if path not in _MOSAICS:
        with open(path + ".json", "r", encoding="utf-8") as f:
            _MOSAICS[path] = BaseMosaic(path, json.load(f))
    return _MOSAICS[path]


def build_base_mosaic(story, palette, gis_dir, out_png, views, max_px=9000):
    """Draws the base mosaic covering every view in `views` (fitted bboxes) at the scale of the smallest one.
    Skips the work when an identical mosaic (same views, roads, palette and map data) already exists."""
    extent = [min(v[0] for v in views), min(v[1] for v in views), max(v[2] for v in views), max(v[3] for v in views)]
    smallest = min(views, key=lambda v: v[2] - v[0])
    ppd_x = FW / (smallest[2] - smallest[0])
    ppd_y = FH / (smallest[3] - smallest[1])
    w, h = (extent[2] - extent[0]) * ppd_x, (extent[3] - extent[1]) * ppd_y
    shrink = min(1.0, max_px / max(w, h))
    w, h = int(round(w * shrink)), int(round(h * shrink))
    data_files = sorted(os.path.join(gis_dir, f) for f in os.listdir(gis_dir)) if os.path.isdir(gis_dir) else []
    key = json.dumps([extent, smallest, story.get("roads", []), palette, w, h,
                      [(os.path.basename(f), os.path.getmtime(f)) for f in data_files]], sort_keys=True)
    meta = {"bbox": extent, "style_view": smallest, "key": key}
    if os.path.exists(out_png) and os.path.exists(out_png + ".json"):
        with open(out_png + ".json", "r", encoding="utf-8") as f:
            if json.load(f).get("key") == key:
                return
    # If the mosaic had to be capped in size, a lower dpi shrinks line widths (in points) by the same factor
    dpi = 100.0 * shrink
    fig = plt.figure(figsize=(w / dpi, h / dpi), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(extent[0], extent[2])
    ax.set_ylim(extent[1], extent[3])
    ax.axis("off")
    gis = load_gis(gis_dir)
    gis["sat_grade"] = story["meta"].get("satellite_grade", "dark")
    gis["sentinel_prefer"] = bool(story["meta"].get("sentinel_prefer"))
    draw_base_geometry(ax, extent, palette, gis, style_view=smallest)
    draw_roads(ax, story, palette)
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    fig.savefig(out_png, dpi=dpi, pil_kwargs={"compress_level": 1})
    plt.close(fig)
    with open(out_png + ".json", "w", encoding="utf-8") as f:
        json.dump(meta, f)
    print(f"[Base map] Drew the film's base map once: {w}x{h} px")


_TERRITORY = {}


def territory_for(story, gis_dir):
    """The film's Territory (engine/territory.py), loaded once per worker; None when the story has no meta.territory."""
    if not story["meta"].get("territory") or not gis_dir:
        return None
    if gis_dir not in _TERRITORY:
        from engine.territory import Territory
        _TERRITORY[gis_dir] = Territory(story, gis_dir)
    return _TERRITORY[gis_dir]


def draw_territory_key(hud, fit, story, beat, terr, y_cursor, palette, ink, muted, sans):
    """Clock-card legend rows for territory mode: what each shade means (secondary level, 24 px on the phone scale)."""
    cfg = story["meta"]["territory"]
    rows = [(palette.get("territory_color", "#F0473E"), 0.55, cfg.get("held_label", "Russian-held")),
            (palette.get("territory_deep", "#5E0F0C"), 0.85, cfg.get("prewar_label", "Held before 24 Feb 2022")),
            (palette.get("territory_retaken", "#5B8FE8"), 0.5, cfg.get("retaken_label", "Retaken by Ukraine"))]
    for col, a, name in rows:
        hud.add_patch(Rectangle((44, y_cursor - 9), 22, 18, facecolor=to_rgba(col, a), edgecolor=to_rgba("#FFFFFF", 0.55), linewidth=0.8))
        fit.text(78, y_cursor, name, 320, 17, 16, color=ink, va="center", **sans)
        y_cursor -= 31
    hud.plot([44, 66], [y_cursor, y_cursor], color=palette.get("front_color", "#FF5A4E"), linewidth=2.6,
             path_effects=[pe.Stroke(linewidth=4.6, foreground="#2A0A08", alpha=0.65), pe.Normal()])
    fit.text(78, y_cursor, "Front line", 320, 17, 16, color=ink, va="center", **sans)
    return y_cursor - 31


def draw_territory_panel(hud, fit, story, beat, terr, card_box, palette, ink, muted, sans, sans_b):
    """Bottom-right: share of Ukraine held by Russia over the whole war, drawn up to the clock, with the current value
    (primary level, 36 px) under its label (secondary, 22 px)."""
    import datetime as _dtm
    when = beat.get("_when") or beat.get("_dt")
    cfg = story["meta"]["territory"]
    card_box(1454, 22, 1896, 236)
    fit.text(1474, 222, cfg.get("panel_label", "Russian-held share of Ukraine"), 402, 16, 14, color=muted, ha="left", va="top", **sans_b)
    if not hasattr(terr, "_series"):
        terr._series = terr.series(step=3)
    ser = terr._series
    t0, t1 = _dtm.date.fromisoformat(cfg.get("start", "2022-02-24")), ser[-1][0]
    ser = [(d, v) for d, v in ser if d >= t0]
    span = max(1, (t1 - t0).days)
    x0, x1, y0, y1 = 1474, 1876, 64, 150
    vmax = max(v for _, v in ser) * 1.05
    X = lambda d: x0 + (x1 - x0) * (d - t0).days / span
    Y = lambda v: y0 + (y1 - y0) * v / vmax
    hud.plot([X(d) for d, _ in ser], [Y(v) for _, v in ser], color=to_rgba(muted, 0.35), linewidth=1.4)
    now = when.date() if hasattr(when, "date") else when
    cur = terr.share(when) if when else None
    done = [(d, v) for d, v in ser if d <= now] if now else []
    if done and cur is not None:
        xs, ys = [X(d) for d, _ in done], [Y(v) for _, v in done]
        xs.append(min(x1, X(now)))
        ys.append(Y(cur))
        hud.fill_between(xs, [y0] * len(xs), ys, color=to_rgba(palette.get("territory_color", "#F0473E"), 0.35), linewidth=0)
        hud.plot(xs, ys, color=palette.get("front_color", "#FF5A4E"), linewidth=2.4)
        hud.plot([xs[-1]], [ys[-1]], marker="o", markersize=8, color=palette.get("front_color", "#FF5A4E"),
                 markeredgecolor="#FFFFFF", markeredgewidth=1.4)
    if cur is not None:
        # beat key "share_floor": round the shown share down, where the narration quotes the sources' lower figure
        pct = int(cur * 100) if beat.get("share_floor") else round(cur * 100)
        fit.text(1474, 196, f"about {pct:.0f}%", 200, 26, 22, color=ink, ha="left", va="top", **sans_b)
        fit.text(1876, 186, cfg.get("panel_unit", "of the country"), 190, 16, 14, color=muted, ha="right", va="top", **sans)
    hud.plot([x0, x1], [y0, y0], color=to_rgba(muted, 0.6), linewidth=0.8)
    for yr in range(t0.year + 1, t1.year + 1):
        d = _dtm.date(yr, 1, 1)
        hud.plot([X(d), X(d)], [y0, y0 - 5], color=to_rgba(muted, 0.8), linewidth=0.8)
        hud.text(X(d), y0 - 8, str(yr), fontsize=14, color=muted, ha="center", va="top", **sans)


def render_beat_frame(story, beat, palette, out_png, progress=1.0, gis_dir=None, hud_png=None, base=None):
    fig = plt.figure(figsize=(FW / 100, FH / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])

    # Widen the camera box so ground distances are true on screen (no east-west stretching)
    view = fit_aspect(beat.get("camera_bbox", story["meta"]["master_bbox"]))
    min_lon, min_lat, max_lon, max_lat = view
    dx = max_lon - min_lon
    dy = max_lat - min_lat
    ax.set_xlim(min_lon, max_lon)
    ax.set_ylim(min_lat, max_lat)
    ax.axis("off")

    # LAYER 1: Real base relief (sea/land, hillshade, contours, woods, lakes, rivers)
    gis = load_gis(gis_dir)
    if gis.get("sat_path"):
        gis["sat_grade"] = story["meta"].get("satellite_grade", "dark")
        gis["sentinel_prefer"] = bool(story["meta"].get("sentinel_prefer"))
        palette = satellite_palette(palette)
        palette.update(story["meta"].get("palette", {}))       # per-film colour overrides (e.g. army colours)
        if story["meta"].get("fig_scale"):
            palette["fig_scale"] = story["meta"]["fig_scale"]
    keep_clear = [t["coordinates"] for t in story.get("settlements", [])] + [c["coordinates"] for c in beat.get("corps", [])]
    obstacles_px = [((x - min_lon) / dx * FW, (y - min_lat) / dy * FH) for x, y in keep_clear]
    CHART = story["meta"].get("map_style") == "chart"
    if CHART:
        # Drawn sea chart with a coast that changes through time (engine/chart.py; Siege of Tyre, Dec 2026)
        from engine import chart as _chart
        palette = satellite_palette(palette)               # light lettering on the dark chart sea
        palette.update(story["meta"].get("palette", {}))
        _chart.draw_chart(ax, view, beat, story, gis_dir, palette, gis)
        river_labels = []
    elif base is None:
        river_labels = draw_base_relief(ax, view, palette, gis, obstacles_px)
    else:
        # Terrain, water and roads come from the pre-drawn base map; only river names are drawn per frame
        river_labels = draw_river_labels(ax, view, palette, gis, obstacles_px, style_view=base.style_view)

    # Scene grade (beat key "grade" = {"warm": 0-1, "dark": 0-1}, eased between scenes): a low-sun warm wash
    # and a darkening as smoke builds, over the base map only; fires, ships, aircraft and labels stay bright
    gr = beat.get("_grade") or beat.get("grade") or {}
    if float(gr.get("warm", 0.0)) > 0.005:
        ax.add_patch(Rectangle((min_lon, min_lat), dx, dy, facecolor="#FFA347", edgecolor="none",
                               alpha=0.16 * float(gr["warm"]), zorder=0.92))
    if float(gr.get("dark", 0.0)) > 0.005:
        ax.add_patch(Rectangle((min_lon, min_lat), dx, dy, facecolor="#0B0907", edgecolor="none",
                               alpha=0.55 * float(gr["dark"]), zorder=0.93))
    if float(gr.get("cool", 0.0)) > 0.005:          # the cool slate wash of the background chapters
        ax.add_patch(Rectangle((min_lon, min_lat), dx, dy, facecolor="#24323F", edgecolor="none",
                               alpha=0.30 * float(gr["cool"]), zorder=0.925))

    # Collision-free label placement: HUD cards, scale bar/credits and river names are already taken
    profile_on = beat.get("profile") and beat.get("profile_alpha", 1.0) > 0.05
    # Clean explainer look (meta.hud "clean", engine/explainer.py; owner direction 11 Dec 2026): no permanent
    # cards; only the hero date band at the top, the date chip and the caption band are kept clear
    CLEAN = story["meta"].get("hud") == "clean"
    if CLEAN and not VERTICAL:
        placer = LabelPlacer(fig, ax, [(0, 0, FW, 140), (480, 860, 1440, FH), (0, FH - 90, 720, FH)])
    elif VERTICAL:
        placer = LabelPlacer(fig, ax, VERTICAL_KEEP_OUT + ([tuple(v * VS for v in (20, 490, 700, 830))] if profile_on else []))
    else:
        placer = LabelPlacer(fig, ax, HUD_KEEP_OUT + [(30, 40, 240, 72), (0, 0, 840, 18)]
                             + ([(20, 140, 700, 480)] if profile_on else []))
    # Archival photo cards (engine/cards.py) take their place first, so map labels keep clear of them
    from engine import cards as _cards
    photo_items = []
    plist = _cards.photos_of(beat)
    pa_all = float(beat.get("card_alpha", 1.0))
    if plist and pa_all > 0.01:
        mv = float(beat.get("_move", 1.0))
        for k, (pp, (wa, wb)) in enumerate(zip(plist, _cards.photo_windows(len(plist)))):
            fade_in = 1.0 if k == 0 else _cards._ramp(mv, wa - 0.03, wa + 0.03)
            fade_out = 1.0 if k == len(plist) - 1 else 1.0 - _cards._ramp(mv, wb - 0.03, wb + 0.03)
            a_k = pa_all * fade_in * fade_out
            if a_k <= 0.01 or not os.path.exists(pp.get("img", "")):
                continue
            pp = dict(pp)
            rect = _cards.photo_rect(pp, FW, FH)
            if VERTICAL:        # Shorts: a half-width card just above the captions, clear of the clock and buttons
                pp["width"] = 540 * VS * 1920.0 / FW
                w_, h_ = _cards.photo_size(pp, FW)
                x0_ = 40 * VS if pp.get("side") == "left" else 930 * VS - w_
                rect = (x0_, 500 * VS, x0_ + w_, 500 * VS + h_)
            if pp.get("anchor"):
                axx, axy = ax.transData.transform(pp["anchor"])
                if 40 <= axx <= FW - 40 and 40 <= axy <= FH - 40:
                    w_, h_ = rect[2] - rect[0], rect[3] - rect[1]
                    offs = [(dx_, dy_) for dist in (90, 180) for dx_, dy_ in
                            ((dist, -h_ / 2), (-dist - w_, -h_ / 2), (dist, 30), (-dist - w_, 30),
                             (dist, -30 - h_), (-dist - w_, -30 - h_))]
                    (rx0, ry0, _, _), _ = _best_rect(placer, axx, axy, w_, h_, offs, ("photo", pp.get("img", "")))
                    rect = (rx0, ry0, rx0 + w_, ry0 + h_)
                    pp["_anchor_px"] = (axx, axy)
            placer.block(rect)
            photo_items.append((pp, rect, a_k, mv))
    for txt in river_labels:
        r = placer._extent(txt)
        if any(_overlap(r, h) > 0 for h in (VERTICAL_KEEP_OUT if VERTICAL else HUD_KEEP_OUT)):
            txt.remove()
        else:
            placer.block(r)
    to_px = ax.transData.transform

    # LAYER 2: Historical Roads & Settlement dots (names are placed after the units, around them)
    if base is None:
        draw_roads(ax, story, palette)

    # Territory mode (meta.territory): the ground held at this moment, its front line, ground retaken
    terr = territory_for(story, gis_dir)
    when = beat.get("_when") or beat.get("_dt")
    if terr is not None and when is not None:
        from engine.territory import draw_territory
        draw_territory(ax, terr, view, when, palette, px_w=FW, alpha=float(beat.get("territory_alpha", 1.0)))
        if not VERTICAL:
            placer.block((1454, 22, 1896, 236))         # the taller territory panel bottom-right

    # Country / area highlight: border draws on with a glow, then a soft fill (engine/highlight.py)
    if beat.get("highlights"):
        from engine.highlight import draw_highlight
        for hl in beat["highlights"]:
            draw_highlight(ax, hl, palette, gis_dir)
    # Glowing line traces: a named river, border or front line draws itself on (engine/trace.py)
    if beat.get("traces"):
        from engine.trace import draw_trace
        for tr in beat["traces"]:
            draw_trace(ax, tr, palette, gis_dir, frame_seed=beat.get("_frame_seed", 0.0))

    if beat.get("cues"):
        from engine import explainer as _ex
        _ex.draw_map_layer(ax, beat, view, palette, gis_dir)

    # A place named by a caption card right now does not also show its static name next to it
    captioned = [c["coordinates"] for c in beat.get("callouts", []) if c.get("alpha", 1.0) > 0.05]
    if beat.get("stamp") and beat.get("stamp_alpha", 1.0) > 0.05:
        captioned.append(beat["stamp"]["coordinates"])          # the stamp names the place itself
    named_by_caption = lambda xy: any(abs(xy[0] - c[0]) < 0.003 and abs(xy[1] - c[1]) < 0.002 for c in captioned)
    towns = []
    for town in ([] if CLEAN else story.get("settlements", [])):
        tx, ty = town["coordinates"]
        if town.get("max_view") and dx > town["max_view"]:
            continue                      # small towns appear only on close views (settlement key "max_view", degrees)
        if min_lon <= tx <= max_lon and min_lat <= ty <= max_lat:
            ax.plot(tx, ty, marker="o", markersize=6, color=palette.get("town_dot", "#2E2A25"), markeredgecolor=palette.get("map_halo", palette["parchment_land"]),
                    markeredgewidth=1.2, zorder=4)
            px, py = to_px((tx, ty))
            placer.block((px - 5, py - 5, px + 5, py + 5))
            if not named_by_caption(town["coordinates"]):
                towns.append((town, px, py))

    # Map memory: fallen figures left on the ground where they fell, battle markers that stay once reached
    trail = beat.get("trail", [])
    if trail:
        # Small, soft and without an outline: the fallen stay on the ground as a quiet memory of the fight
        # rather than a scatter of bright boxes competing with the living formations.
        fw, fh = dx / FW * FIG_W * FIG_SCALE * 0.55, dy / FH * FIG_H * FIG_SCALE * 0.55
        for kind, colour in (("battle", palette.get("fallen_color", "#C83E3B")), ("sick", "#D98A3C")):
            spots_k = [(d["x"] - fw / 2, d["y"]) for d in trail if d["kind"] == kind]
            path = soldier_path(spots_k, FALLEN, fw, fh)
            if path is not None:
                ax.add_artist(PathPatch(path, facecolor=colour, edgecolor="none", alpha=palette.get("fallen_alpha", 0.55), zorder=5.5))
        for d in trail:
            qx, qy = to_px((d["x"], d["y"]))
            placer.block((qx - 12, qy - 2, qx + 12, qy + 10))
    faction_colors = {
        "primary": palette["faction_primary_navy"],
        "secondary": palette["faction_secondary_crimson"],
        "tertiary": palette["faction_tertiary_slate"]
    }
    # Route trails (vector key "route"): the campaign's path so far, drawn under armies and arrows
    for rv in beat.get("routes", []):
        if len(rv.get("coordinates", [])) >= 2:
            draw_route(ax, rv, faction_colors.get(rv.get("faction", "primary"), "#283868"), palette)
    if gis_dir and beat.get("dead_alpha", 0.0) > 0.01:
        draw_dead_ground(ax, gis_dir, float(beat["dead_alpha"]))
    for m in beat.get("markers", []):
        draw_battle_marker(ax, placer, m, palette)

    # LAYER 3: Fixed-Scale Corps Unit Grids
    grids = []
    for corps in beat.get("corps", []):
        cx, cy = corps["coordinates"]
        f_col = faction_colors.get(corps.get("faction", "primary"), palette["faction_primary_navy"])
        area = draw_unit_matrix(
            ax, cx, cy,
            corps.get("active_squares", 0),
            corps.get("garrison_squares", 0),
            corps.get("lost_sickness_squares", 0),
            corps.get("lost_battle_squares", 0),
            f_col, dx, dy, opacity=corps.get("opacity", 1.0),
            edge_color=palette.get("unit_edge", palette.get("figure_edge", palette["parchment_land"])),
            fallen_color=palette.get("fallen_color", "#C83E3B"), fig_scale=palette.get("fig_scale", 1.0),
            plate=palette.get("unit_plate"), edge_w=palette.get("unit_edge_w", palette.get("figure_edge_w", 0.5)),
            squares=corps.get("squares", 0.0), rout=corps.get("rout_amount", 0.0), seed=corps["id"]
        )
        if area is None or corps.get("opacity", 1.0) < 0.05:
            continue
        x0, y0 = to_px(area[:2])
        x1, y1 = to_px(area[2:])
        rect = (x0 - 6, y0 - 6, x1 + 6, y1 + 6)      # labels keep a clear margin from the figures
        for other, o_rect in grids:
            if _overlap(rect, o_rect) > 0:
                print(f"[Layout QA] Unit grids overlap: {corps['label']} and {other['label']}")
        if any(_overlap(rect, h) > 0 for h in HUD_KEEP_OUT):
            print(f"[Layout QA] Unit grid hidden behind a HUD card: {corps['label']} (widen camera_bbox)")
        grids.append((corps, rect))
        placer.block(rect)

    # LAYER 4: Tactical Attack/March Vectors (grow with `progress` while the troops move, caption fades in)
    for vec in beat.get("vectors", []):
        v_col = faction_colors.get(vec.get("faction", "primary"), "#283868")
        if float(vec.get("alpha", 1.0)) < 0.01:          # faded out after its `until` word (engine/explainer.py)
            continue
        if len(vec["coordinates"]) >= 2 and vec.get("dashed"):
            # an uncertain route (vector key "dashed": true; Thermopylae, the mountain path): a dashed line in the
            # army colour that draws itself on, no bold arrow, its caption beside it
            draw_route(ax, dict(vec, live=float(vec.get("progress", 1.0)) < 0.999), v_col, palette, line=v_col)
            if vec.get("label") and float(vec.get("progress", 1.0)) > 0.3:
                route = _arrow_route_px(ax, vec["coordinates"], vec.get("curve", 0.12))
                mid = route[len(route) // 2]
                ax.text(*ax.transData.inverted().transform(mid + np.array([0, 34])), vec["label"],
                        fontsize=26 / 1.39, color=palette.get("label_ink", "#F5F3EE"), ha="center", va="bottom",
                        fontweight="semibold", family=palette.get("label_font", SANS_FONTS), alpha=float(vec.get("alpha", 1.0)) * min(1.0, (float(vec.get("progress", 1.0)) - 0.3) / 0.3),
                        path_effects=palette.get("label_shadow"), zorder=7.9)
            for qx, qy in _arrow_route_px(ax, vec["coordinates"], vec.get("curve", 0.12))[::4]:
                placer.block((qx - 7, qy - 7, qx + 7, qy + 7))
        elif len(vec["coordinates"]) >= 2:
            draw_arrow(ax, placer, vec, v_col, palette)

    # Parachute drops (beat key "drops"): canopies open over scattered spots and leave dots where sticks landed
    if beat.get("drops"):
        from engine.war_icons import draw_drops
        draw_drops(ax, beat["drops"], faction_colors, palette)

    # Placed war symbols (beat key "icons": ships in a strait, a blockade line, a tank column)
    if beat.get("icons"):
        from engine.war_icons import draw_beat_icons
        draw_beat_icons(ax, beat["icons"], faction_colors, palette)
        for ic in beat["icons"]:
            qx, qy = to_px(ic["coordinates"])
            placer.block((qx - 24, qy - 14, qx + 24, qy + 14))

    # Ancient formations that move on the narrator's words (engine/squads.py; Thermopylae)
    if beat.get("squads"):
        from engine.squads import draw_squads
        draw_squads(ax, beat["squads"], faction_colors, palette, placer)

    # Living motion (engine/motion_fx.py): fires and smoke, artillery, flak, aircraft formations and attacks
    if beat.get("fires") or beat.get("guns") or beat.get("flak") or beat.get("flights"):
        from engine import motion_fx as _mfx
        # a fire is drawn at a fixed pixel size, so on views much wider than its harbor it would read as a huge
        # blast: fires fade out between 1.5 and 3 degrees of view width (Pearl Harbor, the Pacific-wide scenes)
        far = min(1.0, max(0.0, (3.0 - (view[2] - view[0])) / 1.5))
        if far > 0.01:
            _mfx.draw_fires(ax, [dict(f, alpha=float(f.get("alpha", 1.0)) * far) for f in beat.get("fires", [])]
                            if far < 1.0 else beat.get("fires", []), palette)
        _mfx.draw_guns(ax, beat.get("guns", []), faction_colors, palette)
        _mfx.draw_flak(ax, beat.get("flak", []), palette)
        _mfx.draw_flights(ax, beat.get("flights", []), faction_colors, palette)
        for f in beat.get("fires", []):
            qx, qy = to_px(f["coordinates"])
            placer.block((qx - 30, qy - 30, qx + 30, qy + 30))

    # Event captions on the map, each in a small card linked to its place by a leader line
    stamp_xy = beat["stamp"]["coordinates"] if beat.get("stamp") and beat.get("stamp_alpha", 1.0) > 0.05 else None
    for co in beat.get("callouts", []):
        if stamp_xy and abs(co["coordinates"][0] - stamp_xy[0]) < 0.003 and abs(co["coordinates"][1] - stamp_xy[1]) < 0.003:
            continue                      # the location stamp names this place; no second caption on it
        if co.get("alpha", 1.0) > 0.01:
            draw_callout(ax, placer, co, palette)
    if beat.get("stamp"):
        draw_stamp(ax, placer, dict(beat["stamp"], alpha=beat.get("stamp_alpha", 1.0)), palette)
    for m in beat.get("markers", []):
        place_marker_label(ax, placer, m, palette)

    # Labels: town names first claim a spot right beside their dot; corps names then hug their grid
    # (below, above, then beside); any town still unplaced takes the best remaining spot further out
    town_texts = []
    for town, px, py in towns:
        major = town.get("major", False)
        if "label_font" in palette:
            txt = ax.text(0, 0, town["name"].upper() if major else town["name"], fontsize=19 if major else 16,
                          fontweight="semibold" if major else "normal", family=palette["label_font"],
                          color=palette["label_ink"], zorder=5, path_effects=palette["label_shadow"])
        else:
            txt = ax.text(0, 0, town["name"], fontsize=20 if major else 15, fontweight="bold" if major else "normal",
                          color=palette.get("map_ink", "#2E2A25"), zorder=5,
                          path_effects=[pe.withStroke(linewidth=3, foreground=palette.get("map_halo", palette["parchment_land"]))])
        spots = []
        if "label_offset" in town:
            ox, oy = town["label_offset"]
            spots.append((to_px((town["coordinates"][0] + ox, town["coordinates"][1] + oy)), "center", "bottom"))
        for gap in (8, 30):
            spots += [((px, py + gap), "center", "bottom"), ((px + gap + 1, py), "left", "center"),
                      ((px - gap - 1, py), "right", "center"), ((px, py - gap), "center", "top"),
                      ((px + gap - 1, py + gap - 1), "left", "bottom"), ((px - gap + 1, py + gap - 1), "right", "bottom"),
                      ((px + gap - 1, py - gap + 1), "left", "top"), ((px - gap + 1, py - gap + 1), "right", "top")]
        placed = placer.place(txt, spots[:9 if "label_offset" in town else 8], only_if_clean=True, key=("town", town["name"]))
        town_texts.append((town, txt, spots, placed))

    for corps, (x0, y0, x1, y1) in grids:
        f_col = faction_colors.get(corps.get("faction", "primary"), palette["faction_primary_navy"])
        fade = corps.get("opacity", 1.0)
        if fade < 0.35 or corps.get("rout_amount", 0.0) > 0.5:
            continue                      # a scattering or faded army keeps no name tag on the map
        if not (min_lon <= corps["coordinates"][0] <= max_lon and min_lat <= corps["coordinates"][1] <= max_lat):
            continue                      # a formation just off screen leaves no stray label at the edge
        if CLEAN:                         # the clean look names a formation only when the narrator does
            cue_a = max([c.get("alpha", 1.0) * min(1.0, c.get("t", 1e9) / 0.4) for c in beat.get("cues", [])
                         if c.get("type") == "label" and c.get("corps") == corps["id"]] or [0.0])
            if cue_a <= 0.02:
                continue
            fade = fade * cue_a
        if "label_font" in palette:
            txt = ax.text(0, 0, corps["label"].upper(), fontsize=19, fontweight="bold", family=palette["label_font"],
                          color=palette["label_ink"], zorder=8, alpha=fade, path_effects=palette["label_shadow"])
        else:
            txt = ax.text(0, 0, corps["label"], fontsize=15, fontweight="bold", color=f_col, zorder=8, alpha=fade,
                          path_effects=[pe.withStroke(linewidth=3, foreground=palette.get("map_halo", palette["parchment_land"]), alpha=fade)])
        mid_x, mid_y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        ok = placer.place(txt, [
            ((mid_x, y0 - 4), "center", "top"), ((mid_x, y1 + 4), "center", "bottom"),
            ((x1 + 6, mid_y), "left", "center"), ((x0 - 6, mid_y), "right", "center"),
            ((mid_x, y0 - 26), "center", "top"), ((mid_x, y1 + 26), "center", "bottom"),
        ], key=("corps", corps["id"]))
        if not ok:
            if VERTICAL:
                txt.remove()     # a Short leaves out a label with no clean spot (under the headline or captions)
            else:
                print(f"[Layout QA] Corps label overlaps something: {corps['label']}")

    for town, txt, spots, placed in town_texts:
        if not placed and not placer.place(txt, spots, key=("town", town["name"])):
            txt.remove()
            print(f"[Layout QA] Town label left out (no clear spot): {town['name']}")

    # LAYER 5: Era Overlay HUD (Rendered in Normalized Figure Coordinates 0..1)
    hud = fig.add_axes([0, 0, 1, 1], facecolor="none")
    hud.set_xlim(0, FW)
    hud.set_ylim(0, FH)
    hud.axis("off")
    fit = TextFitter(fig, hud)
    ink, muted = palette["text_ink"], palette["text_muted"]
    # Data rows in the sans when the style defines one (serif stays for the date and the card headline)
    SANS = {"family": palette["label_font"]} if "label_font" in palette else {}
    SANS_B = dict(SANS, fontweight="semibold") if SANS else {"fontweight": "bold"}

    def card_box(x0, y0, x1, y1, alpha=1.0):
        face = to_rgba(palette["hud_card_bg"], palette.get("hud_card_alpha", 1.0) * alpha)
        edge = to_rgba(palette["hud_card_border"], palette.get("hud_border_alpha", 1.0) * alpha)
        r = palette.get("hud_radius", 0)
        if r:
            hud.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle=f"round,pad=0,rounding_size={r}",
                                         facecolor=face, edgecolor=edge, linewidth=palette.get("hud_border_w", 1.5), zorder=0))
        else:
            hud.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=face, edgecolor=edge,
                                    linewidth=palette.get("hud_border_w", 1.5), zorder=0))

    if not VERTICAL and palette.get("bottom_scrim") and palette.get("bottom_style", "fade") == "fade":
        # Soft dark fade rising from the bottom edge (no box): keeps the box-free caption readable on the photo
        g = np.zeros((108, 2, 4))
        rows = np.arange(108)[:, None]
        g[..., 3] = palette["bottom_scrim"] * np.clip(1 - rows / 30.0, 0, 1) ** 1.4
        hud.imshow((np.clip(g[::-1], 0, 1) * 255).astype(np.uint8), extent=(0, FW, 0, FH), interpolation="bilinear", zorder=-1, aspect="auto")
    if palette.get("vignette"):
        # Screen-space vignette: darkens the corners under the cards, keeps the eye in the middle
        yy, xx = np.mgrid[0:108, 0:192]
        r = np.sqrt(((xx - 95.5) / 96.0) ** 2 + ((yy - 53.5) / 54.0) ** 2) / math.sqrt(2)
        v = np.zeros((108, 192, 4))
        v[..., 3] = palette["vignette"] * np.clip((r - 0.35) / 0.65, 0, 1) ** 1.6
        hud.imshow((np.clip(v, 0, 1) * 255).astype(np.uint8), extent=(0, FW, 0, FH), interpolation="bilinear", zorder=-1, aspect="auto")

    if CLEAN and not VERTICAL:
        if story["meta"].get("sentinel"):
            gis["sentinel_year"] = story["meta"]["sentinel"].get("year", 2024)
        if story["meta"].get("extra_credit"):
            gis["extra_credit"] = story["meta"]["extra_credit"]
        if story["meta"].get("map_credit"):
            gis["map_credit"] = story["meta"]["map_credit"]
        draw_scale_and_credits(hud, view, palette, gis)       # licence credits stay (fine print)
    elif not VERTICAL:
        # 5A. Top-Left Clock & Fixed-Scale Legend Card (every text is fitted to the card's inner width)
        fit.text(44, 1040, beat["clock_main_label"], 340, 32, 20, fontweight="bold", color=ink, va="top")
        fit.text(44, 984, beat["clock_sub_label"], 360, 17, 12, color=muted, va="top")   # clear gap under the date
        hud.plot([44, 402], [952, 952], color=to_rgba(palette.get("hud_rule", palette["hud_card_border"]), palette.get("hud_rule_alpha", 1.0)), linewidth=0.8)

        unit_scale = story["meta"].get("unit_scale", 2000)
        if story["meta"].get("unit_legend", True):     # explainer films without troops (meta "unit_legend": false)
            fit.text(44, 940, beat.get("unit_label") or story["meta"].get("unit_label", f"1 figure = {unit_scale:,} men"), 360, 16 if SANS else 17, 12,
                     color=ink, va="top", **SANS_B)

        y_cursor = 900 if story["meta"].get("unit_legend", True) else 932     # no empty band under the rule
        if terr is not None:
            y_cursor = draw_territory_key(hud, fit, story, beat, terr, y_cursor + 4, palette, ink, muted, SANS) + 30
        for fac in beat.get("factions", []):
            fc = faction_colors.get(fac.get("faction", "primary"), "#283868")
            hud.add_patch(PathPatch(soldier_path([(45, y_cursor - 11)], SOLDIER, 13, 21), facecolor=fc, edgecolor="none"))
            fit.text(68, y_cursor, fac["name"], 220, 16, 11, color=ink, va="center", **SANS)
            fit.text(402, y_cursor, fac["active_str"], 110, 16, 11, color=ink, ha="right", va="center", **SANS)
            y_cursor -= 30

        # Key grows with the story: each kind of figure is explained only once it is on the map
        any_fallen = bool(beat.get("trail")) or any(c.get("lost_battle_squares", 0) for c in beat.get("corps", []))
        any_garrison = any(c.get("garrison_squares", 0) for c in beat.get("corps", []))
        key_x = 44
        if any_fallen:
            hud.add_patch(PathPatch(soldier_path([(key_x, y_cursor - 8)], FALLEN, 22, 22), facecolor=palette.get("fallen_color", "#C83E3B"),
                                    edgecolor=ink if gis.get("sat_path") else "none", linewidth=0.6))
            fit.text(key_x + 26, y_cursor - 2, story["meta"].get("fallen_label", "Killed or wounded"), 150, 13 if SANS else 14, 10, color=muted, va="center", **SANS)
            key_x = 232
        if any_garrison:
            hud.add_patch(PathPatch(soldier_path([(key_x, y_cursor - 12)], SOLDIER, 12, 19), facecolor="none", edgecolor=muted, linewidth=0.9))
            fit.text(key_x + 20, y_cursor - 2, "Detached/Garrison", 150, 14, 10, color=muted, va="center")
        # The card fits its content: no empty band under the legend
        card_box(22, (y_cursor - 26) if (any_fallen or any_garrison) else (y_cursor + 4), 424, 1056)

        # 5B. Top-Right Regional Context Minimap + bottom-left scale bar and data credits
        draw_minimap(fig, hud, story, view, minimap_bbox(story), palette, gis)
        if story["meta"].get("territory"):
            gis["extra_credit"] = story["meta"]["territory"].get("credit", "control of places: VIINA, Zhukov & Ayers (ODbL)")
        if story["meta"].get("sentinel"):
            gis["sentinel_year"] = story["meta"]["sentinel"].get("year", 2024)
        if story["meta"].get("extra_credit"):
            gis["extra_credit"] = story["meta"]["extra_credit"]
        if story["meta"].get("map_credit"):
            gis["map_credit"] = story["meta"]["map_credit"]     # e.g. traced rivers from OpenStreetMap
        draw_scale_and_credits(hud, view, palette, gis)

    else:
        draw_vertical_clock(story, beat, fit, card_box, palette, ink, muted, SANS_B)

    # Portrait card (beat key "portrait"): the person acting now, photo + name + role, left side above the scale bar
    pc = beat.get("portrait")
    if CLEAN and pc and not pc.get("anchor"):
        pc = None                       # the clean look keeps a portrait only beside the place the person acted
    pa = float(beat.get("card_alpha", 1.0)) if pc else 0.0
    if pc and pa > 0.01 and os.path.exists(pc.get("img", "")):
        px0, py0, pw, ph = (30 * VS, 520 * VS, 260, 300) if VERTICAL else (30, 470, 260, 300)
        side = 168
        anchor = pc.get("anchor")
        if anchor:
            # Attached to the place where this person acted: a smaller card beside it, linked by a thin line
            ax_x, ax_y = to_px(anchor)
            if 60 <= ax_x <= FW - 60 and 60 <= ax_y <= FH - 60:
                pw, ph, side = 240, 252, 116
                offs = [(dx_, dy_) for dist in (70, 150, 240) for dx_, dy_ in
                        ((dist, 30), (-dist - pw, 30), (dist, -30 - ph), (-dist - pw, -30 - ph),
                         (-pw / 2, dist), (-pw / 2, -dist - ph), (dist, -ph / 2), (-dist - pw, -ph / 2))]
                (px0, py0, _, _), _ = _best_rect(placer, ax_x, ax_y, pw, ph, offs, ("portrait", pc.get("name", "")))
                corner = (px0 if ax_x < px0 else px0 + pw, py0 if ax_y < py0 else py0 + ph)
                hud.plot([ax_x, corner[0]], [ax_y, corner[1]], color=to_rgba(palette.get("label_ink", ink), 0.85 * pa),
                         linewidth=1.3, zorder=2.5)
                hud.plot([ax_x], [ax_y], marker="o", markersize=8, color=to_rgba(palette.get("card_accent", "#C83E3B"), pa),
                         markeredgecolor=to_rgba("#FFFFFF", pa), markeredgewidth=1.6, zorder=2.6)
        card_box(px0, py0, px0 + pw, py0 + ph, alpha=pa)
        photo = Image.open(pc["img"]).convert("RGB")
        sq = min(photo.size)
        photo = photo.crop(((photo.width - sq) // 2, 0, (photo.width - sq) // 2 + sq, sq)).resize((side * 2, side * 2), Image.LANCZOS)
        mask = Image.new("L", photo.size, 0)
        ImageDraw.Draw(mask).ellipse((0, 0, photo.width - 1, photo.height - 1), fill=int(255 * pa))
        rgba = photo.convert("RGBA")
        rgba.putalpha(mask)
        cx, cy = px0 + pw / 2, py0 + ph - (16 if side < 150 else 22) - side / 2
        hud.imshow(np.asarray(rgba), extent=(cx - side / 2, cx + side / 2, cy - side / 2, cy + side / 2), zorder=3,
                   interpolation="bilinear", aspect="auto")
        hud.add_patch(Circle((cx, cy), side / 2 + 2, facecolor="none", edgecolor=to_rgba(palette.get("card_accent", "#C83E3B"), pa),
                             linewidth=2.2, zorder=4))
        small = side < 150
        fit.text(px0 + pw / 2, py0 + (70 if small else 74), pc.get("name", ""), pw - 20, 19, 13, ha="center", va="bottom", color=ink,
                 alpha=pa, fontweight="bold", zorder=5)
        fit.text(px0 + pw / 2, py0 + (52 if small else 46), pc.get("role", ""), pw - 20, 16, 12, max_lines=2, ha="center", va="top",
                 color=muted, alpha=pa, zorder=5, **SANS)

    # Archival photos, the loss tally and chapter cards (engine/cards.py)
    for pp, rect, a_k, mv in photo_items:
        _cards.draw_photo(hud, fit, pp, rect, a_k, mv, palette, card_box, SANS, fh=FH)
    since_now = beat.get("_since")
    if beat.get("tally"):
        _cards.draw_tally(hud, fit, beat["tally"], float(beat.get("card_alpha", 1.0)), since_now, FW, FH, palette, SANS, SANS_B)
    if beat.get("chapter") and not VERTICAL:       # a Short has its own headline instead
        _cards.draw_chapter(hud, beat["chapter"], since_now, FW, FH, palette)

    if gis_dir and beat.get("profile") and beat.get("profile_alpha", 1.0) > 0.01:
        draw_profile_card(hud, fit, gis_dir, beat["profile"], float(beat.get("profile_alpha", 1.0)), palette, card_box, SANS)

    if not VERTICAL and not CLEAN:        # no loss box or timeline bar in a Short or the clean look
        # 5C. Bottom-Right Cumulative Attrition & Timeline Box
        hide_losses = bool(beat.get("hide_losses"))
        # meta "timeline_bar": false for films told out of date order (the bar would jump back and forth)
        timeline = "_clock_fraction" in beat and terr is None and story["meta"].get("timeline_bar", True)
        if terr is not None:
            draw_territory_panel(hud, fit, story, beat, terr, card_box, palette, ink, muted, SANS, SANS_B)
        elif hide_losses:
            if timeline:
                card_box(1454, 22, 1896, 92)
        else:
            card_box(1454, 22, 1896, 199)
        # Says exactly what the counters count (story meta "loss_label", default: killed or wounded)
        if not hide_losses and terr is None:
            hud.text(1675, 192, story["meta"].get("loss_label", "KILLED OR WOUNDED"), fontsize=10, color=muted, ha="center",
                     va="top", **SANS_B)
        by = 160 if timeline else 162
        step = 38 if timeline else 50
        max_loss = max(1, story["meta"].get("max_loss_scale", 35000))
        for fac in ([] if (hide_losses or terr is not None) else beat.get("factions", [])):
            fc = faction_colors.get(fac.get("faction", "primary"), "#283868")
            loss_val = fac.get("lost_numeric", 0)
            fit.text(1474, by, fac["name"], 290, 15 if SANS else 15.5, 11, color=ink, va="center", **SANS)
            fit.text(1876, by, f"{loss_val if fac.get('_exact') else int(round(loss_val / 100.0)) * 100:,}", 100, 17, 12, color=ink, ha="right", va="center", **SANS_B)
            bar_w = min(402, int(402 * (loss_val / max_loss)))
            hud.add_patch(Rectangle((1474, by - 18), 402, 6, facecolor=palette.get("hud_track", "#DED5BE"), edgecolor="none"))
            if bar_w > 0:
                hud.add_patch(Rectangle((1474, by - 18), bar_w, 6, facecolor=fc, edgecolor="none"))
            by -= step
        if timeline:
            # Timeline bar: how far through the story's span of history the film has reached
            frac = min(1.0, max(0.0, beat["_clock_fraction"]))
            y = 44
            hud.plot([1474, 1876], [y, y], color=palette.get("hud_track2", "#CDBF9F"), linewidth=3, solid_capstyle="round")
            hud.plot([1474, 1474 + 402 * frac], [y, y], color=palette["loss_battle_red"], linewidth=3, solid_capstyle="round")
            hud.plot([1474 + 402 * frac], [y], marker="o", markersize=7, color=palette["loss_battle_red"],
                     markeredgecolor=palette["hud_card_bg"], markeredgewidth=1.2)
            first, last = story["beats"][0], story["beats"][-1]
            multi_day = first["_dt"].date() != last["_dt"].date()
            fmt = lambda b: (b["_dt"].strftime("%d %b %H:%M" if multi_day else "%H:%M").lstrip("0")
                             if story.get("_hourly") and b["_has_time"] else b["_dt"].strftime("%d %b").lstrip("0"))
            hud.text(1474, y - 8, fmt(first), fontsize=10, color=muted, ha="left", va="top", **SANS)
            hud.text(1876, y - 8, fmt(last), fontsize=10, color=muted, ha="right", va="top", **SANS)
            hud.text(1675, y - 8, "TIMELINE", fontsize=9, color=muted, ha="center", va="top", **SANS_B)

    if CLEAN or beat.get("cues"):          # word-cued elements, hero date and captions (engine/explainer.py)
        from engine import explainer as _ex
        _ex.draw_overlay(fig, ax, hud, story, beat, palette, FW, FH, vertical=VERTICAL)
    if not VERTICAL and not CLEAN:        # the Short's own captions replace the bottom card
        # 5D. Bottom-Center Editorial Event / Primary-Source Quote Card (body wraps to two lines before shrinking far)
        card = beat.get("bottom_card")
        ca = float(beat.get("card_alpha", 1.0))      # cards fade out and in between beats
        if card and ca > 0.01:
            # Caption style on aerial maps (palette "bottom_style"): "fade" (no box, soft dark fade at the bottom),
            # "shadow" (no box, shadowed letters only), "frost" (light frosted box, dark type), "slate" (light slate box)
            bs = palette.get("bottom_style", "fade" if palette.get("bottom_plain") else "box")
            plain = bs in ("fade", "shadow")
            ink_c, muted_c = (("#1C1F24", "#3C4148") if bs == "frost" else (ink, muted))
            # The card is sized to its text: lines stacked tightly, centred, with even padding all round
            if card.get("type") == "quote":
                lines = [(card["header"].upper(), 16, 12, 1, dict(fontweight="bold", color=palette.get("card_accent", "#8B2635"))),
                         (f"“{card['body']}”", 28 if palette.get("bottom_plain") else 22, 16, 2, dict(style="italic", color=ink_c)),
                         (card.get("citation", ""), 14, 11, 1, dict(color=muted_c))]
            else:
                lines = ([(card["date_line"], 13, 10, 1, dict(fontweight="bold", color=palette.get("card_accent", "#8B2635")))] if card.get("date_line") else []) + \
                        [(card["header"], 34 if palette.get("bottom_plain") else 27, 18, 1, dict(fontweight="bold", color=ink_c)),
                         (card.get("body", ""), 25 if palette.get("bottom_plain") else 19, 15, 2, dict(style="italic", color=muted_c))]
            lines = [l for l in lines if l[0]]
            arts = [fit.text(960, 0, txt, 800, size, low, max_lines=n, ha="center", va="top", alpha=ca, zorder=2, **kw)
                    for txt, size, low, n, kw in lines]
            if bs in ("frost", "slate"):
                for a in arts:              # detail line in the clean upright sans, set before the box is measured
                    if a.get_color() == muted_c:
                        a.set_fontfamily(palette.get("label_font", SANS_FONTS))
                        a.set_fontstyle("normal")
                        a.set_fontsize(min(a.get_fontsize(), 20))
            boxes = [a.get_window_extent(fit.renderer) for a in arts]
            pad_x, pad_y, gap = 26, 12, 5
            width = min(1000, max(460, max(b.width for b in boxes) + 2 * pad_x))
            height = sum(b.height for b in boxes) + gap * (len(boxes) - 1) + 2 * pad_y
            y0 = 26
            if plain:
                # Caption lettered straight onto the map: no box, a soft dark shadow keeps it readable
                for a in arts:
                    a.set_path_effects([pe.withSimplePatchShadow(offset=(1.5, -1.5), shadow_rgbFace="#000000", alpha=0.7),
                                        pe.withStroke(linewidth=3.0, foreground="#05080B", alpha=0.7)])
                    if a.get_color() == muted:
                        # The detail line in the clean sans, upright and semibold: far easier to read on a photo
                        a.set_color("#F1EDE4")
                        a.set_fontfamily(palette.get("label_font", SANS_FONTS))
                        a.set_fontstyle("normal")
                        a.set_fontweight("semibold")
                        a.set_fontsize(min(a.get_fontsize(), 20))
            else:
                if bs in ("frost", "slate"):
                    face = to_rgba("#F3F0E8", 0.86 * ca) if bs == "frost" else to_rgba("#46505D", 0.62 * ca)
                    hud.add_patch(FancyBboxPatch((960 - width / 2, y0), width, height, boxstyle="round,pad=0,rounding_size=10",
                                                 facecolor=face, edgecolor="none", zorder=0))
                else:
                    card_box(960 - width / 2, y0, 960 + width / 2, y0 + height, alpha=ca)
            y = y0 + height - pad_y
            for a, b in zip(arts, boxes):
                a.set_position((960, y))
                y -= b.height + gap

    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    hud_axes = [a for a in fig.axes if a is not ax]
    tilt = float(beat.get("_tilt", beat.get("tilt", 0.0)) or 0.0)
    if tilt > 0.01:
        _save_tilted(fig, ax, hud_axes, base, view, tilt, out_png, hud_png)
        plt.close(fig)
        return
    if base is not None:
        # Draw only the moving layers on a transparent canvas and lay them over the base map cut-out
        fig.patch.set_alpha(0.0)

        def grab():
            fig.canvas.draw()
            return Image.frombuffer("RGBA", fig.canvas.get_width_height(), bytes(fig.canvas.buffer_rgba()), "raw", "RGBA", 0, 1)

        frame = base.view_image(view).convert("RGBA")
        if hud_png:
            for a in hud_axes:
                a.set_visible(False)
            frame.alpha_composite(grab())
            frame.convert("RGB").save(out_png, compress_level=1)
            for a in hud_axes:
                a.set_visible(True)
            ax.set_visible(False)
            grab().save(hud_png, compress_level=1)
        else:
            frame.alpha_composite(grab())
            frame.convert("RGB").save(out_png, compress_level=1)
    elif hud_png:
        # Split output for the hold drift: map layers to out_png, HUD cards on a transparent hud_png
        for a in hud_axes:
            a.set_visible(False)
        fig.savefig(out_png, dpi=100, pil_kwargs={"compress_level": 1})
        for a in hud_axes:
            a.set_visible(True)
        ax.set_visible(False)
        # Only the figure background is see-through; the minimap keeps its sea colour
        fig.savefig(hud_png, dpi=100, facecolor=(0, 0, 0, 0), pil_kwargs={"compress_level": 1})
    else:
        fig.savefig(out_png, dpi=100, pil_kwargs={"compress_level": 1})
    plt.close(fig)

def tilt_image(img, tilt):
    """3D tilt (beat key "tilt", 0..1; Dec 2026 motion library): the map seen from a lower, oblique angle, as if
    the camera pitched forward. The far (top) edge shows more ground, compressed; the near edge is magnified; a
    soft haze lies over the horizon. `tilt` 0.3 is a gentle lean, 0.6 a strong one."""
    W, H = img.size
    b = 0.22 * tilt * W                        # how much narrower the near edge's source strip is
    top = 0.10 * tilt * H                      # the horizon pulls the far edge in a little
    src = [(0, top), (W, top), (W - b, H), (b, H)]
    dst = [(0, 0), (W, 0), (W, H), (0, H)]
    A = []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    coeffs = np.linalg.solve(np.array(A, float), np.array([c for p in src for c in p], float))
    out = img.transform((W, H), Image.PERSPECTIVE, tuple(coeffs), resample=Image.BICUBIC)
    haze = np.zeros((H, W, 4), np.uint8)
    ramp = np.clip(1.0 - np.arange(H) / (0.32 * H), 0, 1) ** 1.6 * 0.55 * min(1.0, tilt / 0.4)
    haze[..., :3] = (196, 214, 230)
    haze[..., 3] = (ramp * 255).astype(np.uint8)[:, None]
    out = out.convert("RGBA")
    out.alpha_composite(Image.fromarray(haze, "RGBA"))
    return out


def tilt_point(pts, tilt, W, H):
    """Where map points (display pixels, y up) land after tilt_image, so flat overlays drawn over a tilted map
    (explainer tags, rings, notes) stay pinned to their place."""
    b, top = 0.22 * tilt * W, 0.10 * tilt * H
    src = [(0, top), (W, top), (W - b, H), (b, H)]          # image pixels (y down) in the untilted map ...
    dst = [(0, 0), (W, 0), (W, H), (0, H)]                  # ... and where they end up
    A, rhs = [], []
    for (u, v), (x, y) in zip(src, dst):
        A.append([u, v, 1, 0, 0, 0, -x * u, -x * v])
        A.append([0, 0, 0, u, v, 1, -y * u, -y * v])
        rhs += [x, y]
    c = np.linalg.solve(np.array(A, float), np.array(rhs, float))
    P = np.atleast_2d(np.asarray(pts, float))
    u, v = P[:, 0], H - P[:, 1]
    d = c[6] * u + c[7] * v + 1.0
    out = np.stack([(c[0] * u + c[1] * v + c[2]) / d, H - (c[3] * u + c[4] * v + c[5]) / d], axis=1)
    return out[0] if np.ndim(pts) == 1 else out


def _save_tilted(fig, ax, hud_axes, base, view, tilt, out_png, hud_png):
    """Map layers tilted in 3D, HUD cards drawn flat on top (they are not part of the map)."""
    def grab(transparent):
        if transparent:
            fig.patch.set_alpha(0.0)
        fig.canvas.draw()
        return Image.frombuffer("RGBA", fig.canvas.get_width_height(), bytes(fig.canvas.buffer_rgba()), "raw", "RGBA", 0, 1).copy()
    for a in hud_axes:
        a.set_visible(False)
    if base is not None:
        mp = base.view_image(view).convert("RGBA")
        mp.alpha_composite(grab(True))
    else:
        mp = grab(False)
    mp = tilt_image(mp, tilt)
    for a in hud_axes:
        a.set_visible(True)
    ax.set_visible(False)
    hud = grab(True)
    if hud_png:
        mp.convert("RGB").save(out_png, compress_level=1)
        hud.save(hud_png, compress_level=1)
    else:
        mp.alpha_composite(hud)
        mp.convert("RGB").save(out_png, compress_level=1)


def run_preview(project_slug):
    story_path = os.path.join("projects", project_slug, "story.json")
    preview_dir = os.path.join("projects", project_slug, "previews")
    os.makedirs(preview_dir, exist_ok=True)

    with open(story_path, "r", encoding="utf-8") as f:
        story = json.load(f)
    prepare_story(story)
    from engine import explainer                    # word cues -> seconds (audio/words/beat_XXX.json)
    explainer.resolve(story, os.path.join("projects", project_slug))
    palette = load_palette()
    beats = story.get("beats", [])
    indices = sorted(list(set([0, len(beats)//4, len(beats)//2, (3*len(beats))//4, len(beats)-1])))
    for idx in indices:
        # Each beat as it looks when its motion has finished (map memory, clock and captions included)
        beat = state_at(story, idx, beats[idx - 1] if idx else beats[idx], 1.0, 1.0)
        out_png = os.path.join(preview_dir, f"preview_beat_{idx+1:02d}.png")
        render_beat_frame(story, beat, palette, out_png, gis_dir=os.path.join("projects", project_slug, "gis"))
        print(f"[Preview QA] Rendered {out_png}")
    # Phone-first check (owner rule, 1 Dec 2026): animated elements are judged in motion, at phone size. For every
    # preview beat with symbols, traces or highlights, also render a mid-motion frame (60% of the move).
    frames = []
    for idx in indices:
        frames.append(os.path.join(preview_dir, f"preview_beat_{idx+1:02d}.png"))
        b = beats[idx]
        if any(v.get("icon") for v in b.get("vectors", [])) or b.get("icons") or b.get("trace") or \
                b.get("highlight") or b.get("locate"):
            move_dur = max(1.5, float(b.get("duration_sec", 10.0)) * 0.85)
            t = 0.6
            st = state_at(story, idx, beats[idx - 1] if idx else beats[idx], t * t * (3 - 2 * t), 1.0, since=t * move_dur)
            out_png = os.path.join(preview_dir, f"preview_beat_{idx+1:02d}_motion.png")
            render_beat_frame(story, st, palette, out_png, progress=t, gis_dir=os.path.join("projects", project_slug, "gis"))
            frames.append(out_png)
            print(f"[Preview QA] Rendered {out_png} (mid-motion)")
    phone_sheet(frames, os.path.join(preview_dir, "phone_check.png"))


def phone_sheet(frames, out_png):
    """Phone readability check (CLAUDE.md "Phone-readable text"): each frame as a phone shows it, full-screen
    landscape (640x360) and in the portrait feed (390x219). Judge legibility here, not at full size."""
    ims = [Image.open(f).convert("RGB") for f in frames if os.path.exists(f)]
    if not ims:
        return
    sheet = Image.new("RGB", (640 + 390 + 30, len(ims) * 370 + 10), (18, 18, 18))
    for k, im in enumerate(ims):
        y = 10 + k * 370
        sheet.paste(im.resize((640, 360), Image.LANCZOS), (10, y))
        sheet.paste(im.resize((390, 219), Image.LANCZOS), (660, y))
    sheet.save(out_png)
    print(f"[Preview QA] Phone readability sheet: {out_png}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--worker", nargs=2, type=int, metavar=("ID", "TOTAL"))
    args = parser.parse_args()

    if args.preview:
        run_preview(args.project)
    elif args.worker:
        w_id, w_total = args.worker
        story_path = os.path.join("projects", args.project, "story.json")
        with open(story_path, "r", encoding="utf-8") as f:
            story = json.load(f)
        palette = load_palette()
        beats = story["beats"]
        chunk = [b for i, b in enumerate(beats) if (i % w_total) == (w_id - 1)]
        for b in chunk:
            out_png = os.path.join("projects", args.project, "previews", f"beat_{b['beat_id']:03d}.png")
            render_beat_frame(story, b, palette, out_png, gis_dir=os.path.join("projects", args.project, "gis"))
            print(f"[Worker {w_id}/{w_total}] Rendered beat {b['beat_id']}")
