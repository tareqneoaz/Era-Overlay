"""A section through a settlement mound, built on the narrator's words (Troy, Dec 2026; the film's visual identity,
owner's audit of 20 Dec 2026: "the cross-section is the visual identity").

Cue {"type": "diagram", "kind": "mound_section", "at": word, "until": word,
     "layers": [{"name": "I", "h": 1.5, "color": "#..."}, ...]   bottom to top (illustrative thicknesses),
     "split": {"VII": ["VIIa", "VIIb"]}                          a band drawn in two halves (lower, upper),
     "trench": {"x": 0.62, "top_w": 0.34, "floor_w": 0.16, "label": "SCHLIEMANN'S TRENCH"},
     "steps": {key: word, ...},                                  each part arrives on its word (keys below),
     "callouts": [{"step", "band", "title", "sub", "color", "until"}],
     "bracket": {"step", "from", "to", "label", "until"},
     "light": [{"step", "band", "color", "mark": "crack"|"scorch"|None, "dim_others": bool}],
     "wall": {"step", "label"}, "glow": {"step", "bands": [...]}, "headline": {"step", "text"},
     "portrait": {"img", "name", "role", "credit", "until"}      a photograph in the right column at first,
     "note": "Diagram, not to scale"}

Steps: "bands" (band boundaries draw one by one from the bottom, 0.32 s apart), "names" (numerals pop in), and any
key a callout, light, bracket, wall, glow or words entry names. Times come from engine/explainer.resolve (`_steps`,
seconds after the card's own word). The card fills the frame above the caption band; the bottom 15% stays clear.
Everything here is a diagram: layer thicknesses, the trench's shape and the wall inset are illustrative and said so in
`note` and the film's meta.loss_note.
"""
import math

import numpy as np
from matplotlib.colors import to_rgba
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle
import matplotlib.patheffects as pe

INK = "#F5F3EE"
RED = "#E0483F"
GOLD = "#F2C14E"
CARD = "#121A23"


