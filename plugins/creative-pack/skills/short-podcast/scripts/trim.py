"""trim.py <pod.json> [--to 59.5] [--apply 4,6,9]: bring a podcast over 60 s under it with the clips you have.

The spoken proof and the CTA are never cut. trim.py shortens problem and solution lines instead: it ends a clip
earlier, at a silence between two words, so the line loses its last words («… تصحى تعبان، ويثقل راسك» →
«… تصحى تعبان»). No credits: the clip is only cut. Each cut is checked with whisper, because a silence can also be a
consonant inside a word (the «ق» of «الطاقة» looked like a gap and cut the word in two).

  python3 trim.py podcasts/p1/pod.json             lists the verified cuts and proposes a set that reaches --to
                                                   (default 0.3 s under the length limit)
  python3 trim.py podcasts/p1/pod.json --apply 4,9 applies the cut that keeps the most words in lines 4 and 9
                                                   ("4@4.40" picks a listed cut): "caps" in pod.json and the
                                                   shorter lines in script.txt (a .bak copy is kept), then run
                                                   assemble.py again

It reads the length of the last edit from work/timeline.json, so run assemble.py first.
"""
import argparse, array, difflib, json, math, os, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from podlib import KIT, P, clip_path, compare, load_pod, norm_words, read_script  # noqa: E402

sys.path.insert(0, KIT)
import vad  # noqa: E402
import words  # noqa: E402

QUIET_DB = -45.0          # a frame this quiet between two words is a gap you can cut in
KEEP_MIN = 3              # never keep fewer words than this
# A line never ends on a word that needs the next one
STOP = {"و", "في", "من", "على", "علي", "عن", "او", "أو", "عشان", "اذا", "إذا", "اللي", "مع", "الى", "إلى", "لين", "بس",
        "يعني", "هو", "هي", "يساعد", "يدخل", "كل", "مو", "ما", "لا"}
PREP = ("في", "من", "على", "عن", "مع", "لين", "عند", "الى", "إلى")


def safe_drop(line_words, k):
    """True when dropping the words after k leaves a whole sentence: a trailing phrase that starts with a preposition
    («بكل خلية», «بالخلية»), or a clause joined by «و» after a comma («تعبان، ويثقل راسك»)."""
    nxt = line_words[k + 1]
    if nxt in PREP or re.match(r"^(ب|بال|لل|ل)\w", nxt) and not nxt.startswith(("بس", "لين", "لا")):
        return True
    return line_words[k].endswith(("،", ",", "…")) and nxt.startswith("و")


def clean_cut(kept, heard):
    """The cut keeps exactly the kept words: none missing, nothing heard after them, the last word whole."""
    a, b = words.number_tokens(norm_words(kept)), words.number_tokens(norm_words(heard))
    if not a or not b:
        return False
    score, _ = compare(kept, heard)    # whisper's own spellings are fine: the words were checked in check_clips.py
    if score < 0.85:
        return False
    tail = [op for op in difflib.SequenceMatcher(None, a, b).get_opcodes() if op[0] != "equal"]
    if tail and tail[-1][0] in ("insert", "replace") and tail[-1][4] == len(b) and tail[-1][2] == len(a):
        if tail[-1][0] == "insert" or difflib.SequenceMatcher(None, a[-1], b[-1]).ratio() < 0.8:
            return False
    return True


def pcm(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    a = array.array("h")
    a.frombytes(raw)
    return a


def level(x, t, win=320):
    i = max(0, int(t * 16000))
    s = x[i:i + win]
    if not s:
        return -120.0
    return 10 * math.log10(sum(v * v for v in s) / len(s) / 32768 ** 2 + 1e-12)


def says(clip, t):
    tmp = tempfile.mkdtemp()
    piece = os.path.join(tmp, "p.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-t", f"{t:.3f}", "-ar", "16000", "-ac", "1", piece],
                   check=True)
    heard = " ".join(w for w, _, _ in words.whisper_words(piece))
    shutil.rmtree(tmp, ignore_errors=True)
    return heard


