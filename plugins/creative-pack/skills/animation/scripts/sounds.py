"""sounds.py <folder> "<search words>" [--n 3] [--music]: find Creative Commons sound effects (or music) on Openverse,
download them into <folder>, and write their credits. Spends nothing.

  python3 sounds.py stories/s1/sounds "cinematic boom"            3 short effects: boom-1.mp3, boom-2.mp3, ...
  python3 sounds.py stories/s1/sounds "kevin macleod" --music --n 5   tracks over 60 s, for the bed

Only CC0 and CC BY are kept (no NC, no ND, no SA). Every file gets a line in <folder>/CREDITS.md: a CC BY sound must
be credited where the ad is published (put the line in the ad's caption). Listen to each one before using it.
"""
import argparse, json, os, re, urllib.parse, urllib.request
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

API = "https://api.openverse.org/v1/audio/"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "creative-pack-sounds/1.0"})
    return urllib.request.urlopen(req, timeout=30)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("query")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--music", action="store_true", help="tracks over 60 s instead of short effects")
    a = ap.parse_args()
    os.makedirs(a.folder, exist_ok=True)
    q = urllib.parse.urlencode(dict(q=a.query, license="cc0,by", page_size=20))   # over 20 needs an Openverse key (401)
    res = json.load(get(f"{API}?{q}")).get("results", [])
    ok = []
    for r in res:
        d = (r.get("duration") or 0) / 1000
        if r.get("license") not in ("cc0", "by") or not r.get("url"):
            continue
        if a.music and d < 60 or not a.music and not 0 < d <= 12:
            continue
        ok.append((r, d))
    if not ok:
        raise SystemExit(f"nothing usable for «{a.query}»: try other words (English works best)")
    slug = re.sub(r"[^a-z0-9]+", "-", a.query.lower()).strip("-")[:24] or "sound"
    credits = os.path.join(a.folder, "CREDITS.md")
    if not os.path.isfile(credits):
        open(credits, "w", encoding="utf-8").write("# Sound credits\n\nCC BY sounds must be credited where the ad is published.\n\n")
    n = 0
    for r, d in ok:
        if n >= a.n:
            break
        ext = (r.get("filetype") or "mp3").lower()
        name = f"{slug}-{n + 1}.{ext}"
        path = os.path.join(a.folder, name)
        if os.path.exists(path):
            n += 1
            continue
        try:
            data = get(r["url"]).read()
        except Exception as e:
            print(f"  skip «{r.get('title')}»: {type(e).__name__}")
            continue
        open(path, "wb").write(data)
        credit = r.get("attribution") or f"\"{r.get('title')}\" ({r['license'].upper()})"
        open(credits, "a", encoding="utf-8").write(f"- `{name}`: {credit} Source: {r.get('foreign_landing_url') or r['url']}\n")
        print(f"  {name:28s} {d:6.1f} s  {r['license'].upper():4s}  {r.get('title', '')[:60]}")
        n += 1
    print(f"\n {n} file(s) in {a.folder}; credits in {credits}")


if __name__ == "__main__":
    main()
