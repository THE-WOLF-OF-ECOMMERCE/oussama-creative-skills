#!/usr/bin/env python3
"""doctor.py: checks everything the creative pack needs, on a Mac or a Windows PC, and prints a ✅ / ❌ list with the
fix for every ❌. It only looks: it installs nothing, changes nothing, and never prints a key.

  python3 doctor.py                    everything, grouped by the setup checklist (creative-setup's steps 1-7)
  python3 doctor.py --step 4           one checklist step only (after fixing it)
  python3 doctor.py --for short-podcast   what that skill needs: short-podcast takes its voices from Flow, so the
                                       voice step shows ➖ there
  python3 doctor.py --for educational-ad  its narrator is a Gemini voice that flow-mcp speaks: the voice step checks
                                       the Gemini key, and the voice provider shows ➖
  python3 doctor.py --for launch       the launch skill: everything, and research's ⚠️ (Claude in Chrome) becomes ❌
  python3 doctor.py --ci               on a CI runner: the Flow rows show ➖ (there is no Flow there)

The checklist steps:  1 apps · 2 flow-mcp · 3 Flow sign-in · 4 editing tools · 5 fonts · 6 voice · 7 research (the
launch skill's spy tool and Claude in Chrome) · (8 the test: smoke_test.py). Exit 0 when nothing is ❌ (⚠️ and ➖ never block), 1 otherwise.

On a Mac without the Command Line Tools, /usr/bin/git and swiftc are placeholders that open Apple's install window;
this script checks for the tools first and never runs them.
"""
import argparse
import glob
import json
import os
import platform
import re
import shutil
import sqlite3
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "shared", "edit-kit"))
sys.path.insert(0, KIT)
sys.path.insert(0, HERE)
import kit  # noqa: E402

STEPS = {1: "Apps", 2: "flow-mcp", 3: "Flow sign-in", 4: "Editing tools", 5: "Fonts", 6: "Voice", 7: "Research"}
FLOW_DIR = os.environ.get("FLOW_MCP_DIR") or os.path.join(kit.HOME, "flow-mcp")
FLOW_HOME = os.environ.get("FLOW_MCP_HOME") or os.path.join(kit.HOME, ".flow-mcp")
FILTERS = ("xfade", "loudnorm", "ebur128", "alimiter", "delogo", "gblur", "zoompan")
RESTART = "Then quit Claude Code (and VS Code) completely and open it again."

rows = []   # (step, icon, check, found, fix)


def row(step, kind, check, found, fix=""):
    icon = {"ok": "✅", "bad": "❌", "warn": "⚠️", "skip": "➖"}[kind]
    rows.append((step, icon, check, found, fix if kind != "ok" else ""))


def run(cmd, timeout=30):
    """(returncode, output) of a command; (None, why) when it can't start or times out."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return r.returncode, (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired:
        return None, "timed out"
    except OSError as e:
        return None, str(e)


def shown(path):
    """A path as the student can paste it into Claude Code's shell: $HOME on a Mac, forward slashes on Windows."""
    path = os.path.abspath(path)
    if kit.WINDOWS:
        return path.replace("\\", "/")
    return "$HOME" + path[len(kit.HOME):] if path.startswith(kit.HOME + os.sep) else path


def py(script, *args):
    return " ".join(["python3", f'"{shown(script)}"', *args])


def install(mac, win):
    """The install command for this system: Homebrew on a Mac, winget on Windows."""
    if kit.WINDOWS:
        return f"winget install -e --id {win} --accept-package-agreements --accept-source-agreements"
    return mac


# --- 1. apps ----------------------------------------------------------------------------------------------------------
def mac_clt():
    """(works, swift version or what's wrong). On a Mac without them, /usr/bin/git and swiftc are placeholders that open
    Apple's install window, so this looks for swiftc in the developer folder first and never runs a placeholder."""
    devdir = run(["xcode-select", "-p"])[1] if shutil.which("xcode-select") else ""
    swiftc = next((c for c in (os.path.join(devdir, "usr", "bin", "swiftc"),
                               os.path.join(devdir, "Toolchains", "XcodeDefault.xctoolchain", "usr", "bin", "swiftc"))
                   if devdir and os.path.isfile(c)), None)
    if not swiftc:
        return False, None
    rc, out = run([swiftc, "--version"])
    if rc != 0:
        return False, (out.splitlines() or ["?"])[0][:70]
    v = re.search(r"Swift version ([\d.]+)", out)
    return True, v.group(1) if v else "?"


