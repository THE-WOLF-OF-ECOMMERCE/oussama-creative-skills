"""captions.py: the ad's captions as the winning ads show them: short phrases, black text on a white box, lower-middle,
in Thmanyah Sans, drawn by the pack's renderer (render.py: the same on a Mac and on Windows). Optional: one audience
tag over the whole video, off by default. Spends nothing.

  python3 captions.py edu/v1/captions.json

captions.json (a path that isn't absolute is read from the captions.json's own folder):
{
  "film": "<flow-mcp output>/<product>-edu-v1/<product>-edu-v1.mp4",   the film flow_assemble made, 1080x1920
  "voice": "voice.wav",           the voice-over flow_assemble laid at 0:00: the caption times come from its words
  "phrases": ["أغلب الناس", "اللي يعانون من ألم الركبة", ...],   the whole script in order, 2-6 words a phrase
  "out": "../../out/<product>-edu-v1.mp4",
  "y": 0.62, "size": 52,          optional: the caption's centre (a share of the height) and its text size
  "audience_tag": "لمرضى الركبة"   optional, off by default: one tag over the whole video, or {"text": "...", "y": 500}
}
It writes the video (the picture re-encoded with the captions on it, the film's sound copied as it is: no new audio
encode) and an .srt next to it. Each phrase shows from its first word until the next phrase starts, and never more
than 0.5 s past its last word. A phrase over 26 letters is refused: it wouldn't fit on one line clear of TikTok's
buttons. Split it in two.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402

W, H = 1080, 1920
MAX_LETTERS = 26
HOLD = 0.5     # seconds a phrase stays after its last word, when the next one starts later
WHITE, BLACK = "#FFFFFF", "#000000"


def tokens(phrase):
    """The phrase's words, split as words.align splits the script, so the two counts always match."""
    return [w for w in re.split(r"\s+", re.sub(r"[…:؟?!,،.]", " ", phrase).strip()) if w]


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:"
                          "format=duration", "-of", "json", path], capture_output=True, text=True, encoding="utf-8",
                         errors="replace", check=True).stdout
    d = json.loads(out)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    num, den = (int(x) for x in v["r_frame_rate"].split("/"))
    return dict(w=v["width"], h=v["height"], fps=num / den, dur=float(d["format"]["duration"]),
                audio=any(s["codec_type"] == "audio" for s in d["streams"]))


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main(argv):
    kit.setup()
    if len(argv) != 1:
        print(__doc__)
        return 2
    import render   # the Arabic overlays, headless Chrome
    import words    # whisper's word times, placed on the script words
    base = os.path.dirname(os.path.abspath(argv[0]))
    at = lambda p: p if os.path.isabs(p) else os.path.normpath(os.path.join(base, p))
    with open(argv[0], encoding="utf-8") as f:
        cfg = json.load(f)
    film, voice, out = at(cfg["film"]), at(cfg["voice"]), at(cfg["out"])
    for p, what in ((film, "film"), (voice, "voice")):
        if not os.path.isfile(p):
            print(f"❌ {what} not found: {p}")
            return 1
    info = probe(film)
    if (info["w"], info["h"]) != (W, H):
        print(f"❌ the film is {info['w']}x{info['h']}: make it with flow_assemble's size \"1080x1920\"")
        return 1

    phrases = [(p, tokens(p)) for p in cfg["phrases"]]
    phrases = [(p, t) for p, t in phrases if t]
    long = [p for p, t in phrases if len("".join(t)) > MAX_LETTERS]
    if long:
        for p in long:
            print(f"❌ «{p}»: {len(''.join(tokens(p)))} letters, over {MAX_LETTERS}: split it into two phrases")
        return 1
    script = " ".join(" ".join(t) for _, t in phrases)
    timed = words.align(voice, script)
    if len(timed) != sum(len(t) for _, t in phrases) or not any(e for _, _, e in timed):
        print("❌ whisper heard no words in the voice: check voice.wav (it must be the voice flow_assemble laid)")
        return 1

    # one event per phrase: [start, end, words]
    events, k = [], 0
    for _, t in phrases:
        ws = timed[k:k + len(t)]
        k += len(t)
        events.append([ws[0][1], ws[-1][2] + HOLD, t])
    for i in range(len(events) - 1):
        events[i][1] = min(events[i][1], events[i + 1][0])
    events[-1][1] = min(events[-1][1], info["dur"])

    work = os.path.join(os.path.dirname(out), "work", os.path.splitext(os.path.basename(out))[0] + "-captions")
    os.makedirs(work, exist_ok=True)
    states = [dict(out=os.path.join(work, f"cap{i:03d}.png"), words=e[2], spoken=len(e[2])) for i, e in enumerate(events)]
    render.captions(dict(W=W, H=H, centerY=cfg.get("y", 0.62), size=cfg.get("size", 52), boxColor=WHITE,
                         spokenColor=BLACK, restColor=BLACK, states=states))
    blank = os.path.join(work, "blank.png")
    sections = [dict(out=blank, W=W, H=H, els=[])]
    tag = cfg.get("audience_tag")
    tag_png = None
    if tag:
        tag = {"text": tag} if isinstance(tag, str) else tag
        tag_png = os.path.join(work, "audience-tag.png")
        sections.append(dict(out=tag_png, W=W, H=H, els=[dict(
            k="text", t=tag["text"], x=140, y=tag.get("y", 500), w=800, size=34, color=BLACK, bold=True,
            align="center", box=WHITE, pad=16, radius=26, shadow=True)]))
    render.layers(dict(sections=sections))

    # the captions as one stream: each state for its time, the blank between, snapped to frames
    fps = info["fps"]
    snap = lambda x: round(x * fps) / fps
    lines, t = ["ffconcat version 1.0"], 0.0

    def put(path, d):
        lines.extend([f"file {kit.concat_path(path)}", f"duration {d:.4f}"])
    for st, (a, b, _) in zip(states, events):
        a, b = max(snap(a), t), snap(b)
        if b <= a:
            continue
        if a > t:
            put(blank, a - t)
        put(st["out"], b - a)
        t = b
    if info["dur"] > t:
        put(blank, info["dur"] - t)
    lines.append(f"file {kit.concat_path(blank)}")
    capcat = os.path.join(work, "captions.ffconcat")
    with open(capcat, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    ins = ["-i", film, "-f", "concat", "-safe", "0", "-i", capcat]
    fc = [f"[1:v]fps={fps:.6f},format=rgba,setpts=PTS-STARTPTS[cap];[0:v][cap]overlay=eof_action=pass[v1]"]
    last = "v1"
    if tag_png:
        ins += ["-loop", "1", "-t", f"{info['dur']:.3f}", "-i", tag_png]
        fc.append("[2:v]format=rgba,fade=in:st=0:d=0.3:alpha=1[tag];[v1][tag]overlay=eof_action=pass[v2]")
        last = "v2"
    fc.append(f"[{last}]format=yuv420p[v]")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]"]
    if info["audio"]:
        cmd += ["-map", "0:a", "-c:a", "copy"]
    cmd += ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-r", f"{fps:.6f}", "-t", f"{info['dur']:.3f}",
            "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)

    srt = os.path.splitext(out)[0] + ".srt"
    with open(srt, "w", encoding="utf-8") as f:
        for i, (a, b, ws) in enumerate(events, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{' '.join(ws)}\n\n")
    for a, b, ws in events:
        print(f"{a:6.2f}-{b:6.2f} s  {' '.join(ws)}")
    print(f"✅ {len(events)} captions{', audience tag' if tag_png else ''} → {kit.rel(out)} and {kit.rel(srt)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
