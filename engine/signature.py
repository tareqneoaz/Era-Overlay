"""
Signature titles: an opening and a closing drawn from the film's own story, so no two films share them.

Owner rule (7 Dec 2026): "the intro and extro look like template". The old titles (engine/titles.py) were the same
layout for every film: a blurred still, centred letter-spaced text in letterbox bars, then a fixed "Your turn /
Subscribe / Up next" card. Here every element comes from the film's data, so the design changes with the story:

Opening (7 s, ends exactly on the film's first frame)
  - the clean map of the establishing shot (no HUD, no blur), pulling back slowly;
  - the shape of the whole story drawn on it in the order it happens: every main move (`route: true` vectors) grows
    as a glowing line in its army's colour, every battle marker pulses, every stamped place is lettered in;
    a date line under the title runs through the film's own dates as they are drawn;
  - the title block sits in the emptiest part of THIS map (measured: drawn story, image detail, HUD corners), so it
    is left-aligned, right-aligned, high or low depending on the geography;
  - the story fades, the HUD fades in and the last frame is the film's first frame.

Closing (13 s, YouTube end screen from 4.5 s)
  - the last frame loses its HUD cards and keeps drifting; the ground the story is about (every highlighted
    country or area) is outlined and tinted, and the whole film's moves are drawn again, fast, as a recap;
  - the closing number is a callout pinned to the place it is about (`closing.anchor` [lon, lat], else the centre
    of the highlighted areas, else of the stamped places), not a centred caption;
  - the call to action takes the side of the frame where the story is thinnest; the "Up next" frame the other
    (`closing_side()` tells the upload kit which side, so its end-screen instructions match).

Projection: the same linear lon/lat fit as the renderer (`geo.fit_aspect`), with the hold drift's zoom.
"""
import datetime as _dt
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from engine import titles as T
from engine.geo import fit_aspect, scale_bbox

W, H = T.W, T.H
CREAM, MUTED, ACCENT = T.CREAM, T.MUTED, T.ACCENT
GOLD = (212, 168, 79)
HUD_BOXES = [(0, 0, 440, 190), (1540, 0, W, 245), (0, 930, W, H)]     # clock card, minimap, bottom card + timeline
FLYING = {"jet", "missile", "drone", "plane", "glider"}
MONTHS = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER",
          "NOVEMBER", "DECEMBER"]


# ------------------------------------------------------------------ the story's geometry
def _when(b):
    s = str(b.get("datetime", "")).strip()
    try:
        return _dt.datetime.fromisoformat(s), "T" in s and not b.get("hide_time")
    except ValueError:
        return None, False


def _army_colour(story, faction):
    pal = story["meta"].get("palette", {})
    for k, v in pal.items():
        if k.startswith(f"faction_{faction}"):
            return tuple(int(v[i:i + 2], 16) for i in (1, 3, 5))
    return (77, 141, 255) if faction in ("primary", "blue", "union", None) else (240, 71, 62)


