# Roadmap

## v1 (0.1.0, 14 Dec 2026): macOS only

The first release ran on a Mac only: Swift renderers built on Apple's AppKit and Vision drew the text overlays, captions and cutouts.

## 0.2.0, the beta (21 Dec 2026): Windows and Mac, five skills and launch

- The overlays, captions, cards and CTA pills are drawn by `render.py` (headless Chrome) on both systems. The Swift renderers are a Mac fallback only.
- `lift.py` cuts the product out of a plain background on both systems, with Apple Vision as the Mac's fallback.
- creative-setup is a guided checklist on Windows and Mac. `doctor.py`, `save_key.py` and the smoke test run in CI on Windows. It reads the Flow plan and balance before any batch, and flags a VPN or ad blocker in Flow's Chrome as a bot-check risk.
- Students use their own voice provider (Fish Audio or ElevenLabs), linked by API key or the provider's MCP server.
- A fifth skill, `educational-ad`: a narrator over 3D anatomy stills, a Gemini voice through flow-mcp, Omni clips only where something must move.
- `launch`, the orchestrator, in four phases, each reviewed by Oussama: research in the student's Chrome through Claude in Chrome and an Arabic report; the product brief every skill reads and 7-8 proposals priced in credits; production with 3 hooks per video; `/launch iterate` with Oussama's targets and fixes. Its first real run: «السكر الأمثل», Saudi Arabia, with p1 made as an educational ad with 3 hooks (approved 2026-12-21).
- Every hook opens on a shocking fact or a common wrong belief, true and sourced. When Flow stops, the cause is named from Flow's own words.

Before 1.0 (what the beta tests):
- The first Windows student test (step 8): setup from zero on a student's PC, one ad per skill at 360p, launch from a photo to an educational ad with 3 hooks, and `/launch iterate` on test numbers, with a credit cap per skill (320 credits at most).
- The first real ElevenLabs test with a student: the code runs only against ElevenLabs' documented API. Oussama tests with Fish Audio, so a student who chooses ElevenLabs is the first to run it for real.
- The first real educational ad on Windows (the Mac one is done). On Windows, flow-mcp's `flow_assemble` encodes AAC with ffmpeg's default coder, the one that hung on the Windows runner with one voice track (`kit.AAC`): Windows CI runs the real `flow_assemble` on that voice and on a fresh one (`tests/edu_pipeline_test.py`). GitHub deletes that voice on 2026-12-22; after that the test runs on the fresh voice only.
- `/launch iterate` on real Ads Manager numbers: so far it ran on made-up numbers only.
- The first real voice-over through an MCP server (Fish Audio or ElevenLabs). Sign-in needs a browser, so the MCP route is so far tested only with a stand-in for the server.

## Later

- Build Moroccan Darija ad rules from approved Moroccan ads. Until then the pack follows the general rule: write in the target market's dialect, and ask the student if unsure.
