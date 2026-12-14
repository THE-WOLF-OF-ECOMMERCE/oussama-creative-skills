"""Shared helpers for the short-podcast scripts: config and script loading, Arabic text matching, ffmpeg calls."""
import difflib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.normpath(os.path.join(HERE, ".."))
KIT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "shared", "edit-kit"))  # the plugin's shared edit kit
BEATS = ["hook", "problem", "solution", "recommend", "cta"]
MODEL = "Omni 1.2 Flash"  # Flow's label; check it in Flow when a generation fails on the model name


def run(cmd, quiet=True):
    r = subprocess.run(cmd, capture_output=quiet, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        if quiet:
            print((r.stderr or "")[-3000:], file=sys.stderr)
        raise SystemExit(f"command failed: {' '.join(str(c) for c in cmd[:6])} ...")
    return r


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).decode())


def lufs(p, ss=None, t=None):
    """Integrated loudness (LUFS) of a file, or of the stretch [ss, ss+t]."""
    cmd = ["ffmpeg", "-nostats", "-hide_banner"] + (["-ss", f"{ss:.3f}"] if ss else []) + (["-t", f"{t:.3f}"] if t else [])
    err = subprocess.run(cmd + ["-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    found = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(found[-1]) if found else -70.0


def load_pod(path):
    cfg = json.load(open(path, encoding="utf-8"))
    cfg["_dir"] = os.path.dirname(os.path.abspath(path))
    return cfg


def P(p):
    """Paths in pod.json are relative to the product folder (where the scripts are run), or absolute."""
    return os.path.abspath(os.path.expanduser(os.path.expandvars(p)))


def read_script(path):
    """script.txt: one clip per row, "beat | the exact line". Blank rows and rows starting with # are skipped."""
    rows = []
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "|" not in line:
            raise SystemExit(f"{path}:{n}: write each row as 'beat | line' (beats: {', '.join(BEATS)})")
        beat, text = (x.strip() for x in line.split("|", 1))
        if beat not in BEATS:
            raise SystemExit(f"{path}:{n}: unknown beat '{beat}' (use one of: {', '.join(BEATS)})")
        rows.append((beat, text))
    if not rows:
        raise SystemExit(f"{path}: no lines")
    return rows


def clip_path(clips_dir, i):
    """Avatar clip for script row i (1-based): scene-01.mp4, scene-02.mp4, ..."""
    return os.path.join(P(clips_dir), f"scene-{i:02d}.mp4")


def load_avatar(cfg):
    path = P(cfg["avatars"])
    cards = json.load(open(path, encoding="utf-8"))
    name = cfg["avatar"]
    if name not in cards:
        raise SystemExit(f"avatar '{name}' is not in {path} (there: {', '.join(cards)})")
    card = dict(cards[name])
    card["image"] = os.path.join(os.path.dirname(path), card["image"])
    if not os.path.isfile(card["image"]):
        raise SystemExit(f"avatar image missing: {card['image']}")
    for k in ("gender", "look", "outfit_and_seat", "scene", "light", "voice"):
        if not card.get(k):
            raise SystemExit(f"avatar '{name}' has no '{k}' in {path}")
    return name, card


# --- Arabic text matching -----------------------------------------------------------------------------------------
_HARAKAT = re.compile(r"[\u064B-\u0652\u0670\u0640]")


def norm(text):
    """Letters only, for comparing what was wanted with what whisper heard: no harakat or tatweel, one alef, ya, ha."""
    t = _HARAKAT.sub("", text)
    t = re.sub("[أإآٱ]", "ا", t).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    return re.sub(r"[^\w\s]", " ", t)


def norm_words(text):
    return norm(text).split()


def compare(wanted, heard):
    """(score 0-1, wanted words whisper didn't hear). The score compares letters, so dialect spellings cost little."""
    if KIT not in sys.path:
        sys.path.insert(0, KIT)
    from words import number_tokens   # «3000» heard for «ثلاثة آلاف» is the same number, not a lost word
    a, b = number_tokens(norm_words(wanted)), number_tokens(norm_words(heard))
    score = difflib.SequenceMatcher(None, "".join(a), "".join(b)).ratio()
    sm = difflib.SequenceMatcher(None, a, b)
    missing = [w for tag, i1, i2, _, _ in sm.get_opcodes() if tag in ("delete", "replace") for w in a[i1:i2]]
    return score, missing


def word_count(text):
    return len([w for w in re.split(r"\s+", re.sub(r"[…:؟?!,،.]", " ", text)) if w])
