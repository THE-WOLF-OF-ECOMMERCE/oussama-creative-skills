"""Transcribe a creator video with whisper.cpp (Arabic, word timings), then print it as short timed lines so you can
pick part A: the strongest ~20 s.

Usage (from the product folder): python3 transcribe.py creatives/src/c1.mp4
Writes creatives/tx/c1w.json (whisper's word timings, used by prep_part_a.py) and creatives/tx/c1.txt (the lines below).
Each line: [start-end] text. A new line starts after a pause of 0.6 s or more, or after 14 words.
Whisper model: WHISPER_MODEL, or flow-mcp's default models folder.
"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

MODEL = os.environ.get("WHISPER_MODEL") or os.path.expanduser("~/.flow-mcp/models/ggml-large-v3-turbo-q5_0.bin")
HALLUCINATIONS = ("ترجمة", "نانسي", "اشتركوا", "القناة", "موسيقى")  # whisper's classic Arabic filler on silence


def main(src):
    if not os.path.isfile(MODEL):
        sys.exit(f"Whisper model not found: {MODEL}. Download it (see the pack README) or set WHISPER_MODEL.")
    name = os.path.splitext(os.path.basename(src))[0]
    tx = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(src))), "tx")
    os.makedirs(tx, exist_ok=True)
    wav = os.path.join(tempfile.mkdtemp(), "a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ar", "16000", "-ac", "1", wav], check=True)
    prefix = os.path.join(tx, name + "w")
    subprocess.run(["whisper-cli", "-m", MODEL, "-l", "ar", "-ml", "1", "-sow", "-oj", "-of", prefix, "-f", wav, "-np"],
                   check=True, capture_output=True)
    data = json.load(open(prefix + ".json", encoding="utf-8"))
    ws = [(s["text"].strip(), s["offsets"]["from"] / 1000, s["offsets"]["to"] / 1000)
          for s in data["transcription"] if s["text"].strip()]
    lines, cur = [], []
    for w in ws:
        if cur and (w[1] - cur[-1][2] >= 0.6 or len(cur) >= 14):
            lines.append(cur)
            cur = []
        cur.append(w)
    if cur:
        lines.append(cur)
    out = []
    for ln in lines:
        text = " ".join(w for w, _, _ in ln)
        flag = "  (whisper filler?)" if any(h in text for h in HALLUCINATIONS) else ""
        out.append(f"[{ln[0][1]:6.2f}-{ln[-1][2]:6.2f}] {text}{flag}")
    open(os.path.join(tx, name + ".txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))
    print(f"\n{len(ws)} words, {ws[-1][2] if ws else 0:.1f} s of speech -> {prefix}.json")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
