#!/usr/bin/env python3
"""
YouTube Test & Compare thumbnails (1280x720) for Era Overlay, cut from the finished film.

Both use one close-up of the film's key moment (story "thumbnails": frame_sec, focus, zoom): the frame is
cropped tight around the action and enlarged so soldier figures and arrows read at phone size, then given
extra contrast and a dark edge so the text pops.
  - thumb_A.png : stakes   (big "3 DAYS" + red banner "46,000 CASUALTIES")
  - thumb_B.png : the clock (a large clock card "3 JULY 1863 · 3:15 P.M." + red banner "PICKETT'S CHARGE")
Text sits on the left; the action on the right; the bottom-right corner stays clear (YouTube puts the
video length there).
"""
import argparse
import json
import os
import subprocess

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1280, 720
FONT_DIR = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
CREAM = (250, 244, 226)
INK = (24, 20, 16)
RED = (200, 62, 59)


def _font(names, size):
    for n in names:
        p = os.path.join(FONT_DIR, n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


HEAVY = lambda s: _font(["BOOKOSB.TTF", "georgiab.ttf", "GARABD.TTF"], s)
SERIF = lambda s: _font(["GARABD.TTF", "BOOKOSB.TTF"], s)


def _source_frame(proj_dir, t):
    video = os.path.join(proj_dir, "output_master.mp4")
    out = os.path.join(proj_dir, "previews", "_thumb_source.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(video):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1", out], check=True)
        return Image.open(out).convert("RGB")
    previews = sorted(p for p in os.listdir(os.path.dirname(out)) if p.startswith("preview_beat"))
    return Image.open(os.path.join(os.path.dirname(out), previews[-1])).convert("RGB")


def _background(frame, focus, zoom, side="left"):
    """Tight crop around `focus` (pixels in the 1920x1080 frame), enlarged to 1280x720, punchier and vignetted."""
    fw, fh = frame.size
    cw, ch = 1920 / zoom, 1080 / zoom
    x0 = min(max(0, focus[0] - cw / 2), fw - cw)
    y0 = min(max(0, focus[1] - ch / 2), fh - ch)
    img = frame.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
    img = ImageEnhance.Color(img).enhance(1.35)
    img = ImageEnhance.Contrast(img).enhance(1.18)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))
    # Dark edge, strongest on the left where the text goes
    mask = Image.new("L", (W, H))
    def shade(x, y):
        side = 1.0 if x < 430 else max(0.0, 1.0 - (x - 430) / 330.0) ** 1.6   # a dark panel behind the text
        return int(min(255, 228 * side + 70 * (abs(y - H / 2) / (H / 2)) ** 2.5))
    mask.putdata([shade(x, y) for y in range(H) for x in range(W)])
    if side == "right":
        mask = mask.transpose(Image.FLIP_LEFT_RIGHT)
    dark = Image.new("RGB", (W, H), (14, 11, 8))
    return Image.composite(dark, img, mask)


def _outlined(d, xy, text, font, fill, stroke=6, anchor="la"):
    d.text((xy[0] + 4, xy[1] + 6), text, font=font, fill=(0, 0, 0), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))
    d.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=INK)


def _banner(d, x, y, text, size):
    f = HEAVY(size)
    tw = d.textlength(text, font=f)
    pad = 22
    d.rectangle((x + 6, y + 8, x + tw + 2 * pad + 6, y + size + 30 + 8), fill=(0, 0, 0))
    d.rectangle((x, y, x + tw + 2 * pad, y + size + 30), fill=RED)
    d.text((x + pad, y + 15 + size / 2), text, font=f, fill=CREAM, anchor="lm")


def build_thumbnails(project_slug):
    proj_dir = os.path.join("projects", project_slug)
    with open(os.path.join(proj_dir, "story.json"), "r", encoding="utf-8") as f:
        story = json.load(f)
    tm = story.get("thumbnails", {})
    frame = _source_frame(proj_dir, tm.get("frame_sec", 30))
    side = tm.get("text_side", "left")      # "right" when the action sits on the left of the frame
    bg = _background(frame, tm.get("focus", (960, 540)), tm.get("zoom", 2.2), side)

    def finish(base, overlay):
        # Text is laid out on the left; for "right" the whole block moves to the right margin
        if side == "right" and overlay.getbbox():
            shifted = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            shifted.alpha_composite(overlay, (W - 56 - overlay.getbbox()[2] + 0, 0))
            overlay = shifted
        out = base.convert("RGBA")
        out.alpha_composite(overlay)
        return out.convert("RGB")

    # A: the stakes
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    big = tm.get("a_big", "3 DAYS")
    size = 178
    while size > 90 and d.textlength(big, font=HEAVY(size)) > 600:   # keep the big words on the dark panel
        size -= 4
    _outlined(d, (56, 150 + (178 - size) * 0.6), big, HEAVY(size), CREAM, stroke=7)
    _banner(d, 62, 368, tm.get("a_banner", ""), 58)
    if tm.get("a_small"):
        _outlined(d, (64, 500), tm["a_small"], SERIF(46), CREAM, stroke=4)
    out_a = os.path.join(proj_dir, "thumb_A.png")
    finish(bg, ov).save(out_a)

    # B: the clock card, as in the film but huge
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x0, y0, y1 = 52, 96, 372
    x1 = max(500, int(max(d.textlength(tm.get("b_time", ""), font=HEAVY(120)) + 64,
                          d.textlength(tm.get("b_date", ""), font=SERIF(58)) + 68)) + x0)   # card fits its text
    d.rectangle((x0 + 8, y0 + 10, x1 + 8, y1 + 10), fill=(0, 0, 0))
    d.rectangle((x0, y0, x1, y1), fill=(247, 241, 223), outline=INK, width=4)
    d.text((x0 + 34, y0 + 30), tm.get("b_date", ""), font=SERIF(58), fill=INK, anchor="la")
    d.line((x0 + 34, y0 + 116, x1 - 34, y0 + 116), fill=(150, 140, 120), width=3)
    d.text((x0 + 30, y0 + 128), tm.get("b_time", ""), font=HEAVY(120), fill=INK, anchor="la")
    _banner(d, 52, 420, tm.get("b_banner", ""), 58)
    out_b = os.path.join(proj_dir, "thumb_B.png")
    finish(bg, ov).save(out_b)
    print(f"[Thumbnails] Updated {out_a} and {out_b}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    args = parser.parse_args()
    build_thumbnails(args.project)
