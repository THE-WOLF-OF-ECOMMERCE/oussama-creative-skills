#!/usr/bin/env python3
"""render.py: the pack's Arabic overlays as transparent PNGs, the same on a Mac and on Windows.

Headless Chrome draws them (render.js, through playwright-core): Arabic shaping, right to left, in Thmanyah Sans. It
reads the same specs as the Swift renderers it replaces, so a skill switches by calling this instead:

  python3 render.py layers <spec.json>      lp2.swift's spec: {"sections": [{"out", "W", "H", "bg", "els": [...]}]}
  python3 render.py captions <states.json>  caption.swift's spec: {"W", "H", "centerY", "size", "states": [...]}
  python3 render.py cta <out dir> <icon.png> <name> <button> <pressed>    cta.swift: cta-0.png and cta-1.png
  python3 render.py check                   is everything there? Draws one test pill; exit 0 when it can render
  python3 render.py setup                   installs playwright-core (pinned) into the pack's cache, with npm

From Python: import render; render.layers(spec), render.captions(spec), render.cta(out_dir, icon, name, button, pressed).

What it needs:
- Google Chrome (the student's, which flow-mcp uses too) and Node.js.
- playwright-core, version PLAYWRIGHT_CORE: `render.py setup` installs it into ~/.cache/creative-pack/node.
  Until then it uses flow-mcp's copy (~/flow-mcp, or FLOW_MCP_DIR).
- The font: Thmanyah Sans, which each student downloads from font.thmanyah.com and installs. The renderer stops if
  it's missing; it never draws in another font. CREATIVE_PACK_FONT=<file> picks another font file (CI uses IBM Plex
  Sans Arabic, because Thmanyah's licence allows it only on the user's own devices).
  The font is read into memory only, never copied: its licence forbids making it extractable.
- Emoji: Apple's on a Mac. On Windows, Noto Color Emoji (vector, OFL 1.1), which `fetch.py emoji` downloads at a
  pinned version; without it Chrome falls back to Windows' own emoji (doctor.py flags it).
Fallback on a Mac: CREATIVE_PACK_RENDERER=swift draws with the Swift renderers this replaces (lp2, caption, cta, built
by build.sh), with the same specs, until the Chrome renderer has run on every skill.
Other settings: CREATIVE_PACK_CHROME=<chrome executable>, CREATIVE_PACK_NODE_MODULES=<folder with playwright-core>,
CREATIVE_PACK_EMOJI=<emoji font file> (any system; "none" turns the Windows one off).
"""
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402

PLAYWRIGHT_CORE = "1.63.0"   # the version flow-mcp uses with the same Chrome (2026-12)
FAMILY = "Thmanyah Sans"
NODE_DIR = os.path.join(kit.CACHE, "node")
YELLOW, REST = "rgb(249.9,193.8,25.5)", "rgb(140.25,102,12.75)"   # caption.swift's default box and unspoken words


class RenderError(SystemExit):
    pass


# --- the font -------------------------------------------------------------------------------------------------------
def _tables(data):
    n = struct.unpack(">H", data[4:6])[0]
    return {data[12 + 16 * i:16 + 16 * i].decode("latin-1"): struct.unpack(">II", data[20 + 16 * i:28 + 16 * i])
            for i in range(n)}


def _names(data, t):
    """name IDs 1, 2, 16, 17 (family, style, typographic family, typographic style)."""
    off = t["name"][0]
    _, count, start = struct.unpack(">HHH", data[off:off + 6])
    out = {}
    for i in range(count):
        pid, eid, lang, nid, ln, so = struct.unpack(">HHHHHH", data[off + 6 + 12 * i:off + 18 + 12 * i])
        if nid not in (1, 2, 16, 17):
            continue
        raw = data[off + start + so:off + start + so + ln]
        if pid == 3 or pid == 0:
            s = raw.decode("utf-16-be", "replace")
        elif pid == 1 and lang == 0:
            s = raw.decode("mac_roman", "replace")
        else:
            continue
        if pid == 1 and nid in out:
            continue
        out[nid] = s
    return out


