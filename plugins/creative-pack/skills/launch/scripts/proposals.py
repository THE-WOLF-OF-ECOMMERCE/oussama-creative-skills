#!/usr/bin/env python3
"""proposals.py: the launch skill's phase 2, after the student approved the report. No Flow credits are spent here.

  python3 proposals.py brief [--dir launch]
        Drafts launch/brief.json from research.json: what the research knows, and "" (unknown) for the rest. An
        existing brief is never overwritten. Then fill what the student confirmed and run brief.py check.
  python3 proposals.py build [--dir launch] [--png]
        Checks launch/proposals.json, prices every proposal with its 3 hooks (360p and 720p, 6 s and 8 s clips,
        minus the clips a reused clip replaces), prints the table and writes launch/proposals.html (--png: a picture).

The prices are flow-mcp's table for Omni 1.2 Flash: 1 credit a second at 360p, 3 at 720p. The clip counts come from
each format's real runs (CLIPS); a proposal can set its own in "clips". Talking clips hold more words at 8 s, so fewer
of them are needed (short-podcast's plan.py: 1.0 s of each clip is silence, 1.9 words a second). Every video gets 3
hooks (a new image, a new opening line, a new hook title); hooks 2 and 3 add HOOK_CLIPS each. Every hook opens on a
shocking fact or a common wrong belief from the brief's "hook_facts" (its "fact"), true and sourced: build refuses a
hook without one, and the page shows each hook's source.
"""
import argparse
import datetime
import html
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import launchlib  # noqa: E402
import kit  # noqa: E402
import report  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "edit-kit"))
import brief as brieflib  # noqa: E402

RATE = {"360p": 1, "720p": 3}
LENGTHS = (6, 8)
SKILLS = {"cloning": "كلون (صوت صانع المحتوى)", "short-podcast": "بودكاست قصير", "animation": "أنيميشن (قصة)",
          "educational-ad": "إعلان تعليمي 3D"}
# Flow clips per video, from each format's real runs: "talk" clips carry a spoken line, "other" clips don't.
CLIPS = {
    "cloning": {"talk": 0, "other": 8},          # part B b-roll: 5-8 clips for ~25 s (Digesta test: 10 clips)
    "short-podcast": {"talk": 14, "other": 7},   # energy test: 14 avatar + 7 media clips
    "animation": {"talk": 0, "other": 10},       # Zakham real run: 10 clips (the voice is made apart)
    "educational-ad": {"talk": 0, "other": 5},   # Omni only where something must move (4-6); the stills are free
}
# Flow clips each extra hook adds. Its line and title cost nothing (voice, text); its image is what costs:
CLIPS_PER_HOOK = {
    "cloning": {"talk": 0, "other": 1},          # a short opening before the creator's untouched video: one b-roll clip
    "short-podcast": {"talk": 1, "other": 1},    # the expert's new opening line (an avatar clip) + its problem cut-in
    "animation": {"talk": 0, "other": 1},        # a new first shot of the character
    "educational-ad": {"talk": 0, "other": 0},   # a new still with a camera move: free
}
HOOKS = 3
REUSERS = {"cloning", "short-podcast", "educational-ad"}   # animation keeps its one 3D look: no reused clip
CURE = ("علاج", "يعالج", "شفاء", "يشفي")
# short-podcast is one expert talking to the camera: no second person (the skill's own rule, Oussama 2026-12-21)
SECOND_PERSON = re.compile(r"مضيف|ضيف|شخصيتين|شخصين|حوار|يسأل|يسألها|يسأله|بودكاست بين|\b(host|guest|interview)",
                           re.I)
SILENCE, WPS = 1.0, 1.9


def words(d):
    return int((d - SILENCE) * WPS)


def clips(p, d):
    """(talk, other) Flow clips for proposal p with d-second clips: its body after the reused clips, and its 2 extra
    hooks (one hook line is one clip at any length)."""
    c = {**CLIPS[p["skill"]], **(p.get("clips") or {})}
    h = CLIPS_PER_HOOK[p["skill"]]
    talk = math.ceil(c["talk"] * words(6) / words(d)) if c["talk"] else 0
    return talk + (HOOKS - 1) * h["talk"], c["other"] - len(p.get("reuse") or []) + (HOOKS - 1) * h["other"]


