# Prompts: characters, stills and silent clips

Every still and clip prompt is built by `scripts/plan.py` from story.json; this file shows the templates and why each
part is there. Sources: the Maral Gel animation prompts (`prompts.py`, `prompts_ep2.py`, 2026-12-04), built on Oussama's
Omni master template (2026-11-21), and the السكر الأمثل stories (2026-11-17).

## Character sheet (free images, step 2)

One Flow image per option, `type: "image"`, 1:1, 3–4 options per character, the student picks one. Images need a
flow-mcp that knows Flow's December image menu (SKILL.md, Gotchas):

```
Stylized 3D animated feature-film character, full body, standing, neutral pose, plain warm beige background.
{NAME}: {AGE} {NATIONALITY} {man/woman}, {BUILD}, {FACE: beard, eyes, cheekbones, makeup}, {HAIR or HEADWEAR},
{OUTFIT with colours}. {ONE EXPRESSION that suits the story}. An unmistakably adult face and adult proportions.
No text, no letters, no logos.
```

- Adults: give the age as a number and describe a mature face (cheekbones, jawline, lines at the eyes for older
  characters, makeup for women). Never "young", "girl", "slim", "petite", "cute", big childlike eyes, or blush. Flow
  refused a young-looking wife in a bedroom story (2026-12-04); the adult redesign passed first time.
- One `look` line per character, written once in story.json and repeated word for word in every prompt, keeps the
  face and outfit from drifting: «Rashid (Emirati man about 45, stocky with a slightly round belly, short black beard with
  grey at the chin, white kandura, white ghutra, black agal)».
- `keep`: what must never move, as a sentence: «The man's white ghutra and black agal stay on his head.»
- A student's own character image is used as it is (shared rules on avatars). For a woman in her own outfit, keep the
  outfit the student chose.

## The still (only with `"frames": "stills"`)

Stills are off by default (SKILL.md step 5): each clip is drawn from its cast images. When the student brings
vertical stills, or asks for stills made in Flow (free 9:16 images, with an up-to-date flow-mcp):

```
Stylized 3D animated feature-film still, vertical 9:16, {LIGHT}. {STILL} Characters: {LOOKS}. Draw every character
exactly as in the reference images: the same face, hair, outfit, build and proportions. Cinematic composition with room
for the action. No text, no letters, no numbers, no captions and no logos anywhere in the picture.
```

- References: the images of the characters in the shot (Flow takes 3), plus the product photo when the shot shows the
  pack, plus `style_ref` if the student gave a style picture.
- `{STILL}` is the clip's first moment: who stands where, the prop in its state at the start, the room. Leave space for
  the action (a door to walk through, room to raise an arm).
- Brighter rooms read better on a phone; "not too bright" (Oussama, 2026-12-04).

## The silent clip (credits, step 7)

By default (`"frames": "references"`) each clip is drawn from its reference images: the cast images of the shot, the
product photo in product shots, and `style_ref` (Flow takes 3). The lines that change from the stills version:

```
Quality / Fidelity Lock: … as the reference images. …
Reference: the reference images show {LOOKS}; the product, exactly as in its photo. Draw every character exactly as in
them: the same face, hair, outfit, build and proportions.
Opening frame: {STILL}.
Camera: static, locked-off at eye level, the same framing as the opening frame for the whole shot. …
```

With `"frames": "stills"` the clip starts from the still (`first_frame`) instead:

```
Create one {D}-second vertical 9:16 shot. {TITLE}
Quality / Fidelity Lock: Keep exactly the same stylized 3D animated feature-film rendering, character designs, outfits,
setting, {LIGHT} and colours as the starting frame. Smooth, polished CG animation motion with clear, expressive cartoon
acting. No change of style or level of realism.
Reference: the starting frame. Keep {LOOKS} exactly as drawn there.
{SCENE}
Camera: static, locked-off at eye level, the same framing as the starting frame for the whole shot. One continuous take,
no cuts, no zoom.
Performance / Action timeline:
0.0-1.5 s: …
1.5-3.5 s: …
3.5-6.0 s: …
{PRODUCT, or "Product: no product in this clip."}
Audio: No dialogue, no speech, no words, no singing, no narration, no music. Only the natural sound effects of the action
and quiet room tone{, the sounds of this shot}.
Style: Stylized 3D animated feature-film {TONE}. Silent storytelling: every feeling reads from faces, gestures and body
language.
Negative Constraints: Nobody talks and nobody moves their lips as if speaking. No text, no captions, no subtitles, no
logos. No face morphing, no identity drift, no change of outfits, no flicker, no warped hands, no extra fingers. No new
characters appear. {KEEP}
```

