# Test run: «زخم», an animated story (made-up energy product)

A run of this skill on 2026-12-13, up to the credit stop and then with real Flow credits, with the same made-up product as the short-podcast test:
«زخم», a sachet with magnesium, vitamin B12, ginseng and CoQ10, for people who run out of energy before the afternoon
(Saudi market). Nothing here is a real product's claim. It was first written with a third-person documentary narrator
and no education; this is the version rebuilt to Oussama's spec (first person, the attempt, the education, the product
used on screen, real studies).

## Step 1: the studies
Each ingredient searched on the web against "fatigue" and "tiredness"; each source read at its abstract or official
text, not a seller's page.

| Ingredient | Source | What it found | In the ad |
|---|---|---|---|
| Magnesium | EU Regulation 432/2012 (EFSA Journal 2010;8(10):1807) | Authorised claim: «contributes to a reduction of tiredness and fatigue» and to normal energy-yielding metabolism | cited, soft |
| Vitamin B12 | EU Regulation 432/2012 (EFSA Journal 2010;8(10):1756) | Authorised claim: «contributes to the reduction of tiredness and fatigue» | cited, soft |
| Ginseng | Li et al. 2023, J Integr Complement Med, PMID 36730693 (and Arring et al. 2018, PMID 29624410) | 19 RCTs: less general fatigue than controls (SMD −0.48), small effects; not significant over all fatigue types | cited as «تساعد» |
| CoQ10 | Tsai et al. 2022, Front Pharmacol, PMID 36091835 | 13 RCTs, 1,126 people: less fatigue with CoQ10 **alone**, no clear effect in mixed products | **not claimed**: زخم is a mix. Named as an ingredient only |
| Coffee (education) | Reichert, Deboer, Landolt 2022, J Sleep Res, PMID 35575450 | Caffeine blocks adenosine receptors «to reduce sleepiness» | backs «القهوة ما تعطيك طاقة… تسكّت إشارة التعب بس» |

Two claims carry conditions the student must check on their label: the EU claims hold only for a product that is at least
a «source» of magnesium and B12 (15% of the reference intake per portion). The web fetches of EFSA, EUR-Lex and PubMed
were blocked; the abstracts came from Europe PMC's API and the claim wording from the legislation.gov.uk copy of the
regulation's annex.

