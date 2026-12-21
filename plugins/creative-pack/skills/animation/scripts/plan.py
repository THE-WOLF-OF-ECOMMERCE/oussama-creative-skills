"""plan.py <story.json> [--quality 360p|720p]: check an animated story ad before anything is spent, build every
Flow prompt, and price it. Spends nothing.

It checks the cast, the shots (the beats in order: hook → problem → attempt → education → solution → after; the
product never before the solution, and shown in use there; every action timeline inside its clip), the narration (the
character's own voice, each line fits before the next one, no cure wording), the studies (every study the story cites
is in "studies" with its link, in soft words, with no number the study doesn't give), the prompts (no "young/girl"
wording; every inside-the-body shot gets the same style line) and the estimated length (35-60 s). Then it writes, next to story.json:
  flow-clips.json    one silent Omni clip per shot. By default ("frames": "references") each clip is text-to-video
                     with the shot's cast images (and the product photo in product shots) as reference images, so
                     there are no stills to make first. With "frames": "stills" each clip starts from
                     stills/<id>.jpeg instead, and
  flow-stills.json   one free image per shot (the start frame) is written too
  sources.md         the studies the ad cites, with their links, for the student to check (sent with the video)
and prints the credits. Fix every ❌ and run it again.

Usage (from the product folder): python3 plan.py stories/s1/story.json
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
import brief  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anilib import (BEATS, CURE, FIRST_PERSON, HARD_PROOF, MODEL, NATGEO, NUMBER_WORDS, STUDY_WORDS, VITAMIN_NAME, WPS,
                    YOUNG, P, clip_path, has_any, lines, load_story, norm, shot_len, still_path, uses, word_count)

COST = {"360p": 1, "720p": 3}    # Omni 1.2 Flash credits a second up to 10 s (flow-mcp's price table; 360p matches the
                                 # pack's runs: 6 s = 6, 8 s = 8)
D = 0.3                          # dissolve between shots (shared rules)

QUALITY = ("Quality / Fidelity Lock: Keep exactly the same stylized 3D animated feature-film rendering, character "
           "designs, outfits, setting, {light} and colours as {src}. Smooth, polished CG animation motion "
           "with clear, expressive cartoon acting. No change of style or level of realism.")
STATIC = ("Camera: static, locked-off at eye level, the same framing as {frame} for the whole shot. One "
          "continuous take, no cuts, no zoom.")
AUDIO = ("Audio: No dialogue, no speech, no words, no singing, no narration, no music. Only the natural sound effects "
         "of the action and quiet room tone{sfx}.")
STYLE = ("Style: Stylized 3D animated feature-film {tone}. Silent storytelling: every feeling reads from faces, "
         "gestures and body language.")
NEG = ("Negative Constraints: Nobody talks and nobody moves their lips as if speaking. No text, no captions, no "
       "subtitles, no logos. No face morphing, no identity drift, no change of outfits, no flicker, no warped hands, "
       "no extra fingers. No new characters appear.")
# Every inside-the-body shot gets the same style line, so the education reads as one world: in the zakham test the
# head's soft control room (s04) and a cell drawn "like a small factory with conveyor belts" (s05) came back in two
# styles, the second a brass steampunk workshop (Oussama, 2026-12-13). "inside_style" in story.json replaces the look.
INSIDE = ("a soft, rounded, toy-like 3D cartoon world in warm pink and peach, with smooth glowing panels, soft cables "
          "and simple friendly shapes; no metal, no brass, no gears, no pipes, no steampunk, no realistic machinery")
INSIDE_LINE = ("Inside-the-body style, the same in every inside-the-body shot of this film: {style}. Nothing medical, "
               "nothing realistic, no blood, no organs.")
STILL = ("Stylized 3D animated feature-film still, vertical 9:16, {light}. {still} Characters: {cast}. Draw every "
         "character exactly as in the reference images: the same face, hair, outfit, build and proportions. "
         "Cinematic composition with room for the action. No text, no letters, no numbers, no captions and no logos "
         "anywhere in the picture.")


def inside(s):
    """An inside-the-body shot: "inside": true, or an education shot with no cast (unless "inside": false)."""
    return bool(s.get("inside", s.get("beat") == "education" and not s.get("cast")))


def cost(d, q):
    return round(COST[q] * d)


def words_of(text):
    """Normalised words, with a leading و/ف taken off («وجربت» → «جربت»)."""
    out = []
    for w in norm(text).split():
        out.append(w[1:] if len(w) > 3 and w[0] in "وف" else w)
    return out


FIRST = {norm(w).strip() for w in FIRST_PERSON}


def first_person(text):
    return any(w in FIRST for w in words_of(text))


def named(text, study):
    """Does the line name this study's ingredient (any of its "names")? «وبي اثنعش» names «بي اثنعش»."""
    tw = [{w} | ({w[1:]} if len(w) >= 3 and w[0] in "وفب" else set()) for w in norm(text).split()]
    for n in [study.get("ingredient", "")] + study.get("names", []):
        nw = norm(n).split()
        for i in range(len(tw) - len(nw) + 1):
            if nw and all(nw[k] in tw[i + k] for k in range(len(nw))):
                return True
    return False


