#!/usr/bin/env python3
"""Is this computer ready to make a video? Prints one line per tool and how to fix what is missing.

Usage: doctor.py [--style cutaway-world] [--language telugu|kannada|english] | --writer
Only looks; it never installs anything. Exit code 1 when something the chosen style needs is missing.
"""
import argparse, json, re, shutil, socket, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if sys.version_info < (3, 10):
    sys.exit(f"MISSING   Python 3.10 or newer (this is {sys.version.split()[0]}). Get it from https://www.python.org/downloads/, then run this again with python3.")
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import places

H, STYLES = Path.home(), Path(__file__).resolve().parent.parent / "assets/styles.json"
SKILLS = [H / ".claude/skills", Path.cwd() / ".claude/skills", H / ".agents/skills"]


def install(dnf, apt, brew, winget):
    """How to install it on this kind of computer."""
    if sys.platform == "darwin":
        return f"brew install {brew}"
    if sys.platform == "win32":
        return f"winget install {winget}"
    return f"sudo dnf install {dnf}" if shutil.which("dnf") else f"sudo apt install {apt}" if shutil.which("apt") else f"install {apt} with your package manager"


def out(*c, t=25):
    try:
        c = (shutil.which(c[0]) or c[0], *c[1:])                 # finds .cmd files on Windows too
        r = subprocess.run(c, capture_output=True, text=True, timeout=t)
        return (r.stdout + r.stderr).strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def num(s):
    m = re.search(r"(\d+)\.(\d+)", s)
    return tuple(map(int, m.groups())) if m else (0, 0)


def skill(*names):
    return next((d for b in SKILLS if b.is_dir() for d in sorted(b.iterdir()) if any(n in d.name.lower() for n in names)), None)


def ffmpeg():
    enc, flt = out("ffmpeg", "-hide_banner", "-encoders"), out("ffmpeg", "-hide_banner", "-filters")
    lost = [x for x in ("libx264", "aac") if x not in enc] + [x for x in ("loudnorm", "sidechaincompress", "zoompan") if x not in flt]
    if not shutil.which("ffprobe"):
        lost.append("ffprobe")
    v = out("ffmpeg", "-version").split("\n")[0][:40]
    return (bool(v) and not lost), v or "not found", install("ffmpeg   (from RPM Fusion)", "ffmpeg", "ffmpeg", "Gyan.FFmpeg") + "   (missing: " + ", ".join(lost or ["ffmpeg"]) + ")"


def blender():
    v = out(places.blender(), "--version").split("\n")[0]
    return num(v) >= (5, 0), v or "not found", "Install Blender 5 or newer from https://www.blender.org/download/"


def node():
    v = out("node", "--version")
    return num(v.lstrip("v")) >= (22, 0), v or "not found", install("nodejs", "nodejs", "node", "OpenJS.NodeJS.LTS") + "   (22 or newer; else https://nodejs.org)"


def hyperframes():
    v = out("hyperframes", "--version") if shutil.which("hyperframes") else ""
    s = skill("hyperframes")
    return bool(v and s), f"{v or 'command not found'}, skill {'found' if s else 'missing'}", "npm install -g hyperframes, then: npx hyperframes skills update"


def remotion():
    f = places.REMOTION_WORK / "node_modules/remotion/package.json"
    v = json.loads(f.read_text())["version"] if f.exists() else ""
    return bool(v), v or "not downloaded yet", "Nothing to do by hand: it downloads itself (npm, about 300 MB) at the first Remotion shot"


def ytdlp():
    v = out("yt-dlp", "--version")
    return bool(v), v or "not found", "uv tool install yt-dlp"


def parts():
    """Files of this skill that a video or thumbnail cannot do without."""
    root = places.SKILL
    lost = [f for f in (*(f"assets/fonts/{name}" for f in places.FONTS.values() for name, _ in f), "assets/models/heads.npz", "assets/models/bodies.npz", "assets/styles.json", "assets/sfx/sounds.json",
                        "scripts/bl_kit.py", "references/sculpt.py", "references/star.py", "references/animals.py", "references/sets.py") if not (root / f).exists()]
    return not lost, "fonts, characters and places come with the skill" if not lost else "missing: " + ", ".join(lost), "Copy the skill folder again, whole"


