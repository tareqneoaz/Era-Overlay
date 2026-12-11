"""
Story cards drawn on the HUD layer for explainer films (Pearl Harbor, Dec 2026): archival photo cards, chapter
cards and the loss tally panel. All sizes follow the phone type scale in CLAUDE.md (pt = px / 1.39).

Story keys (per beat):
  photo    {img, caption, credit, side: "right"|"left", anchor: [lon, lat], focus: [fx, fy], width,
            pan: {from: [fx, fy], to: [fx, fy], zoom}}  (pan: travels across the picture at that zoom)
           or a list of them (shown one after another across the beat's motion, crossfading).
           A real, licensed archival photograph in a dark card with its caption and credit; a slow push-in
           (to about 6%) eases to rest as the camera lands, so the still hold does not stop a moving picture.
           With `anchor` the card sits beside that place, linked by a thin line (like portrait cards).
  chapter  {kicker, title}: a chapter title over a dimmed map for the first ~3 s of the beat.
  tally    {title, columns: [{name, color}], groups: [{name, rows: [{label, cells: [cell, cell]}]}],
            ships: {label, status: ["sunk", "beached", "damaged", ...], note}}
           cell = {"v": number or text or null, "new": true}: null shows a dash; "new" cells count up in this
           beat; a missing cell is left blank. A centred dark-glass panel over a dimmed map.
"""
import math

import numpy as np
from matplotlib.colors import to_rgba
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle
from PIL import Image

LEAD = 1.6


def _ramp(t, a, b):
    return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else float(t >= b)


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def photos_of(beat):
    p = beat.get("photo")
    return [] if not p else (p if isinstance(p, list) else [p])


def photo_size(p, fw):
    """Card size (w, h) in px: the photo at its own aspect (clamped), plus the caption band under it."""
    w = float(p.get("width", 600)) * fw / 1920.0
    try:
        with Image.open(p["img"]) as im:
            ar = im.height / float(im.width)
    except Exception:
        ar = 0.66
    ar = max(0.56, min(0.82, ar))
    return w, w * ar + 112 * fw / 1920.0


def photo_rect(p, fw, fh):
    """Default (unanchored) card rectangle (x0, y0, x1, y1) in HUD px, y up: right or left of the frame, clear of
    the clock card, the minimap and the bottom card."""
    w, h = photo_size(p, fw)
    top = 800 * fh / 1080.0
    x0 = (fw - 40 - w) if p.get("side", "right") == "right" else 40
    if p.get("side") == "left":
        top = 860 * fh / 1080.0            # under the clock card
    return x0, top - h, x0 + w, top


def photo_windows(n):
    """Fractions of the beat's motion each of n photos is shown in (crossfading 6% of the motion)."""
    if n <= 1:
        return [(0.0, 1.0)]
    cut = [k / n for k in range(n + 1)]
    return [(cut[k], cut[k + 1]) for k in range(n)]


