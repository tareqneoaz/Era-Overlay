#!/usr/bin/env python3
"""Three Test & Compare thumbnails for "D-Day, Hour by Hour", one per title (youtube.json titles A/B/C).

Each completes its own title without repeating its words (CLAUDE.md "Thumbnails", 16-point audit):
  A  "D-Day, Hour by Hour | Satellite Battle Map (6 June 1944)"  -> the midnight map, all five beachheads:
     "5 BEACHES" / "1 DAY"
  B  "At Omaha Beach, Everything Went Wrong at Once"             -> Omaha at H-hour, the 1st and 29th Divisions on
     the sand under the 352nd: "27 TANKS SANK" (FACTS.md: 27 of the swimming tanks launched offshore sank)
  C  "156,000 Men Landed on D-Day, and Caen Still Held"          -> Caen at midnight, the 21st Panzer in front of it,
     the British and Canadians short of it: "5 KM SHORT" (the nearest Canadians about 5 km away at midnight)

Every picture is a frame of the finished film (code-drawn map, no AI images). The crops leave out the film's HUD
cards; the words sit on a mid-tone slate panel; one focal colour (the channel red); a hairline light edge for
YouTube dark mode; the bottom-right 15% carries no text (YouTube's time stamp).

Run from the studio folder after the build:  .venv\\Scripts\\python.exe projects/dday_1944/research/thumbnails.py
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, os.path.abspath(os.path.join(PROJ, "..", "..")))
from engine import titles as T  # noqa: E402

W, H = 1280, 720
RED = (224, 69, 63)
CREAM = (250, 246, 236)
SLATE = (44, 54, 66)


def heavy(size):
    """Heavy block type: Bahnschrift/Arial Black on the PC, Inter Display Black in the cloud session."""
    win = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    for p in (os.path.join(win, "ariblk.ttf"), "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",
              os.path.join(win, "bahnschrift.ttf")):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def beat_time(story, idx, frac):
    """Time in the master film of `frac` through beat `idx` (after the cold open and the opening title)."""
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


def grade(img):
    img = ImageEnhance.Color(img).enhance(1.25)
    img = ImageEnhance.Contrast(img).enhance(1.12)
    img = ImageEnhance.Brightness(img).enhance(1.10)
    return img.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))


def panel(img, side, width):
    """Mid-tone slate panel behind the words, feathered into the map."""
    mask = Image.new("L", (W, H))
    feather = 160
    px = mask.load()
    for x in range(W):
        d = x if side == "left" else W - 1 - x
        a = 235 if d < width else max(0, int(235 * (1 - (d - width) / feather) ** 1.5)) if d < width + feather else 0
        for y in range(H):
            px[x, y] = a
    return Image.composite(Image.new("RGB", (W, H), SLATE), img, mask)


def top_band(img, height):
    mask = Image.new("L", (W, H))
    px = mask.load()
    for y in range(H):
        a = 255 if y < height else max(0, int(250 * (1 - (y - height) / 120) ** 1.5)) if y < height + 120 else 0
        for x in range(W):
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


def line(d, cy, parts, size, gap=36, max_w=W - 120):
    """One line of heavy words, each in its own colour, shrunk to fit and centred on height cy."""
    while True:
        f = heavy(size)
        widths = [d.textlength(t, font=f) for t, _ in parts]
        if sum(widths) + gap * (len(parts) - 1) <= max_w or size <= 60:
            break
        size -= 4
    x = (W - sum(widths) - gap * (len(parts) - 1)) / 2
    for (t, c), w in zip(parts, widths):
        words(d, x, cy, t, size, c, anchor="lm")
        x += w + gap
    return size


def edge(img):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W - 1, H - 1), outline=(235, 235, 235), width=2)
    return img


def crop(frame, box):
    """box = (x0, y0, x1, y1) in the 1920x1080 frame, 16:9, clear of the HUD cards."""
    return frame.crop(box).resize((W, H), Image.LANCZOS)


def main():
    story = json.load(open(os.path.join(PROJ, "story.json"), encoding="utf-8"))
    out = {}

    # A: midnight, all five beachheads (scene 30, "The cost of one day", settled); words on a band across the top that also covers the
    # film's clock card and minimap; the crop stops above the bottom card
    f = frame_at(beat_time(story, 29, 0.92), "A")
    img = grade(crop(f, (60, 15, 1700, 938)))
    img = top_band(img, 172)
    d = ImageDraw.Draw(img)
    line(d, 86, [("5 BEACHES", CREAM), ("1 DAY", RED)], 138)
    out["A"] = edge(img)

    # B: Omaha, Dog Green at 06:45 (scene 14, settled); words on the left panel, the beach on the right
    f = frame_at(beat_time(story, 13, 0.92), "B")
    img = grade(crop(f, (420, 235, 1660, 933)))
    img = panel(img, "left", 400)
    d = ImageDraw.Draw(img)
    words(d, 44, 120, "27", 220, RED)
    words(d, 44, 350, "TANKS", 120, CREAM, max_w=430)
    words(d, 44, 480, "SANK", 120, CREAM, max_w=430)
    out["B"] = edge(img)

    # C: Caen at midnight (scene 29, settled), the Allied line short of it; words on a band across the sea
    f = frame_at(beat_time(story, 28, 0.92), "C")
    img = grade(crop(f, (460, 215, 1760, 946)))
    img = top_band(img, 172)
    d = ImageDraw.Draw(img)
    line(d, 86, [("5 KM", RED), ("SHORT", CREAM)], 150)
    out["C"] = edge(img)

    for k, img in out.items():
        p = os.path.join(PROJ, f"thumb_{k}.png")
        img.save(p)
        print(f"[Thumbnails] {p}")


if __name__ == "__main__":
    main()