def step_apps(a, clt):
    s = 1
    if kit.MAC:
        row(s, "ok", "macOS", f"{platform.mac_ver()[0]} ({platform.machine()})")
        works, what = clt
        if works:
            row(s, "ok", "Command Line Tools", f"Swift {what}")
        elif what:
            row(s, "bad", "Command Line Tools", f"swiftc is there but won't run: {what}",
                "If it mentions a licence: sudo xcodebuild -license accept   (the student runs it in Terminal: it asks "
                "for the Mac password)")
        else:
            row(s, "bad", "Command Line Tools", "not installed (they bring git, and the Mac's cutout tool)",
                "xcode-select --install\nA window opens: click Install, accept, and wait until it says done (5-15 min).")
        clt = works
        brew = shutil.which("brew") or next((b for b in ("/opt/homebrew/bin/brew", "/usr/local/bin/brew") if os.path.isfile(b)), None)
        if brew and shutil.which("brew"):
            row(s, "ok", "Homebrew", (run([brew, "--version"])[1].splitlines() or ["?"])[0].replace("Homebrew ", ""))
        elif brew:
            row(s, "bad", "Homebrew", f"installed at {brew} but not on your PATH",
                f"echo 'eval \"$({brew} shellenv)\"' >> ~/.zprofile\n{RESTART}")
        else:
            row(s, "bad", "Homebrew", "not installed",
                "The student runs this in the Terminal app (it asks for the Mac password, which only they type):\n"
                '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"\n'
                "At the end it prints 'Next steps' with two lines to copy: run them, then reopen Claude Code.")
    elif kit.WINDOWS:
        rel, ver = platform.release(), platform.version()
        build = int(ver.split(".")[-1]) if ver.split(".")[-1].isdigit() else 0
        row(s, "ok", "Windows", f"Windows {'11' if build >= 22000 else rel} (build {build}, {platform.machine()})")
        if shutil.which("winget"):
            row(s, "ok", "winget", "the Windows package manager is there")
        elif a.ci:
            row(s, "skip", "winget", "not on this CI image")
        else:
            row(s, "bad", "winget", "not found (it installs the tools below)",
                "Install 'App Installer' from the Microsoft Store: https://apps.microsoft.com/detail/9NBLGGH4NNS1\n" + RESTART)
    else:
        row(s, "bad", "System", f"{platform.system()} isn't supported yet", "The pack runs on a Mac or a Windows PC.")
        return False
    clt = clt[0] if isinstance(clt, tuple) else clt

    v = sys.version_info
    if v >= (3, 9):
        row(s, "ok", "Python", f"{v.major}.{v.minor}.{v.micro}")
    else:
        row(s, "bad", "Python", f"{v.major}.{v.minor} (needs 3.9 or newer)",
            install("xcode-select --install", "Python.PythonInstallManager") + ("\nthen: py install 3.13" if kit.WINDOWS else ""))
    if kit.WINDOWS:   # every skill runs `python3`: the Python install manager gives that command, the Store stub doesn't
        rc, out = run(["python3", "-c", "import sys; print(sys.version_info >= (3, 9))"], timeout=20)
        if rc == 0 and out.strip().endswith("True"):
            row(s, "ok", "python3 command", "works")
        else:
            row(s, "bad", "python3 command", "missing, or it opens the Microsoft Store",
                install("", "Python.PythonInstallManager") + "\nthen: py install 3.13\n" + RESTART)

    git = shutil.which("git")
    if kit.MAC and not clt:
        row(s, "bad", "Git", "comes with the Command Line Tools", "Install the Command Line Tools first (above).")
    elif git:
        row(s, "ok", "Git", run([git, "--version"])[1].replace("git version ", "")[:30])
    else:
        row(s, "bad", "Git", "not installed", install("xcode-select --install", "Git.Git") + "\n" + RESTART)

    node = shutil.which("node")
    if node:
        nv = run([node, "-v"])[1]
        major = int(re.sub(r"^v(\d+).*", r"\1", nv) or 0) if re.match(r"^v\d+", nv) else 0
        if major >= 22:
            row(s, "ok", "Node.js", nv)
        else:
            row(s, "bad", "Node.js", f"{nv} (flow-mcp needs 22 or newer)", install("brew upgrade node", "OpenJS.NodeJS.LTS"))
    else:
        row(s, "bad", "Node.js", "not installed", install("brew install node", "OpenJS.NodeJS.LTS") + ("\n" + RESTART if kit.WINDOWS else ""))

    chrome = find_chrome()
    if chrome:
        row(s, "ok", "Google Chrome", chrome)
    else:
        row(s, "bad", "Google Chrome", "not installed (flow-mcp and the overlays use it)",
            install("brew install --cask google-chrome", "Google.Chrome") + "\n(or download it from https://www.google.com/chrome/)")

    gh = shutil.which("gh")
    if gh and run([gh, "auth", "status"], timeout=20)[0] == 0:
        row(s, "ok", "GitHub (gh)", "signed in: pack updates work")
    elif gh:
        row(s, "warn", "GitHub (gh)", "not signed in: pack updates will fail", "gh auth login   then   gh auth setup-git")
    else:
        row(s, "warn", "GitHub (gh)", "not installed: needed to download pack updates",
            install("brew install gh", "GitHub.cli") + "\nthen: gh auth login   and   gh auth setup-git")
    return clt


