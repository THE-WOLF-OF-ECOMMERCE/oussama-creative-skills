"""plan_broll.py <broll/<lib>-shots.json>: turn a product library's shot list into the Flow plan file. Spends nothing.

The shot list is the only thing written by hand (by Claude, from references/broll-prompts.md):
  {"product_photo": "product.jpg", "quality": "360p",
   "shots": [{"id": "02-render-gas", "beat": "bridge", "shot": "Body render: gas bubbles gather in the gut",
              "use": "line 1, the bridge", "prompt": "Create a vertical 9:16 clean 3D educational animation. ..."},
             {"id": "07-pour", "beat": "product", "pack": true, "shot": "...", "use": "...", "prompt": "..."}]}
  beat    part-a (a cutaway over part A's joins), bridge, fixes, works (what's different, the ingredients), product
          (the name, how to use, the effect), proof, cta. The pack is in shot only from "product" on.
  pack    true when the student's pack is in shot: the product photo goes in reference_images.
  after   optional: the id of a finished "before" clip; this clip starts on its last frame (a before → after pair).
  duration optional, seconds (default 6).

It writes, next to the shot list:
  flow-<project>.json   only the clips not on disk yet: {"project", "scenes", "outputs"}. Queue it with
                        flow_new_project <project>, then flow_generate with its "project" and "scenes", then
                        flowq.py watch on this file (it saves each clip to its "outputs" file).
  <lib>.md              the library note: one row per clip (shot, file, use, drift). Rows are added, never rewritten:
                        fill in the drift after the frame check.
The project is <lib> for the first batch and <lib>-NN when clips are added later (NN = the first new clip's number),
so flowq never mixes two batches. To each prompt it adds what the pack's rules ask for when it is missing: the pack
lock (pack shots), the audio line and the no-text line.

Usage (from the product folder): python3 plan_broll.py broll/<lib>-shots.json
Exit 0: plan written (or nothing left to make). Exit 1: a ❌ to fix first; no plan file is written.
"""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
import brief  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

MODEL = "Omni 1.2 Flash"
PER_S = {"360p": 1, "720p": 3}   # Omni 1.2 Flash credits a second up to 10 s (flow-mcp's price table); max_credits is
                                 # this + 3, as in the other skills: a clip Flow quotes higher is skipped, nothing spent
BEATS = ["part-a", "bridge", "fixes", "works", "product", "proof", "cta"]
NAMED = BEATS.index("product")   # the pack appears only from the line that names the product (shared rules)

PACK_LOCK = ("Keep the pack exactly as in the reference image: same shape, same layout, same text, same colours; do not "
             "change any letters. It stays perfectly still and unchanged in every frame; it is never moved, turned or "
             "flipped.")
AUDIO = "Audio: quiet room tone only, no music, no speech."
NO_TEXT = "No text overlays. No captions. No subtitles. No logos."
NO_TEXT_PACK = "No text overlays, no captions, no subtitles: the only printing in the picture is the pack's own label."

