#!/usr/bin/env python3
"""Draw thumbnails and covers from Projects/<slug>/thumb/thumbs.json. How to design them: references/thumbnail.md

Usage: thumbnail.py PROJECT [--only a,b]          drafts to thumb/out/, with preview.jpg at phone size
       thumbnail.py PROJECT --export a            the chosen one, full size and under 2 MB, to Exports/<slug>/
"""
import argparse, hashlib, html, json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

KIT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(KIT))
from places import FONT, FONTS as FACES, language, load, REMOTION_WORK as WORK, blender, browser, tool
from render_shots import REMOTION, remotion_setup

SIZES = {"short": (1080, 1920), "wide": (1920, 1080)}
# Text must stay inside: left, top, right, bottom. short: the profile grid shows only the middle 3:4, and titles cover the bottom.
SAFE = {"short": (70, 265, 1010, 1500), "wide": (70, 60, 1850, 930)}
# Telugu family, weight, line height, the family for Latin letters and digits, extra thickness, height, width in %, Latin size
FONTS = {"block": ("Anek Telugu", 800, 1.3, "Anek Telugu", 0.018, 1.32, 80, 1), "square": ("Dhurjati", 400, 1.12, "Archivo Black", 0.02, 1.2, 100, 0.8),
         "anek": ("Anek Telugu", 800, 1.18, "Anek Telugu", 0.012, 1, 100, 1),
         "baloo": ("Baloo Tammudu 2", 800, 1.22, "Baloo Tammudu 2", 0.012, 1, 100, 1), "noto": ("Noto Sans Telugu", 900, 1.3, "Archivo Black", 0, 1, 100, 0.95),
         "ramabhadra": ("Ramabhadra", 400, 1.32, "Archivo Black", 0.02, 1, 100, 0.8), "serif": ("Noto Serif Telugu", 900, 1.35, "Playfair Display", 0, 1, 100, 1),
         "brush": ("Akaya Telivigala", 400, 1.2, "Akaya Telivigala", 0.03, 1, 100, 1)}
# The nearest Kannada family for each. The first four are sisters of the Telugu ones, by the same makers.
KANNADA = {"Anek Telugu": "Anek Kannada", "Baloo Tammudu 2": "Baloo Tamma 2", "Noto Serif Telugu": "Noto Serif Kannada", "Akaya Telivigala": "Akaya Kanadaka",
           "Noto Sans Telugu": "Noto Sans Kannada", "Dhurjati": "Anek Kannada", "Ramabhadra": "Baloo Tamma 2"}
WEB_KN = ("https://fonts.googleapis.com/css2?family=Baloo+Tamma+2:wght@400..800&family=Noto+Serif+Kannada:wght@900"
          "&family=Akaya+Kanadaka&family=Noto+Sans+Kannada:wght@900&family=Archivo+Black&family=Playfair+Display:wght@900&display=block")
WEB = ("https://fonts.googleapis.com/css2?family=Baloo+Tammudu+2:wght@400..800"
       "&family=Ramabhadra&family=Dhurjati&family=Akaya+Telivigala&family=Noto+Sans+Telugu:wght@900&family=Archivo+Black&family=Playfair+Display:wght@900&family=Noto+Serif+Telugu:wght@900&display=block")
ENTRY = """import React from "react"; import {{ Still, registerRoot }} from "remotion"; import Art from "./{name}";
registerRoot(() => <Still id="art" component={{Art}} width={{{w}}} height={{{h}}} />);
"""


def run(cmd, **k):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **k)
    if r.returncode:
        sys.exit("\n".join((r.stdout + r.stderr).strip().splitlines()[-15:]))
    return r.stdout


