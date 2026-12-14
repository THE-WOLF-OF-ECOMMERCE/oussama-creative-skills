"""Shared helpers for the animation scripts: story.json loading, paths, Arabic text checks, ffmpeg calls."""
import difflib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.normpath(os.path.join(HERE, ".."))
KIT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "shared", "edit-kit"))  # the plugin's shared edit kit
sys.path.insert(0, KIT)

MODEL = "Omni 1.2 Flash"   # Flow's label; check it in Flow when a generation fails on the model name
# Oussama's structure (2026-12-13): the problem in daily life → they try something and it fails → the story teaches
# what the problem is and why → the product, shown in use → life after. "product" was this skill's first name for the
# solution beat; old story.json files still load.
BEATS = ["hook", "problem", "attempt", "education", "solution", "after", "cta"]
BEAT_ALIASES = {"product": "solution"}
NATGEO = "4b06a9b39328408f95420f1ff675cd6d"   # Fish library «ناسيونال جيوغرافيك»: the documentary voice, only if chosen
WPS = 2.0   # words a second of a Fish narrator, measured on the Maral Gel lines (1.8-2.3); "narrator": {"wps"} overrides

# The character tells their own story («أنا»): the sugar stories (2026-11-17) and Oussama's spec. A line is first
# person when it has one of these (the check only looks for them, it doesn't parse Arabic).
FIRST_PERSON = ["أنا", "انا", "عندي", "فيني", "مثلي", "معي", "لي", "جربت", "جرّبت", "لقيت", "عرفت", "صرت", "كنت",
                "قلت", "حسيت", "شفت", "قريت", "أحس", "احس", "أقرأ", "اقرا", "أطلع", "اطلع", "أرجع", "ارجع", "أشرب",
                "اشرب", "أقدر", "اقدر", "نفسي", "يومي", "طاقتي", "خلصت", "تعبت", "بغيت", "أبوي", "ابوي", "زوجي",
                "رجلي", "عيالي", "بنتي"]
# Studies: only real ones (story.json "studies", each with its link), in soft words («دراسات بيّنت أن … يساعد»).
STUDY_WORDS = ["دراسة", "دراسات", "بحث", "أبحاث", "ابحاث", "علمياً", "علميا", "العلم", "تجارب", "الباحثين", "العلماء"]
HARD_PROOF = ["أثبت", "اثبت", "أثبتت", "اثبتت", "مثبت", "مُثبت", "ثبت علمياً", "ثبت علميا", "مؤكد", "يضمن", "100%",
              "مية بالمية", "١٠٠٪"]
# number words that would be an invented figure in a study line (a vitamin's name like «بي 12» is not one)
NUMBER_WORDS = ["عشر", "عشرين", "ثلاثين", "أربعين", "اربعين", "خمسين", "مية", "مئة", "مائة", "ألف", "الف", "آلاف",
                "الاف", "بالمية", "بالمئة", "%", "٪", "نص", "نصف", "ثلث", "ربع", "ضعف", "أضعاف", "اضعاف"]
VITAMIN_NAME = re.compile(r"(?:بي|ب|د|كيو)\s?(?:\d+|اثنعش|اثني عشر|إثنا عشر|تن|تِن|عشرة)")

CURE = ["يعالج", "تعالج", "يشفي", "تشفي", "شفاء", "المشكلة راحت", "راحت المشكلة", "حل نهائي", "من غير عملية",
        "مضمون", "نتيجة مضمونة", "يقضي على", "تقضي على", "العلاج متوفر", "علاج نهائي"]
# Flow refused a big-eyed, young-looking wife in a bedroom story as "harmful content related to minors" (Maral Gel,
# 2026-12-04). Adults are described as unmistakably adult; these words are kept out of every prompt.
YOUNG = ["young", "girl", "girls", "teen", "teenage", "child", "kid", "little girl", "little boy", "petite", "schoolgirl",
         "slim", "flushed", "skipping", "cute", "baby face"]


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


