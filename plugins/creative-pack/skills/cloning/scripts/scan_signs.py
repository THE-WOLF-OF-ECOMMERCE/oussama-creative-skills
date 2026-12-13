"""Sign and logo scan for part A: every piece of text Vision can read (clinic and shop signs, logos with letters,
channel names, burned-in captions, competitor names), so none reaches the ad by accident.

    python3 scan_signs.py creatives/c1/remix.json           # BEFORE the render: text in the kept pieces of the source
    python3 scan_signs.py creatives/c1/remix.json --final   # AFTER the render: text still readable in part A of the ad

Before: lists each text with its source time and box, says whether the config already hides it, and suggests a
"frost" box (text that stays put) or a "track" entry (text that moves with the camera) for the ones it doesn't.
After: reads the creator's part A as the render left it (work/partA.mp4: every frost, blur, track, delogo and cover
applied, before our pills go on) every 0.1 s, skips what an a_shots cutaway fully hides in the ad, and lists any text
still readable, in source time.
Exit code 1 if anything is left: hide it and render again.

It can't see a logo without letters, a product pack, or a uniform: check those on the contact sheet.
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "shared", "edit-kit"))
P = lambda p: os.path.expanduser(p)


def scantext(video, a, b, every):
    bin_dir = subprocess.check_output(["bash", os.path.join(KIT, "build.sh")]).decode().strip().splitlines()[-1]
    out = subprocess.check_output([os.path.join(bin_dir, "scantext"), video, f"{a:.3f}", f"{b:.3f}", str(every)])
    return json.loads(out)


def letters(s):
    s = re.sub(r"[ً-ْـ]", "", s).translate(str.maketrans("أإآةى", "اااهي"))
    return re.sub(r"[^\w]", "", s.lower())


def covered(span, cfg):
    """Which config entry already hides this text, if any (a static box must hold most of it for the whole span)."""
    x, y, w, h = span["box"]
    for kind in ("frost", "blur", "delogo"):
        for bx in cfg.get(kind, []):
            bxx, byy, bww, bhh = bx[:4]
            ta, tb = (bx[4], bx[5]) if len(bx) > 5 else (0, 1e9)
            ix = max(0, min(x + w, bxx + bww) - max(x, bxx)) * max(0, min(y + h, byy + bhh) - max(y, byy))
            if ix >= 0.6 * w * h and ta <= span["from"] + 0.05 and tb >= span["to"] - 0.05:
                return kind
    # tracks whose windows together cover the span's time (a track can be split, e.g. for keep_person); only the
    # --final scan proves the card really sits on the text
    t, wins = span["from"] - 0.05, sorted((tb["from"], tb["to"]) for tb in cfg.get("track", []))
    for a, b in wins:
        if a <= t + 0.05 and b > t:
            t = b
    if wins and t >= span["to"] - 0.05:
        return "track (confirm with --final)"
    return None


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cfg = json.load(open(sys.argv[1]))
    keep = cfg.get("keep") or [[0, float(cfg["cut"])]]
    starts, t = [], 0.0
    for a, b in keep:
        starts.append(t)
        t += b - a
    len_a = t

    if "--final" in sys.argv:
        part_a = os.path.join(P(cfg["voice_dir"]), "work", "partA.mp4")
        if not os.path.isfile(part_a):
            sys.exit(f"{part_a} not found: render first (remix.py), then run this with --final.")
        covers = [(c[0], c[1]) for c in cfg.get("cover", [])]
        cut_f = os.path.join(P(cfg["voice_dir"]), "work", "a_cutaways.json")
        cutaways = json.load(open(cut_f)) if os.path.isfile(cut_f) else []  # written by remix.py
        spans = scantext(part_a, 0, len_a, 0.1)
        left = []
        print(f"The creator's part A as rendered ({part_a}), read every 0.1 s:")
        for s in spans:
            if len(letters(s["text"])) < 2:
                continue
            k = max(i for i, st in enumerate(starts) if st <= s["from"] + 1e-6)
            src_t = keep[k][0] + s["from"] - starts[k]
            if any(ca <= src_t <= cb for ca, cb in covers):
                continue  # inside one of our own cover clips
            if any(ca <= s["from"] and s["to"] <= cb for ca, cb in cutaways):
                continue  # under one of our a_shots cutaways in the ad
            left.append(s)
            print(f"  STILL READABLE  source {src_t:6.2f} s (part A {s['from']:5.2f}-{s['to']:5.2f} s)  box {[int(v) for v in s['box']]}  «{s['text']}»")
        print("  nothing readable: every sign, logo and caption is hidden" if not left else
              f"  {len(left)} text(s) still readable. Hide them (frost / track / delogo) or move the cut, then render again.")
        sys.exit(1 if left else 0)

    print(f"Text in the kept pieces of {cfg['src']} (source seconds, source pixels):")
    n_open = 0
    for a, b in keep:
        for s in scantext(P(cfg["src"]), a, b, 0.25):
            if len(letters(s["text"])) < 2:
                continue
            cx = [bx[1] + bx[3] / 2 for bx in s["boxes"]]
            cy = [bx[2] + bx[4] / 2 for bx in s["boxes"]]
            moves = (max(cx) - min(cx)) > 20 or (max(cy) - min(cy)) > 20
            how = covered(s, cfg)
            line = f"  {s['from']:6.2f}-{s['to']:6.2f}  box {[int(v) for v in s['box']]}  «{s['text']}»"
            if how:
                print(line + f"   hidden by {how}")
                continue
            n_open += 1
            mid = s["boxes"][len(s["boxes"]) // 2]
            if moves:
                sug = {"box": [max(0, int(mid[1])), max(0, int(mid[2])), int(mid[3]), int(mid[4])], "at": mid[0],
                       "from": round(max(a, s["from"] - 0.5), 2), "to": round(min(b, s["to"] + 0.5), 2)}
                print(line + f"   NOT HIDDEN, moves -> \"track\": {json.dumps(sug, ensure_ascii=False)}")
            else:
                x, y, w, h = s["box"]
                sug = [max(0, int(x) - 8), max(0, int(y) - 8), int(w) + 16, int(h) + 16, round(s["from"] - 0.3, 2), round(s["to"] + 0.3, 2)]
                print(line + f"   NOT HIDDEN, still -> \"frost\": {sug}")
    print(f"\n{n_open} text(s) not hidden yet. Hide the sign, logo, brand or clinic ones (frost, track, delogo), put an "
          "a_shots cutaway over them, or move the cut. A tiny passing bit (a far-away car plate) can stay only if it is "
          "unreadable at phone size. After the render, --final checks what is really left." if n_open else
          "\nEvery text found is already hidden. After the render, run this again with --final.")


if __name__ == "__main__":
    main()
