#!/usr/bin/env python3
"""clips/ + voice.wav + timing.json + lines.json -> a HyperFrames project in edit/ in the chosen style.

Usage: build_edit.py PROJECT [--force] [--draft | --uhd]

lines.json picks the style ("style": "cutaway-world"); every value of the preset in assets/styles.json can be
overridden there, for example {"caption": {"box": true, "size": 64}, "colors": {"accent": "#35E08E"}}.
"""
import argparse, hashlib, html, json, re, shutil, subprocess, sys, unicodedata
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from places import INDIC, JOIN, copy_fonts, font_css, language, load
from sounds import data as sound_list, find

HERE = Path(__file__).resolve().parent
STYLES = HERE.parent / "assets/styles.json"
SAFE_BOTTOM = 672          # below this YouTube and Instagram draw their own text and buttons
WIDTH = 840                # captions stay between x 120 and 960
esc = html.escape


def merged(cfg):
    presets = json.loads(STYLES.read_text())
    key = cfg.get("style", "cutaway-world")
    if key.startswith("lemo:"):         # the picture comes from the Lemo-Opuscar library, captions and sound from us
        presets[key] = {"n": 0, "name": key[5:], "for": "", "make": "lemo", "transition": "cut", "label": "stat",
                        "colors": {"accent": "#FFD93B", "ink": "#12131C", "bg": "#000000", "extra": ["#FFFFFF", "#FFFFFF", "#FFFFFF"]},
                        "caption": {"font": "Montserrat", "weight": 800, "size": 66, "mode": "keyword", "words": 3, "stroke": 9}}
    if key not in presets:
        sys.exit(f"Unknown style {key}. Choose from: {', '.join(presets)}")
    st = presets[key]
    for k in ("caption", "colors"):
        st[k] = {**st[k], **cfg.get(k, {})}
    for k in ("label", "transition", "progress"):
        if k in cfg:
            st[k] = cfg[k]
    if cfg.get("accent"):
        st["colors"]["accent"] = cfg["accent"]
    return st


def ems(text, upper=False):
    """Rough width in ems. Telugu and Kannada vowel signs and joined consonants take little or no room of their own."""
    w, joined = 0.0, False
    for c in text:
        kind = unicodedata.category(c)
        if INDIC.match(c):
            w += 0.12 if kind in ("Mn", "Mc") else 0.1 if joined else 0.82
            joined = c in JOIN
        else:
            w += 0.28 if c in " .,!'|:;" else 0.72 if upper or c.isupper() else 0.62
            joined = False
    return w


def groups(words, cap):
    """Captions break at punctuation, a pause, the word limit, or when they would not fit on two lines."""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        wide = ems(" ".join(x["text"] for x in cur + [nxt]) if nxt else "", cap.get("upper")) * cap["size"]
        if (nxt is None or len(cur) >= cap["words"] or re.search(r"[.!?,…।:]$", w["text"])
                or nxt["start"] - w["end"] > 0.25 or wide > WIDTH * 1.7):
            out.append(cur)
            cur = []
    return out


def outline(px, color):
    """-webkit-text-stroke is centred on the edge, so the visible outline is half of px."""
    return f"paint-order: stroke fill; -webkit-text-stroke: {px}px {color};"


def families(cap):
    return dict.fromkeys([cap["font"], "Anek Telugu", "Anek Kannada"])