Why each part:
- **The still is the first frame**, never a reference: it fixes the faces, the outfits, the room and the framing.
  Without stills, the cast images and the `look` line carry the faces and outfits, and the `still` line the framing:
  check the first clip before queueing the rest.
- **A timeline with seconds**: one action per step, a start and an end. Omni follows it closely in 6–8 s.
- **Static camera**: the edit adds its own slow push; Omni's own moves change the framing between shots.
- **Silent**: the character's voice-over tells the story. Lips that move look like a dubbing mistake.
- **The product line**: «the black tube … stays upright with the cap at the bottom in every frame and is never turned
  over»; the label faces the camera. Omni turns packs over and redraws labels otherwise. Name the pack's shape as the
  photo shows it: "stick sachet" over a photo of a wide sachet came back as a thin stick pack (zakham test).
- **The prop's state, not a move toward it.** "A deflated balloon … sags lower" came back as a full balloon floating
  over the desk that sank out of frame, next to a second, limp one (zakham test, 2026-12-13). Describe the state it is
  already in and keep it still: «a balloon with almost no air left in it, soft and wrinkled, rests on the floor beside
  his chair … lies still on the floor». The prop moves only in the shot where it changes (the drink → it fills).
- **The title line** names the beat in a few words. Keep words that trigger refusals ("bedroom") out of it; say "the
  carved wooden door" in the scene instead.
- **{TONE}**: "comedy short, warm and family-friendly" (default), "emotional family story, warm and tender", or for an
  intimate product "comedy short, cheeky adult humour between a married couple".

## Education shots (no cast)

The education shows what the problem is and why it happens, in the film's own 3D style: a playful world inside the
body, never a medical one. plan.py builds them like any clip, with `"cast": []`: the prompt keeps the film's style
("as every other shot of this film"), and the negatives say "No people appear".

**One style for every shot inside the body.** plan.py adds the same style line to each one (an education shot with no
cast, or any shot with `"inside": true`), after its scene:

```
Inside-the-body style, the same in every inside-the-body shot of this film: a soft, rounded, toy-like 3D cartoon world
in warm pink and peach, with smooth glowing panels, soft cables and simple friendly shapes; no metal, no brass, no
gears, no pipes, no steampunk, no realistic machinery. Nothing medical, nothing realistic, no blood, no organs.
```

`"inside_style"` in story.json replaces the look (the part before "Nothing medical") for the whole story. The scene
says what is there (a control room in the head, a cell); the style line says how it looks, so don't give one inside
shot its own colours or materials. In the zakham test the head's soft pink control room (s04) and a cell written as
"a small factory with conveyor belts … soft blue and warm orange light" (s05) came back in two styles, the cell a brass
steampunk workshop (Oussama, 2026-12-13: every inside shot in one style, with a style line in each prompt).

```
"still": "Inside a stylized cartoon head drawn as a cosy control room: a round red warning lamp with a sleepy face glows on the wall."
"scene": "Scene: a playful 3D cartoon control room inside a head, cables and small glowing panels on the walls; nothing medical, nothing realistic, no blood, no organs."
"timeline": ["0.0-2.0 s: the warning lamp blinks slowly.", "2.0-4.0 s: a small round coffee-bean character runs in and covers it with both hands.", "4.0-6.0 s: the red glow keeps leaking out between its fingers."]
```

- **One idea per shot,** the one its line says: the lamp is the tiredness signal, the bean is the coffee covering it.
- **"nothing medical, nothing realistic, no blood, no organs"** in the scene: the shared rules forbid discomforting
  images, and a realistic organ is one.
- **A slow glide** (`camera`) suits a look inside a cell; the rest stays static.
- These shots have no reference image, so they can drift from the cast shots' look: check the first one on the sheet,
  and if the style drifts, add `style_ref` (a frame of the film) to the story.

## Lengths and cost

6 s is the default length. Use 8 s only for an action that needs it (a rope pulled rigid, a walk across the room).
plan.py sends `duration` with every clip, 6 included: flow-mcp sets the length only when it is sent, and Flow keeps the
last length it was set to (after one 8 s clip its composer stayed on 8 s, 2026-12-13). Omni 1.2 Flash costs 1 credit a
second at 360p (6 s = 6, 8 s = 8 in the pack's runs) and 3 a second at 720p (flow-mcp's price table), up to 10 s.
Flow's own quote is checked against `max_credits` before anything is spent.
