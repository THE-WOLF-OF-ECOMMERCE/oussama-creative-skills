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
    data = json.load(open(out + ".json", encoding="utf-8"))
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


# --- numbers -------------------------------------------------------------------------------------------------------
# Whisper writes «3000» or «بي 12» where the script says «ثلاثة آلاف» or «بي اثنعش». A checker that compares words
# then reports words lost that were said. number_tokens() turns every number, in digits or in words (Standard or
# Gulf), into one token «#<value>»: «3000», «3,000» and «ثلاثه الاف» all become «#3000», and «4000» stays different.
_TENS = {"عشر": 20, "ثلاث": 30, "اربع": 40, "خمس": 50, "ست": 60, "سبع": 70, "ثمان": 80, "تسع": 90}
_NUMS = {"صفر": 0, "واحد": 1, "وحده": 1, "اثنين": 2, "اثنان": 2, "اثنا": 2, "ثنين": 2, "ثلاث": 3, "ثلاثه": 3,
         "اربع": 4, "اربعه": 4, "خمس": 5, "خمسه": 5, "ست": 6, "سته": 6, "سبع": 7, "سبعه": 7, "ثمان": 8, "ثماني": 8,
         "ثمانيه": 8, "ثمنيه": 8, "تسع": 9, "تسعه": 9, "عشر": 10, "عشره": 10,
         "احدعش": 11, "اثنعش": 12, "اطنعش": 12, "ثلطعش": 13, "ثلاثطعش": 13, "اربعطعش": 14, "خمسطعش": 15,
         "ستطعش": 16, "سطعش": 16, "سبعطعش": 17, "ثمنطعش": 18, "ثمانطعش": 18, "تسعطعش": 19,
         "ميه": 100, "مايه": 100, "مائه": 100, "مئه": 100, "ميتين": 200, "مئتين": 200, "مائتين": 200, "مئتان": 200}
_NUMS.update({b + end: v for b, v in _TENS.items() for end in ("ين", "ون")})
_NUMS.update({u + h: _NUMS[u] * 100 for u in ("ثلاث", "اربع", "خمس", "ست", "سبع", "ثمان", "تسع")
              for h in ("ميه", "مايه", "مائه", "مئه")})
_MULT = {"الف": 1000, "الاف": 1000, "الفين": 2000, "الفان": 2000, "مليون": 10 ** 6, "ملايين": 10 ** 6}


def _number_value(run):
    total, cur = 0, 0
    for w in run:
        if isinstance(w, int):
            cur += w
        elif w in ("الفين", "الفان"):
            total += 2000
        elif w in _MULT:
            total += (cur or 1) * _MULT[w]
            cur = 0
        elif _NUMS[w] == 100 and 0 < cur < 10:   # «ثلاث ميه»
            cur *= 100
        else:
            cur += _NUMS[w]
    return total + cur


def number_tokens(tokens):
    """Normalised tokens (no harakat, ا for أإآ, ه for ة) with each number turned into one «#<value>» token."""
    out, run, prev_digits = [], [], False

    def flush():
        if run:
            out.append(f"#{_number_value(run)}")
            run.clear()

    for t in tokens:
        bare = t[1:] if t.startswith("و") and (t[1:] in _NUMS or t[1:] in _MULT) else t   # «وعشرين»
        if t.isdigit():
            if prev_digits and len(t) == 3 and isinstance(run[-1], int):   # «3,000» split by the normaliser
                run[-1] = run[-1] * 1000 + int(t)
            else:
                run.append(int(t))
            prev_digits = True
            continue
        prev_digits = False
        if bare in _NUMS or bare in _MULT:   # «ثلاثه وعشرين» stays one number
            run.append(bare)
        else:
            flush()
            out.append(t)
    flush()
    return out
