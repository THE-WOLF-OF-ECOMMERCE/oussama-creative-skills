---
name: creative-setup
description: The first thing a student does after installing the pack - a guided setup checklist in simple Arabic, on Windows or a Mac. It lists everything the ad skills need (the apps, flow-mcp, the Flow sign-in, the editing tools, the fonts, the student's own voice provider and key, and the launch skill's research tools: a spy tool and Claude in Chrome), then goes through it one item at a time - explains it, asks before every install, checks it worked, ticks it off - and ends with a test video. Use first, before any other skill in the pack; when a skill's Step 0 check shows ❌; or when the student says "setup", "install", "it doesn't work", "Flow isn't connected", «ما يشتغل», «كيف أركّب», «التثبيت», «الإعداد».
---

# Creative setup: a guided checklist, one item at a time

A student who isn't connected to Flow, or is missing one tool, fails at the first step of every other skill. This
skill is step 1 of the pack: it shows the student the whole checklist, closes every gap with them, and ends with a
test video that uses every tool. It works the same on Windows and on a Mac; only the install commands differ.

```
0. PYTHON     the setup scripts need it: check it before anything else
1. LIST       the opening message: the full checklist, in simple Arabic, with ✅ / ⬜ from doctor.py
2. ITEMS      one item at a time: what it is and why → ask → install → doctor.py --step N → ✅ → the list again
3. TEST       smoke_test.py → «اكتمل التجهيز ✅» and the skill to start with
```

**Shared rules first:** read `${CLAUDE_PLUGIN_ROOT}/shared/creative-rules.md` before step 1. For this skill the
parts that matter are the Tools table, the Flow notes and "Files and keys".

## When to use

- A student has just installed the pack: run it before their first ad.
- Another skill's Step 0 check printed a ❌: it sends the student here.
- Something stopped working (Flow signed out, a tool missing after an update, a new computer).
- Not for: making an ad → `cloning`, `short-podcast`, `animation`, `educational-ad`, or `launch` from one product photo.

## Rules for this skill

- **Talk to the student in simple Arabic,** short messages, no jargon. Tool names stay in English (ffmpeg, Node.js).
  Commands go in code blocks. Everything you say to the student in this skill is Arabic; the messages below are the
  wording to use.
- **Ask before every install,** one command at a time: say in one line what it installs and why, show the exact
  command, wait for a yes. Checking (`doctor.py`, `flow_status`, `fetch.py status`) needs no permission.
- **One item at a time,** in the checklist's order: later items need earlier ones (flow-mcp needs Node and Git; the
  overlay renderer needs Node and Chrome). After each item run `doctor.py --step N`, and tick it off only when it
  shows no ❌.
- **Keys go through `save_key.py` only.** It opens a small window with a hidden field on the student's screen; the
  key goes from there to the student's computer and nowhere else. Never ask for a key in the chat, never put one in a
  command, never print one. If a student pastes a key into the chat anyway, tell them to delete that key on the
  provider's site and make a new one, and don't use the pasted one.
