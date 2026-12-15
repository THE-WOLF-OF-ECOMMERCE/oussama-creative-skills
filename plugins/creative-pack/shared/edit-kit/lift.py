#!/usr/bin/env python3
"""lift.py <photo> <out.png>: the product cut out of its background, as a transparent PNG cropped to the product.

- A photo that is already a cutout (a PNG or WebP with a real transparent background, from any tool): checked and
  cropped. This is how it works on Windows: the student makes the cutout once per product (Paint's "Remove
  background" on Windows 11, Canva's paid BG Remover, or another tool; the skills explain it) and gives that file.
- Any other photo on a Mac: Apple Vision cuts it out (lift.swift, built by build.sh), then the same check.
- Any other photo on Windows: stops and says how to make the cutout. Exit 2.

A photo counts as a cutout when at least 1% of it is really transparent (a grey-and-white checkerboard drawn into the
picture isn't). The check after that: the product is there, and at least 64 px on its short side.
Exit 0: out.png written. Exit 1: the cutout fails the check (the reason is printed). Exit 2: no cutout on Windows.
Needs ffmpeg and ffprobe.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402

CLEAR = 10        # alpha at or below this is background
SOLID = 128       # alpha at or above this is product
PAD = 2           # px kept round the product when cropping

HOW = ("{photo} has no transparent background, and on Windows the pack can't remove it for you. (If the picture "
       "shows a grey-and-white checkerboard, that pattern is drawn into it: it isn't transparent.) Make the cutout once "
       "for this product and give that file instead:\n"
       "  1. Paint (Windows 11, free): open the photo, Image > Remove background, then File > Save as > PNG.\n"
       "     Windows 10's Paint doesn't have Remove background: use one of the others.\n"
       "  2. Canva, on a paid plan or its free trial (the remover and the transparent download aren't on the free\n"
       "     plan): select the photo, Edit > BG Remover, then Share > Download > PNG with Transparent background on.\n"
       "  3. Another tool you already use: whatever saves a PNG whose background is really transparent.\n"
       "Then run lift.py again on the PNG.")


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,pix_fmt", "-of", "json", path], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode:
        raise SystemExit(f"lift.py: can't read {path} as an image: {r.stderr.strip()[-200:]}")
    s = json.loads(r.stdout)["streams"][0]
    return s["width"], s["height"], s.get("pix_fmt", "")


def alpha(path, w, h):
    """The alpha channel, one byte a pixel, row by row."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
                       capture_output=True)
    if r.returncode or len(r.stdout) != w * h * 4:
        raise SystemExit(f"lift.py: ffmpeg couldn't decode {path}")
    return r.stdout[3::4]


def measure(a, w, h):
    """Shares of background and product, and the product's box [x0, y0, x1, y1] (inclusive)."""
    n = w * h
    clear = a.translate(bytes(1 if v <= CLEAR else 0 for v in range(256))).count(1) / n
    solid = a.translate(bytes(1 if v >= SOLID else 0 for v in range(256))).count(1) / n
    m = a.translate(bytes(1 if v > CLEAR else 0 for v in range(256)))
    rows = [y for y in range(h) if 1 in m[y * w:(y + 1) * w]]
    if not rows:
        return clear, solid, None
    cols = [x for x in range(w) if 1 in m[x::w]]
    return clear, solid, [cols[0], rows[0], cols[-1], rows[-1]]


def verdict(w, h, a):
    """(None, box) when the cutout is good, else (the reason, box)."""
    _, solid, box = measure(a, w, h)
    if box is None or solid * w * h < 100:
        return "the cutout is empty: almost every pixel is transparent", box
    bw, bh = box[2] - box[0] + 1, box[3] - box[1] + 1
    if min(bw, bh) < 64:
        return f"the product is only {bw}x{bh} px: use a bigger photo", box
    return None, box


def crop(src, box, w, h, out):
    x0, y0 = max(0, box[0] - PAD), max(0, box[1] - PAD)
    x1, y1 = min(w - 1, box[2] + PAD), min(h - 1, box[3] + PAD)
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-frames:v", "1", "-vf",
                    f"crop={x1 - x0 + 1}:{y1 - y0 + 1}:{x0}:{y0}", "-pix_fmt", "rgba", out], check=True)
    return x1 - x0 + 1, y1 - y0 + 1


def has_alpha(pix_fmt):
    return any(k in pix_fmt for k in ("rgba", "bgra", "argb", "abgr", "yuva", "ya8", "ya16", "gbrap", "pal8"))


def vision(photo, out):
    """Apple Vision on a Mac, through lift.swift."""
    built = subprocess.run(["bash", os.path.join(HERE, "build.sh")], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
    if built.returncode:
        raise SystemExit("lift.py: build.sh failed: " + built.stderr.strip()[-300:])
    tool = os.path.join(built.stdout.strip().splitlines()[-1], "lift")
    r = subprocess.run([tool, photo, out], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not os.path.isfile(out):
        raise SystemExit("lift.py: Apple Vision found no subject to cut out of " + photo)


def lift(photo, out, allow_vision=True):
    """Returns 0, 1 or 2 like the command (see the top of this file) and prints one line."""
    if not os.path.isfile(photo):
        raise SystemExit(f"lift.py: {photo} not found")
    w, h, fmt = probe(photo)
    src, tmp = photo, None
    try:
        a = alpha(photo, w, h) if has_alpha(fmt) else None
        already = a is not None and measure(a, w, h)[0] >= 0.01
        if not already:
            if not (kit.MAC and allow_vision):
                print(HOW.format(photo=photo))
                return 2
            tmp = tempfile.mkdtemp(prefix="lift-")
            src = os.path.join(tmp, "vision.png")
            vision(photo, src)
            w, h, fmt = probe(src)
            a = alpha(src, w, h)
        why, box = verdict(w, h, a)
        if why:
            print(f"lift.py: {photo}: {why}.")
            return 1
        cw, ch = crop(src, box, w, h, out)
        print(f"lift.py: {kit.rel(out)}: {cw}x{ch} px, the product cut out "
              f"({'Apple Vision' if tmp else 'the cutout you gave, checked and cropped'})")
        return 0
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


def main(argv):
    kit.setup()
    args = [x for x in argv if not x.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        return 2
    return lift(args[0], args[1], allow_vision="--no-vision" not in argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
