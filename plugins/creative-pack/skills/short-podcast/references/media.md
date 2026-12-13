# Media: the pictures that explain

The avatar carries the voice; the media make the explanation visible. In Oussama's one-person podcast (pod-host-cta,
2026-11-18) about ten full-screen 3D cut-ins (bread racing sugar into a blood vessel, ten spoons of sugar, an eye,
a clock and an hourglass, a plate in eating order, a fibre web catching sugar, trust icons, a glass at night and in the
morning) filled about 40% of the video while his voice kept going. He liked the 3D explainers; the script, not the
media, was the problem.

## Rules
- **Moving clips only.** Every media clip is a Flow text-to-video clip. Stills with Ken Burns moves and hard cuts were
  rejected ("everything came out on its own"). Flow now refuses 9:16 stills anyway (2026-12-11).
- **One clip per beat, never the same clip twice** in a video (assemble.py refuses a repeat).
- **Full screen, cut in over the voice.** Each cut-in dissolves in and out (0.3 s) while the avatar keeps talking, about
  2–4 s each, about 40% of the video in all. The avatar is on screen for the opening words, the recommendation and the
  CTA: the viewer needs to see who is talking to them.
- **No text, letters or numbers** in any clip (Omni burns garbled text). Numbers, sources and keywords are our overlays.
- **Nothing discomforting:** no body parts in pain, swollen veins, wounds, amputations, fluids, genitals, microscope or
  sperm shots (shared compliance). Show a complication with a symbol (a clock, an hourglass), not the body.
- **No doctors, scrubs, clinics or labs with people in coats.** No AI person looking into the lens.
- **No cure on screen:** no "diseased organ → healed organ", no medical before → after.

## By beat

| Beat | What the clip shows | Example (pod-host-cta, sugar) |
|---|---|---|
| hook | **The hook image:** the problem, supporting the shocking fact. Cut in after the first ~1 s, so the viewer first sees the person | bread and sugar cubes racing into a blood vessel, the bread ahead |
| problem | 3D renders of what happens inside: the organ, the cell, the process going wrong, calm and clean | ten spoons of sugar pouring into a blood vessel; a single spoon beside them |
| solution | One clip per ingredient: the raw ingredient (root, leaf, powder, crystal) or its action in a render | a golden fibre web catching sugar cubes in a blood vessel |
| recommend | By default **no product**: keep the avatar on screen, or show the ingredients together. With `show_product`: product b-roll, from the first recommendation line on | the pouch with gum arabic and olive leaves orbiting it (made when product shots were still allowed early) |
| cta | The avatar, with the order button | |

## The product (only when the student asks)
- Off by default. The student asks → `"show_product": true` in pod.json and their product photo in `product_photo`.
- Only in media cut-ins, never in the avatar clips, and never before the first `recommend` line, even if the student
  asks for it earlier. plan.py and assemble.py both refuse an early product shot.
- A product clip takes the product photo as a reference image; plan.py adds the label lock (same text, no flip, the
  pack stays still). Check every frame: the label must not change.

## Prompt templates
Write one prompt per clip, one subject and one action with a start and an end, one slow camera move. plan.py adds the
`omni-media` ending from `omni-master.md` (vertical, no text, no logos, room tone only).

**3D explainer** (the pod-host-cta style):
```
Premium stylized 3D explainer animation, glossy and clean, cinematic lighting, <background colour>. <one object or
process and what happens to it, start to end>. <Slow push-in. | Slow orbit.>
```

**A real ingredient:**
```
Realistic macro shot, raw phone-video look: <the ingredient> on <a surface> in warm side light, <one small movement:
dust rising, a leaf settling>. No hands, no people. Slow push-in.
```

Real pod-host-cta prompts (as stills then; now written as video):
- "A dramatic race: a slice of white bread and a small pile of white sugar cubes speed along two glowing parallel tracks
  into a translucent red blood vessel tunnel, and the slice of bread is clearly ahead, leaving a glowing trail."
- "A large elegant 3D wall clock with a sweeping second hand floats beside a tall glass hourglass with red sand running
  through it, tense dramatic mood, dust particles in the light. No numbers on the clock face, only tick marks."
- "A top-down round white plate divided into three portions: fresh green salad, grilled chicken pieces and white rice;
  three glowing curved arrows show the eating order going from the salad to the chicken to the rice."
- "Inside a translucent red blood vessel, a delicate glowing golden web of soluble fiber strands stretches across the
  flow and catches many small white sugar cubes, holding them back so only a few pass through slowly."

The test run's seven prompts (energy, 4 ingredients) are in `examples/energy-test.md`.

## Check every media clip
```bash
ffmpeg -v error -i podcasts/p1/media/m01.mp4 -vf "fps=2,scale=200:-2,tile=6x2" -frames:v 1 podcasts/p1/work/m01-sheet.jpg
```
Look at every frame: no text or letters, no morphing, nothing discomforting, the product only where allowed and with
its label unchanged.