def find_chrome():
    env = os.environ.get("CREATIVE_PACK_CHROME") or os.environ.get("FLOW_MCP_CHROME")
    places = [env] if env else []
    if kit.MAC:
        places += ["/Applications/Google Chrome.app", os.path.join(kit.HOME, "Applications", "Google Chrome.app")]
    elif kit.WINDOWS:
        for base in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)"), os.environ.get("LOCALAPPDATA")):
            if base:
                places.append(os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"))
    return next((p for p in places if p and os.path.exists(p)), None)


# --- 2. flow-mcp ------------------------------------------------------------------------------------------------------
def step_flow(a):
    s = 2
    if a.ci:
        row(s, "skip", "flow-mcp", "not checked on CI")
        return
    clone = f"cd ~ && git clone https://github.com/GTAI-1/flow-mcp.git && cd flow-mcp && npm install && npm run build"
    build = f'cd "{shown(FLOW_DIR)}" && npm install && npm run build'
    index = os.path.join(FLOW_DIR, "dist", "index.js")
    if not os.path.isdir(FLOW_DIR):
        row(s, "bad", "flow-mcp", "not downloaded", clone)
    elif not os.path.isdir(os.path.join(FLOW_DIR, "node_modules", "playwright-core")):
        row(s, "bad", "flow-mcp", "downloaded but not installed", build)
    elif not os.path.isfile(index):
        row(s, "bad", "flow-mcp", "installed but not built", f'cd "{shown(FLOW_DIR)}" && npm run build')
    else:
        try:
            with open(os.path.join(FLOW_DIR, "package.json"), encoding="utf-8") as f:
                ver = json.load(f).get("version", "?")
        except (OSError, ValueError):
            ver = "?"
        row(s, "ok", "flow-mcp", f"{ver} in {FLOW_DIR}")

    # Up to date with GitHub? Flow changes its page often and flow-mcp follows it: a copy from before Flow's December
    # update (2026-12-07) can't pick an image shape at all. ls-remote only reads.
    git = shutil.which("git")
    if git and os.path.isdir(os.path.join(FLOW_DIR, ".git")):
        here = run([git, "-C", FLOW_DIR, "rev-parse", "HEAD"])[1]
        rc, out = run([git, "-C", FLOW_DIR, "ls-remote", "origin", "HEAD"], timeout=15)
        there = out.split()[0] if rc == 0 and out else ""
        if not there:
            row(s, "skip", "flow-mcp version", "couldn't reach GitHub to compare")
        elif here == there or run([git, "-C", FLOW_DIR, "merge-base", "--is-ancestor", there, "HEAD"])[0] == 0:
            row(s, "ok", "flow-mcp version", "up to date with GitHub")
        else:
            row(s, "warn", "flow-mcp version", "behind GitHub: an old copy breaks when Flow changes its page",
                f'cd "{shown(FLOW_DIR)}" && git pull && npm install && npm run build\n'
                "Then in Claude Code: /mcp → flow → Reconnect. If git pull refuses (local changes), send the message to Oussama.")

    # An update only counts once the Flow server restarts (the zakham run, 2026-12-13).
    if os.path.isfile(index):
        starts = server_starts(index)
        if starts:
            if min(starts) < os.path.getmtime(index):
                row(s, "warn", "flow-mcp running", "the Flow server started before the last update: it runs the old code",
                    "In Claude Code: /mcp → flow → Reconnect, in every open Claude window. If it stays: quit Claude Code "
                    "(and VS Code) and the Claude app completely, then open them again.")
            else:
                row(s, "ok", "flow-mcp running", "the Flow server runs the current build")

    add = f'claude mcp add flow -s user -- node "{shown(index)}"\n{RESTART}'
    claude = shutil.which("claude")
    cfg = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or kit.HOME, ".claude.json")
    if claude:
        rc, out = run([claude, "mcp", "get", "flow"], timeout=25)
        if rc is None:
            row(s, "warn", "Flow in Claude Code", "the check timed out", "Ask Claude to run flow_status: it answers if Flow is connected.")
        elif "Connected" in out:
            row(s, "ok", "Flow in Claude Code", "connected")
        elif re.search(r"No MCP server|not found", out, re.I):
            row(s, "bad", "Flow in Claude Code", "not connected", add)
        else:
            why = next((l.strip() for l in out.splitlines() if re.search(r"status|error", l, re.I)), "")[:60]
            row(s, "bad", "Flow in Claude Code", f"registered but won't start: {why}",
                f"Check flow-mcp above, then: claude mcp remove flow -s user\n{add}")
    else:
        try:
            with open(cfg, encoding="utf-8") as f:
                flow = json.load(f).get("mcpServers", {}).get("flow")
        except (OSError, ValueError):
            flow = None
        if not flow:
            row(s, "bad", "Flow in Claude Code", "not connected", add)
        elif os.path.isfile((flow.get("args") or [""])[0]):
            row(s, "ok", "Flow in Claude Code", "registered (connection is checked with flow_status)")
        else:
            row(s, "bad", "Flow in Claude Code", "registered, but it points to a missing file",
                f"claude mcp remove flow -s user\n{add}")