def art(root, name, size, out):
    """The picture behind the words: hero.py (Blender), hero.tsx (Remotion), a photo in thumb/, or a moment of a shot: s01@1.2"""
    w, h = SIZES[size]
    if "@" in name:
        sid, at = name.split("@")
        clip = root / "clips" / f"{sid}.mp4"
        if not clip.exists():
            sys.exit(f"{clip} is not there. Render the shots first.")
        png = out / f"{sid}-{at}.png"
        run(["ffmpeg", "-y", "-v", "error", "-ss", at, "-i", clip, "-frames:v", "1", "-update", "1", png])
        return png
    file = root / "thumb" / name
    if not file.exists():
        sys.exit(f"{file} is not there.")
    if file.suffix not in (".py", ".tsx"):
        return file
    helpers = [f for d in (root / "shots", root / "thumb") if d.is_dir() for f in sorted(d.glob(f"*{file.suffix}"))]
    kits = [KIT / "bl_kit.py"] if file.suffix == ".py" else sorted(REMOTION.glob("*.tsx"))
    tag = hashlib.sha1(size.encode() + file.read_bytes() + b"".join(f.read_bytes() for f in [*helpers, *kits])).hexdigest()[:10]
    png = out / f"{file.stem}-{size}-{tag}.png"
    if png.exists():
        return png
    if file.suffix == ".tsx":
        remotion_setup()
        src = WORK / "src" / root.name / f"thumb-{file.stem}-{size}"
        shutil.rmtree(src, ignore_errors=True)       # our own copy from the last run
        src.mkdir(parents=True)
        for f in [*kits, *helpers]:
            shutil.copy(f, src)
        for d in (root / "shots/art", root / "thumb/art"):
            if d.is_dir():
                shutil.copytree(d, src / "art", dirs_exist_ok=True)
        (src / "entry.tsx").write_text(ENTRY.format(name=file.stem, w=w, h=h))
        shell = browser()
        run([tool("npx"), "remotion", "still", src / "entry.tsx", "art", png, "--scale=2", "--log=error",
             *([f"--browser-executable={shell}"] if shell else [])], cwd=WORK)
        return png
    tmp = out / f"tmp-{file.stem}-{size}"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    env = {**os.environ, "KIT_OUT": str(tmp), "KIT_FRAMES": "1", "KIT_FPS": "30", "KIT_PERCENT": "150", "KIT_SAMPLES": "128", "KIT_BLUR": "0",
           "THUMB_W": str(w), "THUMB_H": str(h)}
    env.pop("KIT_STILLS", None)
    r = subprocess.run([blender(), "-b", "--factory-startup", "--python-exit-code", "1", "--python-expr",
                        f"import sys; sys.path[:0]=[{str(KIT)!r},{str(root / 'shots')!r},{str(root / 'thumb')!r}]", "--python", str(file)],
                       env=env, capture_output=True, text=True)
    got = sorted(tmp.glob("f*.png"))
    if r.returncode or not got:
        sys.exit("\n".join([x for x in (r.stdout + r.stderr).splitlines() if x.strip()][-15:]))
    got[0].rename(png)
    shutil.rmtree(tmp)
    return png


def rich(text):
    """*word* takes the accent colour. Letters are drawn twice: a dark body with depth behind, a clean gradient face in front."""
    parts = [(p[1:-1], "hi") if p.startswith("*") and p.endswith("*") and len(p) > 2 else (p, "") for p in re.split(r"(\*[^*]+\*)", text) if p]
    latin = re.compile(r"([\x21-\x7e₹]+)")
    split = lambda p, c: "".join(f'<b class="{c}{" la" if latin.search(x) else ""}">{html.escape(x)}</b>'      # Latin runs may need a smaller size
                                 for x in latin.split(p) if x)
    layer = lambda k: f'<span class="{k}">' + "".join(split(p, c) for p, c in parts) + "</span>"
    return layer("under") + layer("face")


