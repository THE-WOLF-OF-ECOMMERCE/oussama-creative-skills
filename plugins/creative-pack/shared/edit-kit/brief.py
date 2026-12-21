#!/usr/bin/env python3
"""The product brief: launch/brief.json in the student's product folder.

launch writes it once the student approves the research report. Every skill reads it before asking anything: an input
the brief holds is taken from it and never asked again, an input it lacks is asked as usual. A folder with no brief
works exactly as before.

  python3 brief.py show --for <skill> [--proposal p3] [--dir .]
        What this skill takes from the brief, the rules the brief sets, and what the skill still asks. With
        --proposal, the angle, audience and idea come from that proposal (launch/proposals.json). No brief: says so,
        exit 0.
  python3 brief.py check [--dir .]
        Checks the brief's fields. Exit 1 on a ❌.

Library: load(folder) -> the brief or None; value(brief, input) -> its answer or ""; pack_angle() -> the prompt line the
plan scripts add to every pack shot when the pack carries a claim line; fact_problems(fact) -> what a hook fact lacks;
targets(brief) -> the numbers /launch iterate reads an ad by, Oussama's defaults with the student's changes.

Hooks (Oussama, 2026-12-21): every hook opens on a shocking fact or a common belief that is wrong, and the fact is true
and sourced. The brief's "hook_facts" holds them, each with its source; a skill writes its hooks from these only.

Skills: cloning, short-podcast, animation, educational-ad, launch. Every field is in launch's
references/brief-json.md. An empty value ("", [], null) means unknown: the skill asks it.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402

BRIEF = os.path.join("launch", "brief.json")
SHOWN = "launch/brief.json"        # printed the same on Windows and a Mac
PROPOSALS = os.path.join("launch", "proposals.json")

# What each skill asks the student, in the order it asks. Only these can come from the brief.
SKILLS = {
    "cloning": ["photo", "facts", "ingredients", "how_to_use", "angle", "market", "offer", "use_for", "disclaimer",
                "proof"],
    "short-podcast": ["facts", "ingredients", "doses", "how_to_use", "angle", "market", "offer", "use_for",
                      "disclaimer", "proof"],
    "animation": ["photo", "facts", "ingredients", "angle", "market", "offer", "disclaimer", "studies", "proof"],
    "educational-ad": ["photo", "facts", "ingredients", "how_to_use", "angle", "market", "offer", "disclaimer",
                       "proof"],
    "launch": ["photo", "market", "offer", "proof"],
}
# Asked by the skill every time: never in a brief.
ALWAYS = {
    "cloning": "the creator video; any competitor footage the student wants in part B",
    "short-podcast": "the avatars; 360p or 720p; whether to show the product",
    "animation": "the characters; the voice; 360p or 720p",
    "educational-ad": "the voice; the music; the audience tag",
    "launch": "the 2 questions for this product",
}
LABELS = {"photo": "product photo", "facts": "product facts", "ingredients": "ingredients", "doses": "doses per serving",
          "how_to_use": "how to use it", "angle": "angle and audience", "market": "market and dialect",
          "offer": "offer", "use_for": "how long to use it", "disclaimer": "landing page disclaimer",
          "proof": "social proof", "studies": "studies"}
REUSERS = {"cloning", "short-podcast", "educational-ad"}   # the formats that can use a reused clip (not animation)
FACT_KINDS = ("belief", "fact")   # a common belief that is wrong ("you think X… but Y"), or a shocking true fact
# How /launch iterate reads an ad's numbers: Oussama's defaults (2026-12-21), each one the student may change in the
# brief's "targets". cpa (the most one order may cost, in the ad account's currency) is the student's own, asked at
# intake: no default.
TARGETS = {"cpa": None, "min_impressions": 2000, "min_results": 10, "hook_rate": 0.25, "hold_rate": 0.10, "ctr": 0.01}


def targets(b):
    """The brief's targets over Oussama's defaults: a key the brief leaves out or null keeps the default."""
    t = dict(TARGETS)
    t.update({k: v for k, v in ((b or {}).get("targets") or {}).items() if k in TARGETS and v is not None})
    return t


def target_problems(t):
    """What is wrong in a brief's "targets": [] when it is fine."""
    bad = [f"targets.{k}: no such target (they are {', '.join(TARGETS)})" for k in t if k not in TARGETS]
    for k, v in t.items():
        if k not in TARGETS or v is None:
            continue
        if not isinstance(v, (int, float)) or isinstance(v, bool) or v <= 0:
            bad.append(f"targets.{k} must be a number above 0 (or null for the default)")
        elif k in ("hook_rate", "hold_rate", "ctr") and v >= 1:
            bad.append(f"targets.{k} is a share: 0.25 for 25%")
        elif k.startswith("min_") and int(v) != v:
            bad.append(f"targets.{k} must be a whole number")
    return bad


