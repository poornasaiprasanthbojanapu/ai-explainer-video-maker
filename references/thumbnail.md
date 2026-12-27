# Thumbnails and covers

Three real alternatives per video, drawn on this computer: our own 3D or flat graphics, heavy Telugu display fonts, a few helper elements. No AI image service.

**First look at the video's language.** English: start with "English videos" below. Telugu or Kannada: go straight to "Design it".

## English videos: the two thumbnail skills first

Both come with the writing helpers (`doctor.py --writer`). They plan and check in English; they draw nothing themselves, so the picture is still made here with `thumbnail.py`.

1. **Plan:** the skill `youtube` (or `claude-youtube`): `thumbnail <title>, <topic>, <niche>`. It gives one main design (what the eye hits first, feeling, words, colours, layout) and three variants.
   Its variants change one thing each; the user should see three different ideas, so take its main design and replace weaker variants with other kinds from the tables below.
2. **Words with the title:** the skill `yt-package`. Run its `title.py` for each pair and use pairs without a serious remark: `python3 ~/.claude/skills/yt-package/title.py --title "..." --thumb "THREE WORDS"`.
   At most three words on the picture, and not the title's words.
3. **Draw** all three as in "Make it", with `"font": "anek"` or `"block"` (both have English letters).
4. **Judge** them with the 1 to 5 score in "Design it" and "Look before the user does". Picture and words must say the same: no nearly empty red battery under "STILL 60%".

**If it does not come out well, use this page's own way,** the one for Telugu, from "Design it" on, with English words: when a skill is missing or fails, when its plan needs what we do not use (a photo of a real person, an outside picture service, a brand logo),
when a picture scores under 4 after two rounds, or when the user does not like the three. Do it without asking, and say so in a line.

These rules stand above both skills: true words only (`facts.md`), no picture service unless the user allows one, own 3D characters, 9:16 for Shorts. They write for 16:9: for a Short, set the plan upright, words in the upper part and hero below.
Do not ask for the user's other videos to learn their voice, and leave out their click-rate promises: those are not measured on this channel. Merge their closing question into ours.

## Design it

**One idea, seen in half a second.** The viewer should ask themself something that only the video answers. Pick three *different* ideas, not one idea in three colours:

| Idea | Picture | Words |
|---|---|---|
| Contradiction | A dead, frozen phone whose battery still shows 60% | "60% ఉంది.. *మరి OFF ఎందుకు?*" |
| Two halves | Cold and warm, broken and working, before and after | "చలిలో ఫోన్ తీస్తే.. *ఏమవుతుంది?*" |
| A character reacts | The hero object with a face, large, in trouble | "నేను *చావలేదు!*" |
| Scale | Something huge beside something small | A number: "*660* టన్నులు!" |
| Inside view | The thing cut open, one part glowing | "లోపల *ఇదా?*" |

**A thumbnail is the hook before the hook:** its only job is that someone scrolling past must open the video. Choose the words first, then draw the picture that makes them
stronger: words and picture each hold half of the puzzle.

**The words must open a question the viewer cannot close alone.** Test each: after reading it, do they need to know *why*, *how* or *what then*? If the thumbnail already
answers it, or it only names the topic ("ఫోన్ బ్యాటరీ ఫ్యాక్ట్స్"), throw it away. Write ten, keep three of different kinds:

| Kind | Example | Why it pulls |
|---|---|---|
| Two facts that cannot both be true | "60% ఉంది.. *మరి OFF ఎందుకు?*" | The mind wants to repair it |
| The plain question everyone has had | "చలిలో ఫోన్ బ్యాటరీ ఎందుకు త్వరగా *అయిపోతుంది?*" | They have seen it happen, so it is about them. The topic is clear at once |
| Cut off before the result | "చలిలో ఫోన్ తీస్తే.. *ఏమవుతుంది?*" | They picture themself doing it |
| The object speaks | "నేను *చావలేదు!*" | Then what happened to it? |
| A hidden thing everyone has seen | "ఈ రంధ్రం *ఎందుకు ఉంది?*" | They never asked, and now must |
| Two things that do not belong together | "ఫోన్‌కి, తేనెకి *లింక్ ఏంటి?*" with honey running over a phone | The link must be found |
| A number without its reason | "రోజుకు *22,000 సార్లు!*" | What is? |

