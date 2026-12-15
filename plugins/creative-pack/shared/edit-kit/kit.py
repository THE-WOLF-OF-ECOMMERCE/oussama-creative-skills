"""kit.py: what every script in the pack needs to run the same on a Mac and on Windows.

Every script starts with:

    sys.path.insert(0, <the edit-kit folder>)
    import kit
    kit.setup()

setup() does two things:
- print() writes UTF-8. A Windows console or pipe uses the PC's code page otherwise (cp1252, or cp1256 on Arabic
  Windows), and the first Arabic word or symbol crashes the script.
- The folders where creative-setup puts ffmpeg and whisper-cli go on PATH for this run. A terminal or Claude Code
  session opened before setup installed them doesn't see them yet.

Read and write text files with encoding="utf-8", and run commands that print text with
encoding="utf-8", errors="replace". tests/portable_check.py flags every place that doesn't.
"""
import os
import shutil
import sys

WINDOWS = os.name == "nt"
MAC = sys.platform == "darwin"
HOME = os.path.expanduser("~")
CACHE = os.path.join(HOME, ".cache", "creative-pack")   # the pack's own downloads, the same place on both systems
# Every AAC encode: ffmpeg's own encoder with its fast coder. The default coder (twoloop) hung on some voice tracks
# with ffmpeg 9.1 on a Windows PC (0.4 s in 3 minutes, 2026-12-15), where the fast one took 0.1 s; at 192k
# ffmpeg's docs call fast "better and much faster". tests/portable_check.py flags an AAC encode without it.
AAC = ["-c:a", "aac", "-aac_coder", "fast"]


def tool_dirs():
    """Folders creative-setup installs tools into, that a session opened earlier may not have on PATH."""
    dirs = [os.path.join(CACHE, "whisper")]   # whisper.cpp on Windows: it has no winget package
    if WINDOWS:
        local = os.environ.get("LOCALAPPDATA")
        if local:
            dirs.append(os.path.join(local, "Microsoft", "WinGet", "Links"))   # winget's links (ffmpeg, ffprobe)
    else:
        dirs += ["/opt/homebrew/bin", "/usr/local/bin"]   # Homebrew, when the shell didn't load its profile
    return [d for d in dirs if os.path.isdir(d)]


def setup():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):   # replaced by a test harness, or already closed
            pass
    path = [p for p in os.environ.get("PATH", "").split(os.pathsep) if p]
    norm = {os.path.normcase(os.path.normpath(p)) for p in path}
    extra = [d for d in tool_dirs() if os.path.normcase(os.path.normpath(d)) not in norm]
    if extra:
        os.environ["PATH"] = os.pathsep.join(path + extra)


def which(name):
    """The full path of a command, or None. On Windows it finds name.exe too."""
    return shutil.which(name)


def concat_path(path):
    """A path as an ffconcat `file` line wants it: forward slashes (Windows too) and a ' escaped, in single quotes."""
    return "'" + os.path.abspath(path).replace("\\", "/").replace("'", "'\\''") + "'"


def rel(path):
    """A path relative to the working folder, to print. On Windows a path on another drive (D:) stays absolute."""
    try:
        return os.path.relpath(path)
    except ValueError:
        return os.path.abspath(path)
