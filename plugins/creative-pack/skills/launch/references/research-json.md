# research.json: every field

`research.py init` writes the empty file; you fill it as you go; `report.py check` says what is wrong. File paths are
relative to the `launch/` folder (`studies/42571068.png`). Text the student reads is in simple Arabic; quotes from
studies stay in English, exactly as in the abstract.

```json
{
  "version": 1,
  "date": "2026-12-18",
  "product": {
    "photo": "product/product.png",
    "name": "", "brand": "",
    "what": "what it is, in plain words",
    "problem": "the problem it solves, as the buyer feels it",
    "ingredients": ["as printed"], "claims": ["as printed"],
    "disclaimer": "the disclaimer, if the photo or the landing page shows one",
    "pack_claim": "a line printed on the pack that no ad can say, word for word (or \"\")",
    "notes": "anything the photo shows that matters (a missing ingredient, made in…)"
  },
  "intake": {
    "market": "SA", "dialect": "سعودية خليجية",
    "price_offer": "", "cpa_target": null, "proof": "only what the student gave, and where it came from",
    "questions": [{"q": "question 4", "a": ""}, {"q": "question 5", "a": ""}]
  },
  "searches": [
    {"where": "meta | tiktok | spy", "country": "SA", "query": "", "url": "", "results": 0, "date": "2026-12-18"}
  ],
  "ads": [
    {"id": "sa-01", "where": "meta | tiktok | spy", "country": "SA", "advertiser": "", "url": "",
     "started": "2026-10-01", "versions": 1,
     "format": "ugc | podcast | animation | educational | doctor | testimonial | static | slideshow | other",
     "hook": "", "angle": "", "offer": "", "why": "", "metrics": "only numbers the page shows",
     "same_product": false, "shot": "shots/sa-01.jpg",
     "own": false, "unsupported": [{"claim": "as the ad says it", "why": "what the pack and the sales page say"}]}
  ],
  "markets": [
    {"region": "US", "name": "أمريكا", "summary": "", "personas": [""], "angles": [""], "problem_words": [""],
     "ads": ["us-01"]}
  ],
  "angles": [{"name": "", "for": "who", "why": "", "evidence": ["sa-01", "42571068"]}],
  "personas": [{"name": "", "who": "", "pain": "", "words": "how they say it"}],
  "studies": [
    {"ingredient": "", "pmid": "", "title": "", "journal": "", "year": "", "type": "meta-analysis | RCT | …",
     "link": "https://pubmed.ncbi.nlm.nih.gov/<pmid>/", "card": "studies/<pmid>.png",
     "quote": "the exact sentence of the result, in English",
     "result_ar": "the result in simple Arabic, with only the abstract's own numbers",
     "strength": "", "use": "yes | careful | no", "note": "why, and what not to say"}
  ],
  "best_fact": {"ingredient": "", "fact": "", "study": "<pmid>", "why": ""},
  "studies_hold": {"why": "why they are on hold, and what brings them back", "studies": ["whole entries, as in studies"]},
  "media": [
    {"id": "m01", "from_ad": "sa-01", "kind": "hook | problem | product | broll",
     "raw": "media/raw/sa-01.mp4", "reuse": "media/reuse/m01.mp4",
     "use": "where it could go in our ad", "removed": "what was cropped or blurred, and how",
     "pack_claim_readable": "0.0–3.3, the seconds where the pack's claim line reads; \"\" when it doesn't"}
  ],
  "warnings": ["what the student must know or decide"],
  "summary": ["4-6 lines: what sells, the best angle, the best fact, what is missing"]
}
```

- `ads[].started` is the Ad Library's "Started running on" date (YYYY-MM-DD). The report counts the days from
  `date` and marks 30 or more.
- `ads[].shot` is optional: with no picture (the file link expired, a text-only ad) the report shows a «بدون صورة»
  tile that links to the ad.
- `ads[].own` is true for the student's own ads (their page, or a link to their landing page). `unsupported` only on
  those: one entry per claim the pack and the sales page don't support. The report opens with them.
- `studies_hold` keeps the studies the student put on hold (the amount per serving is unknown), whole, so they can come
  back: the report shows `why` and one line per study, without its result. `studies` and `best_fact` stay empty.
- `media[].raw` is the downloaded ad video: `media.py collect <id>` puts Chrome's `launch-<id>.mp4` there.
- `product.pack_claim` is a line on the pack itself that no ad can say (a cure, a lab result, a speed). When it is set,
  every `media` entry needs `pack_claim_readable`, checked frame by frame; a clip where the line reads is flagged in the
  report and never counted by the proposals. No blur: the pack is filmed at an angle or from a distance instead.
- `markets[].ads` and `media[].from_ad` name ads by `id`. `best_fact.study` names one of the `studies`.
- The report shows an empty section as missing, never as zero: no ads yet means "not researched yet".
- Phase 2 builds the product brief from this file (`proposals.py brief`): keep it complete and true, not short.
