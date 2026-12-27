#!/usr/bin/env python3
"""The 99 film styles of Lemo-Opuscar (github.com/lemomo-ai/lemo-opuscar), a separate free library that this skill can use.

Usage: lemo.py install                     download it to ~/lemo-opuscar with its tools (about 400 MB), after the user's yes
       lemo.py list                        all styles: number, name, what for, category
       lemo.py board VIDEO_FOLDER          -> "References/Style Sheet/lemo-1.jpg" to lemo-3.jpg: a picture of every style
       lemo.py demo STYLE                  its example source, to learn techniques from (after your own shot plan)
       lemo.py render PROJECT [--stills | --draft] [--workers 3]
                                           film/index.html -> stills/sheet.jpg, or clips/<id>.mp4 for build_edit.py
"""
import argparse, html, json, os, shutil, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from places import browser, load, tool

LIB = Path(os.environ.get("LEMO_OPUSCAR_HOME") or Path.home() / "lemo-opuscar")
REPO, VERSION = "https://github.com/lemomo-ai/lemo-opuscar.git", "439b98a"      # the version this skill was tried with
KEEP = ["/*", "!/styles/*/demo/", "!/styleboard/", "!/docs/"]
SETUP = LIB / "plugin/skills/lemo-opuscar/scripts/setup.sh"


def ready():
    return (LIB / "AGENTS.md").exists() and (LIB / "node_modules/.lemo-ok").exists() and (LIB / ".venv/.lemo-core").exists()


def shell(*c):
    sh = shutil.which("sh") or next((p for p in ("C:/Program Files/Git/bin/sh.exe",) if Path(p).exists()), None)
    if not sh:
        sys.exit("Git for Windows is needed first: https://git-scm.com/download/win")
    subprocess.run([sh, str(SETUP), *c], cwd=LIB, check=True)


def install():
    git = lambda *c: subprocess.run(["git", "-C", str(LIB), *c], check=True)
    if not (LIB / "AGENTS.md").exists():
        if LIB.exists() and any(LIB.iterdir()):
            sys.exit(f"{LIB} exists but is something else. Set LEMO_OPUSCAR_HOME to another folder.")
        subprocess.run(["git", "clone", "--quiet", "--filter=blob:none", "--no-checkout", REPO, str(LIB)], check=True)
        git("sparse-checkout", "set", "--no-cone", *KEEP)
        git("checkout", "--quiet", "--detach", VERSION)
    shell("deps")
    print("ready" if ready() else "not complete, see above")


def styles():
    """In the order of the library's own index, numbered L1 to L99."""
    if not (LIB / "styles").is_dir():
        sys.exit("Lemo-Opuscar is not installed. After the user's yes: lemo.py install")
    index = (LIB / "styles/README.md").read_text(encoding="utf-8")
    out = []
    for f in (LIB / "styles").glob("*/style.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        at = index.find(f"]({f.parent.name}/STYLE.md)")
        if at >= 0:
            out.append((at, {"slug": f.parent.name, "name": d["en"], "group": d["category_en"], "for": d.get("uses", []),
                             "colors": d.get("colors"), "art": "image-generation" in d.get("needs", [])}))
    return [{**d, "n": i} for i, (_, d) in enumerate(sorted(out, key=lambda x: x[0]), 1)]


def find(name):
    k = name.removeprefix("lemo:").strip().lower()
    hit = [s for s in styles() if k in (s["slug"], s["name"].lower(), f"l{s['n']}", str(s["n"]))]
    if not hit:
        sys.exit(f"No Lemo-Opuscar style {name}. See: lemo.py list")
    return hit[0]


def board(root):
    dest = root.resolve() / "References/Style Sheet"
    dest.mkdir(parents=True, exist_ok=True)
    every = styles()
    if not all((LIB / f"styles/{s['slug']}/poster.jpg").exists() for s in every):
        subprocess.run(["git", "-C", str(LIB), "sparse-checkout", "add", "/styles/*/poster.jpg"], check=True)
    groups = {}
    for s in every:
        groups.setdefault(s["group"], []).append(s)
    names = list(groups)
    exe = browser()
    if not exe:
        sys.exit("HyperFrames' browser is missing. Run: hyperframes doctor")
    for i in range(3):
        body, high = "", 110
        for g in names[i * 5:i * 5 + 5]:
            cards = "".join(f'<div><img src="{(LIB / "styles" / s["slug"] / "poster.jpg").as_uri()}"><b><i>L{s["n"]}</i>{html.escape(s["name"])}{" ✦" if s["art"] else ""}</b>'
                            f'<small>{html.escape(", ".join(s["for"][:2]))}</small></div>' for s in groups[g])
            body += f"<h2>{html.escape(g)}</h2><section>{cards}</section>"
            high += 78 + 366 * -(-len(groups[g]) // 4)
        page, png = dest / f".lemo-{i + 1}.html", dest / f".lemo-{i + 1}.png"
        page.write_text(f"""<!doctype html><meta charset="utf-8"><style>
body {{ margin: 0; width: 1840px; padding: 0 30px; background: #F3F4F6; color: #14161C; font-family: Inter, "Noto Sans", sans-serif; }}
h1 {{ margin: 0; padding: 26px 0 6px; font-size: 44px; line-height: 60px; }} h2 {{ margin: 0; font-size: 32px; line-height: 78px; height: 78px; }}
section {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 0 20px; }} section div {{ height: 366px; overflow: hidden; }}
img {{ width: 100%; aspect-ratio: 16/9; object-fit: cover; border-radius: 12px; display: block; }}
b {{ display: block; margin-top: 8px; font-size: 25px; line-height: 34px; white-space: nowrap; }} i {{ font-style: normal; background: #14161C; color: #fff; border-radius: 8px; padding: 1px 9px; margin-right: 9px; }}
small {{ font-size: 20px; color: #59606E; white-space: nowrap; }}</style><h1>Lemo-Opuscar styles, sheet {i + 1} of 3</h1>{body}""", encoding="utf-8")
        subprocess.run([exe, "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files", "--virtual-time-budget=9000",
                        f"--window-size=1900,{high}", f"--screenshot={png}", page.as_uri()], capture_output=True, timeout=90)
        if not png.exists():
            sys.exit("The browser did not draw the sheet.")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(png), "-q:v", "3", "-update", "1", "-frames:v", "1", str(dest / f"lemo-{i + 1}.jpg")], check=True)
        page.unlink(), png.unlink()     # made just above
        print(dest / f"lemo-{i + 1}.jpg")


