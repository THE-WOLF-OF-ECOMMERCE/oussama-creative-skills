---
name: cloning
description: Turn a paid creator's video into a 30-60 s ad for any product. Keep the creator's strongest ~20 s (hook and problem), then continue in their cloned voice (Fish Audio or ElevenLabs, the student's own account) with the solution over product-only shots and an order button, in the creator's own dialect. Use when the student sends a creator, UGC, doctor or influencer video ("creative", «كرياتيف», a TikTok) and asks to clone it, remix it, "make it for my product", or to clone the speaker's voice. Not for podcast or animated ads.
---

# Cloning: a creator's video → an ad in their cloned voice

The student paid a creator for a video and for permission to clone their voice. The creator builds the problem in their
own words; then the same voice, cloned, sells the student's product while the screen shows only the product.

```
PART A   ~20 s   the creator's strongest moments, from anywhere in their video (their voice, their face)
                 strongest moment first · optional text hook on screen · never a new spoken hook
         ── the switch: same voice, same thought, 0.3 s dissolve ──
PART B   25-38 s the creator's CLONED voice: bridge → why the usual fixes fail → why this works →
                 product + real social proof → offer → CTA
                 on screen: ONLY the product (used, drunk, applied, prepared), its effect, or a body render of
                 how it works · order button at the end
TOTAL    30-60 s
```

**Shared rules first:** read `${CLAUDE_PLUGIN_ROOT}/shared/creative-rules.md` before step 1. It covers tools, dialect,
voice-over, edit standards, ad structure and compliance. This file only adds what is specific to cloning.

## When to use

- The student has a creator's video (often 1–2 min) about the problem their product solves, and wants it turned into
  an ad for their product.
- The student asks to "clone the voice" of the person in a video.
- Not for: a podcast-style ad with an AI expert avatar → `short-podcast`. An animated story → `animation`. A narrator
  over 3D anatomy, with no face → `educational-ad`.

## Required inputs

Ask for what's missing before you start, in the student's language. Never guess product facts, the angle, the offer or
proof.

**A launch brief first.** In the product folder, run `python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/brief.py" show
--for cloning` (add `--proposal <id>` when the student picked one of launch's proposals). Every input it marks ✅
comes from the brief and is never asked again; ask only what it lists under "Ask the student", and keep its ⛔
rules. No brief: it says so, and you ask everything as usual.

| Input | Needed | Notes |
|---|---|---|
| Creator video | Required | The original file, not a screen recording. Goes in `creatives/src/` |
| Product photo | Required | A real photo, clear, label readable, on a plain background that contrasts with the pack (the cutout drops any part that matches the background). Used as the Flow reference and for the order button |
| Product facts | Required | What it does, ingredients and what each one does, how to use it, who it's for |
| Angle | Required | The problem and audience this ad speaks to (it must match what the creator talks about) |
| Market | Required | Where it's sold. The voice keeps the **creator's** dialect; pills use the same dialect |
| Offer | Required | COD, delivery, the offer, and how long to use it if it needs time. No prices in the voice |
| Landing page disclaimer | Required | Ask: "Does your landing page carry the disclaimer?" If not, it goes in the ad's caption |
| **Social proof** | **Ask before part B** | Number of orders or customers, reviews or star ratings, testimonial screenshots or videos, comments, repeat buyers, pharmacy or market presence. Only what the student gives, exactly as given; never invented. None → tell them, suggest real proof to collect, and write part B on logic only (`references/part-b-script.md`) |
| Competitor footage | Optional | Clips the student wants in part B. Warn them first (step 7) |
| Pack colours | Optional | For the pills and the button; otherwise take them from the photo |

Don't start generating until you have: the video, the product photo, product facts and the angle. Ask for the social
proof before you write part B (step 5).

**Voice permission:** the student is responsible for having the creator's permission to clone their voice (the README
and LICENSE say so). Don't ask about it and don't hold the work for it.

## Process

Work in the student's product folder (open Claude Code there). Layout:

```
my-product/
  product.jpg              the student's photo
  pack-cutout.png          made in step 0
  creatives/src/c1.mp4     creator videos
  creatives/tx/            transcripts (step 1)
  creatives/c1/            one work folder per video: ref, solution.txt, sol-N.mp3, remix.json
  broll/<lib>-shots.json   the shot list for a product library (step 7)
  broll/flow-<project>.json its Flow plan file, written by plan_broll.py
  broll/<lib>.md           the library note: each clip, the line it suits, its drift
  broll/<lib>/             part B clips
  out/                     finished ads
```

### 0. Check the setup, then prepare the product folder
Before anything that spends credits or time, run the pack's setup check:
```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/creative-setup/scripts/doctor.py" --for cloning
```
If any line shows ❌, stop. Show the student the ❌ lines and send them to `/creative-pack:creative-setup`, which
fixes them one at a time; come back here when the check shows no ❌. `⚠️` and `➖` lines don't block.

Then, once per product:
```bash
python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/lift.py" product.jpg pack-cutout.png   # the pack cut out, for the order button
mkdir -p creatives/src creatives/tx broll out
```
Open `pack-cutout.png` and check the cutout is clean. When the pack carries a claim line (the brief's `pack_claim`),
check it can't be read at the order button's size (shared rules). lift.py removes a plain background (white, near-white, one
colour) on any system; on a Mac, a photo whose background isn't plain goes to Apple Vision next. If it refuses (exit 2),
show the student its message: it lists the other ways (Paint on Windows 11, Adobe's free remover, Canva on a paid
plan), or ask for a photo on a plain background.

Result on disk: `pack-cutout.png`, the empty folders.

### 1. Transcribe and look
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/transcribe.py" creatives/src/c1.mp4        # timed lines + creatives/tx/c1w.json
ffmpeg -v error -i creatives/src/c1.mp4 -vf "fps=1/3,scale=200:-2,tile=8x3" -frames:v 1 creatives/c1-sheet.jpg
```
Read the transcript and look at the sheet: where the other product shows, and where the creator's own captions sit
(our pills go clear of them).

Result on disk: `creatives/tx/c1.txt`, `creatives/tx/c1w.json`, `creatives/c1-sheet.jpg`.

### 2. Cut part A: the strongest ~20 s
Pick the hook plus the lines that build the biggest need or pain, **from anywhere in the video**. Stop before the
creator's own solution, product, link or "follow me". Cut the other product, their own result claims, cure wording and
explicit words. Details: `references/part-a.md`.

**Keep the creator's picture exactly as it is.** Their captions, titles, logos and the signs around them stay: no blur,
no frosted cards, no delogo. This overrides the shared rule on hiding text in reused footage. Only the other product
goes: leave it out of `keep`, or `cover` it with one of our clips.

Check every join: `python3 "${CLAUDE_SKILL_DIR}/scripts/rms_around.py" creatives/src/c1.mp4 <t1> <t2> ...` and cut in
the quiet dip. Whisper's word times run ~0.1–0.15 s early, so a piece cut on them can open on the tail of the word
before. Find each piece's clean start with `python3 "${CLAUDE_SKILL_DIR}/scripts/try_starts.py" creatives/src/c1.mp4 <from> <to>`
and keep the earliest start whose first word is right.

### 3. The hook
If the strongest moment isn't at the start, put that piece **first** in `keep` (pieces are joined in the order you list
them). **Never write a new spoken hook.** Part A is only what the creator really said. You may add a text hook on screen
(an `a_pills` item from 0). It says a shocking fact or a common wrong belief about the problem the creator opens on,
true and sourced (the brief's `hook_facts`; shared rules), never invented, with the audience named; its source goes in
your part A line.

State your part A in one line: the pieces, their order, the total length and why (e.g. "48–52 s hook first, then 3–12 s
and 20–27 s: 20.3 s").

### 4. Clone the voice from part A
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/prep_part_a.py" creatives/src/c1.mp4 creatives/c1 '[[48.2,51.9],[3.1,12.4],[20.5,27.0]]'
```
It writes `ref.mp3` (the voice, from the part A pieces), `ref.txt` (its words: fix whisper's obvious mistakes) and
`a_text.json`. Under 10 s of reference clones poorly: add other clean spans of the same speaker as a 4th argument.
One clean speaker only: no music under them, no second voice.

Result on disk: `creatives/c1/ref.mp3`, `ref.txt`, `a_text.json`.

### 5. Write part B → `creatives/c1/solution.txt`
**First ask for the social proof** (once per product): "What proof do you have? Orders or customers, reviews or star
ratings, screenshots or videos of customers' messages, comments, repeat buyers, where it's sold?" Use only what the
student gives, exactly as given. If they have none, tell them, suggest real proof they can collect (screenshots of
customers' messages, the order count from their store), and write part B on logic only.

Part B persuades: it answers **"why THIS solution, and why should I trust it?"** with concrete reasons. 5–7 short lines,
one per row, in the creator's dialect and addressed like they address the viewer (`references/part-b-script.md`,
example: `references/examples/part-b-proof.md`):
1. **Bridge:** continue the creator's last sentence as the same thought, keeping the pain alive.
2. **Why the usual fixes fail:** the quick home fixes the viewer already tried and why they don't last. Home fixes
   only: never doctors, medicine or treatments.
3. **Why this works:** what's different, then the mechanism ingredient by ingredient, without the product name yet.
4. **The product:** its name, what it is, how to use it, and what the viewer will notice (soft wording, no promise).
5. **Social proof:** the student's proof, word for word. On screen: one `badges` item with the same proof.
6. **Offer:** COD, delivery, the offer; consistent use if it needs time.
7. **CTA:** click the link, fill in the form, they'll call you. (6 and 7 can share a line.)

**Two rules for every part B, whoever the creator is:**
- **No claimed use.** The clone never says or implies that the creator used the product or got a result with it
  («جربته», «فرق معي», «أنا أستخدمه»), unless the student confirms the creator really used it; then it says only what
  the creator really got. Don't ask: if the student hasn't said so, the answer is no. An expert may still recommend it
  with reasons («وهنا أنصح…», c7). A creator telling their own story doesn't recommend it at all: the reasons and the
  customers' proof carry it (c9 pattern in `references/part-b-script.md`).
- **Never attack doctors or medicine.** Compare only with quick home fixes (cutting foods, random herbs, home
  remedies). Never say a doctor, a medicine or a treatment doesn't work or got it wrong, even when part A shows a
  doctor dismissing the creator, and never tell anyone to stop a treatment.

Read part A's last sentence and line 1 together: they must sound like one person's one thought. Check the lines against
the compliance rules. Add up the line lengths: the whole ad stays under 60 s.

### 6. Speak and check every line
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/clone_lines.py" creatives/c1                        # sol-1..N.mp3, wanted vs heard
python3 "${CLAUDE_SKILL_DIR}/scripts/clone_lines.py" creatives/c1 --only 4 --variants 3  # a line with a slip
cp creatives/c1/sol-4-1.mp3 creatives/c1/sol-4.mp3                                         # keep the clean take
```
The clone comes from the student's voice provider (`CREATIVE_PACK_VOICE`, else the one linked), in its paid model: ads
need a paid plan (shared rules, "A paid voice plan"). With an ElevenLabs key it is an instant voice clone in their
account (Starter plan or higher), made once per video: when the video is approved,
`clone_lines.py creatives/c1 --forget` deletes it and frees the slot.
Linked through an MCP server instead of a key, the first run stops (exit 4) and says how to clone the speaker with the
server's clone tool from `ref.mp3`; run it again with `--voice fish:<the clone's id>` (or `eleven:`), then make the
listed lines as the shared rules say ("Voices through an MCP server") and run it once more for the whisper check.
Fix every slip before editing: variants, harakat, or rephrase (`references/part-b-script.md`).

Result on disk: `creatives/c1/sol-1.mp3 … sol-N.mp3`, all clean.

### 7. Part B shots: the product only
Plan one shot per beat, about one every 3–4 s, never the same clip twice in a video. For a batch, make a product
library once and reuse it across the videos (as in `references/products/*-broll.md`): it saves most of the credits.
Make it first, in its own Flow project. The library note `broll/<lib>.md` gets one row per clip (the shot, the file, the
line it suits); you add each clip's drift after the frame check (`references/examples/digesta-broll.md`).
Every shot shows **the product** (used, drunk, applied, prepared, its ingredients), **its effect**, or a **body render**
of how it works. Never the creator or an avatar talking to the camera, never an AI person looking into the lens.
Until the line that names the product, no pack on screen (shared rule): body renders for the bridge and the usual
fixes, the ingredients alone for the mechanism. Prompts and rules: `references/broll-prompts.md`. A pack with a claim
line (the brief's `pack_claim`) is filmed at an angle or from a distance, so the line can't be read: say so in every pack
shot's prompt, and check every frame. A launch brief's reused clips go into `broll/<lib>/` under their shot's id:
plan_broll.py then counts them as on disk and doesn't queue them.

**Body renders** (what happens inside the body: an organ, blood flow, cells) are always allowed in part B, with or
without the product in frame. Compliance: a render shows how the product works, never a guaranteed cure or a medical
before/after, and never a discomforting image (swollen veins, genital anatomy, fluids).

- **AI (Flow):** write the shot list `broll/<lib>-shots.json`: per clip its `id` (`07-pour`), `beat`, `shot`, `use`,
  `prompt`, and `"pack": true` when the pack is in shot (format and beats: `references/broll-prompts.md`). Then plan it:
  ```bash
  python3 "${CLAUDE_SKILL_DIR}/scripts/plan_broll.py" broll/<lib>-shots.json
  ```
  It writes the Flow plan file `broll/flow-<project>.json` for the clips not on disk yet: Omni 1.2 Flash, 9:16, 360p,
  `duration` 6, `variants` 1, `max_credits` 9, the product photo in `reference_images` on pack shots, each clip's
  `outputs` file in `broll/<lib>/`. It adds the library note's rows, refuses a pack before the line that names it, and
  prints "N clips ≈ M credits" (6 a clip). Fix every ❌ and run it again. Show the student that line and **wait for
  their go-ahead**. Then `flow_new_project` with the project it printed, `flow_generate` with the file's `project` and
  `scenes`, and right after it, in the background,
  `python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/flowq.py" watch broll/flow-<project>.json`: it saves every clip into
  `broll/<lib>/`. Clips added to the library later get their own project (`<lib>-NN`), and only they are queued.
- **Competitor footage:** warn the student first: it's someone else's footage (copyright) and reused ad footage gets
  rejected. Recommend recreating the shot with Flow. If they still want it: only generic action shots with the other
  product and branding hidden, transformed (crop, speed, grade, never mirrored). Command in `references/broll-prompts.md`.

Check every clip frame by frame (`ffmpeg -i clip.mp4 -vf "fps=2,scale=200:-2,tile=8x2" -frames:v 1 sheet.jpg`): the
product looks right (the front label, the box's top face, the small print), exactly two hands, no face, no text. A face
that drifts into frame mid-clip: keep the clip only up to that moment (`ffmpeg -t <s>`); remix.py slows it up to 1.8×.

### 8. Edit
Write `creatives/c1/remix.json` (every option: `references/remix-config.md`; real configs in `references/examples/`):
`src`, `keep`, `voice_dir`, `out`, `shots` anchored to the words they illustrate, one `pills` keyword per beat, one
`badges` item with the social proof on the proof line, the `cta` from the CTA line, and part A cutaways (`a_shots`,
product-free) over its jump cuts. No word subtitles (the default). Nothing over the creator's footage itself.

**Audience tag: off by default** for cloning (this overrides the shared rule). When the student wants one, add
`"audience_tag": "<group callout>"`: one tag over the whole video, part A and part B, in the pill style. It names a
group («للي يعانون من القولون»), never the viewer's own condition. Sound needs no setting: remix.py matches part A to
part B automatically (gap ≤ 1 LU), brings the whole to −14 LUFS and prints a `LOUDNESS` line.
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/remix.py" creatives/c1/remix.json       # ~2 min → out/c1-<product>-v1.mp4
```

### 9. Check
```bash
OUT=out/c1-<product>-v1.mp4; A=<the "original" seconds remix.py printed>
ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT                                   # 30-60 s
ffmpeg -v error -ss $A -i $OUT -vf "fps=1/2.5,scale=200:-2,tile=8x2" -frames:v 1 creatives/c1/sheet-b.jpg
ffmpeg -t $A -i $OUT -af loudnorm=print_format=summary -f null - 2>&1 | grep "Input Integrated"     # part A  } confirms remix.py's
ffmpeg -ss $A -i $OUT -af loudnorm=print_format=summary -f null - 2>&1 | grep "Input Integrated"    # part B  } match: ≤ 1 LU
```
Whisper part A (is the first word clean, did a join clip a word?) and part B (compare with `solution.txt`):
```bash
M="${WHISPER_MODEL:-$HOME/.flow-mcp/models/ggml-large-v3-turbo-q5_0.bin}"
ffmpeg -v error -y -t $A -i $OUT -ar 16000 -ac 1 creatives/c1/a.wav && whisper-cli -m "$M" -l ar -f creatives/c1/a.wav -np
ffmpeg -v error -y -ss $A -i $OUT -ar 16000 -ac 1 creatives/c1/b.wav && whisper-cli -m "$M" -l ar -f creatives/c1/b.wav -np
```
Whisper sometimes skips a whole stretch of a longer file. If a line seems missing, whisper that stretch alone
(`-ss <t> -t 8`) before you re-render anything.

Then run the quality checklist.
Write the ad caption (the post text), with the disclaimer if the landing page lacks it.

### 10. Approval stop
Send the student the path, the length, a beat-by-beat summary and the caption. The first video of a batch waits for
their verdict before you make the rest.

## Output

- **Video:** `out/<cN>-<product>-v<N>.mp4`. 1080×1920, 9:16, H.264 + AAC, −14 LUFS, `+faststart`, 30–60 s.
- **Alongside it:** the ad caption, and `creatives/<cN>/` with `solution.txt` and `remix.json` so the student can re-run
  it.
- **Message to the student:** the path, the length (part A + part B), what each beat shows, and the caption.

## Quality checklist

Run every check before sending. Fix anything that fails, then check again.

- [ ] Total 30–60 s; part A about 20 s, picked from anywhere, strongest moment first
- [ ] Part A is only the creator's real words: no new spoken hook, no other product, no result claims
- [ ] A text hook, if any, is a shocking fact or a common wrong belief, true, its source noted; never invented
- [ ] Part A's picture is untouched: no blur, frosted cards or delogo over their captions, logos or signs
- [ ] The switch sounds like one person's one thought; part A opens on a clean first word; part A and part B within 1 LU (remix.py's `LOUDNESS` line)
- [ ] One voice: part B is the creator's clone, every line whisper-checked, no slips
- [ ] Part B follows the order: bridge → why the usual fixes fail → why this works → product → social proof → offer → CTA, with no symptom recap and no false testimony
- [ ] Part B answers "why THIS solution?" with concrete reasons (what's different, how it works, what the viewer will notice), not just a description
- [ ] The social proof is real and from the student, word for word (or the student was told they have none, and part B runs on logic only)
- [ ] No claimed use: the clone never says or implies the creator used the product, unless the student confirmed they really did
- [ ] Only quick home fixes are compared: no doctor, medicine or treatment is said to fail or be wrong
- [ ] Part B shows only the product, its effect or a body render, and no pack before the line that names it; nobody talks to the camera; no clip twice; no frozen frames
- [ ] Body renders show how the product works: no guaranteed cure, no medical before/after, nothing discomforting
- [ ] Audience tag: off unless the student asked for it; when on, it names a group and runs over the whole video
- [ ] Order button with the pack cutout on the CTA line
- [ ] The pack's claim line (`pack_claim`), if it has one, can't be read in any frame: angle or distance, no blur
- [ ] All on-screen text rendered by us, in the creator's dialect, proofread; no AI-generated text in clips
- [ ] Compliance: no cure/treatment claims, no discomforting close-ups, the other product never shown or named
- [ ] Competitor footage (if any): the student was warned, the shots are transformed and their branding is hidden
- [ ] Disclaimer: you asked whether the student's landing page carries it. If it doesn't, the disclaimer is in the ad caption you hand over (never in the voice-over).

## References

| File | What it shows |
|---|---|
| `references/part-a.md` | Choosing the ~20 s, moving the hook, clean joins, covering the other product |
| `references/part-b-script.md` | Asking for social proof, the part B order, a natural switch, personal testimonies, voice slips |
| `references/examples/part-b-proof.md` | A full part B in the new order, every beat labelled (test product, test proof) |
| `references/examples/digesta-broll.md` | A real Flow product library for that part B: 10 clips, what each one is for, the drift found (test product) |
| `references/broll-prompts.md` | Product-only shots: Flow settings and prompts, competitor footage rules |
| `references/remix-config.md` | Every remix.json option |
| `references/examples/c7/` | The first approved remix (fertility tea, Gulf doctor): config and script |
| `references/examples/c6, c9, c10, c11/` | Levantine PCOS (and a short cut; its order number is made up), a personal testimony, a cut on the creator's question, scattered sentences |
| `references/products/*.md` | Oussama's real product notes: fertility tea, moringa tea (weight and colon angles), varicocele cream, Maral Gel (men), a diabetes drink. Approved wording, never-lists, rejections, shot libraries |

The examples are real work for specific products, made before some newer rules (now: ~20 s part A, product-only part
B, no word subtitles, part B in the persuasion order with social proof, the creator's footage untouched). Copy the
pattern, not the product's claims: every student's product gets its own facts, angle and proof.

## Gotchas

- **Flow finishes a clip but hangs on its download:** `node "${CLAUDE_SKILL_DIR}/scripts/flow_grab.js" "<tile title>" broll/<lib>/<id>.mp4`
  (reads the open Flow project in flow-mcp's Chrome; set `FLOW_MCP_DIR` if flow-mcp isn't in `~/flow-mcp`).
- **Flow signed out or "no project open":** the student signs in in Flow's own Chrome (`npm run login` in the flow-mcp
  folder), then `flow_new_project` and `flow_retry`.
- **Flow stops (a bot check, no generations or credits left, a failed tile, a glitch):** follow the shared
  rules' "When Flow stops" table. Name the cause only from Flow's own words (`flow_why.js` reads them); never
  switch Flow accounts yourself.
- **A part B clip shorter than its beat** is slowed down up to 1.8×; beyond that, plan a second shot for the beat.
- **A shot anchored less than ~0.55 s before the next one** is dropped by remix.py: anchor it earlier.
- **Different voices and takes have different levels:** remix.py normalises each line and matches part A to part B by
  itself. If its `LOUDNESS` line ever shows a gap over 1 LU, tell Oussama: it's a bug, not a setting.
- **Whisper mishears the first word of a very short clip:** with `try_starts.py`, read the pattern across several starts,
  then confirm on the render (part A's whisper must open on the right word).
- **Files to send from a phone:** make a 720p copy under 30 MB if the student needs to upload from their phone.
- **A digit followed by "?"** flips in right-to-left pills («من 6 إلى ?7»): no question mark after a number.
