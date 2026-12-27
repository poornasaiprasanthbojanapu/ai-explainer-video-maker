#!/usr/bin/env python3
"""Does the skill work on this computer? Makes tiny videos in a temporary folder and spends no credits.

Usage: test_all.py [--quick] [--video te|kn|en] [--examples] [--blender] [--keep]
--quick: everything but drawing videos.  --video: only the video in that language.  --examples: only the example shots of styles 18-30.
--blender: also one 3D shot.  --keep: leave the folder for a look
"""
import argparse, json, os, subprocess, sys, tempfile, traceback
from pathlib import Path

K = Path(__file__).resolve().parent.parent / "scripts"
sys.dont_write_bytecode = True
sys.path.insert(0, str(K))
import places

LINES = {"en": ["This bridge lifts by itself!", "But how does it work?"],
         "te": ["ఈ బ్రిడ్జి పైకి లేస్తుంది!", "కానీ ఇది ఎలా పనిచేస్తుంది?"],
         "kn": ["ಈ ಸೇತುವೆ ಮೇಲಕ್ಕೆ ಏಳುತ್ತದೆ!", "ಆದರೆ ಇದು ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ?"]}
TSX = 'import React from "react";\nimport { Stage, Count } from "./kit";\nexport default () => <Stage><Count to={100} /></Stage>;\n'
PY = 'from bl_kit import *\ns = setup()\nsky(); sun()\nbox((4, 2, 1), (0, 0, 3), mat("#E5383B"))\ncamera([(1, (30, -46, 10), (0, 0, 6), 35), (s.frame_end, (24, -38, 16), (0, 0, 9), 35)])\nfinish()\n'
bad = []


def script(name, *a, fails=None):
    """Run one of our scripts. fails: a word that its message must have when it is meant to refuse."""
    r = subprocess.run([sys.executable, str(K / f"{name}.py"), *map(str, a)], capture_output=True, text=True)
    said = (r.stdout + r.stderr).strip()
    ok = fails in said and r.returncode and "Traceback" not in said if fails else r.returncode == 0
    if not ok:
        bad.append(name)
    print(f"{'PASS' if ok else 'FAIL'}  {name} {' '.join(str(x) for x in a if str(x).startswith('--'))}" + (f" refuses: {fails}" if fails else ""), flush=True)
    if not ok:
        print("      " + "\n      ".join(said.splitlines()[-15:]))
        if os.environ.get("GITHUB_ACTIONS"):                # readable on the public page of the run
            print(f"::error title={name}::" + "%0A".join(said.splitlines()[-25:]).replace("\r", ""))
    return said


def expect(name, ok):
    print(f"{'PASS' if ok else 'FAIL'}  {name}", flush=True)
    if not ok and os.environ.get("GITHUB_ACTIONS"):
        print("::error title=expect::" + name.replace("\n", "%0A"))
    bad.extend([] if ok else [name])


def ff(*a):
    r = subprocess.run([places.tool("ffmpeg"), "-y", "-v", "error", *map(str, a)], capture_output=True, text=True)
    if r.returncode:
        raise OSError("ffmpeg: " + r.stderr[-900:])


def write(f, d):
    f.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def project(root, lang, style, **more):
    """Two lines, a recording of two sounds with a pause, and a photo and a clip as shots."""
    p = root / "Projects" / f"{lang}-{style.replace(':', '-')}"
    (p / "shots").mkdir(parents=True)
    write(p / "lines.json", {"style": style, "lines": [
        {"id": f"s0{i + 1}", "text": x, "hi": [x.split()[1]], "label": "660", "label_xy": [500, 700], "title": x.split()[0] if style != "real-footage" else "", "sfx": ["pop-medium-in"][:i]} for i, x in enumerate(LINES[lang])], **more})
    ff("-f", "lavfi", "-i", "sine=300:d=1.6", "-f", "lavfi", "-i", "anullsrc=d=0.5", "-f", "lavfi", "-i", "sine=350:d=1.6", "-filter_complex", "concat=n=3:v=0:a=1", p / "own.wav")
    script("voiceover", p, "--audio", p / "own.wav")
    ff("-f", "lavfi", "-i", "testsrc2=s=1200x900:d=1", "-frames:v", 1, p / "shots/s01.jpg")
    ff("-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30:d=4", "-pix_fmt", "yuv420p", p / "shots/s02.mp4")
    return p


