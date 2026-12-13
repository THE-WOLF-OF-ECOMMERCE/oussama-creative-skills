---
name: animation
description: Make a 35-60 s animated story ad. 3D cartoon characters act out the viewer's problem with a prop or gesture, the product comes in, and the same prop comes back changed (before → after). A deep documentary narrator tells it in the third person, with a sound effect on every beat and a music bed. Silent Omni clips come from Google Flow, drawn from the characters' images, the narrator from Fish Audio, sounds from Openverse, and the edit runs locally. Use when the student asks for an "animation", «انيميشن», «أنيميشن», «كرتون», a 3D or cartoon story, "anim story", "dir liya animation", or a story ad with characters. Not for a talking expert (short-podcast) or a creator's video (cloning).
---

# Animation: a cartoon story that shows the effect

3D cartoon characters, in the look of an animated feature film, act out the viewer's problem without a word. A deep
documentary narrator tells it in the third person, dry and a little dramatic, over sound effects on every beat and a
music bed. The story turns on a prop or gesture the viewer gets at once: it is limp, empty or thumbs-down in the
problem, the product comes in, and the same prop comes back changed. The viewer sees the effect; the narrator never has
to claim it.

```
HOOK      0-4 s     the problem shown with the prop or gesture · narrator's first line at once · hook banner · audience tag
PROBLEM   ~6-8 s    the pain, comic or moving, the prop at its worst · thumbs-down
PRODUCT   ~4-6 s    the product named, with how it works in one line · product card, its keywords popping in
AFTER     ~12-18 s  the same prop or gesture, changed · reactions · champion moment · a sticker word
CTA       ~3-5 s    end card: the product, COD, the order button · «اطلبه الآن… والدفع عند الاستلام»
TOTAL     35-60 s · 6-8 shots of 6-8 s · 0.3 s dissolves · narrator + sound effects + music, always
```

**Shared rules first:** read `${CLAUDE_PLUGIN_ROOT}/shared/creative-rules.md` before step 1. It covers tools, dialect,
voice-over, edit standards, ad structure and compliance. This file only adds what is specific to animated story ads.

## When to use

- The student wants a cartoon or 3D story ad: «انيميشن», «كرتون», an animated couple or family, an "anim story".
- The product's effect can be shown with a prop or a gesture (strength, time, energy, lightness, calm, sleep…).
- Not for: an expert who explains → `short-podcast`. A creator's video to remix → `cloning`.

## The rules of this format

These come from Oussama's animated ads (2026-11-17 and 2026-12-04); `references/past-animations.md` shows where each
comes from.