def css(st):
    c, k = st["caption"], st["colors"]
    glow = "text-shadow: 0 6px 16px rgba(0,0,0,.5);"
    box = (f"background: {k['ink']}E8; border-radius: 24px; padding: 14px 34px 18px; box-shadow: 0 10px 30px rgba(0,0,0,.3);"
           if c.get("box") else "")
    text = glow if c.get("box") else outline(c["stroke"], k["ink"]) + glow
    if c.get("light"):      # a light picture, such as paper or a whiteboard: dark words with a white edge
        text = outline(c["stroke"] or 12, "#FFFFFF")
    if c["mode"] == "gradient":
        text = outline(c["stroke"], "#FFFFFF") + "filter: drop-shadow(0 6px 10px rgba(0,0,0,.45));"
    return f"""
{font_css(families(c), lambda name: f"assets/fonts/{name}")}
#root {{ position: absolute; inset: 0; font-family: "{c['font']}", "Anek Telugu", "Anek Kannada", sans-serif; text-align: center; color: {k["ink"] if c.get("light") else "#fff"}; }}
.cap {{ position: absolute; left: 120px; width: {WIDTH}px; bottom: {SAFE_BOTTOM}px; opacity: 0;
  font-size: {c['size']}px; font-weight: {c['weight']}; line-height: 1.3; text-wrap: balance;
  {'text-transform: uppercase; letter-spacing: -.01em;' if c.get('upper') else ''} }}
.cap.te {{ line-height: 1.5; }}
.cap .in {{ display: inline-block; {box} }}
.w {{ position: relative; display: inline-block; {'transform: skewX(-8deg);' if c['mode'] == 'gradient' else ''} {text} }}
.w.hi {{ color: {k['accent']}; }}
.w.gr::after {{ content: attr(data-t); position: absolute; left: 0; top: 0; padding: .2em 0; margin: -.2em 0; -webkit-text-stroke: 0; color: transparent;
  background: linear-gradient(180deg, {k['extra'][0]} 25%, {k['accent']} 75%); -webkit-background-clip: text; background-clip: text; }}
.over {{ position: absolute; opacity: 0; font-weight: 800; }}
.plate, .pill, .stat, .shout {{ left: 90px; right: 90px; top: 470px; }}
.low {{ top: 620px; }}
.plate b {{ display: inline-block; padding: 12px 36px 16px; border-radius: 10px; background: {k['extra'][-1]}; color: #1B1708; font-size: 72px; line-height: 1.3;
  box-shadow: 0 12px 30px rgba(0,0,0,.35); }}
.pill b {{ display: inline-block; padding: 14px 40px 18px; border-radius: 60px; background: {k['ink']}E0; border: 3px solid {k['accent']}; font-size: 60px; line-height: 1.35; }}
.stat b {{ display: block; font-size: 150px; font-weight: 900; line-height: 1.2; color: {k['accent']}; {outline(20, k['ink'])} }}
.shout b {{ display: block; font-size: 96px; font-weight: 900; line-height: 1.3; color: #FFD93B; text-transform: uppercase; {outline(18, k['ink'])} }}
.point {{ inset: 0; }}
.point b {{ position: absolute; white-space: nowrap; line-height: 1.3; }}
.leader b {{ font-size: 50px; font-weight: 800; letter-spacing: .02em; text-shadow: 0 3px 12px rgba(0,0,0,.8); }}
.doodle b {{ font-size: 78px; font-weight: 800; rotate: -5deg; text-shadow: 0 4px 14px rgba(0,0,0,.7); }}
.point svg {{ position: absolute; inset: 0; filter: drop-shadow(0 3px 6px rgba(0,0,0,.6)); }}
.tag {{ left: 120px; top: 296px; padding: 8px 26px 10px; border-radius: 40px; background: rgba(8,12,24,.72); font-size: 30px; font-weight: 700; letter-spacing: .03em; }}
.head {{ left: 90px; right: 90px; top: 370px; }}
.head small {{ display: block; font-size: 34px; font-weight: 700; letter-spacing: .14em; color: {k['accent']}; text-transform: uppercase; }}
.head b {{ display: block; font-size: 78px; font-weight: 700; line-height: 1.45; text-shadow: 0 6px 20px rgba(0,0,0,.6); }}
.head i {{ display: block; width: 150px; height: 6px; border-radius: 3px; margin: 10px auto 0; background: {k['accent']}; }}
.steps {{ left: 60px; right: 60px; top: 372px; display: flex; justify-content: center; gap: 14px; }}
.steps b {{ padding: 9px 24px 11px; border-radius: 40px; background: rgba(20,22,26,.72); border: 2px solid rgba(255,255,255,.35); font-size: 32px; }}
.steps b.on {{ background: {k['accent']}; border-color: #fff; color: #1a0d02; }}
#bar {{ position: absolute; left: 0; top: 0; height: 12px; width: 1080px; background: {k['accent']}; transform-origin: 0 50%; }}
"""


