#!/usr/bin/env python3
"""Install the needed tools that are missing, on Linux, Mac or Windows.

Usage: setup_tools.py            shows what is missing and how each would be installed; changes nothing
       setup_tools.py --yes      installs them. Only after the user has seen the list and said yes
What is already there is left alone. Everything goes into the user's own folders where possible. A step that needs the computer's
password is never run here: it is printed for the user to run in their own terminal.
"""
import argparse, hashlib, os, platform, re, shutil, subprocess, sys, tarfile, tempfile, urllib.request
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import doctor, places

HYPERFRAMES = "hyperframes@0.10.74"      # the version this skill was tested with
H, HERE = Path.home(), Path(__file__).resolve().parent
LINUX, MAC, WIN = sys.platform.startswith("linux"), sys.platform == "darwin", sys.platform == "win32"
ARM = platform.machine().lower() in ("arm64", "aarch64")
BIN, APPS = H / ".local/bin", places.mine(".local/share")


def run(*c):
    print("   " + " ".join(map(str, c)), flush=True)
    c = [shutil.which(str(c[0])) or str(c[0]), *map(str, c[1:])]
    if subprocess.run(c).returncode:
        raise OSError(f"{Path(c[0]).name} did not finish")


def read(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read().decode()


def fetch(url, sums, folder):
    """Download a file and compare it with the maker's own checksum."""
    name = url.rsplit("/", 1)[1]
    want = next((x.split()[0] for x in read(sums).splitlines() if x.split()[-1:] == [name]), None)
    if not want:
        raise OSError(f"no checksum found for {name}")
    to, h = Path(folder) / name, hashlib.sha256()
    print(f"   downloading {name}", flush=True)
    with urllib.request.urlopen(url, timeout=60) as r, open(to, "wb") as f:
        while b := r.read(1 << 20):
            f.write(b)
            h.update(b)
    if h.hexdigest() != want:
        raise OSError(f"{name} did not arrive whole; run this again")
    return to


def unpack(file, name):
    """Unpack into our own folder and return the one folder inside it."""
    APPS.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=APPS) as tmp:
        with tarfile.open(file) as t:
            t.extractall(tmp, filter="tar")
        goal = APPS / name
        if goal.exists():
            goal.rename(APPS / f"{name}-old-{os.getpid()}")
        next(Path(tmp).iterdir()).rename(goal)
    return goal


def link(target, name):
    BIN.mkdir(parents=True, exist_ok=True)
    p = BIN / name
    if p.is_symlink():
        p.unlink()
    if p.exists():
        raise OSError(f"{p} is already there and is not ours")
    p.symlink_to(target)


def node():
    base = "https://nodejs.org/dist/latest-v22.x/"
    end = f"{'darwin' if MAC else 'linux'}-{'arm64' if ARM else 'x64'}.tar.gz"
    name = next(x.split()[1] for x in read(base + "SHASUMS256.txt").splitlines() if x.endswith(end))
    with tempfile.TemporaryDirectory() as tmp:
        d = unpack(fetch(base + name, base + "SHASUMS256.txt", tmp), "node")
    for n in ("node", "npm", "npx"):
        link(d / "bin" / n, n)


def blender():
    root = "https://download.blender.org/release/"
    new = max(re.findall(r'href="Blender(\d+)\.(\d+)/"', read(root)), key=lambda v: tuple(map(int, v)))
    base = f"{root}Blender{'.'.join(new)}/"
    end = "macos-arm64.dmg" if MAC else "linux-x64.tar.xz"
    name = max(re.findall(rf'href="(blender-[\d.]+-{re.escape(end)})"', read(base)), key=lambda n: tuple(map(int, n.split("-")[1].split("."))))
    with tempfile.TemporaryDirectory() as tmp:
        f = fetch(base + name, base + f"blender-{name.split('-')[1]}.sha256", tmp)
        if LINUX:
            link(unpack(f, "blender") / "blender", "blender")
            return
        disk = Path(tmp) / "disk"
        run("hdiutil", "attach", "-nobrowse", "-readonly", "-mountpoint", disk, f)
        try:
            (H / "Applications").mkdir(exist_ok=True)
            run("ditto", disk / "Blender.app", H / "Applications/Blender.app")
        finally:
            run("hdiutil", "detach", disk)