def candidates(clip, line):
    """Verified cuts for one clip: [(cut s, kept words, saving s, heard)]."""
    ws = words.align(clip, line)
    raw = [t for t in line.split() if re.search(r"\w", t)]     # the line's own words, punctuation and harakat kept
    if len(ws) <= KEEP_MIN or len(raw) != len(ws):
        return []
    wav = os.path.join(tempfile.mkdtemp(), "c.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-ar", "16000", "-ac", "1", wav], check=True)
    sp = vad.drop_quiet(wav, vad.spans(wav))
    end = sp[-1][1] if sp else ws[-1][2]
    x = pcm(clip)
    out = []
    for k in range(KEEP_MIN - 1, len(ws) - 1):
        last = ws[k][0].strip("…:؟?!,،.")
        if last in STOP or last.lstrip("و") in STOP:
            continue
        b = ws[k][2]
        frames = [(level(x, t / 100), t / 100) for t in range(int((b - 0.3) * 100), int((b + 0.3) * 100))]
        quiet = []                    # the quiet points of this gap, quietest first, at least 60 ms apart
        for db, t in sorted(frames):
            if db > QUIET_DB:
                break
            if t < b - 0.1:           # before the end of the kept word: a consonant inside it, not a gap. Whisper
                continue              # can't be trusted to notice: it completes a cut word from the rest of the line
            if all(abs(t - q) >= 0.06 for q in quiet):
                quiet.append(t)
            if len(quiet) == 3:
                break
        kept = " ".join(raw[:k + 1]).rstrip("…:،,") + "."
        for cut in [round(q + o, 2) for q in quiet for o in (0.01, 0.0)]:   # inside a quiet frame, before the next sound
            heard = says(clip, cut)
            if clean_cut(kept, heard):
                safe = safe_drop(raw, k) and (k + 1) * 2 >= len(ws)
                out.append((cut, kept, round(end - cut, 2), heard, safe))
                break
    return sorted(out, key=lambda c: c[2])   # the smallest cut first: it keeps the most words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pod")
    ap.add_argument("--to", type=float)
    ap.add_argument("--apply", help="line numbers, e.g. 4,6,9 (the cut keeping the most words), or 4@4.40")
    a = ap.parse_args()
    cfg = load_pod(a.pod)
    rows = read_script(P(cfg["script"]))
    work = P(cfg.get("work", os.path.join(cfg["_dir"], "work")))
    tl = os.path.join(work, "timeline.json")
    if not os.path.isfile(tl):
        raise SystemExit("run assemble.py first: trim.py reads the edit's length from work/timeline.json")
    total = json.load(open(tl, encoding="utf-8"))["total"]
    lo, hi = cfg.get("length", [40, 60])
    target = a.to or hi - 0.3
    need = total - target
    lines = [i for i, (b, _) in enumerate(rows, 1) if b in ("problem", "solution")]
    chosen = {}
    if a.apply:
        for item in a.apply.split(","):
            n, _, t = item.partition("@")
            chosen[int(n)] = float(t) if t else None
        lines = list(chosen)
        bad = [n for n in lines if rows[n - 1][0] not in ("problem", "solution")]
        if bad:
            raise SystemExit(f"line(s) {bad}: only problem and solution lines are cut; never the proof or the CTA")
    print(f" Edit: {total:.1f} s, target {target:.1f} s: " + (f"{need:.1f} s to cut" if need > 0 else "already under"))
    if need <= 0 and not a.apply:
        return 0
    caps = {int(k): float(v) for k, v in cfg.get("caps", {}).items()}
    found = {}
    for n in lines:
        clip = clip_path(cfg["clips"], n)
        c = [x for x in candidates(clip, rows[n - 1][1]) if x[0] < caps.get(n, 99)]
        found[n] = c
        for cut, kept, save, heard, safe in c:
            print(f"  line {n:<2} cut at {cut:.2f} s  saves ≈{save:.1f} s  «{kept}»  "
                  + ("" if safe else "(may change the meaning) ") + f"whisper: «{heard}»")
        if not c:
            print(f"  line {n:<2} no clean cut (no silence between words, or whisper heard a cut word)")
    if not a.apply:
        # the smallest cut of as few lines as needed; bigger cuts only when the small ones don't reach
        pick, got = {}, 0.0
        found = {n: [x for x in c if x[4]] for n, c in found.items()}   # only cuts that leave a whole sentence
        for save, n in sorted(((c[0][2], n) for n, c in found.items() if c), reverse=True):
            if got >= need:
                break
            pick[n] = found[n][0]
            got += save
        for n in list(pick):
            for c in found[n][1:]:
                if got >= need:
                    break
                got += c[2] - pick[n][2]
                pick[n] = c
        if got < need:
            print(f"\n Not enough safe cuts ({got:.1f} of {need:.1f} s). Pick from the cuts marked \"may change the "
                  "meaning\" only if the shorter line still says its point, or cut a whole problem or solution line "
                  "(delete its row and renumber the clips). Never the proof or the CTA.")
            return 1
        print(f"\n Proposal (≈{got:.1f} s):")
        for n in sorted(pick):
            print(f"   line {n}: «{pick[n][1]}»")
        print(" Check that each shorter line still says its point, then:\n   python3 trim.py " + a.pod + " --apply "
              + ",".join(f"{n}@{pick[n][0]:.2f}" for n in sorted(pick)))
        return 0
    # apply: the longest verified cut of each line
    script = P(cfg["script"])
    shutil.copyfile(script, script + ".bak")
    shutil.copyfile(a.pod, a.pod + ".bak")
    raw = open(script, encoding="utf-8").read().splitlines()
    rowpos = [i for i, l in enumerate(raw) if "|" in l and not l.lstrip().startswith("#")]
    pod = json.load(open(a.pod, encoding="utf-8"))
    pod.setdefault("caps", {})
    for n in lines:
        if not found.get(n):
            raise SystemExit(f"line {n} has no clean cut: nothing applied")
        want = chosen.get(n)
        c = next((x for x in found[n] if want is None or abs(x[0] - want) < 0.015), None)
        if c is None:
            raise SystemExit(f"line {n}: no listed cut at {want:.2f} s: nothing applied")
        cut, kept, save = c[:3]
        beat = rows[n - 1][0]
        raw[rowpos[n - 1]] = f"{beat} | {kept}"
        pod["caps"][str(n)] = cut
        print(f"  line {n}: «{kept}» (clip cut at {cut:.2f} s)")
    open(script, "w", encoding="utf-8").write("\n".join(raw) + "\n")
    json.dump(pod, open(a.pod, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f" Applied (copies kept: {os.path.basename(script)}.bak, {os.path.basename(a.pod)}.bak). Run assemble.py again.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
