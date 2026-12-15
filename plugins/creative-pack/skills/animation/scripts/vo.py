"""vo.py <story.json> [--only 3,7] [--variants 3] [--table]: the narration in the voice the student chose (a voice from
their own Fish Audio or ElevenLabs account, or optionally a Gemini voice), each line checked with whisper, then a timing
table against the edit.

  stories/s1/vo/line-NN.mp3        one file per narration line, in story order (the end card's line last)
  --variants 3 --only 4            line-04-0/1/2.mp3 to pick from: copy the clean one over line-04.mp3
  --table                          only the timing table (nothing is generated)

Voice: "narrator": {"voice": <voice id>, "speed": 1.0} in story.json, the voice the student picked from voices.py's
suggestions: a Fish Audio id or "eleven:…", from the student's account (by key or MCP: through MCP the script lists
the lines in vo/voice-jobs.json and stops with exit 4; Claude makes them, then runs this again). A Gemini voice instead
(optional, key GEMINI_API_KEY):
"narrator": {"voice": "gemini:Achird", "style": "in Saudi Gulf Arabic, as a funny, warm storyteller"}; the style line
sets the dialect and the feeling. There is no default: the character's voice is the student's choice. The report gives
the voice's real pace in words a second: put it in "narrator": {"wps"} for plan.py.
"""
import argparse, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anilib import compare, heard, line_path, lines, load_story, shot_len, speech_span, word_count
from tts import is_gemini, make_lines, need_key

D = 0.3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--only", default="")
    ap.add_argument("--variants", type=int, default=1)
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    cfg = load_story(a.story)
    L = lines(cfg)
    if not L:
        raise SystemExit("no narration lines (\"say\" in the shots)")
    nar = cfg.get("narrator", {})
    voice, speed, style = nar.get("voice"), float(nar.get("speed", 1.0)), nar.get("style", "")
    if not voice and not a.table:
        raise SystemExit('No voice chosen: "narrator": {"voice": <id>} in story.json. Suggest 3-4 voices with voices.py, '
                         'let the student hear them and choose (SKILL.md step 3).')
    os.makedirs(os.path.dirname(line_path(cfg, 1)), exist_ok=True)

    if not a.table:
        need_key(voice)
        if is_gemini(voice) and not style:
            print('  ⚠️  no "style" for this Gemini voice: without one it reads in no particular dialect. Give it the '
                  'market\'s dialect and the feeling ("in Saudi Gulf Arabic, as a funny, warm storyteller").')
        todo = [int(x) for x in a.only.split(",") if x] or [n for n, *_ in L]
        jobs = [(L[n - 1][3], voice, line_path(cfg, n) if a.variants == 1 else line_path(cfg, n)[:-4] + f"-{k}.mp3", speed)
                for n in todo for k in range(a.variants)]
        make_lines(jobs, style)
        for text, _v, p, _s in jobs:
            h = heard(p)
            score, missing = compare(text, h)
            icon = "✅" if score >= 0.9 and not missing else ("⚠️" if score >= 0.8 else "❌")
            print(f" {icon} {os.path.basename(p)}  {score:.2f}\n    wanted: {text}\n    heard:  {h}"
                  + (f"\n    missing: {' '.join(missing)}" if missing else ""))

    # timing table: where each line starts in the edit, how long it speaks, and the room before the next line
    starts, t = {}, 0.0
    for i, s in enumerate(cfg["shots"]):
        starts[s["id"]] = t
        t += shot_len(s) - (D if i < len(cfg["shots"]) - 1 else 0)
    total = t + float(cfg.get("end", {}).get("dur", 3.0))
    print("\n  #  starts  speaks   ends   next   shot")
    over, spoken, nwords = 0, 0.0, 0
    for k, (n, s, at, text) in enumerate(L):
        p = line_path(cfg, n)
        if not os.path.isfile(p):
            print(f" {n:2d}  (no file yet)")
            continue
        s0, s1 = speech_span(p)
        spoken += s1 - s0
        nwords += word_count(text)
        t0 = (starts[s["id"]] if s else t) + at
        nxt = L[k + 1] if k + 1 < len(L) else None
        t1 = ((starts[nxt[1]["id"]] if nxt[1] else t) + nxt[2]) if nxt else total
        flag = "  ❌ runs into the next line: move it, give the shot more \"use\", or shorten the line" if t0 + s1 - s0 > t1 - 0.1 else ""
        over += bool(flag)
        print(f" {n:2d}  {t0:6.2f}  {s1 - s0:5.2f}s  {t0 + s1 - s0:6.2f}  {t1:5.2f}   {s['id'] if s else 'end card'}{flag}")
    print(f"\n Estimated length {total:.1f} s. " + ("Every line fits." if not over else f"{over} line(s) overlap."))
    if spoken:
        print(f" This voice speaks {nwords / spoken:.2f} words a second: \"narrator\": {{\"wps\": {nwords / spoken:.1f}}} "
              "makes plan.py's estimate match it.")


if __name__ == "__main__":
    main()
