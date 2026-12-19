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
    # WWII additions (D-Day film, Dec 2026): a straight-winged propeller plane (transports and bombers), a long-winged
    # glider, a boxy landing craft with its bow ramp, and a naval shell
    "plane": [_mirror([(0.50, 0), (0.44, 0.05), (0.12, 0.06), (0.10, 0.50), (-0.02, 0.50), (-0.04, 0.06),
                       (-0.36, 0.05), (-0.42, 0.20), (-0.50, 0.20), (-0.47, 0.04), (-0.52, 0.02)])],
    "glider": [_mirror([(0.50, 0), (0.40, 0.04), (0.06, 0.05), (0.04, 0.56), (-0.05, 0.56), (-0.07, 0.05),
                        (-0.40, 0.04), (-0.44, 0.17), (-0.50, 0.17), (-0.48, 0.03), (-0.52, 0.02)])],
    "landing_craft": [np.array([(0.50, 0.20), (-0.50, 0.17), (-0.50, -0.17), (0.50, -0.20)]),
                      np.array([(0.36, 0.20), (0.50, 0.20), (0.50, -0.20), (0.36, -0.20)])],
    "shell": [_mirror([(0.50, 0), (0.05, 0.20), (-0.50, 0.12)])],
    # Pearl Harbor (Dec 2026): a two-man midget submarine, cigar hull with a small conning tower
    "midget_sub": [_mirror([(0.50, 0), (0.42, 0.09), (-0.36, 0.10), (-0.46, 0.06), (-0.50, 0.02)]),
                   np.array([(0.00, 0.045), (0.14, 0.045), (0.14, -0.045), (0.00, -0.045)])],
    # Siege of Tyre (Dec 2026): an oared warship (trireme/quinquereme: slim hull, bronze ram at the bow, a deck
    # stripe; oars drawn and swept by draw_oars) and Arrian's fire ship (2.19.1: a broad horse transport, two masts
    # at the bow with yards carrying cauldrons, stern weighted down)
    "galley": [_mirror([(0.56, 0), (0.46, 0.025), (0.42, 0.07), (0.28, 0.10), (-0.36, 0.095), (-0.47, 0.06),
                        (-0.52, 0.02)]),
               np.array([(-0.30, 0.025), (0.30, 0.025), (0.30, -0.025), (-0.30, -0.025)])],
    "fireship": [_mirror([(0.50, 0), (0.40, 0.15), (-0.44, 0.17), (-0.50, 0.11)]),
                 np.array([(0.18, 0.30), (0.23, 0.30), (0.23, -0.30), (0.18, -0.30)]),
                 np.array([(0.30, 0.30), (0.35, 0.30), (0.35, -0.30), (0.30, -0.30)])],
}
OARED = {"galley"}
OAR_HZ = 0.75                             # strokes per second (a fast trireme stroke rate)
# Phone-first sizes (owner rule, 1 Dec 2026): a 1080p frame shows at about a third of its size on a phone, so
# every symbol is at least ~18 px there
SIZE_PX = {"missile": 56, "drone": 50, "jet": 62, "warship": 74, "tanker": 80, "tank": 52,
           "plane": 66, "glider": 62, "landing_craft": 42, "shell": 20, "midget_sub": 50,
           "galley": 70, "fireship": 78}
FLYING = {"missile", "drone", "jet", "plane", "glider", "shell"}
BOATS = {"landing_craft"}                 # time-animated like the flyers, but with a wake instead of a contrail
AIRCRAFT = {"jet", "plane", "glider"}     # carry on past the target and fade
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
    from matplotlib.colors import to_rgb as _rgb
    if sum(w * v for w, v in zip((0.3, 0.59, 0.11), _rgb(color))) > 0.75:
        edge = "#0A0F18"                                  # a white ship (Tyre film) gets a dark outline
    for k, part in enumerate(SHAPES[kind]):
        pts = (part * L) @ rot.T + (px, py)
        detail = k > 0
        face = edge if (detail and kind in ("tanker", "warship", "midget_sub")) else color
        if detail and kind == "galley":
            face = "#0A0F18" if edge == "#0A0F18" else "#FFFFFF"
        if detail and kind == "fireship":
            face = "#6B4A2A"                                    # the bow yards (timber)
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


