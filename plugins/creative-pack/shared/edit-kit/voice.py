#!/usr/bin/env python3
"""voice.py: the pack's voices, from the voice provider the student chose: Fish Audio or ElevenLabs.

Each student links their own account, one of two ways:
  an API key     FISH_API_KEY or ELEVENLABS_API_KEY (save_key.py saves it). The scripts make the lines themselves.
  an MCP server  the provider's hosted MCP server in Claude Code, signed in with the student's account in the browser
                 (Fish: fish-audio, https://api.fish.audio/mcp; ElevenLabs: elevenlabs, https://api.elevenlabs.io/v1/mcp).
                 Claude Code holds that sign-in, so the scripts can't use it: they list the lines in voice-jobs.json and
                 stop with exit 4; Claude makes them with the server's tools and saves each with `voice.py save`; the
                 script, run again, takes the saved lines and goes on.
One setting picks the provider: CREATIVE_PACK_VOICE=fish or elevenlabs (save_key.py sets it). Unset, the provider whose
key is set is used, else the one linked through MCP, Fish first. With both a key and an MCP server, the key is used.
Keys come from the environment only and are never printed.

Voice ids, as story.json and the scripts keep them:
  <Fish id> or fish:<id>         a Fish Audio voice
  eleven:<voice_id>              an ElevenLabs voice in the student's account (premade, cloned or added)
  eleven:<owner_id>/<voice_id>   an ElevenLabs Voice Library voice; added to the account the first time it speaks
  gemini:<Name>                  Gemini's prebuilt voices: the animation skill's optional extra (its tts.py)

  python3 voice.py check                  each provider, by key or MCP: does it answer, what does the plan allow?
                                          (free calls) exit 0 when at least one provider works
  python3 voice.py which                  the provider the pack will use, and how it's linked
  python3 voice.py save <link|file> <out.mp3> [--speed S]   MCP: saves a line Claude made with the server's tools
  python3 voice.py upload <upload-url> <file>               MCP: sends a local file to an upload link a tool gave

From Python: provider(), via(p), need(), check(p), speak(text, voice, out_mp3, speed), make_lines(jobs),
clone(p, ref_mp3, ref_text, cache_dir), speak_clone(text, handle, out_mp3), forget_clone(cache_dir),
library(p, gender, age, words, n), default_voice(p), mcp_server(p), mcp_status(name).

Models. Fish: ads use the paid model FISH_MODEL (default s3-pro, the one Fish recommends: a paid plan or API credit).
The free model s3-pro-free (FISH_FREE) is for the setup test only: Fish licenses ads to paid users, and the free model
has no uptime guarantee. The approved ads were made with s2.1-pro-free, which Fish replaced with s3-pro-free.
ElevenLabs: ELEVENLABS_MODEL (default eleven_v4, which ElevenLabs recommends for quality and which speaks Arabic).
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402

PROVIDERS = ("fish", "elevenlabs")
NAMES = {"fish": "Fish Audio", "elevenlabs": "ElevenLabs"}
KEYS = {"fish": "FISH_API_KEY", "elevenlabs": "ELEVENLABS_API_KEY"}
FISH_PAID = "s3-pro"         # what ads use: $15 per million bytes of text, a few cents an ad (docs.fish.audio pricing)
FISH_FREE = "s3-pro-free"    # the same model at $0 under fair-use limits: the setup test, never an ad
FISH_MODEL = os.environ.get("FISH_MODEL", "").strip() or FISH_PAID
ELEVEN_MODEL = os.environ.get("ELEVENLABS_MODEL", "eleven_v4")
ELEVEN_API = "https://api.elevenlabs.io"
ADDED = os.path.join(kit.CACHE, "elevenlabs-added.json")   # library voices already added to the account

# The providers' hosted MCP servers (OAuth sign-in in the browser, no key), as their docs give them (2026-12-15).
MCP = {"fish": ("fish-audio", "https://api.fish.audio/mcp"),
       "elevenlabs": ("elevenlabs", "https://api.elevenlabs.io/v1/mcp")}
# The tools Claude uses on each server. Fish lists its tools in docs.fish.audio/overview/mcp/tools; ElevenLabs gives no
# names in its docs, so Claude reads them from the server.
TOOLS = {
    "fish": dict(tts="text_to_speech (a long line answers with a task id: then get_speech)",
                 search="search_voices", clone="create_voice_clone (a local file goes up first: get_upload_url, then "
                 "voice.py upload)", plan="get_credit_balance"),
    "elevenlabs": dict(tts="its text-to-speech tool", search="its voice search tool",
                       clone="its voice clone tool, if it has one (without one, cloning needs the API key way)",
                       plan="its account or credits tool"),
}
JOBS = "voice-jobs.json"
HANDOFF = 4   # exit code: Claude has lines to make with the MCP server's tools

# What each provider's terms say about ads, checked 2026-12-15 on their own pages (creative-setup repeats it).
TERMS = {
    "fish": "Ads need a paid Fish Audio plan or API credit you topped up: Fish licenses commercial use to users of its "
            "paid services only, and free-plan output is for personal, non-commercial use (fish.audio/terms, "
            "fish.audio/pricing FAQ). The free model s3-pro-free is for tests; the pack's ads use s3-pro.",
    "elevenlabs": "ElevenLabs' Free plan is non-commercial only. Ads need Starter or higher, which adds the commercial "
                  "licence and instant voice cloning; Voice Library voices don't work through the API on Free "
                  "(elevenlabs.io/terms-of-use 1(c), elevenlabs.io/pricing).",
}


# What to do when the plan doesn't allow ads (doctor's fix line).
PLAN_FIX = {"fish": "Take a paid Fish Audio plan or top up API credit in your fish.audio account (fish.audio/pricing), "
                    "then run the check again.",
            "elevenlabs": "Take ElevenLabs' Starter plan or higher (elevenlabs.io/pricing), then run the check again."}


class VoiceError(SystemExit):
    pass


class Handoff(SystemExit):
    """MCP: the lines are listed in voice-jobs.json for Claude to make. Exit code 4; the instructions are printed."""
    def __init__(self):
        super().__init__(HANDOFF)


# --- which provider -------------------------------------------------------------------------------------------------
def key(p):
    return os.environ.get(KEYS[p], "").strip()


def free_model(model=None):
    return str(model or FISH_MODEL).endswith("-free")


def provider():
    """The provider the pack uses: the setting, else the one whose key is set, else the one linked through MCP (Fish
    first). None when neither is linked."""
    want = os.environ.get("CREATIVE_PACK_VOICE", "").strip().lower()
    if want in ("eleven", "11labs"):
        want = "elevenlabs"
    if want in PROVIDERS:
        return want
    return next((p for p in PROVIDERS if key(p)), None) or next((p for p in PROVIDERS if mcp_server(p)), None)


def via(p):
    """How provider p is linked: "key" (the scripts make the lines), "mcp" (Claude makes them), or None."""
    if key(p):
        return "key"
    return "mcp" if mcp_server(p) else None


def need(p=None):
    """The provider to use, linked by key or MCP; stops with what to do otherwise."""
    p = p or provider()
    if p is None:
        raise VoiceError("No voice provider is linked. Link your own Fish Audio or ElevenLabs account, by API key or "
                         "through its MCP server: /creative-pack:creative-setup (the voice step), then quit and reopen "
                         "Claude Code.")
    if not via(p):
        raise VoiceError(f"CREATIVE_PACK_VOICE asks for {NAMES[p]}, but it isn't linked: no {KEYS[p]} and no "
                         f"{NAMES[p]} MCP server in Claude Code. Link it with /creative-pack:creative-setup (the voice "
                         "step), then quit and reopen Claude Code.")
    return p


def need_key(p):
    """For calls only a key can make (the API itself)."""
    if not key(p):
        raise VoiceError(f"{NAMES[p]} is linked through MCP, not a key: Claude makes this with the server's tools "
                         "(voice.py's make_lines lists them).")
    return p


# --- the MCP servers in Claude Code -----------------------------------------------------------------------------------
def _is_host(p, url):
    host = (urllib.parse.urlparse(str(url or "")).hostname or "").lower()
    if p == "fish":
        return host == "fish.audio" or host.endswith(".fish.audio")
    return host == "elevenlabs.io" or host.endswith(".elevenlabs.io")


def _json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _same(a, b):
    norm = lambda x: os.path.normcase(os.path.abspath(x)).replace("\\", "/").rstrip("/")
    return norm(a) == norm(b)


def mcp_server(p):
    """The name of the MCP server in Claude Code that links provider p, or None. Reads Claude Code's own settings
    (user, local and project scopes, and ElevenLabs' plugin): no network, no sign-in check (mcp_status does that)."""
    base = os.environ.get("CLAUDE_CONFIG_DIR")
    cfg = _json(os.path.join(base or kit.HOME, ".claude.json"))
    servers = dict(cfg.get("mcpServers") or {})
    cwd = os.getcwd()
    for proj, pd in (cfg.get("projects") or {}).items():
        if isinstance(pd, dict) and _same(proj, cwd):
            servers.update(pd.get("mcpServers") or {})
    d = cwd
    while True:
        servers.update(_json(os.path.join(d, ".mcp.json")).get("mcpServers") or {})
        up = os.path.dirname(d)
        if up == d:
            break
        d = up
    for name, s in servers.items():
        if isinstance(s, dict) and _is_host(p, s.get("url")):
            return name
    if p == "elevenlabs":   # ElevenLabs' own Claude Code plugin (claude plugin install elevenlabs@elevenlabs)
        settings = _json(os.path.join(base or os.path.join(kit.HOME, ".claude"), "settings.json"))
        if any(k.startswith("elevenlabs@") and v for k, v in (settings.get("enabledPlugins") or {}).items()):
            return "plugin:elevenlabs:elevenlabs"
    return None


def mcp_status(name):
    """'connected', 'sign-in' (added but not signed in yet), 'failed', 'missing', or 'unknown' (no claude command
    here, or it didn't answer). Asks Claude Code itself: `claude mcp get <name>`."""
    claude = shutil.which("claude")
    if not claude:
        return "unknown"
    try:
        r = subprocess.run([claude, "mcp", "get", name], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=45)
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"
    out = r.stdout + r.stderr
    if re.search(r"No MCP server|not found", out, re.I):
        return "missing"
    if "Connected" in out:
        return "connected"
    if re.search(r"authenticat", out, re.I):
        return "sign-in"
    if re.search(r"Failed|✗", out):
        return "failed"
    return "unknown"


def of(voice):
    """Which provider a voice id belongs to."""
    v = str(voice or "")
    if v.startswith("eleven:"):
        return "elevenlabs"
    if v.startswith("gemini:"):
        return "gemini"
    return "fish"


# --- ElevenLabs over plain HTTPS (no SDK to install) -----------------------------------------------------------------
def _eleven(method, path, body=None, files=None, query=None, raw=False):
    url = ELEVEN_API + path + ("?" + urllib.parse.urlencode(query, doseq=True) if query else "")
    headers = {"xi-api-key": key("elevenlabs")}
    data = None
    if files is not None:
        bound = uuid.uuid4().hex
        parts = []
        for name, value in (body or {}).items():
            parts.append(f'--{bound}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
        for name, (fname, content) in files:
            parts.append(f'--{bound}\r\nContent-Disposition: form-data; name="{name}"; filename="{fname}"\r\n'
                         "Content-Type: application/octet-stream\r\n\r\n".encode() + content + b"\r\n")
        data = b"".join(parts) + f"--{bound}--\r\n".encode()
        headers["content-type"] = f"multipart/form-data; boundary={bound}"
    elif body is not None:
        data = json.dumps(body).encode()
        headers["content-type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            out = r.read()
    except urllib.error.HTTPError as e:
        raise _eleven_error(e) from None
    return out if raw else json.loads(out or b"{}")


class ElevenHTTP(RuntimeError):
    def __init__(self, code, status, message):
        super().__init__(f"ElevenLabs {code}: {message}")
        self.code, self.status, self.message = code, status, message


def _eleven_error(e):
    text = e.read().decode("utf-8", "replace")
    status, message = "", text[:300]
    try:
        d = json.loads(text).get("detail", {})
        if isinstance(d, dict):
            status, message = d.get("status", ""), d.get("message", message)
        elif isinstance(d, list) and d:
            message = "; ".join(str(x.get("msg", x)) for x in d)[:300]
    except (ValueError, AttributeError):
        pass
    return ElevenHTTP(e.code, status, message)


LINE_TIMEOUT = 150   # s for one call: a line takes seconds; a stalled connection must not hang the script


def _deadline(fn, seconds=LINE_TIMEOUT):
    """fn() with a hard time limit. The SDK's own timeout counts per read, so a stream that stalls can wait far longer
    (seen with Fish's free model, which has no uptime guarantee). A stuck call is left behind in a daemon thread."""
    box = {}

    def go():
        try:
            box["v"] = fn()
        except BaseException as e:   # handed back to the caller below
            box["e"] = e
    t = threading.Thread(target=go, daemon=True)
    t.start()
    t.join(seconds)
    if t.is_alive():
        raise TimeoutError(f"no answer in {seconds} s")
    if "e" in box:
        raise box["e"]
    return box.get("v")


def _retry(fn, what):
    last = None
    for attempt in range(3):
        try:
            return _deadline(fn)
        except ElevenHTTP as e:
            if e.code != 429 and e.code < 500:
                hint = " Set ELEVENLABS_MODEL to a model your plan has." if "model" in e.status else ""
                raise VoiceError(f"ElevenLabs refused {what} ({e.code} {e.status}): {e.message}{hint}")
            last = e
        except VoiceError:
            raise
        except Exception as e:   # Fish answers 502 now and then; both answer 429 when busy
            code = getattr(e, "status", None)
            if isinstance(code, int) and 400 <= code < 500 and code != 429:   # a refusal: retrying won't change it
                hint = {401: " Check the key: creative-setup's voice step.",
                        402: " No API credit: top up at fish.audio (ads need a paid plan or API credit).",
                        403: " The plan doesn't allow it."}.get(code, "")
                raise VoiceError(f"{what} refused ({code}): {getattr(e, 'message', e)}.{hint}")
            last = e
        print(f"  {what}: {type(last).__name__} {re.sub(r'<[^>]+>', ' ', str(last))[:120]} (retrying)")
        time.sleep(4 * (attempt + 1))
    raise VoiceError(f"{what} failed three times: {type(last).__name__} {str(last)[:160]}")


def _eleven_tts(text, voice_id, out_mp3, speed=1.0, model=None):
    m = model or ELEVEN_MODEL
    settings = {"stability": 0.5, "similarity_boost": 0.8, "speed": max(0.7, min(1.2, speed))}
    body = {"text": text, "model_id": m, "voice_settings": settings}
    if m != "eleven_multilingual_v2":
        body["language_code"] = "ar"
    audio = _eleven("POST", f"/v1/text-to-speech/{voice_id}", body, query={"output_format": "mp3_44100_128"}, raw=True)
    with open(out_mp3, "wb") as f:
        f.write(audio)


def _eleven_resolve(voice):
    """eleven:<id> → <id>; eleven:<owner>/<id> (a library voice) → its id once added to the student's account."""
    vid = voice.split(":", 1)[1]
    if "/" not in vid:
        return vid
    owner, lib = vid.split("/", 1)
    try:
        with open(ADDED, encoding="utf-8") as f:
            added = json.load(f)
    except (OSError, ValueError):
        added = {}
    if lib in added:
        return added[lib]
    try:
        got = _eleven("POST", f"/v1/voices/add/{owner}/{lib}", {"new_name": f"pack-{lib[:8]}"})["voice_id"]
    except ElevenHTTP as e:
        if e.code in (400, 409) and "already" in (e.status + e.message).lower():
            got = lib   # already in the account: a library voice keeps its id there
        else:
            raise VoiceError(f"ElevenLabs couldn't add the library voice {lib} ({e.code}): {e.message}")
    added[lib] = got
    os.makedirs(os.path.dirname(ADDED), exist_ok=True)
    with open(ADDED, "w", encoding="utf-8") as f:
        json.dump(added, f)
    return got


# --- Fish Audio, through its SDK --------------------------------------------------------------------------------------
_fish = None


def _fish_client():
    global _fish
    if _fish is None:
        try:
            from fishaudio import FishAudio
        except ImportError:
            raise VoiceError("The Fish Audio SDK isn't installed: /creative-pack:creative-setup installs it "
                             "(pip install fish-audio-sdk).")
        _fish = FishAudio()
    return _fish


# --- speaking ---------------------------------------------------------------------------------------------------------
_warned = False


def _model_of(p, model=None):
    return model or (FISH_MODEL if p == "fish" else ELEVEN_MODEL)


def _warn_free(p, model):
    global _warned
    if p == "fish" and model is None and free_model() and not _warned:
        _warned = True
        print(f"  ⚠️  FISH_MODEL is {FISH_MODEL}, a free model: fine for a test, never for an ad (Fish licenses ads to "
              f"paid users). Remove the FISH_MODEL setting to use {FISH_PAID}.", file=sys.stderr)


def speak(text, voice, out_mp3, speed=1.0, model=None):
    """One line in a library or account voice (not Gemini: tts.py handles that), written to out_mp3. model overrides
    the provider's model (the setup test passes FISH_FREE). Linked through MCP: see make_lines."""
    make_lines([(text, voice, out_mp3, speed)], model)


def make_lines(jobs, model=None):
    """jobs: [(text, voice, out_mp3, speed)], all in provider voices. With a key, each line is made now. Linked through
    MCP, Claude makes them: the lines Claude already saved for exactly these texts are used, and the rest are listed in
    voice-jobs.json next to them, and the script stops (exit 4) with what to do."""
    mcp = []
    for text, voice, out_mp3, speed in jobs:
        p = of(voice)
        if p == "gemini":
            raise VoiceError("gemini: voices are spoken by the animation skill's tts.py")
        how = via(need(p))
        _warn_free(p, model)
        if how == "mcp":
            mcp.append((p, text, voice, out_mp3, speed))
        elif p == "elevenlabs":
            vid = _eleven_resolve(voice)
            _retry(lambda: _eleven_tts(text, vid, out_mp3, speed, model), "ElevenLabs speech")
        else:
            _fish_tts(text, voice, out_mp3, speed, model)
    if mcp:
        _mcp_lines(mcp, model)


def _fish_tts(text, voice, out_mp3, speed, model):
    vid = str(voice)[5:] if str(voice).startswith("fish:") else voice
    def go():
        kw = {"reference_id": vid} if vid else {}
        audio = _fish_client().tts.convert(text=text, model=_model_of("fish", model), speed=speed, **kw)
        with open(out_mp3, "wb") as f:
            f.write(audio)
    _retry(go, "Fish Audio speech")


# --- lines made through an MCP server (Claude makes them; the scripts take them) ---------------------------------------
def _tag(text, voice, speed, model):
    return hashlib.sha256(f"{text}|{voice}|{float(speed):.3f}|{model}".encode("utf-8")).hexdigest()[:12]


def _load_jobs(folder):
    d = _json(os.path.join(folder, JOBS))
    d.setdefault("lines", {})
    return d


def _write_jobs(folder, d):
    with open(os.path.join(folder, JOBS), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def _mcp_lines(jobs, model):
    """Uses the lines saved for these jobs, or lists the missing ones and stops with exit 4."""
    folders = {}
    for p, text, voice, out, speed in jobs:
        folders.setdefault(os.path.dirname(os.path.abspath(out)), []).append((p, text, voice, os.path.abspath(out), speed))
    todo = []
    for folder, items in folders.items():
        os.makedirs(folder, exist_ok=True)
        d = _load_jobs(folder)
        for p, text, voice, out, speed in items:
            m = _model_of(p, model)
            name = os.path.basename(out)
            e = d["lines"].get(name, {})
            ready = e.get("tag") == _tag(text, voice, speed, m) and e.get("state") == "saved" and os.path.isfile(out)
            if not ready:
                d["lines"][name] = dict(text=text, voice=voice, speed=float(speed), model=m, provider=p,
                                        tag=_tag(text, voice, speed, m), state="to make")
                todo.append((folder, name, d["lines"][name]))
        d["server"] = {p: mcp_server(p) for p, *_ in items}
        _write_jobs(folder, d)
    if todo:
        _handoff(todo)
    for folder, items in folders.items():   # every line is there: this run uses them; a later run makes new ones
        d = _load_jobs(folder)
        for *_, out, _s in items:
            d["lines"][os.path.basename(out)]["state"] = "used"
        _write_jobs(folder, d)


def _handoff(todo):
    me = os.path.abspath(__file__)
    ps = sorted({e["provider"] for _, _, e in todo})
    print(f"\n  MCP: {len(todo)} line(s) to make. " + "; ".join(
        f"{NAMES[p]} is linked through Claude Code's MCP server \"{mcp_server(p)}\", not a key" for p in ps)
        + ": this script can't sign in to it, so Claude makes the lines with the server's tools.")
    for p in ps:
        print(f"  {NAMES[p]}: {TOOLS[p]['tts']}. Pass the line's text and voice"
              + (" (the reference id after fish:; empty = Fish's default voice for the language)" if p == "fish" else
                 " (the voice id after eleven:; empty = any premade voice)")
              + ", its model if the tool takes one (never a -free model for an ad), and its speed if the tool takes"
              " one." + (" Its links expire in about 2 hours: save each line right away." if p == "elevenlabs" else ""))
    print(f'  Save each line:  python3 "{me}" save "<the audio link>" "<out>"   (add --speed <speed> when the tool '
          "had no speed setting)")
    print("  Then run the same command again: it takes the saved lines and goes on.\n")
    for folder, name, e in todo:
        print(f"  {os.path.join(folder, name)}\n     voice {e['voice'] or '(default)'} · model {e['model']} · speed "
              f"{e['speed']:g} · «{e['text']}»")
    print(f"\n  (The list is also in {os.path.join(todo[0][0], JOBS)}.)")
    raise Handoff()


def save(src, out, speed=None):
    """MCP: saves a line Claude made (an https link the tool answered with, or a local file) as out (mp3), and marks it
    saved in voice-jobs.json. Returns the line's length in seconds."""
    out = os.path.abspath(out)
    folder = os.path.dirname(out)
    os.makedirs(folder, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="voice-")
    got = os.path.join(tmp, "line")
    if re.match(r"https://", src, re.I):
        req = urllib.request.Request(src, headers={"User-Agent": "creative-pack"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r, open(got, "wb") as f:
                left = 100 * 1024 * 1024
                while left > 0:
                    chunk = r.read(1 << 16)
                    if not chunk:
                        break
                    f.write(chunk)
                    left -= len(chunk)
        except (urllib.error.URLError, OSError) as e:
            raise VoiceError(f"couldn't download the line ({type(e).__name__}: {str(e)[:120]}). ElevenLabs links expire "
                             "after about 2 hours: ask the tool again for a fresh link.")
    elif os.path.isfile(src):
        shutil.copyfile(src, got)
    else:
        raise VoiceError("give the https link the tool answered with, or a local audio file")
    af = []
    if speed and abs(float(speed) - 1.0) > 0.001:
        af = ["-af", f"atempo={max(0.5, min(2.0, float(speed))):.3f}"]
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", got, *af, "-vn", "-ar", "44100", "-ac", "1", "-b:a", "192k",
                        out], capture_output=True, text=True, encoding="utf-8", errors="replace")
    shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode != 0:
        raise VoiceError("that isn't audio ffmpeg can read: " + (r.stderr.strip().splitlines() or [""])[-1][:160])
    pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        dur = float(pr.stdout.strip())
    except ValueError:
        dur = 0.0
    if dur < 0.2:
        os.remove(out)
        raise VoiceError("the audio is empty")
    d = _load_jobs(folder)
    e = d["lines"].get(os.path.basename(out))
    if e is not None:
        e["state"] = "saved"
        _write_jobs(folder, d)
    else:
        print(f"  note: {os.path.basename(out)} isn't in {JOBS} here; saved anyway")
    return dur


def upload(url, path, content_type="application/octet-stream"):
    """MCP: sends a local file to an upload link a tool gave (Fish's get_upload_url) with an HTTP PUT."""
    if not re.match(r"https://", url, re.I):
        raise VoiceError("the upload link must start with https://")
    with open(path, "rb") as f:
        data = f.read()
    req = urllib.request.Request(url, data=data, method="PUT", headers={"Content-Type": content_type})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.status
    except urllib.error.HTTPError as e:
        raise VoiceError(f"the upload was refused ({e.code}): {e.read().decode('utf-8', 'replace')[:160]}")


def default_voice(p):
    """A voice any account can use, for the setup test: Fish's default, or the first premade ElevenLabs voice."""
    if p == "fish":
        return "fish:"
    if via(p) == "mcp":
        return "eleven:"
    r = _eleven("GET", "/v2/voices", query={"category": "premade", "page_size": 1})
    voices = r.get("voices") or []
    if not voices:
        raise VoiceError("ElevenLabs lists no premade voice for this account")
    return "eleven:" + voices[0]["voice_id"]


# --- cloning a speaker (the cloning skill) ----------------------------------------------------------------------------
def clone(p, ref_mp3, ref_text, cache_dir, voice=None):
    """A handle for the speaker's cloned voice. Fish: the reference goes with every line (nothing is stored at Fish).
    ElevenLabs: an instant voice clone in the student's account, made once per reference and remembered in
    cache_dir/voice-clone.json (forget_clone deletes it).
    Linked through MCP: Claude clones the speaker with the server's clone tool and gives the clone's id as voice
    (fish:<id> or eleven:<id>); it is remembered the same way. Without it, this stops (exit 4) with what to do."""
    p = need(p)
    with open(ref_mp3, "rb") as f:
        audio = f.read()
    digest = hashlib.sha256(audio).hexdigest()[:16]
    memo = os.path.join(cache_dir, "voice-clone.json")
    if voice:
        if of(voice) != p:
            raise VoiceError(f"{voice} isn't a {NAMES[p]} voice id (fish:<id> or eleven:<id>)")
        with open(memo, "w", encoding="utf-8") as f:
            json.dump({"provider": p, "ref": digest, "voice_id": voice, "via": "mcp"}, f)
        return ("voice", voice)
    m = _json(memo)
    if m.get("provider") == p and m.get("ref") == digest and m.get("via") == "mcp":
        return ("voice", m["voice_id"])
    if via(p) == "mcp":
        _clone_handoff(p, ref_mp3, ref_text)
    if p == "fish":
        return ("fish", audio, ref_text)
    if m.get("provider") == p and m.get("ref") == digest and m.get("voice_id"):
        return ("elevenlabs", m["voice_id"])
    name = "pack-clone-" + digest[:8]
    r = _retry(lambda: _eleven("POST", "/v1/voices/add", {"name": name, "description": "creative-pack cloning skill"},
                               files=[("files", (os.path.basename(ref_mp3), audio))]), "ElevenLabs voice clone")
    vid = r["voice_id"]
    with open(memo, "w", encoding="utf-8") as f:
        json.dump({"provider": p, "ref": digest, "voice_id": vid, "name": name}, f)
    if r.get("requires_verification"):
        print("  ElevenLabs asks to verify this clone in its website before it speaks (Voices > the clone).")
    return ("elevenlabs", vid)


def _clone_handoff(p, ref_mp3, ref_text):
    me = os.path.abspath(__file__)
    print(f"\n  MCP: {NAMES[p]} is linked through Claude Code's MCP server \"{mcp_server(p)}\", not a key, so Claude "
          f"clones the speaker with the server's tools: {TOOLS[p]['clone']}.")
    print(f"  The speaker's clean speech: {os.path.abspath(ref_mp3)}\n  Its exact words: {ref_text}")
    if p == "fish":
        print(f'  A local file goes up first: get_upload_url, then  python3 "{me}" upload "<upload link>" '
              f'"{os.path.abspath(ref_mp3)}"')
    print("  Then run the same command again with --voice " + ("fish:" if p == "fish" else "eleven:")
          + "<the clone's id>: it is remembered for this folder.\n")
    raise Handoff()


def speak_clone_lines(jobs, handle):
    """jobs: [(text, out_mp3)] in the cloned voice. A clone made through MCP goes through make_lines (one list for
    Claude); the others speak line by line."""
    if handle[0] == "voice":
        make_lines([(t, handle[1], out, 1.0) for t, out in jobs])
        return
    for t, out in jobs:
        speak_clone(t, handle, out)


def speak_clone(text, handle, out_mp3):
    if handle[0] == "voice":
        make_lines([(text, handle[1], out_mp3, 1.0)])
        return
    if handle[0] == "fish":
        from fishaudio.types import ReferenceAudio
        ref = ReferenceAudio(audio=handle[1], text=handle[2])
        def go():
            audio = _fish_client().tts.convert(text=text, references=[ref], model=FISH_MODEL)
            with open(out_mp3, "wb") as f:
                f.write(audio)
        _retry(go, "Fish Audio cloned speech")
    else:
        _retry(lambda: _eleven_tts(text, handle[1], out_mp3), "ElevenLabs cloned speech")


def forget_clone(cache_dir):
    """Deletes the ElevenLabs clone remembered in cache_dir (it holds one of the account's voice slots)."""
    memo = os.path.join(cache_dir, "voice-clone.json")
    try:
        with open(memo, encoding="utf-8") as f:
            m = json.load(f)
    except (OSError, ValueError):
        return False
    if m.get("via") == "mcp":
        print(f"  The clone {m.get('voice_id')} stays in your {NAMES.get(m.get('provider'), '')} account (made through "
              "MCP): delete it on the provider's website if you want it gone.")
    elif m.get("provider") == "elevenlabs":
        need_key("elevenlabs")
        try:
            _eleven("DELETE", f"/v1/voices/{m['voice_id']}")
        except ElevenHTTP as e:
            if e.code != 404:
                raise VoiceError(f"ElevenLabs couldn't delete the clone ({e.code}): {e.message}")
    os.remove(memo)
    return True


# --- the voice library (animation narrators) --------------------------------------------------------------------------
def library(p, gender=None, age=None, words=(), n=12):
    """Arabic voices from the provider's library, most used first: [{id, title, age, tone, uses}]. Key only: linked
    through MCP, Claude searches with the server's own search tool (voices.py says how)."""
    p = need_key(need(p))
    found = []
    if p == "fish":
        c = _fish_client()
        for page in range(1, 7):
            r = c.voices.list(page_size=50, page_number=page, language="ar", sort_by="task_count")
            items = getattr(r, "items", r)
            if not items:
                break
            for v in items:
                tags = [t.lower() for t in v.tags]
                blob = " ".join([v.title, v.description, " ".join(v.tags)]).lower()
                if (gender and gender not in tags) or (age and age not in tags) or (words and not any(w in blob for w in words)):
                    continue
                found.append(dict(id=v.id, title=v.title.strip(), age=next((t for t in tags if t in ("young", "middle-aged", "old")), "-"),
                                  tone=", ".join(t for t in tags if t not in ("male", "female", "neutral", "young",
                                                                              "middle-aged", "old", "arabic")),
                                  uses=v.task_count))
                if len(found) >= n:
                    return found
        return found
    ages = {"young": "young", "middle-aged": "middle_aged", "old": "old"}
    for page in range(0, 6):
        q = {"language": "ar", "page_size": 100, "page": page, "sort": "usage_character_count_1y"}
        if gender:
            q["gender"] = gender
        if age:
            q["age"] = ages.get(age, age)
        r = _eleven("GET", "/v1/shared-voices", query=q)
        for v in r.get("voices", []):
            blob = " ".join(str(v.get(k) or "") for k in ("name", "accent", "descriptive", "use_case", "description",
                                                           "locale")).lower()
            if words and not any(w in blob for w in words):
                continue
            found.append(dict(id=f"eleven:{v['public_owner_id']}/{v['voice_id']}", title=str(v.get("name", "")).strip(),
                              age=str(v.get("age") or "-"), tone=", ".join(str(v.get(k)) for k in ("accent", "descriptive", "use_case") if v.get(k)),
                              uses=v.get("cloned_by_count", 0)))
            if len(found) >= n:
                return found
        if not r.get("has_more"):
            break
    return found


def title(voice):
    """A short name for a voice, for audition file names."""
    p = of(voice)
    try:
        if p == "fish" and key(p):
            return _fish_client().voices.get(str(voice).removeprefix("fish:")).title.strip()
        if p == "elevenlabs" and key(p):
            vid = voice.split(":", 1)[1].split("/")[-1]
            return str(_eleven("GET", f"/v1/voices/{vid}").get("name", vid)).strip()
    except (Exception, SystemExit):
        pass
    return str(voice).split(":")[-1].split("/")[-1][:8]


# --- checking keys and MCP servers (doctor, CI, setup) ----------------------------------------------------------------
def _fish_get(path):
    req = urllib.request.Request("https://api.fish.audio" + path, headers={"Authorization": "Bearer " + key("fish")})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read() or b"{}")


def fish_wallet():
    """{"credit": dollars the API can spend, "plan": Fish's plan type, "paid": a paid plan or a top-up ever} from the
    wallet (free calls). Raises urllib's errors."""
    w = _fish_get("/wallet/self/api-credit")
    try:
        plan = str(_fish_get("/wallet/self/package").get("type") or "?")
    except (urllib.error.URLError, OSError, ValueError):
        plan = "?"
    num = lambda k: float(w.get(k) or 0)
    credit = (num("available_credit") if "available_credit" in w else num("credit")) + num("package_credit")
    return {"credit": credit, "plan": plan,
            "paid": plan.lower() not in ("free", "?", "") or num("cumulative_top_up") > 0 or num("package_credit") > 0}


def check(p):
    """(works, one line) for p's key; warnings follow " · ". Free calls only; never prints the key."""
    if not key(p):
        return False, "no key"
    if p == "fish":
        try:
            w = fish_wallet()
        except urllib.error.HTTPError as e:
            return False, f"Fish Audio refused the key ({e.code}): make a new key at fish.audio/app/api-keys"
        except (OSError, ValueError) as e:
            return False, f"no answer from Fish Audio ({type(e).__name__}): check the internet connection"
        line = f"key accepted; plan {w['plan']}, API credit ${w['credit']:.2f}; model {FISH_MODEL}"
        if not w["paid"]:
            line += (" · ⚠️ no paid plan or top-up on this account: Fish licenses ads (commercial use) to paid users "
                     "only, and the paid model needs API credit")
        elif w["credit"] <= 0:
            line += " · ⚠️ no API credit left: the paid model answers 402 until you top up at fish.audio"
        if free_model():
            line += f" · ⚠️ FISH_MODEL is {FISH_MODEL}, a free model: fine for a test, never for an ad"
        return True, line
    try:
        s = _eleven("GET", "/v1/user/subscription")
    except ElevenHTTP as e:
        if e.code == 401 and "permission" in (e.status + e.message).lower():
            return False, ("the key works but lacks a permission (" + e.message[:120] + "): give it Text to Speech, "
                           "Voices (write) and User (read) in elevenlabs.io > Developers > API keys")
        return False, f"ElevenLabs refused the key ({e.code}): make a new key in elevenlabs.io > Developers > API keys"
    except OSError as e:
        return False, f"no answer from ElevenLabs ({type(e).__name__}): check the internet connection"
    tier = str(s.get("tier", "?"))
    left = max(0, int(s.get("character_limit", 0)) - int(s.get("character_count", 0)))
    line = f"key accepted; plan {tier}, {left:,} characters left this month; model {ELEVEN_MODEL}"
    if tier.lower() == "free":
        line += " · ⚠️ the Free plan is non-commercial: ads need Starter or higher"
    elif not s.get("can_use_instant_voice_cloning"):
        line += " · ⚠️ this plan can't clone voices (the cloning skill needs it)"
    return True, line


SIGN_IN = "In Claude Code type /mcp, choose {name}, then Authenticate, and sign in with your {who} account in the browser."


def check_mcp(p, status=True):
    """(works, one line) for p's MCP server. works is None when it can't tell (no claude command here)."""
    name = mcp_server(p)
    if not name:
        return False, "no MCP server"
    st = mcp_status(name) if status else "unknown"
    if st == "connected":
        return True, f"linked through MCP ({name}), signed in; plan: Claude checks it with {TOOLS[p]['plan']}"
    if st == "sign-in":
        return False, f"MCP server {name} added, not signed in yet: " + SIGN_IN.format(name=name, who=NAMES[p])
    if st in ("failed", "missing"):
        return False, f"MCP server {name} doesn't answer: /mcp shows why; or remove it and add it again"
    return None, f"MCP server {name} added; sign-in not checked here: /mcp shows it connected"


def main(argv):
    kit.setup()
    cmd = argv[0] if argv else "check"
    if cmd == "which":
        p = provider()
        why = "CREATIVE_PACK_VOICE" if os.environ.get("CREATIVE_PACK_VOICE") else "the one linked"
        print(f"{NAMES[p]}, by {'API key' if via(p) == 'key' else 'MCP server ' + str(mcp_server(p))} ({why})"
              if p and via(p) else "none: no voice provider is linked (creative-setup, the voice step)")
        return 0 if p and via(p) else 1
    if cmd == "check":
        ok_any = False
        chosen = provider()
        for p in PROVIDERS:
            used = "  ← used" if p == chosen else ""
            if key(p):
                ok, line = check(p)
                ok_any |= ok
                print(f" {'✅' if ok else '❌'} {NAMES[p]:11} key: {line}{used}")
                used = ""
            else:
                print(f" ➖ {NAMES[p]:11} key: {KEYS[p]} not set")
            ok, line = check_mcp(p)
            if line == "no MCP server":
                print(f" ➖ {NAMES[p]:11} MCP: not added")
            else:
                ok_any |= bool(ok)
                print(f" {'✅' if ok else '❌' if ok is False else '⚠️'} {NAMES[p]:11} MCP: {line}{used}")
        if not ok_any:
            print(" ❌ no voice provider works: link your Fish Audio or ElevenLabs account, by key or MCP "
                  "(creative-setup, the voice step)")
        return 0 if ok_any else 1
    if cmd == "save" and len(argv) >= 3:
        speed = None
        if "--speed" in argv:
            i = argv.index("--speed")
            speed = float(argv[i + 1])
            argv = argv[:i] + argv[i + 2:]
        dur = save(argv[1], argv[2], speed)
        print(f"✅ saved {argv[2]} ({dur:.1f} s)")
        return 0
    if cmd == "upload" and len(argv) >= 3:
        ctype = argv[argv.index("--type") + 1] if "--type" in argv else "application/octet-stream"
        print(f"✅ uploaded ({upload(argv[1], argv[2], ctype)})")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
