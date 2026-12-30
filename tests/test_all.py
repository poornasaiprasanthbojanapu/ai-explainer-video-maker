#!/usr/bin/env python3
"""Does the skill work on this computer? Makes tiny videos in a temporary folder and spends no credits.

Usage: test_all.py [--quick] [--video te|kn|en] [--examples] [--blender] [--keep]
--quick: everything but drawing videos.  --video: only the video in that language.  --examples: only the example shots of styles 18-30.
--blender: also one 3D shot.  --keep: leave the folder for a look
"""
import argparse, base64, contextlib, hashlib, http.server, io, json, os, subprocess, sys, tempfile, threading, traceback, types
from pathlib import Path

K = Path(__file__).resolve().parent.parent / "scripts"
sys.dont_write_bytecode = True
sys.path.insert(0, str(K))
import places

LINES = {"en": ["This bridge lifts by itself!", "But how does it work?"],
         "te": ["ఈ బ్రిడ్జి పైకి లేస్తుంది!", "కానీ ఇది ఎలా పనిచేస్తుంది?"],
         "kn": ["ಈ ಸೇತುವೆ ಮೇಲಕ್ಕೆ ಏಳುತ್ತದೆ!", "ಆದರೆ ಇದು ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ?"]}
FOLDER = {"en": "English", "te": "Telugu", "kn": "Kannada"}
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
    p = root / "Projects" / (lang + "".join(w.capitalize() for w in style.replace(":", "-").split("-")))      # camelCase, such as teColorToon
    (p / "shots").mkdir(parents=True)
    write(p / "lines.json", {"style": style, "lines": [
        {"id": f"s0{i + 1}", "text": x, "hi": [x.split()[1]], "label": "660", "label_xy": [500, 700], "title": x.split()[0] if style != "real-footage" else "", "sfx": ["pop-medium-in", {"name": "whoosh-fast-soft", "at": .3}, {"name": "impact-light-firm", "at": .7}, {"name": "rain", "at": 0}, {"name": "spring-short", "at": 1}][:5 * i]} for i, x in enumerate(LINES[lang])], **more})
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

    voices(root)
    libraries(root, p)
    sources(root)
    if not a.quick:
        script("style_board", root)
        examples(root)
        videos(root, a, list(LINES))
    end(root, a)


def sources(root):
    """A script is ready only with two independent sources for every claim; the texts name them, and are short."""
    f = root / "claims.md"
    row = "| Claim | Source says | Links | Why reliable | Checked on | Result |\n|---|---|---|---|---|---|\n| It lifts 17 m | 17 m | {} | PIB: the government | today | {} |\n"
    one, two = "https://www.pib.gov.in/a", "https://www.typsa.com/b"
    for links, result, fails in ((f"{one} ; {two}", "Confirmed", None), (one, "Confirmed", "1 independent"), (f"{one} ; https://pib.gov.in/c", "Confirmed", "1 independent"),
                                 (f"{one} ; https://en.wikipedia.org/wiki/B", "Confirmed", "1 independent"), (f"{one} ; https://facts.blogspot.com/b", "Confirmed", "1 independent"), (f"{one} ; {two}", "Not sure", "not ready"),
                                 ("https://pmc.ncbi.nlm.nih.gov/articles/PMC1 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC2", "Confirmed", None)):
        f.write_text(row.format(links, result), encoding="utf-8")
        script("sources", f, fails=fails)
    f.write_text(row.format(f"{one} ; {two}", "Confirmed") + f"| Oldest of all | - | {one} | - | today | Cut |\n", encoding="utf-8")
    expect("sources: a cut claim is left out, the rest is listed", "typsa.com: " + two in script("sources", f, "--list"))
    f.write_text(row.format(f"{one} ; {two}", "Confirmed").replace("PIB: the government", ""), encoding="utf-8")
    script("sources", f, fails="Why reliable")
    f.write_text("| # | Voice |\n|---|---|\n| 1 | Hello |\n", encoding="utf-8")
    script("sources", f, fails="No table of claims")
    import handover
    end = "\n\n#a #b #c"
    expect("a description without sources is not finished", any("Sources" in x for x in handover.description("It lifts." + end)) and
           not list(handover.description(f"It lifts.\n\nSources:\nPIB: {one}\nTYPSA: {two}" + end)))
    p = root / "credits"
    p.mkdir()
    credit = "Photo: Asha Rao, CC BY 4.0, https://example.org/p"
    said = f"It lifts.\n\nSources:\nPIB: {one}\nTYPSA: {two}\n\nCredits:\n{credit}" + end
    expect("no credits are asked for when none are owed", not list(handover.uncredited(p, "youtubeDescription.txt", "It lifts.")))
    (p / "credits.txt").write_text(credit + "\n", encoding="utf-8")
    expect("a credit that is owed must be in the texts", not list(handover.uncredited(p, "youtubeDescription.txt", said)) and not list(handover.description(said)) and
           list(handover.uncredited(p, "youtubeDescription.txt", said.replace("Asha Rao", ""))) and list(handover.uncredited(p, "instagramCaption.txt", "It lifts." + end)) and
           not list(handover.caption("It lifts.\nCredits: Asha Rao" + end)))
    expect("a link in the credits is not a source", list(handover.description(f"It lifts.\n\nSources:\nPIB: {one}\n\nCredits:\n{credit}" + end)))
    (p / "credits.txt").unlink()
    write(p / "lines.json", {"voice": "piper:te_IN-venkatesh-medium"})
    expect("a voice that asks for a credit is noticed", list(handover.uncredited(p, "youtubeDescription.txt", said)))
    expect("an Instagram caption is one line", not list(handover.caption("It lifts." + end)) and list(handover.caption("It lifts.\nWhy?" + end)))