def draw_oars(ax, px, py, heading_rad, palette, t=None, alpha=1.0, scale=1.0, n=7, zorder=7.58, speed=1.0):
    """Oar banks on both sides of a galley, sweeping on the stroke (`t` seconds; None = oars at rest, level).
    `speed` 0..1 scales the stroke (0 = shipped oars, still)."""
    if alpha <= 0.01:
        return
    inv = ax.transData.inverted()
    L = SIZE_PX["galley"] * scale * palette.get("arrow_scale", 1.0)
    c, s_ = math.cos(heading_rad), math.sin(heading_rad)
    rot = np.array([[c, -s_], [s_, c]])
    ph = 0.0 if t is None else math.sin(2 * math.pi * OAR_HZ * t) * speed
    for sgn in (1, -1):
        for k in range(n):
            x = -0.28 + 0.52 * k / (n - 1)
            base = np.array([x, 0.095 * sgn])
            tip = np.array([x - 0.10 + 0.075 * ph, 0.30 * sgn])
            pts = (np.array([base, tip]) * L) @ rot.T + (px, py)
            ax.plot(*inv.transform(pts).T, color="#F5F3EE", linewidth=1.6, alpha=0.9 * alpha,
                    solid_capstyle="round", zorder=zorder)


def draw_burst(ax, px, py, palette, alpha=1.0, size=24, zorder=7.7):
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


# ---------------------------------------------------------------- animation (seconds into the beat)
# Owner feedback, 1 Dec 2026: symbols must move like the real thing, not slide like a still picture. Everything
# below is timed by `since` (seconds into the beat, set by engine/timeline.py); held frames and previews get the
# finished state (since = 1e9): faint trails linking launch and target, no symbols in the air.
FLIGHT_SEC = {"missile": 2.2, "drone": 3.2, "jet": 2.0, "plane": 3.0, "glider": 3.0, "shell": 1.2,
              "landing_craft": 4.5}
SALVO_GAP, WAVE_GAP, FIRST_LAUNCH = 0.35, 3.2, 0.6
BURST_SEC = 0.9
_HOLD_SINCE = 12.0          # placed ships and tanks: where they are once the beat's motion is over


def _ease_in(u):            # launches accelerate, then cruise
    return u * u * (3.0 - 2.0 * u) * 0.35 + u * 0.65


def _at(route, frac, cut):
    part, _ = cut(route, min(max(frac, 0.0), 1.0))
    if len(part) < 2:
        return part[-1], 0.0, part
    d = part[-1] - part[max(0, len(part) - 4)]
    return part[-1], math.atan2(d[1], d[0]), part


def _line(ax, pts, color, lw, alpha, z):
    if len(pts) >= 2 and alpha > 0.01:
        ax.plot(*ax.transData.inverted().transform(pts).T, color=color, linewidth=lw, alpha=alpha,
                solid_capstyle="round", zorder=z)


def animate_burst(ax, px, py, age, palette, size=24, zorder=7.7):
    """Impact `age` seconds after it lands: a bright flash that shrinks while a ring expands and fades."""
    if age < 0 or age > BURST_SEC:
        return
    k = age / BURST_SEC
    draw_burst(ax, px, py, palette, alpha=1.0 - k, size=size * (1.25 - 0.6 * k), zorder=zorder)
    inv = ax.transData.inverted()
    ax.plot(*inv.transform((px, py)), marker="o", markersize=size * (1.2 + 4.0 * k), markerfacecolor="none",
            markeredgecolor=BURST, markeredgewidth=2.5 * (1 - k) + 0.5, alpha=0.8 * (1 - k), zorder=zorder - 0.02)