def render(root, stills, draft, workers):
    root = root.resolve()
    film, t = root / "film", load(root / "timing.json")
    if not (film / "index.html").exists():
        sys.exit(f"Write {film / 'index.html'} first: see references/lemo.md")
    if not ready():
        sys.exit("Lemo-Opuscar is not installed. After the user's yes: lemo.py install")
    shutil.copy(root / "timing.json", film / "timing.json")     # the page reads its times from here
    node, fps, size = tool("node"), t["fps"], "540x960" if draft else "1080x1920"
    if stills:
        dest = root / "stills"
        dest.mkdir(exist_ok=True)
        at = [round((s["start"] * fps + x) / fps, 3) for s in t["shots"] for x in (min(5, s["frames"] - 1), s["frames"] // 2, s["frames"] - 2)]
        for f in dest.glob("lemo_*"):
            f.unlink()                  # our own stills from the last look
        subprocess.run([node, "core/render/still.mjs", str(film), *map(str, at), "--size", "1080x1920", "--prefix", "lemo_", "--out", str(dest)], cwd=LIB, check=True)
        files = sorted((f for f in dest.glob("lemo_*") if f.suffix in (".png", ".jpg")), key=lambda f: float("".join(c for c in f.stem[5:].replace("_", ".") if c in "0123456789.").strip(".") or 0))
        lst = dest / "list.txt"
        lst.write_text("".join("file '" + str(f).replace("'", "'\\''") + "'\n" for f in files), encoding="utf-8")
        cols = min(6, len(files))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf", f"scale=360:-2,tile={cols}x{-(-len(files) // cols)}:padding=6",
                        "-frames:v", "1", "-update", "1", "-q:v", "2", str(dest / "sheet.jpg")], check=True)
        print(f"Sheet (3 frames per line, in order): {dest / 'sheet.jpg'}")
        return
    whole, dest = root / f"film-{'draft' if draft else 'final'}.mp4", root / ("draft" if draft else "clips")
    subprocess.run([node, "core/render/video.mjs", str(film), "--fps", str(fps), "--workers", str(workers), "--size", size, "--out", str(whole)], cwd=LIB, check=True)
    dest.mkdir(exist_ok=True)
    for s in t["shots"]:
        a = round(s["start"] * fps)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(whole), "-vf", f"trim=start_frame={a}:end_frame={a + s['frames']},setpts=PTS-STARTPTS,scale=in_range=auto:out_range=tv:out_color_matrix=bt709,format=yuv420p",
                        "-an", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-g", str(fps), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        str(dest / f"{s['id']}.mp4")], check=True)
        n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(dest / f"{s['id']}.mp4")],
                               capture_output=True, text=True).stdout.strip().strip(",") or 0)
        print(f"{s['id']}: {n} frames" + ("" if n == s["frames"] else f", but {s['frames']} are needed: is window.DUR the duration in timing.json?"))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("do", choices=["install", "list", "board", "demo", "render"])
    p.add_argument("what", nargs="?")
    p.add_argument("--stills", action="store_true")
    p.add_argument("--draft", action="store_true")
    p.add_argument("--workers", type=int, default=3)
    a = p.parse_args()
    if a.do in ("board", "demo", "render") and not a.what:
        p.error(f"{a.do} needs a folder or a style")
    if a.do == "install":
        install()
    elif a.do == "list":
        last = ""
        for s in styles():
            if s["group"] != last:
                last = s["group"]
                print(f"\n{last}")
            print(f"  L{s['n']} {s['name']}{' ✦' if s['art'] else ''} [{s['slug']}]: {', '.join(s['for'])}")
        print("\n✦ needs an image generator of the user's own.")
    elif a.do == "board":
        board(Path(a.what))
    elif a.do == "demo":
        shell("demo", find(a.what)["slug"])
    else:
        render(Path(a.what), a.stills, a.draft, a.workers)


if __name__ == "__main__":
    main()