def _smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _back(x, s=1.4):
    x = min(1.0, max(0.0, x))
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def draw_mound_section(hud, c, FW, FH, a, t, fonts=("DejaVu Sans",)):
    S = FH / 1080.0
    vertical = FH > FW
    if vertical:
        S = min(S, FW / 1180.0)
    # "cut_in": a scene that continues the previous scene's section starts at full strength, so the map never
    # shows through at the join; the previous scene's section fades out on top of it (Troy rough cut, segments 4-5)
    k = 1.0 if c.get("cut_in") else _smooth(t / 0.45)
    if k <= 0.01:
        return
    A = a * k
    fam = list(fonts)
    steps = c.get("_steps") or {}

    def since(key, lag=0.0):
        v = steps.get(key)
        return -1e9 if v is None else t - float(v) - lag

    def on(key, dur=0.6, lag=0.0):
        return _smooth(since(key, lag) / dur)

    def off(entry):
        u = entry.get("until")
        return 1.0 if u is None else 1.0 - on(u, 0.5)

    # ---- the card and the section's box
    if vertical:
        cx0, cw = 30 * S, FW - 60 * S
        cy0, ch = FH * 0.30, FH * 0.40
        sx0, sx1 = cx0 + 60 * S, cx0 + cw - 40 * S
        lab_x = None
    else:
        cx0, cw = 70 * S, FW - 140 * S
        cy0, ch = 170 * S, FH - 230 * S
        sx0, sx1 = cx0 + 60 * S, cx0 + cw * 0.60
        lab_x = sx1 + 70 * S
    hud.add_patch(FancyBboxPatch((cx0, cy0), cw, ch, boxstyle=f"round,pad=0,rounding_size={12 * S}",
                                 facecolor=to_rgba(CARD, 0.92 * A), edgecolor=to_rgba(INK, 0.30 * A),
                                 linewidth=1.0, zorder=11))
    layers = c.get("layers", [])
    tot = sum(float(L.get("h", 1.0)) for L in layers) or 1.0
    rock_y = cy0 + 64 * S
    peak_y = cy0 + ch - (150 if lab_x is not None else 90) * S     # a sky band above the hill for the words
    edge_y = peak_y - 60 * S
    xs = np.linspace(sx0, sx1, 160)
    mid = (sx0 + sx1) / 2
    surf = edge_y + (peak_y - edge_y) * (1 - ((xs - mid) / ((sx1 - sx0) / 2)) ** 2)

    sec = hud
    cam = c.get("camera")
    if cam:                                 # a camera inside the section: an inset axes over the card, zoomed
        sec = hud.inset_axes([cx0, cy0, cw, ch], transform=hud.transData, zorder=11.1)
        sec.axis("off")
        sec.patch.set_alpha(0.0)
        ccx, ccy = cx0 + cw / 2, cy0 + ch / 2

        def key_view(k):
            z = float(k.get("z", 1.0))
            fx, fy = k.get("focus", [0.5, 0.5])
            px, py = sx0 + fx * (sx1 - sx0), rock_y + fy * (peak_y - rock_y)
            w, h = cw / z, ch / z
            x0 = min(max(px - w / 2, cx0), cx0 + cw - w)
            y0 = min(max(py - h / 2, cy0), cy0 + ch - h)
            return np.array([x0, y0, w, h])
        v = key_view(cam[0])
        for k_ in cam[1:]:
            u = _smooth(since(k_["step"]) / float(k_.get("dur", 2.0))) if k_.get("step") in steps else 0.0
            if u > 0:
                v = v + (key_view(k_) - v) * u
        sec.set_xlim(v[0], v[0] + v[2])
        sec.set_ylim(v[1], v[1] + v[3])

    def boundary(z):                       # depth z (from the top, in the layers' units) -> y along xs
        f = z / tot
        return surf * (1 - f) + rock_y * f

    # bands, top to bottom in depth; listed bottom to top in the cue
    order = list(reversed(layers))
    tops, z = {}, 0.0
    for L in order:
        tops[L["name"]] = (z, z + float(L.get("h", 1.0)))
        z += float(L.get("h", 1.0))
    nb = len(layers)
    built = 1e3 if c.get("prebuilt") else since("bands")
    lights = [L for L in c.get("light", []) if since(L["step"]) > -1e8]
    dimming = max([on(L["step"]) * off(L) for L in lights if L.get("dim_others")] + [0.0])
    lit = {}
    for L in lights:
        lit[L["band"]] = max(lit.get(L["band"], 0.0), on(L["step"]) * off(L))
    split = c.get("split", {})
    for i, L in enumerate(layers):                  # i = 0 is the bottom band
        z0, z1 = tops[L["name"]]
        shown = _smooth((built - 0.32 * i) / 0.35) if built > -1e8 else 0.0
        y_top, y_bot = boundary(z0), boundary(z1)
        base = to_rgba(L.get("color", "#8C7A5B"))
        parts = [(L["name"], y_top, y_bot)]
        if L["name"] in split:                      # lower and upper halves (Troy VIIa below VIIb)
            ym = (y_top + y_bot) / 2
            lo, hi = split[L["name"]]
            parts = [(hi, y_top, ym), (lo, ym, y_bot)]
        for name, yt, yb in parts:
            g = lit.get(name, 0.0)
            dim = dimming * (1 - g)
            col = np.array(base[:3]) * (1 - 0.55 * dim)
            alpha = A * (0.18 + 0.82 * shown)
            sec.add_patch(Polygon(np.c_[np.r_[xs, xs[::-1]], np.r_[yt, yb[::-1]]], closed=True,
                                  facecolor=to_rgba(col, alpha), edgecolor="none", zorder=11.2))
            if g > 0.01:
                now = [x for x in lights if x["band"] == name and on(x["step"]) * off(x) > 0.01] or \
                    [x for x in lights if x["band"] == name]
                lc = now[-1].get("color", GOLD)            # the latest light on this band (ember, then red)
                sec.add_patch(Polygon(np.c_[np.r_[xs, xs[::-1]], np.r_[yt, yb[::-1]]], closed=True,
                                      facecolor=to_rgba(lc, 0.62 * A * g), edgecolor=to_rgba(lc, A * g),
                                      linewidth=2.4, zorder=11.3))
                mark = now[-1].get("mark")
                if mark:
                    _mark(hud, mark, xs, yt, yb, A * g, S)
        if shown > 0.01:                            # the band's lower boundary, drawn left to right
            n = max(2, int(len(xs) * shown))
            sec.plot(xs[:n], y_bot[:n], color=to_rgba("#0A0F18", 0.8 * A), linewidth=1.6 * S, zorder=11.35)
        if L["name"] in split and shown > 0.5:
            ym = (y_top + y_bot) / 2
            sec.plot(xs, ym, color=to_rgba("#0A0F18", 0.35 * A), linewidth=1.0 * S, linestyle=(0, (4, 3)),
                     zorder=11.35)
    # bedrock and the grass line
    sec.add_patch(Rectangle((sx0, cy0 + 24 * S), sx1 - sx0, rock_y - cy0 - 24 * S,
                            facecolor=to_rgba("#4A4C50", A), edgecolor="none", zorder=11.2))
    for hx in np.arange(sx0 - 40 * S, sx1, 34 * S):
        x_a, x_b = max(sx0, hx), min(sx1, hx + 40 * S)
        if x_b > x_a:
            sec.plot([x_a, x_b], [cy0 + 24 * S + (x_a - hx) * 0.0, rock_y - 4 * S], color=to_rgba("#3A3C40", A),
                     linewidth=2.0 * S, zorder=11.25)
    sec.plot(xs, surf, color=to_rgba("#7E9A4E", A), linewidth=5 * S, zorder=11.4, solid_capstyle="round")
    # numerals inside the bands, on the left
    nm = since("names")
    for i, L in enumerate(layers):
        u = _back((nm - 0.12 * i) / 0.35) if nm > -1e8 else 0.0
        if u <= 0.01:
            continue
        z0, z1 = tops[L["name"]]
        j = 6
        yc = (boundary(z0)[j] + boundary(z1)[j]) / 2
        g = max([lit.get(L["name"], 0.0)] + [lit.get(p, 0.0) for p in split.get(L["name"], [])])
        sec.text(xs[j] + 14 * S, yc, L.get("label", L["name"]), fontsize=30 * S * max(0.3, u) / 1.39,
                 color=to_rgba("#FFFFFF", A * (1 - 0.5 * dimming * (1 - g))), ha="left", va="center",
                 fontweight="bold", family=fam, zorder=11.7,
                 path_effects=[pe.withStroke(linewidth=4 * S, foreground=to_rgba("#000000", 0.6 * A))])
    # the trench: a cut from the surface to the rock, its edge red
    tr = c.get("trench")
    if tr:
        tx = sx0 + (sx1 - sx0) * float(tr.get("x", 0.62))
        hw, fw = (sx1 - sx0) * float(tr.get("top_w", 0.34)) / 2, (sx1 - sx0) * float(tr.get("floor_w", 0.16)) / 2
        ys = lambda x: float(np.interp(x, xs, surf))      # noqa: E731
        # how far down the cut goes (1 = the rock): `dig` steps it down on words, from `f0`
        f = float(tr.get("f0", 1.0))
        for d in tr.get("dig", []):
            if d.get("step") in steps:
                f += (float(d["f"]) - f) * _smooth(since(d["step"]) / float(d.get("dur", 1.6)))
        f = max(0.0, min(1.0, f))
        floor_y = ys(tx) + (rock_y - ys(tx)) * f
        fw_now = hw + (fw - hw) * f
        cut = np.array([(tx - hw, ys(tx - hw)), (tx - fw_now, floor_y), (tx + fw_now, floor_y), (tx + hw, ys(tx + hw))])
        ghost = on(c["ghost"]["step"], 0.8) * off(c["ghost"]) if c.get("ghost") else 0.0
        if f > 0.005:
            sec.add_patch(Polygon(cut, closed=True, facecolor=to_rgba("#0B1016", 0.94 * A * (1 - 0.62 * ghost)),
                                  edgecolor="none", zorder=11.5))
        gl = c.get("glow")
        glow = on(gl["step"], 0.8) * off(gl) if gl else 0.0
        if f > 0.005:
            sec.plot(cut[:, 0], cut[:, 1], color=to_rgba("#000000", 0.7 * A), linewidth=10 * S, zorder=11.55,
                     solid_joinstyle="round")
            sec.plot(cut[:, 0], cut[:, 1], color=to_rgba(RED, A), linewidth=5.5 * S, zorder=11.6,
                     solid_joinstyle="round")
        if glow > 0.01:                             # the cut's edge glows where it passes the named bands
            pulse = 0.75 + 0.25 * math.sin(6.0 * since(gl["step"]))
            for name in gl.get("bands", []):
                parent = next((L for L in layers if L["name"] == name), None)
                if parent is None:
                    parent = next(L for L in layers if name in split.get(L["name"], []))
                    z0, z1 = tops[parent["name"]]
                    lo, hi = split[parent["name"]]
                    zm = (z0 + z1) / 2
                    z0, z1 = (zm, z1) if name == lo else (z0, zm)
                else:
                    z0, z1 = tops[name]
                for side in (-1, 1):
                    xt, xb = tx + side * hw, tx + side * fw
                    yt_, yb_ = ys(xt), rock_y
                    f0, f1 = z0 / tot, z1 / tot
                    seg = np.array([(xt + (xb - xt) * f, yt_ + (yb_ - yt_) * f) for f in (f0, f1)])
                    for lw, al in ((26, 0.18), (16, 0.35), (8, 1.0)):
                        sec.plot(seg[:, 0], seg[:, 1], color=to_rgba("#FF6A5A" if lw == 8 else RED,
                                                                       al * A * glow * pulse),
                                 linewidth=lw * S, zorder=11.65, solid_capstyle="round")
        if tr.get("label"):
            u = on("bands", 0.5) * (1 - on(c["headline"]["step"], 0.4) if c.get("headline") else 1.0)
            if u > 0.01:
                sec.text(tx, ys(tx) + 30 * S, tr["label"], fontsize=24 * S / 1.39, color=to_rgba(RED, A * u),
                         ha="center", va="bottom", fontweight="bold", family=fam, zorder=11.7,
                         path_effects=[pe.withStroke(linewidth=4 * S, foreground=to_rgba("#000000", 0.7 * A))])

    def band_y(name):
        for L in layers:
            if L["name"] == name:
                z0, z1 = tops[name]
                return z0, z1
            if name in split.get(L["name"], []):
                z0, z1 = tops[L["name"]]
                zm = (z0 + z1) / 2
                return (zm, z1) if name == split[L["name"]][0] else (z0, zm)
        raise KeyError(name)

    def at_edge(name):                              # the band's middle at the section's right edge
        z0, z1 = band_y(name)
        return sx1, (boundary(z0)[-4] + boundary(z1)[-4]) / 2
    # the bracket: from one band up to another, with its label
    br = c.get("bracket")
    if br and lab_x is not None:
        u = on(br["step"], 0.7) * off(br)
        if u > 0.01:
            _, y_a = at_edge(br["from"])
            _, y_b = at_edge(br["to"])
            bx = sx1 + 26 * S
            yb = y_a + (y_b - y_a) * u
            col = to_rgba(INK, A * min(1.0, off(br) * 1.5))
            hud.plot([bx - 12 * S, bx, bx, bx - 12 * S], [y_a, y_a, yb, yb], color=col, linewidth=3.0 * S,
                     zorder=11.8)
            if u > 0.9:
                hud.text(bx + 22 * S, (y_a + y_b) / 2, br["label"], fontsize=36 * S / 1.39, color=col, ha="left",
                         va="center", fontweight="bold", family=fam, zorder=11.8)
    # callouts: a dot on the band's edge, a leader to the right column, a bold title and a smaller line
    # a Short has one place for callouts (above the section): only the newest is shown there, the one before it
    # fading as it arrives; the lit bands and their numerals carry the earlier ones (Troy moment Short, Dec 2026)
    live = [co for co in c.get("callouts", []) if since(co["step"]) >= 0 and off(co) > 0.01]
    newest = min(live, key=lambda co: since(co["step"])) if live else None
    for co in c.get("callouts", []):
        u = _back(since(co["step"]) / 0.45) * off(co)
        if lab_x is None and newest is not None and co is not newest:
            u *= 1.0 - min(1.0, _smooth(since(newest["step"]) / 0.35))
        if u <= 0.01:
            continue
        x, y = at_edge(co["band"])
        col = co.get("color", INK)
        aa = A * min(1.0, u)
        if lab_x is None:                           # a Short: callouts sit above the section, centred
            tx_, ty_ = FW / 2, cy0 + ch + 60 * S
            ha = "center"
        else:
            tx_, ty_, ha = lab_x + 40 * S, y + float(co.get("dy", 0.0)) * S, "left"
            hud.plot([x, lab_x + 20 * S], [y, ty_], color=to_rgba(col, aa), linewidth=2.2 * S, zorder=11.8)
            hud.add_patch(plt_circle((x, y), 7 * S, col, aa))
        hud.text(tx_, ty_ + 14 * S, co["title"], fontsize=36 * S * max(0.3, min(1.0, u)) / 1.39,
                 color=to_rgba(col, aa), ha=ha, va="bottom", fontweight="bold", family=fam, zorder=11.8)
        if co.get("sub"):
            hud.text(tx_, ty_ - 6 * S, co["sub"], fontsize=27 * S / 1.39, color=to_rgba(INK, aa * 0.92), ha=ha,
                     va="top", family=fam, zorder=11.8)
    # the wall inset: Troy VI's sloping limestone base with a wall above it, in the sky over the hill
    wl = c.get("wall")
    if wl:
        u = on(wl["step"], 0.6) * off(wl)
        if u > 0.01:
            wx, wy, s = ((lab_x + 40 * S, cy0 + ch - 150 * S, S) if lab_x is not None
                         else (sx0 + 30 * S, peak_y + 24 * S, S))
            base = [(wx, wy), (wx + 150 * s, wy), (wx + 150 * s, wy + 60 * s), (wx + 112 * s, wy + 60 * s)]
            top = [(wx + 112 * s, wy + 60 * s), (wx + 150 * s, wy + 60 * s), (wx + 150 * s, wy + 112 * s),
                   (wx + 116 * s, wy + 112 * s)]
            hud.add_patch(Polygon(base, closed=True, facecolor=to_rgba("#D9CFB5", A * u),
                                  edgecolor=to_rgba("#0A0F18", A * u), linewidth=1.2, zorder=11.8))
            hud.add_patch(Polygon(top, closed=True, facecolor=to_rgba("#B08A62", A * u),
                                  edgecolor=to_rgba("#0A0F18", A * u), linewidth=1.2, zorder=11.8))
            for j in range(1, 4):                   # stone courses
                yy = wy + 15 * s * j
                xl = wx + (112 * s) * (yy - wy) / (60 * s)
                hud.plot([xl, wx + 150 * s], [yy, yy], color=to_rgba("#8E8470", A * u), linewidth=1.0, zorder=11.85)
            hx = wx + 170 * s
            hud.plot([hx - 8 * s, hx, hx, hx - 8 * s], [wy, wy, wy + 112 * s, wy + 112 * s],
                     color=to_rgba(GOLD, A * u), linewidth=2.6 * S, zorder=11.85)
            hud.text(hx + 14 * s, wy + 56 * s, wl.get("label", ""), fontsize=27 * S / 1.39,
                     color=to_rgba(GOLD, A * u), ha="left", va="center", fontweight="bold", family=fam,
                     zorder=11.85, linespacing=1.15)
    # a building left standing on a pillar of earth inside the cut (Schliemann, 23 May 1872); it glows, then falls
    pl = c.get("pillar")
    if tr and pl:
        fall = on(pl["crumble"], 1.4) if pl.get("crumble") else 0.0
        appear = on(pl["appear"], 0.8) if pl.get("appear") else 1.0     # it comes into view as the cut deepens
        A_pl, A = A, A * appear * ((1 - on(pl["gone"], 0.8)) if pl.get("gone") else 1.0)   # cleared away
        px = tx + (fw * 2) * (float(pl.get("x", 0.5)) - 0.5)
        pwid = (sx1 - sx0) * float(pl.get("w", 0.05))
        top_f = float(pl.get("top", 0.45))                       # the pillar's top, as a fraction of the depth
        p_top = rock_y + (ys(px) - rock_y) * (1 - top_f)
        p_top_now = p_top - (p_top - rock_y) * 0.55 * fall      # it slumps as it is carried away
        for L in layers:                                          # the pillar is the hill's own layers
            z0, z1 = tops[L["name"]]
            yt_, yb_ = rock_y + (ys(px) - rock_y) * (1 - z0 / tot), rock_y + (ys(px) - rock_y) * (1 - z1 / tot)
            yt_ = min(yt_, p_top_now)
            yb_ = max(yb_, floor_y)
            if yt_ > yb_:
                sec.add_patch(Rectangle((px - pwid / 2, yb_), pwid, yt_ - yb_, facecolor=to_rgba(L["color"], A),
                                        edgecolor="none", zorder=11.52))
        sec.add_patch(Rectangle((px - pwid / 2, max(rock_y, floor_y)), pwid, p_top_now - max(rock_y, floor_y), fill=False,
                                edgecolor=to_rgba("#0A0F18", 0.8 * A), linewidth=1.2, zorder=11.53))
        bw, bh = pwid * 1.25, 34 * S
        glow = on(pl["glow"], 0.5) * (1 - fall) if pl.get("glow") else 0.0
        if fall < 0.98:
            rng = np.random.default_rng(3)
            for j in range(4):                                    # stone courses, falling apart as it goes
                for q in range(3):
                    x_ = px - bw / 2 + q * bw / 3
                    y_ = p_top + j * bh / 4
                    dx, dy = rng.uniform(-1, 1) * 60 * S * fall, -fall * (y_ - rock_y) * rng.uniform(0.6, 1.0)
                    sec.add_patch(Rectangle((x_ + dx, y_ + dy), bw / 3 - 2 * S, bh / 4 - 2 * S,
                                            facecolor=to_rgba("#D9CFB5", A * (1 - fall)),
                                            edgecolor=to_rgba("#3A3226", A * (1 - fall)), linewidth=0.8,
                                            zorder=11.54))
            if glow > 0.01:
                for lw, al in ((22, 0.18), (12, 0.35), (4, 0.9)):
                    sec.add_patch(Rectangle((px - bw / 2, p_top), bw, bh, fill=False,
                                            edgecolor=to_rgba(GOLD, al * A * glow), linewidth=lw * S, zorder=11.55))
        if 0.02 < fall < 1.0 or (pl.get("crumble") and 0 < since(pl["crumble"]) < 3.0):
            from matplotlib.patches import Circle
            rng = np.random.default_rng(9)
            tt = max(0.0, since(pl["crumble"]))
            for j in range(14):                                   # dust rising out of the cut
                r = (12 + 40 * tt) * S * rng.uniform(0.5, 1.0)
                cxp = px + rng.uniform(-1, 1) * (30 + 50 * tt) * S
                cyp = p_top_now + rng.uniform(0, 1) * (20 + 60 * tt) * S
                sec.add_patch(Circle((cxp, cyp), r, facecolor=to_rgba("#CDBB98", 0.22 * A * max(0.0, 1 - tt / 3)),
                                     edgecolor="none", zorder=11.56))
        A = A_pl
    # the planned terrace (April 1872): a broad level cut, dashed; `progress` lowers the hill inside it on words
    te = c.get("terrace")
    if te:
        u = on(te["step"], 0.8) * off(te)
        if u > 0.01:
            faint = 1.0 - 0.6 * on(te["faint"], 0.8) if te.get("faint") else 1.0
            x0_ = sx0 + (sx1 - sx0) * (float(te.get("x", 0.6)) - float(te.get("w", 0.7)) / 2)
            x1_ = sx0 + (sx1 - sx0) * (float(te.get("x", 0.6)) + float(te.get("w", 0.7)) / 2)
            x0_, x1_ = max(sx0, x0_), min(sx1, x1_)
            y_d = peak_y - (peak_y - rock_y) * float(te.get("depth", 0.82))
            xx = np.linspace(x0_, x1_, 60)
            top = np.interp(xx, xs, surf)
            p = 0.0
            for d in te.get("progress", []):
                if d.get("step") in steps:
                    p += (float(d["p"]) - p) * _smooth(since(d["step"]) / float(d.get("dur", 2.0)))
            if p > 0.005:                           # the ground already carried away inside the terrace
                low = top - (top - y_d) * p
                sec.add_patch(Polygon(np.c_[np.r_[xx, xx[::-1]], np.r_[top, low[::-1]]], closed=True,
                                      facecolor=to_rgba("#0B1016", 0.9 * A * u), edgecolor="none", zorder=11.45))
                wk = c.get("workers")
                if wk and on(wk["step"], 0.4) * off(wk) > 0.01:
                    wu = on(wk["step"], 0.4) * off(wk)
                    n = int(wk.get("n", 9))
                    for j in range(n):
                        xw = x0_ + (x1_ - x0_) * (0.08 + 0.84 * (j + 0.5) / n)
                        yw = float(np.interp(xw, xx, low))
                        bob = 3 * S * math.sin(5.0 * t + j * 1.7)
                        _figure(sec, xw, yw, 22 * S, A * u * wu, bob, swing=math.sin(5.0 * t + j * 1.7))
            outline = np.array([(x0_, float(np.interp(x0_, xs, surf))), (x0_, y_d), (x1_, y_d),
                                (x1_, float(np.interp(x1_, xs, surf)))])
            sec.add_patch(Polygon(np.r_[outline, outline[::-1][1:-1]], closed=False, fill=True,
                                  facecolor=to_rgba(GOLD, 0.10 * A * u * faint), edgecolor="none", zorder=11.44))
            sec.plot(outline[:, 0], outline[:, 1], color=to_rgba(GOLD, A * u * faint), linewidth=3.0 * S,
                     linestyle=(0, (5, 3)), zorder=11.62)
            mu = (on(te["w_step"], 0.6) if te.get("w_step") else 0.0) * off(te) * faint
            if mu > 0.01 and te.get("w_label"):     # width above the hill, depth down its side
                ya = peak_y + 46 * S
                col = to_rgba(GOLD, A * mu)
                sec.annotate("", xy=(x0_, ya), xytext=(x1_, ya), zorder=11.8,
                             arrowprops=dict(arrowstyle="<|-|>", color=col, lw=2.6 * S, shrinkA=0, shrinkB=0,
                                             mutation_scale=18 * S))
                sec.text((x0_ + x1_) / 2, ya + 12 * S, te["w_label"], fontsize=30 * S / 1.39, color=col,
                         ha="center", va="bottom", fontweight="bold", family=fam, zorder=11.8,
                         path_effects=[pe.withStroke(linewidth=4 * S, foreground=to_rgba("#000000", 0.7 * A))])
            mu = (on(te["d_step"], 0.6) if te.get("d_step") else 0.0) * off(te) * faint
            if mu > 0.01 and te.get("d_label"):
                xd = x0_ - 18 * S
                col = to_rgba(GOLD, A * mu)
                y_top0 = float(np.interp(x0_, xs, surf))
                sec.annotate("", xy=(xd, y_d), xytext=(xd, peak_y), zorder=11.8,
                             arrowprops=dict(arrowstyle="<|-|>", color=col, lw=2.6 * S, shrinkA=0, shrinkB=0,
                                             mutation_scale=18 * S))
                sec.plot([xd - 8 * S, x0_], [peak_y, peak_y], color=col, linewidth=1.4 * S, zorder=11.8,
                         linestyle=(0, (2, 2)))
                sec.text(xd - 14 * S, (y_d + peak_y) / 2, te["d_label"], fontsize=30 * S / 1.39, color=col,
                         ha="right", va="center", fontweight="bold", family=fam, zorder=11.8,
                         path_effects=[pe.withStroke(linewidth=4 * S, foreground=to_rgba("#000000", 0.7 * A))])
                _ = y_top0
    # a wall of earth gives way inside the cut and buries two men; they are cut out alive (June 1872)
    sl = c.get("slip")
    if tr and sl and f > 0.005:
        u = on(sl["show"], 0.4) * off(sl) if sl.get("show") else 1.0
        if u > 0.01:
            slide = on(sl["step"], 0.7)
            back = on(sl["back"], 0.6) if sl.get("back") else 0.0
            side = 1 if sl.get("side", "right") == "right" else -1
            xw_top = tx + side * hw
            xw_bot = tx + side * fw_now
            yt0 = ys(xw_top)
            # the slab: the lower part of the cut's wall, sliding down onto the floor
            fa, fb = 0.45, 1.0
            pa = (xw_top + (xw_bot - xw_top) * fa, yt0 + (floor_y - yt0) * fa)
            pb = (xw_bot, floor_y)
            inward = -side * (fw_now * 0.9) * slide
            drop = (pb[1] - pa[1]) * 0.55 * slide
            slab = np.array([pa, (pa[0] + side * 60 * S, pa[1]), (pb[0] + side * 30 * S, floor_y), pb])
            moved = slab + np.array([inward, 0.0])
            moved[:2, 1] += drop                    # its top slumps as it slides in
            if slide > 0.01:
                sec.add_patch(Polygon(moved, closed=True, facecolor=to_rgba("#9C8260", A * u),
                                      edgecolor=to_rgba("#3A3226", A * u), linewidth=1.2, zorder=11.58))
            hidden = slide * (1 - back)
            for j in range(2):
                xf = tx + side * fw_now * (0.35 + 0.3 * j)
                yf = floor_y + (40 * S if back > 0.01 else 0.0) * back
                if 1 - hidden > 0.01:
                    _figure(sec, xf, yf, 26 * S, A * u * (1 - hidden), 0.0, swing=0.0)
            if back > 0.01 and since(sl["back"]) < 2.2:
                from matplotlib.patches import Circle
                rr = (20 + 50 * min(1.0, since(sl["back"]) / 1.2)) * S
                sec.add_patch(Circle((tx + side * fw_now * 0.5, floor_y + 50 * S), rr, fill=False,
                                     edgecolor=to_rgba(GOLD, A * u * max(0.0, 1 - since(sl["back"]) / 2.2)),
                                     linewidth=3 * S, zorder=11.7))
    # an arrow down the cut to the lowest bands (his aim: the bottom)
    ar = c.get("arrow")
    if tr and ar:
        u = on(ar["step"], 1.2) * off(ar)
        if u > 0.01:
            y0_ = ys(tx) + 16 * S
            y1_ = y0_ + (rock_y + 40 * S - y0_) * u
            col = to_rgba(ar.get("color", "#FFFFFF"), A * min(1.0, off(ar) * 1.4))
            sec.annotate("", xy=(tx, y1_), xytext=(tx, y0_), zorder=11.75,
                         arrowprops=dict(arrowstyle="-|>", color=col, lw=6 * S, mutation_scale=34 * S,
                                         shrinkA=0, shrinkB=0))
            if ar.get("label"):
                sec.text(tx + 26 * S, y0_ - 6 * S, ar["label"], fontsize=30 * S / 1.39, color=col, ha="left",
                         va="center", fontweight="bold", family=fam, zorder=11.75,
                         path_effects=[pe.withStroke(linewidth=4 * S, foreground=to_rgba("#000000", 0.7 * A))])
    # markers in a band (a findspot, approx.)
    for mk in c.get("markers", []):
        u = _back(since(mk["step"]) / 0.45) * off(mk)
        if u <= 0.01:
            continue
        z0, z1 = band_y(mk["band"])
        xm = sx0 + (sx1 - sx0) * float(mk.get("x", 0.5))
        bt, bb = boundary(z0), boundary(z1)
        ym = (float(np.interp(xm, xs, bt)) + float(np.interp(xm, xs, bb))) / 2
        r = 13 * S * max(0.3, min(1.0, u))
        col = mk.get("color", GOLD)
        sec.add_patch(Polygon([(xm, ym + r), (xm + r, ym), (xm, ym - r), (xm - r, ym)], closed=True,
                              facecolor=to_rgba(col, A * min(1.0, u)), edgecolor=to_rgba("#000000", 0.8 * A),
                              linewidth=1.4, zorder=11.8))
        if mk.get("label"):
            sec.text(xm + 22 * S, ym, mk["label"], fontsize=27 * S / 1.39, color=to_rgba(col, A * min(1.0, u)),
                     ha="left", va="center", fontweight="bold", family=fam, zorder=11.8,
                     path_effects=[pe.withStroke(linewidth=4 * S, foreground=to_rgba("#000000", 0.75 * A))])
    # big counters and a ledger in the right column (cubic metres, his list of tools)
    for cn in c.get("counters", []):
        u = _back(since(cn["step"]) / 0.45) * off(cn)
        if u <= 0.01:
            continue
        k_ = _smooth(since(cn["step"]) / float(cn.get("dur", 1.8)))
        v0 = float(cn.get("from", 0))
        val = v0 + (float(cn["to"]) - v0) * k_
        txt = cn.get("fmt", "{:,.0f}").format(round(val / float(cn.get("round", 1))) * float(cn.get("round", 1)))
        fx_, fy_ = cn.get("pos", [0.80, 0.62])
        aa = A * min(1.0, u)
        hud.text(fx_ * FW, fy_ * FH, txt, fontsize=72 * S * max(0.3, min(1.0, u)) / 1.39,
                 color=to_rgba(cn.get("color", "#FFFFFF"), aa), ha="center", va="bottom", fontweight="bold",
                 family=fam, zorder=11.9,
                 path_effects=[pe.withStroke(linewidth=6 * S, foreground=to_rgba("#000000", 0.7 * aa))])
        if cn.get("sub"):
            hud.text(fx_ * FW, fy_ * FH - 10 * S, cn["sub"], fontsize=27 * S / 1.39, color=to_rgba(INK, aa * 0.92),
                     ha="center", va="top", family=fam, zorder=11.9, linespacing=1.25)
    lg = c.get("ledger")
    if lg:
        u = on(lg["step"], 0.5) * off(lg)
        if u > 0.01:
            fx_, fy_ = lg.get("pos", [0.80, 0.80])
            x_, y_ = fx_ * FW, fy_ * FH
            hud.text(x_, y_, lg.get("title", ""), fontsize=30 * S / 1.39, color=to_rgba(GOLD, A * u), ha="center",
                     va="top", fontweight="bold", family=fam, zorder=11.9)
            for j, row in enumerate(lg["rows"]):
                ru = _smooth((since(lg["step"]) - 0.4 - float(lg.get("each", 0.45)) * j) / 0.3) * off(lg)
                if ru <= 0.01:
                    continue
                last = j == len(lg["rows"]) - 1
                hud.text(x_, y_ - (52 + 40 * j + (10 if last else 0)) * S, row,
                         fontsize=(34 if last else 28) * S / 1.39, color=to_rgba("#FFFFFF" if last else INK, A * ru),
                         ha="center", va="top", fontweight="bold" if last else "normal", family=fam, zorder=11.9)
    # chips: short names on the card (a person, a role)
    for ch_ in c.get("chips", []):
        u = _back(since(ch_["step"]) / 0.4) * off(ch_)
        if u > 0.01:
            fx_, fy_ = ch_.get("pos", [0.78, 0.6])
            if vertical:                    # a Short: the right column is gone, so the chip is centred (Troy hook)
                fx_ = 0.5
            hud.text(fx_ * FW, fy_ * FH, ch_["text"], fontsize=34 * S * max(0.3, min(1.0, u)) / 1.39,
                     color=to_rgba("#FFFFFF", A * min(1.0, u)), ha="center", va="center", fontweight="bold",
                     family=fam, zorder=11.9,
                     bbox=dict(boxstyle="round,pad=0.4,rounding_size=0.25",
                               facecolor=to_rgba(ch_.get("color", RED), 0.92 * A * min(1.0, u)), edgecolor="none"))
    # a veil over the card (the film's title rises over it)
    vl = c.get("veil")
    if vl:
        u = on(vl["step"], 0.8) * off(vl)
        if u > 0.01:
            hud.add_patch(Rectangle((cx0, cy0), cw, ch, facecolor=to_rgba("#06090C", float(vl.get("level", 0.6)) * u * A),
                                    edgecolor="none", zorder=11.95))
    # a portrait (licensed photograph) in the right column while the section is introduced
    po = c.get("portrait")
    if po and lab_x is not None:
        u = _smooth(t / 0.5) * off(po)
        if u > 0.01:
            from PIL import Image
            im = np.asarray(Image.open(po["img"]).convert("RGB"), dtype=float) / 255.0
            ph = 330 * S
            pw = ph * im.shape[1] / im.shape[0]
            px0, py1 = lab_x + 40 * S, cy0 + ch - 60 * S
            hud.imshow(np.dstack([im, np.full(im.shape[:2], A * u)]), extent=(px0, px0 + pw, py1 - ph, py1),
                       zorder=11.8, interpolation="lanczos", aspect="auto")
            hud.add_patch(Rectangle((px0, py1 - ph), pw, ph, fill=False, edgecolor=to_rgba(INK, 0.5 * A * u),
                                    linewidth=1.2, zorder=11.85))
            hud.text(px0, py1 - ph - 22 * S, po.get("name", ""), fontsize=34 * S / 1.39,
                     color=to_rgba(INK, A * u), ha="left", va="top", fontweight="bold", family=fam, zorder=11.85)
            hud.text(px0, py1 - ph - 70 * S, po.get("role", ""), fontsize=27 * S / 1.39,
                     color=to_rgba("#C9CDD2", A * u), ha="left", va="top", family=fam, zorder=11.85)
            if po.get("credit"):
                hud.text(px0 + pw + 12 * S, py1 - ph, po["credit"], fontsize=16 * S / 1.39, rotation=90,
                         color=to_rgba("#AEB4BB", A * u), ha="left", va="bottom", family=fam, zorder=11.85)
    # the closing words, big, in the sky above the hill
    wd = c.get("headline")
    if wd:
        u = _back(since(wd["step"]) / 0.5, 1.2)
        if u > 0.01:
            hud.text((sx0 + sx1) / 2 if lab_x is not None else FW / 2, cy0 + ch - 22 * S, wd["text"],
                     fontsize=88 * S * max(0.3, min(1.0, u)) / 1.39, color=to_rgba("#FFFFFF", A * min(1.0, u)),
                     ha="center", va="top", fontweight="black", family=fam, zorder=11.9,
                     path_effects=[pe.withStroke(linewidth=9 * S, foreground=to_rgba("#000000", A))])
    if c.get("note"):
        hud.text(cx0 + cw - 20 * S, cy0 + 22 * S, c["note"], fontsize=20 * S / 1.39, color=to_rgba("#AEB4BB", A),
                 ha="right", va="center", style="italic", family=fam, zorder=11.9)


