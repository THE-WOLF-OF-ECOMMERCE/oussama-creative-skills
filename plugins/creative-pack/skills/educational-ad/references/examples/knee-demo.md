# Pipeline test: knee, Gulf Arabic (2026-12-18)

Oussama's first run of the whole pipeline, made to prove the tools before a real ad. It spent **0 credits**: 7 free
Flow stills, a free Gemini voice, the edit on the computer. It is a test, not an approved ad: it covers the hook and the
start of the cause (19 s), with no music, no Omni clip, no solution and no CTA yet. The video itself is not in the pack.

## What it proved

- Gemini's **Sadaltager** reads simple Gulf Arabic cleanly: whisper heard every word of the script back.
- Free Flow stills at `aspect_ratio: "9:16"` with `download_quality: "upscaled"` hold up once pushed in.
- `build_clips.py` lands each shot on the start of its key word, and `flow_assemble` joins them to the voice at
  **−14.2 LUFS**, 1080×1920, 19.1 s.
- The demo's captions came from flow-mcp's `flow_captions` (`boxed`): white words on a dark box, in the system font.
  Oussama then chose the winners' look for the skill: black text on a white box, in Thmanyah Sans, drawn by
  `captions.py` with the pack's renderer.
- The 7 stills took ~14 min (Flow paces one image every 1-2 min): queue them first, then make the voice and the rest.

## The script (the caption lines, as heard)

```
أغلب الناس اللي يعانون من ألم الركبة يحسبون المشكلة في العضلات.
بس الحقيقة غير. داخل ركبتك فيه غضروف صغير.
وكل ما تنزل الدرج، يشيل تقريبًا ثلاث إلى أربع مرات وزن جسمك.
ومع السنين، هذا الغضروف يرقّ… والعظم يبدأ يحتك بالعظم.
```

Hook type 1 (wrong belief) about "most people with knee pain", then the cause chain with one number (the load on the
stairs: well-known physiology, no study claimed).

## The shots (look A-light: clinical 3D anatomy, light grey-white background)

| # | at (s) | move | What we see | On the words |
|---|---|---|---|---|
| 1 | 0.00 | in | A man on a sofa holding his knee, seen from the side (real-life look, no face to camera) | «أغلب الناس اللي يعانون من ألم الركبة» |
| 2 | 2.20 | out | The leg in 3D anatomy, the thigh and calf muscles glowing red | «يحسبون المشكلة في العضلات» |
| 3 | 4.46 | in | Inside the joint: the cartilage pale blue between the bones | «بس الحقيقة غير · داخل ركبتك فيه غضروف» |
| 4 | 8.76 | down | A woman on stairs from the side, her knee turned semi-transparent | «وكل ما تنزل الدرج» |
| 5 | 10.54 | in | The joint under load, orange pressure lines on the cartilage | «ثلاث إلى أربع مرات وزن جسمك» |
| 6 | 13.78 | in | The cartilage thinner and worn | «ومع السنين، هذا الغضروف يرقّ» |
| 7 | 16.18 | in | Bone close to bone, red inflammation glowing around the joint | «والعظم يبدأ يحتك بالعظم» |

Shot 4 was prompted as walking down the stairs and came back walking up: see the Gotchas in SKILL.md.

## shots.json

```json
{"voice": "voice.wav", "tail": 0.5, "out": "clips",
 "shots": [
  {"at": 0.00, "src": "<flow-mcp output>/edu-knee-test/scene-01.jpeg", "move": "in"},
  {"at": 2.20, "src": "<flow-mcp output>/edu-knee-test/scene-02.jpeg", "move": "out"},
  {"at": 4.46, "src": "<flow-mcp output>/edu-knee-test/scene-03.jpeg", "move": "in"},
  {"at": 8.76, "src": "<flow-mcp output>/edu-knee-test/scene-04.jpeg", "move": "down"},
  {"at": 10.54, "src": "<flow-mcp output>/edu-knee-test/scene-05.jpeg", "move": "in"},
  {"at": 13.78, "src": "<flow-mcp output>/edu-knee-test/scene-06.jpeg", "move": "in"},
  {"at": 16.18, "src": "<flow-mcp output>/edu-knee-test/scene-07.jpeg", "move": "in"}
 ]}
```

`<flow-mcp output>` is flow-mcp's output folder (`~/flow-mcp-out`): write the absolute path there.

## Still to prove in a real ad

The music bed and its lift at the solution, the Omni moments (`first_frame` = the still), the product hero render from
the product photo, the solution, routine and CTA beats, and a full 45-75 s length.