def main():
    a = argparse.ArgumentParser()
    for x in ("--quick", "--examples", "--blender", "--keep"):
        a.add_argument(x, action="store_true")
    a.add_argument("--video", choices=list(LINES))
    a = a.parse_args()
    print(f"{places.system()}, Python {sys.version.split()[0]}\n")
    root = Path(tempfile.mkdtemp(prefix="వీడియో ವಿಡಿಯೋ it's "))         # a folder with a space, a quote and Indian letters
    if a.examples:
        examples(root)
        end(root, a)
    if a.video:
        videos(root, a, [a.video])
        end(root, a)
    expect("doctor answers", "This computer" in subprocess.run([sys.executable, str(K / "doctor.py")], capture_output=True, text=True).stdout)
    expect("setup_tools answers", "This computer" in subprocess.run([sys.executable, str(K / "setup_tools.py")], capture_output=True, text=True).stdout)
    script("sounds", "train")
    script("references", root)

    p = project(root, "te", "cutaway-world")
    script("render_shots", p, "--stills")
    script("render_shots", p)
    styles = json.loads((K.parent / "assets/styles.json").read_text(encoding="utf-8"))
    for lang in LINES:
        for s in [*styles, "lemo:whiteboard"]:
            d = json.loads((p / "lines.json").read_text(encoding="utf-8"))
            d["style"] = s
            t = json.loads((p / "timing.json").read_text(encoding="utf-8"))
            for l, shot, text in zip(d["lines"], t["shots"], LINES[lang]):
                l["text"] = shot["text"] = text
                shot["words"] = [{"text": w, "start": shot["start"] + .1 + .2 * i, "end": shot["start"] + .28 + .2 * i} for i, w in enumerate(text.split())]
            write(p / "lines.json", d), write(p / "timing.json", t)
            r = subprocess.run([sys.executable, str(K / "build_edit.py"), str(p), "--force"], capture_output=True, text=True)
            page = (p / "edit/index.html").read_text(encoding="utf-8")
            if r.returncode or f'lang="{lang}"' not in page or LINES[lang][0].split()[0] not in (p / "edit/compositions/captions.html").read_text(encoding="utf-8"):
                expect(f"style {s} in {lang}: {r.stderr[-300:]}", False)
    expect(f"{len(styles) + 1} styles in {len(LINES)} languages", not bad)

    e = root / "Projects/wrong"
    e.mkdir()
    script("voiceover", e, fails="is not there")
    (e / "lines.json").write_text('{"lines": [}', encoding="utf-8")
    script("voiceover", e, fails="not valid JSON")
    write(e / "lines.json", {"voice": "x", "lines": [{"id": "s 1", "text": "hello"}]})
    script("voiceover", e, fails="file name")
    script("build_edit", e, fails="voiceover.py first")
    script("make_video", e, fails="build_edit.py first")
    script("finish", e, fails="is not there")

    if not a.quick:
        script("style_board", root)
        examples(root)
        videos(root, a, list(LINES))
    end(root, a)


def examples(root):
    """Every example in references/examples belongs to a style and can be drawn."""
    files = sorted((K.parent / "references/examples").glob("*.tsx"))
    styles = json.loads((K.parent / "assets/styles.json").read_text(encoding="utf-8"))
    new = {k for k, st in styles.items() if st["n"] >= 18}
    expect("one example for each style from 18 on", {f.stem for f in files} == new)
    p = root / "Projects/examples"
    (p / "shots/art").mkdir(parents=True)
    square = lambda x, y, d: {"type": "Polygon", "coordinates": [[[x, y], [x + d, y], [x + d, y + d], [x, y + d], [x, y]]]}
    write(p / "shots/art/countries.json", {"type": "FeatureCollection", "features": [       # two simple lands stand in for the real map
        {"type": "Feature", "properties": {"NAME": "Russia"}, "geometry": square(40, 40, 30)},
        {"type": "Feature", "properties": {"NAME": "United States of America"}, "geometry": square(-110, 30, 20)}]})
    for f in files:
        (p / "shots" / f.name).write_bytes(f.read_bytes())
    write(p / "timing.json", {"fps": 6, "frames": 24 * len(files), "shots": [{"id": f.stem, "start": i * 4, "end": i * 4 + 4, "frames": 24, "text": "x", "words": []} for i, f in enumerate(files)]})
    script("render_shots", p, "--stills")
    expect("all examples are drawn", (p / "stills/sheet.jpg").exists())


def videos(root, a, langs):
    for lang, style in (("te", "color-toon"), ("kn", "flat-infographic"), ("en", "real-footage")):
        if lang not in langs:
            continue
        p = project(root, lang, style)
        if lang == "kn":
            (p / "shots/s01.jpg").unlink()
            (p / "shots/s01.tsx").write_text(TSX, encoding="utf-8")
        if lang == "en" and a.blender:
            (p / "shots/s01.jpg").unlink()
            (p / "shots/s01.py").write_text(PY, encoding="utf-8")
        script("render_shots", p)
        script("build_edit", p)
        script("make_video", p)
        script("finish", p)
        expect(f"{lang} video is in Exports", (root / f"Exports/{p.name}/{p.name}.mp4").exists())
        (p / "thumb").mkdir()
        write(p / "thumb/thumbs.json", {"thumbs": [{"id": "a", "art": "s02@0.5", "lines": LINES[lang][0].split()[:2]}]})
        script("thumbnail", p)
        script("thumbnail", p, "--export", "a")
        script("handover", p, fails="to finish")            # the texts are not there yet
        out, words = root / f"Exports/{p.name}", LINES[lang][1]
        (out / f"{p.name}-youtube.txt").write_text(f"TITLE\n{words}\n\nDESCRIPTION\n{words}\n\n#one #two #{LINES[lang][0].split()[1]}\n\nTAGS\nbridge, lift\n", encoding="utf-8")
        (out / f"{p.name}-instagram.txt").write_text(f"{words}\n\n#one #two #{LINES[lang][0].split()[1]}\n", encoding="utf-8")
        script("handover", p)


def end(root, a):
    print(f"\n{'All passed.' if not bad else f'{len(bad)} FAILED: ' + ', '.join(bad)}")
    if a.keep or bad:
        print(root)
    else:
        import shutil
        shutil.rmtree(root, ignore_errors=True)       # made above, by this test
    sys.exit(bool(bad))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        why = traceback.format_exc()
        if os.environ.get("GITHUB_ACTIONS"):
            print("::error title=crash::" + "%0A".join(why.splitlines()[-25:]))
        sys.exit(why)
