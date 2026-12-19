#!/usr/bin/env python3
"""
Build the Episode 1 visual rough: temp voices + the characters cut out of their
sheets and staged in each shot, timed to the dialogue.

    python build.py              # Chatterbox voices (expressive, local, CPU is fine)
    KOKORO_DIR=... python build.py --kokoro   # old flat Kokoro voices, fast

Needs chatterbox-tts, faster-whisper, soundfile, numpy, scipy, Pillow, opencv-python
and ffmpeg. Every new take is listened back to with Whisper: a take that doesn't say
the line word-for-word is re-rolled (up to 4 seeds), and what was heard, the words per
minute and any long pauses go to voice/takes.json. Takes are cached in voice/ (delete
a file to re-record that line). Writes:
  rough.mp4      1920x1080, 24 fps: staged characters, temp voices, subtitles
  shotlist.md    every shot with its timecode and lines, for review
This is the review step BEFORE any keyframe or video generation. Backgrounds and
side characters (Mr. Odeh, the barber, the old man) are stand-ins.
"""
import bisect, difflib, hashlib, json, math, os, re, subprocess, sys, textwrap
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../.."))
sys.path.insert(0, HERE)
from shots import SHOTS, CAST, TAKES, VOICES, NAMES, STUDIO, Y1974, INSERT  # noqa: E402
from cast import pose  # noqa: E402

W, H, FPS, SR = 1920, 1080, 24, 24000
OW, OH = 2016, 1134               # oversize canvas, so every shot can push in slowly
GAP = 0.2                          # breath after a line, same speaker continues
TURN = 0.35                        # extra beat when the other person answers (Smiling Friends: 0.6-1.0 s)
DEFAULT_FACE = {"K": "frown", "W": "smirk"}
COLORS = {"K": (232, 140, 72), "W": (120, 176, 232), "O": (214, 206, 190), "B": (214, 206, 190), "M": (214, 206, 190)}
FONT = "/usr/share/fonts/opentype/inter/"
f_label = ImageFont.truetype(FONT + "Inter-Medium.otf", 26)
f_desc = ImageFont.truetype(FONT + "InterDisplay-Medium.otf", 30)
f_card = ImageFont.truetype(FONT + "InterDisplay-Medium.otf", 56)
f_who = ImageFont.truetype(FONT + "InterDisplay-Bold.otf", 30)
f_sub = ImageFont.truetype(FONT + "InterDisplay-SemiBold.otf", 46)
f_title = ImageFont.truetype(FONT + "InterDisplay-Bold.otf", 110)
f_place = ImageFont.truetype(FONT + "InterDisplay-Bold.otf", 34)


# ------------------------------------------------------------------ voices + timing
KOKORO = "--kokoro" in sys.argv          # quick, flat draft voices instead of Chatterbox
_tts, _cb, _asr = None, None, None
TAKE_LOG = {}                             # line -> what the listen-back heard


def heard(audio):
    """Listen back: transcribe a take (faster-whisper) -> (text, words per minute, long pauses)."""
    global _asr
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    if _asr is None:
        _asr = WhisperModel("small.en", device="cpu", compute_type="int8")
    segs, _ = _asr.transcribe(resample_poly(audio, 2, 3).astype(np.float32), word_timestamps=True)
    words = [w for sg in segs for w in sg.words]
    if not words:
        return "", 0, [], []
    span = max(0.3, words[-1].end - words[0].start)
    pauses = [round(b.start - a.end, 2) for a, b in zip(words, words[1:]) if b.start - a.end > 0.35]
    return "".join(w.word for w in words).strip(), round(len(words) / span * 60), pauses, words


SAME = {"whatchu": "what you", "wym": "what you mean", "yuh": "yeah", "yah": "yeah", "ya": "yeah",
        "u": "you", "ur": "your", "gonna": "going to", "dunno": "don't know", "round": "around",
        "mm": "hmm", "hm": "hmm", "mmhmm": "hmm", "mhm": "hmm", "uh": "", "um": ""}
def norm(t):
    t = re.sub(r"[^a-z' ]", " ", t.lower().replace("—", " ").replace("mm-hmm", "hmm").replace("~", ""))
    return " ".join(SAME.get(w, w) for w in t.split()).split()


def trim(audio):
    loud = np.where(np.abs(audio) > 0.01)[0]
    return audio[max(0, loud[0] - 400):loud[-1] + 1200] if len(loud) else audio


