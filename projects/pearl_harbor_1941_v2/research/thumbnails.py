#!/usr/bin/env python3
"""Thumbnails for Pearl Harbor 1941 (v2): three picture options under the owner's one title, each carrying the
owner's thumbnail text exactly as given, "What Japan Missed" (owner rule, 11 Dec 2026; a thumbnail test,
youtube.json "test": "thumbnails").

  A  the harbor: Battleship Row burning (the opening shot, drawn a little wider), and the two things the attack left
     standing ringed in gold, the dry docks and the fuel tank farms
  B  the burning row close (the film's opening shot), the words beside it: the picture shows what was hit, the words
     ask what was not
  C  the ledger: the burning harbor over the row of eight battleships, six of them raised and back in blue (the
     treatment's thumbnail idea, "the six that came back")

Pictures are drawn by the film's own renderer from the story (no AI images, no stock); words in heavy block type
with a black stroke on a slate panel; one focal colour (gold for what was missed); a hairline light edge for
YouTube dark mode; the bottom-right 15% left clear for the time stamp.

    python projects/pearl_harbor_1941_v2/research/thumbnails.py      (writes thumb_A/B/C.png in the project)
"""
import copy
import json
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

W, H = 1280, 720
GOLD = (240, 190, 76)
CREAM = (250, 246, 236)
SLATE = (40, 50, 62)
WORDS = ["WHAT", "JAPAN", "MISSED"]                  # the owner's thumbnail text, exactly as given

HARBOR = [202.018, 21.342, 202.082, 21.382]
TANKS = [202.0580, 21.3560]
NAVY_YARD = [202.0450, 21.3505]
PEARL = [202.05, 21.36]
WIDE_ROW = [202.024, 21.345, 202.074, 21.377]       # the burning row with the Navy Yard and the tank farms in view


def heavy(size):
    win = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    for p in (os.path.join(win, "ariblk.ttf"), "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",
              "/usr/share/fonts/opentype/inter/Inter-Black.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              os.path.join(win, "bahnschrift.ttf")):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def draw_scene(idx, name, camera=None, cues=None, since=30.0, tilt=None, grade=None):
    """Scene `idx` drawn by the film's renderer at `since` seconds, no captions or date, with only `cues`."""
    from engine.renderer import load_palette, render_beat_frame
    from engine.timeline import prepare_story, state_at
    from engine import explainer
    story = json.load(open(os.path.join(PROJ, "story.json"), encoding="utf-8"))
    st = copy.deepcopy(story)
    st["meta"]["captions"] = False
    b = st["beats"][idx]
    if camera:
        b["camera_bbox"] = camera
    if tilt is not None:
        b["tilt"] = tilt
    if grade is not None:
        b["grade"] = grade
    b["cues"] = cues if cues is not None else []
    b["camera_cues"] = []
    for k in ("clock_main", "clock_note"):
        b.pop(k, None)
    b["hide_time"] = True
    prepare_story(st)
    explainer.resolve(st, PROJ)
    s = state_at(st, idx, st["beats"][max(0, idx - 1)], 1.0, 1.0, since=since)
    s.pop("clock_main_label", None)                     # no date chip on a thumbnail
    out = os.path.join(PROJ, "previews", f"_thumb_{name}.png")
    render_beat_frame(st, s, load_palette(), out, gis_dir=os.path.join(PROJ, "gis"))
    return Image.open(out).convert("RGB")


def grade_img(img, color=1.15, contrast=1.12, bright=1.1):
    img = ImageEnhance.Color(img).enhance(color)
    img = ImageEnhance.Contrast(img).enhance(contrast)
    img = ImageEnhance.Brightness(img).enhance(bright)
    return img.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))


def crop(img, box):
    """box = (x0, y0, x1, y1) in the 1920x1080 frame, any 16:9 window; scaled to the thumbnail."""
    return img.resize((1920, 1080), Image.LANCZOS).crop(box).resize((W, H), Image.LANCZOS)


def panel(img, x0, x1, feather=110):
    mask = Image.new("L", (W, H))
    d = ImageDraw.Draw(mask)
    for x in range(W):
        a = 228 if x0 <= x <= x1 else int(228 * max(0.0, 1 - min(abs(x - x0), abs(x - x1)) / feather) ** 1.5)
        d.line((x, 0, x, H), fill=a)
    return Image.composite(Image.new("RGB", (W, H), SLATE), img, mask)


