#!/usr/bin/env python3
"""media.py: competitor footage saved during research, and the transformed copy the ad may reuse.

  python3 media.py fetch <url> <out.mp4>
        Downloads one ad's video or image (the file link Claude read from the ad in the student's Chrome) and checks it
        with ffprobe. Nothing else on the page is downloaded.
  python3 media.py collect <ad id> [<ad id> ...] [--dir launch] [--downloads <folder>]
        Checks each launch-<ad id>.mp4 that Chrome saved in the Downloads folder with ffprobe, then moves it to
        launch/media/raw/<ad id>.mp4 (a file that isn't a video stays where it is). For links fetch can't use: Claude
        in Chrome hides the signed part of an ad's video link, so Chrome downloads the file itself (the student says
        yes once for the whole batch).
  python3 media.py frame <video> <out.jpg> [--at 1.0]
        One frame of the ad's video, as the ad's picture in the report (shots/<ad id>.jpg). An image ad's own image is
        saved with fetch instead.
  python3 media.py sheet <video> <out.jpg> [--n 12]
        A contact sheet: n frames spread over the video, 4 a row, with the time of each printed here. Look at it to
        find the useful seconds and every logo, watermark, brand name, @handle and price on screen.
  python3 media.py reuse <video> <out.mp4> --from S --to S --keep x,y,w,h [--cover x,y,w,h] ... [--speed 1.06]
                         [--grade warm|cool|bright] [--audio]
        The reuse copy: the seconds from..to, cropped to the kept box, with every --cover box blurred out first, sped
        up, regraded, with light grain, at 1080×1920. Boxes are fractions of the frame (0 to 1): x, y of the top-left
        corner, then width, height; read them off the sheet.

The rules (the student's own, for the launch skill): reuse is the default because it saves Flow credits, but a reused
clip must not carry the other brand. Their logo, product name, @handle, watermark, phone number, price and any
on-screen text go: crop them out (--keep), or blur them (--cover) when they sit inside the part you keep. Every copy is
transformed: always cropped (at least 6% in from each edge), sped up, regraded. Never mirrored: a flipped frame reverses
any writing left in it, and it doesn't hide anything. No sound by default: their voice and music stay theirs (--audio
keeps the ambient sound of a product shot, sped up the same).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import launchlib  # noqa: E402
import kit  # noqa: E402

W, H, FPS = 1080, 1920, 30
MAX_KEEP = 0.94        # the kept box is at most 94% of the frame each way: every copy is a real crop
MAX_BYTES = 300 * 1024 * 1024
GRADES = {
    "warm": "colorbalance=rs=0.04:gs=0.01:bs=-0.04,eq=contrast=1.05:saturation=1.08",
    "cool": "colorbalance=rs=-0.03:bs=0.04,eq=contrast=1.04:saturation=1.03",
    "bright": "eq=brightness=0.03:contrast=1.06:saturation=1.10",
}
GRAIN = "noise=alls=4:allf=t"


class MediaError(SystemExit):
    pass


def run(cmd, timeout=600):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if r.returncode:
        tail = (r.stderr or r.stdout).strip().splitlines()[-3:]
        raise MediaError(f"{os.path.basename(cmd[0])} failed: " + " | ".join(tail))
    return r.stdout


def probe(path):
    """{w, h, dur, video, audio} of a media file."""
    out = run([kit.which("ffprobe") or "ffprobe", "-v", "error", "-show_entries",
               "stream=codec_type,width,height:format=duration", "-of", "json", path], timeout=60)
    d = json.loads(out)
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), None)
    return dict(w=int(v["width"]) if v else 0, h=int(v["height"]) if v else 0,
                dur=float(d.get("format", {}).get("duration") or 0), video=v is not None,
                audio=any(s.get("codec_type") == "audio" for s in d.get("streams", [])))


def box(text, name):
    """'x,y,w,h' in fractions of the frame → a checked tuple."""
    try:
        x, y, w, h = (float(v) for v in text.split(","))
    except ValueError:
        raise MediaError(f"--{name} wants four numbers x,y,w,h between 0 and 1, got {text!r}")
    if not (0 <= x < 1 and 0 <= y < 1 and 0 < w <= 1 and 0 < h <= 1 and x + w <= 1.0001 and y + h <= 1.0001):
        raise MediaError(f"--{name} {text}: the box must sit inside the frame (fractions from 0 to 1)")
    return x, y, min(w, 1 - x), min(h, 1 - y)


def tighten(keep):
    """Shrink the kept box around its own centre until it is at most MAX_KEEP of the frame each way."""
    x, y, w, h = keep
    if w > MAX_KEEP:
        x, w = x + (w - MAX_KEEP) / 2, MAX_KEEP
    if h > MAX_KEEP:
        y, h = y + (h - MAX_KEEP) / 2, MAX_KEEP
    return x, y, w, h


def even(v):
    return max(2, int(round(v / 2)) * 2)


def reuse_filter(src_w, src_h, keep, covers, speed, grade):
    """The filter graph: blur each cover box, crop the kept box, fill 1080×1920, speed, grade, grain."""
    chain, last = [], "0:v"
    for i, (x, y, w, h) in enumerate(covers):
        px, py, pw, ph = even(x * src_w), even(y * src_h), even(w * src_w), even(h * src_h)
        pw, ph = min(pw, src_w - px), min(ph, src_h - py)
        r = max(4, min(pw, ph) // 6)
        chain.append(f"[{last}]split[m{i}][s{i}];[s{i}]crop={pw}:{ph}:{px}:{py},boxblur={r}:3[b{i}];"
                     f"[m{i}][b{i}]overlay={px}:{py}[c{i}]")
        last = f"c{i}"
    x, y, w, h = keep
    kx, ky, kw, kh = even(x * src_w), even(y * src_h), even(w * src_w), even(h * src_h)
    kw, kh = min(kw, src_w - kx), min(kh, src_h - ky)
    chain.append(f"[{last}]crop={kw}:{kh}:{kx}:{ky},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                 f"crop={W}:{H},setsar=1,setpts=PTS/{speed:.4f},fps={FPS},{GRADES[grade]},{GRAIN},format=yuv420p[v]")
    return ";".join(chain)


def atempo(speed):
    parts, s = [], speed
    while s > 2.0:
        parts.append("atempo=2.0")
        s /= 2.0
    while s < 0.5:
        parts.append("atempo=0.5")
        s /= 0.5
    parts.append(f"atempo={s:.4f}")
    return ",".join(parts)


# --- commands ---------------------------------------------------------------------------------------------------------
def fetch(url, out):
    if "[BLOCKED" in url:
        raise MediaError("Claude in Chrome hid this link's signed part, and the link doesn't work without it: let Chrome "
                         "download the file, then media.py collect <ad id> (SKILL.md, step 2.5)")
    if not url.lower().startswith("https://"):
        raise MediaError("only an https:// file link (the video or image the ad itself plays)")
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    part = out + ".part"
    req = urllib.request.Request(url, headers={"User-Agent": launchlib.UA})
    size = 0
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(part, "wb") as f:
            kind = r.headers.get("Content-Type", "")
            if "text/html" in kind:
                raise MediaError("that link is a web page, not the ad's file: copy the video's own src link")
            while True:
                chunk = r.read(1 << 16)
                if not chunk:
                    break
                size += len(chunk)
                if size > MAX_BYTES:
                    raise MediaError("bigger than 300 MB: that is not one ad's video")
                f.write(chunk)
    except MediaError:
        if os.path.exists(part):
            os.remove(part)
        raise
    except OSError as e:
        if os.path.exists(part):
            os.remove(part)
        raise MediaError(f"download failed ({getattr(e, 'reason', e)}). Ad file links expire after a while: "
                         "open the ad again in Chrome and copy a fresh one.")
    os.replace(part, out)
    try:
        info = probe(out)
    except MediaError:
        os.remove(out)
        raise MediaError("the file isn't a video or an image ffmpeg can read")
    return info, size


def downloads_folder():
    """The student's Downloads folder, where Chrome saves by default (the same path on Windows and a Mac)."""
    return os.path.join(os.path.expanduser("~"), "Downloads")


