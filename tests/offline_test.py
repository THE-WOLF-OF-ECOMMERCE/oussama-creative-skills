#!/usr/bin/env python3
"""Runs the pack's three planners end to end on made-up inputs, cuts an educational ad's shots to a voice, builds a launch research report from made-up research, then its brief and priced proposals. Offline and free: no Flow, no voice provider, no credits.

It proves that Arabic goes in and comes out unchanged whatever the PC's code page is. CI runs it on Windows, and it
runs on a Mac too. The planners read the student's Arabic lines, print a report full of Arabic and symbols through a
pipe (the way Claude Code reads it), and write the JSON that flow-mcp reads. The product folder has an Arabic name
with a space, as a student's often does.

  python3 tests/offline_test.py          exit 0 when every check passes; one line per check either way

The inputs are in tests/fixtures/: «زخم» is made up (skills/short-podcast/references/examples/energy-test.md).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, "plugins", "creative-pack")
FIX = os.path.join(ROOT, "tests", "fixtures")
AVATARS = os.path.join(PACK, "skills", "short-podcast", "avatars", "short-podcast")
sys.path.insert(0, os.path.join(PACK, "shared", "edit-kit"))
import kit  # noqa: E402

kit.setup()
failed = []


def check(ok, what):
    print(("PASS  " if ok else "FAIL  ") + what)
    if not ok:
        failed.append(what)
    return ok


def env():
    """The student's PC as it is: no UTF-8 mode. On a Mac, a cp1252 pipe stands in for a Windows one."""
    e = {k: v for k, v in os.environ.items() if k not in ("PYTHONIOENCODING", "PYTHONUTF8")}
    e["PYTHONUTF8"] = "0"   # Python 3.15 turns UTF-8 mode on by default; students may run an older one
    if not kit.WINDOWS:
        e["PYTHONIOENCODING"] = "cp1252"
    return e


def run(script, *args, cwd):
    r = subprocess.run([sys.executable, os.path.join(PACK, script), *args], cwd=cwd, env=env(), capture_output=True)
    try:
        out = r.stdout.decode("utf-8")
        utf8 = True
    except UnicodeDecodeError:
        out, utf8 = r.stdout.decode("utf-8", "replace"), False
    name = "/".join(script.split("/")[1::2])   # skills/short-podcast/scripts/plan.py -> short-podcast/plan.py
    check(r.returncode == 0, f"{name}: exit 0 (got {r.returncode})"
          + ("" if r.returncode == 0 else "\n" + r.stderr.decode("utf-8", "replace")[-1500:] + out[-1500:]))
    check(utf8, f"{name}: prints UTF-8")
    check("✅" in out and "❌" not in out.split("Result")[0], f"{name}: report has ✅ and no ❌")
    return out


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def lines_of(path):
    with open(path, encoding="utf-8") as f:
        return [ln.split("|", 1)[1].strip() for ln in f if ln.strip() and not ln.startswith("#")]


def short_podcast(root):
    d = os.path.join(root, "podcasts", "p1")
    os.makedirs(d)
    shutil.copy(os.path.join(FIX, "zakham-script.txt"), os.path.join(d, "script.txt"))
    pod = {"name": "zakham-p1", "script": "podcasts/p1/script.txt", "avatars": os.path.join(AVATARS, "avatars.json"),
           "avatar": "host-01", "product_name": "زخم", "dialect": "Saudi Gulf Arabic", "quality": "360p",
           "media_plan": [{"id": "m01", "beat": "hook", "prompt": "Premium stylized 3D explainer animation: a cup of "
                           "Arabic coffee, dark spheres cover the glowing lights of a brain. Slow push-in."}],
           "clips": "podcasts/p1/clips"}
    with open(os.path.join(d, "pod.json"), "w", encoding="utf-8") as f:
        json.dump(pod, f, ensure_ascii=False, indent=1)
    out = run("skills/short-podcast/scripts/plan.py", os.path.join("podcasts", "p1", "pod.json"), cwd=root)
    plan = load(os.path.join(d, "flow-avatar.json"))
    lines = lines_of(os.path.join(FIX, "zakham-script.txt"))
    check(len(plan["scenes"]) == len(lines), f"short-podcast: {len(lines)} avatar clips planned")
    lost = [ln for ln, sc in zip(lines, plan["scenes"]) if f'"{ln}"' not in sc["prompt"]]
    check(not lost, "short-podcast: every Arabic line reaches its Flow prompt exactly" + (f": lost {lost}" if lost else ""))
    check(all(os.path.isabs(p) for p in plan["outputs"]), "short-podcast: clip outputs are full paths")
    with open(os.path.join(d, "plan.txt"), encoding="utf-8") as f:
        check("Result: 0 ❌" in f.read(), "short-podcast: plan.txt written in UTF-8")
    check("زخم" in out, "short-podcast: the report shows the Arabic product name")


def animation(root):
    d = os.path.join(root, "stories", "s1")
    os.makedirs(d)
    os.makedirs(os.path.join(root, "characters"))
    shutil.copy(os.path.join(FIX, "zakham-story.json"), os.path.join(d, "story.json"))
    shutil.copy(os.path.join(AVATARS, "animation", "anim-02-young-red-shemagh-arms-crossed.webp"),
                os.path.join(root, "characters", "fahd.jpeg"))
    shutil.copy(os.path.join(AVATARS, "host-01-clean.jpeg"), os.path.join(root, "product.jpg"))
    out = run("skills/animation/scripts/plan.py", os.path.join("stories", "s1", "story.json"), cwd=root)
    story = load(os.path.join(FIX, "zakham-story.json"))
    plan = load(os.path.join(d, "flow-clips.json"))
    check(len(plan["scenes"]) == len(story["shots"]), f"animation: {len(story['shots'])} clips planned")
    said = [x["text"] for s in story["shots"] for x in s.get("say", [])]
    lost = [t for t in said if t not in out]
    check(not lost, "animation: every Arabic line shows in the report exactly" + (f": lost {lost}" if lost else ""))


def cloning(root):
    d = os.path.join(root, "broll")
    os.makedirs(d)
    shutil.copy(os.path.join(FIX, "zakham-shots.json"), os.path.join(d, "zakham-shots.json"))
    if not os.path.exists(os.path.join(root, "product.jpg")):
        shutil.copy(os.path.join(AVATARS, "host-01-clean.jpeg"), os.path.join(root, "product.jpg"))
    run("skills/cloning/scripts/plan_broll.py", os.path.join("broll", "zakham-shots.json"), cwd=root)
    plan = load(os.path.join(d, "flow-zakham.json"))
    shots = load(os.path.join(FIX, "zakham-shots.json"))["shots"]
    check(len(plan["scenes"]) == len(shots), f"cloning: {len(shots)} b-roll clips planned")
    with open(os.path.join(d, "zakham.md"), encoding="utf-8") as f:
        note = f.read()
    lost = [s["use"] for s in shots if s["use"] not in note]
    check(not lost, "cloning: the library note keeps every Arabic use line" + (f": lost {lost}" if lost else ""))


