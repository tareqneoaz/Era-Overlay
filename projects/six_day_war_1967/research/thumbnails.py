#!/usr/bin/env python3
"""Three Test & Compare thumbnails for "The Six-Day War, Day by Day", one per title (youtube.json titles A/B/C).

Each completes its own title without repeating its words (CLAUDE.md "Thumbnails", 16-point audit; research/title_audit.md):
  A  "The Six-Day War, Day by Day | Satellite Map (June 1967)"   -> 07:50 on 5 June, the three Israeli divisions
     crossing into Sinai against Egypt's: "~100,000 MEN" (the film's card: "Egypt: about 100,000 men in Sinai")
  B  "07:45, 5 June 1967: The Strike That Opened the Six-Day War" -> the first wave in flight over the sea:
     "ALL BUT 12 JETS" (the narration: "All but twelve of its nearly two hundred operational jets")
  C  "Six Days That Redrew the Middle East Map (1967)"            -> 11 June, every area taken outlined:
     "70,000 KM²" (the film's counter and end card: about 70,000 km²)

Every picture is a frame of the finished film (code-drawn map, no AI images). The crops leave out the film's HUD
cards; the words sit on a mid-tone slate panel over ground outside the story (the Nile delta, the sea); one focal
colour (the channel red); a hairline light edge for YouTube dark mode; the bottom-right 15% carries no text.

Run from the studio folder after the build:  .venv\\Scripts\\python.exe projects/six_day_war_1967/research/thumbnails.py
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

    # A: 07:50 on 5 June (scene 5, settled): Tal at Rafah, Yoffe and Sharon against Egypt's divisions; words on the
    # left panel over the sea and the Egyptian rear
    f = frame_at(beat_time(story, 4, FRAC["A"]), "A")
    img = grade(crop(f, CROP["A"]))
    img = panel(img, "left", 420)
    d = ImageDraw.Draw(img)
    words(d, 44, 250, "~100,000", 140, RED, max_w=440)
    words(d, 44, 420, "MEN", 190, CREAM, max_w=440)
    out["A"] = edge(img)

    # B: the first wave in flight (scene 4, 75%: three jets on the way to Bir Gifgafa): jets out low over the sea towards Egypt's airfields; words on
    # the left panel over the Nile delta
    f = frame_at(beat_time(story, 3, FRAC["B"]), "B")
    img = grade(crop(f, CROP["B"]))
    img = panel(img, "left", 420)
    d = ImageDraw.Draw(img)
    words(d, 44, 110, "ALL BUT", 110, CREAM, max_w=470)
    words(d, 44, 250, "12", 230, RED, max_w=470)
    words(d, 44, 500, "JETS", 120, CREAM, max_w=470)
    out["B"] = edge(img)

    # C: 11 June (scene 27, settled): Sinai, Gaza, the West Bank and the Golan outlined; words over Egypt
    f = frame_at(beat_time(story, 26, FRAC["C"]), "C")
    img = grade(crop(f, CROP["C"]))
    img = panel(img, "left", 430)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 210, 100), fill=SLATE)                  # the film's clock card sits under this corner
    words(d, 44, 190, "70,000", 170, RED, max_w=480)
    words(d, 44, 390, "KM²", 170, CREAM, max_w=480)
    out["C"] = edge(img)

    for k, img in out.items():
        p = os.path.join(PROJ, f"thumb_{k}.png")
        img.save(p)
        print(f"[Thumbnails] {p}")


# Moments (fraction of the beat) and crops (1920x1080 film pixels, 16:9, clear of the clock card, minimap and
# bottom card), measured on frames of the finished film
FRAC = {"A": 0.92, "B": 0.75, "C": 0.92}
CROP = {"A": (560, 228, 1810, 931), "B": (330, 200, 1550, 886), "C": (230, 80, 1556, 826)}


if __name__ == "__main__":
    main()
