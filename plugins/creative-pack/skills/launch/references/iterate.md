# /launch iterate: from the numbers of one video's 3 hooks to 3 new creatives

Phase 4, built 2026-12-21 and tested on made-up numbers. The parts marked **(Oussama to set)** wait for his review.

## 1. The student's numbers → `launch/kpis.json`

One line per hook of one produced video (hooks A, B, C = the proposal's hooks 1, 2, 3), from Ads Manager over the same
dates. Ask for the columns by their Ads Manager names; never fill a number yourself.

```json
{
  "version": 1,
  "proposal": "p1",
  "platform": "Meta",
  "period": "2026-12-22 → 2026-12-28",
  "currency": "SAR",
  "made_up": false,
  "min_results": null,
  "ads": [
    {"hook": "A", "name": "the ad's name in Ads Manager", "spend": 0, "impressions": 0, "plays_3s": 0,
     "thruplays": 0, "plays_50": 0, "link_clicks": 0, "results": 0}
  ]
}
```

| Key | Ads Manager column |
|---|---|
| `spend` | Amount spent |
| `impressions` | Impressions |
| `plays_3s` | 3-second video plays |
| `thruplays` | ThruPlays (15 s, or the whole video when shorter) |
| `plays_50` | Video plays at 50% |
| `link_clicks` | Link clicks |
| `results` | Results (the orders or forms the campaign counts) |

`made_up: true` only for a test: the page says so in red. `min_results`: how many orders a hook needs before it is
called a winner **(Oussama to set)**; until then every read is marked early.

## 2. The diagnosis: `iterate.py diagnose`

It works out, for each hook: hook rate (3-second plays ÷ impressions), hold rate (ThruPlays ÷ 3-second plays), 50%
views (÷ 3-second plays), CTR (link clicks ÷ impressions), clicks per viewer (link clicks ÷ 3-second plays), order rate
(results ÷ link clicks) and CPA (spend ÷ results). The winner has the lowest CPA. Then:

- **why it won:** the step where it leads the other hooks most;
- **where it trails:** the step where another hook beats it, and which one;
- **where each other hook loses:** its step furthest below the winner.

The hooks are compared with each other only. No fixed benchmark (a "good" hook rate or CPA for the GCC) is used until
Oussama gives his **(Oussama to set)**. The body is the same in each hook's video, so a gap after the first seconds
comes from the viewers each hook brought in: read it that way, never as a body problem of one hook.

## 3. The 3 new creatives → `launch/next.json`

`next.json` holds `"from"` (the proposal), `"winner"` (its hook) and `"creatives"`: three entries in
`proposals.json`'s format (`references/proposals.md`: 3 hooks each, every hook on a sourced fact from the brief's
`hook_facts`), each with `kind`, `keeps` (what it takes from the winner) and `changes` (what is new). One of each kind:

| `kind` | What it is | Clips |
|---|---|---|
| `hooks` | 3 new hooks on the winning video's own body, in the winning hook's style (its moment, its kind of image). How winners scale: One Compress runs many hooks on one body (`educational-ad/references/swipe-data.md`). Same format and angle as the winner | Only the new hook images (set by build) |
| `angle` | A whole new video on the winning hook's angle, so the body keeps the promise the hook made. When the winning hook's angle is the body's own, the winning angle in the next format the report ranks | Full |
| `fix` | The winner again, with one change at the step where it trails (`aims`: that step). Hook 1 stays the winning hook; hooks 2-3 are new | `clips`: only the new Flow clips the change needs |

What each step's fix usually is **(Oussama to set; these follow the ad structure in the shared rules)**: `hook` → the
hooks kind; `hold` or `half` → the problem beat tightened, a shorter cut inside the format's length; `click` → the CTA
comes back to the hook's promise and names the audience again; `order` → the landing page and the offer, not the video
(say so to the student).

`iterate.py build` checks them (the proposals' rules, plus: one of each kind, `hooks` on the winner's own format and
angle, `fix` aiming at the step where the winner trails), prices them and writes `launch/iterate.html`. Stop there: the
student picks before anything is made.
