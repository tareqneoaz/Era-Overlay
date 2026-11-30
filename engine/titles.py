"""
Cinematic opening and closing for Era Overlay films, drawn with PIL straight over real film frames.

Opening (story meta "opening"): black → the wide establishing map, darkened behind letterbox bars, with a
kicker line, the title and a subtitle. The text then clears, the bars slide away and the last frame is exactly
the film's first frame, so the cut into beat 1 is invisible.

Closing (story meta "closing"): the last map frame keeps drifting while it dims and the bars return; one summary
line, then the call to action on the left half (the right half stays clear for YouTube end-screen elements), then
a fade to black.
"""
import os
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
FONT_DIR = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
CREAM = (247, 241, 223)
MUTED = (222, 210, 182)
ACCENT = (200, 62, 59)          # the film's red (#C83E3B)
BAR = 118                        # letterbox bar height in px

INTRO_SEC = 7.0
OUTRO_SEC = 13.0
END_SCREEN_FROM = 4.5            # seconds into the closing when the screen is ready for YouTube end-screen elements


def _font(names, size):
    for n in names:
        p = os.path.join(FONT_DIR, n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


SERIF = lambda s: _font(["GARA.TTF", "pala.ttf"], s)
SERIF_BOLD = lambda s: _font(["GARABD.TTF", "palab.ttf"], s)
SERIF_ITALIC = lambda s: _font(["GARAIT.TTF", "palai.ttf"], s)


def _smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3.0 - 2.0 * x)


def _ramp(t, a, b):
    """0 before a, 1 after b, eased in between."""
    return _smooth((t - a) / max(1e-6, b - a))


def _spaced(draw, xy, text, font, fill, spacing, anchor="center"):
    """Letter-spaced line of capitals, centred (or left-aligned) on xy."""
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = xy[0] - total / 2 if anchor == "center" else xy[0]
    for ch, w in zip(text, widths):
        draw.text((x, xy[1]), ch, font=font, fill=fill, anchor="lm")
        x += w + spacing
    return total


def _layer(draw_fn):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(img))
    return img


def _layer2x(draw_fn):
    """A layer drawn at twice the size and scaled down, so shapes and icons get smooth (anti-aliased) edges."""
    big = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(big), 2)
    return big.resize((W, H), Image.LANCZOS)


def _fade(layer, a, dy=0.0):
    """The layer at opacity a, shifted dy px vertically."""
    if a <= 0.0:
        return None
    out = layer if a >= 1.0 else layer.copy()
    if a < 1.0:
        out.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    if dy:
        moved = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        moved.alpha_composite(out, (0, int(round(dy))))
        out = moved
    return out


def _zoom(img, z):
    if abs(z - 1.0) < 1e-4:
        return img
    cx, cy = W / 2.0, H / 2.0
    return img.transform((W, H), Image.AFFINE, (1 / z, 0, cx * (1 - 1 / z), 0, 1 / z, cy * (1 - 1 / z)),
                         resample=Image.BICUBIC)


def _shade(frame, darkness, bars):
    """Darkens the frame (0..1), adds a soft vignette-like edge darkening and letterbox bars of `bars` px."""
    if darkness > 0:
        frame = Image.blend(frame, Image.new("RGB", (W, H), (12, 10, 8)), darkness)
    if bars > 0.5:
        d = ImageDraw.Draw(frame)
        d.rectangle((0, 0, W, int(bars)), fill=(0, 0, 0))
        d.rectangle((0, H - int(bars), W, H), fill=(0, 0, 0))
    return frame


def _encoder(out_mp4, fps):
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "18",
                             "-pix_fmt", "yuv420p", "-an", out_mp4], stdin=subprocess.PIPE)


def grab_frame(clip, last=False):
    """First (or last) frame of an encoded clip as an RGB image."""
    tmp = clip + (".last.png" if last else ".first.png")
    args = ["ffmpeg", "-y", "-v", "error"] + (["-sseof", "-0.1"] if last else []) + ["-i", clip, "-frames:v", "1", tmp]
    subprocess.run(args, check=True)
    img = Image.open(tmp).convert("RGB")
    img.load()
    os.remove(tmp)
    return img