**The plain question is the first choice, on at least two of the three:** situation + thing + "ఎందుకు" + what happens, as a friend would ask it: "చలిలో ఫోన్ బ్యాటరీ ఎందుకు త్వరగా *అయిపోతుంది?*"
Set it in three lines, the last one yellow and biggest. A clever riddle that hides the topic comes second.
Score each of the three from 1 to 5 before showing it: do I need the answer? Do I see the odd thing in half a second? Does the video really answer it? Anything under 4 is
redone. If the user dislikes them, change the idea and the picture, not only the colours or font.

Say it as people talk. Curiosity, not fear or lies: the video must answer exactly this question, and early. Nothing like "షాకింగ్" or "మీరు నమ్మలేరు", which promise and say nothing.

- **Picture:** one hero object filling 50-70% of the frame, tilted a little, a bright edge against a darker or opposite-coloured background. Make it for the thumbnail; an ordinary
  frame of the video is only the fallback. Depth sells it: something in front, the hero, something behind.
- **Words:** two to four, or a full question of up to six in three lines, one of them in the accent colour. Do not repeat the title: the two together tell more. Every word and number must be true in the video
  (`facts.md`); a question may tease, but not suggest something false.
- **Helper graphics, always one or two, from the topic itself:** small extra pictures that tell what the video is about before a word is read: a thermometer and snowflake for cold, a bolt for
  current, a germ for illness. Draw them as `.svg` in `thumb/` (thick white edge, two or three flat colours, readable at 100 px) and place them with the `art` helper, or build them into the 3D scene.
- **Helper elements, one or two more:** arrow (look here), badge (the number), ring, cross and tick (wrong and right), spark. Each needs a job. Four extras at most in all; never over
  the hero's face or the words, and none that hints at something untrue.
- **Beautiful:** one light direction, clean edges, rich colour, empty space round the words, hero and background clearly apart, nothing muddy, grey or half hidden. If it looks like a
  template or a screenshot, do it again.
- **Colours:** two strong opposites plus white, from the video's style. Yellow or white words on dark blue, black, red or purple read best.
- **Fonts:** `anek` first, unless the user or topic asks for another (see "Telugu fonts" below). Lead-in line SemiBold (`"weight": 600`) or Bold (700), key line ExtraBold (800) and huge. Anek comes with this skill in every weight. All but Anek need the internet while drawing.
- Original graphics only: no film characters, real people, brand logos or other people's thumbnails.

## Telugu fonts

For Kannada use the same names: `anek` and `block` become Anek Kannada (it comes with the skill, with the same weights: SemiBold 600, Bold 700, ExtraBold 800), `baloo` Baloo Tamma 2, `serif` Noto Serif Kannada, `brush` Akaya Kanadaka, `noto` Noto Sans Kannada; `square` and `ramabhadra` take the nearest one.

Looked at in December 2026: 60 thumbnails of much-watched Telugu fact, health, business and tech videos from 35 channels. The look that came back most is tall, square and very
heavy, in yellow and white with a thick black outline and a black fade under it; one line small, one line huge. Next come round heavy sans letters, then a black title on a
yellow strip. English words are often mixed in. Which exact font each channel uses is not known; the tall square one matched none of the free Telugu fonts it was compared with. `block` comes close to it.

| `font` | Made from | For |
|---|---|---|
| `block` | Anek Telugu ExtraBold, narrowed and made taller | Facts, mystery, news, most topics; reads best at phone size |
| `square` | Dhurjati, thickened | Film-title feeling, mythology; short words only |
| `anek` | Anek Telugu: SemiBold 600, Bold 700, ExtraBold 800 | The default: clean, modern, reads well |
| `baloo` | Baloo Tammudu 2 ExtraBold | Friendly, funny, food, children |
| `noto` | Noto Sans Telugu Black | Plain and heavy; still looks right without internet |
| `ramabhadra` | Ramabhadra | Round poster letters |
| `serif` | Noto Serif Telugu Black | History, literature, serious stories |
| `brush` | Akaya Telivigala | Hand-lettered, playful |