def libraries(root, p):
    """The free sound libraries, against a stand-in on this disk: no internet."""
    import sounds as s
    far, home = root / "far", root / "Assets/sounds"
    (far / "a").mkdir(parents=True)
    ff("-f", "lavfi", "-i", "sine=400:d=0.5", "-af", "adelay=300:all=1", far / "a/DoorCreak_01.wav")
    ff("-f", "lavfi", "-i", "anullsrc=d=0.5", far / "a/Silent_Door.wav")
    (far / "a/Bad_Door.wav").write_text("not a sound")
    rows = [{"file": f"a/{f}.wav", "label": f, "original": "", "license": lic, "duration": .8, "sha256": sha or hashlib.sha256((far / f"a/{f}.wav").read_bytes()).hexdigest()}
            for f, lic, sha in (("DoorCreak_01", "CC0-1.0", ""), ("Silent_Door", "CC0-1.0", ""), ("Bad_Door", "CC0-1.0", "0" * 64))]
    write(far / "list.json", [*rows, {**rows[0], "file": "a/Credit_Door.wav", "license": "CC-BY-4.0"}])
    s.places.SOUND_LISTS = root / "lists"
    s.LIBRARIES = {"soundbook": ("https://example.org", (far / "list.json").as_uri(), far.as_uri() + "/", s._soundbook), "gone": ("x", (far / "no.json").as_uri(), "x", s._alvana)}
    with contextlib.redirect_stderr(io.StringIO()) as said:
        d = s.online()
    ids = {v["path"][2:-4]: n for n, v in d.items()}
    expect("sound libraries: one that is away does not stop the others; none that needs a credit", "gone cannot be reached" in said.getvalue() and sorted(ids) == ["Bad_Door", "DoorCreak_01", "Silent_Door"])
    expect("sound libraries: found by the start of a word", s.look(["door", "creak"], d) == [ids["DoorCreak_01"]] and not s.look(["oor"], d))

    def bring(n):
        try:
            with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
                s.get([n], root)
            return out.getvalue()
        except SystemExit as e:
            return str(e.code)

    name = bring(ids["DoorCreak_01"]).split("  ")[0]
    f, know = s.find(name, root)
    expect("sound libraries: the sound arrives with its level and its hit", f and f.parent == home / "online" and abs(know.get("sync", 0) - .3) < .03 and -30 <= know.get("db", 99) <= 5)
    expect("sound libraries: a changed or silent file is not kept", "not the file" in bring(ids["Bad_Door"]) and "no sound" in bring(ids["Silent_Door"]) and "not in the free" in bring("soundbook:x")
           and sorted(x.name for x in (home / "online").iterdir()) == sorted([f.name, "sources.json"]))

    real, asked = s.subprocess.run, []

    def earshot(cmd, **k):
        """Stands in for Earshot: a sound for every wish but a unicorn."""
        if cmd[0] != "uvx":
            return real(cmd, **k)
        asked.append(cmd)
        if "make" not in cmd:
            return types.SimpleNamespace(returncode=int("--offline" in cmd and "ready" not in reply))
        s.places.shutil.copy(far / "a/DoorCreak_01.wav", cmd[cmd.index("-o") + 1])
        guess = "\nalso (the pick is a guess: earshot makes no unicorn)" if "unicorn" in cmd[cmd.index("make") + 1] else ""
        return types.SimpleNamespace(returncode=0, stderr="", stdout=json.dumps({"summary": f"x.wav: door/creak (0.8 s, clean){guess}", "sound": "door/creak"}))

    def wish(want, seconds=None, download=False):
        s.subprocess.run, which = earshot, s.places.shutil.which
        s.places.shutil.which = lambda n: n
        try:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                s.make(want, seconds, root, download)
            return out.getvalue()
        except SystemExit as e:
            return str(e.code)
        finally:
            s.subprocess.run, s.places.shutil.which = real, which

    reply = []
    expect("Earshot asks before it downloads", "--download" in wish("a door") and len(asked) == 1 and "--offline" in asked[0])
    reply.append("ready")
    made = wish("a door creaking", 2).split("  ")[0]
    expect("Earshot makes a sound of the asked length", s.find(made, root)[1].get("what") == "a door creaking" and asked[-1][asked[-1].index("--dur") + 1] == "2")
    expect("Earshot without such a sound says so and keeps nothing", "no such sound" in wish("a unicorn") and not [x for x in (home / "online").iterdir() if "unicorn" in x.name or x.name == "making.wav"])
    l = json.loads((p / "lines.json").read_text(encoding="utf-8"))
    l["lines"][1]["sfx"] = {"name": name, "at": 1}
    write(p / "lines.json", l)
    expect("a shot without a sound is named", "No sound in: s01." in script("build_edit", p, "--force"))
    expect("sound libraries: the sound is in the video", "sfx-doorcreak-01" in (p / "edit/index.html").read_text(encoding="utf-8"))
    l["lines"][0]["sfx"], l["lines"][1]["sfx"] = "pop-medium-in", [{"name": "pop-medium-in", "at": x} for x in (0, 1)]
    write(p / "lines.json", l)
    said = script("build_edit", p, "--force")
    expect("the same sound three times is named", "pop-medium-in (3x)" in said and "No sound in" not in said)


