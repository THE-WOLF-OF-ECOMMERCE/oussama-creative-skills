"""music_gap.py: how far the music sits under the narrator, measured in the finished film. Spends no Flow credits.

  python3 music_gap.py <voice.wav> <film.mp4>

It finds the pauses of 0.3 s or more in the narrator's own track (voice.wav), then compares the film's level in those
pauses (the music alone) with its level while the narrator speaks. The winners keep the music 15-20 dB under the
voice. Measured on «السكر الأمثل» v1 (2026-12-21), with duck_music on: music_volume 0.12 put it ~31 dB under (the
music was lost), 0.35 ~23.5 dB, 0.6 17.6-19 dB. Start at 0.6 and move it from there.

Exit 0: inside 15-20 dB · 1: outside (it says which way to move music_volume) · 2: not enough pauses to measure.
"""
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402

LOW, HIGH = 15.0, 20.0     # dB under the voice, from the winners


def ff(args):
    return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", *args, "-f", "null", "-"],
                          capture_output=True, encoding="utf-8", errors="replace").stderr


def pauses(voice):
    """(start, end) of each silence of 0.3 s or more in the voice track, from 1 s on."""
    o = ff(["-i", voice, "-af", "silencedetect=n=-40dB:d=0.3"])
    s = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", o)]
    e = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", o)]
    return [(a, b) for a, b in zip(s, e) if a > 1 and b - a >= 0.3]


def level(path, a, b):
    m = re.search(r"mean_volume: ([-\d.]+)", ff(["-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", path, "-af", "volumedetect"]))
    return float(m.group(1)) if m else None


def main():
    kit.setup()
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    voice, film = sys.argv[1:]
    gaps = pauses(voice)
    if len(gaps) < 3:
        print("❌ fewer than 3 pauses of 0.3 s in the voice: nothing to measure the music in")
        return 2
    talk = [(gaps[i][1] + 0.1, gaps[i + 1][0] - 0.1) for i in range(len(gaps) - 1) if gaps[i + 1][0] - gaps[i][1] > 1.2]
    music = [v for v in (level(film, a + 0.05, b - 0.05) for a, b in gaps[:12]) if v is not None]
    speech = [v for v in (level(film, a, b) for a, b in talk[:12]) if v is not None]
    if not music or not speech:
        print("❌ could not read the film's level (is it the assembled film, with its sound?)")
        return 2
    under = sum(speech) / len(speech) - sum(music) / len(music)
    line = f"music {under:.1f} dB under the voice between words ({len(music)} pauses; the winners: {LOW:.0f}-{HIGH:.0f})"
    if under > HIGH:
        print(f"⚠️ {line}: too quiet, raise music_volume and assemble again")
        return 1
    if under < LOW:
        print(f"⚠️ {line}: too loud, lower music_volume and assemble again")
        return 1
    print(f"✅ {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