def server_starts(index):
    """Start times (epoch) of running flow-mcp servers; [] when none or when it can't tell."""
    starts = []
    if kit.MAC:
        rc, out = run(["ps", "-axo", "lstart=,command="], timeout=10)
        for line in (out.splitlines() if rc == 0 else []):
            if index in line:
                try:
                    starts.append(time.mktime(time.strptime(" ".join(line.split()[:5]), "%a %b %d %H:%M:%S %Y")))
                except ValueError:
                    pass
    elif kit.WINDOWS:
        ps = ("Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | Where-Object { $_.CommandLine -like "
              "'*flow-mcp*index.js*' } | ForEach-Object { [int64](($_.CreationDate.ToUniversalTime() - "
              "[datetime]'1970-01-01').TotalSeconds) }")
        rc, out = run(["powershell", "-NoProfile", "-Command", ps], timeout=20)
        starts = [int(x) for x in out.split() if x.isdigit()] if rc == 0 else []
    return starts


# Chrome puts these two in every new profile; neither touches Flow's page.
CHROME_OWN = {"ghbmnnjooekpmoecnnnilnnbdlolhkhi", "nmmhkkegccagdldgiimedpiccmgmieda"}


# A VPN changes where Google sees Flow's traffic come from, and an ad blocker changes the page: both are a bot-check
# risk (Oussama, 2026-12-21, after a real bot check on an account whose Flow Chrome had Urban VPN and AdBlock).
RISKY = re.compile(r"vpn|proxy|ad.?block|ublock|adguard|ghostery|privacy badger|ad.?remover|block ads", re.I)
REMOVE = ("Remove them: in Flow's own Chrome window (the one you signed in to Flow with), type chrome://extensions in "
          "the address bar and press Enter. On each one, click Remove, then Remove again. Flow doesn't need any of "
          "them; your everyday Chrome keeps its own.")


def risky_extensions(names):
    """The VPN and ad-blocking extensions among names: a bot-check risk in Flow's Chrome."""
    return [n for n in names if RISKY.search(n)]


def flow_extensions(profile):
    """Names of the extensions installed in Flow's Chrome profile, Chrome's own two left out."""
    root = os.path.join(profile, "Default", "Extensions")
    names = []
    for ext in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        if ext in CHROME_OWN or not os.path.isdir(os.path.join(root, ext)):
            continue
        vers = sorted(v for v in os.listdir(os.path.join(root, ext)) if os.path.isfile(os.path.join(root, ext, v, "manifest.json")))
        if not vers:
            continue
        d = os.path.join(root, ext, vers[-1])
        try:
            m = json.load(open(os.path.join(d, "manifest.json"), encoding="utf-8-sig"))
            name = m.get("name") or ext
            if name.startswith("__MSG_"):      # the name is in the extension's own translations
                key = name[6:-2].lower()
                for loc in (m.get("default_locale") or "en", "en", "en_US"):
                    try:
                        msgs = json.load(open(os.path.join(d, "_locales", loc, "messages.json"), encoding="utf-8-sig"))
                    except (OSError, ValueError):
                        continue
                    hit = next((v.get("message") for k, v in msgs.items() if k.lower() == key), None)
                    if hit:
                        name = hit
                        break
        except (OSError, ValueError):
            name = ext
        names.append(name if not name.startswith("__MSG_") else ext)
    return names


