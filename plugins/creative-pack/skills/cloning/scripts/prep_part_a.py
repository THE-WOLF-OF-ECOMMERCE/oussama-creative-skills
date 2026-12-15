"""Prepare part A for cloning: the voice reference comes from the part A pieces themselves.

Usage (from the product folder):
  python3 prep_part_a.py creatives/src/c1.mp4 creatives/c1 '[[48.2, 51.9], [3.1, 12.4], [20.5, 27.0]]'
  python3 prep_part_a.py creatives/src/c1.mp4 creatives/c1 '<keep json>' '<ref json>'   # other clean spans for the voice

Needs creatives/tx/c1w.json from transcribe.py. Writes into the work folder:
  ref.mp3      the speaker's voice from those pieces, denoised (what the voice provider clones)
  ref.txt      the exact words of ref.mp3 (from whisper; fix obvious mistakes by hand)
  a_text.json  the words of each keep piece, for "A2:word" anchors in remix.json
It prints part A's length and the reference length. Aim for part A ~20 s; 10-40 s of reference clones well.
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows


def main(src, work, keep, ref=None):
    ref = ref or keep
    name = os.path.splitext(os.path.basename(src))[0]
    wj = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(src))), "tx", name + "w.json")
    if not os.path.isfile(wj):
        sys.exit(f"{wj} not found: run transcribe.py on {src} first.")
    os.makedirs(work, exist_ok=True)
    d = json.load(open(wj, encoding="utf-8"))
    ws = [(s["text"].strip(), s["offsets"]["from"] / 1000, s["offsets"]["to"] / 1000) for s in d["transcription"] if s["text"].strip()]

    def words(a, b):
        return " ".join(w for w, s, e in ws if s >= a - 0.05 and (s + e) / 2 < b)

    json.dump([words(a, b) for a, b in keep], open(os.path.join(work, "a_text.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(work, "ref.txt"), "w", encoding="utf-8").write(" ".join(words(a, b) for a, b in ref) + "\n")
    fc = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[r{k}];" for k, (a, b) in enumerate(ref)) + \
        "".join(f"[r{k}]" for k in range(len(ref))) + f"concat=n={len(ref)}:v=0:a=1,afftdn=nf=-40,highpass=f=70,aresample=24000[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", fc, "-map", "[o]", "-ac", "1", "-b:a", "96k",
                    os.path.join(work, "ref.mp3")], check=True)
    la, lr = sum(b - a for a, b in keep), sum(b - a for a, b in ref)
    print(f"part A: {len(keep)} piece(s), {la:.1f} s" + ("   <- aim for ~20 s" if not 15 <= la <= 25 else ""))
    print(f"voice reference: {lr:.1f} s" + ("   <- under 10 s clones poorly: add clean spans as <ref json>" if lr < 10 else ""))
    print("ref.txt:", open(os.path.join(work, "ref.txt"), encoding="utf-8").read().strip()[:300])


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], json.loads(sys.argv[3]), json.loads(sys.argv[4]) if len(sys.argv) == 5 else None)
