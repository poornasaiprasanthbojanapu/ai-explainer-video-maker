<p align="center"><img src="docs/images/banner.jpg" alt="AI Explainer Video Maker: give one topic, get a finished Short or Reel in English, Telugu or Kannada" width="100%"></p>

<p align="center">
  <a href="https://github.com/poornasaiprasanthbojanapu/ai-explainer-video-maker/actions/workflows/test.yml"><img src="https://github.com/poornasaiprasanthbojanapu/ai-explainer-video-maker/actions/workflows/test.yml/badge.svg" alt="Tests on Linux, Mac and Windows"></a>
  <img src="https://img.shields.io/badge/Linux%20%7C%20macOS%20%7C%20Windows-0B1226" alt="Linux, macOS, Windows">
  <img src="https://img.shields.io/badge/English%20%7C%20తెలుగు%20%7C%20ಕನ್ನಡ-FFD23F" alt="English, Telugu, Kannada">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-2ECC71" alt="MIT licence"></a>
</p>

<p align="center"><b>Give one topic. Get a finished Short or Reel in English, తెలుగు or ಕನ್ನಡ.</b><br>
A free skill for <a href="https://claude.com/claude-code">Claude Code</a>. No editing experience needed.</p>

<p align="center"><img src="docs/images/demo.gif" alt="Three videos made with this skill: how a train changes tracks, why a phone dies in the cold, and the same story on a whiteboard" width="720"><br>
<sub>Parts of three videos made with this skill. The real ones are 1080 × 1920, with voice and sound.</sub></p>

<p align="center"><a href="#the-tools-behind-it">Tools</a> · <a href="#start-here">Install</a> · <a href="#in-your-language">తెలుగు / ಕನ್ನಡ</a> · <a href="#what-you-get">What you get</a> · <a href="#the-styles-30-of-our-own--99-from-lemo-opuscar">Styles</a> · <a href="#questions">Questions</a></p>

## The tools behind it

<p align="center">
  <a href="https://claude.com/claude-code"><img src="docs/images/tools/claude-code.png" alt="Claude Code: runs everything" width="196"></a>
  <a href="https://www.blender.org"><img src="docs/images/tools/blender.png" alt="Blender: 3D shots" width="196"></a>
  <a href="https://www.remotion.dev"><img src="docs/images/tools/remotion.png" alt="Remotion: flat animation" width="196"></a>
  <a href="https://github.com/heygen-com/hyperframes"><img src="docs/images/tools/hyperframes.png" alt="HyperFrames: captions and the final video" width="196"></a>
  <a href="https://ffmpeg.org"><img src="docs/images/tools/ffmpeg.png" alt="FFmpeg: video and sound" width="196"></a>
  <a href="https://gsap.com"><img src="docs/images/tools/gsap.png" alt="GSAP: smooth movement" width="196"></a>
  <a href="https://elevenlabs.io"><img src="docs/images/tools/elevenlabs.png" alt="ElevenLabs: voice" width="196"></a>
  <a href="https://cartesia.ai"><img src="docs/images/tools/cartesia.png" alt="Cartesia: voice" width="196"></a>
  <a href="https://github.com/rany2/edge-tts"><img src="docs/images/tools/edge-voices.png" alt="Edge voices: free online voice" width="196"></a>
  <a href="https://github.com/OHF-Voice/piper1-gpl"><img src="docs/images/tools/piper.png" alt="Piper: open-source voice" width="196"></a>
  <a href="https://github.com/Leonxlnx/earshot"><img src="docs/images/tools/earshot.png" alt="Earshot: makes sound effects" width="196"></a>
  <a href="#licence-free-for-everyone"><img src="docs/images/tools/sound-libraries.png" alt="5 sound libraries: 8,000 free effects" width="196"></a>
  <a href="https://github.com/lemomo-ai/lemo-opuscar"><img src="docs/images/tools/lemo-opuscar.png" alt="Lemo-Opuscar: 99 more styles" width="196"></a>
  <a href="https://github.com/VAST-AI-Research/TripoSG"><img src="docs/images/tools/triposg.png" alt="TripoSG: picture to 3D shape" width="196"></a>
  <a href="#licence-free-for-everyone"><img src="docs/images/tools/writing-helpers.png" alt="3 writing helpers: script, title, caption" width="196"></a>
  <a href="https://github.com/yt-dlp/yt-dlp"><img src="docs/images/tools/yt-dlp.png" alt="yt-dlp: studies reference videos" width="196"></a>
  <a href="https://www.python.org"><img src="docs/images/tools/python.png" alt="Python: the skill's scripts" width="196"></a>
  <a href="https://nodejs.org"><img src="docs/images/tools/nodejs.png" alt="Node.js: runs the animation" width="196"></a>