def _countries(gis_dir):
    p = os.path.join(gis_dir or "", "minimap.geojson")
    if not os.path.exists(p):
        return {}
    out = {}
    for f in json.load(open(p, encoding="utf-8"))["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        out[f["properties"].get("name")] = [poly[0] for poly in polys]
    return out


def story_shape(story, gis_dir=None):
    """Everything the titles draw, in story order: moves, places, markers, areas, and the film's dates."""
    moves, places, marks, areas = [], [], [], []
    countries = None
    for i, b in enumerate(story["beats"]):
        when, timed = _when(b)
        vecs = [v for v in b.get("vectors", []) if v.get("route") and len(v.get("coordinates", [])) >= 2]
        for v in vecs:
            moves.append(dict(i=i, when=when, timed=timed, coords=v["coordinates"], curve=v.get("curve", 0.12),
                              colour=_army_colour(story, v.get("faction", "primary"))))
        st = b.get("stamp")
        if st and st.get("coordinates"):
            places.append(dict(i=i, when=when, timed=timed, name=st["name"], lonlat=st["coordinates"]))
        for m in b.get("markers", []):
            if m.get("coordinates"):
                marks.append(dict(i=i, when=when, timed=timed, lonlat=m["coordinates"]))
        hls = b.get("highlight") or []
        for hl in (hls if isinstance(hls, list) else [hls]):
            if hl.get("area"):
                areas.append(dict(i=i, rings=[hl["area"]]))
            elif hl.get("country"):
                countries = countries if countries is not None else _countries(gis_dir)
                names = hl["country"] if isinstance(hl["country"], list) else [hl["country"]]
                for n in names:
                    if countries.get(n):
                        areas.append(dict(i=i, rings=countries[n]))
    if len(moves) < 2:          # films without route trails: their main ground moves stand in
        for i, b in enumerate(story["beats"]):
            when, timed = _when(b)
            for v in b.get("vectors", []):
                if len(v.get("coordinates", [])) >= 2 and v.get("icon") not in FLYING:
                    moves.append(dict(i=i, when=when, timed=timed, coords=v["coordinates"],
                                      curve=v.get("curve", 0.12), colour=_army_colour(story, v.get("faction"))))
    # Only the towns the map letters on wide views (the majors) keep story names away from their labels
    towns = [(t["name"], t["coordinates"]) for t in story.get("settlements", []) if t.get("coordinates") and t.get("major")]
    return dict(moves=moves, places=places, marks=marks, areas=areas, towns=towns,
                n_beats=len(story["beats"]),
                dates=[_when(b) for b in story["beats"]])


class Projector:
    """lon/lat -> image pixels for a camera box, as the renderer draws it, zoomed z about the frame centre."""

    def __init__(self, camera_bbox, z=1.0):
        self.v = fit_aspect(camera_bbox)
        self.z = z

    def __call__(self, lon, lat):
        x0, y0, x1, y1 = self.v
        x = (lon - x0) / (x1 - x0) * W
        y = H - (lat - y0) / (y1 - y0) * H
        return (W / 2 + (x - W / 2) * self.z, H / 2 + (y - H / 2) * self.z)

    def move_px(self, coords, curve):
        """The move's on-screen line: a gentle arc between two points (as the renderer's arrows), or its waypoints."""
        pts = np.array([self(*c) for c in coords], dtype=float)
        if len(pts) == 2:
            a, b = pts
            a_up, b_up = np.array([a[0], H - a[1]]), np.array([b[0], H - b[1]])   # the renderer works y-up
            d = b_up - a_up
            normal = np.array([-d[1], d[0]]) / max(1e-9, np.hypot(*d))
            ctrl = (a_up + b_up) / 2 + normal * curve * np.hypot(*d)
            t = np.linspace(0, 1, 48)[:, None]
            up = (1 - t) ** 2 * a_up + 2 * (1 - t) * t * ctrl + t ** 2 * b_up
            return np.column_stack([up[:, 0], H - up[:, 1]])
        return pts


def _partial(pts, u):
    """The first fraction u (0..1) of a polyline, by length."""
    if u >= 1.0:
        return pts
    seg = np.hypot(*np.diff(pts, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    L = cum[-1] * max(0.0, u)
    k = int(np.searchsorted(cum, L))
    if k <= 0:
        return pts[:1]
    f = (L - cum[k - 1]) / max(1e-9, seg[k - 1])
    return np.vstack([pts[:k], pts[k - 1] + (pts[k] - pts[k - 1]) * f])


def _schedule(shape, t0, t1, grow):
    """Start time of every element, spread over [t0, t1 - grow] in story order (beat index), so the drawing follows
    the film's chronology."""
    n = max(1, shape["n_beats"] - 1)
    span = max(0.1, (t1 - grow) - t0)
    return lambda i: t0 + span * i / n


def _date_text(when, timed):
    if when is None:
        return ""
    s = f"{when.day} {MONTHS[when.month - 1]} {when.year}"
    return s + (f"  ·  {when:%H:%M}" if timed else "")


# ------------------------------------------------------------------ drawing the story
class StoryLayer:
    def __init__(self, shape, proj, t0, t1, grow=0.7, names=True):
        self.shape, self.grow, self.names = shape, grow, names
        self.start = _schedule(shape, t0, t1, grow)
        self.moves = [(m, proj.move_px(m["coords"], m["curve"])) for m in shape["moves"]]
        self.places = [(p, proj(*p["lonlat"])) for p in shape["places"]]
        self.marks = [(m, proj(*m["lonlat"])) for m in shape["marks"]]
        self.areas = [(a, [[proj(*q) for q in ring] for ring in a["rings"]]) for a in shape["areas"]]
        self.label_font = T.SERIF_BOLD(30)
        # The map's own town labels (drawn in the frame already) keep story names away: a box around each town
        self.town_boxes = []
        probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        for name, ll in shape.get("towns", []):
            x, y = proj(*ll)
            w = probe.textlength(name.upper(), font=self.label_font)
            self.town_boxes.append((x - w - 24, y - 26, x + w + 24, y + 26))

    def mask(self):
        """Where the story is on screen (for layout): every move, place and marker, widened."""
        m = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(m)
        for _, pts in self.moves:
            d.line([tuple(p) for p in pts], fill=255, width=60)
        for _, (x, y) in self.places + self.marks:
            d.ellipse((x - 60, y - 40, x + 260, y + 40), fill=255)
        return m

    def date_at(self, t):
        """The film's date at time t of the drawing: the date of the last element that has started. A film told
        out of date order (flash-forwards, background) runs through its years in order instead and settles on
        the span ("1937 – 1944"), so the line never jumps back and forth."""
        dates = [(i, w, tm) for i, (w, tm) in enumerate(self.shape["dates"]) if w is not None]
        if any(b[1] < a[1] for a, b in zip(dates, dates[1:])):
            years = sorted({w.year for _, w, _ in dates})
            started = [i for i, _, _ in dates if self.start(i) <= t]
            if not started:
                return ""
            k = len(started) * len(years) // len(dates)
            if len(started) == len(dates) and len(years) > 1:
                return f"{years[0]} – {years[-1]}"
            return str(years[min(len(years) - 1, k)])
        best = None
        for i, (when, timed) in enumerate(self.shape["dates"]):
            if when is not None and self.start(i) <= t:
                best = (when, timed)
        return _date_text(*best) if best else ""

    def draw(self, t, alpha=1.0, areas=False, area_t0=0.0):
        if alpha <= 0.01:
            return None
        glow = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0))
        sharp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd, sd = ImageDraw.Draw(glow), ImageDraw.Draw(sharp)
        if areas:
            for k, (a, rings) in enumerate(self.areas):
                u = T._ramp(t, area_t0 + 0.25 * k, area_t0 + 0.25 * k + 1.4)
                if u <= 0:
                    continue
                for ring in rings:
                    if len(ring) < 3:
                        continue
                    pts = _partial(np.array(ring), u)
                    if u >= 1.0:
                        sd.polygon([tuple(p) for p in ring], fill=(200, 62, 59, 46))
                    if len(pts) > 1:
                        gd.line([(x / 2, y / 2) for x, y in pts], fill=GOLD + (170,), width=5)
                        sd.line([tuple(p) for p in pts], fill=GOLD + (255,), width=3)
        for m, pts in self.moves:
            u = T._ramp(t, self.start(m["i"]), self.start(m["i"]) + self.grow)
            if u <= 0:
                continue
            seg = _partial(pts, u)
            if len(seg) < 2:
                continue
            gd.line([(x / 2, y / 2) for x, y in seg], fill=m["colour"] + (230,), width=10)
            sd.line([tuple(p) for p in seg], fill=m["colour"] + (255,), width=7)
            sd.line([tuple(p) for p in seg], fill=CREAM + (240,), width=3)
            if u < 1.0:                                       # the bright moving head
                x, y = seg[-1]
                sd.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 255, 255, 255))
                gd.ellipse((x / 2 - 9, y / 2 - 9, x / 2 + 9, y / 2 + 9), fill=m["colour"] + (230,))
        for m, (x, y) in self.marks:
            s0 = self.start(m["i"]) + self.grow * 0.5
            u = T._ramp(t, s0, s0 + 0.35)
            if u <= 0:
                continue
            r = 6 + 22 * T._ramp(t, s0, s0 + 0.9)                # a ring that opens once
            ra = int(200 * (1 - T._ramp(t, s0 + 0.2, s0 + 0.9)))
            if ra > 0:
                sd.ellipse((x - r, y - r, x + r, y + r), outline=(232, 92, 84, ra), width=3)
            sd.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(232, 92, 84, int(255 * u)))
        taken = []
        for p, (x, y) in self.places:
            s0 = self.start(p["i"]) + self.grow * 0.6
            u = T._ramp(t, s0, s0 + 0.4)
            if u <= 0:
                continue
            sd.ellipse((x - 7, y - 7, x + 7, y + 7), fill=CREAM + (int(255 * u),), outline=(20, 16, 12, int(255 * u)), width=2)
            if not self.names:
                continue
            name = p["name"].upper()
            w = sd.textlength(name, font=self.label_font)
            for lx, anchor in ((x + 18, "lm"), (x - 18, "rm")):
                box = (lx if anchor == "lm" else lx - w, y - 20, lx + w if anchor == "lm" else lx, y + 20)
                if box[0] > 8 and box[2] < W - 8 and not any(_hit(box, b) for b in taken + HUD_BOXES + self.town_boxes):
                    taken.append(box)
                    sd.text((lx + 2, y + 2), name, font=self.label_font, fill=(0, 0, 0, int(200 * u)), anchor=anchor)
                    sd.text((lx, y), name, font=self.label_font, fill=CREAM + (int(255 * u),), anchor=anchor)
                    break
        glow = glow.filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BILINEAR)
        glow.alpha_composite(sharp)
        return T._fade(glow, alpha)