def fact_problems(f):
    """What a hook fact lacks before a hook may open on it: [] when it is complete."""
    bad = [k for k in ("id", "truth", "source", "link", "quote", "checked") if not f.get(k)]
    if f.get("kind") not in FACT_KINDS:
        bad.append("kind (belief or fact)")
    if f.get("kind") == "belief" and not f.get("belief"):
        bad.append("belief")
    if f.get("link") and not str(f["link"]).startswith("http"):
        bad.append("link (a web address)")
    return bad


def load(folder="."):
    """The brief as a dict, or None when the folder has none."""
    path = os.path.join(folder, BRIEF)
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


PACK_ANGLE = ("Camera on the pack: it stands at an angle of about 45 degrees to the camera, or far from it, so the small "
              "print on its front can't be read; never a straight-on close-up of its front.")


def pack_angle(folder="."):
    """The prompt line for a pack shot when the brief's pack carries a claim line (pack_claim), else ""."""
    b = load(folder)
    return PACK_ANGLE if b and (b.get("product") or {}).get("pack_claim") else ""


def proposal(folder, pid):
    path = os.path.join(folder, PROPOSALS)
    if not os.path.isfile(path):
        raise SystemExit(f"❌ no {kit.rel(path)}: launch writes the proposals")
    with open(path, encoding="utf-8") as f:
        props = json.load(f).get("proposals", [])
    for p in props:
        if p.get("id") == pid:
            return p
    raise SystemExit(f"❌ no proposal {pid} in {kit.rel(path)} (there are: {', '.join(p.get('id', '?') for p in props)})")


def join(v, sep="، "):
    return sep.join(str(x) for x in v if x) if isinstance(v, list) else str(v or "")


def value(b, key, folder=".", prop=None):
    """The brief's answer for one input, as one line, or "" when the brief doesn't have it."""
    p, m, o = b.get("product") or {}, b.get("market") or {}, b.get("offer") or {}
    if key == "photo":
        photo = p.get("photo") or ""
        return photo if photo and os.path.isfile(os.path.join(folder, photo)) else ""
    if key == "facts":
        return " · ".join(x for x in (p.get("name"), p.get("what"), p.get("for") and f"for: {p['for']}") if x)
    if key == "ingredients":
        return join(p.get("ingredients"))
    if key in ("doses", "how_to_use"):
        return p.get(key) or ""
    if key == "angle":
        if not prop:
            return ""
        return " · ".join(x for x in (prop.get("angle"), prop.get("audience") and f"for: {prop['audience']}",
                                      prop.get("problem") and f"problem: {prop['problem']}") if x)
    if key == "market":
        return " · ".join(x for x in (m.get("country"), m.get("dialect"),
                                      m.get("address") and f"address the buyer as: {m['address']}") if x)
    if key == "offer":
        if not o.get("text"):
            return ""
        return " · ".join(x for x in (o["text"], o.get("cod") and "COD", o.get("guarantee") and
                                      f"guarantee: {o['guarantee']}") if x)
    if key == "use_for":
        return o.get("use_for") or ""
    if key == "disclaimer":
        d = (b.get("disclaimer") or {}).get("on_landing_page")
        if d is True:
            return "on the landing page"
        if d is False:
            return "not on the landing page: it goes in the ad caption"
        return ""
    if key == "proof":
        return join((b.get("proof") or {}).get("use"), " · ")
    if key == "studies":
        st = b.get("studies") or []
        if st:
            return " · ".join(f"{s.get('ingredient')} (PMID {s.get('pmid')})" for s in st)
        if b.get("studies_hold"):
            return f"on hold, no study in the ad: {b['studies_hold']}"
        return ""
    raise KeyError(key)


def show(folder, skill, pid=None):
    b = load(folder)
    if b is None:
        print(f"No {SHOWN} here: ask every input as usual.")
        return 0
    prop = proposal(folder, pid) if pid else None
    p = b.get("product") or {}
    print(f"Brief: {SHOWN} ({b.get('date', '?')}) · «{p.get('name', '')}»"
          + (f" · proposal {pid}: «{prop.get('title', '')}»" if prop else ""))
    if prop and prop.get("skill") != skill:
        print(f"⚠️ proposal {pid} is for {prop.get('skill')}, not {skill}")
    ask = []
    for key in SKILLS[skill]:
        v = value(b, key, folder, prop)
        if v:
            print(f" ✅ {LABELS[key]:<24} {v}")
        else:
            ask.append(key)
    if prop and prop.get("idea"):
        print(f" ✅ {'the idea':<24} {prop['idea']}")
    for n, h in enumerate((prop or {}).get("hooks") or [], 1):
        print(f" ✅ {f'hook {n}':<24} «{h.get('title')}» · {h.get('line')} · image: {h.get('image')}"
              + (f" ({h['reuse']})" if h.get("reuse") else "") + (f" · fact {h['fact']}" if h.get("fact") else ""))
    facts = [f for f in b.get("hook_facts") or [] if not fact_problems(f)]
    if facts:
        print(" Hook facts (every hook opens on one of these; its source goes in the script):")
        for f in facts:
            head = f"«{f['belief']}» → " if f.get("kind") == "belief" else ""
            print(f"   💡 {f['id']}  {head}{f['truth']}  [{f['source']}: {f['link']}]")
    else:
        print(" Hook facts: none in the brief. Find one true, sourced fact or wrong belief before writing a hook "
              "(launch's references/hooks.md); never invent one.")
    rules = []
    if p.get("pack_claim"):
        rules.append(f"the pack line «{p['pack_claim']}» is never readable on screen: show the pack at an angle or "
                     "from a distance, never blurred or covered; check every frame of every pack shot")
    for x in b.get("dont_say") or []:
        rules.append(f"don't say: {x}")
    if p.get("say"):
        rules.append(f"claims the pack and the page make (only these): {join(p['say'], ' · ')}")
    if rules:
        print(" Rules from the brief:")
        for r in rules:
            print(f"   ⛔ {r}")
    reuse = b.get("reuse") or []
    if reuse and skill in REUSERS:
        print(" Clips to reuse (each replaces one Flow clip):")
        for c in reuse:
            print(f"   🎞 {c.get('id')}  {c.get('file')}  {c.get('use', '')}")
    if ask:
        print(" Ask the student (not in the brief): " + ", ".join(LABELS[k] for k in ask))
        if "angle" in ask and b.get("angles"):
            print("   angles to choose from: " + " · ".join(f"{a.get('id')} «{a.get('name')}»" for a in b["angles"]))
    print(f" Always asked here: {ALWAYS[skill]}")
    return 0


