"""Living motion for war scenes (Gate 0 motion library, Dec 2026; owner critique of 11 Dec 2026: "flat animation",
Pearl Harbor had no aircraft at all). Everything is drawn in code from the story, timed in real seconds, and keeps
moving for as long as the scene is on screen (the build draws every frame of a beat that uses these keys).

Beat keys (timed from the moment the clock arrives at the beat; "start" delays an element by seconds):
  flights: [{"type": "plane" | "jet", "count": 6, "formation": "vee" | "line" | "echelon" | "stream",
             "from": [lon, lat], "to": [lon, lat], "faction", "fly_sec": 6, "spacing": 34 (px), "start",
             "attack": "dive" | "torpedo" | "level" (optional), "targets": [[lon, lat], ...] (cycled per plane),
             "peel_gap": 0.7 (s between planes peeling off), "exit": degrees (heading after the attack)}]
      Aircraft fly in formation with their shadow on the ground (higher = bigger, shadow further away). With an
      attack, each plane peels off in turn: "dive" drops steeply onto its target, releases a bomb and pulls out;
      "torpedo" skims in low, drops its torpedo, whose wake runs to the target and throws up a water column;
      "level" passes over at height and drops a stick of bombs.
  flak:    [{"coordinates": [lon, lat], "radius": 120 (px), "rate": 6 (bursts per second), "start", "sec"}]
      Anti-aircraft bursts: a flash, then a black puff that grows and drifts; "from": [[lon, lat], ...] adds
      tracer streaks rising from those gun positions.
  fires:   [{"coordinates": [lon, lat], "size": 1.0, "wind": 300 (degrees the smoke drifts to, 0 = east),
             "smoke": "black" | "grey", "start", "persist": true (keeps burning in later beats)}]
           beat "fires_out": true drops every fire inherited from earlier beats (a later date: the fires are out)
      Flickering flames with a glow and a smoke plume that rolls downwind, growing and thinning.
  guns:    [{"from": [[lon, lat], ...], "to": [lon, lat], "spread": 50 (px), "every": 1.6 (s per gun),
             "shell_sec": 1.1, "arc": 0.22, "start", "faction"}]
      Artillery or naval gunfire: muzzle flash and smoke at each gun, a shell on an arc, a burst and dust where it
      lands (scattered around the target, never a single exact point).
  icons[*].fate: "list" | "sink" | "capsize" | "explode" with "fate_at" (seconds into the beat; "from_list": true
             starts a capsize from the listing angle of an earlier scene): a placed ship
      heels over, settles and slides under (oil slick, bubbles, rings), rolls keel-up, or blows up (fireball,
      shock ring, debris), then burns.
  icons[*].path: [[lon, lat], ...] with "path_at" (or explainer "path_cue") and "path_sec" (or "path_end_cue"):
             a placed ship steams along the route (eased start and stop, wake while moving) and keeps its last
             position; a fate then plays where she stopped. icons[*].hit_at (or "hit_cue"): a bomb flash and smoke.
  flights[*].track_icon: "<icon name>": each plane's target is where that moving ship is when its bomb lands.
They show the kind of action the sources report, at map scale; numbers of aircraft, exact paths and moments are
illustrative unless sourced: say so in meta.loss_note.
"""
import math

import numpy as np
from matplotlib.patches import Ellipse, Polygon

from engine.war_icons import SHAPES, SIZE_PX, animate_burst, draw_icon

HELD = 7.0                 # held frames and previews show the scene this many seconds in
SHADOW = (24.0, -30.0)     # px the shadow sits from an aircraft at full height (sun high in the south-east)
FLAME = ("#FFF3B0", "#FFC24A", "#FF7A1A", "#D93A12")
KEEL = "#7A3B2E"           # anti-fouling red of an upturned hull


# ---------------------------------------------------------------- small helpers (pixel space)
def _px(ax):
    """Data units per pixel along x and y (the map axes fill the frame)."""
    a = ax.transData.inverted().transform([(0, 0), (1, 1)])
    return a[1, 0] - a[0, 0], a[1, 1] - a[0, 1]


def _circle(ax, p, r, color, alpha, z, edge="none", lw=0.0):
    if alpha <= 0.005 or r <= 0.2:
        return
    ux, uy = _px(ax)
    c = ax.transData.inverted().transform(p)
    ax.add_patch(Ellipse(c, 2 * r * ux, 2 * r * uy, facecolor=color, edgecolor=edge, linewidth=lw,
                         alpha=min(1.0, alpha), zorder=z))


