"""One tiny render that touches every tool the ad skills use, to prove the setup works end to end.

    python3 "${CLAUDE_SKILL_DIR}/scripts/smoke_test.py" [--dir setup-test] [--no-voice]

1. draws an Arabic pill in Thmanyah Sans with the overlay renderer (edit-kit/render.py: headless Chrome)
2. speaks one short line with the student's voice provider (Fish Audio or ElevenLabs, through edit-kit/voice.py), with
   Fish's free model s3-pro-free (a test, not an ad). Linked through an MCP server instead of a key, the test stops
   (exit 4) with the line for Claude to make with the server's tools; run it again once the line is saved.
   With no voice provider (a student who makes short-podcast ads only) or --no-voice, a test tone stands in.
3. checks the line with whisper.cpp
4. composes a 9:16 1080x1920 clip with ffmpeg (push-in, faded overlay, voice at -14 LUFS, +faststart)
5. checks the result (size, streams, loudness, whisper on the final file)

The same on a Mac and on Windows. Spends no Flow credits. Writes to <dir>/work and <dir>/out/smoke-test.mp4 in the
current folder. Never prints the key.
"""
import argparse, difflib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "shared", "edit-kit"))
sys.path.insert(0, KIT)
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

LINE = "هذا اختبار قصير، والصوت شغال تمام."
PILL = "الإعداد جاهز"


def ok(step, msg):
    print(f" ✅ {step:<10} {msg}", flush=True)


def fail(step, msg, fix=""):
    print(f" ❌ {step:<10} {msg}")
    if fix:
        print(f"    {'':<10} fix: {fix}")
    print("\n FAIL: fix this step, then run the test again.")
    sys.exit(1)


def run(cmd, timeout=300):
    """A tool's result. No stdin (a tool must never wait for keys), and a time limit, so a stuck tool fails the test
    with its name instead of hanging it."""
    try:
        return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                              stdin=subprocess.DEVNULL, timeout=timeout)
    except subprocess.TimeoutExpired as e:
        tail = lambda b: [l for l in (b.decode("utf-8", "replace") if isinstance(b, bytes) else b or "").splitlines()
                          if l.strip()][-8:]
        seen = [l for l in tail(e.stdout) if l.split("=")[0] in ("frame", "fps", "stream_0_0_q", "out_time", "speed")]
        seen = [l for l in ((e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else e.stdout or "")
                            .split("progress=")[-2:][0].splitlines()) if l.split("=")[0] in
                ("frame", "fps", "stream_0_0_q", "out_time", "dup_frames", "drop_frames", "speed")] or seen
        fail(os.path.basename(cmd[0]), f"didn't finish in {timeout} s: {' '.join(cmd[1:6])} …"
             + "".join(f"\n    {'':<10} {l}" for l in seen + tail(e.stderr)),
             "run the test again; if it stops at the same step, send Oussama these lines")


