"""Build a cloned-voice ad from a JSON config: part A = the creator's strongest pieces (their own voice and picture),
then part B = the solution in the creator's cloned voice (sol-1..N.mp3) over product-only shots, keyword pills on top,
the order pill at the end. Loudness of both parts is matched, final -14 LUFS, 1080x1920.

Usage (from the product folder): python3 remix.py <config.json>
Paths in the config are relative to the product folder (where you run it), or absolute.
{
  "src": "creatives/src/c1.mp4", "cut": 21.0,         # keep the original from 0 to cut (s)
  "keep": [[48.2, 51.9], [3.1, 12.4], [20.5, 27.0]],  # or: keep these pieces, joined in THIS order (put the hook first)
                                                      # (cut out a line, a product shot, a result claim); joined hard
  "delogo": [[10, 80, 145, 55]],                      # optional: blank out a competitor logo in part A, source pixels x,y,w,h
  "cover": [[36.75, 40.35, "broll/x/scene-01.mp4", 0.0]],  # optional: their product shot (source s) under our clip, voice kept
  "voice_dir": "creatives/c1",                        # sol-1..N.mp3 + solution.txt (one line per row)
  "out": "out/c1-myproduct-v1.mp4",
  "shots": [["broll/x/scene-01.mp4", 0.2, "L1"], ["broll/x/scene-02.mp4", 0.0, "L1:word"], ...],
            # [clip, seconds into the clip, start anchor]; each shot ends where the next starts, the last at the end.
            # Anchors: "L3" = start of line 3; "L3:والزنجبيل" = that word in line 3 (first match; "L3:word#2" = 2nd).
  "pills": [["الزنجبيل ← توازن الهرمونات", "L3:والزنجبيل", "L3:والتمر"], ...],   # [text, from, to]
  "cta": {"from": "L5", "title": "<product name>", "button": "اطلبي الآن", "pack": "pack-cutout.png"},
  "colors": {"pill": "#C9545B", "button": "#F4C77A", "button_text": "#4A1424"},
  "badges": [["متوفر فقط في الإمارات", "L1", "END", 500]],  # optional: fixed text badge [text, from, to, y]
  "blur": [[96, 690, 400, 110], [136, 480, 304, 136, 0, 3.2]],  # optional: blur the original's captions (source px, [from,to] s)
  "frost": [[36, 136, 504, 72, 0, 4.85]],             # optional: same boxes, a neutral frosted card (for text that doesn't move)
  "track": [{"box": [425, 600, 130, 120], "at": 47.0, "from": 42.55, "to": 52.25}],
            # optional: a sign or logo that MOVES with the camera. "box" = where it is at time "at" (source px/s);
            # Vision follows it forwards to "to" and backwards to "from", and a frosted card follows it.
            # Extra keys: "look": "frost" (default) or "blur"; "pad": margin around the box (default 0.2 = 20 %);
            # "keep_person": the speaker stays in front of the card (default true; Vision person masks)
  "captions": true,                                   # optional: word captions (default false: no word subtitles)
  "audience_tag": "للي يعانون من القولون",             # optional, off by default: one audience tag over the WHOLE video
                                                      # (part A and B, same style); or {"text": "...", "y": 500}
  "caption_y": 1530, "gap": 0.12
}
"""
import json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "shared", "edit-kit"))  # the plugin's shared edit kit
sys.path.insert(0, KIT)
import words  # noqa: E402

SFX = os.path.normpath(os.path.join(HERE, "..", "assets", "sfx"))
LP2 = None  # set by ensure_lp2(): the compiled renderer from the shared kit
TRACK = None  # set by ensure_lp2(): the Vision object tracker from the shared kit
SEG = None  # set by ensure_lp2(): Vision person masks, so a tracked card passes behind the speaker
FPS = 30
P = lambda p: os.path.expanduser(p)


def run(cmd):
    subprocess.run(cmd, check=True)


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())