def uv():
    end = f"{'aarch64' if ARM else 'x86_64'}-{'apple-darwin' if MAC else 'unknown-linux-gnu'}.tar.gz"
    base = f"https://github.com/astral-sh/uv/releases/latest/download/uv-{end}"
    with tempfile.TemporaryDirectory() as tmp:
        d = unpack(fetch(base, base + ".sha256", tmp), "uv")
    for n in ("uv", "uvx"):
        link(d / n, n)


def winget(name):
    return lambda: run("winget", "install", "--exact", "--id", name)


def hyperframes():
    run("npm", "install", "-g", *([] if WIN else ["--prefix", H / ".local"]), HYPERFRAMES)
    run("hyperframes", "skills", "update")


def plan():
    """[(tool, what it is for, how, function or None when the user must run it)] in the order they are needed."""
    dnf, apt, pac = (shutil.which(x) for x in ("dnf", "apt", "pacman"))
    brew, own = shutil.which("brew"), "official download, into your own folder"
    if WIN:
        ff = ("winget install --exact --id Gyan.FFmpeg", winget("Gyan.FFmpeg"))
    elif MAC:
        ff = ("brew install ffmpeg", lambda: run("brew", "install", "ffmpeg")) if brew else ("First install Homebrew from https://brew.sh, then run this again", None)
    else:
        ff = (("sudo dnf install --allowerasing https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm && sudo dnf install --allowerasing ffmpeg"
               if dnf else "sudo apt install ffmpeg" if apt else "sudo pacman -S ffmpeg" if pac else "Install ffmpeg with your package manager"), None)
    if (LINUX and ARM) or (MAC and not ARM):
        bl = ("No ready Blender 5 for this processor: https://www.blender.org/download/", None)
    else:
        bl = ("winget install --exact --id BlenderFoundation.Blender", winget("BlenderFoundation.Blender")) if WIN else (own + ", about 400 MB", blender)
    return [
        ("FFmpeg", doctor.ffmpeg, "cuts and joins video and sound", *ff),
        ("Node.js", doctor.node, "runs the caption and drawing tools", *(("winget install --exact --id OpenJS.NodeJS.LTS", winget("OpenJS.NodeJS.LTS")) if WIN else (own, node))),
        ("uv", doctor.uv, "runs the free voice", *(("winget install --exact --id astral-sh.uv", winget("astral-sh.uv")) if WIN else (own, uv))),
        ("Blender", doctor.blender, "draws the 3D pictures", *bl),
        ("HyperFrames", doctor.hyperframes, "captions, transitions and the finished video", f"npm install -g {HYPERFRAMES}, and its skills", hyperframes),
        ("HyperFrames browser", doctor.chrome, "draws captions and thumbnails", "hyperframes browser ensure", lambda: run("hyperframes", "browser", "ensure")),
        ("Writing helpers", lambda: (doctor.youtube()[0] and doctor.agent()[0] and doctor.instagram()[0], "", ""), "script, title and Instagram caption", "get_writers.py, from GitHub",
         lambda: run(sys.executable, HERE / "get_writers.py")),
    ]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--yes", action="store_true", help="install; only after the user agreed to the list")
    yes = p.parse_args().yes
    left, mine = [], []
    print(f"This computer: {places.system()}\n")
    for name, check, why, how, do in plan():
        if check()[0]:
            print(f"READY    {name}")
            continue
        print(f"{'INSTALL ' if do else 'BY HAND '} {name}: {why}\n   {how}")
        if not do:
            mine.append(name)
        elif yes:
            try:
                do()
                if WIN:                                         # winget changes the PATH only for new windows
                    places.windows_path()
                ok = check()[0]
            except (OSError, subprocess.SubprocessError, StopIteration, ValueError, tarfile.TarError) as e:
                ok = False
                print(f"   {e}")
            print(f"   {'done' if ok else 'NOT INSTALLED'}")
            left += [] if ok else [name]
        else:
            left.append(name)
    if mine:
        print(f"\nThe user runs these in their own terminal (it may ask for their password): {', '.join(mine)}")
    if left:
        print("\n" + ("Still missing: " if yes else "After the user's yes, run again with --yes to install: ") + ", ".join(left))
    if not left and not mine:
        print("\nEverything needed is installed.")
    sys.exit(bool(left or mine))


if __name__ == "__main__":
    main()
