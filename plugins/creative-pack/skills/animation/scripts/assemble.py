"""assemble.py <story.json>: the animation edit, from the Maral Gel animation builds (assemble.py, build_doc.py,
build_ep2.py, 2026-12-04).

  - every shot's "use" part (or parts, for a shot split at an Omni cut), graded with light grain, with a slow push-in
    or push-out that alternates shot by shot; 0.3 s dissolves between shots (picture and sound);
  - the product card: the student's product cut out (lift.swift) on a gradient, its words popping in one by one;
  - the end card: the product, its name, the COD line and the order button (cta.swift), dissolved in;
  - overlays in Thmanyah (the edit kit's render.py): the audience tag for the whole video, the hook banner, stickers and pills;
  - sound: the clips' own sound effects under everything, the narrator's lines placed on their shots, the added
    sound effects, and the music bed ducked under the narrator; the whole at -14 LUFS with a peak limiter.
Then it whisper-checks every narration line in the final video and prints the timeline and the loudness.

The sounds are picked without hearing them, so the student hears them first:
  python3 assemble.py stories/s1/story.json --mix   the first mix → <work>/mix-check.mp4, with every effect's time,
                                                    file and level, and the music, listed; it prints a sound key
  python3 assemble.py stories/s1/story.json         the final → out/. It runs only when story.json has
                                                    "sound_ok": "<that key>", set once the student approved the mix;
                                                    any later change to fx, music or levels needs a new mix
Usage (from the product folder): python3 assemble.py stories/s1/story.json [--mix]
"""
import argparse, hashlib, json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

import render  # noqa: E402  (the Arabic overlays: headless Chrome, the same on a Mac and on Windows)
import lift as cutout  # noqa: E402  (the product cut out of its photo)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anilib import (KIT, P, clip_path, compare, dur, folder, heard, line_path, lines, load_story, lufs, run,
                    speech_span, uses)

W, H, FPS = 1080, 1920, 30
D, D_CARD = 0.30, 0.35            # dissolve between shots, into the end card
ZOOM = 0.05                       # slow push per shot
GRADE = "eq=contrast=1.03:saturation=1.04,noise=alls=3:allf=t"
COLORS = dict(tag="#000000A6", hook="#D62839", hook_text="#FFFFFF", pill="#1E7A46", sticker="#FFFFFF",
              sticker_outline="#111111", card_top="#22313F", card_bottom="#0E151C", cod="#1E7A46")


def fresh(out, *srcs):
    return os.path.exists(out) and all(os.path.getmtime(out) >= os.path.getmtime(s) for s in srcs)


def zoom_vf(n, inward, grade):
    z = f"1+{ZOOM}*on/{n}" if inward else f"1+{ZOOM}-{ZOOM}*on/{n}"
    return (f"fps={FPS},scale=1620:2880:force_original_aspect_ratio=increase:flags=lanczos,crop=1620:2880,setsar=1,"
            f"zoompan=z='{z}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*0.42':d=1:s={W}x{H}:fps={FPS},{grade},format=yuv420p")


