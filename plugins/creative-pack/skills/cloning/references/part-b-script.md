# Part B script: the switch, the solution, the CTA

Part B is spoken by the creator's cloned voice, in **their** dialect and their way of talking, addressed to the same
person they were talking to (woman / man / plural). One line per row in `solution.txt`.

**Length:** the whole ad is 30–60 s. With part A at ~20 s, part B is about 15–35 s: **4 to 6 short lines**. In real
batches one line came out 4–8 s with Fish Audio (6 lines ≈ 40 s), so 5 lines ≈ 25–30 s.

## The lines (the order Oussama approved, 2026-11-30)

| # | Beat | What it says | Never |
|---|---|---|---|
| 1 | **The switch (bridge)** | Picks up the creator's last sentence as the same thought, then turns it: a solution exists that many people don't know | a new topic, "hi", a symptom recap |
| 2 | **How it works** | The mechanism: what happens in the body and what each ingredient does, without the product name yet ("the solution is what this blend does") | cure or treatment words, numbers you weren't given |
| 3 | **How it works, part 2** (optional) | The next ingredient or the effect the viewer will notice | a second recap of the problem |
| 4 | **The product** | Its name last: what it is, how to use it, and one value line from the landing page (orders a month, years on the market). Consistent use when it needs time ("at least two months") | invented proof |
| 5 | **CTA** | "Click the link below, fill in the form, they'll call you" (COD) | prices, disclaimers (they go on the landing page or in the caption) |

## The switch must not feel forced
The viewer should not hear where the original ends. What made it work:
- **Cut part A on a sentence that opens toward a solution:** "the biggest mistake is…", "so what do you do?", a
  question the creator asks, or the end of the problem, never in the middle of an idea.
- **Line 1 continues it** with the creator's own connector and dialect:
  - creator ended on a plan or lifestyle → «وعشان كذا، أهم جزء في الخطة…» (c7)
  - creator ended on "it can delay / it gets worse" → «بس الخبر الحلو؟ جسمك يقدر يرجع توازنه… وهذا اللي يسويه…»
  - creator ended on a question («إيه أهم المواد اللي لازم أدور عليها؟») → the clone answers it (c10)
  - creator ended on "there is no solution" → «وكثير يحسبون إن هالمشكلة ما لها حل… بس الحل أبسط مما تتوقع.»
  - general → «وفيه حل طبيعي ناس كثير ما يعرفونه…» (sugar batch)
- **Same voice, same level, no gap:** remix.py matches loudness and dissolves A into B over a 0.3 s silent lead.
- **Check:** read the last part A sentence and line 1 together. If they sound like two different videos, rewrite line 1.

## Personal testimonies (a creator telling her own story with another product): c9 pattern
- Keep her struggle (symptoms, what she was told) and cut every sign of her result and of the other product (their
  name, pack, "I'm in my seventh month", belly shots, captions).
- Her cloned voice **never** says she used the student's product or got a result with it. Consent to the clone doesn't
  make the story true.
- She gives general advice first («ولأي بنت عم تمرّ باللي مرّيت فيه… ما تفقدي الأمل…»), then presents the product
  informatively: what it is, how it works, how to use it, the link. No «أنا جربته», no «أنصح» from her own experience.
- Her first part B shot stays neutral (not the product in use), so it doesn't read as her using it.
- Best of all: a real customer's own testimony (ask the student for one).

## Voice slips
- Check every line with whisper (clone_lines.py prints wanted vs heard). A slip → 3 variants of that line, keep the
  clean one.
- Add harakat where a word is misread («وابدَئي», «مَارَال جِل» otherwise came out «مرال»).
- A word that fails every time → rephrase it («تيأسي» → «ما تفقدي الأمل»). Egyptian «دوس» came out «بوس» and a
  Levantine «كبوس عالرابط» was dropped once: use «اضغط» in those dialects.
- A dialect sound is fine (Gulf «القوجي» for الغوجي, «يغضّون» for يغذّون); a different word is not.

## Real scripts to copy the pattern from
`examples/c7/solution.txt` (Gulf, fertility), `examples/c10/solution.txt` (Egyptian), `examples/c6/solution.txt`
(Levantine, PCOS), `examples/c9/solution.txt` (a personal testimony), and the product notes in `products/`. They are
real products: copy the structure, never their claims.
