"""Word timings for a clip with whisper.cpp, then aligned onto the known script words.

align(clip_path, script_line) -> [(word, start, end)] in clip time.
Whisper's own words are often spelled differently (dialect), so the script words are placed by
interpolating over whisper's character positions: robust when the counts differ.
"""
import json, os, subprocess, tempfile, re

# The whisper.cpp model. Set WHISPER_MODEL to its full path if it isn't in flow-mcp's default models folder.
MODEL = os.environ.get("WHISPER_MODEL") or os.path.expanduser("~/.flow-mcp/models/ggml-large-v3-turbo-q5_0.bin")
_cache = {}
HALLUCINATIONS = ("ترجمة", "نانسي", "اشتركوا", "القناة", "موسيقى")


def whisper_words(path):
    if path in _cache:
        return _cache[path]
    if not os.path.isfile(MODEL):
        raise SystemExit(f"Whisper model not found: {MODEL}\n"
                         "Download ggml-large-v3-turbo-q5_0.bin (see the pack README) or set WHISPER_MODEL to its path.")
    d = tempfile.mkdtemp()
    wav = os.path.join(d, "a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", "16000", "-ac", "1", wav], check=True)
    out = os.path.join(d, "w")
    subprocess.run(["whisper-cli", "-m", MODEL, "-l", "ar", "-ml", "1", "-sow", "-oj", "-of", out, "-f", wav, "-np"],
                   check=True, capture_output=True)
    data = json.load(open(out + ".json"))
    words = []
    for seg in data["transcription"]:
        t = seg["text"].strip()
        if not t or not re.search(r"\w", t):
            continue
        # whisper's classic Arabic hallucination on trailing silence ("ترجمة نانسي قنقر", "اشتركوا في القناة")
        if any(h in t for h in HALLUCINATIONS):
            break
        words.append((t, seg["offsets"]["from"] / 1000, seg["offsets"]["to"] / 1000))
    _cache[path] = words
    return words


def align(path, line, max_t=None, min_t=None):
    ww = whisper_words(path)
    if max_t is not None:  # ignore a repeated tail the model added after the line
        ww = [w for w in ww if w[1] < max_t]
    if min_t is not None:  # line starts mid-clip: keep words that end after min_t, never earlier than it
        ww = [(w, max(s, min_t), e) for w, s, e in ww if e > min_t + 0.1]
    script = [w for w in re.split(r"\s+", re.sub(r"[…:؟?!,،.]", " ", line).strip()) if w]
    if not ww:
        return [(w, 0, 0) for w in script]
    # cumulative character positions of whisper words -> times
    total = sum(len(w) for w, _, _ in ww)
    pts, acc = [], 0
    for w, s, e in ww:
        pts.append((acc / total, s))
        acc += len(w)
        pts.append((acc / total, e))

    def at(f):
        for (f0, t0), (f1, t1) in zip(pts, pts[1:]):
            if f0 <= f <= f1:
                return t0 if f1 == f0 else t0 + (t1 - t0) * (f - f0) / (f1 - f0)
        return pts[-1][1]

    stot = sum(len(w) for w in script)
    res, acc = [], 0
    for w in script:
        s = at(acc / stot)
        acc += len(w)
        res.append((w, s, at(acc / stot)))
    return res
