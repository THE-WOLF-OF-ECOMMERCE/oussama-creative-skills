# Omni master prompt: the avatar clips and the media clips

Every clip prompt is built from this file. `scripts/plan.py` reads the two code blocks below (`omni-avatar` and
`omni-media`) and fills them in, so a change here changes every new podcast. Keep the `{PLACEHOLDERS}` as they are.

Sources: Oussama's Omni master template (2026-11-21, `omni-master-podcast.md`), merged with his short-podcast rules
(2026-12-13): fidelity lock, identity lock, static phone camera, natural performance, one fixed voice per avatar,
"says exactly" in the market's dialect, phone-mic audio, the negative list, no text in Omni.

## The avatar clip

```omni-avatar
Create a {D}-second vertical 9:16 realistic podcast video.
Quality / Fidelity Lock: Use the exact same lighting, texture and iPhone image quality as the reference image. Do not sharpen the footage. Do not enhance skin texture. Do not apply any AI beauty filter, skin smoothing, HDR effect, cinematic polish, artificial clarity or stylized color grade. Keep the video raw, organic and true to the reference image: {LIGHT}, natural softness, realistic exposure, slight camera grain.
Identity Lock: The reference image (the starting frame) is the exact identity and scene reference. Keep exactly the same face as the reference: the same facial structure and features, {LOOK}, the same skin tone, eyes, age and proportions, and the same overall likeness. {OUTFIT_AND_SEAT} Same set and same framing as the reference. No identity drift from clip to clip.
Scene: {SCENE}. Keep the environment exactly as in the reference image; nothing added or removed.
Camera: Static phone camera on a tripod at eye level, vertical 9:16, the same framing as the reference image. One continuous take with only subtle natural micro-movement. No cuts, no zooms, no pans, no cinematic camera moves.
Performance: {PERFORMANCE} {He} looks straight into the lens, talking to one person who is watching. Natural and candid: believable blinking, subtle head movement, accurate lip sync; {his} hands stay low and relaxed, with small open-palm gestures. Not acted, not announcer-like.
Voice: {VOICE}.
Dialogue: {He} says exactly, in {DIALECT}, with accurate lip sync and natural pacing: "{LINE}"
Timing: 0.0-{T0} s: {he} is about to speak, mouth closed. {T0}-{T1} s: {he} says the line. {T1}-{D} s: {he} has finished and holds a calm, natural expression, mouth closed, still looking into the lens.
Audio / Environment: Close, real phone-microphone sound in a quiet room. {His} voice close and clear, faint natural room tone. No music, no sound effects, no echo, no studio polish.
Style: Authentic Arabic podcast clip for Reels/TikTok. Raw phone footage. Natural skin texture. Slightly imperfect realism.
Negative constraints: No text overlays. No captions. No subtitles. No logos. No VFX. No 3D. No cartoon. No beauty filter. No skin smoothing. No face morphing. No identity drift. No flicker. No jitter. No warped hands. No extra fingers. Do not change {his} outfit, headwear, seat, microphone, the set or the framing.{NEG_MALE}
```

What fills each placeholder:

| Placeholder | From | Same in every clip? |
|---|---|---|
| `{LIGHT}` `{LOOK}` `{OUTFIT_AND_SEAT}` `{SCENE}` | the avatar's card in `avatars.json` | yes |
| `{VOICE}` | the avatar's card: **one fixed voice line per avatar, word for word in every clip**, so the voice doesn't change between clips | yes |
| `{PERFORMANCE}` | `delivery` in `pod.json`: one delivery for the whole podcast | yes |
| `{DIALECT}` | `dialect` in `pod.json` (the student's market) | yes |
| `{He}` `{he}` `{his}` `{His}` | the card's `gender` | yes |
| `{NEG_MALE}` | men only: " No shouting, no high-pitched voice for the man." (shared voice rules) | yes |
| `{LINE}` | the clip's row in `script.txt`, exactly as written, harakat included | no |
| `{D}` `{T0}` `{T1}` | clip length, 0.3 s lead, the line's estimated end (from its word count) | no |

The avatar image is passed as `first_frame`, never as a reference image: it fixes the face, the clothes, the set **and
the framing**, so every clip starts on the same picture. (Flow takes a first frame or reference images on a video,
never both.)

### Why it's written this way
- **One delivery, one voice line, one framing for the whole podcast.** Oussama's one-person podcast test (pod-host-cta,
  2026-11-18) changed energy from clip to clip ("once excited, once serious") and jumped between close-up and medium
  frames. Viewers heard and saw a different person each clip. Every clip now gets the same performance text, the same
  voice line and the same first frame.
- **The voice card for a man** carries the shared deep-voice wording, and the negatives add "No shouting, no
  high-pitched voice for the man". On a surprised or hurried line, Omni raised men's voices to 210–250 Hz (Maral
  couples, 2026-12-03). `check_clips.py` measures every male clip (under ~165 Hz).