def _ellipse(ax, p, rw, rh, ang, color, alpha, z):
    if alpha <= 0.005:
        return
    t = np.linspace(0, 2 * math.pi, 28)
    c, s = math.cos(ang), math.sin(ang)
    pts = np.stack([rw * np.cos(t), rh * np.sin(t)], 1) @ np.array([[c, s], [-s, c]]) + p
    ax.add_patch(Polygon(ax.transData.inverted().transform(pts), closed=True, facecolor=color, edgecolor="none",
                         alpha=alpha, zorder=z))


def _line(ax, pts, color, lw, alpha, z):
    pts = np.asarray(pts, float)
    if len(pts) >= 2 and alpha > 0.005:
        ax.plot(*ax.transData.inverted().transform(pts).T, color=color, linewidth=lw, alpha=min(1.0, alpha),
                solid_capstyle="round", zorder=z)


def _silhouette(ax, kind, p, h, color, alpha, scale, z, edge="#FFFFFF", squash=1.0, parts=None):
    """An outline from war_icons.SHAPES; squash < 1 narrows it across (a hull rolling over)."""
    L = SIZE_PX[kind] * scale
    c, s = math.cos(h), math.sin(h)
    rot = np.array([[c, -s], [s, c]])
    inv = ax.transData.inverted()
    for k, part in enumerate(SHAPES[kind]):
        if parts is not None and k not in parts:
            continue
        pts = (part * [L, L * squash]) @ rot.T + p
        ax.add_patch(Polygon(inv.transform(pts), closed=True, facecolor=color if k == 0 else edge,
                             edgecolor=edge if edge else "none", linewidth=1.2 if edge else 0.0,
                             alpha=alpha, joinstyle="round", zorder=z + 0.01 * k))


def _ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _rng(*key):
    return np.random.default_rng(abs(hash(tuple(round(float(k), 4) for k in key))) % (2 ** 31))


def _t(el):
    t = float(el.get("t", 1e9))
    return HELD if t > 1e8 else t


def _colour(el, faction_colors, default="#F0473E"):
    return el.get("color") or faction_colors.get(el.get("faction", "secondary"), default)


# ---------------------------------------------------------------- aircraft
def _formation_offsets(n, kind, sp):
    out = []
    for i in range(n):
        if kind == "line":
            out.append((0.0, (i - (n - 1) / 2) * sp))
        elif kind == "echelon":
            out.append((-i * sp * 0.6, -i * sp * 0.8))
        elif kind == "stream":
            out.append((-i * sp * 1.5, 0.0))
        else:                                                        # vee: leader at the point
            r = (i + 1) // 2
            out.append((-r * sp * 0.85, (1 if i % 2 else -1) * r * sp * 0.75 if i else 0.0))
    return out


def _plane(ax, kind, p, h, alt, color, alpha, palette):
    """One aircraft at height `alt` (0 = on the deck, 1 = cruising): its shadow on the ground, then the plane."""
    sc = 0.78 + 0.32 * alt
    sh = np.array(SHADOW) * alt
    _silhouette(ax, kind, p + sh, h, "#000000", (0.42 + 0.2 * (1 - alt)) * alpha, sc * 0.92, 7.0, edge=None)
    draw_icon(ax, kind, p[0], p[1], h, color, palette, alpha=alpha, scale=sc, zorder=7.8 + 0.1 * alt)


def _bomb_burst(ax, p, age, palette, big=1.0, water=False):
    """Where a bomb or torpedo lands: the standard burst, plus a white water column or a dark earth spray."""
    animate_burst(ax, p[0], p[1], age, palette, size=26 * big)
    if 0 <= age < 1.6:
        k = age / 1.6
        col = "#F4F8FF" if water else "#6E5A44"
        _circle(ax, p, (14 + 34 * k) * big, col, 0.75 * (1 - k), 7.72)
        _circle(ax, p, (8 + 16 * k) * big, "#FFFFFF" if water else "#3B3128", 0.6 * (1 - k), 7.73)