# --- 3. Flow sign-in --------------------------------------------------------------------------------------------------
def step_signin(a):
    s = 3
    if a.ci:
        row(s, "skip", "Flow sign-in", "not checked on CI")
        return
    login = (f'cd "{shown(FLOW_DIR)}" && npm run login\nA separate Chrome window opens: sign in to Google there, open or '
             "create a Flow project, leave the window open.")
    profile = os.path.join(FLOW_HOME, "chrome-profile")
    if not os.path.isdir(profile):
        row(s, "bad", "Flow sign-in", "never signed in", login)
    else:
        n = None
        for db in (os.path.join(profile, "Default", "Network", "Cookies"), os.path.join(profile, "Default", "Cookies")):
            if os.path.isfile(db):
                try:   # counts Google's sign-in cookies by name only; their values are encrypted and never read
                    uri = "file:" + db.replace("\\", "/").replace("?", "%3f") + "?immutable=1"
                    with sqlite3.connect(uri, uri=True, timeout=5) as c:
                        n = c.execute("select count(*) from cookies where host_key like '%google.com' and "
                                      "name in ('SID','__Secure-1PSID')").fetchone()[0]
                except sqlite3.Error:
                    n = None   # Windows locks the file while Flow's Chrome is open
                break
        if n:
            row(s, "ok", "Flow sign-in", "signed in to Google in Flow's Chrome")
        elif n == 0:
            row(s, "bad", "Flow sign-in", "Flow's Chrome is not signed in", login)
        else:
            row(s, "warn", "Flow sign-in", "can't tell from here", "Ask Claude to run flow_status: it shows whether you are signed in.")

    names = flow_extensions(profile)
    risky = risky_extensions(names)
    others = [n for n in names if n not in risky]
    if risky:
        row(s, "warn", "Flow's Chrome: VPN or ad blocker", f"bot-check risk: {', '.join(risky)[:120]}",
            "A VPN changes where Google sees Flow's traffic come from, and an ad blocker changes Flow's page: both can "
            "set off Google's bot check (\"We noticed some unusual activity\").\n" + REMOVE)
    if others:
        row(s, "warn", "Flow's Chrome extensions", f"{len(others)} more: {', '.join(others)[:120]}",
            "Google's bot-check message says extensions that change the page can cause it. Remove the ones Flow "
            "doesn't need the same way (chrome://extensions in Flow's Chrome window, Remove).")
    elif not risky and os.path.isdir(profile):
        row(s, "ok", "Flow's Chrome extensions", "none that change the page")

    flowq = os.path.join(KIT, "flowq.py")
    if os.path.isfile(flowq) and os.path.isfile(os.path.join(FLOW_HOME, "token")):
        rc, out = run([sys.executable, flowq, "check"], timeout=30)
        q = out.splitlines()[-1] if out else ""
        if q.startswith("✅ "):
            row(s, "ok", "Flow queue", q[2:])
        elif "stuck" in q:
            row(s, "bad", "Flow queue", "a clip has been running too long: flow-mcp is stuck",
                "In Claude Code type /mcp, choose the flow server and Reconnect (or quit and reopen Claude Code).\n"
                "Then ask Claude to run flowq.py recover: Flow often finished the clip, and it is saved without new credits.")
        elif "doesn't answer" in q or "restarted" in q:
            row(s, "skip", "Flow queue", "flow-mcp isn't running in a Claude Code session right now",
                "It starts with Claude Code. If Claude says Flow doesn't answer: /mcp → flow → Reconnect.")
        elif "signed out" in q:
            row(s, "bad", "Flow queue", "Flow is signed out", login)
        else:
            row(s, "warn", "Flow queue", (q[2:] if q[:1] in "❌" else q)[:70] or "no answer", "Ask Claude to run flow_status.")
    else:
        row(s, "skip", "Flow queue", "checked once flow-mcp has run in Claude Code")


# --- 4. editing tools -------------------------------------------------------------------------------------------------
def step_tools(a, clt):
    s = 4
    import fetch
    import render
    ff, fp = shutil.which("ffmpeg"), shutil.which("ffprobe")
    if ff and fp:
        rc, out = run([ff, "-version"])
        ver = out.split()[2] if rc == 0 and len(out.split()) > 2 else "?"
        have = run([ff, "-hide_banner", "-filters"])[1]
        missing = [f for f in FILTERS if not re.search(rf"^ \S+ {f} ", have, re.M)]
        if missing:
            row(s, "bad", "ffmpeg", f"{ver} is missing filters: {' '.join(missing)}", install("brew upgrade ffmpeg", "Gyan.FFmpeg"))
        else:
            row(s, "ok", "ffmpeg", ver)
    else:
        row(s, "bad", "ffmpeg", "not installed", install("brew install ffmpeg", "Gyan.FFmpeg"))

    wc = shutil.which("whisper-cli")
    get_whisper = py(os.path.join(KIT, "fetch.py"), "whisper") if kit.WINDOWS else "brew install whisper-cpp"
    if not wc:
        row(s, "bad", "whisper-cli", "not installed (it checks every voice line)", get_whisper)
    else:
        rc, out = run([wc, "-h"], timeout=20)
        if kit.WINDOWS and rc in (3221225781, -1073741515):   # a DLL is missing: Microsoft's C++ runtime
            row(s, "bad", "whisper-cli", "won't start: Microsoft's Visual C++ runtime is missing",
                install("", "Microsoft.VCRedist.2015+.x64"))
        elif rc is None or "usage" not in out.lower():
            row(s, "bad", "whisper-cli", f"won't start ({out.splitlines()[0][:60] if out else rc})", get_whisper)
        else:
            row(s, "ok", "whisper-cli", wc)

    if fetch.model_ok():
        row(s, "ok", "Whisper model", f"{os.path.basename(fetch.MODEL)} (574 MB)")
    else:
        part = fetch.MODEL + ".part"
        got = os.path.getsize(part) // 1_000_000 if os.path.isfile(part) else 0
        row(s, "bad", "Whisper model", f"incomplete download ({got} of 574 MB)" if got else "not downloaded (574 MB)",
            py(os.path.join(KIT, "fetch.py"), "model") + "   (a few minutes; it carries on if it stops)")

    pw = render.find_playwright()
    if pw and render.installed_version() == render.PLAYWRIGHT_CORE:
        row(s, "ok", "Overlay renderer", f"playwright-core {render.PLAYWRIGHT_CORE}")
    elif pw:
        row(s, "warn", "Overlay renderer", "uses flow-mcp's playwright-core for now", py(os.path.join(KIT, "render.py"), "setup"))
    else:
        row(s, "bad", "Overlay renderer", "playwright-core isn't installed", py(os.path.join(KIT, "render.py"), "setup") +
            "   (needs Node.js)")

    if kit.MAC:   # Vision cutouts (lift.swift) and, until every skill uses render.py, the Swift overlays
        if not clt:
            row(s, "skip", "Mac cutout tools", "need the Command Line Tools first")
        else:
            out_dir = os.environ.get("CREATIVE_PACK_BIN") or os.path.join(kit.CACHE, "bin")
            stale = [os.path.basename(f)[:-6] for f in glob.glob(os.path.join(KIT, "*.swift"))
                     if not (os.path.isfile(os.path.join(out_dir, os.path.basename(f)[:-6]))
                             and os.path.getmtime(os.path.join(out_dir, os.path.basename(f)[:-6])) >= os.path.getmtime(f))]
            if stale:
                row(s, "warn", "Mac cutout tools", "not built yet: " + " ".join(sorted(stale)),
                    f'bash "{shown(os.path.join(KIT, "build.sh"))}"   (about a minute; edits also run it by themselves)')
            else:
                row(s, "ok", "Mac cutout tools", f"built in {out_dir}")


