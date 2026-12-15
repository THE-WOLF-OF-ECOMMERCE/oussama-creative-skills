#!/usr/bin/env python3
"""voice.py: the pack's voices, from the voice provider the student chose: Fish Audio or ElevenLabs.

Each student links their own account. One setting picks the provider: CREATIVE_PACK_VOICE=fish or elevenlabs
(save_key.py sets it when the key is saved). Unset, the provider whose key is set is used, Fish first when both are.
Keys come from the environment only (FISH_API_KEY, ELEVENLABS_API_KEY) and are never printed.

Voice ids, as story.json and the scripts keep them:
  <Fish id> or fish:<id>         a Fish Audio voice
  eleven:<voice_id>              an ElevenLabs voice in the student's account (premade, cloned or added)
  eleven:<owner_id>/<voice_id>   an ElevenLabs Voice Library voice; added to the account the first time it speaks
  gemini:<Name>                  Gemini's prebuilt voices: the animation skill's optional extra (its tts.py)

  python3 voice.py check     every provider with a key: does it answer, and what does the plan allow? (free calls)
                             exit 0 when at least one provider works
  python3 voice.py which     the provider the pack will use

From Python: provider(), need(), check(p), speak(text, voice, out_mp3, speed), clone(p, ref_mp3, ref_text, cache_dir),
speak_clone(text, handle, out_mp3), forget_clone(cache_dir), library(p, gender, age, words, n), default_voice(p).

Models: Fish FISH_MODEL (default s2.1-pro-free, the model the approved ads used); ElevenLabs ELEVENLABS_MODEL (default
eleven_v4, which ElevenLabs recommends for quality and which speaks Arabic).
"""
import hashlib
import json
import os
import re
import sys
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
FISH_MODEL = os.environ.get("FISH_MODEL", "s2.1-pro-free")
ELEVEN_MODEL = os.environ.get("ELEVENLABS_MODEL", "eleven_v4")
ELEVEN_API = "https://api.elevenlabs.io"
ADDED = os.path.join(kit.CACHE, "elevenlabs-added.json")   # library voices already added to the account

# What each provider's terms say about ads, checked 2026-12-15 on their own pages (creative-setup repeats it).
TERMS = {
    "fish": "Fish Audio's terms license commercial use to users of its paid services; free-plan output is for "
            "personal, non-commercial use (fish.audio/terms, fish.audio/pricing FAQ).",
    "elevenlabs": "ElevenLabs' Free plan is non-commercial only. Ads need Starter or higher, which adds the commercial "
                  "licence and instant voice cloning; Voice Library voices don't work through the API on Free "
                  "(elevenlabs.io/terms-of-use 1(c), elevenlabs.io/pricing).",
}


class VoiceError(SystemExit):
    pass


# --- which provider -------------------------------------------------------------------------------------------------
def key(p):
    return os.environ.get(KEYS[p], "").strip()


def provider():
    """The provider the pack uses: the setting, else the one whose key is set (Fish first). None when no key is set."""
    want = os.environ.get("CREATIVE_PACK_VOICE", "").strip().lower()
    if want in ("eleven", "11labs"):
        want = "elevenlabs"
    if want in PROVIDERS:
        return want
    return next((p for p in PROVIDERS if key(p)), None)


def need(p=None):
    """The provider to use, with its key set; stops with what to do otherwise."""
    p = p or provider()
    if p is None:
        raise VoiceError("No voice key is set. Link your own Fish Audio or ElevenLabs account: /creative-pack:creative-setup "
                         "(the voice step) saves the key with save_key.py, then quit and reopen Claude Code.")
    if not key(p):
        raise VoiceError(f"{KEYS[p]} is not set, and CREATIVE_PACK_VOICE asks for {NAMES[p]}. Save the key with "
                         "/creative-pack:creative-setup (the voice step), then quit and reopen Claude Code.")
    return p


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


def _retry(fn, what):
    last = None
    for attempt in range(3):
        try:
            return fn()
        except ElevenHTTP as e:
            if e.code != 429 and e.code < 500:
                hint = " Set ELEVENLABS_MODEL to a model your plan has." if "model" in e.status else ""
                raise VoiceError(f"ElevenLabs refused {what} ({e.code} {e.status}): {e.message}{hint}")
            last = e
        except VoiceError:
            raise
        except Exception as e:   # Fish answers 502 now and then; both answer 429 when busy
            last = e
        print(f"  {what}: {type(last).__name__} {re.sub(r'<[^>]+>', ' ', str(last))[:120]} (retrying)")
        time.sleep(4 * (attempt + 1))
    raise VoiceError(f"{what} failed three times: {type(last).__name__} {str(last)[:160]}")


def _eleven_tts(text, voice_id, out_mp3, speed=1.0):
    settings = {"stability": 0.5, "similarity_boost": 0.8, "speed": max(0.7, min(1.2, speed))}
    body = {"text": text, "model_id": ELEVEN_MODEL, "voice_settings": settings}
    if ELEVEN_MODEL != "eleven_multilingual_v2":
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
def speak(text, voice, out_mp3, speed=1.0):
    """One line in a library or account voice (not Gemini: tts.py handles that), written to out_mp3."""
    p = of(voice)
    if p == "gemini":
        raise VoiceError("gemini: voices are spoken by the animation skill's tts.py")
    need(p)
    if p == "elevenlabs":
        vid = _eleven_resolve(voice)
        _retry(lambda: _eleven_tts(text, vid, out_mp3, speed), "ElevenLabs speech")
        return
    vid = str(voice)[5:] if str(voice).startswith("fish:") else voice
    def go():
        kw = {"reference_id": vid} if vid else {}
        audio = _fish_client().tts.convert(text=text, model=FISH_MODEL, speed=speed, **kw)
        with open(out_mp3, "wb") as f:
            f.write(audio)
    _retry(go, "Fish Audio speech")


