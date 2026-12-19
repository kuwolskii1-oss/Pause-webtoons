#!/usr/bin/env python3
"""
Ep02 sound design, all generated here (no sample libraries, nothing to license):
room tone, footsteps, doors, box thud, pen, mattress springs, juice-box slurp, VHS insert/hiss/
static, the 1996 store PA jingle, crowd walla (many synthetic voices murmuring over each other
in a reverberant room) and a crowd cheer, plus filters for the director's megaphone and the TV.

    KOKORO_DIR=... kokoro-venv/python sound.py --walla   # once: builds voice/sfx/walla.wav, cheer.wav
"""
import os, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
SFX = os.path.join(HERE, "voice", "sfx")
rng = np.random.default_rng(7)


def t_(d): return np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=4): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def lp(x, f, o=4): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=4): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def env(n, a, d):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    e[na:] = np.exp(-np.arange(n - na) / (d * SR)); return e
def db(x, level): return x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 10 ** (level / 20)
def noise(d): return rng.normal(0, 1, int(d * SR))


def reverb(x, size=0.6, mix=.25):
    n = int(size * SR)
    ir = rng.normal(0, 1, n) * np.exp(-np.arange(n) / (size * SR / 6))
    ir = lp(ir, 5000)
    wet = fftconvolve(x, ir)[:len(x)]
    wet = wet / (np.abs(wet).max() + 1e-9) * np.abs(x).max()
    return x * (1 - mix) + wet * mix


# ------------------------------------------------------------------ the library
def room(d):
    """Studio room tone: low air, HVAC hum, traffic through the window swelling now and then."""
    air = lp(noise(d), 260) * .6
    hum = .05 * np.sin(2 * np.pi * 60 * t_(d)) + .03 * np.sin(2 * np.pi * 120 * t_(d))
    tr = bp(noise(d), 80, 700) * (0.4 + 0.6 * np.clip(np.sin(2 * np.pi * t_(d) / 9.0 + 1) * np.sin(2 * np.pi * t_(d) / 3.7), 0, 1))
    return db(air + hum + tr * .8, -40)


def tape_hum(d):
    return db(hp(noise(d), 3000) * .5 + np.sin(2 * np.pi * 60 * t_(d)) * .3 + bp(noise(d), 100, 400) * .2, -38)


def step(vol=1.0):
    n = int(.18 * SR)
    x = bp(rng.normal(0, 1, n), 120, 2200) * env(n, .002, .025) + np.sin(2 * np.pi * 75 * t_(.18)) * env(n, .001, .04) * .8
    return db(x, -24) * vol


def steps(d, every=.5):
    out = np.zeros(int(d * SR) + SR)
    k = 0.05
    while k < d:
        s = step(.75 + .5 * rng.random()); i = int(k * SR); out[i:i + len(s)] += s
        k += every * (0.9 + 0.2 * rng.random())
    return out


def door(opening=True):
    d = 1.1
    click = hp(noise(.03), 2500) * env(int(.03 * SR), .001, .004)
    sweep = np.cumsum(np.linspace(260, 520, int(.7 * SR)) * (1 + .06 * rng.normal(0, 1, int(.7 * SR)).cumsum() / 300) / SR)
    creak = np.sin(2 * np.pi * sweep) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 23 * t_(.7)))) * env(int(.7 * SR), .1, .3)
    thud = np.sin(2 * np.pi * 70 * t_(.4)) * env(int(.4 * SR), .002, .08) + lp(noise(.4), 400) * env(int(.4 * SR), .002, .05)
    out = np.zeros(int(d * SR))
    out[:len(click)] += click * .8
    out[int(.05 * SR):int(.05 * SR) + len(creak)] += bp(creak, 200, 3000) * .35
    if not opening:
        out[int(.6 * SR):int(.6 * SR) + len(thud)] += thud
        out[int(.62 * SR):int(.62 * SR) + len(click)] += click
    return db(out, -26)


def box_thud():
    n = int(.5 * SR)
    return db(np.sin(2 * np.pi * 95 * t_(.5)) * env(n, .001, .07) + lp(noise(.5), 900) * env(n, .001, .03) * .7, -22)


def pen(d):
    x = bp(noise(d), 2000, 6000) * (0.3 + 0.7 * np.abs(np.sin(2 * np.pi * (14 + 6 * np.sin(t_(d) * 3)) * t_(d))))
    return db(x * env(len(x), .02, d), -36)


