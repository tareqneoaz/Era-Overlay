"""Ancient formations that move on the narrator's words (Thermopylae, Dec 2026; the film's new visual idea).

The fixed-scale corps (Layer 3) only move between scenes; a scene told as one long narration (one scene per
segment) needs its men to march, surge, fall back, fall and drown on spoken words. Each squad is a block of
code-drawn figures (no AI images): Greek hoplites (round shield, crested helmet, spear) or Persian infantry (tall
wicker shield, soft cap, short spear), in the army colour with a thin dark outline, sized for a phone.

Beat key "squads": [{
    "id": "greeks", "faction": "primary", "glyph": "hoplite" | "persian", "n": 24, "cols": 8,
    "coordinates": [lon, lat],          the block's centre at the start of the scene
    "facing": "left" | "right",         which way the men look (default right)
    "spacing": 1.0,                     gap factor between figures
    "appear_cue": word,                 fades in over 0.8 s on the word (absent: there from the start)
    "moves": [{"cue": word, "to": [lon, lat], "sec": 2.5}],      the block marches to a new centre
    "fades": [{"cue": word, "to": 0.0..1.0, "sec": 1.5}],        the block fades (leaves, or dims)
    "waves": [{"cue": word, "until": word, "toward": [lon, lat], "reach": 0.6, "period": 3.0}],
                                        the block surges toward a point and falls back, again and again
    "falls": [{"cue": word, "n": 6, "sec": 5.0}],                figures fall one by one (left lying, faint)
    "drown": [{"cue": word, "n": 6, "sec": 4.0, "toward": [lon, lat]}]
                                        figures are pushed toward the water and go under with a splash ring
}]
Cue words become seconds into the scene in engine/explainer.resolve (`_at`); the timeline passes `since`.
Positions, numbers of figures and the moment of each move follow the narration: illustrative, said in loss_note.
"""
import math
import random

import numpy as np
from matplotlib.patches import Circle, PathPatch
from matplotlib.path import Path

FIG_H_PX = 40.0          # figure height at 1080p (phone rule: readable at 640x360)
FIG_W_PX = FIG_H_PX * 15.0 / 24.0
EDGE = "#0A0F18"


def _circle(cx, cy, r, n=14, start=0.0, end=2 * math.pi):
    return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(start, end, n)]


# designed in a 15 x 24 box, y up, facing right (+x)
HOPLITE = [
    [(4.6, 0), (6.6, 0), (7.0, 8.5), (4.8, 8.5)],                      # back leg
    [(7.6, 0), (9.6, 0), (9.2, 8.5), (7.2, 8.5)],                      # front leg
    [(4.0, 8.0), (9.6, 8.0), (9.4, 16.2), (4.4, 16.2)],                # tunic and cuirass
    _circle(6.8, 18.6, 2.4),                                           # helmeted head
    [(3.6, 21.0), (5.0, 22.8), (8.0, 23.6), (9.6, 22.4), (8.6, 21.4), (5.4, 20.6)],   # crest
    [(12.4, 1.0), (13.3, 1.0), (14.2, 24.0), (13.4, 24.0)],            # spear, held upright
    _circle(9.4, 12.2, 5.0, n=20),                                     # round shield (on top)
]
PERSIAN = [
    [(4.4, 0), (6.4, 0), (6.8, 6.0), (4.6, 6.0)],
    [(7.4, 0), (9.4, 0), (9.0, 6.0), (7.0, 6.0)],
    [(3.4, 5.0), (10.0, 5.0), (9.0, 16.4), (4.4, 16.4)],               # long robe
    _circle(6.8, 18.6, 2.3),
    [(4.6, 19.6), (9.0, 19.6), (8.8, 22.6), (6.6, 23.4), (4.2, 22.0)],  # soft cap
    [(11.6, 2.0), (12.4, 2.0), (12.9, 21.0), (12.1, 21.0)],            # short spear
    [(8.6, 4.0), (12.6, 4.0), (12.6, 17.4), (8.6, 17.4)],              # tall wicker shield (spara)
]
GLYPHS = {"hoplite": HOPLITE, "persian": PERSIAN}