def educational_ad(root):
    """build_clips.py cuts a still and a video to the voice, every clip as long as its slot; a too-short video fails."""
    if not shutil.which("ffmpeg"):
        print("SKIP  educational-ad: build_clips needs ffmpeg (not installed here)")
        return
    d = os.path.join(root, "edu", "v1")
    os.makedirs(d)
    ff = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
    ff("-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", "2.5", os.path.join(d, "voice.wav"))
    ff("-f", "lavfi", "-i", "testsrc2=s=720x1280", "-frames:v", "1", os.path.join(d, "لقطة 1.png"))
    ff("-f", "lavfi", "-i", "testsrc2=s=640x360:r=24:d=1.2", "-pix_fmt", "yuv420p", os.path.join(d, "omni.mp4"))
    slots = [(0.0, 0.9), (0.9, 1.5), (2.4, 0.4)]   # (at, length); the voice ends at 2.5 s, + a 0.3 s tail
    shots = {"voice": "voice.wav", "tail": 0.3, "out": "clips", "shots": [
        {"at": 0.0, "src": "لقطة 1.png", "move": "in"},
        {"at": 0.9, "src": "omni.mp4", "from": 0.1},         # 1.1 s of video for 1.5 s: 1.36x slower
        {"at": 2.4, "src": os.path.join(d, "لقطة 1.png"), "move": "down"}]}
    with open(os.path.join(d, "shots.json"), "w", encoding="utf-8") as f:
        json.dump(shots, f, ensure_ascii=False)
    out = run("skills/educational-ad/scripts/build_clips.py", os.path.join("edu", "v1", "shots.json"), cwd=root)
    clips = json.loads([ln for ln in out.splitlines() if ln.startswith("[")][0])
    check(len(clips) == 3 and all(os.path.isabs(c) and os.path.isfile(c) for c in clips),
          "educational-ad: 3 clips, full paths, in the ad's folder")
    probe = lambda c: subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                      "stream=width,height:format=duration", "-of", "json", c], capture_output=True,
                                     text=True, encoding="utf-8", errors="replace").stdout
    info = [json.loads(probe(c)) for c in clips]
    sizes = {(i["streams"][0]["width"], i["streams"][0]["height"]) for i in info}
    check(sizes == {(1080, 1920)}, f"educational-ad: every clip 1080x1920 ({sizes})")
    lengths = [round(float(i["format"]["duration"]), 2) for i in info]
    check(all(abs(n - want) < 0.05 for n, (_, want) in zip(lengths, slots)),
          f"educational-ad: every clip as long as its slot ({lengths})")
    shots["shots"][2]["at"] = 2.7                               # the video's slot grows to 1.8 s: too long even 1.6x slower
    with open(os.path.join(d, "shots-short.json"), "w", encoding="utf-8") as f:
        json.dump(shots, f, ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(PACK, "skills", "educational-ad", "scripts", "build_clips.py"),
                        os.path.join("edu", "v1", "shots-short.json")], cwd=root, env=env(), capture_output=True)
    said = r.stdout.decode("utf-8", "replace")
    check(r.returncode == 1 and "❌ shot 2" in said, "educational-ad: a video too short for its slot stops with exit 1")
    long = "هذه جملة طويلة جدا لا تدخل في سطر واحد أبدا"
    ff("-f", "lavfi", "-i", "color=c=black:s=1080x1920:d=1", "-pix_fmt", "yuv420p", os.path.join(d, "film.mp4"))
    with open(os.path.join(d, "captions.json"), "w", encoding="utf-8") as f:
        json.dump({"film": "film.mp4", "voice": "voice.wav", "phrases": ["هذا اختبار", long], "out": "out.mp4"}, f,
                  ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(PACK, "skills", "educational-ad", "scripts", "captions.py"),
                        os.path.join("edu", "v1", "captions.json")], cwd=root, env=env(), capture_output=True)
    said = r.stdout.decode("utf-8", "replace")
    check(r.returncode == 1 and f"❌ «{long}»" in said and "split it" in said,
          "educational-ad: captions.py refuses a phrase too long for one line, naming it in Arabic")
    # music_gap.py: a narrator who pauses 0.6 s every 2 s, and a music bed 18 dB (then 30 dB) under the voice
    talk = "0.5*sin(2*PI*440*t)*lt(mod(t,2),1.4)"
    ff("-f", "lavfi", "-i", f"aevalsrc='{talk}':s=24000:d=12", os.path.join(d, "narrator.wav"))
    for db, want in ((18, 0), (30, 1)):
        bed = 0.5 * 10 ** (-db / 20)
        ff("-f", "lavfi", "-i", f"aevalsrc='{talk}+{bed:.4f}*sin(2*PI*220*t)':s=24000:d=12",
           os.path.join(d, f"mix {db}.wav"))
        r = subprocess.run([sys.executable, os.path.join(PACK, "skills", "educational-ad", "scripts", "music_gap.py"),
                            os.path.join(d, "narrator.wav"), os.path.join(d, f"mix {db}.wav")], cwd=root, env=env(),
                           capture_output=True)
        said = r.stdout.decode("utf-8", "replace").strip()
        m = re.search(r"music ([\d.]+) dB under", said)
        check(r.returncode == want and m and abs(float(m.group(1)) - db) < 1.5,
              f"educational-ad: music_gap.py measures a bed {db} dB under the voice (said: {said[:70]})")


