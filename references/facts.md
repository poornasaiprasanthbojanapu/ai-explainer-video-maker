# Fact check

Nothing false goes into a video. One wrong number is screenshotted in the comments and costs the channel its trust, so a claim that
cannot be confirmed is cut, however good it sounds. This covers the script (also one the user pasted), labels, counters, title,
description, and what the pictures show.

## How

1. **List every claim** in the final wording: numbers, dates, names, places, records ("largest", "first", "only"), causes ("because...") and
   how a thing works. Hooks count too. A what-if needs its physics checked, and must sound like a what-if.
2. **Search the web for each one. Memory is not a source,** even for something that seems obvious. Open the page and find the sentence
   that says it: a search summary can be wrong or about something else.
3. **At least two independent sources for every claim, without exception,** that agree, one of them from the first group. Look for a third for the hook, the main
   answer, records and surprising numbers. Two sites copying the same text, or both quoting one press release, are one source. A maker's or railway's own figure
   needs a second source too. Only one to be found: cut the claim, or reword it to the part that two confirm.
4. **Check the date** of anything that changes: records, prices, populations, project status, "still", "now". Use the latest figure.
5. **Check the units and the translation.** Convert again from the original, and make sure the Telugu says what the source says: lakh and
   crore, "up to" and "about", "can" and "always".
6. **Then check the sources themselves,** as a second round after the facts: open every link again. Does it work, is it about the same thing, does it say what the
   row says, who wrote it, when, and is it truly independent of the other?
7. **Run the count.** The script is ready only after it passes; until then do not show it as final and do not make the voice:

```bash
python3 $K/sources.py Scripts/<slug>.md
```

   It counts websites and results. It cannot read them, so a pass does not replace steps 2 to 6.

**Only reliable sources count towards the two.** Not whatever the search shows first: ask who wrote it, how they know, and whether they answer for mistakes. If that
cannot be seen on the page, it does not count, even when it is right.

| Trust | Sources |
|---|---|
| First | Research papers, government and official bodies (NASA, ISRO, IRISET, WHO, USGS, CWC), the maker or operator, textbooks, university pages |
| Support | Britannica, established newspapers and science magazines; Wikipedia as a way to its own cited sources |
| Never as proof | Other Shorts and Reels, the reference videos, fact lists, blogs, shop and advertising pages, copied news without a named writer or agency, forums, AI answers, AI search summaries |

## What to do with the result

| Result | Do |
|---|---|
| **Confirmed** | Keep it |
| **Sources differ** | Say the range or "about", or use the part all agree on. Say "scientists think" when that is the truth |
| **Popular myth** | Cut it, or make the video about why it is wrong |
| **Not confirmed, or the web is not reachable** | Cut it or rewrite the line without it. Never keep it with a guess, and never invent a source or link |

Simplifying is fine when it stays true: "a few centimetres" for 115 mm is, "always" for "usually" is not. Health, medicine, electricity and
chemicals need a first-group source for every claim, and no advice that could hurt someone who follows it.

## Record it

Add this table to `Scripts/<slug>.md`, one row per claim, with these English column names. Only links you opened go in it, two or more in each row, and `Why reliable` says who each one is, such as "PIB: the government; Deccan Herald: established newspaper". The result begins
with `Confirmed`, `Sources differ` or `Cut`.

| Claim, as worded in the script | Source says | Links | Why reliable | Checked on | Result |
|---|---|---|---|---|---|

Show the user the script with one line on the result: how many claims were checked in how many sources, and what was changed or cut and why. If their own script has a
wrong fact, show the source and a corrected line. If they still want it as it was, do not make that line as a fact; offer wording that is true.

## Check again later

- **Shots:** part names, counts, directions, order of steps and proportions must match the source: which way it turns, where the water flows. A simplified
  picture is fine; a wrong mechanism is a false fact.
- **Any change of wording after approval,** and every label, title and description: a new or stronger claim goes through the same check.
