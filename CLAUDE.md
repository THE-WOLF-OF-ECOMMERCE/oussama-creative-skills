# oussama-creative-skills: maintainer notes

This file loads only when someone works inside this repo. Students who install the plugin never see it, so every rule a skill needs lives in the plugin. The shared rules are in `plugins/creative-pack/shared/creative-rules.md`, imported here:

@plugins/creative-pack/shared/creative-rules.md

## Maintaining this repo

- **Scope: paid ad creatives only.** That means cloning, short podcast, animation and educational ads. Nothing comes in from Oussama's community tutorial videos: not their skills, their notes, their editing style or branding, and not Oussama's own cloned voice. If a source is about tutorials, thumbnails, community branding or scripts read in Oussama's own voice, don't use it.
- Never use any of Oussama's business account tools in this repo. Test products come only from the pack's references or from Oussama.
- **Every rule comes from real ad work** (approved or rejected ads, ad scripts, ad prompts, ad notes). Don't invent rules. When the ad sources can't support a rule, leave it out and ask Oussama.
- Start every new skill from `templates/SKILL_TEMPLATE.md`. Every SKILL.md reads `${CLAUDE_PLUGIN_ROOT}/shared/creative-rules.md` first.
- Every time a skill is added or changed, update `docs/GUIDE-ar.md` (the student guide, in simple Arabic) and `CHANGELOG.md` in the same commit.
- Before committing anything copied from a personal folder, scan it for keys, tokens, passwords and personal paths. Replace them with environment variables and relative paths, and list every replacement.
- Copy only. Never move, change or delete anything in Oussama's original folders.
- Don't copy third-party skills (HyperFrames or others) into the repo. List them in the README as prerequisites.
- No video or audio files in git. Describe reference results in text instead of committing them.
- Swift binaries are built on each student's Mac by `shared/edit-kit/build.sh`. They are never committed.
- Every script must run on Windows too (most students use it). Start each script with `kit.setup()` (`shared/edit-kit/kit.py`), open every text file with `encoding="utf-8"`, and run commands that print text with `encoding="utf-8", errors="replace"`.
- Before committing code, run `python3 tests/portable_check.py` and `python3 tests/offline_test.py`. CI runs both on Windows on every push to main that changes code (`.github/workflows/windows.yml`); the Mac workflow runs by hand only. A minutes guard skips the job past 600 Windows or 60 macOS minutes a month while the repo is private (public: no limit), and `.github/scripts/fork_check.py` fails the run if a workflow that reads a secret can be started by anything but push, workflow_dispatch or schedule.
- Before pushing, run `claude plugin validate .` and `claude plugin validate ./plugins/creative-pack`.