def lufs(p, ss=None, t=None):
    """Integrated loudness (LUFS) of a file, or of the stretch [ss, ss+t]."""
    cmd = ["ffmpeg", "-nostats", "-hide_banner"] + (["-ss", f"{ss:.3f}"] if ss else []) + (["-t", f"{t:.3f}"] if t else [])
    err = subprocess.run(cmd + ["-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])


def ensure_lp2():
    """Compile the shared Swift renderers if needed (build.sh skips what is up to date) and return lp2's path."""
    global LP2, TRACK, SEG
    bin_dir = subprocess.check_output(["bash", os.path.join(KIT, "build.sh")]).decode().strip().splitlines()[-1]
    LP2 = os.path.join(bin_dir, "lp2")
    TRACK = os.path.join(bin_dir, "track")
    SEG = os.path.join(bin_dir, "seg")


def track_path(src, tb, work, k):
    """Follow a moving sign: Vision's tracker from tb["at"] forwards to tb["to"] and backwards to tb["from"] (on a
    reversed copy). Returns [(t, cx, cy)] in source seconds/pixels: the box centre, smoothed over ~7 frames."""
    x, y, w, h = tb["box"]
    at, a, b = float(tb.get("at", tb["from"])), float(tb["from"]), float(tb["to"])
    pts = []
    for way, (s, e) in (("fwd", (at, b)), ("bwd", (a, at))):
        if e - s < 0.05:
            continue
        clip = os.path.join(work, f"track{k}-{way}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s:.3f}", "-to", f"{e:.3f}", "-i", src, "-an",
             *(["-vf", "reverse"] if way == "bwd" else []), "-c:v", "libx264", "-crf", "12", "-preset", "fast", clip])
        rows = json.loads(subprocess.check_output([TRACK, clip, str(x), str(y), str(w), str(h)]))
        pts += [((at + r[0]) if way == "fwd" else (at - r[0]), r[1] + r[3] / 2, r[2] + r[4] / 2) for r in rows]
    pts.sort()
    sm = []
    for i, (t, _, _) in enumerate(pts):
        win = pts[max(0, i - 3):i + 4]
        sm.append((t, sum(p[1] for p in win) / len(win), sum(p[2] for p in win) / len(win)))
    json.dump(sm, open(os.path.join(work, f"track{k}.json"), "w"))
    return sm


def person_mask_clip(src, a, b, work, j):
    """A grey mask clip (white = the speaker) for source seconds [a, b], one frame per output frame, so the speaker
    can be laid back on top of a tracked card: signs are behind the person, the card must be too."""
    fr, mk = os.path.join(work, f"pm{j}-frames"), os.path.join(work, f"pm{j}-masks")
    for d in (fr, mk):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", src, "-an", "-vf", f"fps={FPS}",
         os.path.join(fr, "%05d.png")])
    run([SEG, fr, mk])
    clip = os.path.join(work, f"pm{j}.mkv")
    run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(mk, "%05d.png"),
         "-c:v", "ffv1", "-pix_fmt", "gray", clip])
    shutil.rmtree(fr, ignore_errors=True)
    shutil.rmtree(mk, ignore_errors=True)
    return clip


