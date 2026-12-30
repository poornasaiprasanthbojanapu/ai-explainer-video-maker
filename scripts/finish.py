#!/usr/bin/env python3
"""render.mp4 -> loudness-matched Exports/<Language>/<slug>/<slug>.mp4, technical checks and review.png.

Usage: finish.py PROJECT [--exports DIR]
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from places import exports, load, versions


def run(*c):
    return subprocess.run([str(x) for x in c], capture_output=True, text=True, check=True)


def loud(f):
    e = run("ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
            "-vn", "-f", "null", "-").stderr
    return json.loads(e[e.rindex("{"):e.rindex("}") + 1])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("project", type=Path)
    p.add_argument("--exports", type=Path)
    a = p.parse_args()
    root = a.project.resolve()
    src, t = root / "render.mp4", load(root / "timing.json")
    if not src.exists():
        sys.exit(f"{src} is not there. Run make_video.py first.")
    out_dir = a.exports or exports(root)      # every language has its own folder, and in it every video
    out_dir.mkdir(parents=True, exist_ok=True)
    have = versions(out_dir, root.name)
    out = out_dir / (f"{root.name}V{have[-1][0] + 1}.mp4" if have else f"{root.name}.mp4")
    m = loud(src)
    run("ffmpeg", "-v", "error", "-i", src, "-c:v", "copy", "-af",
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}",
        "-ar", 48000, "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out)

    info = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", out).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    sec, after = float(info["format"]["duration"]), loud(out)
    log = run("ffmpeg", "-hide_banner", "-nostats", "-i", out, "-vf",
              "scale=270:-2,blackdetect=d=0.1:pix_th=0.06,freezedetect=n=0.0005:d=1.5", "-an", "-f", "null", "-").stderr
    black, still = re.findall(r"black_start:([\d.]+)", log), re.findall(r"freeze_start: ([\d.]+)", log)
    checks = [
        ("size 1080x1920 or 2160x3840", (v["width"], v["height"]) in ((1080, 1920), (2160, 3840)), f"{v['width']}x{v['height']}"),
        ("length matches voice", abs(sec - t["duration"]) < 0.2, f"{sec:.2f}s, planned {t['duration']:.2f}s"),
        ("under 3 minutes", sec < 180, f"{sec:.0f}s"),
        ("loudness near -14 LUFS", abs(float(after["input_i"]) + 14) < 1.5, f"{after['input_i']} LUFS"),
        ("no clipping", float(after["input_tp"]) <= -0.5, f"peak {after['input_tp']} dBTP"),
        ("no black gaps", not black, f"at {', '.join(black)}s" if black else "none"),
        ("no frozen picture", not still, f"at {', '.join(still)}s" if still else "none"),
    ]
    for name, ok, note in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {note}")
    # handover.py reads this: a video that failed a check must not be called finished
    (root / "finish.json").write_text(json.dumps({"video": out.name, "seconds": round(sec, 2), "failed": [name for name, ok, _ in checks if not ok]}, indent=1), encoding="utf-8")
    count = min(24, max(6, round(sec / 2)))
    cols = min(8, count)
    run("ffmpeg", "-y", "-v", "error", "-i", out, "-vf",
        f"fps={count / sec:.5f},scale=300:-2,tile={cols}x{-(-count // cols)}:padding=6", "-frames:v", 1,
        "-update", 1, root / "review.png")
    print(f"Video: {out}\nReview sheet: {root / 'review.png'}")
    sys.exit(not all(ok for _, ok, _ in checks))


if __name__ == "__main__":
    main()