def render_opening(first_frame, opening, out_mp4, fps=60, dur=INTRO_SEC):
    kicker = opening.get("kicker", "")
    title = opening.get("title", "")
    subtitle = opening.get("subtitle", "")

    def k_layer(d):
        f = SERIF(34)
        w = _spaced(d, (W / 2, 392), kicker.upper(), f, MUTED, 7)
        for sx in (-1, 1):
            x0 = W / 2 + sx * (w / 2 + 28)
            d.line((x0, 392, x0 + sx * 90, 392), fill=ACCENT, width=2)

    def t_layer(d):
        _spaced(d, (W / 2 + 4, 516), title.upper(), SERIF_BOLD(150), CREAM, 18)

    def s_layer(d):
        d.text((W / 2, 640), subtitle, font=SERIF_ITALIC(44), fill=MUTED, anchor="mm")

    layers = [_layer(k_layer), _layer(t_layer), _layer(s_layer)]
    soft = first_frame.filter(ImageFilter.GaussianBlur(7))      # depth of field behind the title
    enc = _encoder(out_mp4, fps)
    n = int(round(dur * fps))
    for k in range(n):
        t = k / float(fps)
        u = k / float(max(1, n - 1))
        z = 1.0 + 0.07 * (1.0 - _smooth(u))                       # slow pull-back, ending exactly at the film's first frame
        focus = _ramp(t, dur - 2.6, dur - 0.4)                    # the map comes into focus as the title leaves
        frame = _zoom(first_frame, z) if focus >= 1.0 else Image.blend(_zoom(soft, z), _zoom(first_frame, z), focus)
        darkness = 1.0 - 0.45 * _ramp(t, 0.0, 1.6)                 # out of black to a dimmed map
        darkness *= 1.0 - _ramp(t, dur - 2.3, dur - 0.2)           # then fully clear
        bars = BAR * (1.0 - _ramp(t, dur - 2.2, dur - 0.3))
        frame = _shade(frame, darkness, bars).convert("RGBA")
        out_a = 1.0 - _ramp(t, dur - 2.6, dur - 1.6)
        for layer, (a0, a1), lift in zip(layers, [(0.7, 1.7), (1.1, 2.3), (2.0, 3.0)], [0, 14, 8]):
            a = _ramp(t, a0, a1) * out_a
            lay = _fade(layer, a, dy=lift * (1.0 - _ramp(t, a0, a1)))
            if lay is not None:
                frame.alpha_composite(lay)
        enc.stdin.write(frame.convert("RGB").tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        raise RuntimeError("FFmpeg failed while encoding the opening")


def _wrap(d, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=font) <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def render_closing(last_frame, closing, out_mp4, fps=60, dur=OUTRO_SEC):
    stat, stat_detail = closing.get("stat", ""), closing.get("stat_detail", "")
    question, prompt, cta = closing.get("question", ""), closing.get("prompt", ""), closing.get("cta", "")

    def stat_layer(d):
        d.text((W / 2, 470), stat, font=SERIF_BOLD(96), fill=CREAM, anchor="mm")
        d.line((W / 2 - 60, 545, W / 2 + 60, 545), fill=ACCENT, width=2)
        d.text((W / 2, 600), stat_detail, font=SERIF_ITALIC(46), fill=MUTED, anchor="mm")

    tagline = closing.get("tagline", "")
    X0 = 150                                         # left column; the right half is the "Up next" frame

    def head_layer(d, S):
        y = 300 * S
        w = _spaced(d, (X0 * S, y), "YOUR TURN", SERIF_BOLD(28 * S), ACCENT, 6 * S, anchor="left")
        d.line(((X0 + 14) * S + w, y, (X0 + 74) * S + w, y), fill=ACCENT, width=2 * S)
        y += 78 * S
        for line in _wrap(d, question, SERIF_BOLD(74 * S), 760 * S):
            d.text((X0 * S, y), line, font=SERIF_BOLD(74 * S), fill=CREAM, anchor="lm")
            y += 88 * S

    n_q = 2

    def comment_layer(d, S):
        y = (378 + 88 * n_q + 40) * S
        # Speech bubble icon with three dots
        bx, by, bw, bh = X0 * S, y - 26 * S, 64 * S, 46 * S
        d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=12 * S, outline=CREAM, width=4 * S)
        d.polygon([(bx + 14 * S, by + bh - 2 * S), (bx + 30 * S, by + bh - 2 * S), (bx + 12 * S, by + bh + 16 * S)], fill=CREAM)
        for k in range(3):
            cx = bx + (18 + 14 * k) * S
            d.ellipse((cx - 4 * S, by + 19 * S, cx + 4 * S, by + 27 * S), fill=CREAM)
        d.text((bx + bw + 26 * S, y), prompt, font=SERIF_ITALIC(46 * S), fill=MUTED, anchor="lm")

    def button_layer(d, S):
        y = (378 + 88 * n_q + 150) * S
        f = SERIF_BOLD(34 * S)
        label_w = sum(d.textlength(ch, font=f) for ch in "SUBSCRIBE") + 5 * S * 8
        bw, bh = int(label_w + 128 * S), 82 * S
        x0, y0 = X0 * S, y - bh // 2
        d.rounded_rectangle((x0 + 4 * S, y0 + 6 * S, x0 + bw + 4 * S, y0 + bh + 6 * S), radius=bh // 2, fill=(0, 0, 0, 110))
        d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=bh // 2, fill=ACCENT)
        # Bell icon
        cx, cy = x0 + 52 * S, y
        d.pieslice((cx - 15 * S, cy - 20 * S, cx + 15 * S, cy + 10 * S), 180, 360, fill=CREAM)
        d.polygon([(cx - 15 * S, cy - 5 * S), (cx + 15 * S, cy - 5 * S), (cx + 20 * S, cy + 11 * S), (cx - 20 * S, cy + 11 * S)], fill=CREAM)
        d.rounded_rectangle((cx - 22 * S, cy + 9 * S, cx + 22 * S, cy + 15 * S), radius=3 * S, fill=CREAM)
        d.ellipse((cx - 5 * S, cy + 15 * S, cx + 5 * S, cy + 23 * S), fill=CREAM)
        d.ellipse((cx - 3 * S, cy - 25 * S, cx + 3 * S, cy - 19 * S), fill=CREAM)
        _spaced(d, (x0 + 92 * S, y), "SUBSCRIBE", f, CREAM, 5 * S, anchor="left")
        d.text((X0 * S, y + bh // 2 + 40 * S), cta, font=SERIF(36 * S), fill=MUTED, anchor="lm")

    def frame_layer(d, S):
        # 16:9 "Up next" frame where the YouTube end-screen video element goes, with corner brackets
        fx0, fy0, fw = 1060, 346, 700
        fh = int(fw * 9 / 16)
        fx1, fy1 = fx0 + fw, fy0 + fh
        d.rectangle((fx0 * S, fy0 * S, fx1 * S, fy1 * S), fill=(10, 8, 6, 120), outline=(247, 241, 223, 110), width=2 * S)
        L = 46
        for (x, y, sx, sy) in [(fx0, fy0, 1, 1), (fx1, fy0, -1, 1), (fx0, fy1, 1, -1), (fx1, fy1, -1, -1)]:
            x, y = (x - 10 * sx) * S, (y - 10 * sy) * S
            d.line((x, y, x + L * sx * S, y), fill=CREAM, width=4 * S)
            d.line((x, y, x, y + L * sy * S), fill=CREAM, width=4 * S)
        w = _spaced(d, (fx0 * S, (fy0 - 46) * S), "UP NEXT", SERIF_BOLD(28 * S), CREAM, 6 * S, anchor="left")
        d.line(((fx0 + 14) * S + w, (fy0 - 46) * S, (fx0 + 74) * S + w, (fy0 - 46) * S), fill=ACCENT, width=2 * S)
        if tagline:
            d.text(((fx0 + fx1) / 2 * S, (fy1 + 62) * S), tagline, font=SERIF_ITALIC(34 * S), fill=MUTED, anchor="mm")

    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    n_q = len(_wrap(probe, question, SERIF_BOLD(74), 760))
    stat_l = _layer(stat_layer)
    head_l, com_l, btn_l, frm_l = (_layer2x(f) for f in (head_layer, comment_layer, button_layer, frame_layer))
    # The end state: softened, partly desaturated map; the left half a little darker under the question
    soft = Image.blend(last_frame, last_frame.convert("L").convert("RGB"), 0.45).filter(ImageFilter.GaussianBlur(6))
    shade = Image.new("L", (W, H))
    shade.putdata([int(150 * max(0.0, 1.0 - x / 1150.0)) for y in range(H) for x in range(W)])
    left = Image.new("RGBA", (W, H), (8, 6, 4, 0))
    left.putalpha(shade)
    enc = _encoder(out_mp4, fps)
    n = int(round(dur * fps))
    for k in range(n):
        t = k / float(fps)
        u = k / float(max(1, n - 1))
        z = 1.0 + 0.05 * _smooth(u)                               # the map keeps drifting gently
        frame = Image.blend(_zoom(last_frame, z), _zoom(soft, z), _ramp(t, 0.0, 2.5))
        darkness = 0.58 * _ramp(t, 0.0, 2.2) + 0.42 * _ramp(t, dur - 0.9, dur)   # dim, then fade to black
        frame = _shade(frame, darkness, BAR * _ramp(t, 0.2, 1.8)).convert("RGBA")
        frame.alpha_composite(_fade(left, _ramp(t, 3.8, 5.0) * (1.0 - _ramp(t, dur - 0.9, dur))) or Image.new("RGBA", (W, H)))
        for layer, (a0, a1, b0, b1), lift in [(stat_l, (1.6, 2.6, 4.0, 4.8), 10), (head_l, (4.5, 5.4, 99, 99), 14),
                                              (frm_l, (4.9, 5.9, 99, 99), 0), (com_l, (5.4, 6.3, 99, 99), 10),
                                              (btn_l, (6.0, 6.9, 99, 99), 12)]:
            a = _ramp(t, a0, a1) * (1.0 - _ramp(t, b0, b1)) * (1.0 - _ramp(t, dur - 0.9, dur))
            lay = _fade(layer, a, dy=lift * (1.0 - _ramp(t, a0, a1)))
            if lay is not None:
                frame.alpha_composite(lay)
        enc.stdin.write(frame.convert("RGB").tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        raise RuntimeError("FFmpeg failed while encoding the closing")


# ------------------------------------------------------------------ cold-open hook
HOOK_COUNT_FROM = 1.0     # the counter starts rolling this many seconds in
HOOK_TAIL = 2.6           # seconds after the counter stops: the closing line holds, then a cut to black


def hook_length(vo_seconds):
    """Cold-open length: the narrator's line plus room for the counter to land and the final line to hold."""
    return max(7.5, 0.6 + vo_seconds + 1.6)


def render_hook(first_frame, hook, out_mp4, fps=60, dur=8.0):
    """Cold open before the title: the battlefield from above, dark and slightly soft, pushing in; a kicker line;
    a big counter rolling up to the day's toll; the toll's label; one closing line in red; a hard cut to black.
    hook = {kicker, count_to, count_label, line}."""
    kicker, label, line = hook.get("kicker", ""), hook.get("count_label", ""), hook.get("line", "")
    target = int(hook.get("count_to", 0))
    c0, c1 = HOOK_COUNT_FROM, dur - HOOK_TAIL

    def k_layer(d):
        f = SERIF(34)
        w = _spaced(d, (W / 2, 330), kicker.upper(), f, MUTED, 7)
        for sx in (-1, 1):
            x0 = W / 2 + sx * (w / 2 + 28)
            d.line((x0, 330, x0 + sx * 90, 330), fill=ACCENT, width=2)

    def label_layer(d):
        d.text((W / 2, 672), label, font=SERIF_ITALIC(48), fill=MUTED, anchor="mm")

    def line_layer(d):
        d.text((W / 2, 790), line, font=SERIF_BOLD(66), fill=(232, 92, 84), anchor="mm")

    layers = {"k": _layer(k_layer), "label": _layer(label_layer), "line": _layer(line_layer)}
    base = ImageEnhanceDim(first_frame)
    big = SERIF_BOLD(210)
    enc = _encoder(out_mp4, fps)
    n = int(round(dur * fps))
    for k in range(n):
        t = k / float(fps)
        z = 1.0 + 0.10 * _smooth(k / float(max(1, n - 1)))         # steady push-in
        frame = _zoom(base, z)
        darkness = 1.0 - 0.45 * _ramp(t, 0.0, 0.8)                  # out of black, staying dark
        darkness = max(darkness, _ramp(t, dur - 0.35, dur))         # hard cut to black at the end
        frame = _shade(frame, darkness, BAR).convert("RGBA")
        for key, (a0, a1) in (("k", (0.3, 1.0)), ("label", (c0 + 0.2, c0 + 0.9)), ("line", (c1 + 0.2, c1 + 0.9))):
            lay = _fade(layers[key], _ramp(t, a0, a1) * (1 - _ramp(t, dur - 0.35, dur)))
            if lay is not None:
                frame.alpha_composite(lay)
        # The counter: fast at first, settling on the exact toll
        u = _ramp(t, c0, c1)
        shown = int(round(target * (1 - (1 - min(1.0, (t - c0) / max(0.1, c1 - c0))) ** 3))) if t >= c0 else 0
        shown = target if t >= c1 else shown
        a = _ramp(t, c0 - 0.2, c0 + 0.3) * (1 - _ramp(t, dur - 0.35, dur))
        if a > 0:
            txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(txt)
            d.text((W / 2, 520), f"{shown:,}", font=big, fill=CREAM if u < 1 else (247, 241, 223), anchor="mm")
            if t >= c1:                                            # a red rule appears when the count lands
                wl = 160 * _ramp(t, c1, c1 + 0.4)
                d.line((W / 2 - wl, 626, W / 2 + wl, 626), fill=ACCENT, width=4)
            frame.alpha_composite(_fade(txt, a))
        enc.stdin.write(frame.convert("RGB").tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        raise RuntimeError("FFmpeg failed while encoding the cold open")


def ImageEnhanceDim(img):
    """The cold open's backdrop: the opening map, softened and cooled so the white numbers carry the frame."""
    soft = img.filter(ImageFilter.GaussianBlur(7))
    grey = soft.convert("L").convert("RGB")
    return Image.blend(soft, grey, 0.35)
