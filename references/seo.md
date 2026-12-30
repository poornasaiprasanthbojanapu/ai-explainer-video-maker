# Title, description and tags that get found

Aim: the right people see it, tap it and stay. YouTube says it looks at whether people choose the video, how long they stay and whether they liked it; title and
description matter more for being found than tags, which play "a minimal role". So good text helps a good video; it cannot rescue a weak one. **Never promise views.**

## 1. Find the words people use

```bash
python3 $K/keywords.py "<topic, 2-3 words>" "<the same in English letters>" --lang te --country IN
```

Try two to four phrasings: Telugu script, Telugu in English letters, English. Use the language and country of the audience; ask the user if it is unclear.
Pick:
- **One main phrase:** in the suggestions, exactly what this video answers, and not only covered by huge channels. Suggestions show that people search it,
  not how many; do not state search volumes.
- **Two or three side phrases** for the description.
- What the titles with many views have in common, and what none of them says. Take the lesson, never the title.

## 2. Write it

Ask which writer to use, the one that wrote the script first, and call it as `writers.md` says, with the main and side phrases, language, country, "Short, no chapters or end screen", and the script. Then hold its result to this:

**Title,** three that are truly different: one for search, one for curiosity, one that joins both (usually the one to recommend).
- The main phrase in the first 40 characters, and the whole title about 40-60: longer ones are cut on a phone. The limit is 100.
- One clear gap: what happens, why, or a surprising number from the video. The first 3 seconds must answer to the title.
- As people talk. For Telugu, Telugu script plus the well-known English word people search, such as "Train", when it reads naturally.
- No all-capitals sentence, no "SHOCKING", no word that the video does not deliver.

**Description,** new for each video, straight to the point, 40-80 words without the sources:
1. **The answer itself in the first sentence,** with the main phrase. That is all most people see. No "In this video", no greeting, no "Did you know", no "watch till the end".
2. One or two short sentences: how or why, with the number that matters. Each must say something new; if a sentence can go without loss, cut it.
   For Telugu, one English line with the same fact, for people who search in English.
3. One short question to answer in the comments, and the user's own links if there are any.
4. **`Sources:` always,** the word in English in every language, then two to five lines `Name: link`, such as `NASA: https://...`. Start from
   `python3 $K/sources.py Scripts/<slug>.md --list` and put the real name of each source. Only links from the table of claims; those behind the hook and the main answer first.
5. **`Credits:` whenever someone is owed one** (see below), a line for each.
6. The hashtags.

**Credits.** Sources say where the facts come from; credits name whose work or finding is in the video. Write each into `Projects/<slug>/credits.txt` **at the moment it is used,** one line each, and copy those lines into the
description word for word; `handover.py` refuses a video whose description leaves one out. Give one for:
- a picture, clip, sound, voice or 3D model whose licence asks for it: `Voice: venkatesh by <maker>, CC BY 4.0, <link>` (work, maker, licence, link; say "changed" if it was);
- a person whose own discovery, theory, words or photo the video is about or shows: `Finding: <name>, <where they work>, <paper or page link>`;
- anyone the user names, or who gave permission on condition of being named.

Take names and spelling from the page itself, never from memory. A credit is not permission: "all rights reserved" stays out even with a name. No credits needed, no `Credits:` line and no file. Material that needs none is still the first choice.
- No list of keywords: YouTube treats that as spam.

**Hashtags:** three to five at the end, from exact to broad: `#రైలు #trainfacts #telugufacts`. All about this video. YouTube shows up to three beside the title.

**Tags:** five to ten: the main phrase, spellings people get wrong, Telugu in English letters. Do not spend long here.

**Also:** the first spoken line and an on-screen label should say the main topic word, since that is what viewers judge in the first second. Suggest a first comment to
pin. If the channel is new, suggest a day and time as a guess, and the "When your viewers are on YouTube" chart in Studio once it has data.

## 3. Check before showing it

- Every title and claim is in the table of claims. Misleading titles, tags or hashtags can get a video removed, and people who feel tricked leave.
- Count the characters. Read the title as it is cut at 40.
- No other channel's name, no unrelated trend.

**Always make both, YouTube and Instagram, for every video.** Save in `Exports/<Language>/<slug>/`:

One file for each thing, with exactly these names and nothing else in it, no heading either, so that it can be pasted as it is:

| File | Holds |
|---|---|
| `youtubeTitle.txt` | The chosen title, one line |
| `youtubeDescription.txt` | The description, hashtags at its end |
| `youtubeTags.txt` | The tags in one line, separated by commas, without # |
| `youtubePinnedComment.txt` | The first comment, to pin |
| `instagramCaption.txt` | The caption, hashtags as the last line (see "The Instagram caption" below) |
| `record.md` | For the record: main phrase and where it was seen, the three titles with the reason for the recommended one |

Tell the user the main phrase and why in one line.

## After a few days

If they share numbers from Studio: few choose it in the feed, so change the first frame, hook and title idea next time; many leave in the first seconds, so the hook is
slow; they stay but it is shown little, so choose a topic with wider interest. One change at a time.

## The Instagram caption

A Reel has **no title field, no tags and no separate description.** Say so if the user asks for a title. The jobs are done by:

| Part | How |
|---|---|
| **Caption,** the "title" and "description" in one | **One line and nothing more:** the answer itself in one short sentence with the main phrase, at most about 125 characters, so the feed shows all of it. No greeting, no "watch till the end", no request to follow or send, no links or sources: those are in the YouTube description. Only when there is a `credits.txt`, add one line under it, `Credits: names`, since a licence counts here too. Not the YouTube title word for word |
| **Hashtags,** the "tags" | Three to five, exact ones: `#రైలు #trainfacts #telugufacts`. Instagram has cut the limit to five. No #reels, #viral or #explore |
| **Cover** | The chosen thumbnail (`thumbnail.md`), or a frame from the video. Keep them in the middle: the profile shows only the centre of the picture |

An empty line, then the hashtags. Every claim must be in the table of claims, as for YouTube. Never promise views.

If the skill `ig-caption` (part of github.com/Jakeschincariol/instagram-agent-skill, MIT) is installed, let it write the caption as its "Job A", since the Reel already has its hook, and run its
`caption.py`. The table above and the claims still decide. Two things to know: it counts only hashtags in English letters, so count Telugu ones yourself (five in all), and its advice to make
people comment a keyword does not suit a fact video. Its captions are longer: keep only the one line. If it is not there, the writer chosen for YouTube writes the caption, with
this table as the brief.

Save it as `Exports/<Language>/<slug>/instagramCaption.txt`. The cover is made by `thumbnail.py --export`: `instagramCover.jpg`.
