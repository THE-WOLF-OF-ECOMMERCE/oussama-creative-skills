# Oussama's animated ads: what they did, and what came of them

Two products, two rounds, then Oussama's spec for how he makes these ads (2026-12-13). Every rule of this skill comes
from one of them. They are here to learn from, not to copy: the products' claims belong to those products.

**The main reference for quality and storytelling is the sugar stories** (Oussama, 2026-12-13): their full scripts are
in `examples/` (`noura-three-spoons.md`, `um-saud-his-day.md`, `abu-mishari.md`).

## The spec (2026-12-13)

Oussama, paraphrased: always 3D. A character has a problem in their daily life; they try to deal with it and it
doesn't work; then the story teaches what the problem is, why it happens and what's behind it ("this is not just a
story, it teaches"); the character finds the product and is shown using it; after, the problem is solved and they live
a better life. The character tells their own story in the first person, replacing the third-person default, without
the problem that sank the Maral first-person cut. The voice is not always «ناسيونال جيوغرافيك»: by default a natural
voice that fits the character, chosen by the student from 3–4 concrete suggestions. The proof is scientific evidence:
real studies only, soft wording, a sources list sent with the video, and no claim where no study is found. Kept from
the first version of this skill: effects on the beats, music, plan.py's pricing, the first-clip check, the edit.

## Overview

| Ad | Date | Story | Voice | Length | What came of it |
|---|---|---|---|---|---|
| «أبو مشاري والأكل» (السكر الأمثل) | 2026-11-17 | comedy → a sad moment with his daughter → the drink → lunch without the slump | first person, the hero (Gemini voice "Achird", "funny warm storyteller") + Omni's own sounds and music | 59.5 s | Script and avatar validated; no verdict on the video recorded |
| «ثلاث ملاعق» (السكر الأمثل) | 2026-11-17 | a daughter and her father; the same flower mug from her childhood to the drink | first person, the daughter (Gemini "Sulafat", "warm, brisk natural pace") + music | 61.9 s | **Liked:** «NADIII HAD VD 3JABNI» (22:00, on delivery), then: the scripts so far are too general |
| «يومه مع السكر» (السكر الأمثل) | 2026-11-17 | a diabetic's day hour by hour (02:00, 03:30, 07:00…), told by his wife | first person, the wife (Gemini "Gacrux", "worried loving wife") + music | 60.3 s | Script approved: «MZYAN 3JBNI SCRIPT DKHLTI DAKCHI KAML» |
| Maral Gel, silent | 2026-12-04 | a husband disappoints, sees the gel, comes out confident, she is pleased | none | 39.6 s | Asked for a voice-over |
| Maral Gel, first-person VO | 2026-12-04 | the same, the husband tells it | first person, Gulf, no music | 39.6 s | **Rejected:** «عيان بزاف»: wanted a documentary voice, effects, music |
| Maral Gel, documentary cut | 2026-12-04 | the same | **documentary narrator**, effects on every beat, music | ~39 s | **Approved:** «هادي مزيانه»; then asked for a story that shows what the product does |
| Maral Gel episode 2 «الحبل» | 2026-12-04 | a limp rope and an hourglass come back changed | documentary narrator, trailer-like, effects, music | 40.5 s | Delivered; no verdict recorded |

## The brief for animated stories (2026-11-17)

Oussama, paraphrased: make it pro; give me the script idea to validate first, then the frames; focus a lot on emotion;
when the video ends the viewer must know what their problem is and be convinced; 40–60 s; avoid the mistakes of before:
cuts that aren't clean, the character cut off before finishing, long gaps between clips. Later the same day: the scripts
were good but too general ("tired after meals" fits any ad); the detail that stops the viewer is the exact moment they
live every day (the third glass of water at 2 a.m., "I count his trips instead of sleeping"). Every problem may be shown
in the story; only the product may not be said to remove it.

→ Script first, then characters, then stills, then clips (this skill's order). The real, specific detail of the problem
in every shot (`story.md`). 35–60 s. Clean dissolves, no gaps (assemble.py).

## «ثلاث ملاعق» (2026-11-17): the one he liked

> وأنا صغيرة، كان أبوي يقول لي: حطي لي ثلاث ملاعق سكر… وأنا أحط خمس. … كبرت… ويوم جاه السكر، أول شي انمنع منه…
> شاي بنته. … وصارت عندي ملعقة جديدة أحطها له… والصبح يشربه قبل الأكل… ويقول نفس الكلمة: أحلى كوب بالدنيا.

- **One object carries the whole story:** the same flower mug, from her childhood to the drink. The viewer needs no
  explanation; the picture tells it. This is the prop rule, in a moving story instead of a comedy.
- A light opening (a child's joke), the sadness in the middle, happy tears at the end; a callback line.
- 12 shots, 9:16, Omni Flash at 360p, stills first (free), the voice recorded first and the clips cut to it.

## «أبو مشاري والأكل» and «يومه مع السكر» (2026-11-17)

- Abu Mishari: comedy first (he looks at the kabsa like a lover, the glucose meter screams like an alarm), then the
  hard moment (he says no to his daughter's birthday cake), then the drink and the payoff (he plays with her after lunch
  instead of sleeping).
- What these three had that the spec now asks for: the attempt (Noura refuses «خلطة عطار», Um Saud «ولا أبي خلطات
  عطار»), the product used on screen (the spoon in the mug at night, the drink before the meal), life after. What they
  lacked: an education beat (they named the ingredients and «بنسب مدروسة», but never explained the problem) and studies.
  Their voices came from Gemini through flow-mcp's narrate tool; the pack now offers Gemini voices as an option next to
  Fish Audio, its default (Oussama, 2026-12-13). Their read-out disclaimer («مو بديل عن علاجه») is now in the caption, not the voice (shared
  rules).
- «يومه مع السكر»: the hour on screen in every shot, one real symptom per hour, the biggest fear (his brother's foot),
  the decision, the routine, the same hour again (14:00) changed. The same "comes back changed" idea, with time.

## Maral Gel (2026-12-04): the documentary narrator, then the props

Silent cut: an Emirati couple in a villa, 3D feature-film style, 7 shots of 6–8 s, each from a still. Flow refused the
bedroom shot as "harmful content related to minors": the big-eyed cartoon wife read as too young. The fix was to redraw
her unmistakably adult (tall, cheekbones, lipstick, earrings, matte skin, no blush) and redo every shot she was in; the
shot then passed first time, with "bedroom" kept out of its title line.

First-person voice-over (the husband, Gulf, Fish voice "Sultan", the clips' own sound only, no music, no added
effects): «عيان بزاف». Oussama wanted a voice "like a documentary", sound effects and a music bed. The note written
then: "a calm first-person voice over a cartoon with no score feels flat; the documentary narrator over the comedy
gives drama and contrast, and the effects and music carry the energy."

**What sank it, and how this skill avoids it** (the spec asks for exactly this): the first person was not the
problem, since the sugar stories were first person too and one was liked. What sank it was a calm voice standing alone
over a silent cut: no score, no effects, nothing to give the comedy its contrast. So: a music bed and an effect on
every beat, always (assemble.py stops without music); the student hears 3–4 voices say the first line and picks one
with feeling (voices.py); and the lines are written with the story's emotion (comedy, the hard moment, warmth), as in
the sugar stories, not read flat. The documentary cut (narrator «ناسيونال جيوغرافيك», Standard Arabic, third person, deadpan;
a trailer boom on the hook, a wah-wah trombone as she walks off, a «ding» on the idea, a doorbell, a sparkle as he comes
out, a shimmer on the wink) was approved.

> هذه… أخطرُ نظرةٍ في حياةِ الرجل. / راشد، خمسةٌ وأربعون عامًا… يستعجلُ في كلِّ شيء. / حتى رصدَ مارال جل. / …
> اطلبه الآن… والدفع عند الاستلام.

Then: "the video doesn't show what the product does exactly. She holds up something limp and bent, tells him 'this is
you', a thumbs-down behind his back; be a bit aggressive." → episode 2:

| Shot | Prop or gesture | Narration |
|---|---|---|
| hook | she lifts a limp rope, points at it, then at him | في نظرِ مريم… هذا هو زوجُها. |
| problem | his hourglass empties in one second; her yawn; thumbs-down behind his back | ضعيف… وينتهي قبل أن يبدأ. |
| product | the tube on a card, three words popping in: قوّة · تحكّم · 10 دقائق قبل | حتى جرّب مارال جل. قليلٌ منه… قبل عشرِ دقائق. |
| after | he pulls the rope: rigid like steel; she taps it: it rings like metal | أولًا… القوّة. / قوّةٌ… لم تعرفها من قبل. |
| after | the sand barely moves; the clock hands spin | ثانيًا… الوقت. / وهذه الليلة… طويلة. |
| after | she raises his arm like a champion; thumbs-up | من إبهامٍ للأسفل… إلى بطلِ البيت. |
| after | he winks with the tube | مارال جل… القوّة والوقت، بين يديك. |
| end card | | اطلبه الآن… والدفع عند الاستلام. |

- On screen: «هذا زوجي… بالضبط 👎» on the hook, «من 👎 إلى 👍🔥» on the champion shot, «هذا زين 😉» on the wink.
- Effects on every beat: droopy whistle, record scratch, whoosh, ding, yawn, sad trombone, bass hit into the product,
  a pop per word, whip crack, boing, metal clang, wolf whistle, fast ticking, harp, boxing bell, crowd cheer, door slam,
  shimmer, whoosh into the end card. Music: "Sneaky Snitch" (Kevin MacLeod, CC BY 3.0).
- Review risk, noted then: the limp-then-rigid rope is the strongest image and also the one review may read as
  innuendo. The rope shots were kept separate so a safer prop (a wilted rose that stands up) could replace them.
- Oussama's own choices for this intimate product: his avatar for the wife (in her own outfit), brighter rooms, and
  more innuendo («الفيديو +18»), suggestive and never explicit. These are this product's, not defaults.

The edit test of this skill (`assemble.py`) rebuilt episode 2 from its clips, narration, effects and music: the same
shot starts as the original build, 40.5 s, every narration line clear in the final mix, −14.2 LUFS.
