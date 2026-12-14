"""Thumbnail options for "Siege of Tyre: How an Island Became Mainland" around the owner's words "SEA TO SAND"
(owner: "SEA TO SAND, 332 BC against today"). Every picture is the film's own map, drawn by
research/thumbnail_frames.py (the 332 BC chart, today's Copernicus Sentinel-2 photo, the old strait filled with the
same polygon as segment 1); no AI images, no stock.

  A  "Panels"   332 BC | TODAY side by side under the words
  B  "Strait"   today's photo with the strip of sea of 332 BC in blue; the words on a slate panel on the left
  C  "Wipe"     one view, cut on a diagonal through the strait: 332 BC above, today below

Rules (CLAUDE.md section 4): the owner's words exactly, heavy block type with a black stroke at 15-25% of the
height; one focal colour; mid-tone slate, never near-black, with a hairline light edge; bottom-right 15% empty.
Run: python projects/siege_of_tyre_332bc/research/thumbnail_design.py
Writes thumb_A.png, thumb_B.png, thumb_C.png (1280x720) in the project and previews/thumbs_168.png.
"""
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
W, H = 1280, 720
WORDS = "SEA TO SAND"
SLATE = (58, 70, 84)
EDGE = (226, 222, 210)
GOLD = (232, 185, 74)
BLUE = (77, 141, 255)


def font(size, kind="black"):
    paths = {"black": ["/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", "C:/Windows/Fonts/ariblk.ttf",
                       "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
             "bold": ["/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", "C:/Windows/Fonts/seguisb.ttf",
                      "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]}[kind]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def frame(name, box):
    """A film frame (1920x1080), cropped to box (x0, y0, x1, y1), shadows lifted so the sea reads mid-tone."""
    im = Image.open(os.path.join(PROJ, "previews", f"thumb_{name}.png")).convert("RGB").crop(box)
    im = Image.eval(im, lambda v: int(255 * (v / 255) ** 0.78))          # lift the near-black sea
    return ImageEnhance.Contrast(im).enhance(1.08)


def words(d, xy, size, anchor="mm", text=WORDS, fill=(255, 255, 255)):
    d.text(xy, text, font=font(size), fill=fill, anchor=anchor, stroke_width=max(4, size // 14),
           stroke_fill=(0, 0, 0))


def chip(d, xy, text, bg, fg=(255, 255, 255), size=34):
    f = font(size, "bold")
    x, y = xy
    l, t, r, b = d.textbbox((x, y), text, font=f)
    d.rounded_rectangle((l - 14, t - 9, r + 14, b + 9), 8, fill=bg)
    d.text((x, y), text, font=f, fill=fg)


def finish(im, name):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=EDGE, width=2)            # hairline edge for YouTube dark mode
    out = os.path.join(PROJ, f"thumb_{name}.png")
    im.save(out)
    return out


def option_a():
    im = Image.new("RGB", (W, H), SLATE)
    d = ImageDraw.Draw(im)
    words(d, (W // 2, 98), 128)
    pw, ph = 600, 400
    box = (560, 220, 1700, 980)                                          # 3:2 round the island and the strait
    for k, (name, label, bg) in enumerate((("then", "332 BC", (200, 62, 59)), ("now", "TODAY", (20, 24, 30)))):
        x0 = 28 + k * (pw + 24)
        im.paste(frame(name, box).resize((pw, ph), Image.LANCZOS), (x0, 186))
        d.rectangle((x0, 186, x0 + pw - 1, 186 + ph - 1), outline=EDGE, width=2)
        chip(d, (x0 + 20, 206), label, bg)
    return finish(im, "A")


def option_b():
    im = Image.new("RGB", (W, H), SLATE)
    pic = frame("overlay", (560, 120, 1840, 840)).resize((W - 380, H), Image.LANCZOS)
    im.paste(pic, (380, 0))
    shade = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shade).rectangle((0, 0, 420, H), fill=255)
    im = Image.composite(Image.new("RGB", (W, H), SLATE), im, shade.filter(ImageFilter.GaussianBlur(24)))
    d = ImageDraw.Draw(im)
    for k, w in enumerate(WORDS.split()):
        words(d, (196, 180 + k * 160), 124, text=w, fill=BLUE if w == "SEA" else (255, 255, 255) if w == "TO" else GOLD)
    chip(d, (786, 330), "332 BC: SEA", (40, 92, 190))
    chip(d, (1010, 120), "TODAY", (20, 24, 30))
    return finish(im, "B")


def option_c():
    box = (330, 120, 1890, 997)                                          # 16:9 round the island and the strait
    then = frame("then", box).resize((W, H), Image.LANCZOS)
    now = frame("now", box).resize((W, H), Image.LANCZOS)
    a, b = (1250, 0), (330, H)                                           # the cut runs through the strait
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon([(0, 0), a, b, (0, H)], fill=255)
    im = Image.composite(then, now, mask.filter(ImageFilter.GaussianBlur(1.5)))
    d = ImageDraw.Draw(im)
    d.line([a, b], fill=GOLD, width=6)
    words(d, (36, 40), 112, anchor="la")
    chip(d, (44, 600), "332 BC", (200, 62, 59))
    chip(d, (1100, 186), "TODAY", (20, 24, 30))
    return finish(im, "C")


def strip(paths):
    small = [Image.open(p).convert("RGB").resize((168, 94), Image.LANCZOS) for p in paths]
    big = [Image.open(p).convert("RGB").resize((640, 360), Image.LANCZOS) for p in paths]
    out = Image.new("RGB", (3 * 660, 360 + 20 + 94), (24, 26, 30))
    for k, (s, b) in enumerate(zip(small, big)):
        out.paste(b, (k * 660, 0))
        out.paste(s, (k * 660, 380))
    path = os.path.join(PROJ, "previews", "thumbs_168.png")
    out.save(path)
    return path


if __name__ == "__main__":
    print(strip([option_a(), option_b(), option_c()]))