- **Show the effect with a prop that comes back changed.** A nice story where the product is only a twist doesn't sell
  (Maral Gel episode 1, 2026-12-04). Pick one or two props the viewer reads at once (a limp rope → rigid like steel;
  an hourglass that empties in one second → sand that barely moves) and clear gestures (pointing, thumbs-down →
  thumbs-up, a champion's raised arm). "Be a bit aggressive."
- **A documentary narrator, sound effects and music.** Third person, Standard Arabic, a deep voice (Fish library
  «ناسيونال جيوغرافيك»), deadpan over the comedy. A first-person voice with no music was rejected as weak. Never deliver
  an animation without music.
- **The characters don't talk.** Omni makes silent clips (no lips moving); the narrator tells the story. Every feeling
  reads from faces and gestures.
- **Adults look unmistakably adult.** Flow refused a big-eyed, young-looking wife in a bedroom story as content about
  minors. Describe age, a mature face and adult proportions; keep "young", "girl", "slim", "cute" out of every prompt.
  Never try to slip a refused prompt past the filter: redraw the character.
- **The product comes in only when it is named,** in the product beat, and stays the same pack in every frame (upright,
  label to the camera, never turned over).
- **Script first, then characters, then clips, each validated.** Oussama validated every story script, then its
  characters, then its stills, before any clip was made (2026-11-17). Flow has refused vertical images since
  2026-12-11, so there are no stills now: the first clip, made alone, is the check the stills used to be.
- **35–60 s.** The Maral Gel episodes ran 38–41 s; the sugar stories 55–62 s. Never speed the video up.

## Required inputs

Ask for what's missing before you start, in the student's language. Never guess product facts, the angle, the offer or
proof.

| Input | Needed | Notes |
|---|---|---|
| Product photo | Required | A real photo, label readable: the product card and the end card are built from it |
| Product facts | Required | What it does, how it's used, who it's for, the key ingredients or features |
| Angle and audience | Required | The problem this story shows, and the group named on screen («للمتزوجين», «لمرضى السكر») |
| Market and dialect | Required | On-screen words in the market's dialect; the narrator speaks Standard Arabic (shared rules) |
| Characters | Optional | The student's own 3D characters, or made in Flow in step 2 (free) |
| Offer | Required | COD, delivery, the offer |
| Landing page disclaimer | Required | Ask: "Does your landing page carry the disclaimer?" If not, it goes in the ad's caption |
| Social proof | Ask before writing | Orders, reviews, repeat buyers: only what the student gives. A story ad often needs none on screen |
| Quality | Ask before step 6 | 360p or 720p. Show the cost of both |

Don't write the story until you have the product facts, the angle and the market.

## Process

Work in the student's product folder (open Claude Code there). Layout:

```
my-product/
  product.jpg              the product photo
  characters/              the story's characters (images) — the student's, or made in step 2
  stories/s1/              one folder per story: story.json, flow-*.json, stills/, clips/, vo/, sounds/, work/
  out/                     finished ads
```

### 0. Check the setup
```bash
bash "${CLAUDE_PLUGIN_ROOT}/skills/creative-setup/scripts/doctor.sh" --for animation
```
If any line shows ❌, stop and send the student to `/creative-pack:creative-setup`. Then call `flow_status` (free)
and note the credits left. `mkdir -p characters stories/s1/stills stories/s1/clips stories/s1/vo stories/s1/sounds out`

### 1. Write the story → `stories/s1/story.json`, then wait for the OK
Write the story as a shot table first and show it to the student: for each shot, what we see (the action, the prop's
state, the gesture), the narrator's line, the on-screen word, the sound effect. `references/story.md` has the beats,
the prop, the narrator's style and the compliance rules; `references/examples/` has a full one. **Wait for the
student's OK** before anything else.

### 2. The characters
The student's own 3D characters go in `characters/` (one image each, full body or three-quarter, plain background).
None yet? Make 3–4 options per character as **free** Flow images at 1:1 (Flow refuses 9:16 and 3:4 images;
`references/prompts.md`, "Character sheet"), show them, and let the student pick. If Flow refuses the images too, use
the student's own characters or the pack's. The pack's characters (`${CLAUDE_PLUGIN_ROOT}/skills/short-podcast/avatars/short-podcast/animation/`)
can be used for a test. Write each into `cast` in story.json: the image and one `look` line (name, age, build, face,
outfit) that every prompt repeats word for word, plus `keep` for what must never move (a ghutra, a shayla).

### 3. Plan
Fill the shots in story.json (`references/story-config.md`): `still`, `title`, `scene`, `timeline`, `product`, `sfx`
for every shot, the product card, the narrator's lines (`say`), the on-screen words (`text`), the end card. Then:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/plan.py" stories/s1/story.json
```
It checks the beats, the cast, the timelines, every narration line against the room it has, cure wording, "young"
wording and the length; writes `flow-clips.json` (one silent clip per shot, drawn from its cast images and, in
product shots, the product photo); and prices the clips. Fix every ❌.

### 4. Frames: from the cast images, or from stills
Flow has refused vertical (9:16 and 3:4) images since 2026-12-11: the cloning skill met it first, and the test story's
stills were refused the same way. So by default (`"frames": "references"`) there are no stills: each clip is drawn from
its cast images (and the product photo in product shots), and the shot's `still` line describes its opening frame in
the prompt. Go on to step 5.

If the student brings their own vertical stills, or Flow offers 9:16 images again, set `"frames": "stills"` and run
plan.py again: each clip then starts from `stills/<id>.jpeg`, and plan.py also writes `flow-stills.json` (free
images). Queue it in one `flow_generate` call with the `flow_wait` loop in the same process, and copy each download to
`stories/s1/stills/<shot id>.jpeg`. Look at every still: the same faces and outfits as
the cast images, the prop in the right state, adults who look adult, no text, nothing discomforting. Remake any that
fails (free). **Show the stills to the student and wait for the OK**: they fix every frame of the ad.

### 5. The narrator → `stories/s1/vo/line-NN.mp3`
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/vo.py" stories/s1/story.json
```
Fish Audio, library voice, free model. Every line is whisper-checked (wanted against heard) and the timing table shows
each line against the next one. A line that comes out wrong: `--only 4 --variants 3`, keep the clean one. A word that
fails every time: rephrase it (shared rules). Fix overlaps by moving `at`, giving the shot a longer `use`, or a shorter
line.

### 6. Price, and stop for the go-ahead
Ask: **360p or 720p?** Run plan.py again with the answer. Tell the student: **"N clips ≈ X credits at 360p (≈ Y at
720p); you have Z left."** Wait for their go-ahead. Nothing is spent before it.

