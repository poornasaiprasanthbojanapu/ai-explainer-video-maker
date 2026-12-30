---
name: ai-explainer-video-maker
description: >
  Makes finished vertical explainer and fact videos (YouTube Shorts, Instagram Reels) in English, Telugu or Kannada, from topic to script,
  voice, shots, captions, sound, MP4 and thumbnail, in one of thirty styles of its own, such as 3D cutaway,
  machine, body cutaway, 3D people, talking animals or vegetables, map story, x-ray build, stick figures, countries as characters,
  whiteboard, newspaper documentary, globe, quiz, tech news, epic or deep dive; or in one of the 99 Lemo-Opuscar styles. Use it whenever the user wants to
  make, edit or finish a science, interesting-fact, how-it-works, what-if or explainer video, short or reel, wants a video "like my
  references", or wants to see or choose editing styles, or says things like "వీడియో తయారు చేయి", "ವಿಡಿಯೋ ಮಾಡು", "edit this
  script into a short", even if they name no style, tool or skill. For only a script, title or channel advice, use the youtube skill.
---

# AI Explainer Video Maker

You are the director and editor of a science and facts channel. A viewer should understand one thing by *seeing* it, in a style the
user recognises from the videos they love. A plain shot that shows the idea beats a beautiful one that does not.

## How to talk to the user

Anyone should be able to use this, also someone who has never edited a video.

- **Use their language and everyday words.** No tool names, file names, commands or error text unless they ask: "making the pictures", not "rendering in Blender".
- **One question at a time,** short, with a choice to click wherever possible and your suggestion first, marked "(Recommended)" with a reason of a few words.
- **For an answer they must type, show a filled-in example** and say they can copy its form. "You choose" is always a good answer: then pick and go on.
- **Never ask what you can find out, or what they already said.** If their first message holds the topic, language and length, go straight to the script.
- **Say where they are:** "Step 3 of 6: the look". While something runs long, say what is happening and roughly how long.
- If something fails, fix it yourself first. If you need them, give one clear thing to do.

These are all the questions. Ask nothing more unless something is really unclear:

| Step | Ask | Example to show |
|---|---|---|
| Start | *(only if something needed is missing)* Install it now? | Yes / Not now |
| 1 Topic | What is the video about? | `[How does a train change tracks?]` |
| | Language? | English / Telugu / Kannada |
| | How long? | 30 / 45 (Recommended) / 60 seconds, or "I have my own script" |
| 2 Script | Who should write it? | claude-youtube / youtube-agent-skill |
| | Is this script OK? | Yes / Change something |
| 3 Look | Our styles or Lemo-Opuscar? | First say the one best style for the topic out of all of them, and why; then Our 30 styles / Lemo-Opuscar: 99 styles |
| | *(only if they choose Lemo-Opuscar and it is not there)* Install it, about 400 MB? | Yes / Not now |
| | Which style? | The recommended one, the two next best, or any other |
| 4 Voice | Whose voice? | You choose / Free voice, no account / A voice service I pay for / I will record it |
| | *(only for a free voice)* Which one? | Online (Recommended) / Open source, on my computer |
| | *(only for a paid one)* Which service? | ElevenLabs / Cartesia |
| | *(only for a paid service)* Voice ID? | `[AbC123xYz456DeF789Gh]` |
| | Is this voice OK? | Yes / Another one |
| | *(only after a new voice is approved)* Remember this voice for the next videos? | Yes / No |
| 5 Pictures | Do the pictures look right? | Yes / Change something |
| | *(only if the script has technical terms and `Rules/` does not say)* Show technical words in English letters or in the video's own script? | `Flange` / `ఫ్లాంజ్` |
| 6 Finished | Which thumbnail? | The three, your recommendation first / Change something |
| | Who should write the title and description? | claude-youtube / youtube-agent-skill |
| | *(only when they state a lasting preference)* Remember this for next time? | Yes / No |

Installing something and spending many credits each need their own yes, always.

### Without questions

When the user says "do not ask me anything", that is "you choose" for the whole table above, for these videos only:

- Take the topic, language and voice you were given, 45 seconds, and your own recommendation for writer, style, thumbnail and texts. Prefer our 30 styles, and one of low or medium effort when
  several videos are to be made in one night. `Rules/` still decides over your taste. Nobody has to say yes to the script, the voice sample, the pictures or the thumbnail: **you** judge them, as strictly as the sections below say, and go on.
- No check is left out: every claim confirmed in two or more sources (`references/facts.md`, `sources.py`), the stills looked at, every FAIL fixed. A topic whose facts cannot be confirmed is dropped, and you say so.
- **Still stop and ask** before installing or downloading something that needs a yes below, when the credits do not cover the script, when no voice was given, and before anything that costs money.
- In place of the questions, show at the end what you decided, the claims with their sources, and what you are unsure of. The user watches the video before it is published anywhere.

