#!/usr/bin/env python3
"""Install the two script and title writers and the Instagram caption writer from GitHub, only what is missing. Run it only after the user has said yes.

Usage: get_writers.py [--skills FOLDER]      (default ~/.claude/skills)
Nothing that is already there is changed. The versions below are fixed, so everyone gets the ones this skill was made with.
"""
import argparse, io, shutil, sys, tarfile, tempfile, urllib.request
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import places                                                  # sets UTF-8 on Windows

WRITERS = [  # repository, version, {folder in it: name to install under}; "yt-*" means each one
    ("AgriciDaniel/claude-youtube", "6b4b9d94c3b2c0f07058610a7d241fb2cea53c1e", {"skills/claude-youtube": "youtube"}),
    ("Jakeschincariol/youtube-agent-skill", "a2feb2104981a375ffd4f87ee04f4f5344ac43c6", {"skills/yt-*": None}),
    ("Jakeschincariol/instagram-agent-skill", "d03c56bb598be770c60b201f94237e5d1a4268a6", {"skills/ig-*": None}),
]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--skills", type=Path, default=Path.home() / ".claude/skills")
    dest = p.parse_args().skills
    dest.mkdir(parents=True, exist_ok=True)
    bad = False
    for repo, version, folders in WRITERS:
        name = repo.split("/")[1]
        if name == "claude-youtube" and any((dest / n / "sub-skills/script.md").exists() for n in ("youtube", "claude-youtube")):
            print(f"{name}: already installed")
            continue
        try:
            with urllib.request.urlopen(f"https://codeload.github.com/{repo}/tar.gz/{version}", timeout=60) as r:
                pack = io.BytesIO(r.read())
            with tempfile.TemporaryDirectory() as tmp:
                with tarfile.open(fileobj=pack) as t:
                    t.extractall(tmp, filter="data")  # refuses paths outside the folder
                top = next(Path(tmp).iterdir())
                for pattern, to in folders.items():
                    found = sorted(top.glob(pattern))
                    if not found:
                        raise OSError(f"{pattern} is not in the download")
                    for d in found:
                        goal = dest / (to or d.name)
                        if goal.exists():
                            print(f"{name}: {goal.name} is already there, left as it is")
                            continue
                        shutil.copytree(d, goal)
                        shutil.copy(top / "LICENSE", goal / "LICENSE")
                        print(f"{name}: installed {goal.name}")
        except (OSError, tarfile.TarError) as e:
            bad = True
            print(f"{name}: could not be installed ({e}). By hand: https://github.com/{repo}")
    sys.exit(bad)


if __name__ == "__main__":
    main()
