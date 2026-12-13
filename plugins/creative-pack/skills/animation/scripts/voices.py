"""voices.py: help the student choose the character's voice before any line is made (SKILL.md step 3).

The voice is the student's choice: give them 3-4 concrete options (age, gender, tone, dialect) and let them hear each
one say the story's first line. A calm, flat first-person voice with no music was rejected as weak (Maral Gel,
2026-12-04): a voice that carries the character's feeling is the point of hearing them first.

  python3 voices.py list --gender male --age middle-aged --dialect saudi [--n 12]
      Fish Audio library voices in Arabic, most used first, filtered by their tags, title and description.
      Skip any voice named after a real person (a celebrity, a commentator, a politician, a TV character): pick
      generic ones («عامر», «سعودي»), never an impersonation.
  python3 voices.py hear stories/s1/story.json --ids <id>,<id>,<id> [--line 1] [--speed 1.0]
      Each voice says line 1 of the story (free model) → stories/s1/vo/audition/<k>-<title>.mp3, whisper-checked,
      with its pace in words a second. Send the student the files and the table; write their choice into story.json
      as "narrator": {"voice": <id>, "speed": …, "wps": …}.

Key: FISH_API_KEY (environment).
"""
import argparse, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anilib import compare, folder, heard, lines, load_story, speech_span, word_count  # noqa: E402

DIALECTS = {   # what Fish voice tags and titles say for each market (a voice may carry none: listen)
    "saudi": ["saudi", "سعود", "khaleeji", "gulf", "خليج", "najdi", "نجد"],
    "gulf": ["gulf", "khaleeji", "خليج", "saudi", "سعود", "emirati", "اماراتي", "kuwaiti", "كويت", "qatari", "قطر"],
    "egyptian": ["egypt", "مصر", "مصري"],
    "levantine": ["levantine", "syrian", "سوري", "lebanese", "لبنان", "jordan", "اردن", "palestin"],
    "iraqi": ["iraqi", "عراق"],
    "maghrebi": ["moroccan", "مغرب", "darija", "algerian", "جزائر", "tunisian", "تونس", "libyan"],
    "standard": ["formal", "fusha", "فصحى", "documentary", "narration"],
}


def client():
    if not os.environ.get("FISH_API_KEY"):
        raise SystemExit("FISH_API_KEY is not set. Add your Fish Audio key (see the pack README), then restart Claude Code.")
    from fishaudio import FishAudio
    return FishAudio()


def cmd_list(a):
    c = client()
    want = DIALECTS.get(a.dialect, [a.dialect.lower()]) if a.dialect else []
    found = 0
    print(f"\n  {'id':32}  {'title':22} {'age':12} {'tone':34} uses")
    for page in range(1, 7):
        r = c.voices.list(page_size=50, page_number=page, language="ar", sort_by="task_count")
        items = getattr(r, "items", r)
        if not items:
            break
        for v in items:
            tags = [t.lower() for t in v.tags]
            if a.gender and a.gender not in tags:
                continue
            if a.age and a.age not in tags:
                continue
            blob = " ".join([v.title, v.description, " ".join(v.tags)]).lower()
            if want and not any(w in blob for w in want):
                continue
            age = next((t for t in tags if t in ("young", "middle-aged", "old")), "-")
            tone = ", ".join(t for t in tags if t not in ("male", "female", "neutral", "young", "middle-aged", "old",
                                                           "arabic"))[:34]
            print(f"  {v.id}  {v.title.strip()[:22]:22} {age:12} {tone:34} {v.task_count}")
            found += 1
            if found >= a.n:
                break
        if found >= a.n:
            break
    if not found:
        print("  nothing matched: try without --age, or another --dialect")
    print("\n  Skip voices named after a real person. Pick 3-4 that fit the character (age, gender, tone, dialect) and "
          "run: voices.py hear <story.json> --ids …")


def cmd_hear(a):
    cfg = load_story(a.story)
    L = lines(cfg)
    if not L:
        raise SystemExit("no narration lines in the story yet")
    text = L[a.line - 1][3]
    c = client()
    out_dir = os.path.join(folder(cfg, "vo", "vo"), "audition")
    os.makedirs(out_dir, exist_ok=True)
    print(f"\n  line {a.line}: {text}\n")
    print(f"  {'#':2} {'voice':22} {'score':5}  {'w/s':4}  file")
    for k, vid in enumerate(x for x in a.ids.split(",") if x):
        try:
            title = c.voices.get(vid).title.strip()
        except Exception:
            title = vid[:8]
        safe = re.sub(r"[^\w؀-ۿ]+", "-", title).strip("-")[:24] or vid[:8]
        p = os.path.join(out_dir, f"{k + 1}-{safe}.mp3")
        for attempt in range(3):
            try:
                open(p, "wb").write(c.tts.convert(text=text, reference_id=vid, model="s2.1-pro-free", speed=a.speed))
                break
            except Exception as e:   # Fish sometimes answers 502; retry
                print(f"  {title}: {type(e).__name__} {str(e)[:100]} (retrying)")
        else:
            print(f"  {k + 1:2} {title[:22]:22} failed three times")
            continue
        score, missing = compare(text, heard(p))
        s0, s1 = speech_span(p)
        wps = word_count(text) / max(0.1, s1 - s0)
        icon = "✅" if score >= 0.9 and not missing else ("⚠️" if score >= 0.8 else "❌")
        print(f"  {k + 1:2} {title[:22]:22} {icon}{score:.2f}  {wps:4.1f}  {p}" +
              (f"\n       missing: {' '.join(missing)}" if missing else ""))
    print("\n  Send the student these files with one line each (age, gender, tone, dialect) and let them choose. Then "
          "\"narrator\": {\"voice\": <id>, \"speed\": " + f"{a.speed}" + ", \"wps\": <its w/s>} in story.json.")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    l_ = sub.add_parser("list")
    l_.add_argument("--gender", choices=["male", "female"])
    l_.add_argument("--age", choices=["young", "middle-aged", "old"])
    l_.add_argument("--dialect", help="saudi, gulf, egyptian, levantine, iraqi, maghrebi, standard, or any word")
    l_.add_argument("--n", type=int, default=12)
    h = sub.add_parser("hear")
    h.add_argument("story")
    h.add_argument("--ids", required=True)
    h.add_argument("--line", type=int, default=1)
    h.add_argument("--speed", type=float, default=1.0)
    a = ap.parse_args()
    cmd_list(a) if a.cmd == "list" else cmd_hear(a)


if __name__ == "__main__":
    main()