def helper(p, accent):
    """Small extra elements: arrow, ring, badge, pill, cross, tick, spark, and art for topic graphics."""
    kind, (x, y), c = p["type"], p["xy"], p.get("color", accent)
    s, rot = p.get("size", 100), p.get("tilt", 0)
    box = f"left:{x}px;top:{y}px;rotate:{rot}deg;"
    if kind == "arrow":                                        # a fat curved arrow from xy to "to"
        (x2, y2), bend = p["to"], p.get("bend", 0.25)
        mx, my = (x + x2) / 2 - (y2 - y) * bend, (y + y2) / 2 + (x2 - x) * bend
        a = f"M{x} {y}Q{mx} {my} {x2} {y2}"
        import math
        t = math.atan2(y2 - my, x2 - mx)
        q = lambda d, r: (x2 + r * math.cos(t + d), y2 + r * math.sin(t + d))
        head = "M%.0f %.0fL%.0f %.0fL%.0f %.0f" % (*q(2.45, s * .62), x2, y2, *q(-2.45, s * .62))
        w = s * 0.2
        return ('<svg class="h">' + "".join(f'<path d="{d}" stroke="{k}" stroke-width="{n}"/>' for k, n in (("#0B0E18", w * 1.9), ("#fff", w * 1.45), (c, w))
                                            for d in (a, head)) + "</svg>")
    if kind == "ring":
        return f'<svg class="h"><ellipse cx="{x}" cy="{y}" rx="{s}" ry="{p.get("ry", s)}" stroke="#0B0E18" stroke-width="30"/><ellipse cx="{x}" cy="{y}" rx="{s}" ry="{p.get("ry", s)}" stroke="{c}" stroke-width="17"/></svg>'
    if kind in ("badge", "pill"):
        return f'<div class="h {kind}" style="{box}font-size:{s}px;background:{c};color:{p.get("ink", "#10131F")}"><b>{html.escape(p["text"])}</b></div>'
    if kind in ("cross", "tick"):
        d = "M28 28L72 72M72 28L28 72" if kind == "cross" else "M24 53L43 71L77 32"
        c = p.get("color", "#FF3B30" if kind == "cross" else "#22C55E")
        return f'<div class="h" style="{box}"><svg width="{s}" height="{s}" viewBox="0 0 100 100" style="filter:drop-shadow(0 8px 14px #0008)"><circle cx="50" cy="50" r="46" fill="{c}" stroke="#fff" stroke-width="7"/><path d="{d}" stroke="#fff" stroke-width="13" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg></div>'
    if kind == "art":                                          # a topic graphic of our own: an .svg or .png in thumb/
        return f'<div class="h" style="{box}"><img src="../{html.escape(p["file"])}" style="display:block;width:{s}px;filter:drop-shadow(0 12px 16px #0009)"></div>'
    if kind == "spark":
        rays = "".join(f'<path d="M50 26V8" transform="rotate({a} 50 50)"/>' for a in range(0, 360, 45))
        return f'<div class="h" style="{box}"><svg width="{s}" height="{s}" viewBox="0 0 100 100" stroke="{c}" stroke-width="8" stroke-linecap="round">{rays}</svg></div>'
    sys.exit(f"Unknown helper: {kind}")


