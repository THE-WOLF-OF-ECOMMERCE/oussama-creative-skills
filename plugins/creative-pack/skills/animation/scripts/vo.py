"""vo.py <story.json> [--only 3,7] [--variants 3] [--table]: the documentary narrator's lines with Fish Audio
(library voice, free model), each one checked with whisper, then a timing table against the edit.

  stories/s1/vo/line-NN.mp3        one file per narration line, in story order (the end card's line last)
  --variants 3 --only 4            line-04-0/1/2.mp3 to pick from: copy the clean one over line-04.mp3
  --table                          only the timing table (nothing is generated)

Key: FISH_API_KEY (environment). Voice: "narrator": {"voice": <Fish voice id>, "speed": 1.15} in story.json; the
default is the library voice «ناسيونال جيوغرافيك», a deep Standard Arabic documentary narrator.
"""
import argparse, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anilib import NARRATOR, compare, heard, line_path, lines, load_story, shot_len, speech_span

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
    voice, speed = nar.get("voice", NARRATOR), float(nar.get("speed", 1.15))
    os.makedirs(os.path.dirname(line_path(cfg, 1)), exist_ok=True)

    if not a.table:
        if not os.environ.get("FISH_API_KEY"):
            raise SystemExit("FISH_API_KEY is not set. Add your Fish Audio key (see the pack README), then restart Claude Code.")
        from fishaudio import FishAudio
        c = FishAudio()
        todo = [int(x) for x in a.only.split(",") if x] or [n for n, *_ in L]
        for n in todo:
            text = L[n - 1][3]
            for k in range(a.variants):
                p = line_path(cfg, n) if a.variants == 1 else line_path(cfg, n)[:-4] + f"-{k}.mp3"
                for attempt in range(3):
                    try:
                        open(p, "wb").write(c.tts.convert(text=text, reference_id=voice, model="s2.1-pro-free", speed=speed))
                        break
                    except Exception as e:   # Fish sometimes answers 502; retry
                        print(f"  line {n}: {type(e).__name__} {str(e)[:120]} (retrying)")
                else:
                    raise SystemExit(f"line {n}: Fish Audio failed three times")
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
    over = 0
    for k, (n, s, at, text) in enumerate(L):
        p = line_path(cfg, n)
        if not os.path.isfile(p):
            print(f" {n:2d}  (no file yet)")
            continue
        s0, s1 = speech_span(p)
        t0 = (starts[s["id"]] if s else t) + at
        nxt = L[k + 1] if k + 1 < len(L) else None
        t1 = ((starts[nxt[1]["id"]] if nxt[1] else t) + nxt[2]) if nxt else total
        flag = "  ❌ runs into the next line: move it, give the shot more \"use\", or shorten the line" if t0 + s1 - s0 > t1 - 0.1 else ""
        over += bool(flag)
        print(f" {n:2d}  {t0:6.2f}  {s1 - s0:5.2f}s  {t0 + s1 - s0:6.2f}  {t1:5.2f}   {s['id'] if s else 'end card'}{flag}")
    print(f"\n Estimated length {total:.1f} s. " + ("Every line fits." if not over else f"{over} line(s) overlap."))


if __name__ == "__main__":
    main()
