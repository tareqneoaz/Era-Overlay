#!/usr/bin/env python3
"""Three Test & Compare thumbnails for Pearl Harbor 1941, one per title (youtube.json titles A/B/C).

Each completes its own title without repeating its words (CLAUDE.md "Thumbnails"; research/title_audit.md):
  A  "Pearl Harbor 1941: Why Japan Struck, and Why the Gamble Failed"      -> "2,403 KILLED": the USS Arizona
     photograph beside Battleship Row on the Sentinel-2 image, the Arizona's berth marked (hook counter, tally)
  B  "Pearl Harbor on the Map: What Japan Missed on 7 December 1941"       -> "0 CARRIERS": scene 31, Enterprise,
     Lexington and the harbour on the Pacific map (card: "NOT IN HARBOR: Enterprise, Lexington, Saratoga")
  C  "Why Japan's Pearl Harbor Gamble Failed: Carriers, Fuel and Salvage"  -> "6 OF 8 BACK": USS West Virginia
     burning on 7 December (she was raised and returned to service) beside the harbour (card: "SIX OF EIGHT")

Pictures: frames of the finished film and the map drawn by the film's own renderer (no AI images), plus public-
domain photographs (US Navy / National Archives) from photos/raw. Words on dark panels, one focal colour (the
channel red), a hairline light edge for YouTube dark mode, the bottom-right 15% left free of text.

Run from the studio folder after the build:  .venv\\Scripts\\python.exe projects/pearl_harbor_1941/research/thumbnails.py
"""
import copy
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(PROJ, "..", ".."))
sys.path.insert(0, ROOT)
from engine import titles as T  # noqa: E402

W, H = 1280, 720
RED = (224, 69, 63)
CREAM = (250, 246, 236)
SLATE = (44, 54, 66)


def heavy(size):
    """Heavy block type: Arial Black on the PC, Inter Display Black in the cloud session."""
    win = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    for p in (os.path.join(win, "ariblk.ttf"), "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", "/usr/share/fonts/opentype/inter/Inter-Black.otf",
              os.path.join(win, "bahnschrift.ttf")):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def beat_time(story, idx, frac):
    t = (float(story["meta"].get("hook_sec", 0.0)) if story["meta"].get("hook") else 0.0) + \
        (T.INTRO_SEC if story["meta"].get("opening") else 0.0)
    for b in story["beats"][:idx]:
        t += float(b["duration_sec"])
    return t + frac * float(story["beats"][idx]["duration_sec"])


def frame_at(t, name):
    out = os.path.join(PROJ, "previews", f"_thumb_{name}.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", os.path.join(PROJ, "output_master.mp4"),
                    "-frames:v", "1", out], check=True)
    return Image.open(out).convert("RGB")


def map_frame(story, idx, name, drop=("photo", "stamp", "callouts"), camera_of=None):
    """The beat's settled view drawn by the film's renderer without its photo card, stamp, captions and marker
    times; camera_of = another beat whose (wider) view to use."""
    from engine.renderer import load_palette, render_beat_frame
    from engine.timeline import prepare_story, state_at
    st = copy.deepcopy(story)
    for k in drop:
        st["beats"][idx].pop(k, None)
    if camera_of is not None:
        st["beats"][idx]["camera_bbox"] = st["beats"][camera_of]["camera_bbox"]
    prepare_story(st)
    s = state_at(st, idx, st["beats"][idx - 1], 1.0, 1.0)
    for m in s.get("markers", []):
        m["label"] = ""
    out = os.path.join(PROJ, "previews", f"_thumb_{name}_map.png")
    render_beat_frame(st, s, load_palette(), out, gis_dir=os.path.join(PROJ, "gis"))
    return Image.open(out).convert("RGB")


def grade(img, color=1.2, contrast=1.1, bright=1.08):
    img = ImageEnhance.Color(img).enhance(color)
    img = ImageEnhance.Contrast(img).enhance(contrast)
    img = ImageEnhance.Brightness(img).enhance(bright)
    return img.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))


def cover(img, w, h, fx=0.5, fy=0.5):
    """Crop img to the w:h aspect around the focus (fx, fy), then resize to w x h."""
    ar = w / h
    iw, ih = img.size
    if iw / ih > ar:
        cw, ch = int(ih * ar), ih
    else:
        cw, ch = iw, int(iw / ar)
    x0 = min(max(0, int(fx * iw - cw / 2)), iw - cw)
    y0 = min(max(0, int(fy * ih - ch / 2)), ih - ch)
    return img.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.LANCZOS)


def fade_bottom(img, x0, x1, top, strength=235):
    """A dark gradient rising from the bottom of columns x0..x1, for words over a photograph."""
    mask = Image.new("L", (W, H))
    d = ImageDraw.Draw(mask)
    for y in range(top, H):
        a = int(strength * min(1.0, (y - top) / max(1, (H - top) * 0.55)))
        d.line((x0, y, x1, y), fill=a)
    return Image.composite(Image.new("RGB", (W, H), (12, 14, 18)), img, mask)


def side_panel(img, x0, x1, feather=120):
    mask = Image.new("L", (W, H))
    px = mask.load()
    for x in range(W):
        if x0 <= x <= x1:
            a = 230
        elif x0 - feather < x < x0:
            a = int(230 * (1 - (x0 - x) / feather) ** 1.5)
        else:
            a = 0
        for y in range(H):
            px[x, y] = a
    return Image.composite(Image.new("RGB", (W, H), SLATE), img, mask)


