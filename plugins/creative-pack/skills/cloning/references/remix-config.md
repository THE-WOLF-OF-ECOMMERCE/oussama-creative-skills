# remix.json: every option

`python3 ${CLAUDE_SKILL_DIR}/scripts/remix.py creatives/c1/remix.json` (run from the product folder). Paths are relative
to the product folder. Times are seconds.

## Required
| Key | What |
|---|---|
| `src` | the creator's video, e.g. `creatives/src/c1.mp4` |
| `keep` | part A pieces `[[from, to], ...]` in source seconds, **joined in this order** (hook first). Or `cut`: keep 0 → cut |
| `voice_dir` | the work folder with `solution.txt` and `sol-1.mp3 … sol-N.mp3` |
| `out` | e.g. `out/c1-<product>-v1.mp4` |
| `shots` | part B: `[[clip, seconds_into_clip, anchor], ...]`, one per beat. Each shot runs until the next one starts |
| `cta` | `{"from": "L5", "title": "<product name>", "button": "اطلبي الآن", "pack": "pack-cutout.png"}`: the order pill from that line to the end, with a click sound |

**Part B anchors:** `"L3"` = start of line 3, `"L3:word"` = that word in line 3 (first word starting with it),
`"L3:word#2"` = its 2nd match, `"END"` = end of part B.
**Part A anchors:** a number of seconds in part A, `"A2"` = start of keep piece 2, `"A2:word"` = that word in piece 2
(needs `a_text`), `"ENDA"` = end of part A.

## Part B
| Key | What |
|---|---|
| `pills` | `[[text, from, to], ...]`: one keyword pill per beat, at the top (y=250) |
| `badges` | `[[text, from, to, y], ...]`: a fixed badge, e.g. `["متوفر فقط في الإمارات", "L1", "END", 500]` |
| `colors` | `{"pill": "#C9545B", "button": "#F4C77A", "button_text": "#4A1424"}`: take them from the pack |
| `captions` | `true` to add 3-word captions (default `false`: no word subtitles in cloning ads) |
| `audience_tag` | off by default. `"للي يعانون من القولون"` or `{"text": "...", "y": 500}`: one group callout over the **whole** video (part A and B), small pill in the pill colour, fading in at 0 |
| `gap` | silence between lines, default 0.12 |
| `xfade` | dissolve between shots, default 0.3 |
| `grade` | the ffmpeg grade for every shot (default: light contrast, saturation and sharpen) |

## Part A (same look as part B)
| Key | What |
|---|---|
| `a_text` | the words of each keep piece (from `prep_part_a.py` → `a_text.json`); needed only for `"A2:word"` anchors |
| `a_pills` | `[[text, from, to(, y)], ...]`: keyword pills or the text hook (from 0). A 4th item y puts the pill on a `frost` card |
| `a_shots` | `[[clip, offset, from, to], ...]`: 2–3 product-free cutaways over the creator's voice, one over each jump cut |
| `a_grade` | `true` to grade part A even with no pills or cutaways |
| `blur`, `frost`, `delogo` | `[[x, y, w, h(, from, to)], ...]` in source pixels: hide burned-in text and logos (see `part-a.md`) |
| `track` | `[{"box": [x, y, w, h], "at": t, "from": a, "to": b}, ...]`: a frosted card that follows a sign or logo moving with the camera. `box` = where it is at source time `at`; Vision tracks it forwards to `to` and backwards to `from`. Optional: `"look": "blur"`, `"pad": 0.2` (margin), `"keep_person": false` (the card stays on top of the speaker; default: the speaker passes in front). Run `scan_signs.py` to find the boxes and `scan_signs.py --final` to prove nothing is left |
| `cover` | `[[from, to, clip, offset], ...]` in source seconds: our clip over their picture, their voice kept |

## What it does
Part A: the pieces scaled to 1080×1920 and joined, then the same grade, cutaways and pills as part B. Part B: every shot
graded with a slow push-in or push-out (alternating), 0.3 s dissolves, a clip shorter than its beat slowed down up to
1.8× instead of frozen, overlays fading in and out. A → B: a 0.3 s dissolve over a silent lead with a soft whoosh. Each
voice line is normalised before joining. Then it **measures part A and part B and matches them automatically** (gap ≤ 1 LU,
re-checked on the final mix), brings the whole to −14 LUFS with one gain and a peak limiter (so the balance holds), and
prints a `LOUDNESS` line. The file gets `+faststart`. It prints the length and warns
outside 30–60 s. A shot whose beat is shorter than ~0.55 s is dropped.

Full configs: `examples/c7/remix.json` (the approved reference), `examples/c11/remix.json` (keep + cover + delogo).
Those were made before the no-subtitle and product-only rules: copy their structure, not their shots.