</p>

<p align="center"><sub>One skill brings them together. You do not need them all: it checks your computer and asks before it installs anything.</sub></p>

## Start here

**You need these three first.** Install them once:

- [Claude Code](https://claude.com/claude-code) with a paid Claude plan, such as Pro or Max, or a Claude Console account. The free Claude plan does not include it
- [Git](https://git-scm.com/downloads)
- [Python](https://www.python.org/downloads/) 3.10 or newer

Not sure if you have Git and Python? Open a terminal and type `git --version`, then `python3 --version` (on Windows `python --version`). A number means yes.

You do not have to look for anything else. The skill finds out what is missing and installs it when you say **yes**.

### Step 1: Install the skill

Open a terminal, paste the line for your computer and press Enter.

**Mac or Linux** (Terminal)

```bash
git clone https://github.com/poornasaiprasanthbojanapu/ai-explainer-video-maker.git ~/.claude/skills/ai-explainer-video-maker
```

**Windows** (PowerShell)

```powershell
git clone https://github.com/poornasaiprasanthbojanapu/ai-explainer-video-maker.git "$HOME\.claude\skills\ai-explainer-video-maker"
```

<p align="center"><img src="docs/images/step-1-download.jpg" alt="A terminal after git clone: the skill is installed" width="640"></p>

That is the whole installation. You never open this folder.

> [!NOTE]
> **Why is downloading enough?** Claude Code looks for skills in one special folder on your computer: `.claude/skills`. The line above puts this skill straight into that folder, so Claude Code finds it by itself and `/ai-explainer-video-maker` works. Downloaded it somewhere else? Then Claude Code cannot see it: run the line above.

### Step 2: Make a folder for your videos

Make one new, empty folder anywhere, for example **AI Video Editor**. All your videos go in this one folder.

<p align="center"><img src="docs/images/step-2-folder.jpg" alt="A new empty folder called AI Video Editor" width="640"></p>

**You do not have to make anything inside it.** The skill makes each folder when it needs it:

```text
AI Video Editor/
├── Scripts/        the script of each video, with its sources
├── Projects/       working files
├── Rules/          what you asked it to remember, such as your voice
└── Exports/        your finished videos, in Telugu, Kannada and English folders
```

**Only if you have things of your own,** make these folders too, with exactly these names:

| Folder | Put here |
|---|---|
| `References` | Videos whose look you like |
| `Raw footage` | Your photos, clips and voice recordings |
| `Audio` | Your own music |
| `Assets` | Your logo |

### Step 3: Open that folder in Claude Code

- **Claude desktop app:** Code tab, then choose the folder **AI Video Editor**.
- **Terminal:** `cd "$HOME/AI Video Editor"`, then `claude`.

<p align="center"><img src="docs/images/step-3-open.jpg" alt="Choosing AI Video Editor in Claude Code, or typing cd and claude in a terminal" width="640"></p>

### Step 4: Type the command and answer

```text
/ai-explainer-video-maker
```

<p align="center"><img src="docs/images/step-4-type.jpg" alt="The command, and the first questions: topic and language" width="640"></p>

It asks simple questions, one at a time. Before the long work it shows you the script, a voice sample and the pictures. Say **yes**, or say what to change.

If the command does not show up, close Claude Code and open it again.

### Step 5: Take your video

Everything is in **AI Video Editor → Exports**, in the folder of its language (Telugu, Kannada or English), and there in a folder of its own.

<p align="center"><img src="docs/images/step-5-exports.jpg" alt="The finished video, thumbnail, Instagram cover and texts in Exports, Telugu, and the folder of the video" width="640"></p>

Every text has a file of its own, ready to copy: `youtubeTitle.txt`, `youtubeDescription.txt`, `youtubeTags.txt`, `youtubePinnedComment.txt` and `instagramCaption.txt`. The pictures are `youtubeThumbnail.jpg` and `instagramCover.jpg`.

**Next video?** Do only steps 3 and 4 again, in the same folder.

<sub>These five pictures are drawings. Your screen can look a little different.</sub>

## In your language

Write in your language and it answers in that language. Copy a line and change the topic:

<p align="center"><img src="docs/images/languages.jpg" alt="The same thumbnail in English, Telugu and Kannada" width="560"></p>

**English**

```text
/ai-explainer-video-maker Make a 45 second video in English: why does a phone die in the cold?
```

Read the script, choose a style and a voice, look at the pictures. Each time say **yes**, or say what to change.

**తెలుగు**

```text
/ai-explainer-video-maker చలిలో ఫోన్ ఎందుకు ఆఫ్ అవుతుంది? 45 సెకన్ల తెలుగు వీడియో చెయ్యి
```

స్క్రిప్ట్ చదవండి, స్టైల్, వాయిస్ ఎంచుకోండి, బొమ్మలు చూడండి. బాగుంటే **అవును** అనండి, లేకపోతే ఏం మార్చాలో చెప్పండి.

**ಕನ್ನಡ**

```text
/ai-explainer-video-maker ಚಳಿಯಲ್ಲಿ ಫೋನ್ ಏಕೆ ಆಫ್ ಆಗುತ್ತದೆ? 45 ಸೆಕೆಂಡಿನ ಕನ್ನಡ ವಿಡಿಯೋ ಮಾಡು
```

ಸ್ಕ್ರಿಪ್ಟ್ ಓದಿ, ಸ್ಟೈಲ್ ಮತ್ತು ಧ್ವನಿ ಆಯ್ಕೆ ಮಾಡಿ, ಚಿತ್ರಗಳನ್ನು ನೋಡಿ. ಚೆನ್ನಾಗಿದ್ದರೆ **ಹೌದು** ಎನ್ನಿ, ಇಲ್ಲದಿದ್ದರೆ ಏನು ಬದಲಾಯಿಸಬೇಕು ಎಂದು ಹೇಳಿ.

## Everything in one line, without questions

You can give all the answers at once. Write them after the command with commas between, and end with **do not ask me anything**. Then it makes the whole video by itself.

```text
/ai-explainer-video-maker TOPIC, LANGUAGE, LENGTH, STYLE, VOICE, do not ask me anything
```

Copy one of these and change the topic:

```text
/ai-explainer-video-maker Why do pen caps have a hole?, English, 30 seconds, 3D People Story, free online voice, do not ask me anything
```

```text
/ai-explainer-video-maker బావి గుండ్రంగానే ఎందుకు తవ్వుతారు?, తెలుగు, 35 సెకన్లు, Mini World, ఉచిత ఆన్‌లైన్ వాయిస్, ఏమీ అడగొద్దు
```

```text
/ai-explainer-video-maker ಬಾವಿ ಯಾಕೆ ದುಂಡಗಿರುತ್ತದೆ?, ಕನ್ನಡ, 35 ಸೆಕೆಂಡು, Mini World, ಉಚಿತ ಆನ್‌ಲೈನ್ ಧ್ವನಿ, ಏನೂ ಕೇಳಬೇಡ
```

| Part | What to write | If you leave it out |
|---|---|---|
| **Topic** | A question or one line | It asks you |
| **Language** | English, Telugu or Kannada | It uses the language you wrote in |
| **Length** | 30, 45 or 60 seconds, or a number between | 45 seconds |
| **Style** | A name from [the list below](#our-30-styles), such as Map Story | It chooses the best one for the topic |
| **Voice** | "free online voice", or the name of your own voice | **It stops and asks,** so always write it |
| **First line** (if you want) | `hook: "Your first sentence."` | It writes one |

- The order does not matter.
- **Want to read the script first?** End with "show me only the script" in place of "do not ask me anything".
- It still stops and asks before it installs something or spends money, and when your voice credits are not enough.
- Facts are checked just the same. A first line that is not true is changed, and a topic that reliable sources do not confirm is not made: it tells you so.
- Watch the whole video before you publish it.

## What happens, step by step

Yellow = it stops and waits for you.

```mermaid
flowchart TD
    S1["1. Tools"] --> S2["2. Topic, language, length"] --> S3["3. Script ✋"] --> S4["4. Style ✋"] --> S5["5. Voice ✋"] --> S6["6. Pictures ✋"] --> S7["7. Captions and sounds"] --> S8["8. Checks"] --> S9["9. Your video, thumbnail and title"]
    S3 -. "change it" .-> S3
    S5 -. "another one" .-> S5
    S6 -. "change it" .-> S6
    classDef ask fill:#FFD23F,stroke:#B88900,color:#0B1226
    classDef done fill:#2ECC71,stroke:#1B8A4A,color:#0B1226
    class S3,S4,S5,S6 ask
    class S9 done
```

**How long does it take?** It depends on the style and your computer. Flat styles are quick to draw, 3D styles take the longest. You can do other things meanwhile.

## What you get

| | |
|---|---|
| 🎬 **The video** | 30, 45 or 60 seconds, upright (1080 × 1920), with voice, captions, animation and sound effects in every shot. About 400 sounds come with it, and about 8,000 more can be fetched one by one from free libraries. [Earshot](https://github.com/Leonxlnx/earshot) can make new ones on your computer, if you want it (about 425 MB) |
| 🖼️ **A thumbnail** | You choose one of three |
| ▶️ **For YouTube** | Title, description, hashtags and tags |
| 📸 **For Instagram** | Caption, hashtags and a cover picture |

Every fact in the script is checked on the web first, in at least two independent, reliable sources, and the sources are named in the description. If a picture, sound or person needs a credit, that is added there too. Nothing is uploaded: you do that when you are happy.

> [!IMPORTANT]
> Listen to the whole video once before you publish it. A machine voice can say a word wrongly, and Claude cannot hear it.

## The styles: 30 of our own + 99 from Lemo-Opuscar

You do not have to know them. The skill recommends the best one for your topic, and you can choose another.

### Our 30 styles

Some of them:

<p align="center"><img src="docs/images/styles.jpg" alt="Seven looks made with this skill" width="100%"></p>

The 13 newest, styles 18 to 30:

<p align="center"><img src="docs/images/styles-new.jpg" alt="Styles 18 to 30: stick figure and symbols, white page comedy, countries as characters, whiteboard, gears and graphs, newspaper documentary, globe and flying words, quiz show, fast tech news, little beings lab, golden epic, old tape mystery, deep dive" width="100%"></p>

<details>
<summary><b>See all 30 styles</b></summary>

| # | Style | Good for | Needs Blender |
|---|---|---|---|
| 1 | Cutaway 3D World | Bridges, dams, metros, oceans, earth layers | Yes |
| 2 | Workshop Machine | Engines, locks, gadgets, moving parts | Yes |
| 3 | Dark Studio | One object: a plug, a planet, a chip | Yes |
| 4 | Toon DIY | Home experiments, simple physics | Yes |
| 5 | Flat Infographic | What-ifs, numbers, comparisons | No |
| 6 | Talking Characters | Body, food, germs | Yes |
| 7 | Real Footage and Doodles | Nature, space, history | No |
| 8 | Body Cutaway | What happens inside the body | Yes |
| 9 | 3D People Story | Everyday why-questions | Yes |
| 10 | Mini World | Rivers, houses, islands seen from above | Yes |
| 11 | Map Story | Countries, borders, routes | No |
| 12 | Colour Pop Cartoon | Food, brain, habits, with humour | No |
| 13 | X-ray Build | Animals and machines, layer by layer | No |
| 14 | Black Stage Scale | Size comparisons, shapes, orbits | No |
| 15 | Talking Food Comedy | Kitchen science as a joke | Yes |
| 16 | Furry Forest Story | Animal facts and moral stories | Yes |
| 17 | Toy Cartoon Animals | Tricks and chases for children | Yes |
| 18 | Stick Figure and Symbols | Maths, codes, rules of physics | No |
| 19 | White Page Comedy | Habits, society, money, with dry humour | No |
| 20 | Countries as Characters | Wars, deals, borders, treaties | No |
| 21 | Marker on Whiteboard | Book lessons, psychology, health | No |
| 22 | Gears and Graphs | Money, prices, how a system works | No |
| 23 | Newspaper Documentary | Companies, scandals, inventions, events | No |
| 24 | Globe and Flying Words | World history, trade, at high speed | No |
| 25 | Quiz Show | General knowledge, riddles | No |
| 26 | Fast Tech News | Apps, AI, passwords, software | No |
| 27 | Little Beings Lab | Evolution, chance, epidemics, queues | No |
| 28 | Golden Epic | Epics, kings, battles, legends | No |
| 29 | Old Tape Mystery | Unsolved cases, space, disasters | No |
| 30 | Deep Dive | Oceans, mines, layers of earth or air | No |

</details>

### 99 more styles from Lemo-Opuscar

<p align="center"><img src="docs/images/lemo-styles.jpg" alt="Twelve of the 99 Lemo-Opuscar styles: whiteboard, chalkboard, blueprint, mechanism, coloured pencil, stick figures, scale zoom, microscope, pop-up book, brick toy, thermal camera, shadow puppets" width="100%"></p>

[Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) is a free library made by Lemomo (LemoLab). This skill can make your video in any of its styles, with your script, voice and captions.

**How to use them:** when the skill asks for the style, choose **Lemo-Opuscar**. The first time it asks if it may download the library, about 400 MB. Then choose a number, such as **L15**.

<details>
<summary><b>See all 99 styles</b></summary>

<p align="center"><img src="docs/images/lemo-all-1.jpg" alt="Lemo-Opuscar styles L1 to L33" width="100%"></p>

<p align="center"><img src="docs/images/lemo-all-2.jpg" alt="Lemo-Opuscar styles L34 to L66" width="100%"></p>

<p align="center"><img src="docs/images/lemo-all-3.jpg" alt="Lemo-Opuscar styles L67 to L99" width="100%"></p>

✦ needs an image generator of your own. "See their page": that picture has other people's material in it, so look at it on [their page](https://github.com/lemomo-ai/lemo-opuscar). The style itself works the same.

</details>

<sub>Pictures: Lemo-Opuscar by Lemomo (LemoLab), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), made smaller and put together with labels. Memphis Diorama by EianLu and Crayon World 3D by 2nd1st, in Lemo-Opuscar.</sub>

### Your own look

Put videos you like in the folder `References`. Only their style is studied, nothing is copied.

## Questions

<details>
<summary><b>What does it cost?</b></summary>

The skill is free, and a whole video can be made with the free voice. Only two things can cost money: your Claude plan, and a paid voice service, ElevenLabs or Cartesia, if you want one.

</details>

<details>
<summary><b>Which voices can I use? Do I need ElevenLabs?</b></summary>

You do not need ElevenLabs. All of these speak English, Telugu and Kannada:

| Voice | What you need |
|---|---|
| Free voice, online | Nothing but internet. It uses Microsoft's Edge voices in an unofficial way, so check the terms if your channel earns money |
| Your own recording | A phone or a microphone. You read the script aloud |
| Free voice, open source ([Piper](https://github.com/OHF-Voice/piper1-gpl)) | One download of about 100-150 MB, after your yes. Then it speaks on your own computer. It sounds plainer, and the Telugu and Kannada voices ask for a credit line |
| ElevenLabs, also with a copy (clone) of your own voice | Your own ElevenLabs account; a paid plan if your channel earns money |
| [Cartesia](https://cartesia.ai/pricing) | Your own Cartesia account and key; a paid plan if your channel earns money |
| Any other service, such as [Sarvam AI](https://www.sarvam.ai), [Google Cloud](https://cloud.google.com/text-to-speech) or [Azure](https://azure.microsoft.com/products/ai-services/ai-speech) | Make the sound file there and give it like your own recording |

The skill tells you where to save a key. Never paste a key in the chat. Your voice and your answers stay in your own video folder: nobody else who uses this skill gets them.

</details>

<details>
<summary><b>Something does not work</b></summary>

| Problem | What to do |
|---|---|
| `/ai-explainer-video-maker` does not show up | Close Claude Code and open it again. Check that the folder `.claude/skills/ai-explainer-video-maker` has `SKILL.md` in it |
| "git is not recognized" or "command not found: git" | Install [Git](https://git-scm.com/downloads), then open a new terminal |
| "python3 is not found" on Windows | Use `python`. If that is missing too: `winget install Python.Python.3.13`, then open a new window |
| A tool is still "missing" after installing | Open a new terminal and start Claude Code again |
| No 3D styles on my computer | There is no ready Blender 5 for Intel Macs and Linux on ARM. Use the 19 styles that say **No** under "Needs Blender", or Lemo-Opuscar |
| The computer gets loud and slow | 3D pictures are heavy work. Choose a flat style, or let it run while you do something else |
| A word is spoken wrongly | Say which word. It can be spelled as it sounds, only for the voice |

Still stuck? Tell Claude what you see, or [open an issue](https://github.com/poornasaiprasanthbojanapu/ai-explainer-video-maker/issues).

</details>

<details>
<summary><b>What does it install?</b></summary>

Only after your yes, and only what is missing:

| Tool | For |
|---|---|
| FFmpeg, Node.js 22, HyperFrames | Every video |
| uv | The free voices |
| Piper and one voice, about 100-150 MB | The open-source voice, only if you choose it |
| Blender 5, about 400 MB | The 3D styles |
| Three free writing helpers | Script, titles, Instagram caption |

FFmpeg on Linux and Homebrew on a Mac ask for your computer's password. Then you get one command to run in your own terminal. **Never type a password or an API key in the chat.**

</details>

<details>
<summary><b>How do I update or remove it?</b></summary>

Update on a Mac or Linux:

```bash
git -C ~/.claude/skills/ai-explainer-video-maker pull
```

Update on Windows (PowerShell):

```powershell
git -C "$HOME\.claude\skills\ai-explainer-video-maker" pull
```

Remove: delete the folder `.claude/skills/ai-explainer-video-maker` in your home folder. Your videos stay.

</details>

<details>
<summary><b>Is it private?</b></summary>

Your answers stay in your own video folder. The free online voice sends the script to Microsoft; ElevenLabs or Cartesia gets it if you choose that voice. With the open-source voice it stays on your computer. Claude reads what you write to it.

</details>

<details>
<summary><b>For developers</b></summary>

```bash
python3 tests/test_all.py --quick     # no videos, under a minute
python3 tests/test_all.py --video kn  # one small video: te, kn or en
python3 tests/test_all.py --examples  # the example shots of styles 18-30
python3 tests/test_all.py             # everything
```

On Windows write `python` instead of `python3`. The same tests run on Linux, Windows and macOS on GitHub. A release waits for Linux and Windows; the Mac test runs by itself, because GitHub often has no Mac free.

| Look here | To see |
|---|---|
| [`SKILL.md`](SKILL.md) | What Claude follows, step by step |
| [`scripts/`](scripts) | The tools. Each file says at the top what it does and how to run it |
| [`references/`](references) | Guides for facts, styles, shots, thumbnails and titles |
| [`assets/`](assets) | Fonts, sounds, base figures and the look of each style (`styles.json`) |
| [`tests/`](tests) | One file that tries everything |

One video goes through the tools in this order:

`doctor.py` (are the tools there?) → `sources.py` (two sources for every claim?) → `voiceover.py` (voice and timing) → `render_shots.py` (pictures) → `build_edit.py` (captions, transitions, sounds) → `make_video.py` (the whole video) → `finish.py` (loudness and checks) → `thumbnail.py` → `handover.py` (is everything in Exports?)

</details>

## Licence: free for everyone

This skill has the [MIT licence](LICENSE). You may use it, change it and share it, also for work that earns money. Only keep the licence text with it when you share it.

<details>
<summary><b>Fonts, sounds and other parts made by others</b></summary>

These keep their own licences:

| Part | Licence |
|---|---|
| `assets/fonts/`: Anek Telugu, Anek Kannada, Anek Latin, Montserrat, Poppins, Anton, Bebas Neue | SIL Open Font License, texts beside them |
| `assets/sfx/`: sound effects | CC0 or public domain, see [`assets/sfx/LICENSE.md`](assets/sfx/LICENSE.md) |
| `assets/models/`: base figures by Blender Studio | CC0, see [`assets/models/README.md`](assets/models/README.md) |
| `docs/images/lemo-*.jpg`: pictures from [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) by Lemomo (LemoLab) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `docs/images/tools/`: logos | They belong to their owners and only show which tools are used. No partnership is meant. Edge voices, Earshot, TripoSG, the sound libraries and the writing helpers have a plain sign drawn for this page, not a logo |
| `references/iart/`: guides by iart.ai | MIT, see [`references/iart/LICENSE`](references/iart/LICENSE) |

Sound effects fetched one by one when a video needs them, all CC0 or public domain, no credit needed: [Free SFX Library](https://github.com/Robj1925/free-sfx-library), [Alvana Audio](https://github.com/seyedpouramir/alvana-audio), [SoundBook](https://github.com/krillinai/SoundBook), [foleykit](https://github.com/rudqlsdla/foleykit) and [Video Sound Effects](https://github.com/ChrisWu132/video-sound-effects). Earshot (MIT) is downloaded only after your yes; the sounds it makes need no credit.

Not in this folder, downloaded from their own pages only after your yes: claude-youtube, youtube-agent-skill and instagram-agent-skill (MIT), and Lemo-Opuscar, whose guides may be followed for your own films but not
shared on. Remotion is free for individuals and companies of up to three people; larger ones need a licence. ElevenLabs and Cartesia have their own terms and prices. Piper is GPL-3.0; its voices have their own licences.

</details>
