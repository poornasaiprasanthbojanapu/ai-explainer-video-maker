# Shot design

The look, colours and captions come from the chosen style in `styles.md`. This file is about what to show and when.

## The first 3 seconds

The hook has one job: make the viewer need the answer. Picture and voice do it together.

**The line** (about 4-7 words, spoken in under 3 seconds). In Telugu that is often
only 4-5 words, and "..." adds up to a second of pause, so use a comma. Pick the kind that fits the topic:

| Kind | Pattern | Example |
|---|---|---|
| Impossible but true | It has no X, and yet it does Y | రైలుకి స్టీరింగ్ లేదు, అయినా తిరిగింది! |
| Danger | One small thing goes wrong, and... | ఈ చిన్న రాయి రైలునే ఆపేస్తుంది! |
| Huge number, seen | The number, while the thing itself moves | 660 టన్నుల బ్రిడ్జి లేస్తోంది! |
| Wrong belief | What everyone thinks, denied | ఫ్రిజ్ చల్లదనాన్ని తయారు చేయదు! |

**The picture**
- Frame one is already the most dramatic moment: hero object large, moving, strong contrast. No fade-in,
  logo, title or empty landscape.
- Something surprising happens on screen before second 2, and it shows what the line says.
- Add a sound hit on that moment.

**The promise**
- Leave one question open and do not answer it in the first lines. Pay it off in the second half.
- Line two sharpens the question. It never greets, introduces the channel or explains background.
- Open a second small question halfway ("but what if...?") to hold people who are about to leave.
- It must be true, and the video must deliver it. Clickbait that is not paid off makes people leave.

**Hook test**, all yes before building: Is it clear with the sound off? Would someone who does not care
about the topic still want to know what happens? Is the answer still hidden? Is it under 3 seconds?

## Shots that explain

- **Cut open:** show the whole object, then slide or fade its casing away.
- **Slice of the world:** water, soil and air in one frame, side on.
- **Follow the thing:** the camera travels with the water, current, food or cable.
- **Compare:** old and new, or heavy and light, side by side at the same scale.
- **Everyday twin:** a familiar object doing the same job (lift, see-saw, sieve, well pulley). One per video.
- **Exploded view:** parts separate along an axis, pause, and come back together.
- **Inside dive:** push from outside, through the surface, to the small scale.
- **What if it fails:** show the problem before the solution.

## Rhythm

- A shot lasts about 2.5-5 seconds. Over 4 seconds, change something halfway: a part lights up, the
  camera changes direction, a label arrives.
- Shot one is the most surprising moment of the video, already in motion. No title card or logo.
- The key mechanism gets the longest shot and the calmest camera.
- The last frame should match the first in framing, so the Short loops.

## Camera and light

- 9:16 is tall: stack things vertically, and let the hero object fill about 60-70% of the width.
- 35-50 mm for places, 60-85 mm for objects. Low angles make things large; three-quarter views show depth.
- One slow, eased move per shot: push in, slide, rise or a quarter orbit. Never spin for its own sake.
- Side or back light with a rim. Light from behind the camera looks flat.
- Bevel every hard edge: real edges catch light, and a perfectly sharp cube is what makes 3D look cheap.
- Break up flat surfaces with slight roughness or colour variation.

## Colour code, the same in every video

Water and cold blue; heat and force orange; current yellow; good or flowing green; danger red. Everything
that is not being explained stays neutral.

## 3D finish: clean and stylised

For `cutaway-world`, prefer this finish to a realistic one. `references/clean_look.py` is a working `shots/common.py`
from a video about trains: copy it to a new project as `shots/common.py` and keep the parts that fit the topic.
Everything after the line "clean stylised look" is the look itself: plain colours with no noise or bump,
rounded pebbles, ball-shaped trees, smooth hills and clouds, `world()` with near-white fill light, and the
Khronos PBR Neutral view. It also has a train, track, wheels, signal and masts to reuse.

Before showing any shot, check what viewers notice at once: things that end in mid-air or stop
short of the horizon, one part passing through another, and parts that float instead of touching.
