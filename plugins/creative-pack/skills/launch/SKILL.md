---
name: launch
description: Launch a product from one photo - the orchestrator. Before anything is made it researches: the student's GCC market first, in Meta Ad Library and TikTok Creative Center through Claude in Chrome (plus the student's spy tool), then the bigger markets (US, UK, EU), real PubMed studies on the ingredients with an image of each abstract, and competitor footage transformed for reuse; then an Arabic report the student approves; then the product brief every skill reads, and 7-8 ad proposals priced in Flow credits. Then production with the pack's other skills, and iterations on the winning hook from the student's Ads Manager numbers (/launch iterate). Health and cosmetic products, GCC, Facebook and TikTok. Use when the student sends one product photo and wants ads, or says "launch", "research this product", «لانش», «أطلق المنتج», «ابحث لي عن المنتج», «وش يشتغل في السوق», «حلّل المنافسين». Not for one video in a format already chosen: use that format's skill.
---

# Launch: one product photo → research → report → (brief, proposals, production, iterations)

The student gives one product photo. Before a single credit is spent, launch finds out who already sells this kind
of product in the student's market, which ads have run for months, which angles and hooks they use, what the bigger
markets say about the problem, and which ingredient has a real study behind it. Then it shows the student one
report, in Arabic, to approve. It calls the pack's other skills for production; it never replaces them.

```
0. SETUP      doctor.py --for launch: the spy tool, Claude in Chrome
1. INTAKE     the photo → research.py init → the product read from the photo → 5 questions (3 always, 2 for it)
2. RESEARCH   local market (Ad Library, Creative Center, spy tool) → bigger markets → studies → footage to reuse
3. REPORT     report.py build → the student reads it and approves             ← STOP: nothing is made before this
4. BRIEF      proposals.py brief → launch/brief.json, what the student confirmed → brief.py check
5. PROPOSALS  7-8 ideas → proposals.py build: the credits of each and in total  ← STOP: the student picks
6-8. PRODUCE  the picked proposal's skill makes it with its 3 hooks, one video at a time  ← STOP after the first
9. ITERATE    /launch iterate: each hook's numbers → iterate.py diagnose (targets, weak step) → 2-3 new creatives
              → iterate.py build                                             ← STOP
```

**Producing (6-8):** run the picked proposal's skill (`cloning`, `short-podcast`, `animation`, `educational-ad`): it
reads the brief and the proposal (`brief.py show --for <skill> --proposal <id>`) and asks only what's missing. The
first video goes to the student before the rest (shared rules).

**Shared rules first:** read `${CLAUDE_PLUGIN_ROOT}/shared/creative-rules.md` before step 1. It covers tools,
dialect, voice-over, ad structure, real proof and compliance. This file adds research. Two of its rules matter most
here: never invent a study, a number or a review, and never work around a bot check.

## When to use

- The student has a product (one photo) and wants ads, but no angle, no script and no format yet.
- The student asks what is working for this product, or in their market, before making anything.
- Not for: one video in a format the student already chose → that format's skill directly. Setup → `creative-setup`.

## Required inputs