def lufs(path):
    err = run(["ffmpeg", "-nostdin", "-nostats", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"]).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])


def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout.strip())


def letters(s):
    s = re.sub(r"[\u064B-\u0652\u0640]", "", s)  # harakat, tatweel
    s = s.translate(str.maketrans("أإآةى", "اااهي"))
    return re.sub(r"[^\u0621-\u064A]", "", s)


def heard(path):
    import words
    return " ".join(w for w, _, _ in words.whisper_words(path))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="setup-test")
    ap.add_argument("--no-voice", action="store_true", help="a test tone instead of a voice line")
    args = ap.parse_args()
    d = os.path.abspath(args.dir)
    work, out = os.path.join(d, "work"), os.path.join(d, "out")
    os.makedirs(work, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    print("\n Creative pack: smoke test (no Flow credits)\n")

    # 1. overlay
    import render
    pill = os.path.join(work, "pill.png")
    try:
        render.layers({"sections": [dict(out=pill, W=1080, H=1920, bg="#00000000", els=[
            dict(k="text", t=PILL, x=60, y=820, w=960, size=64, color="#1F5E43", bold=True, align="center",
                 box="#F4E7C3", pad=34, radius=44, shadow=True)])]})
    except SystemExit as e:
        fail("overlay", str(e).splitlines()[0][:200], "run the setup check (doctor.py) and fix steps 4 and 5")
    if not os.path.isfile(pill) or os.path.getsize(pill) < 1000:
        fail("overlay", "the renderer wrote no pill", "run the setup check (doctor.py) and fix steps 4 and 5")
    ok("overlay", f"drew «{PILL}» in {render.find_font()['family']}")

    # 2. voice
    import voice as vk
    prov = None if args.no_voice else vk.provider()
    voice = os.path.join(work, "voice.mp3")
    if prov is None:
        r = run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=330:d=2.5", "-af", "volume=-12dB", voice])
        if r.returncode != 0:
            fail("voice", "ffmpeg could not make the test tone: " + r.stderr.strip()[-200:], "doctor.py, step 4")
        print(f" ➖ {'voice':<10} no voice provider: a test tone instead (short-podcast needs none)", flush=True)
    else:
        how = vk.via(prov)
        works, line = vk.check(prov) if how == "key" else vk.check_mcp(prov) if how == "mcp" else (False, "not linked")
        if works is False:
            fail("voice", f"{vk.NAMES[prov]}: {line}", "creative-setup, the voice step")
        try:   # the free model: this is a test, not an ad
            vk.speak(LINE, vk.default_voice(prov), voice, model=vk.FISH_FREE if prov == "fish" else None)
        except vk.Handoff:
            raise   # MCP: the line is listed for Claude to make; exit 4
        except SystemExit as e:   # voice.py's message names the problem (key, plan, model); it never holds the key
            fail("voice", str(e).splitlines()[0][:200], "tell Oussama if it names the model: the provider may have renamed it")
        ok("voice", f"{vk.NAMES[prov]} spoke {duration(voice):.1f} s" + (" (through MCP)" if how == "mcp" else ""))
    vd = duration(voice)

    # 3. whisper on the line
    try:
        h = heard(voice)
    except SystemExit as e:
        fail("whisper", str(e).splitlines()[0])
    except Exception as e:
        fail("whisper", f"whisper-cli failed: {e}", "doctor.py, step 4")
    if prov is None:
        ok("whisper", "whisper-cli ran with its model")
    else:
        score = difflib.SequenceMatcher(None, letters(LINE), letters(h)).ratio()
        if score < 0.6:
            fail("whisper", f"heard «{h}» ({score:.0%} match)", "play setup-test/work/voice.mp3: if the voice is fine, "
                 "whisper's model may be damaged; download it again (fetch.py model)")
        ok("whisper", f"heard «{h}» ({score:.0%} match)")

    # 5. compose: gradient with a slow push-in, the pill faded in and out, the voice at -14 LUFS
    D = round(vd + 0.9, 2)
    # the voice track at -14 LUFS: gain, then a limiter that can eat some of it, so measure and correct (as remix.py does)
    track, gain = os.path.join(work, "voice-14.wav"), -14.0 - lufs(voice)
    for _ in range(4):
        r = run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", voice, "-af",
                 f"adelay=300|300,apad,atrim=0:{D},volume={gain:.2f}dB,alimiter=limit=0.84:level=false", "-ar", "48000", track])
        if r.returncode != 0:
            fail("loudness", "ffmpeg could not build the voice track: " + r.stderr.strip()[-200:], "doctor.py, step 4")
        L = lufs(track)
        if abs(L + 14) <= 0.5:
            break
        gain += -14.0 - L
    final = os.path.join(out, "smoke-test.mp4")
    fc = (f"[0:v]zoompan=z='1+0.0012*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,"
          f"eq=contrast=1.05:saturation=1.08,noise=alls=4:allf=t,format=yuv420p[bg];"
          f"[1:v]format=rgba,fade=in:st=0.25:d=0.25:alpha=1,fade=out:st={D - 0.5:.2f}:d=0.25:alpha=1[ov];"
          f"[bg][ov]overlay=0:0:shortest=1,format=yuv420p[v]")
    # Two passes: the picture, then the sound. In one pass with the sound, ffmpeg 9.1 on a 2-core Windows runner
    # stalled at 0.3 s on most runs (2026-12-15), while the same picture alone took 3 s there.
    silent = os.path.join(work, "video.mp4")
    r = run(["ffmpeg", "-nostdin", "-v", "warning", "-progress", "pipe:1", "-stats_period", "2", "-y",
             "-f", "lavfi", "-i", f"gradients=s=1080x1920:c0=0x1F5E43:c1=0x2E7D5B:x0=0:y0=0:x1=1080:y1=1920:d={D}:r=30:speed=0.01",
             "-loop", "1", "-t", str(D), "-i", pill,
             "-filter_complex", fc, "-map", "[v]", "-an", "-t", str(D),
             "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", silent], timeout=180)
    if r.returncode != 0:
        fail("video", "ffmpeg could not compose the clip: " + r.stderr.strip()[-300:], "doctor.py, step 4")
    r = run(["ffmpeg", "-nostdin", "-v", "warning", "-progress", "pipe:1", "-stats_period", "2", "-y",
             "-i", silent, "-i", track, "-map", "0:v", "-map", "1:a", "-t", str(D), "-c:v", "copy",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", final], timeout=180)
    if r.returncode != 0:
        fail("video", "ffmpeg could not add the voice to the clip: " + r.stderr.strip()[-300:], "doctor.py, step 4")

    # 6. check the result
    p = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", final]).stdout or "{}")
    v = [s for s in p.get("streams", []) if s.get("codec_type") == "video"]
    a = [s for s in p.get("streams", []) if s.get("codec_type") == "audio"]
    if not v or (v[0]["width"], v[0]["height"]) != (1080, 1920) or not a:
        fail("video", "the clip is not 1080x1920 with sound")
    ok("video", f"1080x1920, {duration(final):.1f} s, {v[0]['codec_name']} + {a[0]['codec_name']}, +faststart")
    L = lufs(final)
    if abs(L + 14) > 1:
        fail("loudness", f"{L:.1f} LUFS (should be -14 ± 1)")
    ok("loudness", f"{L:.1f} LUFS")
    if prov is not None:
        h2 = heard(final)
        if difflib.SequenceMatcher(None, letters(LINE), letters(h2)).ratio() < 0.6:
            fail("final", f"the voice is missing from the final clip (heard «{h2}»)")
        ok("final", "the voice made it into the clip")

    print(f"\n PASS: everything works. Watch it: {final}\n")


if __name__ == "__main__":
    main()
