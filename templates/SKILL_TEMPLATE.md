---
name: <skill-name>
description: <What it makes, in one product-agnostic sentence.> Use when <what students actually type, in English and in their dialect, e.g. "...", "...">, <other triggers>. <Not for X: use <other-skill>.>
---

<!--
HOW TO USE THIS TEMPLATE (delete this comment in the real skill)

1. Copy this file to plugins/creative-pack/skills/<skill-name>/SKILL.md. The folder name and `name:` must match:
   lowercase with hyphens.
2. Fill every <...>. Write the SKILL.md in English. Everything the skill PRODUCES (voice lines, on-screen text,
   captions) is written in the dialect of the student's market.
3. Folder layout:
     <skill-name>/
       SKILL.md        this file. Keep it under ~300 lines and move long material into references/.
       references/     REAL examples from approved work: scripts, configs, prompt files, notes on what was
                       approved or rejected and why. Product facts are examples only, never defaults.
       scripts/        only if the skill runs code. Call scripts as ${CLAUDE_SKILL_DIR}/scripts/<file>.
                       Keys come from environment variables, paths are relative or come from arguments, and
                       work files go in the student's project folder.
4. Description: a single line, under 1,000 characters. Say what it makes and when to use it, with the student's
   own words as triggers. Don't tie it to one product or batch.
5. Safety scan before committing: no API keys, tokens, passwords, personal paths (/Users/<name>), customer
   data, watermarked or unlicensed assets, or video/audio files.
6. Scope: paid ad creatives only. Build from ad sources (ad scripts, ad prompts, ad notes, approved or rejected
   ads), never from tutorial videos. Voices: the remixed creator's clone, a library voice from the student's
   provider (Fish Audio or ElevenLabs), a Gemini voice (optional), or Flow's in-clip voice. No other cloned voice.
-->

# <Skill title>

<2–4 lines: what the finished video is, who watches it, and why this format sells.>

```
<Optional: the video's structure at a glance, e.g.
HOOK 0-2 s  →  PROBLEM  →  EDUCATION  →  PRODUCT  →  CTA>
```

**Shared rules first:** read `${CLAUDE_PLUGIN_ROOT}/shared/creative-rules.md` before step 1. It covers tools, dialect, voice-over, edit standards, ad structure and compliance. This file only adds what is specific to <format>.

## When to use

- <Situation 1, in the student's terms>
- <Situation 2>
- Not for: <neighbouring task> → use `<other-skill>`.

## Required inputs

Ask for what's missing before you start, in the student's language. Never guess product facts, the angle, the offer or proof.

| Input | Needed | Notes |
|---|---|---|
| Product photo | Required | A real photo, clear, with the label readable |
| Product facts | Required | What it does, ingredients or materials, who it's for, how to use it |
| Angle | Required | The problem and audience this ad speaks to |
| Market and dialect | Required | Sets the language of every line and every on-screen word |
| Offer | <Required / optional> | Price, packs, delivery, returns, COD |
| Landing page disclaimer | Required | Ask: "Does your landing page carry the disclaimer?" If not, it goes in the ad's caption |
| Social proof | Ask before writing the script | Orders or customers, reviews or ratings, testimonial screenshots or videos, comments, repeat buyers, pharmacy or market presence. Only what the student gives; never invented |
| <Format-specific input> | <...> | <e.g. reference video, avatar> |

Don't start generating until you have: <the minimum set>.

## Process

### 0. Check the setup
Before anything that spends credits or time, run the pack's setup check:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/creative-setup/scripts/doctor.py"
```

If any line shows ❌, stop. Show the student the ❌ lines and send them to `/creative-pack:creative-setup`, which
fixes them one at a time. Come back to this skill when the check shows no ❌. `⚠️` and `➖` lines don't block.

### 1. <Step name>
<What to do and why, in a few lines.>

```bash
<commands, using ${CLAUDE_SKILL_DIR}/scripts/... and paths relative to the student's project>
```

Result on disk: `<what exists after this step>`

### 2. <Step name>
<...>

### <N>. Approval stop
The first video of a batch goes to the student. Wait for their verdict before making the rest.

## Output

- **Video:** `out/<product>-<format>-<id>-v<N>.mp4`. 1080×1920, 9:16, H.264 + AAC, −14 LUFS, `+faststart`.
- **Alongside it:** the ad caption (the post text, with the disclaimer when the landing page lacks it) and <script text / .srt / config the student can re-run>.
- **Message to the student:** the path, the length, and a beat-by-beat summary in a few lines. If it runs over ~60 s, say so and offer a shorter cut.

## Quality checklist

Run every check before sending. Fix anything that fails, then check again.

- [ ] Structure: problem → education → product → CTA, with the audience named in the first 2 s
- [ ] Every voice line checked with whisper: no wrong, missing or extra word
- [ ] Loudness −14 LUFS integrated; parts within ~1 LU of each other
- [ ] Contact sheet of every beat: each beat has its own shot, no clip twice, no frozen frames
- [ ] All on-screen text rendered by us, in the market's dialect, proofread; no AI-generated text in clips
- [ ] Compliance: no cure/treatment claims, no discomforting close-ups, no competitor branding left
- [ ] Disclaimer: you asked whether the student's landing page carries it. If it doesn't, the disclaimer is in the ad caption you hand over (never in the voice-over).
- [ ] <Format-specific check>
- [ ] <Format-specific check>

## References

| File | What it shows |
|---|---|
| `references/<example-1>/` | <A real approved example: script, config, and what was approved or rejected> |
| `references/<topic>.md` | <Prompt template, product template, b-roll library, ...> |

The examples are real work for specific products. Copy the pattern, not the product's claims: every student's product gets its own facts, angle and proof.

## Gotchas

- <A failure seen in real work → what to do about it>
