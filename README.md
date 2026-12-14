# oussama-creative-skills

Claude Code skills that make short video ads for e-commerce (COD) products: TikTok and Meta ads, vertical 9:16, with voices and on-screen text in your market's dialect.

> **Mac only (v1).** This version runs on macOS only. Windows and Linux aren't supported yet: see [ROADMAP.md](ROADMAP.md).
>
> **For enrolled students only.** These skills are licensed for your personal use. Don't share, resell or redistribute them: see [LICENSE](LICENSE).

You describe what you want in your own words ("clone this creative for my product", "dir liya short podcast l had l-produit"). Claude asks for what's missing, makes the video on your computer, and checks it before giving it to you.

## What's inside

One plugin, **creative-pack**, with these skills:

| Skill | What it does |
|---|---|
| `creative-setup` | **Run this first.** Checks your Mac for every tool, account and key the ad skills need, installs what's missing with your OK, connects Google Flow, and ends with a short test video. |
| `cloning` | Takes a creator's video you paid for, keeps their hook and problem, then continues in **their cloned voice** with your product's solution over product shots. |
| `short-podcast` | A 40–60 s podcast-style ad: one AI expert avatar (yours, AI-made or consented) teaches the viewer about their problem and the ingredients that help, then recommends your product with your real proof. Clips come from Google Flow; no Fish Audio key needed. |
| `animation` | A 35–60 s 3D animated story ad that teaches: a character tells their own story in the first person (the problem, what they tried, what the problem really is, the product shown in use, life after), with real studies for the ingredients (a sources list goes with the video), a voice the student picks (Fish Audio, or optionally Gemini), sound effects and music. Clips come from Google Flow. |

## 1. Install the pack, then run `/creative-pack:creative-setup`

Four short steps. After step d, Claude does the rest of the setup with you.

**a. Claude Code.** Install it and sign in (it needs a paid Claude plan): https://claude.com/claude-code

