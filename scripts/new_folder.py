#!/usr/bin/env python3
"""Make the folders for someone's videos: Exports, Projects, Scripts, References, Raw footage, Audio, Assets, Rules.

Usage: new_folder.py [FOLDER]     (default: the folder you are in)
Copies video-folder/ of this skill, with a line in each folder on what it is for. What is already there is left alone.
"""
import shutil, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import places


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        sys.exit(__doc__)
    root = Path(sys.argv[1] if sys.argv[1:] else ".").expanduser().resolve()
    if root == places.SKILL or places.SKILL in root.parents:
        sys.exit("This is the skill's own folder. Choose another folder for the videos.")
    for src in sorted((places.SKILL / "video-folder").iterdir()):
        new = not (root / src.name).exists()
        if new:
            shutil.copytree(src, root / src.name)
        print(f"{'made ' if new else 'there'}  {root / src.name}")


if __name__ == "__main__":
    main()
