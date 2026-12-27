#!/usr/bin/env python3
"""lines.json -> voice.wav + timing.json.

Usage: voiceover.py PROJECT [--audio own_recording.wav] [--fps 30] [--download]

"voice" in lines.json is an Edge voice name (te-IN-ShrutiNeural, kn-IN-SapnaNeural), "elevenlabs:<voice id>", "cartesia:<voice id>",
or "piper:<voice>" (te_IN-venkatesh-medium: open source, speaks on this computer).
--download: fetch a Piper voice that is not here yet, after the user's yes.
"""
import argparse, asyncio, base64, hashlib, json, re, subprocess, sys, unicodedata, urllib.error, urllib.request, wave
from pathlib import Path

TAIL = 0.35  # seconds of picture after the last word

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from places import CARTESIA_KEY, JOIN, KEY, VOICES, language, load

CARTESIA = "https://api.cartesia.ai/tts/sse"
PIPER = "https://huggingface.co/rhasspy/piper-voices/resolve/main/{0}/{1}/{2}/{3}/{1}-{2}-{3}.onnx"


def run(cmd):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, check=True)


def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", path]).stdout)


async def speak(text, voice, rate, out):
    import edge_tts
    marks = []
    with open(out, "wb") as f:
        async for c in edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary").stream():
            if c["type"] == "audio":
                f.write(c["data"])
            elif c["type"] == "WordBoundary":
                marks.append((c["text"], c["offset"] / 1e7, (c["offset"] + c["duration"]) / 1e7))
    return marks