def launch(root):
    """launch: PubMed's answers parsed (saved, made up), the abstract card, the research folder, a transformed reuse
    clip, and the Arabic report from a made-up research.json (the cap enforced). The picture of the report only where
    the renderer's Chrome is set up (CI's earlier step does it)."""
    scripts = os.path.join(PACK, "skills", "launch", "scripts")
    sys.path.insert(0, scripts)
    import studies
    fx = os.path.join(FIX, "launch")
    with open(os.path.join(fx, "pubmed-esearch.json"), encoding="utf-8") as f:
        check(studies.parse_search(f.read()) == ["90000001", "90000002"], "launch/studies: search ids")
    with open(os.path.join(fx, "pubmed-esummary.json"), encoding="utf-8") as f:
        rows = studies.parse_summary(f.read())
    check([(r["year"], r["type"]) for r in rows] == [("2026", "meta-analysis"), ("2019", "RCT")],
          "launch/studies: year and type (an untagged meta-analysis read from its title)")
    with open(os.path.join(fx, "pubmed-efetch.xml"), encoding="utf-8") as f:
        d = studies.parse_abstract(f.read())
    check(d["doi"] == "10.0000/test.1" and len(d["sections"]) == 3 and d["sections"][1][1].startswith("Eight trials (612"),
          "launch/studies: the abstract's sections, inline tags flattened, the DOI")
    page, found = studies.card_html(d, ["Ginseng reduced tiredness scores compared with placebo", "not in it"])
    check(found == [True, False] and "<mark>Ginseng reduced tiredness\nscores" not in page and page.count("<mark>") == 1
          and "&amp; it is not" in page, "launch/studies: the card marks the quote, says what it can't find, escapes text")

    proj = os.path.join(root, "launch test")
    os.makedirs(proj)
    ff = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
    photo = os.path.join(proj, "صورة المنتج.jpg")
    ff("-f", "lavfi", "-i", "testsrc2=s=600x800", "-frames:v", "1", photo)
    run("skills/launch/scripts/research.py", "init", photo, cwd=proj)
    lf = os.path.join(proj, "launch")
    check(os.path.isfile(os.path.join(lf, "research.json")) and os.path.isfile(os.path.join(lf, "product", "product.png"))
          and os.path.isfile(photo), "launch/research: init made the folder and a PNG copy, the photo stays")

    raw = os.path.join(lf, "media", "raw", "sa-01.mp4")
    ff("-f", "lavfi", "-i", "testsrc2=s=720x1280:r=30:d=4", "-f", "lavfi", "-i", "sine=f=300:d=4", "-c:v", "libx264",
       "-pix_fmt", "yuv420p", *kit.AAC, "-shortest", raw)
    reuse = os.path.join(lf, "media", "reuse", "m01.mp4")
    out = run("skills/launch/scripts/media.py", "reuse", raw, reuse, "--from", "0.5", "--to", "3.5", "--keep",
              "0,0,1,1", "--cover", "0.7,0.02,0.25,0.08", cwd=proj)
    info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height", "-of", "json",
                           reuse], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    streams = json.loads(info)["streams"]
    check([(x["codec_type"], x.get("width"), x.get("height")) for x in streams] == [("video", 1080, 1920)]
          and "kept 0.03,0.03,0.94,0.94" in out, "launch/media: reuse is 1080x1920, cropped at least 6%, no sound")
    run("skills/launch/scripts/media.py", "frame", raw, os.path.join(lf, "shots", "sa-01.jpg"), cwd=proj)

    shutil.copy(os.path.join(fx, "research.json"), os.path.join(lf, "research.json"))
    shutil.copy(os.path.join(lf, "product", "product.png"), os.path.join(lf, "studies", "90000001.png"))
    run("skills/launch/scripts/report.py", "build", cwd=proj)
    with open(os.path.join(lf, "report.html"), encoding="utf-8") as f:
        page = f.read()
    report = sys.modules.get("report") or __import__("report")
    want = ["زخم", "«تعبان كل يوم الساعة ثلاث؟»", report.REUSE_WARNING, "شغّال من 78 يوم", "قصّ شعار المتجر"]
    lost = [w for w in want if w not in page]
    check('dir="rtl"' in page and not lost, "launch/report: Arabic RTL page, every Arabic line exact"
          + (f": lost {lost}" if lost else ""))
    check(os.path.isfile(os.path.join(lf, "media", "sheets", "m01.jpg")), "launch/report: a poster for the reused clip")
    flag, summary = page.find("<section class='flag'>"), page.find("<h2>باختصار</h2>")
    check(0 < flag < summary and "«يعالج التعب المزمن»" in page[flag:summary] and report.OWN_FLAG in page
          and "صفحة الطالب" not in page[page.find("المنافسون في"):page.find("إعلاناتك الشغّالة")],
          "launch/report: the student's own ad with an unsupported claim is flagged first, not among the competitors")
    check("<a class='noshot' href='https://ads.tiktok.com/x'>بدون صورة</a>" in page
          and "<bdi dir='ltr'>&quot;Why you crash at 3 pm&quot;</bdi>" in page,
          "launch/report: an ad with no picture gets a tile in its place; an English hook keeps its direction")

    wrong = load(os.path.join(lf, "research.json"))
    wrong["ads"][0]["unsupported"] = [{"claim": "«يعالج»"}]
    with open(os.path.join(lf, "research.json"), "w", encoding="utf-8") as f:
        json.dump(wrong, f, ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(scripts, "report.py"), "check"], cwd=proj, env=env(),
                       capture_output=True)
    said = r.stdout.decode("utf-8", "replace")
    check(r.returncode == 1 and "❌ ad sa-01: unsupported is for the student's own ads" in said
          and "❌ ad sa-01: each unsupported entry needs claim" in said,
          "launch/report: an unsupported claim on a competitor's ad, or without its why, stops it")

    held = load(os.path.join(fx, "research.json"))
    held["studies_hold"] = {"why": "الدراسات موقوفة لين نعرف كمية كل مكوّن في العلبة", "studies": held["studies"]}
    held["studies"], held["best_fact"] = [], {}
    with open(os.path.join(lf, "research.json"), "w", encoding="utf-8") as f:
        json.dump(held, f, ensure_ascii=False)
    run("skills/launch/scripts/report.py", "build", cwd=proj)
    with open(os.path.join(lf, "report.html"), encoding="utf-8") as f:
        page = f.read()
    check("الدراسات موقوفة لين نعرف كمية كل مكوّن في العلبة" in page and ">TEST<" in page
          and "نتيجة مختلَقة للاختبار" not in page and "أقوى معلومة للإعلان" not in page,
          "launch/report: studies on hold are listed with the reason, without their results or a best fact")

    # Chrome saves the ad videos (Claude in Chrome hides the signed links); collect moves them into the project.
    dl = os.path.join(root, "Downloads")
    os.makedirs(dl)
    shutil.copy(raw, os.path.join(dl, "launch-sa-09.mp4"))
    os.utime(os.path.join(dl, "launch-sa-09.mp4"), (1, 1))  # the older copy
    shutil.copy(raw, os.path.join(dl, "launch-sa-09 (1).mp4"))
    with open(os.path.join(dl, "launch-sa-08.mp4"), "w", encoding="utf-8") as f:
        f.write("<html>not a video</html>")
    r = subprocess.run([sys.executable, os.path.join(scripts, "media.py"), "collect", "sa-09", "sa-08", "../x",
                        "--downloads", dl], cwd=proj, env=env(), capture_output=True)
    said = r.stdout.decode("utf-8", "replace")
    check(r.returncode == 1 and "✅ launch/media/raw/sa-09.mp4: 720×1280" in said.replace("\\", "/")
          and os.path.isfile(os.path.join(lf, "media", "raw", "sa-09.mp4"))
          and not os.path.exists(os.path.join(dl, "launch-sa-09 (1).mp4"))
          and os.path.exists(os.path.join(dl, "launch-sa-09.mp4"))
          and "❌ sa-08" in said and not os.path.exists(os.path.join(lf, "media", "raw", "sa-08.mp4"))
          and os.path.exists(os.path.join(dl, "launch-sa-08.mp4")) and "❌ ../x" in said,
          "launch/media: collect moves Chrome's newest copy, leaves what isn't a video, refuses a path as an id")
    r = subprocess.run([sys.executable, os.path.join(scripts, "media.py"), "fetch",
                        "https://video.example/v.mp4?[BLOCKED: Cookie/query string data]", "x.mp4"],
                       cwd=proj, env=env(), capture_output=True)
    check(r.returncode != 0 and "media.py collect" in (r.stdout + r.stderr).decode("utf-8", "replace"),
          "launch/media: a link Chrome hid points to the Chrome download and collect")

    big = load(os.path.join(fx, "research.json"))
    big["searches"] = big["searches"] * 6
    with open(os.path.join(lf, "research.json"), "w", encoding="utf-8") as f:
        json.dump(big, f, ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(scripts, "report.py"), "check"], cwd=proj, env=env(),
                       capture_output=True)
    said = r.stdout.decode("utf-8", "replace")
    check(r.returncode == 1 and "❌ 12 searches: the cap is 10" in said, "launch/report: more than 10 searches stops it")

    sys.path.insert(0, os.path.join(PACK, "shared", "edit-kit"))
    import render
    if render.find_playwright():
        shutil.copy(os.path.join(fx, "research.json"), os.path.join(lf, "research.json"))
        run("skills/launch/scripts/report.py", "build", "--png", cwd=proj)
        check(os.path.getsize(os.path.join(lf, "report.png")) > 20000, "launch/report: the whole page as a picture")
    else:
        print("SKIP  launch/report: no playwright-core here (render.py setup), no picture")


