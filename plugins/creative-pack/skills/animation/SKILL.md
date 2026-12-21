---
name: animation
description: Make a 35-60 s 3D animated story ad that teaches. A character tells their own story in the first person, in the market's dialect - the problem in their daily life, what they tried that didn't work, what the problem really is and why it happens, then the product shown in use and life after - with real scientific studies for the ingredients (sources sent with the video), a sound effect on every beat and a music bed. Silent Omni clips come from Google Flow, drawn from the characters' images, the voice is one the student chooses (a library voice from their Fish Audio or ElevenLabs account, or optionally a Gemini voice), sounds come from Openverse, and the edit runs locally. Use when the student asks for an "animation", «انيميشن», «أنيميشن», «كرتون», a 3D or cartoon story, "anim story", "dir liya animation", or a story ad with characters. Not for a talking expert (short-podcast) or a creator's video (cloning).
---

# Animation: a 3D story that teaches, told by the one who lived it

A 3D character, in the look of an animated feature film, tells their own story («أنا…»): the problem in their day, what
they tried, and what they learned about it. The story teaches the viewer what the problem is and why it happens, backed
by real studies; then the character finds the product, is shown using it, and lives better. A prop or gesture from the
problem comes back changed, so the viewer sees the effect. A sound effect lands on every beat, over a music bed.

```
HOOK       0-5 s    the problem in daily life, at once · the character's first words: a common wrong belief or a shocking fact, true and sourced · hook banner · audience tag
PROBLEM    ~5 s     the exact moment the viewer lives every day · the prop at its worst
ATTEMPT    ~5 s     what they tried (coffee, a remedy, a habit) and how it failed · thumbs-down
EDUCATION  ~10 s    what the problem is, why it happens, what's behind it · a 3D look inside · a keyword pill
SOLUTION   ~12 s    they find the product (card, ingredients popping in) and are SHOWN USING IT · what the studies show
AFTER      ~10 s    the problem gone, a better life · the same prop, changed · thumbs-up, a sticker word
CTA        ~5 s     end card: the product, COD, the order button · the audience named again
TOTAL      35-60 s · 8-10 shots of 5-8 s · 0.3 s dissolves · the voice + sound effects + music, always
```

**Shared rules first:** read `${CLAUDE_PLUGIN_ROOT}/shared/creative-rules.md` before step 1. It covers tools, dialect,
voice-over, edit standards, ad structure and compliance. This file only adds what is specific to animated story ads.

## When to use

- The student wants a cartoon or 3D story ad: «انيميشن», «كرتون», an animated character, couple or family, an "anim story".
- The product has ingredients or a mechanism the story can explain (energy, sugar, sleep, joints, digestion…).
- Not for: an expert who explains → `short-podcast`. A creator's video to remix → `cloning`. A narrator explaining
  over 3D anatomy, with no character story → `educational-ad`.

## The rules of this format

These come from Oussama's spec for animation ads (2026-12-13) and his animated ads (2026-11-17 and 2026-12-04);
`references/past-animations.md` shows where each comes from.

- **Always 3D,** in the look of an animated feature film.
- **Problem → attempt → education → solution → after.** The character has a problem in their daily life, tries to deal
  with it and it doesn't work, and the story then teaches: what the problem is, why it happens, what's behind it. This
  is not just a story. Then they find the product and are **shown using it**, and the problem is solved: they live
  better. plan.py rejects a story without the attempt, the education, or a solution shot with the product in use.
- **First person: the character tells their own story** («أنا…», «جربت…», «لقيت…»), in the market's dialect, as in the
  sugar stories (Noura, Abu Mishari, Um Saud). Everything they learned is what they found out («وعرفت…»).
- **Never the Maral mistake.** A first-person voice-over on the Maral Gel cartoon (a calm voice, the clips' own sound,
  no music) was rejected: «عيان بزاف». A first-person voice is only as good as what carries it: a sound effect on every
  beat and a music bed, always (assemble.py stops without music); a voice with feeling that fits the character, chosen
  by ear (step 3); lines with the story's emotion, never a flat read.
- **The voice is the student's choice.** Before any line is made, suggest 3-4 library voices from the student's voice
  provider (age, gender, tone, dialect) and let the student hear each one say the first line. Never a voice named after a real person. The
  documentary voice «ناسيونال جيوغرافيك» only if the student wants a documentary narrator (then third person, Standard
  Arabic).
- **Proof is real scientific evidence.** Studies showing an ingredient helps with the problem: the student's own, or
  found with a web search with a real source. Never invent a study, a percentage or a number of studies. Soft and
  accurate words («دراسات بيّنت إن المغنيسيوم يساعد…»), never "proven" or "cures". The sources list goes to the student
  with the video. No real study for an ingredient (or none that fits the product): say so, and the ad doesn't claim it.
