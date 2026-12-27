# Moving diagrams, from iart-ai

Guides from https://github.com/iart-ai/explainer-video-skills (MIT, see `LICENSE`), version 9daaea4. Kept here as reading, not as skills of their own, so that they do not start by
themselves in place of this one. Left out: `repo-launch-video`, which is for software projects.

| When a shot must show | Read | Use it in |
|---|---|---|
| A process, a cause and its effect, parts and what flows between them, a chart that grows, a number that counts up | `diagram-animation.md`, then `diagram-and-chart-recipes.md` | 5 Flat Infographic, 12 Colour Pop, 14 Black Stage; a diagram shot in any Remotion style |
| Layers, blocks or a machine seen from a corner above, pulled apart and put together | `isometric-animation.md`, then `isometric-recipes.md` | 5, 13 X-ray Build |
| Something drawn live by a pen | `whiteboard-animation.md`, `draw-on-recipes.md`, `whiteboard-pipeline.md` | A sketched shot in 5 or 7; a whole film: Lemo-Opuscar L15 |
| Facts as big numbers, a top five, "more than 90% of people" | `scene-grammar.md` | 5, 12, 14 |
| Every video, while planning shots | `explainer-video.md`, only "Pick one analogy", "The look: a film, not slides" and the still-by-still check at the end | All |

Our way wins where they differ:

- Shots are `shots/<id>.tsx` on `assets/remotion/kit.tsx`, moved by `useCurrentFrame()` only. Their GSAP, CSS animation, `requestAnimationFrame` and CDN examples show the idea:
  write the same movement as a function of the frame. Load nothing from the internet while rendering, and install nothing for them.
- Script, facts, voice, captions, sounds and end as in SKILL.md. No product pitch, no "call to action" card, no script printed on screen.
- 1080x1920, clear of the captions (y 1000-1250) and the bottom 670 px.

The order that makes a diagram understood: parts, then the lines between them, then the names; the part being spoken of bright, the rest dimmed; each step on its own word of the voice.
