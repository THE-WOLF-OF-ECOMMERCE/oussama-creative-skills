# proposals.json: 7-8 ad ideas, priced

Written after the brief (step 5), in `launch/proposals.json`. `proposals.py build` checks it, prices it and writes
`launch/proposals.html`. The student reads the ideas in Arabic, so every text field is simple Arabic in the market's
dialect for the lines a viewer hears.

```json
{
  "version": 1,
  "date": "2026-12-21",
  "notes": ["what the student must know before choosing: limits from the brief, where to start"],
  "proposals": [
    {"id": "p1", "skill": "cloning | short-podcast | animation | educational-ad", "first": true,
     "title": "names the problem, never the product",
     "idea": "the video in 3-5 sentences: problem → education → product → CTA",
     "hooks": [{"title": "the hook title on screen", "line": "the first line the viewer hears",
                "image": "what the opening shows", "fact": "h1 (the brief's hook_facts entry it opens on)",
                "reuse": "m03 (optional: a reused clip as this hook's image)"},
               {"title": "", "line": "", "image": "", "fact": ""}, {"title": "", "line": "", "image": "", "fact": ""}],
     "audience": "the group the ad names", "problem": "the pain it opens on",
     "angle": "a1 · the brief's angle", "why": "why this angle, with the ads behind it",
     "evidence": ["sa-02", "tk-01"], "reuse": ["m03"],
     "clips": {"talk": 14, "other": 7},
     "needs": ["what is missing before production"]}
  ]
}
```

## How to spread them

- 7-8 ideas over the brief's angles and personas, and over the four formats.
- **Every video gets 3 hooks:** a new image, a new opening line and a new hook title, on the same body. An idea that
  only changes the opening of another one is one of that one's 3 hooks, never a video of its own (2026-12-21: the
  curiosity hook «وش يسوي الصمغ العربي داخل المعدة؟» was its own proposal and became p1's second hook). build refuses
  two proposals with the same format and the same angle.
- **Every hook opens on a shocking fact or a common wrong belief** from the brief's `hook_facts`, true and sourced
  (`references/hooks.md`): its `fact` names it, and the page shows its source. build refuses a hook without one.
  A proposal already produced carries `"made"` (its folder, e.g. `"edu/v1"`): its hooks ran as they are and stay
  the record `/launch iterate` reads, so they aren't checked again; every hook still to be made is.
- **A short podcast is one expert talking to the camera**, the whole video: never a host and a guest, an interview or a
  second person asking (the short-podcast skill's own rule). build refuses the words that bring a second person in.
- Every idea comes from the report: its `evidence` names the ads behind it. No new claim: only the brief's `say`, and
  nothing in its `dont_say`.
- The title and the on-screen words name the group («لمرضى السكر»), never the viewer's own condition («سكرك…»).
- `needs` is honest: a skill's required input the brief lacks (short-podcast needs the doses; cloning needs the
  creator's original video and a paid voice plan; animation's main proof is studies, so say when they are on hold).
- `first`: the one to start with, usually the cheapest that needs nothing missing.
- `reuse` only in cloning, short-podcast and educational-ad, and only clips whose pack line can't be read. Animation
  keeps its one 3D look, so no reused clip goes in. In educational-ad a live-action clip only opens a hook, graded to
  the ad's look (Oussama chose m03 for p1's third hook, 2026-12-21).

## The credit counts

Price per Flow clip: Omni 1.2 Flash, 1 credit a second at 360p and 3 at 720p (flow-mcp's price table, the same as the
skills' plan scripts). Images, voices and music cost no credits (a free Flow plan caps its images). Clips per video, from each format's real runs:

| Format | Talking clips | Other clips | From |
|---|---|---|---|
| cloning | 0 | 8 b-roll | part B: 5-8 clips for about 25 s; the Digesta library had 10 |
| short-podcast | 14 | 7 media | the energy test: 14 avatar + 7 media clips |
| animation | 0 | 10 | the Zakham real run: 10 clips, 66 credits |
| educational-ad | 0 | 5 | Omni only where something must move (4-6); the stills are free |

- **6 s or 8 s:** a talking clip holds more words at 8 s (short-podcast's plan.py: 1.0 s of each clip is silence, 1.9
  words a second: 9 words at 6 s, 13 at 8 s), so `talk` clips drop to 14 × 9 / 13 = 10. The other clips stay one per
  beat, so 8 s only makes them dearer.
- **3 hooks:** hooks 2 and 3 each add the Flow clips their new image needs. Their lines and titles cost nothing.

| Format | Each extra hook adds | Why |
|---|---|---|
| cloning | 1 b-roll clip | a short opening in the creator's cloned voice before his untouched video |
| short-podcast | 1 avatar clip + 1 media clip | the expert says the new line, over a new problem image |
| animation | 1 clip | a new first shot of the character |
| educational-ad | 0 | a new still with a camera move (free) |

- **Reuse:** each clip in `reuse` replaces one "other" clip of the body: it saves 6 credits (360p, 6 s) up to 24 (720p,
  8 s). A hook's `reuse` replaces that hook's image: in educational-ad it is a free still anyway, so it saves nothing.
- Flow quotes each clip before spending, and each skill's plan script shows the real total before anything is queued:
  these numbers are the estimate the student chooses with.
