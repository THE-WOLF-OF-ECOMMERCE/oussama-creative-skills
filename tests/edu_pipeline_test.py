#!/usr/bin/env python3
"""The educational-ad edit end to end, with flow-mcp's own flow_assemble, on a Mac or a Windows PC. Spends nothing.

The skill's edit is: build_clips.py (stills → clips cut to the voice), then flow-mcp's flow_assemble (clips + voice +
music, -14 LUFS), then captions.py (render.py's captions, the sound copied). flow_assemble encodes AAC with ffmpeg's
default coder, the one that hung on the Windows runner with some voice tracks (2026-12-15, see kit.AAC). This test runs
flow-mcp's real assemble() on each voice given, with a time limit, so a hang fails the run instead of stalling it.

  python3 tests/edu_pipeline_test.py --flow-mcp <flow-mcp folder, built> <voice> [<voice> ...]

Each voice must say the smoke test's line («هذا اختبار قصير، والصوت شغال تمام.»): captions.py times its captions on
those words. CI passes the smoke test's own voice and the voice of the run that stalled. Needs ffmpeg, Node.js, whisper
and its model, and the renderer (with CREATIVE_PACK_FONT on CI). Exit 0 when every check passes.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, "plugins", "creative-pack")
EDU = os.path.join(PACK, "skills", "educational-ad", "scripts")
sys.path.insert(0, os.path.join(PACK, "shared", "edit-kit"))
import kit  # noqa: E402

kit.setup()
PHRASES = ["هذا اختبار قصير", "والصوت شغال تمام"]
ASSEMBLE_LIMIT = 240   # seconds: a few on a Mac; the hang on 2026-12-15 never finished
failed = []

RUNNER = """import { readFileSync } from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
const [, , dist, opts] = process.argv;
const { assemble } = await import(pathToFileURL(join(dist, "assemble.js")).href);
const r = await assemble(JSON.parse(readFileSync(opts, "utf8")));
console.log("RESULT " + JSON.stringify(r));
"""


def check(ok, what):
    print(("PASS  " if ok else "FAIL  ") + what, flush=True)
    if not ok:
        failed.append(what)
    return ok


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], check=True)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height:"
                          "format=duration", "-of", "json", path], capture_output=True, text=True, encoding="utf-8",
                         errors="replace").stdout
    return json.loads(out)


def loudness(path):
    err = subprocess.run(["ffmpeg", "-nostdin", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True,
                         text=True, encoding="utf-8", errors="replace").stderr
    tail = err[err.rfind("Summary:"):]
    return float(tail.split("I:")[1].split("LUFS")[0])


def audio_md5(path):
    return subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-map", "0:a", "-c", "copy", "-f", "md5",
                           "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.strip()


def white(path, t, y, h=40, w=160):
    """The share of near-white pixels in a w x h box centred across the frame, top at y, at time t."""
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf",
                          f"crop={w}:{h}:{(1080 - w) // 2}:{y},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    return sum(1 for b in raw if b > 220) / max(len(raw), 1)


def kill_tree(p):
    if kit.WINDOWS:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
    else:
        p.kill()


def one(voice, dist, base, n, tag):
    name = f"voice {n} ({os.path.basename(voice)})"
    d = os.path.join(base, f"منتج {n}", "edu", "v1")
    os.makedirs(d)
    dur = float(probe(voice)["format"]["duration"])
    for i, colour in enumerate(("0x203040", "0x302020", "0x203020"), 1):   # dark stills: the white box shows
        ff("-f", "lavfi", "-i", f"color=c={colour}:s=720x1280", "-frames:v", "1", os.path.join(d, f"still-{i}.png"))
    third = round(dur / 3, 2)
    shots = {"voice": voice, "tail": 0.5, "out": "clips", "shots": [
        {"at": 0.0, "src": "still-1.png", "move": "in"}, {"at": third, "src": "still-2.png", "move": "out"},
        {"at": 2 * third, "src": "still-3.png", "move": "up"}]}
    with open(os.path.join(d, "shots.json"), "w", encoding="utf-8") as f:
        json.dump(shots, f, ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(EDU, "build_clips.py"), os.path.join(d, "shots.json")],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not check(r.returncode == 0, f"{name}: build_clips.py cuts 3 clips to the voice"):
        print(r.stdout[-800:], r.stderr[-800:])
        return
    clips = json.loads([ln for ln in r.stdout.splitlines() if ln.startswith("[")][0])
    music = os.path.join(d, "music.wav")
    ff("-f", "lavfi", "-i", "anoisesrc=color=pink:amplitude=0.2:duration=20", "-af", "lowpass=f=900", music)

    # flow_assemble, as the skill calls it (step 6)
    film_dir = os.path.join(d, "flow")
    opts = dict(dir=film_dir, clips=clips, voiceover=voice, music=music, music_volume=0.12, duck_music=True,
                music_curve=[{"at": 0, "volume": 0}, {"at": 0.5, "volume": 1}], loudness=-14, size="1080x1920",
                remove_watermark=True, clip_volume=0, output_name="test-edu-v1")
    with open(os.path.join(d, "assemble.json"), "w", encoding="utf-8") as f:
        json.dump(opts, f, ensure_ascii=False)
    runner = os.path.join(d, "assemble.mjs")
    with open(runner, "w", encoding="utf-8") as f:
        f.write(RUNNER)
    t0 = time.time()
    p = subprocess.Popen(["node", runner, dist, os.path.join(d, "assemble.json")], stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE)
    try:
        so, se = p.communicate(timeout=ASSEMBLE_LIMIT)
    except subprocess.TimeoutExpired:
        kill_tree(p)
        check(False, f"{name}: flow_assemble finished within {ASSEMBLE_LIMIT} s (it didn't: the AAC hang?)")
        return
    took = time.time() - t0
    so, se = so.decode("utf-8", "replace"), se.decode("utf-8", "replace")
    if not check(p.returncode == 0 and "RESULT " in so, f"{name}: flow_assemble ran (exit {p.returncode}, {took:.1f} s)"):
        print(se[-1500:], so[-500:])
        return
    film = json.loads(so.split("RESULT ", 1)[1])["output"]
    info = probe(film)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = [s["codec_name"] for s in info["streams"] if s["codec_type"] == "audio"]
    check((v["width"], v["height"]) == (1080, 1920) and a == ["aac"], f"{name}: the film is 1080x1920 with AAC sound")
    lufs = loudness(film)
    check(abs(lufs + 14) <= 1.0, f"{name}: the film at -14 LUFS ({lufs:.1f})")

    # captions.py, as the skill calls it (step 6)
    out = os.path.join(base, f"منتج {n}", "out", "test-edu-v1.mp4")
    cfg = {"film": film, "voice": voice, "phrases": PHRASES, "out": out}
    if tag:
        cfg["audience_tag"] = "لمرضى الركبة"
    with open(os.path.join(d, "captions.json"), "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False)
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONIOENCODING", "PYTHONUTF8")}
    env["PYTHONUTF8"] = "0"   # the student's PC as it is: no UTF-8 mode
    r = subprocess.run([sys.executable, os.path.join(EDU, "captions.py"), os.path.join(d, "captions.json")],
                       capture_output=True, env=env)
    said = r.stdout.decode("utf-8", "replace")
    if not check(r.returncode == 0 and "✅" in said, f"{name}: captions.py exit {r.returncode}"):
        print(said[-1500:], r.stderr.decode("utf-8", "replace")[-1500:])
        return
    check(all(ph in said for ph in PHRASES), f"{name}: captions.py prints the Arabic phrases exactly")
    check(audio_md5(out) == audio_md5(film), f"{name}: captions.py copies the film's sound (no second AAC encode)")
    with open(os.path.splitext(out)[0] + ".srt", encoding="utf-8") as f:
        srt = f.read()
    check(srt.count(" --> ") == 2 and PHRASES[1] in srt, f"{name}: the .srt has the 2 phrases")
    first = [ln for ln in said.splitlines() if PHRASES[0] in ln][0]
    a0, b0 = (float(x) for x in first.split("s")[0].split("-"))
    y = int(0.62 * 1920) - 20
    on = white(out, (a0 + b0) / 2, y)
    check(on > 0.3, f"{name}: a white caption box at 62% of the height ({on:.0%} white)")
    if a0 > 0.3:
        off = white(out, a0 - 0.25, y)
        check(off < 0.02, f"{name}: no caption before the first word ({off:.0%} white)")
    if tag:
        t_on = white(out, dur / 2, 500, h=40)
        check(t_on > 0.3, f"{name}: the audience tag is on ({t_on:.0%} white)")
    print(f"      flow_assemble {took:.1f} s; captions {a0:.2f}-{b0:.2f} s for «{PHRASES[0]}»", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--flow-mcp", required=True, help="a flow-mcp folder, built (dist/assemble.js)")
    ap.add_argument("--keep", help="keep the work files in this folder (to look at, or for CI to upload)")
    ap.add_argument("voices", nargs="+")
    a = ap.parse_args()
    dist = os.path.join(os.path.abspath(a.flow_mcp), "dist")
    if not os.path.isfile(os.path.join(dist, "assemble.js")):
        print(f"FAIL  flow-mcp isn't built: {dist}/assemble.js is missing (npm ci, npm run build)")
        return 1
    voices = [v for v in a.voices if os.path.isfile(v)]
    for v in a.voices:
        if v not in voices:
            print(f"SKIP  {v}: not there")
    if not voices:
        print("FAIL  no voice to test with")
        return 1
    base = os.path.abspath(a.keep) if a.keep else tempfile.mkdtemp()
    os.makedirs(base, exist_ok=True)
    try:
        for n, voice in enumerate(voices, 1):
            try:
                one(os.path.abspath(voice), dist, base, n, tag=(n == 1))
            except Exception as e:   # one broken case must not hide the others
                check(False, f"voice {n}: {type(e).__name__}: {e}")
    finally:
        if not a.keep:
            shutil.rmtree(base, ignore_errors=True)
    print(f"\n{len(failed)} failed" if failed else "\nall passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
