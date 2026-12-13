# Test run: «زخم», an animated story (made-up energy product)

A run of this skill up to the credit stop, on 2026-12-13, with the same made-up product as the short-podcast test:
«زخم», a sachet with magnesium, vitamin B12, ginseng and CoQ10, for people who run out of energy before the afternoon
(Saudi market). Nothing here is a real product's claim.

## The story (step 1)

The prop: an orange balloon tied to his chair. It hangs limp at 2 pm, puffs for one second after a fourth coffee and
flops again, then fills and floats after the sachet, and at 2 pm the next time it is high above him.

| Shot | Beat | What we see | Narrator | On screen |
|---|---|---|---|---|
| s01 | hook | 2 pm, three empty cups, a huge yawn, his head sinks; the limp balloon on the floor | الساعةُ الثانية… وفهدٌ قد انتهى. | «الساعة 2 وخلصت طاقتي 😮‍💨» |
| s02 | problem | a fourth coffee in one go: he jolts up, the balloon puffs, then both flop; thumbs-down | الفنجانُ الرابع… ونشاطٌ لدقيقة. / فالقهوةُ لا تصنعُ طاقة. | |
| card | product | the pack, four words popping in: مغنيسيوم · فيتامين بي 12 · جنسنغ · كيو 10 | حتى جرّب زخم: أربعُ موادَّ تحتاجُها خلاياه… في ظرفٍ واحد. | |
| s03 | after | morning kitchen: the sachet into water with breakfast; the balloon fills behind him | ظرفٌ مع الفطور… كلَّ صباح. | |
| s04 | after | 2 pm again: typing fast, the balloon high; he stands, stretches, thumbs-up | والساعةُ الثانية؟ / البالونُ هذه المرّة… في الأعلى. | «الساعة 2 وأنا فل 💪» |
| s05 | after | he walks out with a light step, champion arm, wink | من رجلٍ ينطفئُ بعدَ الظهر… إلى رجلٍ يُكمِلُ يومَه. | «من 😮‍💨 إلى 💪» |
| end | cta | the pack, «زخم», «الدفع عند الاستلام», the order button | اطلبه الآن… والدفع عند الاستلام. | |

Cast: one character, the pack's `anim-05` (a Saudi man about 40), renamed Fahd, with one `look` line repeated in every
prompt. Audience tag: «للي تخلص طاقتهم قبل العصر».

## plan.py (step 3)

First run: 2 ❌.
- «little» in a timeline ("the balloon lifts a little") was flagged as young wording. The check was too broad; it now
  looks for "little girl" / "little boy".
- No product photo: the made-up product has none. A real student brings one (required input).

Then only the product photo ❌ was left: 5 stills (free), 5 clips ≈ 32 credits at 360p (≈ 64 at 720p), estimated
36.7 s.

## Stills (step 4): refused by Flow
All 5 stills failed at once with «Flow has no "9:16" option for the current mode/model», and a plain sachet image for the
missing product photo failed with «… no "1:1" option». This is Flow's change of 2026-12-11 that the cloning skill had
already met (no 9:16 or 3:4 images). So the skill changed: by default (`"frames": "references"`) each clip is drawn from
its cast images and the product photo, the `still` line becomes the prompt's opening frame, and the first clip, made
alone, is the check the stills used to be. plan.py on the same story: 1 ❌ (the product photo), no stills, 5 clips
≈ 32 credits at 360p, 36.7 s.

## vo.py (step 5)

Fish library narrator «ناسيونال جيوغرافيك», speed 1.15, free model; all 9 lines in about a minute.
- «فنجانٌ رابع» came out «رابعاً»: the formal ending the gotchas warn about. Reworded to «الفنجانُ الرابع…».
- Three lines ran into the next one in the timing table (the line after a long one, the product card's line, the end
  card's line). Fixed by a shorter line 2, line 3 moved to 3.2 s, the card 5.6 s, the end card 3.6 s. Then: "Every line
  fits."
- Whisper spells «اطلبه» as «اطالبه»: ⚠️ only, the line is right.

## sounds.py (step 9)
"balloon deflate": two CC0 effects from Freesound (2.4 s and 3.6 s) with their credits. The first run failed with
HTTP 401: Openverse answers more than 20 results a page only with a key, so the script now asks for 20.

## Where it stopped
At the credit stop (step 6). No clip was made: the credits of that night were for the short-podcast real run only. The
edit itself (assemble.py) was tested on the Maral Gel episode 2 clips, narration and sounds instead: 40.5 s, the same
shot starts as the original edit, all 10 lines found, −14.2 LUFS (`references/past-animations.md`).
