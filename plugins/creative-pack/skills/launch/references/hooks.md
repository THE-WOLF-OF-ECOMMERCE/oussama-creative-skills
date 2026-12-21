# Hooks: a shocking fact or a common wrong belief, true and sourced

Oussama's rule (2026-12-21), for launch and every skill that writes a hook (educational-ad, short-podcast, animation,
and cloning's text hook on screen). It sits in the shared rules too.

## The rule

Every hook opens with one of two things:

1. **A common belief that is wrong.** Most people in the market think X, and it isn't so: «تحسب X؟… الحقيقة Y».
2. **A shocking fact.** One true number or fact about the viewer's problem that they never heard.

The fact must be **true and backed by a source**: a study (PubMed), an official health body (WHO, a health ministry,
IDF), or a standard reference table. Never invent a myth, a fact or a number, and never round a number up. The belief
must be one the market really holds: it shows in the research (the ads, their comments) or the student confirms it.
Only the truth needs the published source.

Each fact goes in the brief's `hook_facts` (`references/brief-json.md`): what people believe, what is true, the source,
its link, its own words or numbers (`quote`) and how and when it was read (`checked`). In the proposals every hook
names its fact (`"fact": "h1"`); `proposals.py build` refuses a hook without one and shows each hook's source on the
page. A skill making the video writes the source in its script; a study shows as a small line on screen
(«المصدر: …», short-podcast's way).

## Finding them

- Start from the product's problem and what the market eats, drinks and does about it.
- Read the source itself: the PubMed record (E-utilities, the way launch reads studies), the paper's own table, the
  health body's page. A number seen only in a search summary or a news story is not checked yet.
- A page that won't open is not a source yet: leave the fact out, or list it under "to confirm" and ask the student
  to open it. Never use it in a hook before it is read.
- Note the limits in the fact's `truth` and in the script: "linked to" for a cohort study, never "causes"; the study's
  size when it is small; who it was about.

## Keeping hooks compliant

- The hook names a group («أغلب مرضى السكر…»), never the viewer's own condition («عندك سكر؟», shared rules).
- No cure, treatment or promise. The fact is about food, the body or the numbers, never about what the product does;
  the product is never in the hook.
- A fact that could scare or mislead loses its hook: dates are not "forbidden", rice is not "poison".

## How each format uses it

| Format | Where the fact goes |
|---|---|
| educational-ad | The narrator's first line, at 0.0 s |
| short-podcast | The expert's first sentence, the audience named with it; a study's source as a small line on screen |
| animation | The character's first words, in their own story: «كنت أحسب خبز البر ما يرفع السكر…» |
| cloning | The text hook on screen only: the creator's spoken words stay untouched |

## «السكر الأمثل» (Saudi Arabia, «لمرضى السكر وأهاليهم»): the facts, each read at its source

Checked on 2026-12-21 from the PubMed records (NCBI E-utilities) and, for the GI values, the paper's own Table 1.
The beliefs about sugar, dates, bread and "natural" drinks are common in Saudi Arabia in Oussama's words (2026-12-21).

| id | Kind | What people believe | What is true | Source | Its own words |
|---|---|---|---|---|---|
| h1 | belief | «خبز البر ما يرفع السكر مثل الأبيض» | In the international GI tables, whole-wheat bread is 74 and white bread 75: almost the same | Atkinson, Foster-Powell, Brand-Miller, *Diabetes Care* 2008;31(12):2281-3, [PMID 18835944](https://pubmed.ncbi.nlm.nih.gov/18835944/), Table 1 | "White wheat bread 75 ± 2" · "Whole wheat/whole meal bread 74 ± 2" |
| h2 | fact | — | White bread raises blood sugar faster than table sugar: GI 75 against 65 | the same table | "White wheat bread 75 ± 2" · "Sucrose 65 ± 4" |
| h3 | belief | «العسل طبيعي، فما يرفع السكر مثل السكر» | Honey's GI is 61, table sugar's 65: close | the same table | "Honey 61 ± 3" · "Sucrose 65 ± 4" |
| h4 | belief | «العصير الطبيعي صحي، ما يضر مثل المشروبات المحلّاة» | In three large cohorts, more fruit juice went with a higher risk of type 2 diabetes, whole fruit with a lower one | Muraki et al., *BMJ* 2013;347:f5001, [PMID 23990623](https://pubmed.ncbi.nlm.nih.gov/23990623/) | "greater consumption of fruit juice is associated with a higher risk" |
| h5 | belief | «التمر ممنوع على مريض السكر» | Five date varieties, Khalas among them, had a low GI, and eating them gave no significant sugar spike in people with type 2 diabetes | Alkaabi et al., *Nutr J* 2011;10:59, [PMID 21619670](https://pubmed.ncbi.nlm.nih.gov/21619670/) | "low glycemic indices for the five types of dates … does not result in significant postprandial glucose excursions" |
| h6 | fact | — | Each extra daily serving of white rice is linked to an 11% higher risk of type 2 diabetes | Hu et al., *BMJ* 2012;344:e1454, [PMID 22422870](https://pubmed.ncbi.nlm.nih.gov/22422870/) | "for each serving per day increment of white rice intake, the relative risk of type 2 diabetes was 1.11 (1.08 to 1.14)" |
| h7 | fact | — | Boiled white rice has a GI of 73, almost white bread's 75 | Atkinson 2008, the same table | "White rice, boiled 73 ± 4" · "White wheat bread 75 ± 2" |

Their limits, for the script:
- h1: the table's bread is made from whole-wheat flour. The 1-point gap is inside the error: say "almost the same",
  never "the same".
- h2: Oussama's own approved podcast hook rests on it: «الخبز الأبيض اللي تفطر فيه يرفع سكرك أسرع من السكر نفسه!»
  (pod-host-cta, in short-podcast's `references/script.md`).
- h4: a cohort study of US health workers: "linked to", never "causes". It measured the risk of getting type 2
  diabetes, so its hook speaks to everyone or to the families, never says what juice does to someone who has it.
- h5: a small study (10 people with type 2 diabetes), 50 g of carbohydrate from dates. The amount still counts: the
  hook breaks the "forbidden" belief, never says "eat as many as you like".
- h6: the risk of getting type 2 diabetes (for the families, «أهاليهم»), not a number for people who have it; most
  of the data is from Chinese and Japanese cohorts.

Hook lines from them (Gulf, the group named):
- h1: «أغلب مرضى السكر يحسبون خبز البر ما يرفع السكر… وهو في جداول المؤشر السكري تقريبًا مثل الأبيض.»
- h2: «الخبز الأبيض يرفع السكر أسرع من السكر نفسه.» (on screen: «لمرضى السكر وأهاليهم»)
- h3: «تحسب العسل أخف من السكر لأنه طبيعي؟ مؤشره السكري 61… والسكر الأبيض 65.»
- h4: «أغلب الناس يحسبون العصير الطبيعي صحي… وثلاث دراسات كبيرة على أكثر من 180 ألف شخص: اللي يشربون عصير أكثر،
  خطر السكري النوع الثاني عندهم أعلى.» (66,105 + 85,104 + 36,173 people, from the paper's abstract)
- h5: «التمر مو ممنوع على مريض السكر… دراسة على خمسة أنواع منها الخلاص لقت مؤشرها السكري منخفض.»
- h6: «كل صحن رز أبيض زيادة في اليوم… يرتبط بخطر أعلى للسكري بـ11%.»
- h7: «صحن الرز الأبيض اللي في غدانا مؤشره السكري 73… تقريبًا مثل الخبز الأبيض.»

**Left out on purpose** (Oussama, 2026-12-21): the IDF Diabetes Atlas figures for Saudi Arabia and WHO's "free
sugars" guideline. Their pages blocked automated readers, so they were never read at the source; don't look for them
again for this product.