def _glyph(kind, facing):
    g = GLYPHS.get(kind, HOPLITE)
    if facing == "left":
        g = [[(15.0 - x, y) for x, y in poly] for poly in g]
    return [[(x / 15.0, y / 24.0) for x, y in poly] for poly in g]


def _fallen(kind):
    g = GLYPHS.get(kind, HOPLITE)
    return [[(y / 24.0, (15.0 - x) / 24.0 * 0.8) for x, y in poly] for poly in g]


def _stamp(spots, glyph, w, h, scale=None):
    verts, codes = [], []
    for k, (ox, oy) in enumerate(spots):
        sy = 1.0 if scale is None else scale[k]
        for poly in glyph:
            pts = [(ox + gx * w, oy + gy * h * sy) for gx, gy in poly]
            verts += pts + [pts[0]]
            codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 1) + [Path.CLOSEPOLY]
    return Path(verts, codes) if verts else None


def _ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _t(sq):
    """Seconds into the scene; a held frame (since 1e9) is the end state."""
    s = float(sq.get("since", 1e9))
    return 1e6 if s >= 1e8 else s


def centre_at(sq, t):
    """The block's centre (lon, lat) at scene second t: the start eased through every move begun by then."""
    p = np.asarray(sq["coordinates"], float)
    for m in sorted(sq.get("moves", []), key=lambda m: m.get("_at", 0.0)):
        at = float(m.get("_at", 0.0))
        if t <= at:
            break
        p = p + (np.asarray(m["to"], float) - p) * _ease((t - at) / max(0.2, float(m.get("sec", 2.5))))
    return p


def _alpha_at(sq, t):
    a = float(sq.get("alpha", 1.0))
    if sq.get("_appear") is not None:
        a *= _ease((t - float(sq["_appear"])) / 0.8)
    level = 1.0
    for f in sorted(sq.get("fades", []), key=lambda f: f.get("_at", 0.0)):
        at = float(f.get("_at", 0.0))
        if t <= at:
            break
        level = level + (float(f.get("to", 0.0)) - level) * _ease((t - at) / max(0.2, float(f.get("sec", 1.5))))
    return a * level


def _surge(ax, sq, t):
    """Pixel offset of the block while it surges at a point and falls back (waves of attack)."""
    off = np.zeros(2)
    for w in sq.get("waves", []):
        at, until = float(w.get("_at", 0.0)), w.get("_until")
        if t < at or (until is not None and t > float(until) + 0.6):
            continue
        period = float(w.get("period", 3.0))
        k = 0.5 - 0.5 * math.cos(2 * math.pi * (t - at) / period)
        if until is not None and t > float(until):
            k *= 1.0 - (t - float(until)) / 0.6
        c = ax.transData.transform(centre_at(sq, t))
        g = ax.transData.transform(w["toward"])
        off += (g - c) * float(w.get("reach", 0.6)) * k
    return off


def _events(sq):
    """(kind, figure index, start second, detail) for every figure that falls or drowns, front ranks first."""
    out, k = [], 0
    for kind in ("falls", "drown"):
        for e in sorted(sq.get(kind, []), key=lambda e: e.get("_at", 0.0)):
            n = int(e.get("n", 0))
            for j in range(n):
                out.append((kind, k, float(e.get("_at", 0.0)) + float(e.get("sec", 4.0)) * j / max(1, n), e))
                k += 1
    return out


