"""pitch.py <wav16k> <t0-t1> ... : median voice pitch (Hz) per window. A man's voice in an avatar clip should stay under
about 165 Hz; Omni sometimes lifts it on a surprised or hurried line. Pure Python. Also importable: median_f0(wav, a, b).
"""
import statistics, sys, wave, array
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows


def _samples(path):
    w = wave.open(path)
    sr, ch = w.getframerate(), w.getnchannels()
    x = array.array('h', w.readframes(w.getnframes()))
    if ch > 1:
        x = x[::ch]
    return x[::2], sr // 2  # 8 kHz is enough for F0


def median_f0(path, a, b):
    x, sr = _samples(path)
    seg = x[int(a * sr):int(b * sr)]
    N, lo, hi = 400, sr // 400, sr // 70
    f0 = []
    for i in range(0, len(seg) - N - hi, 160):
        fr = seg[i:i + N]
        e = sum(v * v for v in fr)
        if e / N < 300 ** 2:
            continue
        best, bk = 0, 0
        for k in range(lo, hi):
            c = sum(fr[j] * seg[i + j + k] for j in range(0, N, 2))
            if c > best:
                best, bk = c, k
        if best > 0.3 * e / 2:
            f0.append(sr / bk)
    return statistics.median(f0) if f0 else None


if __name__ == "__main__":
    for span in sys.argv[2:]:
        a, b = map(float, span.split('-'))
        f = median_f0(sys.argv[1], a, b)
        print(span, f"{f:.0f} Hz" if f else "-")