def collect(ad_id, folder, downloads):
    """Move Chrome's launch-<id>.mp4 (or its newest 'launch-<id> (n).mp4' copy) into media/raw/<id>.mp4."""
    if not ad_id or any(c in ad_id for c in "/\\:*?\"<>|") or ad_id.startswith("."):
        raise MediaError(f"{ad_id!r} isn't an ad id (sa-01, tk-02…)")
    name = f"launch-{ad_id}"
    found = [os.path.join(downloads, f) for f in os.listdir(downloads)
             if f == name + ".mp4" or (f.startswith(name + " (") and f.endswith(").mp4"))]
    if not found:
        partial = [f for f in os.listdir(downloads) if f.startswith(name) and f.endswith(".crdownload")]
        raise MediaError(f"no {name}.mp4 in {downloads}" + (": Chrome is still saving it, try again in a moment"
                                                             if partial else ": Chrome didn't save it"))
    src = max(found, key=os.path.getmtime)
    try:
        info = probe(src)
    except MediaError:
        info = {"video": False}
    if not info["video"]:
        raise MediaError(f"{os.path.basename(src)} isn't a video: left in {downloads}; download it again")
    out = os.path.join(folder, "media", "raw", f"{ad_id}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    shutil.move(src, out)
    return out, info


def frame(video, out, at):
    info = probe(video)
    if not info["video"]:
        raise MediaError(f"{video} has no picture")
    at = min(max(0.0, at), max(0.0, info["dur"] - 0.1)) if info["dur"] > 0.1 else 0.0
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    run([kit.which("ffmpeg") or "ffmpeg", "-y", "-v", "error", "-ss", f"{at:.2f}", "-i", video, "-frames:v", "1",
         "-vf", "scale='min(720,iw)':-2", "-q:v", "3", out])
    return at


def sheet(video, out, n):
    info = probe(video)
    if not info["video"] or info["dur"] <= 0:
        raise MediaError(f"{video} has no video to look at")
    rows = (n + 3) // 4
    times = [info["dur"] * (i + 0.5) / n for i in range(n)]
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    run([kit.which("ffmpeg") or "ffmpeg", "-y", "-v", "error", "-i", video, "-vf",
         f"fps={n / info['dur']:.6f},scale=270:-2,tile=4x{rows}:padding=6:margin=6:color=white",
         "-frames:v", "1", "-q:v", "3", out])
    return info, times


def reuse(video, out, start, end, keep, covers, speed, grade, audio):
    info = probe(video)
    if not info["video"]:
        raise MediaError(f"{video} has no video")
    if end is None or end > info["dur"]:
        end = info["dur"]
    if not (0 <= start < end):
        raise MediaError(f"--from {start} --to {end}: the clip is {info['dur']:.2f} s long")
    if not (1.0 <= speed <= 1.5):
        raise MediaError("--speed goes from 1.0 to 1.5 (1.06 by default): faster than that looks wrong")
    keep = tighten(keep)
    graph = reuse_filter(info["w"], info["h"], keep, covers, speed, grade)
    cmd = [kit.which("ffmpeg") or "ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-to", f"{end:.3f}",
           "-i", video, "-filter_complex", graph, "-map", "[v]"]
    if audio and info["audio"]:
        cmd += ["-map", "0:a:0", "-af", atempo(speed), *kit.AAC, "-b:a", "160k", "-ar", "48000", "-ac", "2"]
    else:
        cmd += ["-an"]
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    cmd += ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    run(cmd)
    return probe(out), keep


def main(argv):
    kit.setup()
    ap = argparse.ArgumentParser(description="Competitor footage: download, look, and the transformed reuse copy.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("fetch")
    s.add_argument("url")
    s.add_argument("out")
    s = sub.add_parser("collect")
    s.add_argument("ids", nargs="+", help="ad ids, as in research.json (sa-01 tk-02 …)")
    s.add_argument("--dir", default="launch")
    s.add_argument("--downloads", default=None, help="where Chrome saves (default: the Downloads folder)")
    s = sub.add_parser("frame")
    s.add_argument("video")
    s.add_argument("out")
    s.add_argument("--at", type=float, default=1.0)
    s = sub.add_parser("sheet")
    s.add_argument("video")
    s.add_argument("out")
    s.add_argument("--n", type=int, default=12)
    s = sub.add_parser("reuse")
    s.add_argument("video")
    s.add_argument("out")
    s.add_argument("--from", dest="start", type=float, default=0.0)
    s.add_argument("--to", dest="end", type=float)
    s.add_argument("--keep", required=True, help="x,y,w,h of the part to keep, fractions of the frame")
    s.add_argument("--cover", action="append", default=[], help="x,y,w,h of a logo or text to blur (repeat)")
    s.add_argument("--speed", type=float, default=1.06)
    s.add_argument("--grade", choices=sorted(GRADES), default="warm")
    s.add_argument("--audio", action="store_true", help="keep the clip's own sound (never their voice or music)")
    a = ap.parse_args(argv)
    if not kit.which("ffmpeg") or not kit.which("ffprobe"):
        raise MediaError("ffmpeg isn't installed (creative-setup installs it)")

    if a.cmd == "fetch":
        info, size = fetch(a.url, a.out)
        what = f"{info['w']}×{info['h']}, {info['dur']:.1f} s" if info["dur"] > 0.1 else f"{info['w']}×{info['h']} image"
        print(f"✅ {kit.rel(a.out)}: {what}, {size / 1e6:.1f} MB")
        return 0
    if a.cmd == "collect":
        downloads, missing = a.downloads or downloads_folder(), 0
        if not os.path.isdir(downloads):
            raise MediaError(f"no folder {downloads}: pass --downloads <where Chrome saves>")
        for ad_id in a.ids:
            try:
                out, info = collect(ad_id, a.dir, downloads)
            except MediaError as err:
                print(f"❌ {ad_id}: {err}")
                missing += 1
                continue
            print(f"✅ {kit.rel(out)}: {info['w']}×{info['h']}, {info['dur']:.1f} s")
        return 1 if missing else 0
    if a.cmd == "frame":
        at = frame(a.video, a.out, a.at)
        print(f"✅ {kit.rel(a.out)}: the frame at {at:.1f} s")
        return 0
    if a.cmd == "sheet":
        info, times = sheet(a.video, a.out, max(4, min(a.n, 24)))
        print(f"✅ {kit.rel(a.out)}: {len(times)} frames of {info['dur']:.1f} s, left to right, top to bottom:")
        print("   " + "  ".join(f"{i + 1}={t:.1f}s" for i, t in enumerate(times)))
        return 0
    covers = [box(c, "cover") for c in a.cover]
    info, keep = reuse(a.video, a.out, a.start, a.end, box(a.keep, "keep"), covers, a.speed, a.grade, a.audio)
    print(f"✅ {kit.rel(a.out)}: {info['dur']:.2f} s, {info['w']}×{info['h']}, kept "
          + ",".join(f"{v:.2f}" for v in keep) + f", {len(covers)} blurred, ×{a.speed:g}, {a.grade}"
          + (", with its sound" if info["audio"] else ", no sound"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