def page(t, picture, size):
    w, h = SIZES[size]
    l, top, r, b = SAFE[size]
    fam, weight, lh, latin, fat, tall, stretch, small = FONTS[t.get("font", "anek")]
    kn = language(" ".join(x["t"] if isinstance(x, dict) else x for x in t["lines"])) == "kn"
    if kn:
        fam, latin, weight = KANNADA[fam], KANNADA.get(latin, latin), 800 if fam in ("Dhurjati", "Ramabhadra") else weight
    accent, ink = t.get("accent", "#FFD60A"), t.get("ink", "#0A0D1A")
    place = t.get("text", {})
    x0, y0 = place.get("xy", (l, top + 15))
    wide = place.get("width", r - x0)
    align = place.get("align", "center" if size == "short" else "left")
    shade = {"top": "linear-gradient(180deg,{0}F2 0%,{0}B0 24%,{0}00 48%)", "left": "linear-gradient(90deg,{0}F2 0%,{0}B0 34%,{0}00 62%)",
             "bottom": "linear-gradient(0deg,{0}F2 0%,{0}A0 26%,{0}00 50%)", "none": "none"}[t.get("shade", "top" if size == "short" else "left")].format(ink)
    rows = [x if isinstance(x, dict) else {"t": x} for x in t["lines"]]       # a line may have its own weight and largest size
    lines = "".join(f'<div class="ln" data-max="{x.get("max", 0)}" style="font-weight:{x.get("weight", weight)}">{rich(x["t"])}</div>' for x in rows)
    kick = f'<div class="kick"><b>{html.escape(t["kicker"])}</b></div>' if t.get("kicker") else ""
    return f"""<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="{WEB_KN if kn else WEB}"><style>
@font-face {{ font-family: "Anek Telugu"; src: url("{(FONT.parent / "AnekTelugu.ttf").as_uri()}"); font-weight: 100 800; font-stretch: 75% 125%; }}
@font-face {{ font-family: "Anek Kannada"; src: url("{(FONT.parent / "AnekKannada.ttf").as_uri()}"); font-weight: 100 800; font-stretch: 75% 125%; }}
@font-face {{ font-family: Fallback; src: url("{FONT.as_uri()}"); font-weight: 100 900; }}
@font-face {{ font-family: FallbackKn; src: url("{FACES["kannada.ttf"].as_uri()}"); font-weight: 400 700; }}
* {{ box-sizing: border-box; }} body {{ margin: 0; width: {w}px; height: {h}px; overflow: hidden; position: relative; background: {ink}; font-family: "{latin}", "{fam}", Fallback, FallbackKn, sans-serif; font-weight: {weight}; font-stretch: {stretch}%; }} .la {{ font-size: {small}em; }}
.pic {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: {t.get("focus", "50% 50%")}; filter: saturate(1.08) contrast(1.04); }}
.shade {{ position: absolute; inset: 0; background: {shade}; }}
.vig {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 55%, #0000 55%, {ink}99 115%); }}
#text {{ position: absolute; left: {x0}px; top: {y0}px; width: {wide}px; text-align: {align}; rotate: {place.get("tilt", 0)}deg; transform-origin: 50% 50%; }}
.ln {{ position: relative; display: block; width: max-content; font-size: 100px; line-height: {lh}; white-space: nowrap; margin-{"inline: auto" if align == "center" else "right: auto"}; }}
#text .ln:first-of-type {{ margin-top: .2em; }} .ln b {{ font-weight: inherit; }} .under, .face {{ display: block; white-space: pre; }}
.under {{ color: {ink}; -webkit-text-stroke: {.15 + fat:.3f}em {ink}; paint-order: stroke fill; stroke-linejoin: round; text-shadow: 0 .035em 0 {ink}, 0 .07em 0 {ink}, 0 .1em .16em #000A; }}
.face {{ position: absolute; inset: 0; }} .under, .face {{ transform: scaleY({tall}); }} .ln {{ padding: {(tall - 1) * .5:.2f}em 0; }} .face {{ padding: inherit; }}
.face b {{ padding: .3em 0; margin: -.3em 0; background: linear-gradient(180deg, #FFFFFF 42%, #D5DEEE 88%); -webkit-background-clip: text; background-clip: text; color: transparent; -webkit-text-stroke: {fat}em transparent; paint-order: stroke fill; stroke-linejoin: round; }}
.face b.hi {{ background-image: linear-gradient(180deg, color-mix(in srgb, {accent} 62%, white) 22%, {accent} 52%, color-mix(in srgb, {accent} 78%, #C22A00) 92%); }}
.kick {{ font-size: {place.get("kicker_size", 52)}px; line-height: 1.3; margin-bottom: 22px; }}
.kick b {{ display: inline-block; padding: 8px 32px 6px; border-radius: 60px; background: {accent}; color: {ink}; font-weight: inherit; }}
.h {{ position: absolute; }} svg.h {{ inset: 0; width: 100%; height: 100%; fill: none; stroke-linecap: round; stroke-linejoin: round; filter: drop-shadow(0 10px 14px #0007); }}
div.h {{ translate: -50% -50%; white-space: nowrap; line-height: 1.25; }}
.badge b, .pill b {{ font-weight: inherit; }}
.badge {{ padding: .12em .42em .06em; border-radius: .22em; border: .07em solid #fff; box-shadow: 0 .14em .3em #0009; }}
.pill {{ padding: .16em .7em .1em; border-radius: 2em; box-shadow: 0 .14em .3em #0009; }}
</style><img class="pic" src="{Path(picture).as_uri()}"><div class="shade"></div><div class="vig"></div>
{"".join(helper(p, accent) for p in t.get("helpers", []) if p.get("behind"))}<div id="text">{kick}{lines}</div>
{"".join(helper(p, accent) for p in t.get("helpers", []) if not p.get("behind"))}<script>
document.fonts.ready.then(async () => {{
  await document.fonts.load('{weight} {"condensed " if stretch < 90 else ""}100px "{fam}"', '{"ಅ" if kn else "అ"} A');
  const most = {place.get("max", 270 if size == "short" else 300)}, sizes = [];
  for (const n of document.querySelectorAll(".ln")) {{ const s = Math.min(+n.dataset.max || most, 100 * {wide} / (n.offsetWidth + 16)); n.style.fontSize = s + "px"; sizes.push(Math.round(s)); }}
  const q = (e) => {{ const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom].map(Math.round); }};
  const web = [...document.fonts].some((f) => f.family.replace(/"/g, "") === "{fam}" && f.status === "loaded");
  document.body.dataset.report = JSON.stringify({{ web, sizes, text: q(document.getElementById("text")), tags: [...document.querySelectorAll("div.h")].map(q) }});
}});</script>"""


