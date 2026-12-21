#!/usr/bin/env python3
"""studies.py: real studies on PubMed for an ingredient and the viewer's problem, and an image of each abstract.

  python3 studies.py search "<ingredient> <problem>" [--n 10] [--strong]
        PubMed's search, through NCBI's free E-utilities (no key, no login). One line per study: PMID, year, type,
        journal, title. --strong keeps meta-analyses, systematic reviews and randomised controlled trials.
  python3 studies.py show <PMID>
        The abstract as PubMed has it (title, journal, year, type, every section), its link and DOI.
  python3 studies.py card <PMID> <out.png> [--mark "<the sentence with the result>"] ...
        The abstract as an image for the report: PubMed's own record (title, journal, year, type, PMID, DOI, the whole
        abstract) with the result sentence highlighted in yellow, and the PubMed link at the bottom. --mark copies the
        words exactly from `show`; it can be given more than once.

PubMed and Europe PMC block headless Chrome (403, a "verify you are human" page), so the card is drawn from PubMed's
official programming interface instead of a screenshot of its page. When Claude in Chrome is connected, Claude can
also screenshot the real page in the student's Chrome; the card stays the copy the report uses.

Use only what the abstract says. A figure, a percentage or a number of studies goes into the report only when the
abstract gives it, word for word. Never write about a study you haven't read with `show`.

NCBI asks for at most 3 requests a second without a key: the script waits between calls.
"""
import argparse
import datetime
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import launchlib  # noqa: E402
import kit  # noqa: E402

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
PUBMED = "https://pubmed.ncbi.nlm.nih.gov/"
STRONG = '(meta-analysis[pt] OR systematic review[pt] OR randomized controlled trial[pt])'
TYPES = [("Meta-Analysis", "meta-analysis"), ("Systematic Review", "systematic review"),
         ("Randomized Controlled Trial", "RCT"), ("Clinical Trial", "clinical trial"), ("Review", "review")]
_last = [0.0]


class StudyError(SystemExit):
    pass