# --- 5. fonts ---------------------------------------------------------------------------------------------------------
def step_fonts(a):
    s = 5
    import fetch
    import render
    try:
        f = render.find_font()
        note = " (CREATIVE_PACK_FONT)" if os.environ.get("CREATIVE_PACK_FONT") else ""
        row(s, "ok", "Thmanyah Sans font", f"{f['family']} {f['style']}{note}")
    except SystemExit as e:
        how = ("right-click each .otf file and choose Install" if kit.WINDOWS else "double-click each .otf file and click Install")
        row(s, "bad", "Thmanyah Sans font", str(e).split(".")[0][:80],
            f"Download it free from https://font.thmanyah.com/ (the official site asks for an email; ads are allowed),\n"
            f"unzip it, then {how}. Install at least the Regular and Bold files.")
    if kit.WINDOWS:
        if fetch.emoji_ok():
            row(s, "ok", "Emoji font", "Noto Color Emoji (pinned, with its licence)")
        else:
            row(s, "bad", "Emoji font", "Noto Color Emoji isn't downloaded (the overlays' emoji)",
                py(os.path.join(KIT, "fetch.py"), "emoji") + "   (5 MB)")


# --- 6. voice ---------------------------------------------------------------------------------------------------------
def step_voice(a):
    s = 6
    import voice
    from save_key import saved
    save = lambda p: py(os.path.join(HERE, "save_key.py"), p)
    mcp_add = lambda p: (py(os.path.join(HERE, "save_key.py"), "mcp", p) + "\nThen quit and reopen Claude Code. "
                         + voice.SIGN_IN.format(name=voice.MCP[p][0], who=voice.NAMES[p]))
    ad = a.skill in ("cloning", "animation")
    if a.skill == "short-podcast":
        row(s, "skip", "Voice provider", "not needed for short-podcast (its voices come from Flow)")
        return
    if a.skill == "educational-ad":
        voice_narrator(s, save, saved)
        return
    chosen = voice.provider()
    if chosen is None:
        later = [p for p in voice.PROVIDERS if saved(voice.KEYS[p])]
        if later:
            row(s, "bad", "Voice provider", f"{voice.NAMES[later[0]]} key saved, but this window started before it",
                "Quit Claude Code (and VS Code) completely and open it again.")
        else:
            row(s, "bad", "Voice provider", "not linked yet: your own Fish Audio or ElevenLabs account, by key or MCP",
                f"creative-setup's voice step. By API key: {save('fish')}   or   {save('elevenlabs')}\n(a window with "
                "a hidden field opens for the key; never paste a key into the chat)\nOr through the provider's MCP "
                f"server, no key: {py(os.path.join(HERE, 'save_key.py'), 'mcp', 'fish')}   or   "
                f"{py(os.path.join(HERE, 'save_key.py'), 'mcp', 'elevenlabs')}")
        voice_gemini(s, save)
        return
    name = voice.NAMES[chosen]
    has_key = bool(voice.key(chosen))
    works, line = voice.check(chosen) if has_key else (False, "no key")
    server = voice.mcp_server(chosen)
    status = (voice.mcp_status(server) if not a.ci else "unknown") if server and not works else None
    if works:
        head, *warns = line.split(" · ")
        row(s, "ok", "Voice provider", f"{name} by API key: {head}")
        for w in warns:
            row(s, "warn", "Voice model" if "FISH_MODEL" in w else "Voice plan", w.replace("⚠️", "").strip(),
                voice.PLAN_FIX[chosen] if "FISH_MODEL" not in w else
                f"Remove the FISH_MODEL setting (the default is {voice.FISH_PAID}), then reopen Claude Code.")
        if chosen == "fish" and ad:
            try:
                credit = voice.fish_wallet()["credit"]
            except (OSError, ValueError):
                credit = None
            if credit is not None and credit <= 0 and not voice.free_model():
                row(s, "bad", "Fish API credit", f"$0.00: the paid model {voice.FISH_MODEL} answers 402 without it",
                    "Top up API credit in your fish.audio account (or take a paid plan), then run the check again.")
    elif status == "connected":
        row(s, "ok", "Voice provider", f"{name} through MCP ({server}): signed in")
        row(s, "skip", "Voice plan", f"not visible from here: before the first line Claude calls {voice.TOOLS[chosen]['plan']}"
            " (ads need a paid plan)")
        if has_key:
            row(s, "bad", "Voice key", f"{voice.KEYS[chosen]} is set but refused ({line.split(':')[0]}), and the "
                "scripts use a key before MCP", f"Remove it, then reopen Claude Code: "
                f"{py(os.path.join(HERE, 'save_key.py'), 'remove', chosen)}")
    elif status == "sign-in":
        row(s, "bad", "Voice provider", f"{name}'s MCP server ({server}) is added but not signed in yet",
            voice.SIGN_IN.format(name=server, who=name))
    elif status == "unknown":
        row(s, "warn", "Voice provider", f"{name}'s MCP server ({server}) is added; its sign-in isn't checked here",
            f"/mcp shows it connected; Claude can also call {voice.TOOLS[chosen]['plan']}.")
    elif status in ("failed", "missing"):
        row(s, "bad", "Voice provider", f"{name}'s MCP server ({server}) doesn't answer",
            f"/mcp shows why. Or remove it (claude mcp remove {server} -s user) and add it again: {mcp_add(chosen)}")
    elif line == "no key" and saved(voice.KEYS[chosen]):
        row(s, "bad", "Voice provider", f"{name} key saved, but this window started before it",
            "Quit Claude Code (and VS Code) completely and open it again.")
    elif line == "no key":
        row(s, "bad", "Voice provider", f"CREATIVE_PACK_VOICE asks for {name}, but it isn't linked (no key, no MCP)",
            f"By API key: {save(chosen)}\nOr through MCP: {mcp_add(chosen)}")
    else:
        other = next((q for q in voice.PROVIDERS if q != chosen and voice.key(q) and voice.check(q)[0]), None)
        fix = (f"your {voice.NAMES[other]} key works: switch to it with "
               + py(os.path.join(HERE, "save_key.py"), "use", other) + f"\nor save a new {name} key: "
               if other else "") + save(chosen)
        row(s, "bad", "Voice provider", f"{name}: {line}"[:110], fix)
    if chosen == "fish" and has_key:
        try:
            import fishaudio  # noqa: F401
            import importlib.metadata as m
            row(s, "ok", "Fish Audio SDK", "fish-audio-sdk " + m.version("fish-audio-sdk"))
        except ImportError:
            import sysconfig
            managed = os.path.exists(os.path.join(sysconfig.get_path("stdlib"), "EXTERNALLY-MANAGED"))
            row(s, "bad", "Fish Audio SDK", "not installed",
                "python3 -m pip install --user " + ("--break-system-packages " if managed else "") + "fish-audio-sdk"
                + ("\n(Homebrew's python3 refuses plain installs; --user keeps it in your own folder.)" if managed else ""))
    voice_gemini(s, save)


