#!/usr/bin/env python3
"""lift.py's check, on the cutouts a student may bring (CI runs it on Windows and on a Mac; needs ffmpeg).

Runs lift.py with --no-vision, which is what Windows does: a real cutout is checked and cropped; anything else is
refused with the reason or the how-to. Apple Vision itself (the Mac's own cutout) is checked by hand on a Mac.

  python3 tests/lift_test.py      exit 0 when every case gives the expected result
"""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(ROOT, "plugins", "creative-pack", "shared", "edit-kit")
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.path.insert(0, KIT)
import kit  # noqa: E402
from render_test import png  # noqa: E402

kit.setup()


def pack(x, y, ox=300, oy=200):
    """A box standing upright, 240x410, at (ox, oy)."""
    x, y = x - ox, y - oy
    if 0 <= x < 240 and 0 <= y < 410:
        return (214, 120 + y // 8, 40, 255) if not 140 <= y < 260 else (245, 236, 210, 255)
    return None


def main():
    d = tempfile.mkdtemp(prefix="lift-test-")
    cases = []   # (name, file, expected exit, expected output size or None, text the output must contain)
    W, H = 840, 810
    png(os.path.join(d, "paint.png"), W, H, lambda x, y: pack(x, y) or (255, 255, 255, 0))
    cases.append(("a Paint-style cutout, full size", "paint.png", 0, (244, 414), "checked and cropped"))
    png(os.path.join(d, "photo.png"), W, H, lambda x, y: pack(x, y) or (200, 205, 210, 255))
    cases.append(("a photo with its background (PNG, opaque)", "photo.png", 2, None, "Paint"))
    png(os.path.join(d, "empty.png"), W, H, lambda x, y: (0, 0, 0, 0))
    cases.append(("an empty cutout", "empty.png", 1, None, "empty"))
    png(os.path.join(d, "tiny.png"), W, H, lambda x, y: (10, 10, 10, 255) if 400 <= x < 430 and 400 <= y < 440 else (0, 0, 0, 0))
    cases.append(("a tiny product", "tiny.png", 1, None, "bigger photo"))
    check = lambda x, y: pack(x, y) or ((204, 204, 204, 255) if (x // 16 + y // 16) % 2 else (255, 255, 255, 255))
    png(os.path.join(d, "checker.png"), W, H, check)
    cases.append(("a checkerboard drawn into the picture", "checker.png", 2, None, "checkerboard"))
    encoders = subprocess.run(["ffmpeg", "-v", "error", "-encoders"], capture_output=True, text=True,
                              encoding="utf-8", errors="replace").stdout
    if " libwebp " in encoders:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(d, "paint.png"), "-c:v", "libwebp",
                        "-lossless", "1", os.path.join(d, "paint.webp")], check=True)
        cases.append(("the same cutout as WebP", "paint.webp", 0, (244, 414), "checked and cropped"))
    else:
        print("SKIP  the WebP case: this ffmpeg can't write WebP (it still reads it)")
    failed = 0
    try:
        for name, f, code, size, text in cases:
            out = os.path.join(d, "out-" + os.path.splitext(f)[0] + ".png")
            r = subprocess.run([sys.executable, os.path.join(KIT, "lift.py"), os.path.join(d, f), out, "--no-vision"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            got = None
            if code == 0 and os.path.isfile(out):
                p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0",
                                    out], capture_output=True, text=True, encoding="utf-8")
                got = tuple(int(v) for v in p.stdout.strip().split(","))
            ok = r.returncode == code and (size is None or got == size) and text in r.stdout
            failed += not ok
            print(f"{'PASS' if ok else 'FAIL'}  {name}: exit {r.returncode}" + (f", {got[0]}x{got[1]}" if got else "")
                  + ("" if ok else f"  (wanted exit {code}{f', {size}' if size else ''}, «{text}»)\n{r.stdout}{r.stderr}"))
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print(f"\n{failed} failed" if failed else "\nall passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
