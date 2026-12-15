"""tts.py: one line of narration in the student's chosen voice. Used by vo.py and voices.py.

Voice sources (shared rules, "Where the voice comes from"):
- The student's voice provider, through the edit kit's voice.py: a Fish Audio voice (its id) or an ElevenLabs voice
  ("eleven:<id>"), linked by the student's API key or the provider's MCP server. CREATIVE_PACK_VOICE picks the
  provider. Through MCP, Claude makes the lines with the server's tools (make_lines lists them, exit 4).
- Gemini TTS prebuilt voices, optional: the voice is "gemini:<Name>" (gemini:Achird), key GEMINI_API_KEY. The sugar
  stories' voices came from Gemini (Achird, Sulafat, Gacrux, 2026-11-17), each with a style line that sets the dialect
  and the feeling: "narrator": {"voice": "gemini:Achird", "style": "in Saudi Gulf Arabic, as a funny, warm storyteller"}.

Keys come from the environment only, and are never printed.
"""
import base64, json, os, subprocess, sys, tempfile, time, urllib.error, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import voice as voices_kit  # noqa: E402

GEMINI_MODEL = os.environ.get("GEMINI_TTS_MODEL", "gemini-2.5-flash-preview-tts")
# Gemini's prebuilt voices and the one word Google gives each. Google tags no gender or age: hear them.
GEMINI_VOICES = [
    ("Zephyr", "bright"), ("Puck", "upbeat"), ("Charon", "informative"), ("Kore", "firm"), ("Fenrir", "excitable"),
    ("Leda", "youthful"), ("Orus", "firm"), ("Aoede", "breezy"), ("Callirrhoe", "easy-going"), ("Autonoe", "bright"),
    ("Enceladus", "breathy"), ("Iapetus", "clear"), ("Umbriel", "easy-going"), ("Algieba", "smooth"),
    ("Despina", "smooth"), ("Erinome", "clear"), ("Algenib", "gravelly"), ("Rasalgethi", "informative"),
    ("Laomedeia", "upbeat"), ("Achernar", "soft"), ("Alnilam", "firm"), ("Schedar", "even"), ("Gacrux", "mature"),
    ("Pulcherrima", "forward"), ("Achird", "friendly"), ("Zubenelgenubi", "casual"), ("Vindemiatrix", "gentle"),
    ("Sadachbia", "lively"), ("Sadaltager", "knowledgeable"), ("Sulafat", "warm"),
]
# What the sugar stories used (past-animations.md): a starting point, not a rule.
USED = {"Achird": "the hero of «أبو مشاري والأكل», «funny warm storyteller»",
        "Sulafat": "the daughter of «ثلاث ملاعق», «warm, brisk natural pace»",
        "Gacrux": "the wife of «يومه مع السكر», «worried loving wife»"}


def is_gemini(voice):
    return str(voice or "").lower().startswith("gemini:")


def gemini_name(voice):
    name = str(voice).split(":", 1)[1].strip()
    match = next((n for n, _ in GEMINI_VOICES if n.lower() == name.lower()), None)
    if not match:
        raise SystemExit(f'"{voice}": not a Gemini voice. voices.py list shows them (gemini:Achird, gemini:Sulafat…).')
    return match


def gemini_key():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    return key if len(key) >= 20 else ""


def need_key(voice):
    if is_gemini(voice):
        if not gemini_key():
            raise SystemExit("GEMINI_API_KEY is not set. It is optional: creative-setup shows how to add it, or choose a "
                             "voice from your voice provider instead.")
    else:
        voices_kit.need(voices_kit.of(voice))


def make_lines(jobs, style=""):
    """jobs: [(text, voice, out_mp3, speed)]. Gemini voices speak one by one; provider voices go to voice.py together,
    so a provider linked through MCP gets one list for Claude (exit 4 until the lines are saved)."""
    for text, voice, out, speed in jobs:
        if is_gemini(voice):
            speak(text, voice, out, speed, style)
    rest = [j for j in jobs if not is_gemini(j[1])]
    if rest:
        voices_kit.make_lines(rest)   # retries on its own


def speak(text, voice, out_mp3, speed=1.0, style=""):
    """Writes one line to out_mp3. Retries three times (Gemini answers 429 when busy; voice.py retries its own)."""
    last = None
    for attempt in range(3):
        try:
            if is_gemini(voice):
                _gemini(text, gemini_name(voice), out_mp3, speed, style)
            else:
                voices_kit.speak(text, voice, out_mp3, speed)   # retries on its own
            return
        except SystemExit:
            raise
        except Exception as e:
            last = e
            print(f"  {type(e).__name__} {str(e)[:120]} (retrying)")
            time.sleep(4 * (attempt + 1))
    raise SystemExit(f"the voice failed three times: {type(last).__name__} {str(last)[:160]}")


def _gemini(text, name, out_mp3, speed, style):
    # The style goes in front of the line, as flow-mcp's narrate tool sends it ("Say <style>: <line>").
    prompt = f"Say {style.strip()}: {text}" if style.strip() else text
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": name}}}}}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
        data=json.dumps(body).encode(), method="POST",
        headers={"content-type": "application/json", "x-goog-api-key": gemini_key()})   # in a header, never the URL
    try:
        r = json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")
        try:
            msg = json.loads(msg)["error"]["message"]
        except (ValueError, KeyError, TypeError):
            pass
        if e.code in (400, 401, 403):
            raise SystemExit(f"Gemini refused the request ({e.code}): {msg[:200]}")
        raise RuntimeError(f"Gemini {e.code}: {msg[:160]}")
    part = next((p for c in r.get("candidates", []) for p in c.get("content", {}).get("parts", [])
                 if p.get("inlineData", {}).get("data")), None)
    if not part:
        raise RuntimeError("Gemini returned no audio for this line")
    mime = part["inlineData"].get("mimeType", "")
    rate = mime.split("rate=")[1].split(";")[0] if "rate=" in mime else "24000"
    with tempfile.NamedTemporaryFile(suffix=".pcm", delete=False) as f:   # raw 16-bit PCM, mono
        f.write(base64.b64decode(part["inlineData"]["data"]))
        raw = f.name
    tempo = f",atempo={speed:.3f}" if abs(speed - 1.0) > 0.001 else ""   # Gemini has no speed setting
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", rate, "-ac", "1", "-i", raw,
                        "-af", f"highpass=f=60{tempo}", "-ar", "44100", "-ac", "1", "-b:a", "192k", out_mp3], check=True)
    finally:
        os.unlink(raw)