def pointer(kind, text, xy, sid, color):
    """A name with a line (leader) or a hand-drawn arrow (doodle) to the point xy, on the side with more room."""
    x, y = xy
    up = y > 620
    if kind == "doodle":
        lx, ly = min(max(x, 260), 760), y - 330 if up else y + 230
        a, b = (lx, ly + 105 if up else ly - 8), (x, y - 26 if up else y + 26)
        m = ((a[0] + b[0]) / 2 + (70 if x < 540 else -70), (a[1] + b[1]) / 2)
        h = 30 if up else -30
        shape = (f'<path d="M{a[0]:.0f} {a[1]:.0f} Q{m[0]:.0f} {m[1]:.0f} {b[0]:.0f} {b[1]:.0f}" pathLength="1"/>'
                 f'<path d="M{b[0] - 28:.0f} {b[1] - h:.0f} L{b[0]:.0f} {b[1]:.0f} L{b[0] + 28:.0f} {b[1] - h:.0f}" pathLength="1"/>')
        style, pos = f'fill="none" stroke="{color}" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"', "translateX(-50%)"
    else:
        right = x < 540
        lx, ly = (x + 130 if right else x - 130), y - 150 if up else y + 110
        a = (lx, ly + 72)
        far = lx + (1 if right else -1) * ems(text, True) * 50
        shape = (f'<path d="M{x:.0f} {y:.0f} L{a[0]:.0f} {a[1]:.0f} L{far:.0f} {a[1]:.0f}" pathLength="1"/>')
        style, pos = 'fill="none" stroke="#fff" stroke-width="4"', "none" if right else "translateX(-100%)"
    dot = "" if kind == "doodle" else f'<circle cx="{x}" cy="{y}" r="11" fill="{color}" stroke="#fff" stroke-width="4"/>'
    return (f'<div id="{sid}" class="over point {kind}"><svg width="1080" height="1920" viewBox="0 0 1080 1920">'
            f'<g {style} stroke-dasharray="1" stroke-dashoffset="0">{shape}</g>{dot}</svg>'
            f'<b style="left:{lx:.0f}px; top:{ly:.0f}px; transform:{pos}">{esc(text)}</b></div>')