def check(folder):
    path = os.path.join(folder, BRIEF)
    b = load(folder)
    if b is None:
        print(f"❌ no {kit.rel(path)}")
        return 1
    bad = []
    if b.get("version") != 1:
        bad.append("version must be 1")
    p = b.get("product") or {}
    if not p.get("name"):
        bad.append("product.name is empty")
    if p.get("photo") and not os.path.isfile(os.path.join(folder, p["photo"])):
        bad.append(f"product.photo: no file {p['photo']} (paths are relative to the product folder)")
    for k in ("ingredients", "say"):
        if not isinstance(p.get(k, []), list):
            bad.append(f"product.{k} must be a list")
    for k in ("dont_say", "angles", "reuse", "studies", "hook_facts"):
        if not isinstance(b.get(k, []), list):
            bad.append(f"{k} must be a list")
    d = (b.get("disclaimer") or {}).get("on_landing_page")
    if d not in (True, False, None):
        bad.append("disclaimer.on_landing_page must be true, false or null (unknown)")
    if not isinstance((b.get("proof") or {}).get("use", []), list):
        bad.append("proof.use must be a list")
    ids = [a.get("id") for a in b.get("angles") or []]
    if len(ids) != len(set(ids)) or not all(ids):
        bad.append("every angle needs its own id")
    for c in b.get("reuse") or []:
        if not c.get("file") or not os.path.isfile(os.path.join(folder, c["file"])):
            bad.append(f"reuse {c.get('id')}: no file {c.get('file')}")
    for s in b.get("studies") or []:
        if not s.get("pmid") or not s.get("link"):
            bad.append(f"study {s.get('ingredient')}: needs pmid and link")
    if not isinstance(b.get("targets", {}), (dict, type(None))):
        bad.append("targets must be an object ({\"cpa\": …})")
    else:
        bad += target_problems(b.get("targets") or {})
    if b.get("studies") and b.get("studies_hold"):
        bad.append("studies and studies_hold together: a study is either usable or on hold")
    fids = [f.get("id") for f in b.get("hook_facts") or []]
    if len(fids) != len(set(fids)):
        bad.append("every hook fact needs its own id")
    for f in b.get("hook_facts") or []:
        miss = fact_problems(f)
        if miss:
            bad.append(f"hook fact {f.get('id') or '?'}: needs {', '.join(miss)}: a hook never opens on an unsourced fact")
    for x in bad:
        print(f"❌ {x}")
    unknown = [LABELS[k] for k in ("doses", "how_to_use", "use_for", "disclaimer", "proof")
               if not value(b, k, folder)]
    if unknown:
        print(f"⚠️ unknown, so the skills ask: {', '.join(unknown)}")
    if not bad and targets(b)["cpa"] is None:
        print("⚠️ targets.cpa (the most one order may cost) is unknown: /launch iterate asks the student")
    if not bad:
        print(f"✅ {kit.rel(path)}: «{p.get('name')}», {len(b.get('angles') or [])} angles, "
              f"{len(b.get('reuse') or [])} clips to reuse")
    return 1 if bad else 0


def main(argv):
    kit.setup()
    ap = argparse.ArgumentParser(description="The product brief every skill reads (launch/brief.json).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show")
    s.add_argument("--for", dest="skill", required=True, choices=sorted(SKILLS))
    s.add_argument("--proposal")
    s.add_argument("--dir", default=".")
    s = sub.add_parser("check")
    s.add_argument("--dir", default=".")
    a = ap.parse_args(argv)
    if a.cmd == "show":
        return show(a.dir, a.skill, a.proposal)
    return check(a.dir)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