def draw_flights(ax, flights, faction_colors, palette):
    to_px = ax.transData.transform
    for fl in flights:
        a = float(fl.get("alpha", 1.0))
        t = _t(fl)
        if a <= 0.01 or t < 0:
            continue
        kind = fl.get("type", "plane")
        n = int(fl.get("count", 6))
        color = _colour(fl, faction_colors)
        p0, p1 = np.array(to_px(fl["from"])), np.array(to_px(fl["to"]))
        d = p1 - p0
        h = math.atan2(d[1], d[0])
        fwd, side = np.array([math.cos(h), math.sin(h)]), np.array([-math.sin(h), math.cos(h)])
        fly = float(fl.get("fly_sec", 6.0))
        speed = np.linalg.norm(d) / fly
        sp = float(fl.get("spacing", SIZE_PX[kind] * 1.25 * palette.get("arrow_scale", 1.0)))   # never overlapping
        offs = _formation_offsets(n, fl.get("formation", "vee"), sp)
        attack = fl.get("attack")
        targets = [np.array(to_px(q)) for q in fl.get("targets", [fl["to"]])]
        gap = float(fl.get("peel_gap", 0.7))
        exit_h = math.radians(float(fl["exit"])) if "exit" in fl else h
        for i, (ox, oy) in enumerate(offs):
            slot = fwd * ox + side * oy
            if not attack:
                pos = p0 + d * (t / fly) + slot
                fade = min(1.0, t / 0.6) * (1.0 if t < fly else max(0.0, 1 - (t - fly) / 1.0))
                if t > fly:
                    pos = p1 + slot + fwd * speed * (t - fly)
                _plane(ax, kind, pos, h, 1.0, color, a * fade, palette)
                continue
            peel = fly + i * gap                       # this plane leaves the formation here
            if t < peel:
                pos = p0 + d * (t / fly) + slot if t < fly else p1 + slot + fwd * speed * 0.35 * (t - fly)
                _plane(ax, kind, pos, h, 1.0, color, a * min(1.0, t / 0.6), palette)
                continue
            tgt = targets[i % len(targets)]
            start = p1 + slot + fwd * speed * 0.35 * (peel - fly)
            run = 2.6 if attack != "level" else 3.0
            u = (t - peel) / run
            seg = tgt - start
            hh = math.atan2(seg[1], seg[0])
            if attack == "dive":
                if u < 0.7:
                    k = _ease(u / 0.7)
                    pos, alt, head = start + seg * k, 1.0 - 0.85 * k, hh
                else:                                  # pull out and climb away
                    v = (t - peel - 0.7 * run)
                    pos = tgt + np.array([math.cos(exit_h), math.sin(exit_h)]) * 110 * v
                    alt, head = min(1.0, 0.15 + 0.5 * v), exit_h
                rel = peel + 0.62 * run                # bomb leaves the plane, falls for 0.35 s
                bt = t - rel
                if 0 <= bt < 0.35:
                    q = start + seg * _ease(0.62 / 0.7)
                    _circle(ax, q + (tgt - q) * bt / 0.35, 5, "#1A1A1A", a, 7.75, edge="#FFFFFF", lw=0.8)
                _bomb_burst(ax, tgt, t - (rel + 0.35), palette, water=fl.get("water", True))
            elif attack == "torpedo":
                drop = start + seg * 0.55
                if u < 0.55:
                    k = u / 0.55
                    pos, alt, head = start + seg * 0.55 * k, max(0.08, 1.0 - 2.2 * k), hh
                else:                                  # over the target and away, climbing
                    v = (t - peel - 0.55 * run)
                    pos = drop + np.array([math.cos(hh), math.sin(hh)]) * 150 * v
                    alt, head = min(1.0, 0.08 + 0.4 * max(0.0, v - 0.6)), hh
                wt = t - (peel + 0.55 * run)           # the torpedo's wake runs to the target
                run_t = float(fl.get("torpedo_sec", 1.8))
                if wt >= 0:
                    w = min(1.0, wt / run_t)
                    tip = drop + (tgt - drop) * w
                    fade = 1.0 if wt < run_t + 1.5 else max(0.0, 1 - (wt - run_t - 1.5) / 2.0)
                    _line(ax, [drop, tip], "#FFFFFF", 5.0, 0.35 * fade * a, 7.1)
                    _line(ax, [drop, tip], "#FFFFFF", 2.0, 0.9 * fade * a, 7.12)
                    if w < 1:
                        _circle(ax, tip, 4, "#FFFFFF", a, 7.13)
                    _bomb_burst(ax, tgt, wt - run_t, palette, big=1.25, water=True)
            else:                                      # level bombing: a stick of bombs along the track
                pos, alt, head = start + seg * min(1.3, u * 1.3), 1.0, hh
                for j in range(4):
                    _bomb_burst(ax, tgt + (seg / max(1, np.linalg.norm(seg))) * (j - 1.5) * 26,
                                t - (peel + 0.8 * run + 0.18 * j), palette, big=0.8, water=fl.get("water", True))
            leave = max(0.0, 1 - max(0.0, t - peel - run - 0.6) / 1.2)
            _plane(ax, kind, pos, head, alt, color, a * leave, palette)