def launch_brief(root):
    """launch phase 2: the pack's claim line checked in every reused clip, the brief drafted from research.json and read
    by every skill (and nothing when there is none), the proposals checked and priced, and the pack-angle line in a
    cloning pack shot's prompt."""
    scripts = os.path.join(PACK, "skills", "launch", "scripts")
    sys.path.insert(0, scripts)
    import proposals
    import brief
    fx = os.path.join(FIX, "launch")
    proj = os.path.join(root, "brief test")
    lf = os.path.join(proj, "launch")
    for d in ("product", "studies", "shots", os.path.join("media", "reuse")):
        os.makedirs(os.path.join(lf, d))
    ff = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)  # noqa: E731
    ff("-f", "lavfi", "-i", "testsrc2=s=600x800", "-frames:v", "1", os.path.join(lf, "product", "product.png"))
    ff("-f", "lavfi", "-i", "testsrc2=s=600x800", "-frames:v", "1", os.path.join(lf, "shots", "sa-01.jpg"))
    shutil.copy(os.path.join(lf, "product", "product.png"), os.path.join(lf, "studies", "90000001.png"))
    for m in ("m01", "m02"):
        ff("-f", "lavfi", "-i", "testsrc2=s=1080x1920:r=30:d=2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           os.path.join(lf, "media", "reuse", f"{m}.mp4"))

    def say(*args, cwd=proj, script="skills/launch/scripts/report.py"):
        r = subprocess.run([sys.executable, os.path.join(PACK, script), *args], cwd=cwd, env=env(), capture_output=True)
        return r.returncode, r.stdout.decode("utf-8", "replace")

    code, out = say("show", "--for", "cloning", script="shared/edit-kit/brief.py")
    check(code == 0 and "No launch/brief.json here: ask every input as usual." in out,
          "brief: no brief → every skill asks as before")

    r = load(os.path.join(fx, "research.json"))
    claim = "يقلل التعب في وقت قياسي"
    r["product"]["pack_claim"] = claim
    r["media"].append({**r["media"][0], "id": "m02", "reuse": "media/reuse/m02.mp4"})
    with open(os.path.join(lf, "research.json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False)
    code, out = say("check")
    check(code == 1 and f"❌ clip m01: the pack carries «{claim}»" in out,
          "launch/report: with a pack claim line, every reused clip must be checked for it")
    r["media"][0]["pack_claim_readable"], r["media"][1]["pack_claim_readable"] = "0.0–1.5", ""
    with open(os.path.join(lf, "research.json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False)
    run("skills/launch/scripts/report.py", "build", cwd=proj)
    with open(os.path.join(lf, "report.html"), encoding="utf-8") as f:
        page = f.read()
    check(page.count("ما نستعملها كذا") == 1 and f"«{claim}»: نصوّر العبوة من زاوية" in page,
          "launch/report: the clip where the pack line reads is flagged; the product shows the line and the rule")

    run("skills/launch/scripts/proposals.py", "brief", cwd=proj)
    b = load(os.path.join(lf, "brief.json"))
    check(b["product"]["pack_claim"] == claim and [c["id"] for c in b["reuse"]] == ["m02"]
          and b["reuse"][0]["file"] == "launch/media/reuse/m02.mp4" and b["proof"]["use"] == []
          and b["disclaimer"]["on_landing_page"] is None and b["product"]["doses"] == "",
          "launch/brief: drafted from research.json, unknowns empty, only the clips whose pack line can't be read")
    b["disclaimer"]["on_landing_page"] = False
    b["proof"]["use"] = ["+3000 طلب"]
    b["dont_say"] = ["الكافيين، لين ينكتب في الصفحة"]
    check(b.get("hook_facts") == [], "launch/brief: drafted with no hook fact (they are found, never made up)")
    check(b.get("targets") == {"cpa": None, "min_impressions": 2000, "min_results": 10, "hook_rate": 0.25,
                               "hold_rate": 0.10, "ctr": 0.01},
          "launch/brief: drafted with Oussama's targets, the CPA target left to the student")
    b["targets"]["hook_rate"] = 25
    b["hook_facts"] = [{"id": "h1", "kind": "belief", "belief": "خبز البر ما يرفع السكر",
                        "truth": "خبز البر 74 والأبيض 75 في جداول المؤشر السكري",
                        "source": "Atkinson et al., Diabetes Care 2008", "link": "https://pubmed.ncbi.nlm.nih.gov/18835944/",
                        "quote": "White wheat bread 75 ± 2; Whole wheat/whole meal bread 74 ± 2",
                        "checked": "2026-12-21: the paper's table 1"},
                       {"id": "h2", "kind": "fact", "truth": "رقم بدون مصدر"}]
    with open(os.path.join(lf, "brief.json"), "w", encoding="utf-8") as f:
        json.dump(b, f, ensure_ascii=False)
    code, out = say("check", script="shared/edit-kit/brief.py")
    check(code == 1 and "❌ hook fact h2: needs source, link, quote, checked" in out,
          "brief: a hook fact without its source is refused")
    check("❌ targets.hook_rate is a share: 0.25 for 25%" in out, "brief: a target written as a percent is refused")
    b["hook_facts"] = b["hook_facts"][:1]
    b["targets"]["hook_rate"] = 0.25
    with open(os.path.join(lf, "brief.json"), "w", encoding="utf-8") as f:
        json.dump(b, f, ensure_ascii=False)
    out = run("skills/launch/scripts/proposals.py", "brief", cwd=proj)
    check("kept as it is" in out and load(os.path.join(lf, "brief.json"))["proof"]["use"] == ["+3000 طلب"],
          "launch/brief: an existing brief is never overwritten")
    run("shared/edit-kit/brief.py", "check", cwd=proj)
    out = run("shared/edit-kit/brief.py", "show", "--for", "short-podcast", cwd=proj)
    check("✅ market and dialect" in out and "✅ social proof             +3000 طلب" in out
          and "it goes in the ad caption" in out and f"⛔ the pack line «{claim}»" in out
          and "⛔ don't say: الكافيين، لين ينكتب في الصفحة" in out and "🎞 m02" in out
          and "doses per serving" in out.split("Ask the student")[1] and "a1 «تعب الساعة ثلاث»" in out,
          "brief: short-podcast takes what the brief holds, keeps its rules, asks only the rest")
    out = run("shared/edit-kit/brief.py", "show", "--for", "animation", cwd=proj)
    check("🎞" not in out and "studies" in out, "brief: animation gets no live-action clip to reuse")

    def prop(pid, skill, **kw):
        hooks = [{"title": f"عنوان {n}", "line": f"أول جملة {pid} {n}", "image": "صورة", "fact": "h1"} for n in (1, 2, 3)]
        return {"id": pid, "skill": skill, "title": "ليش التعب الساعة ثلاث؟", "idea": "فكرة", "audience": "موظفين",
                "problem": "تعب العصر", "angle": f"a{pid[1:]} · تعب الساعة ثلاث", "why": "شغّال في السوقين",
                "evidence": ["sa-01", "us-01"], "hooks": hooks, **kw}
    props = {"version": 1, "date": "2026-12-21", "notes": ["ملاحظة"],
             "proposals": [prop("p1", "educational-ad", first=True), prop("p2", "short-podcast", reuse=["m02"]),
                           prop("p3", "cloning"), prop("p4", "animation"), prop("p5", "short-podcast"),
                           prop("p6", "educational-ad"), prop("p7", "animation")]}
    with open(os.path.join(lf, "proposals.json"), "w", encoding="utf-8") as f:
        json.dump(props, f, ensure_ascii=False)
    out = run("skills/launch/scripts/proposals.py", "build", cwd=proj)
    p2 = proposals.price(props["proposals"][1])
    # short-podcast: 14 talking + 7 media, minus 1 reused, plus 2 extra hooks of 1 avatar + 1 media clip each
    check(p2[("360p", 6)] == (24, 144, 6) and p2[("360p", 8)] == (20, 160, 8) and p2[("720p", 8)] == (20, 480, 24)
          and proposals.price(props["proposals"][0])[("720p", 6)] == (5, 90, 0)
          and proposals.price(props["proposals"][3])[("360p", 6)] == (12, 72, 0)
          and re.search(r" all +558 ", out) and os.path.isfile(os.path.join(lf, "proposals.html")),
          "launch/proposals: priced with 3 hooks at 360p/720p and 6/8 s; talking clips fewer at 8 s; reuse saves one")
    with open(os.path.join(lf, "proposals.html"), encoding="utf-8") as f:
        page = f.read()
    check('dir="rtl"' in page and "ليش التعب الساعة ثلاث؟" in page and "16 لقطة فيها كلام و8 لقطات بدون كلام" in page
          and "البدايات الثلاث" in page and page.count(">عنوان 2</bdi></b>") == 7
          and page.count("pubmed.ncbi.nlm.nih.gov/18835944") == 21,
          "launch/proposals: the Arabic page, with each proposal's 3 hooks, the source of each, and clips")
    code, out = say("show", "--for", "educational-ad", "--proposal", "p1", script="shared/edit-kit/brief.py")
    check(code == 0 and "✅ angle and audience       a1 · تعب الساعة ثلاث · for: موظفين" in out
          and "✅ hook 2                   «عنوان 2» · أول جملة p1 2" in out and "· fact h1" in out
          and "💡 h1  «خبز البر ما يرفع السكر» → خبز البر 74" in out,
          "brief: a chosen proposal gives the skill its angle, audience, 3 hooks and their sourced facts")

    bad = json.loads(json.dumps(props))
    bad["proposals"][1]["reuse"] = ["m01"]
    bad["proposals"][3]["reuse"] = ["m02"]
    bad["proposals"][4]["title"] = "علاج التعب"
    bad["proposals"][5]["evidence"] = ["zz-9"]
    bad["proposals"][4]["idea"] = "المضيف يسأل الخبير عن التعب"
    bad["proposals"][5]["angle"] = "a1 · تعب الساعة ثلاث"
    bad["proposals"][6]["hooks"] = bad["proposals"][6]["hooks"][:2]
    del bad["proposals"][2]["hooks"][0]["fact"]
    bad["proposals"][2]["hooks"][1]["fact"] = "h9"
    with open(os.path.join(lf, "proposals.json"), "w", encoding="utf-8") as f:
        json.dump(bad, f, ensure_ascii=False)
    code, out = say("build", script="skills/launch/scripts/proposals.py")
    check(code == 1 and "❌ p2: clip m01 shows the pack line at 0.0–1.5 s" in out and "❌ p4: animation keeps one look" in out
          and "❌ p5: «علاج»" in out and "❌ p6: evidence zz-9" in out,
          "launch/proposals: a readable pack line, a reused clip in animation, cure wording and an unknown ad stop it")
    check("❌ p5: «مضيف»: a short podcast is one expert" in out and "❌ p6: same format and angle as p1" in out
          and "❌ p7: every video gets 3 hooks" in out,
          "launch/proposals: a host in a short podcast, a hook change posing as a video, and missing hooks stop it")
    check("❌ p3: hook 1 opens on no fact" in out and "❌ p3: hook 2: fact h9 isn't a sourced fact" in out,
          "launch/proposals: a hook with no sourced fact behind it stops it")
    bad["proposals"][2]["made"] = "edu/v1"
    with open(os.path.join(lf, "proposals.json"), "w", encoding="utf-8") as f:
        json.dump(bad, f, ensure_ascii=False)
    code, out = say("build", script="skills/launch/scripts/proposals.py")
    check("❌ p3: hook" not in out and "❌ p5: «علاج»" in out,
          "launch/proposals: a proposal already made keeps the hooks that ran; its other checks still run")

    # /launch iterate: made-up numbers for p1's 3 hooks, hook C wins; Oussama's targets; then the new creatives
    def targets(**t):
        bb = load(os.path.join(lf, "brief.json"))
        bb["targets"] = {**bb["targets"], **t}
        with open(os.path.join(lf, "brief.json"), "w", encoding="utf-8") as f:
            json.dump(bb, f, ensure_ascii=False)

    def kpis(k):
        with open(os.path.join(lf, "kpis.json"), "w", encoding="utf-8") as f:
            json.dump(k, f, ensure_ascii=False)
    with open(os.path.join(lf, "proposals.json"), "w", encoding="utf-8") as f:
        json.dump(props, f, ensure_ascii=False)
    ad = lambda h, imp, p3, tp, p50, clk, res: {"hook": h, "spend": 300, "impressions": imp, "plays_3s": p3,  # noqa: E731
                                                "thruplays": tp, "plays_50": p50, "link_clicks": clk, "results": res}
    kp = {"version": 1, "proposal": "p1", "currency": "SAR", "made_up": True,
          "ads": [ad("A", 40000, 8800, 2200, 1320, 440, 11), ad("B", 38000, 6840, 1368, 821, 342, 7),
                  ad("C", 41000, 13120, 4330, 2361, 525, 19)]}
    kpis(kp)
    out = run("skills/launch/scripts/iterate.py", "diagnose", cwd=proj)
    d = load(os.path.join(lf, "iterate.json"))
    t, w = d["trails"] or {}, d["weak"] or {}
    by_hook = {a["hook"]: a for a in d["ads"]}
    check(d["winner"] == "C" and d["leads"] == "hook" and (t.get("step"), t.get("behind")) == ("click", "A")
          and abs(t.get("by", 0) - 1.25) < 0.01 and not d["early"]
          and "🏆 winner: hook C" in out and "hook B loses most at hook rate" in out,
          "launch/iterate: the lowest CPA wins; why it won, where it trails, where each other hook loses")
    check(by_hook["A"]["below"] == ["hook"] and by_hook["B"]["below"] == ["hook", "click"] and by_hook["C"]["below"] == []
          and "hook B misses its target at: hook rate, CTR" in out and "CPA target not set" in out
          and (w.get("step"), w.get("why")) == ("click", "trails")
          and "weak step: clicks/viewer (hook A does better) → stronger proof, offer and CTA" in out,
          "launch/iterate: hook rate ≥ 25% and CTR ≥ 1% read; C meets them, so its weak step is where A beats it")
    kp["ads"][1]["plays_3s"] = 50000
    kpis(kp)
    code, out = say("diagnose", script="skills/launch/scripts/iterate.py")
    check(code == 1 and "hook B: impressions ≥ 3-second plays" in out, "launch/iterate: columns that can't be true stop it")
    kp["ads"][1]["plays_3s"] = 6840
    kpis(kp)
    targets(min_impressions=40500)
    code, out = say("diagnose", script="skills/launch/scripts/iterate.py")
    check(code == 3 and "⏳ hook A: 40000 impressions" in out and "hook C" not in out,
          "launch/iterate: hooks are compared only once each has min_impressions (the student's own number here)")
    targets(min_impressions=2000, min_results=20)
    code, out = say("diagnose", script="skills/launch/scripts/iterate.py")
    code2, out2 = say("build", script="skills/launch/scripts/iterate.py")
    check(code == 0 and "⏳ no winner yet: hook C leads" in out and code2 == 3 and "no winner yet" in out2,
          "launch/iterate: under min_results orders there is no winner, and no new creative is built")
    weak = {}
    for name_, t_ in (("hold", {"hold_rate": 0.40}), ("hook", {"hook_rate": 0.35}), ("cpa", {"cpa": 12})):
        targets(**{"min_results": 10, "hook_rate": 0.25, "hold_rate": 0.10, "cpa": None, **t_})
        run("skills/launch/scripts/iterate.py", "diagnose", cwd=proj)
        weak[name_] = load(os.path.join(lf, "iterate.json"))["weak"]
    check(weak["hold"] == {"step": "hold", "why": "target"} and weak["hook"] == {"step": "hook", "why": "target"}
          and weak["cpa"] == {"step": "order", "why": "cpa"},
          "launch/iterate: a missed target is the weak step (hook rate first); targets met but CPA above → the orders")

    def creative(cid, kind, skill="educational-ad", angle="a1 · تعب الساعة ثلاث", **kw):
        c = prop(cid, skill, angle=angle, keeps="البداية C", changes="شي واحد", **kw)
        c["kind"] = kind
        return c
    win_line = props["proposals"][0]["hooks"][2]["line"]
    fix = creative("p1-f", "fix", aims="click", clips={"talk": 0, "other": 0})
    fix["hooks"][0] = {"title": "C", "line": win_line, "image": "صورة"}
    nx = {"version": 1, "from": "p1", "winner": "C",
          "creatives": [creative("p1-h2", "hooks"), creative("p9", "angle", angle="a9 · زاوية C"), fix]}
    with open(os.path.join(lf, "next.json"), "w", encoding="utf-8") as f:
        json.dump(nx, f, ensure_ascii=False)
    code, out = say("build", script="skills/launch/scripts/iterate.py")     # weak step: the orders (CPA 15.8 > 12)
    check(code == 1 and "one creative of each kind angle, hooks (the weak step is the orders after the click" in out,
          "launch/iterate: a weak order rate gets no fix creative (the landing page or the offer)")
    nx2 = {**nx, "creatives": nx["creatives"][:2]}
    with open(os.path.join(lf, "next.json"), "w", encoding="utf-8") as f:
        json.dump(nx2, f, ensure_ascii=False)
    run("skills/launch/scripts/iterate.py", "build", cwd=proj)
    with open(os.path.join(lf, "iterate.html"), encoding="utf-8") as f:
        page = f.read()
    check("<h2>صفحة البيع أو العرض</h2>" in page and "class=low><bdi dir='ltr'>15.8" in page,
          "launch/iterate: the page tells the student the landing page or the offer, the CPA above target in red")
    targets(cpa=None)
    run("skills/launch/scripts/iterate.py", "diagnose", cwd=proj)
    with open(os.path.join(lf, "next.json"), "w", encoding="utf-8") as f:
        json.dump(nx, f, ensure_ascii=False)
    out = run("skills/launch/scripts/iterate.py", "build", cwd=proj)
    with open(os.path.join(lf, "iterate.html"), encoding="utf-8") as f:
        page = f.read()
    check(re.search(r" p1-h2 +educational-ad +0 ", out) and re.search(r" p9 +educational-ad +5 +30 ", out)
          and re.search(r" p1-f +educational-ad +0 ", out) and "أرقام مختلقة للتجربة" in page
          and "فازت: أرخص طلب" in page and "البداية الفائزة C كما هي" in page
          and "التصليح: إثبات أقوى، وعرض أوضح، ونداء أقوى للطلب" in page and "ما حددت أقصى تكلفة للطلب" in page,
          "launch/iterate: 3 creatives priced (new hooks and a fix cost only their new clips), the page in Arabic")
    nx["creatives"][0]["skill"] = "short-podcast"
    nx["creatives"][2]["aims"] = "hook"
    nx["creatives"][2]["hooks"][0]["line"] = "سطر جديد"
    nx["creatives"][1]["kind"] = "hooks"
    with open(os.path.join(lf, "next.json"), "w", encoding="utf-8") as f:
        json.dump(nx, f, ensure_ascii=False)
    code, out = say("build", script="skills/launch/scripts/iterate.py")
    check(code == 1 and "one creative of each kind" in out and "p1-h2: new hooks go on the winning video itself" in out
          and "p1-f: aims is the winner's weak step, click" in out and "hook 1 of a fix is the winning hook C" in out,
          "launch/iterate: a missing kind, new hooks on another format, a fix of the wrong step and a changed winner stop it")

    shots = os.path.join(proj, "broll")
    os.makedirs(shots)
    shutil.copy(os.path.join(FIX, "zakham-shots.json"), os.path.join(shots, "zakham-shots.json"))
    shutil.copy(os.path.join(AVATARS, "host-01-clean.jpeg"), os.path.join(proj, "product.jpg"))
    run("skills/cloning/scripts/plan_broll.py", os.path.join("broll", "zakham-shots.json"), cwd=proj)
    plan = load(os.path.join(shots, "flow-zakham.json"))
    with_pack = [s for s in plan["scenes"] if s.get("reference_images")]
    check(len(with_pack) == 1 and brief.PACK_ANGLE in with_pack[0]["prompt"]
          and not any(brief.PACK_ANGLE in s["prompt"] for s in plan["scenes"] if not s.get("reference_images")),
          "cloning: with a pack claim line in the brief, the pack shot is filmed at an angle or from a distance")


def kit_helpers(root):
    p = os.path.join(root, "it's here.png")
    c = kit.concat_path(p)
    check(c.startswith("'") and "\\" not in c.replace("'\\''", "") and "'\\''" in c,
          f"kit.concat_path: forward slashes, the ' escaped ({c[-22:]})")
    check(kit.rel(p).endswith("it's here.png"), "kit.rel")


def voice_choice(root):
    """The one setting that picks the voice provider, with no network: which key is set, CREATIVE_PACK_VOICE, ids."""
    import voice
    keep = {k: os.environ.pop(k, None) for k in ("FISH_API_KEY", "ELEVENLABS_API_KEY", "CREATIVE_PACK_VOICE",
                                                 "CLAUDE_CONFIG_DIR")}
    os.environ["CLAUDE_CONFIG_DIR"] = os.path.join(root, "no-claude-config")   # no MCP server either
    try:
        check(voice.provider() is None, "voice: no key set → no provider")
        try:
            voice.need()
            check(False, "voice: need() stops when no key is set")
        except SystemExit as e:
            check("creative-setup" in str(e) and "MCP" in str(e),
                  "voice: need() says to run creative-setup (key or MCP) when nothing is linked")
        os.environ["ELEVENLABS_API_KEY"] = "x"
        check(voice.provider() == "elevenlabs", "voice: only the ElevenLabs key set → ElevenLabs")
        os.environ["FISH_API_KEY"] = "x"
        check(voice.provider() == "fish", "voice: both keys set → Fish first")
        os.environ["CREATIVE_PACK_VOICE"] = "elevenlabs"
        check(voice.provider() == "elevenlabs", "voice: CREATIVE_PACK_VOICE=elevenlabs wins")
        del os.environ["ELEVENLABS_API_KEY"]
        try:
            voice.need()
            check(False, "voice: need() stops when the chosen provider has no key")
        except SystemExit as e:
            check("ELEVENLABS_API_KEY" in str(e) and "MCP" in str(e),
                  "voice: need() names the missing ELEVENLABS_API_KEY and the MCP way")
        check([voice.of(v) for v in ("a8f186ac", "fish:a8", "eleven:abc", "eleven:o/v", "gemini:Achird")]
              == ["fish", "fish", "elevenlabs", "elevenlabs", "gemini"], "voice: voice ids map to their provider")
    finally:
        for k, v in keep.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v


def voice_mcp(root):
    """A voice provider linked through its MCP server (no key): found in Claude Code's settings, and the hand-off:
    the lines are listed for Claude (exit 4), saved with voice.save, taken by the next run, then made again."""
    import voice
    keep = {k: os.environ.pop(k, None) for k in ("FISH_API_KEY", "ELEVENLABS_API_KEY", "CREATIVE_PACK_VOICE",
                                                 "CLAUDE_CONFIG_DIR")}
    cfg = os.path.join(root, "claude-config")
    proj = os.path.join(root, "مشروع")
    os.makedirs(cfg)
    os.makedirs(proj)
    here = os.getcwd()
    os.environ["CLAUDE_CONFIG_DIR"] = cfg
    try:
        with open(os.path.join(cfg, ".claude.json"), "w", encoding="utf-8") as f:
            json.dump({"mcpServers": {"fish-audio": {"type": "http", "url": "https://api.fish.audio/mcp"}}}, f)
        check(voice.provider() == "fish" and voice.via("fish") == "mcp" and voice.mcp_server("fish") == "fish-audio",
              "voice MCP: a Fish Audio MCP server (user scope) links Fish, with no key")
        os.chdir(proj)
        with open(os.path.join(proj, ".mcp.json"), "w", encoding="utf-8") as f:
            json.dump({"mcpServers": {"voices": {"type": "http", "url": "https://api.elevenlabs.io/v1/mcp"}}}, f)
        check(voice.mcp_server("elevenlabs") == "voices", "voice MCP: a project's .mcp.json links ElevenLabs")
        os.remove(os.path.join(proj, ".mcp.json"))
        with open(os.path.join(cfg, "settings.json"), "w", encoding="utf-8") as f:
            json.dump({"enabledPlugins": {"elevenlabs@elevenlabs": True}}, f)
        check(voice.mcp_server("elevenlabs") == "plugin:elevenlabs:elevenlabs", "voice MCP: ElevenLabs' plugin links it")
        os.environ["FISH_API_KEY"] = "x"
        check(voice.via("fish") == "key", "voice MCP: a key is used before MCP")
        del os.environ["FISH_API_KEY"]

        text, out = "جملة للتجربة، بصوت المزوّد.", os.path.join(proj, "vo", "line-01.mp3")
        def handoff():
            import contextlib, io
            try:
                with contextlib.redirect_stdout(io.StringIO()):   # the hand-off's instructions, for Claude
                    voice.make_lines([(text, "fish:abc", out, 1.1)])
                return None
            except voice.Handoff as e:
                return e.code
        check(handoff() == 4, "voice MCP: the first run lists the line and stops with exit 4")
        jobs = load(os.path.join(proj, "vo", "voice-jobs.json"))["lines"]["line-01.mp3"]
        check(jobs["text"] == text and jobs["model"] == voice.FISH_PAID and jobs["state"] == "to make",
              "voice MCP: voice-jobs.json keeps the Arabic line exactly, with the paid model")
        if not shutil.which("ffmpeg"):
            print("SKIP  voice MCP: saving a line needs ffmpeg (not installed here)")
            return
        made = os.path.join(root, "made.mp3")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=220:d=1", made], check=True)
        voice.save(made, out)
        check(handoff() is None and os.path.isfile(out), "voice MCP: after voice.save, the next run takes the line")
        check(load(os.path.join(proj, "vo", "voice-jobs.json"))["lines"]["line-01.mp3"]["state"] == "used",
              "voice MCP: the line is marked used")
        check(handoff() == 4, "voice MCP: a later run asks for a new take")
        try:
            import contextlib, io
            with contextlib.redirect_stdout(io.StringIO()):
                voice.make_lines([(text, "fish:abc", os.path.join(proj, "t.mp3"), 1.0)], model=voice.FISH_FREE)
        except voice.Handoff:
            pass
        check(load(os.path.join(proj, "voice-jobs.json"))["lines"]["t.mp3"]["model"] == "s3-pro-free",
              "voice MCP: the setup test asks for the free model")
    finally:
        os.chdir(here)
        for k, v in keep.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v


def key_store(root):
    """save_key.py's store, with a test variable (never a real key): the registry on Windows, a private file on a Mac."""
    if not kit.WINDOWS:
        os.environ["CREATIVE_PACK_KEYS_HOME"] = root
    sys.path.insert(0, os.path.join(PACK, "skills", "creative-setup", "scripts"))
    import importlib
    import save_key
    importlib.reload(save_key)   # it reads CREATIVE_PACK_KEYS_HOME when it loads
    name = "CREATIVE_PACK_TEST_VAR"
    try:
        save_key.set_var(name, "abc-123_x.y")
        check(save_key.saved_value(name) == "abc-123_x.y", "save_key: a value is saved and read back")
        save_key.set_var(name, "second")
        check(save_key.saved_value(name) == "second", "save_key: saving again replaces it")
        if not kit.WINDOWS:
            check(oct(os.stat(save_key.KEYFILE).st_mode & 0o777) == "0o600", "save_key: the keys file is private (600)")
            with open(save_key.PROFILE, encoding="utf-8") as f:
                check(f.read().count(".creative-pack-keys") == 2, "save_key: ~/.zshrc loads the keys file, once")
        try:
            save_key.clean("not a key")
            check(False, "save_key: refuses text that isn't a key")
        except SystemExit:
            check(True, "save_key: refuses text that isn't a key")
    finally:
        save_key.set_var(name, None)
        check(save_key.saved_value(name) is None, "save_key: remove deletes it")
        os.environ.pop("CREATIVE_PACK_KEYS_HOME", None)


def launch_spy(root):
    """The spy-tool answer, saved in save_key's store like the voice choice, and put back as it was."""
    if not kit.WINDOWS:
        os.environ["CREATIVE_PACK_KEYS_HOME"] = root
    sys.path.insert(0, os.path.join(PACK, "skills", "creative-setup", "scripts"))
    import importlib
    import save_key
    importlib.reload(save_key)
    import launchlib
    before = save_key.saved_value(launchlib.SPY_VAR)
    try:
        launchlib.set_spy("Minea")
        check(launchlib.spy() == "minea" and "minea.com" in launchlib.spy_label("minea"), "launch: the spy tool is saved")
        launchlib.set_spy("none")
        check("Meta Ad Library" in launchlib.spy_label(launchlib.spy()), "launch: no spy tool → Ad Library and Creative Center")
    finally:
        save_key.set_var(launchlib.SPY_VAR, before)
        os.environ.pop("CREATIVE_PACK_KEYS_HOME", None)



def flow_causes(root):
    """flowq.py names why Flow stopped only from words really in the error; doctor lists Flow's Chrome extensions."""
    import flowq
    seen = {   # the error texts flow-mcp really returned (2026-12-21), and Flow's own
        "Flow failed this generation 1 time(s) (\"We noticed some unusual activity. Note that browser extensions "
        "that modify the page may cause issues.\"). Nothing was charged.": "botcheck",
        "Flow's tile menu has no Download item. It offered: deleteDelete": "failedtile",
        "Flow's tile menu did not open.": "lost",
        "Flow did not finish processing the upload \"ref.png\" within 90s.": "upload",
        "Timed out after 720s waiting for Flow to finish.": "timeout",
        "Flow quotes 12 credits for this scene, above max_credits=6. Nothing was generated.": "price",
        "Flow refused this generation on policy grounds: \"This prompt might violate our policies\"": "policy",
        "Flow failed this generation 2 time(s) (\"Add AI credits\"). Nothing was charged.": "plan",
        "Flow failed this generation 1 time(s) (\"Sorry, this video failed to generate\")": "failed",
    }
    got = {e: flowq.kind_of(e) for e in seen}
    bad = [f"{e[:40]}… → {got[e]}" for e in seen if got[e] != seen[e]]
    check(not bad, "flowq.py: each Flow error gets its own cause, a bot check only on Flow's words" + (f" ({bad})" if bad else ""))
    check("كمّل" in flowq.STUDENT_OUT, "flowq.py: the out-of-credits message to the student is in Arabic")
    old = os.environ.get("FLOW_MCP_DIR")
    os.environ["FLOW_MCP_DIR"] = os.path.join(root, "no flow-mcp here")
    try:
        check(flowq.flow_words() == (None, []), "flow_why.js: without flow-mcp it reads nothing and names no cause")
    finally:
        if old is None:
            os.environ.pop("FLOW_MCP_DIR", None)
        else:
            os.environ["FLOW_MCP_DIR"] = old
    sys.path.insert(0, os.path.join(PACK, "skills", "creative-setup", "scripts"))
    import doctor
    ext = os.path.join(root, "chrome-profile", "Default", "Extensions")
    for eid, man, msgs in (("nmmhkkegccagdldgiimedpiccmgmieda", {"name": "Chrome Web Store Payments"}, None),
                           ("aaaa", {"name": "__MSG_appName__", "default_locale": "en"}, {"appName": {"message": "Urban VPN"}}),
                           ("bbbb", {"name": "AdBlock"}, None)):
        d = os.path.join(ext, eid, "1.0_0")
        os.makedirs(os.path.join(d, "_locales", "en"))
        with open(os.path.join(d, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(man, f)
        if msgs:
            with open(os.path.join(d, "_locales", "en", "messages.json"), "w", encoding="utf-8") as f:
                json.dump(msgs, f)
    names = doctor.flow_extensions(os.path.join(root, "chrome-profile"))
    check(names == ["Urban VPN", "AdBlock"], f"doctor.py: lists Flow's Chrome extensions, Chrome's own left out ({names})")
    risky = doctor.risky_extensions(names + ["Urban VPN Proxy", "uBlock Origin", "AdGuard AdBlocker", "Claude",
                                             "GoFullPage - Full Page Screen Capture", "Meta Ads Data Advisor"])
    check(risky == ["Urban VPN", "AdBlock", "Urban VPN Proxy", "uBlock Origin", "AdGuard AdBlocker"],
          f"doctor.py: flags the VPN and ad-blocking extensions as a bot-check risk, not the others ({risky})")

def main():
    base = tempfile.mkdtemp()
    root = os.path.join(base, "منتج تجربة")
    os.makedirs(root)
    print(f"Python {sys.version.split()[0]} on {sys.platform}, stdout {sys.stdout.encoding}, "
          f"files {__import__('locale').getpreferredencoding(False)}; product folder {root}")
    try:
        for test in (short_podcast, animation, cloning, educational_ad, launch, launch_brief, kit_helpers, voice_choice,
                     voice_mcp, key_store, launch_spy, flow_causes):
            try:
                test(root)
            except Exception as e:   # one broken planner must not hide the others
                check(False, f"{test.__name__}: {type(e).__name__}: {e}")
    finally:
        shutil.rmtree(base, ignore_errors=True)
    print(f"\n{len(failed)} failed" if failed else "\nall passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