def kokoro(who, spoken):
    global _tts
    from kokoro_onnx import Kokoro
    name, speed = VOICES[who]
    if _tts is None:
        d = os.environ.get("KOKORO_DIR", ".")
        _tts = Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))
    audio, rate = _tts.create(spoken, voice=name, speed=speed, lang="en-us" if name[0] == "a" else "en-gb")
    return audio


def chatterbox(who, spoken):
    """One chunk, up to 4 takes: keep the first the listen-back hears word-for-word, else the
    closest. A chunk ending in ~ is cut off just after its last word starts ("Who the fu—")."""
    global _cb
    import torch
    from chatterbox.tts import ChatterboxTTS
    if _cb is None:
        torch.set_num_threads(os.cpu_count())
        _cb = ChatterboxTTS.from_pretrained(device="cpu")
    ref, exa, cfg = TAKES[who]
    cut = spoken.endswith("~")
    say = spoken.rstrip("~").strip()
    want = norm(say)[:-1] if cut else norm(say)
    best = None
    for seed in range(4):
        torch.manual_seed(seed)
        wav = _cb.generate(say + (" is" if cut else ""),
                           audio_prompt_path=os.path.join(HERE, "voice/ref", ref + ".wav"),
                           exaggeration=exa, cfg_weight=cfg)
        audio = trim(wav.squeeze(0).numpy())
        text, wpm, pauses, words = heard(audio)
        got = norm(text)
        if cut:                                   # find the bitten word, keep its first syllable
            last = norm(say)[-1]
            hit = [w for w in words if norm(w.word) and norm(w.word)[0][:2] == last[:2]]
            if not hit:
                continue
            audio = audio[:int((hit[0].start + 0.17) * SR)]
            audio[-480:] *= np.linspace(1, 0, 480)
            got = got[:len(want)]
        score = difflib.SequenceMatcher(None, want, got).ratio() if want else 1.0
        if want == ["hmm"] and len(audio) < 2 * SR:
            score = max(score, 0.9)               # "Hmm?" is a sound, not words
        if best is None or score > best[0]:
            best = (score, audio, text, wpm, pauses, seed)
        if score >= 0.9:
            break
    return best


def take(who, spoken):
    """A line may be chunks joined by //, each recorded on its own (for interruptions)."""
    parts = [p.strip() for p in spoken.split("//")]
    outs = [chatterbox(who, p) for p in parts]
    audio = np.concatenate([np.concatenate([o[1], np.zeros(int(0.1 * SR))]) for o in outs])[:-int(0.1 * SR)]
    score = min(o[0] for o in outs)
    return (score, audio, " // ".join(o[2] for o in outs), max(o[3] for o in outs),
            sum((o[4] for o in outs), []), [o[5] for o in outs])


def voice(who, text):
    """One line in the temp cast's voice; cached by content in voice/."""
    spoken = text.split("|")[-1]
    tag = f"kokoro{VOICES[who]}" if KOKORO else f"cb{TAKES[who]}"
    key = hashlib.sha1(f"{tag}{spoken}".encode()).hexdigest()[:12]
    path = os.path.join(HERE, "voice", f"{who}-{key}.wav")
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if KOKORO:
            sf.write(path, trim(kokoro(who, spoken)), SR)
        else:
            score, audio, text, wpm, pauses, seed = take(who, spoken)
            sf.write(path, audio, SR)
            TAKE_LOG[path] = dict(line=spoken, heard=text, match=round(score, 2), wpm=wpm, pauses=pauses, seed=seed)
            print(f"  {who} {score:.2f} {wpm:>3}wpm  {text}", flush=True)
    a = sf.read(path)[0]
    rms = 20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9)
    return a * 10 ** ((-20 - rms) / 2 / 20)     # halfway to -20 dB: even, but shouts stay louder


def timeline():
    """Events (start, shot index, line or None, line end) and the dialogue mix."""
    events, clips, t = [], [], 0.0
    shot_span, last, natural = [], None, False
    for si, (_, _, _, _, evs) in enumerate(SHOTS):
        shot_start = t
        for ev in evs:
            if ev[0] == "hold":
                events.append((t, si, None, t))
                t += ev[1]
                natural = False
                continue
            who, text = ev[0], ev[1]
            opts = ev[2] if len(ev) > 2 else {}
            a = voice(who, text)
            if natural and who != last and opts.get("ov") is None:
                t += TURN
            start = max(shot_start if opts.get("ov") is None else 0, t - opts.get("ov", 0))
            end = start + len(a) / SR
            events.append((start, si, (who, text, opts), end))
            clips.append((start, a))
            t = end + opts.get("gap", GAP)
            last, natural = who, "gap" not in opts
        shot_span.append((shot_start, t))
    total = t
    mix = np.zeros(int((total + 1) * SR))
    for start, a in clips:
        k = round(start * SR)
        mix[k:k + len(a)] += a
    return events, shot_span, mix[:int(total * SR)] * 0.8, total