def draw_flak(ax, flak, palette):
    to_px = ax.transData.transform
    for fk in flak:
        a = float(fk.get("alpha", 1.0))
        t = _t(fk)
        if a <= 0.01 or t < 0:
            continue
        c = np.array(to_px(fk["coordinates"]))
        R = float(fk.get("radius", 120))
        rate = float(fk.get("rate", 6.0))
        dur = float(fk.get("sec", 1e9))
        life = 2.2
        first = max(0, int((t - life) * rate))
        for k in range(first, int(min(t, dur) * rate) + 1):
            born = k / rate
            age = t - born
            if age < 0 or age > life:
                continue
            g = _rng(k, c[0], c[1])
            p = c + g.uniform(-1, 1, 2) * R + np.array([10.0, 6.0]) * age      # drifts with the wind
            if age < 0.15:
                _circle(ax, p, 16, "#FFE08A", a * (1 - age / 0.15), 7.9)
            kk = age / life
            r = 12 + 20 * math.sqrt(kk)
            _circle(ax, p, r, "#202024", a * 0.95 * (1 - kk) ** 1.1, 7.88, edge="#F2EFE8", lw=1.8)
            _circle(ax, p + (r * 0.25, r * 0.25), r * 0.6, "#4A4A50", a * 0.6 * (1 - kk), 7.885)
        for gp in fk.get("from", []):                                          # tracers rising from the guns
            q = np.array(to_px(gp))
            for j in range(3):
                ph = (t * 1.7 + j / 3.0) % 1.0
                g = _rng(j, q[0], int(t * 1.7 + j / 3.0))
                aim = c + g.uniform(-1, 1, 2) * R * 0.6
                s0, s1 = q + (aim - q) * ph, q + (aim - q) * min(1.0, ph + 0.12)
                _line(ax, [s0, s1], "#FFB347", 2.4, a * 0.9 * (1 - ph), 7.86)


# ---------------------------------------------------------------- fire and smoke
def draw_fire(ax, p, t, size, wind_deg, smoke, alpha, seed=0.0, z=7.6):
    """One fire at pixel p, `t` seconds after it started: glow, flickering flames and a rolling plume."""
    if alpha <= 0.01 or t < 0:
        return
    grow = min(1.0, 0.25 + t / 1.5)
    s = size * grow
    w = math.radians(wind_deg)
    wd = np.array([math.cos(w), math.sin(w)])
    # smoke first (under the flames): puffs born every 0.22 s, rolling downwind for 6 s
    life, every = 6.0, 0.22
    # contrast first (phone rule): oil smoke as a charcoal plume with lighter rolling tops, never pure black
    col_a, col_b = ("#3E3A36", "#7B766F") if smoke == "black" else ("#8C8882", "#B9B5AE")
    for k in range(max(0, int((t - life) / every)), int(t / every) + 1):
        age = t - k * every
        if age < 0 or age > life:
            continue
        g = _rng(k, seed, p[0])
        kk = age / life
        drift = wd * (22 + 40 * size) * age ** 0.9 + g.normal(0, 1, 2) * 7 * age
        r = (12 + 70 * kk ** 0.7) * size * (0.8 + 0.4 * g.random())
        al = alpha * 0.7 * min(1.0, age / 0.4) * (1 - kk) ** 1.1
        light = g.random() < 0.35
        _circle(ax, p + drift + (0, r * 0.15 if light else 0), r * (0.8 if light else 1.0), col_b if light else col_a,
                al, z + (0.001 if light else 0))
    # glow and flames: overlapping blobs that flicker (several frequencies, never repeating visibly)
    fl = 0.75 + 0.25 * math.sin(t * 13.1 + seed) * math.sin(t * 7.3 + 1.7 * seed)
    _circle(ax, p, 70 * s * fl, "#FF8A2A", alpha * 0.18, z + 0.02)
    _circle(ax, p, 38 * s * fl, "#FFB347", alpha * 0.28, z + 0.03)
    for j in range(8):
        ph = t * (9 + j * 1.7) + j * 2.1 + seed
        off = np.array([math.sin(ph * 0.7 + j), math.cos(ph * 0.53 + 2 * j)]) * 11 * s + wd * 6 * s * (j % 3)
        r = (11 + 8 * (0.5 + 0.5 * math.sin(ph))) * s
        _circle(ax, p + off, r, FLAME[2 + j % 2], alpha * 0.85, z + 0.05)
        _circle(ax, p + off * 0.6, r * 0.55, FLAME[j % 2], alpha * 0.9, z + 0.06)


