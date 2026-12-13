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
- Look at the picture too, not only the words: the other product in their hands or on the table goes (see below).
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

## Keep their picture as it is
Part A keeps the creator's footage exactly as it is. Their captions, titles, channel name, logos and the signs around
them stay: no blur, no frosted cards, no delogo, no crop (Oussama, 2026-12-13: "the frosted cards make the video look
bad and nobody cares about the signs"). Only **the other product** goes: pick pieces without it, or cover it.

| Problem | Fix |
|---|---|
| Their product shot in the middle of a sentence you keep | `"cover": [[from, to, clip, offset]]`: our clip over it, their voice kept |
| A product shot in the first or last ~0.3 s of a piece | cover it with a still of their face: `ffmpeg -ss <t> -i src -frames:v 1 hold.png`, then `"cover": [[a, b, "hold.png", 0]]` |

Our own text goes where theirs isn't: put the text hook and part A pills (4th item = y) clear of their captions.

## Real examples
`examples/c10/remix.json` (cut on the creator's question), `examples/c11/remix.json` (scattered sentences
kept as 4 pieces, their product shots covered), `examples/c9/remix.json` (a personal testimony with her result cut out),
`examples/c6/remix-short.json` (a shorter cut of a long video).