- **Never type a password.** The Mac password (Homebrew's installer, `sudo`) is typed by the student in the Terminal
  app. On Windows, an install may show a Windows "Do you want to allow this app to make changes?" window: the student
  clicks **Yes**.
- **Restart when the table says so.** A new tool's path, a new key or a new MCP server only reaches Claude Code when
  it starts again: the student quits Claude Code (and VS Code) completely, opens it again and types
  `/creative-pack:creative-setup`; the checklist picks up where it stopped.
- **Don't open Chrome, Flow or Finder yourself.** The one exception is `npm run login` (item 3), which opens
  flow-mcp's own Chrome window; ask first.
- **Spend no Flow credits.** `flow_status` is free; the test video uses no Flow.

## Process

### 0. Python first

The checklist itself runs in Python, so check it before anything else, without running anything that installs.

- **Mac:** `xcode-select -p`. If it fails, the Command Line Tools are missing, and `python3` is only Apple's
  placeholder that opens an install window. Explain (simple Arabic: «أدوات المطوّر من Apple: فيها Python وGit»), ask,
  then `xcode-select --install`: a window opens, the student clicks **Install** and waits 5–15 minutes.
- **Windows:** `python3 --version`. If it prints nothing, an error, or "Microsoft Store", install Python's own
  install manager (it gives the `python3` command every skill uses; the Store's Python doesn't):
  ```bash
  winget install -e --id Python.PythonInstallManager --accept-package-agreements --accept-source-agreements
  ```
  then `py install 3.13`, then the student restarts Claude Code. No `winget`? The student installs **App Installer**
  from the Microsoft Store (https://apps.microsoft.com/detail/9NBLGGH4NNS1) first.

### 1. The opening message: the whole checklist

Run the check, then open with the full list. Mark each item ✅ when `doctor.py` shows no ❌ in its step, ⬜ otherwise.

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/doctor.py"
```

Say (fill in the marks; leave out item 6's note if the student wants voices, and item 7's if they'll use launch):

> لإكمال تجهيز المهارات نحتاج 8 أشياء. سنمرّ عليها واحدًا واحدًا، وأسألك قبل أي تثبيت:
>
> ⬜ 1) **البرامج الأساسية:** Python وGit وNode.js وGoogle Chrome
> ⬜ 2) **flow-mcp:** الأداة التي تجعل Claude يشغّل Google Flow ويصنع المقاطع
> ⬜ 3) **تسجيل الدخول في Flow** بحساب Google
> ⬜ 4) **أدوات المونتاج:** ffmpeg (المونتاج)، whisper (يتأكد من كل كلمة في الصوت)، وأداة رسم النصوص العربية
> ⬜ 5) **الخطوط:** خط ثمانية (Thmanyah Sans) للنصوص العربية، وخط الإيموجي على Windows
> ⬜ 6) **مزوّد الصوت:** Fish Audio أو ElevenLabs، بحسابك أنت، بمفتاح أو بربط MCP (لا تحتاجه إذا ستصنع إعلانات «بودكاست قصير» فقط)
> ⬜ 7) **البحث:** إضافة Claude in Chrome (تقرأ إعلانات المنافسين في متصفحك)، وأداة تجسس إذا عندك (لمهارة launch فقط)
> ⬜ 8) **التفعيل:** فيديو تجربة قصير يثبت أن كل شيء يعمل
>
> نبدأ بالرقم X.

Don't paste doctor's table to the student: it is for you. Show them only the line of an item when it fails, in
simple words.

### 2. One item at a time

For each item that isn't ✅, in order:

1. **Explain** in one or two simple Arabic lines what it is and why the ads need it (the wording is under each item
   below).
2. **Ask** before each install command, with the command in a code block.
3. **Run** it (or hand it to the student when it needs their password, a window, or their own account).
4. **Check:** `python3 "${CLAUDE_SKILL_DIR}/scripts/doctor.py" --step N`. A ❌ left: fix it (its `fix:` line),
   or restart if it says so.
5. **Tick it off** and show the list again with the new ✅, then go to the next item.

If a command fails, show its last lines, explain them simply, and try the obvious fix once. If it still fails, stop
and tell the student to send the message to Oussama.

#### Item 1. The apps · البرامج الأساسية
> «هذه برامج مجانية تحتاجها كل المهارات: Python يشغّل أدوات الحزمة، وGit ينزّل flow-mcp، وNode.js يشغّل flow-mcp
> ورسم النصوص، وGoogle Chrome هو المتصفح الذي يفتح فيه Flow.»

| | Mac | Windows |
|---|---|---|
| Base | Command Line Tools (step 0), then Homebrew: the student runs `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"` in the **Terminal app** (it asks for the Mac password), then the two "Next steps" lines it prints, then restarts Claude Code | winget (step 0) |
| Python | comes with the Command Line Tools | step 0 |
| Git | comes with the Command Line Tools | comes with Claude Code; else `winget install -e --id Git.Git` |
| Node.js 22+ | `brew install node` | `winget install -e --id OpenJS.NodeJS.LTS` |
| Google Chrome | `brew install --cask google-chrome` | `winget install -e --id Google.Chrome` |
| GitHub (⚠️, for updates) | `brew install gh`, then `gh auth login` and `gh auth setup-git` (the student signs in in the browser) | `winget install -e --id GitHub.cli`, then the same |

On Windows add `--accept-package-agreements --accept-source-agreements` to every winget line (doctor prints them
that way), and restart Claude Code after Node.js or Git.

#### Item 2. flow-mcp · الأداة التي تشغّل Flow
> «flow-mcp أداة مجانية تجعل Claude يستعمل Google Flow نيابة عنك: يرسل الطلبات وينزّل المقاطع. نثبّتها مرة واحدة.»

**a. Account and access.** Ask the student:
- Do you have a Google account (a Gmail) for Flow? Flow needs the user to be **18 or older** and in a **supported
  country**. Morocco, Saudi Arabia, the UAE, Kuwait, Qatar, Oman, Bahrain, Egypt, Algeria and Tunisia are all on
  Google's list (support.google.com/flow/answer/16353544). A VPN does not unlock Flow in other countries.
- Cost, from Google's Flow help: every account gets **50 free credits a day** (they don't carry over); a Google AI
  plan adds more each month (Plus 200, Pro 1,000). Images cost no credits, but a free plan caps how many it makes: on
  2026-12-21 a free account stopped making images in the middle of a batch. An Omni Flash clip at 360p costs about one
  credit per second, so about 6 for the clips the pack makes. Without a plan, video can be unavailable at peak hours
  (about 2–5 PM UTC). Prices change: the student checks Google's own pages before buying anything.
- Never used Flow? They open https://labs.google/flow in their own browser and sign in. If it says Flow isn't
  available, setup can't go further for Flow: they send that message to Oussama.

**b. Install it** in the home folder (not Desktop, Documents, Downloads or a OneDrive folder: macOS protects the first
three, and OneDrive moves files). Ask, then run:
```bash
cd ~ && git clone https://github.com/GTAI-1/flow-mcp.git && cd flow-mcp && npm install && npm run build
```

**c. Connect it to Claude Code** with the exact line doctor prints in "Flow in Claude Code" (it has the right path
for this computer), for example on a Mac:
```bash
claude mcp add flow -s user -- node "$HOME/flow-mcp/dist/index.js"
```
Then the student restarts Claude Code and types `/creative-pack:creative-setup` again.

#### Item 3. The Flow sign-in · تسجيل الدخول في Flow
> «الآن تفتح نافذة Chrome خاصة بـ flow-mcp. سجّل فيها الدخول بحساب Google، وافتح مشروعًا في Flow، واترك النافذة
> مفتوحة. الأداة لا ترى كلمة السر أبدًا.»

Ask, then run `cd ~/flow-mcp && npm run login`. When the student says they're in, call `flow_status` (free) and tell
them what it reports: signed in or not, the plan, the credits left. Signed out → run the login again.

**Check the plan before any batch.** `plan` is Flow's own label; empty means Flow shows none: ask the student, free or
a Google AI plan (Plus, Pro, Ultra)? Then say what the balance covers, at 360p with 6 s clips (each skill's real runs,
launch's `references/proposals.md`): an educational ad about 30 credits, cloning about 48, an animation about 60, a
short podcast about 126, each with its 3 hooks on top. Warn when the balance won't cover the first video of the format
they'll start with, and on a free plan say that a batch can stop half-way when the free images or the day's credits
run out:
> «رصيدك في Flow الآن <N> كريدت (<الخطة>). هذا يكفي لـ<كم> فيديو من نوع <النوع>. الخطة المجانية ممكن توقف في نص الدفعة
> إذا خلصت الصور المجانية أو كريدت اليوم.»

If Flow stops later, the shared rules' "When Flow stops" table names the cause from Flow's own words; never switch
the student's Flow account yourself. doctor's "Flow's Chrome: VPN or ad blocker" ⚠️ is a bot-check risk (Oussama,
2026-12-21): a VPN changes where Google sees Flow's traffic come from, an ad blocker changes the page. Before any
batch, tell the student and walk them through removing each one:
> «في نافذة Chrome اللي سجّلت فيها دخول Flow فيه إضافة <الاسم>. الـVPN ومانع الإعلانات ممكن يخلّون Google يوقف Flow
> بفحص الروبوتات. احذفها من هالنافذة بس: اكتب chrome://extensions في شريط العنوان واضغط Enter، وعند كل وحدة اضغط
> Remove (إزالة) ثم Remove مرة ثانية. Chrome حقك العادي ما يتغيّر.»
Then run doctor again. Its "Flow's Chrome extensions" ⚠️ lists the others: Google's message says any extension that
changes the page can cause it, so the student removes the ones Flow doesn't need the same way.

#### Item 4. The editing tools · أدوات المونتاج
> «ffmpeg يركّب الفيديو والصوت. whisper يسمع كل جملة ويتأكد أن الصوت قال الكلمات الصحيحة، ويحتاج ملفًا كبيرًا
> (574 ميغا) ننزّله مرة واحدة. وأداة الرسم ترسم النصوص العربية فوق الفيديو.»

| | Mac | Windows |
|---|---|---|
| ffmpeg | `brew install ffmpeg` | `winget install -e --id Gyan.FFmpeg` |
| whisper-cli | `brew install whisper-cpp` | `python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/fetch.py" whisper` (whisper.cpp's own build, pinned, into the pack's folder) |
| Whisper model | `python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/fetch.py" model` | the same |
| Overlay renderer | `python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/render.py" setup` | the same |
| Mac cutout tools (⚠️) | `bash "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/build.sh"` (about a minute) | not needed |

Run the model download in the background and tell the student it is downloading; it resumes if it stops. On Windows,
if whisper-cli "won't start: Microsoft's Visual C++ runtime is missing":
`winget install -e --id Microsoft.VCRedist.2015+.x64`.

#### Item 5. The fonts · الخطوط
> «النصوص في الإعلانات بخط ثمانية. الخط مجاني ويسمح بالإعلانات، لكن رخصته تمنع أن نرسله نحن، فتنزّله أنت من
> موقعه الرسمي.»

The student downloads Thmanyah Sans from https://font.thmanyah.com/ (the site asks for an email), unzips it, and
installs every `.otf` file (the Regular one is a must): on a Mac double-click each and click **Install**; on Windows
right-click each and choose **Install**. The renderer stops if the font is missing: it never draws in another
font.

Windows only, the emoji (ask, then run):
```bash
python3 "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/fetch.py" emoji
```
> «وهذا خط الإيموجي من Google (Noto)، حتى تظهر الإيموجي في الإعلانات بشكل جميل وواحد على كل الأجهزة. مجاني ورخصته
> تسمح بذلك، ونحفظ نص رخصته بجانبه.»

The Mac keeps Apple's emoji.

#### Item 6. The voice provider · مزوّد الصوت
First ask which ads the student will make. **Only short-podcast?** It needs no voice provider (Flow makes the voice
inside each clip): mark item 6 «لا تحتاجه الآن» and go to item 7. **Only educational-ad?** Its narrator is a Gemini
voice that flow-mcp speaks: it needs the free Gemini key (end of this item), not Fish Audio or ElevenLabs. Cloning or
animation need a provider.

> «الصوت يأتي من حسابك أنت عند واحد من مزوّدين، تختار أنت:
> - **Fish Audio:** يستنسخ صوت صانع المحتوى، وفيه أصوات عربية كثيرة.
> - **ElevenLabs:** نفس الشيء، أصوات وجودة ممتازة.»

Then the terms, firmly, before anything is linked (checked on the providers' own pages, 2026-12-15; prices change,
so the student checks the pricing page before paying). Don't soften this and don't skip it:

> **مهم: الإعلانات تحتاج حسابًا مدفوعًا عند المزوّد، مع Fish Audio ومع ElevenLabs.**
> - **Fish Audio:** تحتاج اشتراكًا مدفوعًا أو رصيد API تشحنه بنفسك. شروط Fish Audio تسمح بالاستخدام التجاري
>   (والإعلانات تجارية) للمستخدمين المدفوعين فقط، وما تصنعه بالخطة المجانية للاستخدام الشخصي فقط. الحزمة تصنع صوت
>   الإعلانات بالموديل المدفوع s3-pro، وتكلفته قليلة (أقل من دولار للإعلان عادة، حتى مع إعادة الجمل). الموديل المجاني
>   نستخدمه فقط في فيديو التجربة، وليس في إعلان أبدًا. الأسعار: https://fish.audio/pricing
> - **ElevenLabs:** الخطة المجانية لغير التجاري فقط، ولا تستنسخ الأصوات. الإعلانات تحتاج خطة **Starter أو أعلى**
>   (فيها الرخصة التجارية واستنساخ الصوت). الأسعار: https://elevenlabs.io/pricing
> - في الحالتين: استنساخ صوت شخص يحتاج إذنه، وأنت مسؤول عن هذا الإذن.

Then the two ways to link the account. Recommend the key: the scripts make every line themselves, and it is the way
the pack was tested with real ads. The MCP way needs no key, but Claude makes each line with the provider's tools, one
by one, which is slower.

> «تربط حسابك بطريقة من اثنتين:
> 1. **مفتاح API (ننصح بها):** تنسخ المفتاح من موقع المزوّد وتلصقه في نافذة صغيرة مخفية. السكربتات تصنع الصوت بنفسها.
> 2. **ربط MCP، بدون مفتاح:** تسجّل الدخول بحسابك في المتصفح، وأنا أصنع الصوت بأدوات المزوّد جملة جملة.»

**Way 1, the API key:**
1. They make a key on the provider's site: Fish Audio → https://fish.audio/app/api-keys; ElevenLabs →
   elevenlabs.io → Developers → API Keys (give it Text to Speech, Voices: write, and User: read). The key shows once:
   they copy it.
2. Ask, then run (a small window opens on their screen with a hidden field; they paste the key there and press
   **Save**):
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/save_key.py" fish          # or: elevenlabs
   ```
   > «ستفتح نافذة صغيرة: الصق المفتاح فيها واضغط Save. لا تلصقه هنا في المحادثة.»

   It tries the key with the provider (free), saves it only if it works, and sets the pack to use that provider.
   No window (an SSH session)? The student runs the same line in their own terminal: it asks there, hidden.
3. Fish Audio only, its SDK (ask first): `python3 -m pip install --user fish-audio-sdk` (doctor adds
   `--break-system-packages` when the Mac's python3 is Homebrew's).
4. The student restarts Claude Code. `doctor.py --step 6` then shows the provider and the plan: for Fish Audio the
   plan and the API credit, for ElevenLabs the plan and the characters left. A ⚠️ on the plan means the account
   can't make ads yet: say so plainly (the terms above), and that the test video still works.

**Way 2, the MCP server (no key):** Fish Audio and ElevenLabs each host an MCP server; the student signs in with
their own account in the browser, and Claude Code keeps that sign-in.
1. Ask, then run (it adds the provider's server to Claude Code for all the student's projects, and picks the
   provider; no key is typed or saved):
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/save_key.py" mcp fish      # or: mcp elevenlabs
   ```
2. The student restarts Claude Code, types `/mcp`, chooses **fish-audio** (or **elevenlabs**), then
   **Authenticate**, and signs in in the browser (Fish asks which team to use: their own).
   > «اكتب /mcp واختر fish-audio ثم Authenticate، وسجّل الدخول بحسابك في المتصفح.»
3. `doctor.py --step 6` shows «through MCP: signed in». Then call the server's balance tool (Fish:
   `get_credit_balance`) and tell the student their plan. A free plan: repeat the terms above, plainly.
4. How the skills use it: a voice script that would make lines lists them in `voice-jobs.json` and stops with exit 4.
   You make each line with the server's speech tool, save it with `voice.py save`, and run the script again (the
   shared rules, "Voices through an MCP server").

