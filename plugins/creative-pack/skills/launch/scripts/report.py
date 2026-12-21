#!/usr/bin/env python3
"""report.py: the research report the student reads and approves before anything is produced.

  python3 report.py check [--dir launch] [--online]
        Checks research.json: the research cap (10 searches, 40 ads), every ad's link, every study's PubMed link, card
        and quote, every reused clip's file and what was removed from it. --online also reads each study's abstract on
        PubMed again and confirms the quote is in it, word for word.
  python3 report.py build [--dir launch] [--png]
        Runs the check, then writes report.html next to research.json (in Arabic, right to left; it opens in any
        browser and plays the saved clips). --png also saves report.png, the whole page as one picture. The student's
        own running ads (own: true) that claim what the product doesn't support (unsupported) come first, above the
        summary.

Exit 0 when the report is built, 1 when the check finds a problem (the problems are listed, nothing is written).
"""
import argparse
import datetime
import html
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import launchlib  # noqa: E402
import kit  # noqa: E402

MAX_SEARCHES, MAX_ADS = 10, 40
WINNER_DAYS = 30
WHERE = {"meta": "مكتبة إعلانات ميتا", "tiktok": "TikTok Creative Center", "spy": "أداة التجسس"}
FORMATS = {"ugc": "شخص يتكلم للكاميرا (UGC)", "podcast": "بودكاست", "animation": "أنيميشن", "educational": "تعليمي",
           "doctor": "مختص يشرح", "testimonial": "تجربة عميل", "static": "صورة ثابتة", "slideshow": "صور متتالية",
           "other": "نوع آخر"}
KINDS = {"hook": "افتتاحية (هوك)", "problem": "لقطة للمشكلة", "product": "المنتج نفسه", "broll": "لقطة داعمة"}
USE = {"yes": ("نستخدمها", "ok"), "careful": ("بحذر", "warn"), "no": ("لا نستخدمها", "no")}
COUNTRIES = {"SA": "السعودية", "AE": "الإمارات", "KW": "الكويت", "QA": "قطر", "OM": "عُمان", "BH": "البحرين",
             "US": "أمريكا", "GB": "بريطانيا", "UK": "بريطانيا", "EU": "أوروبا", "DE": "ألمانيا", "FR": "فرنسا"}
PENDING = ("لم يتم بعد. البحث في مكتبة إعلانات ميتا و<bdi class='nw'>TikTok Creative Center</bdi> يجري في متصفح "
           "<bdi class='nw'>Chrome</bdi> الخاص بك عبر <bdi class='nw'>Claude in Chrome</bdi>، ثم تظهر هنا الإعلانات "
           "المنافسة والزوايا والجمهور واللقطات المحفوظة.")
REUSE_WARNING = "اللقطات المأخوذة من إعلانات منافسين قد يُرفض الإعلان بسببها. إذا رُفض، نعيد صنع اللقطة في Flow."
PACK_LINE = "سطر العبوة"
OWN_FLAG = ("هذي إعلاناتك أنت، شغّالة الآن، وفيها ادعاء ما تدعمه العبوة ولا صفحة البيع. القرار لك: توقفها أو تعدّلها. "
            "وما نبني أي إعلان جديد على هذا الادعاء.")


def load(folder):
    path = os.path.join(folder, "research.json")
    if not os.path.exists(path):
        raise SystemExit(f"❌ no {kit.rel(path)}: start with research.py init <photo>")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def days_running(ad, today):
    try:
        start = datetime.date.fromisoformat(ad.get("started", ""))
        return (today - start).days
    except ValueError:
        return None