- **Hands stay low and relaxed.** The product never appears in the avatar's hands, and the prompt never names the
  product or any prop, not even to rule it out: flow-mcp found that naming an object to forbid it put it in the
  picture. The product name is only spoken in the dialogue.
- **No text in Omni.** Omni burns garbled captions into talking clips. All text is added in the edit, in Thmanyah.
- **The timing line** keeps the mouth closed after the line, so a clip doesn't end mid-word and the edit has a clean
  tail to cut.

## The media clips (hook image, problem, ingredients, product)

Each media clip is its own text-to-video prompt, written per beat (`references/media.md`). `plan.py` adds this ending to
every one:

```omni-media
Vertical 9:16. One continuous shot with one slow camera move. No text overlays. No captions. No subtitles. No logos. No words, no letters and no numbers anywhere in the picture. Audio: quiet room tone only, no music, no speech.
```

A product shot (only when the student allows the product on screen, and only from the recommendation on) also gets the
product photo in `reference_images` and this line, from the cloning skill's product rules:

```omni-product
The product from the reference image is in shot. Keep its label exactly as in the reference: same layout, same text, same colours; do not change any letters. It stays still and unchanged; it is never turned or flipped. Exactly two hands, ten fingers, when hands are in shot. No face.
```

## A filled example (host-01, clip 1 of the energy test)

What `plan.py` wrote for the first clip of the test run (`examples/energy-test.md`). Every clip of that podcast has the
same text up to `Dialogue:`; only the line and its timing change.

```
Create a 6-second vertical 9:16 realistic podcast video.
Quality / Fidelity Lock: Use the exact same lighting, texture and iPhone image quality as the reference image. Do not sharpen the footage. Do not enhance skin texture. Do not apply any AI beauty filter, skin smoothing, HDR effect, cinematic polish, artificial clarity or stylized color grade. Keep the video raw, organic and true to the reference image: the same warm low lamp light and dark wood tones, natural softness, realistic exposure, slight camera grain.
Identity Lock: The reference image (the starting frame) is the exact identity and scene reference. Keep exactly the same face as the reference: the same facial structure and features, short black beard and moustache, dark eyes, red-and-white checkered shemagh with a black agal, the same skin tone, eyes, age and proportions, and the same overall likeness. Keep the red-and-white checkered shemagh with the black agal and the white thobe, seated at the same walnut table with the white mug and the tablet on its stand, and the black podcast microphone on its boom arm in the same place. Same set and same framing as the reference. No identity drift from clip to clip.
Scene: the same warm wood-panelled podcast studio with a brass table lamp, a framed picture, pampas grass and green plants behind him. Keep the environment exactly as in the reference image; nothing added or removed.
Camera: Static phone camera on a tripod at eye level, vertical 9:16, the same framing as the reference image. One continuous take with only subtle natural micro-movement. No cuts, no zooms, no pans, no cinematic camera moves.
Performance: Calm, warm and sure of himself, like an expert who explains something important to one person he respects. He looks straight into the lens, talking to one person who is watching. Natural and candid: believable blinking, subtle head movement, accurate lip sync; his hands stay low and relaxed, with small open-palm gestures. Not acted, not announcer-like.
Voice: a deep, low-pitched, warm voice of a 35-year-old Saudi man with a natural Saudi Gulf accent, calm and clear, close to the microphone; his voice stays deep and masculine in every line, even when he laughs, hurries or is surprised.
Dialogue: He says exactly, in Saudi Gulf Arabic, with accurate lip sync and natural pacing: "للي تخلص طاقته قبل العصر: القهوة ما تعطيك طاقة."
Timing: 0.0-0.3 s: he is about to speak, mouth closed. 0.3-5.3 s: he says the line. 5.3-6 s: he has finished and holds a calm, natural expression, mouth closed, still looking into the lens.
Audio / Environment: Close, real phone-microphone sound in a quiet room. His voice close and clear, faint natural room tone. No music, no sound effects, no echo, no studio polish.
Style: Authentic Arabic podcast clip for Reels/TikTok. Raw phone footage. Natural skin texture. Slightly imperfect realism.
Negative constraints: No text overlays. No captions. No subtitles. No logos. No VFX. No 3D. No cartoon. No beauty filter. No skin smoothing. No face morphing. No identity drift. No flicker. No jitter. No warped hands. No extra fingers. Do not change his outfit, headwear, seat, microphone, the set or the framing. No shouting, no high-pitched voice for the man.
```

The scene beside it in `flow-avatar.json`: `first_frame` = the avatar image, `aspect_ratio` 9:16, `model` "Omni 1.2
Flash", `resolution` 360p, `duration` 6, `variants` 1, `max_credits` 9. The length is always sent: without it Flow keeps
the last length it was set to (8 s after one 8 s clip, 2026-12-13).
