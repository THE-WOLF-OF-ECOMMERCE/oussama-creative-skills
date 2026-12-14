#!/usr/bin/env python3
"""The overlay gallery: every overlay style the three skills draw, with their real colours, in Arabic.

  python3 tests/render_test.py --out DIR                  render the gallery with render.py (Chrome) into DIR/chrome
  python3 tests/render_test.py --out DIR --swift BIN      also with the Swift tools in BIN (Mac), into DIR/swift
  python3 tests/render_test.py --out DIR --refs tests/refs/plex
                                                          compare DIR/chrome with reference PNGs; exit 1 past the limits
  python3 tests/render_test.py --out DIR --make-refs tests/refs/plex
                                                          save DIR/chrome as the new references

CI renders it on Windows with IBM Plex Sans Arabic (CREATIVE_PACK_FONT) and compares it with references rendered the
same way on a Mac: that proves the layout is the same on both systems. Frames with emoji are drawn but not compared,
because each system has its own emoji font.
"""
import argparse
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(ROOT, "plugins", "creative-pack", "shared", "edit-kit")
sys.path.insert(0, KIT)
import kit  # noqa: E402
import render  # noqa: E402

kit.setup()
SP = dict(title="#D62839", title_text="#FFFFFF", tag="#000000A6", pill="#1E7A46", badge="#FFFFFF",
          badge_text="#14301D", source="#FFFFFF")                                   # short-podcast/assemble.py
AN = dict(tag="#000000A6", hook="#D62839", hook_text="#FFFFFF", pill="#1E7A46", sticker="#FFFFFF",
          sticker_outline="#111111", card_top="#22313F", card_bottom="#0E151C", cod="#1E7A46")   # animation/assemble.py
CL = dict(pill="#C9545B", button="#F4C77A", button_text="#4A1424")                 # cloning/remix.py
NOT_COMPARED = {"emoji.png"}   # each system draws emoji in its own font