# --- the check --------------------------------------------------------------------------------------------------------
def check(r, folder, online=False):
    """(problems, notes): a problem stops the report, a note is shown and the report is still built."""
    bad, notes = [], []

    def exists(rel_path):
        return bool(rel_path) and os.path.isfile(os.path.join(folder, rel_path))

    p = r.get("product", {})
    for k in ("name", "what", "problem"):
        if not p.get(k):
            bad.append(f"product.{k} is empty")
    if p.get("photo") and not exists(p["photo"]):
        bad.append(f"product.photo: no file {p['photo']}")
    i = r.get("intake", {})
    if not i.get("market"):
        bad.append("intake.market is empty: ask the student which GCC country")
    for k, ask in (("price_offer", "the price and offer"), ("proof", "the social proof")):
        if not i.get(k):
            notes.append(f"intake.{k} is empty: the report shows «لم يُذكر»; ask the student for {ask}")

    searches, ads = r.get("searches", []), r.get("ads", [])
    if not ads:
        notes.append("no competitor ads yet: the report says so; don't ask the student to approve it before the "
                     "Ad Library and Creative Center research")
    hold = r.get("studies_hold") or {}
    if hold:
        if not hold.get("why"):
            bad.append("studies_hold.why is empty: say why the studies are on hold and what brings them back")
        for st in hold.get("studies", []):
            sid = st.get("pmid", "?")
            for k in ("ingredient", "pmid", "title", "link"):
                if not st.get(k):
                    bad.append(f"held study {sid}: {k} is empty")
            if st.get("link") and str(sid) not in st["link"]:
                bad.append(f"held study {sid}: the link doesn't point to PMID {sid}")
        notes.append(f"{len(hold.get('studies', []))} studies on hold: the report lists them without their results")
    elif not r.get("studies"):
        notes.append("no studies yet: the report says so")
    if len(searches) > MAX_SEARCHES:
        bad.append(f"{len(searches)} searches: the cap is {MAX_SEARCHES}")
    if len(ads) > MAX_ADS:
        bad.append(f"{len(ads)} ads: the cap is {MAX_ADS}")
    for s in searches:
        if not s.get("url"):
            bad.append(f"search «{s.get('query', '?')}» has no url")
    ids = set()
    for ad in ads:
        aid = ad.get("id", "?")
        if aid in ids:
            bad.append(f"ad {aid}: the id is used twice")
        ids.add(aid)
        if ad.get("where") not in WHERE:
            bad.append(f"ad {aid}: where must be one of {', '.join(WHERE)}")
        if not ad.get("url"):
            bad.append(f"ad {aid}: no link to the ad")
        if ad.get("shot") and not exists(ad["shot"]):
            bad.append(f"ad {aid}: no file {ad['shot']}")
        if ad.get("format") and ad["format"] not in FORMATS:
            bad.append(f"ad {aid}: format must be one of {', '.join(FORMATS)}")
        if ad.get("unsupported"):
            if not ad.get("own"):
                bad.append(f"ad {aid}: unsupported is for the student's own ads (own: true); a competitor's claim "
                           "goes in why")
            for c in ad["unsupported"] if isinstance(ad["unsupported"], list) else [None]:
                if not isinstance(c, dict) or not c.get("claim") or not c.get("why"):
                    bad.append(f"ad {aid}: each unsupported entry needs claim (as the ad says it) and why "
                               "(what the pack and the sales page say instead)")
    for m in r.get("markets", []):
        for aid in m.get("ads", []):
            if aid not in ids:
                bad.append(f"market {m.get('region', '?')}: no ad {aid}")

    pmids = set()
    for st in r.get("studies", []):
        sid = st.get("pmid", "?")
        pmids.add(str(sid))
        for k in ("ingredient", "pmid", "title", "link", "quote", "result_ar", "card"):
            if not st.get(k):
                bad.append(f"study {sid}: {k} is empty (never write about a study without its abstract)")
        if st.get("link") and str(sid) not in st["link"]:
            bad.append(f"study {sid}: the link doesn't point to PMID {sid}")
        if st.get("card") and not exists(st["card"]):
            bad.append(f"study {sid}: no file {st['card']} (studies.py card {sid} …)")
        if st.get("use") and st["use"] not in USE:
            bad.append(f"study {sid}: use must be yes, careful or no")
    best = r.get("best_fact") or {}
    if r.get("studies") and not best:
        bad.append("best_fact is empty: choose the ingredient and the fact that add the most perceived value")
    if best and str(best.get("study", "")) not in pmids:
        bad.append(f"best_fact.study {best.get('study')} isn't one of the studies")
    if online and r.get("studies"):
        import studies
        for st in r["studies"]:
            try:
                d = studies.show(str(st.get("pmid", "")))
            except SystemExit as e:
                bad.append(f"study {st.get('pmid')}: PubMed: {e}")
                continue
            text = " ".join(t for _, t in d["sections"])
            pat = studies._pattern(st.get("quote", ""))
            if not pat or not pat.search(text):
                bad.append(f"study {st.get('pmid')}: the quote isn't in the abstract word for word")

    pack_claim = (r.get("product") or {}).get("pack_claim")
    for m in r.get("media", []):
        mid = m.get("id", "?")
        if pack_claim and "pack_claim_readable" not in m:
            bad.append(f"clip {mid}: the pack carries «{pack_claim}»: check every frame and write the seconds where it "
                       f"can be read in pack_claim_readable (\"\" when it can't, or no pack is in the clip)")
        if m.get("pack_claim_readable"):
            notes.append(f"clip {mid}: the pack line reads at {m['pack_claim_readable']} s: not used as it is")
        if m.get("from_ad") and m["from_ad"] not in ids:
            bad.append(f"clip {mid}: no ad {m['from_ad']}")
        if not exists(m.get("reuse", "")):
            bad.append(f"clip {mid}: no reuse file {m.get('reuse')} (media.py reuse …)")
        if not m.get("removed"):
            bad.append(f"clip {mid}: say what was removed (logo, name, @handle, text) and how")
        if m.get("kind") and m["kind"] not in KINDS:
            bad.append(f"clip {mid}: kind must be one of {', '.join(KINDS)}")
    return bad, notes