def shoot(file, size, png, scale=1):
    w, h = SIZES[size]
    base = [browser(), "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files", "--virtual-time-budget=9000", f"--window-size={w},{h}"]
    subprocess.run([*base, f"--force-device-scale-factor={scale}", f"--screenshot={png}", file.as_uri()], capture_output=True, timeout=90)
    if not png.exists():
        sys.exit("The browser did not draw the thumbnail.")
    dom = subprocess.run([*base, "--dump-dom", file.as_uri()], capture_output=True, text=True, timeout=90).stdout
    m = re.search(r'data-report="([^"]*)"', dom)
    return json.loads(html.unescape(m.group(1))) if m else None


def check(t, rep, size):
    if not rep:
        return ["could not be measured: look at it closely"]
    out, (l, top, r, b) = [], SAFE[size]
    x0, y0, x1, y1 = rep["text"]
    if not rep["web"]:
        out.append("the chosen font did not load (no internet?): the plain Noto Sans was used")
    if x0 < l - 12 or x1 > r + 12 or y0 < top - 12 or y1 > b + 12:
        out.append(f"words leave the safe area {SAFE[size]}: {rep['text']}")
    if min(rep["sizes"]) < (110 if size == "short" else 100):
        out.append(f"a line is too small for a phone ({min(rep['sizes'])} px): use fewer words")
    words = len(" ".join(x["t"] if isinstance(x, dict) else x for x in t["lines"]).replace("*", "").split())
    if words > 6:
        out.append(f"{words} words: six at most, for a full question in three lines")
    for a, c, d, e in rep["tags"]:
        if a < 20 or c < (top - 12) or d > SIZES[size][0] - 20 or e > (1690 if size == "short" else 1060):
            out.append(f"a helper is cut off or outside the grid crop: {[a, c, d, e]}")
        if min(d, x1) - max(a, x0) > 25 and min(e, y1) - max(c, y0) > 45:
            out.append("a badge overlaps the words: check by eye")
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("project", type=Path)
    p.add_argument("--only", default="")
    p.add_argument("--export", default="")
    a = p.parse_args()
    root = a.project.resolve()
    cfg = load(root / "thumb/thumbs.json")
    if not browser():
        sys.exit("HyperFrames' browser is missing. Run: hyperframes doctor")
    out = root / "thumb/out"
    out.mkdir(exist_ok=True)
    pick = set(filter(None, (a.export or a.only).split(",")))
    jobs = [t for t in cfg["thumbs"] if not pick or t["id"] in pick]
    if not jobs:
        sys.exit(f"No thumbnail called {a.export or a.only}")
    for t in jobs:
        for x in t.get("helpers", []):
            if x["type"] == "art" and not (root / "thumb" / x["file"]).exists():
                sys.exit(f"{root / 'thumb' / x['file']} is not there.")
    pictures = {}
    for t in jobs:                       # one after another: they share the graphics card and the Remotion folder
        k = (t["art"], t.get("size", "short"))
        if k not in pictures:
            pictures[k] = art(root, *k, out)

    def one(t):
        size = t.get("size", "short")
        f, png = out / f"{t['id']}.html", out / f"{t['id']}.png"
        f.write_text(page(t, pictures[t["art"], size], size))
        png.unlink(missing_ok=True)      # our own last draft
        return t, size, png, shoot(f, size, png, 2 if a.export else 1)

    with ThreadPoolExecutor(3) as ex:
        done = list(ex.map(one, jobs))
    for t, size, png, rep in done:
        bad = check(t, rep, size)
        print(f"{t['id']}: " + ("ok" if not bad else "LOOK\n  - " + "\n  - ".join(bad)))
        if a.export:
            dest = root.parent.parent / "Exports" / root.name
            dest.mkdir(parents=True, exist_ok=True)
            n, jpg = 2, dest / f"{root.name}-thumb-{t['id']}.jpg"
            while jpg.exists():
                n, jpg = n + 1, dest / f"{root.name}-thumb-{t['id']}-v{n}.jpg"
            for q in (2, 3, 4, 6, 8, 11, 15):
                run(["ffmpeg", "-y", "-v", "error", "-i", png, "-q:v", q, "-frames:v", "1", "-update", "1", jpg])
                if jpg.stat().st_size < 1_950_000:
                    break
            print(f"  {jpg} ({jpg.stat().st_size / 1e6:.1f} MB)")
    if not a.export:
        cells = "".join(f'<figure><img src="{png.name}" style="height:560px"><figcaption>{html.escape(t["id"])}</figcaption></figure>'
                        f'<figure><img class="s" src="{png.name}" style="width:{150 if size == "short" else 246}px;aspect-ratio:{"3/4" if size == "short" else "16/9"}"><figcaption>phone</figcaption></figure>'
                        for t, size, png, _ in done)
        f = out / "preview.html"
        f.write_text(f'<!doctype html><meta charset="utf-8"><style>body{{margin:0;padding:30px;background:#0F0F0F;color:#ddd;font:22px sans-serif;display:flex;gap:26px;align-items:flex-end}}figure{{margin:0;text-align:center}}img{{border-radius:14px;display:block;margin-bottom:10px}}.s{{object-fit:cover}}</style>{cells}')
        wide = 34 + sum((315 if s == "short" else 996) + 26 + (150 if s == "short" else 246) + 26 for _, s, _, _ in done) + 30
        subprocess.run([browser(), "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files", f"--window-size={wide},670",
                        f"--screenshot={out / 'preview.png'}", f.as_uri()], capture_output=True, timeout=60)
        run(["ffmpeg", "-y", "-v", "error", "-i", out / "preview.png", "-q:v", "2", "-frames:v", "1", "-update", "1", out / "preview.jpg"])
        print(out / "preview.jpg")


if __name__ == "__main__":
    main()