| Input | Needed | Notes |
|---|---|---|
| Product photo | Required | One clear photo (the pack, or a page of the landing page). Any format: `init` makes a PNG copy |
| Market | Required, question 1 | A GCC country: Saudi Arabia, UAE, Kuwait, Qatar, Oman, Bahrain. Sets the research country and the dialect |
| Price and offer | Asked, question 2 | Price, packs, free delivery, COD. Not given → the report says «لم يُذكر» |
| CPA target | Asked, question 2 | The most one order may cost in ads (`intake.cpa_target` → the brief's `targets.cpa`). Not given → `/launch iterate` asks again; never guessed |
| Social proof | Asked, question 3 | Orders per month, reviews, screenshots: only what the student gives |
| 2 questions for this product | Asked, optional | Chosen from the photo: `references/intake.md` |

The five questions go in one message, in simple Arabic (`references/intake.md`). The student may skip the last two.
Don't wait for the price or the proof to start the research: the report shows what is missing.

**A brief already there** (a second launch of the same product, a new market): run
`python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/brief.py" show --for launch` first. What it marks ✅ isn't asked again:
leave those questions out of the message.

## Process

### 0. Check the setup

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/creative-setup/scripts/doctor.py" --for launch
```

A ❌ stops here: send the student to `/creative-pack:creative-setup`. Then look for the Chrome tools: load them in one
ToolSearch call (the `chrome-browser` skill's list) and call `tabs_context_mcp`. No Chrome tools in this session →
tell the student in one line: «اكتب /chrome وفعّله، ثم افتح محادثة جديدة» (VS Code: `/chrome` → "Enabled by default";
or `@browser` in the message). Steps 1, 2.4 and 3 work without Chrome; 2.2, 2.3 and 2.5 don't. Never replace Chrome
with a headless scraper: Creative Center and PubMed block headless Chrome, and getting around a block is working
around a bot check. Research reads pages the way the student would, in their own browser.

The spy tool: `doctor.py` shows it. "Not asked yet" → ask once, «عندك أداة تجسس على الإعلانات، مثل Minea أو
WinningHunter؟», and save the answer: `research.py spy <minea|winninghunter|name|none>`.

### 1. Intake

In the student's project folder:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/research.py" init "<the photo>"
```

It makes `launch/` (`research.json`, `product/`, `shots/`, `studies/`, `media/raw/`, `media/reuse/`,
`media/sheets/`), copies the photo (the original stays where it is) and adds a PNG copy. Look at the photo and fill
`product` in `launch/research.json`: name, brand, what it is, the problem it solves, the ingredients and the claims
exactly as printed, the disclaimer if one shows. A line on the pack that no ad can say (a cure, a lab result, a speed)
goes word for word into `pack_claim`: no frame of any ad may show it readable (shared rules). Read the pack's notes on this product if
`${CLAUDE_PLUGIN_ROOT}/skills/*/references/products/` has them. Then ask the 5 questions and fill `intake`.

### 2. Research

The cap, for every product: **at most 10 searches and 40 ads, all markets together**. Plan them before the first
search (`references/research-playbook.md`: about 6 searches and 25 ads at home, 4 and 15 abroad). Every search goes
into `searches`, every ad kept into `ads` (`references/research-json.md` has every field). `research.py status` counts
them.

**2.1 The product.** Already read from the photo in step 1. Add what the research shows it really is (a fibre drink,
a cream, an oil), in plain words.

**2.2 The local market first.** In the student's country, in their own Chrome, in a new tab:
- Meta Ad Library: no sign-in. The country, "All ads", active ads, one keyword search at a time, Arabic first.
- TikTok Creative Center, Top Ads: Saudi Arabia and the UAE only (for the other GCC countries use the nearest of the
  two, and say so). The student must be signed in to TikTok For Business, or it shows 4 ads.
- The spy tool, when the student has one: its own filters for the country.

For each ad worth keeping: the advertiser, the link, the date it started, how many versions, the format, the hook
(the first words and the first picture), the angle, the offer, and why it seems to work. Running 30 days or more, or
several versions, is the best sign that it sells. `same_product: true` when it is the student's product or the same
kind. Its picture: `media.py fetch` the ad's own image, or `media.py frame` a frame of its saved video, into
`shots/<id>.jpg`. Read only what the page shows: no spend for GCC ads in the Ad Library, no number you can't see.

**The student's own ads.** The same searches find the student's own running ads: an ad from their page, or one that
links to their landing page (when you can't tell, ask). Keep them in `ads` with `own: true`; they count in the cap.
For every claim one of them makes that the pack and the sales page don't support (an ingredient that isn't on the
label, a result or a number the page doesn't state), add an entry to its `unsupported`: the claim as the ad says it,
and what the pack and the page say instead. The report shows these first, above the summary: the student decides
whether to stop or change that ad, and no new ad is built on the claim.

**2.3 The bigger markets.** US, UK and the EU by default (propose another when it is clearly ahead for this product,
and say why). Same tools, same cap. What to take from them: the creative types that run longest, who the buyer is
(personas), the angles, and the words people use for the problem. One `markets` entry per region.

**2.4 Studies.** For each ingredient on the label, and the problem:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/studies.py" search "<ingredient> <problem in English>" [--strong]
python3 "${CLAUDE_SKILL_DIR}/scripts/studies.py" show <PMID>
python3 "${CLAUDE_SKILL_DIR}/scripts/studies.py" card <PMID> launch/studies/<PMID>.png --mark "<the result sentence>"
```

Read every abstract with `show` before you write a word about it. Humans before animals; meta-analyses and
randomised trials first. `card` draws the abstract from PubMed's own record with the result sentence in yellow
(PubMed blocks headless Chrome, so this isn't a screenshot of its page). `--mark` copies the words exactly; a ⚠️ means
they aren't in the abstract. In `studies`: `quote` is the exact English sentence, `result_ar` says it in simple
Arabic with only the abstract's own numbers, `use` is `yes`, `careful` or `no`, and `note` says why. Keep the
studies that go against the ingredient too: the student decides with the whole picture. Then `best_fact`: the
ingredient and the fact that add the most perceived value, with its PMID and why.

**Studies on hold.** A study's result belongs to its dose (20-40 g of gum arabic a day, 500 mg of an extract). When
the amount of each ingredient per serving is unknown and the student puts the studies on hold, move them whole into
`studies_hold` with the reason in `why`, empty `studies` and `best_fact`, and sell the mechanism without a study. The
report lists them without their results. When the amounts arrive, compare each study's dose with one serving, bring
back the ones that match into `studies`, and search the ingredients that had none.

**2.5 Footage to reuse.** Reuse is the default: it saves Flow credits. Save what is useful: hooks to adapt, clips of
the problem, footage of the same product.

**Getting the videos: Chrome downloads them.** Claude in Chrome hides the signed part of an ad's video link (it reads
`[BLOCKED: …]`), and Meta's and TikTok's video links don't work without it, so `media.py fetch` can't use them. Never
try to get the link past that filter. Chrome saves the file itself instead, and the link never leaves the page:

1. Choose the ads worth reusing. For each one, open it in your tab and **click its video to play it** (Creative
   Center loads the video only then). Read its size in the page:
   `const v = document.querySelector('video'); const h = await fetch(v.currentSrc, {method: 'HEAD'});
   [h.headers.get('content-type'), (h.headers.get('content-length') / 1e6).toFixed(1) + ' MB']`
2. Ask the student **once**, for the whole batch: each file (`launch-<id>.mp4`), its source (Meta's or TikTok's
   video server) and its size, then the total. For example: «أحمّل فيديوهات هالإعلانات من Chrome في مجلد التنزيلات؟
   launch-sa-01.mp4 (1.6 MB من فيسبوك)، launch-us-02.mp4 (4.5 MB من تيك توك)… المجموع 6.1 MB. بعدها أنقلها لمجلد
   launch بنفسي.» Nothing is downloaded without a yes.
3. After the yes, in each ad's page, right after a click on its video:
   `const v = document.querySelector('video'); const b = await (await fetch(v.currentSrc)).blob();
   const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'launch-<id>.mp4'; a.click();`
   The click matters: Chrome blocks a second automatic download in a tab unless the page was just clicked (tested
   2026-12-20: every download after a click arrived, two without one didn't). If a file still doesn't arrive,
   Chrome shows a blocked-download icon in the address bar: the student allows it, and you run step 3 again.
4. Move them into the project and check them; no student step:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/media.py" collect sa-01 us-02 …          # Downloads → launch/media/raw/<id>.mp4
python3 "${CLAUDE_SKILL_DIR}/scripts/media.py" sheet launch/media/raw/<id>.mp4 launch/media/sheets/<id>-sheet.jpg
python3 "${CLAUDE_SKILL_DIR}/scripts/media.py" reuse launch/media/raw/<id>.mp4 launch/media/reuse/<id>.mp4 \
    --from 2.0 --to 5.5 --keep 0.05,0.12,0.9,0.7 --cover 0.6,0.02,0.35,0.08
```

`collect` looks in the Downloads folder (`--downloads <folder>` when Chrome saves elsewhere), takes Chrome's newest
copy when there are several (`launch-sa-01 (1).mp4`), and leaves a file that isn't a video where it is.
`media.py fetch <link> <out>` stays for a link Chrome doesn't hide. Close your tab at the end.

Look at the sheet and find every logo, brand name, @handle, watermark, phone number, price and line of their text;
`--keep` crops them out, `--cover` blurs the ones inside the kept part. Every copy is cropped, sped up and regraded,
with no sound by default. Never use their voice or their music. In `media`, `removed` says what was taken out and
how. The report shows the student one line: «اللقطات المأخوذة من إعلانات منافسين قد يُرفض الإعلان بسببها. إذا رُفض، نعيد صنع اللقطة في Flow.»

**The pack's claim line.** When the product has a `pack_claim`, look at every frame of every reused clip at full size
(a frame every 0.5 s, the pack cropped 1:1), and write in the clip's `pack_claim_readable` the seconds where the line
can be read: `"0.0–3.3"`, or `""` when it can't or no pack is in it. Never blur or cover it. A clip where it reads
isn't used as it is: the report flags it, and proposals.py doesn't count it; recut it without the pack, or let Flow
remake the shot with the pack at an angle.

### 3. The report, and the stop

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/report.py" build --online --png
```

It checks `research.json` first (the cap, every link, every study's card, every quote against its abstract on
PubMed, every reused clip) and writes nothing while a ❌ is left. Then `launch/report.html` (opens in any browser and
plays the clips) and `launch/report.png` (the whole page as one picture). The student's own ads with an `unsupported`
claim open the report, in red; their other ads get a section of their own, apart from the competitors. Fill
`summary` (4-6 lines: what sells, the best angle, the best fact, what's missing) and `warnings` (a claim the label
can't support, a study that goes against an ingredient, anything the student must decide) before building.

Send the student the path and the summary, and stop:
> «التقرير جاهز: `launch/report.html`. اقرأه، وإذا وافقت عليه نكمل. ما نصنع أي فيديو قبل موافقتك.»

### 4. The brief

After the student approves the report:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/proposals.py" brief
```

It drafts `launch/brief.json` from `research.json`: the product, the market, the offer, the angles and personas, the
usable studies (or why they are on hold) and the reused clips whose pack line can't be read. What the research doesn't
know stays empty, and every skill asks it. Fill only what the student said or the report confirmed
(`references/brief-json.md`): who the product is for, the guarantee, the proof the student confirmed, whether the
landing page carries the disclaimer, and `dont_say`: every warning of the report that limits what an ad says (an
ingredient the page doesn't list, the pack's claim line, a usage nobody confirmed). Never fill a dose or a usage from a
competitor's page.

**Hook facts.** Every hook opens on a shocking fact or a common belief that is wrong, true and sourced
(`references/hooks.md`). Find 5-8 for the product's problem and market, read each at its source (the PubMed record, the
paper's table, the health body's page), and write them in `hook_facts` with the source, link, its own words and how it
was read. A belief the market holds comes from the research or the student; never invent a myth, a fact or a number. A
page you couldn't read keeps its fact out of `hook_facts` (list it for the student to confirm). Then:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/brief.py" check
```

From now on every skill reads the brief first and never asks again what it holds; without one they ask as before.

### 5. Proposals and credits

Write 7-8 proposals in `launch/proposals.json` (`references/proposals.md`). Each one is a format skill, the general
idea, its 3 hooks (each a new image, opening line and hook title on the same body, and the `fact` from `hook_facts` it
opens on, so each hook shows its source), the audience and the problem, the
angle (from the brief), why this angle (with the ads behind it), the reused clips it uses, and what's missing before
production. Spread them over the report's angles, personas and the four formats, and add no claim the brief doesn't
carry. An idea that only changes another one's opening is one of its hooks, not a proposal. A short podcast is one
expert talking to the camera, never a host and a guest. Then:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/proposals.py" build --png
```

It refuses cure wording, the pack's claim line, an ad or clip that isn't in `research.json`, a clip whose pack line
reads, a reused clip in animation, a proposal without 3 hooks, a hook with no sourced fact, a second person in a
short podcast, and two proposals with the same format and angle. It prices every proposal with its 3 hooks at 360p and 720p, with 6 s and 8 s clips,
minus the Flow clips the reused ones replace, prints the table and writes `launch/proposals.html`. The
clip counts come from each format's real runs (`references/proposals.md`); set `clips` in a proposal whose plan
differs. Read the Flow balance (`flow_status`: `credits_remaining`, `plan`) and put it beside the totals: when the
picks would cost more than the balance, say so before they pick (a free plan also caps its images). Send the student
the table, the balance and the path, and stop:
> «المقترحات جاهزة: `launch/proposals.html`. اختر الأفكار اللي تبيها، وما نصرف ولا كريدت قبل ما توافق على العدد والتكلفة.»

### 9. Iterate on the winner (`/launch iterate`)

When a produced video has run with its 3 hooks, ask the student for each hook's columns from Ads Manager, over the
same dates, and write them in `launch/kpis.json` (`references/iterate.md`: the column names). Never fill a number
yourself. If the brief has no `targets.cpa`, ask the student now for the most one order may cost and write it there.
Then:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/iterate.py" diagnose
```

It reads every hook against the brief's `targets` (Oussama's defaults, 2026-12-21: compare only after 2,000
impressions per hook; a winner after 10 orders; hook rate ≥ 25%, hold rate ≥ 10%, CTR ≥ 1%; the student's CPA). Exit
3 with a hook under 2,000 impressions: tell the student to keep the ads running, and stop. Otherwise it works out each
hook's rates and CPA, names the winner (the lowest CPA), why it won, where it trails, where each hook misses a target,
and the winner's weak step with Oussama's fix: hook rate → new hooks on the same video; hold rate → tighten and speed
up what comes right after the hook; CTR → stronger proof, offer and CTA; orders after the click → the landing page or
the offer: tell the student so, and make no creative for it. With fewer than 10 orders there is no winner yet: say
so, and build nothing.

Then write `launch/next.json`: `hooks` (new hooks on the winning body) and `angle` (a whole video on the winning
hook's angle) always, and `fix` (the winner with the fix for its weak step) when that step is the hold rate or the
CTR. Each has 3 hooks on sourced facts; a fix keeps the winning hook word for word as hook 1. Then:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/iterate.py" build --png
```

Send the student `launch/iterate.html` (the numbers against the targets, the diagnosis, the new creatives and their
credits) and stop: they pick before anything is made.

## Output

- `launch/research.json`: everything found, the one source for later phases.
- `launch/report.html` and `launch/report.png`: the report in Arabic, right to left.
- `launch/shots/`, `launch/studies/`, `launch/media/reuse/`: ad pictures, abstract cards, reusable clips.
- `launch/brief.json`: the product brief every skill reads.
- `launch/proposals.json`, `launch/proposals.html` (and `.png`): the 7-8 proposals with their credits.
- `launch/kpis.json`, `launch/iterate.json`, `launch/next.json`, `launch/iterate.html` (and `.png`): the numbers of
  one video's hooks, the diagnosis and the 2-3 new creatives.

## Quality checklist

- [ ] The 5 questions were asked in one message; skipped answers show as «لم يُذكر» / «لم يُجب»
- [ ] Local market first; at most 10 searches and 40 ads; every ad has its link and start date
- [ ] Every study was read with `show`; every number in the report is in its abstract; `report.py build --online`
      found every quote
- [ ] Studies against an ingredient are in the report, marked `no`
- [ ] Every reused clip: logos, names, handles, prices and their text gone, cropped, sped up, regraded, no voice
- [ ] Claims the label doesn't carry (an ingredient that isn't on it) are in `warnings`
- [ ] The student's own running ads are `own: true`; every claim in them that the pack and the page don't support is
      in `unsupported`, so the report opens with it
