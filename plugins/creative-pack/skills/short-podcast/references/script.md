# Script: one expert who teaches, then recommends

The avatar persuades with information, not with selling. The viewer is cold: they have never heard of the product, so
every line before the recommendation teaches them something about their own problem.

`script.txt` holds one clip per row, `beat | the exact line`. The beats are `hook`, `problem`, `solution`, `recommend`
and `cta`, in that order. `plan.py` checks the order, the wording and the length of every row.

## The five beats (Oussama, 2026-12-13)

| Beat | What it does | On screen | Never |
|---|---|---|---|
| **hook** (1–2 rows) | A shocking fact, spoken by the avatar in the first sentence, and the audience named out loud | hook title on top (names the problem), audience tag, an image of the problem cut in ~1 s after the start | the product, a vague question, a number you can't source |
| **problem** (2–3 rows) | Explained scientifically: what it is, the symptoms the viewer recognises, why it happens | 3D renders of what happens in the body | discomforting details, fear for its own sake |
| **solution** (3–5 rows) | The solution as **ingredients or doses**, not as the product: each ingredient and why it helps this exact problem | one clip per ingredient, one keyword pill per ingredient | the product name; claims beyond the student's facts |
| **recommend** (2–3 rows) | Only now the product: it contains exactly these ingredients («عشان كذا أنصح بـ…»), how to use it, the student's proof | the proof badge; product cut-ins only if the student asked | "I tried it", invented proof, a cure or a guarantee |
| **cta** (1–2 rows) | Click the link below, fill in the form, they'll call you (COD). The audience named again | order button | prices the student didn't give |

### Example: the made-up energy product from the test
For an energy product with 4 ingredients, the solution has the avatar explain why each ingredient helps energy, with
no product name, and the recommendation then says the product has those four (`examples/energy-test.md`):

```
solution | والحل؟ أربع مواد يحتاجها هالمصنع.
solution | أولها المغنيسيوم: يدخل في صنع الطاقة بكل خلية.
solution | وفيتامين بي اثنعش يساعد يقلّل التعب والإرهاق.
solution | والجنسنغ يساعد على النشاط والتركيز.
solution | والكيو تِن يغذّي محطات الطاقة بالخلية.
recommend | عشان كذا أنصح بزخم: الأربع مواد هذي بظرف واحد.
```

## One thread, not a list of facts
Oussama's one-person podcast test (pod-host-cta, 2026-11-18) opened strong («الخبز الأبيض اللي تفطر فيه يرفع سكرك أسرع
من السكر نفسه!») and then jumped from fact to fact: bread, rice, eyes, legs, the plate, fibre, the product. He rejected
it: "lots of mistakes... I understood nothing, there's no coherence in what he says, no link between what he says."

- Each line answers the line before or follows from it. Useful connectors: «طيب ليش…؟», «من وين…؟», «والسبب…»,
  «يعني…», «والحل؟», «عشان كذا…».
- One problem, one mechanism, one solution. A second "shocking fact" in the middle breaks the thread.
- **Test:** read only the first three words of each row, in order. They should tell one story.

## The hook
- **A shocking fact, or a common belief that is wrong** («تحسب X؟… الحقيقة Y»): the first sentence is always one of the
  two (Oussama, 2026-12-21). The fact is true and its source noted in the script; the brief's `hook_facts` holds the
  sourced ones (launch's `references/hooks.md` has «السكر الأمثل»'s).
- **A real fact.** Health misinformation gets ads rejected. Use a fact you can source (a study, a health authority) or
  one the student gives you. Never invent a number or round one up. If you aren't sure it's true, ask the student or
  drop it. When it comes from a study, show the source as a small line on screen (pod-host-cta did:
  «المصدر: دراسة UKPDS»).
- **The audience, out loud, in the first 1–2 s** (shared rule), as a group: «للي تخلص طاقته قبل العصر: …», «هالحلقة
  لمرضى السكر وأهاليهم.» (podcast-v3). On screen it stays as the audience tag for the whole video.
- **The hook title names the problem**, never the product: «ليش تخلص طاقتك قبل العصر؟», «أكبر غلط يسويه مريض
  السكر» (short-podcast). A title that assumes the viewer knows the product («العطار ولا السكر الأمثل؟») was rejected.
- Real hooks from Oussama's podcasts: «الخبز الأبيض اللي تفطر فيه يرفع سكرك أسرع من السكر نفسه!» (pod-host-cta),
  «ليش أغلب اللي عندهم سكر يجيهم نعاس وخمول بعد الغدا على طول؟» (podcast-fomo).

## The problem
- What it is, then the symptoms the viewer recognises in their own day («تصحى تعبان، ويثقل راسك بعد الغدا»), then
  why it happens (the mechanism, simply). One idea per row.
- Explain it scientifically, but in the viewer's words. No jargon the avatar then has to explain.
- Don't recap the symptoms later in the ad (shared rule).

## The solution: ingredients, not the product
- The product name never appears here. The avatar explains what the body needs and why, ingredient by ingredient.
- Each ingredient gets one row: its name, what it does for *this* problem, with «يساعد» (helps), never a cure word.
- Only the student's facts: the ingredients on the label, the doses on the label. A dose («ميتين ملغ») is said only
  if the label gives it.