def font_info(path):
    """Family, style and the vertical metrics AppKit uses (hhea), in em."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] not in (b"OTTO", b"\x00\x01\x00\x00", b"true"):
        raise RenderError(f"{path} is not an OpenType or TrueType font file")
    t = _tables(data)
    upm = struct.unpack(">H", data[t["head"][0] + 18:t["head"][0] + 20])[0]
    asc, desc, gap = struct.unpack(">hhh", data[t["hhea"][0] + 4:t["hhea"][0] + 10])
    n = _names(data, t)
    return dict(path=os.path.abspath(path), family=n.get(16) or n.get(1, ""), style=n.get(17) or n.get(2, ""),
                ascent=asc / upm, descent=-desc / upm, gap=max(gap, 0) / upm)


def font_dirs():
    home = kit.HOME
    if kit.WINDOWS:
        local, windir = os.environ.get("LOCALAPPDATA", ""), os.environ.get("WINDIR", r"C:\Windows")
        return [os.path.join(local, "Microsoft", "Windows", "Fonts"), os.path.join(windir, "Fonts")]
    if kit.MAC:
        return [os.path.join(home, "Library", "Fonts"), "/Library/Fonts"]
    return [os.path.join(home, ".local", "share", "fonts"), os.path.join(home, ".fonts"), "/usr/share/fonts",
            "/usr/local/share/fonts"]


def _match(paths, want):
    found = []
    for p in paths:
        try:
            info = font_info(p)
        except (OSError, KeyError, struct.error, RenderError):
            continue
        if info["family"].lower() == want:
            found.append(info)
    return found


def find_font(family=FAMILY):
    env = os.environ.get("CREATIVE_PACK_FONT")
    if env:
        if not os.path.isfile(env):
            raise RenderError(f"CREATIVE_PACK_FONT points to {env}, which doesn't exist")
        return font_info(env)
    want = family.lower()
    files = []
    for d in font_dirs():
        for root, _, names in os.walk(d):
            files += [os.path.join(root, f) for f in names if f.lower().endswith((".otf", ".ttf"))]
            if kit.MAC or kit.WINDOWS:
                break   # their font folders are flat
    key = want.split()[0]
    likely = [f for f in files if key in os.path.basename(f).lower()]
    found = _match(likely, want) or _match([f for f in files if f not in likely], want)   # renamed files: read them all
    for info in found:
        if info["style"].lower() == "regular":
            return info
    if found:
        raise RenderError(f"{family} is installed, but not its Regular style (found: "
                          f"{', '.join(i['style'] for i in found)}). Install thmanyah-sans-Regular too.")
    raise RenderError(f"The font {family} isn't installed. Download it from https://font.thmanyah.com (the site asks "
                      "for an email first), open the Regular file and click Install. Then run this again.")


def find_emoji():
    """The emoji font file to load before the system's emoji fonts, or None for the system's own."""
    env = os.environ.get("CREATIVE_PACK_EMOJI")
    if env:
        if env.lower() == "none":
            return None
        if not os.path.isfile(env):
            raise RenderError(f"CREATIVE_PACK_EMOJI points to {env}, which doesn't exist")
        return os.path.abspath(env)
    if kit.WINDOWS:
        import fetch
        if fetch.emoji_ok():
            return fetch.EMOJI
    return None


# --- node, playwright-core, chrome ------------------------------------------------------------------------------------
def find_playwright():
    env = os.environ.get("CREATIVE_PACK_NODE_MODULES")
    places = [env] if env else []
    places += [os.path.join(NODE_DIR, "node_modules"),
               os.path.join(os.environ.get("FLOW_MCP_DIR") or os.path.join(kit.HOME, "flow-mcp"), "node_modules")]
    for p in places:
        pkg = os.path.join(p, "playwright-core")
        if os.path.isfile(os.path.join(pkg, "package.json")):
            return pkg
    return None


def installed_version():
    pkg = os.path.join(NODE_DIR, "node_modules", "playwright-core", "package.json")
    try:
        with open(pkg, encoding="utf-8") as f:
            return json.load(f).get("version")
    except (OSError, ValueError):
        return None


def setup():
    if installed_version() == PLAYWRIGHT_CORE:
        print(f"playwright-core {PLAYWRIGHT_CORE} is already in {NODE_DIR}")
        return
    npm = kit.which("npm")
    if not npm:
        raise RenderError("npm isn't installed: install Node.js LTS first (creative-setup does it).")
    os.makedirs(NODE_DIR, exist_ok=True)
    r = subprocess.run([npm, "install", "--prefix", NODE_DIR, "--no-audit", "--no-fund", "--loglevel=error",
                        f"playwright-core@{PLAYWRIGHT_CORE}"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    if r.returncode:
        raise RenderError("npm could not install playwright-core: " + (r.stderr or r.stdout).strip()[-400:])
    print(f"playwright-core {PLAYWRIGHT_CORE} installed in {NODE_DIR}")


def _run(sections):
    node = kit.which("node")
    if not node:
        raise RenderError("Node.js isn't installed (creative-setup installs it).")
    pw = find_playwright()
    if not pw:
        raise RenderError("playwright-core isn't installed: run `python3 render.py setup` (creative-setup does it).")
    font = find_font()
    job = dict(font=font, playwright=pw, icons=os.path.join(HERE, "icons"), emoji=find_emoji(),
               chrome=os.environ.get("CREATIVE_PACK_CHROME", ""), sections=sections)
    fd, path = tempfile.mkstemp(suffix=".json", prefix="render-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(job, f, ensure_ascii=False)
        r = subprocess.run([node, os.path.join(HERE, "render.js"), path], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
    finally:
        os.remove(path)
    if r.returncode:
        msg = (r.stderr or r.stdout).strip().splitlines()
        msg = msg[-1] if msg else "no output"
        if "Chromium distribution 'chrome' is not found" in msg or "executable doesn't exist" in msg.lower():
            msg = "Google Chrome isn't installed (creative-setup installs it)."
        raise RenderError(msg)
    return len(sections)


def _need(path, what):
    if not path or not os.path.isfile(path):
        raise RenderError(f"{what} not found: {path}")
    return os.path.abspath(path)


# --- the Mac's Swift fallback -----------------------------------------------------------------------------------------
def swift_wanted():
    return kit.MAC and os.environ.get("CREATIVE_PACK_RENDERER", "").strip().lower() == "swift"


def _swift(tool, *args):
    built = subprocess.run(["bash", os.path.join(HERE, "build.sh")], capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
    if built.returncode:
        raise RenderError("build.sh failed: " + built.stderr.strip()[-300:])
    r = subprocess.run([os.path.join(built.stdout.strip().splitlines()[-1], tool), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode:
        raise RenderError(f"{tool} (Swift) failed: " + (r.stderr or r.stdout).strip()[-300:])


def _spec_file(spec):
    if isinstance(spec, str):
        return spec
    fd, path = tempfile.mkstemp(suffix=".json", prefix="spec-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False)
    return path


# --- the three renderers ----------------------------------------------------------------------------------------------
def layers(spec):
    """lp2.swift's spec, as a dict or a path to its JSON."""
    if swift_wanted():
        _swift("lp2", _spec_file(spec))
        return len(spec["sections"]) if isinstance(spec, dict) else 0
    if isinstance(spec, str):
        with open(spec, encoding="utf-8") as f:
            spec = json.load(f)
    secs = []
    for s in spec["sections"]:
        els = []
        for e in s.get("els", []):
            e = dict(e)
            if e.get("k") == "img":
                e["path"] = _need(e.get("path"), "image")
            els.append(e)
        secs.append(dict(kind="layers", out=os.path.abspath(s["out"]), W=s.get("W", 1080), H=s.get("H", 1440),
                         bg=s.get("bg"), els=els))
    return _run(secs)


