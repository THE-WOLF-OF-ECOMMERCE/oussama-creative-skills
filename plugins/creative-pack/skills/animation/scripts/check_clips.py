"""check_clips.py <story.json>: check every animation clip before the edit. Spends nothing.

For each shot with a clip (stories/s1/clips/<id>.mp4) it prints:
  - the length, and whether the "use" part fits inside it;
  - Omni's own hard cuts (a jump to another angle or room inside the clip): use one side, or split the shot there
    ("use": [[0.3, 3.4], [4.4, 7.4]]); the dissolve then reads as "a moment later";
  - speech: the clips are silent (the narrator tells the story), so whisper should hear nothing;
and writes a contact sheet per clip, work/check/<id>.jpg: 4 frames a second, the time on the file name order.
Look at every sheet: the same faces and outfits as the cast images (or the still), the prop in the right state, no text, no lips moving
as if talking, no warped hands, no extra people, adults who look adult.

Usage (from the product folder): python3 check_clips.py stories/s1/story.json
"""
import os, re, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anilib import clip_path, dur, folder, heard, load_story, run, uses


def cuts(path, thr=0.32):
    """Times (s) where the picture jumps: ffmpeg's scene score above thr."""
    err = subprocess.run(["ffmpeg", "-i", path, "-vf", f"select='gt(scene,{thr})',showinfo", "-an", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    return [float(x) for x in re.findall(r"pts_time:([\d.]+)", err)]


def main(story):
    cfg = load_story(story)
    work = os.path.join(folder(cfg, "work", "work"), "check")
    os.makedirs(work, exist_ok=True)
    bad = 0
    print(f"\n Clip check: {cfg['name']}\n")
    for s in cfg["shots"]:
        if s.get("card"):
            print(f" ➖ {s['id']:6s} product card (built in the edit)")
            continue
        p = clip_path(cfg, s)
        if not os.path.isfile(p):
            print(f" ❌ {s['id']:6s} no clip: {p}")
            bad += 1
            continue
        d = dur(p)
        notes, icon = [], "✅"
        for a, b in uses(s):
            if b > d + 0.05:
                notes.append(f"\"use\" ends at {b} s, the clip is {d:.2f} s")
                icon = "❌"
        jumps = [t for t in cuts(p) if 0.2 < t < d - 0.2]
        if jumps:
            notes.append("Omni cut at " + ", ".join(f"{t:.2f} s" for t in jumps) + ": use one side or split the shot there")
            icon = "⚠️" if icon == "✅" else icon
        wav = os.path.join(work, f"{s['id']}.wav")
        run(["ffmpeg", "-v", "error", "-y", "-i", p, "-ar", "16000", "-ac", "1", wav])
        h = heard(wav).strip()
        if len(h.split()) >= 2:
            notes.append(f"speech heard «{h[:60]}»: the clips are silent; check the lips don't move as if talking")
            icon = "⚠️" if icon == "✅" else icon
        n = max(1, int(d * 4))
        sheet = os.path.join(work, f"{s['id']}.jpg")
        run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", f"fps=4,scale=200:-2,tile=6x{(n + 5) // 6}",
             "-frames:v", "1", sheet])
        bad += icon == "❌"
        print(f" {icon} {s['id']:6s} {d:5.2f} s   " + ("; ".join(notes) if notes else "no cut, no speech"))
    print(f"\n Sheets: {work}/<id>.jpg (4 frames a second, left to right, top to bottom). Look at every one.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1])
