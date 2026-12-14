"""One tiny render that touches every tool the ad skills use, to prove the setup works end to end.

    python3 "${CLAUDE_SKILL_DIR}/scripts/smoke_test.py" [--dir setup-test]

1. builds the Swift renderers (edit-kit/build.sh)
2. draws an Arabic pill in Thmanyah Sans with lp2
3. speaks one short line with Fish Audio (FISH_API_KEY, the same free model as the cloning skill)
4. checks the line with whisper.cpp
5. composes a 9:16 1080x1920 clip with ffmpeg (push-in, faded overlay, voice at -14 LUFS, +faststart)
6. checks the result (size, streams, loudness, whisper on the final file)

Spends no Flow credits. Writes to <dir>/work and <dir>/out/smoke-test.mp4 in the current folder.
Never prints the key.
"""
import argparse, difflib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "shared", "edit-kit"))
sys.path.insert(0, KIT)
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

LINE = "هذا اختبار قصير، والصوت شغال تمام."
PILL = "الإعداد جاهز"
MODEL = "s2.1-pro-free"  # keep in step with skills/cloning/scripts/clone_lines.py


def ok(step, msg):
    print(f" ✅ {step:<10} {msg}", flush=True)


def fail(step, msg, fix=""):
    print(f" ❌ {step:<10} {msg}")
    if fix:
        print(f"    {'':<10} fix: {fix}")
    print("\n FAIL: fix this step, then run the test again.")
    sys.exit(1)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def lufs(path):
    err = run(["ffmpeg", "-nostats", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"]).stderr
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
    d = os.path.abspath(ap.parse_args().dir)
    work, out = os.path.join(d, "work"), os.path.join(d, "out")
    os.makedirs(work, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    print("\n Creative pack: smoke test (no Flow credits)\n")

    # 1. renderers
    r = run(["bash", os.path.join(KIT, "build.sh")])
    if r.returncode != 0:
        fail("renderers", (r.stderr.strip().splitlines() or ["build failed"])[-1], "run the setup check (doctor.sh) and fix Command Line Tools")
    lp2 = os.path.join(r.stdout.strip().splitlines()[-1], "lp2")
    ok("renderers", "built")

    # 2. overlay
    pill = os.path.join(work, "pill.png")
    spec = os.path.join(work, "pill.json")
    json.dump({"sections": [dict(out=pill, W=1080, H=1920, bg="#00000000", els=[
        dict(k="text", t=PILL, x=60, y=820, w=960, size=64, color="#1F5E43", bold=True, align="center",
             box="#F4E7C3", pad=34, radius=44, shadow=True)])]}, open(spec, "w", encoding="utf-8"), ensure_ascii=False)
    r = run([lp2, spec])
    if r.returncode != 0 or not os.path.isfile(pill):
        fail("overlay", "lp2 could not draw the pill: " + (r.stderr.strip()[-200:] or "no output"))
    ok("overlay", f"lp2 drew «{PILL}»")

    # 3. voice
    if not os.environ.get("FISH_API_KEY"):
        fail("voice", "FISH_API_KEY is not set in this window", "see the FISH_API_KEY line of the setup check")
    try:
        from fishaudio import FishAudio
    except ImportError:
        fail("voice", "the Fish Audio SDK is not installed", "python3 -m pip install --user fish-audio-sdk")
    voice = os.path.join(work, "voice.mp3")
    try:
        audio = FishAudio().tts.convert(text=LINE, model=MODEL)
    except Exception as e:  # the SDK's message names the problem (key, balance, model); it never holds the key
        msg = str(e).splitlines()[0][:160] if str(e) else type(e).__name__
        hint = "check the key at https://fish.audio/app/api-keys" if re.search(r"401|403|auth|key", msg, re.I) else \
               "tell Oussama: the free model's name may have changed" if re.search(r"model", msg, re.I) else ""
        fail("voice", f"Fish Audio refused: {msg}", hint)
    open(voice, "wb").write(audio)
    vd = duration(voice)
    ok("voice", f"Fish Audio spoke {vd:.1f} s (model {MODEL})")

    # 4. whisper on the line
    try:
        h = heard(voice)
    except SystemExit as e:
        fail("whisper", str(e).splitlines()[0])
    except Exception as e:
        fail("whisper", f"whisper-cli failed: {e}", "brew install whisper-cpp")
    score = difflib.SequenceMatcher(None, letters(LINE), letters(h)).ratio()
    if score < 0.6:
        fail("whisper", f"heard «{h}» ({score:.0%} match)", "play setup-test/work/voice.mp3: if the voice is fine, whisper's model may be damaged; download it again")
    ok("whisper", f"heard «{h}» ({score:.0%} match)")

    # 5. compose: gradient with a slow push-in, the pill faded in and out, the voice at -14 LUFS
    D = round(vd + 0.9, 2)
    # the voice track at -14 LUFS: gain, then a limiter that can eat some of it, so measure and correct (as remix.py does)
    track, gain = os.path.join(work, "voice-14.wav"), -14.0 - lufs(voice)
    for _ in range(4):
        r = run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-af",
                 f"adelay=300|300,apad,atrim=0:{D},volume={gain:.2f}dB,alimiter=limit=0.84:level=false", "-ar", "48000", track])
        if r.returncode != 0:
            fail("loudness", "ffmpeg could not build the voice track: " + r.stderr.strip()[-200:], "brew install ffmpeg")
        L = lufs(track)
        if abs(L + 14) <= 0.5:
            break
        gain += -14.0 - L
    final = os.path.join(out, "smoke-test.mp4")
    fc = (f"[0:v]zoompan=z='1+0.0012*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,"
          f"eq=contrast=1.05:saturation=1.08,noise=alls=4:allf=t,format=yuv420p[bg];"
          f"[1:v]format=rgba,fade=in:st=0.25:d=0.25:alpha=1,fade=out:st={D - 0.5:.2f}:d=0.25:alpha=1[ov];"
          f"[bg][ov]overlay=0:0:shortest=1,format=yuv420p[v]")
    r = run(["ffmpeg", "-v", "error", "-y",
             "-f", "lavfi", "-i", f"gradients=s=1080x1920:c0=0x1F5E43:c1=0x2E7D5B:x0=0:y0=0:x1=1080:y1=1920:d={D}:r=30:speed=0.01",
             "-loop", "1", "-t", str(D), "-i", pill, "-i", track,
             "-filter_complex", fc, "-map", "[v]", "-map", "2:a", "-t", str(D),
             "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
             "-movflags", "+faststart", final])
    if r.returncode != 0:
        fail("video", "ffmpeg could not compose the clip: " + r.stderr.strip()[-300:], "brew install ffmpeg")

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
    h2 = heard(final)
    if difflib.SequenceMatcher(None, letters(LINE), letters(h2)).ratio() < 0.6:
        fail("final", f"the voice is missing from the final clip (heard «{h2}»)")
    ok("final", "the voice made it into the clip")

    print(f"\n PASS: everything works. Watch it: {final}\n")


if __name__ == "__main__":
    main()
