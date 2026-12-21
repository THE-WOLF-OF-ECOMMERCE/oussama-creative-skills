#!/usr/bin/env python3
"""research.py: the launch skill's research folder, and the research settings.

  python3 research.py init <product photo> [--dir launch]
        Makes the product's research folder in the project folder: the photo (copied, kept as it was, plus a PNG copy
        every tool can open), research.json to fill in, and the folders for ad screenshots, study cards and footage.
        An existing research.json is never overwritten.
  python3 research.py status [--dir launch]
        The spy tool, the Claude in Chrome extension, and how much of the research cap is used.
  python3 research.py spy <minea|winninghunter|other name|none>
        Saves the student's answer to "Do you have a spy tool?" (creative-setup asks it once).

The research cap (approved for every product): at most 10 searches and 40 ads, all markets together.
"""
import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import launchlib  # noqa: E402
import kit  # noqa: E402

MAX_SEARCHES, MAX_ADS = 10, 40
FOLDERS = ["product", "shots", "studies", os.path.join("media", "raw"), os.path.join("media", "reuse"),
           os.path.join("media", "sheets")]


def skeleton(photo):
    return {
        "version": 1,
        "date": datetime.date.today().isoformat(),
        "product": {"photo": photo, "name": "", "brand": "", "what": "", "problem": "", "ingredients": [],
                    "claims": [], "disclaimer": "", "notes": ""},
        "intake": {"market": "", "dialect": "", "price_offer": "", "cpa_target": None, "proof": "", "questions": []},
        "searches": [],
        "ads": [],
        "markets": [],
        "angles": [],
        "personas": [],
        "studies": [],
        "best_fact": {},
        "media": [],
        "warnings": [],
        "summary": [],
    }


def init(photo, folder):
    if not os.path.isfile(photo):
        raise SystemExit(f"❌ no such photo: {photo}")
    for d in FOLDERS:
        os.makedirs(os.path.join(folder, d), exist_ok=True)
    name = os.path.basename(photo)
    copy = os.path.join(folder, "product", name)
    if not os.path.exists(copy):
        shutil.copy2(photo, copy)          # a copy: the student's own file stays where it is, untouched
    png = os.path.join(folder, "product", "product.png")
    if not name.lower().endswith(".png") and not os.path.exists(png):
        ff = kit.which("ffmpeg")
        r = subprocess.run([ff, "-y", "-v", "error", "-i", copy, "-frames:v", "1", png], capture_output=True,
                           text=True, encoding="utf-8", errors="replace") if ff else None
        if not r or r.returncode or not os.path.exists(png):
            print(f"⚠️ couldn't make a PNG copy of {name}: the report shows the photo as it is")
            png = copy
    elif name.lower().endswith(".png"):
        png = copy
    path = os.path.join(folder, "research.json")
    if os.path.exists(path):
        print(f"✅ {kit.rel(path)} is already there: kept as it is")
    else:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(skeleton(os.path.relpath(png, folder).replace("\\", "/")), f, ensure_ascii=False, indent=2)
        print(f"✅ {kit.rel(path)}: made")
    print(f"✅ {kit.rel(folder)}/: product/, shots/, studies/, media/raw/, media/reuse/, media/sheets/")
    print(f"   photo: {kit.rel(png)}")
    return 0


def status(folder):
    s = launchlib.spy()
    print(("✅" if s else "⚠️") + f" spy tool: {launchlib.spy_label(s)}"
          + ("" if s else " (creative-setup asks once; research.py spy <name|none>)"))
    ext = launchlib.claude_extension()
    if ext:
        print(f"✅ Claude in Chrome: the extension is in {ext[0]} ({ext[1]} profile), version {ext[2]}. "
              "In Claude Code, /chrome shows whether it is connected.")
    else:
        print(f"⚠️ Claude in Chrome: the extension isn't in Chrome or Edge. Install it: {launchlib.STORE_URL}, "
              "then type /chrome in Claude Code.")
    path = os.path.join(folder, "research.json")
    if not os.path.exists(path):
        print(f"   no research yet in {kit.rel(folder)}/ (research.py init <photo>)")
        return 0
    with open(path, encoding="utf-8") as f:
        r = json.load(f)
    ns, na = len(r.get("searches", [])), len(r.get("ads", []))
    print(f"{'✅' if ns <= MAX_SEARCHES else '❌'} searches: {ns} of {MAX_SEARCHES}")
    print(f"{'✅' if na <= MAX_ADS else '❌'} ads: {na} of {MAX_ADS}")
    print(f"   studies: {len(r.get('studies', []))} · footage saved: {len(r.get('media', []))}")
    return 0 if ns <= MAX_SEARCHES and na <= MAX_ADS else 1


def main(argv):
    kit.setup()
    ap = argparse.ArgumentParser(description="The launch skill's research folder and settings.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("init")
    s.add_argument("photo")
    s.add_argument("--dir", default="launch")
    s = sub.add_parser("status")
    s.add_argument("--dir", default="launch")
    s = sub.add_parser("spy")
    s.add_argument("name")
    a = ap.parse_args(argv)
    if a.cmd == "init":
        return init(a.photo, a.dir)
    if a.cmd == "status":
        return status(a.dir)
    name = launchlib.set_spy(a.name)
    print(f"✅ spy tool saved: {launchlib.spy_label(name)}")
    if name != "none":
        site = launchlib.SPY_TOOLS.get(name, (None, None))[1]
        print("   Sign in to it once in your own Chrome" + (f" ({site})" if site else "")
              + ": research opens it there, through Claude in Chrome.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