def draw_squads(ax, squads, faction_colors, palette, placer=None):
    inv = ax.transData.inverted()
    scale = float(palette.get("arrow_scale", 1.0))
    h = FIG_H_PX * scale
    w = FIG_W_PX * scale
    for sq in squads:
        t = _t(sq)
        a = _alpha_at(sq, t)
        if a <= 0.01:
            continue
        color = faction_colors.get(sq.get("faction", "primary"), "#4D8DFF")
        n, cols = int(sq.get("n", 12)), int(sq.get("cols", 8))
        gap = float(sq.get("spacing", 1.0))
        c = ax.transData.transform(centre_at(sq, t)) + _surge(ax, sq, t)
        rows = int(math.ceil(n / cols))
        sx, sy = w * 1.05 * gap, h * 0.55 * gap                 # ranks overlap a little: a dense block
        facing = sq.get("facing", "right")
        slots = []
        for i in range(n):
            r, col = divmod(i, cols)
            col = cols - 1 - col if facing == "right" else col  # figure 0 stands in the front rank
            rng = random.Random(f"{sq.get('id')}-{i}")
            slots.append(np.array([c[0] + (col - (cols - 1) / 2) * sx + (r % 2) * sx * 0.45 + rng.uniform(-2, 2),
                                   c[1] - (r - (rows - 1) / 2) * sy + rng.uniform(-1.5, 1.5) - h / 2]))
        standing, fallen, sinking = [], [], []
        gone = set()
        for kind, k, at, e in _events(sq):
            if k >= n or t < at:
                continue
            if kind == "falls":
                gone.add(k)
                fallen.append((slots[k], min(1.0, (t - at) / 0.4)))
            else:
                age = t - at
                tgt = ax.transData.transform(e.get("toward", sq["coordinates"]))
                rng = random.Random(f"{sq.get('id')}-d{k}")
                tgt = tgt + np.array([rng.uniform(-40, 40), rng.uniform(-16, 16)])
                gone.add(k)
                if age < 1.2:                                     # pushed toward the water
                    sinking.append((slots[k] + (tgt - slots[k]) * _ease(age / 1.2), 1.0, None))
                elif age < 2.6:                                   # goes under, a splash ring spreads
                    u = (age - 1.2) / 1.4
                    sinking.append((tgt, max(0.0, 1.0 - u), u))
                elif age < 4.0:
                    sinking.append((tgt, 0.0, min(1.0, (age - 1.2) / 1.4)))
        standing = [slots[i] for i in range(n) if i not in gone]
        glyph = _glyph(sq.get("glyph", "hoplite"), facing)
        lw = float(palette.get("unit_edge_w", 1.1))
        for spots, al in ((standing, a),):
            p = _stamp([(x - w / 2, y) for x, y in spots], glyph, w, h)
            if p is not None:
                ax.add_artist(PathPatch(inv.transform_path(p), facecolor=color, edgecolor=EDGE, linewidth=lw,
                                        alpha=al, zorder=6.2))
        if fallen:
            fg = _fallen(sq.get("glyph", "hoplite"))
            for spot, u in fallen:
                p = _stamp([(spot[0] - h * 0.5, spot[1])], fg, h, h)
                ax.add_artist(PathPatch(inv.transform_path(p), facecolor=color, edgecolor=EDGE, linewidth=lw * 0.8,
                                        alpha=a * (1.0 - 0.45 * u), zorder=6.0))
        for spot, keep, ring in sinking:
            if keep > 0.02:
                p = _stamp([(spot[0] - w / 2, spot[1] - h * (1 - keep) * 0.6)], glyph, w, h, scale=[keep])
                ax.add_artist(PathPatch(inv.transform_path(p), facecolor=color, edgecolor=EDGE, linewidth=lw,
                                        alpha=a * min(1.0, keep * 1.5), zorder=6.2))
            if ring is not None:
                for j, lag in enumerate((0.0, 0.25)):
                    u = max(0.0, ring - lag)
                    if 0 < u < 1:
                        rr = (8 + 30 * u) * scale
                        q = inv.transform([spot, spot + np.array([rr, rr * 0.45])])
                        from matplotlib.patches import Ellipse
                        ax.add_patch(Ellipse(q[0], 2 * abs(q[1][0] - q[0][0]), 2 * abs(q[1][1] - q[0][1]),
                                             fill=False, edgecolor="#F4FBFF", linewidth=2.0 - j * 0.6,
                                             alpha=a * (1 - u) * 0.9, zorder=6.3))
        if placer is not None and standing:
            xs = [s[0] for s in standing]
            ys = [s[1] for s in standing]
            placer.block((min(xs) - w, min(ys) - 4, max(xs) + w, max(ys) + h + 4))


def sound_events(beat):
    """(second, library effect, gain) for the squads' falls and drownings (splashes on the water)."""
    ev = []
    for sq in beat.get("squads", []):
        for kind, k, at, e in _events(sq):
            if kind == "drown" and k % 2 == 0:
                ev.append((at + 1.2, "splash_heavy", 0.55))
    return ev
