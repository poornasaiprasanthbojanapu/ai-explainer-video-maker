"""Where things are on this computer. Nothing personal belongs in the skill folder: it is meant to be shared."""
import json, locale, os, re, shutil, subprocess, sys
from pathlib import Path

# Windows reads and writes files in an old alphabet without Telugu or Kannada unless told otherwise: start the same command again in UTF-8.
if locale.getpreferredencoding(False).lower().replace("-", "") != "utf8":
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", *sys.orig_argv[1:]], env={**os.environ, "PYTHONUTF8": "1"}).returncode)

_run = subprocess.run


def run(*a, **k):
    """subprocess.run for every script here: a program that answers in another alphabet must not stop the work."""
    if k.get("text"):
        k = {"encoding": "utf-8", "errors": "replace", **k}
    return _run(*a, **k)


subprocess.run = run


def windows_path():
    """Tools installed a moment ago are in the registry's PATH, not yet in ours."""
    import winreg
    for root, sub in ((winreg.HKEY_CURRENT_USER, "Environment"), (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment")):
        with winreg.OpenKey(root, sub) as k:
            for d in os.path.expandvars(winreg.QueryValueEx(k, "Path")[0]).split(os.pathsep):
                if d and d not in os.environ["PATH"].split(os.pathsep):
                    os.environ["PATH"] += os.pathsep + d


_own = str(Path.home() / ".local/bin")                          # where setup_tools.py puts things on Linux and Mac
if sys.platform == "win32":
    try:
        windows_path()
    except OSError:
        pass
else:
    _have = os.environ.get("PATH", "").split(os.pathsep)        # an app started from the Dock does not know Homebrew's folders
    _new = [d for d in (_own, *(("/opt/homebrew/bin", "/usr/local/bin") if sys.platform == "darwin" else ())) if d not in _have]
    os.environ["PATH"] = os.pathsep.join([*_new, *_have])

SKILL = Path(__file__).resolve().parent.parent
FONT_DIR = SKILL / "assets/fonts"
# Every font the skill uses comes with it, so nothing depends on the internet: {family: [(file, weights)]}.
# Telugu and Kannada letters are always Anek; the browser picks the font per letter.
FONTS = {"Anek Telugu": [("AnekTelugu.ttf", "100 800")], "Anek Kannada": [("AnekKannada.ttf", "100 800")], "Anek Latin": [("AnekLatin.ttf", "100 800")],
         "Montserrat": [("Montserrat.ttf", "100 900")], "Anton": [("Anton.ttf", "100 900")], "Bebas Neue": [("BebasNeue.ttf", "100 900")],
         "Poppins": [("Poppins-SemiBold.ttf", "100 600"), ("Poppins-Bold.ttf", "700"), ("Poppins-ExtraBold.ttf", "800 900")]}
INDIC, JOIN = re.compile("[\u0c00-\u0cff]"), ("\u0c4d", "\u0ccd")       # both alphabets; the sign that joins the next consonant


def mine(base):
    """Our own folder in the user's home. The skill was called explainer-studio before: go on using that one if only it is there."""
    new, old = (Path.home() / base / n for n in ("ai-explainer-video-maker", "explainer-studio"))
    return old if old.exists() and not new.exists() else new


REMOTION_WORK = mine(".cache") / "remotion"
KEY = mine(".config") / "elevenlabs-key.txt"
CARTESIA_KEY = mine(".config") / "cartesia-key.txt"
SOUND_LISTS = mine(".cache") / "sound-lists"    # what the free sound libraries on the internet hold
VOICES = mine(".cache") / "voices"            # open-source Piper voices that the user agreed to download


def font_css(families=None, url=lambda name: (FONT_DIR / name).as_uri()):
    """@font-face rules. families: only these (one that is not ours is left out)."""
    wide = "font-stretch: 75% 125%; "
    return "\n".join(f'@font-face {{ font-family: "{fam}"; src: url("{url(name)}"); font-weight: {w}; {wide if fam.startswith("Anek") else ""}}}'
                     for fam in (families or FONTS) for name, w in FONTS.get(fam, []))


def copy_fonts(to, families=None):
    Path(to).mkdir(parents=True, exist_ok=True)
    for fam in families or FONTS:
        for name, _ in FONTS.get(fam, []):
            shutil.copy(FONT_DIR / name, Path(to) / name)


def language(text):
    """te, kn or en: the alphabet that the text uses most, English only when it has neither of the others."""
    n = {"te": len(re.findall("[\u0c00-\u0c7f]", text)), "kn": len(re.findall("[\u0c80-\u0cff]", text))}
    return max(n, key=n.get) if any(n.values()) else "en"


def exports(root):
    """Where a video's finished files go: Exports/<Telugu, Kannada or English>/<name of the project>."""
    root = Path(root).resolve()
    said = " ".join(l["text"] for l in load(root / "lines.json")["lines"])
    return root.parent.parent / "Exports" / {"te": "Telugu", "kn": "Kannada", "en": "English"}[language(said)] / root.name


def versions(folder, slug):
    """[(number, file)] of <slug>.mp4, <slug>V2.mp4 ..., oldest first. Videos made before 2027 say -v2."""
    return sorted((int(m[1] or 1), f) for f in Path(folder).glob("*.mp4") if (m := re.fullmatch(rf"{re.escape(slug)}(?:(?:-v|V)(\d+))?\.mp4", f.name)))


def load(path):
    """Read a JSON file that Claude or the user wrote, and say plainly what is wrong with it."""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        sys.exit(f"{path} is not there." + (" Run voiceover.py first." if Path(path).name == "timing.json" else ""))
    except json.JSONDecodeError as e:
        sys.exit(f"{path}: not valid JSON in line {e.lineno}: {e.msg}")


def system():
    """What kind of computer this is, in words."""
    import platform
    chip = "ARM" if platform.machine().lower() in ("arm64", "aarch64") else "Intel/AMD"
    if sys.platform == "win32":
        return f"Windows {platform.release()}, {chip}"
    if sys.platform == "darwin":
        return f"Mac, macOS {platform.mac_ver()[0]}, {'Apple' if chip == 'ARM' else 'Intel'} processor"
    try:
        name = platform.freedesktop_os_release().get("PRETTY_NAME", "")
    except OSError:
        name = ""
    return f"Linux{f', {name}' if name else ''}, {chip}"


def sounds():
    """The sound effects of the media-use skill; its installer uses either of these folders."""
    both = [Path.home() / d / "skills/media-use/audio/assets/sfx" for d in (".claude", ".agents")]
    return next((d for d in both if d.is_dir()), both[0])


def tool(name):
    """The full path of a command: on Windows npm, npx and hyperframes are .cmd files, which need it."""
    return shutil.which(name) or name


def blender_exists():
    """Is there a ready Blender 5 for this processor? Not for Intel Macs, nor for Linux on ARM: those use the flat styles."""
    import platform
    arm = platform.machine().lower() in ("arm64", "aarch64")
    return not (sys.platform == "darwin" and not arm or sys.platform.startswith("linux") and arm)


def blender():
    """The command, or its usual place on Mac and Windows, where it is not on the PATH."""
    mac = next((p for d in (Path("/Applications"), Path.home() / "Applications") if (p := d / "Blender.app/Contents/MacOS/Blender").exists()), None)
    win = sorted(Path(os.environ.get("PROGRAMFILES", "C:/Program Files")).glob("Blender Foundation/Blender */blender.exe"))
    return shutil.which("blender") or (str(mac) if mac else str(win[-1]) if win else "blender")


def browser():
    """HyperFrames' own headless browser, or None."""
    got = sorted((Path.home() / ".cache/hyperframes/chrome").glob("chrome-headless-shell/*/*/chrome-headless-shell*"))
    got = [f for f in got if f.name in ("chrome-headless-shell", "chrome-headless-shell.exe")]
    return str(got[-1]) if got else None


def matches(root):
    """Which reference video belongs to which style. Kept beside the user's videos, not in the skill."""
    f = Path(root) / "References/Style Sheet/matches.json"
    return load(f) if f.exists() else {}