def default_voice(p):
    """A voice any account can use, for the setup test: Fish's default, or the first premade ElevenLabs voice."""
    if p == "fish":
        return "fish:"
    r = _eleven("GET", "/v2/voices", query={"category": "premade", "page_size": 1})
    voices = r.get("voices") or []
    if not voices:
        raise VoiceError("ElevenLabs lists no premade voice for this account")
    return "eleven:" + voices[0]["voice_id"]


# --- cloning a speaker (the cloning skill) ----------------------------------------------------------------------------
def clone(p, ref_mp3, ref_text, cache_dir):
    """A handle for the speaker's cloned voice. Fish: the reference goes with every line (nothing is stored at Fish).
    ElevenLabs: an instant voice clone in the student's account, made once per reference and remembered in
    cache_dir/voice-clone.json (forget_clone deletes it)."""
    p = need(p)
    with open(ref_mp3, "rb") as f:
        audio = f.read()
    if p == "fish":
        return ("fish", audio, ref_text)
    digest = hashlib.sha256(audio).hexdigest()[:16]
    memo = os.path.join(cache_dir, "voice-clone.json")
    try:
        with open(memo, encoding="utf-8") as f:
            m = json.load(f)
        if m.get("provider") == p and m.get("ref") == digest:
            return ("elevenlabs", m["voice_id"])
    except (OSError, ValueError, KeyError):
        pass
    name = "pack-clone-" + digest[:8]
    r = _retry(lambda: _eleven("POST", "/v1/voices/add", {"name": name, "description": "creative-pack cloning skill"},
                               files=[("files", (os.path.basename(ref_mp3), audio))]), "ElevenLabs voice clone")
    vid = r["voice_id"]
    with open(memo, "w", encoding="utf-8") as f:
        json.dump({"provider": p, "ref": digest, "voice_id": vid, "name": name}, f)
    if r.get("requires_verification"):
        print("  ElevenLabs asks to verify this clone in its website before it speaks (Voices > the clone).")
    return ("elevenlabs", vid)


def speak_clone(text, handle, out_mp3):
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
    if m.get("provider") == "elevenlabs":
        need("elevenlabs")
        try:
            _eleven("DELETE", f"/v1/voices/{m['voice_id']}")
        except ElevenHTTP as e:
            if e.code != 404:
                raise VoiceError(f"ElevenLabs couldn't delete the clone ({e.code}): {e.message}")
    os.remove(memo)
    return True


# --- the voice library (animation narrators) --------------------------------------------------------------------------
def library(p, gender=None, age=None, words=(), n=12):
    """Arabic voices from the provider's library, most used first: [{id, title, age, tone, uses}]."""
    p = need(p)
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
        if p == "fish":
            return _fish_client().voices.get(str(voice).removeprefix("fish:")).title.strip()
        if p == "elevenlabs":
            vid = voice.split(":", 1)[1].split("/")[-1]
            return str(_eleven("GET", f"/v1/voices/{vid}").get("name", vid)).strip()
    except Exception:
        pass
    return str(voice).split(":")[-1].split("/")[-1][:8]


# --- checking keys (doctor, CI, setup) --------------------------------------------------------------------------------
def check(p):
    """(works, one line). Free calls only; never prints the key."""
    if not key(p):
        return False, "no key"
    if p == "fish":
        req = urllib.request.Request("https://api.fish.audio/wallet/self/api-credit",
                                     headers={"Authorization": "Bearer " + key(p)})
        try:
            with urllib.request.urlopen(req, timeout=30):
                return True, f"key accepted; model {FISH_MODEL}"
        except urllib.error.HTTPError as e:
            return False, f"Fish Audio refused the key ({e.code}): make a new key at fish.audio/app/api-keys"
        except OSError as e:
            return False, f"no answer from Fish Audio ({type(e).__name__}): check the internet connection"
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


def main(argv):
    kit.setup()
    cmd = argv[0] if argv else "check"
    if cmd == "which":
        p = provider()
        print(f"{NAMES[p]} ({'CREATIVE_PACK_VOICE' if os.environ.get('CREATIVE_PACK_VOICE') else 'its key is set'})"
              if p else "none: no voice key is set")
        return 0 if p else 1
    if cmd == "check":
        ok_any = False
        chosen = provider()
        for p in PROVIDERS:
            if not key(p):
                print(f" ➖ {KEYS[p]:20} not set")
                continue
            ok, line = check(p)
            ok_any |= ok
            print(f" {'✅' if ok else '❌'} {KEYS[p]:20} {line}{'  ← used' if p == chosen else ''}")
        if not ok_any:
            print(" ❌ no voice provider works: link your Fish Audio or ElevenLabs account (creative-setup, the voice step)")
        return 0 if ok_any else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
