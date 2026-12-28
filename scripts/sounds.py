#!/usr/bin/env python3
"""Find a sound effect by what is seen or heard.

Usage: sounds.py train                    the skill's own sounds (and those of the media-use skill)
       sounds.py "water drop" --more      also every file in Assets/sounds/ of the video folder
       sounds.py "door creak" --online    also about 8,000 more in free libraries on the internet (CC0 or public domain, no credit)
       sounds.py --get soundbook:1a2b3c   bring one of those into Assets/sounds/online/ and print the name for lines.json
       sounds.py --make "footsteps on gravel" [--seconds 3]   let Earshot make it on this computer (open source, no credit)
       sounds.py --groups                 the groups and what is in them
Use the name in lines.json: "sfx": "train". A file from Assets/sounds/ is named by its path there: "sfx": "library/sounds/.../x.ogg".
"""
import argparse, array, csv, hashlib, io, json, math, re, subprocess, sys, urllib.parse, urllib.request
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import places

OWN = places.SKILL / "assets/sfx"
KINDS = (".mp3", ".wav", ".ogg", ".flac", ".m4a")
LIMIT = 30 * 2 ** 20                     # no sound effect is larger than this
RAW = "https://raw.githubusercontent.com/"
EARSHOT = "earshot @ git+https://github.com/Leonxlnx/earshot@613c86743cc912c1dbbbf7a8c54ac472184b5b05"      # MIT; what it makes is free to use without credit


# Free libraries on GitHub: {name: (page, list, folder of the files, reader)}. A fixed version of each, so that a later change there changes nothing here.
# A reader gives (path, words to search in, seconds, runs in a loop, sha256 or None). Only libraries whose sounds need no credit.
def _free_sfx(text):
    for r in csv.DictReader(io.StringIO(text)):
        take = re.search(r"-[2-9]\.\w+$|\.wav$", r["path"]) if r["source"] == "plinkfx" else None      # four takes in two formats: one is enough
        if r["source"] not in ("sfx-kit", "stargate-sample-pack", "plopsnd") and not take:            # the first is in this skill already, the others are musical notes
            yield r["path"], r["path"].split("/", 2)[2], float(r["duration_s"] or 0), bool(re.search("loop|ambien", r["path"], re.I)), r["sha256"]


def _alvana(text):
    for r in json.loads(text)["sfx"]:
        if r["lic"] == "CC0-1.0":
            yield r["file"], f"{r['id'][4:]} {' '.join(r['tags'])} {r.get('tone', '')}", r["dur"], bool(r.get("bed")), None


def _soundbook(text):
    for r in json.loads(text):
        if r["license"] == "CC0-1.0":
            yield r["file"], f"{r['label']} {r['original'].split('/')[-1]}", r["duration"], False, r["sha256"]


def _foleykit(text):
    for r in json.loads(text)["sounds"]:
        if r["license"] == "CC0-1.0":
            yield r["audio"], f"{r['id']}: {r['description']} {' '.join(r['tags'])}", r["seconds"], r["loop"], None


def _video_sfx(text):
    for style, kinds in json.loads(text)["sounds"].items():
        for kind, takes in kinds.items():
            for r in takes:
                yield r["file"], f"{kind} {style}", r["seconds"], False, None


_F, _A = "Robj1925/free-sfx-library/813cc8a0956de622a273504a2d173e1462894e3b/", "seyedpouramir/alvana-audio/2f72421901cab835406ea29e87a9d11702030551/"
_S, _V = "krillinai/SoundBook/0129582dbfac05bbc0462948a52bc678c7e6d0b8/", "ChrisWu132/video-sound-effects/86bad9f9c54fc021fadd68524e3d8073faf6aab6/public/"
_K = "https://rudqlsdla.github.io/foleykit/"
LIBRARIES = {
    "free-sfx": ("https://github.com/Robj1925/free-sfx-library", RAW + _F + "CATALOG.csv", RAW + _F, _free_sfx),
    "alvana": ("https://github.com/seyedpouramir/alvana-audio", RAW + _A + "index.json", RAW + _A, _alvana),
    "soundbook": ("https://github.com/krillinai/SoundBook", RAW + _S + "catalog.json", RAW + _S, _soundbook),
    "foleykit": ("https://github.com/rudqlsdla/foleykit", _K + "catalog.json", _K, _foleykit),
    "video-sfx": ("https://github.com/ChrisWu132/video-sound-effects", RAW + _V + "library.json", RAW + _V + "sounds/", _video_sfx),
}