def boing():
    n = int(.9 * SR); t = t_(.9)
    f = 150 * (1 + .25 * np.exp(-t * 6)) * (1 + .03 * np.sin(2 * np.pi * 9 * t))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .22)
    metal = sum(np.sin(2 * np.pi * fr * t) * env(n, .001, .12) * a for fr, a in ((1310, .25), (2170, .15), (3400, .08)))
    thump = lp(noise(.9), 300) * env(n, .001, .05)
    return db(s + metal + thump * .8, -20)


def slurp(d=1.0):
    x = bp(noise(d), 700, 2600) * (np.abs(np.sin(2 * np.pi * (8 + 5 * rng.random()) * t_(d))) ** 3)
    return db(x * env(len(x), .05, d * .7), -30)


def vhs_in():
    out = np.concatenate([box_thud() * .5, np.zeros(int(.1 * SR))])
    whirr = lp(np.sign(np.sin(2 * np.pi * 48 * t_(1.2))) + .3 * noise(1.2), 900) * env(int(1.2 * SR), .15, .6)
    click = hp(noise(.02), 3000)
    return np.concatenate([out, db(whirr, -32), db(click, -26)])


def static(d=1.2):
    x = hp(noise(d), 300) * (0.6 + 0.4 * np.sin(2 * np.pi * 17 * t_(d)))
    whine = np.sin(2 * np.pi * np.cumsum(np.linspace(900, 4200, int(d * SR))) / SR) * .15
    e = np.minimum(1, np.minimum(t_(d) / .08, (d - t_(d)) / .25))
    return db((x + whine) * e, -18)


def unpause():
    whoosh = bp(noise(.7), 200, 4000) * np.linspace(0, 1, int(.7 * SR)) ** 2
    clunk = box_thud()
    out = np.zeros(int(1.0 * SR)); out[:len(whoosh)] += db(whoosh, -24)
    out[int(.65 * SR):int(.65 * SR) + len(clunk)] += clunk[:int(.35 * SR)]
    return out


def sting():
    t = t_(1.6)
    def note(f, d0):
        x = np.zeros(len(t)); k = t >= d0; tt = t[k] - d0
        x[k] = (np.sin(2 * np.pi * f * tt) + .3 * np.sin(4 * np.pi * f * tt) + .1 * np.sin(6 * np.pi * f * tt)) * np.exp(-tt * 3)
        return x
    return db(note(392, 0) + note(523.25, .22), -20)