def main(cfg_path):
    cfg = json.load(open(cfg_path))
    ensure_lp2()
    keep = cfg.get("keep") or [[0, float(cfg["cut"])]]
    vd, gap = P(cfg["voice_dir"]), float(cfg.get("gap", 0.12))
    cut = sum(b - a for a, b in keep)  # length of part A
    W = os.path.join(vd, "work")
    os.makedirs(W, exist_ok=True)
    col = {**dict(pill="#C9545B", button="#F4C77A", button_text="#4A1424"), **cfg.get("colors", {})}
    lines = [l.strip() for l in open(os.path.join(vd, "solution.txt")) if l.strip()]
    parts = [os.path.join(vd, f"sol-{i}.mp3") for i in range(1, len(lines) + 1)]

    # 1. voice track for part B
    lead = float(cfg.get("ab_fade", 0.3))  # part B starts with this much silence: the A->B dissolve plays over it
    starts, t = [], lead
    for p in parts:
        starts.append(t)
        t += dur(p) + gap
    LB = t
    vo = os.path.join(W, "vo.wav")
    n = len(parts)
    # each line normalised on its own (lines can come from different voices / takes), then the whole track
    fc = "".join(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5,aresample=48000,apad=pad_dur={gap}[a{k}];"
                 for k in range(n)) + "".join(f"[a{k}]" for k in range(n)) + f"concat=n={n}:v=0:a=1,loudnorm=I=-16:TP=-1.5,aresample=48000,adelay={int(lead*1000)}|{int(lead*1000)}[o]"
    run(["ffmpeg", "-v", "error", "-y", *sum([["-i", p] for p in parts], []), "-filter_complex", fc, "-map", "[o]", vo])
    ws_all = [[(w, s + st, e + st) for w, s, e in words.align(p, lines[i])] for i, (p, st) in enumerate(zip(parts, starts))]

    def at(anchor):
        if anchor == "END":
            return LB
        m = re.match(r"L(\d+)(?::(.+?))?(?:#(\d+))?$", anchor)
        li = int(m.group(1)) - 1
        if not m.group(2):
            return starts[li]
        hits = [s for w, s, e in ws_all[li] if w.startswith(m.group(2))]
        return hits[int(m.group(3) or 1) - 1]

    # 2. overlays: pills, captions (3 words), order pill
    secs, ovs = [], []

    def png(name, els):
        out = os.path.join(W, name + ".png")
        secs.append(dict(out=out, W=1080, H=1920, bg="#00000000", els=els))
        return out

    for k, (txt, a, b) in enumerate(cfg.get("pills", [])):
        ovs.append((png(f"pill{k}", [dict(k="text", t=txt, x=60, y=250, w=960, size=50, color="#FFFFFF", bold=True, align="center",
                                         box=col["pill"], pad=30, radius=40, shadow=True)]), at(a), at(b), 0.18))
    for k, b in enumerate(cfg.get("badges", [])):
        txt, a, e = b[0], b[1], b[2]
        y = b[3] if len(b) > 3 else 500
        ovs.append((png(f"badge{k}", [dict(k="text", t=txt, x=150, y=y, w=780, size=40, color=col.get("badge_text", "#14301D"), bold=True,
                                           align="center", box=col.get("badge", "#FFFFFF"), pad=22, radius=30, shadow=True)]), at(a), at(e), 0.25))
    cy = cfg.get("caption_y", 1530)
    for li, ws in enumerate(ws_all if cfg.get("captions", False) else []):  # default: no word captions
        for ci in range(0, len(ws), 3):
            ch = ws[ci:ci + 3]
            b = ws[ci + 3][1] if ci + 3 < len(ws) else (starts[li + 1] if li + 1 < n else LB)
            txt = " ".join(re.sub(r"[،,.…]", "", w) for w, _, _ in ch)
            ovs.append((png(f"cap{li}-{ci}", [dict(k="text", t=txt, x=60, y=cy, w=960, size=60, color="#FFFFFF", bold=True,
                                                   align="center", outline="#000000", ow=10, shadow=True)]), ch[0][1], b, 0.06))
    cta = cfg.get("cta")
    t_click = None
    if cta:
        t_click = at(cta["from"])
        ovs.append((png("cta", [dict(k="rect", x=150, y=330, w=780, h=150, color="#000000C8", radius=75),
                                dict(k="img", path=P(cta["pack"]), x=790, y=342, w=110, h=126, mode="contain"),
                                dict(k="text", t=cta["title"], x=380, y=378, w=390, size=40, color="#FFFFFF", bold=True, align="right"),
                                dict(k="text", t=cta["button"], x=180, y=376, w=190, size=36, color=col["button_text"], bold=True,
                                     align="center", box=col["button"], pad=22, radius=34)]), t_click, LB, 0.25))

    # audience tag (off by default): one tag over the whole video, parts A and B, in the pill colour
    tag, tag_png = cfg.get("audience_tag"), None
    if tag:
        tag = {"text": tag} if isinstance(tag, str) else tag
        tag_png = png("audience_tag", [dict(k="text", t=tag["text"], x=140, y=tag.get("y", 500), w=800, size=34, color="#FFFFFF",
                                            bold=True, align="center", box=col["pill"], pad=16, radius=26, shadow=True)])

    # 2b. part A in the same style as part B (2026-11-30, user: "one look from start to end"): word captions from
    #     "a_text" (one clean text per keep piece), pills "a_pills" and b-roll cutaways "a_shots" over the speaker's voice.
    #     Anchors in part A time: a number (s), "A2" = start of keep piece 2, "A2:word" = that word in piece 2.
    pstarts, acc = [], 0.0
    for a, b in keep:
        pstarts.append(acc)
        acc += b - a
    wsA = []
    if cfg.get("a_text"):
        for k, ((a, b), txt) in enumerate(zip(keep, cfg["a_text"])):
            pw = os.path.join(W, f"pieceA{k}.wav")
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", P(cfg["src"]), "-vn", "-ar", "16000", "-ac", "1", pw])
            wsA.append([(w, s + pstarts[k], e + pstarts[k]) for w, s, e in words.align(pw, txt)])

    def atA(anchor):
        if isinstance(anchor, (int, float)):
            return float(anchor)
        if anchor == "ENDA":
            return cut
        m = re.match(r"A(\d+)(?::(.+?))?(?:#(\d+))?$", anchor)
        k = int(m.group(1)) - 1
        if not m.group(2):
            return pstarts[k]
        hits = [s for w, s, e in wsA[k] if w.startswith(m.group(2))]
        return hits[int(m.group(3) or 1) - 1]

    ovsA = []
    for k, ap in enumerate(cfg.get("a_pills", [])):
        txt, a, b = ap[:3]
        py = ap[3] if len(ap) > 3 else 250  # optional y: put the pill on a "frost" card
        ovsA.append((png(f"apill{k}", [dict(k="text", t=txt, x=60, y=py, w=960, size=50, color="#FFFFFF", bold=True, align="center",
                                            box=col["pill"], pad=30, radius=40, shadow=True)]), atA(a), atA(b), 0.18))
    for k, ws in enumerate(wsA if cfg.get("captions", False) else []):  # default: no subtitles in A either
        pend = pstarts[k] + keep[k][1] - keep[k][0]
        for ci in range(0, len(ws), 3):
            ch = ws[ci:ci + 3]
            b = ws[ci + 3][1] if ci + 3 < len(ws) else pend
            txt = " ".join(re.sub(r"[،,.…]", "", w) for w, _, _ in ch)
            # "a_caption_y": put part A captions on the blurred band of the original's own subtitles
            ovsA.append((png(f"acap{k}-{ci}", [dict(k="text", t=txt, x=60, y=cfg.get("a_caption_y", cy), w=960, size=60, color="#FFFFFF", bold=True,
                                                    align="center", outline="#000000", ow=10, shadow=True)]), ch[0][1], b, 0.06))
    spec = os.path.join(W, "ov.json")
    json.dump({"sections": secs}, open(spec, "w"), ensure_ascii=False)
    run([LP2, spec])

    # 3. part B video: every shot graded + a slow push-in/out, joined by short dissolves; a clip shorter than its beat
    #    is slowed down (up to 1.8x) instead of frozen; overlays fade in/out
    F = float(cfg.get("xfade", 0.3))
    raw = [(P(c), float(off), at(a)) for c, off, a in cfg["shots"]]
    raw[0] = (raw[0][0], raw[0][1], 0.0)
    shots = []
    for k, sh in enumerate(raw):  # drop a shot whose beat is too short for a dissolve
        nxt = raw[k + 1][2] if k + 1 < len(raw) else LB
        if nxt - sh[2] < F + 0.25 and k + 1 < len(raw) and shots:
            continue
        shots.append(sh)
    grade = cfg.get("grade", "eq=contrast=1.05:saturation=1.08:brightness=0.01,unsharp=5:5:0.6:5:5:0.0")
    segs = []
    for k, (clip, off, a) in enumerate(shots):
        b = shots[k + 1][2] if k + 1 < len(shots) else LB
        L = (b - a) + (F if k + 1 < len(shots) else 0)
        avail = max(0.5, dur(clip) - off)
        sp = min(1.8, max(1.0, L / avail))
        z0, z1 = (1.0, 1.07) if k % 2 == 0 else (1.07, 1.0)
        nfr = max(1, int(round(L * FPS)))
        seg = os.path.join(W, f"shot{k:02d}.mp4")
        vf = (f"setpts={sp:.4f}*(PTS-STARTPTS),fps={FPS},scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880,setsar=1,"
              f"tpad=stop_mode=clone:stop_duration={L + 1:.2f},trim=0:{L:.3f},setpts=PTS-STARTPTS,"
              f"zoompan=z='{z0}+({z1 - z0})*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS},"
              f"{grade},format=yuv420p")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{off:.3f}", "-i", clip, "-an", "-vf", vf, "-t", f"{L:.3f}",
             "-c:v", "libx264", "-crf", "16", "-preset", "fast", seg])
        segs.append((seg, a, L))
    ins, fc = [], []
    for seg, a, L in segs:
        ins += ["-i", seg]
    last = "0:v"
    for k in range(1, len(segs)):
        fc.append(f"[{last}][{k}:v]xfade=transition=fade:duration={F}:offset={segs[k][1]:.3f}[x{k}]")
        last = f"x{k}"
    base = len(segs)
    for j, (p, a, b, fd) in enumerate(ovs):
        d = max(0.1, b - a)  # each overlay only exists for its own window (fast), shifted to its start
        ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.3f}", "-i", p]
        fc.append(f"[{base + j}:v]format=rgba,fade=t=in:st=0:d={fd}:alpha=1,fade=t=out:st={max(0.0, d - fd):.3f}:d={fd}:alpha=1,"
                  f"setpts=PTS-STARTPTS+{a:.3f}/TB[p{j}];"
                  f"[{last}][p{j}]overlay=eof_action=pass[o{j}]")
        last = f"o{j}"
    ins += ["-i", vo]
    partb = os.path.join(W, "partB.mp4")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", f"{base + len(ovs)}:a",
         "-t", f"{LB:.3f}", "-r", str(FPS), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2", partb])

    # 4. part A (original up to the cut) + join, whoosh on the join, click on the order pill
    parta = os.path.join(W, "partA.mp4")
    # "blur": [[x, y, w, h], [x, y, w, h, from, to], ...] in source pixels/seconds: blur the original's burned-in captions
    src = P(cfg["src"])
    # "frost": same boxes as "blur" but a neutral frosted-glass card (blurred, desaturated, lighter) - hides burned-in
    # text without a coloured patch; put a part A pill on it (pill y as 4th item of "a_pills") so it reads as a lower-third
    # "track": a frosted card that follows a moving sign (see the docstring). Each card has its own sendcmd right in front
    # of it, which moves its crop and overlay together every frame. Order matters:
    #   1. cards with "keep_person" (default)  2. the speaker laid back on top (Vision person mask, full frame, matched
    #   to the frame by timestamp), so those cards pass behind them  3. cards with "keep_person": false  4. the "blur" /
    #   "frost" boxes. 3 and 4 stay on top of the speaker: burned-in captions over the person must stay hidden, and a
    #   white sign touching white clothes can be read as "person" (then set "keep_person": false for that stretch).
    if cfg.get("blur") or cfg.get("frost") or cfg.get("track"):
        end = max(b for a, b in keep) + 0.5
        looks = {"blur": "gblur=sigma=40", "frost": "gblur=sigma=45,eq=saturation=0.12:brightness=0.08:contrast=0.85"}
        tracks, mask_in, fb, last_b = cfg.get("track", []), [], [], "src0"
        keepers = [k for k, tb in enumerate(tracks) if tb.get("keep_person", True)]
        if tracks:
            iw, ih = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                                       "stream=width,height", "-of", "csv=p=0", P(cfg["src"])]).decode().split(",")[:2])
            cmddir = tempfile.mkdtemp()  # paths with no spaces or quotes, for the filtergraph

        def card(k):
            nonlocal last_b
            tb = tracks[k]
            path = track_path(P(cfg["src"]), tb, W, k)
            pad = float(tb.get("pad", 0.2))
            bw = min(iw, int(tb["box"][2] * (1 + 2 * pad)) // 2 * 2)
            bh = min(ih, int(tb["box"][3] * (1 + 2 * pad)) // 2 * 2)
            xy = [(t, int(min(max(cx - bw / 2, 0), iw - bw)), int(min(max(cy - bh / 2, 0), ih - bh))) for t, cx, cy in path]
            cmdfile = os.path.join(cmddir, f"card{k}.cmd")
            with open(cmdfile, "w") as f:
                f.writelines(f"{t:.3f} crop@tc{k} x {X}, crop@tc{k} y {Y}, overlay@to{k} x {X}, overlay@to{k} y {Y};\n" for t, X, Y in xy)
            X0, Y0 = xy[0][1], xy[0][2]
            fb.append(f"[{last_b}]sendcmd=f={cmdfile},split[mt{k}][ct{k}];"
                      f"[ct{k}]crop@tc{k}=w={bw}:h={bh}:x={X0}:y={Y0},{looks[tb.get('look', 'frost')]}[gt{k}];"
                      f"[mt{k}][gt{k}]overlay@to{k}=x={X0}:y={Y0}:enable='between(t,{tb['from']},{tb['to']})'[bt{k}]")
            last_b = f"bt{k}"

        for k in keepers:                                             # 1
            card(k)
        wins = []                                                     # 2: one person-mask clip per stretch of keepers
        for a, b in sorted((float(tracks[k]["from"]), float(tracks[k]["to"])) for k in keepers):
            if wins and a <= wins[-1][1]:
                wins[-1][1] = max(wins[-1][1], b)
            else:
                wins.append([a, b])
        for j, (a, b) in enumerate(wins):
            mask_in += ["-i", person_mask_clip(P(cfg["src"]), a, b, W, j)]
            # settb + setpts first: the clip's millisecond timestamps would make tpad's padding drift (33 ms frames)
            fb.append(f"[{j + 1}:v]format=gray,settb=1/{FPS},setpts=N,"
                      f"tpad=start_duration={a:.3f}:stop_mode=add:stop_duration={end:.3f}:color=black[pmk{j}];"
                      f"[orig{j}]format=yuv420p[po{j}];[po{j}][pmk{j}]alphamerge[pa{j}];[{last_b}][pa{j}]overlay=eof_action=pass[pm{j}]")
            last_b = f"pm{j}"
        for k in range(len(tracks)):                                  # 3
            if k not in keepers:
                card(k)
        boxes = [(bx, looks["blur"]) for bx in cfg.get("blur", [])] + [(bx, looks["frost"]) for bx in cfg.get("frost", [])]
        for i, (bx, flt) in enumerate(boxes):                         # 4
            x, y, w, h = bx[:4]
            en = f":enable='between(t,{bx[4]},{bx[5]})'" if len(bx) > 5 else ""
            fb.append(f"[{last_b}]split[m{i}][c{i}];[c{i}]crop={w}:{h}:{x}:{y},{flt}[g{i}];[m{i}][g{i}]overlay={x}:{y}{en}[b{i}]")
            last_b = f"b{i}"
        fb.insert(0, f"[0:v]split={len(wins) + 1}[src0]" + "".join(f"[orig{j}]" for j in range(len(wins))))
        src = os.path.join(W, "src_blur.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-t", f"{end:.3f}", "-i", P(cfg["src"]), *mask_in, "-filter_complex", ";".join(fb),
             "-map", f"[{last_b}]", "-map", "0:a", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-c:a", "copy", src])
    # "delogo": [[x, y, w, h(, from, to)]] source px/s: fills a logo or burned-in text from the pixels around it (blends
    # better than "blur", which leaves a coloured patch); keep >=1 px from the frame edge
    dl = "".join(f"delogo=x={d[0]}:y={d[1]}:w={d[2]}:h={d[3]}" + (f":enable='between(t,{d[4]},{d[5]})'," if len(d) > 5 else ",")
                 for d in cfg.get("delogo", []))
    fa = "".join(f"[0:v]{dl}trim={a}:{b},setpts=PTS-STARTPTS,scale=1080:1920,setsar=1,fps={FPS}[v{k}];"
                 f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000[a{k}];" for k, (a, b) in enumerate(keep))
    # covers: hide a stretch of the original's picture (their product shot) under one of our clips, keeping their voice
    # config: "cover": [[source_from, source_to, clip, seconds_into_clip], ...]
    cov_in, ci, vk = [], 1, {}
    for k, (a, b) in enumerate(keep):
        cur = f"v{k}"
        for ca, cb, clip, off in cfg.get("cover", []):
            s, e = max(ca, a) - a, min(cb, b) - a   # cover window in this segment's own time
            if e <= s:
                continue
            cov_in += ["-ss", f"{off:.3f}", "-i", P(clip)]
            fa += (f"[{ci}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps={FPS},"
                   f"tpad=stop_mode=clone:stop_duration=5,setpts=PTS-STARTPTS+{s:.3f}/TB[c{ci}];"
                   f"[{cur}][c{ci}]overlay=enable='between(t,{s:.3f},{e:.3f})':eof_action=pass[v{k}x{ci}];")
            cur = f"v{k}x{ci}"
            ci += 1
        vk[k] = cur
    fa += "".join(f"[{vk[k]}][a{k}]" for k in range(len(keep))) + f"concat=n={len(keep)}:v=1:a=1[va][aa];[aa]loudnorm=I=-16:TP=-1.5[ab]"
    run(["ffmpeg", "-v", "error", "-y", "-i", src, *cov_in, "-filter_complex", fa, "-map", "[va]", "-map", "[ab]",
         "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2", parta])
    # part A styling: same grade as part B, b-roll cutaways dissolving in/out over the speaker (voice kept), then the
    # part A pills and captions. "a_shots": [[clip, seconds_into_clip, from_anchor, to_anchor], ...]
    if cfg.get("a_text") or cfg.get("a_shots") or cfg.get("a_pills") or cfg.get("a_grade"):
        ins, fcs = ["-i", parta], [f"[0:v]{grade},format=yuv420p[g0]"]
        last, n_in = "g0", 1
        opaque = []  # part A seconds where a cutaway fully hides the creator's picture (read by scan_signs.py --final)
        for k, (clip, off, a, b) in enumerate(cfg.get("a_shots", [])):
            s, e = atA(a), atA(b)
            opaque.append([round(s + F / 2, 3), round(e - F / 2, 3)])
            L = (e - s) + F
            avail = max(0.5, dur(P(clip)) - float(off))
            sp = min(1.8, max(1.0, L / avail))
            z0, z1 = (1.0, 1.07) if k % 2 == 0 else (1.07, 1.0)
            nfr = max(1, int(round(L * FPS)))
            seg = os.path.join(W, f"ashot{k:02d}.mp4")
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{float(off):.3f}", "-i", P(clip), "-an", "-vf",
                 f"setpts={sp:.4f}*(PTS-STARTPTS),fps={FPS},scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880,setsar=1,"
                 f"tpad=stop_mode=clone:stop_duration={L + 1:.2f},trim=0:{L:.3f},setpts=PTS-STARTPTS,"
                 f"zoompan=z='{z0}+({z1 - z0})*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS},"
                 f"{grade},format=yuv420p", "-t", f"{L:.3f}", "-c:v", "libx264", "-crf", "16", "-preset", "fast", seg])
            ins += ["-i", seg]
            fcs.append(f"[{n_in}:v]format=yuva420p,fade=t=in:st=0:d={F}:alpha=1,fade=t=out:st={L - F:.3f}:d={F}:alpha=1,"
                       f"setpts=PTS-STARTPTS+{s - F / 2:.3f}/TB[as{k}];[{last}][as{k}]overlay=eof_action=pass[ax{k}]")
            last, n_in = f"ax{k}", n_in + 1
        json.dump(opaque, open(os.path.join(W, "a_cutaways.json"), "w"))
        for j, (p, a, b, fd) in enumerate(ovsA):
            d = max(0.1, b - a)
            ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.3f}", "-i", p]
            fcs.append(f"[{n_in}:v]format=rgba,fade=t=in:st=0:d={fd}:alpha=1,fade=t=out:st={max(0.0, d - fd):.3f}:d={fd}:alpha=1,"
                       f"setpts=PTS-STARTPTS+{a:.3f}/TB[ap{j}];[{last}][ap{j}]overlay=eof_action=pass[ao{j}]")
            last, n_in = f"ao{j}", n_in + 1
        styled = os.path.join(W, "partA_styled.mp4")
        run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fcs), "-map", f"[{last}]", "-map", "0:a",
             "-t", f"{cut:.3f}", "-r", str(FPS), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", styled])
        parta = styled
    total = cut - lead + LB  # A, then B starting as the 0.3 s dissolve begins
    out = P(cfg["out"])
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)

    # 5. picture: A -> B dissolve, plus the audience tag over everything when it's on
    vid = os.path.join(W, "final_v.mp4")
    ins = ["-i", parta, "-i", partb]
    fv = (f"[0:v]fps={FPS},settb=AVTB[av];[1:v]fps={FPS},settb=AVTB[bv];"
          f"[av][bv]xfade=transition=fade:duration={lead}:offset={cut - lead:.3f}[v0]")
    if tag_png:
        ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{total:.3f}", "-i", tag_png]
        fv += ";[2:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1[tg];[v0][tg]overlay=0:0:eof_action=pass[v]"
    else:
        fv += ";[v0]null[v]"
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fv, "-map", "[v]", "-an", "-t", f"{total:.3f}",
         "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", vid])

    # 6. sound: part A is matched to part B automatically (gap <= 1 LU), then the whole mix is brought to -14 LUFS with
    #    one gain and a peak limiter, which keeps the balance between the parts
    a_wav, b_wav = os.path.join(W, "a.wav"), os.path.join(W, "b.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", parta, "-vn", "-ar", "48000", "-ac", "2", a_wav])
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{lead:.3f}", "-i", partb, "-vn", "-ar", "48000", "-ac", "2", b_wav])
    gain = lufs(b_wav) - lufs(a_wav)
    wj = int(max(0, cut - lead - 0.1) * 1000)
    ck = int((cut - lead + (t_click or 0)) * 1000)
    mix, fin = os.path.join(W, "mix.wav"), os.path.join(W, "final.wav")
    for _ in range(4):
        run(["ffmpeg", "-v", "error", "-y", "-i", a_wav, "-i", b_wav, "-i", os.path.join(SFX, "whoosh.wav"),
             "-i", os.path.join(SFX, "click.wav"), "-filter_complex",
             f"[0:a]volume={gain:.2f}dB[a0];[a0][1:a]concat=n=2:v=0:a=1[a];"
             f"[2:a]volume=0.35,adelay={wj}|{wj}[w];[3:a]volume={0.6 if t_click is not None else 0},adelay={ck}|{ck}[c];"
             "[a][w][c]amix=inputs=3:normalize=0:duration=first[o]", "-map", "[o]", "-t", f"{total:.3f}", mix])
        run(["ffmpeg", "-v", "error", "-y", "-i", mix, "-af",
             f"volume={-14 - lufs(mix):.2f}dB,alimiter=limit=0.84:level=false,aresample=48000", fin])
        la, lb = lufs(fin, t=cut), lufs(fin, ss=cut)
        if abs(la - lb) <= 1.0:
            break
        gain += lb - la
    print(f"LOUDNESS part A {la:.1f} LUFS, part B {lb:.1f} LUFS (gap {abs(la - lb):.1f} LU), whole {lufs(fin):.1f} LUFS")

    # 7. picture + sound
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", fin, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart", out])
    cut = cut - lead  # where part B's picture starts in the final video
    print("FINAL", out, f"{total:.2f}s  (original {cut:.1f}s + solution {LB:.1f}s)")
    if not 30 <= total <= 60:
        print(f"WARNING: {total:.1f}s is outside 30-60 s. Shorten part A or merge solution lines.")


if __name__ == "__main__":
    main(sys.argv[1])
