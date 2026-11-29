"""Look at an animation before it goes into a video: renders one scene fast (low resolution, 10 fps) and
saves a contact sheet of evenly spaced frames, each stamped with its time, so you can open it with Read.

    python3 preview.py sketch.py MyScene            -> previews/MyScene.png
    python3 preview.py sketch.py MyScene --frames 12
    python3 preview.py sketch.py MyScene --at 1.5 3 4.2   (frames at these seconds)

The scene can extend Scene / MovingCameraScene / ThreeDScene (no narration needed) or Explainer.
Prints PREVIEW <png> <duration>s, or the error lines if the render failed."""
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        print(__doc__)
        sys.exit(1)
    src, scene = args[0], args[1]
    n = int(args[args.index("--frames") + 1]) if "--frames" in args else 8
    at = []
    if "--at" in args:
        for a in args[args.index("--at") + 1:]:
            if a.startswith("--"):
                break
            at.append(float(a))
    r = subprocess.run(["manim", "-ql", "--frame_rate", "10", "--progress_bar", "none", src, scene],
                       capture_output=True, text=True)
    log = r.stdout + r.stderr
    if r.returncode != 0:
        where = [re.sub(r"[│\s]+$", "", l.replace("│", "").strip()) for l in log.splitlines()
                 if re.search(r"\.py:\d+ in", l) and "site-packages" not in l]
        errors = [l for l in log.splitlines() if re.match(r"^\w*(Error|Exception)\b", l.strip())]
        print("RENDER FAILED\n" + "\n".join(["in your code: " + w for w in where[-4:]] + errors[-3:] or log.splitlines()[-25:]))
        sys.exit(1)
    m = re.search(r"File ready at[\s│]*'?([^'\n]+\.mp4)", log.replace("\n", " ").replace("  ", " "))
    vids = sorted(Path("media/videos").glob(f"{Path(src).stem}/*/{scene}.mp4"), key=lambda p: p.stat().st_mtime)
    if not vids:
        print("RENDER FAILED: no video found\n" + "\n".join(log.splitlines()[-15:]))
        sys.exit(1)
    video = vids[-1]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                               capture_output=True, text=True).stdout.strip() or 0)
    times = at or [dur * (k + 0.5) / n for k in range(n)]
    out = Path("previews")
    out.mkdir(exist_ok=True)
    tiles = []
    for k, t in enumerate(times):
        f = out / f".{scene}_{k}.png"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{min(t, max(dur - 0.05, 0)):.2f}", "-i", str(video),
                        "-frames:v", "1", "-vf", "scale=480:-1", str(f)])
        if f.exists():
            im = Image.open(f).convert("RGB")
            ImageDraw.Draw(im).text((6, 4), f"{t:.1f}s", fill=(255, 220, 0), font=ImageFont.load_default(16))
            tiles.append(im)
            f.unlink()
    cols = 4
    w, h = tiles[0].size
    sheet = Image.new("RGB", (w * cols, h * ((len(tiles) + cols - 1) // cols)), (40, 40, 40))
    for k, im in enumerate(tiles):
        sheet.paste(im, (k % cols * w, k // cols * h))
    path = out / f"{scene}.png"
    sheet.save(path)
    print(f"PREVIEW {path} {dur:.1f}s")


if __name__ == "__main__":
    main()
