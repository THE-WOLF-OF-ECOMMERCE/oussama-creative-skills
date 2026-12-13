# pod.json: every key

One `pod.json` per podcast, in `podcasts/p<N>/`. `plan.py` and `check_clips.py` read the planning keys; `assemble.py`
reads the edit keys too. Run the scripts from the product folder: **paths in pod.json are relative to the product
folder** (where you run the scripts), not to pod.json. `~` and `$VARS` are expanded. plan.py writes `flow-avatar.json`,
`flow-media.json` and `plan.txt` next to pod.json.

## Planning keys (step 4)

| Key | Needed | What it is |
|---|---|---|
| `name` | yes | Short name: the Flow projects become `<name>-avatar` and `<name>-media`. E.g. `zakham-p1` |
| `script` | yes | The script, one clip per row: `beat \| line`. Rows starting with `#` are comments |
| `avatars` | yes | The student's avatar cards: `avatars/short-podcast/avatars.json` (`references/avatars.md`) |
| `avatar` | yes | The card used for this podcast, e.g. `host-01`. One per podcast |
| `product_name` | yes | As it is said in the script. plan.py checks it isn't said before the first `recommend` row |
| `dialect` | yes | Goes into every Dialogue line, e.g. `Saudi Gulf Arabic` |
| `quality` | yes | `360p` (≈6 credits a clip) or `720p` (≈12). Ask the student; never pick it for them |
| `delivery` | no | The Performance sentence, the same for every clip. Default: "Calm, warm and sure of himself, like an expert who explains something important to one person he respects." Change it for the whole podcast, never per clip |
| `length` | no | Target length in seconds, default `[40, 60]` |
| `download` | no | `"upscaled"` asks Flow for upscaled downloads (paid plans) |
| `show_product` | no | Default `false`. `true` only when the student asks to show the product; then only in media cut-ins from the recommendation on |
| `product_photo` | with `show_product` | The student's product photo, the reference for product clips |
| `media_plan` | yes | The media clips to make: `[{"id": "m01", "beat": "hook", "prompt": "…"}, …]`. Add `"product": true` to a product shot. plan.py adds the no-text ending (`references/omni-master.md`) |
| `clips` | yes | Folder of the avatar clips, `scene-01.mp4` … one per script row, in order. plan.py writes these paths into `flow-avatar.json` (`outputs`), and `flowq.py watch` saves each clip there |
| `media_dir` | no | Folder of the media clips, default `media/` next to the clips folder. plan.py writes `<id>.mp4` paths into `flow-media.json` (`outputs`) |
| `work` | no | Working folder, default `work/` next to pod.json |
| `out` | for the edit | The finished video, e.g. `out/zakham-p1-v1.mp4`. The `.srt` goes next to it |