def price(p):
    """{(quality, length): (clips, credits, saved)}"""
    out = {}
    for q in RATE:
        for d in LENGTHS:
            talk, other = clips(p, d)
            n = talk + other
            out[(q, d)] = (n, n * d * RATE[q], len(p.get("reuse") or []) * d * RATE[q])
    return out


# --- the brief draft --------------------------------------------------------------------------------------------------
def draft(r, folder):
    p, i = r.get("product", {}), r.get("intake", {})
    base = os.path.basename(os.path.normpath(folder))
    rel = lambda x: f"{base}/{x}".replace("\\", "/") if x else ""  # noqa: E731
    offer = i.get("price_offer") or ""
    return {
        "version": 1,
        "date": datetime.date.today().isoformat(),
        "from": rel("research.json"),
        "product": {"name": p.get("name", ""), "brand": p.get("brand", ""), "photo": rel(p.get("photo")),
                    "what": p.get("what", ""), "problem": p.get("problem", ""), "for": "",
                    "ingredients": p.get("ingredients", []), "doses": "", "how_to_use": "",
                    "pack_claim": p.get("pack_claim", ""), "say": p.get("claims", [])},
        "market": {"country": i.get("market", ""), "dialect": i.get("dialect", ""), "address": ""},
        "offer": {"text": offer, "cod": "عند الاستلام" in offer, "guarantee": "", "use_for": ""},
        "proof": {"use": [], "check_first": [i["proof"]] if i.get("proof") else []},
        "disclaimer": {"on_landing_page": None, "text": p.get("disclaimer", "")},
        "dont_say": [],
        "hook_facts": [],
        "targets": {**brieflib.TARGETS, "cpa": i.get("cpa_target")},
        "angles": [{"id": f"a{n}", "name": a.get("name", ""), "for": a.get("for", ""), "why": a.get("why", "")}
                   for n, a in enumerate(r.get("angles", []), 1)],
        "personas": r.get("personas", []),
        "studies": [{k: s.get(k) for k in ("ingredient", "pmid", "link", "result_ar")}
                    for s in r.get("studies", []) if s.get("use") in ("yes", "careful")],
        "studies_hold": (r.get("studies_hold") or {}).get("why", ""),
        "reuse": [{"id": m.get("id"), "file": rel(m.get("reuse")), "kind": m.get("kind"), "use": m.get("use", "")}
                  for m in r.get("media", []) if not m.get("pack_claim_readable")],
    }


def make_brief(folder):
    path = os.path.join(folder, "brief.json")
    if os.path.exists(path):
        print(f"✅ {kit.rel(path)} is already there: kept as it is (edit it, then run brief.py check)")
        return 0
    r = report.load(folder)
    b = draft(r, folder)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(b, f, ensure_ascii=False, indent=1)
    print(f"✅ {kit.rel(path)}: drafted from research.json")
    print("   Fill what the student confirmed (\"\" stays unknown, and the skills ask it): product.for, doses, "
          "how_to_use, market.address, offer.guarantee and use_for, proof.use (moved from check_first once "
          "confirmed), disclaimer.on_landing_page, dont_say, hook_facts (references/hooks.md: true, sourced, "
          "never invented) and targets.cpa if the student gave it later. Then: brief.py check")
    return 0


# --- the proposals ----------------------------------------------------------------------------------------------------
def load_props(folder):
    path = os.path.join(folder, "proposals.json")
    if not os.path.isfile(path):
        raise SystemExit(f"❌ no {kit.rel(path)}: write the proposals first (references/proposals.md)")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def hook_facts(folder):
    """{id: fact} for the brief's complete hook facts (launch/brief.json, next to proposals.json)."""
    path = os.path.join(folder, "brief.json")
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as f:
        b = json.load(f)
    return {f.get("id"): f for f in b.get("hook_facts") or [] if not brieflib.fact_problems(f)}


