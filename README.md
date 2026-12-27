<p align="center"><img src="docs/images/banner.jpg" alt="AI Explainer Video Maker: give one topic, get a finished Short or Reel in English, Telugu or Kannada" width="100%"></p>

<p align="center">
  <a href="https://github.com/poornasaiprasanthbojanapu/ai-explainer-video-maker/actions/workflows/test.yml"><img src="https://github.com/poornasaiprasanthbojanapu/ai-explainer-video-maker/actions/workflows/test.yml/badge.svg" alt="Tests on Linux, Mac and Windows"></a>
  <img src="https://img.shields.io/badge/Linux%20%7C%20macOS%20%7C%20Windows-0B1226" alt="Linux, macOS, Windows">
  <img src="https://img.shields.io/badge/English%20%7C%20తెలుగు%20%7C%20ಕನ್ನಡ-FFD23F" alt="English, Telugu, Kannada">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-2ECC71" alt="MIT licence"></a>
</p>

<p align="center">
  <b>A skill for <a href="https://claude.com/claude-code">Claude Code</a> that turns one topic into a finished vertical video.</b><br>
  You answer a few easy questions. It does the script, voice, animation, captions, sound and thumbnail.
</p>

<p align="center">
  <a href="#before-you-start">Before you start</a> ·
  <a href="#install">Install</a> ·
  <a href="#use-it-in-your-language">English / తెలుగు / ಕನ್ನಡ</a> ·
  <a href="#step-by-step">Steps</a> ·
  <a href="#the-styles">Styles</a> ·
  <a href="#when-something-goes-wrong">Help</a>
</p>

<p align="center"><img src="docs/images/demo.gif" alt="Three videos made with this skill: how a train changes tracks, why a phone dies in the cold, and the same story on a whiteboard" width="720"><br>
<sub>Parts of three videos made with this skill. The real ones are 1080 × 1920, with voice and sound.</sub></p>

## What you get

| | |
|---|---|
| 📝 **A checked script** | Every fact is looked up on the web before it goes into the video |
| 🗣️ **A voice** | A free one, your own ElevenLabs voice, or your own recording |
| 🎬 **Animation** | 3D made in Blender, or flat moving graphics, in 17 styles, with 99 more if you want them |
| 💬 **Captions** | Timed to the voice, with the important word coloured, in English, Telugu or Kannada letters |
| 🔊 **Sound effects** | They come with the skill, free to use, no credit line needed |
| 🖼️ **Three thumbnails** | You pick one |
| ▶️ **For YouTube** | Title, description, hashtags and tags, ready to paste |
| 📸 **For Instagram** | Caption, hashtags and a cover picture, ready to post |

It does not upload anything. You do that yourself, when you are happy with the video.

## How it works

```mermaid
flowchart TD
    A(["Your topic"]) --> B["Script, every fact checked ✋"] --> C["Style and voice ✋"] --> E["Pictures ✋"] --> F["Captions and sound"] --> G(["Finished video and thumbnail"])
    classDef ask fill:#FFD23F,stroke:#B88900,color:#0B1226
    classDef ends fill:#2ECC71,stroke:#1B8A4A,color:#0B1226
    class B,C,E ask
    class A,G ends
```

✋ = it stops here and waits for your yes.

It stops and shows you the script, the voice and the pictures before the long work starts, so nothing is made that you did not want.

## Before you start

**Install these three yourself first:**

