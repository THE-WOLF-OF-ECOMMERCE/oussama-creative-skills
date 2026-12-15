#!/usr/bin/env python3
"""fetch.py: the pack's downloads, each pinned to one version and checked against its SHA-256 before it is used.

  python3 fetch.py status     what is there (no download)
  python3 fetch.py model      whisper's model, ggml-large-v3-turbo-q5_0 (574 MB; resumes a broken download)
  python3 fetch.py whisper    Windows: whisper.cpp's own build (whisper-cli.exe and its DLLs). A Mac uses Homebrew's.
  python3 fetch.py emoji      Windows: Noto Color Emoji (the vector COLRv1 file) with its licence, for the overlays.
                              A Mac keeps Apple's emoji.

Where they go:
  the model     WHISPER_MODEL, else ~/.flow-mcp/models/ (flow-mcp's folder, where words.py looks)
  whisper       ~/.cache/creative-pack/whisper/   (kit.setup() puts it on PATH for the pack's scripts)
  the emoji     ~/.cache/creative-pack/fonts/Noto-COLRv1.ttf, with Noto-COLRv1-OFL.txt next to it

Exit 0 when the asked file is there and its fingerprint matches.
"""
import hashlib
import os
import platform
import shutil
import sys
import tempfile
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402

MODEL_NAME = "ggml-large-v3-turbo-q5_0.bin"
MODEL = os.environ.get("WHISPER_MODEL") or os.path.join(kit.HOME, ".flow-mcp", "models", MODEL_NAME)
MODEL_URL = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/" + MODEL_NAME
MODEL_SHA = "394221709cd5ad1f40c46e6031ca61bce88931e6e088c188294c6d5a55ffa7e2"   # Hugging Face's LFS id for the file
MODEL_BYTES = 574041195

# whisper.cpp b5454 = v1.9.5, the version Homebrew gives the Mac (2026-12). The x64 build runs on any 64-bit Intel or
# AMD PC (it picks its CPU code at start); ARM PCs (Snapdragon) get the arm64 build.
WHISPER_TAG = "b5454"
WHISPER_ZIPS = {
    "x64": ("whisper-bin-x64.zip", "6ba69e3482d7826214f90a6a9c84ca07782aec1e1d0c6a7c30c994fd5d816ccb"),
    "arm64": ("whisper-bin-win-cpu-arm64.zip", "28c37e7b598c3d9bbfef94f3bd67f2ee6f12b7c86f3da5edcf5e4308d615ff6d"),
}
WHISPER_DIR = os.path.join(kit.CACHE, "whisper")

# Noto Color Emoji, release v2026-09-24-unicode18_0. SIL Open Font License 1.1: it may go with the pack's tools and be
# used in ads; its licence stays next to it; it is never sold on its own.
NOTO = "https://raw.githubusercontent.com/googlefonts/noto-emoji/e20cbc2bbec1926686be9f9bee7d1d2cfa1fea0e/2D/fonts/"
FONTS = os.path.join(kit.CACHE, "fonts")
EMOJI = os.path.join(FONTS, "Noto-COLRv1.ttf")
EMOJI_LICENCE = os.path.join(FONTS, "Noto-COLRv1-OFL.txt")
EMOJI_FILES = [  # (url, where, sha256, bytes)
    (NOTO + "Noto-COLRv1.ttf", EMOJI, "b8e25ea68db82f9e4d0aee921f4420be2be39887bd5c893a2ad98710531f9d0c", 5038236),
    (NOTO + "LICENSE", EMOJI_LICENCE, "6a73f9541c2de74158c0e7cf6b0a58ef774f5a780bf191f2d7ec9cc53efe2bf2", 4301),
]


