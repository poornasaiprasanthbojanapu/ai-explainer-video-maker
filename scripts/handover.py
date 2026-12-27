#!/usr/bin/env python3
"""Is everything for YouTube and Instagram in Exports/<slug>/? Run it last, before telling the user that the video is done.

Usage: handover.py PROJECT
Looks for: the video, the thumbnail, the Instagram cover, <slug>-youtube.txt and <slug>-instagram.txt (both ready to paste).

<slug>-youtube.txt:   TITLE, DESCRIPTION, TAGS and PINNED COMMENT, each word alone on a line with its text below
<slug>-instagram.txt: only the caption, with three to five hashtags as its last line
"""
import re, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import places  # noqa: F401  (reads files as UTF-8 on Windows too)

TAG = re.compile(r"(?<!\w)#[^\s#]+")


def youtube(text):
    parts = dict(re.findall(r"^(TITLE|DESCRIPTION|TAGS|PINNED COMMENT)\s*\n(.*?)(?=^(?:TITLE|DESCRIPTION|TAGS|PINNED COMMENT)\s*\n|\Z)", text, re.S | re.M))
    title, about, tags = (parts.get(k, "").strip() for k in ("TITLE", "DESCRIPTION", "TAGS"))
    if not title or len(title) > 100 or "\n" in title:
        yield f"TITLE must be one line of 1 to 100 characters, it has {len(title)}"
    if not about or len(about.encode()) > 5000:
        yield "DESCRIPTION is missing or over 5,000 bytes (a Telugu or Kannada letter is 3)"
    if not 3 <= len(TAG.findall(about)) <= 5:
        yield f"DESCRIPTION needs three to five hashtags, it has {len(TAG.findall(about))}"
    if not tags or len(tags) > 500:
        yield "TAGS are missing or over 500 characters"


def instagram(text):
    text = text.strip()
    if not text or len(text) > 2200:
        yield f"the caption must have 1 to 2,200 characters, it has {len(text)}"
    if not 3 <= len(TAG.findall(text)) <= 5:
        yield f"the caption needs three to five hashtags, it has {len(TAG.findall(text))}"
    if text.startswith("#"):
        yield "the caption begins with a hashtag; begin with the question"


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    out, slug, bad = root.parent.parent / "Exports" / root.name, root.name, 0
    rows = [("Video", list(out.glob(f"{slug}*.mp4")), None), ("Thumbnail", list(out.glob(f"{slug}-thumb-*.jpg")), None),
            ("Instagram cover", list(out.glob(f"{slug}-instagram-cover*.jpg")), None),
            ("YouTube title, description, tags", list(out.glob(f"{slug}-youtube.txt")), youtube),
            ("Instagram caption, hashtags", list(out.glob(f"{slug}-instagram.txt")), instagram)]
    for name, files, test in rows:
        last = max(files, key=lambda f: f.stat().st_mtime) if files else None
        wrong = ["not there yet"] if not last else list(test(last.read_text(encoding="utf-8-sig"))) if test else []
        bad += bool(wrong)
        print(f"{'FAIL' if wrong else 'ok  '}  {name}: " + ("; ".join(wrong) if wrong else last.name))
    if bad:
        sys.exit(f"\n{bad} thing(s) to finish in {out}")
    print(f"\nEverything is in {out}")


if __name__ == "__main__":
    main()