def get(endpoint, **params):
    """One E-utilities call: waits so calls stay under 3 a second, retries twice on a busy answer."""
    params["tool"] = "creative-pack"
    url = EUTILS + endpoint + "?" + urllib.parse.urlencode(params)
    for attempt in range(3):
        wait = 0.4 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": launchlib.UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < 2:
                time.sleep(2 + 2 * attempt)
                continue
            raise StudyError(f"PubMed answered {e.code} for {endpoint}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < 2:
                time.sleep(2)
                continue
            raise StudyError(f"PubMed can't be reached ({getattr(e, 'reason', e)}). Check the internet connection.")


def kind(types, title=""):
    """The strongest study type in PubMed's list, in plain words. A new paper PubMed hasn't tagged yet is read from
    its own title ("a systematic review and meta-analysis of …", "a randomized … trial")."""
    for name, short in TYPES[:3]:
        if name in types:
            return short
    t = title.lower()
    if "meta-analysis" in t or "meta analysis" in t:
        return "meta-analysis"
    if "systematic review" in t:
        return "systematic review"
    if re.search(r"randomi[sz]ed", t) and "trial" in t:
        return "RCT"
    for name, short in TYPES[3:]:
        if name in types:
            return short
    return "study"


# --- parsing (no network: the offline test feeds these saved answers) -------------------------------------------------
def parse_search(text):
    return json.loads(text).get("esearchresult", {}).get("idlist", [])


def parse_summary(text):
    """esummary's JSON → [{pmid, year, type, journal, title}] in PubMed's order."""
    res = json.loads(text).get("result", {})
    out = []
    for pmid in res.get("uids", []):
        d = res.get(pmid, {})
        year = (re.search(r"\d{4}", d.get("pubdate", "")) or [""])[0]
        out.append(dict(pmid=pmid, year=year, type=kind(d.get("pubtype", []), d.get("title", "")),
                        journal=d.get("source", ""), title=d.get("title", "").rstrip(".")))
    return out


def _text(el):
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def parse_abstract(xml_text):
    """efetch's XML for one PMID → {pmid, title, journal, year, type, doi, sections: [(label, text)], link}."""
    root = ET.fromstring(xml_text)
    art = root.find(".//PubmedArticle")
    if art is None:
        raise StudyError("PubMed has no article with this PMID")
    pmid = _text(art.find(".//PMID"))
    a = art.find(".//Article")
    year = _text(a.find(".//JournalIssue/PubDate/Year")) or \
        (re.search(r"\d{4}", _text(a.find(".//JournalIssue/PubDate/MedlineDate"))) or [""])[0]
    types = [_text(t) for t in a.findall(".//PublicationTypeList/PublicationType")]
    doi = next((_text(e) for e in art.findall(".//ArticleIdList/ArticleId") if e.get("IdType") == "doi"), "") or \
        next((_text(e) for e in a.findall(".//ELocationID") if e.get("EIdType") == "doi"), "")
    sections = [(t.get("Label") or "", _text(t)) for t in a.findall(".//Abstract/AbstractText")]
    title = _text(a.find(".//ArticleTitle")).rstrip(".")
    return dict(pmid=pmid, title=title, journal=_text(a.find(".//Journal/Title")), year=year, type=kind(types, title),
                doi=doi, sections=sections, link=f"{PUBMED}{pmid}/")


# --- commands ---------------------------------------------------------------------------------------------------------
def search(query, n, strong):
    term = f"({query}) AND {STRONG}" if strong else query
    ids = parse_search(get("esearch.fcgi", db="pubmed", term=term, retmax=n, retmode="json", sort="relevance"))
    if not ids:
        return []
    return parse_summary(get("esummary.fcgi", db="pubmed", id=",".join(ids), retmode="json"))


def show(pmid):
    return parse_abstract(get("efetch.fcgi", db="pubmed", id=pmid, rettype="abstract", retmode="xml"))


def _pattern(frag):
    words = frag.split()
    return re.compile(r"\s+".join(re.escape(w) for w in words), re.I) if words else None


def card_html(d, marks):
    """The abstract card's page, and for each --mark whether it was found in the abstract."""
    spans = {i: [] for i in range(len(d["sections"]))}
    found = []
    for frag in marks:
        pat, hit = _pattern(frag), False
        for i, (_, text) in enumerate(d["sections"]):
            m = pat.search(text) if pat else None
            if m:
                spans[i].append(m.span())
                hit = True
                break
        found.append(hit)
    parts = []
    for i, (label, text) in enumerate(d["sections"]):
        out, at = [], 0
        for a, b in sorted(spans[i]):
            if a < at:
                continue
            out += [html.escape(text[at:a]), "<mark>", html.escape(text[a:b]), "</mark>"]
            at = b
        out.append(html.escape(text[at:]))
        parts.append("<p>" + (f"<b>{html.escape(label)}:</b> " if label else "") + "".join(out) + "</p>")
    meta = " · ".join(x for x in [d["journal"], d["year"], d["type"], f"PMID {d['pmid']}",
                                  f"doi:{d['doi']}" if d["doi"] else ""] if x)
    today = datetime.date.today().isoformat()
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><style>
body{{margin:0;background:#eef1f5;font-family:"Segoe UI",Helvetica,Arial,sans-serif;color:#1b1b1b}}
.card{{width:920px;margin:24px;background:#fff;border:1px solid #d6dbe3;border-radius:10px;overflow:hidden}}
.top{{background:#20558a;color:#fff;padding:12px 24px;font-size:15px;letter-spacing:.3px}}
.top b{{font-size:17px;margin-right:10px}}
h1{{font-size:24px;line-height:1.3;margin:22px 24px 8px}}
.meta{{color:#5c6670;font-size:14px;margin:0 24px 14px}}
.abs{{margin:0 24px;font-size:16px;line-height:1.55}}
.abs p{{margin:0 0 12px}}
mark{{background:#ffe45c;padding:1px 0}}
.foot{{border-top:1px solid #e3e7ed;margin-top:10px;padding:12px 24px;font-size:13px;color:#5c6670}}
.foot a{{color:#20558a}}
</style></head><body><div class="card">
<div class="top"><b>PubMed</b> National Library of Medicine · abstract</div>
<h1>{html.escape(d["title"])}</h1><div class="meta">{html.escape(meta)}</div>
<div class="abs">{"".join(parts)}</div>
<div class="foot">{html.escape(d["link"])} · PubMed record, retrieved {today}</div>
</div></body></html>"""
    return page, found


def card(pmid, out, marks):
    """The abstract card as a PNG: PubMed's record, the result sentences in yellow."""
    if not re.fullmatch(r"\d{1,9}", pmid):
        raise StudyError(f"not a PMID: {pmid}")
    d = show(pmid)
    if not d["sections"]:
        raise StudyError(f"PMID {pmid} has no abstract on PubMed: don't use it")
    page, found = card_html(d, marks)
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    tmp = os.path.splitext(os.path.abspath(out))[0] + ".card.html"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(page)
    try:
        launchlib.snap(tmp, out, width=968, height=900, scale=2, selectors=[".card"])
    finally:
        os.remove(tmp)
    return d, found


def main(argv):
    kit.setup()
    ap = argparse.ArgumentParser(description="Real studies on PubMed, and screenshots of their abstracts.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--n", type=int, default=10)
    s.add_argument("--strong", action="store_true", help="meta-analyses, systematic reviews and RCTs only")
    s = sub.add_parser("show")
    s.add_argument("pmid")
    s = sub.add_parser("card")
    s.add_argument("pmid")
    s.add_argument("out")
    s.add_argument("--mark", action="append", default=[])
    a = ap.parse_args(argv)

    if a.cmd == "search":
        rows = search(a.query, max(1, min(a.n, 50)), a.strong)
        if not rows:
            print("No study found. Try other words (the ingredient's English or Latin name, the problem in English).")
            return 1
        for r in rows:
            print(f"{r['pmid']:>9}  {r['year'] or '----'}  {r['type']:<17} {r['journal'][:28]:<28}  {r['title']}")
        print(f"\n{len(rows)} studies. Read each one before you use it: studies.py show <PMID>")
        return 0
    if a.cmd == "show":
        d = show(a.pmid)
        print(f"{d['title']}\n{d['journal']}, {d['year']} · {d['type']} · PMID {d['pmid']}"
              + (f" · doi:{d['doi']}" if d["doi"] else "") + f"\n{d['link']}\n")
        if not d["sections"]:
            print("(PubMed has no abstract for this one: don't use it.)")
            return 1
        for label, text in d["sections"]:
            print((f"{label}: " if label else "") + text + "\n")
        return 0
    d, found = card(a.pmid, a.out, a.mark)
    print(f"✅ {kit.rel(a.out)}: the abstract of PMID {a.pmid} ({d['type']}, {d['year']})")
    for m, ok in zip(a.mark, found):
        print(("   🟨 highlighted: " if ok else "   ⚠️ not in the abstract (copy it exactly from `show`): ") + m[:90])
    return 0 if all(found) else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