Both linked? A key is used before MCP. Both keys saved? The last one saved is used; `save_key.py use fish` (or
`elevenlabs`) switches.
Google's Gemini voices, with a free key from https://aistudio.google.com/apikey and `save_key.py gemini`: needed for
educational-ad (its narrator), an optional extra for animation. Offer it, never push it, unless the student will make
educational ads.

#### Item 7. Research · البحث
Only the `launch` skill needs it: it researches competitors' ads before making any. A student who won't use launch:
mark item 7 «لا تحتاجه الآن» and go to the test.

First the one question, asked once and saved:
> «عندك أداة تجسس على الإعلانات، مثل Minea أو WinningHunter؟»

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/launch/scripts/research.py" spy minea       # or: winninghunter, another name, none
```
With a tool, the student signs in to it once in their own Chrome; research opens it there. Without one (`none`),
research uses Meta Ad Library and TikTok Creative Center only, which is enough.

Then Claude in Chrome, the browser extension research runs through:
> «البحث عن إعلانات المنافسين يصير في متصفح Chrome حقك، عن طريق إضافة Claude in Chrome: تفتح مكتبة إعلانات ميتا
> وTikTok Creative Center (وأداة التجسس إذا عندك) بحساباتك أنت، وتشوف كل شيء يصير قدامك.»

1. The student installs the extension in Chrome (or Edge): https://chromewebstore.google.com/detail/fcoeoabgfenejglbffodgkkbkcdhcgfn
2. It works only when Claude Code is signed in with a Claude plan (`/login`), not with an API key. Not under WSL.
3. In Claude Code the student types `/chrome` and turns it on (VS Code: "Enabled by default"), then starts a new
   conversation: the Chrome tools come with a new session.
4. TikTok Creative Center shows only 4 ads to a visitor: the student signs in to TikTok For Business
   (ads.tiktok.com) in the same Chrome. Meta Ad Library needs no sign-in.

`doctor.py --step 7` shows the spy tool and whether the extension is in Chrome. Whether it is connected only the
session can tell: `/chrome` shows it.

### 3. The test, and done

When the check shows no ❌, ask, then run the test in the student's project folder (add `--no-voice` if they skipped
item 6):
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/smoke_test.py"
```
It draws an Arabic pill in Thmanyah Sans, speaks one line with the student's voice provider (Fish's free model: a
test, not an ad) or a test tone, checks it with whisper, builds a 4-second 1080×1920 video at −14 LUFS and checks the
result. 10–60 seconds, no Flow credits. A ❌ names the step and the fix: fix it and run the test again. Linked through
MCP, the test stops with exit 4 and the one line to make: make it with the server's speech tool (the free model if the
tool takes a model), save it with the `voice.py save` line it prints, and run the test again.

