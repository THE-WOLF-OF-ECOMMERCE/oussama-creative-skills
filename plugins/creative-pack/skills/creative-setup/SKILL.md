---
name: creative-setup
description: Get a student's Mac ready for the creative pack. Checks every tool, account and key the ad skills need (Command Line Tools, Homebrew, ffmpeg, whisper and its model, Python with the Fish Audio SDK, Node, Chrome, flow-mcp connected and signed in to Google Flow, the Thmanyah font, FISH_API_KEY), fixes what's missing one step at a time with the student's OK, then proves it all works with a tiny test render. Use first, before any other skill in the pack; when a skill's Step 0 check shows ❌; or when the student says "setup", "install", "it doesn't work", "Flow isn't connected", «ما يشتغل», «كيف أركّب».
---

# Creative setup: check the Mac, fix what's missing, prove it works

This is the first thing every student runs. A student who isn't connected to Flow or is missing one tool fails at
the first step of every other skill, so this skill finds every gap, closes it with the student, and ends with a
render that uses every tool.

```
1. CHECK   doctor.sh prints a ✅ / ❌ table with the fix for each ❌
2. FIX     one ❌ at a time, top to bottom: explain, show the exact command, ask, run, check again
3. FLOW    Google account and access → flow-mcp → connected to Claude Code → signed in → flow_status
4. KEYS    Fish Audio key, set in the student's own Terminal: never in the chat
5. PROVE   smoke_test.py: renderers + Arabic overlay + Fish voice + whisper + ffmpeg 9:16 at -14 LUFS
```

**Shared rules first:** read `${CLAUDE_PLUGIN_ROOT}/shared/creative-rules.md` before step 1. For this skill the
parts that matter are the Tools table, the Flow notes and "Files and keys".

## When to use

- A student is new to the pack: run it before their first ad.
- Another skill's Step 0 check printed a ❌: it sends the student here.
- Something stopped working (Flow signed out, a tool missing after a macOS update, a new Mac).
- Not for: making an ad → `cloning` (and the other ad skills).

## Rules for this skill

- **Ask before every command that installs or changes something.** Show the exact command, say in one line what it
  is for, and wait for a yes. Checking (`doctor.sh`, `flow_status`) needs no permission.
- **One missing piece at a time,** in the order `doctor.sh` prints them: later items need earlier ones (Homebrew
  needs the Command Line Tools; whisper, Node and ffmpeg need Homebrew; flow-mcp needs Node). Re-run `doctor.sh`
  after each fix and show the new line.
- **Never ask for a key in the chat, and never print one.** The student types it into their own Terminal (step 4).
  If a student pastes a key into the chat anyway, tell them to delete that key on the service's site and make a new
  one, and don't use the pasted one.
- **Never type a password.** Commands that ask for the Mac password (the Homebrew installer, `sudo`) are run by the
  student in the Terminal app. Give them the command and wait for them to say it finished.
- **Speak the student's language** (their dialect), keep each message short, and give commands in code blocks they
  can copy.
- **Don't open Chrome, Flow or Finder yourself.** The one exception is `npm run login` in step 3, which opens
  flow-mcp's own Chrome window; ask first.
- **Spend no Flow credits.** Checking Flow uses `flow_status`, which is free.

## Process

### 1. Run the check
```bash
bash "${CLAUDE_SKILL_DIR}/scripts/doctor.sh"
```
Copy the table into your reply as it is (in a code block), so the student sees it. Then say how many ❌ there are
and that you will fix them one at a time. If there are none, go to step 3 to confirm Flow with `flow_status`, then
to step 5.

`⚠️` lines never block: offer them at the end. `➖` lines are not needed yet.

### 2. Fix one ❌ at a time

For each ❌, top to bottom: one line on what it is for, the exact fix from the table, ask, run it (or hand it to the
student when it needs their password or a window), then run `doctor.sh` again.