def plt_circle(xy, r, col, a):
    from matplotlib.patches import Circle
    return Circle(xy, r, facecolor=to_rgba(col, a), edgecolor=to_rgba("#000000", 0.6 * a), linewidth=1.2,
                  zorder=11.85)


def _mark(hud, kind, xs, yt, yb, a, S):
    """A crack through a band (collapse) or scorch marks along it (fire)."""
    rng = np.random.default_rng(11 if kind == "crack" else 5)
    n = len(xs)
    if kind == "crack":
        for start in (0.22, 0.47, 0.81):
            i = int(n * start)
            x, y = xs[i], yt[i]
            pts = [(x, y)]
            depth = yt[i] - yb[i]
            for k in range(6):
                x += rng.uniform(-9, 9) * S
                y -= depth / 6
                pts.append((x, y))
            p = np.array(pts)
            hud.plot(p[:, 0], p[:, 1], color=to_rgba("#1A1208", a), linewidth=3.0 * S, zorder=11.32,
                     solid_joinstyle="miter")
    elif kind == "walls":                           # stubs of walls standing in the band (Troy II)
        for k in range(9):
            i = int(n * (0.30 + 0.07 * k))
            if i >= n:
                break
            h = (yt[i] - yb[i]) * 0.78
            hud.add_patch(Rectangle((xs[i] - 5 * S, yb[i] + (yt[i] - yb[i]) * 0.11), 10 * S, h,
                                    facecolor=to_rgba("#E8DCC0", a), edgecolor=to_rgba("#2A2018", a), linewidth=1.0,
                                    zorder=11.32))
    else:
        for k in range(26):
            i = int(rng.uniform(0.2, 0.96) * n)
            y = yb[i] + (yt[i] - yb[i]) * rng.uniform(0.25, 0.8)
            r = rng.uniform(6, 14) * S
            from matplotlib.patches import Ellipse
            hud.add_patch(Ellipse((xs[i], y), r * 2.6, r, facecolor=to_rgba("#140C06", 0.75 * a),
                                  edgecolor="none", zorder=11.32))