def chrome():
    b = places.browser()
    return bool(b), "ready" if b else "not downloaded yet", "npx hyperframes browser ensure   (draws captions, thumbnails and the finished video)"


def uv():
    v = out("uv", "--version")
    return bool(v), v.split(" (")[0] or "not found", install("uv", "uv", "uv", "astral-sh.uv") + "   (or https://docs.astral.sh/uv/)"


def sounds():
    n = len(list((places.SKILL / "assets/sfx").glob("*.mp3"))) + len(list(places.sounds().glob("*.mp3")))
    return n > 0, f"{n} sounds" if n else "not installed", "Copy the skill folder again, whole: assets/sfx is missing"


def shaper():
    d = H / "ai-3d"
    ok = (d / "image_to_3d.py").exists() and ((d / "tsg/bin/python").exists() or (d / "tsg/Scripts/python.exe").exists())
    return ok, "ready" if ok else "not installed", "Only for new characters shaped from a picture; needs a strong graphics card and about 15 GB. See references/characters.md"


def lemo():
    import lemo as lib
    ok = lib.ready()
    return ok, "99 more styles ready" if ok else "not installed", "python3 lemo.py install   (only if the user chooses its styles; about 400 MB, free, github.com/lemomo-ai/lemo-opuscar)"


def makers():
    have = [n for n in ("stylized-character", "blender-3d-character-creator") if any((b / n / "SKILL.md").exists() for b in SKILLS)]
    return len(have) == 2, "found" if len(have) == 2 else f"found only: {', '.join(have)}" if have else "not installed", \
        "Help with new 3D characters. MIT, github.com/droppedoutofcontext/claude-3d-character-skill and github.com/ghost-1705/claude-blender-3d-characters"


def edge():
    v = out("uv", "run", "--offline", "--no-project", "--with", "edge-tts==7.4.3", "python", "-c", "print('ready')")
    return "ready" in v, "ready" if v else "not downloaded yet", "It downloads itself on first use; needs uv"


def ffskill():
    d = skill("ffmpeg")
    return bool(d), str(d or "not installed"), "npx ffmpeg-skill setup   (MIT, github.com/kajisho5/ffmpeg-skill)"


def motion():
    d = skill("design-to-motion", "design-motion", "motion-design")
    return bool(d), str(d or "not installed"), "No public skill has exactly this name. The hyperframes skill (references/motion.md) does this job; ask the user for a link if they have one"


def voicestudio():
    up = False
    for port in (3900,):
        with socket.socket() as s:
            s.settimeout(0.4)
            up |= s.connect_ex(("127.0.0.1", port)) == 0
    app = shutil.which("voicestudio") or next((str(p) for d in (H / "Applications", H / "Downloads", H / ".local/bin", Path("/opt"))
                                              if d.is_dir() for p in d.glob("[Vv]oice[Ss]tudio*")), None)
    return up, "running on port 3900" if up else f"installed, not running: {app}" if app else "not installed", \
        "Start the app" if app else "AppImage from https://github.com/debpalash/VoiceStudio/releases/latest (AGPL, large model downloads)"


def youtube():
    """claude-youtube installs under the name youtube or claude-youtube. Its script writer is what we need."""
    for b in SKILLS:
        for name in ("youtube", "claude-youtube"):
            d = b / name
            if (d / "SKILL.md").exists() and (d / "sub-skills/script.md").exists():
                return True, f"found, call it as '{name}'", ""
    return False, "not installed", "get_writers.py installs it, after the user's yes (free, MIT, github.com/AgriciDaniel/claude-youtube)"