def check(props, r, folder, proven=()):
    """proven: lines of hooks already running and winning, kept word for word (iterate's fix): no fact needed."""
    bad, notes = [], []
    facts = hook_facts(folder)
    ads = {a.get("id") for a in r.get("ads", [])}
    media = {m.get("id"): m for m in r.get("media", [])}
    pack_claim = (r.get("product") or {}).get("pack_claim") or ""
    ps = props.get("proposals", [])
    if not 7 <= len(ps) <= 8:
        notes.append(f"{len(ps)} proposals: the skill makes 7-8")
    seen = set()
    for p in ps:
        pid = p.get("id", "?")
        if pid in seen:
            bad.append(f"{pid}: the id is used twice")
        seen.add(pid)
        if p.get("skill") not in SKILLS:
            bad.append(f"{pid}: skill must be one of {', '.join(SKILLS)}")
            continue
        for k in ("title", "idea", "audience", "problem", "angle", "why"):
            if not p.get(k):
                bad.append(f"{pid}: {k} is empty")
        hooks = p.get("hooks") or []
        if len(hooks) != HOOKS:
            bad.append(f"{pid}: every video gets {HOOKS} hooks (a new image, opening line and hook title): it has "
                       f"{len(hooks)}")
        for n, h in enumerate(hooks, 1):
            for k in ("line", "title", "image"):
                if not h.get(k):
                    bad.append(f"{pid}: hook {n} needs its {k}")
            if h.get("line") in proven or p.get("made"):   # made: these hooks already ran, as they are
                continue
            if not h.get("fact"):
                bad.append(f"{pid}: hook {n} opens on no fact: every hook opens on a shocking fact or a common wrong "
                           "belief from the brief's hook_facts, true and sourced")
            elif h["fact"] not in facts:
                bad.append(f"{pid}: hook {n}: fact {h['fact']} isn't a sourced fact in brief.json's hook_facts")
        if len({h.get("line") for h in hooks}) != len(hooks):
            bad.append(f"{pid}: two hooks open on the same line")
        text = " ".join([str(p.get(k, "")) for k in ("title", "idea")]
                        + [str(h.get(k, "")) for h in hooks for k in ("line", "title")])
        if p["skill"] == "short-podcast" and SECOND_PERSON.search(text):
            bad.append(f"{pid}: «{SECOND_PERSON.search(text).group(0)}»: a short podcast is one expert talking to the "
                       "camera, never a host and a guest or a second person")
        for w in CURE:
            if w in text:
                bad.append(f"{pid}: «{w}»: no cure or treatment wording (shared rules, compliance)")
        if pack_claim and pack_claim in text:
            bad.append(f"{pid}: the pack's claim line is never said or shown")
        for a in p.get("evidence", []):
            if a not in ads:
                bad.append(f"{pid}: evidence {a} isn't an ad in research.json")
        reuse = p.get("reuse") or []
        hook_clips = [h["reuse"] for h in hooks if h.get("reuse")]
        if (reuse or hook_clips) and p["skill"] not in REUSERS:
            bad.append(f"{pid}: {p['skill']} keeps one look from start to end: no reused live-action clip")
        if len(set(reuse)) != len(reuse) or set(reuse) & set(hook_clips):
            bad.append(f"{pid}: a clip is never used twice in a video")
        for mid in reuse + hook_clips:
            m = media.get(mid)
            if not m:
                bad.append(f"{pid}: no clip {mid} in research.json media")
            elif m.get("pack_claim_readable"):
                bad.append(f"{pid}: clip {mid} shows the pack line at {m['pack_claim_readable']} s: not usable as it is")
            elif not os.path.isfile(os.path.join(folder, m.get("reuse", ""))):
                bad.append(f"{pid}: clip {mid}: no file {m.get('reuse')}")
        c = {**CLIPS[p["skill"]], **(p.get("clips") or {})}
        if len(reuse) > c["other"]:
            bad.append(f"{pid}: more reused clips than clips without speech")
    by = {}
    for p in ps:
        m = re.match(r"\s*(a\d+)", str(p.get("angle", "")))
        if m and p.get("skill") in SKILLS:
            key = (p["skill"], m.group(1))
            if key in by:
                bad.append(f"{p.get('id')}: same format and angle as {by[key]}: a hook change is one of {by[key]}'s "
                           f"{HOOKS} hooks, not a video of its own")
            by.setdefault(key, p.get("id"))
    return bad, notes


def table(props):
    rows = []
    for p in props["proposals"]:
        pr = price(p)
        rows.append((p, pr))
    return rows


