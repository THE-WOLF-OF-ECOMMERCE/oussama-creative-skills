# Test run: a made-up energy product, up to the credit stop

**Made up, for testing only.** «زخم» doesn't exist. Its ingredients, doses and "proof" were invented to test the skill
(2026-12-13), and no clip was made. Never use these numbers or this proof in a real ad: a student's ad uses only the
student's own facts and proof.

## The inputs (as a student would give them)

| Input | Test value |
|---|---|
| Product | «زخم», one sachet: magnesium 150 mg, vitamin B12 25 µg, ginseng 200 mg, CoQ10 100 mg |
| How to use | One sachet in a glass of water with breakfast, at least 4 weeks |
| Angle and audience | People whose energy runs out before the afternoon prayer («للي تخلص طاقته قبل العصر») |
| Market | Saudi Arabia → Saudi Gulf Arabic, a male viewer addressed in the masculine |
| Offer | COD: click the link, fill in the form, they call |
| Proof (test only) | "More than 3,000 orders in Saudi Arabia", "rated 4.7 out of 5" |
| Landing-page disclaimer | No → it goes in the ad's caption |
| Avatars | The pack's examples, copied into `avatars/short-podcast/`; this podcast uses `host-01` |
| Quality | 360p |
| Show the product | No |

## The script (`podcasts/p1/script.txt`)

| # | Beat | Line | In English |
|---|---|---|---|
| 1 | hook | للي تخلص طاقته قبل العصر: القهوة ما تعطيك طاقة. | If your energy runs out before the afternoon: coffee doesn't give you energy. |
| 2 | hook | هي بس تسكّت إشارة التعب في مخك. | It only silences the tiredness signal in your brain. |
| 3 | problem | من وين تجي الطاقة؟ كل خلية فيك مصنع صغير. | Where does energy come from? Every cell in you is a small factory. |
| 4 | problem | وإذا نقصه معدن أو فيتامين… تصحى تعبان، ويثقل راسك. | And if it lacks a mineral or a vitamin… you wake up tired, your head heavy. |
| 5 | solution | والحل؟ أربع مواد يحتاجها هالمصنع. | The solution? Four things this factory needs. |
| 6 | solution | أولها المغنيسيوم: يدخل في صنع الطاقة بكل خلية. | First, magnesium: it takes part in making energy in every cell. |
| 7 | solution | وفيتامين بي اثنعش يساعد يقلّل التعب والإرهاق. | Vitamin B12 helps reduce tiredness and fatigue. |
| 8 | solution | والجنسنغ يساعد على النشاط والتركيز. | Ginseng helps activity and focus. |
| 9 | solution | والكيو تِن يغذّي محطات الطاقة بالخلية. | CoQ10 feeds the cell's power stations. |
| 10 | recommend | عشان كذا أنصح بزخم: الأربع مواد هذي بظرف واحد. | That's why I recommend Zakham: these four in one sachet. |
| 11 | recommend | ظرف بكوب ماي مع فطورك، أربع أسابيع على الأقل. | One sachet in a glass of water with breakfast, at least four weeks. |
| 12 | recommend | وعليه أكثر من ثلاثة آلاف طلب بالسعودية. | And it has more than three thousand orders in Saudi Arabia. |
| 13 | cta | للي تخلص طاقته قبل العصر: اضغط الرابط تحت. | If your energy runs out before the afternoon: click the link below. (Refused by Flow in the real run: see below) |
| 14 | cta | وعبّ الفورم، ويكلّمونك… والدفع عند الاستلام. | Fill in the form, they'll call you… and you pay on delivery. |

What to notice:
- **One thread:** coffee hides the tiredness → where energy really comes from → what the cell lacks → the four things
  it needs → the product that has them. Each line answers the one before.
- **The product is named first in line 10.** Lines 5–9 teach the ingredients without it.
- **«أنصح» + the reasons + the proof**, with no claimed use: he never says he takes it.
- «يساعد», never a cure word. Harakat on «الكيو تِن» so Omni reads it right. Numbers written as spoken.
- Line 3 had 10 words at first; plan.py refused it (a 6 s clip holds 9) and it was shortened.

## The media plan (7 clips, no product)

| id | Beat | Shows | Cut in over |
|---|---|---|---|
| m01 | hook | 3D: a cup of Arabic coffee; dark spheres cover the glowing lights of a brain, the lights dim but stay | L1 from «القهوة» to the end of L2 |
| m02 | problem | 3D: one cell whose bean-shaped power stations turn food into golden sparks | L3 from «كل» |
| m03 | problem | 3D: the same cell with few minerals, its power stations dim and slow, calm, nothing alarming | L4 |
| m04 | solution | 3D: a silver-white mineral crystal enters the cell, the power stations light up | L6 from «المغنيسيوم» |
| m05 | solution | 3D: a ruby-red molecule streams particles into a cell that grows brighter and calmer | L7 |
| m06 | solution | Real macro: ginseng roots on a dark board, golden dust in warm side light | L8 |
| m07 | solution | 3D: orange spheres flow into a power station that glows brighter | L9 |

The avatar stays on screen for the opening words, the recommendation (lines 10–12) and the CTA.

## plan.py's report (the credit stop)