def sound_key(cfg):
    """A short fingerprint of every sound choice: the effects, the music and the levels the student approved."""
    keep = dict(fx=[[s["id"], s.get("fx", [])] for s in cfg["shots"]], end=cfg.get("end", {}).get("fx", []),
                music=cfg.get("music"), clip_sound_db=cfg.get("clip_sound_db", 0))
    return hashlib.sha1(json.dumps(keep, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:8]


def main(story, first_mix=False):
    cfg = load_story(story)
    if not cfg.get("music"):
        raise SystemExit("No music bed (\"music\" in story.json). An animation is never delivered without one: a "
                         "first-person voice with no music was rejected as flat (Maral Gel, 2026-12-04). Find one with "
                         "sounds.py --music (references/sound.md).")
    key = sound_key(cfg)
    if not first_mix and cfg.get("sound_ok") != key:
        raise SystemExit(("The sounds changed since the student approved them (fx, music or a level). " if cfg.get("sound_ok")
                          else "The student hasn't heard the sounds yet. ")
                         + "Make the first mix with --mix, send them the file and its sound list, and once they approve "
                         "the effects and the music, set \"sound_ok\" in story.json to the key it prints (SKILL.md step 11).")
    bare = [s["id"] for s in cfg["shots"] if not s.get("fx") and not s.get("card")]
    if bare:
        print(f"  note: no added sound effect on {', '.join(bare)}. Every beat gets one (references/sound.md); the "
              "clip's own sounds alone are quiet under the voice.")
    work = os.path.join(folder(cfg, "work", "work"), "edit")
    os.makedirs(work, exist_ok=True)
    col = {**COLORS, **cfg.get("colors", {})}
    grade = cfg.get("grade", GRADE)
    photo = P(cfg["product_photo"]) if cfg.get("product_photo") else None
    cut = os.path.join(work, "product-cutout.png")
    if photo:
        if not os.path.isfile(photo):
            raise SystemExit(f"product photo not found: {photo}")
        if not fresh(cut, photo) and cutout.lift(photo, cut) != 0:
            raise SystemExit("The product photo couldn't be cut out (the reason and the other ways are above). Give "
                             "\"product_photo\" a photo on a plain background, or a cutout PNG made with one of them.")

    secs = []   # lp2 sections, rendered in one call

    def png(name, els, bg="#00000000"):
        out = os.path.join(work, name + ".png")
        secs.append(dict(out=out, W=W, H=H, bg=bg, els=els))
        return out

    def card_bg():
        return [dict(k="rect", x=0, y=0, w=W, h=H, color=col["card_top"], grad=[col["card_top"], col["card_bottom"]])]

    # 1. segments: the shots' parts and the product card --------------------------------------------------------------
    segs = []   # dict(shot, video, audio (path or None), a, b, L)
    k = 0
    for s in cfg["shots"]:
        if s.get("card"):
            if not photo:
                raise SystemExit(f"{s['id']}: the product card needs \"product_photo\"")
            base = png(f"card-{s['id']}", card_bg() + [dict(k="img", path=cut, x=190, y=330, w=700, h=700, mode="contain",
                                                            shadow=True)])
            segs.append(dict(shot=s, card=base, audio=None, a=0.0, b=float(s["card"].get("dur", 4.5)), k=k))
            k += 1
            continue
        clip = clip_path(cfg, s)
        if not os.path.isfile(clip):
            raise SystemExit(f"missing clip for shot {s['id']}: {clip}")
        cd = dur(clip)
        for a, b in uses(s):
            if b > cd + 0.05:
                raise SystemExit(f"{s['id']}: \"use\" ends at {b} s, the clip is {cd:.2f} s")
            segs.append(dict(shot=s, clip=clip, a=a, b=min(b, cd), k=k))
            k += 1
    render.layers(_spec(work, secs))
    secs.clear()

    for g in segs:
        L = g["b"] - g["a"]
        g["L"] = L
        n = int(round(L * FPS)) + 1
        inward = g["k"] % 2 == 0
        out = os.path.join(work, f"seg{g['k']:02d}.mp4")
        if g.get("card"):
            run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{L:.3f}", "-i", g["card"],
                 "-vf", zoom_vf(n, inward, grade), "-t", f"{L:.3f}", "-c:v", "libx264", "-crf", "14", "-preset", "fast", out])
            g["video"], g["audio"] = out, None
            continue
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{g['a']:.3f}", "-t", f"{L:.3f}", "-i", g["clip"], "-an", "-vf",
             zoom_vf(n, inward, grade), "-t", f"{L:.3f}", "-c:v", "libx264", "-crf", "14", "-preset", "fast", out])
        g["video"] = out
        aud = os.path.join(work, f"seg{g['k']:02d}.wav")
        lv = lufs(g["clip"])
        gain = 0.0 if lv < -60 else max(-20.0, min(12.0, -26.0 - lv))   # every clip's own sound to about -26 LUFS
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{g['a']:.3f}", "-t", f"{L:.3f}", "-i", g["clip"], "-vn", "-af",
             f"volume={gain:.2f}dB,aresample=48000,apad=whole_dur={L:.3f}", "-ac", "2", "-ar", "48000", "-t", f"{L:.3f}", aud])
        g["audio"] = aud

    # 2. timeline -----------------------------------------------------------------------------------------------------
    t, start = 0.0, {}
    for i, g in enumerate(segs):
        g["t"] = t
        start.setdefault(g["shot"]["id"], t)
        t += g["L"] - D
    story_end = t + D
    end = cfg.get("end", {})
    card_len = float(end.get("dur", 3.0))
    total = story_end + card_len

    # 3. end card -----------------------------------------------------------------------------------------------------
    els = card_bg()
    if photo:
        els.append(dict(k="img", path=cut, x=240, y=330, w=600, h=620, mode="contain", shadow=True))
    els.append(dict(k="text", t=end.get("name", cfg.get("product_name", "")), x=90, y=990, w=900, size=84, color="#FFFFFF",
                    bold=True, align="center"))
    if end.get("cod", "الدفع عند الاستلام"):
        els.append(dict(k="text", t=end.get("cod", "الدفع عند الاستلام"), x=240, y=1120, w=600, size=44, color="#FFFFFF",
                        bold=True, align="center", box=col["cod"], pad=20, radius=34))
    end_png = png("end-card", els, bg=col["card_bottom"])

    # 4. overlays -----------------------------------------------------------------------------------------------------
    ovs = []   # (png, from, to, fade)
    tag = cfg.get("audience_tag")
    if tag:
        ovs.append((png("tag", [dict(k="text", t=tag, x=140, y=200, w=800, size=34, color="#FFFFFF", bold=True,
                                     align="center", box=col["tag"], pad=16, radius=26)]), 0.0, total, 0.25))
    for s in cfg["shots"]:
        s0 = start[s["id"]]
        for j, x in enumerate(s.get("text", [])):
            st = x.get("style", "sticker")
            name = f"text-{s['id']}-{j}"
            if st == "hook":
                el = dict(k="text", t=x["text"], x=70, y=x.get("y", 285), w=940, size=x.get("size", 62), color=col["hook_text"],
                          bold=True, align="center", box=col["hook"], pad=26, radius=22, shadow=True, lh=1.05)
            elif st == "pill":
                el = dict(k="text", t=x["text"], x=60, y=x.get("y", 1010), w=960, size=x.get("size", 48), color="#FFFFFF",
                          bold=True, align="center", box=col["pill"], pad=26, radius=36, shadow=True)
            else:
                el = dict(k="text", t=x["text"], x=60, y=x.get("y", 760), w=960, size=x.get("size", 78), color=col["sticker"],
                          bold=True, align="center", outline=col["sticker_outline"], ow=14, shadow=True)
            a = s0 + float(x.get("from", 0.0))
            b = s0 + float(x["to"]) if "to" in x else s0 + sum(g["L"] for g in segs if g["shot"] is s) - D / 2
            ovs.append((png(name, [el]), a, b, 0.2))
        if s.get("card"):
            words = s["card"].get("pills", [])
            gap = float(s["card"].get("gap", 1.0))
            last = s0 + float(s["card"].get("dur", 4.5)) - D / 2
            for j, w in enumerate(words):
                el = dict(k="text", t=w, x=190, y=1080 + j * 125, w=700, size=50, color="#FFFFFF", bold=True, align="center",
                          box=col["pill"], pad=20, radius=34, shadow=True)
                ovs.append((png(f"card-{s['id']}-pill{j}", [el]), s0 + 0.5 + j * gap, last, 0.15))
    if secs:
        render.layers(_spec(work, secs))
    icon = cut if photo else None
    if end.get("button", "اطلب الآن"):
        if not icon:
            icon = os.path.join(work, "cta-icon.png")
            render.layers(_spec(work, [dict(out=icon, W=200, H=200, bg="#00000000",
                                            els=[dict(k="icon", name="cart.fill", x=20, y=20, size=160, color=col["pill"])])]))
        render.cta(work, icon, end.get("name", cfg.get("product_name", "")), end.get("button", "اطلب الآن"),
                   end.get("pressed", "تم الطلب ✓"))
        t_cta = story_end - D_CARD + 0.4
        press = min(t_cta + 1.0, total - 0.6)
        ovs.append((os.path.join(work, "cta-0.png"), t_cta, press, 0.25))
        ovs.append((os.path.join(work, "cta-1.png"), press, total, 0.0))

    # 5. picture ------------------------------------------------------------------------------------------------------
    ins, fc = [], []
    for i, g in enumerate(segs):
        ins += ["-i", g["video"]]
        fc.append(f"[{i}:v]settb=1/{FPS * 1000},setpts=PTS-STARTPTS,format=yuv420p[v{i}]")
    cur, t = "[v0]", segs[0]["L"]
    for i in range(1, len(segs)):
        fc.append(f"{cur}[v{i}]xfade=transition=fade:duration={D}:offset={t - D:.3f}[x{i}]")
        cur, t = f"[x{i}]", t - D + segs[i]["L"]
    n = len(segs)
    clen = card_len + D_CARD
    nfr = int(round(clen * FPS))
    ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{clen:.3f}", "-i", end_png]
    fc.append(f"[{n}:v]{zoom_vf(nfr + 1, True, grade)},trim=end_frame={nfr},settb=1/{FPS * 1000},setpts=PTS-STARTPTS[cv]")
    fc.append(f"{cur}settb=1/{FPS * 1000}[sv];[sv][cv]xfade=transition=fade:duration={D_CARD}:offset={story_end - D_CARD:.3f}[base]")
    cur, n = "[base]", n + 1
    for j, (p, a, b, fd) in enumerate(ovs):
        if b - a < 0.3:
            raise SystemExit(f"overlay {os.path.basename(p)}: shown {a:.2f}-{b:.2f} s, too short or backwards")
        d = b - a
        ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.3f}", "-i", p]
        fin = f"fade=t=in:st=0:d={fd}:alpha=1," if fd and a > 0 else ""
        fout = f"fade=t=out:st={max(0.0, d - fd):.3f}:d={fd}:alpha=1," if fd and b < total - 0.05 else ""
        fc.append(f"[{n}:v]format=rgba,{fin}{fout}setpts=PTS-STARTPTS+{a:.3f}/TB[o{j}];{cur}[o{j}]overlay=eof_action=pass[ov{j}]")
        cur, n = f"[ov{j}]", n + 1
    fc.append(f"{cur}format=yuv420p[vout]")
    vid = os.path.join(work, "final_v.mp4")
    q = ["-crf", "23", "-preset", "veryfast"] if first_mix else ["-crf", "18", "-preset", "medium"]   # the mix is for listening
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[vout]", "-an", "-t", f"{total:.3f}",
         "-r", str(FPS), "-c:v", "libx264", *q, "-pix_fmt", "yuv420p", vid])

    # 6. sound --------------------------------------------------------------------------------------------------------
    ins, fc, n = [], [], 0
    bed = []
    for i, g in enumerate(segs):
        if g["audio"]:
            ins += ["-i", g["audio"]]
            fc.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo[s{i}]")
        else:
            ins += ["-f", "lavfi", "-t", f"{g['L']:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
            fc.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo[s{i}]")
        n += 1
    cur = "[s0]"
    for i in range(1, len(segs)):
        fc.append(f"{cur}[s{i}]acrossfade=d={D}:c1=tri:c2=tri[sx{i}]")
        cur = f"[sx{i}]"
    sfx_db = float(cfg.get("clip_sound_db", 0))
    fc.append(f"{cur}apad=whole_dur={total:.3f},atrim=0:{total:.3f},volume={sfx_db}dB,afade=t=out:st={story_end - 0.3:.3f}:d=0.6[bed]")
    mix = ["[bed]"]
    # narration: each line levelled to -16 LUFS and placed so its first word lands on its time
    L_ = lines(cfg)
    placed = []
    nar = []
    for num, s, at, text in L_:
        p = line_path(cfg, num)
        if not os.path.isfile(p):
            raise SystemExit(f"narration line {num} missing: {p} (run vo.py)")
        lead, tail = speech_span(p)
        t0 = (start[s["id"]] if s else story_end - D_CARD) + at
        lv = lufs(p)
        ins += ["-i", p]
        ms = max(0, int((t0 - lead) * 1000))
        fc.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={-16.0 - lv:.2f}dB,adelay={ms}|{ms}[n{num}]")
        nar.append(f"[n{num}]")
        placed.append((num, t0, t0 + tail - lead, text, s["id"] if s else "end card"))
        n += 1
    fc.append("".join(nar) + f"amix=inputs={len(nar)}:duration=longest:normalize=0,apad=whole_dur={total:.3f},atrim=0:{total:.3f},asplit=2[nar][key]")
    mix.append("[nar]")
    # added sound effects: (file, at seconds from the shot's start, from/len in the file, gain dB)
    fx_n = 0
    for s in cfg["shots"]:
        for x in s.get("fx", []):
            f = P(x["file"])
            if not os.path.isfile(f):
                raise SystemExit(f"{s['id']}: sound effect not found: {x['file']}")
            off, ln = float(x.get("from", 0.0)), float(x.get("len", min(2.0, dur(f))))
            ms = int((start[s["id"]] + float(x.get("at", 0.0))) * 1000)
            fo = min(0.4, ln / 2)
            ins += ["-i", f]
            fc.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={off:.3f}:{off + ln:.3f},asetpts=PTS-STARTPTS,"
                      f"afade=t=in:d=0.01,afade=t=out:st={ln - fo:.3f}:d={fo:.3f},volume={float(x.get('db', -8))}dB,"
                      f"adelay={ms}|{ms}[f{fx_n}]")
            mix.append(f"[f{fx_n}]")
            n += 1
            fx_n += 1
    for x in end.get("fx", []):
        f = P(x["file"])
        off, ln = float(x.get("from", 0.0)), float(x.get("len", min(2.0, dur(f))))
        ms = int((story_end - D_CARD + float(x.get("at", 0.0))) * 1000)
        ins += ["-i", f]
        fc.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={off:.3f}:{off + ln:.3f},asetpts=PTS-STARTPTS,"
                  f"afade=t=out:st={max(0.0, ln - 0.3):.3f}:d=0.3,volume={float(x.get('db', -8))}dB,adelay={ms}|{ms}[f{fx_n}]")
        mix.append(f"[f{fx_n}]")
        n += 1
        fx_n += 1
    # music bed, ducked under the narrator
    mu = cfg.get("music")
    if mu:
        f = P(mu["file"])
        if not os.path.isfile(f):
            raise SystemExit(f"music not found: {mu['file']}")
        lv = lufs(f)
        ins += ["-stream_loop", "-1", "-i", f]
        fc.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={float(mu.get('from', 0)):.3f}:"
                  f"{float(mu.get('from', 0)) + total:.3f},asetpts=PTS-STARTPTS,volume={-16.0 - lv + float(mu.get('db', -8)):.2f}dB,"
                  f"afade=t=in:d=0.5,afade=t=out:st={total - 1.2:.3f}:d=1.2[mraw];"
                  f"[mraw][key]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=450[mus]")
        mix.append("[mus]")
        n += 1
    else:
        fc.append("[key]anullsink")
        print("  WARNING: no music. Animation ads are never delivered without a music bed (shared rules).")
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:duration=first:normalize=0[aout]")
    raw = os.path.join(work, "mix.wav")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[aout]", "-t", f"{total:.3f}",
         "-ar", "48000", "-ac", "2", raw])
    fin = os.path.join(work, "final.wav")
    gain = -14.0 - lufs(raw)
    for _ in range(3):
        run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:level=false,aresample=48000",
             "-t", f"{total:.3f}", fin])
        got = lufs(fin)
        if abs(got + 14.0) <= 0.3:
            break
        gain += -14.0 - got
    if first_mix:
        out = os.path.join(folder(cfg, "work", "work"), "mix-check.mp4")
    else:
        out = P(cfg.get("out") or os.path.join("out", cfg["name"] + "-v1.mp4"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", fin, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
         "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart", out])

    # 7. timeline and checks -------------------------------------------------------------------------------------------
    print("\n Timeline")
    for g in segs:
        what = "product card" if g.get("card") else f"{os.path.basename(g['clip'])} {g['a']:.2f}-{g['b']:.2f}"
        print(f"  {g['t']:6.2f} s  {g['shot']['id']:6s} {g['shot']['beat']:9s} {what}")
    print(f"  {story_end - D_CARD:6.2f} s  end card")
    print("\n Check: every narration line in the final video")
    bad, levels = 0, []
    for num, t0, t1, text, sid in placed:
        piece = os.path.join(work, f"check{num:02d}.wav")
        a = max(0.0, t0 - 0.1)
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{t1 - a + 0.25:.3f}", "-i", out, "-ar", "16000", "-ac", "1", piece])
        h = heard(piece)
        score, missing = compare(text, h)
        icon = "✅" if score >= 0.9 and not missing else ("⚠️" if score >= 0.8 else "❌")
        bad += icon == "❌"
        lv = lufs(piece)
        levels.append(lv)
        extra = "" if icon == "✅" else f"  heard «{h}»" + (f"  missing: {' '.join(missing)}" if missing else "")
        print(f"  {icon} {num:2d} {t0:6.2f} s  {score:.2f}  {lv:6.1f} LUFS  {sid}{extra}")
    whole = lufs(out)
    spread = max(levels) - min(levels) if levels else 0
    print(f"\n LOUDNESS whole {whole:.1f} LUFS, narration {min(levels):.1f} to {max(levels):.1f} (spread {spread:.1f} LU"
          f"{', over 1 LU: check the loud and quiet lines' if spread > 1.0 else ''})")
    print(f" {'MIX' if first_mix else 'FINAL'} {out}  {total:.2f} s ({story_end:.2f} s of story + {card_len:.1f} s end card), {len(placed)} lines, "
          f"{fx_n} sound effects, music: {'yes' if mu else 'NO'}")
    if not 35 <= total <= 60:
        print(f" WARNING: {total:.1f} s is outside 35-60 s. Trim shots or lines; never speed the video up.")
    if bad:
        print(" WARNING: a narration line is not clear in the final mix (❌ above): lower the music or effects under it.")
    if first_mix:
        print("\n Sounds in this mix (for the student: times are in the video)")
        for s in cfg["shots"]:
            for x in s.get("fx", []):
                print(f"  {start[s['id']] + float(x.get('at', 0.0)):6.2f} s  {s['id']:6s} {os.path.basename(x['file']):28s} "
                      f"{float(x.get('db', -8)):+.0f} dB")
        for x in end.get("fx", []):
            print(f"  {story_end - D_CARD + float(x.get('at', 0.0)):6.2f} s  {'end':6s} {os.path.basename(x['file']):28s} "
                  f"{float(x.get('db', -8)):+.0f} dB")
        print(f"  music: {os.path.basename(mu['file'])}, {float(mu.get('db', -8)):+.0f} dB under the voice, ducked while it speaks")
        print(f"\n Send the mix to the student with the list above and wait: do the effects land on the right "
              f"moments, is any too loud or covering a word, does the music fit? Change what they say and make a new mix. "
              f"When they approve, set \"sound_ok\": \"{key}\" in story.json and run assemble.py again for the final.")


def _spec(work, secs):
    p = os.path.join(work, "overlays.json")
    json.dump({"sections": secs}, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return p


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--mix", action="store_true", help="the first mix, for the student to hear before the final")
    a = ap.parse_args()
    main(a.story, a.mix)