**b. Let your Mac download this private pack.** Accept the GitHub invitation to this repo (check your email). Then open the **Terminal** app and run these one at a time:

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
/plugin marketplace add oussamagargar/oussama-creative-skills
/plugin install creative-pack@oussama-creative-skills
/reload-plugins
```

**d. Run the setup.** In Claude Code, type:

```
/creative-pack:creative-setup
```

It prints a ✅ / ❌ list of everything the ads need, then fixes each ❌ with you, one at a time: it shows you the exact command and asks before running it. It also connects Google Flow, helps you save your Fish Audio key without ever pasting it into the chat, and ends with a 4-second test video. Some steps ask you to quit and reopen Claude Code: do it, then type `/creative-pack:creative-setup` again and it continues where it stopped.

Every ad skill starts with the same check. If something breaks later (Flow signed out, a tool missing after a macOS update), the skill stops and sends you back to `/creative-pack:creative-setup`.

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

| Tool | What it's for | How it's installed | Cost | Account or key |
|---|---|---|---|---|
| Xcode Command Line Tools | Builds the Arabic text and cutout renderers; includes git and Python | `xcode-select --install` | Free | None |
| Homebrew | Installs the tools below | brew.sh installer | Free | None |
| ffmpeg | All video editing, mixing and loudness checks | `brew install ffmpeg` | Free | None |
| whisper.cpp + speech model | Checks every voice line word by word | `brew install whisper-cpp` + a 574 MB download | Free | None |
| Python + Fish Audio SDK | Voices (cloning, animation) | `python3 -m pip install --user fish-audio-sdk` | Free | None |
| [Fish Audio](https://fish.audio) | The creator's cloned voice and narrator voices | Sign up at fish.audio | The skills use the free model `s2.1-pro-free`; instant clones worked without a balance (Dec 2026) | API key in `FISH_API_KEY` |
| [Gemini API](https://aistudio.google.com/apikey) (optional) | Gemini's prebuilt voices as an option for animation narrators | Create a key in Google AI Studio | A free key works; Google may limit lines per day | API key in `GEMINI_API_KEY` |
| Node.js 22+ | Runs Flow MCP | `brew install node` | Free | None |
| Google Chrome | Flow MCP drives its own Chrome window | google.com/chrome | Free | None |
| [Flow MCP](https://github.com/GTAI-1/flow-mcp) | Connects Claude to Google Flow | `git clone` into `~/flow-mcp`, `npm install`, `npm run build`, `claude mcp add`, `npm run login` | Free | Your Google sign-in, once |
| [Google Flow](https://labs.google/flow) | AI images and video clips | Nothing to install | 50 free credits a day; a Google AI plan adds more (Pro: 1,000 a month). Images are free; a clip at 360p costs about 6 credits | A Google account. You must be 18+ and in a supported country (Morocco and the Gulf countries are) |
| [Thmanyah Sans](https://font.thmanyah.com/) | All Arabic text in the videos | Download, double-click each `.otf`, **Install** | Free, commercial use allowed by its licence | None |
| GitHub CLI | Downloads the pack and its updates | `brew install gh` | Free | Your GitHub account |
| HyperFrames *(optional)* | Another way to find sound effects and music for `animation` (its own `sounds.py` searches Openverse without it) | `npx hyperframes skills update` | Free | None |

**Your Fish Audio key** never goes into a chat, a file you share, or this repo. The setup has you save it from the Terminal app, where the key stays hidden as you paste it:

```bash
read -s "k?Fish Audio key: " && echo "export FISH_API_KEY='$k'" >> ~/.zshrc && unset k && echo saved
```

Then quit and reopen Claude Code (and VS Code) so it sees the key.

**Checking your setup at any time:** in Claude Code, ask *"run the creative setup check"*, or type `/creative-pack:creative-setup`.

### Not used by this pack: Remotion

No skill in this pack needs Remotion. If you use it on your own: as of December 2026, [Remotion's licence](https://www.remotion.dev/license) makes it free for individuals and for companies of up to 3 people, commercial work included (for example ads for your own store). Bigger for-profit companies need a paid Company License ($25 a month per person who makes videos with it, or $0.01 per render with a $100 monthly minimum for automated rendering). Check the page for the current terms.

## Ground rules

- **Voice cloning:** You must have the creator's permission before cloning their voice. You are responsible for this.
- **No fake results:** a cloned voice never says someone used your product or got a result with it when they didn't.
- **Health and body products:** no cure, treatment or "pain gone" claims, and no uncomfortable close-ups. TikTok rejects these.
- **Real proof only:** reviews and order numbers must be real.
- **Disclaimers:** Claude asks whether your landing page carries the disclaimer. If it doesn't, Claude writes it into the ad caption it gives you.
- **Keys stay on your computer**, in `FISH_API_KEY` (and `GEMINI_API_KEY` if you add it), never in a file you share.

## Troubleshooting

| Problem | Fix |
|---|---|
| A skill stops with ❌ lines | Type `/creative-pack:creative-setup` and fix them with Claude. |
| Flow says "We noticed some unusual activity" | That's Google's bot check. Stop, take a break, then continue later with smaller batches. Don't try to get around it: it can block your account. |
| Flow is signed out | Type `/creative-pack:creative-setup`: it signs you in again (`npm run login` in your flow-mcp folder, then sign in in the Chrome window). |
| A Flow clip times out | If the [flow-mcp PR](https://github.com/GTAI-1/flow-mcp/pull/61) isn't merged yet, clips that share a title may time out; flowq.py recovers them with no extra credits. <!-- Maintainers: remove this row once GTAI-1/flow-mcp#61 is merged. --> |
| Flow says it isn't available | Flow works only in Google's supported countries, and a VPN doesn't change that. Send the message to Oussama. |
| `/plugin marketplace add` fails | Run `gh auth login` and `gh auth setup-git` again, and check that you accepted the GitHub invitation. |
| "FISH_API_KEY not set" right after saving it | Quit Claude Code (and VS Code) completely and open it again. |
| You're on Windows or Linux | Not supported in v1. See [ROADMAP.md](ROADMAP.md). |

## Licence

Proprietary. For students enrolled in Oussama's training, for their personal use only. No sharing, reselling or redistribution. Full terms in [LICENSE](LICENSE).