# --- the page ---------------------------------------------------------------------------------------------------------
def e(v):
    return html.escape(str(v or ""))


def para(v):
    return "".join(f"<p>{e(x)}</p>" for x in (v if isinstance(v, list) else [v]) if x)


LATIN_RUN = re.compile(r"\(?[A-Za-z0-9][A-Za-z0-9 .,'&()/:+%@_\-]*[A-Za-z0-9)]|[A-Za-z]")


def bidi(v):
    """Escaped text in its own direction. A line with no Arabic (an English hook) reads left to right, its quotes and
    numbers in place. A line with Arabic reads right to left, and each English run in it («خير ستور - 5ayr Store») is
    kept whole, so a digit or a bracket next to the Arabic doesn't jump to the other side."""
    s = str(v or "")
    if not any("\u0600" <= c <= "\u06ff" for c in s):
        return f"<bdi dir='ltr'>{html.escape(s)}</bdi>"
    out, last = [], 0
    for m in LATIN_RUN.finditer(s):
        if re.search("[A-Za-z]", m.group()):  # numbers alone keep the Arabic order (189 / 298 / 495)
            out += [html.escape(s[last:m.start()]), f"<bdi dir='ltr'>{html.escape(m.group())}</bdi>"]
            last = m.end()
    out.append(html.escape(s[last:]))
    return f"<bdi dir='rtl'>{''.join(out)}</bdi>"


def li(items):
    items = [x for x in items or [] if x]
    return "<ul>" + "".join(f"<li>{bidi(x)}</li>" for x in items) + "</ul>" if items else ""


def country(code):
    return COUNTRIES.get((code or "").upper(), code or "")


