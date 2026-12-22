# oussama-creative-skills

Claude Code skills that make short video ads for e-commerce (COD) products: TikTok and Meta ads, vertical 9:16, with voices and on-screen text in your market's dialect.

> **Windows 10/11 and macOS.** Windows support is new: tell Oussama about anything that doesn't work. Linux isn't supported.
>
> **For enrolled students only.** These skills are licensed for your personal use. Don't share, resell or redistribute them: see [LICENSE](LICENSE).

You describe what you want in your own words ("clone this creative for my product", "dir liya short podcast l had l-produit"). Claude asks for what's missing, makes the video on your computer, and checks it before giving it to you.

## What's inside

One plugin, **creative-pack**, with these skills:

| Skill | What it does |
|---|---|
| `creative-setup` | **Run this first.** A guided checklist in simple Arabic: it lists everything the ad skills need, installs what's missing one item at a time with your OK, connects Google Flow, links your voice provider, sets up research for `launch` (your spy tool, if any, and Claude in Chrome), and ends with a short test video. Windows and Mac. |
| `launch` | **From one product photo.** It asks 5 questions (including the most one order may cost), researches your GCC market first (Meta Ad Library and TikTok Creative Center, in your own Chrome through Claude in Chrome, plus your spy tool), then the bigger markets (US, UK, EU), finds real PubMed studies for the ingredients (with an image of each abstract), saves competitor footage with their logos removed and the clip transformed, and writes an Arabic report you approve before anything is made. Then the product brief every skill reads, 7-8 ad proposals priced in Flow credits (each with 3 hooks on sourced facts), production with the pack's skills (3 videos per idea, one per hook), and `/launch iterate`: your Ads Manager numbers per hook → the winner, its weak step and Oussama's fix → the next creatives, priced. |
| `cloning` | Takes a creator's video you paid for, keeps their hook and problem, then continues in **their cloned voice** (from your own Fish Audio or ElevenLabs account) with your product's solution over product shots. |
| `short-podcast` | A 40–60 s podcast-style ad: one AI expert avatar (yours, AI-made or consented) teaches the viewer about their problem and the ingredients that help, then recommends your product with your real proof. Clips come from Google Flow; no voice key needed. |
| `animation` | A 35–60 s 3D animated story ad that teaches: a character tells their own story in the first person (the problem, what they tried, what the problem really is, the product shown in use, life after), with real studies for the ingredients (a sources list goes with the video), a voice the student picks (Fish Audio or ElevenLabs, or optionally Gemini), sound effects and music. Clips come from Google Flow. |
| `educational-ad` | A 45–75 s educational ad: a confident narrator, in your market's dialect, explains the hidden cause of the viewer's problem over 3D anatomy renders, then shows your product as the mechanism that answers it, over a light music bed. No avatar and no face talking; hard cuts and short black-on-white captions, as the winning ads do. Free Flow stills given a slow camera move, Omni clips only where something must move; the narrator is a Gemini voice (a free key, no Fish Audio or ElevenLabs needed). |

## 1. Install the pack, then run `/creative-pack:creative-setup`

Four short steps. After step d, Claude does the rest of the setup with you.

**a. Claude Code.** Install it and sign in (it needs a paid Claude plan): https://claude.com/claude-code

**b. Let your computer download this private pack.** Accept the GitHub invitation to this repo (check your email). Then:

*On Windows*, open **Windows Terminal** (or PowerShell) and run these one at a time. If Windows asks "Do you want to allow this app to make changes?", click **Yes**.

```powershell
winget install -e --id Git.Git
winget install -e --id GitHub.cli
```

Close the window, open a new one, and run:

```powershell
gh auth login
gh auth setup-git
```

*On a Mac*, open the **Terminal** app and run these one at a time:

```bash
xcode-select --install
```

A window opens: click **Install** and wait until it's done (5–15 minutes). Then install Homebrew. It asks for your Mac password, which only you type:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

At the end Homebrew prints **Next steps** with two lines to copy: run them. Then:

```bash
brew install gh
gh auth login
gh auth setup-git
```

**c. Install the pack.** In Claude Code, type:

```
/plugin marketplace add THE-WOLF-OF-ECOMMERCE/oussama-creative-skills
/plugin install creative-pack@oussama-creative-skills
/reload-plugins
```

**d. Run the setup.** In Claude Code, type:

```
/creative-pack:creative-setup
```

