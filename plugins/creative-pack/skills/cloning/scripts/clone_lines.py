"""Speak the solution lines in the original speaker's cloned voice (Fish Audio instant clone, free model), then check
every line with whisper and print what it heard, so slips («اتغطي» for «اضغطي») are caught before editing.

Usage: python3 clone_lines.py <work_dir> [--only 4,5] [--variants 3]
<work_dir> must hold: ref.mp3 (the speaker's clean speech, 10-40 s), ref.txt (its exact words), solution.txt (one line
per row). Writes sol-1.mp3 ... sol-N.mp3. With --variants K it writes sol-I-0..K-1.mp3 for the --only lines so you can
keep the cleanest one (copy it to sol-I.mp3).
Key: the FISH_API_KEY environment variable. Model s2.1-pro-free works with no API balance; persistent voice models
need credit. Whisper model: WHISPER_MODEL, or flow-mcp's default models folder.
"""
import argparse, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows
from fishaudio import FishAudio
from fishaudio.types import ReferenceAudio

WHISPER = os.environ.get("WHISPER_MODEL") or os.path.expanduser("~/.flow-mcp/models/ggml-large-v3-turbo-q5_0.bin")


def heard(mp3):
    d = tempfile.mkdtemp()
    wav = os.path.join(d, "a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ar", "16000", "-ac", "1", wav], check=True)
    out = subprocess.run(["whisper-cli", "-m", WHISPER, "-l", "ar", "-f", wav, "-np", "-nt"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    return " ".join(out.split())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("--only", default="")
    ap.add_argument("--variants", type=int, default=1)
    a = ap.parse_args()
    if not os.environ.get("FISH_API_KEY"):
        sys.exit("FISH_API_KEY is not set. Add your Fish Audio key (see the pack README), then restart Claude Code.")
    if not os.path.isfile(WHISPER):
        sys.exit(f"Whisper model not found: {WHISPER}. Download it (see the pack README) or set WHISPER_MODEL.")
    c = FishAudio()
    w = a.work
    ref = ReferenceAudio(audio=open(os.path.join(w, "ref.mp3"), "rb").read(), text=open(os.path.join(w, "ref.txt"), encoding="utf-8").read().strip())
    lines = [l.strip() for l in open(os.path.join(w, "solution.txt"), encoding="utf-8") if l.strip()]
    only = [int(x) for x in a.only.split(",") if x] or list(range(1, len(lines) + 1))
    for i in only:
        for k in range(a.variants):
            name = f"sol-{i}.mp3" if a.variants == 1 else f"sol-{i}-{k}.mp3"
            for attempt in range(3):
                try:
                    audio = c.tts.convert(text=lines[i - 1], references=[ref], model="s2.1-pro-free")
                    open(os.path.join(w, name), "wb").write(audio)
                    break
                except Exception as e:  # Fish sometimes answers 502; retry
                    print(name, type(e).__name__, re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(e)))[:120])
            print(f"{name}\n  wanted: {lines[i - 1]}\n  heard:  {heard(os.path.join(w, name))}")


if __name__ == "__main__":
    main()
