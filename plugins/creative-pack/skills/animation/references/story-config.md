# story.json: every key

One file per story, `stories/s1/story.json`. Paths are relative to the product folder (where the scripts run). The
scripts read it in this order: plan.py (planning keys), vo.py (narration), check_clips.py, assemble.py (edit keys).

## Planning

| Key | Example | What it does |
|---|---|---|
| `name` | `"zakham-s1"` | Flow project folders (`<name>-clips`, and `<name>-stills`) and the default output name |
| `frames` | `"references"` | Default: each clip drawn from its cast images, with no stills to make first. `"stills"`: each clip starts from `stills/<id>.jpeg` (free vertical images; they need a flow-mcp that knows Flow's December image menu, SKILL.md step 5) |
| `product_name` | `"زخم"` | The end card's name and the order button |
| `product_photo` | `"product.jpg"` | Required: the product card and the end card are cut out of it (lift.py: a plain background, or a cutout PNG); a reference image for the shots that show the pack |
| `quality` | `"360p"` | Ask the student: `360p` or `720p` |
| `light` | `"warm golden lamp light"` | Repeated in every clip (and still) |
| `tone` | `"comedy short, warm and family-friendly"` | The clip prompt's style line (`prompts.md`) |
| `style_ref` | `"characters/style.jpg"` | Optional: a style picture, as a reference image for every clip (or still) |
| `inside_style` | `"a soft, rounded, toy-like 3D cartoon world in mint and cream, …"` | Optional: the look of every inside-the-body shot, in one style line plan.py adds to each of them. Default: the pack's soft pink-and-peach toy world (`prompts.md`) |
| `cast` | `{"Fahd": {"image": "characters/fahd.jpeg", "look": "Fahd (Saudi man about 40, …)", "keep": "His red shemagh stays on his head."}}` | The characters: `look` is repeated word for word in every prompt |
| `audience_tag` | `"للي تخلص طاقتهم قبل العصر"` | On screen for the whole video |
| `narrator` | `{"person": "first", "voice": "a8f186ac…", "speed": 1.0, "wps": 2.0}` | The voice the student chose in step 3 (a Fish Audio id, `eleven:…` or `gemini:…`; no default), its speed, its pace in words a second (vo.py measures it). `person`: `first` (default: the character tells it) or `third` (a documentary narrator the student asked for). A Gemini voice instead (optional, `GEMINI_API_KEY`): `"voice": "gemini:Achird"` with `"style": "in Saudi Gulf Arabic, as a funny, warm storyteller"`, the dialect and the feeling it reads with |
| `studies` | see below | The real studies behind every claim, written to `sources.md` |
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
 "say": [{"at": 0.15, "text": "أنا فهد… والساعة ثنتين الظهر، وأنا خلصت."}],
 "text": [{"text": "الساعة 2 وأنا خلصت 😮‍💨", "style": "hook", "from": 0.1, "to": 3.9}],
 "fx": [{"file": "stories/s1/sounds/boom-1.mp3", "at": 0.0, "from": 0.4, "len": 2.5, "db": -8}]}
```

| Key | What it does |
|---|---|
| `id` | The file names: `clips/<id>.mp4` (and `stills/<id>.jpeg`) |
| `beat` | `hook`, `problem`, `attempt` (what they tried, failing), `education` (what the problem is and why), `solution` (the product found and used), `after` (the effect, changed), in that order. Old stories' `product` reads as `solution` |
| `cast` | Who is in the shot (names from `cast`); `[]` for an education shot inside the body |
| `inside` | `true` gives the shot the inside-the-body style line. Default: true for an education shot with `"cast": []`; `false` for one that isn't inside the body |
| `dur` | 6 (default) or 8 / 10 for an action that needs it; 1 credit a second at 360p. plan.py sends it with every clip (without it Flow keeps the last length it was set to). It needs an up-to-date flow-mcp ("Flow has no "6s" option" otherwise, SKILL.md Gotchas) |
| `still` | The opening frame: written into the clip prompt, or drawn as the free still with `"frames": "stills"` |
| `title`, `scene`, `timeline`, `camera` | The clip prompt (`prompts.md`). `camera` defaults to static |
| `product` | `null`, or the product line: «Product: the matte orange stick sachet … front to the camera.» Only from the solution on; at least one solution clip has it (the product in use) |
| `camera` | Default static. A slow glide for an education shot inside the body |
| `sfx` | The clip's own natural sounds, appended to the audio line |
| `use` | The part the edit keeps, set after check_clips.py: `[in, out]`, or `[[in, out], [in, out]]` to split at an Omni cut. Default 0.3 s to the end − 0.3 s |
| `say` | The character's lines over this shot: `at` = seconds from the shot's start in the edit |
| `text` | On-screen words: `style` `hook` (red banner, top), `sticker` (big outlined, middle; default) or `pill` (green, lower); `from`/`to` in seconds from the shot's start; `y` to move it |
| `fx` | Added sound effects: `file`, `at` (from the shot's start), `from`/`len` (the part of the file), `db` |

## The product card (a `solution` shot with no clip)

```json
{"id": "card", "beat": "solution", "card": {"dur": 5.4, "pills": ["مغنيسيوم", "فيتامين بي 12", "جنسنغ", "كيو 10"], "gap": 0.8},
 "say": [{"at": 0.1, "text": "لقيت زخم: مغنيسيوم، وبي اثنعش، وجنسنغ، وكيو تِن."}],
 "fx": [{"file": "stories/s1/sounds/bass-1.mp3", "at": 0.0, "len": 1.5, "db": -9}]}
