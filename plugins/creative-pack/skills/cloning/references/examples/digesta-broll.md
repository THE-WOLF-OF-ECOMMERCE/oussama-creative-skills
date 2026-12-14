# Example product library: Digesta (real Flow clips, test product)

**Read this first.** Digesta is a stand-in test product (a herbal digestion blend in sachets, a drawn green box), made
for the test in `part-b-proof.md`. Copy how the library is planned, prompted and checked, never the product. Made
2026-12-14 in one Flow project: Omni 1.2 Flash, 9:16, 360p, 6 s, `variants` 1, the box photo in `reference_images` for
the pack shots. 10 clips, 60 credits, every clip saved on the first attempt by `flowq.py watch`.

The order follows part B: no pack before the line that names it (beat 4), so the first six clips have no box.

In the shot list for `scripts/plan_broll.py` the beats are: 01 `part-a`, 02 `bridge`, 03 `fixes`, 04–06 `works`,
07–08 `product`, 09 `cta`, 10 `proof`, and 07–10 have `"pack": true`. Run on that list, plan_broll.py writes the same
10 scenes that were first queued from a hand-written file: the same prompts, the box photo on the same 4 pack shots,
60 credits (with `max_credits` 9; the hand-written file had 6).

| # | Shot | Used on (part-b-proof.md line) | Drift found in the frame check |
|---|---|---|---|
| 01 | A man in a thobe on a sofa rests a hand on his stomach, tired; no pack | part A cutaway over both joins | his mouth came into frame at 3.6 s as he leaned back: used 0–3.6 s, slowed 1.6× by remix.py |
| 02 | Body render: translucent torso, gas bubbles gather in the gut | 1 bridge | none |
| 03 | Body render: a glass stomach, food turning slowly, sluggish | 2 why the usual fixes fail | none |
| 04 | Body render: a golden glow starts in the stomach and travels along the gut | 3 what's different | none |
| 05 | Fennel seeds poured from a wooden scoop into a bowl | 3 الشمر | none |
| 06 | A ginger root sliced on a board | 3 الزنجبيل (and النعناع: no mint clip yet) | none |
| 07 | The box at the back; two hands pour a green sachet into warm water | 4 the name, how to use | label exact; the box sat high, so the top pill overlapped its edge |
| 08 | After lunch a man leans back, hand on a calm stomach, the box on the table | 4 "you feel the difference after meals" | chin at the top edge; lettering invented on the box's top face; «نعناع» garbled in the small print |
| 09 | The box and a glass of warm drink, steam, empty top third | 6–7 offer, CTA | label exact |
| 10 | A row of boxes on a shelf, slow push-in, no hands | 5 social proof, under the badge | front labels exact; lettering on the lids of the blurred boxes behind |

What it cost: with 60 credits there were 9 part B clips for a 38.6 s part B, about one every 4.3 s, and the mint line
fell on the ginger clip. The next video in the batch reuses clips 02–10 and adds one mint clip.

## Two prompts that worked

A body render (02):
```
Create a vertical 9:16 clean 3D educational animation. A translucent glass-like human torso stands against a dark navy
background; inside it, the stomach and the coiled intestines glow a soft cool blue. Small round air bubbles drift
slowly through the intestines and gather in a few places, so the belly area looks slightly puffed. Very slow push-in
toward the belly. Calm, clean, modern medical-illustration style, soft rim light. Audio: soft low ambient hum, no music,
no speech. No text overlays. No captions. No subtitles. No logos.
```

A pack shot (09, the box photo in `reference_images`):
```
Create a vertical 9:16 realistic product close-up, raw phone-video look. The product box from the reference image
stands upright on a clean light stone counter, its front label facing the camera, beside a clear glass of warm
light-brown herbal drink with a little steam rising. The box sits in the lower half of the frame, with a plain
soft-focus kitchen background and empty space in the top third. Keep the box exactly as in the reference: same shape,
same layout, same text, same colours; do not change any letters. The box stays perfectly still and unchanged in every
frame; it is never moved, turned or flipped. Very slow push-in. Soft morning daylight. Audio: quiet room tone only, no
music, no speech. No text overlays, no captions, no subtitles: the only printing in the picture is the box's own label.
```
