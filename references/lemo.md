# Lemo-Opuscar styles

A separate, free library of 99 film styles, each drawn in code as a web page. It is not part of this skill: it sits in `~/lemo-opuscar` (`$LIB` below).
**Never copy its guides into this skill or give them to others:** its licence lets a user follow them for their own films, commercial ones too and without credit, but not share them on.

`lines.json` gets `"style": "lemo:<slug>"`. Script, facts, voice, captions, sounds, thumbnail and hand over stay as in SKILL.md; only the pictures are made the library's way.

## Making the pictures (instead of sections 5 and 6 of SKILL.md)

1. Read `$LIB/styles/<slug>/STYLE.md` whole, sections 2, 3, 8, 9 and 13 of `$LIB/DIRECTOR.md`, and sections 2, 8, 9 and 10 of `$LIB/TECHNIQUE.md`. `STYLE.md` decides the look; story and shots come from the user's script.
2. Write `shots.md`: per line what is seen, what moves, the camera move, and the one moment only this style can do. Only then look at the example, for technique and never for its story: `lemo.py demo <slug>`, then `$LIB/styles/<slug>/demo/` and `DEMO.md`.
3. Write **one page for the whole film**, `Projects/<slug>/film/index.html`. `lemo.py render` puts `timing.json` beside it (fps, duration, shots with start and frames, words with their times):

```html
<canvas id="c"></canvas><script type="module">
const T = await (await fetch('timing.json')).json();
const c = document.getElementById('c'), g = c.getContext('2d');
c.width = 1080; c.height = 1920; c.style.width = innerWidth + 'px'; c.style.height = innerHeight + 'px';
window.DUR = T.duration;                       // exactly this, or the last shots come out short
window.render = t => { /* draw the frame at t; no Date.now, no Math.random without a seed */ };
await document.fonts.ready; window.READY = true;
</script>
```

   `/core/lib.js` and `/node_modules/three/build/three.module.js` are there to import. Its own films lie flat (1920x1080): make the picture again for 1080x1920, do not crop it.
4. `python3 $K/lemo.py render Projects/<slug> --stills`, judge `stills/sheet.jpg` beside `$LIB/styles/<slug>/poster.jpg`, fix, and get the user's yes as in section 6. Then `--draft`, then without either: it writes `clips/<id>.mp4` for `build_edit.py`.

## What we do differently from its guides

- **Its questions:** skip them, ours have been answered. No storyboard question, no language question.
- **Voice, music, sound:** ours. Do not install its voice or music parts. Sound effects from `sounds.py`.
- **Captions:** ours, so draw no subtitles in the page. Keep y 1000-1250 and the bottom 670 px free of anything important. Words that are part of the picture (a label, a number, a title) may be drawn in the page: Telugu joins correctly there; use `assets/fonts/NotoSansTelugu.ttf`, `AnekTelugu.ttf` or, for Kannada, `NotoSansKannada.ttf`, copied into `film/fonts/`.
- **Caption look:** set `"colors": {"accent": …, "ink": …}` and `"caption": {…}` in `lines.json` from the style's own colours. **On a light picture** (paper, whiteboard, sky) add `"light": true` to `caption`: dark words with a white edge, otherwise they are white on white. Look at one frame with a caption before the full render. Transitions are `cut`, because the film moves by itself.
- **Material:** only CC0, public domain, or drawn by us. Its guides also allow CC BY, which needs a credit: ask the user first, or leave it out.
- **Maps:** its section 13 asks for borders as China draws them. Do not follow that. Use the rule under `map-story` in `styles.md`, and for India the Survey of India outline.
- **Real people, brands, known characters:** not even where an example has them (the small orange mascot is Anthropic's).
- **✦ styles** (Text Flash Cuts, Comic History Cartoon, Manga Panels) need an image generator of the user's own. Without one, say so and offer a close one.

## Good first choices for facts and explainers

| Topic | Styles |
|---|---|
| How a thing works inside | L47 Line-Art Cutaway, L46 Exploded Teardown, L48 Color-Coded Mechanism, L44 Blueprint |
| An idea explained simply | L15 Whiteboard, L16 Chalkboard, L18 Stick-figure, L20 Marker on Paper |
| Body, cells, materials | L89 Under the Microscope, L13 Colored-Pencil, L51 Assembly-Line Diagram |
| Heat, energy, electricity | L93 Thermal Camera, L73 Circuit Board, L76 Oscilloscope Math |
| Places, weather, routes | L98 3D Map Explainer, L86 Satellite Briefing, L75 Flow-field Wind Lines, L97 Transit Map |
| Numbers, size, comparisons | L94 Data Storytelling, L41 Scale Zoom, L99 Blob Simulation, L96 Data Physicalization |
| History | L2 Newsreel, L35 Vintage Collage, L90 Archive Light Table |
| Stories for children | L79 Paper Pop-up Book, L9 Crayon Picture Book, L78 Brick Toy, L22 Shadow Puppetry |

These are a start: judge by the topic, as for our own styles, and do not give the same one by habit.