def jingle(d):
    """Cheesy 1996 store-PA music: I-V-vi-IV, square pad, bass, drum machine, through a small speaker."""
    bpm = 104; beat = 60 / bpm
    chords = [(261.6, 329.6, 392.0), (196.0, 246.9, 293.7), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6)]
    out = np.zeros(int(d * SR))
    n_beats = int(d / beat)
    for b in range(n_beats):
        i0 = int(b * beat * SR); n = int(beat * SR)
        tt = np.arange(n) / SR
        ch = chords[(b // 4) % 4]
        pad = sum(np.sign(np.sin(2 * np.pi * f * tt)) * .12 for f in ch) * np.exp(-tt * 1.5)
        bass = np.sin(2 * np.pi * ch[0] / 2 * tt) * .5 * np.exp(-tt * 4)
        kick = np.sin(2 * np.pi * 60 * tt * (1 + np.exp(-tt * 30))) * np.exp(-tt * 14) * (b % 2 == 0)
        snare = rng.normal(0, 1, n) * np.exp(-tt * 18) * .5 * (b % 2 == 1)
        hat = hp(rng.normal(0, 1, n), 7000) * np.exp(-tt * 60) * .25
        mel = np.sin(2 * np.pi * ch[(b * 7) % 3] * 2 * tt) * np.exp(-tt * 5) * .25
        seg = pad + bass + kick + snare + hat + mel
        out[i0:i0 + n] += seg[:len(out) - i0]
    return db(reverb(bp(out, 300, 4200), .5, .3), -34)


def megaphone(x, sr):
    y = resample_poly(x, SR, sr) if sr != SR else x
    y = bp(y, 500, 3200, 6)
    y = np.tanh(y * 4) / 2.5
    return resample_poly(y, sr, SR) if sr != SR else y


def tv(x, sr):
    y = resample_poly(x, SR, sr) if sr != SR else x
    y = bp(y, 350, 3600, 4) + hp(rng.normal(0, 1, len(y)), 4000) * .004
    return resample_poly(y, sr, SR) if sr != SR else y


def loop(path, d, level):
    a, sr = sf.read(path, dtype="float32")
    if sr != SR:
        a = resample_poly(a, SR, sr)
    reps = int(np.ceil(d * SR / len(a))) + 1
    return db(np.tile(a, reps)[:int(d * SR)], level)


def cue(name, opts=None):
    """Return the sound for a shots.py ("sfx", name, opts) cue."""
    o = opts or {}
    d = o.get("dur", 1.0)
    f = {"door_open": lambda: door(True), "door_close": lambda: door(False), "box_thud": box_thud,
         "steps": lambda: steps(d), "pen": lambda: pen(d), "boing": boing, "slurp": lambda: slurp(1.2),
         "vhs_in": vhs_in, "static": lambda: static(1.2), "unpause": unpause, "sting": sting,
         "jingle": lambda: jingle(d), "crowd": lambda: loop(os.path.join(SFX, "walla.wav"), d, -27),
         "cheer": lambda: loop(os.path.join(SFX, "cheer.wav"), 3.0, -16) * env(int(3 * SR), .05, 1.4)}
    return f[name]() if name in f else np.zeros(1)


# ------------------------------------------------------------------ walla (needs Kokoro)
WALLA = ["Is this the place with the free hot dogs?", "My back has been killing me since March.",
         "Honey, look at this one, it's got the pillow top.", "I parked all the way over by the Blockbuster.",
         "Is that the guy from the commercial?", "They said there'd be a raffle.", "Oh that's nice, that's real nice.",
         "No, the queen size, the queen.", "Kevin, stop jumping on it.", "How much is the waterbed?",
         "I'm just here for the balloons honestly.", "My cousin bought one of these, he loves it.",
         "Do they deliver to Fairview?", "Excuse me, sorry, excuse me.", "Is the camera on? Should I wave?",
         "That's a lot of mattresses.", "You think they validate parking?", "I'll lie down, you lie down.",
         "Wait, which one is Ron?", "This is the most people I've ever seen in here."]
CHEER = ["Yeah!", "Woo!", "Let's go!", "Ron!", "Covered!", "Woooo!", "Yes!", "Haha, yeah!", "Ayy!"]


def build_walla():
    from kokoro_onnx import Kokoro
    k = os.environ["KOKORO_DIR"]
    tts = Kokoro(os.path.join(k, "kokoro-v1.0.onnx"), os.path.join(k, "voices-v1.0.bin"))
    voices = ["af_heart", "af_bella", "af_nicole", "af_sarah", "am_adam", "am_eric", "am_liam", "am_michael",
              "bf_emma", "bf_isabella", "bm_george", "am_puck", "af_river", "am_fenrir", "af_jessica", "am_echo"]
    os.makedirs(SFX, exist_ok=True)
    def mixdown(lines, d, density, speed_rng):
        out = np.zeros(int(d * SR) + 4 * SR)
        for i in range(density):
            v = voices[i % len(voices)]
            a, sr = tts.create(lines[rng.integers(len(lines))], voice=v, speed=float(rng.uniform(*speed_rng)), lang="en-us")
            a = resample_poly(a, SR, sr) * rng.uniform(.25, 1.0)
            st = int(rng.uniform(0, d) * SR)
            out[st:st + len(a)] += a[:len(out) - st]
        return out[:int(d * SR)]
    walla = mixdown(WALLA, 30, 70, (.9, 1.15))
    walla = reverb(lp(walla, 3500), .7, .45)
    fade = int(.5 * SR); walla[:fade] *= np.linspace(0, 1, fade); walla[-fade:] *= np.linspace(1, 0, fade)
    sf.write(os.path.join(SFX, "walla.wav"), (walla / np.abs(walla).max() * .8).astype(np.float32), SR)
    cheer = mixdown(CHEER, 3.0, 45, (1.0, 1.3))
    claps = np.zeros(int(3 * SR))
    for _ in range(260):
        i = int(rng.uniform(0, 2.6) * SR); c = hp(rng.normal(0, 1, int(.02 * SR)), 1200) * env(int(.02 * SR), .001, .004)
        claps[i:i + len(c)] += c * rng.uniform(.3, 1)
    cheer = reverb(cheer + claps * .6, .8, .4)
    sf.write(os.path.join(SFX, "cheer.wav"), (cheer / np.abs(cheer).max() * .8).astype(np.float32), SR)
    print("walla + cheer written")


if __name__ == "__main__":
    if "--walla" in sys.argv:
        build_walla()