def captions_html(t, st, cfg):
    """Everything drawn over the picture. Returns (html, number of captions)."""
    dur, fps, c, k = t["duration"], t["fps"], st["caption"], st["colors"]
    rows, js, n = [], [], 0
    gs = [(g, s) for s in t["shots"] for g in groups(s["words"], c)]
    for i, (g, s) in enumerate(gs):
        hi = [str(x).lower() for x in s.get("hi", [])]
        words = []
        for j, w in enumerate(g):
            on = c["mode"] == "keyword" and any(h in w["text"].lower() for h in hi)
            cls = "w" + (" hi" if on else "") + (" gr" if c["mode"] == "gradient" else "")
            words.append(f'<span class="{cls}" id="w-{i}-{j}" data-t="{esc(w["text"])}">{esc(w["text"])}</span>')
        widest = max(ems(w["text"], c.get("upper")) for w in g) * c["size"]
        room = WIDTH - (68 if c.get("box") else 0)
        small = f' style="font-size:{int(c["size"] * room / widest)}px"' if widest > room else ""
        te = " te" if INDIC.search("".join(w["text"] for w in g)) else ""
        rows.append(f'<div id="cap-{i}" class="cap{te}"{small}><div class="in">{" ".join(words)}</div></div>')
        a0 = max(0.1, g[0]["start"])
        nxt = gs[i + 1][0][0]["start"] if i + 1 < len(gs) else dur - 0.04
        b0 = max(a0 + 0.12, min(nxt, g[-1]["end"] + 0.5))
        js.append(f'show("#cap-{i}", {a0:.3f}, {b0:.3f}, {0.8 if c["words"] < 3 else 0.92});')
        if c["mode"] == "active":
            for j, w in enumerate(g):
                a = a0 if j == 0 else w["start"]
                b = g[j + 1]["start"] if j + 1 < len(g) else b0
                js.append(f'say("#w-{i}-{j}", {a:.3f}, {b:.3f});')
        n += 1
    for s in t["shots"]:
        low = " low" if s.get("title") else ""
        sid, a, b = s["id"], s["start"], s["start"] + s["frames"] / fps - 0.05
        if s.get("title"):
            rows.append(f'<div id="head-{sid}" class="over head"><small>{esc(s.get("kicker", ""))}</small><b>{esc(s["title"])}</b><i></i></div>')
            js.append(f'show("#head-{sid}", {a + 0.12:.3f}, {b:.3f}, 0.96);')
            js.append(f'tl.fromTo("#head-{sid} i", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.4, ease: "power3.out" }}, {a + 0.2:.3f});')
        if s.get("label"):
            kind, la = s.get("label_style", st["label"]), a + s.get("label_at", 0.25)
            lb = min(b, la + s["label_for"]) if s.get("label_for") else b
            if kind in ("leader", "doodle") and s.get("label_xy"):
                rows.append(pointer(kind, s["label"], s["label_xy"], f"lab-{sid}", k["accent"]))
                js.append(f'tl.fromTo("#lab-{sid} path", {{ strokeDashoffset: 1 }}, {{ strokeDashoffset: 0, duration: 0.35, stagger: 0.15, ease: "power2.out" }}, {la:.3f});')
            else:
                kind = "pill" if kind in ("leader", "doodle") else kind
                rows.append(f'<div id="lab-{sid}" class="over {kind}{low}"><b>{esc(s["label"])}</b></div>')
            js.append(f'show("#lab-{sid}", {la:.3f}, {lb:.3f}, 0.7);')
        if s.get("step"):
            pills = "".join(f'<b class="{"on" if i + 1 == s["step"] else ""}">{i + 1} {esc(x)}</b>' for i, x in enumerate(cfg.get("steps", [])))
            rows.append(f'<div id="step-{sid}" class="over steps">{pills}</div>')
            js.append(f'show("#step-{sid}", {a:.3f}, {b + 0.05:.3f}, 1);')
    if cfg.get("tag"):
        rows.append(f'<div id="tag" class="over tag">{esc(cfg["tag"])}</div>')
        js.append('tl.set("#tag", { opacity: 1 }, 0);')
    if st.get("progress"):
        rows.append('<div id="bar"></div>')
        js.append(f'tl.fromTo("#bar", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur:.3f}, ease: "none" }}, 0);')
    active = f'"{k["accent"]}"'
    base = f'"{k["ink"] if c.get("light") else "#ffffff"}"'
    return f"""<template>
<style>{css(st)}</style>
<div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{chr(10).join(rows)}
</div>
<script>
(() => {{
const tl = gsap.timeline({{ paused: true }});
const show = (id, a, b, from) => {{
  tl.fromTo(id, {{ opacity: 0, scale: from }}, {{ opacity: 1, scale: 1, duration: 0.13, ease: "back.out(2)" }}, a);
  tl.set(id, {{ opacity: 0 }}, b);
}};
const say = (id, a, b) => {{ tl.set(id, {{ color: {active} }}, a); tl.set(id, {{ color: {base} }}, b); }};
{chr(10).join(js)}
window.__timelines = window.__timelines || {{}};
window.__timelines["captions"] = tl;
}})();
</script>
</template>
""", n