class FetchError(SystemExit):
    pass


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def download(url, dest, sha, size=None, quiet=False):
    """url → dest, through dest.part (a broken download resumes), checked against sha before it takes dest's name."""
    if os.path.isfile(dest) and (size is None or os.path.getsize(dest) == size) and sha256(dest) == sha:
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    part = dest + ".part"
    have = os.path.getsize(part) if os.path.isfile(part) else 0
    if size and have > size:
        os.remove(part)
        have = 0
    if not (size and have == size):
        req = urllib.request.Request(url, headers={"User-Agent": "creative-pack-setup"})
        if have:
            req.add_header("Range", f"bytes={have}-")
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                resume = bool(have) and r.status == 206
                done = have if resume else 0
                total = size or int(r.headers.get("Content-Length") or 0) + done
                step = max(total // 10, 1 << 20) if total else 0
                mark = done + step
                with (open(part, "ab") if resume else open(part, "wb")) as f:
                    for block in iter(lambda: r.read(1 << 20), b""):
                        f.write(block)
                        done += len(block)
                        if not quiet and step and done >= mark and total > 20_000_000:
                            print(f"  {os.path.basename(dest)}: {done * 100 // total}%", flush=True)
                            mark += step
        except OSError as e:
            raise FetchError(f"the download of {os.path.basename(dest)} stopped ({type(e).__name__}: {e}). Run the "
                             "same command again: it carries on where it stopped.")
    got = sha256(part)
    if got != sha:
        os.remove(part)
        raise FetchError(f"{os.path.basename(dest)} came down different from the pinned file (SHA-256 {got[:12]}…, "
                         f"expected {sha[:12]}…). It was deleted. Try again; if it repeats, tell Oussama.")
    os.replace(part, dest)
    return dest


# --- the three downloads ----------------------------------------------------------------------------------------------
def model_ok():
    return os.path.isfile(MODEL) and os.path.getsize(MODEL) == MODEL_BYTES


def model():
    download(MODEL_URL, MODEL, MODEL_SHA, MODEL_BYTES)
    print(f"whisper model ready: {MODEL}")


def arch():
    m = (os.environ.get("PROCESSOR_ARCHITEW6432") or os.environ.get("PROCESSOR_ARCHITECTURE") or platform.machine()).lower()
    return "arm64" if m in ("arm64", "aarch64") else "x64"


def whisper_exe():
    return os.path.join(WHISPER_DIR, "whisper-cli.exe")


def whisper():
    if not kit.WINDOWS:
        raise FetchError("whisper-cli comes from Homebrew on a Mac: brew install whisper-cpp")
    name, sha = WHISPER_ZIPS[arch()]
    url = f"https://github.com/ggml-org/whisper.cpp/releases/download/{WHISPER_TAG}/{name}"
    tmp = tempfile.mkdtemp(prefix="whisper-")
    try:
        z = download(url, os.path.join(tmp, name), sha)
        os.makedirs(WHISPER_DIR, exist_ok=True)
        with zipfile.ZipFile(z) as zf:
            for item in zf.infolist():
                base = os.path.basename(item.filename)
                if base.lower().endswith((".exe", ".dll")):   # flat: whisper-cli.exe next to the DLLs it loads
                    with zf.open(item) as src, open(os.path.join(WHISPER_DIR, base), "wb") as dst:
                        shutil.copyfileobj(src, dst)
        with open(os.path.join(WHISPER_DIR, "VERSION.txt"), "w", encoding="utf-8") as f:
            f.write(f"whisper.cpp {WHISPER_TAG} {name} sha256 {sha}\n")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if not os.path.isfile(whisper_exe()):
        raise FetchError(f"{name} had no whisper-cli.exe: tell Oussama")
    print(f"whisper-cli ready: {whisper_exe()}")


def emoji_ok():
    return all(os.path.isfile(p) and os.path.getsize(p) == n for _, p, _, n in EMOJI_FILES)


def emoji():
    for url, dest, sha, size in EMOJI_FILES:
        download(url, dest, sha, size, quiet=True)
    print(f"Noto Color Emoji ready: {EMOJI} (licence: {os.path.basename(EMOJI_LICENCE)})")


def status():
    rows = [("whisper model", model_ok(), MODEL)]
    if kit.WINDOWS:
        rows += [("whisper-cli", os.path.isfile(whisper_exe()), whisper_exe()),
                 ("Noto emoji", emoji_ok(), EMOJI)]
    for what, ok, where in rows:
        print(f" {'✅' if ok else '❌'} {what:<14} {where}")
    return 0 if all(ok for _, ok, _ in rows) else 1


def main(argv):
    kit.setup()
    cmd = argv[0] if argv else "status"
    jobs = {"model": model, "whisper": whisper, "emoji": emoji}
    if cmd == "status":
        return status()
    if cmd not in jobs:
        print(__doc__)
        return 2
    try:
        jobs[cmd]()
    except FetchError as e:
        print(f"fetch.py: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
