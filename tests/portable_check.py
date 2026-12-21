#!/usr/bin/env python3
"""Portability check for the pack's scripts. CI runs it on every OS; run it before each commit too.

A student's Windows PC reads and writes text in its own code page (cp1252 in most of Europe and the
Americas, cp1256 for Arabic Windows), not UTF-8. Python then crashes on the first Arabic word or emoji, or garbles it.
This check reads every .py file in the plugin (it never runs them) and flags:

  open-encoding     open() in text mode without encoding=
  binary-encoding   open() in binary mode with encoding= (a ValueError)
  path-encoding     .read_text() / .write_text() without encoding=
  subprocess-text   a subprocess call with text=True (or universal_newlines) but no encoding=
  mac-only-command  a command list that starts with bash, python3, open, say, swiftc, ...
  console-utf8      a script (any .py but the libraries in LIBS) that never calls kit.setup()
  js-home           process.env.HOME in a .js file (Windows has USERPROFILE; use os.homedir())
  aac-coder         an AAC encode without -aac_coder (use *kit.AAC: the default coder hung on Windows)

Exit 0: clean. Exit 1: findings, one line each (file:line rule what).
KNOWN lists findings that a later step of the Windows plan removes; each one names its step.
ALLOWED lists the ones that stay, each with its reason (Mac-only code that runs only behind kit.MAC).
"""
import ast
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "plugins" / "creative-pack"
SUBPROCESS = {"run", "check_output", "Popen", "call", "check_call"}
MAC_ONLY = {"bash", "sh", "zsh", "python3", "open", "afplay", "say", "osascript", "pbcopy", "pbpaste", "mdls",
            "sips", "ditto", "caffeinate", "swiftc", "xcrun", "brew"}

LIBS = {"kit.py", "words.py", "podlib.py", "anilib.py", "tts.py", "launchlib.py"}   # imported only, never run

# (path relative to SRC, rule) -> the step of the Windows plan that removes it
KNOWN = {
}

# (path relative to SRC, rule) -> why it stays
ALLOWED = {
    ("shared/edit-kit/lift.py", "mac-only-command"): "Apple Vision cutout, only behind kit.MAC",
    ("shared/edit-kit/render.py", "mac-only-command"): "the Swift fallback (CREATIVE_PACK_RENDERER=swift), only behind kit.MAC",
    ("skills/creative-setup/scripts/save_key.py", "mac-only-command"): "macOS's own hidden-input dialog, only behind kit.MAC",
    ("skills/creative-setup/scripts/doctor.py", "mac-only-command"): "checks that `python3` works on Windows (the skills run it)",
}


def kw(call, name):
    for k in call.keywords:
        if k.arg == name:
            return k.value
    return None


def is_true(node):
    return isinstance(node, ast.Constant) and node.value is True


def text_mode(call):
    """True if this open() is in text mode, None if the mode isn't a literal."""
    mode = call.args[1] if len(call.args) > 1 else kw(call, "mode")
    if mode is None:
        return True
    if isinstance(mode, ast.Constant) and isinstance(mode.value, str):
        return "b" not in mode.value
    return None


def check_py(path, rel, out):
    src = path.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=str(path))
    calls_setup = False
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
        owner = f.value.id if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else None
        if name == "setup" and owner == "kit":
            calls_setup = True
        if name == "open" and owner in (None, "io"):
            if kw(node, "encoding") is None and text_mode(node) is not False:
                out.append((rel, node.lineno, "open-encoding", "open() in text mode needs encoding=\"utf-8\""))
            if kw(node, "encoding") is not None and text_mode(node) is False:
                out.append((rel, node.lineno, "binary-encoding", "open() in binary mode takes no encoding="))
        if name in ("read_text", "write_text") and kw(node, "encoding") is None:
            out.append((rel, node.lineno, "path-encoding", f".{name}() needs encoding=\"utf-8\""))
        if name in SUBPROCESS and owner in ("subprocess", "sp", None):
            if (is_true(kw(node, "text")) or is_true(kw(node, "universal_newlines"))) and kw(node, "encoding") is None:
                out.append((rel, node.lineno, "subprocess-text", "text=True needs encoding=\"utf-8\", errors=\"replace\""))
            cmd = node.args[0] if node.args else kw(node, "args")
            if isinstance(cmd, ast.List) and cmd.elts and isinstance(cmd.elts[0], ast.Constant) and \
                    cmd.elts[0].value in MAC_ONLY:
                out.append((rel, node.lineno, "mac-only-command", f"runs \"{cmd.elts[0].value}\""))
    for node in ast.walk(tree):   # an AAC encode written out in a command list
        if isinstance(node, ast.List):
            v = [e.value if isinstance(e, ast.Constant) else None for e in node.elts]
            for i in range(len(v) - 1):
                if v[i] in ("-c:a", "-acodec", "-codec:a") and v[i + 1] == "aac" and "-aac_coder" not in v:
                    out.append((rel, node.lineno, "aac-coder", "use *kit.AAC (ffmpeg's fast AAC coder)"))
    if path.name not in LIBS and not calls_setup:
        out.append((rel, 1, "console-utf8", "a script must call kit.setup() before it prints"))


def check_js(path, rel, out):
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if re.search(r"process\.env\.HOME\b", line):
            out.append((rel, i, "js-home", "use os.homedir(), not process.env.HOME"))


def main():
    found = []
    for path in sorted(SRC.rglob("*.py")):
        check_py(path, path.relative_to(SRC).as_posix(), found)
    for path in sorted(SRC.rglob("*.js")):
        check_js(path, path.relative_to(SRC).as_posix(), found)
    found = [f for f in found if (f[0], f[2]) not in ALLOWED]
    new = [f for f in found if (f[0], f[2]) not in KNOWN]
    known = [f for f in found if (f[0], f[2]) in KNOWN]
    for rel, line, rule, what in new:
        print(f"{rel}:{line}  {rule}  {what}")
    for rel, line, rule, what in known:
        print(f"(known, {KNOWN[(rel, rule)]}) {rel}:{line}  {rule}  {what}")
    print(f"{len(new)} finding(s), {len(known)} known for a later step")
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
