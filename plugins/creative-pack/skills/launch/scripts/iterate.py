#!/usr/bin/env python3
"""iterate.py: /launch iterate (phase 4). The student's numbers for each hook of one video → which hook won and where
each hook loses people → 3 new creatives built on the winner, priced. No Flow credits are spent here.

  python3 iterate.py diagnose [--dir launch]
        Reads launch/kpis.json (each ad's columns from Ads Manager, references/iterate.md), works out every hook's
        rates and its cost per order, names the winner and where each hook loses viewers, prints it and writes
        launch/iterate.json.
  python3 iterate.py build [--dir launch] [--png]
        Checks launch/next.json (the 3 new creatives), prices them like proposals.py, and writes launch/iterate.html:
        the numbers, the diagnosis and the 3 creatives (--png: a picture).

The rates, from Ads Manager's columns:
  hook rate      3-second video plays ÷ impressions          who stops in the first seconds
  hold rate      ThruPlays ÷ 3-second video plays            who stays to 15 s
  50% views      video plays at 50% ÷ 3-second video plays   who reaches the middle
  CTR            link clicks ÷ impressions                    Ads Manager's "CTR (link click-through rate)"
  clicks/viewer  link clicks ÷ 3-second video plays           who clicks once they watch
  order rate     results ÷ link clicks                        the landing page and the offer
  CPA            amount spent ÷ results                       what one order costs: the winner has the lowest

The diagnosis compares the hooks with each other, never with a fixed benchmark (none is set until Oussama gives his).
The body is the same in every hook's video, so a difference after the first seconds comes from the viewers each hook
brings in. "min_results" in kpis.json (the orders a hook needs before it is called a winner) is the student's or
Oussama's number: without it, the read is marked early.

Exit 0 done · 1 a problem in the file (listed, nothing written).
"""
import argparse
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import launchlib  # noqa: E402
import kit  # noqa: E402
import proposals  # noqa: E402
import report  # noqa: E402

COLS = ("spend", "impressions", "plays_3s", "thruplays", "plays_50", "link_clicks", "results")
# (key, English name, Arabic name, numerator, denominator): the steps a viewer goes through, in order
STEPS = [
    ("hook", "hook rate", "يوقف عند أول 3 ثواني", "plays_3s", "impressions"),
    ("hold", "hold rate", "يكمّل لـ15 ثانية", "thruplays", "plays_3s"),
    ("half", "50% views", "يوصل لنص الفيديو", "plays_50", "plays_3s"),
    ("click", "clicks/viewer", "يضغط الرابط بعد ما يشوف", "link_clicks", "plays_3s"),
    ("order", "order rate", "يطلب بعد الضغط", "results", "link_clicks"),
]
KINDS = {
    "hooks": "بدايات جديدة على نفس الفيديو الفائز",
    "angle": "فيديو كامل على زاوية البداية الفائزة",
    "fix": "نصلّح أضعف نقطة في الفائز",
}


def load(folder, name):
    path = os.path.join(folder, name)
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def rates(ad):
    r = {k: (ad[n] / ad[d] if ad.get(d) else 0.0) for k, _, _, n, d in STEPS}
    r["ctr"] = ad["link_clicks"] / ad["impressions"] if ad.get("impressions") else 0.0
    r["cpa"] = ad["spend"] / ad["results"] if ad.get("results") else None
    return r


def check_kpis(k, original):
    bad = []
    ads = k.get("ads") or []
    if len(ads) < 2:
        bad.append("kpis.json needs at least 2 ads (one per hook) to compare")
    hooks = original.get("hooks") or [] if original else []
    for a in ads:
        h = a.get("hook", "?")
        for c in COLS:
            if not isinstance(a.get(c), (int, float)) or a[c] < 0:
                bad.append(f"hook {h}: {c} must be a number (Ads Manager's column)")
        if all(isinstance(a.get(c), (int, float)) for c in COLS):
            if not a["impressions"] >= a["plays_3s"] >= a["thruplays"]:
                bad.append(f"hook {h}: impressions ≥ 3-second plays ≥ ThruPlays is not true: check the columns")
            if a["plays_50"] > a["plays_3s"]:
                bad.append(f"hook {h}: more 50% plays than 3-second plays: check the columns")
        if hooks and not ("A" <= str(h) <= chr(ord("A") + len(hooks) - 1)):
            bad.append(f"hook {h}: the proposal has hooks {', '.join(chr(65 + i) for i in range(len(hooks)))}")
    if len({a.get("hook") for a in ads}) != len(ads):
        bad.append("one line per hook: a hook is listed twice")
    return bad