- [ ] The pack's claim line (`pack_claim`), if any, was checked in every frame of every reused clip; no blur
- [ ] The brief holds only what the research found or the student confirmed; unknowns stay empty; `brief.py check` passes
- [ ] Every hook opens on a `hook_facts` entry: a shocking fact or a common wrong belief, read at its source, never invented
- [ ] 7-8 proposals over the angles, personas and formats, each with 3 hooks, its why and its ads; no proposal is only
      another one's hook; short podcasts are one expert; `proposals.py build` passed
- [ ] No Flow credits spent; the student approved the report, then picked proposals, before anything was produced
- [ ] Iterate: every number is the student's own from Ads Manager; each hook has 2,000 impressions and the winner 10 orders (or the student's targets); the weak step's fix is Oussama's (a weak order rate → the landing page or offer, no creative); the creatives are priced, and nothing is made before the student picks

## References

| File | What it holds |
|---|---|
| `references/intake.md` | The 5 questions in Arabic, and how to choose the 2 for each product |
| `references/research-playbook.md` | Ad Library, Creative Center and spy-tool searches: links, filters, limits, signs of a winner, the cap |
| `references/research-json.md` | Every field of `research.json` |
| `references/brief-json.md` | Every field of `brief.json`, and which skill reads which |
| `references/proposals.md` | `proposals.json`, how to spread the ideas, and the credit counts behind the prices |
| `references/iterate.md` | `kpis.json` (Ads Manager's columns), the targets, how the diagnosis reads them, the fix for each weak step, and the kinds of new creative |
| `references/hooks.md` | The hook rule (a shocking fact or a common wrong belief, true and sourced), how to find them, and «السكر الأمثل»'s, each with its source |

## Gotchas

- **Headless Chrome is blocked** by PubMed (403), Europe PMC (a "verify you are human" page) and TikTok Creative
  Center (checked 2026-12-18). Studies come from PubMed's programming interface (`studies.py`); ads are read in the
  student's Chrome. A sign-in page or a CAPTCHA in Chrome: the student handles it; never get around it.
- **Creative Center regions:** only Saudi Arabia and the UAE in the GCC (checked 2026-12-18), and only ads their
  advertisers allowed. Signed out it shows 4 ads.
- **The Ad Library shows no spend or reach for GCC ads.** "Started running on" and "multiple versions" are the
  signals. Its API covers only EU and UK ads (and needs ID verification): not used.
- **Claude in Chrome hides signed links** (`[BLOCKED: Cookie/query string data]`, checked 2026-12-20): an ad's video
  link reaches Claude without the part that makes it work. Chrome downloads the file instead (step 2.5), after one
  yes from the student for the batch. The links also expire: download a video right after opening its ad.
- **Chrome blocks a second automatic download in a tab** unless the page was just clicked: click the ad's video before
  each download. Never change that Chrome setting for the student.
- **An ingredient the ads want but the label lacks:** the report flags it, and no ad leads with it until it is on the
  pack and the landing page. Ask before flagging: one photo isn't the whole label. Real case, «السكر الأمثل»: the
  photo showed no berberine, and the product has it (Oussama, 2026-12-20).
- **A claim line on the pack itself** («…لتقليل سكر الدم التراكمي في وقت قياسي» on «السكر الأمثل», 2026-12-21): it
  read in every frame of both reused clips that showed the pack close (m01, m02), so neither is used as it is. That
  pack isn't the one customers receive: theirs is the sales page's, without the line (Oussama, 2026-12-21). Ask which
  pack ships whenever footage and the sales page show two designs.
- **The study's dose is not the product's dose.** Say what the study gave (20-40 g a day…), and never say the
  product itself was tested.
