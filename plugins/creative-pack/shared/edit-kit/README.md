# Shared edit kit

Tools every skill in the pack can use. Skills call them through `${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/`.

| File | What it does |
|---|---|
| `kit.py` | What every script needs to run the same on a Mac and on Windows. `kit.setup()`, first thing in every script: UTF-8 output (a Windows console prints in its own code page otherwise, and the first Arabic word crashes it) and the pack's tool folders on PATH. Also `concat_path()` for ffconcat lists and `rel()` for printed paths. Every text file is opened with `encoding="utf-8"`: `tests/portable_check.py` in the repo flags any that isn't. |
| `words.py` | Word timings for a clip. It runs whisper.cpp, then places the known script words onto whisper's timing, so dialect spellings don't break it. `align(clip, line)` → `[(word, start, end)]`. The model path comes from `WHISPER_MODEL`. |
| `render.py`, `render.js` | The Arabic overlays as transparent PNGs, drawn by headless Chrome: the same on a Mac and on Windows. `render.py layers|captions|cta` reads the same specs as `lp2`, `caption` and `cta` below (which it replaces). It needs Chrome, Node.js and playwright-core (`render.py setup`), and stops if Thmanyah Sans isn't installed. `render.py check` draws one test pill. «←», «✓» and the cart come from `icons/` (Phosphor, MIT). |
| `lift.py` | The product cut out of its photo, as a transparent PNG cropped to the product. A photo that's already a cutout (a PNG with a really transparent background, from any tool) is checked and cropped. On a Mac, any other photo goes to Apple Vision (`lift.swift`). A photo on a plain background (white, near-white or one solid colour, like most supplier photos) is keyed out on any system, with Python and ffmpeg only: a floor shadow or reflection is removed, a white label inside the product stays. Any other photo on Windows: it says why and lists the other ways (Paint on Windows 11, Adobe's free remover, Canva). `--plain` uses the plain-background cutout on a Mac too. |
| `voice.py` | The voices, from the student's own provider: Fish Audio or ElevenLabs (`CREATIVE_PACK_VOICE` picks one, else the key that is set). Library voices, speaking a line, cloning a speaker (ElevenLabs: one instant clone per video, deleted with `forget_clone`). `voice.py check` tests every key that is set with free calls and says what the plan allows; it never prints a key. |
| `caption.swift` | Karaoke caption PNGs: one line in a yellow box, spoken words in black, the rest dimmed. Thmanyah Sans, right to left. The colours can be changed. |
| `card.swift` | Full-frame 1080×1920 cards and overlays: paper or grid cards, keyword labels, circle "bubble" images, sticker words, framed b-roll. |
| `cta.swift` | The two CTA pill PNGs: the button, then the same button pressed with a tap ring. |
| `lift.swift` | Cuts the main subject (for example the product) out of its background into a transparent PNG, with Apple Vision. |
| `seg.swift` | Person masks for a folder of frames, with Apple Vision. |
| `lp2.swift` | Layered overlay renderer: pills, badges and the order card as transparent PNGs, Arabic laid out right to left in Thmanyah. The cloning skill's `remix.py` uses it. |
| `build.sh` | Compiles the Swift tools into `~/.cache/creative-pack/bin` (or `$CREATIVE_PACK_BIN`) and prints that folder. |

Before the first edit:

```bash
BIN="$(bash "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/build.sh")"
"$BIN/lift" product.jpg product-cutout.png
```

These tools need a Mac, because the Swift ones use AppKit and Vision. The text tools also need the Thmanyah Sans font installed.
