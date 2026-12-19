#!/usr/bin/env python3
"""
Assemble Ep02: kit2 frames (on twos) + 2D inserts + the 1996 VHS look + subtitles + the mix.
    python assemble.py FRAMES_DIR [OUT.mp4]
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
FR = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(EP, "rough3d.mp4")
T = json.load(open(os.path.join(EP, "timing.json")))
sys.path.insert(0, EP)
from shots import NAMES                                 # noqa: E402
FPS, W, H = T["fps"], 1280, 720
INTER = "/usr/share/fonts/opentype/inter/"
f_sub = ImageFont.truetype(INTER + "InterDisplay-SemiBold.otf", 30)
f_who = ImageFont.truetype(INTER + "Inter-Medium.otf", 20)
f_title = ImageFont.truetype(INTER + "InterDisplay-Bold.otf", 84)
f_small = ImageFont.truetype(INTER + "InterDisplay-Medium.otf", 30)
f_osd = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 34) if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf") else f_small
f_hand = ImageFont.truetype(INTER + "InterDisplay-Black.otf", 64)
f_site = ImageFont.truetype(INTER + "InterDisplay-Black.otf", 64)
f_site2 = ImageFont.truetype(INTER + "InterDisplay-Bold.otf", 40)
COL = {"K": (232, 140, 72), "W": (120, 176, 232)}
FROZEN = {"29", "30", "31", "32"}
rng = np.random.default_rng(3)


def vhs(img, n, paused=False, osd=True):
    a = np.asarray(img).astype(np.float32)
    # soft, smeared chroma: shift red right, blue left, blur colour more than brightness
    y = a.mean(-1, keepdims=True)
    c = a - y
    c = np.roll(c, 3, axis=1) * [1.25, 1.1, 1.2]
    a = y * .96 + np.asarray(Image.fromarray(np.clip(c + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32) - 128
    a = (a - 128) * 1.08 + 128 + 6
    a[::2] *= .93                                                 # scanlines
    # tracking band that crawls up the frame
    band = int((H - (n * 7) % (H + 80)))
    for yy in range(max(0, band), min(H, band + 18)):
        a[yy] = np.roll(a[yy], int(rng.integers(-14, 14)), axis=0) * 1.08 + rng.normal(0, 18, (W, 3))
    if paused:                                                    # paused tape: jittery noise lines
        for _ in range(3):
            yy = int(rng.integers(0, H)); a[yy:yy + 3] += rng.normal(0, 60, (min(3, H - yy), W, 3))
        a += rng.normal(0, 6, a.shape)
    else:
        a += rng.normal(0, 4, a.shape)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if osd:
        d = ImageDraw.Draw(out)
        tag = "II PAUSE" if paused else "PLAY ▶"
        if not paused or (n // 12) % 2 == 0:
            d.text((60, 46), tag, font=f_osd, fill=(240, 240, 240))
        d.text((W - 60, H - 70), "JUN 08 1996", font=f_osd, fill=(240, 240, 240), anchor="ra")
        d.text((W - 60, H - 112), "2:14 PM", font=f_osd, fill=(240, 240, 240), anchor="ra")
    return out


def still(name):
    p = os.path.join(FR, name + ".png")
    return Image.open(p).convert("RGB") if os.path.exists(p) else Image.new("RGB", (1280, 960), (90, 120, 120))


def card(title, sub):
    img = Image.new("RGB", (W, H), (24, 22, 22)); d = ImageDraw.Draw(img)
    d.text((W // 2, H // 2 - 50), title, font=f_title, fill=(246, 240, 226), anchor="mm")
    d.text((W // 2, H // 2 + 40), sub, font=f_small, fill=(200, 190, 170), anchor="mm")
    return img


def tape_label(t):
    img = Image.new("RGB", (W, H), (150, 112, 80)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([170, 150, W - 170, H - 150], 20, fill=(26, 26, 28))
    d.rectangle([260, 230, W - 260, H - 230], fill=(246, 242, 230))
    d.text((W // 2, 300), "RON'S GRAND OPENING '96", font=f_hand, fill=(30, 40, 120), anchor="mm")
    d.text((W // 2, 400), "DO NOT TAPE OVER", font=f_hand, fill=(190, 30, 30), anchor="mm")
    for i in range(3):
        k = min(1, max(0, t * 3 - i * .4))
        if k > 0:
            d.line([(370, 446 + i * 14), (370 + (W - 740) * k, 446 + i * 14 - 6 + i * 3)], fill=(190, 30, 30), width=7)
    return img


def crt(inner, t, zoom=1.0):
    """A 90s TV in the studio showing `inner`."""
    img = Image.new("RGB", (W, H), (70, 54, 42)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([140, 40, W - 140, H - 40], 40, fill=(36, 36, 40))
    sw, sh = W - 400, H - 200
    inn = inner.resize((int(sw * zoom), int(sh * zoom)))
    inn = inn.crop(((inn.width - sw) // 2, (inn.height - sh) // 2, (inn.width - sw) // 2 + sw, (inn.height - sh) // 2 + sh))
    mask = Image.new("L", (sw, sh), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw, sh], 50, fill=255)
    img.paste(inn, (200, 100), mask)
    glare = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glare).ellipse([260, 110, 700, 300], fill=(255, 255, 255, 22))
    return Image.alpha_composite(img.convert("RGBA"), glare).convert("RGB")


def remote(t, n):
    frame = vhs(still("paused").resize((W, H)), n, paused=True)
    img = crt(frame, t, 1.0 + .02 * (t > .8))
    d = ImageDraw.Draw(img)
    press = .3 < t < .45 or .8 < t < 1.0
    y0 = H - 160 + (10 if press else 0)
    d.rounded_rectangle([W // 2 - 70, y0, W // 2 + 70, H + 60], 22, fill=(40, 40, 44))
    d.ellipse([W // 2 - 22, y0 + 30, W // 2 + 22, y0 + 74], fill=(220, 60, 60) if press else (150, 40, 40))
    d.ellipse([W // 2 - 110, y0 + 40, W // 2 - 10, y0 + 200], fill=(150, 98, 66))       # thumb
    if t > .8:
        img = img.transform(img.size, Image.AFFINE, (1, 0, rng.normal(0, 4), 0, 1, rng.normal(0, 3)))
    return img


def static(t, n, inward=True):
    a = rng.integers(0, 255, (H // 3, W // 3), dtype=np.uint8)
    img = Image.fromarray(a).resize((W, H), Image.NEAREST).convert("RGB")
    arr = np.asarray(img).astype(np.float32)
    bar = int((n * 23) % H); arr[bar:bar + 60] *= 1.5
    tint = np.array([1.0, .95, 1.1])
    return Image.fromarray(np.clip(arr * tint, 0, 255).astype(np.uint8))


def website(t):
    img = Image.new("RGB", (W, H), (30, 30, 34)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([60, 40, W - 60, H - 40], 14, fill=(250, 246, 238))
    d.rectangle([60, 40, W - 60, 84], fill=(226, 220, 210))
    for i, c in enumerate([(236, 100, 90), (240, 190, 70), (100, 190, 110)]):
        d.ellipse([84 + i * 26, 54, 100 + i * 26, 70], fill=c)
    d.rounded_rectangle([200, 52, W - 200, 74], 10, fill=(246, 242, 234))
    d.text((W // 2, 63), "ronsmattresskingdom.com", font=f_who, fill=(120, 110, 100), anchor="mm")
    d.text((W // 2, 230), "RON'S MATTRESS KINGDOM", font=f_site, fill=(30, 60, 160), anchor="mm")
    k = min(1, t / 1.0)
    msg = "Lie down for free."
    d.text((W // 2, 330), msg[:int(len(msg) * k)], font=f_site, fill=(30, 26, 24), anchor="mm")
    if t > 1.1:
        d.text((W // 2, 420), "4410 Ferris Ave  ·  open 9 to 7", font=f_site2, fill=(90, 80, 70), anchor="mm")
    if t > 1.8:
        d.text((W // 2, 560), "(covered)", font=f_who, fill=(170, 160, 150), anchor="mm")
    d.text((W - 110, H - 70), "made by Pause", font=f_who, fill=(170, 160, 150), anchor="rm")
    return img


def pause_card(t):
    img = Image.new("RGB", (W, H), (24, 22, 22)); d = ImageDraw.Draw(img)
    s = 70 * min(1, t * 4)
    for x in (-1, 1):
        d.rounded_rectangle([W / 2 + x * 45 - 22, H / 2 - 40 - s, W / 2 + x * 45 + 22, H / 2 - 40 + s], 10, fill=(192, 108, 58))
    if t > .4:
        d.text((W // 2, H // 2 + 90), "PAUSED", font=f_title, fill=(246, 240, 226), anchor="mm")
    if t > .9:
        d.text((W // 2, H // 2 + 160), "websites that say the thing.", font=f_small, fill=(200, 190, 170), anchor="mm")
    return img


def insert(sid, t, dur, n):
    if sid == "11": return card("GRAND OPENING", "PAUSE  ·  episode 2")
    if sid == "18": return tape_label(t)
    if sid == "26": return remote(t, n)
    if sid in ("28", "45"): return static(t, n)
    if sid == "46":
        return crt(vhs(still("commercial").resize((W, H)), n), t, 1.0 + .03 * t / dur)
    if sid == "54": return website(t)
    if sid == "58": return pause_card(t)
    return card(sid, "")


def subtitle(img, ln):
    d = ImageDraw.Draw(img, "RGBA")
    txt, who = ln["text"], NAMES[ln["who"]]
    rows, cur = [], ""
    for wd in txt.split():
        if d.textlength(cur + " " + wd, font=f_sub) > W - 220:
            rows.append(cur); cur = wd
        else:
            cur = (cur + " " + wd).strip()
    rows.append(cur)
    bw = max(max(d.textlength(r, font=f_sub) for r in rows), d.textlength(who, font=f_who)) + 40
    bh = 34 + 38 * len(rows); x0, y0 = (W - bw) / 2, H - 40 - bh
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 10, fill=(16, 14, 14, 170))
    d.text((x0 + 20, y0 + 8), who, font=f_who, fill=COL.get(ln["who"], (214, 206, 190)))
    for i, r in enumerate(rows):
        d.text((x0 + 20, y0 + 32 + i * 38), r, font=f_sub, fill=(250, 246, 238))


def main():
    total = T["total"]; nf = math.ceil(total * FPS)
    wav = os.path.join(EP, "voice", "_mix.wav")
    ff = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-crf", "28", "-tune", "grain", "-preset", "medium",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    shots = T["shots"]; si = 0; last = None
    unpause_t = next((l["start"] for l in T["lines"] if l["shot"] == "33"), None)
    for n in range(nf):
        t = n / FPS
        while si < len(shots) - 1 and t >= shots[si]["end"]:
            si += 1
        sh = shots[si]; lt, dur = t - sh["start"], sh["end"] - sh["start"]
        if sh["scene"] == "insert":
            img = insert(sh["id"], lt, dur, n)
        else:
            f, p = n, None
            while f >= 0 and p is None:
                c = os.path.join(FR, f"f{f:05d}.png"); p = c if os.path.exists(c) else None; f -= 1
            img = Image.open(p).convert("RGB").resize((W, H)) if p else (last or Image.new("RGB", (W, H)))
            if sh["scene"] == "1996":
                paused = sh["id"] in FROZEN or (sh["id"] == "33" and lt < dur * .45)
                img = vhs(img, n, paused=paused)
        last = img
        out = img.copy()
        for ln in T["lines"]:
            if ln["start"] <= t <= ln["end"] + .2:
                subtitle(out, ln); break
        ff.stdin.write(out.tobytes())
    ff.stdin.close(); ff.wait()
    print("wrote", OUT, f"{total:.1f}s")


if __name__ == "__main__":
    main()
