#!/usr/bin/env python3
"""Draw the style sheet picture: captions made by the real caption code, beside frames from the user's references if there are any.

Usage: style_board.py VIDEO_FOLDER      -> "References/Style Sheet/style-sheet.jpg"
"""
import html, json, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_edit import STYLES, css, merged
from places import FONTS, browser, matches
from references import ident, videos

SAY = {"en": (["This", "bridge", "lifts", "itself!"], 1), "te": (["ఈ", "బ్రిడ్జి", "పైకి", "లేస్తుంది!"], 1),
       "kn": (["ಈ", "ಸೇತುವೆ", "ಮೇಲಕ್ಕೆ", "ಏಳುತ್ತದೆ!"], 1)}


def frame(job):
    f, at, to = job
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                             capture_output=True, text=True).stdout)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{d * at:.2f}", "-i", str(f), "-frames:v", "1",
                    "-vf", "scale=270:480:force_original_aspect_ratio=increase,crop=270:480,setsar=1,format=yuvj420p", "-update", "1", str(to)], check=True)


def sample(st, lang):
    c, (words, hot) = st["caption"], SAY[lang]
    words = words[:max(2, min(4, c["words"]))] if c["words"] > 1 else [words[hot]]
    hot = hot if len(words) > 1 else 0
    spans = []
    for i, w in enumerate(words):
        lit = i == hot and c["mode"] in ("keyword", "active")
        spans.append(f'<span class="w{" hi" if lit else ""}{" gr" if c["mode"] == "gradient" else ""}" data-t="{w}">{w}</span>')
    return f'<div class="cap{" te" if lang != "en" else ""}"><div class="in">{" ".join(spans)}</div></div>'


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    dest = root / "References/Style Sheet"
    tmp = dest / ".build"
    (tmp / "assets/fonts").mkdir(parents=True, exist_ok=True)
    for name, f in FONTS.items():
        shutil.copy(f, tmp / "assets/fonts" / name)
    files = {ident(f): f for f in videos(root)}
    match = matches(root)
    jobs, rows, sheets, face = [], [], [], ""
    for key in json.loads(STYLES.read_text()):
        st = merged({"style": key})
        n, k = st["n"], st["colors"]
        have = [files[r] for r in match.get(key, []) if r in files]
        pics = []
        for i in range(4 if have else 0):
            to = tmp / f"{key}-{i}.jpg"
            jobs.append((have[i % len(have)], (0.12, 0.38, 0.62, 0.84)[i], to))
            pics.append(f'<img src="{to.name}">')
        full = css(st)
        face = "".join(re.findall(r"@font-face \{.*?\}", full))
        rest = re.sub(r"@font-face \{.*?\}", "", full).replace("#root", ".r")
        sheets.append(f".s{n} {{ {rest} }}")
        chips = "".join(f'<i style="background:{x}"></i>' for x in (k["accent"], k["bg"], k["ink"], *k["extra"]))
        rows.append(f'<section class="s{n}"><div class="info"><h2><em>{n}</em>{html.escape(st["name"])}</h2><p>{html.escape(st["for"])}</p>'
                    f'<div class="chips">{chips}</div><small>Made with {st["make"].replace("-", " ")} · {st["transition"]} transitions</small></div>' +
                    (f'<div class="pics">{"".join(pics)}</div>' if pics else "") +
                    f'<div class="demo r" style="background:{k["bg"]}">{sample(st, "en")}{sample(st, "te")}{sample(st, "kn")}</div></section>')
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(frame, jobs))
    page = tmp / "board.html"
    page.write_text(f"""<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@800;900&family=Poppins:wght@600&family=Open+Sans:wght@800&display=block"><style>{face}{"".join(sheets)}
body {{ margin: 0; width: 1900px; background: #F3F4F6; color: #14161C; font-family: Inter, sans-serif; }}
h1 {{ margin: 36px 40px 8px; font-size: 46px; }}
section {{ display: flex; gap: 24px; margin: 24px 40px; padding: 22px; height: 420px; background: #fff; border-radius: 18px; }}
.info {{ width: 400px; }} h2 {{ margin: 0; font-size: 36px; line-height: 1.25; }}
h2 em {{ display: inline-block; width: 58px; height: 58px; margin-right: 14px; border-radius: 50%; background: #14161C; color: #fff; font-style: normal; text-align: center; line-height: 58px; }}
p {{ font-size: 25px; line-height: 1.4; }} .info small {{ font-size: 21px; color: #59606E; }}
.chips {{ margin: 18px 0; }} .chips i {{ display: inline-block; width: 44px; height: 44px; margin-right: 8px; border-radius: 10px; border: 1px solid #0002; }}
.pics {{ display: flex; gap: 10px; }} .pics img {{ height: 420px; width: 236px; border-radius: 10px; }}
section .demo.r {{ position: relative; inset: auto; flex: 1; border-radius: 12px; display: flex; flex-direction: column; justify-content: space-evenly; overflow: hidden; zoom: .5; }}
section .demo .cap {{ position: static; opacity: 1; width: auto; }}
</style><h1>Style sheet: pick a number</h1>{"".join(rows)}""")
    shell = browser()
    if not shell:
        sys.exit("HyperFrames' browser is missing. Run: hyperframes doctor")
    png = tmp / "board.png"
    subprocess.run([shell, "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files", "--virtual-time-budget=9000",
                    f"--window-size=1900,{130 + 488 * len(rows)}", f"--screenshot={png}", page.as_uri()], capture_output=True, timeout=60)
    if not png.exists():
        sys.exit("The browser did not draw the style sheet.")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(png), "-q:v", "2", "-update", "1", "-frames:v", "1", str(dest / "style-sheet.jpg")], check=True)
    shutil.rmtree(tmp)  # made above, by this script
    print(dest / "style-sheet.jpg")


if __name__ == "__main__":
    main()
