# Shared edit kit

Tools every skill in the pack can use. Skills call them through `${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/`.

| File | What it does |
|---|---|
| `words.py` | Word timings for a clip. It runs whisper.cpp, then places the known script words onto whisper's timing, so dialect spellings don't break it. `align(clip, line)` → `[(word, start, end)]`. The model path comes from `WHISPER_MODEL`. |
| `caption.swift` | Karaoke caption PNGs: one line in a yellow box, spoken words in black, the rest dimmed. Thmanyah Sans, right to left. The colours can be changed. |
| `card.swift` | Full-frame 1080×1920 cards and overlays: paper or grid cards, keyword labels, circle "bubble" images, sticker words, framed b-roll. |
| `cta.swift` | The two CTA pill PNGs: the button, then the same button pressed with a tap ring. |
| `lift.swift` | Cuts the main subject (for example the product) out of its background into a transparent PNG, with Apple Vision. |
| `seg.swift` | Person masks for a folder of frames, with Apple Vision. |
| `track.swift` | Follows one object (a sign, a logo) through a clip with Vision's object tracker; prints its box on every frame as JSON. The cloning skill's `track` cards use it. |
| `scantext.swift` | Reads every text Vision can see in a video (Arabic and Latin), grouped by place and time, as JSON. The cloning skill's sign and logo scan uses it. |
| `lp2.swift` | Layered overlay renderer: pills, badges and the order card as transparent PNGs, Arabic laid out right to left in Thmanyah. The cloning skill's `remix.py` uses it. |
| `build.sh` | Compiles the Swift tools into `~/.cache/creative-pack/bin` (or `$CREATIVE_PACK_BIN`) and prints that folder. |

Before the first edit:

```bash
BIN="$(bash "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/build.sh")"
"$BIN/lift" product.jpg product-cutout.png
```

These tools need a Mac, because the Swift ones use AppKit and Vision. The text tools also need the Thmanyah Sans font installed.