def poster(folder, clip):
    """A frame of the reused clip, for the page (media/sheets/<id>.jpg)."""
    out = os.path.join(folder, "media", "sheets", f"{clip.get('id', 'clip')}.jpg")
    src = os.path.join(folder, clip.get("reuse", ""))
    if os.path.isfile(src) and (not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src)):
        ff = kit.which("ffmpeg") or "ffmpeg"
        os.makedirs(os.path.dirname(out), exist_ok=True)
        subprocess.run([ff, "-y", "-v", "error", "-ss", "0.8", "-i", src, "-frames:v", "1", "-vf", "scale=360:-2",
                        "-q:v", "4", out], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return os.path.relpath(out, folder).replace("\\", "/") if os.path.exists(out) else ""


def ad_card(ad, today):
    d = days_running(ad, today)
    run = ""
    if d is not None:
        run = f"<span class='chip {'ok' if d >= WINNER_DAYS else ''}'>شغّال من {d} يوم</span>"
    versions = ad.get("versions") or 0
    ver = f"<span class='chip'>{e(versions)} نسخ</span>" if versions and int(versions) > 1 else ""
    if ad.get("own"):
        same = "<span class='chip'>إعلانك</span>" + (
            "<span class='chip no'>ادعاء ما يدعمه المنتج</span>" if ad.get("unsupported") else "")
    else:
        same = "<span class='chip warn'>نفس منتجنا</span>" if ad.get("same_product") else ""
    # No picture saved (its file link had expired, a text-only ad): a tile in the picture's place, so the text keeps
    # its full column and every card lines up.
    shot = (f"<a href='{e(ad['shot'])}'><img class='shot' src='{e(ad['shot'])}' alt=''></a>" if ad.get("shot") else
            f"<a class='noshot' href='{e(ad.get('url'))}'>بدون صورة</a>")
    rows = [("الهوك", ad.get("hook")), ("الزاوية", ad.get("angle")), ("العرض", ad.get("offer")),
            ("ليش يشتغل", ad.get("why")), ("أرقام", ad.get("metrics"))]
    body = "".join(f"<div class='row'><b>{k}</b><span>{bidi(v)}</span></div>" for k, v in rows if v)
    where = " · ".join(bidi(x) for x in (WHERE.get(ad.get("where"), ""), country(ad.get("country")),
                                         FORMATS.get(ad.get("format"), "")) if x)
    return f"""<div class="ad">{shot}<div class="adbody">
<div class="adhead"><b>{bidi(ad.get('advertiser'))}</b> <span class="muted">· {where}</span></div>
<div class="chips">{run}{ver}{same}</div>{body}
<a class="link" href="{e(ad.get('url'))}">افتح الإعلان</a></div></div>"""


def pack_line(clip, product):
    """A clip where the pack's own claim line can be read is flagged: no blur, it isn't used as it is."""
    if not clip.get("pack_claim_readable"):
        return ""
    return (f"<div class='chips'><span class='chip no'>{PACK_LINE} «{e(product.get('pack_claim'))}» ينقرأ "
            f"(<bdi dir='ltr'>{e(clip['pack_claim_readable'])}</bdi> ث): ما نستعملها كذا</span></div>")


def own_flag(own, today):
    """The student's own running ads that claim what the pack and the sales page don't: first thing in the report."""
    body = ""
    for ad in own:
        d = days_running(ad, today)
        run = f" · شغّال من {d} يوم" if d is not None else ""
        claims = "".join(f"<li><b>{bidi(c.get('claim'))}</b>: {bidi(c.get('why'))}</li>" for c in ad["unsupported"])
        body += (f"<div class='flagad'><div class='adhead'><b>{bidi(ad.get('advertiser'))}</b><span class='muted'>"
                 f"{run}</span> · <a class='link' href='{e(ad.get('url'))}'>افتح الإعلان</a></div><ul>{claims}</ul></div>")
    return (f"<section class='flag'><h2>إعلانك الشغّال يقول شي ما يدعمه المنتج</h2><p>{OWN_FLAG}</p>{body}"
            "</section>")


def build(r, folder):
    today = datetime.date.fromisoformat(r.get("date") or datetime.date.today().isoformat())
    p, i = r.get("product", {}), r.get("intake", {})
    ads = r.get("ads", [])
    by_id = {a.get("id"): a for a in ads}
    market = (i.get("market") or "").upper()
    longest = lambda a: -(days_running(a, today) or -1)  # noqa: E731
    own = sorted([a for a in ads if a.get("own")], key=longest)
    local = sorted([a for a in ads if not a.get("own") and (a.get("country") or "").upper() == market], key=longest)
    parts = []

    # header, the student's own ads that claim too much, in short
    parts.append(f"""<header><div class="kicker">تقرير البحث · {e(country(market))} · {e(r.get('date'))}</div>
<h1>{e(p.get('name'))}</h1><div class="muted">{e(p.get('brand'))}</div>
<p class="approve">اقرأ التقرير. إذا وافقت عليه نبدأ ملف المنتج والمقترحات؛ لا يُصنع أي فيديو قبل موافقتك.</p></header>""")
    if any(a.get("unsupported") for a in own):
        parts.append(own_flag([a for a in own if a.get("unsupported")], today))
    if r.get("summary"):
        parts.append(f"<section><h2>باختصار</h2>{li(r['summary'])}</section>")
    if r.get("warnings"):
        parts.append(f"<section class='alert'><h2>انتبه</h2>{li(r['warnings'])}</section>")

    # the product
    photo = f"<img class='photo' src='{e(p.get('photo'))}' alt=''>" if p.get("photo") else ""
    prod_rows = [("ما هو", p.get("what")), ("المشكلة التي يحلّها", p.get("problem")),
                 ("المكوّنات", "، ".join(p.get("ingredients") or [])), ("ما يقوله المنتج عن نفسه", "، ".join(p.get("claims") or [])),
                 ("التنبيه في صفحة البيع", p.get("disclaimer")),
                 ("سطر في العبوة ما ينقرأ في إعلان", p.get("pack_claim") and f"«{p['pack_claim']}»: نصوّر العبوة من "
                  "زاوية أو من بعيد عشان ما ينقرأ، بدون تمويه"), ("ملاحظات", p.get("notes"))]
    rows = "".join(f"<div class='row'><b>{k}</b><span>{e(v)}</span></div>" for k, v in prod_rows if v)
    parts.append(f"<section><h2>المنتج</h2><div class='product'>{photo}<div>{rows}</div></div></section>")

    # intake
    q_rows = [("السوق", f"{country(market)}" + (f" · اللهجة: {i.get('dialect')}" if i.get("dialect") else "")),
              ("السعر والعرض", i.get("price_offer") or "لم يُذكر"),
              ("أقصى تكلفة للطلب الواحد", str(i["cpa_target"]) if i.get("cpa_target") else "لم يُذكر"),
              ("الإثبات الاجتماعي", i.get("proof") or "لم يُذكر")]
    qa = "".join(f"<div class='qa'><b>{e(q.get('q'))}</b><span>{e(q.get('a') or 'لم يُجب (اختياري)')}</span></div>"
                 for q in i.get("questions", []))
    parts.append("<section><h2>أسئلة البداية</h2>" + "".join(
        f"<div class='row'><b>{e(k)}</b><span>{e(v)}</span></div>" for k, v in q_rows) + qa + "</section>")

    # local market
    if not ads:
        parts.append(f"<section class='alert'><h2>المنافسون والأسواق الأكبر</h2><p>{PENDING}</p></section>")
    if local:
        parts.append(f"<section><h2>المنافسون في {e(country(market))}</h2><p class='muted'>من الأقدم تشغيلاً إلى الأحدث. "
                     f"الإعلان الشغّال من {WINNER_DAYS} يوماً أو أكثر، أو بعدة نسخ، غالباً يجيب مبيعات.</p>"
                     + "".join(ad_card(a, today) for a in local) + "</section>")
    if own:
        parts.append("<section><h2>إعلاناتك الشغّالة</h2><p class='muted'>إعلاناتك أنت، لقيناها في نفس البحث.</p>"
                     + "".join(ad_card(a, today) for a in own) + "</section>")

    # bigger markets
    for m in r.get("markets", []):
        body = para(m.get("summary"))
        if m.get("personas"):
            body += "<h3>من يشتري</h3>" + li(m["personas"])
        if m.get("angles"):
            body += "<h3>الزوايا</h3>" + li(m["angles"])
        if m.get("problem_words"):
            body += "<h3>كيف يتكلمون عن المشكلة</h3>" + li(m["problem_words"])
        body += "".join(ad_card(by_id[a], today) for a in m.get("ads", []) if a in by_id)
        parts.append(f"<section><h2>السوق الأكبر: {e(m.get('name') or country(m.get('region')))}</h2>{body}</section>")

    # angles and personas
    if r.get("angles"):
        cards = "".join(f"""<div class="angle"><b>{e(a.get('name'))}</b>{para(a.get('why'))}
<div class="muted">لمن: {e(a.get('for'))}{' · شوهدت في: ' + e('، '.join(a.get('evidence', []))) if a.get('evidence') else ''}</div></div>"""
                        for a in r["angles"])
        parts.append(f"<section><h2>الزوايا المقترحة</h2>{cards}</section>")
    if r.get("personas"):
        cards = "".join(f"""<div class="angle"><b>{e(x.get('name'))}</b>{para(x.get('who'))}
<div class="row"><b>ألمه</b><span>{e(x.get('pain'))}</span></div>{('<div class="row"><b>بكلامه</b><span>' + e(x.get('words')) + '</span></div>') if x.get('words') else ''}</div>"""
                        for x in r["personas"])
        parts.append(f"<section><h2>الجمهور</h2>{cards}</section>")

    # studies
    if r.get("studies"):
        best = r.get("best_fact") or {}
        body = ""
        if best:
            body += f"""<div class="best"><div class="kicker">أقوى معلومة للإعلان</div><b>{e(best.get('fact'))}</b>
{para(best.get('why'))}<div class="muted">{e(best.get('ingredient'))} · PMID {e(best.get('study'))}</div></div>"""
        for st in r["studies"]:
            use, cls = USE.get(st.get("use") or "yes")
            body += f"""<div class="study"><a href="{e(st.get('card'))}"><img src="{e(st.get('card'))}" alt=""></a>
<div><div class="adhead"><b>{e(st.get('ingredient'))}</b> <span class="chip {cls}">{use}</span></div>
<p>{e(st.get('result_ar'))}</p><p class="quote" dir="ltr">“{e(st.get('quote'))}”</p>
<div class="muted" dir="ltr">{e(st.get('title'))} · {e(st.get('journal'))} {e(st.get('year'))} · {e(st.get('type'))}</div>
{('<p class="muted">' + e(st.get('strength')) + '</p>') if st.get('strength') else ''}{para(st.get('note'))}
<a class="link" href="{e(st.get('link'))}">الدراسة في PubMed</a></div></div>"""
        parts.append(f"<section><h2>الدراسات</h2><p class='muted'>دراسات حقيقية من PubMed. الصورة هي ملخص الدراسة من "
                     f"سجلّها في PubMed، والجملة المظلّلة هي النتيجة. لا نذكر رقماً أو دراسة غير موجودة هنا.</p>{body}</section>")
    hold = r.get("studies_hold") or {}
    if hold:
        # On hold by the student's decision: listed so nothing found is lost, but without results, so none is used.
        rows = "".join(f"<li>{' · '.join(bidi(x) for x in (st.get('ingredient'), st.get('year'), st.get('type')) if x)}"
                       f" · <a href='{e(st.get('link'))}'>PubMed</a><div class='quote' dir='ltr'>{e(st.get('title'))}"
                       f"</div></li>" for st in hold.get("studies", []))
        parts.append(f"<section class='alert'><h2>الدراسات: موقوفة</h2><p><b>{bidi(hold.get('why'))}</b></p>"
                     f"<p class='muted'>هذي الدراسات اللي لقيناها، بدون نتائجها: ما نستعمل أي وحدة منها الحين.</p>"
                     f"<ul>{rows}</ul></section>")

    # saved footage
    if r.get("media"):
        body = f"<p class='alert-line'>⚠️ {REUSE_WARNING}</p>"
        for m in r["media"]:
            post = poster(folder, m)
            ad = by_id.get(m.get("from_ad"), {})
            body += f"""<div class="clip"><video controls preload="none" src="{e(m.get('reuse'))}" poster="{e(post)}"></video>
<div><div class="adhead"><b>{e(KINDS.get(m.get('kind'), ''))}</b> <span class="muted">من إعلان {e(ad.get('advertiser') or m.get('from_ad'))}</span></div>
<div class="row"><b>نستخدمها في</b><span>{e(m.get('use'))}</span></div>
<div class="row"><b>ما أزلناه</b><span>{e(m.get('removed'))}</span></div>{pack_line(m, p)}</div></div>"""
        parts.append(f"<section><h2>لقطات محفوظة لإعادة الاستخدام</h2>{body}</section>")

    # sources
    if r.get("searches"):
        rows = "".join(f"<li>{bidi(WHERE.get(s.get('where'), s.get('where')))} · {e(country(s.get('country')))} · "
                       f"«{bidi(s.get('query'))}» · {e(s.get('results'))} نتيجة · "
                       f"<a href='{e(s.get('url'))}'>الرابط</a></li>" for s in r["searches"])
        parts.append(f"<section><h2>عمليات البحث ({len(r['searches'])} من {MAX_SEARCHES})</h2><ul>{rows}</ul>"
                     f"<p class='muted'>{len(ads)} إعلاناً من {MAX_ADS} كحدّ أقصى.</p></section>")
    return PAGE.replace("{{TITLE}}", e(f"تقرير البحث · {p.get('name', '')}")).replace("{{BODY}}", "\n".join(parts))


PAGE = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{{TITLE}}</title><style>
:root{--ink:#17202a;--muted:#5f6b76;--line:#e3e6ea;--bg:#f6f7f9;--accent:#0f6b5c;--warn:#a15c00;--no:#a23b3b}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.75 "Thmanyah Sans","IBM Plex Sans Arabic","Segoe UI",Tahoma,sans-serif}
main{max-width:940px;margin:0 auto;padding:28px 18px 60px}
header{padding:8px 0 14px}
h1{font-size:34px;line-height:1.3;margin:4px 0}
h2{font-size:23px;margin:0 0 12px}
h3{font-size:18px;margin:14px 0 4px}
section{background:#fff;border:1px solid var(--line);border-radius:14px;padding:20px 22px;margin:16px 0}
p{margin:6px 0}
ul{margin:6px 0;padding-inline-start:22px}
.kicker{color:var(--accent);font-size:14px;font-weight:700;letter-spacing:.2px}
.muted{color:var(--muted);font-size:15px}
.approve{background:#e8f4f1;border-radius:10px;padding:10px 14px;margin-top:12px}
.alert{border-color:#f0c98a;background:#fffaf0}
.alert-line{background:#fff4e0;border-radius:8px;padding:8px 12px}
.row{display:grid;grid-template-columns:150px 1fr;gap:12px;padding:6px 0;border-bottom:1px dashed var(--line)}
.row:last-child{border-bottom:0}
.qa{padding:8px 0;border-top:1px dashed var(--line)}
.qa b{display:block;font-weight:600}
.qa span{color:var(--muted)}
.nw{white-space:nowrap}
.row b{color:var(--muted);font-weight:600}
.product{display:grid;grid-template-columns:200px 1fr;gap:20px;align-items:start}
.photo{width:200px;border-radius:10px;border:1px solid var(--line)}
.ad,.study,.clip{display:grid;grid-template-columns:170px 1fr;gap:16px;padding:14px 0;border-top:1px solid var(--line)}
.shot,.study img{width:170px;border-radius:8px;border:1px solid var(--line)}
.noshot{display:flex;align-items:center;justify-content:center;width:170px;height:110px;border-radius:8px;
  border:1px dashed #c9ced4;background:#f3f4f6;color:var(--muted);font-size:14px;text-decoration:none}
.flag{border:2px solid #d98b8b;background:#fdf1f1}
.flag h2{color:var(--no)}
.flagad{padding:10px 0;border-top:1px solid #efcaca}
.clip video{width:170px;border-radius:8px;background:#000}
.adhead{margin-bottom:4px}
.chips{margin:4px 0}
.chip{display:inline-block;font-size:13px;border-radius:99px;padding:1px 10px;margin-inline-end:6px;background:#eef0f3}
.chip.ok{background:#dff3ec;color:var(--accent)}
.chip.warn{background:#fff0d6;color:var(--warn)}
.chip.no{background:#f9e0e0;color:var(--no)}
.link{font-size:15px;color:var(--accent)}
.angle{padding:10px 0;border-top:1px solid var(--line)}
.best{background:#e8f4f1;border-radius:12px;padding:14px 16px;margin-bottom:8px}
.quote{font-family:"Segoe UI",Helvetica,Arial,sans-serif;font-size:14px;color:var(--muted);text-align:left}
@media (max-width:640px){.product,.ad,.study,.clip{grid-template-columns:1fr}.row{grid-template-columns:1fr;gap:0}}
</style></head><body><main>
{{BODY}}
</main></body></html>
"""


def main(argv):
    kit.setup()
    ap = argparse.ArgumentParser(description="The research report: check research.json, then build report.html.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("check", "build"):
        s = sub.add_parser(name)
        s.add_argument("--dir", default="launch")
        s.add_argument("--online", action="store_true", help="read each study's abstract again on PubMed")
        if name == "build":
            s.add_argument("--png", action="store_true", help="also save report.png, the whole page as one picture")
    a = ap.parse_args(argv)
    r = load(a.dir)
    bad, notes = check(r, a.dir, a.online)
    for n in notes:
        print(f"⚠️ {n}")
    for b in bad:
        print(f"❌ {b}")
    if bad:
        print(f"\nResult: {len(bad)} problems in {kit.rel(os.path.join(a.dir, 'research.json'))}: fix them first.")
        return 1
    if a.cmd == "check":
        print(f"✅ research.json: {len(r.get('searches', []))} searches, {len(r.get('ads', []))} ads, "
              f"{len(r.get('studies', []))} studies, {len(r.get('media', []))} clips")
        return 0
    out = os.path.join(a.dir, "report.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(build(r, a.dir))
    print(f"✅ {kit.rel(out)}")
    if a.png:
        png = os.path.join(a.dir, "report.png")
        launchlib.snap(out, png, width=980, height=1200, full=True, wait_ms=300)
        print(f"✅ {kit.rel(png)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
