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
  (2026-12-07) can't pick any shape. Update flow-mcp (doctor.sh shows it); an up-to-date one made a 9:16 image
  (2026-12-13).
- **A before → after pair:** make the "before" clip first, then pass it (the finished .mp4) as `first_frame` of the "after"
  clip, so the second starts on the last frame of the first.
- One `flow_generate` call per folder, and the `flow_wait` loop in the same process with its `job_ids`.
- Say the number of clips and the total credits before queueing, and wait for the student's go-ahead.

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
- **One small action** with a start and an end: drop herbs, pour water, squeeze the tube, tick a day, set the pack on a
  shelf. No continuous fiddling.
- **The pack:** pass the product photo as reference and write "Keep the pack label exactly as in the reference: same
  layout, same text, same colours; do not change any letters." In the video: "The pack stays perfectly still and
  unchanged; its label and printing never change." Never turn or flip the product.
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
| Beat | Shot |
|---|---|
| Bridge / the solution exists | the pack on a table in morning light; hands picking it up |
| How it works (ingredients) | the ingredients next to the pack, one at a time; dropped into the cup or bowl |
| How to use | the product being prepared, drunk, applied (hands only) |
| The effect | a before → after pair: the same prop or gesture, changed (flat belly, firm rope, thumbs up) |
| How it works (inside) | a body render: the organ or process the ingredient acts on, calm and clean (ovaries glow, blood flowing) |
| Value / proof | several packs lined up; a courier hands over the box (COD) |
| CTA | the pack + a cup or glass, clean background, room for the order pill |

Examples of real libraries: `products/fertility-tea-broll.md`, `products/moringa-weight-broll.md`. Their renders
(ovaries glow) are fine; some older shots (a calendar or a pregnancy test without the pack) were made before the
product-only rule: don't copy those.