It starts with the whole checklist (the apps, flow-mcp, the Flow sign-in, the editing tools, the fonts, your voice provider, a test), then goes through it one item at a time: it explains each one, shows you the exact command and asks before installing anything. It connects Google Flow, links your voice provider (a key typed into a small window with a hidden field, never the chat, or the provider's MCP server with a browser sign-in), and ends with a 4-second test video. Some steps ask you to quit and reopen Claude Code: do it, then type `/creative-pack:creative-setup` again and it continues where it stopped.

Every ad skill starts with the same check. If something breaks later (Flow signed out, a tool missing after a system update), the skill stops and sends you back to `/creative-pack:creative-setup`.

The full student guide, in Arabic: [docs/GUIDE-ar.md](docs/GUIDE-ar.md).

## 2. Make your first ad

1. Make a folder for your product (for example `~/ads/my-product`) and put a clear product photo in it.
2. Open Claude Code in that folder.
3. Ask in your own words, for example: *"I have this creative from a creator I paid. Clone it for my product."*
4. Answer Claude's questions (product facts, market, offer). Finished videos go to `out/`.

The first video of a batch comes to you for approval before Claude makes the rest.

## 3. Get updates

```
/plugin marketplace update oussama-creative-skills
```

Then, in `/plugin` → **Installed** → `creative-pack`, choose **Update now**. Background updates work too, once `gh auth setup-git` is done (step 1b).

What's new in each version: [CHANGELOG.md](CHANGELOG.md).

## What the setup installs

You don't need to do this by hand: `/creative-pack:creative-setup` does it with you. This is the list for reference.

| Tool | What it's for | Mac | Windows | Cost | Account or key |
|---|---|---|---|---|---|
| Base tools | Install the rest | Xcode Command Line Tools (`xcode-select --install`, includes git and Python) and Homebrew | winget (built in), Python's install manager (`Python.PythonInstallManager`, then `py install 3.13`), Git | Free | None |
| ffmpeg | All video editing, mixing and loudness checks | `brew install ffmpeg` | `winget install Gyan.FFmpeg` | Free | None |
| whisper.cpp + speech model | Checks every voice line word by word | `brew install whisper-cpp` | `fetch.py whisper` (whisper.cpp's own build, pinned) | Free; the model is a 574 MB download (`fetch.py model`) | None |
| Node.js 22+ | Runs Flow MCP and the overlay renderer | `brew install node` | `winget install OpenJS.NodeJS.LTS` | Free | None |
| Google Chrome | Flow MCP's window, and the overlay renderer | `brew install --cask google-chrome` | `winget install Google.Chrome` | Free | None |
| Overlay renderer | Draws the Arabic text, pills and buttons (headless Chrome) | `render.py setup` | the same | Free | None |
| [Flow MCP](https://github.com/GTAI-1/flow-mcp) | Connects Claude to Google Flow | `git clone` into your home folder, `npm install`, `npm run build`, `claude mcp add`, `npm run login` | the same | Free | Your Google sign-in, once |
| [Google Flow](https://labs.google/flow) | AI images and video clips | Nothing to install | the same | 50 free credits a day; a Google AI plan adds more (Pro: 1,000 a month). Images are free; a clip at 360p costs about 6 credits | A Google account. You must be 18+ and in a supported country (Morocco and the Gulf countries are) |
| [Thmanyah Sans](https://font.thmanyah.com/) | All Arabic text in the videos | Download, double-click each `.otf`, **Install** | Download, right-click each `.otf`, **Install** | Free, commercial use allowed by its licence | None |
| Noto Color Emoji | Emoji in the overlays (the Mac uses Apple's) | not needed | `fetch.py emoji` (pinned, with its OFL licence) | Free | None |
| Your voice provider: [Fish Audio](https://fish.audio) **or** [ElevenLabs](https://elevenlabs.io) | The creator's cloned voice (cloning) and narrator voices (animation). Not needed for short-podcast or educational-ad | Fish: `pip install fish-audio-sdk`; ElevenLabs: nothing | the same | **Ads need a paid plan.** Fish Audio licenses commercial use to paid users only: a paid plan or API credit you top up (its free plan is personal use only); the pack's ads use its paid model `s3-pro`, the free model only in the setup test. ElevenLabs needs Starter or higher (its Free plan is non-commercial and can't clone). Check their pricing pages | Your own account, linked by API key (saved with `save_key.py`) or through the provider's MCP server (`save_key.py mcp fish` or `mcp elevenlabs`, then sign in with `/mcp`) |
| [Gemini API](https://aistudio.google.com/apikey) (optional) | Gemini's prebuilt voices: the narrator of `educational-ad` (needed there), and an option for animation narrators | Create a key in Google AI Studio | the same | A free key works; Google may limit lines per day | Your own key, saved with `save_key.py gemini` |
| GitHub CLI | Downloads the pack and its updates | `brew install gh` | `winget install GitHub.cli` | Free | Your GitHub account |
| HyperFrames *(optional)* | Another way to find sound effects and music for `animation` (its own `sounds.py` searches Openverse without it) | `npx hyperframes skills update` | the same | Free | None |

`fetch.py` and `render.py` are in the pack's `shared/edit-kit` folder; `save_key.py` is in `skills/creative-setup/scripts`. The setup runs them for you.

**Your API keys** never go into a chat, a file you share, or this repo. The setup saves each one with `save_key.py`: a small window opens with a hidden field, you paste the key there and press **Save**. It checks the key with the provider first, then keeps it on your computer only (on a Mac in a private file loaded by `~/.zshrc`; on Windows in your own user environment variables). Then quit and reopen Claude Code (and VS Code) so it sees the key.

**No key at all?** Fish Audio and ElevenLabs both host an MCP server. `save_key.py mcp fish` (or `mcp elevenlabs`) adds it to Claude Code; after a restart, type `/mcp`, choose the server, then **Authenticate**, and sign in with your account in the browser. Claude then makes the voice lines with the provider's own tools. It works, but it's slower than a key, because Claude makes the lines one by one.

**Checking your setup at any time:** in Claude Code, ask *"run the creative setup check"*, or type `/creative-pack:creative-setup`.

### Not used by this pack: Remotion

No skill in this pack needs Remotion. If you use it on your own: as of December 2026, [Remotion's licence](https://www.remotion.dev/license) makes it free for individuals and for companies of up to 3 people, commercial work included (for example ads for your own store). Bigger for-profit companies need a paid Company License ($25 a month per person who makes videos with it, or $0.01 per render with a $100 monthly minimum for automated rendering). Check the page for the current terms.

## Ground rules

- **Voice cloning:** You must have the creator's permission before cloning their voice. You are responsible for this.
- **No fake results:** a cloned voice never says someone used your product or got a result with it when they didn't.
- **Health and body products:** no cure, treatment or "pain gone" claims, and no uncomfortable close-ups. TikTok rejects these.
- **Real proof only:** reviews and order numbers must be real.
- **Disclaimers:** Claude asks whether your landing page carries the disclaimer. If it doesn't, Claude writes it into the ad caption it gives you.
- **Keys stay on your computer**, in `FISH_API_KEY` or `ELEVENLABS_API_KEY` (and `GEMINI_API_KEY` if you add it), never in a file you share.

## Troubleshooting

| Problem | Fix |
|---|---|
| A skill stops with ❌ lines | Type `/creative-pack:creative-setup` and fix them with Claude. |
| Flow stopped making images or clips | Claude reads what Flow itself says before naming a cause (rows below), and never switches your Flow account. A clip Flow made but didn't save is fetched from your Flow project, with no new credits. |
| Flow says "We noticed some unusual activity" | That's Google's bot check. Stop, take a break, then continue later with smaller batches. Don't try to get around it: it can block your account. Google says extensions that change the page can cause it, a VPN or an ad blocker most of all: in Flow's own Chrome window open chrome://extensions and click Remove on each, and on any other one Flow doesn't need (the setup check lists them). |
| Flow's plan has no generations or credits left | A free plan also runs out of images. Top up, or switch to another Flow account yourself (sign out and in again in Flow's Chrome window), then tell Claude to continue. |
| Flow is signed out | Type `/creative-pack:creative-setup`: it signs you in again (`npm run login` in your flow-mcp folder, then sign in in the Chrome window). |
| A Flow clip times out | If the [flow-mcp PR](https://github.com/GTAI-1/flow-mcp/pull/61) isn't merged yet, clips that share a title may time out; flowq.py recovers them with no extra credits. <!-- Maintainers: remove this row once GTAI-1/flow-mcp#61 is merged. --> |
| Flow says it isn't available | Flow works only in Google's supported countries, and a VPN doesn't change that. Send the message to Oussama. |
| `/plugin marketplace add` fails | Run `gh auth login` and `gh auth setup-git` again, and check that you accepted the GitHub invitation. |
| A key "isn't set" right after saving it | Quit Claude Code (and VS Code) completely and open it again. |
| Windows: `python3` opens the Microsoft Store | Install Python's install manager: `winget install -e --id Python.PythonInstallManager`, then `py install 3.13`, then reopen Claude Code. |
| Windows: a video won't re-render, or files go missing | Close the video in your player before a re-render, and keep your ad folders outside OneDrive. |
| You're on Linux | Not supported. |

## Licence

Proprietary. For students enrolled in Oussama's training, for their personal use only. No sharing, reselling or redistribution. Full terms in [LICENSE](LICENSE).
