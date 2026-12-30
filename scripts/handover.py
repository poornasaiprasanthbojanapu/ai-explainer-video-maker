#!/usr/bin/env python3
"""Is everything for YouTube and Instagram in Exports/<Language>/<slug>/? Run it last, before telling the user that the video is done.

Usage: handover.py PROJECT [--altered]
--altered: the video shows realistic people, places or events that AI made or changed (YouTube asks this)

The folder of a finished video, each file ready to paste or upload:
  <slug>.mp4                    the video, or its newest V2, V3 ...
  youtubeTitle.txt             one line
  youtubeDescription.txt       "Sources:" with two or more links, then "Credits:" with every line of
                               PROJECT/credits.txt if there is one, then three to five hashtags at its end
  youtubeTags.txt              separated by commas
  youtubePinnedComment.txt    if there is one
  youtubeThumbnail.jpg         the chosen one, by thumbnail.py --export
  instagramCaption.txt         one line (and "Credits: names" if there is a credits.txt), then three to five hashtags as its last line
  instagramCover.jpg           by thumbnail.py --export
  ready.json                    written here when nothing is missing: the sign that this video is finished
"""
import json, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import places  # also reads files as UTF-8 on Windows

TAG = re.compile(r"(?<!\w)#[^\s#]+")


def title(t):
    if not t or len(t) > 100 or "\n" in t:
        yield f"must be one line of 1 to 100 characters, it has {len(t)}"
    yield from brackets(t)


def description(t):
    if not t or len(t.encode()) > 5000:
        yield "is empty or over 5,000 bytes (a Telugu or Kannada letter is 3)"
    said = re.search(r"^Sources:(.*?)(?=^Credits:|\Z)", t, re.M | re.S)
    if len(set(re.findall(r"https?://\S+", said[1] if said else ""))) < 2:
        yield 'needs a line "Sources:" with two or more links under it (sources.py --list)'
    yield from hashtags(t)
    yield from brackets(t)


def tags(t):
    each = [x.strip() for x in t.split(",") if x.strip()]
    if "\n" in t or any("#" in x for x in each):
        yield "must be one line, separated by commas, without #"
    if not each or sum(len(x) + 2 * (" " in x) for x in each) + len(each) - 1 > 500:      # as YouTube counts: quotation marks around a tag with a space
        yield "is empty or over 500 characters, counting two more for each tag with a space"


def caption(t):
    if not t or len(t) > 2200:
        yield f"must have 1 to 2,200 characters, it has {len(t)}"
    if len([x for x in t.splitlines() if TAG.sub("", x).strip() and not x.startswith("Credits:")]) > 1:
        yield "must be one line, then the hashtags"
    if t.startswith("#"):
        yield "begins with a hashtag; begin with the question"
    yield from hashtags(t)


def hashtags(t):
    if not 3 <= len(TAG.findall(t)) <= 5:
        yield f"needs three to five hashtags, it has {len(TAG.findall(t))}"


def brackets(t):
    if set("<>") & set(t):
        yield "has < or >, which YouTube does not accept"


def owed(root):
    """The credits this video must give, one a line."""
    f = root / "credits.txt"
    return [x.strip() for x in f.read_text(encoding="utf-8-sig").splitlines() if x.strip()] if f.exists() else []


def uncredited(root, name, t):
    """What the text of this name leaves out of the credits."""
    due, voice = owed(root), root / "lines.json"
    if voice.exists() and str(places.load(voice).get("voice", "")).startswith(("piper:te_", "piper:kn_")) and not due:
        yield "this voice asks for a credit: write it in credits.txt"
    if due and not re.search(r"^Credits:", t, re.M):
        yield 'needs "Credits:", as credits.txt says'
    if name == "youtubeDescription.txt":
        yield from (f"leaves out the credit: {x}" for x in due if x not in t)


def film(root, out):
    """The newest video and what is wrong with it."""
    got = places.versions(out, root.name)
    if not got:
        return None, ["not there yet"]
    last, record = got[-1][1], root / "finish.json"
    if not record.exists():             # made before finish.py kept a record
        return last, []
    done = places.load(record)
    return last, [f"check failed: {x}" for x in done["failed"]] if done["video"] == last.name else ["finish.py has not checked this one"]


def main():
    args = [a for a in sys.argv[1:] if a != "--altered"]
    if len(args) != 1 or args[0].startswith("-"):
        sys.exit(__doc__)
    root = Path(args[0]).resolve()
    out, bad = places.exports(root), 0
    ready = out / "ready.json"
    ready.unlink(missing_ok=True)           # until everything is right again, nobody should take this video
    video, wrong = film(root, out)
    rows = [(video.name if video else f"{root.name}.mp4", wrong)]
    for name, test in (("youtubeTitle.txt", title), ("youtubeDescription.txt", description), ("youtubeTags.txt", tags), ("youtubeThumbnail.jpg", None),
                       ("instagramCaption.txt", caption), ("instagramCover.jpg", None)):
        f = out / name
        text = f.read_text(encoding="utf-8-sig").strip() if test and f.exists() else ""
        due = uncredited(root, name, text) if test in (description, caption) else []
        rows.append((name, ["not there yet"] if not f.exists() else [*test(text), *due] if test else []))
    for name, wrong in rows:
        bad += bool(wrong)
        print(f"{'FAIL' if wrong else 'ok  '}  {name}" + (": " + "; ".join(wrong) if wrong else ""))
    if bad:
        sys.exit(f"\n{bad} thing(s) to finish in {out}")
    ready.write_text(json.dumps({"slug": root.name, "language": out.parent.name, "video": video.name, "altered_content": "--altered" in sys.argv},
                                ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nEverything is in {out}")


if __name__ == "__main__":
    main()
