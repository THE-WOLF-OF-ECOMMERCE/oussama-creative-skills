# Writing the story

A cold viewer scrolls past. In the first second they must see their own problem, played by a 3D character who tells it
in their own words. By the end they must know what their problem is and why it happens, have seen the product used,
and have seen the effect, not been told about it. Oussama's spec (2026-12-13): "This is not just a story, it teaches."

## The beats

| Beat | Shots | What happens | The character says (Gulf example) |
|---|---|---|---|
| `hook` | 1 | The problem in their daily life, in one picture: the prop at its worst, a slump, an eye-roll | Their first words, at once (0.1–0.3 s), carry a common wrong belief or a shocking fact, true and sourced, in their own story: «أنا فهد… وكنت أحسب خبز البر ما يرفع السكر.» Before 2026-12-21 the hook only named the moment («أنا فهد… والساعة ثنتين الظهر، وأنا خلصت.») |
| `problem` | 1–2 | The exact moment the viewer lives every day | «أقرأ نفس الإيميل ثلاث مرات… وما أفهم منه شي.» |
| `attempt` | 1 | What they tried against it (coffee, a herbalist's mix, a habit) and how it failed; thumbs-down | «جربت القهوة: الفنجان الرابع… وصحصحة دقيقة وبس.» |
| `education` | 1–2 | What the problem really is, why it happens, what's behind it: a playful 3D look inside (a control room in the head, a cell as a little factory) | What they found out: «وعرفت: القهوة ما تعطيك طاقة… تسكّت إشارة التعب بس.» |
| `solution` | 2 | They find the product (the product card, its ingredients popping in) and are **shown using it** (pouring, drinking, applying); what the studies show | «لقيت زخم…» / «ودراسات بيّنت إن المغنيسيوم وبي اثنعش… تساعد تقلّل التعب.» |
| `after` | 1–3 | The problem solved, a better life: the same prop or gesture, changed; thumbs-up, a champion moment | «واليوم؟ الساعة ثنتين… والبالون فوق، وأنا معه.» |
| `cta` | end card | The product, COD, the order button; the audience named again | «إذا طاقتك تخلص قبل العصر… اطلب زخم الحين، والدفع عند الاستلام.» |

The end card isn't a shot: it is `end` in story.json, and the edit builds it from the product photo. The product card
is a `solution` shot with `card`. It names the product; a clip of the character using it is still needed.

## The voice: the character tells their own story

- **First person («أنا»).** The one who lives the problem tells it, or someone who lives it beside them: the sugar
  stories were told by Abu Mishari himself, by Noura about her father, by Um Saud about her husband. «جربت… عرفت…
  لقيت… صرت…».
- **The market's dialect**, the character's own way of talking (Saudi Gulf for the Gulf: «ثنتين», «شي», «الحين»). Short
  sentences with a pause «…» in the middle. One line per shot, two at most.
- **Emotion carries it.** Comedy first, the hard moment in the middle, warmth at the end («ثلاث ملاعق»: a child's joke,
  the father refusing his daughter's tea, then «أحلى كوب بالدنيا» again). A flat, calm read over a cartoon is exactly
  what was rejected for Maral Gel («عيان بزاف»): with the music and an effect on every beat, the voice has to carry the
  feeling the picture shows.
- **The education is what they found out**, in their words: «وعرفت…», «بعدين فهمت…». Facts, not slogans, each with a
  source (`studies`).
- About 2 words a second (the Fish voices tested ran 1.7–2.3; vo.py measures the chosen one). A 6 s shot holds 8–10
  words; leave a beat of silence for the sound effect to land.
- **A documentary narrator** (third person, Standard Arabic, «ناسيونال جيوغرافيك») only if the student asks for one:
  set `"person": "third"` in `narrator`. The Maral Gel documentary cut was approved that way.
- Never a claim of use for a real person, never a cure, never a disclaimer read in the voice (shared rules).

## The education

The beat that makes the viewer understand, and the one most ads skip.
- **What the problem is, why it happens, what's behind it,** in 1–2 lines and 1–2 shots. One idea per shot: "coffee
  covers the tiredness signal" / "every cell makes its own energy, and needs minerals and vitamins for it".
- **Show it in the film's own 3D style:** a playful look inside (a control room in the head with a warning lamp, a
  cell as a small factory whose shelves are empty). Nothing medical, no realistic organs, no blood, nothing in pain
  (shared rules: discomforting content).
- **Every fact has a source** in `studies`, even the ones about the problem (what caffeine does). Then the solution
  answers the education: the ingredients are what the cell was missing.

## Studies: the proof of an animation

- **Only real studies.** The student's own, or found with a web search with a real source: an official health-claim
  register, a systematic review or meta-analysis on PubMed, a public health agency. Read what the source found (its
  abstract or conclusion), not a seller's page about it.
- **Soft, accurate words:** «دراسات بيّنت إن المغنيسيوم يساعد…», «يساهم في تقليل التعب». Never «أثبتت», «مثبت علمياً»,
  "cures", "100%". The wording never goes past what the source says: a small effect stays «يساعد».
- **No numbers of your own:** never "20 studies", never a percentage. A figure only if the source gives it, word for
  word (`"figure"` in its entry).
- **Name the ingredient** in the line that cites the study, so the viewer and plan.py know what it is about.
- **No real study, or none that fits:** say so to the student, write it in `studies` with `"none"` and why, and the ad
  claims nothing for it. Example: a review found less fatigue with CoQ10 alone but not in mixed products, so in a
  four-ingredient sachet CoQ10 is named as an ingredient and nothing more.
- **The voice says «دراسات بيّنت», never the authority.** When the source is a health-claim register or an agency
  (EU Regulation 432/2012, EFSA), the line still says «دراسات بيّنت إن…»; the authority's name stays in `sources.md`
  (Oussama, 2026-12-13).
- **`sources.md` goes to the student with the video:** every study, its link, what it found, the line that cites it.

## The prop (how the viewer sees the effect)

- One or two props, **set up in the hook or the problem and paid off in the after**. The viewer reads them without a
  word: an orange balloon tied to his chair, limp at 2 pm → floating high at 2 pm; the same flower mug from childhood to
  the drink («ثلاث ملاعق»); the same hour on screen (14:00 asleep on the sofa → 14:00 out with the children, «يومه مع
  السكر»); a limp rope → rigid (Maral Gel).
- The attempt can use the same prop: the coffee makes the balloon puff for a second, then it flops again.
- A prop shows a feeling (energy, lightness, confidence, calm), never a healed body part.
- Gestures that read at once: pointing at the prop and then at the person, thumbs-down behind someone's back, a yawn and
  a glance at the wrist, a champion's raised arm, a wink at the camera.
- For a product where review may read the prop as innuendo, keep its shots separate so a safer prop can replace them.

## Specific, not general

"Tired after meals" fits any ad. The detail that stops a viewer is the exact moment they live: the third glass of water
at 2 a.m., counting his trips to the bathroom instead of sleeping, the phone held at arm's length because the letters
blur, the same email read three times. Put one such detail in every problem shot (Oussama, 2026-11-17). Every problem
may be shown; only the product may not be said to remove it.

## On screen (ours, in the market's dialect, Thmanyah)

- `audience_tag`: the group, for the whole video («للي تخلص طاقتهم قبل العصر», «لمرضى السكر وأهاليهم»).
- The hook banner (`"style": "hook"`), 0.1 s to the end of the hook shot: what the picture says, one emoji at most
  («الساعة 2 وخلصت طاقتي 😮‍💨»).
- One keyword pill on each education shot («القهوة تسكّت إشارة التعب»), and one on the studies line, naming the
  ingredients («دراسات: مغنيسيوم · بي 12 · جنسنغ تساعد ضد التعب»).
- A sticker word on the attempt's failure and on the payoff («القهوة الرابعة… 👎», «من 😮‍💨 إلى 💪»).
- The product card's 2–4 words: the ingredients or the use, short.
- Health products: on-screen text names a group, never the viewer's own condition (shared rules).

## Compliance

- No cure, treatment, pain-removal or guarantee wording, in the voice or on screen (plan.py checks the usual words).
- No body parts in pain, no genital or medical imagery, no clinic, no doctor in scrubs (shared rules). The education's
  look inside stays a cartoon world.
- Intimate products: suggestive, never explicit, adults unmistakably adult. Keep the riskiest prop in its own shots.
- Proof: the studies (real, linked, soft), and any orders or reviews only as the student gives them, word for word.

## Length

8–10 shots of 6–8 s (10 s for a solution shot that shows the use and the studies line), cut to 5–9 s each, plus a
4–6 s end card: 35–60 s. plan.py estimates it before anything is made, and vo.py shows every line against the room it
has.