def print_table(rows):
    cols = [(q, d) for q in RATE for d in LENGTHS]
    head = "   ".join(f"{q} {d}s" for q, d in cols)
    w = max([4] + [len(p['id']) + 1 for p, _ in rows])
    print(f" {'':<{w}}{'format':<16}{'clips':>6}   {head}   saved by reuse (360p 6s)")
    tot = {c: 0 for c in cols}
    saved = 0
    for p, pr in rows:
        cells = "   ".join(f"{pr[c][1]:>{len(f'{c[0]} {c[1]}s')}}" for c in cols)
        for c in cols:
            tot[c] += pr[c][1]
        saved += pr[("360p", 6)][2]
        sv = pr[("360p", 6)][2]
        print(f" {p['id']:<{w}}{p['skill']:<16}{pr[('360p', 6)][0]:>6}   {cells}   {sv or ''}")
    cells = "   ".join(f"{tot[c]:>{len(f'{c[0]} {c[1]}s')}}" for c in cols)
    print(f" {'all':<{w + 16}}{'':>6}   {cells}   {saved or ''}")
    return tot, saved


def e(v):
    return html.escape(str(v or ""))


def count(n):
    """n clips in Arabic: the noun agrees with the number."""
    return {0: "ولا لقطة", 1: "لقطة وحدة", 2: "لقطتين"}.get(n) or (f"{n} لقطات" if n <= 10 else f"{n} لقطة")


