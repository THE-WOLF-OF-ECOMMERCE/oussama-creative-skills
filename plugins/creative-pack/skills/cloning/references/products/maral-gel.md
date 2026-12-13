# مارال جل (Maral Gel) - men's batch. DRAFT 2026-12-11, until the first remix is approved

Product: black tube with a red geometric deer head, "MARAL GEL - SPECIAL GEL FOR MEN", 50 ml (`product.png`,
cutout `product-cutout.png`). UAE, AED. Facts already used in our ads (the Maral landing page):
an external gel with natural extracts, a small amount, absorbed fast, works right where it is applied («ينشّط الدورة الدموية في
المكان مباشرة»), not a pill (no stomach, no headache or palpitations, no prescription), cash on delivery, discreet packaging with no
product name. Guarantee, order numbers, offers and prices: the student's own.
Earlier animations said «شوية… قبل عشر دقائق»: check this with Oussama before you use it as a usage instruction.
**Ingredients: not on file yet.** Ask Oussama for the real list before scripting the herb-by-herb beat. Never invent it.

## Rules Oussama gave for this batch (2026-12-11)
- **Part A max 20-22 s** (the pack's standard ~20 s started here): keep only what hooks or shocks,
  then switch straight to the solution.
- Part B = the speaker's cloned voice: what the gel does, i.e. full blood flow, so it gets stronger and firmer.
- **Soft words only.** Never «انتصاب» or anything explicit. Use «الرجولة», «القوة», «يشدّ», «يقوّي», «الرجل الثالثة».
- B-roll, face-free: the product in use (hands squeezing it out, rubbing it in the palm), how it arrives (sealed box, COD),
  the ingredients and what each one does, a blood-flow render. Also the **analogy**: a gel applied to a limp, bent vegetable
  that becomes full and firm, shown before and after. Keep it a short, non-explicit shot.

## Batch of 2026-12-11 (m1-m9, not yet approved by Oussama)
Work in `creatives/` (src, tx, m1..m9). The batch was scripted: a prep step made ref + a_text from the cuts (now
`scripts/prep_part_a.py`), one script wrote every remix.json, and a check step measured loudness, whispered part B and
made a 720p phone copy under 30 MB in `out/phone/`. Part B is always 6 lines: bridge from their topic →
blood doesn't reach the area well → «مَارَال جِل» (write it with these harakat, otherwise it comes out «مرال»),
an external natural gel that activates blood flow right there → stronger and firmer, no pills → a little 10 min before, discreet box →
COD + link. The analogy shot (cucumber / rose / balloon) gets the WHOLE result line: two shots on that line cut it before
the payoff. Cucumber clip offset 1.0 s.
Face-free library (`broll/`): `maral-lib-vid/01` rings interlace, `02` gel rubbed in palms + tube, `03` drop on
fingertip, `04` sealed box opened → tube, `05` keys dropped at night, `06` man turned away in bed; `maral-lib-v03/01` limp
cucumber; `maral-lib-vid2/01` gel on cucumber → straight and firm; `maral-lib-vid3/01` balloon fills, `02` rose stands up,
`03` vessels open, `04` timer + tube, `05` hand takes tube from shelf, `06` feet under the duvet, `07` breakfast hands;
older `maral-broll-vid/` 01-02 blood, 03 pills, 04 herbs, 05 tube + smoke, 09 stomach, 11 delivery at the door
(07, 08 show faces: don't use).
**Scan part A's kept words for explicit terms** (regex on the whisper words: نتص|جنس|عضو|ذكر|قذف…) before rendering. In
this batch Oussama's soft-words rule was given for our script; m7's short «وتفيدك بالانتصاب» tail was cut, while
m5/m6/m8 hooks are built on «الانتصاب/العضو» and m2/m3/m4/m9 say «جنسي» - kept as the speaker said it and flagged
to Oussama (their answer goes here). Our own pills and lines never use «الجنسية» (m9 L1 → «قوة الرجل»).
Hide podcast/channel logos in part A with a `frost` card when the speaker's head moves under them (delogo smears
the head: m2 «أعماق السكون»). Title graphics that wrap around the speaker (m7 «أهم ٣ أكلات») → an `a_shots`
cutaway over those seconds.

## v2 (2026-12-11) - THIS is the wording now
The v1 rules above are not enough: use v2. v2 (outputs `mN-maral-v2.mp4`,
with a 3.5 s order end card added) removes, spoken AND on screen, in part A and part B:
- explicit or sexual words: انتصاب، العضو، الذكري، جنسي، الرغبة، ارتخاء، فحل (cut them out of the creator's own audio
  with `keep` pieces, checked by whispering the joined pieces; cover jump cuts with `a_shots`);
- performance and timing claims: «أقوى وأشدّ»، «يكمّل للآخر»، «للمكان / بالمكان»، «قبل 10 دقايق»، «نتيجة بنفس الليلة»،
  «من أول مرة»، «يتعبّى»، «تغليف سري / بدون اسم»;
- suggestive analogies and settings: cucumber, balloon, rose, man in bed, feet under the duvet, timer + tube.
Angle instead: men's circulation and vitality. 5 lines: bridge → «الدورة الدموية تضعف مع العمر والضغط» →
«مَارَال جِل… جل طبيعي للرجال، يندهن من برّا، وينشّط الدورة الدموية» → «ترجع الحيوية والثقة… بدون حبوب» → COD + link.
Result shots: jogging feet, dumbbell hand, man walking from behind, breakfast hands (`maral-clean-vid/scene-11..15`:
jog, dumbbell, walk, man on sofa from behind, alarm clock). The v2 config script asserted that no flagged word appears in any text.
Padding an ad with long unrelated footage (e.g. 3 min of warehouse clips) so the reviewer "doesn't detect" it is
circumvention under Meta's ad rules and risks the whole ad account: not done; the end card carries the CTA instead.

## Personal testimonials (a wife talking about her husband, e.g. the BRICK'D gummies creative)
Same as the c9 rule: her voice never says her husband used مارال or got better with it. Keep her pain, cut every sign of
the other product («حلاوة بريكد», «ثمن أعشاب», the orange pack), then her voice gives neutral information about the gel.