Then close with the whole list ticked and one recommendation:

> ✅ 1) البرامج الأساسية · ✅ 2) flow-mcp · ✅ 3) Flow · ✅ 4) أدوات المونتاج · ✅ 5) الخطوط · ✅ 6) الصوت · ✅ 7) البحث · ✅ 8) التفعيل
>
> **اكتمل التجهيز ✅** فيديو التجربة هنا: `setup-test/out/smoke-test.mp4` (تقدر تحذف مجلد setup-test بعدها).
> في Flow عندك الآن N كريدت (خطة …).
> **ابدأ بـ** /creative-pack:<skill>

Pick the skill from what the student said they want: a creator's video they have permission to clone → `cloning`;
an expert explaining the product → `short-podcast` (also the one to start with when they have no voice key); a 3D
story → `animation`; a narrator explaining the problem over 3D anatomy → `educational-ad`; one product photo and the
whole job, research first → `launch`. Not sure → `short-podcast`.

## Output

- A computer where `doctor.py` shows no ❌ and `flow_status` shows a signed-in session.
- `setup-test/out/smoke-test.mp4`: a 4-second 9:16 test video with an Arabic pill and a voice line (or a test tone).
- The closing message: the ticked list, the Flow credits, the test video's path, the skill to start with.

## Quality checklist

