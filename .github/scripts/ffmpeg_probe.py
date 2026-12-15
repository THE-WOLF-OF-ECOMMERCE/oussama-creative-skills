#!/usr/bin/env python3
"""CI only: times each stage of the smoke test's compose on this runner, to find the one that crawls on some Windows
runners (6 frames in 180 s, 2026-12-15) but never on a Mac. Prints the CPU and one line per stage; never fails.

  python .github/scripts/ffmpeg_probe.py
  python .github/scripts/ffmpeg_probe.py --audio <the smoke test's work folder>
"""
import os
import platform
import subprocess
import sys
import tempfile
import time

W, H, D = 1080, 1920, 2.0
GRAD = f"gradients=s={W}x{H}:c0=0x1F5E43:c1=0x2E7D5B:x0=0:y0=0:x1={W}:y1={H}:d={D}:r=30:speed=0.01"
COLOR = f"color=c=0x1F5E43:s={W}x{H}:d={D}:r=30"
ZOOM = f"zoompan=z='1+0.0012*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30"
LOOK = "eq=contrast=1.05:saturation=1.08,noise=alls=4:allf=t"


def cpu():
    if sys.platform == "win32":
        r = subprocess.run(["powershell", "-NoProfile", "-Command",
                            "(Get-CimInstance Win32_Processor | Select-Object -First 1).Name; "
                            "(Get-CimInstance Win32_ComputerSystem).NumberOfLogicalProcessors"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        return " / ".join(r.stdout.split("\n")[:2]).strip()
    return platform.processor() or platform.machine()


def stage(name, args, timeout=60):
    t = time.time()
    try:
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, timeout=timeout)
        took = f"{time.time() - t:6.1f} s" + ("" if r.returncode == 0 else f"  exit {r.returncode}: {r.stderr[-160:]}")
    except subprocess.TimeoutExpired:
        took = f" > {timeout} s  (stuck)"
    print(f"  {name:44} {took}", flush=True)


def audio(work):
    """AAC on the smoke test's own voice files, several ways (the voice content stalled the encoder on the runner)."""
    tmp = tempfile.mkdtemp()
    wav, mp3 = os.path.join(work, "voice-14.wav"), os.path.join(work, "voice.mp3")
    print(f"CPU: {cpu()}\nAAC on the smoke test's voice ({work}):")
    out = lambda n: os.path.join(tmp, f"{n}.m4a")
    stage("A voice-14.wav, aac (the default coder)", ["-i", wav, "-c:a", "aac", "-b:a", "192k", out("a")], 30)
    stage("B voice-14.wav, aac -aac_coder fast", ["-i", wav, "-c:a", "aac", "-aac_coder", "fast", "-b:a", "192k",
                                                  out("b")], 30)
    stage("C voice-14.wav, aac -threads 1", ["-threads", "1", "-i", wav, "-c:a", "aac", "-b:a", "192k", out("c")], 30)
    stage("D voice.mp3 (Fish's file), aac", ["-i", mp3, "-c:a", "aac", "-b:a", "192k", out("d")], 30)
    stage("E voice-14.wav, aac at 128k", ["-i", wav, "-c:a", "aac", "-b:a", "128k", out("e")], 30)
    stage("F voice-14.wav, aac -aac_pns 0", ["-i", wav, "-c:a", "aac", "-aac_pns", "0", "-b:a", "192k", out("f")], 30)
    stage("G voice-14.wav to mp3 (libmp3lame)", ["-i", wav, "-c:a", "libmp3lame", "-b:a", "192k",
                                                os.path.join(tmp, "g.mp3")], 30)
    return 0


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--audio":
        return audio(sys.argv[2])
    tmp = tempfile.mkdtemp()
    png = os.path.join(tmp, "pill.png")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0xF4E7C3@0.0:s={W}x{H},format=rgba",
                    "-frames:v", "1", png], check=False)
    v = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(f"CPU: {cpu()}\n{v.stdout.splitlines()[0] if v.stdout else 'no ffmpeg'}\n{int(D * 30)} frames each:")
    null = ["-f", "null", "-"]
    stage("1 gradients", ["-f", "lavfi", "-i", GRAD, *null])
    stage("2 color + zoompan", ["-f", "lavfi", "-i", COLOR, "-vf", ZOOM, *null])
    stage("3 gradients + zoompan", ["-f", "lavfi", "-i", GRAD, "-vf", ZOOM, *null])
    stage("4 color + eq + noise", ["-f", "lavfi", "-i", COLOR, "-vf", LOOK, *null])
    stage("5 color + overlay of a still PNG", ["-f", "lavfi", "-i", COLOR, "-loop", "1", "-t", str(D), "-i", png,
                                              "-filter_complex", "[1:v]format=rgba,fade=in:st=0.25:d=0.25:alpha=1[o];"
                                              "[0:v][o]overlay=0:0:shortest=1", *null])
    stage("6 color + libx264 veryfast", ["-f", "lavfi", "-i", COLOR, "-c:v", "libx264", "-preset", "veryfast",
                                         "-pix_fmt", "yuv420p", os.path.join(tmp, "6.mp4")])
    stage("7 the whole video chain, to libx264", ["-f", "lavfi", "-i", GRAD, "-loop", "1", "-t", str(D), "-i", png,
                                                  "-filter_complex", f"[0:v]{ZOOM},{LOOK},format=yuv420p[bg];"
                                                  "[1:v]format=rgba,fade=in:st=0.25:d=0.25:alpha=1[o];"
                                                  "[bg][o]overlay=0:0:shortest=1,format=yuv420p[v]", "-map", "[v]",
                                                  "-c:v", "libx264", "-preset", "veryfast", os.path.join(tmp, "7.mp4")])
    # The smoke test's compose with a voice-like track: one pass (picture and sound together) against two passes
    wav = os.path.join(tmp, "track.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=220:d=3", "-af",
                    f"adelay=300|300,apad,atrim=0:{D + 2}", "-ar", "48000", wav], check=False)
    T = D + 2
    graph = (f"[0:v]{ZOOM},{LOOK},format=yuv420p[bg];[1:v]format=rgba,fade=in:st=0.25:d=0.25:alpha=1[o];"
             "[bg][o]overlay=0:0:shortest=1,format=yuv420p[v]")
    src = ["-f", "lavfi", "-i", GRAD.replace(f"d={D}", f"d={T}"), "-loop", "1", "-t", str(T), "-i", png]
    for k in range(3):
        stage(f"8.{k + 1} one pass: picture + sound", [*src, "-i", wav, "-filter_complex", graph, "-map", "[v]",
              "-map", "2:a", "-t", str(T), "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac",
              "-movflags", "+faststart", os.path.join(tmp, "8.mp4")], timeout=40)
    for k in range(3):
        stage(f"9.{k + 1} two passes: picture, then sound", [*src, "-filter_complex", graph, "-map", "[v]", "-an",
              "-t", str(T), "-c:v", "libx264", "-preset", "veryfast", os.path.join(tmp, "9v.mp4")], timeout=40)
        stage(f"    and the sound", ["-i", os.path.join(tmp, "9v.mp4"), "-i", wav, "-map", "0:v", "-map", "1:a",
              "-t", str(T), "-c:v", "copy", "-c:a", "aac", "-movflags", "+faststart", os.path.join(tmp, "9.mp4")],
              timeout=40)
    return 0


if __name__ == "__main__":
    sys.exit(main())
