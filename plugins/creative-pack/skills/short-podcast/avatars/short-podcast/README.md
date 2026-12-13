# Oussama's avatars

Every avatar here is AI-made or used with permission (shared rules: never question, exclude or ask about an avatar's
rights). They are copied unchanged from Oussama's avatar library for السكر الأمثل (2026-11 and 2026-12). Use them as
they are: never edit, restyle or regenerate them. For real ads, each student adds 2 to 5 avatars of their own, so the
students' ads don't all share the same faces.

Copy them into a product folder with `cp -Rn "${CLAUDE_SKILL_DIR}/avatars/short-podcast/." avatars/short-podcast/`.

## Ready to use: the 24 cards in `avatars.json`
Pick one by its name in `pod.json` (`"avatar": "host-01"`). Each card's voice line is copied word for word into every
clip prompt, so the voice stays the same from clip to clip (`../../references/omni-master.md`). The voices are written
for the Gulf market; for another market, write a new card with that market's accent.

`-real` and `-clean` are the same faces: `-real` is the raw camera-frame version Oussama used, `-clean` the polished
one. ⚕️ marks a medical-looking avatar: when the student picks it, show once "Meta and TikTok are strict with
medical-looking presenters plus health claims. Keep claims soft.", then continue. A card's `note` says what to check
in the first clip.

| Card | Image | Look | |
|---|---|---|---|
| `host-01` | `host-01-real.jpeg` | short black beard and moustache, dark eyes, red-and-white checkered shemagh with a black agal |  |
| `guest-01-expert` | `guest-01-expert-real.jpeg` | salt-and-pepper beard, deep facial lines, about 50 years old, red-and-white checkered shemagh with a black agal |  |
| `guest-02-woman-teal` | `guest-02-woman-teal-real.jpeg` | warm smile, gold round glasses, about 40 years old, teal hijab |  |
| `guest-03-woman-white` | `guest-03-woman-white-real.jpeg` | mature face with soft lines, about 50 years old, white hijab |  |
| `host-01-clean` | `host-01-clean.jpeg` | short black beard and moustache, dark eyes, red-and-white checkered shemagh with a black agal |  |
| `guest-01-expert-clean` | `guest-01-expert-clean.jpeg` | salt-and-pepper beard, deep facial lines, about 50 years old, red-and-white checkered shemagh with a black agal |  |
| `guest-02-woman-teal-clean` | `guest-02-woman-teal-clean.jpeg` | warm smile, gold round glasses, about 40 years old, teal hijab |  |
| `guest-03-woman-white-clean` | `guest-03-woman-white-clean.jpeg` | mature face with soft lines, about 50 years old, white hijab |  |
| `expert-01-scrubs` | `expert/expert-01-scrubs-glasses-hospital.png` | bald head, thin round glasses, full grey-and-black beard, about 45 years old | ⚕️ warning |
| `expert-02-pharmacist` | `expert/expert-02-pharmacist.webp` | short black beard, short dark hair, about 30 years old | ⚕️ warning |
| `expert-03-carer` | `expert/expert-03-saudi-shemagh-care.webp` | short black beard, about 30 years old, red-and-white checkered shemagh with a black agal | ⚕️ warning |
| `expert-04-doctor-desk` | `expert/expert-04-doctor-desk-blue.png` | warm smile, short dark hair, dark goatee, about 40 years old | ⚕️ warning |
| `expert-05-doctor-stethoscope` | `expert/expert-05-doctor-glasses-stethoscope.png` | short grey hair, round black glasses, short grey beard, warm smile, about 55 years old | ⚕️ warning |
| `expert-05-surgeon` | `expert/expert-05-surgeon-or-frame-v4.jpeg` | about 60 years old, round black glasses, short grey stubble, serious tired face, teal surgical cap | ⚕️ warning |
| `expert-guest-red-shemagh` | `expert/expert-guest-red-shemagh.jpeg` | salt-and-pepper beard, about 50 years old, red-and-white checkered shemagh with a black agal |  |
| `expert-host-abu-fahd` | `expert/expert-host-abu-fahd.jpeg` | short black beard, dark rectangular glasses, about 35 years old, white ghutra with a black agal |  |
| `founder-01` | `founder/founder-01-grey-thobe-arms-crossed.webp` | broad smile, short black beard, about 35 years old, red-and-white checkered shemagh with a black agal |  |
| `founder-02` | `founder/founder-02-white-thobe-full-body.webp` | short black beard, about 30 years old, red-and-white checkered shemagh with a black agal |  |
| `founder-03` | `founder/founder-03-white-thobe-wall.webp` | short dark beard, about 30 years old, red-and-white checkered shemagh with a black agal |  |
| `founder-05` | `founder/founder-05-white-shirt-studio.png` | dark skin, short black beard, about 28 years old, red-and-white checkered shemagh with a black agal |  |
| `founder` | `founder/founder.png` | short grey beard and moustache, about 55 years old, white ghutra with a black agal |  |
| `ugc-abu-saad` | `ugc/ugc-abu-saad.jpeg` | grey beard and moustache, warm face, about 58 years old, red-and-white checkered shemagh with a black agal |  |
| `ugc-man-glasses-home` | `ugc/ugc-man-glasses-home.jpg` | dark rectangular glasses, grey moustache and short grey stubble, about 55 years old, red-and-white checkered shemagh with a black agal |  |
| `ugc-warehouse-man` | `ugc/ugc-warehouse-man.webp` | long full black beard, dark rectangular glasses, about 40 years old, red-and-white checkered shemagh with a black agal |  |

guest-01-expert is the avatar of Oussama's one-person podcast test (pod-host-cta, 2026-11-18).

## In the folder without a card, and why
These are here too. They don't fit this one-avatar format as a first frame, for a format reason only:

| Files | Why no card |
|---|---|
| `two-shot-host-guest01.jpeg`, `expert/expert-podcast-two-shot.jpeg` | Two people at the microphones: this format has one speaker. Good references for a two-person podcast set |
| `founder/founder-scene.jpeg`, `ugc/ugc-warehouse-man-warehouse.jpeg` | The السكر الأمثل pack is in the frame (in his hands, in the boxes around him). Omni keeps the first frame in every clip, and this format never shows a product in the avatar's clips |
| `style-refs/ref-01…07.webp` | Screenshots of other podcast channels, with their logos, handles and captions burned in. Oussama kept them for set, framing and caption style (warm wood studio, boom-arm mics, title box on top, white or yellow captions). As a first frame Omni would carry those logos and captions into every clip |
| `animation/` | 3D cartoon characters, for animated story ads. The master prompt here is for realistic podcast footage |

`animation/anim-03` (a watermarked Vecteezy stock preview with no licence) is not copied.

## animation/ (from Oussama's notes)
- anim-01 young Bedouin, brown shemagh and cloak, desert village · anim-02 young man, red shemagh, arms crossed ·
  anim-04 black beard, white turban, surprised face (good for hooks)
- anim-05 Abu Mishari, 40, round cheeks, red shemagh over one shoulder («أبو مشاري والأكل», 2026-11-17)
- anim-06 Noura, 28, dusty-rose shayla · anim-07 her father, 62 · anim-08 Noura at 6 (flashback) · anim-09 her father
  at 35 («ثلاث ملاعق», 2026-11-17)
- anim-10 Um Saud, 55, olive-green shayla (narrator) · anim-11 Abu Saud, 60 («يومه مع السكر», 2026-11-17)