- [ ] The opening message listed all 8 items before anything was installed
- [ ] Every install was explained, shown and approved before it ran; each item was checked with `doctor.py --step N`
- [ ] `doctor.py` run last shows `0 ❌`; `flow_status` says signed in, with the plan and credits read back
- [ ] The smoke test printed PASS
- [ ] Keys went through `save_key.py` only: no key in the chat, a file, a command you ran or your output
- [ ] The voice provider's terms were stated firmly (ads need a paid plan, Fish and ElevenLabs alike) before the
      account was linked, by key or MCP
- [ ] The closing message has «اكتمل التجهيز ✅» and one skill to start with

## Gotchas

- **The Thmanyah font:** the renderer refuses to draw without it (it never falls back to another font), and it
  needs the Regular file: bold text is drawn from it.
- **On a Mac without the Command Line Tools, `python3`, `git` and `swiftc` in /usr/bin are placeholders** that open
  Apple's install window when run. Install the tools first; don't run those commands to "test" them.
- **Homebrew's python3** refuses plain `pip install`. doctor gives the `--user --break-system-packages` form, which
  installs into the student's own folder only.
- **Windows: `python3` opens the Microsoft Store** when only the Store's stub is there. Python's install manager
  (step 0) gives the real command.
- **A new key or tool "doesn't work" right after setup** because the open window started before it. Quit Claude Code
  and VS Code completely and reopen. On Windows, a key saved by `save_key.py` is in the student's own environment
  variables: apps opened after it see it, apps already open don't.
- **MCP voices:** Fish Audio's audio links are permanent and open to anyone who has the link: never post them;
  `voice.py save` keeps the file and that's all the pack needs. ElevenLabs' links expire after about 2 hours: save
  each line as soon as it's made. Sign-in lives in Claude Code: a student who signs out in /mcp must sign in again.
- **Windows: OneDrive.** Keep flow-mcp and the ad project folders outside OneDrive (it moves and locks files). A video
  open in a player can't be overwritten: close it before a re-render.
- **flow-mcp inside Desktop, Documents or Downloads** can be blocked by macOS privacy protection. Keep it in `~/flow-mcp`.
- **A clip times out:** If the [flow-mcp PR](https://github.com/GTAI-1/flow-mcp/pull/61) isn't merged yet, clips that share a title may time out; flowq.py recovers them with no extra credits.
  <!-- Maintainers: remove this line once GTAI-1/flow-mcp#61 is merged. -->
- **Paths:** the check also honours `FLOW_MCP_DIR` (flow-mcp somewhere else), `FLOW_MCP_HOME`, `WHISPER_MODEL` (the
  model somewhere else) and `CREATIVE_PACK_BIN` (where the Mac's Swift tools are built).
