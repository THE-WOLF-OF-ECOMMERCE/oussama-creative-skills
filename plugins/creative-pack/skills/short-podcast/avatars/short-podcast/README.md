# Example avatars for a test run

Four AI-made podcast avatars that Oussama generated in Google Flow on 2026-11-12. Each file carries Google's C2PA
"made with AI" credentials, and none shows a real person. Use them to test the skill. For real ads, every student adds
2 to 5 avatars of their own in their product folder (`avatars/short-podcast/`), so the students' ads don't all share
the same four faces.

| File | Who | Set |
|---|---|---|
| `host-01-real.jpeg` | Saudi man, about 35, short black beard, red shemagh, white thobe | walnut table, mug, tablet, warm wood studio |
| `guest-01-expert-real.jpeg` | Saudi man, about 50, salt-and-pepper beard, red shemagh, pen in the thobe pocket | cream armchair, bookshelf, plants, lamp |
| `guest-02-woman-teal-real.jpeg` | woman, about 40, teal hijab and abaya, gold round glasses | wooden table, palm, paper floor lamp |
| `guest-03-woman-white-real.jpeg` | woman, about 50, white hijab, brown knit dress | dark armchair, bookshelf, small lamp |

`avatars.json` holds each avatar's fixed card: look, outfit and seat, set, light and **voice**. The voice line is copied
word for word into every clip prompt, so the voice stays the same from clip to clip (`../../references/omni-master.md`).
The voices are written for the Gulf market; for another market, write a new card with that market's accent.

guest-01-expert is the avatar of Oussama's one-person podcast test (pod-host-cta, 2026-11-18).

## Not included, and why
- The `-clean` versions of the same four faces: polished portraits read as AI. The `-real` frames are the ones to use.
- `style-refs/`: screenshots of real podcasts. They show real people and channel logos, so they are for set, framing and
  caption ideas only.
- The doctor and pharmacist avatars (white coat, scrubs, stethoscope, hospital): the compliance rules ban medical
  dress and clinics in health ads.
- Avatars whose origin or licence isn't written down, and anim-03, a watermarked stock preview.