### 7. Clips → `stories/s1/clips/<id>.mp4`
Queue **the first clip alone** and check it (step 8). With no stills it is the first look at the characters in their
world: show it to the student (faces, outfits, the prop, the style) and wait for the OK. Then queue the rest in one
call, with the `flow_wait` loop in the same process. Copy each download to `stories/s1/clips/<shot id>.mp4`.

### 8. Check every clip
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/check_clips.py" stories/s1/story.json
```
It finds Omni's own hard cuts inside a clip, speech where there should be none, and writes a contact sheet per clip
(`work/check/<id>.jpg`, 4 frames a second). Look at every sheet and set each shot's `use` (in and out) to the part that
tells its beat: start after the clip's still first moment, stop before anything goes wrong. A shot with an Omni cut
in the middle is split: `"use": [[0.3, 3.4], [4.4, 7.4]]`. Remake a clip that drifts (face, outfit, the prop, a child
look, text): say its cost and wait for the OK.

### 9. Sounds and music → `stories/s1/sounds/`
A sound effect on every beat, and one music bed (`references/sound.md`):
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/sounds.py" stories/s1/sounds "cinematic boom" --n 3
python3 "${CLAUDE_SKILL_DIR}/scripts/sounds.py" stories/s1/sounds "kevin macleod" --music --n 5
```
Listen and pick: a music search matches words, not genres, so a talk or a long recording can come up (the test's
"kevin macleod comedy" found only a 9-minute talk). Place each effect in its shot's `fx` (seconds from the shot's
start) and the bed in `music`. CC BY sounds are credited in the ad's caption (`sounds/CREDITS.md`).