def _figure(ax, x, y, h, a, bob=0.0, swing=0.0):
    """A small workman standing on ground at (x, y), `h` tall, with a pick that swings."""
    from matplotlib.patches import Circle
    y = y + bob * 0.3
    col = to_rgba("#F5F3EE", a)
    edge = to_rgba("#0A0F18", a)
    ax.plot([x - 0.18 * h, x, x + 0.18 * h], [y, y + 0.42 * h, y], color=edge, linewidth=0.16 * h + 1.6,
            zorder=11.66, solid_capstyle="round")
    ax.plot([x - 0.18 * h, x, x + 0.18 * h], [y, y + 0.42 * h, y], color=col, linewidth=0.16 * h, zorder=11.67,
            solid_capstyle="round")
    ax.plot([x, x], [y + 0.42 * h, y + 0.80 * h], color=edge, linewidth=0.2 * h + 1.6, zorder=11.66,
            solid_capstyle="round")
    ax.plot([x, x], [y + 0.42 * h, y + 0.80 * h], color=col, linewidth=0.2 * h, zorder=11.67, solid_capstyle="round")
    ax.add_patch(Circle((x, y + 0.92 * h), 0.12 * h, facecolor=col, edgecolor=edge, linewidth=1.0, zorder=11.67))
    ang = math.radians(40 + 35 * swing)
    hx, hy = x + 0.42 * h * math.cos(ang), y + 0.72 * h + 0.42 * h * math.sin(ang) * 0.6
    ax.plot([x, hx], [y + 0.70 * h, hy], color=to_rgba("#C9A46A", a), linewidth=0.09 * h + 0.6, zorder=11.68)
