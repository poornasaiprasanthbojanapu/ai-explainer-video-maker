#!/usr/bin/env python3
"""What do people really search for? YouTube's own search suggestions, and the titles that are found now.

Usage: keywords.py "train track change" "రైలు పట్టాలు" [--lang te|kn|en] [--country IN] [--titles 8]
Give two to four short phrasings, in the video's language and in English letters. Only these words are sent, to YouTube.
"""
import argparse, json, subprocess, sys, urllib.parse, urllib.request
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from places import language, tool


def suggest(q, lang, country):
    url = "https://suggestqueries.google.com/complete/search?" + urllib.parse.urlencode(
        {"client": "firefox", "ds": "yt", "hl": lang, "gl": country, "q": q, "ie": "utf8", "oe": "utf8"})
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=15) as r:
        return json.loads(r.read().decode("utf-8", "replace"))[1]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("phrases", nargs="+")
    p.add_argument("--lang", default="", help="te, kn or en; else by the alphabet of the phrases")
    p.add_argument("--country", default="IN")
    p.add_argument("--titles", type=int, default=8)
    a = p.parse_args()
    a.lang = a.lang or language(" ".join(a.phrases))
    for q in a.phrases:
        print(f"\n== {q}")
        try:
            got = suggest(q, a.lang, a.country)
            print("People search: " + (" | ".join(got) if got else "no suggestions; try shorter or more common words"))
        except (OSError, ValueError, IndexError) as e:
            print(f"Suggestions not available ({e}). Use web search instead.")
        if not a.titles:
            continue
        try:
            r = subprocess.run([tool("yt-dlp"), "--flat-playlist", "--no-warnings", "--print", "%(view_count)s\t%(duration)s\t%(title)s",
                                f"ytsearch{a.titles}:{q}"], capture_output=True, text=True, timeout=90)
            rows = [x.split("\t", 2) for x in r.stdout.splitlines() if x.count("\t") >= 2]
        except (OSError, subprocess.TimeoutExpired):
            rows = []
        print("Found now (views, seconds, title):" if rows else "Titles not available: yt-dlp is missing or YouTube refused.")
        for v, d, t in rows:
            print(f"  {int(v) if v.isdigit() else 0:>12,}  {d.split('.')[0]:>5}  {t}")


if __name__ == "__main__":
    main()