def draw_fires(ax, fires, palette):
    to_px = ax.transData.transform
    for f in fires:
        p = np.array(to_px(f["coordinates"]))
        draw_fire(ax, p, _t(f), float(f.get("size", 1.0)), float(f.get("wind", 300)), f.get("smoke", "black"),
                  float(f.get("alpha", 1.0)), seed=(p[0] * 0.013) % 7)


# ---------------------------------------------------------------- artillery and naval gunfire
def draw_guns(ax, guns, faction_colors, palette):
    to_px = ax.transData.transform
    for gn in guns:
        a = float(gn.get("alpha", 1.0))
        t = _t(gn)
        if a <= 0.01 or t < 0:
            continue
        tgt = np.array(to_px(gn["to"]))
        every, F = float(gn.get("every", 1.6)), float(gn.get("shell_sec", 1.1))
        spread, arc = float(gn.get("spread", 50)), float(gn.get("arc", 0.22))
        arrows = gn.get("kind") == "arrows"             # an arrow volley (Tyre, Dec 2026): thin dark shafts
        stop = float(gn.get("dur", 1e9))                 # no new shots after `dur` seconds
        for gi, gp in enumerate(gn["from"]):
            q = np.array(to_px(gp))
            lag = gi * every / max(1, len(gn["from"]))
            for k in range(max(0, int((t - lag - F - 1.6) / every)), int((t - lag) / every) + 1):
                fire = lag + k * every
                age = t - fire
                if age < 0 or fire > stop:
                    continue
                if arrows:
                    _arrow_volley(ax, q, tgt, age, F, spread, arc, a, _rng(gi, k, q[0]), gn.get("water", True),
                                  n=int(gn.get("arrow_n", 9)), length=float(gn.get("arrow_len", 15)),
                                  color=gn.get("arrow_color"), src=float(gn.get("src_spread", 0.0)))
                    continue
                g = _rng(gi, k, q[0])
                hit = tgt + g.uniform(-1, 1, 2) * spread
                if age < 0.16:                                 # muzzle flash
                    _circle(ax, q, 18 * (1 - age / 0.16) + 6, "#FFF6C8", a, 7.9)
                    _circle(ax, q, 30 * (1 - age / 0.16) + 8, "#FFB347", a * 0.45, 7.89)
                if age < 1.4:                                  # gun smoke
                    kk = age / 1.4
                    _circle(ax, q + (hit - q) / np.linalg.norm(hit - q) * 14 * kk + (6 * kk, 8 * kk), 8 + 16 * kk,
                            "#CFCBC2", a * 0.55 * (1 - kk), 7.7)
                u = age / F
                if 0 < u < 1:                                  # the shell on its arc, with a short bright trail
                    lift = np.array([0.0, 1.0]) * arc * np.linalg.norm(hit - q)
                    path = [q + (hit - q) * v + lift * 4 * v * (1 - v) for v in np.linspace(max(0, u - 0.12), u, 6)]
                    _line(ax, path, "#FFD27A", 2.6, a * 0.9, 7.85)
                    _circle(ax, path[-1], 3.5, "#FFFFFF", a, 7.86)
                _bomb_burst(ax, hit, age - F, palette, big=1.0, water=gn.get("water", False))


