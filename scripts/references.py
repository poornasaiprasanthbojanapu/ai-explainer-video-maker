#!/usr/bin/env python3
"""Find reference videos that no style covers yet, and measure them.

Usage: references.py VIDEO_FOLDER [--all]
Writes a contact sheet, caption close-ups and numbers for each new video to "References/Style Sheet/new/".
"""
import argparse, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from places import matches

STYLES = Path(__file__).resolve().parent.parent / "assets/styles.json"
KINDS = {".mp4", ".webm", ".mov", ".mkv"}


def ident(f):
    m = re.search(r"\[([\w-]{6,})\](?:\.\w+)*$", f.name)
    return m.group(1) if m else f.stem


def videos(root):
    return [f for f in sorted((root / "References").rglob("*")) if f.suffix.lower() in KINDS]


def measure(f, dest):
    name = re.sub(r"[^\w-]", "_", ident(f))
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                             capture_output=True, text=True, check=True).stdout)
    r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostats", "-i", str(f), "-filter_complex",
                        f"[0:v]split=3[a][b][c];[a]fps=20/{d},scale=270:480,setsar=1,tile=10x2:padding=4[sheet];"
                        f"[b]fps=8/{d},scale=540:960,setsar=1,tile=4x2:padding=4[close];[c]scale=270:-2,select='gt(scene,0.25)',showinfo[cuts]",
                        "-map", "[sheet]", "-frames:v", "1", "-update", "1", str(dest / f"{name}-sheet.jpg"),
                        "-map", "[close]", "-frames:v", "1", "-update", "1", str(dest / f"{name}-close.jpg"),
                        "-map", "[cuts]", "-f", "null", "-", "-map", "0:a?", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    if r.returncode:
        return f"{f.name}\n   FAILED: {r.stderr.strip().splitlines()[-1]}"
    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    loud = re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", r.stderr, re.M)
    return (f"{f.parent.name} [{ident(f)}] {f.name[:70]}\n   {d:.0f}s, {len(cuts)} hard cuts (first at {', '.join(f'{c:.1f}' for c in cuts[:3]) or 'none'}), "
            f"{loud[-1] if loud else '?'} LUFS, sheets: {dest / name}-sheet.jpg, -close.jpg")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--all", action="store_true")
    a = p.parse_args()
    root = a.folder.resolve()
    known = {i: style for style, ids in matches(root).items() for i in ids}
    found = videos(root)
    if not found:
        print("No reference videos in References/. That is fine: all built-in styles work without them.")
        return
    new = [f for f in found if a.all or ident(f) not in known]
    print(f"{len(found)} reference videos, {len(new)} to look at.")
    if new:
        dest = root / "References/Style Sheet/new"
        dest.mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(8) as ex:
            for line in ex.map(lambda f: measure(f, dest), new):
                print(line, flush=True)


if __name__ == "__main__":
    main()
