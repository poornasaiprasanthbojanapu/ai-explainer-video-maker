#!/usr/bin/env python3
"""Render Projects/<slug>/shots/: <id>.py with Blender, <id>.tsx with Remotion, or fit a clip or photo
(<id>.mp4, .mov, .webm, .jpg, .png, .webp) to the frame. Sized by timing.json.

Usage: render_shots.py PROJECT [--stills | --draft | --uhd] [--only s01,s02] [--jobs 2]
Finals go to clips/<id>.mp4, 4K (--uhd, 2160x3840) to clips-4k/. Shots whose code and length have not changed are skipped.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

KIT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(KIT))
from places import copy_fonts, load, REMOTION_WORK as WORK, blender, browser, tool

# Every shot has another entry file, so Remotion would clear the one shared cache each time, and two shots at once would stop each other.
NO_CACHE = "--bundle-cache=false"
REMOTION = KIT.parent / "assets/remotion"
ENTRY = """import React from "react";
import {{ Composition, registerRoot }} from "remotion";
import Shot from "./{id}";
registerRoot(() => <Composition id="shot" component={{Shot}} width={{1080}} height={{1920}} fps={{{fps}}} durationInFrames={{{frames}}} />);
"""


CLIPS, PHOTOS = (".mp4", ".mov", ".webm"), (".jpg", ".jpeg", ".png", ".webp")


def media(s, file, fps, mode, frames, clip):
    """Real footage, a photo or an AI clip: fill 9:16 and match the shot length. Returns an error text or None."""
    w, h = {"final": (1080, 1920), "uhd": (2160, 3840)}.get(mode, (540, 960))
    n = s["frames"]
    out = frames / "shot.mp4"
    if file.suffix.lower() in PHOTOS:
        # A slow push from the middle, on an enlarged picture so that the movement is not jerky.
        zoom = f"1+0.10*on/{n}" if int(hashlib.sha1(s["id"].encode()).hexdigest(), 16) % 2 else f"1.10-0.10*on/{n}"
        vf = (f"scale={w * 3}:{h * 3}:force_original_aspect_ratio=increase,crop={w * 3}:{h * 3},"
              f"zoompan=z='{zoom}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s={w}x{h}:fps={fps}")
        src = ["-i", str(file)]
    else:
        long = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "format=duration",
                                     "-of", "csv=p=0", str(file)], capture_output=True, text=True).stdout or 0) - s.get("from", 0)
        slow = max(1.0, (n / fps + 0.05) / max(long, 0.01))
        if slow > 1.3:
            return f"{file.name} gives {long:.1f}s but the shot needs {n / fps:.1f}s. Use a longer clip or split the line into two shots."
        vf = (f"setpts={slow:.4f}*(PTS-STARTPTS),fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,"
              f"crop={w}:{h}:x=(iw-ow)*{s.get('focus', 0.5)}:y=(ih-oh)/2")
        src = ["-ss", str(s.get("from", 0)), "-i", str(file)]
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", *src, "-vf", vf + ",setsar=1,format=yuv420p", "-frames:v", str(n), "-an",
                        "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-g", str(fps), str(out)], capture_output=True, text=True)
    if r.returncode:
        return r.stderr[-1500:]
    if mode == "stills":
        grab(out, n, frames)
    else:
        os.replace(out, clip)                # only a whole clip ever gets its final name


def grab(video, n, frames):
    for i in stills_of(n):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", f"select=eq(n\\,{i - 1})",
                        "-frames:v", "1", "-update", "1", str(frames / f"f{i:04d}.png")], check=True)


def stills_of(n):
    return sorted({min(5, n), (1 + n) // 2, n})


def remotion_setup():
    """One shared install, made the first time a project has a .tsx shot."""
    (WORK / "public").mkdir(parents=True, exist_ok=True)
    copy_fonts(WORK / "public")
    want = (REMOTION / "package.json").read_text()
    if not (WORK / "node_modules/remotion").exists() or (WORK / "package.json").read_text() != want:
        print("Installing Remotion (first time only)...", flush=True)
        (WORK / "package.json").write_text(want)
        subprocess.run([tool("npm"), "install", "--no-audit", "--no-fund", "--loglevel=error"], cwd=WORK, check=True)
    shutil.rmtree(WORK / "node_modules/.cache/webpack", ignore_errors=True)      # left by an older version of this skill


def remotion(root, s, fps, mode, frames, clip):
    """Render one .tsx shot. Returns an error text or None."""
    src = WORK / "src" / root.name / f"{mode}-{s['id']}"
    shutil.rmtree(src, ignore_errors=True)  # our own copy from the last run
    src.mkdir(parents=True)
    for f in [*REMOTION.glob("*.tsx"), *(root / "shots").glob("*.tsx")]:
        shutil.copy(f, src)
    if (root / "shots/art").is_dir():        # pictures and map outlines that shots import
        shutil.copytree(root / "shots/art", src / "art")
    (src / "entry.tsx").write_text(ENTRY.format(id=s["id"], fps=fps, frames=s["frames"]))
    out = frames / "shot.mp4"
    cmd = [tool("npx"), "remotion", "render", str(src / "entry.tsx"), "shot", str(out), "--codec=h264", "--crf=14", "--muted",
           "--color-space=bt709", "--pixel-format=yuv420p", NO_CACHE, f"--scale={dict(final=1, uhd=2).get(mode, 0.5)}", "--log=error"]
    shell = browser()
    if shell:
        cmd.append(f"--browser-executable={shell}")
    r = subprocess.run(cmd, cwd=WORK, capture_output=True, text=True)
    (frames / "log.txt").write_text(r.stdout + r.stderr)
    if r.returncode:
        return "\n".join((r.stdout + r.stderr).strip().splitlines()[-15:])
    if mode == "stills":
        grab(out, s["frames"], frames)
    else:
        os.replace(out, clip)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("project", type=Path)
    p.add_argument("--stills", action="store_true")
    p.add_argument("--draft", action="store_true")
    p.add_argument("--uhd", action="store_true", help="4K: about four times the pixels and time")
    p.add_argument("--only", default="")
    p.add_argument("--jobs", type=int, default=2, help="Blender processes sharing the GPU")
    a = p.parse_args()
    root = a.project.resolve()
    t = load(root / "timing.json")
    want = set(filter(None, a.only.split(",")))
    shots = [s for s in t["shots"] if not want or s["id"] in want]
    code_of = {s["id"]: next((f for x in (".py", ".tsx", *CLIPS, *PHOTOS) if (f := root / "shots" / f"{s['id']}{x}").exists()), None)
               for s in shots}
    missing = [i for i, f in code_of.items() if not f]
    if missing or not shots:
        sys.exit(f"No shot file for: {', '.join(missing) or a.only}")
    mode = "stills" if a.stills else "draft" if a.draft else "uhd" if a.uhd else "final"
    dest = root / {"stills": "stills", "draft": "draft", "final": "clips", "uhd": "clips-4k"}[mode]
    dest.mkdir(exist_ok=True)
    ids = {s["id"] for s in t["shots"]}
    shared = {x: b"".join(f.read_bytes() for f in sorted((root / "shots").glob(f"*{x}")) if f.stem not in ids)
              + kit.read_bytes() for x, kit in ((".py", KIT / "bl_kit.py"), (".tsx", REMOTION / "kit.tsx"))}
    shared[".tsx"] += (REMOTION / "styles.tsx").read_bytes() + (REMOTION / "popular.tsx").read_bytes() + b"".join(
        f.read_bytes() for f in sorted((root / "shots/art").rglob("*")) if f.is_file())
    if any(f.suffix == ".tsx" for f in code_of.values()):
        remotion_setup()

    def one(s):
        file = code_of[s["id"]]
        tag = hashlib.sha1(file.read_bytes() + shared.get(file.suffix, b"") + f"{s['frames']}{t['fps']}{s.get('from')}{s.get('focus')}".encode()).hexdigest()
        frames = root / "frames" / f"{s['id']}-{mode}"
        stamp, clip = frames / "tag", dest / f"{s['id']}.mp4"
        same = stamp.exists() and stamp.read_text() == tag
        if same and mode != "stills" and clip.exists():
            return s["id"], 0, None, True
        if frames.exists() and not same:
            shutil.rmtree(frames)  # our own frames, rendered from older code
        if mode != "stills":
            clip.unlink(missing_ok=True)     # ours, and out of date: a failed run must not leave the old picture in the video
        frames.mkdir(parents=True, exist_ok=True)
        stamp.write_text(tag)
        if file.suffix == ".tsx":
            t0 = time.time()
            err = remotion(root, s, t["fps"], mode, frames, clip)
            return s["id"], 0 if err else (time.time() - t0) / s["frames"], err, False
        if file.suffix not in (".py", ".tsx"):
            t0 = time.time()
            err = media(s, file, t["fps"], mode, frames, clip)
            return s["id"], 0 if err else (time.time() - t0) / s["frames"], err, False
        have = len(list(frames.glob("f*.png")))
        env = {**os.environ, "KIT_OUT": str(frames), "KIT_FRAMES": str(s["frames"]), "KIT_FPS": str(t["fps"]),
               "KIT_PERCENT": dict(final="100", uhd="200").get(mode, "50"), "KIT_BLUR": "0" if mode == "stills" else "1"}
        if mode not in ("final", "uhd"):
            env["KIT_SAMPLES"] = "24"
        if mode == "stills":
            env["KIT_STILLS"] = "1"
        t0 = time.time()
        r = subprocess.run([blender(), "-b", "--factory-startup", "--python-exit-code", "1", "--python-expr",
                            f"import sys; sys.path[:0]=[{str(KIT)!r},{str(root / 'shots')!r}]",
                            "--python", str(file)],
                           env=env, capture_output=True, text=True)
        (frames / "log.txt").write_text(r.stdout + r.stderr)
        got = sorted(frames.glob("f*.png"))
        need = len(stills_of(s["frames"])) if mode == "stills" else s["frames"]
        if r.returncode or len(got) < need:
            tail = [x for x in (r.stdout + r.stderr).splitlines() if x.strip()][-12:]
            return s["id"], 0, "\n".join([f"{len(got)}/{need} frames, see {frames / 'log.txt'}"] + tail), False
        per = (time.time() - t0) / max(1, len(got) - have)
        if mode != "stills":
            enc = subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(t["fps"]), "-i", str(frames / "f%04d.png"),
                                  "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p",
                                  "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                                  "-vf", "scale=out_color_matrix=bt709", "-g", str(t["fps"]), str(frames / "shot.mp4")],
                                 capture_output=True, text=True)
            if enc.returncode:
                return s["id"], 0, enc.stderr, False
            os.replace(frames / "shot.mp4", clip)
        return s["id"], per, None, False

    bad, pers = False, []
    with ThreadPoolExecutor(a.jobs) as ex:
        for sid, per, err, skip in ex.map(one, shots):
            print(f"{sid}: " + ("FAILED\n" + err if err else "unchanged" if skip else f"ok, {per:.2f}s per frame"), flush=True)
            bad |= bool(err)
            pers += [per] if per else []
    if mode == "stills" and not bad:
        files = [f for s in shots for f in sorted((root / "frames" / f"{s['id']}-stills").glob("f*.png"))]
        lst = dest / "list.txt"
        lst.write_text("".join(f"file '{str(f).replace(chr(39), chr(39) + chr(92) + chr(39) * 2)}'\n" for f in files))
        cols = min(6, len(files))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf",
                        f"scale=360:-2,tile={cols}x{-(-len(files) // cols)}:padding=6,format=rgb24,setparams=color_primaries=bt709:color_trc=iec61966-2-1", "-frames:v", "1",
                        "-update", "1", "-q:v", "2", str(dest / "sheet.jpg")], check=True)
        print(f"Sheet (3 frames per shot, in order): {dest / 'sheet.jpg'}")
        print("Time a 5-second --draft of the heaviest shot for a render estimate; "
              "start-up dominates stills." if len(pers) < 1 else
              f"Rough upper bound for the full render: {sum(s['frames'] for s in t['shots']) * max(pers) * 1.6 / a.jobs / 60:.0f} min")
    sys.exit(bad)


if __name__ == "__main__":
    main()
