# Sound: effects on every beat, and a music bed

A first-person voice over a cartoon with no score was "very weak" (Maral Gel, 2026-12-04: «عيان بزاف»). The approved
cut had a sound effect on every beat and a music bed under the voice, and the sugar stories had music under their
first-person voices. Never deliver an animation without music: assemble.py stops without it (shared rules).

Claude picks the sounds without hearing them, so the student hears them in a first mix (`assemble.py --mix`) and
approves the effects and the music before the final render (SKILL.md step 11). In the zakham test the first mix had a
power-down hum over «معادن», pops over the ingredient names and a cheer over «لعيالي», all picked unheard.

## Where from

- **Openverse** (Creative Commons search, no account): `scripts/sounds.py` keeps only CC0 and CC BY, downloads into
  `stories/s1/sounds/`, and writes every credit into `sounds/CREDITS.md`. Search in English.
- **HyperFrames `media-use`** (optional, if the student has it): its `resolve` finds the same Openverse sounds and keeps
  a manifest.
- **Music:** Kevin MacLeod's tracks (CC BY, on Wikimedia, found through Openverse) worked without any sign-in:
  `sounds.py stories/s1/sounds "kevin macleod" --music`. "Sneaky Snitch" carried the Maral Gel comedy.
- Never watermarked stock, never a track without a licence (shared rules). A CC BY sound or track is credited in the
  ad's caption («Music: "Sneaky Snitch" by Kevin MacLeod (incompetech.com), CC BY 3.0»).

## Which effect for which beat (from the approved Maral Gel cuts)

| Moment | Effect (Openverse search) |
|---|---|
| The hook's first line | a trailer boom: "cinematic boom", "movie trailer boom" |
| A disappointment, someone walks off; the attempt that fails | "wah wah sad trombone", "record scratch" |
| An idea, a realisation; «وعرفت…» going into the education | "triangle ding", "bell ding" |
| A limp prop, a flop | "slide whistle down", "boing" |
| Into the product | "bass impact", "cinematic boom"; a "pop" for each word on the card |
| The effect lands (rigid, strong) | "whip crack", "metal clang", "anvil" |
| Time passing fast | "clock ticking fast" |
| A pleased look | "harp glissando", "wolf whistle" (adult comedy only) |
| The champion moment | "boxing bell", "crowd cheer" |
| The wink | "shimmer", "sparkle chime" |
| Into the end card | "deep whoosh" |

## Levels (assemble.py)

- The voice: every line levelled to the same loudness, clear in every line; assemble.py whisper-checks each one in the
  final mix.
- Effects: `db` per effect, from about −14 (a long cheer under a line) to −6 (a short hit between lines). Some files are
  quiet: raise them (the Maral Gel yawn was +4).
- The clips' own sounds (footsteps, a door): levelled to about −26 LUFS, under everything.
- Music: `"db": -8` under the voice's level, and ducked further while it speaks (a sidechain on the voice); faded in
  over 0.5 s and out over the last 1.2 s.
- The whole: −14 LUFS integrated with a peak limiter (shared rules).
