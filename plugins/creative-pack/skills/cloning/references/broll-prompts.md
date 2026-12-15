# Part B shots: product media only

Every part B shot shows **the product** (being used, drunk, poured, applied, prepared, its ingredients), **its effect**
(the before → after it creates), or a **body render** of how it works (an organ, blood flow, cells), with or without
the product in frame.

**Compliance for renders:** a render shows how the product works, never a guaranteed cure or a medical before/after
(no "diseased organ → healed organ"), and never a discomforting image (a red swollen-vein render was rejected). Never the creator or an avatar talking to the camera, and never an AI person looking
into the lens (Oussama, after c7 v1: "it looks like AI"). Hands, objects and people with their eyes down or turned away
are fine.

Plan one shot per beat, about one every 3–4 s of part B, and never use the same clip twice in a video (10–12 clips for a
long part B, 5–8 for a ~25 s one).

## Two sources

### 1. AI (Google Flow)
Flow changed on 2026-12-11. What works now:
- **Video:** text-to-video, `model: "Omni 1.2 Flash"`, `aspect_ratio: "9:16"`, `resolution: "360p"`, `variants: 1`,
  `duration: 6` (always sent: without it Flow keeps the last length it was set to), the student's **product photo in
  `reference_images`**. 6 credits per clip.
- **Stills (Nano Banana 3 / Pro)** are free, and vertical clips come from text-to-video above. An image that fails
  with "Flow has no "9:16" option" is not Flow refusing: a flow-mcp older than Flow's December image menu
  (2026-12-07) can't pick any shape. Update flow-mcp (doctor.py shows it); an up-to-date one made a 9:16 image
  (2026-12-13).
- **A before → after pair:** make the "before" clip first, then pass it (the finished .mp4) as `first_frame` of the "after"
  clip, so the second starts on the last frame of the first.
- One `flow_generate` call per library, in its own Flow project (`flow_new_project` first), with `max_credits` 9 on
  every scene (the price + 3, as in the other skills: a clip Flow quotes higher is skipped and nothing is spent).
- **Never write the Flow plan file by hand.** Write the shot list `broll/<lib>-shots.json` and run
  `python3 "${CLAUDE_SKILL_DIR}/scripts/plan_broll.py" broll/<lib>-shots.json`. It writes `broll/flow-<project>.json`
  (`project`, `scenes` with every Flow setting above, `outputs`: one file per clip in `broll/<lib>/`) for the clips
  not on disk yet, adds the rows of the library note `broll/<lib>.md`, and prints the clips and credits. Right after
  `flow_generate`, run `python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/flowq.py" watch broll/flow-<project>.json` in
  the background (shared rules): it saves each clip to its file, retries failures and recovers time-outs. Digesta test
  (2026-12-14): 10 clips, 60 credits, every clip saved on the first attempt.
- Say the number of clips and the total credits before queueing (plan_broll.py prints the line), and wait for the
  student's go-ahead.