def _arrow_volley(ax, q, tgt, age, F, spread, arc, a, g, water=True, n=9, length=15.0, color=None, src=0.0):
    """A volley of about nine arrows on a high arc: short dark shafts with pale fletching; small splashes or
    nothing where they land (the target is a road head or a ship, not an explosion). `color` (e.g. off-white)
    draws light shafts with a dark casing, for volleys over dark ground (Thermopylae, Dec 2026); `length` and
    `n` make them longer and denser."""
    q0 = q
    for j in range(n):
        off = g.uniform(-1, 1, 2) * spread
        hit = tgt + off
        q = q0 + g.uniform(-1, 1, 2) * src              # `src_spread`: archers spread along a line, not one point
        u = (age - g.uniform(0, 0.25)) / F
        if 0 < u < 1:
            lift = np.array([0.0, 1.0]) * arc * np.linalg.norm(hit - q)
            p0 = q + (hit - q) * u + lift * 4 * u * (1 - u)
            u2 = max(0.0, u - 0.035)
            p1 = q + (hit - q) * u2 + lift * 4 * u2 * (1 - u2)
            d = (p0 - p1) / max(1e-6, np.linalg.norm(p0 - p1))
            tail = p0 - d * length
            if color:
                _line(ax, [tail, p0], "#0A0F18", 4.6, a * 0.8, 7.855)
                _line(ax, [tail, p0], color, 2.4, a, 7.86)
                _line(ax, [tail, tail + d * length * 0.27], "#C83E3B", 3.4, a, 7.87)
            else:
                _line(ax, [tail, p0], "#1A1410", 2.4, a, 7.86)
                _line(ax, [tail, tail + d * 4], "#EDE3C1", 2.8, a, 7.87)
        elif water and 1 <= u < 1.5:
            k = (u - 1) / 0.5
            _circle(ax, hit, 3 + 7 * k, "#E6F2F5", a * 0.6 * (1 - k), 7.8)


# ---------------------------------------------------------------- ships under way (icons[*].path)
def path_pos(ic, t):
    """Where a placed ship on a `path` is at beat second `t`: (lon/lat, direction of travel in lon/lat, progress
    0-1). Smooth start and stop; before path_at she is at the first point, afterwards at the last."""
    pts = np.asarray(ic["path"], float)
    at, dur = float(ic.get("path_at", 0.0)), max(0.5, float(ic.get("path_sec", 8.0)))
    v = min(1.0, max(0.0, (t - at) / dur))
    u = v * v * (3 - 2 * v)
    k = math.cos(math.radians(float(pts[:, 1].mean())))
    seg = np.diff(pts, axis=0)
    L = np.hypot(seg[:, 0] * k, seg[:, 1])
    cum = np.concatenate([[0.0], np.cumsum(L)])
    d = u * cum[-1]
    j = int(min(max(np.searchsorted(cum, d, "right") - 1, 0), len(L) - 1))
    f = (d - cum[j]) / max(L[j], 1e-12)
    return pts[j] + seg[j] * f, seg[j], u


