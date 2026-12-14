"""check_clips.py <pod.json>: check every avatar clip before the edit. Spends nothing.

For each script row i it reads <clips>/scene-NN.mp4 and prints:
  - what whisper heard against the wanted line (score and missing words): a slip means remaking that clip;
  - where the speech starts and ends: a line that runs to the last frame may be cut off;
  - the median pitch for a man (should stay under ~165 Hz);
and it writes a contact sheet, <work>/clips-sheet.jpg: the avatar image, then three frames of every clip, one row per
clip. Look at it for a changed face, outfit or set, a different framing, a product or prop in the hands, or text.

Usage (from the product folder): python3 check_clips.py podcasts/p1/pod.json
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from podlib import KIT, P, clip_path, compare, dur, load_avatar, load_pod, read_script, run  # noqa: E402
import vad  # noqa: E402
from pitch import median_f0  # noqa: E402

sys.path.insert(0, KIT)
import words  # noqa: E402


def main(pod):
    cfg = load_pod(pod)
    rows = read_script(P(cfg["script"]))
    name, av = load_avatar(cfg)
    work = P(cfg.get("work", os.path.join(cfg["_dir"], "work")))
    os.makedirs(work, exist_ok=True)
    male = av["gender"] == "male"
    bad = warn = 0
    print(f"\n Clip check: {len(rows)} clips, avatar {name}\n")
    rows_png = []
    for i, (beat, line) in enumerate(rows, 1):
        clip = clip_path(cfg["clips"], i)
        if not os.path.isfile(clip):
            print(f" ❌ {i:02d}  missing: {clip}")
            bad += 1
            continue
        d = dur(clip)
        wav = os.path.join(work, f"c{i:02d}.wav")
        run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-ar", "16000", "-ac", "1", wav])
        sp = vad.drop_quiet(wav, vad.spans(wav), head=True)    # breaths and clicks at either end are not speech
        extra = None
        if len(sp) > 1 and sp[-1][0] - sp[-2][1] >= 0.8 and sp[-1][1] - sp[-1][0] < 0.25:
            # a short sound long after the line (a click, a lip noise): not a cut-off line, and the edit drops it
            extra, sp = sp[-1], sp[:-1]
        heard = " ".join(w for w, _, _ in words.whisper_words(wav))
        score, missing = compare(line, heard)
        notes, icon = [], "✅"
        if score < 0.80:
            icon = "❌"
            notes.append(f"heard «{heard}»")
        elif score < 0.90 or missing:
            icon = "⚠️"
            notes.append(f"check: «{heard}»" + (f"  missing: {' '.join(missing)}" if missing else ""))
        if not sp:
            icon = "❌"
            notes.append("no speech found")
        else:
            s0, s1 = sp[0][0], sp[-1][1]
            if s1 > d - 0.15:
                icon = "❌" if icon == "❌" else "⚠️"
                notes.append(f"speech runs to the last frame ({s1:.2f} of {d:.2f} s): the line may be cut off")
            if s0 > 1.2:
                notes.append(f"starts late ({s0:.2f} s)")
            if extra:
                notes.append(f"a short sound at {extra[0]:.2f} s, after the line (the edit drops it)")
            if male:
                f0 = median_f0(wav, s0, s1)
                if f0 and f0 > 165:
                    icon = "❌"
                    notes.append(f"voice {f0:.0f} Hz: too high for the man (under ~165 Hz)")
                elif f0:
                    notes.append(f"{f0:.0f} Hz")
        bad += icon == "❌"
        warn += icon == "⚠️"
        span = f"{sp[0][0]:.2f}-{sp[-1][1]:.2f}" if sp else "-"
        print(f" {icon} {i:02d}  {beat:<10} {d:4.1f} s  speech {span:<11} score {score:.2f}  {'; '.join(notes)}")
        # one row of the sheet: avatar | 25% | 50% | 85%
        frames = []
        for k, f in enumerate((0.25, 0.5, 0.85)):
            fp = os.path.join(work, f"f{i:02d}-{k}.png")
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{d * f:.2f}", "-i", clip, "-frames:v", "1", "-vf",
                 "scale=240:426:force_original_aspect_ratio=decrease,pad=240:426:(ow-iw)/2:(oh-ih)/2", fp])
            frames.append(fp)
        rp = os.path.join(work, f"row{i:02d}.png")
        run(["ffmpeg", "-v", "error", "-y", "-i", av["image"], *sum([["-i", f] for f in frames], []), "-filter_complex",
             "[0]scale=240:426:force_original_aspect_ratio=decrease,pad=240:426:(ow-iw)/2:(oh-ih)/2[r];"
             "[r][1][2][3]hstack=4", rp])
        rows_png.append(rp)
    if rows_png:
        sheet = os.path.join(work, "clips-sheet.jpg")
        if len(rows_png) == 1:
            run(["ffmpeg", "-v", "error", "-y", "-i", rows_png[0], sheet])
        else:
            run(["ffmpeg", "-v", "error", "-y", *sum([["-i", r] for r in rows_png], []), "-filter_complex",
                 "".join(f"[{k}]" for k in range(len(rows_png))) + f"vstack={len(rows_png)}", "-q:v", "3", sheet])
        print(f"\n Sheet: {kit.rel(sheet)}  (avatar | 25% | 50% | 85% of each clip)")
    print(f" Result: {bad} ❌  {warn} ⚠️\n")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1])