def voice_gemini(s, save):
    if os.environ.get("GEMINI_API_KEY"):
        row(s, "ok", "Gemini voices", "GEMINI_API_KEY set (optional for animation; educational-ad's narrator)")
    else:
        row(s, "skip", "Gemini voices", "optional (animation can offer Gemini's voices; educational-ad needs them)",
            save("gemini"))


FLOW_GEMINI_KEY = os.path.join(os.path.expanduser("~"), ".flow-mcp", "gemini-key")   # flow-mcp's own panel saves it here


def voice_narrator(s, save, saved):
    """educational-ad: the narrator is a Gemini voice spoken by flow-mcp's flow_narrate, which reads GEMINI_API_KEY,
    else its own key file. Fish Audio and ElevenLabs aren't needed. Only whether a key is there: never its value."""
    try:
        with open(FLOW_GEMINI_KEY, encoding="utf-8") as f:
            in_file = len(f.read().strip()) >= 20
    except OSError:
        in_file = False
    if os.environ.get("GEMINI_API_KEY", "").strip():
        row(s, "ok", "Gemini voices", "GEMINI_API_KEY set: educational-ad's narrator (flow_narrate)")
    elif in_file:
        row(s, "ok", "Gemini voices", "flow-mcp's own Gemini key is saved: educational-ad's narrator (flow_narrate)")
    elif saved("GEMINI_API_KEY"):
        row(s, "bad", "Gemini voices", "Gemini key saved, but this window started before it",
            "Quit Claude Code (and VS Code) completely and open it again.")
    else:
        row(s, "bad", "Gemini voices", "educational-ad's narrator is a Gemini voice: no key yet",
            save("gemini") + "   (a free key from https://aistudio.google.com/apikey)")
    row(s, "skip", "Voice provider", "not needed for educational-ad (its narrator is a Gemini voice, spoken by flow-mcp)")


