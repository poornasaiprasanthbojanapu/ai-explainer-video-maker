#!/usr/bin/env python3
"""Find a sound effect by what is seen or heard.

Usage: sounds.py train                    the skill's own sounds (and those of the media-use skill)
       sounds.py "water drop" --more      also every file in Assets/sounds/ of the video folder
       sounds.py --groups                 the groups and what is in them
Use the name in lines.json: "sfx": "train". A file from Assets/sounds/ is named by its path there: "sfx": "library/sounds/.../x.ogg".
"""
import argparse, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import places

OWN = places.SKILL / "assets/sfx"
KINDS = (".mp3", ".wav", ".ogg", ".flac", ".m4a")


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
            return f, data().get(name, {}) if f.suffix == ".mp3" and f.parent.name == "sfx" else {}
    return None, {}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("words", nargs="*")
    p.add_argument("--more", action="store_true")
    p.add_argument("--groups", action="store_true")
    a = p.parse_args()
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
        print("Nothing here. Try another word" + ("" if a.more else ", or --more"))
    root = Path("Assets/sounds")
    if a.more and root.is_dir():
        more = sorted(str(f.relative_to(root)) for f in root.rglob("*") if f.suffix.lower() in KINDS and all(w in str(f).lower() for w in words))
        print(f"\nIn {root}: {len(more)}")
        print("\n".join(more[:40]))


if __name__ == "__main__":
    main()