All are on Google Fonts under open licences, free for videos that earn money. Paid or unclear fonts (such as old Anu ones) only if the user has the licence and gives the file.

## Make it

Put the pictures and `thumbs.json` in `Projects/<slug>/thumb/`. `"art"` is one of:

- `hero.py`: Blender, one frame (`setup(128)` ... `finish()`); shares `shots/common.py`. Soft snow, foam or dough: `blob()`. Best for a premium look.
- `hero.tsx`: Remotion, default-exports an `<svg>` of the full size with `fontFamily="Telugu, Kannada, sans-serif"`; can import from `shots/common.tsx`, `kit` and `styles`.
- **People:** use `references/star.py` (with `sculpt.py`), not the simple `person()` of `figures.py`, which looks like a toy when large. `star(mood="shock", **BOY)` or `**GIRL` is the head and
  shoulders in the look of an animated film. In a still, draw with Cycles as `references/sculpt_example.py` does: start from that file. `grow(parts, k)` enlarges a head to fit a scene. No credit line is needed. Do not copy a film's character.
- a photo in `thumb/` with a free licence, or `s03@1.2`: that moment of a finished shot.

```json
{"thumbs": [
 {"id": "a", "size": "short", "art": "hero.py", "font": "block", "lines": ["ఛార్జ్ ఉన్నా", "*OFF!*"],
  "accent": "#FFD60A", "ink": "#050B2A", "text": {"max": 235},
  "helpers": [{"type": "badge", "text": "60%", "xy": [868, 1530], "size": 104, "tilt": 6},
              {"type": "arrow", "xy": [900, 1450], "to": [775, 1265], "size": 105, "bend": -0.25}]}]}
```

| Field | Meaning |
|---|---|
| `size` | `short` 9:16 for Shorts and Reels (default), `wide` 16:9 for long videos. Places are in 1080x1920 or 1920x1080 |
| `lines` | Each line grows to the full width; `*word*` is coloured. A line can be `{"t": "60% ఉంది..", "weight": 600, "max": 150}` for its own weight (Anek: 100-800) and size. `text.max` limits the letter size, `text.xy`, `width`, `align`, `tilt` move the block |
| `accent`, `ink`, `shade` | Colour of the key word; dark colour of outline and shade; where the shade lies: `top`, `left`, `bottom`, `none` |
| `kicker` | A small pill above, such as a series name |
| `helpers` | `arrow` (`xy`, `to`, `bend`), `ring` (`size`, `ry`), `badge`, `pill`, `cross`, `tick`, `spark`, `art` (`file`: an `.svg` or `.png` in `thumb/`, `size`: width); `"behind": true` puts one behind the words |

```bash
python3 $K/thumbnail.py Projects/<slug>              # drafts and thumb/out/preview.jpg
python3 $K/thumbnail.py Projects/<slug> --export a   # the chosen one to Exports/<slug>/, under 2 MB
```

**Look before the user does.** Fix every LOOK line, then open `preview.jpg` and each full picture. In the small phone version: can you read it and name the object? Are the letters
whole, spelled right, and off the hero's face? Is anything cut off? Would you stop for it? Expect two rounds or more.

Send `preview.jpg`, say which one you recommend and why, and ask which they like. Export only that one; the others can be kept for a later test.

## Where it goes

- **YouTube Shorts:** 9:16. YouTube's help page says Studio on a computer takes a custom picture, for a verified account; reports in 2026 say the phone app does too. If it is not offered,
  they choose a frame in the app. Most viewers in the Shorts feed never see it; it matters on the channel page, in search and on the home page.
- **YouTube long videos:** 16:9, for a verified account.
- **Instagram:** the same 9:16 picture as the cover. The profile grid shows about the middle 3:4, which `thumbnail.py` keeps the words inside.
