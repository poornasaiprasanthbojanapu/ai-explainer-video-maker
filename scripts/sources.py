#!/usr/bin/env python3
"""Does every claim in the script have at least two independent sources? Run it before the script is called ready.

Usage: sources.py Scripts/<slug>.md [--list]
--list: when all is right, also print the "Sources:" lines for the description, the most used first

Reads the table of claims (references/facts.md): columns "Links", "Why reliable" and "Result". It counts websites, it cannot read them:
whether a page really says it, and whether one copied the other, is yours to judge. A row whose result begins with "Cut" is left out.
"""
import re, sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import places  # also prints and reads UTF-8 on Windows

LEAST = 2
NO_PROOF = {"youtube.com", "youtu.be", "instagram.com", "facebook.com", "x.com", "twitter.com", "reddit.com", "quora.com", "pinterest.com", "tiktok.com",
            "wikipedia.org", "blogspot.com", "wordpress.com", "medium.com", "substack.com", "linkedin.com", "scribd.com", "slideshare.net", "fandom.com", "brainly.in", "chatgpt.com", "claude.ai", "google.com"}
LIBRARIES = {"nih.gov", "doi.org", "arxiv.org", "archive.org", "jstor.org", "researchgate.net", "sciencedirect.com", "springer.com"}       # many papers by different people: count each page


def site(url):
    """The website a link belongs to: www.pib.gov.in and pib.gov.in are one, news.bbc.co.uk is bbc.co.uk."""
    parts = (urlsplit(url).hostname or "").lower().split(".")
    short = len(parts) > 2 and len(parts[-1]) == 2 and parts[-2] in {"co", "com", "gov", "org", "ac", "edu", "net", "nic", "res"}
    return ".".join(parts[-3 if short else -2:])


def links(cell):
    return [u.rstrip(".,;)") for u in re.findall(r"https?://[^\s|<>\]]+", cell)]


def claims(text):
    """Every row of every table that has the columns Links and Result, as {column: cell}."""
    head = None
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            head = None
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if head is None:
            head = [c.lower() for c in cells]
        elif {"links", "result"} <= set(head) and not all(set(c) <= set("-: ") for c in cells):
            yield {"claim": cells[0], **dict(zip(head, cells))}


def wrong(row):
    good = {u.split("#")[0].rstrip("/") if site(u) in LIBRARIES else site(u) for u in links(row.get("links", "")) if site(u) not in NO_PROOF}
    if len(good) < LEAST:
        yield f"{len(good)} independent source(s), needs {LEAST}: find another, or cut the claim"
    if not row.get("why reliable", "").strip("- "):
        yield '"Why reliable" is empty: say who each source is'
    if not row.get("result", "").lower().startswith(("confirmed", "sources differ")):
        yield 'the result is not "Confirmed" (or "Sources differ", with the range in the script)'


def main():
    args = [a for a in sys.argv[1:] if a != "--list"]
    if len(args) != 1 or args[0].startswith("-"):
        sys.exit(__doc__)
    rows = [r for r in claims(Path(args[0]).read_text(encoding="utf-8-sig")) if not r.get("result", "").lower().startswith("cut")]
    if not rows:
        sys.exit("No table of claims with the columns Links and Result: make it as references/facts.md says")
    bad = 0
    for r in rows:
        w = list(wrong(r))
        bad += bool(w)
        print(f"{'FAIL' if w else 'ok  '}  {r['claim'][:90]}" + (": " + "; ".join(w) if w else ""))
    if bad:
        sys.exit(f"\nThe script is not ready: {bad} of {len(rows)} claim(s) need more")
    print(f"\nAll {len(rows)} claims have {LEAST} or more sources")
    if "--list" in sys.argv:
        used = Counter(u for r in rows for u in dict.fromkeys(links(r["links"])) if site(u) not in NO_PROOF)
        print("\nSources:\n" + "\n".join(f"{site(u)}: {u}" for u, _ in used.most_common(5)))


if __name__ == "__main__":
    main()
