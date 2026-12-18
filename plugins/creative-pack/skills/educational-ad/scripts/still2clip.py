"""still2clip.py: a free 3D still -> a 1080x1920 clip with a slow camera move. Spends no Flow credits.

  python3 still2clip.py <image> <seconds> <out.mp4> [in|out|up|down]      default: in (a slow push-in)

  in    a 10% push-in on the centre          out   a 10% push-out from the centre
  up    8% in, the frame pans upwards        down  8% in, the frame pans downwards

The still is cropped to 9:16 first, so keep the subject in the middle two thirds of the frame. It is scaled to 4x
before the move: zoompan moves in whole pixels, and at 1080x1920 the push would judder. Silent, 30 fps, H.264.
From Python: still2clip(image, seconds, out, move).
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "edit-kit"))
import kit  # noqa: E402

FPS = 30
MOVES = ("in", "out", "up", "down")


def still2clip(image, seconds, out, move="in"):
    if move not in MOVES:
        raise ValueError(f"move must be one of {', '.join(MOVES)}, not {move!r}")
    n = max(1, round(float(seconds) * FPS))   # frames
    centre = ("iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)")
    z, x, y = {
        "in": (f"1+0.10*on/{n}", *centre),
        "out": (f"1.10-0.10*on/{n}", *centre),
        "up": ("1.08", centre[0], f"(ih-ih/zoom)*(1-on/{n})"),
        "down": ("1.08", centre[0], f"(ih-ih/zoom)*on/{n}"),
    }[move]
    vf = (f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,scale=4320:7680:flags=lanczos,"
          f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s=1080x1920:fps={FPS},format=yuv420p")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-loop", "1", "-i", image, "-t", f"{float(seconds):.3f}",
                    "-filter_complex", vf, "-frames:v", str(n), "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                    "-an", out], check=True)
    return out


def main(argv):
    kit.setup()
    if len(argv) not in (3, 4):
        print(__doc__)
        return 2
    image, seconds, out = argv[:3]
    still2clip(image, seconds, out, argv[3] if len(argv) == 4 else "in")
    print(f"✅ {kit.rel(out)}  {float(seconds):.2f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