## Step 2: the story
Fahd (Saudi, about 40, the pack's `anim-05`) tells it himself, in Saudi Gulf Arabic. The prop: an orange balloon tied
to his chair. Limp at 2 pm, a puff after the fourth coffee, then it fills as he drinks the sachet, and floats high at
2 pm.

| Shot | Beat | What we see | Fahd says | On screen |
|---|---|---|---|---|
| s01 | hook | 2 pm, three empty cups, a huge yawn; the balloon limp on the floor | أنا فهد… والساعة ثنتين الظهر، وأنا خلصت. | «الساعة 2 وخلصت طاقتي 😮‍💨» |
| s02 | problem | he reads the same email again and again, rubs his eyes | أقرأ نفس الإيميل ثلاث مرات… وما أفهم منه شي. | |
| s03 | attempt | a fourth coffee: he jolts up, the balloon puffs, both flop; thumbs-down | جربت القهوة: الفنجان الرابع… وصحصحة دقيقة وبس. | «القهوة الرابعة… 👎» |
| s04 | education | a cartoon control room in the head: a coffee-bean character covers the red "tired" lamp, the glow leaks through | وعرفت: القهوة ما تعطيك طاقة… تسكّت إشارة التعب بس. | «القهوة تسكّت إشارة التعب» |
| s05 | education | a cell as a little factory: empty shelves for minerals and vitamins, the machines slow, lights dim | الطاقة تنصنع داخل كل خلية… والخلية تحتاج معادن وفيتامينات. | «الخلية تحتاج معادن وفيتامينات» |
| card | solution | the pack, four words popping in | لقيت زخم: مغنيسيوم، وبي اثنعش، وجنسنغ، وكيو تِن. | مغنيسيوم · فيتامين بي 12 · جنسنغ · كيو 10 |
| s06 | solution | morning kitchen: he pours the sachet into water and drinks; the balloon fills behind him (10 s) | ظرف مع الفطور، كل صباح… / ودراسات بيّنت إن المغنيسيوم وبي اثنعش والجنسنغ تساعد تقلّل التعب. | «دراسات: مغنيسيوم · بي 12 · جنسنغ تساعد ضد التعب» |
| s07 | after | 2 pm again: typing fast, the balloon high; he stands, stretches, thumbs-up | واليوم؟ الساعة ثنتين… والبالون فوق، وأنا معه. | «الساعة 2 وأنا فل 💪» |
| s08 | after | he walks out with a light step, champion arm, wink | وأطلع من الدوام… وباقي فيني طاقة لعيالي. | «من 😮‍💨 إلى 💪» |
| end | cta | the pack, «زخم», COD, the order button | إذا طاقتك تخلص قبل العصر… اطلب زخم الحين، والدفع عند الاستلام. | |

## Step 3: the voice
`voices.py list --gender male --dialect saudi` listed six; two were named after real people («بشار الأسد», «فارس عوض»)
and were skipped. Four generic Saudi male voices said line 1 (free model), all ✅ in whisper:

| Voice | What it is (Fish tags) | Pace |
|---|---|---|
| «عامر» `a8f186ac…` | middle-aged, energetic, enthusiastic, Saudi accent | 1.9 w/s |
| «سعودي» `d60abc9b…` | middle-aged, warm storyteller, expressive, deep | 2.3 w/s |
| «شاب سعودي» `10c5c2a3…` | middle-aged, calm, clear, educational | 1.9 w/s |
| «سعودي» `47aedfd4…` | older, confident, advertising | 1.7 w/s |

The choice is the student's. «شاب سعودي» is tagged calm: the closest to the flat read that sank the Maral cut, so not the
first pick for a comedy.

## Steps 5–6: plan.py and a timing test
- plan.py: the old third-person version fails on the new checks (no attempt, no education, no product in use, 0 of 8 lines
  first person, no studies). The new one: first person 7 of 10 lines, 4 citable studies in 2 lines, 57.7 s.
- plan.py caught a pill «دراسات: تساعد تقلّل التعب» that cited studies without naming an ingredient. It now names them.
- A timing test with «عامر» on a copy (the student hadn't chosen): two lines ran into the next (the education's coffee
  line and the card's line with «وفيتامين … بظرف واحد»). Both shortened; «كل يوم» came out «في اليوم» and became «كل
  صباح». Then every line fits. Whisper merges «بي اثنعش» and «كيو تِن» (⚠️ spelling); «جنسن» needs a listen.
- Left: the product photo (❌: the made-up product has none; a real student brings one) and the voice choice.

## The real run (2026-12-13): 360p, Fahd's voice, 66 credits

Oussama chose voice 2 («سعودي» `d60abc9b…`, measured 2.16 w/s → `"wps": 2.2`) and a 70-credit cap. The product photo
was a placeholder: a plain orange sachet drawn locally (Flow images failed, see below). Result: 56.4 s, −14.2 LUFS,
11 lines, 18 effects, music «Monkeys Spinning Monkeys» (Kevin MacLeod, CC BY).

**Credits:** 293 → 227, so 66 spent: 10 finished clips at Flow's 6 each (60) and 6 the balance shows but no job reports.
Failed jobs cost nothing (they stop before Start generation).

**What came back, shot by shot**

| Shot | Result |
|---|---|
| s01 take 1 | ❌ "a deflated balloon … sags lower" came back as a full balloon floating over the desk that sank out of frame, plus a second limp one. Remade with the state written still (prompts.md, "The prop's state") |
| s01 take 2 | ✅ one balloon, low beside the chair (round rather than wrinkled); face, shemagh, yawn |
| s02 | ✅ the balloon lies on the floor; the shemagh slips back from 5.0 s, so `use` ends there |
| s03 | ✅ the gag works: the balloon puffs up and lifts, then settles wrinkled; he slumps |
| s04 | ✅ the sleepy lamp, the coffee bean covering it, the glow leaking; small "zz" marks by the lamp |
| s05 | ⚠️ reads as a round steampunk workshop, not a cell, and more realistic than s04; the line and pill name the cell. Since then plan.py gives every inside-the-body shot one style line (prompts.md) |
| s06 | ✅ tears, pours, stirs, drinks; ⚠️ Omni drew a thin stick pack (the prompt said "stick sachet") where the photo shows a wide one |
| s06b | ✅ the balloon fills and rises, he notices and smiles |
| s07 | ✅ types, snaps the laptop, stretches, taps the balloon, thumbs-up |
| s08 | ✅ walks out with the full balloon, champion arm, wink |

**Where the run needed a hand, and what changed in the pack**

- Flow images failed ("Flow has no "1:1" option"): the local flow-mcp predates Flow's December image menu. doctor.py now
  flags an out-of-date flow-mcp; the old "Flow refuses vertical images" note was this, and is corrected.
- The 10 s and 8 s clips failed ("no "10s" option"): the same old flow-mcp can't set Omni 1.2 Flash's length. The
  solution shot became two 6 s shots (s06 the drink, s06b the balloon filling) and s07 became 6 s.
- flowq.py stopped the batch on flow-mcp's normal pause between clips ("pacing: next generation in 35s"). Fixed: pacing
  is never a stop.
- Flow took over 90 s to process reference uploads, 3 times on s06 and s07 (flow-mcp gives up at 90 s, upstream
  too). Queued again later, both went through. An `asset:` reference to the finished upload failed on the old flow-mcp's
  asset picker.
- Three effects masked words in the final check (a power-down under «معادن», pops on the ingredient names, a cheer
  under «لعيالي»): lowered or moved. Every sound was picked unheard; the student now hears a first mix and approves
  the effects and the music before the final render (`assemble.py --mix`, SKILL.md step 11). Two stickers sat on his
  beard: `"y": 1100`.
- After the run, flow-mcp was updated to GitHub's latest (25be199) and everything that had failed was tried again,
  in a separate test project (2026-12-13, 8 credits):
  - a 9:16 image of Fahd from his picture: ✅ free, 1530×2720, on-model, no text;
  - an 8 s clip: ✅ 8.04 s at Flow's quote of 8 credits, every action on time (one small drift: at 3.3-3.6 s the
    laptop slides to the middle and the coffee cup disappears);
  - an `asset:` reference to the uploaded picture (`asset:fm-4096d122-ref1.jpeg`) in that clip: ✅ attached.

  The same test showed that Flow keeps the last length it was set to: after the 8 s clip its composer stayed on 8 s,
  and flow-mcp sets the length only when `duration` is sent. plan.py now sends it with every clip. The server has to
  restart on the new code (/mcp → flow → Reconnect); doctor.py shows when it hasn't ("flow-mcp running").
- Whisper still marks the ingredient lines ⚠️ (merged names) and «لعيالي» heard «العيال»: a listen decides.
