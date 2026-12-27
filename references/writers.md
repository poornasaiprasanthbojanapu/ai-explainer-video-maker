# The two writers

`python3 $K/doctor.py --writer` shows which are installed. The user picks one for the script, and again for the title and description.

| | claude-youtube | youtube-agent-skill |
|---|---|---|
| Tell the user | "Full package: script, title, description, search words" | "Strong openings: several first lines and titles to compare" |
| Script | the skill `youtube` (or `claude-youtube`): `shorts <topic>, <seconds> seconds, <language> script` | the skill `yt-script`: `<topic>, vertical Short, <seconds> seconds, <language>` |
| Title | the same skill: `metadata <topic>, ...` | `yt-package` |
| Thumbnail, English videos only | the same skill: `thumbnail <title>, <topic>` for the design | `yt-package` (`title.py`) for the words beside the title. Always both: `thumbnail.md` |
| Description, tags | the same call | `yt-seo` |
| From | https://github.com/AgriciDaniel/claude-youtube (MIT) | https://github.com/Jakeschincariol/youtube-agent-skill (MIT) |

**Just installed?** A new skill may not show up until the next chat. Then read its `SKILL.md` in `~/.claude/skills/` and follow it directly.

**Not there** because the user said no or there is no internet: use the other one, or write it yourself with `shots.md` and `seo.md`.

Whichever writes, **this skill's rules decide**, and the user is not asked anything extra:

- Every claim goes through `facts.md`; neither writer checks facts.
- The length is the user's. Both are made mostly for longer videos: leave out chapters, end screens, channel intros and subscribe requests.
- youtube-agent-skill asks for three of the user's videos to learn their voice. Skip that: use the tone in SKILL.md, unless `~/.claude/youtube/voice.md` exists.
- Its hook and title scores understand English only. For Telugu ignore the scores and judge with "The first 3 seconds" in `shots.md`; its character count is still right.
- Both end by asking to approve. Merge that into this skill's own question, so that the user is asked once.
