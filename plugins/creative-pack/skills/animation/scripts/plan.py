"""plan.py <story.json> [--quality 360p|720p]: check an animated story ad before anything is spent, build every
Flow prompt, and price it. Spends nothing.

It checks the cast, the shots (beats in order, the product never before its beat, every action timeline inside its
clip), the narration (each line fits before the next one, no cure wording), the prompts (no "young/girl" wording) and
the estimated length (35-60 s). Then it writes, next to story.json:
  flow-clips.json    one silent Omni clip per shot. By default ("frames": "references") each clip is text-to-video
                     with the shot's cast images (and the product photo in product shots) as reference images: Flow
                     has refused vertical (9:16, 3:4) images since 2026-12-11, so there are no vertical stills to
                     start from. With "frames": "stills" each clip starts from stills/<id>.jpeg instead, and
  flow-stills.json   one free image per shot (the start frame) is written too
and prints the credits. Fix every ❌ and run it again.

Usage (from the product folder): python3 plan.py stories/s1/story.json
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anilib import (BEATS, CURE, MODEL, WPS, YOUNG, P, has_any, lines, load_story, shot_len, still_path, uses,
                    word_count)

COST = {"360p": 6, "720p": 12}   # credits for a default (6 s) Omni Flash clip: 360p from the pack's runs, 720p ~2x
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
STILL = ("Stylized 3D animated feature-film still, vertical 9:16, {light}. {still} Characters: {cast}. Draw every "
         "character exactly as in the reference images: the same face, hair, outfit, build and proportions. "
         "Cinematic composition with room for the action. No text, no letters, no numbers, no captions and no logos "
         "anywhere in the picture.")


def cost(d, q):
    return round(COST[q] * max(1.0, d / 6))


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
        say("❌", "beats out of order: hook → problem → product → after → cta")
    if cfg["shots"][0]["beat"] != "hook":
        say("❌", "the first shot must be the hook")
    prod_i = next((i for i, s in enumerate(cfg["shots"]) if s["beat"] == "product"), None)
    if prod_i is None:
        say("❌", "no product shot: the product beat names the product and what it does")
    if not any(s["beat"] == "after" for s in cfg["shots"]):
        say("⚠️", "no 'after' shot: show the effect itself (the prop or gesture from the problem, changed)")
    for i, s in enumerate(cfg["shots"]):
        sid = s["id"]
        if s.get("card"):
            if s["beat"] != "product":
                say("❌", f"{sid}: a product card belongs to the product beat")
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
            say("❌", f"{sid}: the product appears before the product beat. It comes in only when it is named")
        for a_, b_ in uses(s):
            if not 0 <= a_ < b_ <= d:
                say("❌", f"{sid}: \"use\" {a_}-{b_} is outside the {d} s clip")
        y = has_any(" ".join([s.get("still", ""), s.get("title", ""), s.get("scene", "")] + s.get("timeline", [])),
                    YOUNG, whole=True)
        if y:
            say("❌", f"{sid}: «{', '.join(y)}» in the prompt. Keep every character unmistakably adult")

    # 3. narration --------------------------------------------------------------------------------------------------
    L = lines(cfg)
    if not L:
        say("❌", "no narration: a documentary narrator tells the story (\"say\" in each shot)")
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
        need = word_count(text) / WPS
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
    if not end.get("say"):
        say("❌", "the end card has no CTA line (\"end\": {\"say\": \"اطلبه الآن… والدفع عند الاستلام.\"})")
    if not cfg.get("audience_tag"):
        say("⚠️", "no audience_tag: the audience stays named on screen for the whole video (shared rules)")
    if not cfg.get("music"):
        say("⚠️", "no music yet: find it before the edit (references/sound.md). Never deliver without music")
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
    keep = " ".join(c["keep"] for c in cast.values() if c.get("keep"))
    stills, clips = [], []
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
        if len(refs) > 3:
            say("⚠️", f"{s['id']}: {len(refs)} reference images, Flow takes 3: the first 3 are used")
        d = int(s.get("dur", 6))
        opening = []
        if frames == "stills":
            stills.append(dict(type="image", aspect_ratio="9:16", reference_images=refs[:3],
                               prompt=STILL.format(light=light, still=s.get("still", "").rstrip(".") + ".", cast=looks)))
            src, frame = "the starting frame", "the starting frame"
            if len(who) == 1:
                ref = f"Reference: the starting frame. Keep {cast[who[0]]['look']} exactly as drawn there; this is the only character in this shot."
            elif who:
                ref = "Reference: the starting frame. Keep " + " and ".join(cast[n]["look"] for n in who) + " exactly as drawn there."
            else:
                ref = "Reference: the starting frame. Keep the setting exactly as drawn there."
            sc = dict(type="video", first_frame=still_path(cfg, s))
        else:
            src, frame = "the reference images", "the opening frame"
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
            QUALITY.format(light=light, src=src), ref, *opening, s["scene"], s.get("camera") or STATIC.format(frame=frame),
            "Performance / Action timeline:", *s["timeline"],
            s.get("product") or "Product: no product in this clip.",
            AUDIO.format(sfx=s.get("sfx", "")), STYLE.format(tone=tone), (NEG + " " + keep).strip()])
        sc.update(aspect_ratio="9:16", model=MODEL, resolution=q, variants=1, max_credits=cost(d, q) + 3, prompt=prompt)
        if d != 6:
            sc["duration"] = d   # Flow's default length is 6 s; longer only when the action needs it
        clips.append(sc)
    out_dir = cfg["_dir"]
    if stills:
        json.dump(dict(project=f"{cfg['name']}-stills", scenes=stills),
                  open(os.path.join(out_dir, "flow-stills.json"), "w"), ensure_ascii=False, indent=1)
    json.dump(dict(project=f"{cfg['name']}-clips", scenes=clips),
              open(os.path.join(out_dir, "flow-clips.json"), "w"), ensure_ascii=False, indent=1)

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