def has_number(text):
    t = VITAMIN_NAME.sub(" ", text)
    return bool(re.search(r"[0-9٠-٩]", t)) or any(w in t for w in ("%", "٪")) or \
        any(w in {norm(x).strip() for x in NUMBER_WORDS} for w in words_of(t))


def write_sources(cfg, studies, cited):
    """sources.md: what the ad cites and where it comes from, for the student to check before running the ad."""
    out = [f"# Sources: {cfg['name']}", "",
           "Every study the ad cites, with its link. Open each link before the ad runs: the ad never says more than "
           "these sources do. Send this file to the student with the video.", ""]
    for st in studies:
        if not st.get("url") or st.get("none"):
            continue
        out += [f"## {st.get('ingredient')}", ""]
        if cited.get(id(st)):
            out += ["- **In the ad:** " + " / ".join(f"«{x}»" for x in cited[id(st)])]
        else:
            out += ["- **In the ad:** not cited in a line (kept as background)"]
        out += [f"- **Source:** {st.get('source', '')}", f"- **Link:** {st['url']}"]
        if st.get("found"):
            out += [f"- **What it found:** {st['found']}"]
        if st.get("note"):
            out += [f"- **Keep in mind:** {st['note']}"]
        out += [""]
    none = [st for st in studies if not st.get("url") or st.get("none")]
    if none:
        out += ["## Not claimed", ""]
        for st in none:
            out += [f"- **{st.get('ingredient')}:** {st.get('none') or 'no real study found'}. The ad makes no claim "
                    "about it." + (f" ({st.get('source')}, {st['url']})" if st.get("url") else "")]
        out += [""]
    p = os.path.join(cfg["_dir"], "sources.md")
    open(p, "w", encoding="utf-8").write("\n".join(out))
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--quality", choices=["360p", "720p"])
    a = ap.parse_args()
    cfg = load_story(a.story)
    q = a.quality or cfg.get("quality")
    if q not in COST:
        raise SystemExit('story.json needs "quality": "360p" or "720p". Ask the student which one before planning.')
    bad = warn = 0

    def say(icon, msg):
        nonlocal bad, warn
        bad += icon == "❌"
        warn += icon == "⚠️"
        print(f" {icon}  {msg}")

    print(f"\n Story plan: {cfg['name']}  ({len(cfg['shots'])} shots, {q})\n")

    # 1. cast ------------------------------------------------------------------------------------------------------
    cast = cfg.get("cast", {})
    for name, c in cast.items():
        img = P(c.get("image", ""))
        if not c.get("look"):
            say("❌", f"cast {name}: no \"look\" (who they are, age, build, face, outfit: references/prompts.md)")
        if not os.path.isfile(img):
            say("❌", f"cast {name}: image not found: {c.get('image')}")
        y = has_any(c.get("look", ""), YOUNG, whole=True)
        if y:
            say("❌", f"cast {name}: «{', '.join(y)}» in the look. Describe adults as unmistakably adult (age, mature "
                      "face, adult proportions): Flow refused a young-looking wife as content about minors")
    if cast and not bad:
        say("✅", f"cast: {', '.join(cast)}, each with a look and an image")

    # 2. shots ------------------------------------------------------------------------------------------------------
    order = [BEATS.index(s["beat"]) for s in cfg["shots"]]
    if order != sorted(order):
        say("❌", "beats out of order: hook → problem → attempt → education → solution → after")
    if cfg["shots"][0]["beat"] != "hook":
        say("❌", "the first shot must be the hook: the problem in the character's daily life, at once")
    have = {s["beat"] for s in cfg["shots"]}
    need = {"attempt": "the character tries something against the problem and it doesn't work",
            "education": "the story teaches: what the problem is, why it happens, what's behind it",
            "solution": "the character finds the product and is shown using it",
            "after": "the problem gone, a better life: the prop or gesture from the problem, changed"}
    for b, what in need.items():
        if b not in have:
            say("❌", f"no '{b}' shot: {what}")
    prod_i = next((i for i, s in enumerate(cfg["shots"]) if s["beat"] == "solution"), None)
    if prod_i is not None and not any(s["beat"] == "solution" and s.get("product") and not s.get("card")
                                      for s in cfg["shots"]):
        say("❌", "no solution clip with the product in use: show the character using it (pouring, drinking, "
                  "applying), with the product line (references/prompts.md). A product card alone doesn't show it")
    for i, s in enumerate(cfg["shots"]):
        sid = s["id"]
        if s.get("card"):
            if s["beat"] != "solution":
                say("❌", f"{sid}: a product card belongs to the solution beat")
            if not os.path.isfile(P(s["card"].get("photo") or cfg.get("product_photo", ""))):
                say("❌", f"{sid}: the product card needs the product photo (\"product_photo\")")
            continue
        for k in ("still", "title", "scene", "timeline"):
            if not s.get(k):
                say("❌", f"{sid}: no \"{k}\"")
        for n in s.get("cast", []):
            if n not in cast:
                say("❌", f"{sid}: «{n}» is not in the cast")
        d = float(s.get("dur", 6))
        if d not in (4, 6, 8, 10):
            say("❌", f"{sid}: dur {d}: Omni makes 4, 6, 8 or 10 s clips")
        for t in s.get("timeline", []):
            try:
                end = float(t.split("s:")[0].split("-")[1])
            except (IndexError, ValueError):
                say("❌", f"{sid}: write each timeline step as '0.0-2.0 s: what happens'")
                break
            if end > d + 0.01:
                say("❌", f"{sid}: the timeline runs to {end} s, the clip is {d} s")
        if s.get("product") and prod_i is not None and i < prod_i:
            say("❌", f"{sid}: the product appears before the solution beat. It comes in only when it is named")
        for a_, b_ in uses(s):
            if not 0 <= a_ < b_ <= d:
                say("❌", f"{sid}: \"use\" {a_}-{b_} is outside the {d} s clip")
        y = has_any(" ".join([s.get("still", ""), s.get("title", ""), s.get("scene", "")] + s.get("timeline", [])),
                    YOUNG, whole=True)
        if y:
            say("❌", f"{sid}: «{', '.join(y)}» in the prompt. Keep every character unmistakably adult")

    ins = [s["id"] for s in cfg["shots"] if not s.get("card") and inside(s)]
    if ins:
        say("✅", f"inside the body: {', '.join(ins)} share one style line ("
            + ("the story's \"inside_style\")" if cfg.get("inside_style") else "the pack's; \"inside_style\" sets "
               "another look for every one of them)"))
    elif any(s["beat"] == "education" for s in cfg["shots"]):
        say("⚠️", "no education shot inside the body: the education shows what happens inside, in one playful world "
                  "(references/prompts.md). Give those shots \"cast\": [] (or \"inside\": true)")

    # 3. narration --------------------------------------------------------------------------------------------------
    L = lines(cfg)
    nar = cfg.get("narrator", {})
    wps = float(nar.get("wps", WPS))
    if not L:
        say("❌", "no narration: the character tells their own story (\"say\" in each shot)")
    if not nar.get("voice"):
        say("⚠️", "no voice chosen yet: give the student 3-4 voices to hear (voices.py) and let them choose (step 3)")
    if nar.get("person", "first") == "first" and L:
        story_lines = [x for x in L if x[1] is not None]
        fp = [n for n, _s, _a, t in story_lines if first_person(t)]
        if story_lines and not first_person(story_lines[0][3]):
            say("⚠️", f"line 1 isn't in the character's own voice: open with «أنا…» or what they live (\"person\": "
                      "\"third\" only if the student chose a documentary narrator)")
        if len(fp) < len(story_lines) / 2:
            say("⚠️", f"only {len(fp)} of {len(story_lines)} lines sound first person: the character tells their own "
                      "story («جربت… لقيت… صرت…»)")
        elif story_lines:
            say("✅", f"first person: {len(fp)} of {len(story_lines)} lines in the character's own voice")
        if nar.get("voice") == NATGEO:
            say("⚠️", "«ناسيونال جيوغرافيك» is the documentary voice: for a first-person story pick a voice that fits "
                      "the character, unless the student chose it")
    starts, t = {}, 0.0
    for i, s in enumerate(cfg["shots"]):
        starts[s["id"]] = t
        t += shot_len(s) - (D if i < len(cfg["shots"]) - 1 else 0)
    story = t
    end = cfg.get("end", {})
    card = float(end.get("dur", 3.0))
    total = story + card
    print(f"\n  #  at (s)   words  ≈ s   room   line")
    for k, (n, s, at, text) in enumerate(L):
        t0 = (starts[s["id"]] if s else story) + at
        nxt = L[k + 1] if k + 1 < len(L) else None
        t1 = ((starts[nxt[1]["id"]] if nxt[1] else story) + nxt[2]) if nxt else total
        need = word_count(text) / wps
        flag = "  ❌ too long for its room" if need > t1 - t0 + 0.3 else ""
        print(f" {n:2d}  {t0:6.2f}   {word_count(text):5d}  {need:4.1f}  {t1 - t0:5.1f}   {text}{flag}")
        if flag:
            bad += 1
        if has_any(text, CURE):
            say("❌", f"line {n}: cure or guarantee wording «{'، '.join(has_any(text, CURE))}»")
    if L and L[0][1] is not None and L[0][2] > 0.6:
        say("⚠️", "the narrator starts after 0.6 s: open on the first words")
    for s in cfg["shots"]:
        for x in s.get("text", []):
            if has_any(x["text"], CURE):
                say("❌", f"{s['id']}: on-screen cure wording «{x['text']}»")

    # 3b. studies: the proof in an animation is scientific evidence, real and cited ---------------------------------
    studies = cfg.get("studies", [])
    for st in studies:
        if not st.get("ingredient"):
            say("❌", "a study without \"ingredient\" (references/story-config.md)")
        elif st.get("url") and not str(st["url"]).startswith("http"):
            say("❌", f"study for {st['ingredient']}: \"url\" must be the study's real link")
        elif st.get("url") and not st.get("source"):
            say("❌", f"study for {st['ingredient']}: no \"source\" (authors, title, journal, year)")
        elif not st.get("url") and not st.get("none"):
            say("❌", f"study for {st['ingredient']}: no link. A real study has one; if none was found, write "
                      "\"none\": why, and the ad makes no claim about it")
    said = [(f"line {n}", t) for n, _s, _a, t in L] + \
           [(f"{s['id']} on screen", x["text"]) for s in cfg["shots"] for x in s.get("text", [])]
    cited, study_lines, n_cited = {}, 0, 0
    for where, t in said:
        for st in studies:
            if named(t, st):
                cited.setdefault(id(st), []).append(t)
        hard = has_any(t, HARD_PROOF)
        if hard:
            say("❌", f"{where}: «{hard[0]}» is proof wording no study gives an ad. Say «دراسات بيّنت إن … يساعد…»")
        if not has_any(t, STUDY_WORDS):
            continue
        study_lines += 1
        hits = [st for st in studies if named(t, st)]
        if not hits:
            say("❌", f"{where}: cites studies but names no ingredient from \"studies\" «{t}». Name what the study is "
                      "about, and add the real study with its link")
            continue
        for st in hits:
            if not st.get("url") or st.get("none"):
                say("❌", f"{where}: {st['ingredient']} has no study the ad can cite ({st.get('none', 'none found')}): "
                          "don't claim it")
            else:
                n_cited += 1
        if has_number(t) and not any(st.get("figure") and norm(st["figure"]).strip() in norm(t) for st in hits):
            say("❌", f"{where}: a number in a study line «{t}». Only a figure the study itself gives, word for word "
                      "(its \"figure\"); never a number of studies or a percentage of your own")
    if studies:
        ok = [st for st in studies if st.get("url") and not st.get("none")]
        say("✅" if n_cited else "⚠️", f"studies: {len(ok)} the ad can cite, {study_lines} line(s) cite them"
            + ("" if n_cited else ": the education or solution should say what the studies show"))
        print(f"      wrote {write_sources(cfg, studies, cited)}: send it to the student with the video")
    elif study_lines == 0:
        say("⚠️", "no studies: the proof in an animation is scientific evidence. Find real studies for the main "
                  "ingredients (the student's, or a web search with a real source), or tell the student none were found")
    if not end.get("say"):
        say("❌", "the end card has no CTA line (\"end\": {\"say\": \"اطلبه الآن… والدفع عند الاستلام.\"})")
    if not cfg.get("audience_tag"):
        say("⚠️", "no audience_tag: the audience stays named on screen for the whole video (shared rules)")
    if not cfg.get("music"):
        say("⚠️", "no music yet: find it before the edit (references/sound.md). assemble.py stops without it: a "
                  "first-person voice with no music was rejected as flat (Maral Gel, 2026-12-04)")
    print()
    if not 35 <= total <= 60:
        say("⚠️" if 30 <= total <= 65 else "❌", f"estimated length {total:.1f} s: aim for 35-60 s")
    else:
        say("✅", f"estimated length {total:.1f} s ({story:.1f} s of story + {card:.1f} s end card)")

    # 4. prompts ----------------------------------------------------------------------------------------------------
    frames = cfg.get("frames", "references")
    if frames not in ("references", "stills"):
        say("❌", 'frames: "references" (each clip from the cast images; the default) or "stills" (each clip from '
                  'stills/<id>.jpeg)')
    light = cfg.get("light", "warm, soft lighting")
    tone = cfg.get("tone", "comedy short, warm and family-friendly")
    inner = INSIDE_LINE.format(style=(cfg.get("inside_style") or INSIDE).strip().rstrip("."))
    stills, clips, outputs = [], [], []
    for s in cfg["shots"]:
        if s.get("card") or not all(s.get(k) for k in ("still", "title", "scene", "timeline")):
            continue   # a shot without its prompt keys is already a ❌ above
        who = [n for n in s.get("cast", []) if n in cast]
        looks = "; ".join(cast[n]["look"] for n in who) or "none"
        refs = [P(cast[n]["image"]) for n in who]
        if s.get("product") and cfg.get("product_photo"):
            refs.append(P(cfg["product_photo"]))
        if cfg.get("style_ref"):
            refs.append(P(cfg["style_ref"]))
        keep = " ".join(cast[n]["keep"] for n in who if cast[n].get("keep"))
        if len(refs) > 3:
            say("⚠️", f"{s['id']}: {len(refs)} reference images, Flow takes 3: the first 3 are used")
        d = int(s.get("dur", 6))
        opening = []
        if frames == "stills":
            stills.append(dict(type="image", aspect_ratio="9:16", reference_images=refs[:3],
                               prompt=STILL.format(light=light, still=s.get("still", "").rstrip(".") + ".", cast=looks)
                               + (" " + inner if inside(s) else "")))
            src, frame = "the starting frame", "the starting frame"
            if len(who) == 1:
                ref = f"Reference: the starting frame. Keep {cast[who[0]]['look']} exactly as drawn there; this is the only character in this shot."
            elif who:
                ref = "Reference: the starting frame. Keep " + " and ".join(cast[n]["look"] for n in who) + " exactly as drawn there."
            else:
                ref = "Reference: the starting frame. Keep the setting exactly as drawn there."
            sc = dict(type="video", first_frame=still_path(cfg, s))
        else:
            src = "the reference images" if refs else "every other shot of this film"
            frame = "the opening frame"
            shown = [cast[n]["look"] for n in who] + (["the product, exactly as in its photo"] if s.get("product") and cfg.get("product_photo") else [])
            if shown:
                ref = ("Reference: the reference images show " + "; ".join(shown) + ". Draw every character exactly as in "
                       "them: the same face, hair, outfit, build and proportions" + ("; this is the only character in this "
                       "shot." if len(who) == 1 else "."))
            else:
                ref = "Reference: no characters in this shot."
            opening = [f"Opening frame: {s['still'].rstrip('.')}."] if s.get("still") else []
            sc = dict(type="video", reference_images=refs[:3]) if refs else dict(type="video")
        prompt = "\n".join([
            f"Create one {d}-second vertical 9:16 shot. {s['title']}",
            QUALITY.format(light=light, src=src), ref, *opening, s["scene"], *([inner] if inside(s) else []),
            s.get("camera") or STATIC.format(frame=frame),
            "Performance / Action timeline:", *s["timeline"],
            s.get("product") or "Product: no product in this clip.",
            *([brief.pack_angle()] if s.get("product") and brief.pack_angle() else []),
            AUDIO.format(sfx=s.get("sfx", "")), STYLE.format(tone=tone),
            ((NEG if who else NEG.replace("No new characters appear.", "No people appear.")) + " " + keep).strip()])
        # The length is always sent: without it Flow keeps the last length it was set to (8 s after one 8 s clip,
        # 2026-12-13), and an 8 s clip still fits a 6 s clip's max_credits at 360p.
        sc.update(aspect_ratio="9:16", model=MODEL, resolution=q, duration=d, variants=1, max_credits=cost(d, q) + 3,
                  prompt=prompt)
        clips.append(sc)
        outputs.append(clip_path(cfg, s))
    out_dir = cfg["_dir"]
    if stills:
        json.dump(dict(project=f"{cfg['name']}-stills", scenes=stills),
                  open(os.path.join(out_dir, "flow-stills.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # "outputs": where flowq.py watch saves each finished clip (shared/edit-kit/flowq.py)
    json.dump(dict(project=f"{cfg['name']}-clips", scenes=clips, outputs=outputs),
              open(os.path.join(out_dir, "flow-clips.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # 5. credits ----------------------------------------------------------------------------------------------------
    c = sum(cost(int(s.get("dur", 6)), q) for s in cfg["shots"] if not s.get("card"))
    c720 = sum(cost(int(s.get("dur", 6)), "720p") for s in cfg["shots"] if not s.get("card"))
    if stills:
        print(f"\n   stills        {len(stills):>3} images      free")
    else:
        print(f"\n   frames        from the cast images (no stills)")
    print(f"   clips         {len(clips):>3} clips   ≈ {c} credits at {q}" + ("" if q == "720p" else f"   (at 720p: ≈{c720})"))
    print("   Flow's own quote is checked against each clip's max_credits before anything is spent.")
    print(f"   wrote {os.path.join(out_dir, 'flow-clips.json')}" + (" and flow-stills.json" if stills else ""))
    print(f"\n Result: {bad} ❌  {warn} ⚠️")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
