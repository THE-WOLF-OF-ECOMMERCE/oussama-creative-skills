#!/usr/bin/env python3
"""lift.py <photo> <out.png> [--plain]: the product cut out of its background, as a transparent PNG cropped to it.

In this order:
- A photo that is already a cutout (a PNG or WebP with a real transparent background, from any tool): checked and
  cropped.
- A photo on a plain background (white, near-white or one solid colour, as most supplier and AliExpress photos are):
  the background colour is keyed out, the same on a Mac and on Windows. Only the background that touches the photo's
  edge is removed, so a white label inside the product stays. The edges are softened and cleaned of the background's
  colour, and specks are dropped.
- On a Mac, when the background isn't plain (or that cutout fails the check): Apple Vision cuts it out (lift.swift,
  built by build.sh), then the same check. --plain skips Vision.
- Anything else: stops, says why, and lists the other ways to make the cutout (Paint on Windows 11, Adobe's free
  remover, Canva). Exit 2.

A photo counts as a cutout when at least 1% of it is really transparent (a grey-and-white checkerboard drawn into the
picture isn't). The check after any cutout: the product is there, and at least 64 px on its short side.
The plain-background cutout refuses a photo whose edge isn't mostly one colour, whose background has a shadow or a
fade that reaches the edge, or whose product is so close to the background's colour that its edges would be
see-through (white on white). It needs no model and no download: Python and ffmpeg only.
Exit 0: out.png written. Exit 1: the cutout fails the check (the reason is printed). Exit 2: no cutout made.
Needs ffmpeg and ffprobe.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402

CLEAR = 10        # alpha at or below this is background
SOLID = 128       # alpha at or above this is product
PAD = 2           # px kept round the product when cropping

# The plain-background cutout (tuned on real supplier photos, Dec 2026; review/windows-sheets/4-cutout)
MAX_SIDE = 1400   # px: larger photos are cut out at this size, plenty for a product in a 1080x1920 ad
EDGE = 0.01       # the photo's edge: this share of the short side, at least 2 px
EDGE_TOL = 16     # a pixel within this of the background colour (largest channel difference) is background-coloured
PLAIN = 0.90      # this share of the edge must be background-coloured
FADE = 96         # a shadow, reflection or fade this far from the background colour is removed too ...
STEP = 4          # ... when it changes this little from one pixel to the next (an outline changes faster)
HOLE = 0.005      # holes inside the product smaller than this share of it are filled back
BASE = 0.15       # the product's bottom rows (this share of its height), where a floor can stick out
SPECK = 0.02      # parts smaller than this share of the biggest part are dropped

HOW = ("Make the cutout once for this product and give that file instead (lift.py then checks and crops it):\n"
       "  1. Paint (Windows 11, free): open the photo, Image > Remove background, then File > Save as > PNG.\n"
       "     Windows 10's Paint doesn't have Remove background: use one of the others.\n"
       "  2. Adobe's free background remover in the browser, https://www.adobe.com/express/feature/image/remove-background\n"
       "     (a free Adobe account; free uses every day, Adobe doesn't say how many; photos up to 50 MB):\n"
       "     upload the photo, then download the PNG.\n"
       "  3. Canva, on a paid plan or its free trial (the remover and the transparent download aren't on the free\n"
       "     plan): select the photo, Edit > BG Remover, then Share > Download > PNG with Transparent background on.\n"
       "  4. Another tool you already use: whatever saves a PNG whose background is really transparent.\n"
       "Or use another photo of the product on a plain white or one-colour background (ask the supplier): lift.py\n"
       "removes that background by itself.")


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
    """Apple Vision on a Mac, through lift.swift. None when it worked, else the reason."""
    built = subprocess.run(["bash", os.path.join(HERE, "build.sh")], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
    if built.returncode:
        return "build.sh failed: " + built.stderr.strip()[-300:]
    tool = os.path.join(built.stdout.strip().splitlines()[-1], "lift")
    r = subprocess.run([tool, photo, out], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not os.path.isfile(out):
        return "Apple Vision found no subject to cut out"
    return None


# --- the plain-background cutout ---------------------------------------------------------------------------------------
def rgb(path):
    """The photo's pixels as RGB bytes, at most MAX_SIDE on its long side: (bytes, width, height)."""
    w, h, _ = probe(path)
    k = min(1.0, MAX_SIDE / max(w, h))
    W, H = max(1, round(w * k)), max(1, round(h * k))
    vf = ["-vf", f"scale={W}:{H}:flags=area"] if k < 1 else []
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-frames:v", "1", *vf, "-f", "rawvideo", "-pix_fmt",
                        "rgb24", "-"], capture_output=True)
    if r.returncode or len(r.stdout) != W * H * 3:
        raise SystemExit(f"lift.py: ffmpeg couldn't decode {path}")
    return r.stdout, W, H


