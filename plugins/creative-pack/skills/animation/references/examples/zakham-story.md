# Test run: «زخم», an animated story (made-up energy product)

A run of this skill up to the credit stop, on 2026-12-13, with the same made-up product as the short-podcast test:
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

## Where it stopped
At the credit stop: 8 clips ≈ 54 credits at 360p (≈ 108 at 720p), one of them 10 s (the solution shot with the use and
the studies line). No clip was made. `sources.md` is written next to story.json for the student.