def captions(spec):
    """caption.swift's spec: one full-frame PNG per state, a box with one caption line, spoken words in black."""
    if swift_wanted():
        _swift("caption", _spec_file(spec))
        return len(spec["states"]) if isinstance(spec, dict) else 0
    if isinstance(spec, str):
        with open(spec, encoding="utf-8") as f:
            spec = json.load(f)
    base = dict(kind="caption", W=spec["W"], H=spec["H"], centerY=spec["centerY"], size=spec["size"],
                boxColor=spec.get("boxColor") or YELLOW, spokenColor=spec.get("spokenColor") or "#000000",
                restColor=spec.get("restColor") or REST)
    return _run([dict(base, out=os.path.abspath(st["out"]), words=st["words"], spoken=st["spoken"])
                 for st in spec["states"]])


def cta(out_dir, icon, name, button, pressed):
    """cta.swift: cta-0.png (the button) and cta-1.png (pressed, blue, with a tap ring), 1080x1920."""
    if swift_wanted():
        return _swift("cta", out_dir, icon or "", name, button, pressed)
    icon = _need(icon, "CTA icon") if icon else None
    base = dict(kind="cta", W=1080, H=1920, icon=icon, name=name, button=button, pressed=pressed)
    return _run([dict(base, state=k, out=os.path.join(os.path.abspath(out_dir), f"cta-{k}.png")) for k in (0, 1)])


def check():
    """Prints what's there and draws one test pill. Exit 0 when the renderer works."""
    ok = True
    for label, fn in (("node", lambda: kit.which("node")), ("playwright-core", find_playwright)):
        v = fn()
        print(f" {'✅' if v else '❌'} {label:<16}{v or 'missing'}")
        ok &= bool(v)
    try:
        f = find_font()
        print(f" ✅ {'font':<16}{f['family']} {f['style']} ({f['path']})")
    except RenderError as e:
        print(f" ❌ {'font':<16}{e}")
        ok = False
    if not ok:
        return 1
    d = tempfile.mkdtemp(prefix="render-check-")
    out = os.path.join(d, "pill.png")
    try:
        layers({"sections": [{"out": out, "W": 1080, "H": 1920, "bg": "#00000000", "els": [
            dict(k="text", t="الإعداد جاهز ←", x=60, y=820, w=960, size=64, color="#1F5E43", bold=True,
                 align="center", box="#F4E7C3", pad=34, radius=44, shadow=True)]}]})
        good = os.path.getsize(out) > 1000
        print(f" {'✅' if good else '❌'} {'chrome':<16}drew a test pill")
        return 0 if good else 1
    except RenderError as e:
        print(f" ❌ {'chrome':<16}{e}")
        return 1
    finally:
        shutil.rmtree(d, ignore_errors=True)


def main(argv):
    kit.setup()
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, args = argv[0], argv[1:]
    try:
        if cmd == "layers" and len(args) == 1:
            print(f"rendered {layers(args[0])}")
        elif cmd == "captions" and len(args) == 1:
            print(f"rendered {captions(args[0])} states")
        elif cmd == "cta" and len(args) == 5:
            cta(*args)
            print("cta done")
        elif cmd == "check":
            return check()
        elif cmd == "setup":
            setup()
        else:
            print(__doc__)
            return 2
    except RenderError as e:
        print(f"render.py: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