plan.py options: `--clip-len 6` (the length Flow gives each clip; change it only if Flow's clips come out longer or
shorter) and `--rate 1.9` (Omni's Gulf speaking rate, words a second, pauses included).

## Edit keys (step 8)

### Anchors: where an overlay starts and ends
Every `from` / `to` / `at` is an anchor. assemble.py prints the timeline of the final video first; check the anchors
against it.

| Anchor | Means |
|---|---|
| `L3` | the first word of script row 3 |
| `L3:word` | that word in row 3: the exact word first, then a word that starts with it («كل» before «كله») |
| `L3:word#2` | the second time that word comes in row 3 |
| `L3:END` | the end of the last word of row 3 |
| `END` | the end of the video |
| `12.5` | a time in seconds |

Harakat, tatweel and alef/ya/ta-marbuta spellings don't matter in anchors.

### Keys

| Key | Example | What it does |
|---|---|---|
| `audience_tag` | `"للي تخلص طاقتهم قبل العصر"` | The audience callout, on screen for the whole video, at the top. `{"text", "y"}` to move it |
| `title` | `{"text": "ليش تخلص طاقتك قبل العصر؟", "to": "L4:END"}` | The hook title under the tag, from the start until `to` (default END). Names the problem, never the product. Also `y`, `size` |
| `media` | `[{"clip": "podcasts/p1/media/m01.mp4", "from": "L1:القهوة", "to": "L2:END"}]` | Full-screen cut-ins over the voice. `at`: start this many seconds into the clip. `"product": true` for a product shot (needs `show_product`, never before the first recommend row). Each clip once only; at least 0.6 s; slowed up to 1.8× if short, then it ends early (never frozen) |
| `pills` | `[{"text": "المغنيسيوم ← صنع الطاقة", "from": "L6", "to": "L7"}]` | One keyword pill per beat, mid-screen. Also `y` |
| `badge` | `{"text": "أكثر من 3,000 طلب بالسعودية", "from": "L12", "to": "END"}` | The proof badge, the student's proof word for word. Pops in once |
| `sources` | `[{"text": "المصدر: دراسة UKPDS", "from": "L1", "to": "L2"}]` | A small source line under a fact from a study |
| `cta` | `{"from": "L13", "name": "زخم", "button": "اطلب الآن", "pressed": "تم الطلب ✓"}` | The order button: appears at `from`, is "pressed" a second later. Shows a cart icon; `icon` (a cutout of the pack) is used only with `show_product` |
| `captions` | `true` | Karaoke captions, 1–3 words at a time, from the words Whisper hears. `false` turns them off |
| `caption` | `{"y": 0.62, "size": 58}` | Caption position (0–1 of the height) and size; also `boxColor`, `spokenColor`, `restColor` |
| `caps` | `{"4": 5.2}` | Cut clip 4 at 5.2 s: for a clip with a sound or a glitch after the line. `trim.py --apply` writes it to shorten a line that runs over 60 s (and the shorter line into script.txt, so the checks compare the right words) |
| `colors` | `{"title": "#D62839"}` | Overlay colours: `title`, `title_text`, `tag`, `pill`, `badge`, `badge_text`, `source` |
| `grade` | an ffmpeg filter | The one grade over every clip. Default: light contrast and saturation with light grain |

## A full example (the energy test, planned edit keys)

```json
{
  "name": "zakham-p1",
  "script": "podcasts/p1/script.txt",
  "avatars": "avatars/short-podcast/avatars.json",
  "avatar": "host-01",
  "product_name": "زخم",
  "dialect": "Saudi Gulf Arabic",
  "quality": "360p",
  "show_product": false,
  "media_plan": [
    {"id": "m01", "beat": "hook", "prompt": "Premium stylized 3D explainer animation, … Slow push-in."},
    {"id": "m02", "beat": "problem", "prompt": "…"}
  ],
  "clips": "podcasts/p1/clips",
  "out": "out/zakham-p1-v1.mp4",

  "audience_tag": "للي تخلص طاقتهم قبل العصر",
  "title": {"text": "ليش تخلص طاقتك قبل العصر؟", "to": "L4:END"},
  "media": [
    {"clip": "podcasts/p1/media/m01.mp4", "from": "L1:القهوة", "to": "L2:END"},
    {"clip": "podcasts/p1/media/m02.mp4", "from": "L3:كل", "to": "L3:END"},
    {"clip": "podcasts/p1/media/m03.mp4", "from": "L4", "to": "L4:END"},
    {"clip": "podcasts/p1/media/m04.mp4", "from": "L6:المغنيسيوم", "to": "L6:END"},
    {"clip": "podcasts/p1/media/m05.mp4", "from": "L7", "to": "L7:END"},
    {"clip": "podcasts/p1/media/m06.mp4", "from": "L8", "to": "L8:END"},
    {"clip": "podcasts/p1/media/m07.mp4", "from": "L9", "to": "L9:END"}
  ],
  "pills": [
    {"text": "المغنيسيوم ← صنع الطاقة", "from": "L6", "to": "L7"},
    {"text": "فيتامين بي 12 ← أقل تعب", "from": "L7", "to": "L8"},
    {"text": "الجنسنغ ← نشاط وتركيز", "from": "L8", "to": "L9"},
    {"text": "كيو 10 ← محطات الطاقة", "from": "L9", "to": "L10"}
  ],
  "badge": {"text": "أكثر من 3,000 طلب بالسعودية · تقييم 4.7 من 5", "from": "L12", "to": "END"},
  "cta": {"from": "L13", "name": "زخم"}
}
```