def words(d, x, y, text, size, fill, anchor="la", max_w=None):
    f = heavy(size)
    while max_w and d.textlength(text, font=f) > max_w and size > 40:
        size -= 4
        f = heavy(size)
    d.text((x + 5, y + 7), text, font=f, fill=(0, 0, 0), anchor=anchor, stroke_width=8, stroke_fill=(0, 0, 0))
    d.text((x, y), text, font=f, fill=fill, anchor=anchor, stroke_width=7, stroke_fill=(10, 12, 16))
    return size


def ring(d, x, y, r=22):
    d.ellipse((x - r - 6, y - r - 6, x + r + 6, y + r + 6), outline=(255, 255, 255), width=4)
    d.ellipse((x - r, y - r, x + r, y + r), outline=RED, width=6)
    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=RED, outline=(255, 255, 255), width=3)


def edge(img):
    ImageDraw.Draw(img).rectangle((0, 0, W - 1, H - 1), outline=(235, 235, 235), width=2)
    return img


def photo(key):
    import glob
    hits = [h for h in sorted(glob.glob(os.path.join(PROJ, "photos", "raw", key + ".*"))) if not h.endswith(".json")]
    return Image.open(hits[0]).convert("RGB")


def split(left, right, cut):
    img = Image.new("RGB", (W, H))
    img.paste(left, (0, 0))
    img.paste(right, (cut, 0))
    d = ImageDraw.Draw(img)
    d.line((cut, 0, cut, H), fill=(10, 12, 16), width=8)
    d.line((cut + 4, 0, cut + 4, H), fill=(235, 235, 235), width=2)
    return img


def main():
    story = json.load(open(os.path.join(PROJ, "story.json"), encoding="utf-8"))
    out = {}
    cut = 600

    # A: the Arizona photograph (left) beside her berth on Battleship Row (right, the film's 8:06 view)
    m = map_frame(story, 20, "A", camera_of=19)
    from engine.signature import Projector
    from engine.timeline import prepare_story, state_at
    st = copy.deepcopy(story)
    st["beats"][20]["camera_bbox"] = st["beats"][19]["camera_bbox"]
    prepare_story(st)
    CENTRE["A"] = tuple(int(v) for v in Projector(state_at(st, 20, st["beats"][19], 1.0, 1.0)["camera_bbox"])(
        *ARIZONA))
    mx, my = CENTRE["A"]
    hw, hh = HALF["A"]
    x0 = min(max(430, mx - hw), 1550 - 2 * hw)       # inside the frame, clear of the clock card and minimap
    y0 = min(max(0, my - hh), 935 - 2 * hh)          # above the bottom card
    right = grade(m.crop((x0, y0, x0 + 2 * hw, y0 + 2 * hh)).resize((W - cut, H), Image.LANCZOS))
    left = grade(cover(photo("arizona"), cut, H, 0.50, 0.42), color=1.0, contrast=1.18, bright=1.02)
    img = split(left, right, cut)
    k = (W - cut) / (2.0 * hw)
    ring(ImageDraw.Draw(img), int(cut + (mx - x0) * k), int((my - y0) * k))
    img = fade_bottom(img, 0, cut, 330)
    d = ImageDraw.Draw(img)
    words(d, 36, 420, "2,403", 150, RED, max_w=cut - 60)
    words(d, 36, 572, "KILLED", 112, CREAM, max_w=cut - 60)
    out["A"] = edge(img)

    # B: scene 31, the carriers away from Pearl Harbor (Midway, Lexington, Enterprise); words on the open ocean
    f = frame_at(beat_time(story, 30, 0.92), "B")
    img = grade(f.crop(CROP["B"]).resize((W, H), Image.LANCZOS), color=1.15)
    img = side_panel(img, 930, W)
    d = ImageDraw.Draw(img)
    words(d, 1105, 250, "0", 300, RED, anchor="mm")
    words(d, 1105, 455, "CARRIERS", 96, CREAM, anchor="mm", max_w=330)
    out["B"] = edge(img)

    # C: USS West Virginia burning (left; raised and back in service in 1944) beside the harbour (right)
    m = map_frame(story, 35, "C", drop=("photo", "stamp", "callouts", "chapter"))
    mx, my = CENTRE["C"]
    hw, hh = HALF["C"]
    right = grade(m.crop((mx - hw, my - hh, mx + hw, my + hh)).resize((W - cut, H), Image.LANCZOS))
    left = grade(cover(photo("west_virginia"), cut, H, 0.52, 0.45), color=1.0, contrast=1.15, bright=1.02)
    img = split(left, right, cut)
    k = (W - cut) / (2.0 * hw)                       # the battleships hit: ring their berths on the map half
    for bx, by in ROW_C:
        ring(ImageDraw.Draw(img), int(cut + (bx - mx + hw) * k), int((by - my + hh) * k), r=14)
    img = fade_bottom(img, 0, cut, 300)
    d = ImageDraw.Draw(img)
    words(d, 36, 400, "6 OF 8", 140, RED, max_w=cut - 60)
    words(d, 36, 560, "BACK", 130, CREAM, max_w=cut - 60)
    out["C"] = edge(img)

    for k, img in out.items():
        p = os.path.join(PROJ, f"thumb_{k}.png")
        img.save(p)
        print(f"[Thumbnails] {p}")


# Map centres (1920x1080 film pixels) for A and C's map halves, and B's crop (16:9, clear of the clock card,
# minimap and bottom card), measured on frames of the finished film
CENTRE = {"A": None, "C": (950, 445)}             # A: the Arizona's berth in scene 20's harbour view
ARIZONA = (202.0499, 21.3648)
HALF = {"A": (430, 455), "C": (300, 318)}          # half-width, half-height of the map crop (aspect 680:720)
ROW_C = [(965, 411), (915, 467), (722, 671)]      # West Virginia, California, Nevada (Hospital Point): raised, back in service
CROP = {"B": (60, 200, 1360, 931)}


if __name__ == "__main__":
    main()