- **Show the effect with a prop that comes back changed.** A nice story where the product is only a twist doesn't sell
  (Maral Gel episode 1). A prop or gesture the viewer reads at once, at its worst in the problem and changed after:
  a limp balloon → floating high, thumbs-down → thumbs-up, the same hour on screen changed («يومه مع السكر»).
- **Specific, not general.** The detail that stops a viewer is the exact moment they live: the third glass of water at
  2 a.m., the same email read three times.
- **The characters don't talk.** Omni makes silent clips (no lips moving); the voice-over tells the story.
- **Adults look unmistakably adult.** Flow refused a young-looking wife in a bedroom story as content about minors.
  Describe age, a mature face and adult proportions; keep "young", "girl", "slim", "cute" out of every prompt.
- **The product comes in only in the solution,** and stays the same pack in every frame (upright, label to the camera).
- **Script first, then the voice, the characters, the clips, each validated** (Oussama, 2026-11-17). With no stills
  (the default), the first clip, made alone, is the check the stills used to be.
- **35-60 s.** The sugar stories ran 59-62 s; the Maral Gel episodes 38-41 s. Never speed the video up.

## Required inputs

Ask for what's missing before you start, in the student's language. Never guess product facts, the angle, the offer or
proof.

**A launch brief first.** In the product folder, run `python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/brief.py" show
--for animation` (add `--proposal <id>` when the student picked one of launch's proposals). Every input it marks ✅
comes from the brief and is never asked again; ask only what it lists under "Ask the student", and keep its ⛔
rules. No brief: it says so, and you ask everything as usual.

| Input | Needed | Notes |
|---|---|---|
| Product photo | Required | A real photo, label readable: the product card and the end card are built from it. A pack with a claim line (the brief's `pack_claim`): a photo at an angle, or the pack small enough that the line can't be read |
| Product facts | Required | What it does, how it's used, who it's for, the key ingredients or features |
| Angle and audience | Required | The problem this story shows, and the group named on screen («للمتزوجين», «لمرضى السكر») |
| Market and dialect | Required | The character speaks the market's dialect (Saudi Gulf for the Gulf), on screen too |
| Characters | Optional | The student's own 3D characters, or made in Flow in step 4 (free) |
| Offer | Required | COD, delivery, the offer |
| Landing page disclaimer | Required | Ask: "Does your landing page carry the disclaimer?" If not, it goes in the ad's caption |
| Studies | Ask before writing | "Do you have studies on your ingredients?" If not, find them (step 1). Only real ones, with a link |
| Social proof | Ask before writing | Orders, reviews, repeat buyers: only what the student gives. The studies are the main proof here |
| Voice | Ask in step 3 | The student picks from 3-4 voices they hear |
| Quality | Ask in step 7 | 360p or 720p. Show the cost of both |

Don't write the story until you have the product facts, the ingredients, the angle and the market.

## Process

Work in the student's product folder (open Claude Code there). Layout:

```
my-product/
  product.jpg              the product photo
  characters/              the story's characters (images): the student's, or made in step 4
  stories/s1/              one folder per story: story.json, sources.md, flow-*.json, clips/, vo/, sounds/, work/
  out/                     finished ads
```

### 0. Check the setup
```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/creative-setup/scripts/doctor.py" --for animation
```
If any line shows ❌, stop and send the student to `/creative-pack:creative-setup`. Then call `flow_status` (free)
and note the credits left. `mkdir -p characters stories/s1/clips stories/s1/vo stories/s1/sounds out`

### 1. The studies → `studies` in story.json
For each main ingredient, find what real research says about the viewer's problem. First ask the student for the
studies they have. Then search the web (WebSearch) for each ingredient and the problem; keep only sources you can
link and read: an official health-claim register (EU Regulation 432/2012), a systematic review or meta-analysis on
PubMed, a public health agency. Read what the source actually found (its abstract or conclusion), not a seller's
summary of it. Write each into `studies` (`references/story-config.md`): the source, the link, what it found, and what
to keep in mind (a small effect, a condition, a different population).

- No real study for an ingredient, or none that fits the product (the review found an effect for the ingredient alone,
  and the product is a mix): write it with `"none"` and why. The ad names it at most, and claims nothing for it.
- A fact the education uses (what caffeine does, why sugar rises after a meal) gets its source too.
- Never a number of studies, a percentage or a figure the source doesn't give.

### 2. Write the story → `stories/s1/story.json`, then wait for the OK
Write the story as a shot table first and show it to the student with its sources: for each shot, the beat, what we
see (the action, the prop's state, the gesture), the character's line, the on-screen word, the sound effect.
`references/story.md` has the beats, the prop, the first-person voice, the education, how to cite a study, and the
compliance rules; `references/examples/` has the sugar stories and a full test. **Wait for the student's OK** before
anything else.

### 3. The voice: the student chooses
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/voices.py" list --gender male --dialect saudi
python3 "${CLAUDE_SKILL_DIR}/scripts/voices.py" hear stories/s1/story.json --ids <id>,<id>,<id>,<id>
```
Pick 3-4 voices that fit the character: their age, gender, a tone with feeling (warm, funny, worried: the story's
emotion), the market's dialect. Skip any voice named after a real person (a celebrity, a commentator, a politician, a
TV character). `hear` makes each one say line 1 (free) and whisper-checks it. Send the student the files, one line each
(«عامر: رجل سعودي في الأربعين، حيوي ومرح»), and let them choose. Write it into story.json:
`"narrator": {"voice": <id>, "speed": 1.0, "wps": <its pace>}`.

`list` shows the library of the student's voice provider (Fish Audio, or ElevenLabs: `eleven:…` ids; its library needs
the Starter plan or higher). If the student has a Gemini key (`GEMINI_API_KEY`, optional, in creative-setup), `list` also
shows Gemini's 30 voices (`gemini:Achird`…): add one or two to the audition with `--style` («in Saudi Gulf Arabic, as a
funny, warm storyteller»), the dialect and the feeling it reads with. The sugar stories' voices were Gemini (Achird,
Sulafat, Gacrux). A chosen Gemini voice goes in as `"voice": "gemini:Achird", "style": "…"`.

### 4. The characters
The student's own 3D characters go in `characters/` (one image each, full body or three-quarter, plain background).
None yet? Make 3-4 options per character as **free** Flow images at 1:1 (`references/prompts.md`, "Character
sheet"), show them, and let the student pick. If Flow images fail ("Flow has no "1:1" option", see Gotchas), use
the student's own characters or the pack's (`${CLAUDE_PLUGIN_ROOT}/skills/short-podcast/avatars/short-podcast/animation/`,
for a test). Write each into `cast` in story.json: the image and one `look` line (name, age, build, face, outfit) that
every prompt repeats word for word, plus `keep` for what must never move (a ghutra, a shayla).

### 5. Plan
Fill the shots in story.json (`references/story-config.md`): `still`, `title`, `scene`, `timeline`, `product`, `sfx`
for every shot, the product card, the character's lines (`say`), the on-screen words (`text`), the end card. Then:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/plan.py" stories/s1/story.json
```
It checks the beats (the attempt, the education, the product in use), the cast, the timelines, the first-person voice,
every line against the room it has, cure wording, "young" wording, every study the story cites (in `studies`, with a
link, soft words, no invented number) and the length; writes `flow-clips.json` (one silent clip per shot, drawn from its
cast images and, in product shots, the product photo) and `sources.md`; and prices the clips. Fix every ❌.

**Frames.** By default (`"frames": "references"`) there are no stills: each clip is drawn from its cast images, and
the shot's `still` line describes its opening frame. If the student brings their own vertical stills, or wants stills
made in Flow (free 9:16 images, with an up-to-date flow-mcp), set `"frames": "stills"`: plan.py then writes
`flow-stills.json` for `stories/s1/stills/<id>.jpeg`. Show the stills and wait for the OK.

### 6. The voice-over → `stories/s1/vo/line-NN.mp3`
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/vo.py" stories/s1/story.json
```
The chosen voice, from the student's provider (or Gemini). Every line is whisper-checked (wanted against heard), the timing table shows
each line against the next one, and the report gives the voice's real pace (put it in `"wps"`). A line that comes out
wrong: `--only 4 --variants 3`, keep the clean one. A word that fails every time: rephrase it (shared rules). Fix
overlaps by shortening the line, moving `at`, or giving the shot a longer `use`.

### 7. Price, and stop for the go-ahead
Ask: **360p or 720p?** Run plan.py again with the answer. Tell the student, in one message: **"N clips ≈ X credits at
360p (≈ Y at 720p); you have Z left. If Flow loses a clip, may I move Flow's copy to Flow's Trash (restorable) once I've
saved it?"** Wait for their go-ahead. Nothing is spent before it.

### 8. Clips → `stories/s1/clips/<id>.mp4`
Create the story's own Flow project: `flow_new_project` with the title `<product> <story>`. Queue **the first clip
alone** (one `flow_generate` call), then start the watcher in the background:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/flowq.py" watch stories/s1/flow-clips.json [--trash-ok]
```
It saves each finished clip to `clips/<id>.mp4`, retries a failed clip twice, finds a clip flow-mcp lost to a time-out
in Flow (no new credits), and prints one line for each event (`--trash-ok` only if the student said yes in step 7). The
short-podcast skill's step 5 has its exit codes and what to do for each. With no stills, the first clip is the first look
at the characters in their world: show it to the student (faces, outfits, the prop, the style) and wait for the OK.
Then queue the rest in one call and start the watcher again.

### 9. Check every clip
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/check_clips.py" stories/s1/story.json
```
It finds Omni's own hard cuts inside a clip, speech where there should be none, and writes a contact sheet per clip
(`work/check/<id>.jpg`, 4 frames a second). Look at every sheet and set each shot's `use` (in and out) to the part that
tells its beat. A shot with an Omni cut in the middle is split: `"use": [[0.3, 3.4], [4.4, 7.4]]`. Remake a clip that
drifts (face, outfit, the prop, a child look, text, anything medical or discomforting in an education shot): say its
cost and wait for the OK.

### 10. Sounds and music → `stories/s1/sounds/`
A sound effect on every beat, and one music bed (`references/sound.md`):
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/sounds.py" stories/s1/sounds "cinematic boom" --n 3
python3 "${CLAUDE_SKILL_DIR}/scripts/sounds.py" stories/s1/sounds "kevin macleod" --music --n 5
```
You can't hear them: pick each effect by its title, tags and length against `references/sound.md`'s table, and the bed
by its title and description (a music search matches words, not genres). Place each effect in its shot's `fx` and the
bed in `music`. The student hears them all in the first mix (step 11) before anything is final. CC BY sounds are
credited in the ad's caption (`sounds/CREDITS.md`). assemble.py stops without music.

### 11. First mix: the student listens and approves the sounds
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/assemble.py" stories/s1/story.json --mix   # 1-3 min → stories/s1/work/mix-check.mp4
```
It joins the shots with 0.3 s dissolves and an alternating slow push, builds the product card and the end card from
the product photo, lays the audience tag, banner, stickers and pills on top, places the voice-over on its shots, mixes
the clips' own sounds, the effects and the music (ducked under the voice), and brings the whole to −14 LUFS. Then it
whisper-checks every line in the mix and prints the timeline, and every effect with its time in the video, its file and
its level, and the music.

You picked the sounds without hearing them, so the student decides. Fix any ❌ line first (lower what covers it). Then
send the student the mix's path and that sound list, and ask: **"Do the effects land on the right moments? Is any too
loud, or covering a word? Does the music fit?"** Wait. Change what they ask (move, lower or swap an effect; another
track from sounds.py) and make a new mix. When they approve, set `"sound_ok"` in story.json to the key the mix printed.

### 12. Final render
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/assemble.py" stories/s1/story.json     # 1-3 min → out/<name>-v1.mp4
```
The same edit at full quality, into `out/`. It stops if the student hasn't approved the sounds, or if any effect, the
music or a level changed after they did: that change needs a new mix (step 11).

### 13. Check
Every line ✅ in assemble.py's report, loudness −14 LUFS, length 35-60 s. Then the picture:
```bash
ffmpeg -v error -i out/<name>-v1.mp4 -vf "fps=1,scale=180:-2,tile=8x6" -frames:v 1 stories/s1/work/final-sheet.jpg
```
Run the quality checklist. Write the ad caption: the disclaimer if the landing page lacks it, and the credits of any
CC BY sound or music.

### 14. Approval stop
Send the student the path, the length, a shot-by-shot summary, **`sources.md`** (every study the ad cites, with its
link, and the ingredients it doesn't claim), the credits spent and the caption. The first story of a batch waits for
their verdict.

## Output

- **Video:** `out/<product>-s<N>-v<N>.mp4`. 1080×1920, 9:16, H.264 + AAC, −14 LUFS, `+faststart`, 35–60 s.
- **Alongside it:** `stories/s<N>/sources.md` (the studies, with links, to check before the ad runs), the ad caption
  (disclaimer when the landing page lacks it, sound credits), and `stories/s<N>/` with `story.json` so the student can
  re-run the edit.
- **Message to the student:** the path, the length, what each shot shows, the sources, the credits spent, the caption.

## Quality checklist

- [ ] 3D; problem → attempt (it fails) → education (what, why, what's behind it) → solution (the product in use) → after
- [ ] The character tells their own story in the first person, in the market's dialect, in the voice the student chose
- [ ] A sound effect on every beat and music under it all; the voice carries feeling, never a flat read
- [ ] The student heard the first mix and approved the effects and the music (`sound_ok`) before the final render
- [ ] Every study cited is real, in `studies` with its link, in soft words, with no invented number; `sources.md` sent
- [ ] The story turns on a prop or gesture shown in the problem and shown again, changed, after the product
- [ ] The audience named on screen for the whole video; the character's first words in the first second
- [ ] The first words carry a common wrong belief or a shocking fact, true, its source noted in the story (the brief's `hook_facts`); never invented
- [ ] Every line whisper-checked in vo.py and ✅ in assemble.py's final check
- [ ] The product only from the solution on, shown in use; the same pack in every frame
- [ ] The pack's claim line (`pack_claim`), if it has one, can't be read on the product card, the end card or any frame: angle or distance, no blur
- [ ] The same faces and outfits in every shot; every adult unmistakably adult; nobody's lips moving
- [ ] No text from Omni or the stills; every word on screen ours, in the market's dialect, proofread
- [ ] 35–60 s at natural pace; 0.3 s dissolves; no shot twice; no frozen frames
- [ ] Loudness −14 LUFS integrated; the voice clear over the music in every line
- [ ] Compliance: no cure or treatment wording, no guarantee, no body parts in pain or genital imagery, no clinic or doctor, the education's inside-the-body shots playful, never medical, and all in one style; innuendo stays suggestive, never explicit
- [ ] Disclaimer: you asked whether the landing page carries it. If not, it is in the caption (never in the narration)

## References

| File | What it shows |
|---|---|
| `references/story.md` | The beats, the first-person voice, the education, citing studies, the prop, on-screen words, compliance, lengths |
| `references/prompts.md` | Character sheets, stills and silent Omni clips: the templates plan.py fills, and why |
| `references/story-config.md` | Every `story.json` key |
| `references/sound.md` | Sound effects and music: where from, licences, levels, which effect for which beat |
| `references/past-animations.md` | Oussama's animated ads (sugar stories, Maral Gel episodes): what was liked or rejected, and why |
| `references/examples/noura-three-spoons.md` | **The main reference.** «ثلاث ملاعق»: a daughter tells her father's story around one mug. Liked by Oussama |
| `references/examples/um-saud-his-day.md` | «يومه مع السكر»: a wife tells her husband's day hour by hour, every symptom specific |
| `references/examples/abu-mishari.md` | «أبو مشاري والأكل»: comedy, then the hard moment, told by the man himself |
| `references/examples/zakham-story.md` | A full test run of this spec (made-up energy product) with its studies, then the real run: what Omni returned shot by shot and every fix |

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
- **A Gulf line comes out with formal endings** («رجالاً», «واحداً»): reword it in plain dialect instead of retrying.
- **Whisper merges ingredient names** («بيثنعش», «كيوتن»): ⚠️, not ❌. Listen to the line: a dropped letter («جنسن» for
  «جنسنغ») is a remake.
- **A study's effect doesn't fit the product:** the CoQ10 review found less fatigue with CoQ10 alone, not in mixes. Mark
  it `"none"` with why; plan.py then refuses any line that cites it.
- **The product card's pack looks small:** use a product photo cropped close, with a plain background. Not when the
  pack carries a claim line (the brief's `pack_claim`): there, a photo at an angle where the line can't be read.
- **A sticker lands on a face:** give that text its own `"y"`.
- **Flow stops (a bot check, no generations or credits left, a failed tile, a glitch):** follow the shared
  rules' "When Flow stops" table. Name the cause only from Flow's own words (`flow_why.js` reads them); never
  switch Flow accounts yourself.
- **"Flow has no "9:16" option for the current mode/model"** (or "1:1") on an image: not a refusal by Flow. Flow's
  December update (2026-12-07) moved the image shape into a menu, and a flow-mcp older than that can't pick any shape.
  doctor.py shows "flow-mcp … behind": update it (its fix line), then /mcp → flow → Reconnect. "flow-mcp running …
  old code" means the update is built but the server hasn't restarted yet. The updated flow-mcp made a 9:16 image
  (2026-12-13).
- **"Flow has no "6s" option"** (or "8s", "10s") on a clip: the same thing for video length. Omni 1.2 Flash's length
  became a slider (2026-11-21) that an older flow-mcp can't set, and plan.py sends every clip's length (nothing is
  spent). Update flow-mcp as above: the updated one made an 8 s clip at 8 credits (2026-12-13).
- **A clip "times out" but Flow made it** (and charged it): the watcher (step 8) finds it in Flow and saves it. Never
  queue a timed-out clip again before `flowq.py recover` has looked for it.
