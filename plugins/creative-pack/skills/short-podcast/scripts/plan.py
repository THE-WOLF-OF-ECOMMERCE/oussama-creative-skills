"""plan.py <pod.json>: turn the approved script into Flow scenes, check them, and price the podcast. Spends nothing.

Reads pod.json, its script.txt, the avatar card (avatars.json) and the Omni master template
(references/omni-master.md). Writes next to pod.json:
  flow-avatar.json   one avatar clip per script row (first_frame = the avatar image), ready for flow_generate
  flow-media.json    the media clips from pod.json's "media_plan" (text-to-video), ready for flow_generate
  plan.txt           the report printed below: checks, clip table, length and credit estimate

It also flags wording Flow's policy check tends to refuse (the CTA's button, form and call words) with a safer
wording, and estimates the edit's length at EDIT_S_PER_WORD.

Usage (from the product folder): python3 plan.py podcasts/p1/pod.json [--clip-len 6] [--rate 2.3] [--reword N]
  --clip-len  seconds of one Omni clip: 4, 6 (default), 8 or 10, sent to Flow with every clip. Without it Flow keeps
              the last length it was set to (8 s after one 8 s clip, 2026-12-13).
  --rate      words per second Omni speaks, pauses included. 1.9 = measured on six Gulf Arabic podcast clips of
              Oussama's (1.7-2.1, Nov 2026). Sets how many words fit in one clip (9 in 6 s).
  --reword N  Flow refused line N: print safer wordings for it, to show the student before queueing it again.
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
import brief  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from podlib import BEATS, MODEL, SKILL, P, clip_path, load_avatar, load_pod, norm, read_script, word_count  # noqa: E402

PER_S = {"360p": 1, "720p": 3}   # Omni 1.2 Flash credits a second up to 10 s (flow-mcp's price table; 360p matches the
                                 # pack's runs: 6 s = 6, 8 s = 8). max_credits is this + 3: Flow's quote is read first
                                 # and a clip quoted above it is skipped
LEAD, TAIL = 0.3, 0.7            # silence before the line / room after it inside each clip
EDIT_S_PER_WORD = 0.62           # seconds per word in the finished edit, joins included: the real run (2026-12-13)
                                 # had 13 lines, 99 words, 61.8 s; the old words/rate estimate said 55 s

# Words the avatar never says (rules in references/script.md)
CLAIMED_USE = ["جربته", "جربتها", "جرّبته", "جرّبتها", "استخدمته", "استخدمتها", "فرق معي", "فرقت معي", "أنا أستخدم",
               "انا استخدم", "أنا أشرب", "انا اشرب", "من تجربتي", "استعملته", "استعملتها"]
CURE = ["يعالج", "تعالج", "يشفي", "تشفي", "شفاء", "المشكلة راحت", "راحت المشكلة", "حل نهائي", "من غير عملية",
        "مضمون", "نتيجة مضمونة", "يقضي على", "تقضي على", "العلاج متوفر"]
DOCTOR = ["دكتور", "الدكتور", "د.", "طبيب"]
# Wording Flow refused in the avatar's own voice, with the take that rendered clean (real run 2026-12-13), and what goes
# on screen instead. (words, the safer wording, why)
RISKY = [
    (["اضغط", "اضغطي", "اضغطوا", "كليك"], "«اطلبه من الرابط تحت»",
     "Flow refused «… اضغط الرابط تحت»; «… اطلبه من الرابط تحت» rendered clean"),
    (["الفورم", "الاستمارة", "عبّ", "عب الفورم", "املأ", "يكلمونك", "يكلّمونك", "يتصلون", "يتواصلون"],
     "the order button and a pill on screen; the voice keeps «اطلبه من الرابط تحت»",
     "Flow refused «وعبّ الفورم، ويكلّمونك… والدفع عند الاستلام»"),
    (["الدفع عند الاستلام", "ادفع عند الاستلام"], "a pill «الدفع عند الاستلام» next to the order button",
     "refused in the same line; on screen it costs no credits and can't be refused"),
]
CURE_SAFE = "«يساعد على …» or «يدعم …», about what the ingredient does, never about removing the problem"


def template(name):
    md = open(os.path.join(SKILL, "references", "omni-master.md"), encoding="utf-8").read()
    m = re.search(r"```" + name + r"\n(.*?)```", md, re.S)
    if not m:
        raise SystemExit(f"references/omni-master.md has no ```{name} block")
    return m.group(1).strip()


def has_any(text, words, whole=False):
    """Words from the list found in the text. Inside words by default (catches «وجربته»); whole=True for short ones,
    which still allows a joined «و» or «ف» in front («وعبّ» but never «تعبان»)."""
    t = " " + " ".join(norm(text).split()) + " "
    found, seen = [], set()
    for w in words:
        n = " ".join(norm(w).split())
        if n and n not in seen and (re.search(r"\s[وف]?" + re.escape(n) + r"\s", t) if whole else n in t):
            found.append(w)
            seen.add(n)
    return found


def reword(rows, n):
    """Flow refused line n: print the line and safer wordings. The student picks before anything is queued again."""
    if not 1 <= n <= len(rows):
        print(f"line {n}: the script has {len(rows)} lines")
        return 1
    beat, t = rows[n - 1]
    print(f" Flow refused line {n} ({beat}): «{t}»\n Nothing was spent. Safer wordings, for the student to choose:")
    k = 0
    for words_, safer, why in RISKY:
        hit = has_any(t, words_, whole=True)
        if hit:
            k += 1
            print(f"  {k}. «{'، '.join(hit)}» → {safer}  ({why})")
    hit = has_any(t, CURE)
    if hit:
        k += 1
        print(f"  {k}. «{'، '.join(hit)}» → {CURE_SAFE}")
    if not k:
        print("  1. Say the same point in fewer words: one idea, no selling verb.")
        print("  2. Move anything about the offer, the form, a phone call or the price to the screen (a pill).")
        print("  3. Soften health words: «يساعد», «يدعم», never a result for the viewer's body.")
    print(" Write the new line in script.txt, run plan.py again, and queue only that clip after the student's OK.")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pod")
    ap.add_argument("--clip-len", type=float, default=6.0)
    ap.add_argument("--rate", type=float, default=1.9)
    ap.add_argument("--reword", type=int, metavar="N", help="Flow refused line N: print safer wordings for it")
    args = ap.parse_args()
    cfg = load_pod(args.pod)
    D, rate = args.clip_len, args.rate
    if D not in (4, 6, 8, 10):
        raise SystemExit("--clip-len: Omni makes 4, 6, 8 or 10 s clips")
    max_words = int((D - LEAD - TAIL) * rate)
    rows = read_script(P(cfg["script"]))
    if args.reword:
        sys.exit(reword(rows, args.reword))
    name, av = load_avatar(cfg)
    q = cfg.get("quality")
    if q not in PER_S:
        raise SystemExit('pod.json needs "quality": "360p" or "720p". Ask the student which one before planning.')
    c = round(PER_S[q] * D)
    cap = c + 3
    male = av["gender"] == "male"
    pr = dict(He="He", he="he", his="his", His="His") if male else dict(He="She", he="she", his="her", His="Her")
    product = cfg.get("product_name", "").strip()
    report, bad, warn = [], 0, 0

    def say(icon, msg):
        nonlocal bad, warn
        bad += icon == "❌"
        warn += icon == "⚠️"
        report.append(f" {icon}  {msg}")

    # 1. structure: every beat, in order
    order = [BEATS.index(b) for b, _ in rows]
    missing = [b for b in BEATS if b not in [r[0] for r in rows]]
    if missing:
        say("❌", f"beats missing: {', '.join(missing)} (hook → problem → solution → recommend → cta)")
    elif order != sorted(order):
        say("❌", "beats out of order: hook → problem → solution → recommend → cta")
    else:
        say("✅", "structure: hook → problem → solution → recommend → cta")

    # 2. the product is named only from the recommendation on
    first_rec = next(i for i, (b, _) in enumerate(rows) if b == "recommend") if "recommend" in [r[0] for r in rows] else None
    if not product:
        say("❌", 'pod.json needs "product_name", to check it is not said before the recommendation')
    else:
        early = [i + 1 for i, (b, t) in enumerate(rows) if b in ("hook", "problem", "solution") and norm(product).strip() in norm(t)]
        if early:
            say("❌", f"the product is named before the recommendation (line {', '.join(map(str, early))})")
        elif first_rec is not None and norm(product).strip() not in norm(rows[first_rec][1]):
            say("⚠️", f"line {first_rec + 1} starts the recommendation but doesn't name the product")
        else:
            say("✅", f"the product is named first in line {first_rec + 1}, the recommendation")

    # 3. wording
    for i, (b, t) in enumerate(rows, 1):
        hit = has_any(t, CLAIMED_USE)
        if hit:
            say("❌", f"line {i}: claimed use «{'، '.join(hit)}»: the avatar never says he used it or saw results")
        hit = has_any(t, CURE)
        if hit:
            say("❌", f"line {i}: cure or guarantee wording «{'، '.join(hit)}». Say instead: {CURE_SAFE}")
        for words_, safer, why in RISKY:
            hit = has_any(t, words_, whole=True)
            if hit:
                say("⚠️", f"line {i}: «{'، '.join(hit)}» in the voice: {why}. Safer: {safer}")
        if "علاج" in norm(t):
            say("⚠️", f"line {i}: mentions «علاج»: fine only as «مع علاجك» (with the treatment), never as a cure claim")
        hit = has_any(t, DOCTOR, whole=True)
        if hit:
            say("⚠️", f"line {i}: «{'، '.join(hit)}»: a doctor's title in the voice; keep it out and keep claims soft")

    # 4. clip table: every line has to fit in one clip
    table, total = [], 0.0
    for i, (b, t) in enumerate(rows, 1):
        n = word_count(t)
        speech = n / rate
        total += n * EDIT_S_PER_WORD
        fit = "✅" if n <= max_words else "❌"
        if n > max_words:
            say("❌", f"line {i} has {n} words; one {D:g} s clip holds about {max_words}. Split it at a sentence end or shorten it")
        if not re.search(r"[.!؟?…]$", t):
            say("⚠️", f"line {i} doesn't end on . ! ؟ or …: each clip should end at the end of a sentence")
        table.append(f" {i:02d}  {b:<10} {n:>3}  {speech:4.1f} s {fit}  {t}")
    lo, hi = cfg.get("length", [40, 60])
    if total > hi:
        cut = [str(i) for i, (b, _) in enumerate(rows, 1) if b in ("problem", "solution")]
        say("❌", f"estimated length {total:.0f} s, over {hi} s ({sum(word_count(t) for _, t in rows)} words × "
                  f"{EDIT_S_PER_WORD} s). Shorten or cut a problem or solution line ({', '.join(cut)}): never the "
                  "spoken proof, never the CTA. About " + f"{(total - hi) / EDIT_S_PER_WORD + 1:.0f} words to go")
    elif total < lo:
        say("⚠️", f"estimated length {total:.0f} s, under {lo} s: add a line to the education")
    else:
        say("✅", f"estimated length {total:.0f} s (target {lo}-{hi} s, no speed-up)")

    # 5. avatar scenes from the master template
    tpl = template("omni-avatar")
    delivery = cfg.get("delivery") or ("Calm, warm and sure of {him}self, like an expert who explains something important to one "
                                       "person {he} respects.").format(him="him" if male else "her", he=pr["he"])
    dialect = cfg.get("dialect")
    if not dialect:
        raise SystemExit('pod.json needs "dialect" (the market\'s dialect, e.g. "Saudi Gulf Arabic")')
    scenes = []
    for i, (b, t) in enumerate(rows, 1):
        t1 = min(D - 0.6, LEAD + word_count(t) / rate + 0.3)
        txt = tpl
        fill = dict(D=f"{D:g}", LIGHT=av["light"], LOOK=av["look"], OUTFIT_AND_SEAT=av["outfit_and_seat"], SCENE=av["scene"],
                    PERFORMANCE=delivery, VOICE=av["voice"].rstrip("."), DIALECT=dialect, LINE=t, T0=f"{LEAD:.1f}",
                    T1=f"{t1:.1f}", NEG_MALE=" No shouting, no high-pitched voice for the man." if male else "", **pr)
        for k, v in fill.items():
            txt = txt.replace("{" + k + "}", v)
        left = re.findall(r"\{[A-Za-z_0-9]+\}", txt)
        if left:
            raise SystemExit(f"template placeholders not filled: {left}")
        sc = dict(type="video", prompt=txt, first_frame=av["image"], aspect_ratio="9:16", model=MODEL, resolution=q,
                  duration=int(D), variants=1, max_credits=cap)
        if cfg.get("download") == "upscaled":
            sc["download_quality"] = "upscaled"
        scenes.append(sc)
    slug = cfg.get("name", "podcast")
    out_dir = cfg["_dir"]
    # "outputs" and "lines" are for flowq.py (it files each finished clip and checks a recovered one); flow_generate
    # takes only "project" and "scenes".
    json.dump({"project": f"{slug}-avatar", "scenes": scenes,
               "outputs": [os.path.abspath(clip_path(cfg["clips"], i)) for i in range(1, len(scenes) + 1)],
               "lines": [t for _, t in rows]},
              open(os.path.join(out_dir, "flow-avatar.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if len(set(sc["prompt"].split("Dialogue:")[0] for sc in scenes)) == 1:
        say("✅", f"one avatar ({name}), one voice line, one delivery and one first frame in all {len(scenes)} clips")

    # 6. media scenes
    media = cfg.get("media_plan", [])
    msuffix, psuffix = template("omni-media"), template("omni-product")
    mscenes, ids = [], set()
    for m in media:
        if m["id"] in ids:
            say("❌", f"media {m['id']} is listed twice: every beat gets its own clip")
        ids.add(m["id"])
        if m.get("beat") not in BEATS:
            say("❌", f"media {m['id']}: beat must be one of {', '.join(BEATS)}")
        p = m["prompt"].strip()
        sc = dict(type="video", aspect_ratio="9:16", model=MODEL, resolution=q, duration=int(D), variants=1, max_credits=cap)
        if m.get("product"):
            if not cfg.get("show_product"):
                say("❌", f"media {m['id']} shows the product, but the student didn't ask for it (\"show_product\": true)")
            if m.get("beat") not in ("recommend", "cta"):
                say("❌", f"media {m['id']} shows the product before the recommendation")
            photo = cfg.get("product_photo")
            if not photo or not os.path.isfile(P(photo)):
                say("❌", f"media {m['id']} needs \"product_photo\" (the student's product photo)")
            else:
                sc["reference_images"] = [P(photo)]
            p += " " + psuffix + (" " + brief.pack_angle() if brief.pack_angle() else "")
        elif product and norm(product).strip() in norm(p):
            say("❌", f"media {m['id']} names the product but isn't marked \"product\": true")
        sc["prompt"] = p + " " + msuffix
        if cfg.get("download") == "upscaled":
            sc["download_quality"] = "upscaled"
        mscenes.append(sc)
    mdir = cfg.get("media_dir", os.path.join(os.path.dirname(cfg["clips"].rstrip("/\\")), "media"))
    json.dump({"project": f"{slug}-media", "scenes": mscenes,
               "outputs": [os.path.abspath(os.path.join(P(mdir), f"{m['id']}.mp4")) for m in media]},
              open(os.path.join(out_dir, "flow-media.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if media and not any(m.get("beat") == "hook" for m in media):
        say("⚠️", "no hook image: the hook needs a picture of the problem that supports the shocking fact")

    # 7. credits
    na, nm = len(scenes), len(mscenes)
    lines = [f" Short podcast plan: {slug}  ·  avatar {name}  ·  {q}  ·  {D:g} s clips, up to {max_words} words each", ""]
    lines += [" Checks"] + report + ["", " Clips (avatar)", " #   beat       words  speech", *table, ""]
    if media:
        lines += [" Clips (media)"] + [f" {m['id']:<5} {m.get('beat', '?'):<10} {'product' if m.get('product') else ''}  "
                                       f"{m['prompt'][:90]}…" for m in media] + [""]
    lines += [" Credits (estimate: Flow quotes each clip before spending, and skips any clip quoted over "
              f"{cap})",
              f"   avatar clips  {na:>3} × ≈{c} = ≈{na * c}",
              f"   media clips   {nm:>3} × ≈{c} = ≈{nm * c}",
              f"   total         {na + nm:>3} clips ≈ {(na + nm) * c} credits at {q}"
              + ("" if q == "720p" else f"   (at 720p: ≈{(na + nm) * round(PER_S['720p'] * D)})"),
              "", f" Result: {bad} ❌  {warn} ⚠️" + ("   fix the ❌ before showing the estimate" if bad else ""),
              f" Wrote {kit.rel(os.path.join(out_dir, 'flow-avatar.json'))} and "
              f"{kit.rel(os.path.join(out_dir, 'flow-media.json'))}"]
    text = "\n".join(lines)
    open(os.path.join(out_dir, "plan.txt"), "w", encoding="utf-8").write(text + "\n")
    print(text)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