def voices(root):
    """Cartesia and Piper, against stand-ins: no account, no download, no credits."""
    import voiceover as v
    v.CARTESIA_KEY, v.VOICES = root / "cartesia-key.txt", root / "voices"
    asked, reply = [], {"marks": True, "end": True}

    class Service(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            q = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            asked.append((q, self.headers["Authorization"], self.headers["Cartesia-Version"]))
            self.send_response(200), self.end_headers()
            words = q["transcript"].split()
            half = base64.b64encode(b"\x10\x20" * (11025 * len(words))).decode()   # half a second a word, in two parts
            rows = [{"type": "chunk", "data": half}]
            if reply["marks"]:
                rows.append({"type": "timestamps", "word_timestamps": {"words": words, "start": [i / 2 for i in range(len(words))], "end": [i / 2 + .4 for i in range(len(words))]}})
            rows += [{"type": "chunk", "data": half}] + [{"type": "done"}] * reply["end"]
            self.wfile.write("".join(f"event: x\ndata: {json.dumps(r, ensure_ascii=False)}\n\n" for r in rows).encode())

        def log_message(self, *_):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Service)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    v.CARTESIA = f"http://127.0.0.1:{server.server_port}/tts/sse"

    def make(name, voice, lang, *flags):
        p = root / "Projects" / name
        p.mkdir(exist_ok=True)
        write(p / "lines.json", {"voice": voice, "lines": [{"id": f"s0{i + 1}", "text": x} for i, x in enumerate(LINES[lang])]})
        argv, sys.argv, said = sys.argv, ["voiceover.py", str(p), *flags], io.StringIO()
        try:
            with contextlib.redirect_stdout(said):
                v.main()
        except SystemExit as e:
            return str(e.code), None
        finally:
            sys.argv = argv
        return said.getvalue(), json.loads((p / "timing.json").read_text(encoding="utf-8"))

    def good(t, lang):
        words = [w for s in t["shots"] for w in s["words"]] if t else []
        return [w["text"] for w in words] == [w for l in LINES[lang] for w in l.split()] and all(w["end"] > w["start"] for w in words) \
            and all(x["start"] <= y["start"] for x, y in zip(words, words[1:]))

    said, _ = make("cartesia-te", "cartesia:abc", "te")
    expect("Cartesia without a key says where it goes", "cartesia-key.txt" in said and not asked)
    v.CARTESIA_KEY.write_text("test-key-only\n")
    for lang in LINES:
        said, t = make(f"cartesia-{lang}", "cartesia:abc", lang)
        expect(f"Cartesia in {lang}", good(t, lang) and asked[-1][0]["language"] == lang and asked[-1][1] == "Bearer test-key-only" and asked[-1][2] and "test-key-only" not in said)
    n = len(asked)
    said, t = make("cartesia-te", "cartesia:abc", "te")
    expect("Cartesia is not paid twice for the same text", good(t, "te") and len(asked) == n)
    reply["marks"] = False
    expect("Cartesia without word times", good(make("cartesia-no-times", "cartesia:abc", "kn")[1], "kn"))
    reply["end"] = False
    expect("Cartesia stopping halfway saves nothing", "nothing was saved" in make("cartesia-half", "cartesia:abc", "en")[0]
           and not list((root / "Projects/cartesia-half").glob("cartesia-*")))
    server.shutdown()

    piper = "te_IN-venkatesh-medium"
    expect("Piper asks before it downloads", "--download" in make("piper-te", f"piper:{piper}", "te")[0] and not v.VOICES.exists())
    expect("Piper refuses a wrong name", "not a Piper voice name" in make("piper-te", "piper:../x", "te", "--download")[0])
    v.VOICES.mkdir()
    for f in (f"{piper}.onnx", f"{piper}.onnx.json"):
        (v.VOICES / f).write_text("{}")
    sound = types.SimpleNamespace(sample_channels=1, sample_width=2, sample_rate=22050, audio_int16_bytes=b"\x10\x20" * 33075)
    sys.modules["piper_tts"] = types.SimpleNamespace(SynthesisConfig=lambda **k: k, PiperVoice=types.SimpleNamespace(
        load=lambda f: types.SimpleNamespace(synthesize=lambda text, syn_config: iter([sound]))))
    t = make("piper-te", f"piper:{piper}", "te")[1]
    expect("Piper: every line starts where its sound starts", good(t, "te") and abs(t["shots"][1]["words"][0]["start"] - 1.72) < 0.01)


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
        script("finish", p)
        expect("a second one gets a name of its own", (root / f"Exports/{FOLDER[lang]}/{p.name}/{p.name}V2.mp4").exists())
        expect(f"{lang} video is in Exports", (root / f"Exports/{FOLDER[lang]}/{p.name}/{p.name}.mp4").exists())
        (p / "thumb").mkdir()
        write(p / "thumb/thumbs.json", {"thumbs": [{"id": "a", "art": "s02@0.5", "lines": LINES[lang][0].split()[:2]}]})
        script("thumbnail", p)
        script("thumbnail", p, "--export", "a")
        script("thumbnail", p, "--export", "a")
        expect("the thumbnail before is kept", len(list((p / "thumb/before").iterdir())) == 2)
        script("handover", p, fails="to finish")            # the texts are not there yet
        expect("an unfinished video is not called ready", not list((root / "Exports").rglob("ready.json")))
        out, words = root / f"Exports/{FOLDER[lang]}/{p.name}", LINES[lang][1]
        for name, text in (("youtubeTitle", words), ("youtubeDescription", f"{words}\n\nSources:\nNASA: https://www.nasa.gov/a\nBritannica: https://www.britannica.com/b\n\n#one #two #{LINES[lang][0].split()[1]}"), ("youtubeTags", "bridge, how it lifts"),
                           ("instagramCaption", f"{words}\n\n#one #two #{LINES[lang][0].split()[1]}")):
            (out / f"{name}.txt").write_text(text + "\n", encoding="utf-8")
        script("handover", p)
        ready = json.loads((out / "ready.json").read_text(encoding="utf-8"))
        expect("the finished video is called ready", ready["language"] == FOLDER[lang] and (out / ready["video"]).exists())
        done = p / "finish.json"
        good = done.read_text(encoding="utf-8")
        write(done, {**json.loads(good), "failed": ["no black gaps"]})
        script("handover", p, fails="to finish")            # a video that failed a check is not finished
        expect("a failed check takes the sign away", not (out / "ready.json").exists())
        done.write_text(good, encoding="utf-8")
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