def neighbours(i, W, n):
    x = i % W
    if x:
        yield i - 1
    if x < W - 1:
        yield i + 1
    if i >= W:
        yield i - W
    if i + W < n:
        yield i + W


def plain(photo, out):
    """Keys out a plain background. Writes out (RGBA, the photo's size or MAX_SIDE) and returns None, or the reason
    the background isn't plain enough."""
    px, W, H = rgb(photo)
    n = W * H
    R, G, B = px[0::3], px[1::3], px[2::3]
    e = max(2, round(min(W, H) * EDGE))
    edge = [y * W + x for y in range(H) for x in (*range(e), *range(W - e, W))]
    edge += [y * W + x for y in (*range(e), *range(H - e, H)) for x in range(e, W - e)]

    # The background colour: the most common colour on the edge (so a product touching the edge doesn't shift it)
    bins = {}
    for i in edge:
        k = (R[i] >> 4, G[i] >> 4, B[i] >> 4)
        bins[k] = bins.get(k, 0) + 1
    top = max(bins, key=bins.get)
    near = [i for i in edge if abs((R[i] >> 4) - top[0]) <= 1 and abs((G[i] >> 4) - top[1]) <= 1
            and abs((B[i] >> 4) - top[2]) <= 1]
    bg = tuple(sorted(c[i] for i in near)[len(near) // 2] for c in (R, G, B))
    lut = [[abs(v - c) for v in range(256)] for c in bg]
    lr, lg, lb = lut
    d = bytes(max(lr[r], lg[g], lb[b]) for r, g, b in zip(R, G, B))   # distance from the background colour

    ed = sorted(d[i] for i in edge)
    share = sum(1 for v in ed if v <= EDGE_TOL) / len(ed)
    colour = "#%02X%02X%02X" % bg
    if share < PLAIN:
        return (f"its background isn't plain: only {share:.0%} of the photo's edge is one colour ({colour}), and "
                f"the automatic cutout needs {PLAIN:.0%}")
    quiet = [v for v in ed if v <= EDGE_TOL]
    t_hi = quiet[int(len(quiet) * 0.9)] + 12   # at or under this: background (JPEG noise included). Low on purpose,
                                                 # so a product's white parts don't leak away

    # The background: everything of its colour that the photo's edge reaches. A white label inside the product stays.
    bgm = bytearray(n)              # 0 product, 1 background, 2 shadow or reflection, 3 speck
    q = deque(i for i in edge if d[i] <= t_hi)
    for i in q:
        bgm[i] = 1
    while q:
        i = q.popleft()
        for j in neighbours(i, W, n):
            if not bgm[j] and d[j] <= t_hi:
                bgm[j] = 1
                q.append(j)

    # A shadow or a reflection that reaches the photo's edge: followed in from the edge while it changes gently
    # and gets darker toward the product (an outline changes faster), and removed too
    q = deque(i for i in edge if t_hi < d[i] <= FADE)
    for i in q:
        bgm[i] = 2
    while q:
        i = q.popleft()
        ri, gi, bi, di = R[i], G[i], B[i], d[i]
        for j in neighbours(i, W, n):
            dj = d[j]
            if (not bgm[j] and t_hi < dj <= FADE and dj >= di - 1
                    and max(abs(R[j] - ri), abs(G[j] - gi), abs(B[j] - bi)) <= STEP):
                bgm[j] = 2
                q.append(j)

    # Specks (dust, JPEG blocks, a stray mark): parts smaller than SPECK of the biggest go with the background
    def parts():
        seen = bytearray(n)
        found = []
        for s0 in range(n):
            if not bgm[s0] and not seen[s0]:
                seen[s0] = 1
                part, q = [s0], deque([s0])
                while q:
                    for j in neighbours(q.popleft(), W, n):
                        if not bgm[j] and not seen[j]:
                            seen[j] = 1
                            q.append(j)
                            part.append(j)
                found.append(part)
        return found
    found = parts()
    if not found:
        return f"nothing is left once the background ({colour}) is removed: is the product the same colour?"
    big = max(len(p) for p in found)
    for part in found:
        if len(part) < big * SPECK:
            for i in part:
                bgm[i] = 3

    # A shadow lies under or beside the product, never above a part of it: anything taken for a shadow that has
    # product under it in the same column was the product's own light side (white on white). Put it back.
    bottom = [-1] * W
    for i in range(n):
        if not bgm[i]:
            bottom[i % W] = i // W
    for i in range(n):
        if bgm[i] == 2 and i // W < bottom[i % W]:
            bgm[i] = 0

    # Small holes inside the product (a few light pixels the key took) are product again
    seen = bytearray(n)
    for s0 in range(n):
        if bgm[s0] and not seen[s0]:
            seen[s0] = 1
            hole, q, inside = [s0], deque([s0]), True
            while q:
                i = q.popleft()
                x, y = i % W, i // W
                if x < e or y < e or x >= W - e or y >= H - e:
                    inside = False
                for j in neighbours(i, W, n):
                    if bgm[j] and not seen[j]:
                        seen[j] = 1
                        q.append(j)
                        hole.append(j)
            if inside and len(hole) < big * HOLE:
                for i in hole:
                    bgm[i] = 0

    # The rest of a floor or a shadow: light pixels in the product's bottom rows that stick out past the product's
    # own width higher up. A product doesn't widen into background-like colours at its base; a floor does.
    ys = [i // W for i in range(n) if not bgm[i]]
    top, bot = min(ys), max(ys)
    base = bot - round((bot - top) * BASE)
    xs = [i % W for i in range(base * W) if not bgm[i]]
    if xs:
        lo, hi = min(xs) - e, max(xs) + e
        for i in range(base * W, n):
            if not bgm[i] and d[i] <= FADE and not lo <= i % W <= hi:
                bgm[i] = 2
    if os.environ.get("LIFT_DEBUG"):
        print(f"lift.py debug: bg {colour}, t_hi {t_hi}, shadow or floor px removed {sum(1 for v in bgm if v == 2)}")

    # The outline: a pixel next to the background is part background. Its share of the product's colour is its
    # distance from the background over the distance of the product just inside it.
    a = bytearray(0 if bgm[i] else 255 for i in range(n))
    for i in range(n):
        if bgm[i] or not any(bgm[j] for j in neighbours(i, W, n)):
            continue
        ref = max((d[k] for j in neighbours(i, W, n) if not bgm[j] for k in (j, *neighbours(j, W, n))
                   if not bgm[k]), default=d[i])
        a[i] = 255 if ref <= 0 else min(255, round(255 * d[i] / ref))

    # The edge pixels' own colour: take the background's colour out of them
    o = bytearray(n * 4)
    br, bgg, bb = bg
    for i in range(n):
        al = a[i]
        r, g, b = R[i], G[i], B[i]
        if 0 < al < 255:
            f = al / 255
            r = min(255, max(0, round((r - (1 - f) * br) / f)))
            g = min(255, max(0, round((g - (1 - f) * bgg) / f)))
            b = min(255, max(0, round((b - (1 - f) * bb) / f)))
        o[4 * i:4 * i + 4] = (r, g, b, al)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-i", "-",
                    "-frames:v", "1", out], input=bytes(o), check=True)
    return None


def lift(photo, out, allow_vision=True):
    """Returns 0, 1 or 2 like the command (see the top of this file) and prints what it did."""
    if not os.path.isfile(photo):
        raise SystemExit(f"lift.py: {photo} not found")
    w, h, fmt = probe(photo)
    src, tmp, how = photo, None, "the cutout you gave, checked and cropped"
    try:
        a = alpha(photo, w, h) if has_alpha(fmt) else None
        already = a is not None and measure(a, w, h)[0] >= 0.01
        if already:
            why, box = verdict(w, h, a)
            if why:
                print(f"lift.py: {photo}: {why}.")
                return 1
            cw, ch = crop(src, box, w, h, out)
            print(f"lift.py: {kit.rel(out)}: {cw}x{ch} px, the product cut out ({how})")
            return 0
        tmp = tempfile.mkdtemp(prefix="lift-")
        ways = [("plain background removed", plain)]
        if kit.MAC and allow_vision:   # Vision only when the plain-background cutout can't do it
            ways.append(("Apple Vision", vision))
        made, refused = None, []
        for k, (how, cut) in enumerate(ways):
            src = os.path.join(tmp, f"cut-{k}.png")
            why = cut(photo, src)
            if not why:
                pw, ph, _ = probe(src)
                ca = alpha(src, pw, ph)
                why, box = verdict(pw, ph, ca)
                if not why:
                    cw, ch = crop(src, box, pw, ph, out)
                    print(f"lift.py: {kit.rel(out)}: {cw}x{ch} px, the product cut out ({how})")
                    return 0
                made = f"{how}: {why}"
            refused.append(f"{how}: {why}")
            if k + 1 < len(ways):
                print(f"lift.py: {why}; trying {ways[k + 1][0]}")
        if made:
            print(f"lift.py: {photo}: {'; '.join(refused)}.")
            return 1
        print(f"lift.py: {photo}: {'; '.join(r.split(': ', 1)[1] for r in refused)}. (A grey-and-white checkerboard in "
              "the picture is drawn into it: it isn't transparent.)\n" + HOW)
        return 2
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


def main(argv):
    kit.setup()
    args = [x for x in argv if not x.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        return 2
    return lift(args[0], args[1], allow_vision=not ({"--plain", "--no-vision"} & set(argv)))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
