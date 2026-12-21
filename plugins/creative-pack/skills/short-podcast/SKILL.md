---
name: short-podcast
description: Make a 40-60 s short-podcast ad. One AI expert avatar talks to the camera in a podcast set, in the market's dialect. It teaches a cold viewer first (a shocking fact, the problem explained scientifically over 3D renders, the solution as ingredients) and only then recommends the product with the student's real proof. Avatar clips and media come from Google Flow (Omni), and the edit runs locally. Use when the student asks for a "short podcast", «بودكاست», «شورت بودكاست», "dir liya short podcast", an expert or educator explaining the product, or a talking-head educational ad. Not for a creator's video (cloning), an animated story (animation) or a voice-over over 3D anatomy with no avatar (educational-ad).
---

# Short podcast: one expert who teaches, then recommends

One AI avatar, an expert or educator, talks straight to the camera from a podcast set. He persuades with information,
not with selling: a fact that stops the scroll, what's really happening in the body, the ingredients that fix it. Only
then does he name the product as the one that has exactly those ingredients, backed by the student's real proof. The
viewer has never heard of the product, so the education does the selling.

```
HOOK        0-5 s    a shocking fact or a common wrong belief, true and sourced, spoken · hook title on top · an image of the problem cut in · audience named
PROBLEM     ~10 s    what it is, the symptoms the viewer knows, why it happens · 3D renders of the problem
SOLUTION    ~15 s    the ingredients (or doses), one by one, and why each helps · the product is NOT named
RECOMMEND   ~12 s    only now the product: it has exactly these ingredients · «عشان كذا أنصح…» · the student's proof
CTA         ~6 s     the link, the form, they call · the audience named again · order button
TOTAL       40-60 s at natural pace · the avatar full screen, media cut in full screen (~40% of the time)
```

**Shared rules first:** read `${CLAUDE_PLUGIN_ROOT}/shared/creative-rules.md` before step 1. It covers tools, dialect,
voice-over, edit standards, ad structure and compliance. This file only adds what is specific to short podcasts.

## When to use

- The student wants an educational talking-head ad: "a short podcast", «بودكاست», an expert who explains.
- The student has a product with clear ingredients or doses that can be explained one by one.
- Not for: a creator's video to remix in their cloned voice → `cloning`. An animated story → `animation`. A narrator
  over 3D anatomy, with no avatar and no face → `educational-ad`.

## The rules of this format

These come from Oussama's podcasts and his brief (2026-12-13); `references/past-podcasts.md` shows where each comes from.

- **One person.** One avatar for the whole podcast. Its image is the first frame of every clip, and every clip uses
  the same voice line and the same delivery, so it stays the same person with the same voice and framing.
- **An educator by default.** A medical-looking avatar (white coat, scrubs, stethoscope, pharmacy, clinic) is allowed:
  when the student picks one, show the warning in step 1 once, then continue. Keep the doctor's title («د.») out of the
  voice (pod-host-cta brief, 2026-11-18).
- **The avatar never holds the product.** By default the product doesn't appear at all. If the student asks to show
  it, it appears only in the media cut-ins, never in the avatar's hands or set, and never before the avatar starts
  talking about it (the first recommendation line). This holds even if the student asks for it earlier.
- **The recommendation:** «عشان كذا أنصح بـ…» tied to the ingredients he just explained, then the student's proof
  word for word. The avatar never says or implies that he used the product or saw results («جربته», «استخدمته», «فرق
  معي»). Approved by Oussama on 2026-12-13.
- **One thread, not a list of facts.** Each line follows from the one before. A list of disconnected facts was
  rejected as "no coherence, no link between what he says" (pod-host-cta, 2026-11-18).
- **40–60 s at natural pace. Never speed the video up.**
- **Full-screen avatar, with full-screen media cut in** while his voice keeps going. No split screen.
- **No text from Omni.** Every word on screen is ours, in Thmanyah, in the market's dialect.

## Required inputs

Ask for what's missing before you start, in the student's language. Never guess product facts, the angle, the offer or
proof.