### The shot list (`broll/<lib>-shots.json`)
```json
{"product_photo": "product.jpg", "quality": "360p",
 "shots": [
  {"id": "02-render-gas", "beat": "bridge", "shot": "Body render: gas bubbles gather in the gut",
   "use": "line 1, the bridge", "prompt": "Create a vertical 9:16 clean 3D educational animation. ..."},
  {"id": "09-cta", "beat": "cta", "pack": true, "shot": "The box and a glass of warm drink, empty top third",
   "use": "lines 6-7, offer and CTA", "prompt": "Create a vertical 9:16 realistic product close-up, ..."}
 ]}
```
- `id`: two digits and a short name; it is the clip's file name (`broll/<lib>/09-cta.mp4`).
- `beat`: `part-a` (a cutaway over part A's joins, product-free), `bridge`, `fixes` (why the usual fixes fail),
  `works` (what's different, the ingredients), `product` (the name, how to use, the effect), `proof`, `cta`.
- `pack: true` puts the product photo in `reference_images`. plan_broll.py refuses it before the `product` beat.
- `after: "<id>"` (optional) starts the clip on the last frame of a finished clip: the "after" of a before → after pair.
  Flow takes a first frame or references, never both, so the pack comes from the "before" clip.
- plan_broll.py adds what a prompt lacks: the pack lock on pack shots, "Audio: quiet room tone only, no music, no
  speech." and the no-text line. It warns when a person is in shot with no face rule, or hands with no count.
- The real Digesta shot list: `examples/digesta-broll.md`.

### 2. Competitor ads (the student's own downloads)
Before using any: **warn the student.** The footage belongs to someone else (copyright), and reused ad footage gets
ads rejected or flagged as unoriginal. Recommend recreating the shot with Flow. If the student still wants it:
- Use only shots where the action is generic (hands pouring, applying, a glass, a before → after) and **their product,
  logo and text are hidden or out of frame**. A shot where their product is the hero can't be used: part B shows the
  student's product.
- Transform it: crop in, change the speed, regrade. Never mirror it (a flipped label reads backwards).
```bash
ffmpeg -i competitor.mp4 -an -vf "crop=iw*0.82:ih*0.82,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setpts=PTS/1.1,eq=contrast=1.06:saturation=1.1:brightness=0.01" -r 30 broll/comp/shot-01.mp4
```
- Then hide anything left: `delogo=x:y:w:h` for a fixed logo, or cut around it.

## Prompt rules that worked (Nov–Dec 2026)
- **No face, or eyes down.** "No face", "cropped from the shoulders down so no face is ever visible", "eyes down".
  Check people shots at 8 fps all the way through: in the Digesta test, "framed from the chest down so his face is
  never in frame" still showed the chin at the top edge, and when the man leaned back his mouth came into frame at
  3.6 s. Use the clip only up to that point (`ffmpeg -t 3.6`); remix.py slows a short clip up to 1.8×.
- **One small action** with a start and an end: drop herbs, pour water, squeeze the tube, tick a day, set the pack on a
  shelf. No continuous fiddling.
- **The pack:** pass the product photo as reference and write "Keep the pack label exactly as in the reference: same
  layout, same text, same colours; do not change any letters." In the video: "The pack stays perfectly still and
  unchanged; its label and printing never change." Never turn or flip the product.
  flow-mcp adds "never add words or letters anywhere in the picture" to every video prompt; the label still came out
  right on the front of the box in all 4 Digesta pack shots. The drift went elsewhere: lettering invented on the box's
  top face or on the lids behind (2 of 4), and the small ingredient line garbled once. Look at the top face and the
  small print too; small print is ~10 px tall in the final 1080×1920, unreadable on a phone.
- **Room for our text:** the keyword pills sit at the top (y=250) and the proof badge at about y=520. Write "the box
  sits in the lower half of the frame, with empty space in the top third" (the Digesta CTA shot). The Digesta pour
  shot, with the box at the back of the frame, put the box's top edge under the pill.
- **Hands:** "Exactly two hands, ten fingers." Check every clip frame by frame (a 3-hands still happened once).
- **Unwanted text:** calendars, tests and screens get "printed words and numbers are blurred and unreadable". No text
  overlays, captions or logos.
- **Audio:** "quiet room tone only, no music, no speech" (the cloned voice goes on top).
- **Compliance:** no body parts in pain, no fluids, no cream on a fingertip, no clinics or scrubs (shared rules).

## Video template (text-to-video, product photo in reference_images)
```
Create a vertical 9:16 realistic close-up, raw phone-video look. <scene: whose hands, doing what, where, one action
start → end>. The product from the reference image is in shot; keep its label exactly as in the reference, it stays
still and unchanged. No face. Locked-off camera, soft natural light. Exactly two hands, ten fingers.
Audio: <quiet room tone / soft pouring water>, no music, no speech. No text overlays. No captions. No logos.
```

## Shot ideas by beat
Part B names the product at beat 4, and the pack appears only once it is named (shared rules). Before that line, the
shots are body renders and the ingredients alone.

| Beat | Shot |
|---|---|
| Bridge (before the name) | a body render of the problem (Digesta: gas bubbles gathering in a translucent gut) |
| Why the usual fixes fail | a body render where nothing changes inside (Digesta: food turning slowly in a sluggish stomach) |
| What's different / how it works (inside) | a body render: the organ or process the blend acts on, calm and clean (ovaries glow, blood flowing, a warm glow travelling along the gut) |
| How it works (ingredients) | each ingredient alone, one at a time: poured, sliced, dropped into the cup or bowl. No pack yet |
| The product, how to use | the pack in shot while the product is prepared, drunk, applied (hands only) |
| The effect | a before → after pair: the same prop or gesture, changed (flat belly, firm rope, thumbs up; Digesta: a tired hand on the stomach in part A, a relaxed one after lunch in part B) |
| Value / proof | several packs lined up, still, no hands (the Digesta labels held); a courier hands over the box (COD) |
| CTA | the pack + a cup or glass, clean background, room for the order pill |

Examples of real libraries: `products/fertility-tea-broll.md`, `products/moringa-weight-broll.md`. Their renders
(ovaries glow) are fine; some older shots (a calendar or a pregnancy test without the pack) were made before the
product-only rule: don't copy those. A whole library made in the current order, with every clip's drift:
`examples/digesta-broll.md` (test product).