def words(img, x, y0, max_w, colors=(CREAM, CREAM, GOLD), size=150):
    """The three words stacked, each shrunk to fit the panel; MISSED in the focal colour."""
    d = ImageDraw.Draw(img)
    y = y0
    for w, col in zip(WORDS, colors):
        s = size
        f = heavy(s)
        while d.textlength(w, font=f) > max_w and s > 40:
            s -= 4
            f = heavy(s)
        d.text((x + 5, y + 7), w, font=f, fill=(0, 0, 0), anchor="la", stroke_width=8, stroke_fill=(0, 0, 0))
        d.text((x, y), w, font=f, fill=col, anchor="la", stroke_width=7, stroke_fill=(10, 12, 16))
        y += int(s * 1.02)
    return y


def edge(img):
    ImageDraw.Draw(img).rectangle((0, 0, W - 1, H - 1), outline=(235, 235, 235), width=2)
    return img


def gold_ring(r):
    return {"type": "ring", "at": -30, "r": r, "color": "gold"}


def main():
    out = {}
    # A: the burning row, and the dry docks and the tank farms it left standing ringed in gold; words on the left
    m = draw_scene(0, "A", camera=WIDE_ROW, since=18.0,
                   cues=[dict(gold_ring(80), coordinates=TANKS), dict(gold_ring(80), coordinates=NAVY_YARD)])
    img = grade_img(crop(m, (40, 40, 1720, 985)))
    img = panel(img, 0, 420)
    words(img, 30, 160, 380)
    out["A"] = edge(img)

    # B: the burning row close (the opening shot), words on the right: what the picture does not show
    m = draw_scene(0, "B", since=18.0, cues=[])
    img = grade_img(crop(m, (0, 0, 1880, 1058)))
    img = panel(img, 860, W)
    words(img, 892, 150, 350, size=128)
    out["B"] = edge(img)

    # C: the harbor under smoke, the ledger: six of eight back in blue, Arizona and Oklahoma grey
    names = ["Arizona", "Oklahoma", "California", "West Virginia", "Nevada", "Pennsylvania", "Maryland", "Tennessee"]
    ledger = {"type": "ledger", "at": -30, "names": names, "y": 0.30, "width": 0.92,
              "fates": [{"at": -30, "ships": [0, 1, 2, 3], "fate": "sink"}, {"at": -30, "ships": [4], "fate": "beach"},
                        {"at": -30, "ships": [5, 6, 7], "fate": "damaged"},
                        {"at": -30, "ships": [2, 3, 4, 5, 6, 7], "fate": "restore"},
                        {"at": -30, "ships": [0, 1], "fate": "grey"}]}
    m = draw_scene(0, "C", camera=WIDE_ROW, since=18.0, cues=[ledger])
    img = grade_img(crop(m, (20, 0, 1900, 1058)))
    top = Image.new("L", (W, H))
    d = ImageDraw.Draw(top)
    for y in range(0, 300):
        d.line((0, y, W, y), fill=240 if y < 130 else int(240 * max(0.0, 1 - (y - 130) / 170) ** 0.8))
    img = Image.composite(Image.new("RGB", (W, H), SLATE), img, top)
    dd = ImageDraw.Draw(img)
    f = heavy(118)
    line = " ".join(WORDS)
    while dd.textlength(line, font=f) > W - 80:
        f = heavy(f.size - 4)
    xs = (W - dd.textlength(line, font=f)) / 2
    for k, w in enumerate(WORDS):
        col = GOLD if w == "MISSED" else CREAM
        dd.text((xs + 5, 38 + 7), w, font=f, fill=(0, 0, 0), stroke_width=8, stroke_fill=(0, 0, 0))
        dd.text((xs, 38), w, font=f, fill=col, stroke_width=7, stroke_fill=(10, 12, 16))
        xs += dd.textlength(w + " ", font=f)
    out["C"] = edge(img)

    for k, img in out.items():
        p = os.path.join(PROJ, f"thumb_{k}.png")
        img.save(p)
        img.resize((168, 94), Image.LANCZOS).save(os.path.join(PROJ, "previews", f"thumb_{k}_168.png"))
        print(f"[Thumbnails] {p}")


if __name__ == "__main__":
    main()