def animate_flight(ax, vec, route, color, palette, cut):
    """Strike vector with a flying symbol (vector keys "icon": missile | drone | jet, "salvo": n per wave,
    "waves": number of waves, default 2; "launch": seconds into the beat of the first launch). Each projectile
    flies the route in about 2-3 s with a contrail, lands with an animated burst; the route stays as a faint
    trail linking launch point and target, so it is always clear what hit what."""
    kind = vec["icon"]
    since = float(vec.get("since", 1e9))
    F = float(vec.get("flight_sec", FLIGHT_SEC[kind]))
    n = max(1, int(vec.get("salvo", 1)))
    move_dur = float(vec.get("move_dur", 0.0))
    if since >= 1e8:                      # held frame: everything has landed
        t0, waves = 0.0, 1
    elif move_dur > 0:
        # first wave once the camera has mostly arrived; then waves until the beat's motion ends
        t0 = float(vec.get("launch", 0.4 * move_dur))
        waves = int(vec.get("waves", max(1, int((0.97 * move_dur - t0 - F) / WAVE_GAP) + 1)))
    else:
        t0, waves = float(vec.get("launch", FIRST_LAUNCH)), max(1, int(vec.get("waves", 2)))
    launches = [t0 + w * WAVE_GAP + k * SALVO_GAP for w in range(waves) for k in range(n)]
    if since < launches[0]:
        return
    edge = palette.get("figure_edge", "#FFFFFF")
    # the link between launch point and target: grows with the first flight, then stays faint
    first = min(1.0, max(0.0, (since - launches[0]) / F))
    link_alpha = 0.55 if since < launches[-1] + F + 1.0 else 0.38
    _, _, part = _at(route, _ease_in(first), cut)
    _line(ax, part, edge, 6.0, link_alpha * 0.45, 6.9)
    _line(ax, part, color, 3.2, link_alpha, 6.95)
    for tl in launches:
        u = (since - tl) / F
        if 0.0 < u < 1.0:
            head, heading, part = _at(route, _ease_in(u), cut)
            tail = part[-min(len(part), 16):]
            if kind in BOATS:                                    # a V-shaped wake opening behind the boat
                L = SIZE_PX[kind] * palette.get("arrow_scale", 1.0)
                fwd = np.array([math.cos(heading), math.sin(heading)]); side = np.array([-fwd[1], fwd[0]])
                stern = head - fwd * L * 0.5
                for sgn in (1, -1):
                    _line(ax, np.array([stern, stern - fwd * L * 1.1 + side * sgn * L * 0.45]), "#FFFFFF", 2.0, 0.55, 7.5)
            else:
                for j in range(len(tail) - 1):                   # contrail, fading backwards
                    _line(ax, tail[j:j + 2], "#FFFFFF", 3.4 if kind != "shell" else 2.6,
                          0.75 * (j + 1) / len(tail), 7.55)
            draw_icon(ax, kind, head[0], head[1], heading, color, palette)
        elif u >= 1.0 and vec.get("impact", kind not in BOATS):
            animate_burst(ax, route[-1][0], route[-1][1], since - (tl + F), palette,
                          size=16 if kind == "shell" else 24)
        if u >= 1.0 and kind in AIRCRAFT:
            if since - (tl + F) < 0.6:                            # aircraft carry on past the target and fade
                d = route[-1] - route[-4]
                h = math.atan2(d[1], d[0])
                a = since - (tl + F)
                p = route[-1] + np.array([math.cos(h), math.sin(h)]) * 90 * a
                draw_icon(ax, kind, p[0], p[1], h, color, palette, alpha=1.0 - a / 0.6)


def ride_arrow(ax, vec, route, color, palette, cut):
    """Ships and tanks on a growing arrow (vector key "icon"): the symbol sits just ahead of the arrow head and
    stays at the end. Flying symbols are drawn by animate_flight instead."""
    kind = vec.get("icon")
    if kind not in SHAPES or kind in FLYING:
        return
    head, heading, part = _at(route, float(vec.get("progress", 1.0)), cut)
    if len(part) < 2:
        return
    ahead = SIZE_PX[kind] * 0.7 * palette.get("arrow_scale", 1.0)
    head = head + ahead * np.array([math.cos(heading), math.sin(heading)])
    draw_icon(ax, kind, head[0], head[1], heading, color, palette)


