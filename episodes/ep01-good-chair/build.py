#!/usr/bin/env python3
"""
Build the Episode 1 animatic: temp voices + one card per shot, timed to the dialogue.

    KOKORO_DIR=/path/with/kokoro-v1.0.onnx+voices-v1.0.bin  python build.py

Needs kokoro-onnx, soundfile, numpy, Pillow and ffmpeg. Voice takes are cached in
voice/ (delete a file to re-record that line). Writes:
  animatic.mp4   1920x1080, 24 fps, temp voices + subtitles
  shotlist.md    every shot with its timecode, for review
This is the review step BEFORE any keyframe or video generation.
"""
import hashlib, os, subprocess, sys, tempfile, textwrap
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../.."))
sys.path.insert(0, HERE)
from shots import SHOTS, VOICES, NAMES, STUDIO, Y1974, INSERT  # noqa: E402

W, H, FPS, SR = 1920, 1080, 24, 24000
GAP = 0.28                       # breath after each spoken line
COLORS = {"K": (232, 140, 72), "W": (120, 176, 232), "O": (214, 206, 190), "B": (214, 206, 190), "M": (214, 206, 190)}
FONT = "/usr/share/fonts/opentype/inter/"
f_head = ImageFont.truetype(FONT + "InterDisplay-Bold.otf", 34)
f_frame = ImageFont.truetype(FONT + "Inter-Medium.otf", 30)
f_desc = ImageFont.truetype(FONT + "InterDisplay-Medium.otf", 50)
f_who = ImageFont.truetype(FONT + "InterDisplay-Bold.otf", 34)
f_sub = ImageFont.truetype(FONT + "InterDisplay-SemiBold.otf", 52)
f_title = ImageFont.truetype(FONT + "InterDisplay-Bold.otf", 120)


# ------------------------------------------------------------------ voices
def voice(who, text):
    """Synthesize one line with the temp cast; cached by content."""
    spoken = text.split("|")[-1]
    name, speed = VOICES[who]
    key = hashlib.sha1(f"{name}{speed}{spoken}".encode()).hexdigest()[:12]
    path = os.path.join(HERE, "voice", f"{who}-{key}.wav")
    if not os.path.exists(path):
        global tts
        if tts is None:
            from kokoro_onnx import Kokoro
            d = os.environ.get("KOKORO_DIR", ".")
            tts = Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))
        audio, rate = tts.create(spoken, voice=name, speed=speed, lang="en-us" if name[0] == "a" else "en-gb")
        assert rate == SR
        loud = np.where(np.abs(audio) > 0.01)[0]
        audio = audio[max(0, loud[0] - 600):loud[-1] + 1800]          # trim dead air
        os.makedirs(os.path.dirname(path), exist_ok=True)
        sf.write(path, audio, SR)
    return sf.read(path)[0]
tts = None


# ------------------------------------------------------------------ cards
def background(scene):
    if scene == STUDIO:
        img = Image.open(os.path.join(ROOT, "refs/studio1/studio1-wide-1.jpg")).convert("RGB")
        k = max(W / img.width, (H + 90) / img.height)                # crop off the notebook binding at the bottom
        img = img.resize((round(img.width * k), round(img.height * k))).crop((0, 0, W, H))
        img = img.filter(ImageFilter.GaussianBlur(5))
        return Image.blend(img, Image.new("RGB", (W, H), (24, 22, 20)), 0.55)
    if scene == Y1974:
        y = np.linspace(0, 1, H)[:, None, None]
        base = (1 - y) * np.array([168, 120, 72]) + y * np.array([84, 56, 34])
        noise = np.random.default_rng(74).normal(0, 9, (H, W, 1))
        return Image.fromarray(np.clip(base + noise, 0, 255).astype(np.uint8)).convert("RGB")
    return Image.new("RGB", (W, H), (239, 232, 220))                  # inserts: sketchbook paper