def lufs(p):
    err = subprocess.run(["ffmpeg", "-nostats", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    found = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(found[-1]) if found else -70.0


def P(p):
    """Paths in story.json are relative to the product folder (where the scripts are run), or absolute."""
    return os.path.abspath(os.path.expanduser(os.path.expandvars(p)))


def load_story(path):
    cfg = json.load(open(path, encoding="utf-8"))
    cfg["_path"] = os.path.abspath(path)
    cfg["_dir"] = os.path.dirname(os.path.abspath(path))
    for k in ("name", "shots"):
        if not cfg.get(k):
            raise SystemExit(f"{path}: needs \"{k}\" (see references/story-config.md)")
    ids = [s.get("id") for s in cfg["shots"]]
    if None in ids or len(set(ids)) != len(ids):
        raise SystemExit(f"{path}: every shot needs its own \"id\"")
    for s in cfg["shots"]:
        s["beat"] = BEAT_ALIASES.get(s.get("beat"), s.get("beat"))
        if s.get("beat") not in BEATS:
            raise SystemExit(f"{path}: shot {s['id']}: \"beat\" must be one of {', '.join(BEATS)}")
    return cfg


def folder(cfg, key, default):
    return P(cfg.get(key) or os.path.join(cfg["_dir"], default))


def still_path(cfg, shot):
    return os.path.join(folder(cfg, "stills", "stills"), f"{shot['id']}.jpeg")


def clip_path(cfg, shot):
    return os.path.join(folder(cfg, "clips", "clips"), f"{shot['id']}.mp4")


def lines(cfg):
    """Every narration line in story order: [(n, shot, at, text)], n from 1. The end card's line comes last."""
    out = []
    for s in cfg["shots"]:
        for x in s.get("say", []):
            out.append((len(out) + 1, s, float(x.get("at", 0.0)), x["text"]))
    end = cfg.get("end", {})
    if end.get("say"):
        out.append((len(out) + 1, None, float(end.get("say_at", 0.15)), end["say"]))
    return out


def line_path(cfg, n):
    return os.path.join(folder(cfg, "vo", "vo"), f"line-{n:02d}.mp3")


def uses(shot):
    """The parts of a clip the edit keeps: "use": [in, out] or [[in, out], [in, out]] (a shot split at an Omni cut)."""
    u = shot.get("use")
    d = float(shot.get("dur", 6))
    if not u:
        return [(0.3, d - 0.3)]
    if isinstance(u[0], (int, float)):
        return [(float(u[0]), float(u[1]))]
    return [(float(a), float(b)) for a, b in u]


def shot_len(shot):
    if shot.get("card"):
        return float(shot["card"].get("dur", 4.5))
    return sum(b - a for a, b in uses(shot))


# --- Arabic text ------------------------------------------------------------------------------------------------
_HARAKAT = re.compile(r"[\u064B-\u0652\u0670\u0640]")


def norm(text):
    t = _HARAKAT.sub("", text)
    t = re.sub("[أإآٱ]", "ا", t).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    return re.sub(r"[^\w\s]", " ", t)


def compare(wanted, heard):
    """(score 0-1, wanted words whisper didn't hear). Letters are compared, so spellings cost little."""
    from words import number_tokens   # «3000» heard for «ثلاثة آلاف» is the same number, not a lost word
    a, b = number_tokens(norm(wanted).split()), number_tokens(norm(heard).split())
    score = difflib.SequenceMatcher(None, "".join(a), "".join(b)).ratio()
    sm = difflib.SequenceMatcher(None, a, b)
    missing = [w for tag, i1, i2, _, _ in sm.get_opcodes() if tag in ("delete", "replace") for w in a[i1:i2]]
    return score, missing


def word_count(text):
    return len([w for w in re.split(r"\s+", re.sub(r"[…:؟?!,،.]", " ", text)) if w])


def has_any(text, words, whole=False):
    t = norm(text) if not whole else text.lower()
    hits = []
    for w in words:
        if whole:
            if re.search(r"\b" + re.escape(w.lower()) + r"\b", t):
                hits.append(w)
        elif norm(w).strip() in t:
            hits.append(w)
    return hits


def heard(path):
    """What whisper hears in a file (Arabic), as one line."""
    import words
    return " ".join(w for w, _s, _e in words.whisper_words(path))


def speech_span(p, floor_db=-40):
    """(first, last) second of sound above floor_db: the silence Fish leaves before and after a line."""
    out = subprocess.run(["ffmpeg", "-i", p, "-af", f"silencedetect=n={floor_db}dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    d, sil = dur(p), []
    for l in out.splitlines():
        if "silence_start" in l:
            sil.append([float(l.split("silence_start: ")[1]), d])
        elif "silence_end" in l and sil:
            sil[-1][1] = float(l.split("silence_end: ")[1].split()[0])
    s0 = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
    s1 = sil[-1][0] if sil and sil[-1][1] >= d - 0.05 and sil[-1][0] > s0 else d
    return s0, s1
