#!/usr/bin/env python3
"""edit/ -> render.mp4: checks the captions and layout first, then draws the whole video.

Usage: make_video.py PROJECT [--check]      --check: only look, do not render
"""
import argparse, json, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from places import tool


def main():
    p = argparse.ArgumentParser()
    p.add_argument("project", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    root = a.project.resolve()
    edit, out = root / "edit", root / "render.mp4"
    if not (edit / "index.html").exists():
        sys.exit("Run build_edit.py first.")
    r = subprocess.run([tool("hyperframes"), "check", "--json"], cwd=edit, capture_output=True, text=True)
    try:
        d = json.loads(r.stdout[r.stdout.index("{"):r.stdout.rindex("}") + 1])
    except ValueError:
        sys.exit("The check did not run:\n" + (r.stdout + r.stderr)[-1500:])
    (root / "check.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
    if not d.get("ok"):
        def errors(x):
            if isinstance(x, dict):
                if x.get("severity") == "error":
                    yield x.get("message") or json.dumps(x)
                for v in x.values():
                    yield from errors(v)
            elif isinstance(x, list):
                for v in x:
                    yield from errors(v)
        sys.exit("The check found errors; all of it is in check.json:\n" + "\n".join(f"- {e}" for e in dict.fromkeys(errors(d))))
    print("check: ok")
    if a.check:
        return
    new = root / "render-new.mp4"
    r = subprocess.run([tool("hyperframes"), "render", "--output", str(new)], cwd=edit, capture_output=True, text=True)
    if r.returncode or not new.exists():
        sys.exit("The video was not made:\n" + (r.stdout + r.stderr)[-2000:])
    new.replace(out)
    print(out)


if __name__ == "__main__":
    main()