| Tool | Why | Linux | Mac | Windows |
|---|---|---|---|---|
| [Claude Code](https://claude.com/claude-code) | The skill runs inside it. It needs a Claude account that includes Claude Code | See its page | See its page | See its page |
| [Git](https://git-scm.com/downloads) | Downloads this skill | Often there already | `brew install git` | `winget install Git.Git` |
| [Python](https://www.python.org/downloads/) 3.10 or newer | Runs the skill's tools | Often there already | `brew install python` | `winget install Python.Python.3.13` |

**The skill checks these for you** and installs what is missing, only after you say yes:

| Tool | Why | Needed? |
|---|---|---|
| FFmpeg | Cuts and joins video and sound | Always |
| Node.js 22 or newer | Runs the caption and drawing tools | Always |
| HyperFrames | Captions, transitions and the final video | Always |
| uv | The free voice | For the free voice |
| Blender 5, about 400 MB | 3D pictures | For the 3D styles |
| Three free writing helpers | Script, title, Instagram caption | Recommended |
| ElevenLabs account | A better voice; used for the voice only | Optional |
| Lemo-Opuscar, about 400 MB | 99 more styles | Optional |

> [!NOTE]
> Some installs ask for your computer's password: FFmpeg on Linux, Homebrew on a Mac. Then you get one command to run in your own terminal. **Never type a password or an API key in the chat.**

> [!TIP]
> No Blender for your computer (Intel Macs, Linux on ARM)? The flat styles 5, 7, 11, 12, 13 and 14 work without it.

## Install

There are **two folders**. The skill goes in the first one and you never need to open it. You work in the second one.

```mermaid
flowchart TD
    G(["This page on GitHub"]) -- "git clone, once" --> K["<b>Skill folder</b><br>do not open it"]
    V["<b>My videos</b><br>open this one in Claude Code"] --> C["Type /ai-explainer-video-maker"]
    K -. "found by itself" .-> C
    C --> E(["Exports: your finished video"])
    classDef open fill:#FFD23F,stroke:#B88900,color:#0B1226
    classDef done fill:#2ECC71,stroke:#1B8A4A,color:#0B1226
    class V,C open
    class E done
```

**1. Open a terminal.** Linux and Mac: the app called *Terminal*. Windows: the app called *PowerShell*.

**2. Download the skill.** Copy the line for your computer, paste it and press Enter. It must go in exactly this folder, or Claude will not find it.

Linux or Mac:

```bash
git clone https://github.com/poornasaiprasanthbojanapu/ai-explainer-video-maker.git ~/.claude/skills/ai-explainer-video-maker
```

Windows:

```powershell
git clone https://github.com/poornasaiprasanthbojanapu/ai-explainer-video-maker.git "$HOME\.claude\skills\ai-explainer-video-maker"
```

**3. Make a folder for your videos.** Any name and place will do, see [the setup we suggest](#suggested-setup). This one goes in your home folder:

```bash
mkdir "$HOME/My videos"
```

**4. Open that folder in Claude Code.**

- **In the terminal:** go into the folder and start Claude.
  ```bash
  cd "$HOME/My videos"
  ```
  ```bash
  claude
  ```
- **In the Claude desktop app:** open the **Code** tab and choose the folder *My videos*.

**5. Type this and press Enter:**

```text
/ai-explainer-video-maker
```

If it does not show up, close Claude Code and open it again.

**6. Let it check your computer.** It tells you what is missing. Say **yes** and it installs that. This is only the first time, and it can take a while.

**7. Answer the questions.** The first one is the topic of your video. Your finished video lands in the `Exports` folder.

**For your next video,** do only steps 4 and 5 again, in the same folder.

### Suggested setup

One folder for all your videos works best: your voice and wishes are then remembered from one video to the next. We suggest this inside it:

```text
My videos/
├── References/       before you start: videos whose look you like
├── Raw footage/      before you start: your own photos, clips and voice recordings
├── Audio/            before you start: your own music, if you want any
├── Assets/           before you start: your logo and pictures you use often
│
├── Scripts/          filled by the skill: each script, with its facts and sources
├── Projects/         filled by the skill: the working files of each video
├── Rules/            filled by the skill: what you asked it to remember
└── Exports/          filled by the skill: your finished videos, one folder for each
    └── phone-in-the-cold/
        ├── phone-in-the-cold.mp4
        ├── phone-in-the-cold-thumb-a.jpg
        ├── phone-in-the-cold-youtube.txt
        ├── phone-in-the-cold-instagram.txt
        └── phone-in-the-cold-instagram-cover.jpg
```

Want to make them all at once? Go into your video folder and run one line. Linux or Mac:

```bash
mkdir -p References "Raw footage" Audio Assets Scripts Projects Rules Exports
```

Windows:

```powershell
"References","Raw footage","Audio","Assets","Scripts","Projects","Rules","Exports" | ForEach-Object { mkdir $_ -Force }
```

- **You can skip this.** A folder that the skill needs and does not find is made when it is needed.
- **Keep the names exactly like this,** capitals too. The skill looks for these names.
- **Nothing of your own to add?** Leave the first four empty or out. The 396 sound effects, the fonts and the 3D base figures are inside the skill.
- **Keep the skill folder and the video folder apart.** Updating the skill then never touches your videos.

## Use it in your language

Write to Claude in your language. The questions come in that language too, one at a time.

<p align="center"><img src="docs/images/languages.jpg" alt="The same thumbnail in English, Telugu and Kannada" width="640"></p>

### 🇬🇧 English

1. [Install the skill](#install) once. Then open your video folder in Claude Code and type:
   ```text
   /ai-explainer-video-maker Make a 45 second video in English: why does a phone die in the cold?
   ```
2. Read the script. Say **yes**, or say what to change.
3. Choose a style. It recommends the best one for your topic.
4. Choose a voice and listen to the sample. Free voices: Prabhat (man), Neerja (woman).
5. Look at the pictures. Say **yes**, or say what to change.
6. Your video, thumbnail and title are in the `Exports` folder.

### తెలుగు

1. ముందు [ఇన్‌స్టాల్](#install) ఒక్కసారి చేయండి. తర్వాత మీ వీడియోల ఫోల్డర్‌ని Claude Code లో తెరిచి ఇలా టైప్ చేయండి:
   ```text
   /ai-explainer-video-maker చలిలో ఫోన్ ఎందుకు ఆఫ్ అవుతుంది? 45 సెకన్ల తెలుగు వీడియో చెయ్యి
   ```
2. స్క్రిప్ట్ చదవండి. బాగుంటే **అవును** అనండి, లేకపోతే ఏం మార్చాలో చెప్పండి.
3. స్టైల్ ఎంచుకోండి. మీ టాపిక్‌కి ఏది బెస్ట్ అనేది అదే చెప్తుంది.
4. వాయిస్ ఎంచుకుని శాంపిల్ వినండి. ఉచిత వాయిస్‌లు: మోహన్ (మగ), శ్రుతి (ఆడ).
5. బొమ్మలు చూడండి. బాగుంటే **అవును** అనండి, లేకపోతే ఏం మార్చాలో చెప్పండి.
6. వీడియో, థంబ్‌నెయిల్, టైటిల్ అన్నీ `Exports` ఫోల్డర్‌లో ఉంటాయి.

క్యాప్షన్లు తెలుగు అక్షరాల్లో వస్తాయి. టెక్నికల్ పదాలు ఇంగ్లీష్‌లో కావాలంటే చెప్పండి.

### ಕನ್ನಡ

1. ಮೊದಲು [ಇನ್‌ಸ್ಟಾಲ್](#install) ಒಮ್ಮೆ ಮಾಡಿ. ನಂತರ ನಿಮ್ಮ ವಿಡಿಯೋ ಫೋಲ್ಡರ್ ಅನ್ನು Claude Code ನಲ್ಲಿ ತೆರೆದು ಹೀಗೆ ಟೈಪ್ ಮಾಡಿ:
   ```text
   /ai-explainer-video-maker ಚಳಿಯಲ್ಲಿ ಫೋನ್ ಏಕೆ ಆಫ್ ಆಗುತ್ತದೆ? 45 ಸೆಕೆಂಡಿನ ಕನ್ನಡ ವಿಡಿಯೋ ಮಾಡು
   ```
2. ಸ್ಕ್ರಿಪ್ಟ್ ಓದಿ. ಚೆನ್ನಾಗಿದ್ದರೆ **ಹೌದು** ಎನ್ನಿ, ಇಲ್ಲದಿದ್ದರೆ ಏನು ಬದಲಾಯಿಸಬೇಕು ಎಂದು ಹೇಳಿ.
3. ಸ್ಟೈಲ್ ಆಯ್ಕೆ ಮಾಡಿ. ನಿಮ್ಮ ವಿಷಯಕ್ಕೆ ಯಾವುದು ಬೆಸ್ಟ್ ಎಂದು ಅದೇ ಹೇಳುತ್ತದೆ.
4. ಧ್ವನಿ ಆಯ್ಕೆ ಮಾಡಿ, ಸ್ಯಾಂಪಲ್ ಕೇಳಿ. ಉಚಿತ ಧ್ವನಿಗಳು: ಗಗನ್ (ಪುರುಷ), ಸಪ್ನಾ (ಮಹಿಳೆ).
5. ಚಿತ್ರಗಳನ್ನು ನೋಡಿ. ಚೆನ್ನಾಗಿದ್ದರೆ **ಹೌದು** ಎನ್ನಿ, ಇಲ್ಲದಿದ್ದರೆ ಏನು ಬದಲಾಯಿಸಬೇಕು ಎಂದು ಹೇಳಿ.
6. ವಿಡಿಯೋ, ಥಂಬ್‌ನೇಲ್, ಟೈಟಲ್ ಎಲ್ಲವೂ `Exports` ಫೋಲ್ಡರ್‌ನಲ್ಲಿ ಇರುತ್ತವೆ.

ಕ್ಯಾಪ್ಶನ್‌ಗಳು ಕನ್ನಡ ಅಕ್ಷರಗಳಲ್ಲಿ ಬರುತ್ತವೆ. ತಾಂತ್ರಿಕ ಪದಗಳು ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಬೇಕಾದರೆ ಹೇಳಿ.

> [!IMPORTANT]
> Listen to the whole video once before you publish it. A machine voice can say a word wrongly, and Claude cannot hear it.

## Step by step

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

| Step | What it does | What it asks you |
|---|---|---|
| **1 Tools** | Checks your computer | Install what is missing? |
| **2 Topic** | | What is it about? Which language? 30, 45 or 60 seconds? |
| **3 Script** | Writes it and checks every fact on the web | Who should write it? Is it OK? |
| **4 Style** | Recommends one for your topic | Which one? |
| **5 Voice** | Makes a short sample | Whose voice? Is it OK? |
| **6 Pictures** | Shows stills before the long work | Do they look right? |
| **7 Edit** | Adds captions, transitions and sound effects | |
| **8 Check** | Checks loudness, letters and layout | Please listen once |
| **9 Hand over** | Makes three thumbnails, the texts for YouTube and Instagram, and the Instagram cover | Which thumbnail? Who should write the title? |

## The styles

<p align="center"><img src="docs/images/styles.jpg" alt="Seven looks made with this skill" width="100%"></p>

You do not need to know them. The skill recommends one, and you can choose another.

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

**Want more?** Choose Lemo-Opuscar when it asks, for 99 other styles such as whiteboard, blueprint and paper pop-up. It is a separate free project and is downloaded only if you say yes.

**Want your own look?** Put videos you like in `References/`. Only their style is studied. Their pictures, characters and words are never copied.

## What it costs

The skill is free, and a whole video can be made with the free voice. These can cost money, and only if you use them: your Claude plan, and ElevenLabs credits for a better voice.

## When something goes wrong

Tell Claude what you see; it can usually fix it. Or look here:

| Problem | What to do |
|---|---|
| `/ai-explainer-video-maker` does not show up | Close Claude Code and open it again. Check that the folder `.claude/skills/ai-explainer-video-maker` has `SKILL.md` in it |
| "python3 is not found" on Windows | Use `python`. If that is missing too: `winget install Python.Python.3.13`, then open a new window |
| A tool is still "missing" after installing | Open a new terminal and start Claude Code again |
| No 3D styles on my computer | There is no ready Blender 5 for Intel Macs and Linux on ARM. Use the flat styles |
| The computer gets loud and slow | 3D pictures are heavy work. Choose a flat style, or let it run while you do something else |
| A word is spoken wrongly | Say which word. It can be spelled as it sounds, only for the voice |

**Check everything yourself:**

```bash
python3 ~/.claude/skills/ai-explainer-video-maker/scripts/doctor.py
```

**Update:**

```bash
git -C ~/.claude/skills/ai-explainer-video-maker pull
```

**Remove:** delete the folder `~/.claude/skills/ai-explainer-video-maker`. Your videos stay where they are.

## Privacy

- Nothing about the person who shares this skill is in it.
- Your answers stay in your own video folder, in `Rules/`.
- The free voice sends the script to Microsoft, and ElevenLabs gets it if you choose that. Claude reads what you write to it.
- API keys never go in this folder or in the chat.

## For developers

```bash
python3 tests/test_all.py --quick     # no videos, under a minute
python3 tests/test_all.py --video kn  # one small video: te, kn or en
python3 tests/test_all.py             # also makes small videos in all three languages
```

The same test runs on Linux, macOS and Windows after every change, see the badge at the top. [`SKILL.md`](SKILL.md) is what Claude follows, `scripts/` are the tools, `references/` the guides. Found a bug? Please open an issue with
your system and what `doctor.py` prints.

## Licences

The skill itself is [MIT](LICENSE). What comes with it from others keeps its own:

| Part | Licence |
|---|---|
| `assets/fonts/`: Anek Telugu, Anek Kannada, Anek Latin, Montserrat, Poppins, Anton, Bebas Neue | SIL Open Font License, texts beside them |
| `assets/sfx/`: sound effects | CC0 or public domain, see [`assets/sfx/LICENSE.md`](assets/sfx/LICENSE.md) |
| `assets/models/`: base figures by Blender Studio | CC0, see [`assets/models/README.md`](assets/models/README.md) |
| `references/iart/`: guides by iart.ai | MIT, see [`references/iart/LICENSE`](references/iart/LICENSE) |

Not in this folder, downloaded from their own pages only after your yes: claude-youtube, youtube-agent-skill and instagram-agent-skill (MIT), and Lemo-Opuscar, whose guides may be followed for your own films but not
shared on. Remotion is free for individuals and companies of up to three people; larger ones need a licence. ElevenLabs has its own terms and prices.
