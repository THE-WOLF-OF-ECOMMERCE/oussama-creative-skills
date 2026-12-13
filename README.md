# oussama-creative-skills

Claude Code skills that make short video ads for e-commerce (COD) products: TikTok and Meta ads, vertical 9:16, with voices and on-screen text in your market's dialect.

> **Mac only (v1).** This version runs on macOS only. Windows and Linux aren't supported yet: see [ROADMAP.md](ROADMAP.md).
>
> **For enrolled students only.** These skills are licensed for your personal use. Don't share, resell or redistribute them: see [LICENSE](LICENSE).

You describe what you want in your own words ("clone this creative for my product", "dir liya short podcast l had l-produit"). Claude asks for what's missing, makes the video on your computer, and checks it before giving it to you.

## What's inside

One plugin, **creative-pack**, with these skills:

| Skill | What it makes |
|---|---|
| `cloning` | Takes a creator's video you paid for, keeps their hook and problem, then continues in **their cloned voice** with your product's solution over product shots. |
| `short-podcast` | A short podcast-style ad: an AI host (and guest) in a studio, with educational dialogue that leads to your product. |
| `animation` | An animated story ad: cartoon characters, a documentary-style narrator, sound effects and music, with the product's effect shown before → after. |

## 1. Before you install

### A Mac
The skills draw Arabic text and cut out products with tools built into macOS (AppKit and Vision), so **v1 needs a Mac**. Windows and Linux aren't supported yet.

### Claude Code
Install it and sign in: https://claude.com/claude-code

### Command-line tools
Open **Terminal** and paste these lines one at a time. If you don't have Homebrew yet, install it first from https://brew.sh.

```bash
xcode-select --install
brew install ffmpeg whisper-cpp node git gh
python3 -m pip install --user fish-audio-sdk
```

What each one is for: Apple's developer tools (they include Python and build the text renderers), ffmpeg (all video editing), whisper.cpp (checks every voice line word by word), and the Fish Audio library (voices).

### Flow MCP (connects Claude to Google Flow)
Flow makes the AI images and video clips. Install Flow MCP by following its guide: https://github.com/GTAI-1/flow-mcp (open `GETTING-STARTED.md` and paste the setup prompt into Claude Code). At the end, you sign in to Google in the Chrome window it opens.

### The Arabic speech model
The voice checks need this model file (574 MB, downloaded once):

```bash
mkdir -p ~/.flow-mcp/models
curl -L -o ~/.flow-mcp/models/ggml-large-v3-turbo-q5_0.bin \
  https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo-q5_0.bin
```

If you keep it somewhere else, set `WHISPER_MODEL` to its full path (same way as the API key below).

### The Thmanyah Sans font
All Arabic text in the videos uses Thmanyah Sans. Download it from Thmanyah's official site, then double-click the `.otf` file and click **Install**.

### Optional: HyperFrames skills
The `animation` skill uses HyperFrames' `media-use` skill to find sound effects and music. Install it with:

```bash
npx hyperframes skills update
```

## 2. Accounts and API keys (your own)

Use your own accounts. Never share keys with anyone, and never paste them into a chat, a skill file or this repo.

| Service | What it's for | Cost | How Claude gets access |
|---|---|---|---|
| [Fish Audio](https://fish.audio) | Voice clones and narrator voices | The skills use the free model `s2.1-pro-free`; instant clones worked without a balance (Dec 2026) | API key in `FISH_API_KEY` |
| [Google Flow](https://labs.google/flow) | AI images (free) and video clips (about 6 credits per clip at 360p) | A Google AI plan that includes Flow credits | No key: you sign in once in Flow MCP's own Chrome window |
| GitHub | Access to this private repo | Free | `gh auth login` (step 3) |

**Save your Fish Audio key** (fish.audio → API keys → create one). In Terminal:

```bash
echo 'export FISH_API_KEY="paste-your-key-here"' >> ~/.zshrc
source ~/.zshrc
```

Then restart Claude Code so it sees the key.

## 3. Install the skills

**a. Accept the GitHub invitation** to this repo (check your email).

**b. Let git use your GitHub login** (once):

```bash
gh auth login
gh auth setup-git
```

**c. In Claude Code**, type:

```
/plugin marketplace add oussamagargar/oussama-creative-skills
/plugin install creative-pack@oussama-creative-skills
/reload-plugins
```

Or from Terminal:

```bash
claude plugin marketplace add oussamagargar/oussama-creative-skills
claude plugin install creative-pack@oussama-creative-skills
```

**d. Check it worked:** type `/plugin`, open **Installed**, and you should see `creative-pack`. Or ask Claude: *"What can the creative-pack skills do?"*

## 4. Get updates

```
/plugin marketplace update oussama-creative-skills
```

Then, in `/plugin` → **Installed** → `creative-pack`, choose **Update now**. Background updates work too, once step 3b is done.

## 5. Make your first ad

1. Make a folder for your product (for example `~/ads/my-product`) and put a clear product photo in it.
2. Open Claude Code in that folder.
3. Ask in your own words, for example: *"I have this creative from a creator I paid. Clone it for my product."*
4. Answer Claude's questions (product facts, market, offer). Finished videos go to `out/`.

The first video of a batch comes to you for approval before Claude makes the rest.

## Ground rules

- **Voice cloning:** only for creators you paid and who agreed to it.
- **No fake results:** a cloned voice never says someone used your product or got a result with it when they didn't.
- **Health and body products:** no cure, treatment or "pain gone" claims, and no uncomfortable close-ups. TikTok rejects these.
- **Real proof only:** reviews and order numbers must be real.
- **Disclaimers:** Claude asks whether your landing page carries the disclaimer. If it doesn't, Claude writes it into the ad caption it gives you.
- **Keys stay on your computer**, in `FISH_API_KEY`, never in a file you share.

## Troubleshooting

| Problem | Fix |
|---|---|
| Flow says "We noticed some unusual activity" | That's Google's bot check. Stop, take a break, then continue later with smaller batches. Don't try to get around it: it can block your account. |
| Flow is signed out | In Terminal, go to your flow-mcp folder and run `npm run login`, then sign in in the Chrome window. |
| `/plugin marketplace add` fails | Run `gh auth login` and `gh auth setup-git` again, and check that you accepted the GitHub invitation. |
| "FISH_API_KEY not set" | Do the key step in section 2 again, then restart Claude Code. |
| You're on Windows or Linux | Not supported in v1. See [ROADMAP.md](ROADMAP.md). |

## Licence

Proprietary. For students enrolled in Oussama's training, for their personal use only. No sharing, reselling or redistribution. Full terms in [LICENSE](LICENSE).
