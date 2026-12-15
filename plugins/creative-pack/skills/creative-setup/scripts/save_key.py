#!/usr/bin/env python3
"""save_key.py: saves one of the student's API keys on their own computer, typed into a hidden field, never the chat.

  python3 save_key.py fish          Fish Audio key        → FISH_API_KEY, and CREATIVE_PACK_VOICE=fish
  python3 save_key.py elevenlabs    ElevenLabs key        → ELEVENLABS_API_KEY, and CREATIVE_PACK_VOICE=elevenlabs
  python3 save_key.py gemini        Gemini key (optional) → GEMINI_API_KEY
  python3 save_key.py use fish|elevenlabs     only switch the voice provider (both already linked)
  python3 save_key.py mcp fish|elevenlabs     link the provider through its hosted MCP server instead of a key: adds
                                              it to Claude Code (all projects) and picks it; the student then signs in
                                              with /mcp in the browser. No key is typed or saved.
  python3 save_key.py remove fish|elevenlabs|gemini

How the key is typed: in a terminal, a hidden prompt (nothing shows while pasting). Run by Claude Code (no terminal),
a small window opens on the student's screen with a hidden field: macOS's own dialog, or on Windows a Tk or Windows
Forms window. The key goes from that field to this script only: it is never printed, logged or passed on a command
line. Before saving, it is tried with the provider (a free call); a refused key is not saved.

Where it is saved:
  Mac      ~/.creative-pack-keys (readable by the student only), loaded by one line added to ~/.zshrc
  Windows  the student's own environment variables (HKEY_CURRENT_USER\\Environment)
Claude Code reads keys when it starts: quit it (and VS Code) completely and open it again after saving.

Options: --from-env NAME takes the key from an environment variable that is already set (CI, or moving an older
setup), --no-check skips the provider's check.
"""
import argparse
import getpass
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "shared", "edit-kit"))
sys.path.insert(0, KIT)
import kit  # noqa: E402
import voice  # noqa: E402

KEYS = {"fish": "FISH_API_KEY", "elevenlabs": "ELEVENLABS_API_KEY", "gemini": "GEMINI_API_KEY"}
NAMES = {"fish": "Fish Audio", "elevenlabs": "ElevenLabs", "gemini": "Gemini"}
WHERE = {
    "fish": "fish.audio → API Keys (https://fish.audio/app/api-keys)",
    "elevenlabs": "elevenlabs.io → Developers → API Keys",
    "gemini": "https://aistudio.google.com/apikey",
}
CHOICE = "CREATIVE_PACK_VOICE"
HOME = os.environ.get("CREATIVE_PACK_KEYS_HOME") or kit.HOME   # tests point this at a scratch folder
KEYFILE = os.path.join(HOME, ".creative-pack-keys")
PROFILE = os.path.join(HOME, ".zshrc")
HOOK = '[ -f "$HOME/.creative-pack-keys" ] && . "$HOME/.creative-pack-keys"   # creative-pack keys (save_key.py)'


class KeyError_(SystemExit):
    pass


# --- typing the key ---------------------------------------------------------------------------------------------------
def ask(provider):
    title = f"Creative pack: {NAMES[provider]} key"
    prompt = (f"Paste your {NAMES[provider]} API key, then press Save. It stays hidden and is saved on this computer "
              f"only.\nالصق مفتاح {NAMES[provider]} ثم اضغط حفظ. المفتاح مخفي ويُحفظ على جهازك فقط.")
    if sys.stdin and sys.stdin.isatty():
        return getpass.getpass(f"{NAMES[provider]} key (hidden while you paste, then Enter): ")
    if kit.MAC:
        return _mac_dialog(title, prompt)
    if kit.WINDOWS:
        try:
            return _tk_dialog(title, prompt)
        except ImportError:
            return _winforms_dialog(title, prompt)
    raise KeyError_("no terminal and no dialog here: run this in a terminal")