# ------------------------------------------------------------------ pictures
def cover(img, size):
    k = max(size[0] / img.width, size[1] / img.height)
    img = img.resize((math.ceil(img.width * k), math.ceil(img.height * k)), Image.LANCZOS)
    x, y = (img.width - size[0]) // 2, (img.height - size[1]) // 2
    return img.crop((x, y, x + size[0], y + size[1]))


def sepia(img, blur=1.5):
    g = ImageOps.grayscale(img).filter(ImageFilter.GaussianBlur(blur))
    tone = ImageOps.colorize(g, (52, 34, 20), (238, 210, 160))
    noise = np.random.default_rng(1974).normal(0, 10, (tone.height, tone.width, 1))
    return Image.fromarray(np.clip(np.array(tone) + noise, 0, 255).astype(np.uint8))


_bg = {}
def background(scene, close, interior=False):
    key = (scene, close, interior)
    if key not in _bg:
        if scene == STUDIO:
            img = Image.open(os.path.join(ROOT, "refs/studio1/studio1-wide-1.jpg")).convert("RGB")
            img = img.crop((0, 0, 2752, 1440))                             # no notebook binding
            if close:                                                       # tighter, softer: depth of field
                img = img.crop((150, 360, 1550, 1148)).filter(ImageFilter.GaussianBlur(5))
            img = cover(img, (OW, OH))
        else:
            img = Image.open(os.path.join(ROOT, "plates/test1/plate-still.png")).convert("RGB")
            img = img.crop((200, 470, 760, 785) if interior else (0, 380, 768, 812))
            img = sepia(cover(img, (OW, OH)), 4 if (close or interior) else 1.5)
        _bg[key] = img
    return _bg[key].copy()


def fit(layer, height):
    return layer.resize((max(1, round(layer.width * height / layer.height)), round(height)), Image.LANCZOS)


