"""build_clips.py: cut the shot list to the voice. Every shot starts on its anchor time and lasts until the next one
starts, so the edit lands on the narrator's words. Spends no Flow credits.

  python3 build_clips.py edu/v1/shots.json

shots.json (a path that isn't absolute is read from the shots.json's own folder):
{
  "voice": "voice.wav",             the tightened voice-over: its length sets the end
  "tail": 0.5,                      seconds after the last word (default 0.5)
  "out": "clips",                   where clip-01.mp4 ... go
  "shots": [
    {"at": 0.00, "src": "<flow-mcp output>/scene-01.jpeg", "move": "in"},   a still -> still2clip (in | out | up | down)
    {"at": 2.20, "src": "<flow-mcp output>/omni-03.mp4", "from": 0.4},      a video -> trimmed to the shot's length
    ...
  ]
}
It prints one line per shot, then the clip list (absolute paths, in order) for flow_assemble's `clips`: no trims
needed, every clip already has its length. A video shorter than its slot is slowed down (at most 1.6x longer), never
frozen. A slot that is still too long for its video comes out short: every shot after it would land early, so the
script ends with exit 1 and names the shot. Make that video longer, or split its slot with another shot.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "edit-kit"))
sys.path.insert(0, HERE)
import kit  # noqa: E402
from still2clip import still2clip  # noqa: E402

STILLS = (".png", ".jpg", ".jpeg", ".webp")
MAX_SLOW = 1.6


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout
    return float(out.strip())


def main(argv):
    kit.setup()
    if len(argv) != 1:
        print(__doc__)
        return 2
    base = os.path.dirname(os.path.abspath(argv[0]))
    at = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    with open(argv[0], encoding="utf-8") as f:
        cfg = json.load(f)
    shots = sorted(cfg["shots"], key=lambda s: s["at"])
    end = dur(at(cfg["voice"])) + cfg.get("tail", 0.5)
    folder = at(cfg["out"])
    os.makedirs(folder, exist_ok=True)
    clips, short = [], []
    for i, s in enumerate(shots):
        length = (shots[i + 1]["at"] if i + 1 < len(shots) else end) - s["at"]
        if length <= 0:
            print(f"❌ shot {i + 1} at {s['at']:.2f} s has no room: two shots share a time, or it starts after the end")
            return 1
        out = os.path.join(folder, f"clip-{i + 1:02d}.mp4")
        src = at(s["src"])
        if src.lower().endswith(STILLS):
            still2clip(src, length, out, s.get("move", "in"))
            note = s.get("move", "in")
        else:
            start = s.get("from", 0.0)
            have = dur(src) - start
            slow = max(1.0, length / have)
            if slow > MAX_SLOW:
                short.append(f"shot {i + 1}: {have:.1f} s of video for a {length:.1f} s slot")
                slow = MAX_SLOW
            vf = (f"setpts={slow:.4f}*PTS,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
                  f"fps=30,format=yuv420p")
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(start), "-i", src, "-t",
                            f"{length:.3f}", "-vf", vf, "-an", "-c:v", "libx264", "-crf", "18", out], check=True)
            note = f"video, {slow:.2f}x slower" if slow > 1 else "video"
        print(f"{i + 1:02d}  {s['at']:6.2f} s  {length:5.2f} s  {os.path.basename(src)}  ({note})")
        clips.append(os.path.abspath(out))
    print(json.dumps(clips, ensure_ascii=False))
    if short:
        for line in short:
            print(f"❌ {line}: it stays short even {MAX_SLOW}x slower, so every later shot lands early. Make the video "
                  "longer, or split the slot with another shot.")
        return 1
    print(f"✅ {len(clips)} clips, {end:.1f} s in all")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