def _mac_dialog(title, prompt):
    script = ('on run argv\n'
              'set r to display dialog (item 2 of argv) with title (item 1 of argv) default answer "" with hidden answer '
              'buttons {"Cancel", "Save"} default button "Save" cancel button "Cancel" with icon note giving up after 600\n'
              'if gave up of r then return ""\n'
              'return text returned of r\n'
              'end run')
    r = subprocess.run(["osascript", "-", title, prompt], input=script, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode:
        return ""   # Cancel (AppleScript error -128) or no window server
    return r.stdout.strip()


def _tk_dialog(title, prompt):
    import tkinter as tk
    got = {"key": ""}
    root = tk.Tk()
    root.title(title)
    root.attributes("-topmost", True)
    tk.Label(root, text=prompt, wraplength=460, justify="left").pack(padx=16, pady=(16, 8))
    field = tk.Entry(root, show="•", width=52)
    field.pack(padx=16)

    def save(_=None):
        got["key"] = field.get()
        root.destroy()

    tk.Button(root, text="Save  حفظ", command=save).pack(pady=12)
    root.bind("<Return>", save)
    root.after(600_000, root.destroy)
    root.after(200, field.focus_force)
    root.mainloop()
    return got["key"]


def _winforms_dialog(title, prompt):
    q = lambda s: "'" + s.replace("'", "''") + "'"
    ps = f"""
Add-Type -AssemblyName System.Windows.Forms
$f = New-Object Windows.Forms.Form; $f.Text = {q(title)}; $f.TopMost = $true; $f.Width = 540; $f.Height = 210
$f.StartPosition = 'CenterScreen'; $f.FormBorderStyle = 'FixedDialog'; $f.MaximizeBox = $false
$l = New-Object Windows.Forms.Label; $l.Text = {q(prompt)}; $l.Left = 12; $l.Top = 10; $l.Width = 500; $l.Height = 56
$t = New-Object Windows.Forms.TextBox; $t.UseSystemPasswordChar = $true; $t.Left = 12; $t.Top = 72; $t.Width = 500
$b = New-Object Windows.Forms.Button; $b.Text = 'Save'; $b.Left = 12; $b.Top = 108; $b.DialogResult = 'OK'
$f.AcceptButton = $b; $f.Controls.AddRange(@($l, $t, $b)); $f.Add_Shown({{ $f.Activate(); $t.Focus() }})
if ($f.ShowDialog() -eq 'OK') {{ [Console]::Out.Write($t.Text) }}
"""
    import base64
    enc = base64.b64encode(ps.encode("utf-16-le")).decode()
    r = subprocess.run(["powershell", "-NoProfile", "-STA", "-EncodedCommand", enc], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.stdout.strip() if r.returncode == 0 else ""


def clean(key):
    key = (key or "").strip().strip("'\"").strip()
    if not key:
        raise KeyError_("no key was entered: nothing saved")
    if not re.fullmatch(r"[A-Za-z0-9_\-.]{16,200}", key):
        raise KeyError_("that doesn't look like an API key (it should be one word of letters and digits): nothing "
                        "saved. Copy the key again from the provider's page.")
    return key


# --- trying it --------------------------------------------------------------------------------------------------------
def try_key(provider, key):
    """(works, line). Free calls only."""
    if provider in voice.KEYS:
        old = os.environ.get(KEYS[provider])
        os.environ[KEYS[provider]] = key
        try:
            return voice.check(provider)
        finally:
            if old is None:
                os.environ.pop(KEYS[provider], None)
            else:
                os.environ[KEYS[provider]] = old
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models?pageSize=1",
                                 headers={"x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=30):
            return True, "key accepted"
    except urllib.error.HTTPError as e:
        return False, f"Gemini refused the key ({e.code}): make a new one at {WHERE['gemini']}"
    except OSError as e:
        return None, f"no answer from Google ({type(e).__name__})"


# --- saving -----------------------------------------------------------------------------------------------------------
def _mac_read():
    try:
        with open(KEYFILE, encoding="utf-8") as f:
            return f.read().splitlines()
    except OSError:
        return []


def _mac_set(name, value):
    lines = [l for l in _mac_read() if not l.startswith(f"export {name}=")]
    if value is not None:
        lines.append(f"export {name}='{value}'")
    fd = os.open(KEYFILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write("# creative-pack: the student's own API keys, written by save_key.py. Keep this file private.\n"
                if not lines or not lines[0].startswith("#") else "")
        f.write("\n".join(lines) + "\n")
    os.chmod(KEYFILE, 0o600)
    try:
        with open(PROFILE, encoding="utf-8") as f:
            hooked = HOOK in f.read()
    except OSError:
        hooked = False
    if not hooked:
        with open(PROFILE, "a", encoding="utf-8") as f:
            f.write("\n" + HOOK + "\n")


def _win_set(name, value):
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_SET_VALUE) as k:
        if value is None:
            try:
                winreg.DeleteValue(k, name)
            except FileNotFoundError:
                pass
        else:
            winreg.SetValueEx(k, name, 0, winreg.REG_SZ, value)
    try:   # tell Windows the environment changed, so apps started from now on get it
        import ctypes
        ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001A, 0, "Environment", 0x0002, 5000, ctypes.byref(ctypes.c_ulong()))
    except Exception:
        pass


def set_var(name, value):
    """Saves (or with None, removes) one variable where the student's apps will find it next time they start."""
    if kit.WINDOWS and not os.environ.get("CREATIVE_PACK_KEYS_HOME"):
        _win_set(name, value)
    else:
        _mac_set(name, value)


def saved_value(name):
    """The value saved for the next start by save_key.py, or None."""
    if kit.WINDOWS and not os.environ.get("CREATIVE_PACK_KEYS_HOME"):
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                return winreg.QueryValueEx(k, name)[0] or None
        except OSError:
            return None
    for l in _mac_read():
        if l.startswith(f"export {name}="):
            return l.split("=", 1)[1].strip().strip("'")
    return None


def saved(name):
    """Is the variable saved for the next start (whether or not this window has it yet)?"""
    if saved_value(name):
        return True
    if kit.WINDOWS and not os.environ.get("CREATIVE_PACK_KEYS_HOME"):
        return False
    for f in (".zshrc", ".zprofile", ".zshenv", ".bash_profile", ".bashrc"):   # an older setup saved keys here
        try:
            with open(os.path.join(HOME, f), encoding="utf-8") as fh:
                if re.search(rf"^\s*export\s+{name}=", fh.read(), re.M):
                    return True
        except OSError:
            pass
    return False


RESTART = "Quit Claude Code (and VS Code) completely and open it again, so the skills see it."


def link_mcp(p):
    """Adds the provider's hosted MCP server to Claude Code for all the student's projects, and picks the provider."""
    if p not in voice.PROVIDERS:
        raise KeyError_("say which: save_key.py mcp fish   or   save_key.py mcp elevenlabs")
    name, url = voice.MCP[p]
    have = voice.mcp_server(p)
    add = ["claude", "mcp", "add", "--transport", "http", "--scope", "user", name, url]
    if have:
        print(f"✅ {NAMES[p]}'s MCP server is already in Claude Code ({have}).")
        name = have
    else:
        claude = shutil.which("claude")
        r = subprocess.run([claude, *add[1:]], capture_output=True, text=True, encoding="utf-8",
                           errors="replace") if claude else None
        if r is None or r.returncode != 0:
            why = "the claude command isn't on this PATH" if r is None else (r.stdout + r.stderr).strip()[-200:]
            raise KeyError_(f"couldn't add the MCP server ({why}). Run this in a terminal, then this command again:\n  "
                            + " ".join(add))
        print(f"✅ {NAMES[p]}'s MCP server added to Claude Code as {name} ({url}).")
    set_var(CHOICE, p)
    print(f"✅ voices will come from {NAMES[p]}, through MCP. Next:\n"
          f"   1. {RESTART}\n   2. " + voice.SIGN_IN.format(name=name, who=NAMES[p]) + "\n"
          f"   3. Run the setup check again: the voice row turns ✅ once you're signed in.")
    print(f"   Terms: {voice.TERMS[p]}")
    return 0


def main(argv):
    kit.setup()
    ap = argparse.ArgumentParser(description="Save an API key with hidden input.")
    ap.add_argument("what", choices=["fish", "elevenlabs", "gemini", "use", "mcp", "remove"])
    ap.add_argument("provider", nargs="?")
    ap.add_argument("--from-env", metavar="NAME")
    ap.add_argument("--no-check", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.what == "use":
            if a.provider not in voice.PROVIDERS:
                raise KeyError_("say which: save_key.py use fish   or   save_key.py use elevenlabs")
            if not (os.environ.get(KEYS[a.provider]) or saved(KEYS[a.provider]) or voice.mcp_server(a.provider)):
                raise KeyError_(f"{NAMES[a.provider]} isn't linked yet: save_key.py {a.provider}   (a key)   or   "
                                f"save_key.py mcp {a.provider}   (its MCP server)")
            set_var(CHOICE, a.provider)
            print(f"✅ the pack will use {NAMES[a.provider]} for voices. {RESTART}")
            return 0
        if a.what == "mcp":
            return link_mcp(a.provider)
        if a.what == "remove":
            if a.provider not in KEYS:
                raise KeyError_("say which: save_key.py remove fish|elevenlabs|gemini")
            set_var(KEYS[a.provider], None)
            if a.provider in voice.PROVIDERS and (saved_value(CHOICE) or "").lower() == a.provider:
                set_var(CHOICE, None)
            print(f"✅ {NAMES[a.provider]} key removed from this computer. {RESTART}")
            return 0
        p = a.what
        if a.from_env:
            key = os.environ.get(a.from_env, "")
            if not key:
                raise KeyError_(f"{a.from_env} is not set in this window")
        else:
            print(f"A window asks for your {NAMES[p]} key (get it at {WHERE[p]}).", flush=True)
            key = ask(p)
        key = clean(key)
        if not a.no_check:
            works, line = try_key(p, key)
            if works is False:
                raise KeyError_(f"❌ {line}. Nothing was saved.")
            print(f"{'✅' if works else '⚠️'} {NAMES[p]}: {line}" + ("" if works else " (saved anyway: check it later)"))
        set_var(KEYS[p], key)
        if p in voice.PROVIDERS:
            set_var(CHOICE, p)
        print(f"✅ {KEYS[p]} saved (hidden)" + (f"; voices will come from {NAMES[p]}" if p in voice.PROVIDERS else "")
              + f". {RESTART}")
        if p in voice.TERMS:
            print(f"   Terms: {voice.TERMS[p]}")
        return 0
    except KeyError_ as e:
        print(f"save_key.py: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