def _hit(a, b):
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


# ------------------------------------------------------------------ layout from the map itself
def _busy(img):
    """Image detail per pixel (0..1): edges and texture, where text would be hard to read."""
    g = np.asarray(img.convert("L").resize((W // 8, H // 8)), dtype=float)
    gy, gx = np.gradient(g)
    e = np.hypot(gx, gy)
    return e / max(1.0, np.percentile(e, 98))


def _cost(box, story_mask, busy):
    x0, y0, x1, y1 = box
    sm = np.asarray(story_mask.crop(box), dtype=float).mean() / 255.0
    bz = busy[y0 // 8:y1 // 8, x0 // 8:x1 // 8].mean()
    hud = sum(max(0, min(x1, b[2]) - max(x0, b[0])) * max(0, min(y1, b[3]) - max(y0, b[1])) for b in HUD_BOXES)
    return 6.0 * sm + 1.0 * bz + 4.0 * hud / ((x1 - x0) * (y1 - y0))


TITLE_SPOTS = {    # where a title block can sit; the emptiest one on this film's map wins
    "left": ((110, 330, 960, 790), "left"),
    "right": ((960, 330, 1810, 790), "right"),
    "high": ((330, 200, 1590, 560), "center"),
    "low": ((330, 520, 1590, 900), "center"),
}


def pick_spot(story_mask, busy, spots=TITLE_SPOTS):
    return min(spots.items(), key=lambda kv: _cost(kv[1][0], story_mask, busy))


def _fit(d, text, font_fn, size, max_w, spacing):
    while size > 40:
        f = font_fn(size)
        w = sum(d.textlength(ch, font=f) for ch in text) + spacing * (len(text) - 1)
        if w <= max_w:
            return f, w
        size -= 4
    f = font_fn(size)
    return f, sum(d.textlength(ch, font=f) for ch in text) + spacing * (len(text) - 1)


def _text_at(d, x, y, text, font, fill, align, spacing=0):
    if spacing:
        widths = [d.textlength(ch, font=font) for ch in text]
        total = sum(widths) + spacing * (len(text) - 1)
        sx = x - total / 2 if align == "center" else (x - total if align == "right" else x)
        for ch, w in zip(text, widths):
            d.text((sx, y), ch, font=font, fill=fill, anchor="lm")
            sx += w + spacing
        return total
    anchor = {"left": "lm", "right": "rm", "center": "mm"}[align]
    d.text((x, y), text, font=font, fill=fill, anchor=anchor)
    return d.textlength(text, font=font)


def _shade_box(box, strength=150, feather=140):
    """A soft dark pool behind a text block, so it reads over any map."""
    m = Image.new("L", (W, H), 0)
    x0, y0, x1, y1 = box
    ImageDraw.Draw(m).rounded_rectangle((x0, y0, x1, y1), radius=60, fill=strength)
    m = m.filter(ImageFilter.GaussianBlur(feather / 2))
    lay = Image.new("RGBA", (W, H), (8, 7, 6, 0))
    lay.putalpha(m)
    return lay


# ------------------------------------------------------------------ opening
def story_camera(story, first_camera, gis_dir=None, pad=0.14, min_gain=1.2):
    """The opening's wide shot: the whole story (every move, place and marker) plus the first scene's view, padded.
    None when the first view already shows nearly all of it (then the opening stays on the first view)."""
    shape = story_shape(story, gis_dir)
    pts = [c for m in shape["moves"] for c in m["coords"]] + [p["lonlat"] for p in shape["places"]] + \
          [m["lonlat"] for m in shape["marks"]]
    if not pts:
        return None
    a = np.array(pts, dtype=float)
    lo, hi = a.min(axis=0), a.max(axis=0)
    span = np.maximum(hi - lo, 0.05)
    box = [lo[0] - pad * span[0], lo[1] - pad * span[1], hi[0] + pad * span[0], hi[1] + pad * span[1]]
    f = fit_aspect(first_camera)
    box = [min(box[0], f[0]), min(box[1], f[1]), max(box[2], f[2]), max(box[3], f[3])]
    wide = fit_aspect(box)
    gain = (wide[2] - wide[0]) / (f[2] - f[0])
    return wide if gain >= min_gain else None


def _crop_affine(rect):
    """PIL affine data that shows the image rectangle rect = (x0, y0, x1, y1) full-frame."""
    x0, y0, x1, y1 = rect
    return ((x1 - x0) / W, 0, x0, 0, (y1 - y0) / H, y0)


def render_opening(story, first_frame, map_only, opening, out_mp4, fps=60, dur=T.INTRO_SEC, gis_dir=None,
                   first_camera=None, wide_map=None, wide_camera=None):
    """first_frame: the film's first frame (with HUD); map_only: the same view without HUD; wide_map/wide_camera:
    the whole story's view (story_camera), from which the camera glides into the first view."""
    shape = story_shape(story, gis_dir)
    wide = wide_map is not None and wide_camera is not None
    base_cam = wide_camera if wide else first_camera
    base_img = wide_map if wide else map_only
    proj = Projector(base_cam)
    story_l = StoryLayer(shape, proj, 0.7, 4.4, grow=0.75)
    smask = story_l.mask()
    (spot, (box, align)) = pick_spot(smask, _busy(base_img))
    forced = opening.get("spot")       # story override: a TITLE_SPOTS name or [x0, y0, x1, y1, align]
    if isinstance(forced, str) and forced in TITLE_SPOTS:
        spot, (box, align) = forced, TITLE_SPOTS[forced]
    elif isinstance(forced, (list, tuple)) and len(forced) == 5:
        spot, box, align = "custom", tuple(int(v) for v in forced[:4]), forced[4]
    x0, y0, x1, y1 = box
    ax = {"left": x0 + 30, "right": x1 - 30, "center": (x0 + x1) / 2}[align]
    # Where the first view sits inside the wide one (both 16:9): the glide ends on it
    if wide:
        f = fit_aspect(first_camera)
        (fx0, fy1), (fx1, fy0) = proj(f[0], f[1]), proj(f[2], f[3])
        target = (fx0, fy0, fx1, fy1)
    else:
        target = (0, 0, W, H)

    kicker = opening.get("kicker", "").upper()
    title = opening.get("title", "").upper()
    subtitle = opening.get("subtitle", "")
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    tfont, tw = _fit(probe, title, T.SERIF_BOLD, 138, (x1 - x0) - 60, 12)
    cy = (y0 + y1) / 2

    def block(d):
        _text_at(d, ax, cy - 120, kicker, T.SERIF(32), MUTED, align, spacing=6)
        rule = 70
        rx = {"left": ax, "right": ax - rule, "center": ax - rule / 2}[align]
        d.line((rx, cy - 80, rx + rule, cy - 80), fill=ACCENT, width=3)
        _text_at(d, ax + 3, cy + 3, title, tfont, (0, 0, 0), align, spacing=12)
        _text_at(d, ax, cy, title, tfont, CREAM, align, spacing=12)
        _text_at(d, ax, cy + 98, subtitle, T.SERIF_ITALIC(46), MUTED, align)

    blk = T._layer(block)
    pool = _shade_box((x0 - 40, y0 + 40, x1 + 40, y1 - 40), strength=165)
    date_font = T.SERIF_BOLD(30)
    G0, G1 = 4.7, dur - 0.75                     # the glide into the first scene
    enc = T._encoder(out_mp4, fps)
    n = int(round(dur * fps))
    for k in range(n):
        t = k / float(fps)
        # Camera: a slow drift on the whole story, then the glide (log-scale zoom) onto the first view
        drift = 1.0 + 0.03 * T._smooth(t / G0)
        r0 = (W / 2 * (1 - 1 / drift), H / 2 * (1 - 1 / drift), W / 2 * (1 + 1 / drift), H / 2 * (1 + 1 / drift))
        g = T._ramp(t, G0, G1)
        if g <= 0:
            rect = r0
        else:
            w0, w1 = r0[2] - r0[0], target[2] - target[0]
            wg = math.exp(math.log(w0) + (math.log(w1) - math.log(w0)) * g)
            c0 = ((r0[0] + r0[2]) / 2, (r0[1] + r0[3]) / 2)
            c1 = ((target[0] + target[2]) / 2, (target[1] + target[3]) / 2)
            cg = (w0 - wg) / max(1e-6, w0 - w1) if abs(w0 - w1) > 1 else g     # centre follows the zoom
            cx, cyy = c0[0] + (c1[0] - c0[0]) * cg, c0[1] + (c1[1] - c0[1]) * cg
            hg = wg * H / W
            rect = (cx - wg / 2, cyy - hg / 2, cx + wg / 2, cyy + hg / 2)
        aff = _crop_affine(rect)
        frame = base_img.transform((W, H), Image.AFFINE, aff, resample=Image.BICUBIC)
        if wide:                                          # the sharp first view takes over as the glide lands
            frame = Image.blend(frame, map_only, T._ramp(t, G1 - 0.45, G1))
        dark = 1.0 - 0.6 * T._ramp(t, 0.0, 1.0)                     # out of black
        dark = max(dark, 0.40 * (1.0 - T._ramp(t, G0, G1)))          # dim under the story, then clear
        frame = Image.blend(frame, Image.new("RGB", (W, H), (10, 9, 8)), dark).convert("RGBA")
        lay = story_l.draw(t, 1.0 - T._ramp(t, G0 + 0.2, G0 + 1.2))
        if lay is not None:
            frame.alpha_composite(lay.transform((W, H), Image.AFFINE, aff, resample=Image.BICUBIC))
        text_a = T._ramp(t, 1.3, 2.4) * (1.0 - T._ramp(t, G0 - 0.2, G0 + 0.6))
        for L in (pool, blk):
            f = T._fade(L, text_a, dy=10 * (1 - T._ramp(t, 1.3, 2.4)))
            if f is not None:
                frame.alpha_composite(f)
        date = story_l.date_at(t)
        if date and text_a > 0:
            dl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            _text_at(ImageDraw.Draw(dl), ax, cy + 168, date, date_font, (232, 92, 84), align, spacing=3)
            frame.alpha_composite(T._fade(dl, text_a))
        out = frame.convert("RGB")
        hud_in = T._ramp(t, dur - 0.75, dur - 1.0 / fps)              # the HUD fades in; the last frame is the film's
        if hud_in > 0:
            out = Image.blend(out, first_frame, hud_in)
        enc.stdin.write(out.tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        raise RuntimeError("FFmpeg failed while encoding the opening")
    return spot


def _zoom_rgba(img, z):
    if abs(z - 1.0) < 1e-4:
        return img
    cx, cy = W / 2.0, H / 2.0
    return img.transform((W, H), Image.AFFINE, (1 / z, 0, cx * (1 - 1 / z), 0, 1 / z, cy * (1 - 1 / z)),
                         resample=Image.BICUBIC)


# ------------------------------------------------------------------ closing
def closing_side(story, gis_dir=None, last_camera=None, hold=1.035):
    """Which side the call to action takes ("left" or "right"): the half of the last view where the story is thinnest.
    The "Up next" frame for YouTube's end-screen video element takes the other half."""
    cam = last_camera or story["beats"][-1].get("camera_bbox", story["meta"]["master_bbox"])
    layer = StoryLayer(story_shape(story, gis_dir), Projector(cam, hold), 0, 1)
    m = np.asarray(layer.mask(), dtype=float)
    for a, rings in layer.areas:
        tmp = Image.new("L", (W, H), 0)
        for ring in rings:
            if len(ring) >= 3:
                ImageDraw.Draw(tmp).polygon([tuple(p) for p in ring], fill=120)
        m = np.maximum(m, np.asarray(tmp, dtype=float))
    return "left" if m[:, :W // 2].sum() <= m[:, W // 2:].sum() else "right"


def _anchor(story, shape, closing):
    if closing.get("anchor"):
        return tuple(closing["anchor"])
    pts = [q for a in shape["areas"] for ring in a["rings"] for q in ring] or [p["lonlat"] for p in shape["places"]]
    if not pts:
        return None
    a = np.array(pts, dtype=float)
    return tuple(a.mean(axis=0))


def render_closing(story, last_frame, map_only, closing, out_mp4, fps=60, dur=T.OUTRO_SEC, gis_dir=None,
                   last_camera=None, hold=1.035):
    shape = story_shape(story, gis_dir)
    side = closing_side(story, gis_dir, last_camera, hold)
    end_z = 1.035                                       # the drift carries on from the last frame's zoom
    story_l = StoryLayer(shape, Projector(last_camera, hold), 0.9, 3.6, grow=0.5, names=False)
    anchor = _anchor(story, shape, closing)
    anchor_px = Projector(last_camera, hold)(*anchor) if anchor else (W / 2, H / 2)

    # The closing number as a callout pinned to its place, in the emptier quarter beside it
    stat, detail = closing.get("stat", ""), closing.get("stat_detail", "")
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    sfont = T.SERIF_BOLD(92)
    dfont = T.SERIF_ITALIC(40)
    sw = max(probe.textlength(stat, font=sfont), max([probe.textlength(l, font=dfont) for l in T._wrap(probe, detail, dfont, 620)] or [0]))
    busy = _busy(map_only)
    smask = story_l.mask()
    ax_, ay_ = anchor_px
    cands = {}
    for name, (dx, dy) in {"ne": (1, -1), "nw": (-1, -1), "se": (1, 1), "sw": (-1, 1)}.items():
        bx0 = ax_ + 90 if dx > 0 else ax_ - 90 - sw - 40
        by0 = ay_ - 330 if dy < 0 else ay_ + 70
        box = (int(max(30, min(W - sw - 70, bx0))), int(max(200, min(H - 420, by0))))
        box = (box[0], box[1], int(box[0] + sw + 40), box[1] + 260)
        cands[name] = (box, "left")
    _, (sbox, _a) = pick_spot(smask, busy, cands)
    sx, sy = sbox[0] + 20, sbox[1] + 70
    lines = T._wrap(probe, detail, dfont, 620)

    def stat_block(d):
        tx = sx
        d.text((tx + 3, sy + 3), stat, font=sfont, fill=(0, 0, 0), anchor="lm")
        d.text((tx, sy), stat, font=sfont, fill=CREAM, anchor="lm")
        d.line((tx, sy + 62, tx + 90, sy + 62), fill=ACCENT, width=3)
        for j, ln in enumerate(lines):
            d.text((tx, sy + 112 + 48 * j), ln, font=dfont, fill=MUTED, anchor="lm")
        # the leader to the place the number is about
        ex = sbox[0] if sbox[0] > ax_ else sbox[2]
        ey = min(max(ay_, sbox[1] + 20), sbox[3] - 20)
        d.line((ax_, ay_, ex, ey), fill=CREAM + (200,), width=2)
        d.ellipse((ax_ - 9, ay_ - 9, ax_ + 9, ay_ + 9), outline=CREAM, width=3)

    stat_l = T._layer(stat_block)
    stat_pool = _shade_box((sbox[0] - 30, sbox[1] - 10, sbox[2] + 30, sbox[3] + 10), strength=150, feather=110)

    # Call to action on the thinner side, "Up next" frame on the other (YouTube's end-screen elements go there)
    cta = _cta_layers(closing, side)
    edge = Image.new("L", (W, 1))
    edge.putdata([int(190 * max(0.0, 1.0 - ((x if side == "left" else W - 1 - x) / 1150.0))) for x in range(W)])
    cta_shade = Image.new("RGBA", (W, H), (8, 6, 4, 0))
    cta_shade.putalpha(edge.resize((W, H)))

    enc = T._encoder(out_mp4, fps)
    n = int(round(dur * fps))
    for k in range(n):
        t = k / float(fps)
        u = k / float(max(1, n - 1))
        z = end_z + 0.05 * T._smooth(u)
        base = T._zoom(map_only, z)
        if t < 1.3:                                            # the HUD cards leave, the map stays where it was
            base = Image.blend(T._zoom(last_frame, z / end_z), base, T._ramp(t, 0.1, 1.2))
        dark = 0.38 * T._ramp(t, 0.3, 2.0) + 0.17 * T._ramp(t, 4.2, 5.2)
        dark = max(dark, T._ramp(t, dur - 0.9, dur))
        frame = Image.blend(base, Image.new("RGB", (W, H), (10, 9, 8)), dark).convert("RGBA")
        story_a = (1.0 - 0.6 * T._ramp(t, 4.3, 5.3)) * (1.0 - T._ramp(t, dur - 0.9, dur))
        lay = story_l.draw(t, story_a, areas=True, area_t0=0.4)
        if lay is not None:
            frame.alpha_composite(_zoom_rgba(lay, z / end_z))
        sa = T._ramp(t, 2.2, 3.1) * (1.0 - T._ramp(t, 4.1, 4.8))
        for L in (stat_pool, stat_l):
            f = T._fade(L, sa)
            if f is not None:
                frame.alpha_composite(f)
        out_a = 1.0 - T._ramp(t, dur - 0.9, dur)
        f = T._fade(cta_shade, T._ramp(t, 3.9, 5.0) * out_a)
        if f is not None:
            frame.alpha_composite(f)
        for L, (a0, a1), lift in cta:
            f = T._fade(L, T._ramp(t, a0, a1) * out_a, dy=lift * (1 - T._ramp(t, a0, a1)))
            if f is not None:
                frame.alpha_composite(f)
        enc.stdin.write(frame.convert("RGB").tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        raise RuntimeError("FFmpeg failed while encoding the closing")
    return side


def _cta_layers(closing, side):
    """The question, comment prompt, Subscribe button and "Up next" frame, mirrored to the chosen side."""
    question, prompt, cta, tagline = (closing.get(k, "") for k in ("question", "prompt", "cta", "tagline"))
    X0 = 150 if side == "left" else 1030
    FX0 = 1060 if side == "left" else 160

    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    n_q = len(T._wrap(probe, question, T.SERIF_BOLD(74), 740))

    def head(d, S):
        y = 300 * S
        w = T._spaced(d, (X0 * S, y), "YOUR TURN", T.SERIF_BOLD(28 * S), ACCENT, 6 * S, anchor="left")
        d.line(((X0 + 14) * S + w, y, (X0 + 74) * S + w, y), fill=ACCENT, width=2 * S)
        y += 78 * S
        for line in T._wrap(d, question, T.SERIF_BOLD(74 * S), 740 * S):
            d.text((X0 * S, y), line, font=T.SERIF_BOLD(74 * S), fill=CREAM, anchor="lm")
            y += 88 * S

    def comment(d, S):
        y = (378 + 88 * n_q + 40) * S
        bx, by, bw, bh = X0 * S, y - 26 * S, 64 * S, 46 * S
        d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=12 * S, outline=CREAM, width=4 * S)
        d.polygon([(bx + 14 * S, by + bh - 2 * S), (bx + 30 * S, by + bh - 2 * S), (bx + 12 * S, by + bh + 16 * S)], fill=CREAM)
        for k in range(3):
            cx = bx + (18 + 14 * k) * S
            d.ellipse((cx - 4 * S, by + 19 * S, cx + 4 * S, by + 27 * S), fill=CREAM)
        d.text((bx + bw + 26 * S, y), prompt, font=T.SERIF_ITALIC(46 * S), fill=MUTED, anchor="lm")

    def button(d, S):
        y = (378 + 88 * n_q + 150) * S
        f = T.SERIF_BOLD(34 * S)
        label_w = sum(d.textlength(ch, font=f) for ch in "SUBSCRIBE") + 5 * S * 8
        bw, bh = int(label_w + 128 * S), 82 * S
        x0, y0 = X0 * S, y - bh // 2
        d.rounded_rectangle((x0 + 4 * S, y0 + 6 * S, x0 + bw + 4 * S, y0 + bh + 6 * S), radius=bh // 2, fill=(0, 0, 0, 110))
        d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=bh // 2, fill=ACCENT)
        cx, cy = x0 + 52 * S, y
        d.pieslice((cx - 15 * S, cy - 20 * S, cx + 15 * S, cy + 10 * S), 180, 360, fill=CREAM)
        d.polygon([(cx - 15 * S, cy - 5 * S), (cx + 15 * S, cy - 5 * S), (cx + 20 * S, cy + 11 * S), (cx - 20 * S, cy + 11 * S)], fill=CREAM)
        d.rounded_rectangle((cx - 22 * S, cy + 9 * S, cx + 22 * S, cy + 15 * S), radius=3 * S, fill=CREAM)
        d.ellipse((cx - 5 * S, cy + 15 * S, cx + 5 * S, cy + 23 * S), fill=CREAM)
        d.ellipse((cx - 3 * S, cy - 25 * S, cx + 3 * S, cy - 19 * S), fill=CREAM)
        T._spaced(d, (x0 + 92 * S, y), "SUBSCRIBE", f, CREAM, 5 * S, anchor="left")
        d.text((X0 * S, y + bh // 2 + 40 * S), cta, font=T.SERIF(36 * S), fill=MUTED, anchor="lm")

    def frame(d, S):
        fx0, fy0, fw = FX0, 346, 700
        fh = int(fw * 9 / 16)
        fx1, fy1 = fx0 + fw, fy0 + fh
        d.rectangle((fx0 * S, fy0 * S, fx1 * S, fy1 * S), fill=(10, 8, 6, 120), outline=(247, 241, 223, 110), width=2 * S)
        L = 46
        for (x, y, sx, sy) in [(fx0, fy0, 1, 1), (fx1, fy0, -1, 1), (fx0, fy1, 1, -1), (fx1, fy1, -1, -1)]:
            x, y = (x - 10 * sx) * S, (y - 10 * sy) * S
            d.line((x, y, x + L * sx * S, y), fill=CREAM, width=4 * S)
            d.line((x, y, x, y + L * sy * S), fill=CREAM, width=4 * S)
        # a dark tag behind the header, so town names baked into the map never show through it
        tw = sum(d.textlength(ch, font=T.SERIF_BOLD(28 * S)) for ch in "UP NEXT") + 6 * S * 6
        d.rounded_rectangle(((fx0 - 18) * S, (fy0 - 74) * S, fx0 * S + tw + 92 * S, (fy0 - 18) * S),
                            radius=10 * S, fill=(10, 8, 6, 215))
        w = T._spaced(d, (fx0 * S, (fy0 - 46) * S), "UP NEXT", T.SERIF_BOLD(28 * S), CREAM, 6 * S, anchor="left")
        d.line(((fx0 + 14) * S + w, (fy0 - 46) * S, (fx0 + 74) * S + w, (fy0 - 46) * S), fill=ACCENT, width=2 * S)
        if tagline:
            d.text(((fx0 + fx1) / 2 * S, (fy1 + 62) * S), tagline, font=T.SERIF_ITALIC(34 * S), fill=MUTED, anchor="mm")

    # a soft pool under the "Up next" frame, so map lettering beneath it (towns, routes) recedes behind its label
    fpool = _shade_box((FX0 - 50, 346 - 110, FX0 + 750, 346 + 394 + 110), strength=150, feather=120)
    return [(T._layer2x(head), (4.5, 5.4), 14), (fpool, (4.7, 5.7), 0), (T._layer2x(frame), (4.9, 5.9), 0),
            (T._layer2x(comment), (5.4, 6.3), 10), (T._layer2x(button), (6.0, 6.9), 12)]
