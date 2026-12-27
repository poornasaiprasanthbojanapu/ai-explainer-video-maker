# Style sheet

Thirty styles, measured from popular Telugu, Hindi and English science Shorts (1-17) and from the most-watched long explainers in English and Telugu (18-30). Exact caption, colour and transition values are in
`assets/styles.json`, which `build_edit.py` applies; this file says how to shoot and cut each one.
Take the *style* only: no footage, characters, logos, names or script lines from a reference.

1. [What they share](#what-all-of-them-share) · 2. [Cutaway 3D World](#1-cutaway-world) · [Workshop Machine](#2-workshop-machine) ·
[Dark Studio](#3-dark-studio) · [Toon DIY](#4-toon-diy) · [Flat Infographic](#5-flat-infographic) ·
[Talking Characters](#6-character-story) · [Real Footage](#7-real-footage) ·
[Body Cutaway](#8-body-cutaway) · [3D People](#9-people-3d) · [Mini World](#10-mini-world) · [Map Story](#11-map-story) ·
[Colour Pop](#12-color-toon) · [X-ray Build](#13-xray-build) · [Black Stage](#14-black-scale) ·
[Food Comedy](#15-veggie-comedy) · [Forest Story](#16-forest-fable) · [Toy Cartoon](#17-toon-animals) ·
[Stick Maths](#18-stick-maths) · [White Page](#19-stick-comedy) · [Countries](#20-history-toon) · [Whiteboard](#21-whiteboard) · [Gears](#22-gear-money) ·
[Newspaper](#23-paper-docu) · [Globe](#24-word-globe) · [Quiz](#25-quiz-show) · [Tech News](#26-dark-tech) · [Little Beings](#27-blob-lab) ·
[Golden Epic](#28-epic-days) · [Old Tape](#29-tape-mystery) · [Deep Dive](#30-depth-dive) · 3. [Adding a style](#a-new-style)

## What all of them share

- **The picture never rests.** Something moves in every frame, and the first frame is already the subject in action.
- **Few hard cuts.** Of seven engineering videos measured, four have no detectable hard cut at all (40 to 176 s): the camera travels,
  dives through a surface, or whips. Only infographics and character videos cut often (every 1.6 to 5 s).
- **Captions are short:** 1-4 words, one group at a time, one coloured word, the same place throughout.
- **Labels name the part at the moment it matters,** then leave. One at a time.
- **Loudness** is about -14 LUFS in most, so `finish.py` aims there.
- Many channels put captions at 72-78% of the height. Ours end at 65%, because the Shorts and Reels buttons and title cover the rest.

## 1 cutaway-world

- **Picture:** saturated blue sky, turquoise water, the ground sliced open like a cake: grass, brown layers, dark rock. Real
  proportions, simple materials, small people or vehicles for scale. Start from `clean_look.py`.
- **Camera:** one continuous journey. End each shot moving in the direction the next one starts, then use `push`. Good moves: sink
  from the surface into the ground, follow the drill or water, rise to show the whole thing.
- **Forces:** thick arrows, blue for water and pressure, yellow for the answer pushing back. Flows are glowing dotted lines (`flow()`).
- **Labels:** pale yellow plate for places, dates and numbers ("66 DAYS"). **Captions:** white, key word amber.
- For Telugu, a dark box behind the caption also suits it: `"caption": {"box": true, "size": 62}`.

## 2 workshop-machine

- **Picture:** a machine on a dark bench in a garage; tools blurred behind. Steel plus one strong red. The casing is cut so the red
  cut faces show what is inside.
- **Build it up:** begin with one familiar part, add a part per line, and run the machine only when all are in place. This is what
  makes such videos satisfying. Repeat the cycle in slow motion once, then at speed.
- **Labels:** thin leader line to the part: `"label": "PISTON", "label_xy": [x, y]`. Read x and y off the still (1080x1920).
- **Cycles:** `"steps": ["SUCK", "SQUEEZE", "BANG", "BLOW"]` at the top level and `"step": 1` on each line.
- **Captions:** the word being spoken turns orange. **Light:** one warm key, cool rim, sparks or glow at the key moment.

## 3 dark-studio

- **Picture:** one object floating on deep navy with faint dust. Slow quarter turns. Only the part being discussed glows, in its own
  colour, and keeps that colour all video long. Use `studio()`, `glow()`, `glass()`.
- **Header:** each shot has `"kicker": "SAFETY"` (English, small) and `"title": "ఒక్క పిన్‌తో రక్షణ"` (2-4 words). The title
  says the point, the caption says the sentence, so the two must differ.
- **Pace:** calmest of all, 4-6 s a shot. Something must still change halfway: a part lights up, splits or unplugs.
- **Transitions:** `fade`; keep the object in the same place across the fade so that it seems to transform.

## 4 toon-diy

- **Picture:** `toon()` paint, `outline()` ink lines, `toon_view()` flat light. Plain wall, wooden table or green cutting mat. Parts in
  three or four clear colours, tubes and wires each a different colour.
- **Tell it as steps:** one action per shot, hands not needed: parts fly in, snap, glue, fill. Sound on every snap (`pop-medium-in`, `cartoon-pop`).
- **Dark turn:** if the result is light, dim the room for the payoff.
- **Pay-off:** the finished thing working, held 3 s or more, with a burst of stars or bubbles and one shouted label.
- **Safety:** say so on screen when a step needs an adult, heat, mains power or a blade.

## 5 flat-infographic

- **Picture:** Remotion, no 3D. Night-blue or deep green gradient, one large flat drawing in the middle: dial, clock, bars, map,
  planet, animal. White shapes with orange and sky blue; yellow only for what matters.
- **Numbers are heroes:** count them up (`Count`), fill bars to scale, sweep dials. Show each number as a picture, never only as text.
- **A mascot** can react to the facts. Design an original one for the channel and keep it in `Assets/`; do not copy one from
  another channel.
- **Series tag:** `"tag": "WHAT IF #1"`. Progress bar on top is on by default. **Captions:** huge capitals, two words.
- **Pace:** new drawing every 1.5-3 s, `flash` between ideas. Calmer nature topics: `"caption": {"box": true, "size": 60, "upper": false, "font": "Poppins", "weight": 700, "words": 5}` with `"transition": "fade"`.

## 6 character-story

- **Picture:** organs, food or germs with faces, in glossy cartoon 3D: a simple shape (`ball()`, `tube()`, `slab()`), `tissue()` or `mat()`, and `face()`.
- **Made with:** Blender: copy `figures.py` to `shots/figures.py`. `face()` goes on any object, `stick()` holds it there, `feel()` changes the mood, `blink()` keeps it
  alive. Squash and stretch the whole body a little on every action.
- **Story:** two characters, one who knows and one who asks. Build each once in `shots/common.py`, so that they stay the same. One action per shot, 4-6 s.
- **Captions:** one word at a time with a warm gradient. A Telugu word can be long; it shrinks to fit.
- Original characters only: no film characters, no real people's faces.

## 7 real-footage

- **Picture:** real photos and clips of the real thing, each with a slow push, or a cut-out on black or stars.
- **Sources, in this order:** `Raw footage/`; NASA, Wikimedia Commons, Pexels or Pixabay after reading each file's licence. What cannot be
  filmed is drawn or built in 3D, never passed off as real. List every source and licence in the script file. Ask before downloading.
  `yt-dlp` is for the user's own videos or Creative Commons ones, not for lifting other people's.
- **Doodles:** `"label": "ocean", "label_xy": [x, y]` draws a hand arrow to the thing.
- **Transitions:** `whip`, with `whoosh-fast-soft`. **Captions:** small, white, two words.
- Save as `shots/s01.jpg` or `.mp4`. In the line, `"from": 12.5` starts a clip later and `"focus": 0.2` keeps the left side of a wide one.

## 8 body-cutaway

- **Picture:** the body sliced open in profile or front view, glossy tissue, on plain black or deep teal. One organ or tube fills the frame. Calm and clean: no gore, no wounds.
- **Follow one thing:** a grain of rice, a bubble, a pill, a drop of blood. It is there in frame one and the camera never loses it. This is what holds people.
- **Made with:** Blender: copy `figures.py` to `shots/figures.py`. Stack cut layers with `slab()` (holes are the passages) in `tissue()` colours under `body_light()`; the thing followed moves with `travel()`; vessels are `tube()`, `glass()` and `flow()`. Trace the outline from an anatomy source, never from a reference video.
- **Colours keep their job:** tissue pink-red, food path amber, air teal, the thing followed pale and bright.
- **Labels:** leader line to the part, in the audience's language. **Pace:** 10-26 s is enough for one event; long dives, few cuts.
- **Facts:** health claims need a first-group source each. Compare every still with a textbook picture (left and right, which pipe is in front), and say if a part is left out or simplified.

## 9 people-3d

- **Picture:** a stylised 3D person, clearly animated, in a simple bright room with few props. The face reacts before the explanation starts.
- **Shots:** face, hand and object, inside view, result. A new angle every 2-3 s, joined by a `whip` or a dive into the object, so there are few hard cuts.
- **Made with:** Blender: copy `references/star.py` and `references/sculpt.py` to `shots/`. Two ready characters of our own: `boy()` and `girl()`, with real strands of hair, skin and
  eyes as in an animated film. The face runs by frame: `boy(at=(0, 0, 0), face=[(1, "calm"), (40, "shock")], blink=(30,), talk=(50, 90), shirt="#...", trousers="#...")`; moods are in `EXPR`. `walk(p, 1, 45, (x, y, 0))`
  walks; `key()` turns `.head`, `.arm_r`, `.fore_r`, `.leg_r` and the rest. For someone new, read `references/characters.md` first, then `film_person(head=Star(body=, skin=, hair=, iris=, long=), ...)`. Keep the same person and clothes through a whole video.
  Another expression takes a few seconds to build. The mouth opens and shuts in rhythm, not to the exact word, so do not hold on a talking close-up. Keep to standing, walking, pointing, holding, looking and reacting, and cut to the object for the rest. Original adults only, never a real person's face; no blood, no weapons aimed at anyone.
- **Survival what-ifs:** a small running counter at the top (time left, depth) can carry the whole video. Every number on it is a claim.
- **Captions:** small, white, two words, no colour: the acting does the work.

## 10 mini-world

- **Picture:** a small sunny world seen from above at about 45 degrees, like a model on a table: turquoise water, bright grass, red roofs, chunky rocks. The whole problem fits in one frame.
- **Build it live:** each line adds or changes one thing in the same place: dig, drop in, pump out, flood, fix. Show the attempt that fails before the one that works.
- **Camera:** stays with the same spot; slow drift and push only, no hard cuts. One short dive under water or into the wall.
- **Made with:** Blender: copy `mini_look.py` to `shots/common.py`. It has `world()`, `land()`, `house()`, `tree()`, `rock()`, `drop_in()` and the camera `look_down()`; add `water()`, `flow()` and your own parts.
- **Very short version:** a single mechanism, fixed camera, 10 s, that loops. **Colours in captions:** key word yellow, danger red, water cyan (`accent` per video).

## 11 map-story

- **Picture:** a real relief or satellite map, the place filled in one strong flat colour with a thin dark edge; neighbours in other colours. The first frame is the odd shape itself.
- **Move the map:** fly between places, slide a country over another to compare size, grow and shrink borders by year, draw routes as glowing lines.
- **Little people:** simple bean-shaped figures with dot eyes act out history between map shots. Design your own.
- **Made with:** `GeoMap`, `Draw`, `Bean` in `styles.tsx`; Natural Earth outlines (public domain, GeoJSON in `shots/art/`), NASA Blue Marble if a real ground is wanted. Name the sources in the script file.
- **Facts:** borders are sensitive. Natural Earth draws lines as held on the ground, which is not India's official outline: for India check against the Survey of India map, give the year for old borders, and say "claimed by" where countries disagree.
- **Labels:** place names on the map, tilted with the land. **Captions:** small, white, up to three words.

## 12 color-toon

- **Picture:** flat vector shapes, no outlines, two-colour gradient backgrounds that change with every idea: purple to orange, blue to cyan, blue to pink. Things may have faces and thin limbs.
- **Circle zoom:** a round window opens over the body or object and shows the small thing inside.
- **Labels:** a tilted yellow or red plate with one or two words, or a number turned into objects ("437 trillion" as a pile, not only as text).
- **Pace:** one idea per 3-5 s, hard cut on the word, then everything bounces a little.
- **Made with:** `Art` (gradient), `Plate`, `ZoomWindow`, `Draw` in `styles.tsx`. **Tone:** dark humour is fine, danger is never made to look fun.

## 13 xray-build

- **Picture:** one animal or machine side on, always at the same place and size, in a painted landscape. Skin, muscle, bone and organs are separate layers.
- **Story:** "You can't build this": start with a skeleton, find what breaks (too heavy, too hot, no blood), add the part that solves it, and find the next problem. The finished creature is the last shot.
- **Show the problem:** white arrows for weight, a thermometer for heat, the whole body going grey when it dies, glow where the fix works.
- **Captions:** one huge word at a time, capitals and yellow for the important ones, white for the rest. **Labels:** the number on top ("6 TONS").
- **Made with:** `Build`, `Weight`, `Thermometer` in `styles.tsx`; layers are SVG you draw, or free-licence PNGs in `shots/art/`, checked against an anatomy source.

## 14 black-scale

- **Picture:** pure black, one bright object in the middle, nothing else. Zoom out so that the last object becomes a dot beside the next.
- **Rhythm:** each step takes the same time and the jump gets bigger; the largest surprise is last. For shapes and maths, one line draws itself without a cut until the pattern closes.
- **Title stays on:** a short question at the top all the way through (`"tag"`), as there may be no voice.
- **Numbers:** a thin measure line and the size beside each object, drawn to true scale. If it cannot be to scale, say so on screen.
- **Made with:** `Art black`, `ScaleLadder` (true scale) and `Draw` in `styles.tsx`; NASA pictures (public domain) for planets, SVG for shapes. **Safety zone:** keep the object above y 980.

## 15 veggie-comedy

- **Picture:** a sunny kitchen, real-looking wood, tiles, jars and plants, softly blurred. On the worktop stand vegetables with large eyes, heavy lids, strong brows, thin arms and legs. The food itself looks real; only the face and limbs are cartoon.
- **Cast:** three to five, each with one clear temper that never changes (the crier, the hothead, the calm one, the suspicious one) and at most one prop that shows it (headband, foil hat, magnifying glass). The outline and colour alone must tell them apart.
- **Shots:** fast: a cut every 2 to 3 s. One line, one feeling, one reaction: whoever speaks fills half the frame, then cut to the others' faces. Big moves: arms up, a faint, a push-up, a run. A wide shot of the group at the start and the end.
- **Story:** in the first 2 s someone panics or accuses. The fact is what settles the quarrel, and the last shot turns it round once more. The joke may exaggerate; the fact may not.
- **Made with:** Blender: copy `animals.py`, `sets.py`, `star.py` and `sculpt.py` from `references/` to `shots/`, then `from sets import *`.
  `kitchen()`, then `food("tomato", (x, y, 0), .8, "scared", turn)`; kinds: tomato, carrot, chilli, beet, brinjal, onion. `feel(c, frame, mood)`, `say(c, a, b)`, `wink(c, frame)`, `look(c, [(frame, right, up)])`, `stroll(c, a, b, (x, y, 0))`, and `key()` on `.arm_l`, `.arm_r`, `.root`.
- **Voice:** one narrator can speak for all; a different voice for each is better if there are several.
- **Captions:** three words, key word yellow, low in the frame, never over a face.

## 16 forest-fable

- **Picture:** a green wood with a sunny clearing, haze between the trunks, a path, flowers and grass. Soft furry animals with large gentle eyes; the hunter among them is large and calm, the hero small.
- **Shots:** slower: 4 to 6 s each, eye level of the small one, a slow push in. A wide shot opens every new place. Feelings show in ears, brows and tail before the words come.
- **Story:** a wish, a mistake or a danger, a clever way out, and one plain sentence at the end that says what it means. For a fact video, the animal's real ability is the way out, checked like any claim.
- **Made with:** as style 15, with `forest()` and `animal("rabbit", (x, y, 0), .9, mood="happy", turn=14)`; kinds: rabbit, cat, lion, bear, fox, rat. Lion and fox stand on four legs. Fur takes 2 to 3 s for each frame in draft, so keep to three animals in a shot.
- **Better animals:** for one that carries the video, follow "From a picture to a 3D character" in `characters.md`.

## 17 toon-animals

- **Picture:** smooth toy-like animals without fur, bright green hills, turquoise sky, round trees like balls, everything in full colour and sharp.
- **Shots:** 2 to 4 s; the trick is seen from the side with both animals in the frame. Prepare a move, do it, then hold the face for half a second.
- **Story:** one wants something, tries three times, and each time it goes wrong in another way. Good for levers, balance, traps, magnets and echo. No one is hurt for real.
- **Made with:** as style 15, with `hills()` and `animal("cat", ..., furry=False)`; much quicker to draw than fur. `coat=(coat, light parts, inner ear, iris, brows)` gives new colours.
- **Captions:** large, two words, key word orange.

## Styles 18 to 30

All are drawn with Remotion from `popular.tsx`, so they need no Blender and are quick to make. Before writing a shot, open `references/examples/<style>.tsx`:
a finished four-second shot in that style. Copy its form, not its content. Common to all: the picture stays above y 980; whatever should be there in the first
frame gets `at={-1}`; one shot shows one change.

## 18 stick-maths

- **Picture:** pure black, one small stick figure in one bright colour, and white or coloured symbols as big as the figure. Nothing else on the page.
- **Story:** without words the figure finds something, touches it, and it changes: push a number, pull a line longer, fall through a root sign. Every step follows from the last; the joke is the rule itself.
- **Show it truly:** what appears must be correct at every moment, also between two steps. Count the dots.
- **Pace:** no hard cuts inside the scene; the camera only moves back when the sums grow. End on a view far larger than the start.
- **Made with:** `Art black`, `Stick` (`acts`: stand, walk, run, push, point, lift, think, cheer, fear, shrug, sit), `Say`, `Draw`. **Captions:** small and white.

## 19 stick-comedy

- **Picture:** white page, black lines, one or two spots of colour. Stick figures with big round heads; props drawn a little better than the people.
- **Tone:** dry and calm. The voice says something serious, the picture shows what it really means. One joke per line, then on.
- **Pace:** 2-3 s per drawing, hard cuts, almost no camera. Change the pose or the face on the word that matters.
- **Rules of society** (consent, money, manners): compare with something simple from home and never laugh at the person who is hurt.
- **Made with:** `Paper`, `Stick` (`mood`, `hair`, `hold`, `talk`), `Bubble`, `Say`. **Captions:** dark on white (`light` is set).

## 20 history-toon

- **Picture:** white page or a plain map. Countries are their own outline with eyes, thin arms and legs; leaders are bean figures (`Bean`). A year stands on top.
- **Story:** a quarrel between neighbours: who wants what, who promises, who breaks it. Speech bubbles of up to four words; modern jokes such as phone messages (`Phone`) are fine when the fact stays right.
- **Mix:** character scene, map with arrows (`GeoMap`), character scene. Cut every 2-4 s.
- **Care:** people died in wars, so joke about decisions, not victims. No party signs, no real faces. Borders: see map-story. Check each date and number.
- **Made with:** `countryShape` + `Alive`, `Bubble`, `Phone`, `Say`; outlines from Natural Earth in `shots/art/countries.json` (public domain).

## 21 whiteboard

- **Picture:** white board, black marker, two or three colours, a hand that draws. The drawing grows across one large page and the last shot moves back to show it whole.
- **Story:** one idea, one simple drawing, a few handwritten words. Draw while the voice names the thing: the line must end on the word.
- **Pace:** something is always being drawn; 3-6 s per drawing. Never let the hand cover the point at the moment it matters.
- **Books:** tell the idea in your own words with your own example. Never read out or copy a summary, and name the book.
- **Made with:** `Paper`, `Sketch` (strokes with `at` and `to`), `Write`, `Hand`. Only simple outlines: 5-8 strokes a shot.

## 22 gear-money

- **Picture:** deep blue or cream paper, thin cream lines, one or two accent colours. Toothed wheels carry one word each and turn each other; graphs draw themselves.
- **Story:** the system is a machine. Show one wheel, add the next, then let one jam or run too fast and follow what happens along the chain. Come back to the same graph at the end.
- **Numbers:** a line without numbers is only an idea: say so ("roughly like this"). A real graph needs its years, units and source.
- **No advice:** explain how it works, do not tell anyone what to buy.
- **Made with:** `Gear` (centres (teeth + teeth) x 8.6 apart, opposite `speed`), `Chart`, `Stick` in cream, `Paper grain dark`.

## 23 paper-docu

- **Picture:** a table with paper: a newspaper page, a yellow pen over the words that matter, cut-out things with a white edge that slide in with small jerks, like stop motion.
- **Story:** start with the headline that sounds impossible, then go back: date, person, first small mistake. A new piece of evidence every 3-4 s.
- **Truth:** headlines are your own words and the page has an invented plain name. Never show a made-up page as a real paper, and never put words in a real person's mouth.
- **Made with:** `NewsPage`, `Cutout` (own SVG, or free-licence pictures without background), `Chart`, `Scribble`. **Labels:** dates on yellow plates.

## 24 word-globe

- **Picture:** a turning Earth on black; glowing words in many colours pile up around it, a little askew, one per beat.
- **Story:** very fast and cheerful: a thousand years in a line, then one short stop. Words on screen are not the captions: they are the things that arrive ("ships", "gold", "more pepper").
- **Pace:** a new word every 0.3-0.5 s, a new place every 2 s. Let the globe turn to the next place before it is named.
- **Made with:** `Globe` (land only, no borders; `fill` only after reading the note on borders in map-story), `WordRush`, routes with the `place` function. **Captions:** two words, small, below.

## 25 quiz-show

- **Picture:** purple or blue stage, a gold-edged question, answers in rows, a round clock that turns red. The thing asked about stands in the middle.
- **Story:** question in the first second, 2-4 s to think, the answer lights up, then one surprising reason. Three to six questions, each harder; the last one is left for the comments only if the description answers it.
- **Fair:** exactly one right answer, checked; the wrong ones are plausible. The voice does not read the letters A to D.
- **Made with:** `Quiz` on `Art`; `think` sets the clock. Two answers go under each other, four in pairs. **Sound:** a soft tick, one bright tone for the answer.
- **Own look:** do not copy the board, tune or name of a television show.

## 26 dark-tech

- **Picture:** near black, a program window that types by itself, bright app tiles, one rough red arrow that says what everyone thinks.
- **Story:** what happened, why it matters to you, what to do; in 40 s. Dry, quick, no greeting.
- **Pace:** cut every 1-2 s, the words land on the cut. One joke every 10 s at most.
- **Signs:** draw your own simple signs; no company logos, no real screenshots with names. Show no working attack and no real password or key.
- **Made with:** `CodeWindow`, `Tile` (`cross` strikes it out), `Scribble`, `Say`, `Paper` in #0B0E16. **News goes old:** put the date in the description.

## 27 blob-lab

- **Picture:** a round white table on dark grey; dozens of small beings of two or three colours walk, eat, double or vanish. Above it a graph grows from the same numbers.
- **Story:** "What if everyone simply ...?" Give one rule, let it run, be surprised; change one rule, run again. Two or three runs are a video.
- **Truth:** work out `counts` with a small program from the rule you state; never draw the curve you would like. Say that it is a model.
- **Made with:** `BlobWorld` and `LiveGraph` with the same `kinds` and `day`. Good for evolution, epidemics, traffic, queues, chance.

## 28 epic-days

- **Picture:** dark red to brown, gold light from behind, glowing dust that rises. Heroes stand on tall cards; the day or chapter comes in gold letters.
- **Story:** by days or chapters. Each has one question (who leads today?), one turn, one fall. A card that falls turns grey and the next stands up.
- **Respect:** these are sacred stories to many. Name the version you follow (which telling, which translator), say "in this telling" where they differ, no jokes about gods, no film pictures or serial scenes.
- **Made with:** `GoldTitle`, `Embers`, `HeroCards`; own figures as silhouettes, or old paintings that are in the public domain. **Voice:** slower and deeper; `fade` between days.

## 29 tape-mystery

- **Picture:** an old video tape: rounded glass, fine lines, a clock in the corner, REC blinking, washed-out colours. Inside it photos, a map or a drawn scene, moving slowly.
- **Story:** begin at the strange moment, with the time. Then what is known, what people guessed, and what was found. Mark guesses as guesses; end on the true state, also when it is "nobody knows".
- **Truth:** a drawn or remade scene must not pass as a real recording: write "re-creation" on it. For events with victims: no shock pictures, no blame without a court or an official report.
- **Made with:** `Tape` around SVG or a free-licence photo, `Typed` for case notes. **Sound:** tape hiss, one low tone.

## 30 depth-dive

- **Picture:** straight down. The colour darkens as you sink, a ruler runs along the left edge, and each thing hangs at its true depth. The first frame shows the surface and something familiar.
- **Story:** known things first, then a jump that is too long to be comfortable: let the emptiness last a second. The last thing is the surprise.
- **Scale:** `px` (pixels per metre) stays the same through a shot, so distances are true; the things themselves are not to scale: say it once in the description. Also for mines, wells, layers of earth, or upwards through the air with other `colors`.
- **Made with:** `Dive` inside `Paper`: `stops` (when at which depth), `marks` (`m`, `name`, `draw`). Slow down at each mark, about 0.4 s.

## A new style

When `references.py` reports a video no style covers, open its two sheets and compare. If it fits a style, add its id to that style's
list in `References/Style Sheet/matches.json` (`{"cutaway-world": ["<id>"]}`; make the file if needed). If it is truly different, copy the nearest preset in `assets/styles.json` under a new name and number, change what you can see
(font weight, case, highlight, box, label, transition), add a section here, run `style_board.py`, and show the user.
