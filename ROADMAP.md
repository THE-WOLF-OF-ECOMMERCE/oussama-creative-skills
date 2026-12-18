# Roadmap

## v1 (0.1.0, 14 Dec 2026): macOS only

The first release ran on a Mac only: Swift renderers built on Apple's AppKit and Vision drew the text overlays, captions and cutouts.

## Next release: Windows and Mac (being prepared)

Done on main:
- The overlays, captions, cards and CTA pills are drawn by `render.py` (headless Chrome) on both systems. The Swift renderers are a Mac fallback only.
- `lift.py` cuts the product out of a plain background on both systems, with Apple Vision as the Mac's fallback.
- creative-setup is a guided checklist on Windows and Mac. `doctor.py`, `save_key.py` and the smoke test run in CI on Windows.
- Students use their own voice provider (Fish Audio or ElevenLabs), linked by API key or the provider's MCP server.
- A fifth skill, `educational-ad`: a narrator over 3D anatomy stills, a Gemini voice through flow-mcp, Omni clips only where something must move.
- `launch`, the orchestrator, in four phases with Oussama's review after each. Phase 1 (intake, research, the report) is on the `launch` branch: research runs in the student's Chrome through Claude in Chrome; studies come from PubMed's programming interface; creative-setup gained item 7, research.

Before the release:
- The first Windows student test (step 8): setup from zero on a student's PC, then one ad per skill at 360p.
- The first real ElevenLabs test with a student: the code runs only against ElevenLabs' documented API. Oussama tests with Fish Audio, so a student who chooses ElevenLabs is the first to run it for real.
- The first real educational ad, on a Mac and on Windows. So far only a 19 s pipeline test ran (0 credits, no music, no Omni clip, no solution or CTA). On Windows, flow-mcp's `flow_assemble` encodes AAC with ffmpeg's default coder, the one that hung on the Windows runner with one voice track (`kit.AAC`): Windows CI now runs the real `flow_assemble` on that voice and on a fresh one (`tests/edu_pipeline_test.py`). GitHub deletes that voice on 2026-12-22; after that the test runs on the fresh voice only.
- launch, phases 2-4: the product brief read by every skill, proposals and a credit budget; production with 3 hooks per video and delivery (a real test with a credit cap); `/launch iterate` on made-up KPIs.
- launch's first full research run in Chrome (Ad Library, Creative Center) on «السكر الأمثل», Saudi Arabia.
- The first real voice-over through an MCP server (Fish Audio or ElevenLabs). Sign-in needs a browser, so the MCP route is so far tested only with a stand-in for the server.

## Later

- Build Moroccan Darija ad rules from approved Moroccan ads. Until then the pack follows the general rule: write in the target market's dialect, and ask the student if unsure.
