# Shared edit kit

Tools every skill in the pack can use. Skills call them through `${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/`.

| File | What it does |
|---|---|
| `kit.py` | What every script needs to run the same on a Mac and on Windows. `kit.setup()`, first thing in every script: UTF-8 output (a Windows console prints in its own code page otherwise, and the first Arabic word crashes it) and the pack's tool folders on PATH. Also `concat_path()` for ffconcat lists and `rel()` for printed paths. Every text file is opened with `encoding="utf-8"`: `tests/portable_check.py` in the repo flags any that isn't. |
| `words.py` | Word timings for a clip. It runs whisper.cpp, then places the known script words onto whisper's timing, so dialect spellings don't break it. `align(clip, line)` → `[(word, start, end)]`. The model path comes from `WHISPER_MODEL`. |
| `render.py`, `render.js` | The Arabic overlays as transparent PNGs, drawn by headless Chrome: the same on a Mac and on Windows. `render.py layers|captions|cta` reads the same specs as `lp2`, `caption` and `cta` below (which it replaces). It needs Chrome, Node.js and playwright-core (`render.py setup`), and stops if Thmanyah Sans isn't installed. `render.py check` draws one test pill. «←», «✓» and the cart come from `icons/` (Phosphor, MIT). |
| `lift.py` | The product cut out of its photo, as a transparent PNG cropped to the product. A photo that's already a cutout (a PNG with a really transparent background, from any tool) is checked and cropped. A photo on a plain background (white, near-white or one solid colour, like most supplier photos) is keyed out on any system, with Python and ffmpeg only: a floor shadow or reflection is removed, a white label inside the product stays. On a Mac, a photo whose background isn't plain goes to Apple Vision next (`lift.swift`); `--plain` skips Vision. Any other photo: it says why and lists the other ways (Paint on Windows 11, Adobe's free remover, Canva). |
| `voice.py` | The voices, from the student's own provider: Fish Audio or ElevenLabs, linked by API key or through the provider's hosted MCP server (`CREATIVE_PACK_VOICE` picks one, else the one linked). Library voices, speaking a line, cloning a speaker (ElevenLabs: one instant clone per video, deleted with `forget_clone`). Fish's paid model `s3-pro` for ads, the free `s3-pro-free` for the setup test. Through MCP the scripts list the lines in `voice-jobs.json` and stop with exit 4; Claude makes them with the server's tools and `voice.py save` keeps each one. `voice.py check` tests each key and MCP server with free calls and says what the plan allows; it never prints a key. |
| `fetch.py` | The pack's downloads, each pinned to one version and checked by SHA-256 before use: whisper's model (`fetch.py model`), whisper.cpp's own build on Windows (`fetch.py whisper`), Noto Color Emoji with its OFL licence on Windows (`fetch.py emoji`). `fetch.py status` shows what is there. A broken download resumes. |
| `flowq.py` | Watches a batch in Flow's queue: saves each clip to its file, finds a clip flow-mcp lost in the Flow project before anything is queued again, and stops when Flow says stop: 4 Google's bot check, 5 the plan out of generations or credits, 6 another failure (Flow's words printed). `check` for doctor, `recover` after a reconnect. |
| `flow_why.js` | Reads Flow's own words on the failed tiles of the open project, in flow-mcp's Chrome, and names the cause from them (bot check, plan, policy, other). Reads only, never clicks. flowq.py runs it. |
| `caption.swift` | **Mac fallback** (`CREATIVE_PACK_RENDERER=swift`; render.py replaces it): Karaoke caption PNGs: one line in a yellow box, spoken words in black, the rest dimmed. Thmanyah Sans, right to left. The colours can be changed. |
| `card.swift` | **Not used by any skill.** Full-frame 1080×1920 cards and overlays: paper or grid cards, keyword labels, circle "bubble" images, sticker words, framed b-roll. |
| `cta.swift` | **Mac fallback** (`CREATIVE_PACK_RENDERER=swift`; render.py replaces it): The two CTA pill PNGs: the button, then the same button pressed with a tap ring. |
| `lift.swift` | **Mac only**, run by lift.py: Cuts the main subject (for example the product) out of its background into a transparent PNG, with Apple Vision. |
| `seg.swift` | **Not used by any skill.** Person masks for a folder of frames, with Apple Vision. |
| `lp2.swift` | **Mac fallback** (`CREATIVE_PACK_RENDERER=swift`; render.py replaces it): Layered overlay renderer: pills, badges and the order card as transparent PNGs, Arabic laid out right to left in Thmanyah. The cloning skill's `remix.py` uses it. |
| `build.sh` | Compiles the Swift tools into `~/.cache/creative-pack/bin` (or `$CREATIVE_PACK_BIN`) and prints that folder. |

Before the first edit, the product cut out of its photo:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/lift.py" product.jpg product-cutout.png
```

The Python tools run on Windows and on a Mac. The Swift ones need a Mac (AppKit, Vision): lift.swift is lift.py's Vision
fallback there, and the overlay renderers stay as a fallback until the Chrome renderer has run on every skill. The text
tools need the Thmanyah Sans font installed.