```
 ✅  structure: hook → problem → solution → recommend → cta
 ✅  the product is named first in line 10, the recommendation
 ✅  estimated length 58 s (target 40-60 s, no speed-up)
 ✅  one avatar (host-01), one voice line, one delivery and one first frame in all 14 clips

 Credits (estimate: Flow quotes each clip before spending, and skips any clip quoted over 9)
   avatar clips   14 × ≈6 = ≈84
   media clips     7 × ≈6 = ≈42
   total          21 clips ≈ 126 credits at 360p   (at 720p: ≈252)

 Result: 0 ❌  0 ⚠️
```

The message to the student at this point: **"21 clips (14 avatar + 7 media) ≈ 126 credits at 360p (≈252 at 720p);
you have Z credits left. Go ahead?"** The test stopped here. Nothing was queued in Flow.

The first avatar prompt plan.py wrote is in `references/omni-master.md` ("A filled example").

## The planned edit keys
Written into `pod.json` for step 8 (not run: no clips were made). The full file is in `references/pod-config.md`.
- Audience tag «للي تخلص طاقتهم قبل العصر», on screen for the whole video.
- Hook title «ليش تخلص طاقتك قبل العصر؟» until the end of line 4: it names the problem, not the product.
- One pill per ingredient: «المغنيسيوم ← صنع الطاقة», «فيتامين بي 12 ← أقل تعب», «الجنسنغ ← نشاط وتركيز», «كيو 10 ←
  محطات الطاقة».
- The proof badge «أكثر من 3,000 طلب بالسعودية · تقييم 4.7 من 5» from line 12 to the end.
- The order button from line 13, with a cart icon (the product isn't shown).

## The ad caption (the post text)
The landing page has no disclaimer, so it goes here:

> للي تخلص طاقته قبل العصر ☕ القهوة مو الحل. اعرف وش يحتاج جسمك فعلاً، والرابط تحت 👇
> الدفع عند الاستلام.
> زخم مكمل غذائي وليس دواءً، ولا يغني عن نظام غذائي متوازن. إذا عندك حالة صحية أو تاخذ أدوية، استشر طبيبك قبل
> الاستخدام.

## The edit, tested on old clips
The edit (`assemble.py`) could not run on this test without clips. It was tested instead on six old pod-host-cta clips
(Oussama's, 2026-11-18) with five media clips: 34.2 s, 1080×1920, −14.1 LUFS, lines within 0.9 LU. Whisper found
every line in the final video except one word: line 1 lost «أكلك» because the source clip itself ends mid-word.
check_clips.py now flags such a clip before the edit, and it flagged this one.

## The real run (2026-12-13): host-01, 360p, real credits
The same product, script and media plan, made end to end in Flow and edited with assemble.py. Waiting for Oussama's
verdict.

- **Clips:** 13 avatar clips (Omni 1.2 Flash, 6 s, first frame host-01) and 7 media clips. Every avatar clip kept the
  same face, outfit, set and framing, hands empty, no text; the voice stayed deep (108–125 Hz). Whisper's ⚠️ were
  spelling only («تيجي», «الجنسينج», «الكيوتين»). The media had no text and nothing discomforting; two drifted a
  little from the prompt (m01's Arabic coffee cup came out a Western teacup; m03's "dim" cell still glows).
- **Credits:** 381 → 293, 88 in all: 22 renders at 4 credits each, although Flow quotes 6. 20 were used; 2 were lost to
  flow-mcp's time-out (SKILL.md gotchas). Refused takes and failed uploads cost nothing.
- **The CTA:** the first takes of line 13 («… اضغط الرابط تحت») and line 14 («وعبّ الفورم، ويكلّمونك… والدفع عند
  الاستلام») were refused by Flow's policy check. Line 13 became «للي تخلص طاقته قبل العصر: اطلبه من الرابط تحت.» and
  rendered clean.
- **Length:** 14 rows came to about 64 s. Line 14 was dropped and «الدفع عند الاستلام» became a pill beside the order
  button. The first cut (v1, 57.3 s) also dropped line 12, the spoken proof; Oussama's rule since: **the spoken proof is
  never dropped**, so v2 shortens problem and solution lines instead, with the same clips (no new credits). trim.py
  ended two clips earlier at a gap between words, each cut checked with whisper:
  - line 4 «وإذا نقصه معدن أو فيتامين… تصحى تعبان، ويثقل راسك.» → «… تصحى تعبان.» (cap 4.10 s)
  - line 9 «والكيو تِن يغذّي محطات الطاقة بالخلية.» → «… محطات الطاقة.» (cap 3.21 s)

  v2: 13 lines with «وعليه أكثر من ثلاثة آلاف طلب بالسعودية» spoken under its badge, 59.0 s, −14.2 LUFS, lines within
  1.1 LU, every line ✅ or spelling ⚠️. On the way, a hand cut at 2.96 s in line 9 fell on the closure of the «ق» in
  «الطاقة» (a silence inside a word) and whisper heard «محطاته»: trim.py never cuts before the end of the last kept
  word, and checks every cut.
- **Flow on the way:** two clips "timed out" although Flow made them (the title collision, SKILL.md gotchas), and the
  first CTA takes were refused. flowq.py and plan.py's wording check now handle both without the student reading Flow.
- **Fixed in the scripts on the way:** breaths after a line read as speech (false "runs to the last frame" on 4 clips:
  `vad.drop_quiet`); numbers whisper writes in digits read as lost words; the cut-in overlap warning now says by how
  much.
