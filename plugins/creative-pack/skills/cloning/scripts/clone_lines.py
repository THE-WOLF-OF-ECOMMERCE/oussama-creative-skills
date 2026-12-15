"""Speak the solution lines in the original speaker's cloned voice, from the student's own voice provider (Fish Audio
or ElevenLabs, through the edit kit's voice.py), then check every line with whisper and print what it heard, so slips
(«اتغطي» for «اضغطي») are caught before editing.

Usage: python3 clone_lines.py <work_dir> [--only 4,5] [--variants 3]
       python3 clone_lines.py <work_dir> --forget      when the video is done: deletes the ElevenLabs clone
<work_dir> must hold: ref.mp3 (the speaker's clean speech, 10-40 s), ref.txt (its exact words), solution.txt (one line
per row). Writes sol-1.mp3 ... sol-N.mp3. With --variants K it writes sol-I-0..K-1.mp3 for the --only lines so you can
keep the cleanest one (copy it to sol-I.mp3).

Provider: CREATIVE_PACK_VOICE (fish or elevenlabs), else the key that is set (FISH_API_KEY, ELEVENLABS_API_KEY).
- Fish Audio: an instant clone from ref.mp3 and ref.txt with every line; nothing is stored at Fish. Model FISH_MODEL
  (default s2.1-pro-free, no API balance needed).
- ElevenLabs: an instant voice clone made once in the student's account (Starter plan or higher), remembered in
  <work_dir>/voice-clone.json and used for every line. It holds one of the account's voice slots: --forget deletes it.
Whisper model: WHISPER_MODEL, or flow-mcp's default models folder.
"""
import argparse, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows
import voice  # noqa: E402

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
    ap.add_argument("--forget", action="store_true", help="delete the ElevenLabs clone this folder made")
    a = ap.parse_args()
    w = a.work
    if a.forget:
        print("clone deleted" if voice.forget_clone(w) else "no clone remembered in this folder")
        return
    p = voice.need()
    if not os.path.isfile(WHISPER):
        sys.exit(f"Whisper model not found: {WHISPER}. Download it (see the pack README) or set WHISPER_MODEL.")
    with open(os.path.join(w, "ref.txt"), encoding="utf-8") as f:
        ref_text = f.read().strip()
    handle = voice.clone(p, os.path.join(w, "ref.mp3"), ref_text, w)
    print(f"voice: {voice.NAMES[p]} clone of ref.mp3")
    with open(os.path.join(w, "solution.txt"), encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]
    only = [int(x) for x in a.only.split(",") if x] or list(range(1, len(lines) + 1))
    for i in only:
        for k in range(a.variants):
            name = f"sol-{i}.mp3" if a.variants == 1 else f"sol-{i}-{k}.mp3"
            voice.speak_clone(lines[i - 1], handle, os.path.join(w, name))   # retries on its own
            print(f"{name}\n  wanted: {lines[i - 1]}\n  heard:  {heard(os.path.join(w, name))}")


if __name__ == "__main__":
    main()
