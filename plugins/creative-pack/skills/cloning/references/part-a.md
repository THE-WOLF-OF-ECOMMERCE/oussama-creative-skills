# Part A: the creator's strongest ~20 s

Part A is the creator's own voice and picture. It hooks the viewer and builds the problem. Everything else in their
video goes.

## Choose the pieces
- Read the timed transcript (`transcribe.py`) and pick **the hook and the lines that build the biggest need or pain,
  from anywhere in the video**, not the first 20 s. Oussama: "not the 30 seconds at the start, the 30 seconds where he
  says the important things" (2026-11-30). The limit has since come down to about 20 s (Maral batch, 2026-12-11).
- Stop before the creator gives **their own** solution, product, programme, link or "follow / comment".
- Cut out: the other product's name and shots, its guarantees and the oaths around them, the creator's own result
  claims («ضعفت 15 كيلو», «أنا هلا بالشهر السابع»), cure or treatment wording, explicit words, religious closings, and
  "follow me" endings.
- Look at the picture too, not only the words. Hospital beds, clinic entrances, doctors' name signs and scrubs can get
  the ad classified as a medical institution (shared compliance rules). Leave those seconds out, cover them with an
  `a_shots` cutaway, or hide the sign with a `track` card that follows it. A `frost` box stays where you put it, so on a
  moving camera the sign slides out from under it (that is what happened in the Digesta test: «DMC» showed).
- Educational or not: a doctor explaining, a woman telling her story, a man complaining. All work if the pain is strong.

## The hook
- If the strongest moment is in the middle or at the end, **move it to the start**: list it first in `keep`.
  `keep` pieces are joined in the order you write them: `[[48.2, 51.9], [3.1, 12.4], [20.5, 27.0]]`.
- **Never write a new spoken hook.** Part A is only what the creator really said.
- Optional **text hook on screen**: an `a_pills` item from 0 to the end of the first piece, e.g.
  `["<line 1>\n<line 2>", 0, "A2"]` (`\n` makes two lines; the sugar batch used one over a title it couldn't crop). It
  names the problem or the audience, never the product. A digit followed by "?" flips in right-to-left text («من 6 إلى ?7»): no question mark after a number.

## Clean joins
- Whisper's word times are early: speech often starts later. Before you fix a join, print the audio level every 50 ms
  around it and cut in the quiet dip: `python3 ${CLAUDE_SKILL_DIR}/scripts/rms_around.py <video> <t1> <t2> ...`
- For each piece's start, `python3 ${CLAUDE_SKILL_DIR}/scripts/try_starts.py <video> <from> <to>` whispers a short clip
  from each candidate start. In the Digesta test whisper put «صار» at 23.49 s, but cutting there opened the ad on the tail
  of «لأن»; the clean start was 23.62 s.
- Check part A at 4–10 fps around every join: their edits cut to bottles, lab shots, fades to black or blur
  transitions a few tenths of a second before or after a sentence.
- Hide each jump cut between pieces with an `a_shots` cutaway (a product-free b-roll shot over their voice). Part A never
  shows the student's pack.

## Hide what's burned into the original
| Problem | Fix |
|---|---|
| Their subtitles or title in one band | crop the video to 9:16 and keep the face (`ffmpeg -vf crop=576:1024:0:Y`), or `frost` |
| Text over the chest or body | `"frost": [[x, y, w, h(, from, to)]]`: a neutral frosted card; put that part's `a_pills` on it (4th item = y) |
| Text or a watermark on a still background | `"delogo": [[x, y, w, h(, from, to)]]` (streaks over moving hands) |
| A logo where the head moves under it | `frost`, not `delogo` (delogo smears the head) |
| A sign, logo or shop name in the scene that moves with the camera | `"track": [{"box": [x, y, w, h], "at": t, "from": a, "to": b}]`: a frosted card that follows it (Vision tracker). Give the box where the sign is fully visible; it tracks forwards and backwards from there |
| That sign right beside the speaker | nothing extra: a `track` card passes behind the speaker (person mask). If the sign is white and touches white clothes, the mask can count it as the person: set `"keep_person": false` for that stretch (split the track in two at the moment it touches) |
| Their product shot in the middle of a sentence you keep | `"cover": [[from, to, clip, offset]]`: our clip over it, their voice kept |
| A product shot in the first or last ~0.3 s of a piece | cover it with a still of their face: `ffmpeg -ss <t> -i src -frames:v 1 hold.png`, then `"cover": [[a, b, "hold.png", 0]]` |
| Title graphics that wrap around the speaker | an `a_shots` cutaway over those seconds |

Measure boxes in source pixels: grab a frame, zoom in with a grid. Example: c10's logo was `[10, 80, 145, 55]` on a
576×1024 video. The sign scan below gives you the boxes and times for text.

## Sign and logo scan (every part A)
Before the render, list every text Vision can read in the kept pieces: shop and clinic signs, logos with letters,
channel names, burned-in captions, competitor names.
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/scan_signs.py" creatives/c1/remix.json
```
Each line says whether the config already hides it, and suggests a `frost` box (text that stays put) or a `track`
entry (text that moves). After the render, prove it:
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/scan_signs.py" creatives/c1/remix.json --final
```
It reads the creator's part A as rendered (`work/partA.mp4`, before our pills and cutaways) every 0.1 s and must print
"nothing readable". The scan can't see a logo without letters, a product pack, scrubs or a hospital bed: check those on
the contact sheet.

Digesta test (a creator outside a clinic, camera moving): with static `frost` boxes the finished part A still showed
«DMC», «أسنان - جلدية», «Entrance» and a «… Complex» sign (`--final` listed them). With `track` cards for the doctor's
name sign, the DMC kiosk (split at 47 s, `keep_person: false` while the white kiosk touched his white thobe), the
«المدخل» and «Entrance» signs and the left-edge sign, `--final` read nothing, and the cards passed behind his head.

## Real examples
`examples/c10/remix.json` (logo hidden, cut on the creator's question), `examples/c11/remix.json` (scattered sentences
kept as 4 pieces, their product shots covered), `examples/c9/remix.json` (a personal testimony with her result cut out),
`examples/c6/remix-short.json` (a shorter cut of a long video).