# --- 7. research (the launch skill) ----------------------------------------------------------------------------------
def step_research(a):
    """The launch skill researches in the student's own Chrome, through Claude in Chrome, and asks once about a spy
    tool. Only launch needs it: for the other skills it shows ➖, and with no --for a missing extension is ⚠️."""
    s = 7
    if a.skill and a.skill != "launch":
        row(s, "skip", "Research", f"not needed for {a.skill} (only the launch skill researches)")
        return
    sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "launch", "scripts")))
    import launchlib
    spy = launchlib.spy()
    if spy is None:
        row(s, "warn", "Spy tool", "not asked yet",
            "Ask the student once: «عندك أداة تجسس على الإعلانات (Minea, WinningHunter…)؟» then save the answer:\n"
            + py(os.path.join(HERE, "..", "..", "launch", "scripts", "research.py"), "spy", "<minea|winninghunter|none>"))
    else:
        row(s, "ok", "Spy tool", launchlib.spy_label(spy))
    if a.ci:
        row(s, "skip", "Claude in Chrome", "not on a CI runner")
        return
    ext = launchlib.claude_extension()
    if ext:
        row(s, "ok", "Claude in Chrome", f"the extension is in {ext[0]} ({ext[1]} profile), version {ext[2]}")
        row(s, "skip", "Chrome connected", "only the session can tell: /chrome shows it, and the Chrome tools are there")
    else:
        row(s, "bad" if a.skill == "launch" else "warn", "Claude in Chrome",
            "the extension isn't in Chrome or Edge (research reads Meta Ad Library and TikTok Creative Center with it)",
            f"Install it in your Chrome: {launchlib.STORE_URL}\nIt needs Claude Code signed in with a Claude plan "
            "(/login), not an API key. Then type /chrome in Claude Code and turn it on.")


def main(argv):
    kit.setup()
    ap = argparse.ArgumentParser(description="Check the creative pack's setup.")
    ap.add_argument("--step", type=int, choices=sorted(STEPS))
    ap.add_argument("--for", dest="skill", choices=["cloning", "short-podcast", "animation", "educational-ad", "launch"])
    ap.add_argument("--ci", action="store_true")
    a = ap.parse_args(argv)
    want = lambda n: a.step in (None, n)
    print("\n Creative pack: setup check\n")
    clt = mac_clt() if kit.MAC and (want(1) or want(4)) else (True, None)
    if want(1) and step_apps(a, clt) is False:
        return report(a)
    if want(2):
        step_flow(a)
    if want(3):
        step_signin(a)
    if want(4):
        step_tools(a, clt[0])
    if want(5):
        step_fonts(a)
    if want(6):
        step_voice(a)
    if want(7):
        step_research(a)
    return report(a)


def report(a):
    width = max(len(r[2]) for r in rows) + 2
    for n, title in STEPS.items():
        mine = [r for r in rows if r[0] == n]
        if not mine:
            continue
        print(f" {n}. {title}")
        for _, icon, check, found, fix in mine:
            print(f"   {icon}  {check:<{width}}{found}")
            for k, line in enumerate(fix.splitlines() if fix else []):
                print(f"      {'':<{width}}{'fix: ' if k == 0 else '     '}{line}")
        print()
    bad = sum(r[1] == "❌" for r in rows)
    warn = sum(r[1] == "⚠️" for r in rows)
    steps = "  ".join(f"{n} {'❌' if any(r[0] == n and r[1] == '❌' for r in rows) else '✅'}"
                      for n in STEPS if any(r[0] == n for r in rows))
    print(f" Checklist: {steps}")
    print(f" Result: {sum(r[1] == '✅' for r in rows)} ✅   {bad} ❌   {warn} ⚠️")
    if bad:
        print(" Not ready yet. Fix the ❌ lines from the top down: some need the one above them.\n"
              " In Claude Code, /creative-pack:creative-setup walks you through them one at a time.")
        return 1
    print(f" Ready: every tool {a.skill + ' needs' if a.skill else 'the ad skills need'} is here." if a.step is None
          else f" Step {a.step} ({STEPS[a.step]}) is done.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