def transitions(t, default):
    """The picture leaves one shot and enters the next with the same movement, so a cut feels like one camera."""
    out, fps = [], t["fps"]
    for i, s in enumerate(t["shots"]):
        if i == 0:
            continue
        kind, at, p = s.get("in", default), s["start"], t["shots"][i - 1]
        a, b, d = f'#v-{p["id"]}', f'#v-{s["id"]}', min(0.2, p["frames"] / fps / 4)
        if kind == "cut":
            continue
        moves = {"push": ("scale: 1.45, filter: 'blur(14px)'", "scale: 1.3, filter: 'blur(12px)'"),
                 "whip": ("yPercent: -16, scale: 1.35, filter: 'blur(26px)'", "yPercent: 16, scale: 1.35, filter: 'blur(26px)'"),
                 "fade": ("opacity: 0", "opacity: 0"),
                 "flash": None}
        if kind not in moves:
            sys.exit(f"{s['id']}: unknown transition {kind}. Use cut, {', '.join(moves)}.")
        if kind == "flash":
            out.append(f'tl.fromTo("#flash", {{ opacity: 0 }}, {{ opacity: 0.75, duration: 0.07, ease: "none" }}, {at - 0.07:.4f});')
            out.append(f'tl.to("#flash", {{ opacity: 0, duration: 0.2, ease: "power2.out" }}, {at:.4f});')
            out.append(f'tl.fromTo("{b}", {{ scale: 1.08 }}, {{ scale: 1, duration: 0.35, ease: "power3.out" }}, {at:.4f});')
            continue
        away, come = moves[kind]
        rest = "scale: 1, yPercent: 0, opacity: 1, filter: 'blur(0px)'"
        out.append(f'tl.fromTo("{a}", {{ {rest} }}, {{ {away}, duration: {d:.3f}, ease: "power3.in", immediateRender: false }}, {at - d:.4f});')
        out.append(f'tl.fromTo("{b}", {{ {come} }}, {{ {rest}, duration: {d * 1.5:.3f}, ease: "power3.out", immediateRender: false }}, {at:.4f});')
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("project", type=Path)
    p.add_argument("--force", action="store_true")
    p.add_argument("--draft", action="store_true", help="use draft/ clips")
    p.add_argument("--uhd", action="store_true", help="use clips-4k/")
    a = p.parse_args()
    root = a.project.resolve()
    t = load(root / "timing.json")
    cfg = load(root / "lines.json")
    st, now = merged(cfg), {l["id"]: l for l in cfg["lines"]}
    for s in t["shots"]:                      # labels and highlights may change after the voice was timed; words may not
        line = now.get(s["id"])
        if not line or line["text"] != s["text"]:
            sys.exit(f"{s['id']}: the script changed after the voice was made. Run voiceover.py again.")
        words = s["words"]
        keep = {k: s[k] for k in ("start", "frames")}
        s.clear()                             # so that a label taken out of lines.json is really gone
        s.update({**line, **keep, "words": words})
        if line.get("cap"):                   # the same words spelled another way, such as Telugu in English letters
            other = line["cap"].split()
            if len(other) != len(words):
                sys.exit(f"{s['id']}: cap has {len(other)} words, the spoken line has {len(words)}. They must match one to one.")
            for w, o in zip(words, other):
                w["text"] = o
        for old, new in cfg.get("show", {}).items():
            s["hi"] = s.get("hi", []) + ([new] if old in s.get("hi", []) else [])
            for w in words:
                w["text"] = w["text"].replace(old, new)

    clips, edit = root / ("draft" if a.draft else "clips-4k" if a.uhd else "clips"), root / "edit"
    lost = [s["id"] for s in t["shots"] if not (clips / f"{s['id']}.mp4").exists()]
    if lost:
        sys.exit(f"Render these first: {', '.join(lost)}")
    index, caps, stamp = edit / "index.html", edit / "compositions/captions.html", edit / ".generated"
    if index.exists() and not a.force:
        if not stamp.exists() or not caps.exists() or stamp.read_text() != index.read_text() + caps.read_text():
            sys.exit("edit/ was changed by hand. Use --force to replace index.html and captions.html.")
    for d in ("assets/fonts", "compositions"):
        (edit / d).mkdir(parents=True, exist_ok=True)
    copy_fonts(edit / "assets/fonts", families(st["caption"]))
    shutil.copy(root / "voice.wav", edit / "assets/voice.wav")
    dur, media, sounds, used, quiet = t["duration"], [], [], Counter(), []
    for i, s in enumerate(t["shots"]):
        shutil.copy(clips / f"{s['id']}.mp4", edit / f"assets/{s['id']}.mp4")
        media.append(f'<div class="v" id="v-{s["id"]}"><video id="{s["id"]}" class="clip" src="assets/{s["id"]}.mp4" muted playsinline '
                     f'data-start="{s["start"]:.4f}" data-duration="{s["frames"] / t["fps"]:.4f}" data-track-index="0"></video></div>')
        # one sound, or a list: "sfx": ["whoosh-fast-soft", {"name": "impact-light-firm", "at": 0.6, "vol": 0.4}]
        many = s["sfx"] if isinstance(s.get("sfx"), list) else [s["sfx"]] if s.get("sfx") else []
        quiet += [] if many else [s["id"]]
        if len(many) > 12:
            sys.exit(f"{s['id']} has {len(many)} sounds; 12 is the most for one shot")
        for j, x in enumerate(many):
            x = {"at": s.get("sfx_at", 0), "vol": s.get("sfx_vol")} | (x if isinstance(x, dict) else {"name": x})
            f, know = find(x["name"], root.resolve().parent.parent)
            if not f:
                near = [n for n in sound_list() if x["name"].split("-")[0] in n][:5]
                sys.exit(f"No sound effect {x['name']}. " + (f"Close to it: {', '.join(near)}. " if near else "") + "Look for one with: sounds.py <word>")
            used[x["name"]] += not (know.get("loop") or know.get("sec", 0) > 5)      # a background may come back
            own = "" if know else "-" + hashlib.sha1(x["name"].encode()).hexdigest()[:6]      # two folders may each hold a "pop"
            name = "sfx-" + "".join(c if c.isascii() and c.isalnum() else "-" for c in Path(x["name"]).stem) + own + f.suffix.lower()
            shutil.copy(f, edit / f"assets/{name}")
            vol = x["vol"] if x["vol"] is not None else 0.55 * 10 ** (know["db"] / 20) if "db" in know else 0.3
            at = s["start"] + x["at"] - know.get("sync", 0)      # the hit itself, not the start of the file, meets the moment
            skip = max(0, -at)
            sounds.append(f'<audio id="sfx-{s["id"]}{f"-{j}" if j else ""}" src="assets/{name}" data-start="{max(0, at):.4f}" '
                          + (f'data-media-start="{skip:.3f}" ' if skip > 0.02 else "") + f'data-track-index="{10 + (i % 2) * 12 + j}" data-volume="{vol:.2f}"></audio>')
    if cfg.get("music"):
        f = next((x for x in (root / cfg["music"], root.parent.parent / cfg["music"]) if x.exists()), None)
        if not f:
            sys.exit(f"Music not found: {cfg['music']} (path from the project or the video folder)")
        # Looped to the length of the video, faded at both ends, and turned down whenever the voice speaks.
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(f), "-i", str(root / "voice.wav"),
                        "-filter_complex", f"[0:a]aresample=48000,loudnorm=I=-26:TP=-6,afade=t=in:d=0.4,afade=t=out:st={max(0, dur - 1.2):.2f}:d=1.2[m];"
                        "[1:a]aresample=48000,apad[v];[m][v]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350[o]",
                        "-map", "[o]", "-t", f"{dur:.3f}", "-ar", "48000", "-ac", "2", str(edit / "assets/music.wav")], check=True)
        sounds.append(f'<audio id="music" src="assets/music.wav" data-start="0" data-track-index="5" data-volume="{cfg.get("music_vol", 0.9)}"></audio>')

    index.write_text(f"""<!doctype html>
<html lang="{language(" ".join(s["text"] for s in t["shots"]))}"><head><meta charset="utf-8"><title>{esc(root.name)}</title>
<meta name="viewport" content="width=1080, height=1920">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
html, body {{ margin: 0; background: #000; }}
#main {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {st['colors']['ink']}; }}
.v {{ position: absolute; inset: 0; }}
video {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
#flash {{ position: absolute; inset: 0; background: #fff; opacity: 0; z-index: 5; }}
#captions {{ position: absolute; inset: 0; z-index: 10; }}
</style></head><body>
<div id="main" data-composition-id="main" data-start="0" data-duration="{dur:.4f}" data-width="1080" data-height="1920" data-fps="{t['fps']}">
{chr(10).join(media)}
<div id="flash"></div>
<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{dur:.4f}" data-track-index="1" data-track-kind="captions"></div>
<audio id="voice" src="assets/voice.wav" data-start="0" data-track-index="2" data-volume="1"></audio>
{chr(10).join(sounds)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(transitions(t, st['transition']))}
window.__timelines["main"] = tl;
</script></body></html>
""")
    text, n = captions_html(t, st, cfg)
    caps.write_text(text)
    stamp.write_text(index.read_text() + caps.read_text())
    print(f"{edit}: style {cfg.get('style', 'cutaway-world')}, {len(t['shots'])} shots, {n} captions, {len(sounds)} sounds, {dur:.1f}s")
    if quiet:
        print(f"No sound in: {', '.join(quiet)}. Give each one what is seen to happen there: sounds.py <word>")
    often = [f"{n} ({c}x)" for n, c in used.items() if c > 2]
    if often:
        print(f"Heard too often: {', '.join(often)}. Take different ones")


if __name__ == "__main__":
    main()
