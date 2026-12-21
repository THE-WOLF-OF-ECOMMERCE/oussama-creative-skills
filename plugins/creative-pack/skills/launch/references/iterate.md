# /launch iterate: from the numbers of one video's 3 hooks to 3 new creatives

Phase 4, built 2026-12-21 and tested on made-up numbers. The targets and the fix for each weak step are Oussama's
(2026-12-21).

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

`made_up: true` only for a test: the page says so in red.

## The targets: the brief's `targets`

Oussama's defaults (2026-12-21). The student may change any of them (`references/brief-json.md`); the CPA target is
the student's own, asked at intake (question 2) and never guessed.

| Target | Default | What it does |
|---|---|---|
| `min_impressions` | 2,000 | Hooks are compared only once each has this many impressions. Before that, `diagnose` stops (exit 3): keep the ads running |
| `min_results` | 10 orders | A hook is a winner only after this many orders. Before that the leader is shown, and `build` makes no new creatives (exit 3) |
| `hook_rate` | ≥ 25% | 3-second plays ÷ impressions |
| `hold_rate` | ≥ 10% | ThruPlays ÷ 3-second plays |
| `ctr` | ≥ 1% | Link clicks ÷ impressions |
| `cpa` | the student's | Amount spent ÷ results, in the ad account's currency. Unset: the page asks the student for it |

## 2. The diagnosis: `iterate.py diagnose`

It works out, for each hook: hook rate (3-second plays ÷ impressions), hold rate (ThruPlays ÷ 3-second plays), 50%
views (÷ 3-second plays), CTR (link clicks ÷ impressions), clicks per viewer (link clicks ÷ 3-second plays), order rate
(results ÷ link clicks) and CPA (spend ÷ results). The winner has the lowest CPA. Then:

- **why it won:** the step where it leads the other hooks most;
- **where it trails:** the step where another hook beats it, and which one;
- **where each hook misses a target**, and where each other hook loses most against the winner;
- **the winner's weak step** and its fix (below).

The body is the same in each hook's video, so a gap after the first seconds comes from the viewers each hook brought
in: read it that way, never as a body problem of one hook.

## The winner's weak step, and its fix (Oussama, 2026-12-21)

| Weak step | The fix |
|---|---|
| Hook rate | New hooks on the same video: the `hooks` creative is the fix, no separate `fix` |
| Hold rate | Tighten and speed up what comes right after the hook |
| CTR | Stronger proof, offer and CTA |
| Orders after the click | The landing page or the offer, not the creative. Tell the student so, and make no new creative for it |

Which step is weak, in this order:
1. the first target the winner misses: hook rate, then hold rate, then CTR;
2. every target met but the CPA above the student's target: the orders after the click;
3. no target missed: the step where another hook beats the winner (hook rate, hold rate, clicks per viewer for the
   CTR, or orders after the click);
4. none of these: nothing to fix. The winner is scaled with new hooks and its angle.

50% views is shown but never chosen on its own: Oussama's fixes don't name it.

## 3. The 3 new creatives → `launch/next.json`

`next.json` holds `"from"` (the proposal), `"winner"` (its hook) and `"creatives"`: entries in `proposals.json`'s
format (`references/proposals.md`: 3 hooks each, every hook on a sourced fact from the brief's `hook_facts`), each with
`kind`, `keeps` (what it takes from the winner) and `changes` (what is new). One of each kind; `fix` only when the weak
step is the hold rate or the CTR, so 2 creatives when the weak step is the hook rate, the orders after the click, or
none:

| `kind` | What it is | Clips |
|---|---|---|
| `hooks` | 3 new hooks on the winning video's own body, in the winning hook's style (its moment, its kind of image). How winners scale: One Compress runs many hooks on one body (`educational-ad/references/swipe-data.md`). Same format and angle as the winner | Only the new hook images (set by build) |
| `angle` | A whole new video on the winning hook's angle, so the body keeps the promise the hook made. When the winning hook's angle is the body's own, the winning angle in the next format the report ranks | Full |
| `fix` | The winner again, with the fix for its weak step (`aims`: `hold` or `click`). Hook 1 stays the winning hook word for word, even one written before the hook rule (a proven winner keeps its hook, Oussama 2026-12-21); hooks 2-3 are new | `clips`: only the new Flow clips the change needs |

A fix still keeps the shared rules: no guarantee tied to a symptom, no usage the brief doesn't confirm (a time to
drink it, a dose), no proof the student didn't give.

`iterate.py build` checks them (the proposals' rules, plus: the kinds the weak step asks for, `hooks` on the winner's
own format and angle, `fix` aiming at the weak step), prices them and writes `launch/iterate.html`. Before a winner
(fewer than `min_results` orders) it builds nothing. Stop there: the student picks before anything is made.
