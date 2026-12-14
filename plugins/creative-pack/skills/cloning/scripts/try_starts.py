"""Find the clean start of a part A piece. Whisper's word times run early (by ~0.1-0.15 s), so a piece cut on them can
open on the tail of the word before. This whispers a short clip from each candidate start and prints what it hears.

Usage: python3 try_starts.py <video> <from> <to> [step]      e.g.  try_starts.py creatives/src/c1.mp4 23.30 23.75 0.04
Keep the earliest start whose first word is the one you want. Whisper model: WHISPER_MODEL, or flow-mcp's default.
"""
import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

MODEL = os.environ.get("WHISPER_MODEL") or os.path.expanduser("~/.flow-mcp/models/ggml-large-v3-turbo-q5_0.bin")


def main(src, a, b, step=0.04):
    if not os.path.isfile(MODEL):
        sys.exit(f"Whisper model not found: {MODEL}. Download it (see the pack README) or set WHISPER_MODEL.")
    wav = os.path.join(tempfile.mkdtemp(), "s.wav")
    t = a
    while t <= b + 1e-6:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-t", "2.5", "-i", src, "-ar", "16000", "-ac", "1", wav],
                       check=True)
        heard = subprocess.run(["whisper-cli", "-m", MODEL, "-l", "ar", "-f", wav, "-np", "-nt"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        print(f"{t:6.2f}: {' '.join(heard.split())}")
        t += step


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    main(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]) if len(sys.argv) == 5 else 0.04)