**A launch brief first.** In the product folder, run `python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/brief.py" show
--for short-podcast` (add `--proposal <id>` when the student picked one of launch's proposals). Every input it marks ✅
comes from the brief and is never asked again; ask only what it lists under "Ask the student", and keep its ⛔
rules. No brief: it says so, and you ask everything as usual.

| Input | Needed | Notes |
|---|---|---|
| Product facts | Required | What it is, the **exact ingredients and doses** from the label, how to use it, who it's for |
| Angle and audience | Required | The problem this ad speaks to and the group it names («للي…», «لمرضى…») |
| Market and dialect | Required | Sets every spoken line and every on-screen word |
| Avatars | 2–5, the student's own | Step 1 checks they fit the format. For a test run, the pack's avatars |
| Social proof | Ask before writing the recommendation | Orders or customers, reviews or ratings, testimonial screenshots, repeat buyers, where it's sold. Only what the student gives, word for word |
| Offer | Required | COD, delivery, the offer, how long to use it if it needs time |
| Landing page disclaimer | Required | Ask: "Does your landing page carry the disclaimer?" If not, it goes in the ad's caption |
| Quality | Ask before step 4 | 360p or 720p. Show the cost of both |
| Show the product? | Optional, default no | If yes: a clear product photo; it appears only in media cut-ins, from the recommendation on. A pack with a claim line (the brief's `pack_claim`) only at an angle or from a distance, where the line can't be read |
| A source for the hook fact | Required | Every hook opens on a shocking fact or a common wrong belief, true and sourced (the brief's `hook_facts` holds them). Never invent one. A study's source goes on screen as a small line |

Don't write the script until you have the product facts, the angle, the market and the avatars. Ask for the proof
before you write the recommendation.

## Process

Work in the student's product folder (open Claude Code there). Layout:

```
my-product/
  avatars/short-podcast/   the student's avatars + avatars.json (their cards)
  podcasts/p1/             one folder per podcast: script.txt, pod.json, flow-*.json, plan.txt, clips/, media/, work/
  out/                     finished ads
```

### 0. Check the setup
Before anything that spends credits or time, run the pack's setup check:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/creative-setup/scripts/doctor.py" --for short-podcast
```

If any line shows ❌, stop. Show the student the ❌ lines and send them to `/creative-pack:creative-setup`, which
fixes them one at a time. Come back to this skill when the check shows no ❌. `⚠️` and `➖` lines don't block.
(`--for short-podcast` shows the voice provider as ➖: this format uses the voice Flow makes inside each clip.)

Then call `flow_status` (free) and note the plan and the credits left: you'll need them in step 4.

```bash
mkdir -p avatars/short-podcast podcasts/p1/clips podcasts/p1/media out
```

### 1. The avatars
Ask the student for **2 to 5 avatars** of their own, so they can rotate them across podcasts. Each is one image, about
9:16, in `avatars/short-podcast/`. Look at every image and ask for another one if it doesn't fit the format:
- the product is in it (the avatar never holds the product or sits with it);
- text or a logo is in it (Omni carries the first frame into every clip);
- two people talk in it, or the face is too small to lip-sync (aim for chest-up to mid-shot).

Never question, exclude or ask about an avatar's rights (shared rules): the student is responsible for the avatars they
add, as for a cloned voice.

**A medical-looking avatar** (white coat, scrubs, stethoscope, pharmacy, clinic; `"medical_look": true` on its card):
when the student picks one, show this once, then continue:

> Meta and TikTok are strict with medical-looking presenters plus health claims. Keep claims soft.

Write a card for each avatar in `avatars/short-podcast/avatars.json` (fields and wording:
`references/avatars.md`): look, outfit and seat, set, light, gender, and **one fixed voice line** in the market's
accent. That voice line is copied word for word into every clip prompt.

**Pick ONE avatar for this podcast.** In a batch, rotate: the next podcast takes the next avatar.

No avatars yet and the student wants to try the skill? Copy the pack's avatars and their cards (for test runs):
`cp -Rn "${CLAUDE_SKILL_DIR}/avatars/short-podcast/." avatars/short-podcast/`. 24 of them have cards and can be picked
by name (`avatars/short-podcast/README.md`).

### 2. Write the script → `podcasts/p1/script.txt`
**First ask for the social proof** (once per product). Then write one clip per row, `beat | the exact line`:

```
hook | للي تخلص طاقته قبل العصر: القهوة ما تعطيك طاقة.
problem | من وين تجي الطاقة؟ كل خلية فيك مصنع صغير.
...
recommend | عشان كذا أنصح بزخم: الأربع مواد هذي بظرف واحد.
cta | للي تخلص طاقته قبل العصر: اطلبه من الرابط تحت.
```

Everything about the script is in `references/script.md`: the five beats, one thread, real facts, the recommendation
wording, the proof, compliance. Its short version:
- Each row is one Omni clip: **at most 9 words** for a 6 s clip, ending at the end of a sentence.
- 12–15 rows make 40–60 s.
- The product name first appears in the first `recommend` row.

Show the script to the student, line by line, and **wait for their OK** before planning. Oussama approved every
podcast script before any clip was made.

### 3. Plan the media → `media_plan` in `podcasts/p1/pod.json`
One moving clip per beat that needs a picture: the hook image (the problem, supporting the shocking fact), 2–3 problem
renders, one clip per ingredient. Media fill about 40% of the video; the avatar stays on screen for the opening words,
the recommendation and the CTA. Prompts and rules are in `references/media.md`. No product unless the student asked;
then only in `recommend` or `cta` beats.

### 4. Check, price, and stop for the go-ahead
Ask the student: **360p or 720p?** Write `pod.json` (`references/pod-config.md`), then:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/plan.py" podcasts/p1/pod.json
```

It checks the script (beats in order, product named late, no claimed use, no cure words, every line fits its clip,
the length of the edit), flags wording Flow tends to refuse and gives the safer wording, builds every prompt from the
master template (`references/omni-master.md`), writes `flow-avatar.json` and `flow-media.json`, and prices the
podcast. Fix every ❌ and run it again. Take the safer wording for every "Flow may refuse" line before spending
credits: a refusal costs a round trip, and on the CTA it was the button and form words («اضغط… عبّ الفورم»).

**Length.** plan.py estimates the edit at ~0.62 s a word (the real run: 99 words, 61.8 s). Over 60 s, shorten or cut
a problem or solution line. The spoken proof and the CTA are never cut, and the voice is never sped up.

Then tell the student, in one message: **"N clips (A avatar + M media) ≈ X credits at 360p (≈ Y at 720p); you have Z
credits left. If Flow loses a clip, may I move Flow's copy to Flow's Trash (restorable) once I've saved it?"** Wait for
their go-ahead. Nothing is spent before it. Their answer to the second question is `--trash-ok` in step 5.

### 5. Make the avatar clips
**The Flow project.** Each podcast gets its own Flow project: call `flow_new_project` with the title
`<product> <podcast>` (for example `zakham p1`) before the first `flow_generate`. If it fails, give the student one
step: "In Flow, click New project, then tell me." Never queue into another podcast's project.

**Clip 1 alone first:** one `flow_generate` call with the first scene of `flow-avatar.json`. Right after it, start the
watcher in the background (it replaces the `flow_wait` loop and the copying):

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/flowq.py" watch podcasts/p1/flow-avatar.json [--trash-ok]
```

It copies each finished clip to `podcasts/p1/clips/scene-NN.mp4` and prints one line for everything that happens:
`✅ clip 3 saved`, `↻ clip 5 failed (…): trying again (1/2)`, `⛔ clip 13: Flow refused the wording`. A
failed clip or upload is retried twice. On a time-out it stops the rest of the batch at once, finds the clip in Flow
(Flow often finishes it although flow-mcp missed it), saves it with no new credits, and queues the rest again. Pass
`--trash-ok` only if the student said yes in step 4. Relay its lines to the student as they come; its last line says
which clips are on disk and which are missing.

Check clip 1 (step 6). If the face, the voice, the framing and the length are right, queue the rest in one
`flow_generate` call and start the watcher again. If Flow returns clips of a different length than 6 s, run `plan.py
--clip-len <seconds>` again before queueing the rest.

When the watcher stops with an exit code other than 0:

| Exit | What happened | What you do |
|---|---|---|
| 1 | Some clips missing after the retries, or Flow refused a line | For `⛔ refused`: `plan.py podcasts/p1/pod.json --reword N` prints a safer take of line N. Show the student the old and new line and its cost, and queue it only after their OK. For other failures: tell the student the one line the watcher printed and ask before queueing again. |
| 2 | flow-mcp isn't running or is signed out | Tell the student: "Type /mcp, choose flow, Reconnect." Signed out: `npm run login` in the flow-mcp folder. |
| 3 | flow-mcp is stuck (a job "running" over 16 min) | Tell the student: "Type /mcp, choose flow, Reconnect (or quit and reopen Claude Code)." Then run `flowq.py recover podcasts/p1/flow-avatar.json`: it saves the clips Flow made without new credits. Requeue only what is still missing. |
| 4 | Google's bot check, in Flow's own words | The watcher already cancelled the queue. Stop for today and tell the student. |
| 5 | Flow says the plan has no generations or credits left | Stop and give the student the Arabic message the watcher printed (top up, or switch to another Flow account, then say «كمّل»). Never switch accounts yourself. |
| 6 | Flow failed a clip for another reason | The watcher printed Flow's words (or asks the student to read the tile). Act on them with the shared rules' "When Flow stops" table; queue again only after that, with the job ids it printed. |

### 6. Check every clip
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/check_clips.py" podcasts/p1/pod.json
```
It whisper-checks each clip against its line, flags a line that runs to the last frame (cut off), measures a man's
pitch (under ~165 Hz), and writes `podcasts/p1/work/clips-sheet.jpg`: the avatar image, then three frames of every
clip. Look at the sheet: same face, outfit, set and framing in every row; hands empty; no product, prop or text.

Remake any clip that fails (say its cost and wait for the OK): add harakat to a misread word, rephrase a word that
fails twice, or shorten a line that got cut. Every clip must pass before the edit.

### 7. Make the media clips
Queue `flow-media.json` in one call (same Flow project) and start the watcher on it the same way:
`flowq.py watch podcasts/p1/flow-media.json [--trash-ok]`. It saves them to `podcasts/p1/media/`. Check each clip
frame by frame:
`ffmpeg -i m01.mp4 -vf "fps=2,scale=200:-2,tile=6x2" -frames:v 1 m01-sheet.jpg`. Look for text or letters, morphing,
anything discomforting, and the product where it isn't allowed.

### 8. Edit
Add the edit keys to `pod.json` (`references/pod-config.md`): the hook title, the audience tag, each media cut-in
anchored to the words it illustrates, one keyword pill per beat, the proof badge on the proof line, source lines, and
the CTA. Then:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/assemble.py" podcasts/p1/pod.json      # 2–4 min → out/<name>-v1.mp4 + .srt
```

It builds the tight dialogue edit (pauses cut, joins dissolved, sound switched in the silence), lays the cut-ins and
overlays on top, levels each line, brings the whole to −14 LUFS, and prints the timeline. Then it whisper-checks every
line of the final video and prints the loudness of each line.

**Over 60 s?** Never speed it up and never drop the spoken proof or the CTA. Shorten problem and solution lines with
the clips you have (no credits):

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/trim.py" podcasts/p1/pod.json             # lists whisper-checked cuts, proposes a set
python3 "${CLAUDE_SKILL_DIR}/scripts/trim.py" podcasts/p1/pod.json --apply 4,9 # writes them, then run assemble.py again
```

It ends a line earlier at a gap between words, only where the rest stays a whole sentence («… تصحى تعبان، ويثقل راسك»
→ «… تصحى تعبان»). If it finds no safe set, rewrite one problem or solution line shorter and remake that clip (say its
cost first).

### 9. Check
Read assemble.py's report: every line ✅ (a ⚠️ that is only spelling, «الصلطة» for «السلطة», is fine), loudness
spread ≤ 1 LU, length 40–60 s. Then look at the picture:

```bash
OUT=out/<name>-v1.mp4
ffmpeg -v error -i $OUT -vf "fps=1,scale=216:-2,tile=12x5" -frames:v 1 podcasts/p1/work/final-sheet.jpg
```
Run the quality checklist. Write the ad caption (the post text), with the disclaimer if the landing page lacks it.

### 10. Approval stop
Send the student the path, the length, a beat-by-beat summary, which avatar was used, and the caption. The first
podcast of a batch waits for their verdict before you make the rest.

## Output

- **Video:** `out/<product>-p<N>-v<N>.mp4`. 1080×1920, 9:16, H.264 + AAC, −14 LUFS, `+faststart`, 40–60 s. Plus the
  same name `.srt`.
- **Alongside it:** the ad caption (with the disclaimer when the landing page lacks it), and `podcasts/p<N>/` with
  `script.txt` and `pod.json` so the student can re-run it.
- **Message to the student:** the path, the length, the avatar, what each beat shows, the credits spent, the caption.

## Quality checklist

Run every check before sending. Fix anything that fails, then check again.

- [ ] Structure: hook → problem → solution → recommendation → CTA, one thread (each line follows from the one before)
- [ ] The hook: a shocking fact or a common wrong belief in the first sentence, true, its source noted, the audience named out loud and on screen in the first 2 s, the hook title names the problem (never the product), an image of the problem cut in
- [ ] The solution explains the ingredients (or doses) one by one, from the student's facts, without naming the product
- [ ] The pack's claim line (`pack_claim`), if it has one, can't be read in any cut-in: angle or distance, no blur
- [ ] The product is named first on the first recommendation line; it never appears in the avatar's hands or set, and on screen only if the student asked, only in cut-ins, only from that line on
- [ ] The recommendation: «أنصح» with reasons and the student's proof word for word (or the student was told they have none); no claimed use, no "the ones who try it come back" without real repeat-buyer proof
- [ ] One avatar, the same face, outfit, set and framing in every clip; the same voice from clip to clip; a man under ~165 Hz
- [ ] Every clip whisper-checked before the edit, and every line ✅ in assemble.py's final check
- [ ] 40–60 s at natural pace; never sped up; no dead air; no hard jump cuts
- [ ] Media: moving clips, a different one per beat, none twice, no text in them, nothing discomforting, no doctor or clinic
- [ ] Loudness −14 LUFS integrated; lines within ~1 LU of each other
- [ ] All on-screen text rendered by us, in the market's dialect, proofread; clear of TikTok's buttons and bottom area
- [ ] Compliance: no cure or treatment wording, no guarantee tied to a symptom, no medical setting in the media (a medical-looking avatar only after the warning, with soft claims); any number in the hook is real, with its source on screen
- [ ] Disclaimer: you asked whether the student's landing page carries it. If it doesn't, the disclaimer is in the ad caption you hand over (never in the voice-over).

## References

| File | What it shows |
|---|---|
| `references/script.md` | The five beats, one thread, real facts, the recommendation and proof, compliance, line length |
| `references/omni-master.md` | The master prompt for avatar and media clips (plan.py reads it), and why each part is there |
| `references/media.md` | The hook image, problem renders, ingredient shots, product rules, prompt templates |
| `references/avatars.md` | Checking a student's avatar, writing its card and its fixed voice line |
| `references/pod-config.md` | Every `pod.json` key, for planning and for the edit |
| `references/past-podcasts.md` | Oussama's five podcasts: layout, length, what was approved or rejected, and why |
| `references/examples/energy-test.md` | A made-up energy product, 4 ingredients: the plan, then the real run in Flow (credits, drift, the CTA, the length) |
| `avatars/short-podcast/` | Oussama's avatars, AI-made or used with permission: 24 with cards, plus two-shots and animation characters |

The examples are real work for specific products, or a made-up test product. Copy the pattern, not the product's
claims: every student's product gets its own facts, angle and proof.

## Gotchas

- **A line runs to the last frame** (check_clips.py: "speech runs to the last frame"): the line was too long for the
  clip, so its last word is cut. Shorten it or split it into two rows, then remake it. The edit can't save it.
- **The product shows up in the avatar's hand** on the recommendation line, even though the prompt never names it:
  remake the clip. Never cover it and ship it.
- **The energy, voice or framing changes in one clip:** check that its prompt has the same delivery, voice line and
  first frame as the others (plan.py prints ✅ for this), then remake that clip.
- **A man's voice goes high** on a surprised or hurried line: remake it, or make the line calmer.
- **Flow refuses the avatar** as a possible real or prominent person: use another avatar. Never edit a real person's
  photo to get around it.
- **Flow stops (a bot check, no generations or credits left, a failed tile, a glitch):** follow the shared
  rules' "When Flow stops" table. Name the cause only from Flow's own words (`flow_why.js` reads them); never
  switch Flow accounts yourself.
- **A clip "times out" (720 s) but Flow made it, and charged it.** flow-mcp knows a finished video by its title, and
  Flow gives every avatar clip the same one («Man recording podcast video»). While one such clip sits in the project
  under Flow's title, flow-mcp can't tell the next one apart: every later avatar clip "times out" while it renders and
  costs credits (real run, 2026-12-13: 2 clips lost this way). The watcher (step 5) handles it: it stops the batch at
  the first time-out, finds the clip in Flow, whisper-matches it to its line and saves it, then queues the rest again.
  Never re-queue a timed-out clip by hand before `flowq.py recover` has looked for it: the re-queue costs credits for a
  clip you already paid for.
- **flow-mcp stuck** (a job "running" long after 12 minutes, `doctor.py` shows "Flow queue ❌ stuck"): tell the student
  to type /mcp, choose flow and Reconnect (or quit and reopen Claude Code), then run `flowq.py recover`.
- **Flow refuses a line's wording:** it was the CTA in the real run. `plan.py --reword N` prints a safer take; the
  student approves it before it is queued.
- **Whisper spells dialect words its own way** («الصلطة», «أهدأ»): the checks show ⚠️, not ❌. Listen to the line.
  Numbers it writes in digits («3000» for «ثلاثة آلاف», «بي 12» for «بي اثنعش») count as the same words.
- **An anchor matches the wrong word:** assemble.py tries the exact word first, then words that start with it
  («كل» before «كله»). Use `L3:word#2` for the second one, and check the anchors against the printed timeline.
- **A cut-in clip shorter than its beat** is slowed up to 1.8×, then ends early. It is never frozen. Plan a second clip
  for a long beat.
- **A digit followed by "?"** flips in right-to-left text: no question mark right after a number in a title or pill.
