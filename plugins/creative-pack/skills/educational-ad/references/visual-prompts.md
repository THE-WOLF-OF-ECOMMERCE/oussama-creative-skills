# Visual prompts - educational ad

Prompts are in English (Flow reads them best). End EVERY prompt of an ad with the same style line, so all shots look
like one film. Keep the subject in the middle two thirds (`still2clip.py` crops to 9:16 and pushes in 10%).

## Style lines (pick one per ad)

**A-light - clinical 3D anatomy (CALLIXE, SnoreRx):**
`Photorealistic 3D medical visualization render, semi-transparent skin revealing muscles, bones, cartilage and nerves, the problem area glowing soft red-orange, clean soft studio lighting, light grey-white background, shallow depth of field, ultra detailed, vertical composition, subject centered, no text, no labels, no watermark.`

**A-dark - glowing anatomy (One Compress, FisioRest):**
`Photorealistic 3D medical visualization render, semi-transparent body on a deep navy background, nerves and blood vessels glowing, inflamed area pulsing red-orange, healthy tissue soft cyan, cinematic rim light, shallow depth of field, vertical composition, subject centered, no text, no labels, no watermark.`

**B - the problem as a character (Glov, Nuvira):**
`3D animated family-film style, soft global illumination, expressive cute character at macro scale inside the human body, rich colours, shallow depth of field, vertical composition, no text, no watermark.`

**Real-life shots inside an A ad** (symptom moments, usage, result) - same light, no face to the camera:
`Realistic cinematic photo, soft natural window light, muted warm tones, shallow depth of field, the person seen from the side or behind, face not visible or turned away, vertical composition, no text.`

## Shot types (one beat = 1-3 of them)

| Beat | Shot | Prompt start (+ style line) | Still or video |
| --- | --- | --- | --- |
| Hook | x-ray reveal | `A person walking down stairs, seen from the side, the knee turns semi-transparent revealing the joint inside` | video (first_frame = the still) |
| Hook | macro problem | `Extreme close-up of the [knee joint / lumbar spine / nerve], the [cartilage / disc] glowing red` | still |
| Signs | symptom moment | `A man getting up from a chair holding his knee, seen from the side, face out of frame` | still |
| Failed | the remedies | `Still life of a cream tube, a blister pack of pills and a knee brace on a bathroom counter, cold light` | still |
| Failed | "never reaches it" | `Cross-section of skin and the knee joint: a layer of cream sits on the skin surface and stops, the inflamed joint below stays red` | still |
| Cause | the chain, link by link | `[link 1 → link 4 of the script], e.g. the cartilage between femur and tibia getting thinner, bone surfaces almost touching, red inflammation spreading` | video for the main link, stills for the others |
| Cause | the number | `The knee joint under a heavy downward force, glowing pressure lines on the cartilage` | still |
| Urgency | analogy | `A garden hose crushed under a heavy rock on grass, water barely dripping` / `A rusty door hinge close-up` | still |
| Solution | product hero | `The product [from the reference image] standing on a clean surface, soft glow around it` (reference_images = product photo) | still |
| Solution | it works inside | `Cyan cooling glow spreading into the knee joint, the red inflammation fading out, the joint calm` | video |
| Routine | usage | `Close-up of hands massaging a cream into a knee, soft morning light, face not in frame` (product in reference) | still or video |
| Proof / result | relief | `A woman walking up stairs easily, seen from behind, natural light` | still |
| CTA | offer | `[2-3 packs of the product] arranged on a clean surface, warm light` (reference) | still |

## Body areas - what to show in the cause beat

| Area / product | Links to show |
| --- | --- |
| Knee (knee cream) | cartilage cushion → thinning → bone close to bone → red inflammation around the joint |
| Lower back, sciatica (lumbar gel) | lumbar vertebrae L4-L5 → disc bulging → touching the sciatic nerve → nerve glowing down the leg |
| Neck | cervical curve straightening → discs compressed → base-of-skull muscles tight and red |
| Varicose veins (varicose cream) | leg veins → valves not closing → blood pooling, veins swelling and twisting → heavy, tired legs |
| Feet, neuropathy | nerves in the foot glowing and flickering → weak blood flow in small vessels → numb, burning soles |
| Gut, bloating (colon tea) | intestine slowed → gas and waste building up → swollen belly |
| Blood sugar (sugar drink) | glucose particles in the blood → insulin "key" no longer opening the cell "lock" → sugar staying in the blood |
| Scalp, hair | follicle shrinking under DHT → thinner hair → follicle waking up and growing again |
| Nail fungus | fungus colony under the nail plate → remedies stopping on the surface → our product getting under the nail |

The shared compliance rules hold for every shot (no discomforting images: body parts in pain, swollen veins, genital
anatomy, fluids; no clinic, no doctor in scrubs). Swollen veins were a real rejection: for varicose veins, show the
valves not closing and the blood slowing inside the 3D leg, not swollen, twisted veins.

## Checks before editing
- Anatomy plausible: knee bends forward, five fingers, spine in the back, veins in the right place.
- The action matches the line: "walking down a staircase" came back walking UP (2026-12-18). Describe what the camera
  sees: "descending, the next step is lower in front of her, she faces down the stairs".
- No letters, labels or logos made up by the model; no watermark (assemble with `remove_watermark: true`).
- One look across all shots (same background, same glow colours). A shot that breaks the look is redone, not kept.
- Never the same shot twice in one ad.