def draw_photo(hud, fit, p, rect, alpha, move, palette, card_box, sans, to_px=None, fh=1080):
    """One archival photo card. `move` is the beat's eased motion (0..1): it drives the slow push-in."""
    if alpha <= 0.01:
        return
    x0, y0, x1, y1 = rect
    s = (x1 - x0) / 600.0
    card_box(x0, y0, x1, y1, alpha=alpha)
    pad = 12 * s
    cap_h = 112 * s
    ix0, iy0, ix1, iy1 = x0 + pad, y0 + cap_h, x1 - pad, y1 - pad
    try:
        im = Image.open(p["img"]).convert("RGB")
    except Exception:
        return
    # crop to the frame's aspect around the focus point, then push in gently with the motion
    fx, fy = p.get("focus", [0.5, 0.5])
    want = (iy1 - iy0) / float(ix1 - ix0)
    z = 1.0 + 0.06 * _smooth(move)
    pan = p.get("pan")
    if pan:      # photo key "pan": {"from": [fx, fy], "to": [fx, fy], "zoom": 1.5}: travels across the picture
        k = _smooth(move)
        (ax0, ay0), (ax1, ay1) = pan.get("from", [fx, fy]), pan.get("to", [fx, fy])
        fx, fy = ax0 + (ax1 - ax0) * k, ay0 + (ay1 - ay0) * k
        z = float(pan.get("zoom", 1.5)) * (1.0 + 0.04 * k)
    cw = im.width / z
    ch = cw * want
    if ch > im.height / z:
        ch = im.height / z
        cw = ch / want
    cx = min(max(fx * im.width, cw / 2), im.width - cw / 2)
    cy = min(max(fy * im.height, ch / 2), im.height - ch / 2)
    crop = im.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2)))
    crop = crop.resize((max(8, int(ix1 - ix0)), max(8, int(iy1 - iy0))), Image.LANCZOS)
    rgba = np.dstack([np.asarray(crop), np.full(crop.size[::-1], int(255 * alpha), np.uint8)])
    hud.imshow(rgba, extent=(ix0, ix1, iy0, iy1), zorder=3, interpolation="bilinear", aspect="auto")
    hud.add_patch(Rectangle((ix0, iy0), ix1 - ix0, iy1 - iy0, facecolor="none",
                            edgecolor=to_rgba("#F5F3EE", 0.35 * alpha), linewidth=0.8, zorder=3.1))
    ink = palette.get("hud_text", palette.get("text_ink", "#F5F3EE"))
    muted = palette.get("hud_muted", "#B8B2A6")
    fit.text(x0 + pad, y0 + cap_h - 14 * s, p.get("caption", ""), (x1 - x0) - 2 * pad, 24 * s, 17 * s, max_lines=2,
             color=ink, alpha=alpha, va="top", zorder=4, **sans)
    if p.get("credit"):
        fit.text(x0 + pad, y0 + 12 * s, p["credit"], (x1 - x0) - 2 * pad, 11 * s, 8 * s, color=muted, alpha=alpha,
                 va="bottom", zorder=4, **sans)
    anchor = p.get("_anchor_px")
    if anchor:
        ax_x, ax_y = anchor
        corner = (x0 if ax_x < x0 else x1, y0 if ax_y < y0 else y1)
        hud.plot([ax_x, corner[0]], [ax_y, corner[1]], color=to_rgba("#F5F3EE", 0.85 * alpha), linewidth=1.3, zorder=2.5)
        hud.plot([ax_x], [ax_y], marker="o", markersize=8, color=to_rgba(palette.get("card_accent", "#C83E3B"), alpha),
                 markeredgecolor=to_rgba("#FFFFFF", alpha), markeredgewidth=1.6, zorder=2.6)


def draw_chapter(hud, ch, since, fw, fh, palette, serif_bold=None):
    """Chapter title over a dimmed map for the first seconds of the beat (0 during the still hold)."""
    if since is None or since <= 0 or since > 1e8:
        return
    a = _ramp(since, 0.1, 0.6) * (1.0 - _ramp(since, 2.7, 3.4))
    if a <= 0.01:
        return
    veil = np.zeros((2, 2, 4), np.uint8)
    veil[..., 3] = int(255 * 0.82 * a)          # deep enough that map labels behind never compete with the title
    hud.imshow(veil, extent=(0, fw, 0, fh), zorder=6, aspect="auto")
    s = fw / 1920.0
    gold = palette.get("brand_gold", "#D4A84F")
    red = palette.get("card_accent", "#C83E3B")
    cy = fh / 2
    lift = 14 * s * (1 - _smooth(_ramp(since, 0.1, 0.8)))
    if ch.get("kicker"):
        hud.text(fw / 2, cy + 64 * s - lift, " ".join(ch["kicker"].upper()), fontsize=19 * s, color=to_rgba(gold, a),
                 ha="center", va="center", fontweight="bold", zorder=6.2)
    hud.plot([fw / 2 - 60 * s, fw / 2 + 60 * s], [cy + 34 * s - lift] * 2, color=to_rgba(red, a), linewidth=2.4 * s, zorder=6.2)
    hud.text(fw / 2, cy - 22 * s - lift, ch.get("title", "").upper(), fontsize=50 * s, color=to_rgba("#F5F3EE", a),
             ha="center", va="center", fontweight="bold", zorder=6.2)


def _fmt(v):
    if v is None:
        return "—"
    if isinstance(v, (int, float)):
        return f"{int(round(v)):,}"
    return str(v)


def _battleship(hud, x, y, w, color, edge, alpha, zorder=6.5):
    """A flat top-view battleship: pointed bow to the right, square stern, three turret dots."""
    h = w * 0.2
    pts = [(x - w / 2, y - h / 2), (x + w * 0.32, y - h / 2), (x + w / 2, y), (x + w * 0.32, y + h / 2), (x - w / 2, y + h / 2)]
    hud.add_patch(Polygon(pts, closed=True, facecolor=to_rgba(color, alpha) if color else "none",
                          edgecolor=to_rgba(edge, alpha), linewidth=1.4, zorder=zorder))
    for fx in (-0.32, -0.12, 0.18):
        hud.plot([x + fx * w], [y], marker="o", markersize=max(2.0, w * 0.06), color=to_rgba(edge, alpha * 0.9),
                 markeredgecolor="none", zorder=zorder + 0.1)


