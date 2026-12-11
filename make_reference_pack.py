"""Builds EraOverlay_reference_pack.zip: the engine, build tools, workflow, instructions and every film's research
and story files, without large media (videos, audio, map imagery, photos). Owner rule, 11 Dec 2026: whenever the
workflow, the engine or the instructions change, run this and send the owner the new zip.

    python make_reference_pack.py [output.zip]

On the PC: .venv\\Scripts\\python.exe make_reference_pack.py
"""
import datetime
import os
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
MEDIA = (".png", ".jpg", ".jpeg", ".mp4", ".wav", ".mp3", ".npz", ".npy", ".tif", ".tiff", ".geojson", ".gz")


def tracked_files():
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    for path in out.splitlines():
        top = path.split("/", 1)[0]
        if "__pycache__" in path:
            continue
        if top in ("projects", "data") and path.lower().endswith(MEDIA):
            continue                      # large media; every film can be rebuilt from its scripts
        yield path


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "EraOverlay_reference_pack.zip")
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                            text=True).stdout.strip()
    files = sorted(tracked_files())
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path in files:
            z.write(os.path.join(ROOT, path), path)
        z.writestr("PACK_INFO.txt",
                   f"Era Overlay reference pack\nMade: {datetime.datetime.now():%Y-%m-%d %H:%M}\n"
                   f"Project version: {commit}\nFiles: {len(files)}\n\n"
                   "Start with brand/WORKFLOW_SIMPLE.md (the steps in simple words), then\n"
                   "brand/PRODUCTION_WORKFLOW.md (full workflow) and brand/DIRECTIONS.md (every owner direction).\n"
                   "Videos, audio, map imagery and photos are not included.\n")
    print(f"[Pack] {out}: {len(files)} files, {os.path.getsize(out) / 1e6:.1f} MB (version {commit})")


if __name__ == "__main__":
    main()