def page(props, rows, r, tot, saved, folder):
    by_ad = {a.get("id"): a for a in r.get("ads", [])}
    facts = hook_facts(folder)
    media = {m.get("id"): m for m in r.get("media", [])}
    cols = [(q, d) for q in RATE for d in LENGTHS]
    th = "".join(f"<th><bdi dir='ltr'>{q} · {d} ث</bdi></th>" for q, d in cols)
    parts = [f"""<header><div class="kicker">المقترحات · {e(props.get('date'))}</div>
<h1>{e((r.get('product') or {}).get('name'))}: {len(rows)} أفكار إعلانات</h1>
<p class="approve">اختر الأفكار اللي تبيها. ما يُصرف أي كريدت قبل ما توافق على العدد والتكلفة.</p></header>"""]
    if props.get("notes"):
        parts.append(f"<section class='alert'><h2>قبل ما تختار</h2>{report.li(props['notes'])}</section>")
    body = ""
    for p, pr in rows:
        cells = "".join(f"<td>{pr[c][1]}</td>" for c in cols)
        body += (f"<tr><td><b>{e(p['id'])}</b> {report.bidi(p.get('title'))}</td><td>{e(SKILLS[p['skill']])}</td>"
                 f"<td>{pr[('360p', 6)][0]}</td>{cells}</tr>")
    body += "<tr class='tot'><td>المجموع لو سوّينا الكل</td><td></td><td></td>" + "".join(
        f"<td>{tot[c]}</td>" for c in cols) + "</tr>"
    parts.append(f"""<section><h2>الكريدت</h2><table><tr><th>الفكرة</th><th>النوع</th><th>لقطات Flow</th>{th}</tr>
{body}</table><p class="muted">التكلفة = عدد لقطات Flow × طول اللقطة × <bdi dir='ltr'>1</bdi> كريدت للثانية في
<bdi dir='ltr'>360p</bdi> (<bdi dir='ltr'>3</bdi> في <bdi dir='ltr'>720p</bdi>). الصور والصوت مجاناً. اللقطات المعاد
استعمالها وفّرت {saved} كريدت (<bdi dir='ltr'>360p · 6</bdi> ث). في <bdi dir='ltr'>8</bdi> ث، لقطات الكلام تشيل كلام
أكثر فيقل عددها. كل فيديو بـ {HOOKS} بدايات (صورة جديدة، أول جملة جديدة، عنوان جديد)، وهي محسوبة هنا. Flow يعطي سعر كل
لقطة قبل الصرف، والرقم هنا تقدير.</p></section>""")
    for p, pr in rows:
        ev = " · ".join(f"<bdi dir='rtl'>{report.bidi(by_ad.get(a, {}).get('advertiser'))} "
                        f"(<a href='{e(by_ad.get(a, {}).get('url'))}'><bdi dir='ltr'>{e(a)}</bdi></a>)</bdi>"
                        for a in p.get("evidence", []))
        clips_html = "".join(
            f"<div class='clip'><video controls preload='none' src='{e(media[m].get('reuse'))}' "
            f"poster='{e(report.poster(folder, media[m]))}'></video>"
            f"<div><b>{e(m)}</b> <span class='muted'>{e(media[m].get('use'))}</span></div></div>"
            for m in (p.get("reuse") or []) + [h["reuse"] for h in p.get("hooks") or [] if h.get("reuse")] if m in media)
        hooks_html = "".join(f"<li><b>{report.bidi(h.get('title'))}</b>: «{report.bidi(h.get('line'))}» "
                             f"<span class='muted'>· الصورة: {report.bidi(h.get('image'))}</span>"
                             + (f"<br><span class='muted'>المصدر: <a href='{e(facts[h['fact']].get('link'))}'>"
                                f"{report.bidi(facts[h['fact']].get('source'))}</a></span>" if h.get("fact") in facts else "")
                             + "</li>" for h in p.get("hooks") or [])
        rows_html = "".join(
            f"<div class='row'><b>{k}</b><span>{report.bidi(v)}</span></div>"
            for k, v in (("الفكرة", p.get("idea")), ("الجمهور", p.get("audience")),
                         ("المشكلة", p.get("problem")), ("الزاوية", p.get("angle")), ("ليش هالزاوية", p.get("why")))
            if v)
        talk, other = clips(p, 6)
        n = f"{count(talk)} فيها كلام و{count(other)} بدون كلام" if talk else count(other)
        n += " (مع البدايات الثلاث)"
        need = f"<div class='row'><b>ناقص قبل الإنتاج</b><span>{report.li(p['needs'])}</span></div>" if p.get("needs") else ""
        first = "<span class='chip ok'>نبدأ فيها</span>" if p.get("first") else ""
        parts.append(f"""<section><div class="kicker">{e(p['id'])} · {e(SKILLS[p['skill']])}</div>
<h2>{report.bidi(p.get('title'))} {first}</h2>{rows_html}
<div class='row'><b>البدايات الثلاث</b><span><ol>{hooks_html}</ol></span></div>
<div class='row'><b>من البحث</b><span>{ev or '—'}</span></div>
<div class='row'><b>الكريدت</b><span>{n} في Flow: <bdi dir='ltr'>{pr[('360p', 6)][1]}</bdi> كريدت
(<bdi dir='ltr'>360p · 6</bdi> ث)، <bdi dir='ltr'>{pr[('720p', 8)][1]}</bdi> في أغلى خيار
(<bdi dir='ltr'>720p · 8</bdi> ث){f'. اللقطات المعاد استعمالها توفّر {pr[("360p", 6)][2]}' if pr[('360p', 6)][2] else ''}</span></div>
{need}{clips_html}</section>""")
    css = ("table{width:100%;border-collapse:collapse;font-size:15px}th{white-space:nowrap}th,td{border-bottom:1px solid var(--line);"
           "padding:6px 8px;text-align:start}td:nth-child(n+3),th:nth-child(n+3){text-align:center}"
           "tr.tot td{font-weight:700;border-top:2px solid var(--ink)}")
    return (report.PAGE.replace("</style>", css + "</style>")
            .replace("{{TITLE}}", e(f"المقترحات · {(r.get('product') or {}).get('name', '')}"))
            .replace("{{BODY}}", "\n".join(parts)))


def build(folder, png):
    r = report.load(folder)
    props = load_props(folder)
    bad, notes = check(props, r, folder)
    for n in notes:
        print(f"⚠️ {n}")
    for b in bad:
        print(f"❌ {b}")
    if bad:
        print(f"\nResult: {len(bad)} problems in {kit.rel(os.path.join(folder, 'proposals.json'))}: fix them first.")
        return 1
    rows = table(props)
    tot, saved = print_table(rows)
    out = os.path.join(folder, "proposals.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(page(props, rows, r, tot, saved, folder))
    print(f"✅ {kit.rel(out)}")
    if png:
        shot = os.path.join(folder, "proposals.png")
        launchlib.snap(out, shot, width=980, height=1200, full=True, wait_ms=300)
        print(f"✅ {kit.rel(shot)}")
    return 0


def main(argv):
    kit.setup()
    ap = argparse.ArgumentParser(description="Launch phase 2: the brief draft, and the priced proposals.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("brief")
    s.add_argument("--dir", default="launch")
    s = sub.add_parser("build")
    s.add_argument("--dir", default="launch")
    s.add_argument("--png", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "brief":
        return make_brief(a.dir)
    return build(a.dir, a.png)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