- A bridge into the solution that rejects the wrong fix, not the doctor: «الحل مو قهوة زيادة», «الحل مو إنك تترك
  الأكل، الحل إن جسمك يستقبله بهدوء» (podcast-fomo).

## The recommendation (approved by Oussama, 2026-12-13)
- **Now the product, for the first time:** «عشان كذا أنصح بـ[the product]: فيه [the same ingredients]…». podcast-v3 had
  «عشان كذا أنصح مريض السكر بالسكر الأمثل». The «أنصح» rests on the reasons he just gave.
- How to use it, in one row. If the product needs time and the student gave it, say it («أربع أسابيع على الأقل»).
- **The proof, word for word.** Ask the student before writing: "What proof do you have? Orders or customers,
  reviews or star ratings, screenshots of customers' messages, repeat buyers, where it's sold?" Use only what they
  give, exactly as they gave it: same number, same country, "orders" stays orders. The badge shows the same proof.
  **No proof:** tell the student the recommendation is weaker without it, suggest real proof they can collect
  (screenshots of customers' messages with names hidden, the order count from their store), and write it on the
  reasons alone.
- **No claimed use.** The avatar is AI. He never says or implies that he used the product or saw results:
  no «جربته», «استخدمته», «فرق معي», «أنا أشربه كل يوم», «من تجربتي». «واللي يجربه يرجع له» (pod-host-cta) is a
  repeat-buyer claim: only with the student's real repeat-buyer data.
- **Never against doctors or medicine.** Never say a medicine or a doctor is wrong, and never tell anyone to stop a
  treatment. When the audience usually takes medicine (diabetes), two words say the product goes with it:
  «مع علاجك». Not a disclaimer sentence: disclaimers go on the landing page or in the caption (shared rule).

## The CTA
- «اضغط الرابط تحت، وعبّ الفورم، ويكلّمونك» (Gulf), with COD: «والدفع عند الاستلام». In the Gulf cloning test
  «ويتصلون فيكم» slipped in every take and «ويكلّمونكم» came out clean.
- Name the audience again: «للي تخلص طاقته قبل العصر: اطلبه من الرابط تحت.»
- **In the avatar's own voice, keep it short.** In the real run (2026-12-13) Flow refused the first take of
  «… اضغط الرابط تحت.» and of «وعبّ الفورم، ويكلّمونك… والدفع عند الاستلام.» ("might violate our policies"; a refused
  take costs nothing). «للي تخلص طاقته قبل العصر: اطلبه من الرابط تحت.» rendered clean, and «الدفع عند الاستلام» went on
  screen as a pill next to the order button. If a CTA line is refused, rephrase it that way rather than retrying.
  plan.py flags these words before any credit is spent («اضغط», the form and call words, «الدفع عند الاستلام») and
  gives the safer wording; `plan.py --reword N` prints it again for a line Flow refused.
- The offer exactly as the student gives it. Prices only if the student wants them said.

## Length: one row = one clip
- **40–60 s at natural pace** (Oussama, 2026-12-13). The video is never sped up: pod-host-cta was sped up 1.2× to fit,
  and the rushed delivery was one reason it failed.
- Omni speaks about **1.9 words a second**, pauses included (1.7–2.1 measured on six of Oussama's Gulf podcast clips).
  A 6 s clip holds **9 words** with room before and after. plan.py rejects a longer row.
- Each row ends at the end of a sentence. A long sentence → split it at a comma into two rows, or shorten it.
- 12–15 rows make 40–60 s. In the finished edit a word takes about **0.62 s**, joins included (real run: 99 words,
  61.8 s); plan.py estimates the length that way.
- **Over 60 s: the spoken proof stays** (Oussama, 2026-12-13). Never drop the proof line or the CTA to fit, and never
  speed up. Shorten or cut a problem or solution line instead: an ingredient's second clause, a second symptom.
  Before the clips exist, rewrite the script. After, `trim.py` ends lines earlier at a gap between words, with the
  clips you have («… تصحى تعبان، ويثقل راسك» → «… تصحى تعبان»).

## Dialect and wording
- The market's dialect for every line (shared rules), and the avatar's own gender in the grammar.
- Address the viewer in the right gender: a women's product → «اضغطي»، «اطلبي».
- Write numbers the way they should be said («ثلاثة آلاف», «أربعة فاصلة سبعة»). The badge shows the digits.
- Add harakat where Omni may misread a word («الكيو تِن»). A word that fails twice → another word.
- A dialect sound is fine; a different word is not (shared rule).

## Compliance (shared rules, applied here)
- No cure, treatment or guarantee words: «يعالج», «يشفي», «المشكلة راحت», «حل نهائي», «مضمون». Use «يساعد», «تحس
  بالفرق مع الاستمرار».
- A medical-looking avatar is allowed, with the warning shown when it's picked: keep every claim soft. The voice
  doesn't give him a doctor's title («د.», "as a doctor").
- On-screen text names a group («للي…», «لمرضى…»), never the viewer's own condition («عندك سكر؟»).
- No discomforting images, even when the line talks about a complication: pod-host-cta illustrated «كل ثلاثين ثانية
  أحد يفقد رجله» with a clock and an hourglass, with no leg and no wound.
