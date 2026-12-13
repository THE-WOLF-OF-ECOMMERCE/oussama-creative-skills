# Roadmap

## v1 (now): macOS only

The text overlays, captions and cutouts are drawn by Swift renderers that use Apple's AppKit and Vision, so the pack runs on a Mac only.

## v2: Windows and Linux

- Port the Swift renderers to cross-platform tools (Python and ffmpeg): text overlays and karaoke captions in Thmanyah Sans (right to left), cards, CTA pills, product cutouts and person masks. After the port, remove the macOS check from `shared/edit-kit/build.sh` and the Mac-only notes in the README.

## Later

- Build Moroccan Darija ad rules from approved Moroccan ads. Until then the pack follows the general rule: write in the target market's dialect, and ask the student if unsure.