| Check | Fix | Who runs it |
|---|---|---|
| Command Line Tools | `xcode-select --install`: a window opens; the student clicks **Install** and waits 5–15 min | Claude may start it; the student clicks |
| Homebrew | `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`, then the two "Next steps" lines it prints | **The student**, in Terminal (password) |
| Homebrew "not on your PATH" / "window started before it" | the `shellenv` line from the table, then quit and reopen Claude Code | student, then restart |
| ffmpeg · whisper-cli · Node.js | `brew install ffmpeg` · `brew install whisper-cpp` · `brew install node` (one command per ❌) | Claude, after a yes |
| Whisper model | the `curl` line from the table (574 MB, a few minutes) | Claude, after a yes; run it in the background and tell the student it's downloading |
| Fish Audio SDK | `python3 -m pip install --user fish-audio-sdk` (the table adds `--break-system-packages` when python3 is Homebrew's) | Claude, after a yes |
| Google Chrome | `brew install --cask google-chrome`, or the student downloads it from google.com/chrome | either |
| flow-mcp, Flow in Claude Code, Flow sign-in | step 3 | |
| Thmanyah Sans font | the student downloads it free from https://font.thmanyah.com/ (the official site; its licence allows commercial use), double-clicks each `.otf` and clicks **Install** | **the student** |
| FISH_API_KEY | step 4 | **the student** |
| Edit-kit tools (⚠️) | `bash "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/build.sh"` (about a minute) | Claude, after a yes |
| GitHub (⚠️) | `brew install gh`, `gh auth login`, `gh auth setup-git`: needed only for pack updates | the student (it opens a browser to sign in) |

Some fixes only take effect in a new window (Homebrew's PATH, a new key, a new MCP server). When the table says
"quit Claude Code (and VS Code) completely and open it again", tell the student to do exactly that and to run
`/creative-pack:creative-setup` again afterwards: the check picks up where they left off.

If a command fails, show the last lines of its output, explain them simply, and try the obvious fix once. If it
still fails, stop and tell the student to send the output to Oussama.

### 3. Flow: account, access, connection

Go through these in order, skipping what the check shows is already done.

**a. Account and access.** Ask the student:
- Do you have a Google account (a Gmail) for Flow? Flow needs the user to be **18 or older** and in a **supported
  country**. Morocco, Saudi Arabia, the UAE, Kuwait, Qatar, Oman, Bahrain, Egypt, Algeria and Tunisia are all on
  Google's list (support.google.com/flow/answer/16353544). A VPN does not unlock Flow in other countries.
- Cost, from Google's Flow help: every account gets **50 free credits a day** (they don't carry over); a Google AI
  plan adds more each month (Plus 200, Pro 1,000). Images are free; an Omni Flash clip at 360p costs about one credit
  per second, so about 6 for the clips the pack makes. Without a plan, video can be unavailable at peak hours
  (about 2–5 PM UTC). Prices change: the student checks Google's own pages before buying anything.
- If they have never used Flow: ask them to open https://labs.google/flow in their own browser, sign in, and say
  whether it lets them in. If it says Flow isn't available, setup can't go further for Flow: tell them to send that
  message to Oussama.

**b. Install flow-mcp** (the free tool that drives Flow for Claude). Ask, then run:
```bash
cd ~ && git clone https://github.com/GTAI-1/flow-mcp.git && cd flow-mcp && npm install && npm run build
```
It goes in the home folder, not Desktop, Documents or Downloads: macOS protects those folders and can refuse to
start the tool from there.

**c. Connect it to Claude Code.** Ask, then run:
```bash
claude mcp add flow -s user -- node "$HOME/flow-mcp/dist/index.js"
```
Then the student quits Claude Code (and VS Code) completely, reopens it, and runs `/creative-pack:creative-setup`
again. New tools only load when Claude Code starts.

**d. Sign in, once.** Ask, then run:
```bash
cd ~/flow-mcp && npm run login
```
A separate Chrome window opens (flow-mcp's own, not the student's everyday Chrome). The student signs in to Google
there, opens or creates a Flow project, and leaves the window open. The tool never sees their password.

**e. Confirm.** Call the `flow_status` tool (free). Tell the student what it reports: signed in or not, the plan, the
credits left. Signed out → back to d. If Flow shows "We noticed some unusual activity", that is Google's bot check:
stop, tell the student, and try again later. Never work around it.

### 4. Fish Audio key

The voice skills read the key from the `FISH_API_KEY` environment variable only. The key never goes into the chat, a
file in the project, or a script.

1. The student signs in at https://fish.audio, opens **API Keys** (https://fish.audio/app/api-keys) and creates a
   key. It is shown only once: they copy it.
2. In the **Terminal app** (not in Claude Code's chat), they run this line and paste the key when it asks. Nothing
   shows while they paste; that is normal.
   ```bash
   read -s "k?Fish Audio key: " && echo "export FISH_API_KEY='$k'" >> ~/.zshrc && unset k && echo saved
   ```
3. They quit Claude Code (and VS Code) completely, reopen it, and run `/creative-pack:creative-setup` again. The
   check now shows `FISH_API_KEY  set (hidden)`.

The voice model the pack uses is Fish Audio's free one, so the test and the ads spend no Fish credit. If the
smoke test says the model was refused, tell the student to send the message to Oussama: Fish may have renamed its
free model.

### 4b. Gemini key (optional)

Fish Audio is the pack's voice source and stays the default. A Gemini key adds Google's 30 prebuilt voices as an
option in the animation skill (the sugar stories used three of them). Ask whether the student wants them; if not, skip
this step: the check shows `➖ GEMINI_API_KEY`, which never blocks.

1. The student opens https://aistudio.google.com/apikey, signs in with Google and clicks **Create API key**, then
   copies the whole key.
2. In the **Terminal app** (never in the chat):
   ```bash
   read -s "k?Gemini key: " && echo "export GEMINI_API_KEY='$k'" >> ~/.zshrc && unset k && echo saved
   ```
3. They quit Claude Code (and VS Code) completely and reopen it. The check now shows `GEMINI_API_KEY  set (hidden)`.

Google may limit how many lines a free key makes in a day. When Gemini says its quota is used up, wait, or pick a
Fish voice.

### 5. Prove it works

When the check shows no ❌, ask, then run the smoke test in the student's project folder:
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/smoke_test.py"
```
It builds the renderers, draws an Arabic pill in Thmanyah Sans, speaks one line with Fish Audio, checks it with
whisper, composes a 4-second 1080×1920 clip with ffmpeg at −14 LUFS, and checks the result. About 10–60 seconds
(the first run compiles the renderers). It spends no Flow credits.

Result on disk: `setup-test/out/smoke-test.mp4`. Give the student the path; they can delete `setup-test/` afterwards.

A ❌ in the test names the step and the fix. Fix it, then run the test again.

### 6. Done

Tell the student, in a few lines: what was installed, that Flow is connected (the plan and credits from
`flow_status`), where the test video is, and that every skill in the pack starts with the same check, so if
something breaks later, the skill sends them back here.

## Output

- A Mac where `doctor.sh` shows no ❌ and `flow_status` shows a signed-in session.
- `setup-test/out/smoke-test.mp4`: a 4-second 9:16 test clip with an Arabic pill and a Fish Audio voice line.
- A short message to the student: what changed, the Flow plan and credits, the test video's path.

## Quality checklist

- [ ] `doctor.sh` run last shows `0 ❌`
- [ ] `flow_status` says signed in, with the plan and credits read back to the student
- [ ] The smoke test printed PASS
- [ ] No key appeared in the chat, a file or a command you ran; no password was typed by you
- [ ] Every install command was shown and approved before it ran

## Gotchas

- **The Thmanyah font fails silently.** Without it the renderers fall back to the system font and nothing errors, so
  only the check notices. Don't skip that line.
- **On a Mac without the Command Line Tools, `python3`, `git` and `swiftc` in /usr/bin are placeholders** that open
  Apple's install window when run. Install the tools first; don't run those commands to "test" them.
- **Homebrew's python3** refuses plain `pip install`. The check spots it and gives the `--user
  --break-system-packages` form, which installs into the student's own folder only.
- **A new key or tool "doesn't work" right after setup** because the open window started before it. Quit Claude Code
  and VS Code completely and reopen.
- **flow-mcp inside Desktop, Documents or Downloads** can be blocked by macOS privacy protection. Keep it in `~/flow-mcp`.
- **A clip times out:** If the [flow-mcp PR](https://github.com/GTAI-1/flow-mcp/pull/61) isn't merged yet, clips that share a title may time out; flowq.py recovers them with no extra credits.
  <!-- Maintainers: remove this line once GTAI-1/flow-mcp#61 is merged. -->
- **Paths:** the check also honours `FLOW_MCP_DIR` (flow-mcp somewhere else), `WHISPER_MODEL` (the model somewhere
  else) and `CREATIVE_PACK_BIN` (where the renderers are built).