def elevenlabs(text, voice, model, lang, out):
    """Word times come from the per-character times. Each call costs credits, so results are kept."""
    ask = {"inputs": [{"text": text, "voice_id": voice}], "model_id": model, "language_code": lang}
    tag = hashlib.sha256(json.dumps(ask).encode()).hexdigest()[:12]
    kept = out.parent / f"elevenlabs-{tag}.json"
    if kept.exists():
        print("Same text and voice as before: using the saved audio, no credits spent.")
        data = json.loads(kept.read_text())
    else:
        key = KEY.read_text().strip() if KEY.exists() else ""
        if not key:
            sys.exit(f"No ElevenLabs key. The user should paste it into {KEY} (never into the chat).")
        req = urllib.request.Request(
            "https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_128",
            data=json.dumps(ask).encode(), headers={"xi-api-key": key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = json.load(r)
        except urllib.error.HTTPError as e:
            sys.exit(f"ElevenLabs refused ({e.code}): {e.read().decode()[:400].replace(key, '***')}")
        except OSError as e:
            sys.exit(f"ElevenLabs could not be reached ({e}). Check the internet and try again; nothing was saved.")
        kept.write_text(json.dumps(data))
        print(f"ElevenLabs: {len(text)} characters used.")
    out.write_bytes(base64.b64decode(data["audio_base64"]))
    al, marks, word = data["alignment"], [], None
    for c, s, e in zip(al["characters"], al["character_start_times_seconds"],
                       al["character_end_times_seconds"]):
        if c.isspace():
            word = None
        elif word is None:
            word = [c, s, e]
            marks.append(word)
        else:
            word[0], word[2] = word[0] + c, e
    return marks


def cartesia(text, voice, model, lang, out):
    """Sound and word times arrive together as events. Each call costs credits, so results are kept."""
    ask = {"model_id": model, "transcript": text, "voice": voice, "language": lang, "add_timestamps": True, "use_normalized_timestamps": False,
           "output_format": {"container": "raw", "encoding": "pcm_s16le", "sample_rate": 44100}}
    kept = out.parent / f"cartesia-{hashlib.sha256(json.dumps(ask).encode()).hexdigest()[:12]}.json"
    if kept.exists():
        print("Same text and voice as before: using the saved audio, no credits spent.")
        data = json.loads(kept.read_text(encoding="utf-8"))
    else:
        key = CARTESIA_KEY.read_text().strip() if CARTESIA_KEY.exists() else ""
        if not key:
            sys.exit(f"No Cartesia key. The user should paste it into {CARTESIA_KEY} (never into the chat).")
        req = urllib.request.Request(CARTESIA, data=json.dumps(ask).encode(), headers={
            "Authorization": f"Bearer {key}", "Cartesia-Version": "2026-08-14", "Content-Type": "application/json"})
        sound, marks, done = b"", [], False
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                for row in r:
                    if not row.startswith(b"data:"):
                        continue
                    e = json.loads(row[5:])
                    if e.get("type") == "chunk":
                        sound += base64.b64decode(e["data"])
                    elif e.get("type") == "timestamps":
                        w = e["word_timestamps"]
                        marks += [list(x) for x in zip(w["words"], w["start"], w["end"])]
                    elif e.get("type") == "error":
                        sys.exit(f"Cartesia stopped: {json.dumps(e, ensure_ascii=False)[:400].replace(key, '***')}")
                    elif e.get("type") == "done":
                        done = True
        except urllib.error.HTTPError as e:
            sys.exit(f"Cartesia refused ({e.code}): {e.read().decode(errors='replace')[:400].replace(key, '***')}")
        except OSError as e:
            sys.exit(f"Cartesia could not be reached ({e}). Check the internet and try again; nothing was saved.")
        if not (sound and done):
            sys.exit("Cartesia sent no complete recording. Try again; nothing was saved.")
        data = {"sound": base64.b64encode(sound).decode(), "marks": marks}
        kept.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        print(f"Cartesia: {len(text)} characters used.")
    with wave.open(str(out), "wb") as f:
        f.setparams((1, 2, 44100, 0, "NONE", ""))
        f.writeframes(base64.b64decode(data["sound"]))
    return data["marks"]


def piper(lines, name, speed, speaker, out, download):
    """Open source, on this computer. Every line is spoken by itself, so its start and end are exact; words inside it are estimated."""
    m = re.fullmatch(r"([a-z]{2}_[A-Z]{2})-(\w+)-(x_low|low|medium|high)", name)
    if not m:
        sys.exit(f"{name} is not a Piper voice name. They look like te_IN-venkatesh-medium.")
    model = VOICES / f"{name}.onnx"
    todo = [f for f in (Path(f"{model}.json"), model) if not f.exists()]
    if todo and not download:
        sys.exit(f"The voice {name} is not on this computer yet (about 65-115 MB, from huggingface.co/rhasspy/piper-voices). After the user's yes, run this again with --download.")
    for f in todo:
        VOICES.mkdir(parents=True, exist_ok=True)
        half = f.with_name(f.name + ".part")
        try:
            urllib.request.urlretrieve(PIPER.format(m[1][:2], *m.groups()) + (".json" if f.suffix == ".json" else ""), half)
        except OSError as e:
            sys.exit(f"The voice {name} could not be downloaded ({e}). Check its name and the internet.")
        half.replace(f)
    try:
        from piper_tts import PiperVoice, SynthesisConfig
    except ImportError:
        sys.exit("This voice needs piper-tts. Start it as in SKILL.md: uv run --no-project --python 3.12 --with piper-tts==1.9.2 voiceover.py ...")
    voice, toks, now = PiperVoice.load(str(model)), tokens(lines), 0.0
    with wave.open(str(out), "wb") as f:
        for i, l in enumerate(lines):
            parts = list(voice.synthesize(l["text"], syn_config=SynthesisConfig(speaker_id=speaker, length_scale=1 / speed)))
            if not parts:
                sys.exit(f"The voice said nothing for {l['id']}.")
            if not i:
                f.setparams((parts[0].sample_channels, parts[0].sample_width, parts[0].sample_rate, 0, "NONE", ""))
            begin = now
            for p in parts:
                f.writeframes(p.audio_int16_bytes)
                now += len(p.audio_int16_bytes) / p.sample_width / p.sample_channels / p.sample_rate
            spread([t for t in toks if t["line"] == i], begin, now)
            gap = int(0.22 * parts[0].sample_rate)
            f.writeframes(bytes(gap * parts[0].sample_width * parts[0].sample_channels))
            now += gap / parts[0].sample_rate
    return toks


def tokens(lines):
    """Written words (with punctuation) and their place in the joined text."""
    out, pos = [], 0
    for i, l in enumerate(lines):
        for m in re.finditer(r"\S+", l["text"]):
            if re.search(r"\w", m.group()):
                out.append({"line": i, "text": m.group(), "a": pos + m.start(), "b": pos + m.end()})
        pos += len(l["text"]) + 1
    return out


def from_marks(lines, marks):
    text, toks, cur = " ".join(l["text"] for l in lines), tokens(lines), 0
    for word, s, e in marks:
        at = text.find(word, cur)
        if at < 0:
            continue
        cur = at + len(word)
        for t in toks:
            if t["a"] < cur and t["b"] > at:
                t["start"] = min(t.get("start", s), s)
                t["end"] = max(t.get("end", e), e)
    fill(toks, marks[-1][2] if marks else 0)
    return toks


def fill(toks, end):
    """Give words the voice service did not mark a share of the gap around them."""
    i = 0
    while i < len(toks):
        if "start" in toks[i]:
            i += 1
            continue
        j = i
        while j < len(toks) and "start" not in toks[j]:
            j += 1
        a = toks[i - 1]["end"] if i else 0.0
        b = toks[j]["start"] if j < len(toks) else end
        spread(toks[i:j], a, max(b, a + 0.05 * (j - i)))
        i = j


def weight(text):
    """Rough spoken length. Digits are short to write and long to say; Indic vowel signs are quick."""
    w, joined = 0.0, False
    for c in text:
        kind = unicodedata.category(c)
        if c.isdigit():
            w += 5
        elif kind == "Lo":
            w += 0.5 if joined else 1
        elif kind in ("Mn", "Mc"):
            w += 0.3
        elif c.isalpha():
            w += 0.5
        joined = c in JOIN  # the next consonant is joined to this one
    return w or 0.5


def spread(toks, a, b):
    total = sum(weight(t["text"]) for t in toks) or 1
    step = (b - a) / total
    for t in toks:
        t["start"], a = a, a + step * weight(t["text"])
        t["end"] = a


def from_recording(lines, wav):
    """Fit the words to the stretches of speech between pauses.

    A voice may pause as long at a comma as at a line break, so pause length alone is not enough: every
    pause is matched to a place between two words so that each stretch is about as long as its words
    need, preferring line ends, then punctuation.
    """
    toks, total = tokens(lines), duration(wav)
    log = run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af",
               "silencedetect=noise=-35dB:d=0.18", "-f", "null", "-"]).stderr
    s = [max(0.0, float(x)) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
    e = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    gaps = list(zip(s, e + [total] * (len(s) - len(e))))
    begin, stop = 0.0, total
    if gaps and gaps[0][0] < 0.05:
        begin = gaps.pop(0)[1]
    if gaps and gaps[-1][1] > total - 0.05:
        stop = gaps.pop()[0]
    edges = [begin] + [x for g in gaps for x in g] + [stop]
    speech = [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2)]
    n, m = len(toks), len(speech)
    acc = [0.0]
    for t in toks:
        acc.append(acc[-1] + weight(t["text"]))
    rate = sum(y - x for x, y in speech) / acc[-1]

    line_end = [False] + [toks[i]["line"] != toks[i + 1]["line"] for i in range(n - 1)] + [True]
    comma = [False] + [bool(re.search(r"[.!?,;:\u2026\u0964]$", t["text"])) for t in toks]
    missed = [0.0]  # cost of speaking through a line end or punctuation without a pause
    for i in range(1, n + 1):
        missed.append(missed[-1] + (1.0 if line_end[i] else 0.15 if comma[i] else 0))

    def stretch(k, i, j):
        """Cost of words i..j-1 filling stretch k, with the pause after it at word boundary j."""
        long = speech[k][1] - speech[k][0]
        need = rate * (acc[j] - acc[i])
        cost = (long - need) ** 2 / (need + 0.15) + (missed[j - 1] - missed[i] if j > i + 1 else 0)
        if k < m - 1:
            pause = speech[k + 1][0] - speech[k][1]
            cost += 0 if line_end[j] else pause * (0.3 if comma[j] else 1.0)
        return cost

    inf = float("inf")
    best, back = [0.0] + [inf] * n, []
    for k in range(m):
        new, frm = [inf] * (n + 1), [0] * (n + 1)
        for j in range(n + 1):
            for i in range(j + 1):
                if best[i] < inf:
                    # no words in a stretch: a breath or noise
                    c = best[i] + (2 * (speech[k][1] - speech[k][0]) + 0.3 if i == j else stretch(k, i, j))
                    if c < new[j]:
                        new[j], frm[j] = c, i
        best = new
        back.append(frm)
    j = n
    for k in range(m - 1, -1, -1):
        i = back[k][j]
        spread(toks[i:j], *speech[k])
        j = i
    pace = []
    for i in range(len(lines)):
        own = [t for t in toks if t["line"] == i]
        pace.append((own[-1]["end"] - own[0]["start"]) / sum(weight(t["text"]) for t in own))
    mid = sorted(pace)[len(pace) // 2] or 1
    odd = [lines[i]["id"] for i, x in enumerate(pace) if not 0.6 < x / mid < 1.6]
    if odd:
        print(f"WARNING: {', '.join(odd)} came out much faster or slower than the rest. Check that the "
              "recording says exactly the script, and check caption sync there.")
    return toks


def main():
    p = argparse.ArgumentParser()
    p.add_argument("project", type=Path)
    p.add_argument("--audio", type=Path)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--download", action="store_true")
    a = p.parse_args()
    cfg = load(a.project / "lines.json")
    lines, wav = cfg["lines"], a.project / "voice.wav"
    ids = [l["id"] for l in lines]
    if len(set(ids)) != len(ids) or any(not tokens([l]) for l in lines):
        sys.exit("Every line needs its own id and at least one word.")
    odd = [i for i in ids if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", i)]
    if odd:
        sys.exit(f"An id is also a file name: use letters and digits such as s01, not {', '.join(odd)}.")
    if a.audio and not a.audio.exists():
        sys.exit(f"{a.audio} is not there.")
    if not a.audio and not cfg.get("voice"):
        sys.exit('lines.json has no "voice". Give one, or a recording with --audio.')

    src, toks, marks = a.audio, None, []
    if not src and cfg["voice"].startswith("piper:"):
        src = a.project / "voice-piper.wav"
        toks = piper(lines, cfg["voice"].split(":", 1)[1], float(cfg.get("speed", 1)), cfg.get("speaker"), src, a.download)
    elif not src:
        src = a.project / "voice.mp3"
        text = " ".join(l["text"] for l in lines)
        if cfg["voice"].startswith("elevenlabs:"):
            marks = elevenlabs(text, cfg["voice"].split(":", 1)[1], cfg.get("model", "eleven_v4"), language(text), src)
        elif cfg["voice"].startswith("cartesia:"):
            src = a.project / "voice-cartesia.wav"
            marks = cartesia(text, cfg["voice"].split(":", 1)[1], cfg.get("model", "sonic-3.6"), language(text), src)
        else:
            try:
                marks = asyncio.run(speak(text, cfg["voice"], cfg.get("rate", "+0%"), src))
            except ImportError:
                sys.exit("The free voice needs edge-tts. Start it as in SKILL.md: uv run --no-project --with edge-tts==7.4.3 voiceover.py ...")
            except Exception as e:                              # no internet, unknown voice name, or the service refused
                sys.exit(f"The free voice did not answer ({type(e).__name__}: {e}). Check the internet and the voice name {cfg['voice']}, or use another voice.")
    run(["ffmpeg", "-y", "-v", "error", "-i", src, "-ac", 1, "-ar", 48000, wav])
    if toks is None:
        toks = from_marks(lines, marks) if marks else from_recording(lines, wav)   # no word times: fit them to the pauses

    f = lambda t: round(t * a.fps)  # shots start and end on whole frames
    starts = [0] + [f(max(0, min(t["start"] for t in toks if t["line"] == i) - 0.08))
                    for i in range(1, len(lines))]
    ends = starts[1:] + [f(max(t["end"] for t in toks) + TAIL)]
    shots = []
    for i, l in enumerate(lines):
        shots.append({**l, "start": starts[i] / a.fps, "frames": ends[i] - starts[i],
                      "words": [{"text": t["text"], "start": round(t["start"], 3),
                                 "end": round(t["end"], 3)} for t in toks if t["line"] == i]})
    out = {"fps": a.fps, "duration": ends[-1] / a.fps, "accent": cfg.get("accent", "#FF9F1C"),
           "shots": shots}
    (a.project / "timing.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for s in shots:
        sec = s["frames"] / a.fps
        print(f"{s['id']}  {s['start']:6.2f}s  {sec:4.1f}s  {s['text'][:50]}"
              + ("   <- long: change something halfway" if sec > 5 else ""))
    print(f"TOTAL {out['duration']:.1f}s")


if __name__ == "__main__":
    main()