def png(path, w, h, pixel):
    """A small RGBA PNG from pixel(x, y) -> (r, g, b, a), for test images that are the same on every system."""
    rows = b"".join(b"\x00" + bytes(c for x in range(w) for c in pixel(x, y)) for y in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def test_images(d):
    pack, icon = os.path.join(d, "test-pack.png"), os.path.join(d, "test-icon.png")
    def pack_px(x, y):   # a box standing upright: a cap, a body, a pale label band
        if 110 <= x < 190 and 0 <= y < 40:
            return (40, 40, 40, 255)
        if 30 <= x < 270 and 40 <= y < 450:
            if 180 <= y < 300:
                return (245, 236, 210, 255)
            return (214, 120 + y // 8, 40, 255)
        return (0, 0, 0, 0)
    def icon_px(x, y):
        r = ((x - 100) ** 2 + (y - 100) ** 2) ** 0.5
        return (30, 122, 70, 255) if r < 80 else (0, 0, 0, 0)
    png(pack, 300, 450, pack_px)
    png(icon, 200, 200, icon_px)
    return pack, icon


def gallery(out, pack, icon):
    """(layers spec, captions spec, cta args): one frame per skill, laid out like their real overlays."""
    T = lambda **k: dict(k="text", bold=True, align="center", **k)
    secs = [
        dict(out=os.path.join(out, "short-podcast.png"), W=1080, H=1920, bg="#00000000", els=[
            T(t="للي تخلص طاقتهم قبل العصر", x=140, y=200, w=800, size=34, color="#FFFFFF", box=SP["tag"], pad=16, radius=26),
            T(t="ليش تخلص طاقتك قبل العصر حتى لو نمت ثمان ساعات كاملة؟", x=70, y=285, w=940, size=60, color=SP["title_text"],
              box=SP["title"], pad=26, radius=22, shadow=True, lh=1.05),
            T(t="أكثر من 3,000 طلب بالسعودية · تقييم 4.7 من 5", x=150, y=860, w=780, size=40, color=SP["badge_text"],
              box=SP["badge"], pad=22, radius=30, shadow=True),
            T(t="المغنيسيوم ← صنع الطاقة", x=60, y=1010, w=960, size=46, color="#FFFFFF", box=SP["pill"], pad=26, radius=36,
              shadow=True),
            dict(k="text", t="المصدر: دراسة UKPDS", x=100, y=1300, w=880, size=28, color=SP["source"], align="center",
                 box="#00000080", pad=10, radius=12)]),
        dict(out=os.path.join(out, "animation.png"), W=1080, H=1920, bg="#00000000", els=[
            T(t="الساعة 2 وأنا خلصت", x=70, y=285, w=940, size=62, color=AN["hook_text"], box=AN["hook"], pad=26, radius=22,
              shadow=True, lh=1.05),
            T(t="ثلاث فناجيل… وما فاد", x=60, y=760, w=960, size=78, color=AN["sticker"], outline=AN["sticker_outline"], ow=14,
              shadow=True),
            T(t="فيتامين بي 12 ← أقل تعب", x=60, y=1010, w=960, size=48, color="#FFFFFF", box=AN["pill"], pad=26, radius=36,
              shadow=True)]),
        dict(out=os.path.join(out, "end-card.png"), W=1080, H=1920, bg=AN["card_bottom"], els=[
            dict(k="rect", x=0, y=0, w=1080, h=1920, color=AN["card_top"], grad=[AN["card_top"], AN["card_bottom"]]),
            dict(k="img", path=pack, x=240, y=330, w=600, h=620, mode="contain", shadow=True),
            T(t="زخم", x=90, y=990, w=900, size=84, color="#FFFFFF"),
            T(t="الدفع عند الاستلام", x=240, y=1120, w=600, size=44, color="#FFFFFF", box=AN["cod"], pad=20, radius=34),
            T(t="مغنيسيوم", x=190, y=1330, w=700, size=50, color="#FFFFFF", box=AN["pill"], pad=20, radius=34, shadow=True)]),
        dict(out=os.path.join(out, "cloning.png"), W=1080, H=1920, bg="#00000000", els=[
            T(t="الزنجبيل ← توازن الهرمونات", x=60, y=250, w=960, size=50, color="#FFFFFF", box=CL["pill"], pad=30, radius=40,
              shadow=True),
            dict(k="rect", x=150, y=330 + 300, w=780, h=150, color="#000000C8", radius=75),
            dict(k="img", path=pack, x=790, y=342 + 300, w=110, h=126, mode="contain"),
            dict(k="text", t="شاي الخصوبة", x=380, y=378 + 300, w=390, size=40, color="#FFFFFF", bold=True, align="right"),
            T(t="اطلبي الآن", x=180, y=376 + 300, w=190, size=36, color=CL["button_text"], box=CL["button"], pad=22, radius=34),
            T(t="أكثر من 3000 طلب هذا الشهر", x=150, y=500 + 450, w=780, size=40, color="#14301D", box="#FFFFFF", pad=22,
              radius=30, shadow=True),
            T(t="للي تبي تحمل", x=140, y=1150, w=800, size=34, color="#FFFFFF", box=CL["pill"], pad=16, radius=26, shadow=True),
            T(t="وابدَئي اليوم بخطوة", x=60, y=1530, w=960, size=60, color="#FFFFFF", outline="#000000", ow=10, shadow=True)]),
        dict(out=os.path.join(out, "icon.png"), W=200, H=200, bg="#00000000", els=[
            dict(k="icon", name="cart.fill", x=20, y=20, size=160, color=SP["pill"])]),
        dict(out=os.path.join(out, "emoji.png"), W=1080, H=1920, bg="#00000000", els=[
            T(t="الساعة 2 وأنا خلصت 😮‍💨", x=60, y=760, w=960, size=78, color=AN["sticker"], outline=AN["sticker_outline"],
              ow=14, shadow=True)]),
    ]
    words = ["لمرضى", "السكر", "وأهاليهم"]
    caps = dict(W=1080, H=1920, centerY=0.62, size=58, font="thmanyah sans",
                states=[dict(out=os.path.join(out, f"caption-{k}.png"), words=words, spoken=k) for k in (1, 2, 3)])
    cta = (out, icon, "زخم", "اطلب الآن", "تم الطلب ✓")
    return dict(sections=secs), caps, cta


def render_chrome(d, spec, caps, cta):
    render.layers(spec)
    render.captions(caps)
    render.cta(*cta)


def render_swift(binp, d, spec, caps, cta):
    for name, arg in (("lp2", spec), ("caption", caps)):
        p = os.path.join(d, name + ".json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(arg, f, ensure_ascii=False)
        subprocess.run([os.path.join(binp, name), p], check=True, capture_output=True)
    subprocess.run([os.path.join(binp, "cta"), *cta], check=True, capture_output=True)


def leftover_check(d):
    """Frames drawn right after a big stroked sticker must be empty: Chrome once kept a few of its edge pixels."""
    sticker = dict(k="text", t="ثلاث فناجيل… وما فاد", x=60, y=760, w=960, size=78, color="#FFFFFF", bold=True,
                   align="center", outline="#111111", ow=14, shadow=True)
    names = ["leftover-1.png", "leftover-2.png"]
    render.layers(dict(sections=[dict(out=os.path.join(d, n), W=1080, H=1920, bg="#00000000", els=els) for n, els in
                                 (("leftover-0.png", [sticker]), (names[0], []), (names[1], []))]))
    stats = compare(d, d, names)   # an image against itself: pngdiff.js says "empty" when nothing is drawn
    return all(s["line"].startswith("empty: true") for s in stats), [s["line"] for s in stats]


def compare(a_dir, b_dir, names):
    pairs = [[os.path.join(a_dir, n), os.path.join(b_dir, n)] for n in names]
    pw = render.find_playwright()
    fd, job = tempfile.mkstemp(suffix=".json", prefix="pngdiff-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(dict(playwright=pw, chrome=os.environ.get("CREATIVE_PACK_CHROME", ""), pairs=pairs), f)
    try:
        r = subprocess.run([kit.which("node"), os.path.join(ROOT, "tests", "pngdiff.js"), job], capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
    finally:
        os.remove(job)
    if r.returncode:
        raise SystemExit("pngdiff.js: " + r.stderr.strip()[-500:])
    return json.loads(r.stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--swift")
    ap.add_argument("--refs")
    ap.add_argument("--make-refs")
    ap.add_argument("--max-shift", type=float, default=2.0, help="px a box edge may move")
    # Windows against Mac references, both in Plex (2026-12-14): box edges 0-1 px apart, clear differences up to 4.3%
    # of the drawn pixels (mean 4 of 255). That is anti-aliasing (each system smooths glyph edges its own way); a
    # layout change moves box edges, which --max-shift catches.
    ap.add_argument("--max-diff", type=float, default=6.0, help="%% of a frame's drawn pixels that may differ clearly")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, "chrome"))
    pack, icon = test_images(out)
    spec, caps, cta = gallery(os.path.join(out, "chrome"), pack, icon)
    render_chrome(os.path.join(out, "chrome"), spec, caps, cta)
    names = sorted(n for n in os.listdir(os.path.join(out, "chrome")) if n.endswith(".png"))
    print(f"chrome: {len(names)} PNGs in {os.path.join(out, 'chrome')}  (font: {render.find_font()['family']})")
    os.makedirs(os.path.join(out, "leftover"))
    clean, lines = leftover_check(os.path.join(out, "leftover"))
    print(f"  {'PASS' if clean else 'FAIL'}  frames after a stroked sticker are empty  ({'; '.join(lines)})")
    if a.swift:
        os.makedirs(os.path.join(out, "swift"))
        spec, caps, cta = gallery(os.path.join(out, "swift"), pack, icon)
        render_swift(a.swift, os.path.join(out, "swift"), spec, caps, cta)
        for n, s in zip(names, compare(os.path.join(out, "swift"), os.path.join(out, "chrome"), names)):
            print(f"  swift vs chrome  {n:<18} {s['line']}")
    if a.make_refs:
        os.makedirs(a.make_refs, exist_ok=True)
        for n in names:
            if n not in NOT_COMPARED:
                shutil.copy(os.path.join(out, "chrome", n), os.path.join(a.make_refs, n))
        print(f"references saved in {a.make_refs}")
    if a.refs:
        ref_names = sorted(n for n in os.listdir(a.refs) if n.endswith(".png"))
        bad = []
        for n, s in zip(ref_names, compare(a.refs, os.path.join(out, "chrome"), ref_names)):
            ok = s["shift"] <= a.max_shift and s["diffPct"] <= a.max_diff
            print(f"  {'PASS' if ok else 'FAIL'}  ref vs here  {n:<18} {s['line']}")
            if not ok:
                bad.append(n)
        if not clean:
            bad.append("leftover")
        print(f"\n{len(bad)} of {len(ref_names)} frames past the limits (box edges ±{a.max_shift:g} px, "
              f"clear differences ≤ {a.max_diff:g}%)" if bad else f"\nall {len(ref_names)} frames match the references")
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