# ---------------------------------------------------------------- ship fates (icons[*].fate)
def draw_ship_fate(ax, ic, pos, h, color, palette, alpha):
    """Draws a placed ship through its fate (`age` = seconds since fate_at); returns False before it begins."""
    kind = ic["type"]
    age = float(ic.get("since", 1e9)) - float(ic.get("fate_at", 2.0))
    if float(ic.get("since", 1e9)) > 1e8:
        age = 30.0                                             # held frames: the outcome
    if age < 0:
        return False
    fate = ic["fate"]
    sc = float(ic.get("scale", 1.0))
    L = SIZE_PX.get(kind, 74) * sc
    fwd = np.array([math.cos(h), math.sin(h)])
    side = np.array([-fwd[1], fwd[0]])
    seed = (pos[0] * 0.017) % 5
    # oil slick spreading from the hull, rings and bubbles while she settles
    slick = min(1.0, age / 8.0)
    if fate in ("list", "sink", "capsize", "explode"):
        _ellipse(ax, pos + side * 6 * slick, L * (0.55 + 0.45 * slick), L * (0.14 + 0.3 * slick), h,
                 "#0B0B0A", alpha * 0.42 * min(1.0, age / 1.5), 7.2)
        for j in range(3):
            ra = (age * 0.6 + j / 3.0) % 1.0
            if age < 9:
                ax.add_patch(Ellipse(ax.transData.inverted().transform(pos),
                                     *(2 * L * (0.45 + 0.7 * ra) * np.array(_px(ax))), fill=False,
                                     edgecolor="#FFFFFF", linewidth=1.2, alpha=alpha * 0.4 * (1 - ra), zorder=7.25))
    if fate == "explode":
        if age < 2.2:                                          # fireball, shock ring, debris
            k = age / 2.2
            R = max(L, 70.0)
            _circle(ax, pos, R * (0.6 + 1.3 * k ** 0.5), "#7A2A10", alpha * 0.55 * (1 - k), 7.93)
            _circle(ax, pos, R * (0.5 + 1.1 * k ** 0.5), "#FF7A1A", alpha * 0.85 * (1 - k), 7.94)
            _circle(ax, pos, R * (0.35 + 0.6 * k ** 0.5), "#FFF3B0", alpha * (1 - k) ** 1.5, 7.95)
            ax.add_patch(Ellipse(ax.transData.inverted().transform(pos), *(2 * R * (0.5 + 3.2 * k) * np.array(_px(ax))),
                                 fill=False, edgecolor="#FFFFFF", linewidth=3 * (1 - k) + 0.5, alpha=alpha * (1 - k),
                                 zorder=7.96))
            g = _rng(seed, 3)
            for j in range(14):
                ang = g.uniform(0, 2 * math.pi)
                _circle(ax, pos + np.array([math.cos(ang), math.sin(ang)]) * R * 2.2 * k ** 0.6 * g.uniform(0.5, 1),
                        4, "#FFD27A" if j % 3 == 0 else "#2A1A10", alpha * (1 - k), 7.96)
        _silhouette(ax, kind, pos, h, "#55504B", alpha * 0.95, sc, 7.4, edge="#D8D2CA", parts=[0])
        if ic.get("fire", True):                               # "fire": false when a persistent fire is set there
            draw_fire(ax, pos, age, 1.25 * sc, float(ic.get("wind", 300)), "black", alpha, seed=seed, z=7.6)
        return True
    if fate == "list":
        roll, sink = min(1.0, age / 3.0) * 0.45, 0.0
    elif fate == "sink":
        roll, sink = min(1.0, age / 3.0) * 0.3, _ease(max(0.0, age - 1.5) / 6.0)
    else:                                                      # capsize: rolls over to keel-up
        r0 = 0.45 if ic.get("from_list") else 0.0               # "from_list": she was already listing
        roll, sink = r0 + _ease(age / 3.5) * (math.pi - r0), _ease(max(0.0, age - 3.5) / 5.0) * 0.25
    squash = max(0.18, abs(math.cos(roll)))
    upturned = roll > math.pi / 2
    shift = side * L * 0.12 * math.sin(min(roll, math.pi / 2))
    face = KEEL if upturned else color
    hull_a = alpha * (1.0 - 0.75 * sink)
    _silhouette(ax, kind, pos + shift, h, face, hull_a, sc, 7.4, edge="#FFFFFF" if not upturned else "#E8D5C8",
                squash=squash, parts=[0] if upturned else None)
    if sink > 0:                                               # water closing over the hull
        _silhouette(ax, kind, pos + shift, h, "#1E4E7A", alpha * 0.6 * sink, sc * 1.02, 7.45, edge=None,
                    squash=squash, parts=[0])
    if age < 8:                                                # air escaping: bubbles popping along the hull
        g = _rng(seed, int(age * 6))
        for j in range(5):
            _circle(ax, pos + fwd * g.uniform(-0.45, 0.45) * L + side * g.uniform(-0.2, 0.2) * L,
                    g.uniform(2, 5), "#FFFFFF", alpha * 0.8, 7.47)
    return True


LIVE_KEYS = ("flights", "flak", "guns", "fires", "tilt")


def first_hit(fl):
    """Seconds from a flight's start to its first impact (attack runs) or its arrival (formations); the same
    geometry as draw_flights, so a word-cued hit (engine/explainer.py, `hit_cue`) lands on its frame."""
    fly = float(fl.get("fly_sec", 6.0))
    return {"dive": fly + 0.62 * 2.6 + 0.35, "torpedo": fly + 0.55 * 2.6 + float(fl.get("torpedo_sec", 1.8)),
            "level": fly + 0.8 * 3.0}.get(fl.get("attack"), fly)


def is_live(story, i):
    """True when beat i has motion that must be drawn on every frame (or an earlier fire still burns)."""
    b = story["beats"][i]
    if any(b.get(k) for k in LIVE_KEYS) or any(ic.get("fate") for ic in b.get("icons", [])):
        return True
    from engine import explainer                       # word-cued elements and the clean look need every frame
    if explainer.is_live(b) or explainer.clean(story):
        return True
    return any(f.get("persist") for e in story["beats"][:i] for f in e.get("fires", []))


