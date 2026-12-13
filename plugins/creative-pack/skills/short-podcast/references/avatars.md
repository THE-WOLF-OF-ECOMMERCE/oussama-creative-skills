# Avatars: checking them and writing their cards

The student brings **2 to 5 avatars** of their own, so their podcasts don't all have the same face and they can rotate
them. Each podcast uses **one** avatar from start to end.

## What makes a good avatar
Every avatar is taken as AI-made or used with permission. Never question, exclude or ask about an avatar's rights
(shared rules). What follows is only about fitting this format.

- **Raw, real-looking frame**, not a glossy AI portrait: the realistic look comes from prompting it as a "raw frame grab
  from a real podcast, Sony FX3 or iPhone, mid-sentence, real skin pores, imperfect light, mild compression, no
  retouching" (shared rule). Oussama's polished `-clean` avatars read as AI; the `-real` frames are the ones he used.
- **One person**, seated at a podcast microphone, chest-up to mid-shot, face big enough to lip-sync, roughly 9:16.
- **An educator by default.** A medical-looking avatar (white coat, scrubs, stethoscope, pharmacy, clinic) is allowed.
  Mark its card `"medical_look": true`, and when the student picks it, show once: "Meta and TikTok are strict with
  medical-looking presenters plus health claims. Keep claims soft." Then continue.
- **Nothing to sell in the frame:** no product, no logo, no text, no brand on a mug or a wall.
- The look fits the market: a Gulf audience gets a Gulf-looking avatar.

## The card (`avatars/short-podcast/avatars.json`)
Look at the image and write one entry per avatar. Every field goes into every clip prompt, word for word, so write
what is really in the picture.

```json
"host-01": {
  "image": "host-01-real.jpeg",
  "gender": "male",
  "look": "short black beard and moustache, dark eyes, red-and-white checkered shemagh with a black agal",
  "outfit_and_seat": "Keep the red-and-white checkered shemagh with the black agal and the white thobe, seated at the same walnut table with the white mug and the tablet on its stand, and the black podcast microphone on its boom arm in the same place.",
  "scene": "the same warm wood-panelled podcast studio with a brass table lamp, a framed picture, pampas grass and green plants behind him",
  "light": "the same warm low lamp light and dark wood tones",
  "voice": "a deep, low-pitched, warm voice of a 35-year-old Saudi man with a natural Saudi Gulf accent, calm and clear, close to the microphone; his voice stays deep and masculine in every line, even when he laughs, hurries or is surprised"
}
```

| Field | What to write |
|---|---|
| `look` | face, hair, beard, glasses, headwear, apparent age |
| `outfit_and_seat` | a full sentence starting "Keep …": clothes, seat, table, microphone, anything in reach |
| `scene` | the set behind them, as in the image |
| `light` | the light and colour of the image |
| `voice` | **one fixed voice line**: timbre, age, gender, the market's accent, pace. For a man, add the shared deep-voice words ("deep, low-pitched … stays deep and masculine in every line, even when he laughs, hurries or is surprised") |
| `medical_look` | `true` for a white coat, scrubs, stethoscope, pharmacy or clinic: the warning above is shown when it is picked |
| `note` | Optional: anything to check in the first clip (a square image, a small face) |

The voice line never changes between clips, and never between podcasts with the same avatar. That is what keeps the
voice the same: Omni makes a new voice for each clip from the words it gets. For a new market, write a new card with
that market's accent.

## Rotating
- Note which avatar each podcast used (in its `pod.json`). The next podcast of a batch takes the next avatar.
- If one avatar keeps drifting (face, voice) or Flow refuses it, drop it from the rotation and tell the student.

## The avatars in this skill
`avatars/short-podcast/` holds Oussama's avatars, each AI-made or used with permission, and 24 cards ready to use
(its `README.md` lists them). Use them for test runs. Real ads use the student's own avatars.
