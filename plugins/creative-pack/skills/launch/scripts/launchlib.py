"""launchlib.py: what the launch skill's scripts share. Imported only, never run.

- snap(): a screenshot of a local HTML file in headless Chrome (snap.js, through the playwright-core that creative-setup
  installs for the overlay renderer). Only local files: websites are read in the student's own Chrome.
- The spy tool the student chose in creative-setup (CREATIVE_PACK_SPY), saved like the voice choice.
- claude_extension(): is the Claude in Chrome extension installed in the student's Chrome or Edge? Research runs in the
  student's own Chrome through it. This only looks on disk; whether Claude Code is connected to it, only the session
  can tell (the Chrome tools are there, /chrome shows it connected).
"""
import glob
import json
import os
import pathlib
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "shared", "edit-kit"))
SETUP = os.path.normpath(os.path.join(HERE, "..", "..", "creative-setup", "scripts"))
sys.path.insert(0, KIT)
import kit  # noqa: E402

UA = "creative-pack-launch/1.0 (ad research for a student's own product)"

# --- screenshots ------------------------------------------------------------------------------------------------------
class SnapError(SystemExit):
    pass


def file_url(path):
    return pathlib.Path(os.path.abspath(path)).as_uri()


def snap(html, out, **opts):
    """Screenshot the local HTML file `html` into `out` (a PNG). opts: width, height, scale, wait_ms, selectors, full,
    hide."""
    sys.path.insert(0, KIT)
    import render
    node = kit.which("node")
    if not node:
        raise SnapError("Node.js isn't installed (creative-setup installs it).")
    pw = render.find_playwright()
    if not pw:
        raise SnapError("playwright-core isn't installed: run creative-setup's editing-tools step (render.py setup).")
    if not os.path.isfile(html):
        raise SnapError(f"no such page: {html}")
    url = file_url(html)
    job = dict(playwright=pw, chrome=os.environ.get("CREATIVE_PACK_CHROME", ""), url=url, out=os.path.abspath(out),
               **{k: v for k, v in opts.items() if v is not None})
    os.makedirs(os.path.dirname(job["out"]) or ".", exist_ok=True)
    fd, path = tempfile.mkstemp(suffix=".json", prefix="snap-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(job, f, ensure_ascii=False)
        r = subprocess.run([node, os.path.join(HERE, "snap.js"), path], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=150)
    except subprocess.TimeoutExpired:
        raise SnapError(f"Chrome didn't finish the screenshot of {html} in 150 s")
    finally:
        os.remove(path)
    if r.returncode:
        msg = (r.stderr or r.stdout).strip().splitlines()
        msg = msg[-1] if msg else "no output"
        if "Chromium distribution 'chrome' is not found" in msg or "executable doesn't exist" in msg.lower():
            msg = "Google Chrome isn't installed (creative-setup installs it)."
        raise SnapError(msg)
    return out


# --- the spy tool -----------------------------------------------------------------------------------------------------
SPY_VAR = "CREATIVE_PACK_SPY"
SPY_TOOLS = {"minea": ("Minea", "minea.com"), "winninghunter": ("WinningHunter", "winninghunter.com")}


def _store():
    sys.path.insert(0, SETUP)
    import save_key
    return save_key


def spy():
    """The spy tool the student chose: a name ("minea", "winninghunter" or another), "none", or None (not asked yet).
    Read from the saved setting first, so a choice made in this session counts before Claude Code restarts."""
    try:
        value = _store().saved_value(SPY_VAR)
    except Exception:   # a store that can't be read must not stop research
        value = None
    value = (value or os.environ.get(SPY_VAR) or "").strip().lower()
    return value or None


def set_spy(name):
    name = name.strip().lower()
    _store().set_var(SPY_VAR, name)
    return name


def spy_label(value):
    if value in (None, ""):
        return "not asked yet"
    if value == "none":
        return "none: Meta Ad Library and TikTok Creative Center only"
    name, site = SPY_TOOLS.get(value, (value, None))
    return f"{name}" + (f" ({site}), signed in in the student's Chrome" if site else ", signed in in the student's Chrome")


# --- the Claude in Chrome extension -----------------------------------------------------------------------------------
CLAUDE_EXTENSION = "fcoeoabgfenejglbffodgkkbkcdhcgfn"   # "Claude" in the Chrome Web Store (checked 2026-12-18)
STORE_URL = f"https://chromewebstore.google.com/detail/{CLAUDE_EXTENSION}"


def _browser_dirs():
    if kit.WINDOWS:
        base = os.environ.get("LOCALAPPDATA") or ""
        return [("Chrome", os.path.join(base, "Google", "Chrome", "User Data")),
                ("Edge", os.path.join(base, "Microsoft", "Edge", "User Data"))]
    if kit.MAC:
        base = os.path.join(kit.HOME, "Library", "Application Support")
        return [("Chrome", os.path.join(base, "Google", "Chrome")), ("Edge", os.path.join(base, "Microsoft Edge"))]
    return [("Chrome", os.path.join(kit.HOME, ".config", "google-chrome"))]


def _extension_ids():
    """The store id, and any id Claude's native-messaging host allows (it lists the extensions that may talk to it)."""
    ids = {CLAUDE_EXTENSION}
    for _, d in _browser_dirs():
        for m in glob.glob(os.path.join(d, "NativeMessagingHosts", "com.anthropic.*.json")):
            try:
                with open(m, encoding="utf-8") as f:
                    for origin in json.load(f).get("allowed_origins", []):
                        ids.add(origin.rstrip("/").rsplit("/", 1)[-1])
            except (OSError, ValueError):
                pass
    return ids


def claude_extension():
    """(browser, profile, version) of the first Claude extension found in a Chrome or Edge profile, or None."""
    ids = _extension_ids()
    for browser, d in _browser_dirs():
        for ext in sorted(glob.glob(os.path.join(d, "*", "Extensions", "*"))):
            if os.path.basename(ext) not in ids:
                continue
            versions = sorted(os.listdir(ext)) if os.path.isdir(ext) else []
            if versions:
                profile = os.path.basename(os.path.dirname(os.path.dirname(ext)))
                return browser, profile, versions[-1].split("_")[0]
    return None