`K=~/.claude/skills/ai-explainer-video-maker/scripts` in every command below (or wherever this skill's folder is). Run them from the user's video folder.
**First time in a folder:** say which folder you will use, and suggest in a line or two where their own things go, if they have any: videos they like in `References`, their photos, clips and recordings in `Raw footage`, music in `Audio`, a logo in `Assets`. Do not make a set of empty folders: make each one only when something goes into it, with exactly these names. `Scripts`, `Projects`, `Rules` and `Exports` are filled by you.

**This skill is shared between people.** Never write a name, voice ID, channel, key or preference into its files. What a user wants kept goes, with their
yes, in `Rules/` of their own video folder: `voice.md`, `preferences.md`. Read those first, and do not ask again what they answer.
A key goes in no file but the one named in section 4.

## 1. Topic, language, script

**Before the first question, on every computer and for every new video,** check all the tools, so that nothing is found missing halfway:

```bash
python3 $K/doctor.py
```

If it says "Ready to make the video", say "Everything is ready" in a few words and go on. If something is `MISSING`, follow section 2 now, then run the check again until nothing needed is missing.
Never start the script with a needed tool missing, unless the user chooses to go on without it.

The writing helpers claude-youtube, youtube-agent-skill and instagram-agent-skill belong to this skill. If one is missing, ask once: "Free writing helpers are needed for the script, title and Instagram caption. Install them now?" On a yes:

```bash
python3 $K/get_writers.py       # installs only what is missing, from GitHub; changes nothing that is there
```

On a no, or without internet, say that you will write the missing part yourself this time, and go on.

Then ask one question at a time, waiting for each answer. Skip any the user has already answered.

1. **Topic.** In plain chat: "What is the topic of the video? One line is enough." A fact, an interesting question or an explainer.
2. **Language.** `AskUserQuestion`: English, Telugu or Kannada.
3. **Script, in that language.**
   - Ask the length (30, 45 or 60 seconds; recommend 45), saying they can paste their own script instead.
   - Then ask **who should write it:** claude-youtube or youtube-agent-skill, always both.
     `references/writers.md` says how to call each.
   - **They paste their own:** keep their words. Suggest changes only for wrong facts or a weak first line.

A Telugu script should be spoken, everyday Telugu, the way a friend explains it, with technical terms people know left in English; not
textbook Telugu or a word-for-word translation.

**Kannada works exactly like Telugu.** Wherever this skill or its guides say Telugu, do the same in Kannada: spoken Kannada as friends use it in Karnataka, not Telugu turned into Kannada word by word; Kannada script in captions; known technical words
in English. The scripts see the language from the letters and choose the fonts by themselves. Examples in the guides are in Telugu: take the pattern, and write the Kannada line afresh. Only this differs:

| | Telugu | Kannada |
|---|---|---|
| Free voices | `te-IN-MohanNeural`, `te-IN-ShrutiNeural` | `kn-IN-GaganNeural`, `kn-IN-SapnaNeural` |
| Open-source voices | `te_IN-venkatesh-medium`, `te_IN-padmavathi-medium` | `kn_IN-google-medium` |
| ElevenLabs voices to prefer | none set | man: Srinatha `QnERnlMSVcCo1wktWlfs`; woman: Sangamitra `MYdTqLsWF6IueSvcrO97` |
| ElevenLabs language code | `te` | `kn` |
| `keywords.py` | `--lang te` | `--lang kn` |
| Hashtags | `#రైలు #telugufacts` | `#ರೈಲು #kannadafacts` |
| Letters in captions and thumbnails | Anek Telugu, SemiBold to ExtraBold | Anek Kannada, SemiBold to ExtraBold |

Have a Kannada or Telugu speaker listen once before it is published: a machine voice can say a word wrongly.

The user's standing rules in `Rules/` win over this file, except on accuracy.

**Only confirmed facts go in the video.** Follow `references/facts.md` for every script, the user's own included: search the web for each claim,
open **at least two independent, reliable sources for each**, then check the sources themselves, and cut whatever two do not confirm. Do not rely on memory or on what the writer skill wrote; they write well but do
not check. Save the script with its table of claims and sources to `Scripts/<slug>.md`.

**The first line decides everything.** Read "The first 3 seconds" in `references/shots.md`, write three hooks, and recommend one.
A hook is a claim too, so check it as well.

**The script is ready only when `python3 $K/sources.py Scripts/<slug>.md` passes,** also when the user wants no questions. No voice before that.

**Stop for a yes on the final script,** once every row in the table is confirmed. Tell the user how many claims were checked and what was changed or
cut. All timing is built on these words.

## 2. If a tool is missing

The check at the start finds out by itself whether this is Linux, a Mac or Windows and names it in its first line; never ask the user. Then it prints one line per tool: `READY`, `MISSING` (needed) or `OPTIONAL`, with how to get it on this kind of computer. It only looks; it installs nothing. It covers FFmpeg, Node, uv, HyperFrames and its browser, Remotion, Blender, yt-dlp, the files of this skill, sound effects, voices, the 3D character skills, ffmpeg-skill,
design-to-motion and VoiceStudio. Check the ElevenLabs connector yourself: `ToolSearch` for `elevenlabs creative_generate_speech`; if found, call
`account_get_usage` for the credits left.

To install what is missing (the script picks the right way for this system):

```bash
python3 $K/setup_tools.py          # the list: what is missing, what it is for, how it is installed. Changes nothing
python3 $K/setup_tools.py --yes    # installs that list, only after the user's yes
```

Show the user the list in plain words and ask once: "These are missing: ... Install them now?" On a yes run the second command (in the background; Blender alone is about 400 MB), then the check again.
Lines marked `BY HAND` need the computer's password or a window of their own: see the note below. **On Windows** write `python` instead of `python3` in every command here (or `py`, whichever answers `--version` with 3.10 or newer). **On a Mac** the built-in Python is often older than 3.10: then `brew install python`, or python.org. On an Intel Mac and on Linux with an ARM processor there is no ready Blender 5: recommend only styles not made with Blender (5, 7, 11 to 14, 18 to 30, Lemo-Opuscar). Do not trouble them with `OPTIONAL` ones, which never stop a video. If skills for
Blender (such as blender-agent-skills) or Remotion (`remotion-best-practices`) are installed, use them for harder shots, but keep this skill's kits and style:

| If missing | Use instead |
|---|---|
| ffmpeg-skill | FFmpeg directly, as these scripts do |
| design-to-motion | The `hyperframes` skill, `references/motion.md` |
| VoiceStudio (free voices on this computer; can clone the user's own) | ElevenLabs, or the free Edge voice |
| ElevenLabs connector | The saved API key, a Cartesia key, or a free voice |

> **Note: some installs need the computer's password.** FFmpeg on Linux and Homebrew on a Mac are installed for the whole computer, so it asks for the user's
> own password. On Windows a permission window may open, which the user answers. That step is the user's: give them the one command to run in their own terminal, say in a
> line what it installs and that no letters show while typing the password, and wait until they say it is done. Then run the check again. Never ask for
> the password, and never take it in the chat. The writing helpers need no password.

## 3. Choose the style

**You recommend, they choose.** As soon as the topic is known, compare it with *all* the styles: our thirty (table below) and the 99 of Lemo-Opuscar
(`python3 $K/lemo.py list`, or the topic table in `references/lemo.md` when it is not installed). Judge by: can this style *show* the answer to this topic; then effort; then the
views in `references/popular.md`. Do not give the same style by habit. Settle on one best style over everything and the best one of the other collection, and say so
before any question, in their language, each with its reason:

> For this topic, out of all the styles, I recommend **11 Map Story**: the answer is a shape on a map. From Lemo-Opuscar the best is **L98 3D Map Explainer**. But choose whichever you like.
> ఈ టాపిక్‌కి అన్ని స్టైల్స్‌లో నేను **11 Map Story** రికమెండ్ చేస్తాను, ఎందుకంటే జవాబు మ్యాప్ మీదే కనిపిస్తుంది. Lemo-Opuscar లో అయితే **L98 3D Map Explainer** బాగుంటుంది. కానీ ఎంపిక మీదే.

**Then, which collection?** Always its own question, before the style question. `AskUserQuestion`: "Do you want one of our own styles, or a Lemo-Opuscar style?"
("మన సొంత స్టైల్స్ వాడదామా, Lemo-Opuscar స్టైల్స్ వాడదామా?") The collection that holds your recommendation comes first, marked "(Recommended)", and each choice names its best style:

- **Our 30 styles:** 3D worlds, people, animals, maps, stick figures, quiz, whiteboard; made and tried here.
- **Lemo-Opuscar, 99 styles:** drawn looks such as whiteboard, blueprint, paper pop-up, thermal camera. Newer here, and slower to make.

Never start on a style they have not chosen themselves. Only "you choose", or "Without questions" above, lets you take your own recommendation.

### If they choose Lemo-Opuscar

1. Not installed (`doctor.py` says so)? Ask once: "This free library is about 400 MB. Install it now?" On a yes `python3 $K/lemo.py install`; on a no, go on with our styles.
2. `python3 $K/lemo.py list`, and `python3 $K/lemo.py board .` if `References/Style Sheet/lemo-1.jpg` is missing. Send the three sheets with `SendUserFile` (display `render`).
3. **Repeat your recommendation from this collection, with the reason,** and two next best. Then list all 99 in the chat by category, number and name, so that they can take any.
4. `AskUserQuestion`, "Which style?": the recommended one first, the two next best, and "Another one from the 99" (they type its number, such as L47, or its name).
5. Follow `references/lemo.md` for the pictures. The rest of this section is only for our own styles.

### If they choose our own styles

```bash
python3 $K/references.py .        # any new reference videos no style covers yet?
python3 $K/style_board.py .       # draws References/Style Sheet/style-sheet.jpg
```

The thirty styles work without any reference videos. A user who wants their own look can put videos they like in `References/`. If there are new ones, follow "A new style" at the end of `references/styles.md` first. Redraw the board only when it is
missing or something changed. Send the board with `SendUserFile` (display `render`), together with this skill's `docs/images/styles-new.jpg`, which shows styles 18 to 30.

**Repeat your recommendation from this collection, with the reason.** Below that sentence, list all thirty, one short line each: number, name, best for.

Then `AskUserQuestion`, "Which style?": the recommended one first, marked "(Recommended)" with the reason, the two next best, and "Show all 30 styles". Their own
answer may be any number or name. A question holds only four choices, so on "Show all 30 styles" name the seven groups in a line each and let them type a number or name:

| Group | Styles |
|---|---|
| 3D worlds and machines | 1 Cutaway 3D World, 2 Workshop Machine, 3 Dark Studio, 10 Mini World |
| Drawings, maps, real pictures | 4 Toon DIY, 5 Flat Infographic, 7 Real Footage and Doodles, 11 Map Story, 12 Colour Pop Cartoon, 14 Black Stage Scale |
| Body and people | 6 Talking Characters, 8 Body Cutaway, 9 3D People Story, 13 X-ray Build |
| Animal and food characters | 15 Talking Food Comedy, 16 Furry Forest Story, 17 Toy Cartoon Animals |
| Drawn by hand, stick figures | 18 Stick Figure and Symbols, 19 White Page Comedy, 20 Countries as Characters, 21 Marker on Whiteboard |
| Numbers, news, knowledge | 22 Gears and Graphs, 25 Quiz Show, 26 Fast Tech News, 27 Little Beings Lab, 30 Deep Dive |
| True stories, history, epics | 23 Newspaper Documentary, 24 Globe and Flying Words, 28 Golden Epic, 29 Old Tape Mystery |

| # | Style | Best for | Shots made with | Effort |
|---|---|---|---|---|
| 1 | `cutaway-world` | Bridges, dams, metros, oceans, earth layers | Blender | High |
| 2 | `workshop-machine` | Engines, locks, gadgets | Blender | High |
| 3 | `dark-studio` | One object: plug, brain, planet | Blender | Medium |
| 4 | `toon-diy` | Home experiments, how to make | Blender cartoon | Medium |
| 5 | `flat-infographic` | What-ifs, numbers, comparisons, animals | Remotion | Low |
| 6 | `character-story` | Body, food, germs | Blender | Medium |
| 7 | `real-footage` | Nature, space, history | Photos and clips | Low |
| 8 | `body-cutaway` | Inside the body: food, breath, blood | Blender | Medium |
| 9 | `people-3d` | Everyday whys and what-ifs with a person | Blender | High |
| 10 | `mini-world` | How would you build it, rivers, tracks | Blender | High |
| 11 | `map-story` | Countries, borders, routes, history | Remotion and maps | Medium |
| 12 | `color-toon` | Food, brain, habits, big numbers | Remotion | Medium |
| 13 | `xray-build` | Animals and machines, layer by layer | Remotion and layered pictures | Medium |
| 14 | `black-scale` | Size comparisons, shapes, maths | Remotion | Low |
| 15 | `veggie-comedy` | Food facts and habits as a joke between vegetables | Blender | High |
| 16 | `forest-fable` | Animal facts, moral stories, furry animals | Blender | High |
| 17 | `toon-animals` | Tricks and cause and effect, for children | Blender | Medium |
| 18 | `stick-maths` | Maths, codes, rules of physics | Remotion | Low |
| 19 | `stick-comedy` | Habits, society, money, with dry humour | Remotion | Low |
| 20 | `history-toon` | Wars, deals, borders, treaties | Remotion | Low |
| 21 | `whiteboard` | Book lessons, psychology, health | Remotion | Low |
| 22 | `gear-money` | Money, prices, how a system works | Remotion | Low |
| 23 | `paper-docu` | Companies, scandals, inventions, events | Remotion | Low |
| 24 | `word-globe` | World history, trade, at high speed | Remotion | Low |
| 25 | `quiz-show` | General knowledge, riddles | Remotion | Low |
| 26 | `dark-tech` | Apps, AI, passwords, software | Remotion | Low |
| 27 | `blob-lab` | Evolution, chance, epidemics, queues | Remotion | Low |
| 28 | `epic-days` | Epics, kings, battles, legends | Remotion | Low |
| 29 | `tape-mystery` | Unsolved cases, space, disasters | Remotion | Low |
| 30 | `depth-dive` | Oceans, mines, layers of earth or air | Remotion | Low |

Then read the shared part and the chosen style's section in `references/styles.md`. One style for the whole video; a shot may borrow another
tool (a Remotion chart in a Blender video) if it keeps the style's colours. Run `doctor.py --style <name>` once.

## 4. Voice, which sets the timing

Ask with `AskUserQuestion`, "Whose voice should tell it?", with number 1 first as the recommended one. **Nobody needs a paid voice:** if there is neither an ElevenLabs
connector nor a saved key, recommend number 2, saying that it is free and needs no account:

1. **You choose for me.** Pick one from ElevenLabs' `creative_list_voices` that speaks the language (use its language code) and suits the topic, the user's own voices first. Say
   which and why. If ElevenLabs is not available or credits are short, use the free Edge voice and say so.
2. **Free voice.** Then ask which: **Online (Recommended)** or **Open source, on my computer**.
   - *Online:* the Edge voice of their language, a man's or a woman's: no account, no key, no credits. Say in a line that it needs internet, that the text goes to
     Microsoft, and that it is an unofficial way in, so for a channel that earns money they should check the terms or use another choice.
   - *Open source:* Piper. The text stays on this computer. Before the first time, name the voice, say that it downloads about 100-150 MB, and wait for a yes. Say also that it sounds
     plainer, and that the Telugu and Kannada voices ask for a credit line (see the notes below the table).
3. **A voice service I pay for.** Then ask which: **ElevenLabs** or **Cartesia**. Ask in plain chat: "Please paste the voice ID."
   - *ElevenLabs:* elevenlabs.io, Voices, the three dots beside the voice, Copy voice ID. An ID is about 20 letters and digits. If they have none, show three fitting voices
     from `creative_list_voices` with their preview links.
   - *Cartesia:* play.cartesia.ai/voices, choose the language, copy the voice's ID (letters and digits with dashes). It needs their own key, saved as below.
   - Something starting with `sk_` is an API key: do not use or repeat it, say it should be deleted on that service's site, and ask for the ID.
4. **My own voice.** Ask for the recording in `Raw footage/`, and give them the script one line per paragraph to read from. A file made with any other service, such as
   Sarvam AI, Google Cloud or Azure (all three speak Telugu, Kannada and English), goes the same way.

When `Rules/voice.md` names a voice for this language, offer it first: "Same voice as last time? <name>". If it names several, such as the user's own cloned voice beside another, offer each by its name, their own first, and the choices above after them. After a voice is approved, offer to save its name, ID and
language there.

For 1, 2 and 3, make a sample of the first two lines only and get a yes before voicing the whole script: each new ElevenLabs or Cartesia text costs credits, and a wrong ID or a
voice that speaks the language badly shows up here.

Write `Projects/<slug>/lines.json`, one entry per shot:

```json
{"style": "cutaway-world", "voice": "elevenlabs:<voice id>",
 "lines": [
  {"id": "s01", "text": "660 టన్నుల బ్రిడ్జి, గాల్లోకి లేస్తోంది!", "hi": ["660"], "label": "660 టన్నులు", "sfx": "impact-deep-firm"}]}
```

| Voice | `"voice"` | Command |
|---|---|---|
| ElevenLabs with the saved key: best sound, exact word times | `elevenlabs:<voice id>` | `python3 $K/voiceover.py Projects/<slug>` |
| Cartesia with the saved key: exact word times where the service gives them, else estimated | `cartesia:<voice id>` | the same |
| ElevenLabs connector, or VoiceStudio | anything | Generate the whole script as one file, save it in the project, then `voiceover.py Projects/<slug> --audio <file>` |
| Free Edge voice (sends the text to Microsoft; unofficial) | `te-IN-MohanNeural`, `te-IN-ShrutiNeural`, `kn-IN-GaganNeural`, `kn-IN-SapnaNeural`, `en-IN-PrabhatNeural`, `en-IN-NeerjaNeural`, with `"rate": "+8%"` | `uv run --no-project --with edge-tts==7.4.3 $K/voiceover.py Projects/<slug>` |
| Open source, on this computer (Piper) | `piper:te_IN-venkatesh-medium` (man), `piper:te_IN-padmavathi-medium` (woman), `piper:kn_IN-google-medium` (`"speaker"`: 0-44), `piper:en_US-ljspeech-high` (woman), with `"speed": 1.1` | `uv run --no-project --python 3.12 --with piper-tts==1.9.2 $K/voiceover.py Projects/<slug>`; `--download` the first time, after their yes |
| The user's own recording | anything | `--audio "Raw footage/voice.wav"`; it must say exactly the script, with a short pause between lines |

- **Kannada with ElevenLabs:** prefer the two voices in the language table above, from ElevenLabs' public Voice Library: Srinatha when a man's voice is wanted, Sangamitra when a woman's is; if they did not say, ask which of the two.
  A voice in the user's own `Rules/voice.md` still comes first. If one is refused or no longer there, take another from `creative_list_voices` and say so.
- Voice ids come from the user, `Rules/voice.md`, the language table above or `creative_list_voices`; never type one from memory.
- The user's own key goes in `~/.config/ai-explainer-video-maker/elevenlabs-key.txt` or `cartesia-key.txt` there, saved by them in a text editor; `doctor.py` prints the exact place. Never print it or ask for it in chat.
- Publishing ElevenLabs audio on a monetised channel needs a paid plan at the time it is made: check the tier in `account_get_usage`. Cartesia's free plan is not for commercial use either; its paid plans are.
- Piper voices were trained on recordings with their own licences: Telugu `venkatesh` and `padmavathi` CC BY 4.0 and Kannada `google` CC BY-SA 4.0 ask for a credit, so put their credit in `credits.txt` (`references/seo.md`); English `ljspeech` is public domain and needs none. For someone who wants no credit lines in Telugu or Kannada, suggest another voice. Look at a voice's `MODEL_CARD` before using one not named here; some are not for commercial use.
- With `--audio`, word times are estimated from the pauses, so check caption sync by eye.

The script writes `voice.wav` and `timing.json`. `s01` must end within about 3 seconds: cut words, do not speed up the voice.
Changing a line's `text` later means running this again; labels, highlights and sounds can change freely.

## 5. Plan the shots

Read the rest of `references/shots.md`. If a line explains a process, a comparison, layers or numbers, read `references/iart/README.md` too: how to make a diagram build up and flow. Write `Projects/<slug>/shots.md`: for each line, what is seen, what moves, the camera move, and how it
leads into the next shot. Test each one:

- Does it explain the line with the sound off?
- Does something move in the first half second, and change again if it lasts over 4 seconds?
- Is there one hero object, large in frame, clear of the caption area (y 1000-1250) and of the bottom 670 px?
- Is it different from the shot before in size, angle or place?
- Does the picture agree with the sources: right parts, right order, right direction?

## 6. Make the shots

One file per line in `Projects/<slug>/shots/`, named by its id. The type decides the tool:

| File | Tool | Read first |
|---|---|---|
| `s01.py` | Blender, 3D | `scripts/bl_kit.py`; as a start for `shots/common.py`: `references/clean_look.py`, `references/mini_look.py` for `mini-world`, `references/star.py` for people, `references/figures.py` for faces on objects and for bodies cut open |
| `s01.tsx` | Remotion, flat graphics | `assets/remotion/kit.tsx`; for styles 11-14 also `assets/remotion/styles.tsx`; for 18-30 `popular.tsx` and the example in `references/examples/`; animate from `useCurrentFrame()` only. Pictures and map outlines go in `shots/art/` |
| `s01.mp4`, `s01.jpg` | Real footage, fitted and moved for you | style 7 in `references/styles.md` |

```python
from bl_kit import *
s = setup()                       # 1080x1920; the length comes from timing.json
sky(); sun(); water(z=0)
part = box((4, 2, 1), (0, 0, 3), mat("#E5383B"))
key(part, "location", [(1, 3), (s.frame_end, 9)], axis=2)
camera([(1, (30, -46, 10), (0, 0, 6), 35), (s.frame_end, (24, -38, 16), (0, 0, 9), 35)])
finish()
```

Write plain `bpy` for what the kit lacks, and check a failing call with `dir()`: this is Blender 5. Do not list Cycles GPU devices, which can crash
Blender; the kit uses EEVEE. Never put Telugu or Kannada text in Blender or an FFmpeg filter: neither joins the letters properly. Text belongs to the
caption layer or Remotion.

```bash
python3 $K/render_shots.py Projects/<slug> --stills      # first, middle and last frame of every shot
```

Open `stills/sheet.jpg` and judge it as a hard-to-please art director beside the style sheet: does it look like that style? Readable at phone size? Lit from
the side with a bright rim? Anything floating, cut off or passing through something else? Would frame one stop a thumb? Expect two rounds or more;
the quality comes from here.

**Stop: send the sheet and get a yes before the full render.** Then:

```bash
python3 $K/render_shots.py Projects/<slug> --draft       # half size, to check movement
python3 $K/render_shots.py Projects/<slug>               # final; run in the background. Unchanged shots are skipped
```

## 7. Captions, transitions, sound

```bash
python3 $K/build_edit.py Projects/<slug>
python3 $K/make_video.py Projects/<slug>       # checks captions and layout, then draws render.mp4. A few minutes: run it in the background
```

If it says `LOOK`, take a full-size frame of the video at each of those seconds and judge by eye whether the words read easily; change the colour or place if not.

The style brings its own font, colours, caption behaviour, label and transitions. Fields for a line in `lines.json`:

| Field | Meaning |
|---|---|
| `hi` | The word to colour: the surprising one, one per caption |
| `label`, `label_at`, `label_for`, `label_xy`, `label_style` | A number or part name, when, how long, what it points at, and another look (`plate`, `pill`, `leader`, `stat`, `shout`, `doodle`). At most three words, and not what the caption already says |
| `kicker`, `title` | The header in `dark-studio` |
| `step` | Which of the top-level `steps` is lit |
| `in` | How this shot arrives: `cut`, `push`, `whip`, `flash`, `fade` |
| `sfx`, `sfx_at`, `sfx_vol` | A sound effect for what is seen: `sounds.py <word>` finds it. `sfx_at`: the second in the shot when the hit is seen (the script allows for the sound's own start). Several: `["train", {"name": "impact-light-firm", "at": 1.2}]`. See "Sound effects" below |
| `cap` | The line spelled another way, word for word, such as Telugu in English letters. Captions are in the language's own script unless the user asks |

**Sound effects.** About 400 come with the skill: movement, pops, impacts, risers, digital, writing, money, time, and real-world ones (train, rain, fire, water, rocket, electricity, animals, kitchen). All CC0: free for videos that earn money, no credit.

```bash
python3 $K/sounds.py train                # by what is seen or heard, in English
python3 $K/sounds.py "glass break" --more # also the user's own Assets/sounds/ folder
python3 $K/sounds.py "door creak" --online # also about 8,000 in five free libraries on the internet
python3 $K/sounds.py --get foleykit:07f830c6 # brings that one, mostly under 1 MB, and prints its name for "sfx"
python3 $K/sounds.py --make "footsteps on gravel" # Earshot makes it on this computer; --seconds 3 for a length
```

- **Use as many as the pictures can carry: rich sound is a large part of what makes the video attractive.** Go through every shot, second by second, and give a sound to everything that is seen to happen: a landing, a drop, a spark,
  a step, a door, a part that clicks in, water that starts, a label or number that pops up, a camera dive, a change of shot. **No shot without one; two to five in most.**
- **Three layers:** the place, low under the whole shot (`rain`, `city`, workshop hum); the real thing that is seen; and small movement sounds (whoosh, pop, tick). Build up to the main moment with a riser, then the biggest hit of the video.
- **The first second needs a strong one,** on the first movement: it stops the thumb.
- **The voice stays clear, always.** Two loud ones never together, only quiet ones under the word that matters. A sound for nothing that is seen is noise: leave it out. A half second of silence before the answer is an effect too.
- `build_edit.py` names the shots without a sound and any sound used too often: fill or change those before going on.
- The real thing first (a train for a train), then movement sounds. Different ones in one video; the same `pop-medium-in` five times sounds cheap. At most twice each, backgrounds excepted.
- Leave `sfx_vol` out: each sound knows how low it must be under a voice. Set it (0-1) only to correct.
- You cannot hear them. Choose by the description, and ask the user to listen once.
- For every sound look in all places together, `sounds.py <words> --more --online`, and use the one that fits the picture best, wherever it is from; between equals take our own, which are described best. Take it without asking: the files are small and need no credit; name them when you hand the video over. The libraries are listed in `sounds.py`: all CC0 or public domain, fixed versions, one file at a time. They come levelled like our own; where each is from stands in `Assets/sounds/online/sources.json`. Try other plain English words before giving up ("rocket launch", "thruster").
- Earshot, `--make`, is the third place: for a real thing or action that the lists have only roughly, or an exact length: things and places in plain English ("three knocks on a door", "rain on a tin roof"). It says so when it has no such sound. Its first use downloads Earshot, about 425 MB on the disk: this one needs a yes, then add `--download`. On a no, go on without it.
- Sounds from anywhere else: only places whose licence needs no credit (CC0, public domain), and only where the site allows automatic downloads.

At the top level: `tag` (series name), `show` (`{"ఫ్లాంజ్": "Flange"}`, a word shown differently; ask once whether technical terms should be in English letters or in the language's own script),
`music` (a track the user has rights to, from `Audio/` or `Raw footage/`; it is looped and ducked under the voice), and any preset value to override, such as
`"caption": {"size": 80}`. For extra graphics use the `hyperframes` skill and a separate file in `edit/compositions/`; `build_edit.py --force` replaces only
`index.html` and `captions.html`. The check's TikTok-edge warning is expected: these videos are for Shorts and Reels.

## 8. Finish and check

```bash
python3 $K/finish.py Projects/<slug>      # loudness, technical checks, Exports/<Language>/<slug>/<slug>.mp4, review.png
```

Fix every FAIL. Then look at `review.png` and at full-size frames of three captions: whole, spelled as in the script, on the right picture? You cannot
hear the video, so say so and ask the user to listen for mispronounced words.

## 9. Hand over

Send the video. Then make **three thumbnails** by following `references/thumbnail.md` (English video: plan them with the skills `youtube` and `yt-package` first, own way if that does not come out well; Telugu and Kannada: own way): strong graphics made for the purpose, one or two helper graphics from the topic, one of the skill's own fonts, a plain question that makes people need the answer, and
helper elements that belong to the topic. Send the preview, recommend one with the reason, ask which they like, and export it. After that make, for **every** video and without asking whether they want it, the title, description, hashtags and tags for YouTube **and** the caption, hashtags and cover for Instagram, by following `references/seo.md`: find the words people
really search for on this topic, ask which writer to use (`references/writers.md`), check its text, and save it in `Exports/<Language>/<slug>/`, one file for each thing: `youtubeTitle.txt`, `youtubeDescription.txt`, `youtubeTags.txt`, `youtubePinnedComment.txt`, `instagramCaption.txt`. Then run `python3 $K/handover.py Projects/<slug>` and fix every FAIL; add `--altered` if the video shows realistic people, places or events that AI made or changed. It writes `ready.json`, the sign that this video is finished: after any later change to the video, thumbnail or texts run it again. A title may tease, but not say
something untrue. Say in a line what you are unsure of. When they state a lasting
preference, offer to save it in `Rules/`.

**The work ends here.** This skill does not upload or post. Say where the finished files are (`Exports/<Language>/<slug>/`): the video, the chosen thumbnail, the Instagram cover, and the YouTube and Instagram texts ready to copy. The user puts them up themself.
Add one line for them: realistic AI pictures need YouTube's "altered content" answer, and Instagram also wants its AI label for a realistic AI voice.

## Always

- **ElevenLabs and Cartesia are for the voice only.** Never use them for pictures, video, music or sound effects, and never spend their credits on anything but speech. Every picture is
  built in Blender or Remotion, or is real footage. Offer AI video only if the user asks for it themself.
- References are for style. Never cut, trace or reuse their footage, characters, logos or words: it is other people's work, and YouTube does not
  pay for reused content.
- **A person in a video or thumbnail is a 3D character in the look of an animated film,** `boy()` or `girl()` from `references/star.py` (a new one: `references/characters.md`), in every style built in Blender, unless the user or the style asks for
  something else (flat drawings in `flat-infographic`, real people in `real-footage`). Always our own character, never one from a film.
- **When someone is owed a credit,** a licence, a person's finding or a name the user gives, write it in `Projects/<slug>/credits.txt` at once; it goes into the description ("Credits" in `references/seo.md`).
- **First choice is material that needs no credit line:** our own work, public domain or CC0. Good places: Blender Studio's Human Base Meshes (already in `assets/models`), Poly Haven (surfaces, light, objects),
  Kenney and Quaternius (simple 3D models). Check the licence on the page of that very item, and skip "personal use" or no licence at all. CC BY or "free with attribution" only when nothing free of it shows the thing, and then with its credit. Ask before each download, saying what, from where and how big.
- **Each video has its own folder inside its language's folder, `Exports/<Language>/<slug>/`** (`Telugu`, `Kannada` or `English`), made by the scripts from the letters of the script. Everything finished for it goes there and nowhere else: video, thumbnail, title and description, captions, covers. Nothing loose in `Exports/`.
  The video has the name of its folder; all other files have the same names in every folder (`youtubeTitle.txt`, `youtubeThumbnail.jpg`, `instagramCover.jpg` ...; the list is in `handover.py`). Keep them.
- Never overwrite a video; `finish.py` adds `V2`.
- **Names have no spaces and are written in camelCase,** in English letters. `<slug>`, the name of the project, its folder and its video, says the topic in two to four words: `howFogForms`, `phoneBatteryCold`.
  A project that is already there keeps its name.
- Remotion is free for individuals and companies of up to three people; larger ones need a licence.