def agent():
    """youtube-agent-skill installs as several skills; these three are the ones used here."""
    need = ("yt-script", "yt-package", "yt-seo")
    ok = any(all((b / n / "SKILL.md").exists() for n in need) for b in SKILLS)
    return ok, "found, call yt-script, yt-package and yt-seo" if ok else "not installed", "get_writers.py installs it, after the user's yes (free, MIT, github.com/Jakeschincariol/youtube-agent-skill)"


def instagram():
    """instagram-agent-skill installs as several skills; ig-caption is the one used here."""
    ok = any((b / "ig-caption" / "SKILL.md").exists() for b in SKILLS)
    return ok, "found, call ig-caption" if ok else "not installed", "get_writers.py installs it, after the user's yes (free, MIT, github.com/Jakeschincariol/instagram-agent-skill)"


def key():
    f = places.KEY
    ok = f.exists() and f.stat().st_size > 10
    return ok, "key saved" if ok else "no key", f"Not needed when the ElevenLabs connector is on. Else the user saves their own key in {places.KEY}, never in the chat"


def cartesia():
    f = places.CARTESIA_KEY
    ok = f.exists() and f.stat().st_size > 10
    return ok, "key saved" if ok else "no key", f"Only for a Cartesia voice: the user saves their own key in {f}, never in the chat"


def piper():
    have = sorted(f.stem for f in places.VOICES.glob("*.onnx"))
    return bool(have), ", ".join(have) or "no voice yet", "Open source, on this computer: voiceover.py --download fetches one (65-115 MB), after the user's yes"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--style", default="")
    p.add_argument("--language", default="")
    p.add_argument("--writer", action="store_true", help="only look for the script, title and caption writers")
    a = p.parse_args()
    if a.writer:
        lost = False
        for name, look in (("claude-youtube", youtube), ("youtube-agent-skill", agent), ("instagram-agent-skill", instagram)):
            ok, note, fix = look()
            print(f"{name}: {note}" + ("" if ok else f"\n  {fix}"))
            lost = lost or not ok
        sys.exit(lost)
    styles = json.loads(STYLES.read_text())
    if a.style and a.style not in styles:
        sys.exit(f"Unknown style. Choose from: {', '.join(styles)}")
    make = styles[a.style]["make"] if a.style else ""
    checks = [  # name, check, needed for this video
        ("FFmpeg", ffmpeg, True), ("Node.js", node, True), ("HyperFrames", hyperframes, True),
        ("HyperFrames browser", chrome, True), ("uv", uv, True), ("Skill files", parts, True), ("Blender", blender, make == "blender" or make == "" and places.blender_exists()), ("Remotion", remotion, False),
        ("claude-youtube (scripts, titles)", youtube, True), ("youtube-agent-skill (scripts, titles)", agent, True), ("instagram-agent-skill (captions)", instagram, False), ("yt-dlp", ytdlp, False), ("Free voice (Edge)", edge, False), ("Open-source voice (Piper)", piper, False), ("ElevenLabs API key", key, False), ("Cartesia API key", cartesia, False),
        ("Sound effects", sounds, False), ("3D character skills", makers, False), ("Picture to 3D shape (TripoSG)", shaper, False), ("Lemo-Opuscar styles", lemo, False), ("ffmpeg-skill", ffskill, False), ("design-to-motion skill", motion, False), ("VoiceStudio", voicestudio, False)]
    print(f"This computer: {places.system()}\n")
    with ThreadPoolExecutor(20) as ex:
        res = list(ex.map(lambda c: c[1](), checks))
    bad = 0
    for (name, _, need), (ok, note, fix) in zip(checks, res):
        state = "READY   " if ok else "MISSING " if need else "OPTIONAL"
        bad += need and not ok
        print(f"{state}  {name}: {note}" + ("" if ok else f"\n            fix: {fix}"))
    print("\nCHECK YOURSELF  ElevenLabs connector: not visible from here. Find it with ToolSearch \"elevenlabs creative_generate_speech\".")
    print(f"\n{'Ready to make the video.' if not bad else f'{bad} needed tool(s) missing. setup_tools.py shows how to install them all.'}")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