def diagnose(k):
    ads = [{**a, "rates": rates(a)} for a in k["ads"]]
    ranked = sorted(ads, key=lambda a: (a["rates"]["cpa"] is None, a["rates"]["cpa"] or 0, -a["results"]))
    win = ranked[0]
    out = {"date": datetime.date.today().isoformat(), "proposal": k.get("proposal"), "made_up": bool(k.get("made_up")),
           "currency": k.get("currency", ""), "winner": win["hook"], "ads": []}
    mr = k.get("min_results")
    out["early"] = (not mr) or win["results"] < mr
    out["min_results"] = mr
    for a in ads:
        rel = {s: (a["rates"][s] / win["rates"][s] if win["rates"][s] else 0.0) for s, *_ in STEPS}
        out["ads"].append({"hook": a["hook"], "name": a.get("name", ""), **{c: a[c] for c in COLS},
                           "rates": a["rates"], "vs_winner": rel})
    # why the winner won: the step where it leads the others most; what it lacks: the step where another hook beats it
    others = [a for a in out["ads"] if a["hook"] != win["hook"]]
    lead = {s: min(1 / a["vs_winner"][s] if a["vs_winner"][s] else 99 for a in others) for s, *_ in STEPS}
    out["leads"] = max(lead, key=lead.get)
    out["lead_by"] = lead[out["leads"]]
    trails = [(round(a["vs_winner"][s], 4), a["results"], s, a["hook"]) for a in others for s, *_ in STEPS
              if a["vs_winner"][s] > 1]       # a tie goes to the hook with more orders
    out["trails"] = (lambda t: {"step": t[2], "behind": t[3], "by": t[0]})(max(trails)) if trails else None
    for a in others:
        a["loses_at"] = min(((a["vs_winner"][s], s) for s, *_ in STEPS))[1]
    return out


def pct(x):
    return f"{x * 100:.1f}%"


def name(step, ar=False):
    for s, en, a, *_ in STEPS:
        if s == step:
            return a if ar else en
    return step


def print_diag(d):
    cur = d.get("currency", "")
    print(f"Proposal {d['proposal']}" + (" · MADE-UP numbers (a test)" if d["made_up"] else ""))
    print(f" {'hook':<5}{'spend':>8}{'hook rate':>11}{'hold':>8}{'50%':>8}{'CTR':>8}{'clk/view':>10}{'order':>8}"
          f"{'orders':>8}{'CPA':>10}")
    for a in d["ads"]:
        r = a["rates"]
        cpa = f"{r['cpa']:.1f} {cur}" if r["cpa"] is not None else "—"
        print(f" {a['hook']:<5}{a['spend']:>8}{pct(r['hook']):>11}{pct(r['hold']):>8}{pct(r['half']):>8}"
              f"{pct(r['ctr']):>8}{pct(r['click']):>10}{pct(r['order']):>8}{a['results']:>8}{cpa:>10}")
    print(f"🏆 winner: hook {d['winner']} (lowest CPA)"
          + ("" if not d["early"] else (f" · early read: under {d['min_results']} orders" if d["min_results"] else
                                        " · early read: no minimum of orders set (kpis.json min_results)")))
    print(f"   it wins at: {name(d['leads'])} ({d['lead_by']:.2f}× the next best)")
    if d["trails"]:
        t = d["trails"]
        print(f"   it trails at: {name(t['step'])}: hook {t['behind']} does {t['by']:.2f}× better")
    for a in d["ads"]:
        if a["hook"] != d["winner"]:
            s = a["loses_at"]
            print(f"   hook {a['hook']} loses most at {name(s)}: {a['vs_winner'][s]:.2f}× the winner's")


