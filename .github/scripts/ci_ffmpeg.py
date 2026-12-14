#!/usr/bin/env python3
"""ci_ffmpeg.py: ffmpeg and ffprobe for the CI checks that need them (tests/lift_test.py).

Windows: the build a student gets from `winget install Gyan.FFmpeg`: Gyan's essentials build, here at a pinned
release with its SHA-256 checked. Only ffmpeg.exe and ffprobe.exe are kept, in ~/.cache/ci-ffmpeg (cached by the
workflow), and that folder goes on the PATH for the next steps.
A Mac: the ffmpeg already there, or Homebrew's.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

URL = "https://github.com/GyanD/codexffmpeg/releases/download/9.1/ffmpeg-9.1-essentials_build.zip"
SHA256 = "b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd"
DIR = os.path.join(os.path.expanduser("~"), ".cache", "ci-ffmpeg")
TOOLS = ("ffmpeg.exe", "ffprobe.exe")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def windows():
    if all(os.path.isfile(os.path.join(DIR, t)) for t in TOOLS):
        print("cached", DIR)
    else:
        os.makedirs(DIR, exist_ok=True)
        tmp = tempfile.mkdtemp(prefix="ci-ffmpeg-")
        try:
            z = os.path.join(tmp, "ffmpeg.zip")
            urllib.request.urlretrieve(URL, z)
            if sha(z) != SHA256:
                raise SystemExit("the downloaded ffmpeg zip doesn't match its pinned SHA-256")
            with zipfile.ZipFile(z) as zf:
                for t in TOOLS:
                    member = next(n for n in zf.namelist() if n.endswith("/bin/" + t))
                    with zf.open(member) as src, open(os.path.join(DIR, t), "wb") as dst:
                        shutil.copyfileobj(src, dst)
            print("downloaded", DIR)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    with open(os.environ.get("GITHUB_PATH", os.devnull), "a", encoding="utf-8") as f:
        f.write(DIR + "\n")
    return os.path.join(DIR, "ffmpeg.exe")


def mac():
    if not shutil.which("ffmpeg"):
        subprocess.run(["brew", "install", "ffmpeg"], check=True)
    return shutil.which("ffmpeg")


ffmpeg = windows() if sys.platform == "win32" else mac()
v = subprocess.run([ffmpeg, "-version"], capture_output=True, text=True, encoding="utf-8", errors="replace")
print(v.stdout.splitlines()[0] if v.stdout else v.stderr)
