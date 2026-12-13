"""Single test frames of the film at full size (Lock 3 before a segment render), plus a phone-size sheet.

    python projects/siege_of_tyre_332bc/research/test_frames.py 4:3.0,4:12.5,...   (scene:seconds into the scene)
Frames go to previews/test_scene{k}_{sec}.png and previews/test_phone.png (each at 640x360).
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import build_full_video as B                                      # noqa: E402

SLUG = "siege_of_tyre_332bc"


def main(spec, fps=30):
    out = []
    for item in spec.split(","):
        bi, sec = item.split(":")
        i, k = int(bi) - 1, int(round(float(sec) * fps))
        p = B.beat_plan(SLUG, i, fps)
        B.render_frames_chunk((SLUG, i, fps, k, k + 1))
        src = os.path.join(p["frames_dir"], f"f_{k:04d}.png")
        dst = os.path.join("projects", SLUG, "previews", f"test_scene{i + 1}_{float(sec):04.1f}s.png")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        os.replace(src, dst)
        out.append(dst)
    from PIL import Image
    cols = 3
    rows = (len(out) + cols - 1) // cols
    sheet = Image.new("RGB", (640 * cols, 360 * rows))
    for n, f in enumerate(out):
        sheet.paste(Image.open(f).convert("RGB").resize((640, 360), Image.LANCZOS), ((n % cols) * 640, (n // cols) * 360))
    sheet.save(os.path.join("projects", SLUG, "previews", "test_phone.png"))
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