def cmd_diagnose(folder):
    k = load(folder, "kpis.json")
    if k is None:
        print(f"❌ no {kit.rel(os.path.join(folder, 'kpis.json'))}: write the student's numbers first "
              "(references/iterate.md)")
        return 1
    props = load(folder, "proposals.json") or {}
    original = next((p for p in props.get("proposals", []) if p.get("id") == k.get("proposal")), None)
    bad = check_kpis(k, original)
    if original is None:
        bad.append(f"kpis.json: proposal {k.get('proposal')} isn't in proposals.json")
    for b in bad:
        print(f"❌ {b}")
    if bad:
        return 1
    d = diagnose(k)
    print_diag(d)
    out = os.path.join(folder, "iterate.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print(f"✅ {kit.rel(out)}")
    return 0


# --- the 3 new creatives ---------------------------------------------------------------------------------------------
def check_next(nx, d, original, r, folder):
    bad = []
    cs = nx.get("creatives") or []
    kinds = sorted(c.get("kind", "") for c in cs)
    if kinds != sorted(KINDS):
        bad.append(f"next.json holds 3 creatives, one of each kind ({', '.join(KINDS)}): it has {', '.join(kinds) or 'none'}")
    for c in cs:
        cid = c.get("id", "?")
        for k in ("keeps", "changes"):
            if not c.get(k):
                bad.append(f"{cid}: {k} is empty: say what it keeps from the winner and what it changes")
        if c.get("kind") == "hooks":
            c.setdefault("clips", dict(proposals.CLIPS_PER_HOOK.get(c.get("skill"), {"talk": 0, "other": 0})))
            if c.get("skill") != original.get("skill") or str(c.get("angle", ""))[:3] != str(original.get("angle", ""))[:3]:
                bad.append(f"{cid}: new hooks go on the winning video itself: {original.get('skill')}, "
                           f"{str(original.get('angle'))[:2]}")
        if c.get("kind") == "fix":
            if c.get("aims") not in {s for s, *_ in STEPS}:
                bad.append(f"{cid}: aims must name the step it fixes ({', '.join(s for s, *_ in STEPS)})")
            elif d.get("trails") and c["aims"] != d["trails"]["step"]:
                bad.append(f"{cid}: the winner trails at {d['trails']['step']}, not {c['aims']}: fix that step")
            if "clips" not in c:
                bad.append(f"{cid}: a fix reuses the winner's video: set clips to the new Flow clips it needs")
        proven = ()
        if c.get("kind") == "fix":
            win = (original.get("hooks") or [])[ord(d["winner"]) - 65] if original.get("hooks") else {}
            first = (c.get("hooks") or [{}])[0]
            if first.get("line") != win.get("line"):
                bad.append(f"{cid}: hook 1 of a fix is the winning hook {d['winner']}, word for word")
            proven = (win.get("line"),)   # already running and winning: kept as it is, even from before the hook rule
        b, _ = proposals.check({"proposals": [c]}, r, folder, proven)
        bad += b
    return bad


def page(nx, d, original, r, folder):
    e, bidi, cur = proposals.e, report.bidi, d.get("currency", "")
    facts = proposals.hook_facts(folder)
    hooks = original.get("hooks") or []
    rows = ""
    for a in d["ads"]:
        rt = a["rates"]
        line = hooks[ord(a["hook"]) - 65].get("line") if 0 <= ord(a["hook"]) - 65 < len(hooks) else ""
        win = " class='win'" if a["hook"] == d["winner"] else ""
        cpa = f"{rt['cpa']:.1f}" if rt["cpa"] is not None else "—"
        rows += (f"<tr{win}><td><b>{e(a['hook'])}</b> <span class='muted'>{bidi(line)}</span></td>"
                 + "".join(f"<td><bdi dir='ltr'>{pct(rt[s])}</bdi></td>" for s in ("hook", "hold", "half", "ctr", "order"))
                 + f"<td>{a['results']}</td><td><bdi dir='ltr'>{cpa}</bdi></td></tr>")
    early = ""
    if d["early"]:
        early = ("<p class='warn'>قراءة مبكرة: " + (f"الفائز ما وصل {d['min_results']} طلب بعد." if d["min_results"] else
                 "ما حددنا كم طلب نحتاج قبل ما نقول هذا فائز (min_results).") + "</p>")
    made_up = "<p class='alert'>أرقام مختلقة للتجربة فقط، مو من إعلان حقيقي.</p>" if d["made_up"] else ""
    diag = [f"البداية {d['winner']} فازت: أرخص طلب. أقوى نقطة فيها: {name(d['leads'], True)} "
            f"(أحسن بـ{d['lead_by']:.2f} مرة من أقرب بداية لها)."]
    if d["trails"]:
        t = d["trails"]
        diag.append(f"أضعف نقطة فيها: {name(t['step'], True)}. البداية {t['behind']} أحسن فيها بـ{t['by']:.2f} مرة.")
    for a in d["ads"]:
        if a["hook"] != d["winner"]:
            diag.append(f"البداية {a['hook']} تخسر أكثر شي في: {name(a['loses_at'], True)} "
                        f"(فيها {a['vs_winner'][a['loses_at']] * 100:.0f}% من اللي في الفائز).")
    diag.append("نفس الفيديو بعد البداية في الثلاثة، فأي فرق بعد أول ثواني جاي من الناس اللي جابتهم كل بداية.")
    parts = [f"""<header><div class="kicker">التطوير على الفائز · {e(d['proposal'])} · {e(d['date'])}</div>
<h1>{bidi(original.get('title'))} · وش فاز، وش نسوي بعده</h1>{made_up}</header>
<section><h2>الأرقام لكل بداية</h2><table><tr><th>البداية</th><th>يوقف (3 ث)</th><th>يكمّل (15 ث)</th>
<th>نص الفيديو</th><th><bdi dir='ltr'>CTR</bdi></th><th>يطلب بعد الضغط</th><th>الطلبات</th><th>تكلفة الطلب ({e(cur)})</th></tr>
{rows}</table>{early}</section>
<section><h2>التشخيص</h2>{report.li(diag)}</section>"""]
    total = 0
    for c in nx["creatives"]:
        pr = proposals.price(c)
        total += pr[("360p", 6)][1]
        hooks_html = "".join(
            f"<li><b>{bidi(h.get('title'))}</b>: «{bidi(h.get('line'))}» <span class='muted'>· الصورة: "
            f"{bidi(h.get('image'))}</span>" + (f"<br><span class='muted'>المصدر: <a href='{e(facts[h['fact']].get('link'))}'>"
                                                 f"{bidi(facts[h['fact']].get('source'))}</a></span>" if h.get("fact") in facts
                                                else f"<br><span class='muted'>البداية الفائزة {e(d['winner'])} كما هي</span>")
            + "</li>" for h in c.get("hooks") or [])
        rows_html = "".join(f"<div class='row'><b>{k}</b><span>{bidi(v)}</span></div>" for k, v in (
            ("نحتفظ بـ", c.get("keeps")), ("نغيّر", c.get("changes")), ("الفكرة", c.get("idea")),
            ("الزاوية", c.get("angle")), ("ليش", c.get("why"))) if v)
        need = f"<div class='row'><b>ناقص قبل الإنتاج</b><span>{report.li(c['needs'])}</span></div>" if c.get("needs") else ""
        parts.append(f"""<section><div class="kicker">{e(c.get('id'))} · {e(KINDS[c['kind']])} · {e(proposals.SKILLS[c['skill']])}</div>
<h2>{bidi(c.get('title'))}</h2>{rows_html}
<div class='row'><b>البدايات الثلاث</b><span><ol>{hooks_html}</ol></span></div>
<div class='row'><b>الكريدت</b><span><bdi dir='ltr'>{pr[('360p', 6)][1]}</bdi> كريدت (<bdi dir='ltr'>360p · 6</bdi> ث)،
<bdi dir='ltr'>{pr[('720p', 8)][1]}</bdi> في أغلى خيار</span></div>{need}</section>""")
    parts.append(f"<section><p>المجموع للثلاثة: <bdi dir='ltr'>{total}</bdi> كريدت (<bdi dir='ltr'>360p · 6</bdi> ث). "
                 "ما يُصرف شي قبل موافقتك.</p></section>")
    css = ("table{width:100%;border-collapse:collapse;font-size:15px}th,td{border-bottom:1px solid var(--line);"
           "padding:6px 8px;text-align:start}td:nth-child(n+2),th:nth-child(n+2){text-align:center}"
           "tr.win td{font-weight:700;background:#eef7ee}")
    return (report.PAGE.replace("</style>", css + "</style>")
            .replace("{{TITLE}}", e(f"التطوير · {(r.get('product') or {}).get('name', '')}"))
            .replace("{{BODY}}", "\n".join(parts)))


def cmd_build(folder, png):
    d, nx = load(folder, "iterate.json"), load(folder, "next.json")
    if d is None:
        print("❌ no iterate.json: run iterate.py diagnose first")
        return 1
    if nx is None:
        print(f"❌ no {kit.rel(os.path.join(folder, 'next.json'))}: write the 3 new creatives (references/iterate.md)")
        return 1
    props = load(folder, "proposals.json") or {}
    original = next((p for p in props.get("proposals", []) if p.get("id") == d.get("proposal")), {})
    r = report.load(folder)
    bad = check_next(nx, d, original, r, folder)
    for b in bad:
        print(f"❌ {b}")
    if bad:
        print(f"\nResult: {len(bad)} problems in {kit.rel(os.path.join(folder, 'next.json'))}: fix them first.")
        return 1
    rows = [(c, proposals.price(c)) for c in nx["creatives"]]
    proposals.print_table(rows)
    out = os.path.join(folder, "iterate.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(page(nx, d, original, r, folder))
    print(f"✅ {kit.rel(out)}")
    if png:
        shot = os.path.join(folder, "iterate.png")
        launchlib.snap(out, shot, width=980, height=1200, full=True, wait_ms=300)
        print(f"✅ {kit.rel(shot)}")
    return 0


def main(argv):
    kit.setup()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("diagnose", "build"):
        s = sub.add_parser(c)
        s.add_argument("--dir", default="launch")
        if c == "build":
            s.add_argument("--png", action="store_true")
    a = ap.parse_args(argv)
    return cmd_diagnose(a.dir) if a.cmd == "diagnose" else cmd_build(a.dir, a.png)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
