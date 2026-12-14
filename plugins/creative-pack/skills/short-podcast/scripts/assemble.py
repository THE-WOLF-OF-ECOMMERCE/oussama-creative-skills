"""assemble.py <pod.json>: the short-podcast edit.

The avatar clips (scene-01..N, one per script row) become one tight talk, with the method of assemble2.py from the
Maral couple ads (2026-12-03):
  - speech found with vad.py (band-passed energy); every pause over ~0.4 s inside a clip is cut to ~0.2 s under a
    0.16 s dissolve; clips join with a 0.3 s dissolve and ~0.2 s between the lines;
  - the sound switches clip at a silent point inside each dissolve, so lip sync holds on both sides;
  - 0.3 s before the first word; a slow push-in / push-out that alternates clip by clip, so the scale matches at joins.
On top of the talk:
  - the media cut-ins, full screen, dissolving in and out while the voice keeps going under them;
  - the audience tag (whole video), the hook title, one keyword pill per beat, the proof badge, source lines;
  - karaoke captions (shared caption.swift) and the CTA button (shared cta.swift), all in Thmanyah.
One grade with light grain; every clip's voice levelled to the same loudness, the whole at -14 LUFS, +faststart.
After the render, each clip's stretch of the final is whisper-checked against its line, and the loudness of the
clips is compared. Options for pod.json: references/pod-config.md.

Usage (from the product folder): python3 assemble.py podcasts/p1/pod.json
"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from podlib import KIT, P, clip_path, compare, dur, load_pod, lufs, norm, read_script, run  # noqa: E402
import vad  # noqa: E402

sys.path.insert(0, KIT)
import words  # noqa: E402

W, H, FPS = 1080, 1920, 30
D_CLIP, P_CLIP = 0.30, 0.22       # dissolve between clips, pause left between their lines
D_IN, P_IN = 0.16, 0.20           # dissolve on a cut inside a clip, pause left there
INNER_MIN = P_IN + D_IN + 0.06    # pauses inside a clip longer than this are cut
LEAD, TAIL = 0.30, 0.35           # before the first word / after the last word
ZOOM = 0.06                       # slow push per clip
F = 0.30                          # media cut-in dissolve
GRADE = "eq=contrast=1.04:saturation=1.05:brightness=0.005,noise=alls=3:allf=t"
COLORS = dict(title="#D62839", title_text="#FFFFFF", tag="#000000A6", pill="#1E7A46", badge="#FFFFFF",
              badge_text="#14301D", source="#FFFFFF")


def fresh(out, *srcs):
    return os.path.exists(out) and all(os.path.getmtime(out) >= os.path.getmtime(s) for s in srcs)


def prep_clip(i, clip, work, inward, grade):
    """16 kHz mono for vad/whisper, levelled 48 kHz audio, and the graded picture with its slow push (cached)."""
    wav16 = os.path.join(work, f"c{i:02d}.wav")
    if not fresh(wav16, clip):
        run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-ar", "16000", "-ac", "1", wav16])
    aud = os.path.join(work, f"c{i:02d}-a.wav")
    if not fresh(aud, clip):
        gain = -16.0 - lufs(clip)   # every clip's voice to the same loudness before joining
        run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-vn", "-af", f"volume={gain:.2f}dB,aresample=48000",
             "-ac", "2", "-ar", "48000", aud])
    vid = os.path.join(work, f"z{i:02d}-{'in' if inward else 'out'}.mp4")
    if not fresh(vid, clip):
        n = int(dur(clip) * FPS) + 1
        z = f"1+{ZOOM}*on/{n}" if inward else f"1+{ZOOM}-{ZOOM}*on/{n}"
        run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-an", "-vf",
             f"fps={FPS},scale=1620:2880:force_original_aspect_ratio=increase:flags=lanczos,crop=1620:2880,setsar=1,"
             f"zoompan=z='{z}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*0.42':d=1:s={W}x{H}:fps={FPS},{grade},format=yuv420p",
             "-c:v", "libx264", "-crf", "14", "-preset", "fast", vid])
    return wav16, aud, vid


def plan(clips):
    """Segments in output order: dict(ci, s, e, a, b, d, sw). s-e = speech kept, a-b = picture used (source time),
    d = dissolve with the segment before, sw = where the sound switches inside that dissolve."""
    segs = []
    for ci, c in enumerate(clips):
        sp = [x for x in vad.spans(c["wav16"]) if x[0] < c["cap"] - 0.12]
        kept = vad.drop_quiet(c["wav16"], sp)          # a breath or lip noise after the line, far under the voice
        for a, b in sp[len(kept):]:
            print(f"  drop: clip {ci + 1} {a:.2f}-{b:.2f} (quiet sound after the line)")
        sp = kept
        if not sp:
            raise SystemExit(f"clip {ci + 1}: no speech found in {c['path']}")
        groups = [[sp[0][0], sp[0][1]]]
        for a, b in sp[1:]:
            if a - groups[-1][1] > INNER_MIN:
                groups.append([a, b])
            else:
                groups[-1][1] = b
        last = ci == len(clips) - 1
        while len(groups) > 1 and groups[0][1] - groups[0][0] < 0.12:      # a click before the first word
            groups.pop(0)
        while not last and len(groups) > 1 and groups[-1][1] - groups[-1][0] < 0.25:   # a breath after the line
            print(f"  drop: clip {ci + 1} {groups[-1][0]:.2f}-{groups[-1][1]:.2f} (short sound after the line)")
            groups.pop()
        if c["cap"] - groups[-1][1] < 0.1 and not c["capped"]:   # a cap set on purpose (trim.py) may end right there
            print(f"  warning: clip {ci + 1}'s speech runs to its last usable frame ({groups[-1][1]:.2f} s): its last "
                  "word may be cut. Remake the clip (check_clips.py flags it too)")
        for gi, (s, e) in enumerate(groups):
            segs.append(dict(ci=ci, s=s, e=min(e, c["cap"]), join=None if not segs else ("clip" if gi == 0 else "inner")))
    for k, seg in enumerate(segs):
        if k == 0:
            seg.update(a=max(0.0, seg["s"] - LEAD), d=0.0, sw=0.0)
            continue
        prev = segs[k - 1]
        d, p = (D_CLIP, P_CLIP) if seg["join"] == "clip" else (D_IN, P_IN)
        tA = tB = p / 2
        sw = min(d / 2, max(0.0, seg["s"] - tB))
        seg.update(a=max(0.0, seg["s"] - tB - sw), d=d, sw=sw)
        prev["b"] = prev["e"] + tA + (d - sw)     # the segment before runs on under the dissolve
    lastseg = segs[-1]
    c = clips[lastseg["ci"]]
    lastseg["aend"] = min(c["dur"], lastseg["e"] + TAIL)
    lastseg["b"] = min(c["cap"], lastseg["aend"])
    for seg in segs:                               # never past a clip's usable end
        cap = min(clips[seg["ci"]]["cap"], clips[seg["ci"]]["dur"] - 1.0 / FPS)
        if seg["b"] > cap:
            seg["b"] = cap
    return segs


def build_talk(clips, segs, work):
    ins, g = [], []
    for c in clips:
        ins += ["-i", c["vid"], "-i", c["aud"]]
    uses = {}
    for seg in segs:
        uses[seg["ci"]] = uses.get(seg["ci"], 0) + 1
    for ci, n in uses.items():
        v, a = 2 * ci, 2 * ci + 1
        g.append(f"[{v}:v]split={n}" + "".join(f"[sv{ci}_{j}]" for j in range(n)) if n > 1 else f"[{v}:v]null[sv{ci}_0]")
        g.append(f"[{a}:a]asplit={n}" + "".join(f"[sa{ci}_{j}]" for j in range(n)) if n > 1 else f"[{a}:a]anull[sa{ci}_0]")
    used = {ci: 0 for ci in uses}
    talk, cur, alabels = 0.0, None, []
    for k, seg in enumerate(segs):
        ci, j = seg["ci"], used[seg["ci"]]
        used[ci] += 1
        a, b = seg["a"], seg["b"]
        g.append(f"[sv{ci}_{j}]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS,settb=1/{FPS * 1000},format=yuv420p[v{k}]")
        a0 = a + seg["sw"]
        a1 = (b - segs[k + 1]["d"] + segs[k + 1]["sw"]) if k + 1 < len(segs) else seg["aend"]
        n = a1 - a0
        g.append(f"[sa{ci}_{j}]atrim={a0:.3f}:{a1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,"
                 f"afade=t=out:st={max(0.0, n - 0.02):.3f}:d=0.02[a{k}]")
        alabels.append(f"[a{k}]")
        if k == 0:
            cur, seg["t"], talk = "[v0]", 0.0, b - a
        else:
            off = talk - seg["d"]
            g.append(f"{cur}[v{k}]xfade=transition=fade:duration={seg['d']:.3f}:offset={off:.3f}[x{k}]")
            cur, seg["t"], talk = f"[x{k}]", off, off + (b - a)
    g.append("".join(alabels) + f"concat=n={len(alabels)}:v=0:a=1,apad=whole_dur={talk:.3f},atrim=0:{talk:.3f}[a]")
    g.append(f"{cur}null[v]")
    tv, ta = os.path.join(work, "talk.mp4"), os.path.join(work, "talk.wav")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(g),
         "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", tv,
         "-map", "[a]", "-ar", "48000", "-ac", "2", ta])
    return tv, ta, talk


def main(pod):
    cfg = load_pod(pod)
    rows = read_script(P(cfg["script"]))
    work = P(cfg.get("work", os.path.join(cfg["_dir"], "work")))
    os.makedirs(work, exist_ok=True)
    col = {**COLORS, **cfg.get("colors", {})}
    grade = cfg.get("grade", GRADE)
    bin_dir = subprocess.check_output(["bash", os.path.join(KIT, "build.sh")]).decode().strip().splitlines()[-1]
    LP2, CAP_BIN, CTA_BIN = (os.path.join(bin_dir, x) for x in ("lp2", "caption", "cta"))

    # 1. the talk ---------------------------------------------------------------------------------------------------
    caps = {int(k): float(v) for k, v in cfg.get("caps", {}).items()}
    clips = []
    for i, (beat, line) in enumerate(rows, 1):
        path = clip_path(cfg["clips"], i)
        if not os.path.isfile(path):
            raise SystemExit(f"missing clip for line {i}: {path}")
        d = dur(path)
        wav16, aud, vid = prep_clip(i, path, work, i % 2 == 1, grade)
        clips.append(dict(path=path, dur=d, cap=min(d, caps.get(i, d)), capped=i in caps, wav16=wav16, aud=aud, vid=vid, beat=beat, line=line))
    segs = plan(clips)
    talk_v, talk_a, total = build_talk(clips, segs, work)

    # 2. word times in the final timeline ----------------------------------------------------------------------------
    def to_out(ci, s):
        cand = [g for g in segs if g["ci"] == ci]
        g = min(cand, key=lambda x: 0 if x["s"] - 0.05 <= s <= x["e"] + 0.05 else min(abs(s - x["s"]), abs(s - x["e"])))
        return g["t"] + (min(max(s, g["a"]), g["b"]) - g["a"])

    out_words = []
    for ci, c in enumerate(clips):
        ws = words.align(c["wav16"], c["line"])
        out_words.append([(w, to_out(ci, s), to_out(ci, e)) for w, s, e in ws])

    def at(anchor):
        if isinstance(anchor, (int, float)):
            return float(anchor)
        if anchor == "END":
            return total
        m = re.match(r"L(\d+)(?::(.+?))?(?:#(\d+))?$", anchor)
        if not m or not 1 <= int(m.group(1)) <= len(out_words):
            raise SystemExit(f"anchor '{anchor}': use a number, END, L3, L3:word, L3:word#2 or L3:END")
        ws = out_words[int(m.group(1)) - 1]
        if not m.group(2):
            return ws[0][1]
        if m.group(2) == "END":
            return ws[-1][2]
        key = norm(m.group(2)).strip()
        hits = [s for w, s, e in ws if norm(w).strip() == key]            # the word itself first («كل» is not «كله»)
        if not hits:
            hits = [s for w, s, e in ws if norm(w).strip().startswith(key)]
        k = int(m.group(3) or 1)
        if len(hits) < k:
            raise SystemExit(f"anchor '{anchor}': line {m.group(1)} has no word starting with «{m.group(2)}» (#{k})")
        return hits[k - 1]

    rec = next((i for i, c in enumerate(clips) if c["beat"] == "recommend"), None)
    t_product = out_words[rec][0][1] if rec is not None else total
    print("\n Timeline (where each line starts in the final video)")
    for i, (c, ws) in enumerate(zip(clips, out_words), 1):
        print(f"  L{i:<2} {ws[0][1]:6.2f} s  {c['beat']:<10} {c['line']}")

    # 3. overlays: tag, title, pills, badge, sources (lp2) ------------------------------------------------------------
    secs, ovs = [], []

    def png(name, els):
        out = os.path.join(work, name + ".png")
        secs.append(dict(out=out, W=W, H=H, bg="#00000000", els=els))
        return out

    tag = cfg.get("audience_tag")
    if tag:
        tag = {"text": tag} if isinstance(tag, str) else tag
        ovs.append((png("tag", [dict(k="text", t=tag["text"], x=140, y=tag.get("y", 200), w=800, size=34, color="#FFFFFF",
                                     bold=True, align="center", box=col["tag"], pad=16, radius=26)]), 0.0, total, 0.25))
    title = cfg.get("title")
    if title:
        title = {"text": title} if isinstance(title, str) else title
        ovs.append((png("title", [dict(k="text", t=title["text"], x=70, y=title.get("y", 285), w=940, size=title.get("size", 60),
                                       color=col["title_text"], bold=True, align="center", box=col["title"], pad=26,
                                       radius=22, shadow=True, lh=1.05)]), 0.0, at(title.get("to", "END")), 0.25))
    for k, p in enumerate(cfg.get("pills", [])):
        ovs.append((png(f"pill{k}", [dict(k="text", t=p["text"], x=60, y=p.get("y", 1010), w=960, size=46, color="#FFFFFF",
                                          bold=True, align="center", box=col["pill"], pad=26, radius=36, shadow=True)]),
                    at(p["from"]), at(p["to"]), 0.18))
    badge = cfg.get("badge")
    if badge:
        ovs.append((png("badge", [dict(k="text", t=badge["text"], x=150, y=badge.get("y", 860), w=780, size=40,
                                       color=col["badge_text"], bold=True, align="center", box=col["badge"], pad=22,
                                       radius=30, shadow=True)]), at(badge["from"]), at(badge.get("to", "END")), 0.25))
    for k, s in enumerate(cfg.get("sources", [])):
        ovs.append((png(f"src{k}", [dict(k="text", t=s["text"], x=100, y=s.get("y", 1300), w=880, size=28,
                                         color=col["source"], align="center", box="#00000080", pad=10, radius=12)]), at(s["from"]), at(s["to"]), 0.18))
    blank = png("blank", [])

    # CTA icon: the student's pack cutout only when the product may be shown, otherwise a cart
    cta = cfg.get("cta")
    icon = None
    if cta:
        if cta.get("icon") and cfg.get("show_product"):
            icon = P(cta["icon"])
        else:
            icon = os.path.join(work, "cta-icon.png")
            secs.append(dict(out=icon, W=200, H=200, bg="#00000000",
                             els=[dict(k="icon", name="cart.fill", x=20, y=20, size=160, color=col["pill"])]))
    spec = os.path.join(work, "overlays.json")
    json.dump({"sections": secs}, open(spec, "w", encoding="utf-8"), ensure_ascii=False)
    run([LP2, spec])
    if cta:
        run([CTA_BIN, work, icon, cta.get("name", cfg.get("product_name", "")), cta.get("button", "اطلب الآن"),
             cta.get("pressed", "تم الطلب ✓")])
        t_cta = at(cta["from"])
        press = min(t_cta + 1.0, (t_cta + total) / 2)
        ovs.append((os.path.join(work, "cta-0.png"), t_cta, press, 0.25))
        ovs.append((os.path.join(work, "cta-1.png"), press, total, 0.0))

    # 4. karaoke captions (caption.swift), one alpha track via the concat demuxer --------------------------------------
    events = []
    if cfg.get("captions", True):
        def clean(w):
            w = re.sub(r"[…،,.:\"«»]", "", w)
            return re.sub(r"(\d)[؟?]", r"\1", w).strip()
        for li, ws in enumerate(out_words):
            chunks, cur = [], []
            for w, s, e in ws:
                t = clean(w)
                if not t:
                    continue
                if cur and (len(cur) == 3 or sum(len(x[0]) for x in cur) + len(t) > 22):
                    chunks.append(cur)
                    cur = []
                cur.append((t, s, e))
            if cur:
                chunks.append(cur)
            line_end = out_words[li + 1][0][1] if li + 1 < len(out_words) else total
            for k, ch in enumerate(chunks):
                ch_end = chunks[k + 1][0][1] if k + 1 < len(chunks) else min(line_end, ch[-1][2] + 0.5)
                for j in range(len(ch)):
                    t1 = ch[j + 1][1] if j + 1 < len(ch) else ch_end
                    events.append([ch[j][1], t1, [x[0] for x in ch], j + 1])
        events.sort(key=lambda e: e[0])
        for k in range(len(events) - 1):
            events[k][1] = min(events[k][1], events[k + 1][0])
        cspec = cfg.get("caption", {})
        states = [dict(out=os.path.join(work, f"cap{k:04d}.png"), words=e[2], spoken=e[3]) for k, e in enumerate(events)]
        cs = dict(W=W, H=H, centerY=cspec.get("y", 0.62), size=cspec.get("size", 58), font="thmanyah sans", states=states)
        for key in ("boxColor", "spokenColor", "restColor"):
            if cspec.get(key):
                cs[key] = cspec[key]
        cjson = os.path.join(work, "captions.json")
        json.dump(cs, open(cjson, "w", encoding="utf-8"), ensure_ascii=False)
        run([CAP_BIN, cjson])
        # timeline of states and blanks, snapped to frames
        lines, t = ["ffconcat version 1.0"], 0.0
        def put(path, d):
            lines.extend([f"file {kit.concat_path(path)}", f"duration {d:.4f}"])
        snap = lambda x: round(x * FPS) / FPS
        for k, e in enumerate(events):
            a, b = snap(e[0]), snap(e[1])
            if b <= a or a < t:
                a = max(a, t)
                if b <= a:
                    continue
            if a > t:
                put(blank, a - t)
            put(states[k]["out"], b - a)
            t = b
        if total > t:
            put(blank, total - t)
        lines.append(f"file {kit.concat_path(blank)}")
        capcat = os.path.join(work, "captions.ffconcat")
        open(capcat, "w", encoding="utf-8").write("\n".join(lines) + "\n")
        # .srt next to the video, one cue per caption line
        srt, n = [], 0
        for k, e in enumerate(events):
            if e[3] != 1:
                continue
            end = e[1]
            for e2 in events[k + 1:]:
                if e2[3] == 1:
                    break
                end = e2[1]
            n += 1
            ts = lambda x: f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round(x % 1 * 1000)) % 1000:03d}"
            srt += [str(n), f"{ts(e[0])} --> {ts(end)}", " ".join(e[2]), ""]

    # 5. media cut-ins ----------------------------------------------------------------------------------------------
    media, seen = [], set()
    for k, m in enumerate(cfg.get("media", [])):
        clip = P(m["clip"])
        if clip in seen:
            raise SystemExit(f"media: {m['clip']} is used twice. Every beat gets its own clip")
        seen.add(clip)
        if not os.path.isfile(clip):
            raise SystemExit(f"media clip missing: {clip}")
        s, e = at(m["from"]), at(m["to"])
        if e - s < 0.6:
            raise SystemExit(f"media {m['clip']}: {m['from']} → {m['to']} is {e - s:.2f} s long; a cut-in needs at least "
                             "0.6 s. Check the anchors against the timeline above")
        if m.get("product"):
            if not cfg.get("show_product"):
                raise SystemExit(f"media {m['clip']} shows the product, but \"show_product\" is off (the student didn't ask)")
            if s < t_product - 0.05:
                raise SystemExit(f"media {m['clip']} shows the product at {s:.2f} s, before the recommendation "
                                 f"starts ({t_product:.2f} s)")
        off = float(m.get("at", 0.0))
        L = (e - s) + F
        avail = max(0.5, dur(clip) - off)
        if L > avail * 1.8:   # never freeze a frame: end the cut-in early instead
            L = avail * 1.8
            print(f"  note: {os.path.basename(clip)} is short for {m['from']}→{m['to']}: it ends at {s - F / 2 + L:.2f} s "
                  f"instead of {e + F / 2:.2f} s (slowed 1.8×, never frozen)")
        sp = min(1.8, max(1.0, L / avail))
        z0, z1 = (1.0, 1.07) if k % 2 == 0 else (1.07, 1.0)
        nfr = max(1, int(round(L * FPS)))
        seg = os.path.join(work, f"media{k:02d}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{off:.3f}", "-i", clip, "-an", "-vf",
             f"setpts={sp:.4f}*(PTS-STARTPTS),fps={FPS},scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880,"
             f"setsar=1,trim=0:{L:.3f},setpts=PTS-STARTPTS,"
             f"zoompan=z='{z0}+({z1 - z0})*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
             f"{grade},format=yuv420p", "-t", f"{L:.3f}", "-c:v", "libx264", "-crf", "16", "-preset", "fast", seg])
        media.append((seg, max(0.0, s - F / 2), L, m))
    media.sort(key=lambda x: x[1])
    for (a, s1, L1, m1), (b, s2, _, m2) in zip(media, media[1:]):
        over = s1 + L1 - F - s2       # back-to-back cut-ins share their dissolve; more than that is an overlap
        if over > 0.05:
            print(f"  warning: cut-ins {m1['clip']} and {m2['clip']} overlap by {over:.2f} s (the second covers the "
                  "end of the first): move one anchor if that end matters")

    # 6. picture: talk → cut-ins → overlays → captions ---------------------------------------------------------------
    ins, fc, last, n = ["-i", talk_v], [], "0:v", 1
    for k, (seg, st, L, m) in enumerate(media):
        ins += ["-i", seg]
        fin = f"fade=t=in:st=0:d={F}:alpha=1," if st > 0 else ""
        fc.append(f"[{n}:v]format=yuva420p,{fin}fade=t=out:st={L - F:.3f}:d={F}:alpha=1,setpts=PTS-STARTPTS+{st:.3f}/TB[m{k}];"
                  f"[{last}][m{k}]overlay=eof_action=pass[mv{k}]")
        last, n = f"mv{k}", n + 1
    for j, (p, a, b, fd) in enumerate(ovs):
        if b - a < 0.3:
            raise SystemExit(f"overlay {os.path.basename(p)}: shown {a:.2f}-{b:.2f} s, too short or backwards. "
                             "Check its from/to anchors against the timeline above")
        d = b - a
        ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.3f}", "-i", p]
        fin = f"fade=t=in:st=0:d={fd}:alpha=1," if fd and a > 0 else ""
        fout = f"fade=t=out:st={max(0.0, d - fd):.3f}:d={fd}:alpha=1," if fd and b < total - 0.05 else ""
        fc.append(f"[{n}:v]format=rgba,{fin}{fout}setpts=PTS-STARTPTS+{a:.3f}/TB[o{j}];[{last}][o{j}]overlay=eof_action=pass[ov{j}]")
        last, n = f"ov{j}", n + 1
    if events:
        ins += ["-f", "concat", "-safe", "0", "-i", capcat]
        fc.append(f"[{n}:v]fps={FPS},format=rgba,setpts=PTS-STARTPTS[cap];[{last}][cap]overlay=eof_action=pass[cv]")
        last, n = "cv", n + 1
    fc.append(f"[{last}]format=yuv420p[vout]")
    vid = os.path.join(work, "final_v.mp4")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[vout]", "-an", "-t", f"{total:.3f}",
         "-r", str(FPS), "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", vid])

    # 7. sound: -14 LUFS integrated with a peak limiter ---------------------------------------------------------------
    fin = os.path.join(work, "final.wav")
    gain = -14.0 - lufs(talk_a)
    for _ in range(3):
        run(["ffmpeg", "-v", "error", "-y", "-i", talk_a, "-af",
             f"volume={gain:.2f}dB,alimiter=limit=0.84:level=false,aresample=48000", "-t", f"{total:.3f}", fin])
        got = lufs(fin)
        if abs(got + 14.0) <= 0.3:
            break
        gain += -14.0 - got
    out = P(cfg["out"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", fin, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
         "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart", out])
    if events:
        open(os.path.splitext(out)[0] + ".srt", "w", encoding="utf-8").write("\n".join(srt))

    # 8. checks: each clip's stretch whisper-checked against its line; loudness of the clips ---------------------------
    print("\n Check: every line in the final video")
    levels, bad = [], 0
    for ci, c in enumerate(clips):
        mine = [g for g in segs if g["ci"] == ci]
        a = mine[0]["t"] + mine[0]["sw"]
        b = mine[-1]["t"] + (mine[-1]["b"] - mine[-1]["a"])
        piece = os.path.join(work, f"check{ci + 1:02d}.wav")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", out, "-ar", "16000", "-ac", "1", piece])
        heard = " ".join(w for w, _, _ in words.whisper_words(piece))
        score, missing = compare(c["line"], heard)
        icon = "✅" if score >= 0.9 and not missing else ("⚠️" if score >= 0.8 else "❌")
        bad += icon == "❌"
        lv = lufs(out, ss=a, t=max(0.5, b - a))
        levels.append(lv)
        extra = "" if icon == "✅" else f"  heard «{heard}»" + (f"  missing: {' '.join(missing)}" if missing else "")
        print(f"  {icon} L{ci + 1:<2} {score:.2f}  {lv:6.1f} LUFS{extra}")
    whole = lufs(out)
    spread = max(levels) - min(levels)
    print(f"\n LOUDNESS whole {whole:.1f} LUFS, lines {min(levels):.1f} to {max(levels):.1f} (spread {spread:.1f} LU"
          f"{', over 1 LU: check the loud and quiet lines' if spread > 1.0 else ''})")
    print(f" FINAL {out}  {total:.2f} s, {len(clips)} lines, {len(media)} cut-ins")
    json.dump({"total": round(total, 2), "lines": [round(ws[0][1], 2) if ws else None for ws in out_words]},
              open(os.path.join(work, "timeline.json"), "w", encoding="utf-8"))
    lo, hi = cfg.get("length", [40, 60])
    if total > hi:
        print(f" WARNING: {total:.1f} s is over {hi} s. Run trim.py {kit.rel(pod)}: it shortens problem and "
              "solution lines at a pause, with the clips you have. Never cut the spoken proof or the CTA, never speed up.")
    elif total < lo:
        print(f" WARNING: {total:.1f} s is under {lo} s: add a line to the education.")
    if bad:
        print(" WARNING: a line lost words in the edit (❌ above). Check that stretch before sending.")


if __name__ == "__main__":
    main(sys.argv[1])
