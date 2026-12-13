# story.json: every key

One file per story, `stories/s1/story.json`. Paths are relative to the product folder (where the scripts run). The
scripts read it in this order: plan.py (planning keys), vo.py (narration), check_clips.py, assemble.py (edit keys).

## Planning

| Key | Example | What it does |
|---|---|---|
| `name` | `"zakham-s1"` | Flow project folders (`<name>-clips`, and `<name>-stills`) and the default output name |
| `frames` | `"references"` | Default: each clip drawn from its cast images (Flow refuses vertical stills since 2026-12-11). `"stills"`: each clip starts from `stills/<id>.jpeg` |
| `product_name` | `"زخم"` | The end card's name and the order button |
| `product_photo` | `"product.jpg"` | Required: the product card and the end card are cut out of it (lift.swift); a reference image for the shots that show the pack |
| `quality` | `"360p"` | Ask the student: `360p` or `720p` |
| `light` | `"warm golden lamp light"` | Repeated in every clip (and still) |
| `tone` | `"comedy short, warm and family-friendly"` | The clip prompt's style line (`prompts.md`) |
| `style_ref` | `"characters/style.jpg"` | Optional: a style picture, as a reference image for every clip (or still) |
| `cast` | `{"Fahd": {"image": "characters/fahd.jpeg", "look": "Fahd (Saudi man about 40, …)", "keep": "His red shemagh stays on his head."}}` | The characters: `look` is repeated word for word in every prompt |
| `audience_tag` | `"للي تخلص طاقتهم قبل العصر"` | On screen for the whole video |
| `stills`, `clips`, `vo`, `work` | | Folders; default `stills/`, `clips/`, `vo/`, `work/` next to story.json |
| `out` | `"out/zakham-s1-v1.mp4"` | The finished video |

## A shot

```json
{"id": "s01", "beat": "hook", "cast": ["Fahd"], "dur": 6,
 "still": "Fahd slumped at his office desk at 2 pm, a drained phone-battery-shaped cushion hanging limp in his hand.",
 "title": "He runs out of energy before the afternoon.",
 "scene": "Scene: a bright modern office in the afternoon, glass walls, a desk with a laptop and a coffee cup.",
 "timeline": ["0.0-2.0 s: …", "2.0-4.0 s: …", "4.0-6.0 s: …"],
 "product": null, "sfx": ", a long sigh, a phone buzzing",
 "use": [0.3, 5.6],
 "say": [{"at": 0.2, "text": "فهد… طاقتُه تنفدُ قبلَ العصر."}],
 "text": [{"text": "الساعة 2 وأنا خلصت 😮‍💨", "style": "hook", "from": 0.1, "to": 3.9}],
 "fx": [{"file": "stories/s1/sounds/boom-1.mp3", "at": 0.0, "from": 0.4, "len": 2.5, "db": -8}]}
```

| Key | What it does |
|---|---|
| `id` | The file names: `clips/<id>.mp4` (and `stills/<id>.jpeg`) |
| `beat` | `hook`, `problem`, `product`, `after` (the effect, changed) or `cta`, in that order |
| `cast` | Who is in the shot (names from `cast`) |
| `dur` | 6 (Flow's default) or 8 / 10 for an action that needs it |
| `still` | The opening frame: written into the clip prompt, or drawn as the free still with `"frames": "stills"` |
| `title`, `scene`, `timeline`, `camera` | The clip prompt (`prompts.md`). `camera` defaults to static |
| `product` | `null`, or the product line: «Product: the white Zakham pouch … stays upright, label to the camera.» Only from the product beat on |
| `sfx` | The clip's own natural sounds, appended to the audio line |
| `use` | The part the edit keeps, set after check_clips.py: `[in, out]`, or `[[in, out], [in, out]]` to split at an Omni cut. Default 0.3 s to the end − 0.3 s |
| `say` | Narration lines over this shot: `at` = seconds from the shot's start in the edit |
| `text` | On-screen words: `style` `hook` (red banner, top), `sticker` (big outlined, middle; default) or `pill` (green, lower); `from`/`to` in seconds from the shot's start; `y` to move it |
| `fx` | Added sound effects: `file`, `at` (from the shot's start), `from`/`len` (the part of the file), `db` |

## The product card (a `product` shot with no clip)

```json
{"id": "card", "beat": "product", "card": {"dur": 4.5, "pills": ["مغنيسيوم", "بي 12", "جنسنغ", "كيو 10"], "gap": 0.8},
 "say": [{"at": 0.1, "text": "حتى جرّب زخم: أربعُ موادَّ… في ظرفٍ واحد."}],
 "fx": [{"file": "stories/s1/sounds/bass-1.mp3", "at": 0.0, "len": 1.5, "db": -9}]}
```
The pack cut out of `product_photo` on a dark gradient, with its words popping in every `gap` seconds.

## The end card and the sound

| Key | Example | What it does |
|---|---|---|
| `end.dur` | `3.2` | Seconds on screen (the CTA line plus ~0.5 s) |
| `end.say`, `end.say_at` | `"اطلبه الآن… والدفع عند الاستلام."`, `0.15` | The narrator's last line, from the card's start |
| `end.name`, `end.cod`, `end.button`, `end.pressed` | `"زخم"`, `"الدفع عند الاستلام"`, `"اطلب الآن"`, `"تم الطلب ✓"` | The card's words and the order button |
| `end.fx` | `[{"file": "…/whoosh-1.mp3", "at": 0.0, "len": 1.1, "db": -10}]` | Effects on the card |
| `narrator` | `{"voice": "4b06a9b39328408f95420f1ff675cd6d", "speed": 1.15}` | Fish library voice id and speed (default: «ناسيونال جيوغرافيك», 1.15) |
| `music` | `{"file": "stories/s1/sounds/music.mp3", "db": -8, "from": 0}` | The bed: levelled, then `db` under the narrator's level, ducked further while he speaks |
| `clip_sound_db` | `0` | The clips' own sounds (levelled to about −26 LUFS) up or down |
| `colors` | `{"hook": "#D62839", "pill": "#1E7A46", "card_top": "#22313F", "card_bottom": "#0E151C"}` | Overlay and card colours |
| `grade` | `"eq=contrast=1.03:saturation=1.04,noise=alls=3:allf=t"` | One grade with light grain for every shot (shared rules) |