def load(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        b = r.read(LIMIT + 1)
    if len(b) > LIMIT:
        raise OSError("larger than a sound effect should be")
    return b


def online():
    """{id: {lib, path, what, sec, loop, sha}} of every library that can be reached. The lists are kept on this computer."""
    d = {}
    for lib, (_, url, _, read) in LIBRARIES.items():
        kept = places.SOUND_LISTS / f"{lib}-{hashlib.sha1(url.encode()).hexdigest()[:8]}"
        try:
            text = kept.read_text(encoding="utf-8") if kept.exists() else load(url).decode("utf-8")
            rows = {f"{lib}:{hashlib.sha1(p.encode()).hexdigest()[:8]}": {"lib": lib, "path": p, "what": " ".join(plain(w).split()), "sec": s, "loop": l, "sha": h}
                    for p, w, s, l, h in read(text)}
        except (OSError, ValueError, KeyError) as e:
            print(f"{lib} cannot be reached now ({e}); going on without it.", file=sys.stderr)
            continue
        if not kept.exists():
            kept.parent.mkdir(parents=True, exist_ok=True)
            half = kept.with_name(kept.name + ".part")
            half.write_text(text, encoding="utf-8")
            half.replace(kept)
        d |= rows
    return d


def plain(name):
    """DoorOpen_02.wav -> door open 02"""
    return re.sub(r"[_/\-.]+", " ", re.sub(r"(?<=[a-z])(?=[A-Z])", " ", re.sub(r"\.(wav|ogg|mp3|flac|m4a)\b", "", name))).lower()


def look(words, d, most=20):
    """The online sounds that hold the start of every word ("rain", not "train"), from every library in turn."""
    want = [re.compile(rf"\b{re.escape(w)}") for w in words]
    by = {}
    for n, v in d.items():
        if all(w.search(v["what"]) for w in want):
            by.setdefault(v["lib"], []).append((len(v["what"]), n))         # a short name that has the word is mostly about it
    rows = [sorted(x) for x in by.values()]
    return [r[i][1] for i in range(most) for r in rows if i < len(r)][:most]


def measure(f, loop):
    """How low this sound must be under a voice, like our own sounds, and the second of its hit."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-t", "60", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout
    a = array.array("h", raw[:len(raw) // 2 * 2])
    if sys.byteorder == "big":
        a.byteswap()
    if not a or not max(map(abs, a)):
        raise ValueError("there is no sound in it")
    level = 10 * math.log10(max(sum(x * x for x in a[i:i + 400]) / 400 for i in range(0, len(a), 200)) / 32768 ** 2 + 1e-9)
    top, sec = max(map(abs, a)), len(a) / 8000
    long = loop or sec > 6
    return {"sec": round(sec, 2), "sync": 0 if long else round(next(i for i, x in enumerate(a) if abs(x) >= .7 * top) / 8000, 3),
            "db": round(min(5, max(-30, (-33 if long else -28) - level)), 1)}


def notes_of(folder):
    note = folder / "Assets/sounds/online/sources.json"
    return json.loads(note.read_text(encoding="utf-8")) if note.exists() else {}


def keep(folder, name, half, loop, **about):
    """Measure a new sound, give it its name and note where it is from. ValueError: there is no sound in it."""
    known = measure(half, loop)
    half.replace(folder / "Assets/sounds" / name)
    notes = notes_of(folder) | {name: {"group": "online", **known, **about}}
    (folder / "Assets/sounds/online/sources.json").write_text(json.dumps(notes, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{name}  ({known['sec']} s)")


def slug(words):
    return re.sub(r"[^a-z0-9]+", "-", words.lower()).strip("-")[:40]


def make(want, seconds, folder, download):
    """Earshot works a sound out by itself. It is fetched once, in a place of its own (uv), only after the user's yes."""
    run = ["uvx", *([] if download else ["--offline"]), "--python", "3.12", "--from", EARSHOT, "earshot"]
    if not places.shutil.which("uvx"):
        sys.exit("Earshot needs uv. Get it with setup_tools.py.")
    if subprocess.run([*run, "--help"], capture_output=True).returncode:
        sys.exit("Earshot could not be downloaded. Check the internet; not every kind of computer has it. Go on without it." if download else
                 "Earshot is not on this computer yet (about 425 MB on the disk, from github.com/Leonxlnx/earshot). After the user's yes, run this again with --download.")
    home = folder / "Assets/sounds/online"
    home.mkdir(parents=True, exist_ok=True)
    name = f"online/earshot-{slug(want)}-{hashlib.sha1(f'{want} {seconds}'.encode()).hexdigest()[:6]}.wav"
    half = home / "making.wav"
    r = subprocess.run([*run, "make", want, *(["--dur", str(seconds)] if seconds else []), "-o", str(half), "--json"], capture_output=True, text=True)
    try:
        said = json.loads(r.stdout)
        if "the pick is a guess" in said["summary"]:            # it always gives something, also when it has no such sound
            sys.exit(f"Earshot has no such sound (the nearest it knows is {said['sound']}). Say it in other plain words, or take one from --online.")
        keep(folder, name, half, "loop" in said["summary"].split("\n")[0], what=want, **{"from": "https://github.com/Leonxlnx/earshot", "file": said["sound"], "licence": "made on this computer: no credit needed"})
        print("\n".join(x for x in said["summary"].split("\n")[1:] if x.startswith("not ")))
    except (ValueError, KeyError, OSError) as e:
        sys.exit(f"Earshot did not make it ({r.stderr.strip()[-300:] or e}).")
    finally:
        half.unlink(missing_ok=True)


def get(ids, folder):
    """Bring sounds into the video folder, with a note of where each is from."""
    d, home = online(), folder / "Assets/sounds"
    for n in ids:
        v = d.get(n)
        if not v:
            sys.exit(f"{n} is not in the free libraries. Look for one with: sounds.py <word> --online")
        page, _, base, _ = LIBRARIES[v["lib"]]
        p = Path(v["path"])
        name = f"online/{slug(p.stem)}-{n.split(':')[1][:6]}{p.suffix.lower()}"
        if (home / name).exists() and name in notes_of(folder):
            print(f"{name}  ({notes_of(folder)[name]['sec']} s)")
        else:
            if p.suffix.lower() not in KINDS:
                sys.exit(f"{n} is not a sound file.")
            try:
                b = load(base + urllib.parse.quote(v["path"]))
            except OSError as e:
                sys.exit(f"{n} could not be downloaded ({e}). Check the internet, or take another one.")
            if v["sha"] and hashlib.sha256(b).hexdigest() != v["sha"]:
                sys.exit(f"{n} is not the file that its library lists, so it was not kept. Take another one.")
            (home / "online").mkdir(parents=True, exist_ok=True)
            half = home / f"{name}.part"
            half.write_bytes(b)
            try:
                keep(folder, name, half, v["loop"], what=v["what"], **{"from": page, "file": v["path"], "licence": "CC0 or public domain: no credit needed"})
            except ValueError as e:
                half.unlink()
                sys.exit(f"{n} cannot be used: {e}. Take another one.")


def data():
    """{name: {what, use, tags, sec, sync, db, group}} of the skill's own sounds, then those of media-use that it lacks."""
    d = json.loads((OWN / "sounds.json").read_text()) if (OWN / "sounds.json").exists() else {}
    m = places.sounds() / "manifest.json"
    if m.exists():
        for n, v in json.loads(m.read_text()).items():
            if isinstance(v, dict) and v.get("file"):
                d.setdefault(n, {"group": "media-use", "what": v.get("description", ""), "sec": v.get("duration")})
    return d


def find(name, folder):
    """The file of a sound and what is known about it. folder: the user's video folder."""
    for f in (OWN / f"{name}.mp3", places.sounds() / f"{name}.mp3", folder / "Assets/sounds" / name):
        if f.is_file():
            if f.is_relative_to(folder / "Assets/sounds"):
                return f, notes_of(folder).get(name, {})
            return f, data().get(name, {})
    return None, {}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("words", nargs="*")
    p.add_argument("--more", action="store_true")
    p.add_argument("--online", action="store_true")
    p.add_argument("--get", nargs="+", metavar="ID")
    p.add_argument("--make", metavar="WORDS")
    p.add_argument("--seconds", type=float)
    p.add_argument("--download", action="store_true")
    p.add_argument("--groups", action="store_true")
    a = p.parse_args()
    if a.get:
        return get(a.get, Path.cwd())
    if a.make:
        return make(a.make, a.seconds, Path.cwd(), a.download)
    d = data()
    if a.groups or not a.words:
        g = {}
        for n, v in d.items():
            g.setdefault(v["group"], []).append(n)
        for k, v in g.items():
            print(f"{k} ({len(v)}): {', '.join(v)}")
        return
    words = [w.lower() for w in " ".join(a.words).split()]

    def score(n, v):
        near, far = f"{n} {' '.join(v.get('tags', []))}".lower(), f"{v['what']} {' '.join(v.get('use', []))}".lower()
        return sum(3 if w in n else 2 if w in near else 1 if w in far else 0 for w in words)

    hits = sorted(((score(n, v), n, v) for n, v in d.items()), key=lambda x: -x[0])
    hits = [h for h in hits if h[0]][:15]
    for _, n, v in hits:
        print(f"{n}  ({v.get('sec')} s)  {v['what']}" + (f"  For: {'; '.join(v['use'][:3])}" if v.get("use") else "") + (f"  Not: {'; '.join(v['avoid'][:2])}" if v.get("avoid") else ""))
    if not hits:
        print("Nothing here. Try another word" + ("" if a.more or a.online else ", --more or --online"))
    root = Path("Assets/sounds")
    if a.more and root.is_dir():
        more = sorted(str(f.relative_to(root)) for f in root.rglob("*") if f.suffix.lower() in KINDS and all(w in str(f).lower() for w in words))
        print(f"\nIn {root}: {len(more)}")
        print("\n".join(more[:40]))
    if a.online:
        far = online()
        found = look(words, far)
        print(f"\nIn the free libraries: {len(found)}{' (the best)' if len(found) == 20 else ''}. Bring one with: sounds.py --get <id>")
        for n in found:
            print(f"{n}  ({far[n]['sec']:.1f} s{', loop' if far[n]['loop'] else ''})  {far[n]['what'][:110]}")


if __name__ == "__main__":
    main()
