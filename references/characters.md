# Designing a 3D character in the look of an animated film

Always our own design: own name, face shape, hair and clothes. Never model a film's character or trace its design sheet, not even with small changes.
`star.py` has two ready people, `boy()` and `girl()`. Read this when a new one is needed, or when a face looks wrong.

## Order of work: large to small

1. **Decide who it is** in one line (age, job, temper), and give them one clear shape: round and soft is kind, square is strong, narrow and long is nervous or clever. Two people in one video need
   different outlines: they should be told apart as black shadows.
2. **Plan from the front and the side.** Fix the heights of eyes, nose, mouth, chin and ear before any detail, and check both views after every change.
3. **Block out with simple shapes:** skull, jaw, neck, nose and ear as separate rough forms. Judge the outline now. If it is dull here, detail will not save it.
4. **Join and smooth,** then cut the eye sockets and set the planes of brow, cheek and jaw. Keep large calm areas between the features.
5. **Eyes:** a real ball first, then lids that wrap round it and have thickness, so that they throw a small shadow on the eye. The iris is large, and the upper lid touches it when calm.
6. **Nose, mouth, ears:** few, clear forms. A soft lip line with slightly deeper corners reads better than many folds.
7. **Brows** as one bold shape each, apart from the skin, so that they can move. They carry most of the expression.
8. **Hair, in three passes:** a cap with a clean hairline and sideburns; one large mass that gives the outline; then a few big locks that follow one direction. Strands come last.
9. **Colour early.** Look at skin, hair and eyes in simple colours while still shaping: grey hides problems. Skin lets light through a little, with warmer cheeks, nose and ears.
10. **Clothes and shoes last,** in two or three plain colours that stand out from the background.

## Starting from a ready figure

Quicker, and what `star.py` does: take a neutral figure that needs no credit, move it towards the stylised proportions, then change skin, teeth, eyes, iris size, brows, hair, clothes and shoes, in that order.
Change at least the head shape, eyes, hair and clothes, so that it is a person of its own.

| Wanted | In `star()` |
|---|---|
| Larger or smaller eyes | `eye` (1.2 to 1.4) |
| Skin, hair, iris, lips | `skin`, `hair`, `iris`, `lip` |
| Man or woman, short or long hair | `body`, `long` |
| Face outline | `shape`: jaw width, cheeks, chin length. Give two people clearly different values |
| Eyelid thickness | `lids` |
| Expression | `mood`: a name from `EXPR`, or five numbers: jaw, smile, lids, brows, inner brows |

## Check before showing

- Small, at phone size: is the mood clear at once? As a shadow: is it clear who it is?
- From the front, half-turned and from the side: eyes inside the lids, no hair through the skin, nothing floating.
- With the mouth open, and with the eyes shut.

Light decides the skin colour as much as `skin` does: a blue sky or the AgX view makes it grey or dark. For clear, healthy skin use a warm light sky, near-white lamps and `view_transform = "Khronos PBR Neutral"`.

## From a picture to a 3D character

For animals, faces and other shapes that simple forms do not reach, design the character as a picture first and shape it from that.

1. **Write the prompt yourself,** from what the topic and the part need. In this order: original design; who and how old; pose (whole body, all feet visible, arms or legs apart, mouth closed); big shapes (head size, muzzle or nose, ears); eyes and mood; hair, mane or fur in large layered locks; three to five named colours; clothes; "high-end CGI character render, soft even studio light, plain light grey background, nothing else in the picture, no text".
2. **Make the picture** with a tool the user allows and whose licence lets them use the result without credit. A site that needs an account is the user's to sign in to. A daily limit is a limit: wait, or ask for another way.
3. **Compare it with well-known characters.** If a viewer would name one, change the outline, colours and markings before going on. Do not name a film, studio or artist in the prompt.
4. **Turn it into 3D** with an image-to-3D model whose licence allows free commercial use without credit (read the licence each time; some free plans ask for credit). Anything to download or install needs the user's yes, with its size.
   TripoSG (github.com/VAST-AI-Research/TripoSG, code and model MIT, about 15 GB with its libraries) runs on the user's own graphics card; it used up to 13 GB of its memory and took about five minutes. Give it a picture with a clean transparent background.
   Leave out its own background remover (RMBG) and its fast decoder: those two are not free for commercial use. `doctor.py` shows whether it is set up here (`~/ai-3d/image_to_3d.py`). It gives the shape only, no colours.
5. **Finish in Blender:** feet at z = 0, facing -Y, size; clean the mesh; new eyes, lids, teeth and tongue as separate parts; colours; hair or fur strands; handles for head, limbs, tail and mouth.
   Eyes, brows, nose and mouth must look as in the picture: put the picture on the front as an image texture (UV from the front view), not as colours per vertex, which turn blurry. Shift coat and mane colours in the picture itself first,
   leaving the eyes and nose alone. Sides and back, which the picture does not show, get plain region colours (mane, coat, paws, tail tip) with a soft change-over. Find the middle of the face first: the tail shifts the middle of the whole shape.
   A model-made shape often has carved brows, lids or hairlines that do not sit exactly under the picture's: they show as stray lines on the face. View it once without colour from close up, and smooth such ridges into the skin before colouring.
   Plain round eyeballs without lids look staring and strange; add separate eyes only with lids and a dark lid line, for a character that must blink or look around.
6. **Compare picture and render side by side** from the same angle, and list what differs in numbers (head to body, eye size and distance, muzzle width). Fix the largest first.

If no 3D model can be made, use the picture as the measure for a figure shaped in Blender, and tell the user that it will be simpler.

If these skills are installed, use them for this: `stylized-character` (reading the picture, a second pair of eyes on each round, moving hair and cloth) and `blender-3d-character-creator`
(prompt patterns, size and stage; its live mode needs the Blender MCP add-on, so without it run the same steps as a script).
This skill's style, colours, no-credit rule and "Check before showing" stay in force.