# ---------------------------------------------------------------- sound: the same timings as the pictures
def sound_events(beat, lead):
    """(effect id, seconds into the beat, gain, pan -1..1 from the screen position) for every motion event of this
    beat, so engine/sound_design.py places each sound on the frame where it happens."""
    ev = []
    t0 = lead - 0.4                                              # elements are timed from the clock's arrival
    view = beat.get("camera_bbox")

    def pan(xy):
        return 0.0 if not view else max(-1.0, min(1.0, 2 * (xy[0] - view[0]) / max(1e-9, view[2] - view[0]) - 1))

    for fl in beat.get("flights", []):
        s = t0 + float(fl.get("start", 0.0))
        fly, n, gap = float(fl.get("fly_sec", 6.0)), int(fl.get("count", 6)), float(fl.get("peel_gap", 0.7))
        ev.append(("bomber_formation" if fl.get("type", "plane") == "plane" and not fl.get("attack") else
                   "prop_fighter_flyby", s + max(0.0, fly - 4.0), 0.9, pan(fl["to"])))
        targets = fl.get("targets", [fl["to"]])
        for i in range(n if fl.get("attack") else 0):
            peel = s + fly + i * gap
            tg = targets[i % len(targets)]
            if fl["attack"] == "dive":
                if i % 2 == 0:
                    ev.append(("dive_bomber", peel - 0.4, 0.8, pan(tg)))
                ev.append(("bomb_impact", peel + 0.62 * 2.6 + 0.35, 0.95, pan(tg)))
            elif fl["attack"] == "torpedo":
                ev.append(("torpedo_hit", peel + 0.55 * 2.6 + float(fl.get("torpedo_sec", 1.8)), 1.0, pan(tg)))
            else:
                ev.append(("bomb_impact", peel + 0.8 * 3.0, 0.85, pan(tg)))
    for fk in beat.get("flak", []):
        s = t0 + float(fk.get("start", 0.0))
        for k in range(3):
            ev.append(("flak_aa_fire", s + k * 5.5, 0.75, pan(fk["coordinates"])))
    for f in beat.get("fires", []):
        ev.append(("fire_large", t0 + float(f.get("start", 0.0)), 0.6, pan(f["coordinates"])))
    for gn in beat.get("guns", []):
        s = t0 + float(gn.get("start", 0.0))
        if gn.get("kind") == "arrows":                  # a volley every few seconds while the archers shoot
            dur = min(float(gn.get("dur", 6.0)), 12.0)
            k = 0.0
            while k <= dur:
                ev.append(("arrow_volley", s + k, 0.8, pan(gn["from"][0])))
                k += 4.5
            continue
        ev.append(("naval_gun_salvo" if gn.get("naval") else "artillery_salvo", s, 0.9, pan(gn["from"][0])))
        ev.append(("artillery_salvo", s + 5.5, 0.8, pan(gn["from"][0])))
    for ic in beat.get("icons", []):
        if ic.get("path"):
            oared = ic.get("type") in ("galley", "fireship")     # ancient ships row: oars, not engines
            ev.append(("oars_rowing" if oared else "warship_underway", float(ic.get("path_at", 0.0)),
                       0.6 if oared else 0.8, pan(ic["path"][0])))
        if ic.get("burning_at") is not None:
            ev.append(("fire_large", float(ic["burning_at"]), 0.8, pan(ic["coordinates"])))
        if ic.get("hit_at") is not None:
            ev.append(("bomb_impact", float(ic["hit_at"]), 0.9, pan(ic["coordinates"])))
        if ic.get("fate"):
            at = float(ic.get("fate_at", 2.0))                      # icons run on seconds into the beat
            cue = {"explode": "ship_magazine_explosion", "capsize": "ship_alarm"}.get(ic["fate"], "torpedo_hit")
            if ic.get("type") in ("galley", "fireship"):       # an ancient hull goes down with a splash
                cue = "splash_heavy"
            ev.append((cue, at, 1.1 if ic["fate"] == "explode" else 0.7, pan(ic["coordinates"])))
    if beat.get("squads"):                                       # ancient formations: men driven into the water
        from engine.squads import sound_events as squad_events
        for at, cue, g in squad_events(beat):
            ev.append((cue, at, g, 0.0))
    return ev
