# brief.json: the product brief every skill reads

`proposals.py brief` drafts `launch/brief.json` from `research.json` once the student approves the report. You fill
what the student confirmed; `brief.py check` says what is wrong. File paths are relative to the **product folder** (the
folder that holds `launch/`), because the format skills run there. Text is in simple Arabic, as the student wrote it or
as the report says it.

**Empty means unknown.** `""`, `[]` and `null` are never a guess: the skill asks the student. Fill a field only from
the research, the report the student approved, or the student's own words.

```json
{
  "version": 1,
  "date": "2026-12-21",
  "from": "launch/research.json",
  "product": {
    "name": "", "brand": "", "photo": "launch/product/product.png",
    "what": "what it is, in plain words", "problem": "the problem it solves, as the buyer feels it",
    "for": "who it is for", "ingredients": ["as printed"],
    "doses": "the amount of each ingredient per serving, from the label or the supplier",
    "how_to_use": "how and when, from the label or the supplier",
    "pack_claim": "a line printed on the pack that no ad can say, word for word",
    "say": ["the claims the pack and the sales page make: the only ones an ad may use"]
  },
  "market": {"country": "SA", "dialect": "سعودية خليجية", "address": "how to address the buyer (gender)"},
  "offer": {"text": "prices and packs", "cod": true, "guarantee": "", "use_for": "how long to use it"},
  "proof": {"use": ["proof the student confirmed, word for word"], "check_first": ["on the page, not confirmed yet"]},
  "disclaimer": {"on_landing_page": true, "text": "the disclaimer as the page says it"},
  "dont_say": ["what no ad says, and until when"],
  "hook_facts": [{"id": "h1", "kind": "belief | fact", "belief": "what most people think (kind belief)",
                  "truth": "what is true, one line", "source": "who says it, year", "link": "https://…",
                  "quote": "the source's own words or numbers", "checked": "date: how it was read"}],
  "targets": {"cpa": null, "min_impressions": 2000, "min_results": 10, "hook_rate": 0.25, "hold_rate": 0.10,
              "ctr": 0.01},
  "angles": [{"id": "a1", "name": "", "for": "who", "why": ""}],
  "personas": [{"name": "", "who": "", "pain": "", "words": ""}],
  "studies": [{"ingredient": "", "pmid": "", "link": "", "result_ar": ""}],
  "studies_hold": "why the studies are on hold, or \"\"",
  "reuse": [{"id": "m03", "file": "launch/media/reuse/m03.mp4", "kind": "problem", "use": ""}]
}
```

- `proof.use` holds only what the student confirmed. What the sales page says but nobody confirmed stays in
  `check_first`, and no skill uses it.
- `disclaimer.on_landing_page`: `true` or `false` once the student answered; `null` while unknown. `false` means the
  disclaimer goes in the ad caption (shared rules).
- `dont_say`: one line per limit the report set (an ingredient the page doesn't list yet, the pack's claim line, a
  usage nobody confirmed, an unconfirmed proof). The skills print each one as a ⛔ rule.
- `hook_facts`: the true, sourced facts and wrong beliefs every hook opens on (`references/hooks.md`). Each one names
  its source, links it and quotes it, as read on the day in `checked`. `brief.py check` refuses one that lacks any of
  them; `proposals.py build` refuses a hook whose `fact` isn't one of them. Empty when drafted: they are found, never
  made up.
- `targets`: how `/launch iterate` reads the ads' numbers (`references/iterate.md`). `cpa` is the student's, from
  intake question 2: the most one order may cost, in the ad account's currency (`null` until the student gives it).
  The others are Oussama's defaults (2026-12-21), which the student may change: compare hooks only after each has
  `min_impressions`; a creative is a winner after `min_results` orders; hook rate (3-second plays ÷ impressions) ≥
  `hook_rate`, hold rate (ThruPlays ÷ 3-second plays) ≥ `hold_rate`, CTR (link clicks ÷ impressions) ≥ `ctr`. A key
  left out or `null` keeps the default; `brief.py check` refuses a share written as a percent (25 for 0.25).
- `studies` holds only the report's usable studies (`use`: yes or careful). When they are on hold, `studies` is empty
  and `studies_hold` says why: the ads sell the mechanism with no study.
- `reuse` lists only the clips whose pack line can't be read (`pack_claim_readable` empty in `research.json`).
  `brief.py show` offers them to cloning, short-podcast and educational-ad (a live-action clip there only opens a hook),
  never to animation.
- `pack_claim`: the plan scripts of cloning, short-podcast and animation add a line to every pack shot's prompt (the
  pack at an angle or from a distance); every frame is still checked by eye.

## Which skill reads what

`brief.py show --for <skill>` prints, for one skill, what comes from the brief (✅), the rules (⛔), the clips to reuse
and what to ask. With `--proposal <id>`, the angle, audience, problem and idea come from that proposal.

| Input | cloning | short-podcast | animation | educational-ad | launch |
|---|---|---|---|---|---|
| product photo | ✅ | | ✅ | ✅ | ✅ |
| product facts, ingredients | ✅ | ✅ | ✅ | ✅ | |
| doses per serving | | ✅ | | | |
| how to use it | ✅ | ✅ | | ✅ | |
| angle and audience (from a proposal) | ✅ | ✅ | ✅ | ✅ | |
| market and dialect, offer, proof | ✅ | ✅ | ✅ | ✅ | ✅ |
| how long to use it | ✅ | ✅ | | | |
| landing page disclaimer | ✅ | ✅ | ✅ | ✅ | |
| studies | | | ✅ | | |

Never in a brief, asked by the skill every time: cloning's creator video; short-podcast's avatars, quality and
whether to show the product; animation's characters, voice and quality; educational-ad's voice, music and audience
tag; launch's 2 questions for the product.