### 10. Edit
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/assemble.py" stories/s1/story.json     # 1-3 min → out/<name>-v1.mp4
```
It joins the shots with 0.3 s dissolves and an alternating slow push, builds the product card and the end card from
the product photo, lays the audience tag, banner, stickers and pills on top, places the narrator's lines on their
shots, mixes the clips' own sounds, the effects and the music (ducked under the narrator), and brings the whole to
−14 LUFS. Then it whisper-checks every narration line in the final mix and prints the timeline.

### 11. Check
Every narration line ✅ in assemble.py's report, loudness −14 LUFS, length 35–60 s. Then the picture:
```bash
ffmpeg -v error -i out/<name>-v1.mp4 -vf "fps=1,scale=180:-2,tile=8x6" -frames:v 1 stories/s1/work/final-sheet.jpg
```
Run the quality checklist. Write the ad caption: the disclaimer if the landing page lacks it, and the credits of any
CC BY sound or music.

### 12. Approval stop
Send the student the path, the length, a shot-by-shot summary, the credits spent and the caption. The first story of a
batch waits for their verdict.

## Output

- **Video:** `out/<product>-s<N>-v<N>.mp4`. 1080×1920, 9:16, H.264 + AAC, −14 LUFS, `+faststart`, 35–60 s.
- **Alongside it:** the ad caption (disclaimer when the landing page lacks it, sound credits), and `stories/s<N>/` with
  `story.json` so the student can re-run the edit.
- **Message to the student:** the path, the length, what each shot shows, the credits spent, the caption.

## Quality checklist

- [ ] The story turns on a prop or gesture shown in the problem and shown again, changed, after the product
- [ ] The audience named on screen for the whole video; the narrator's first words in the first second
- [ ] A documentary narrator (third person, Standard Arabic), sound effects on every beat, and music under it all
- [ ] Every narration line whisper-checked in vo.py and ✅ in assemble.py's final check
- [ ] The product named in the product beat, never before; the same pack in every frame; its words popping in one by one
- [ ] The same faces and outfits in every shot; every adult unmistakably adult; nobody's lips moving
- [ ] No text from Omni or the stills; every word on screen ours, in the market's dialect, proofread
- [ ] 35–60 s at natural pace; 0.3 s dissolves; no shot twice; no frozen frames
- [ ] Loudness −14 LUFS integrated; the narrator clear over the music in every line
- [ ] Compliance: no cure or treatment wording, no guarantee, no body parts in pain or genital imagery, no clinic or doctor; innuendo stays suggestive, never explicit
- [ ] Disclaimer: you asked whether the landing page carries it. If not, it is in the caption (never in the narration)

## References

| File | What it shows |
|---|---|
| `references/story.md` | The beats, the prop, the narrator's style, the on-screen words, compliance, lengths |
| `references/prompts.md` | Character sheets, stills and silent Omni clips: the templates plan.py fills, and why |
| `references/story-config.md` | Every `story.json` key |
| `references/sound.md` | Sound effects and music: where from, licences, levels, which effect for which beat |
| `references/past-animations.md` | Oussama's animated ads (sugar stories, Maral Gel episodes): what was liked or rejected, and why |
| `references/examples/zakham-story.md` | A full test run (made-up energy product) up to the credit stop |

The examples are real work for specific products, or a made-up test product. Copy the pattern, not the product's
claims: every student's product gets its own facts, angle and proof.

## Gotchas

- **Flow refuses a clip as content about minors:** a character reads as young. Redraw them unmistakably adult (age,
  cheekbones, makeup, adult proportions, no blush) and redo every clip they are in. Keep words like
  "bedroom" out of the clip's title line.
- **Omni cuts to another angle inside a clip:** check_clips.py prints "Omni cut at X s". Use one side, or split the
  shot at the cut; the dissolve then reads as "a moment later".
- **A screen or label in the clip changes or blurs** (a TV showing the product, the pack's label): use the part before
  it changes.
- **The narrator adds formal endings** to Gulf words («رجالاً», «واحداً»): the narrator speaks Standard Arabic; reword
  the line instead of retrying.
- **The product card's pack looks small:** use a product photo cropped close, with a plain background.
- **A sticker lands on a face:** give that text its own `"y"`.
- **"We noticed some unusual activity":** Google's bot check. Stop, tell the student, resume later in smaller batches.
- **"Flow has no "9:16" option for the current mode/model"** on an image: Flow's vertical-image refusal (step 4). Use
  `"frames": "references"`.
- **A clip "times out" but Flow made it** (and charged it): see the short-podcast skill's gotcha. Wait until nothing
  runs, then find it with `flow_assets` before queueing it again.
