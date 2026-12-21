# Research playbook: where to look, what to keep

Everything here runs in the student's own Chrome, through Claude in Chrome, in a new tab. Load the Chrome tools in one
ToolSearch call and call `tabs_context_mcp` first (the `chrome-browser` skill). Close the tabs you opened at the end.
Checked live on 2026-12-18; sites change, so trust what the page shows over this file.

## The cap and the plan

At most **10 searches and 40 ads per product**, all markets together (approved by Oussama). A search is one keyword
query in one tool and one country; changing a filter on the same results is not a new search. Plan before the first:

| Where | Searches | Ads kept |
|---|---|---|
| The student's country: Ad Library, Creative Center, the spy tool | about 6 | about 25 |
| Bigger markets: US, UK, an EU country | about 4 | about 15 |

Stop a search once it repeats what you have. Fewer, better ads beat 40 average ones.

## Keywords

Three lists, Arabic first at home, English abroad:
1. **The product itself:** its name and brand as printed (finds the same product and its resellers).
2. **The problem, as buyers say it:** the dialect's words, not the medical term.
3. **The main ingredient**, and the category ("drink", "cream", "oil").

Example, «السكر الأمثل», Saudi Arabia: «السكر الأمثل», «مرضى السكر», «السكر التراكمي», «الصمغ العربي»; abroad:
"blood sugar drink", "gum arabic", "acacia fiber".

## Meta Ad Library

`https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=SA&q=<words>&search_type=keyword_unordered&media_type=all`

- No sign-in. Every GCC country is there (SA, AE, KW, QA, OM, BH). If a parameter is ignored, set it in the page.
- Each ad shows its **Library ID**, **"Started running on <date>"**, the platforms, and **"This ad has multiple
  versions"** when it does. The advertiser's page name and the ad text are there; the video plays in the page, and
  its file link is the `src` of the video. Claude in Chrome hides that link's signed part, so Chrome downloads the
  file itself and `media.py collect` moves it into the project (SKILL.md, step 2.5).
- No spend, reach or audience for GCC ads. For ads delivered in the EU the details may show reach by age and gender.
- The Ad Library API covers only EU and UK ads and needs ID verification: not used.

## TikTok Creative Center, Top Ads

`https://ads.tiktok.com/business/creativecenter/inspiration/topads/pc/en?period=30&region=SA`

- Regions in the GCC: **Saudi Arabia (SA) and the UAE (AE) only**. Kuwait, Qatar, Oman, Bahrain: use the nearer
  one and say so in the report. Abroad: US, GB, DE, FR and more.
- Signed out it shows 4 ads, then "Log in to access all Top Ads": the student signs in to TikTok For Business in the
  same Chrome. Never sign in for them.
- Only ads their advertisers allowed to be shown. Each shows likes, CTR as a percentile ("Top 11%"), budget level,
  objective and industry. Filters: Industry, Objective, period (7 / 30 / 180 days), Ad Language, Ad Format, and a
  keyword box.
- Headless Chrome gets an HTTP error here: one more reason research runs in the student's Chrome.

## The spy tool (Minea, WinningHunter, another)

Only when `research.py status` shows one. The student is signed in in their Chrome; use its own country, platform and
date filters. Its searches and ads count in the same cap. Note any number it shows (days running, engagement) in
`metrics`, as the tool shows it.

## Signs that an ad sells

- **Active for 30 days or more.** Advertisers stop ads that lose money.
- **Several versions**, or the same video under several advertisers.
- Creative Center: a high CTR percentile, many likes for its budget level.
- One sign alone is weak; say in `why` which signs the ad has.

## What to write for each ad

The hook is the first spoken words and the first picture (what stops the scroll). The angle is the promise or the
fear behind it. The offer is what the ad says about price, packs and delivery. `why` is your reading of why it
works, in one or two lines. Read only what the page shows: no guessed spend, no guessed results.

The student's own ads turn up in the same searches (their page, or a link to their landing page). Keep them with
`own: true`, and compare what each one claims with the pack and the sales page: a claim they don't support (an
ingredient that isn't on the label, a result the page doesn't state) goes in `unsupported`.

## What not to do

- No headless scraper, no faked browser identity, no way around a CAPTCHA or a sign-in page: the student handles
  those in Chrome, or the search is skipped.
- Nothing that acts on an ad or a page: no likes, comments, follows, reports or messages.
- Don't save more than an ad's own picture or video. Their footage is reused only through `media.py reuse`.