def draw_tally(hud, fit, tally, alpha, since, fw, fh, palette, sans, sans_b):
    """The loss panel: who lost what, people and equipment kept apart, with the battleship row as symbols."""
    if alpha <= 0.01:
        return
    s = fw / 1920.0
    since = 1e9 if since is None or since <= 0 else since
    veil = np.zeros((2, 2, 4), np.uint8)
    veil[..., 3] = int(255 * 0.42 * alpha)
    hud.imshow(veil, extent=(0, fw, 0, fh), zorder=5.5, aspect="auto")
    W, H = 1000 * s, 600 * s
    x0, y0 = fw / 2 - W / 2, fh / 2 - H / 2 + 20 * s
    x1, y1 = x0 + W, y0 + H
    face = to_rgba(palette.get("hud_card_bg", "#16191F"), 0.9 * alpha)
    edge = to_rgba(palette.get("hud_card_border", "#5A5F68"), 0.9 * alpha)
    hud.add_patch(FancyBboxPatch((x0, y0), W, H, boxstyle=f"round,pad=0,rounding_size={12 * s}", facecolor=face,
                                 edgecolor=edge, linewidth=1.2, zorder=5.6))
    ink = palette.get("hud_text", "#F5F3EE")
    muted = palette.get("hud_muted", "#B8B2A6")
    hud.text(x0 + 40 * s, y1 - 34 * s, tally.get("title", ""), fontsize=30 * s, color=to_rgba(ink, alpha),
             ha="left", va="top", fontweight="bold", zorder=6)
    cols = tally.get("columns", [])
    cx = [x0 + 690 * s, x0 + 930 * s]
    y = y1 - 104 * s
    for k, c in enumerate(cols[:2]):
        hud.text(cx[k], y, c["name"].upper(), fontsize=16 * s, color=to_rgba(c.get("color", ink), alpha), ha="right",
                 va="center", zorder=6, **sans_b)
    y -= 18 * s
    hud.plot([x0 + 40 * s, x1 - 40 * s], [y, y], color=to_rgba(muted, 0.5 * alpha), linewidth=0.8, zorder=6)
    row_i = 0
    for g in tally.get("groups", []):
        y -= 36 * s
        hud.text(x0 + 40 * s, y, " ".join(g["name"].upper()), fontsize=13 * s, color=to_rgba(muted, alpha), ha="left",
                 va="center", zorder=6, **sans_b)
        for r in g.get("rows", []):
            y -= 50 * s
            hud.text(x0 + 40 * s, y, r["label"], fontsize=19 * s, color=to_rgba(ink, alpha), ha="left", va="center",
                     zorder=6, **sans)
            for k, cell in enumerate(r.get("cells", [])[:2]):
                if cell is None or cell == {}:
                    continue
                v = cell.get("v")
                if cell.get("new") and isinstance(v, (int, float)):
                    t0 = LEAD + 0.25 * row_i
                    v = v * _smooth(_ramp(since, t0, t0 + 1.3))
                hud.text(cx[k], y, _fmt(v), fontsize=27 * s, color=to_rgba(ink, alpha), ha="right", va="center",
                         zorder=6, **sans_b)
            row_i += 1
    ships = tally.get("ships")
    if ships:
        y -= 58 * s
        hud.plot([x0 + 40 * s, x1 - 40 * s], [y + 26 * s, y + 26 * s], color=to_rgba(muted, 0.5 * alpha), linewidth=0.8, zorder=6)
        hud.text(x0 + 40 * s, y, ships.get("label", ""), fontsize=16 * s, color=to_rgba(ink, alpha), ha="left",
                 va="center", zorder=6, **sans)
        colors = {"sunk": palette.get("card_accent", "#C83E3B"), "beached": "#E0A040", "damaged": None}
        n = len(ships.get("status", []))
        sw = 62 * s
        start = x1 - 40 * s - n * (sw + 8 * s) + sw / 2
        for k, st in enumerate(ships.get("status", [])):
            a = alpha * _ramp(since, LEAD + 0.15 * k, LEAD + 0.15 * k + 0.4)
            _battleship(hud, start + k * (sw + 8 * s), y, sw, colors.get(st), "#F5F3EE", a)
        if ships.get("note"):
            hud.text(x1 - 40 * s, y - 34 * s, ships["note"], fontsize=16 * s, color=to_rgba(muted, alpha), ha="right",
                     va="center", zorder=6, **sans)
