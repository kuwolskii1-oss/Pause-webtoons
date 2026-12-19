#!/usr/bin/env python3
"""
Assemble the 3D rough: 3D frames (rendered on twos) + 2D inserts + 1974 sepia + subtitles + voices.

    python assemble3d.py FRAMES_DIR [OUT.mp4]

FRAMES_DIR holds scene3d.py's f#####.png frames and its photo_*.png stills.
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
FR = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(EP, "rough3d.mp4")
T = json.load(open(os.path.join(EP, "timing.json")))
FPS, W, H = T["fps"], 1280, 720
INTER = "/usr/share/fonts/opentype/inter/"
f_sub = ImageFont.truetype(INTER + "InterDisplay-SemiBold.otf", 30)
f_title = ImageFont.truetype(INTER + "InterDisplay-Bold.otf", 84)
f_small = ImageFont.truetype(INTER + "InterDisplay-Medium.otf", 30)
f_marker = ImageFont.truetype(INTER + "InterDisplay-Black.otf", 120)
f_site = ImageFont.truetype(INTER + "InterDisplay-Bold.otf", 46)
f_nav = ImageFont.truetype(INTER + "Inter-Medium.otf", 20)
NAMES = {"K": "KOLURIN", "W": "KUWOLSKII", "O": "MR. ODEH", "B": "BARBER", "M": "DENNIS"}
COL = {"K": (232, 140, 72), "W": (120, 176, 232), "O": (214, 206, 190), "B": (214, 206, 190), "M": (214, 206, 190)}
DESK = (150, 112, 80)


def sepia(img, grain=8, seed=0):
    g = ImageOps.grayscale(img)
    tone = ImageOps.colorize(g, (58, 38, 22), (242, 216, 170))
    a = np.array(tone).astype(np.int16)
    a += np.random.default_rng(seed).normal(0, grain, (a.shape[0], a.shape[1], 1)).astype(np.int16)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def still(name):
    p = os.path.join(FR, name + ".png")
    return Image.open(p).convert("RGB") if os.path.exists(p) else Image.new("RGB", (1600, 1200), (120, 100, 80))


PHOTO = {k: sepia(still("photo_" + k).crop((150, 150, 1450, 1080)), 6, 7) for k in ("before", "after", "wedding")}


def wood_bg():
    a = np.zeros((H, W, 3), np.int16) + np.array(DESK, np.int16)
    a += (np.sin(np.linspace(0, 40, W))[None, :, None] * 6).astype(np.int16)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def photo_on_desk(key, t, bag=True, angle=-3, scale=0.5, mark=0.0, finger=0.0, wash=0.0, crop=None):
    bg = wood_bg()
    ph = PHOTO[key]
    if crop:
        ph = ph.crop(crop)
    pw = int(W * scale + t * 8)
    ph = ph.resize((pw, int(pw * ph.height / ph.width)))
    border = Image.new("RGB", (ph.width + 36, ph.height + 36), (246, 240, 226))
    border.paste(ph, (18, 18))
    d = ImageDraw.Draw(border)
    if mark > 0:                                   # the pause mark, drawn with a marker
        cx, cy, s = border.width // 2, border.height // 2, border.height // 6
        k = min(1, mark * 3)
        d.rectangle([cx - s * 0.55, cy - s, cx - s * 0.2, cy - s + 2 * s * k], fill=(20, 18, 18))
        if mark > 0.33:
            k = min(1, (mark - 0.33) * 3)
            d.rectangle([cx + s * 0.2, cy - s, cx + s * 0.55, cy - s + 2 * s * k], fill=(20, 18, 18))
        if mark > 0.66:
            k = min(1, (mark - 0.66) * 3)
            d.rectangle([cx - s * 0.8, cy + s * 1.25, cx - s * 0.8 + 1.6 * s * k, cy + s * 1.38], fill=(20, 18, 18))
    if bag:                                        # the ziplock
        ov = Image.new("RGBA", border.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rectangle([0, 0, border.width - 1, border.height - 1], fill=(220, 235, 245, 40), outline=(255, 255, 255, 140), width=6)
        od.rectangle([0, 10, border.width, 26], fill=(200, 60, 60, 120))
        od.line([(30, 60), (border.width * 0.6, 40)], fill=(255, 255, 255, 90), width=14)
        border = Image.alpha_composite(border.convert("RGBA"), ov).convert("RGB")
    rot = border.rotate(angle, expand=True, resample=Image.BICUBIC, fillcolor=DESK)
    sh = Image.new("RGBA", rot.size, (0, 0, 0, 0))
    bg.paste(rot, ((W - rot.width) // 2, (H - rot.height) // 2))
    if finger > 0:
        d2 = ImageDraw.Draw(bg)
        r = 70
        cx, cy = W // 2 + 30, H // 2 + int(260 * (1 - finger))
        d2.ellipse([cx - r, cy - r * 1.3, cx + r, cy + r * 1.3], fill=(150, 98, 66), outline=(60, 40, 30), width=4)
    if wash > 0:
        glow = Image.new("RGB", (W, H), (242, 214, 168))
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).ellipse([W / 2 - wash * 1600, H / 2 - wash * 1600, W / 2 + wash * 1600, H / 2 + wash * 1600], fill=255)
        bg = Image.composite(glow, bg, mask.filter(ImageFilter.GaussianBlur(40)))
    return bg


def card(lines, bg=(24, 22, 22), fg=(246, 240, 226), sub=None):
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    y = H // 2 - 60
    d.text((W // 2, y), lines, font=f_title, fill=fg, anchor="mm")
    if sub:
        d.text((W // 2, y + 90), sub, font=f_small, fill=(200, 190, 170), anchor="mm")
    return img


def pause_card(t):
    img = Image.new("RGB", (W, H), (24, 22, 22))
    d = ImageDraw.Draw(img)
    s = 70 * min(1, t * 4)
    for x in (-1, 1):
        d.rounded_rectangle([W / 2 + x * 45 - 22, H / 2 - 40 - s, W / 2 + x * 45 + 22, H / 2 - 40 + s], 10, fill=(192, 108, 58))
    if t > 0.4:
        d.text((W // 2, H // 2 + 90), "PAUSED", font=f_title, fill=(246, 240, 226), anchor="mm")
    if t > 0.9:
        d.text((W // 2, H // 2 + 160), "websites that feel like the place.", font=f_small, fill=(200, 190, 170), anchor="mm")
    return img


def lunch_lid():
    img = Image.new("RGB", (W, H), (180, 140, 100))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([140, 110, W - 140, H - 110], 40, fill=(236, 236, 230), outline=(60, 60, 64), width=6)
    txt = Image.new("RGBA", (900, 220), (0, 0, 0, 0))
    ImageDraw.Draw(txt).text((450, 110), "KOLURIN", font=f_marker, fill=(30, 26, 26), anchor="mm")
    txt = txt.rotate(-4, expand=True, resample=Image.BICUBIC)
    img.paste(txt, ((W - txt.width) // 2, (H - txt.height) // 2 - 20), txt)
    for i, dy in enumerate((90, 110)):
        d.line([(330, H // 2 + dy), (W - 320, H // 2 + dy - 14 + i * 4)], fill=(30, 26, 26), width=8)
    return img


def website(t):
    img = Image.new("RGB", (W, H), (30, 30, 34))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([60, 40, W - 60, H - 40], 14, fill=(250, 246, 238))
    d.rectangle([60, 40, W - 60, 84], fill=(226, 220, 210))
    for i, c in enumerate([(236, 100, 90), (240, 190, 70), (100, 190, 110)]):
        d.ellipse([84 + i * 26, 54, 100 + i * 26, 70], fill=c)
    d.rounded_rectangle([200, 52, W - 200, 74], 10, fill=(246, 242, 234))
    d.text((W // 2, 63), "odehbarber.com", font=f_nav, fill=(120, 110, 100), anchor="mm")
    hero = PHOTO["wedding"].resize((W - 160, int((W - 160) * 0.75)))
    hero = hero.crop((0, 60, hero.width, 60 + 390))
    img.paste(hero, (80, 100))
    d.rectangle([80, 100 + 290, W - 80, 100 + 390], fill=(30, 24, 20))
    k = min(1, t / 1.2)
    msg = "Odeh's. Since 1974. Everyone welcome. Even Dennis."
    d.text((110, 100 + 340), msg[:int(len(msg) * k)], font=f_site, fill=(246, 236, 214), anchor="lm")
    for i, nav in enumerate(["Walk-ins", "Hours", "Find us"]):
        d.text((110 + i * 150, 530), nav, font=f_nav, fill=(80, 70, 60), anchor="lm")
    d.text((W - 110, H - 70), "made by Pause", font=f_nav, fill=(170, 160, 150), anchor="rm")
    return img


def insert(sid, t, dur):
    if sid == "04":
        return lunch_lid()
    if sid == "12":
        return card("THE GOOD CHAIR", sub="PAUSE  ·  episode 1")
    if sid == "17":
        return photo_on_desk("before", t)
    if sid == "27":
        return photo_on_desk("before", t, bag=False, mark=min(1, t / (dur * 0.8)))
    if sid == "29":
        k = t / dur
        return photo_on_desk("before", t, bag=False, mark=1, finger=min(1, k * 2.5), wash=max(0, (k - 0.45) * 2))
    if sid == "41":
        return Image.new("RGB", (W, H), (255, 252, 244))
    if sid == "42":
        return photo_on_desk("after", t, bag=False, angle=2, scale=0.62, mark=1)
    if sid == "51":
        return website(t)
    if sid == "55":
        ph = PHOTO["after"]
        return photo_on_desk("after", t, bag=False, angle=0, scale=1.25, crop=(0, ph.height // 4, ph.width // 2, ph.height * 3 // 4))
    if sid == "58":
        return pause_card(t)
    return card(sid)


def subtitle(img, ln):
    d = ImageDraw.Draw(img, "RGBA")
    txt = ln["text"]
    who = NAMES[ln["who"]]
    w = max(d.textlength(txt, font=f_sub), d.textlength(who, font=f_nav)) + 40
    if w > W - 120:
        words, rows, cur = txt.split(), [], ""
        for wd in words:
            if d.textlength(cur + " " + wd, font=f_sub) > W - 200:
                rows.append(cur); cur = wd
            else:
                cur = (cur + " " + wd).strip()
        rows.append(cur)
    else:
        rows = [txt]
    bw = max(d.textlength(r, font=f_sub) for r in rows) + 40
    bh = 34 + 38 * len(rows)
    x0, y0 = (W - bw) / 2, H - 40 - bh
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 10, fill=(16, 14, 14, 170))
    d.text((x0 + 20, y0 + 8), who, font=f_nav, fill=COL[ln["who"]])
    for i, r in enumerate(rows):
        d.text((x0 + 20, y0 + 32 + i * 38), r, font=f_sub, fill=(250, 246, 238))


def main():
    total = T["total"]
    nf = math.ceil(total * FPS)
    wav = os.path.join(EP, "voice", "_mix.wav")
    ff = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-crf", "24", "-preset", "medium",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT],
                          stdin=subprocess.PIPE)
    shots = T["shots"]
    last = None
    si = 0
    for n in range(nf):
        t = n / FPS
        while si < len(shots) - 1 and t >= shots[si]["end"]:
            si += 1
        sh = shots[si]
        lt, dur = t - sh["start"], sh["end"] - sh["start"]
        if sh["scene"] == "insert":
            img = insert(sh["id"], lt, dur)
        else:
            f = n
            p = None
            while f >= 0 and p is None:
                c = os.path.join(FR, f"f{f:05d}.png")
                p = c if os.path.exists(c) else None
                f -= 1
            img = Image.open(p).convert("RGB").resize((W, H)) if p else (last or Image.new("RGB", (W, H)))
            if sh["scene"] == "1974":
                img = sepia(img, 7, n // 2)
                if sh["id"] == "30" and lt < 0.5:                       # out of the warm wash
                    img = Image.blend(Image.new("RGB", (W, H), (242, 214, 168)), img, lt / 0.5)
            if sh["id"] == "43" and lt < 0.4:                           # out of the flash
                img = Image.blend(Image.new("RGB", (W, H), (255, 252, 244)), img, lt / 0.4)
        last = img
        out = img.copy()
        for ln in T["lines"]:
            if ln["start"] <= t <= ln["end"] + 0.25:
                subtitle(out, ln)
                break
        ff.stdin.write(out.tobytes())
    ff.stdin.close()
    ff.wait()
    print("wrote", OUT, f"{total:.1f}s")


if __name__ == "__main__":
    main()