def draw_beat_icons(ax, icons, faction_colors, palette):
    """Placed symbols (beat key "icons") that move: ships steam along their heading with a wake, tanks roll
    with dust, a hit ship flashes and then trails smoke. Speed = "drift" px per 10 s (default 0 = moored)."""
    inv = ax.transData.inverted()
    for ic in icons:
        a = float(ic.get("alpha", 1.0))
        if ic.get("appear_at") is not None:                           # fades in on its word (icon "appear_cue")
            a *= float(np.clip((float(ic.get("since", 1e9)) - float(ic["appear_at"])) / 0.5, 0.0, 1.0))
        if ic.get("vanish_at") is not None:                           # fades out on its word (icon "vanish_cue")
            a *= float(np.clip(1.0 - (float(ic.get("since", 1e9)) - float(ic["vanish_at"])) / 0.6, 0.0, 1.0))
            if a <= 0.01:
                continue
        if a <= 0.01:
            continue
        kind = ic["type"]
        since = min(float(ic.get("since", 1e9)), _HOLD_SINCE)
        px, py = ax.transData.transform(ic["coordinates"])
        h = math.radians(float(ic.get("heading", 0.0)))
        fwd = np.array([math.cos(h), math.sin(h)])
        side = np.array([-fwd[1], fwd[0]])
        speed = float(ic.get("drift", 0.0)) / 10.0                    # px per second
        bob = 1.5 * math.sin(since * 2.1 + px * 0.01) if kind in ("tanker", "warship") else 0.0
        pos = np.array([px, py]) + fwd * speed * since + side * bob
        if ic.get("path"):                                            # under way along a route (motion_fx.path_pos)
            from engine.motion_fx import path_pos
            ll, dv, u = path_pos(ic, float(ic.get("since", 1e9)))
            p0 = ax.transData.transform(ll)
            d = ax.transData.transform(ll + dv * 1e-3) - p0
            if np.hypot(*d) > 1e-6 and not ic.get("keep_heading"):   # parked aircraft slide sideways
                h = math.atan2(d[1], d[0])
            fwd = np.array([math.cos(h), math.sin(h)])
            side = np.array([-fwd[1], fwd[0]])
            pos = p0 + side * bob
            speed = 1.0 if 0.0 < u < 1.0 else 0.0                     # wake only while she is moving
        color = ic.get("color") or ("#B9B2A3" if ic.get("faction") == "neutral" else
                                    faction_colors.get(ic.get("faction", "primary"), "#283868"))
        L = SIZE_PX.get(kind, 40) * float(ic.get("scale", 1.0)) * palette.get("arrow_scale", 1.0)
        if speed > 0 and kind in ("tanker", "warship"):
            stern = pos - fwd * L * 0.5
            for sgn in (1, -1):                                       # a V-shaped wake opening behind the stern
                _line(ax, np.array([stern, stern - fwd * L * 0.9 + side * sgn * L * 0.35]), "#FFFFFF", 1.4, 0.35 * a, 7.5)
        if speed > 0 and kind == "tank":
            for j in range(4):                                        # dust puffs left behind, fading
                q = pos - fwd * (L * 0.6 + j * 9) + side * (3 if j % 2 else -3)
                ax.plot(*inv.transform(q), marker="o", markersize=5 + 2 * j, color="#D9C9A8", markeredgecolor="none",
                        alpha=(0.45 - 0.1 * j) * a, zorder=7.5)
        if ic.get("fate"):                                            # list / sink / capsize / explode
            from engine.motion_fx import draw_ship_fate
            if draw_ship_fate(ax, ic, pos, h, color, palette, a):
                continue
        if kind in OARED:                                             # rowing while under way, oars level at rest
            draw_oars(ax, pos[0], pos[1], h, palette, t=float(ic.get("since", 0.0)) % 1e4, alpha=a,
                      scale=float(ic.get("scale", 1.0)), speed=1.0 if (speed > 0 or ic.get("rowing")) else 0.0)
        draw_icon(ax, kind, pos[0], pos[1], h, color, palette, alpha=a, scale=float(ic.get("scale", 1.0)))
        if ic.get("burning_at") is not None:                          # the fire ship set alight on its word
            age = float(ic.get("since", 1e9)) - float(ic["burning_at"])
            if age >= 0:
                from engine.motion_fx import draw_fire
                draw_fire(ax, pos + fwd * L * 0.2, min(age, 60.0), float(ic.get("fire_size", 0.9)),
                          float(ic.get("wind", 0)), "black", a, seed=(px * 0.013) % 7, z=7.7)
        if ic.get("hit"):
            hit_at = ic.get("hit_at", 0.55 * float(ic["move_dur"]) if ic.get("move_dur") else 2.0)
            age = float(ic.get("since", 1e9)) - float(hit_at)
            if 0 <= age <= BURST_SEC:
                animate_burst(ax, pos[0], pos[1], age, palette, size=22)
            if age > 0:                                               # smoke rising from the ship
                for j in range(5):
                    rise = (age * 14 + j * 11) % 55
                    q = pos + np.array([j * 2.5 - 5, 8 + rise])
                    ax.plot(*inv.transform(q), marker="o", markersize=6 + rise * 0.18, color="#5A5650",
                            markeredgecolor="none", alpha=0.55 * (1 - rise / 55) * a, zorder=7.65)


