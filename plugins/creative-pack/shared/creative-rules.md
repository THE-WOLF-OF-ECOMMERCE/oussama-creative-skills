# Creative pack: shared rules

These rules apply to every skill in this pack. They come from real paid ads made with these exact tools, both the ones that were approved and the ones that were rejected. Each skill adds the rules for its own format; where a skill and this file disagree, the skill wins for that format.

This pack makes short paid ads only. An educational ad is a short ad that explains a problem and leads to a product. It is not a tutorial video.

## Working with the student

- Before you start, get the product facts, the angle, the offer and real proof from the student. Never guess them.
- Make one video at a time. The first video of a batch goes to the student for approval before you make the rest.
- Don't open Flow, Chrome or Finder unless the student asks for it in the current request. Work locally and give file paths in text.
- Before queueing video clips, say how many clips there are and the total credit cost.
- For a new editing style, wait for the student's reference for that format (podcast, UGC, animation). One reference never fits every format.

## Tools

| Job | Tool | Defaults |
|---|---|---|
| AI images and video clips | Google Flow through the `flow` MCP server (flow-mcp) | Images cost no credits, but a free plan has a limit on image generations. Video: model "Omni 1.2 Flash", 9:16, 360p, 1 variant, `duration` 6 sent every time (without it Flow keeps the last length it was set to), 1 credit a second at 360p (6 per clip; 720p is 3 a second, by flow-mcp's price table). Model labels change: check the exact name in Flow instead of silently falling back. |
| Voices | The student's own voice provider, through `${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/voice.py`: Fish Audio or ElevenLabs, linked by API key (`FISH_API_KEY`, `ELEVENLABS_API_KEY`) or through the provider's hosted MCP server (signed in with /mcp); `CREATIVE_PACK_VOICE` picks one. Gemini TTS, key in `GEMINI_API_KEY` (flow-mcp's `flow_narrate` also reads its own key file): the educational-ad narrator, optional elsewhere | Instant clones from 20–40 s of one clean speaker. Library voices for narrators. Fish model `s3-pro` (paid) for every ad line; `s3-pro-free` only in the setup test. ElevenLabs `eleven_v4`. Gemini's prebuilt voices speak the educational-ad narrator (`flow_narrate`, engine `gemini`) and are an option for animation narrators, with a style line for the dialect and feeling. |
| Word timings, voice-line checks | whisper.cpp `whisper-cli`, model `ggml-large-v3-turbo-q5_0` (path in `WHISPER_MODEL`), through `${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/words.py` | `-l ar` for Arabic |
| Editing, mixing, checks | ffmpeg / ffprobe | 9:16, final −14 LUFS, `+faststart` |
| Arabic text overlays, cutouts | `${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/render.py` (headless Chrome, the same on Windows and a Mac) and `lift.py` (the product cut out of its photo: a plain background on any system, Apple Vision first on a Mac) | Thmanyah Sans, right to left, exact text. On a Mac, `CREATIVE_PACK_RENDERER=swift` falls back to the Swift renderers |
| Sound effects, music | Openverse (Creative Commons), HyperFrames `media-use` | Check each licence before use |

Flow:
- `flow_generate` and its `flow_wait` loop must run in the same process, because the queue dies with the process. Always pass `job_ids` to `flow_wait`; without them it returns the whole history.
- **Before queueing,** call `flow_status` and read `credits_remaining` (and `plan`, Flow's own label: empty means Flow
  shows none, so ask the student). If the balance is below the batch's credits, stop and tell the student before
  anything is queued. A job's `credits` is Flow's quote, not proof of a charge: the balance is.
- If Flow is signed out, the student runs `npm run login` in the flow-mcp folder and signs in in Flow's own Chrome window.
- When a skill's flow json lists `outputs`, start `${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/flowq.py watch <flow json>` in
  the background right after `flow_generate`, instead of the `flow_wait` loop. It saves each finished clip to its file,
  retries a failed clip or upload twice, finds a clip flow-mcp lost (time-out, download glitch) in Flow (no new
  credits), stops the batch when Flow says stop (table below: exit 4 the bot check, 5 out of generations or credits, 6 a failed
  tile the student reads), and prints one line for each event. Exit 3 means
  flow-mcp is stuck: the student types /mcp, chooses flow, Reconnect, then you run `flowq.py recover`.
- **A lost clip was charged.** Before re-queueing a clip flow-mcp did not save (time-out, "tile menu did not open"),
  look for it in the Flow project: `flowq.py recover`, or `flow_assets` then `flow_download` of its title. Re-queue
  only what Flow doesn't have.
- Each video gets its own Flow project: `flow_new_project` before its first `flow_generate`.

**When Flow stops, read why before acting.** flow-mcp's error is often not Flow's reason, and three different causes
can look alike. Never call something a bot check, or a plan limit, unless Flow's own words say so (Oussama,
2026-12-21: a free plan out of image generations was first misread as Google's bot check).

| What you see | What it is | What to do |
|---|---|---|
| Flow's words "We noticed some unusual activity" (the job error or the tile) | Google's bot check. Flow refunds the clip | Stop queueing, tell the student, resume later in smaller batches. Never work around it. Google's message names browser extensions that change the page as a cause: doctor lists the ones in Flow's Chrome, and flags a VPN or an ad blocker as a bot-check risk for the student to remove |
| Flow's words about credits, a limit or the plan ("Add AI credits"…), or a balance below the next clip | Out of generations or credits. A free plan runs out of image generations, too | Stop and tell the student, in simple Arabic: «خطتك في Flow خلصت توليداتها أو الكريدت. اشحن الرصيد أو انتقل إلى حساب Flow آخر، ثم قل لي: كمّل.» Never switch Flow accounts yourself, and never queue on another account |
| "tile menu has no Download item. It offered: Delete" | A failed tile, whose reason flow-mcp did not read | Don't retry. Read Flow's words: `node "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/flow_why.js"` (read only; flowq runs it), or the student reads the tile in Flow's window. Then follow the row they match |
| "tile menu did not open" | A flow-mcp glitch: the image or clip is usually in the project | Download it from the project (`flow_assets`, then `flow_download` of its title; `flowq.py recover` for clips). Never re-queue first |
| "did not finish processing the upload … within 90s" | Flow slow on a reference upload: nothing made, nothing charged | Wait a minute and try once more (on 2026-12-21 both uploads finished later) |
| "Timed out after 720s" | Not known yet: Flow may have finished the clip | `flowq.py recover` first. If Flow has no clip, read Flow's words (`flow_why.js`) before re-queueing (on 2026-12-21 a time-out hid a bot check) |
| "Flow refused this generation on policy grounds" | Flow's policy (nothing charged) | Reword, show the student, queue after their OK |

## Language and dialect

- Everything the viewer hears or reads is in the dialect of the student's market; if you don't know the market, ask.
  - Gulf / Saudi market: Saudi Gulf Arabic.
  - A remixed creator: that speaker's own dialect.
  - An animation character telling their own story: the market's dialect. A documentary narrator (only if the
    student chose one): Standard Arabic.
  - An educational ad's narrator: the market's dialect (simple Gulf Arabic for the Gulf).
- Address the buyer in the right gender (اطلبي for a women's product).
- Add harakat where the voice mispronounces a word (وابدَئي). If a word fails in a voice every time, rephrase it (تيأسي → ما تفقدي الأمل) instead of retrying.
- A dialect sound is fine (Gulf «القوجي» for الغوجي); a different word is not.
- On-screen text about health names a group («لمرضى السكر»). It never asserts the viewer's own condition («عندك سكر؟»), because Meta's personal-attributes policy rejects that.

## Ad structure: problem → education → product → CTA

Write every ad for a cold viewer who has never heard of the product.

1. **Hook and callout (first 1–2 s).** Open on the viewer's problem with a shocking fact, or a common belief most people think is true but is wrong ("you think X… but actually Y"). The fact is true and backed by a source (a study, an official health body, a standard reference table), and the source is noted with the hook (the brief's `hook_facts`, the script). Never invent a myth, a fact or a number to make a hook (Oussama, 2026-12-21; launch's `references/hooks.md`). Name the audience out loud and on screen («هذا الكلام لمرضى السكر وأهاليهم»), and keep an audience tag on screen for the whole video. Cloning and educational-ad keep the tag optional and off by default: their skills say how to add one.
2. **Problem.** The pain, kept short.
3. **Education.** What happens in the body and why. Sell the mechanism, not the product: "the solution is what this blend does", ingredient by ingredient.
4. **Product.** Name it last: what it is, how to use it, and one value line from the landing page (for example orders per month). The product appears on screen only when it's mentioned, never in hand from the first frame.
5. **CTA.** "Click the link below, fill in the form, they'll call you" (COD). Repeat the audience callout. When the product needs time to work, sell consistent use (for example "at least two months").

- Titles name the problem, never the product. A title that assumes the viewer knows the product (rejected: «العطار ولا السكر الأمثل؟») loses a cold viewer.
- Don't recap symptoms in the solution part, and don't read disclaimers in the voice: both make the ad longer.
- The disclaimer belongs on the landing page. Ask the student whether their landing page has it. If it doesn't, write it into the ad's caption (the post text under the video) and give that caption to the student with the video.
- Show the effect itself. Build story ads around a prop or gesture that comes back changed (before → after), with clear gestures such as thumbs down → thumbs up.
- Use only real proof: reviews and order numbers the student gives you, and studies with a real source you can link. Never invent them, or a number of studies, or a percentage.

## Voice-over

- **Where the voice comes from.** An ad's voice is one of these: the remixed creator's cloned voice, a library voice from the student's voice provider (Fish Audio or ElevenLabs), a Gemini prebuilt voice (the educational-ad narrator; optional elsewhere, when the student has a Gemini key), or the voice Flow generates inside the clip. Use no other cloned voice.
- **A paid voice plan.** Ads are commercial use: Fish Audio and ElevenLabs both license it to paid plans only (Fish: a paid plan or API credit; ElevenLabs: Starter or higher). Every ad line uses Fish's paid model `s3-pro`; the free model is for the setup test only. When doctor shows ⚠️ on the voice plan or model, tell the student before making any line.
- **Voices through an MCP server.** A student linked through the provider's MCP server has no key, so the voice scripts can't make lines: they list them in `voice-jobs.json` and stop with exit 4, printing each line's file, text, voice, model and speed. For each line, call the server's speech tool (Fish: `text_to_speech`, then `get_speech` for a long line) with that text and voice, the model when the tool takes one (never a `-free` model for an ad) and the speed when it takes one, then save it: `python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/voice.py" save "<the audio link>" "<file>"` (add `--speed` when the tool had none). Then run the same script again: it takes the saved lines and checks them with whisper as usual. Before the first line, call the server's balance tool (Fish: `get_credit_balance`) and confirm a paid plan. Never post the audio links: Fish's stay open to anyone who has them.
- **One voice per video.** When a real speaker opens the video, the rest is in that same speaker's cloned voice. Never add a second "expert" voice, even if it would sound more credible.
- **Permission to clone.** The student is responsible for having the creator's permission (README and LICENSE say so). Don't ask about it during a session and don't hold the work for it.
- **No false testimonials.** A cloned voice never claims a result the person didn't get with this product. Permission to clone the voice doesn't make the story true.
- **Story and animation ads:** the character tells their own story in the first person, in a voice the student chose from 3–4 suggestions, with sound effects on every beat and a music bed. Never deliver an animation with a voice but no music: a calm first-person voice with no music and no effects was rejected as weak (Maral Gel). A third-person documentary narrator only if the student asks for one.
- **Men in AI clips:** describe the voice as "deep, low-pitched … stays deep and masculine in every line, even when he laughs, hurries or is surprised". Add "No shouting, no high-pitched voice for the man" to the negatives. Check the pitch afterwards: men should be under about 165 Hz.
- **Check every generated line with whisper,** wanted against heard. Fix slips before editing: make 3 variants of the bad line and keep the clean one.
- **Loudness:** normalise each line before joining. Parts match within about 1 LU, and the final is −14 LUFS integrated.

## Edit standards

- 9:16, at 1080×1920 unless the skill says otherwise. Keep one look from start to end: one grade (with light grain) over the whole video, and the same overlay style in every part.
- **Transitions are a per-format rule, set by that format's winning ads.** Cloning, short-podcast and animation: no hard jump cuts, 0.3 s dissolves between clips. Educational-ad: hard cuts on the narrator's key word, as its winning ads cut (measured 2026-12-18). Inside a talking clip, cut pauses down to about 0.2 s with a dissolve of about 0.16 s.
- **Dialogue from AI clips:**
  - Leave no dead air.
  - Switch the audio at a silent point inside each dissolve so lip sync holds.
  - Leave about 0.3 s before the first word.
  - Whisper-check the result so no word is lost.
- Give every shot a slow push-in or push-out, alternating, so the scale matches at each join. Never freeze a frame: slow a short clip down (up to 1.8× slower) instead.
- Use a different clip for each beat, and never the same clip twice in a video. Make extra b-roll rather than repeat one.
- Use moving b-roll. In a short-podcast ad, still images with Ken Burns moves and hard cuts were rejected ("everything came out on its own"). Educational-ad is the exception, from its own format: 3D stills with a slow camera move, a new one every 2-3 s on the narrator's words, and Omni clips where something must move.
- Fade overlays in and out. Use one keyword pill per beat. For social proof, use one simple badge that pops in once, with no stacked notifications, counters or sound effects.
- Keep text clear of TikTok's on-screen buttons and bottom captions area.
- Hide every competitor's text, logo or product in footage you reuse: blur, delogo, a frosted card, or a cutaway. (Cloning overrides this for the creator's own footage: it stays untouched, and only the other product is cut or covered.)
- Duck the music bed under the voice.
- Subtitles depend on the format. Follow the skill.

## AI visuals (Flow)

- **Real-looking people:** prompt them as a "raw frame grab from a real podcast/phone video, Sony FX3 or iPhone, mid-sentence, real skin pores, imperfect light, mild compression, no retouching, no glossy AI look". Never get realism by editing a real person's photo.
- **Face lock:** every prompt with a recurring person says to keep exactly the same face as the reference (features, beard, skin tone, age, eyes, proportions). After generation, compare face crops against the reference before editing.
- **Omni prompts** follow the master template sections: Quality/Fidelity lock, Reference, Scene, Camera, Performance, Voice, Dialogue, Timing, Audio, Style, Negative constraints.
- **No text in generated clips** ("No text overlays. No captions. No subtitles. No logos."). We render all on-screen text ourselves, in Thmanyah, and proofread it.
- In romantic or intimate-product stories, draw adults as unmistakably adult (mature faces, adult proportions). Avoid "young" and "girl" in prompts; Flow refuses otherwise.
- References showing real people (podcast screenshots, creators' videos) are for set, framing and caption style only, never their faces, logos or channel names. Avatars are AI-made, or used with the person's consent.
- **Avatar rights.** Every avatar in this pack is AI-made or used with permission. Never question, exclude or ask about an avatar's rights.
- Never use watermarked stock or any asset without a licence.

## Compliance: TikTok and Meta, health and body products

Real rejections behind these rules: "Health Misinformation", "Discomforting Content", "General Hospital – Restricted".

- No cure, treatment or pain-removal wording in voice or text («العلاج متوفر», «المشكلة راحت», «حل من غير عملية»). No guarantee tied to a symptom.
- No discomforting images: body parts in pain, swollen veins, genital anatomy, fluids, cream on a fingertip, microscope or sperm shots.
- Doctors in scrubs, operating rooms and clinics can get the ad group classified as a medical institution. A doctor's medical talk followed by the product was rejected.
- Don't try to trick the review system (scrambled or misspelled words). Rebuild the ad so it complies; tricks put the ad account at risk.
- **A claim printed on the pack** that an ad can't make (a lab result, a speed, a cure: «…لتقليل سكر الدم التراكمي في وقت قياسي» on «السكر الأمثل») is never readable on screen. Show the pack at an angle or from a distance where the line can't be read; never blur it or cover it. Check every frame of every pack shot, reused clip, cutout and end card, and don't use a frame where it reads. launch records the line as `pack_claim` (Oussama, 2026-12-21).

## Files and keys

- Never hardcode a home path. Skills call their scripts as `${CLAUDE_SKILL_DIR}/scripts/...` and shared files as `${CLAUDE_PLUGIN_ROOT}/...`. Work files go in the student's project folder, and finished videos go in `out/`.
- API keys come only from environment variables (`FISH_API_KEY`, `ELEVENLABS_API_KEY`, `GEMINI_API_KEY`), saved by creative-setup's `save_key.py` with hidden input. Never write a key into a file, a script or a chat, and never ask the student to paste one into the chat or a command.