def stand_in(who, height):
    """Grey placeholder for the side characters until they're designed."""
    w = round(height * 0.42)
    img = Image.new("RGBA", (w, round(height)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    head = round(height * 0.17)
    d.ellipse([w / 2 - head / 2, 4, w / 2 + head / 2, 4 + head], fill=(150, 142, 132, 235), outline=(60, 56, 52, 255), width=4)
    d.rounded_rectangle([6, head + 14, w - 6, height - 4], radius=round(w * 0.3), fill=(150, 142, 132, 235),
                        outline=(60, 56, 52, 255), width=4)
    d.text((w / 2, height * 0.5), NAMES[who], font=f_place, fill=(40, 37, 34), anchor="mm")
    return img


def body(who, height):
    return fit(pose(f"{who}_body"), height) if who in "KW" else stand_in(who, height)


def head(who, face, height):
    if who not in "KW":
        return stand_in(who, height * 1.6)
    return fit(pose(f"{who}_{face}"), height)


def stage(si, face):
    """Layers for a shot: list of (who, image, x, y) on the OW x OH canvas."""
    _, scene, framing, _, _ = SHOTS[si]
    shot = SHOTS[si][0]
    f = framing.upper()
    cast = CAST.get(shot)
    out = []
    if f.startswith("WIDE"):
        who = cast or "KW"
        xs = {"K": 0.34, "W": 0.62, "O": 0.84, "B": 0.84, "M": 0.12}
        hgt = OH * (0.5 if scene == Y1974 else 0.56)
        floor = OH * (0.96 if scene == Y1974 else 0.94)
        for c in who:
            img = body(c, hgt)
            out.append((c, img, round(OW * xs[c] - img.width / 2), round(floor - img.height)))
    elif f.startswith("TWO-SHOT") or f.startswith("INT"):
        who = cast or "KW"
        spots = {2: (0.30, 0.70), 1: (0.5,), 3: (0.22, 0.52, 0.80)}[len(who)]
        for c, x in zip(who, spots):
            img = body(c, OH * 1.25)
            out.append((c, img, round(OW * x - img.width / 2), round(OH * 0.05)))
    elif f.startswith("MS "):
        c = "K" if "KOLURIN" in f else "W"
        img = body(c, OH * 1.6)
        out.append((c, img, round(OW * (0.44 if c == "K" else 0.56) - img.width / 2), round(OH * 0.04)))
    elif f.startswith(("MCU", "CU")):
        c = "K" if "KOLURIN" in f else "W" if "KUWOLSKII" in f else (cast or "O")[0]
        big = f.startswith("CU")
        img = head(c, face.get(c, DEFAULT_FACE.get(c)), OH * (1.2 if big else 0.92))
        x = OW * (0.46 if c == "K" else 0.54) - img.width / 2
        out.append((c, img, round(x), round(OH * (1.12 if big else 1.0) - img.height)))
    return out


def card(si):
    _, scene, framing, desc, _ = SHOTS[si]
    if framing in ("TITLE", "PAUSE"):
        img = Image.new("RGB", (OW, OH), (32, 31, 29))
        d = ImageDraw.Draw(img)
        for x in (OW // 2 - 75, OW // 2 + 25):
            d.rounded_rectangle([x, 330, x + 50, 600], 18, fill=(107, 66, 38) if framing == "TITLE" else (239, 232, 220))
        d.text((OW // 2, 780), desc if framing == "TITLE" else "PAUSED", font=f_card if framing == "TITLE" else f_title,
               fill=(239, 232, 220), anchor="mm")
        return img
    img = sepia(Image.new("RGB", (OW, OH), (150, 120, 90)), 0) if scene == Y1974 else Image.new("RGB", (OW, OH), (239, 232, 220))
    d = ImageDraw.Draw(img)
    ink = (245, 236, 220) if scene == Y1974 else (38, 36, 34)
    d.text((110, 150), framing.upper(), font=f_place, fill=(150, 120, 90) if scene != Y1974 else ink)
    y = 260
    for para in textwrap.wrap(desc, 52):
        d.text((110, y), para, font=f_card, fill=ink)
        y += 76
    return img


def overlay(si, line):
    """Shot label, action note and subtitle, drawn over the final 1920x1080 frame."""
    shot, scene, framing, desc, _ = SHOTS[si]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    if framing not in ("TITLE", "PAUSE") and not framing.startswith(("INSERT", "MONTAGE")):
        rows = textwrap.wrap(desc, 90)[:2]
        d.rounded_rectangle([30, 26, 30 + 1400, 74 + 38 * len(rows)], 14, fill=(0, 0, 0, 120))
        d.text((50, 38), f"SHOT {shot} · {framing.upper()}" + ("  ·  1974" if scene == Y1974 else ""), font=f_label, fill=(235, 228, 216))
        for i, r in enumerate(rows):
            d.text((50, 72 + 36 * i), r, font=f_desc, fill=(205, 198, 186))
    if line:
        who, text, _ = line
        rows = textwrap.wrap(text.split("|")[0], 56)
        top = H - 54 - (64 + 56 * len(rows))
        d.rounded_rectangle([W // 2 - 760, top, W // 2 + 760, H - 54], 22, fill=(16, 15, 14, 225))
        d.text((W // 2 - 720, top + 18), NAMES[who], font=f_who, fill=COLORS[who])
        for i, r in enumerate(rows):
            d.text((W // 2 - 720, top + 58 + 56 * i), r, font=f_sub, fill=(245, 240, 230))
    return ov


# ------------------------------------------------------------------ assemble
def export_timing(events, shot_span, total):
    """timing.json for the 3D rough: shot spans, lines, and each speaker's mouth opening per frame."""
    nf = math.ceil(total * FPS)
    mouth = {w: [0.0] * nf for w in VOICES}
    lines = []
    for start, si, line, end in events:
        if not line:
            continue
        who, text, opts = line
        a = voice(who, text)
        hop = SR // FPS
        for k in range(0, len(a) // hop):
            f = int(start * FPS) + k
            if 0 <= f < nf:
                mouth[who][f] = max(mouth[who][f], float(np.sqrt(np.mean(a[k * hop:(k + 1) * hop] ** 2))))
        lines.append(dict(who=who, text=text.split("|")[0], start=round(start, 3), end=round(end, 3),
                          shot=SHOTS[si][0], e=opts.get("e")))
    for w in mouth:                                   # 0..1, a little smoothing, a gate for breath noise
        m = np.array(mouth[w]); peak = np.percentile(m[m > 0], 95) if (m > 0).any() else 1
        m = np.clip((m - 0.01) / max(peak, 1e-6), 0, 1)
        mouth[w] = [round(float(v), 3) for v in np.convolve(m, [0.25, 0.5, 0.25], "same")]
    shots = [dict(id=sh[0], scene=sh[1], framing=sh[2], desc=sh[3], start=round(a, 3), end=round(b, 3))
             for sh, (a, b) in zip(SHOTS, shot_span)]
    json.dump(dict(fps=FPS, total=round(total, 3), shots=shots, lines=lines, mouth=mouth),
              open(os.path.join(HERE, "timing.json"), "w"))


def main():
    events, shot_span, mix, total = timeline()
    log_path = os.path.join(HERE, "voice", "takes.json")
    log = json.load(open(log_path)) if os.path.exists(log_path) else {}
    log.update({os.path.basename(k): v for k, v in TAKE_LOG.items()})
    used = {os.path.basename(f) for f in os.listdir(os.path.join(HERE, "voice"))}
    json.dump({k: v for k, v in sorted(log.items()) if k in used}, open(log_path, "w"), indent=1)
    bad = [v for v in log.values() if v["match"] < 0.9]
    for v in bad:
        print(f"  CHECK: '{v['line']}' was heard as '{v['heard']}'")
    starts = [e[0] for e in events]

    sheet = ["# Episode 1, \"The Good Chair\": shot list (draft 10)", "",
             "Built from `shots.py` by `build.py`. Temp voices; the visual rough is `rough.mp4`.", "",
             "| Shot | Time | Framing | What we see | Lines |", "|---|---|---|---|---|"]
    for si, (shot, scene, framing, desc, evs) in enumerate(SHOTS):
        lines = [f"**{NAMES[e[0]].title()}:** {e[1].split('|')[0]}" for e in evs if e[0] != "hold"]
        s0 = shot_span[si][0]
        sheet.append(f"| {shot} | {int(s0 // 60)}:{s0 % 60:04.1f} | {framing} | {desc} | {'<br>'.join(lines)} |")
    sheet += ["", f"**Total: {int(total // 60)}:{total % 60:04.1f}**"]
    with open(os.path.join(HERE, "shotlist.md"), "w") as f:
        f.write("\n".join(sheet) + "\n")

    wav = os.path.join(HERE, "voice", "_mix.wav")
    sf.write(wav, mix, SR)
    export_timing(events, shot_span, total)
    if "--timing-only" in sys.argv:
        return
    ff = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-crf", "27", "-tune", "stillimage",
                           "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
                           "-movflags", "+faststart", os.path.join(HERE, "rough.mp4")], stdin=subprocess.PIPE)
    faces, cache, ov_cache = {}, {}, {}
    last_si = -1
    for n in range(math.ceil(total * FPS)):
        tau = n / FPS
        ei = max(0, bisect.bisect_right(starts, tau) - 1)
        _, si, line, line_end = events[ei]
        if si != last_si:
            faces, last_si = {}, si
        if line and line[2].get("e"):
            faces[line[0]] = line[2]["e"]
        key = (si, tuple(sorted(faces.items())), line[0] if line else None)
        if key not in cache:
            _, scene, framing, _, _ = SHOTS[si]
            if framing in ("TITLE", "PAUSE") or framing.startswith(("INSERT", "MONTAGE")):
                cache[key] = (card(si), None)
            else:
                close = framing.upper().startswith(("MCU", "CU", "MS"))
                bg = background(scene, close, framing.upper().startswith("INT"))
                talker = None
                for who, img, x, y in stage(si, faces):
                    if line and who == line[0]:
                        talker = (img, x, y)
                    else:
                        bg.paste(img, (x, y), img)
                cache[key] = (bg, talker)
        base, talker = cache[key]
        frame = base.copy()
        if talker:
            img, x, y = talker
            bob = round(-abs(math.sin(2 * math.pi * 2.6 * tau)) * 9) if tau < line_end else 0
            frame.paste(img, (x, y + bob), img)
        s0, s1 = shot_span[si]
        z = 1 + 0.045 * min(1, max(0, tau - s0) / max(0.5, s1 - s0))      # slow push-in
        cw, ch = OW / z, OH / z
        frame = frame.resize((W, H), Image.BILINEAR, box=((OW - cw) / 2, (OH - ch) / 2, (OW + cw) / 2, (OH + ch) / 2))
        okey = (si, ei if line else -si - 1)
        if okey not in ov_cache:
            ov_cache = {okey: overlay(si, line)}
        frame.paste(ov_cache[okey], (0, 0), ov_cache[okey])
        ff.stdin.write(frame.tobytes())
        if n % (FPS * 20) == 0:
            print(f"{tau:6.1f}s / {total:.1f}s", flush=True)
    ff.stdin.close()
    ff.wait()
    os.remove(wav)
    print(f"total {total:.1f}s -> rough.mp4, shotlist.md")


if __name__ == "__main__":
    main()
