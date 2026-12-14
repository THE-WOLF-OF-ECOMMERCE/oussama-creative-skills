"""vad.py <wav16k> [...]: speech spans per clip from frame energy, relative to the clip's own noise floor (AI clips
carry room tone or road noise, so a fixed -38 dB silencedetect misses their pauses). The energy is measured on a
250-3800 Hz band-passed copy, which drops low rumble and keeps soft words («خمس», «تحت») above the threshold. Pure
Python + ffmpeg. From the Maral couple-skit ads (2026-12-03), where it replaced silencedetect.
Prints the speech spans and the pauses. Also importable: spans(path) -> [(start, end), ...] in seconds.
The band-passed copy is written next to the input as <name>-bp.wav.
"""
import sys, wave, array, math, os, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

HOP = 0.01  # 10 ms frames


def db_frames(path):
    w = wave.open(path)
    sr, ch = w.getframerate(), w.getnchannels()
    x = array.array('h', w.readframes(w.getnframes()))
    if ch > 1:
        x = x[::ch]
    n = int(sr * HOP)
    out = []
    for i in range(0, len(x) - n, n):
        fr = x[i:i + n]
        e = sum(v * v for v in fr[::2]) / (n // 2) + 1e-9
        out.append(10 * math.log10(e))
    return out


def bandpassed(path):
    out = path[:-4] + "-bp.wav"
    if not os.path.exists(out):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-af", "highpass=f=250,highpass=f=250,lowpass=f=3800", out],
                       check=True)
    return out


def spans(path, rise=10.0, merge=0.14, min_len=0.04, pad=0.03):
    d = db_frames(bandpassed(path))
    s = sorted(d)
    floor, peak = s[int(len(s) * 0.10)], s[int(len(s) * 0.98)]
    thr = min(floor + rise, peak - 12)
    on = [v > thr for v in d]
    segs, start = [], None
    for i, v in enumerate(on + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            segs.append([start * HOP, i * HOP]); start = None
    merged = []
    for a, b in segs:
        if merged and a - merged[-1][1] < merge:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    end = len(d) * HOP
    return [(round(max(0.0, a - pad), 2), round(min(end, b + pad), 2)) for a, b in merged if b - a >= min_len]


def drop_quiet(path, sp, margin=20.0, head=False):
    """Drop spans at the end (and with head=True at the start) whose peak is more than `margin` dB under the loudest
    span: breaths, lip noise and clicks. Omni's rooms are so quiet that these pass the noise-floor threshold. A word
    cut off at the clip's end is as loud as the voice, so it stays."""
    if len(sp) < 2:
        return sp
    fr = db_frames(bandpassed(path))
    top = lambda a, b: max(fr[int(a / HOP):max(int(a / HOP) + 1, int(b / HOP))] or [-120.0])
    voice = max(top(a, b) for a, b in sp)
    sp = list(sp)
    while len(sp) > 1 and top(*sp[-1]) < voice - margin:
        sp.pop()
    while head and len(sp) > 1 and top(*sp[0]) < voice - margin:
        sp.pop(0)
    return sp


if __name__ == "__main__":
    for p in sys.argv[1:]:
        sp = spans(p)
        gaps = [(round(sp[i][1], 2), round(sp[i + 1][0] - sp[i][1], 2)) for i in range(len(sp) - 1)]
        print(p.split('/')[-1], "speech", sp[0][0], "->", sp[-1][1], "| pauses>=0.25:", [g for g in gaps if g[1] >= 0.25])