def card(shot, scene, framing, desc, line=None, t=0.0):
    img = background(scene)
    d = ImageDraw.Draw(img)
    ink = (38, 36, 34) if scene == INSERT else (245, 240, 230)
    soft = (110, 100, 90) if scene == INSERT else (200, 192, 180)
    if framing in ("TITLE", "PAUSE"):
        img = Image.new("RGB", (W, H), (32, 31, 29))
        d = ImageDraw.Draw(img)
        for x in (W // 2 - 70, W // 2 + 20):
            d.rounded_rectangle([x, 360, x + 50, 600], 18, fill=(107, 66, 38) if framing == "TITLE" else (239, 232, 220))
        d.text((W // 2, 760), desc if framing == "TITLE" else "PAUSED", font=f_title if framing == "PAUSE" else f_desc,
               fill=(239, 232, 220), anchor="mm")
        return img
    d.text((70, 60), f"SHOT {shot}", font=f_head, fill=ink)
    d.text((70, 106), framing.upper() + ("   ·   1974" if scene == Y1974 else ""), font=f_frame, fill=soft)
    d.text((W - 70, 60), f"{int(t // 60)}:{t % 60:05.2f}", font=f_frame, fill=soft, anchor="ra")
    y = 250
    for para in textwrap.wrap(desc, 58):
        d.text((70, y), para, font=f_desc, fill=ink)
        y += 66
    if line:
        who, text = line
        shown = text.split("|")[0]
        rows = textwrap.wrap(shown, 52)
        box_h = 70 + 64 * len(rows)
        top = H - 60 - box_h
        d.rounded_rectangle([60, top, W - 60, H - 60], 24, fill=(20, 19, 18))
        d.text((100, top + 26), NAMES[who], font=f_who, fill=COLORS[who])
        for i, r in enumerate(rows):
            d.text((100, top + 72 + 64 * i), r, font=f_sub, fill=(245, 240, 230))
    return img


# ------------------------------------------------------------------ assemble
def main():
    events, t = [], 0.0          # (start, dur, shot, scene, framing, desc, line)
    mix = []
    sheet = ["# Episode 1, \"The Good Chair\": animatic shot list", "",
             "Built from `shots.py` by `build.py`. Temp voices; timing is what we review here.", "",
             "| Shot | Time | Framing | What we see | Lines |", "|---|---|---|---|---|"]
    for shot, scene, framing, desc, evs in SHOTS:
        start, lines = t, []
        for ev in evs:
            if ev[0] == "hold":
                dur = ev[1]
                events.append((t, dur, shot, scene, framing, desc, None))
                mix.append(np.zeros(round(dur * SR)))
            else:
                who, text = ev
                a = voice(who, text)
                dur = len(a) / SR + GAP
                events.append((t, dur, shot, scene, framing, desc, ev))
                mix.append(np.concatenate([a, np.zeros(round(GAP * SR))]))
                lines.append(f"**{NAMES[who].title()}:** {text.split('|')[0]}")
            t += dur
        sheet.append(f"| {shot} | {int(start // 60)}:{start % 60:04.1f} | {framing} | {desc} | {'<br>'.join(lines)} |")
        print(f"{shot} {start:6.2f}s  {framing}", flush=True)
    audio = np.concatenate(mix)
    sheet += ["", f"**Total: {int(t // 60)}:{t % 60:04.1f}**"]
    with open(os.path.join(HERE, "shotlist.md"), "w") as f:
        f.write("\n".join(sheet) + "\n")

    with tempfile.TemporaryDirectory() as tmp:
        sf.write(os.path.join(tmp, "mix.wav"), audio * 0.8, SR)
        with open(os.path.join(tmp, "list.txt"), "w") as lst:
            frames_done = 0
            for i, (start, dur, shot, scene, framing, desc, line) in enumerate(events):
                p = os.path.join(tmp, f"{i:04d}.png")
                card(shot, scene, framing, desc, line, start).save(p)
                end_frame = round((start + dur) * FPS)            # snap to frames, no drift
                lst.write(f"file '{p}'\nduration {(end_frame - frames_done) / FPS}\n")
                frames_done = end_frame
            lst.write(f"file '{p}'\n")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i",
                        os.path.join(tmp, "list.txt"), "-i", os.path.join(tmp, "mix.wav"),
                        "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-crf", "20", "-c:a", "aac",
                        "-b:a", "160k", "-shortest", "-movflags", "+faststart", os.path.join(HERE, "animatic.mp4")],
                       check=True)
    print(f"total {t:.1f}s -> animatic.mp4, shotlist.md")


if __name__ == "__main__":
    main()
