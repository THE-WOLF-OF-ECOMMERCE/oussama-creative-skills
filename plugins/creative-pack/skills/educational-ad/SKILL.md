---
name: educational-ad
description: Make a 45-75 s educational ad for a health or body product. A confident narrator voice-over in the market's dialect plays over 3D anatomy renders and simple animations, with no avatar, no presenter and no face talking to the camera. The ad makes a cold viewer understand the hidden cause of their problem, then shows the product as the mechanism that answers it, over a light documentary music bed. Free Flow stills with a slow camera move, Omni clips only where something must move, a Gemini narrator from flow-mcp. Use when the student asks for an "educational ad", «إعلان تعليمي», «كريا تعليمية», a 3D ad («تروادي»), «فيديو تعليمي», «فويس أوفر واثق», «دلائل علمية», a video "like CALLIXE / One Compress / Stryde", or to turn a product (knee cream, lumbar gel, varicose cream, colon tea, sugar drink…) into this format. Not for an expert talking to the camera (short-podcast), a character telling their story (animation) or a creator's video (cloning).
---

# Educational 3D ad: voice-over + 3D anatomy, no avatar

A narrator who knows explains, in the market's dialect, what is really happening inside the body, over clinical 3D
renders that change every 2-3 s. The viewer understands why everything they tried failed, and the product arrives as
the mechanism that answers each link of the cause. The format is the one 13 winning US ads run (`references/swipe-data.md`,
measured 2026-12-18):

```
HOOK (0-3 s)        a common wrong belief or a shocking fact, true and sourced · voice starts at 0.0 s
PROBLEM             3 symptoms the viewer recognises → what everyone tries → why it fails ("wrong spot")
REAL CAUSE          "here's what's really happening": a 3-4 link chain shown INSIDE the body, one concrete number
URGENCY             "the longer it stays, the harder it is to undo" + one everyday analogy
SOLUTION            product = the mechanism: each part of it answers one link of the chain
ROUTINE + PROOF     "15 minutes a day" / timeline (night 1, week 1, week 2) / only real proof
OFFER + CTA         offer, guarantee, how to order (COD)
```

**Shared rules first:** read `${CLAUDE_PLUGIN_ROOT}/shared/creative-rules.md` before step 1. It covers tools, dialect,
voice-over, edit standards, ad structure and compliance. This file only adds what is specific to educational 3D ads.
The winning ads this format comes from (`references/swipe-data.md`) are its reference, so where the two differ
this file wins: hard cuts on the key word, a shot every 2-3 s (the winners cut hard: on 2026-12-18 every sampled shot
change was a one-frame cut or a quick flash or swish, never a soft dissolve), stills with a slow camera move as the
default picture, and the audience tag off by default.

## When to use

- The student wants an educational ad, a 3D ad, a confident voice-over that explains, "like CALLIXE / One Compress".
- The product works on a body problem whose cause can be shown inside the body: knee, back, neck, veins, feet, gut,
  blood sugar, hair, nails (`references/visual-prompts.md`, "Body areas").
- Not for: an expert talking to the camera → `short-podcast`. A character telling their own story → `animation`. A
  creator's video to remix → `cloning`.

## The numbers to hit (measured on the 13 ads)

| What | Winners | Our target |
| --- | --- | --- |
| Length | 31-215 s, most 50-110 s | 45-75 s for a first test |
| First word | at 0.0-0.2 s, no intro, no logo | voice at 0.0 s |
| Silences | none ≥ 0.5 s in 9 of 13 | no gap over ~0.3 s |
| Pace | 150-230 English words/min (median ~180) | ~2.3-2.5 Arabic words/s (≈ 140-150/min) |
| Shot length | 2.1-3 s (2D cartoon: 1 s) | a new shot every 2-3 s, never one twice |
| Music | 15-20 dB under the voice; 2 of 13 had almost none | `music_volume` 0.6 + duck (measured), checked by `music_gap.py` |
| Loudness | -14 LUFS, all of them | `loudness: -14` |
| Cuts | hard cuts on the key word; a few quick flashes or swishes (CALLIXE, Revoget); no soft dissolve | hard cuts (flow_assemble joins the clips end to end) |
| Captions | short phrase, black text on a white rounded box, lower-middle | the same: `captions.py`, in Thmanyah Sans, at 62% of the height |

## Required inputs

Ask for what's missing before you start, in the student's language. Never guess product facts, the angle, the offer or
proof. Read the product folder first: what is already there isn't asked again.

