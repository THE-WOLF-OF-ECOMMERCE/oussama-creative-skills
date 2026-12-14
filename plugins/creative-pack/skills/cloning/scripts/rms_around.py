"""Print the audio level every 50 ms around cut points, to cut in the quiet dip between words.
Usage: python3 rms_around.py <video> <t1> [<t2> ...]   (each window = t-0.5 .. t+0.5 s)"""
import re, subprocess, sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

src = sys.argv[1]
for t in map(float, sys.argv[2:]):
    s = max(0.0, t - 0.5)
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(s), "-t", "1.0", "-i", src, "-af",
                          "asetnsamples=2205,astats=metadata=1:reset=1,ametadata=mode=print:key=lavfi.astats.Overall.RMS_level:file=-",
                          "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    res, cur = [], None
    for l in out.splitlines():
        m = re.search(r"pts_time:([0-9.]+)", l)
        if m:
            cur = float(m.group(1))
        m = re.search(r"RMS_level=(\S+)", l)
        if m and cur is not None:
            v = -99 if "inf" in m.group(1) else float(m.group(1))
            res.append(f"{s + cur:.2f}:{v:.0f}")
    print(f"around {t}: " + " ".join(res))