PERSON = re.compile(r"\b(man|woman|men|women|person|people|he|she|his|her|mother|father|lady|guy)\b", re.I)
HANDS = re.compile(r"\bhands?\b", re.I)
PACK_WORDS = re.compile(r"\b(box|boxes|pack|packs|packet|sachets?|bottles?|jars?|tubes?|reference image|the product)\b", re.I)


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".json"):
        raise SystemExit(__doc__.split("\n\n")[0] + "\nUsage: python3 plan_broll.py broll/<lib>-shots.json")
    path = os.path.abspath(sys.argv[1])
    cfg = json.load(open(path, encoding="utf-8"))
    bdir = os.path.dirname(path)                       # broll/
    root = os.path.dirname(bdir)                       # the product folder
    lib = cfg.get("lib") or re.sub(r"-shots$", "", os.path.splitext(os.path.basename(path))[0])
    q = cfg.get("quality", "360p")
    model = cfg.get("model", MODEL)
    shots = cfg.get("shots") or []
    report, bad, warn = [], 0, 0

    def say(icon, msg):
        nonlocal bad, warn
        bad += icon == "❌"
        warn += icon == "⚠️"
        report.append(f" {icon}  {msg}")

    if q not in PER_S:
        say("❌", '"quality" must be "360p" (the pack default) or "720p"')
    if not shots:
        say("❌", 'no "shots" in the shot list')
    photo = cfg.get("product_photo", "product.jpg")
    photo_abs = photo if os.path.isabs(photo) else os.path.join(root, photo)

    def out_of(sid):
        return os.path.join(root, "broll", lib, sid + ".mp4")

    ids = [s.get("id", "") for s in shots]
    scenes, outputs, rows, added = [], [], [], 0
    for n, s in enumerate(shots, 1):
        sid, beat, prompt = s.get("id", ""), s.get("beat", ""), " ".join((s.get("prompt") or "").split())
        tag = sid or f"shot {n}"
        if not re.fullmatch(r"\d\d-[a-z0-9-]+", sid):
            say("❌", f"{tag}: the id must look like 07-pour (two digits, a dash, lower-case words): it names the file")
        elif ids.count(sid) > 1:
            say("❌", f"{tag}: listed twice; every clip has its own id")
        if beat not in BEATS:
            say("❌", f"{tag}: beat must be one of {', '.join(BEATS)}")
        if not prompt:
            say("❌", f"{tag}: no prompt")
        pack = bool(s.get("pack"))
        if pack and beat in BEATS and BEATS.index(beat) < NAMED:
            say("❌", f"{tag}: the pack is in shot on the {beat} beat. It appears only from the line that names the "
                      "product (product, proof, cta): use a body render or the ingredients alone here")
        if pack and not os.path.isfile(photo_abs):
            say("❌", f"{tag}: shows the pack, but the product photo {photo} isn't in the product folder")
        if not pack and PACK_WORDS.search(prompt) and beat in BEATS and BEATS.index(beat) < NAMED:
            say("⚠️", f"{tag}: the prompt mentions «{PACK_WORDS.search(prompt).group(0)}» before the product is named: "
                      "keep the pack out of this shot")
        if PERSON.search(prompt) and not re.search(r"face|eyes down", prompt, re.I):
            say("⚠️", f"{tag}: a person is in shot: say how the face stays out («framed from the chest down so his face "
                      "is never in frame», «eyes down»), then check the clip frame by frame")
        if HANDS.search(prompt) and not re.search(r"exactly (one|two) hands?", prompt, re.I):
            say("⚠️", f"{tag}: hands in shot: say how many («Exactly two hands, ten fingers.»)")
        d = s.get("duration", 6)
        if not (isinstance(d, int) and 3 <= d <= 10):
            say("❌", f"{tag}: duration must be a whole number of seconds from 3 to 10 (6 is the pack default)")
            d = 6

        low = prompt.lower()
        extra = []
        if pack and "exactly as in the reference" not in low:
            extra.append(PACK_LOCK)
        if pack and brief.pack_angle() and brief.PACK_ANGLE.lower() not in low:
            extra.append(brief.PACK_ANGLE)          # the pack's claim line is never readable (shared rules)
        if "audio:" not in low:
            extra.append(AUDIO)
        if "no text overlays" not in low:
            extra.append(NO_TEXT_PACK if pack else NO_TEXT)
        added += bool(extra)
        full = " ".join([prompt, *extra]).strip()

        out = out_of(sid) if sid else ""
        rows.append((sid, s.get("shot", ""), s.get("use", beat), os.path.isfile(out) if out else False))
        if out and os.path.isfile(out):
            continue                                    # already made: never queued twice
        c = PER_S.get(q, 1) * d
        sc = dict(type="video", prompt=full, model=model, aspect_ratio="9:16", resolution=q, duration=d, variants=1,
                  max_credits=c + 3)
        if s.get("after"):
            before = s["after"]
            if before not in ids:
                say("❌", f"{tag}: after «{before}», which isn't in the shot list")
            elif not os.path.isfile(out_of(before)):
                say("❌", f"{tag}: starts on the last frame of {before}, which isn't made yet. Plan and queue {before} "
                          "first, then run plan_broll.py again")
            sc["first_frame"] = out_of(before)
            if pack:
                say("⚠️", f"{tag}: Flow takes a first frame or references, never both: the pack in this clip comes "
                          f"from {before}'s last frame, so {before} must show it")
        elif pack:
            sc["reference_images"] = [photo_abs]
        scenes.append(sc)
        outputs.append(out)

    done = sum(1 for r in rows if r[3])
    first_new = next((r[0] for r in rows if not r[3]), "")
    project = lib if not done else f"{lib}-{first_new[:2]}"
    per = PER_S.get(q, 1)
    cost = sum(sc["duration"] * per for sc in scenes)
    if added:
        say("✅", f"added the pack lock, audio or no-text line where missing ({added} prompt(s))")
    if not bad:
        say("✅", "no pack before the line that names the product")

    lines = [f" Product library plan: {lib}  ·  {model}  ·  9:16  ·  {q}", "", " Checks"] + report + ["", " Clips"]
    for sid, shot, use, made in rows:
        lines.append(f" {sid:<18} {'on disk' if made else 'to make':<8} {use}: {shot}")
    lines.append("")
    plan_file = os.path.join(bdir, f"flow-{project}.json")
    if bad:
        lines.append(f" Result: {bad} ❌  {warn} ⚠️   fix the ❌ and run plan_broll.py again (no plan file written)")
    elif not scenes:
        lines.append(f" Every clip of {lib} is on disk ({done}): nothing to queue.")
    else:
        json.dump({"project": project, "scenes": scenes, "outputs": outputs},
                  open(plan_file, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        lines += [f" To make: {len(scenes)} clip(s) ≈ {cost} credits at {q}"
                  + (f" (≈{sum(sc['duration'] for sc in scenes) * PER_S['720p']} at 720p)" if q == "360p" else "")
                  + f"; each is skipped if Flow quotes more than its max_credits. {done} already on disk.",
                  f" Result: {bad} ❌  {warn} ⚠️",
                  f" Wrote {kit.rel(plan_file)} (project {project}). After the student's go-ahead:",
                  f"   flow_new_project «{project}» → flow_generate with the file's project and scenes →",
                  f"   python3 \"${{CLAUDE_PLUGIN_ROOT}}/shared/edit-kit/flowq.py\" watch {kit.rel(plan_file)}"]

    note = os.path.join(bdir, f"{lib}.md")
    old = open(note, encoding="utf-8").read() if os.path.isfile(note) else ""
    new_rows = [f"| {sid[:2]} | {shot} | {lib}/{sid}.mp4 | {use} | to check |" for sid, shot, use, _ in rows
                if sid and f"{lib}/{sid}.mp4" not in old]
    if not bad and new_rows:
        body = old.splitlines()
        last = max((i for i, l in enumerate(body) if l.startswith("|")), default=None)
        if last is None:                               # a new note, or one without a table yet
            body += ([""] if body else [f"# {lib} product library ({model}, 9:16, {q}; made with plan_broll.py)", ""]) + \
                    ["| # | Shot | File | Use on | Drift |", "|---|---|---|---|---|", *new_rows]
        else:                                          # rows go under the table, above any notes after it
            body[last + 1:last + 1] = new_rows
        open(note, "w", encoding="utf-8").write("\n".join(body) + "\n")
        lines.append(f" {kit.rel(note)}: {len(new_rows)} row(s) added; write each clip's drift after the frame check.")
    print("\n".join(lines))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