**A launch brief first.** In the product folder, run `python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/brief.py" show
--for educational-ad` (add `--proposal <id>` when the student picked one of launch's proposals). Every input it marks ✅
comes from the brief and is never asked again; ask only what it lists under "Ask the student", and keep its ⛔
rules. No brief: it says so, and you ask everything as usual.

| Input | Needed | Notes |
|---|---|---|
| Product photo | Required | The reference image for the product hero render, in the ad's 3D look |
| Product facts | Required | What is inside / how it works, how it's used, who it's for |
| Angle and audience | Required | The body problem and the people the hook speaks about («أغلب اللي يعانون من…») |
| Market and dialect | Required | Sets the narrator's language. KSA/UAE: simple Gulf Arabic (خليجي مبسط, the language of the voice tests). Morocco: Darija, written the student's way |
| Offer | Required | The offer, the guarantee, delivery, COD |
| Landing page disclaimer | Required | Ask: "Does your landing page carry the disclaimer?" If not, it goes in the ad's caption |
| Social proof | Ask before writing | Reviews, number of orders: only what the student gives. If there is none, the mechanism is the proof |
| Numbers about the body | Ask before writing | Only well-known physiology you can stand behind (the load on the knee on stairs). Studies, approvals ("FDA", "doctors recommend"), "% of users" and results only if the student gives them, with a source |
| Audience tag | Optional, off by default | A group callout on screen for the whole video («لمرضى الركبة»), only if the student wants one. It names a group, never the viewer's own condition |
| Music | Ask in step 4 | 2-3 tracks from a library the student may use in ads, or found with sounds.py |
| Voice | Ask in step 3 | One of the tested Gemini voices; the student picks |

Don't write the script until you have the product facts, the angle, the market and the offer.

## Process

Work in the student's product folder (open Claude Code there). Layout:

```
my-product/
  product.jpg        the product photo
  music/             2-3 tracks the student may use in ads (step 4)
  edu/v1/            one folder per ad: script.md, voice.wav, shots.json, clips/
  out/               finished ads
```

flow-mcp saves what it makes (stills, narration takes, Omni clips, the assembled film) in its own output folder,
`~/flow-mcp-out/<project>/` (unless `FLOW_MCP_OUTPUT` moves it); the results print the paths. Name the projects after
the ad: `<product>-edu-v1`, and `<product>-edu-v1-voice` for the narration.

### 0. Check the setup
```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/creative-setup/scripts/doctor.py" --for educational-ad
```
If any line shows ❌, stop and send the student to `/creative-pack:creative-setup`. Then call `flow_status` (free) and
note the credits left, and `flow_voices` (free): `gemini_ready` must be true, because flow-mcp speaks the narrator. If
doctor shows the key and `flow_voices` doesn't, the student quits Claude Code (and VS Code) and opens it again.
`mkdir -p music edu/v1/clips out`

### 1. Script → `edu/v1/script.md`, then wait for the OK
Write it with `references/script-formula.md` (hook types, beat-by-beat rules, analogies, CTA lines per market, a full
example). The essentials:
- **Hook:** cold, and it opens on a common belief that is wrong («أغلب اللي… يحسبون X… بس الحقيقة Y») or a shocking
  fact: true, from a source (a study, a health body, a reference table), never invented (shared rules; the brief's
  `hook_facts`, launch's `references/hooks.md`). Write the source under the hook in `script.md`. Speak about "most
  people with X" in the hook (Meta rejects ads that tell the viewer "you have X"); switch to "you" after it.
- **One idea per sentence, 5-12 words, no fillers.** The narrator explains like someone who knows: no «ممكن», no
  «يمكن»; precise words (الغضروف، العصب، الفقرات) each followed at once by a simple image of what it does.
- **Budget:** ~2.4 words/s → 60 s ≈ 140 words, 75 s ≈ 175 words. Count before recording.
- Write it as a table: beat | line | shots (one per 2-3 s) | caption (the 2-4 key words of the line).
- Show the student the script (and 2 extra hooks) before spending anything. **Wait for their OK.**

### 2. Visuals: one 3D look, a new shot every 2-3 s
Prompts, the looks and a shot library per body area: `references/visual-prompts.md`. The stills are free but slow:
7 stills took ~14 min on 2026-12-18 (Flow paces one image every 1-2 min). So create the ad's Flow project
(`flow_new_project`, `<product>-edu-v1`), queue every still in one `flow_generate` call, make the voice (step 3) while
they render, then come back to check them and price the Omni moments. Rules:
- **One look per ad** (its style line ends every prompt): A "clinical 3D anatomy" (translucent body, glowing red
  inflammation, soft studio light, the CALLIXE / SnoreRx / One Compress look) or B "Pixar-style 3D characters" (the
  problem as a character, fungus or hormone: the Glov / Nuvira look).
- **Cheap by default:** stills are free on Flow (`type: "image"`), and `still2clip.py` (step 5) turns each one into a
  1080x1920 clip with a slow push-in/out or pan, free. Spend Omni video only on the 4-6 moments that must MOVE (the
  disc pressing the nerve, the flow coming back, the product working): `Omni 1.2 Flash`, 9:16, 360p, `duration: 6`
  (sent every time: shared rules), `download_quality: "upscaled"`, `first_frame` = the matching still so the look
  stays the same.
- **Before any Omni clip:** say how many clips and the total credits (6 a clip at 360p), with the credits left, and
  wait for the go-ahead. One `flow_generate` call per batch, and `flow_wait` with its `job_ids`.
- Product: the photo in `reference_images` for the hero render in the same look; usage = hands only. A pack with a
  claim line (the brief's `pack_claim`): the render shows it at an angle or from a distance, so the line can't be read. No person
  talking to the camera anywhere (that is the point of the format). The product appears from the solution beat on.
- **Keep the pack small in every render:** about 300 px wide or less on the 1080 frame (prompt it "small, in the
  distance", or with props around it). Flow redraws a pack's small print, and on a big pack the redraw reads as wrong
  Arabic: on «السكر الأمثل» (2026-12-21) a close-up pack read «أضف 2 ملاعق…» and a website that doesn't exist. A hero
  render that came out big: shrink it onto a blurred copy of itself instead of using it as it is:
  ```bash
  ffmpeg -i hero.jpeg -filter_complex "[0:v]scale=1530:2720,split[a][b];[a]boxblur=80:4[bg];[b]scale=1070:1902,format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*min(1,max(0,(1-hypot((X-W/2)/(W/2),(Y-H/2)/(H/2)))/0.45))'[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2+90" hero-small.jpeg
  ```
  Then look at every pack in the contact sheet: no line on it may be readable, the brand name aside.
- Stills: `aspect_ratio: "9:16"` (worked on 2026-12-18) and `download_quality: "upscaled"`: the original download is
  only 756x1344, soft once pushed in. If 9:16 is refused, ask for 2:3: `still2clip.py` crops to 9:16, so keep the
  subject in the middle two thirds of the frame.
- **"Flow's tile menu did not open"** on a still or a clip: flow-mcp's glitch, not Flow's. The item is in the project
  (on 2026-12-21 every one of them was): `flow_assets` lists its title, then `flow_download` with that title,
  `quality: "upscaled"` and a `project` folder of its own (`<project>-dl`), and copy the file to its scene number.
  Never queue it again: a clip was already charged. Any other failure: the shared rules' "When Flow stops" table.
- Check every still and clip before editing (a contact sheet with `fps=2,tile=8x1` for clips): anatomy right (knee
  bends forward, 5 fingers, spine in the right place), no garbled letters, no extra limbs. The checks list is at the
  end of `references/visual-prompts.md`.

### 3. Voice: a confident, knowledgeable narrator (free), while the stills render
`flow_narrate` with `engine: "gemini"` (free, daily limit), the whole script in one take:
- Voices tested on 2026-12-18: **Sadaltager**: whisper read every word back exactly, calm and knowing. **Charon**: a
  deeper "documentary" voice, a word or two slurred. **Orus**: firm. Darija with Charon works. Use the voice the
  student picked; ask once if they haven't.
- `style`: `"<Gulf Arabic | Moroccan Darija>, confident documentary narrator"`: keep it that short.
- Different calls write `narration-NN` in the same folder and can overwrite each other: one call at a time per
  `project`, or one `project` per take.
- If the result says the take `fell_back_from` Gemini (its daily limit is used up, or its per-minute limit after
  waiting), it was read by Kokoro, an English voice: throw it away and record again once the limit resets.
- Check it: `flow_transcribe` (`language: "ar"`) and compare with the script; a wrong word → record that take again
  (or rephrase the word). Then set the pace, into the ad's folder:
  ```bash
  ffmpeg -i "<narration-01.m4a>" -af "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.3:stop_threshold=-45dB:stop_silence=0.18,atempo=1.08" edu/v1/voice.wav
  ```
  atempo 1.05-1.12 brings Gemini's pace (~2.2 words/s) to ~2.4. Transcribe `voice.wav` again: these word times drive
  the edit.

### 4. Music: light, under the voice
- Mood: **light documentary / medical ambient**: soft piano, warm pads, a gentle pulse, 85-100 BPM, no vocals, no
  drops. A little tension under the problem, and it opens up (brighter) at the solution beat: one track that lifts, or
  two tracks crossed at the solution's first word.
- Source: `music/` in the product folder, with tracks the student picked from a library they may use in ads (Meta
  Sound Collection is free and cleared for Facebook/Instagram ads). Search words: "documentary", "science", "medical",
  "ambient piano", "inspiring minimal", "corporate soft". Folder empty → ask the student to drop 2-3 tracks there, or
  find Creative Commons tracks (CC0 or CC BY, credits written for the caption):
  ```bash
  python3 "${CLAUDE_PLUGIN_ROOT}/skills/animation/scripts/sounds.py" music "ambient piano" --music --n 5
  ```
  Never pull music from a competitor's ad or from TikTok/YouTube.
- Level: `music_volume` **0.6** with `duck_music: true`; a `music_curve` fade-in over the first 0.5 s and a small
  rise under the CTA. Between words the music must sit 15-20 dB under the voice, as in the winners. Measured on
  «السكر الأمثل» v1 (2026-12-21): 0.12 left it ~31 dB under (the music was lost), 0.35 ~23.5 dB, 0.6 17-19 dB.
  Check every assembled film, before the captions:
  ```bash
  python3 "${CLAUDE_SKILL_DIR}/scripts/music_gap.py" edu/v1/voice.wav "<the film flow_assemble printed>"
  ```
  ⚠️ too quiet or too loud: move `music_volume` (0.1 at a time) and assemble again.

### 5. Cut the shots to the voice → `edu/v1/clips/`
From `voice.wav`'s word times, each shot's `at` = the start of the word it lands on (the key word of its line). Write
`edu/v1/shots.json` (format in the script's header; `references/examples/knee-demo.md` has a real one), then:
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/build_clips.py" edu/v1/shots.json
```
Stills become push-in/pan clips (alternate `in` and `out`, a pan now and then), Omni clips are trimmed (or slowed a
little, never frozen), every clip exactly as long as its slot. It prints the clip list for `flow_assemble`. Exit 1
names a video too short for its slot: make it longer, or split the slot with another shot.

### 6. Assemble, then caption → `out/<product>-edu-v1.mp4`
1. `flow_assemble`: `project` = `<product>-edu-v1`, `clips` = the list build_clips printed, `voiceover` = the
   absolute path of `edu/v1/voice.wav`, `music`, `music_volume`, `duck_music: true`, `music_curve`, `loudness: -14`,
   `size: "1080x1920"`, `remove_watermark: true`, `clip_volume: 0` (Omni's own sound off), `output_name`
   `<product>-edu-v1`. It joins the clips end to end: the hard cuts of this format.
2. Last 3 s: the product hero + the offer. If burnt-in Arabic text is needed, render it as a still with Flow
   (`on_screen_text`) or ask the student for their CTA card; check every letter.
3. Captions, as the winners show them: short phrases, black text on a white rounded box at 62% of the height, in
   Thmanyah Sans, drawn by the pack's renderer (the same on Windows and a Mac). Write `edu/v1/captions.json`: `film` =
   the path flow_assemble printed, `voice` = `voice.wav`, `out` = `../../out/<product>-edu-v1.mp4`, and `phrases` =
   the approved script cut into 2-6-word phrases, in order, spelt the student's way (Darija too). Add
   `"audience_tag": "<group>"` only if the student wants one. Then:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/captions.py" edu/v1/captions.json
   ```
   It times each phrase on the voice's words (whisper), draws the captions and the tag, and writes the ad and its
   `.srt` into `out/`. The film's sound is copied as it is. A phrase over 26 letters is refused: split it.

### 7. Check
```bash
ffmpeg -i out/<product>-edu-v1.mp4 -vf "fps=1/2,scale=180:-2,tile=8x4" -frames:v 1 edu/v1/sheet.jpg
ffmpeg -i out/<product>-edu-v1.mp4 -af loudnorm=print_format=summary -f null -
```
The sheet: a new shot every 2-3 s, no repeats. The loudness: "Input Integrated" ≈ -14. Then whisper the final
(`flow_transcribe`, `ar`): every word of the script, nothing cut by the edit. Run the quality checklist and write the
ad caption.

### 8. Approval stop
Send the student the path, the length, a beat-by-beat summary in their language, the credits spent and the caption.
Offer 2-3 hook variants on the same body (new first 3-5 s, same rest): that is how these advertisers scale one winner
(One Compress runs many hooks on one body). The first ad of a batch waits for their verdict.

## Output

- **Video:** `out/<product>-edu-v<N>.mp4`. 1080×1920, 9:16, H.264 + AAC, −14 LUFS, `+faststart`, 45–75 s.
- **Alongside it:** `out/<product>-edu-v<N>.srt`, the ad caption (the disclaimer when the landing page lacks it, the
  credits of any CC BY music), and `edu/v<N>/` with `script.md` and `shots.json` so the edit can be re-run.
- **Message to the student:** the path, the length, what each beat says and shows, the credits spent, the caption, and
  the hook variants on offer.

## Quality checklist

- [ ] Structure: hook → problem → real cause inside the body → urgency → solution (the product as the mechanism) → routine + proof → offer + CTA
- [ ] The hook opens on a common wrong belief or a shocking fact, true, with its source in `script.md`; it speaks about "most people with X", never "you have X"; the voice starts at 0.0 s
- [ ] One narrator, in the market's dialect, confident: no «ممكن / يمكن» in the cause beat, no fillers, no gap over ~0.3 s
- [ ] Every word of the script heard back by whisper, in the take and in the final
- [ ] One 3D look across every shot; a new shot every 2-3 s; no shot twice; no frozen frame
- [ ] No person talking to the camera; the product only from the solution beat on; usage shown with hands only
- [ ] The pack's claim line (`pack_claim`), if it has one, can't be read in the hero render or any frame: angle or distance, no blur
- [ ] Anatomy plausible, no letters or labels from the model, no watermark
- [ ] Music under the voice (15-20 dB between words: `music_gap.py` ✅), lifting at the solution; its licence allows ads
- [ ] Every pack small on the frame: no line of its print readable, the brand name aside (Flow redraws small print as wrong Arabic)
- [ ] Loudness −14 LUFS integrated
- [ ] Hard cuts on the key word; captions as the winners: short phrases, black on a white box, Thmanyah, at 62%
- [ ] Audience tag: off unless the student asked for it; when on, it names a group and runs over the whole video
- [ ] Every number is well-known physiology or the student's own fact; no invented study, percentage, approval or review
- [ ] Compliance: no cure or treatment wording, no guarantee tied to a symptom, no clinic or doctor, no discomforting close-ups
- [ ] Disclaimer: you asked whether the landing page carries it. If not, it is in the caption (never in the voice-over)

## References

| File | What it shows |
|---|---|
| `references/script-formula.md` | Hook types, the beats with times and word counts, sentence rules, analogies, CTA lines per market, a full knee script |
| `references/visual-prompts.md` | The style lines (A-light, A-dark, B, real-life), shot types per beat, what to show per body area, checks before editing |
| `references/swipe-data.md` | The 13 winning US ads measured on 2026-12-18: length, pace, shot length, music level, hook, look, structure of each |
| `scripts/captions.py` | The captions and the optional audience tag: `captions.json`'s keys are in its header |
| `scripts/music_gap.py` | How far the music sits under the voice in the assembled film (the winners: 15-20 dB) |
| `references/examples/knee-demo.md` | The pipeline test of 2026-12-18 (knee, Gulf, 0 credits): the script, the shots, the shot list, the numbers |

The examples are real work or a test for a specific product. Copy the pattern, not the product's claims: every
student's product gets its own facts, angle and proof. Never translate a competitor's script: write our own lines.

## Gotchas

- `flow_narrate` calls running at the same time in one `project` overwrote each other (2026-12-18).
- Gemini's daily limit used up: `flow_narrate` records the take with Kokoro (English) and says so. Never keep that take.
- Omni burns in its own garbled captions unless the prompt forbids text (the tool does it by default; keep
  `on_screen_text` off for anatomy shots).
- "Walking down a staircase" came back walking UP (2026-12-18): describe what the camera sees ("descending, the next
  step is lower in front of her, she faces down the stairs").
- Flow signed out / no project open: the student signs in in Flow's own Chrome (`/creative-pack:creative-setup`),
  then `flow_new_project` + `flow_retry`.
- `flow_wait` with no job_ids returns the whole history: always pass job_ids.
- Flow stops (a bot check, no generations or credits left, a failed tile, a glitch): follow the shared rules'
  "When Flow stops" table. Name the cause only from Flow's own words (`flow_why.js` reads them); never switch Flow
  accounts yourself.
