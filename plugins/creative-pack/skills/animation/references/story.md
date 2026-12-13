# Writing the story

A cold viewer scrolls past. In the first second they must see their own problem, played by a cartoon character, and
hear a narrator who makes it a little dramatic. By the end they must have seen the effect, not been told about it.

## The beats

| Beat | Shots | What happens | The narrator |
|---|---|---|---|
| `hook` | 1 | The problem in one picture: the prop at its worst, a gesture at the character ("this is you"), an eye-roll | One short line, at once (0.1–0.3 s): «هذه… أخطرُ نظرةٍ في حياةِ الرجل.» |
| `problem` | 1–2 | The pain, the exact moment the viewer lives every day; a thumbs-down, a yawn, a slump | Third person, dry: «ضعيف… وينتهي قبل أن يبدأ.» |
| `product` | 1 | The product, named; how it works or how it's used, in one line. A product card (the pack, 2–4 words popping in) or a shot with the pack | «حتى جرّب مارال جل. قليلٌ منه… قبل عشرِ دقائق.» |
| `after` | 2–4 | The same prop or gesture, changed. Reactions. A champion moment. A wink with the pack | «أولًا… القوّة.» «من إبهامٍ للأسفل… إلى بطلِ البيت.» |
| `cta` | end card | The product, COD, the order button; the audience named again if it fits | «اطلبه الآن… والدفع عند الاستلام.» |

The end card isn't a shot: it is `end` in story.json, and the edit builds it from the product photo.

## The prop (the heart of the story)

- One or two props, **set up in the hook or the problem and paid off after the product**. The viewer must read them
  without a word: a limp rope that hangs (weakness) → rigid like steel and rings like metal (strength); an hourglass that
  empties in one second (too fast) → sand that barely moves (time); the same mug from childhood → the same mug with the
  drink («ثلاث ملاعق»); the same hour on screen (14:00 asleep on the sofa → 14:00 out with the children).
- Pick a prop for the product's real effect, from the student's facts. A prop never promises a cure: it shows a feeling
  (energy, lightness, confidence, calm), not a healed body part.
- Gestures that read at once: pointing at the prop and then at the person, thumbs-down behind someone's back, a yawn and
  a glance at the wrist, eyes wide and jaw dropped, a champion's raised arm, a wink at the camera.
- For a product where review may read the prop as innuendo, keep its shots separate so a safer prop can replace them in a
  second version without touching the rest (a wilted rose that stands up and blooms).

## The narrator

- Third person, Standard Arabic (fuṣḥā), the tone of a nature documentary: calm, deep, dry, a little dramatic over the
  comedy. Short sentences with a pause «…» in the middle. One to three lines per shot.
- About 2 words a second (Fish voice «ناسيونال جيوغرافيك» at speed 1.15). A 6 s shot holds 6–10 words; leave a beat of
  silence for the sound effects to land.
- The first line starts at once (0.1–0.3 s) and names the problem or the audience.
- The narrator never claims a cure and never reads a disclaimer (shared rules). The disclaimer goes in the caption when
  the landing page lacks it.
- The last line is the CTA, on the end card: «اطلبه الآن… والدفع عند الاستلام.» (or «اطلبيه…» for a women's product).

## Specific, not general

"Tired after meals" fits any ad. The detail that stops a viewer is the exact moment they live: the third glass of water
at 2 a.m., counting his trips to the bathroom instead of sleeping, the phone held at arm's length because the letters
blur. Put one such detail in every problem shot (Oussama, 2026-11-17).

## On screen (ours, in the market's dialect, Thmanyah)

- `audience_tag`: the group, for the whole video («للمتزوجين», «لمرضى السكر وأهاليهم», «للي تخلص طاقتهم قبل العصر»).
- The hook banner (`"style": "hook"`), 0.1 s to the end of the hook shot: what the picture says, in the market's
  dialect, with one emoji at most («هذا زوجي… بالضبط 👎»).
- A sticker word on the payoff and on the wink («من 👎 إلى 👍🔥», «هذا زين 😉»).
- The product card's 2–4 words: the effect or the use, short («قوّة» «تحكّم» «10 دقائق قبل»).
- Health products: on-screen text names a group, never the viewer's own condition (shared rules).

## Compliance

- No cure, treatment, pain-removal or guarantee wording, in the narration or on screen (plan.py checks the usual words).
- No body parts in pain, no genital or medical imagery, no clinic, no doctor in scrubs (shared rules).
- Intimate products: suggestive, never explicit, adults unmistakably adult. Keep the riskiest prop in its own shots.
- Real proof only, from the student, word for word. A story ad can work with none.

## Length

6–8 shots of 6–8 s, cut to 4–7 s each, plus a 3 s end card: 35–60 s. plan.py estimates it before anything is made, and
vo.py shows every line against the room it has.