def draw_drops(ax, drops, faction_colors, palette):
    """Parachute drops (beat key "drops": [{coordinates, radius_km (default 5), count (default 36), faction,
    "start": seconds}]): canopies open one after another at scattered spots around the drop zone (the scattering is
    real, but shown schematically), drift down and leave a small dot where each stick landed. Timed by `since`."""
    inv = ax.transData.inverted()
    for d in drops:
        a = float(d.get("alpha", 1.0))
        if a <= 0.01:
            continue
        since = float(d.get("since", 1e9))
        lon0, lat0 = d["coordinates"]
        r_km = float(d.get("radius_km", 5.0))
        n = int(d.get("count", 36))
        color = faction_colors.get(d.get("faction", "primary"), "#283868")
        rng = np.random.default_rng(int(abs(lon0 * 1000 + lat0 * 10)) % (2 ** 31))
        span = float(d.get("span_sec", 6.0))
        t0 = float(d.get("start", 0.0))
        for k in range(n):
            ang, rad = rng.uniform(0, 2 * math.pi), r_km * math.sqrt(rng.uniform(0, 1))
            lon = lon0 + rad * math.cos(ang) / (111.0 * math.cos(math.radians(lat0)))
            lat = lat0 + rad * math.sin(ang) / 111.0
            age = since - (t0 + span * k / n)
            if age < 0:
                continue
            px, py = ax.transData.transform((lon, lat))
            if age < 1.6:                                  # canopy opens (overshoot), drifts down, shrinks
                from engine.highlight import ease_out_back
                s = ease_out_back(min(1.0, age / 0.35)) * (1.0 - 0.45 * max(0.0, (age - 0.4) / 1.2))
                y = py + 26 * (1.0 - age / 1.6)
                ax.plot(*inv.transform((px, y)), marker="o", markersize=max(1.0, 15 * s), color="#FFFFFF",
                        markeredgecolor=color, markeredgewidth=2.0, alpha=0.95 * a, zorder=7.7)
                _line(ax, np.array([[px, y - 7 * s], [px, y - 16 * s]]), "#FFFFFF", 1.2, 0.8 * a, 7.69)
            else:                                          # landed: a small dot stays
                ax.plot(*inv.transform((px, py)), marker="o", markersize=5, color=color, markeredgecolor="#FFFFFF",
                        markeredgewidth=1.0, alpha=0.9 * a, zorder=7.4)