```
The pack cut out of `product_photo` on a dark gradient, with its words popping in every `gap` seconds. The card names
the product; the solution still needs a clip of the character using it.

## Studies

```json
"studies": [
 {"ingredient": "المغنيسيوم", "names": ["مغنيسيوم", "المغنيزيوم"],
  "claim": "يساهم في تقليل التعب والإرهاق",
  "source": "European Commission, Regulation (EU) No 432/2012: «Magnesium contributes to a reduction of tiredness and fatigue» (EFSA Journal 2010;8(10):1807)",
  "url": "https://eur-lex.europa.eu/eli/reg/2012/432/oj",
  "found": "An authorised EU health claim, based on EFSA's review of the evidence …",
  "note": "Only for a product that is at least a «source» of magnesium: check the label."},
 {"ingredient": "الكيو تِن", "names": ["كيو تن", "كيو 10"], "source": "Tsai et al. 2022 …", "url": "https://pubmed.ncbi.nlm.nih.gov/36091835/",
  "none": "the review found less fatigue with CoQ10 alone, not in mixed products like this one"}
]
```

| Key | What it does |
|---|---|
| `ingredient`, `names` | What the study is about, and every way the lines spell it («بي اثنعش», «بي 12»). plan.py finds the lines that name it |
| `source` | Authors, title, journal, year (and PMID), or the register and its entry |
| `url` | The real link: PubMed, the journal, the official register. Required unless `none` |
| `found` | What the source found, in your words, read from its abstract or conclusion |
| `note` | What to keep in mind: a small effect, a condition of use, a different population |
| `figure` | Only if a line quotes a number: the number exactly as the source gives it |
| `none` | No study the ad can cite (none found, or it doesn't fit the product), and why. plan.py refuses a line that cites it |

A line that says «دراسة», «دراسات», «بحث», «العلم»… must name an ingredient that has a study with a link. plan.py also
refuses «أثبتت», «مثبت علمياً», "100%", and any number in a study line that isn't the study's own `figure`. It writes
`sources.md` (every study, its link, the lines that use it, and what the ad doesn't claim) for the student.

## The end card and the sound

| Key | Example | What it does |
|---|---|---|
| `end.dur` | `3.2` | Seconds on screen (the CTA line plus ~0.5 s) |
| `end.say`, `end.say_at` | `"إذا طاقتك تخلص قبل العصر… اطلب زخم الحين، والدفع عند الاستلام."`, `0.1` | The character's last line, from the card's start: the audience again, then the order |
| `end.name`, `end.cod`, `end.button`, `end.pressed` | `"زخم"`, `"الدفع عند الاستلام"`, `"اطلب الآن"`, `"تم الطلب ✓"` | The card's words and the order button |
| `end.fx` | `[{"file": "…/whoosh-1.mp3", "at": 0.0, "len": 1.1, "db": -10}]` | Effects on the card |
| `music` | `{"file": "stories/s1/sounds/music.mp3", "db": -8, "from": 0}` | Required: the bed, levelled, then `db` under the voice's level, ducked further while it speaks. assemble.py stops without it |
| `clip_sound_db` | `0` | The clips' own sounds (levelled to about −26 LUFS) up or down |
| `sound_ok` | `"3f9c2a1e"` | Set after the student heard the first mix (`assemble.py --mix`) and approved the effects and the music: the key that mix printed. The final render needs it, and a later change to `fx`, `end.fx`, `music` or `clip_sound_db` needs a new mix |
| `colors` | `{"hook": "#D62839", "pill": "#1E7A46", "card_top": "#22313F", "card_bottom": "#0E151C"}` | Overlay and card colours |
| `grade` | `"eq=contrast=1.03:saturation=1.04,noise=alls=3:allf=t"` | One grade with light grain for every shot (shared rules) |
