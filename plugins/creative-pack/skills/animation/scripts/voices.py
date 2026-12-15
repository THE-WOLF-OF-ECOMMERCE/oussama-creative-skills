"""voices.py: help the student choose the character's voice before any line is made (SKILL.md step 3).

The voice is the student's choice: give them 3-4 concrete options (age, gender, tone, dialect) and let them hear each
one say the story's first line. A calm, flat first-person voice with no music was rejected as weak (Maral Gel,
2026-12-04): a voice that carries the character's feeling is the point of hearing them first.

  python3 voices.py list --gender male --age middle-aged --dialect saudi [--n 12]
      Arabic voices from the student's voice provider's library (Fish Audio or ElevenLabs: CREATIVE_PACK_VOICE, else
      the key that is set), most used first, filtered by their tags, title and description.
      Skip any voice named after a real person (a celebrity, a commentator, a politician, a TV character): pick
      generic ones («عامر», «سعودي»), never an impersonation.
      With GEMINI_API_KEY set, Gemini's prebuilt voices are listed too (gemini:<Name>), an option next to them.
  python3 voices.py hear stories/s1/story.json --ids <id>,<id>,gemini:Achird [--line 1] [--speed 1.0] [--style "…"]
      Each voice says line 1 of the story → stories/s1/vo/audition/<k>-<title>.mp3, whisper-checked, with its
      pace in words a second. A Gemini voice reads with --style (or the story's "narrator": {"style"}): the dialect and
      the feeling. Send the student the files and the table; write their choice into story.json as
      "narrator": {"voice": <id>, "speed": …, "wps": …} (plus "style" for a Gemini voice).

The student's own account, by key (FISH_API_KEY or ELEVENLABS_API_KEY, saved by creative-setup) or through the
provider's MCP server. Through MCP, list prints the search for Claude to run with the server's own search tool, and
hear lists the lines in vo/audition/voice-jobs.json for Claude to make (both exit 4). GEMINI_API_KEY for Gemini
voices, optional. ElevenLabs library voices need its Starter plan or higher.
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anilib import compare, folder, heard, lines, load_story, speech_span, word_count  # noqa: E402
from tts import GEMINI_VOICES, USED, gemini_key, gemini_name, is_gemini, make_lines, need_key, speak  # noqa: E402
import voice as voices_kit  # noqa: E402  (the edit kit's voice.py: Fish Audio or ElevenLabs)

DIALECTS = {   # what library voice tags, titles and accents say for each market (a voice may carry none: listen)
    "saudi": ["saudi", "سعود", "khaleeji", "gulf", "خليج", "najdi", "نجد"],
    "gulf": ["gulf", "khaleeji", "خليج", "saudi", "سعود", "emirati", "اماراتي", "kuwaiti", "كويت", "qatari", "قطر"],
    "egyptian": ["egypt", "مصر", "مصري"],
    "levantine": ["levantine", "syrian", "سوري", "lebanese", "لبنان", "jordan", "اردن", "palestin"],
    "iraqi": ["iraqi", "عراق"],
    "maghrebi": ["moroccan", "مغرب", "darija", "algerian", "جزائر", "tunisian", "تونس", "libyan"],
    "standard": ["formal", "fusha", "فصحى", "documentary", "narration"],
}


def cmd_list(a):
    p = voices_kit.provider()
    if p is None and not gemini_key():
        voices_kit.need()   # says how to link a voice provider
    mcp = p and voices_kit.via(voices_kit.need(p)) == "mcp"
    if p and not mcp:
        list_library(a, p)
    if gemini_key():
        list_gemini()
    if mcp:
        want = DIALECTS.get(a.dialect, [a.dialect.lower()]) if a.dialect else []
        print(f"\n  MCP: {voices_kit.NAMES[p]} is linked through Claude Code's MCP server \"{voices_kit.mcp_server(p)}\", "
              f"not a key: search its library with {voices_kit.TOOLS[p]['search']}.\n  Arabic voices"
              + (f", {a.gender}" if a.gender else "") + (f", {a.age}" if a.age else "")
              + (f", whose tags, title or description say one of: {', '.join(want)}" if want else "")
              + f"; most used first; up to {a.n}. Write ids as " + ("fish:<id>" if p == "fish" else "eleven:<id>")
              + ", then voices.py hear.")
    print("\n  Skip voices named after a real person. Pick 3-4 that fit the character (age, gender, tone, dialect) and "
          "run: voices.py hear <story.json> --ids …")
    if mcp:
        raise voices_kit.Handoff()   # exit 4: Claude has a search to run with the MCP server's tool


def list_gemini():
    print("\n  Gemini voices (optional, GEMINI_API_KEY): Google tags no gender or age, so hear them. Each one reads with a "
          "style line that sets the dialect and the feeling (--style).")
    for name, word in GEMINI_VOICES:
        print(f"  gemini:{name:16} {word:14} {USED.get(name, '')}")


def list_library(a, p):
    want = DIALECTS.get(a.dialect, [a.dialect.lower()]) if a.dialect else []
    found = voices_kit.library(p, a.gender, a.age, want, a.n)
    print(f"\n  {voices_kit.NAMES[p]} voices in Arabic, most used first:")
    print(f"  {'id':32}  {'title':22} {'age':12} {'tone':34} uses")
    for v in found:
        print(f"  {v['id']}  {v['title'][:22]:22} {v['age']:12} {v['tone'][:34]:34} {v['uses']}")
    if not found:
        print("  nothing matched: try without --age, or another --dialect")


def cmd_hear(a):
    cfg = load_story(a.story)
    L = lines(cfg)
    if not L:
        raise SystemExit("no narration lines in the story yet")
    text = L[a.line - 1][3]
    ids = [x.strip() for x in a.ids.split(",") if x.strip()]
    for vid in ids:
        need_key(vid)
    style = a.style or load_story(a.story).get("narrator", {}).get("style", "")
    out_dir = os.path.join(folder(cfg, "vo", "vo"), "audition")
    os.makedirs(out_dir, exist_ok=True)
    titles = {}
    for k, vid in enumerate(ids):
        title = "gemini-" + gemini_name(vid) if is_gemini(vid) else voices_kit.title(vid)
        safe = re.sub(r"[^\w؀-ۿ]+", "-", title).strip("-")[:24] or f"voice-{k + 1}"
        titles[vid] = (title, os.path.join(out_dir, f"{k + 1}-{safe}.mp3"))
    mcp = [(text, v, titles[v][1], a.speed) for v in ids
           if not is_gemini(v) and voices_kit.via(voices_kit.of(v)) == "mcp"]
    if mcp:
        make_lines(mcp)   # through MCP: one list for Claude (exit 4 until the lines are saved)
    print(f"\n  line {a.line}: {text}\n")
    print(f"  {'#':2} {'voice':22} {'score':5}  {'w/s':4}  file")
    if any(is_gemini(v) for v in ids) and not style:
        print('  ⚠️  no style for the Gemini voices: give one with --style ("in Saudi Gulf Arabic, as a funny, warm '
              'storyteller"), or they read in no particular dialect.\n')
    for k, vid in enumerate(ids):
        title, p = titles[vid]
        try:
            if not any(j[1] == vid for j in mcp):
                speak(text, vid, p, a.speed, style if is_gemini(vid) else "")
        except voices_kit.Handoff:
            raise
        except SystemExit as e:
            print(f"  {k + 1:2} {title[:22]:22} {e}")
            continue
        score, missing = compare(text, heard(p))
        s0, s1 = speech_span(p)
        wps = word_count(text) / max(0.1, s1 - s0)
        icon = "✅" if score >= 0.9 and not missing else ("⚠️" if score >= 0.8 else "❌")
        print(f"  {k + 1:2} {title[:22]:22} {icon}{score:.2f}  {wps:4.1f}  {p}" +
              (f"\n       missing: {' '.join(missing)}" if missing else ""))
    print("\n  Send the student these files with one line each (age, gender, tone, dialect) and let them choose. Then "
          "\"narrator\": {\"voice\": <id>, \"speed\": " + f"{a.speed}" + ", \"wps\": <its w/s>} in story.json"
          + (f", with \"style\": \"{style}\" for a Gemini voice." if style else "."))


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
    h.add_argument("--style", default="", help='Gemini voices: dialect and feeling, e.g. "in Saudi Gulf Arabic, as a warm storyteller"')
    a = ap.parse_args()
    cmd_list(a) if a.cmd == "list" else cmd_hear(a)


if __name__ == "__main__":
    main()
