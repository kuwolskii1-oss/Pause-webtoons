#!/usr/bin/env python3
"""
Ep02 "Grand Opening" on kit2. Stages every shot from shots.py + timing.json and renders frames
on twos for assemble.py.     python episode.py OUT_DIR [first last] [--probe] [--stills]
"""
import json, math, os, sys, time
import numpy as np
import cv2 as cv

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(EP, "..", "..", "kit2"))
sys.path.insert(0, HERE)
import codexlib as L                                   # noqa: E402
import render as RR                                    # noqa: E402
import sets                                            # noqa: E402
import store as SD                                     # noqa: E402
from actor import make_cast, Actor, drawn_face, Spring  # noqa: E402
from codexlib import arr                               # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith("--")]
OUT = args[0] if args else "/tmp/ep2frames"
os.makedirs(OUT, exist_ok=True)
T = json.load(open(os.environ.get("TIMING", os.path.join(EP, "timing.json"))))
FPS = T["fps"]
W_, H_ = 1280, 720
X = SD.STORE_X
R = math.radians

# ------------------------------------------------------------------ cast
base = make_cast()
K, W = base["K"], base["W"]
def extra(name, seed, shirt, pants, skin=(238, 222, 200), hair=(80, 64, 50), **kw):
    ex = kw.pop("extras", ("full_hair",))
    a = Actor(name, "G", shirt=shirt, pants=pants, skin=skin, face=drawn_face(seed, **kw), extras=ex)
    a.hair_color = hair
    return a

Ron = extra("Ron", 31, (236, 232, 222), (90, 86, 84), hair=(200, 196, 190), age=53, smile=.1, brows=1.0,
            extras=("tie",))
YRon = extra("YoungRon", 33, (240, 236, 226), (70, 70, 90), hair=(70, 54, 40), age=25, wrinkles=0, moustache=True,
             brows=1.0, smile=.6, extras=("tie", "full_hair"))
Kid = extra("Kid", 41, (230, 120, 160), (70, 90, 150), hair=(60, 40, 30), age=8, wrinkles=0, smile=-.4, brows=.6)
Kid.scale = .55
Dir = extra("Director", 43, (60, 70, 90), (40, 40, 46), age=45, brows=1.3, glasses=True, extras=("cap", "glasses", "full_hair"))
Dir.cap_color = (200, 40, 40)
Dale = extra("Dale", 45, (110, 120, 96), (70, 66, 60), hair=(120, 90, 60), age=40, moustache=True, brows=.7, extras=("headphones", "full_hair"))
Del = extra("Delivery", 47, (120, 86, 50), (100, 76, 46), age=30, wrinkles=0, brows=1.1, extras=("cap",))
Del.cap_color = (110, 80, 46)
CAST = {"K": K, "W": W, "R": Ron, "Y": YRon, "C": Kid, "D": Dir, "G": Dale, "V": Del}
CROWD = []
cols = [((30, 160, 160), (60, 60, 90)), ((150, 60, 160), (40, 40, 60)), ((230, 200, 60), (70, 80, 110)), ((220, 80, 60), (60, 60, 64)),
        ((90, 170, 90), (120, 100, 80)), ((240, 240, 236), (60, 80, 140))]
for i, (sh, pa) in enumerate(cols):
    CROWD.append(extra(f"Crowd{i}", 60 + i, sh, pa, age=[30, 45, 60, 22, 35, 50][i], wrinkles=i % 2, brows=.8 + .1 * i,
                       glasses=i == 2, moustache=i == 4, hair=[(60, 40, 30), (200, 180, 120), (220, 220, 220), (30, 24, 20), (120, 80, 50), (90, 60, 40)][i],
                       extras=("full_hair", "glasses") if i == 2 else ("full_hair",)))
CROWD_SPOTS = [(X - 3.0, 3.4), (X - 2.3, 3.9), (X - .7, 4.4), (X + .9, 4.3), (X + 2.6, 3.9), (X + 3.4, 3.2)]
for i, c in enumerate(CROWD):
    CAST[f"X{i}"] = c

# ------------------------------------------------------------------ static sets
L.begin(); sets.studio(); STUDIO_GEO = list(L.GEO)
L.begin(); SD.store(); STORE_GEO = list(L.GEO)

GOOD = (-1.1, 1.6); WCH = (0.6, 1.7)
DOOR_IN = (-3.8, -0.75)
K_STAND = (-1.9, 0.9)
FLOOR_W = (-0.2, 0.75)        # Kuwolskii face-down, head toward -x
FLOOR_R = (-0.2, 0.0)
RON_AT = (-1.15, -0.3)
DESK_DROP = (-1.6, 2.1)
SEAT = .53
TV_AT = (1.9, 2.6)

st = {}


def reset_frame():
    for c in CAST.values():
        c.reset(); c.visible = False
    st.clear()
    st.update(look={}, chew={}, frozen=False, cam=None, focus=None, scene="studio", door=0.0, props=[], holds={})


# ------------------------------------------------------------------ helpers (same grammar as ep01)
HANDS = {
    "side": {}, "pockets": {-1: ("local", arr(-.2, .06, -.07), 0, 0), 1: ("local", arr(.2, .06, -.07), 0, 0)},
    "lap": {-1: ("local", arr(-.17, .05, -.3), 0, 0), 1: ("local", arr(.17, .05, -.3), 0, 0)},
    "hold": {-1: ("local", arr(-.13, .28, -.36), .3, 0), 1: ("local", arr(.13, .28, -.36), .3, 0)},
    "fingergun": {1: ("local", arr(.14, .42, -.52), .7, 1), -1: ("local", arr(-.2, .06, -.07), 0, 0)},
    "poke": {1: ("local", arr(.12, .62, -.55), .7, 1)},
    "up": {-1: ("local", arr(-.3, 1.05, -.1), .6, 0), 1: ("local", arr(.3, 1.05, -.1), .6, 0)},
    "sign": {1: ("local", arr(.12, .2, -.45), .8, 1), -1: ("local", arr(-.13, .28, -.4), .2, 0)},
    "megaphone": {1: ("local", arr(.08, .66, -.32), .5, 0), -1: ("local", arr(-.2, .06, -.07), 0, 0)},
    "point": {1: ("local", arr(.25, .55, -.55), .8, 1), -1: ("local", arr(-.08, .66, -.32), .5, 0)},
    "boom": {-1: ("local", arr(-.12, .72, -.2), .4, 0), 1: ("local", arr(.08, .95, -.15), .4, 0)},
    "juice": {1: ("local", arr(.06, .66, -.2), .5, 0), -1: ("local", arr(-.17, .05, -.15), 0, 0)},
    "flail": {-1: ("local", arr(-.45, .75, -.2), .4, 0), 1: ("local", arr(.45, .85, -.1), .4, 0)},
}


def set_hands(c, k):
    c.hands = dict(HANDS[k]) if isinstance(k, str) else dict(k)


def stand(c, x, z, at=None, facing=None, hands="side"):
    c.visible = True; c.place(x, z, facing=facing, at=at); set_hands(c, hands)


def seat(c, x, z, facing_deg, top, hands="lap"):
    c.visible = True; c.place(x, z, facing=R(facing_deg)); c.sit_on(top)
    c.feet = [tuple(c.to_world(arr(s * .14, 0, -.5))[[0, 2]]) for s in (-1, 1)]
    set_hands(c, hands)


def ease(t, t0, t1):
    k = min(1, max(0, (t - t0) / max(1e-3, t1 - t0))); return k * k * (3 - 2 * k)


def walk(c, a, b, t, t0, t1, hands="side", step=.34, hop_at=None):
    c.visible = True
    k = ease(t, t0, t1)
    a, b = np.array(a, float), np.array(b, float)
    L_ = np.linalg.norm(b - a)
    pos = a + (b - a) * k; d = L_ * k
    dirn = (b - a) / max(L_, 1e-6)
    c.place(pos[0], pos[1], at=tuple(b + dirn * .01))
    side_v = np.array([-dirn[1], dirn[0]])
    moving = 0 < k < 1
    feet = []
    for s in (-1, 1):
        o = 0 if s < 0 else step
        u = (d + o) / (2 * step); n = math.floor(u); f = u - n
        q = n * 2 * step - o + step * .5; lift = 0.0; qq = q
        if f >= .5 and moving:
            sk = (f - .5) * 2; qq = q + 2 * step * (sk * sk * (3 - 2 * sk)); lift = math.sin(math.pi * sk) * .09
        fp = a + dirn * qq - side_v * .13 * s
        feet.append((fp[0], fp[1], lift))
    if moving:
        c.feet = feet
        c.hip = .935 - .025 * abs(math.cos(d / step * math.pi))
        ph = d / step * math.pi; sw = .12 * math.sin(ph)
        if hands == "side":
            c.hands = {-1: ("local", arr(-.27, -.02, -sw), 0, 0), 1: ("local", arr(.27, -.02, sw), 0, 0)}
        else:
            set_hands(c, hands)
        if hop_at is not None:                    # step over someone lying on the floor
            hp = np.array(hop_at); dd = np.linalg.norm(pos - hp)
            lift = max(0, .5 - dd) * .5
            c.pos[1] = lift
            c.feet = [(f0, f1, f2 + lift * 1.4) for f0, f1, f2 in feet]
    else:
        c.feet = None; set_hands(c, hands)
    return k


def look(c, tgt): st["look"][c.name] = tgt


def cam(eye, target, mm=35, focus=None):
    st["cam"] = RR.Camera(eye, target, mm, W_, H_)
    st["focus"] = focus if focus else float(np.linalg.norm(np.array(target) - np.array(eye)))


def frame_char(c, kind, toward=None, side=1, dz=0.0):
    h = c.head_world()
    if toward is not None:
        tv = toward.head_world() - h; tv[1] = 0
    else:
        a = c.face_dir; tv = arr(math.sin(a), 0, -math.cos(a))
    d = tv / max(np.linalg.norm(tv), 1e-6)
    perp = arr(-d[2], 0, d[0]) * side
    dist, mm, aimdz = {"CU": (1.25, 50, -.06), "MCU": (1.75, 45, -.16), "MS": (2.7, 38, -.42)}[kind]
    dist *= c.scale / .9
    eye = h + d * dist + perp * dist * .33 + arr(0, .03 + dz, 0)
    cam(eye, h + arr(0, aimdz * c.scale / .9, 0), mm, dist)


def face_cam(c, dist=2.2, side=.35, dy=-.05, mm=40, aim=-.3):
    """Camera in front of a character's face (along where the body faces), slightly off-axis."""
    h = c.head_world(); a = c.face_dir + c.head[0] * .7
    f = arr(math.sin(a), 0, -math.cos(a)); perp = arr(-f[2], 0, f[0])
    cam(h + f * dist + perp * side * dist + arr(0, dy, 0), h + arr(0, aim * c.scale / .9, 0), mm, dist)


def two_shot(a, b, back=3.0, mm=35, side=1):
    ha, hb = a.head_world(), b.head_world()
    mid = (ha + hb) / 2; ab = hb - ha; ab[1] = 0
    n = arr(-ab[2], 0, ab[0]); n /= max(np.linalg.norm(n), 1e-6)
    if n[2] > 0: n = -n
    eye = mid + n * back + ab / max(np.linalg.norm(ab), 1e-6) * .45 * side + arr(0, .05, 0)
    cam(eye, mid + arr(0, -.22, 0), mm, back)


# ------------------------------------------------------------------ studio staging
def w_on_floor():
    W.visible = True; W.lie_face_down(*FLOOR_W, head_toward=(FLOOR_W[0] - 1, FLOOR_W[1]))


def k_at_desk():
    seat(K, *GOOD, 35, SEAT)


STAGE = {}
def S(ids):
    def deco(fn):
        for i in ids.split(): STAGE[i] = fn
        return fn
    return deco


def floor_cu():
    h = W.head_world()
    for d in (arr(0, .08, -1.0), arr(0, .08, 1.0)):
        pass
    cam(h + arr(-.25, .18, -1.05), h + arr(0, -.05, 0), 45, 1.05)


@S("01 02 03 04 05 06 07")
def _(sid, t, dur):
    k_at_desk(); w_on_floor()
    look(K, W.head_world())
    if sid == "01":
        cam((0.6, 1.65, -3.6), (-0.6, 0.6, 1.0), 32)
    elif sid in ("03", "05", "07"):
        floor_cu()
    else:
        frame_char(K, "MCU", side=-1); look(K, W.head_world())


@S("08 09 10")
def _(sid, t, dur):
    k_at_desk(); w_on_floor(); look(K, Del)
    if sid == "08":
        st["door"] = -80 * ease(t, 0, .5)
        k = walk(Del, DOOR_IN, (DESK_DROP[0], DESK_DROP[1] - .6), t, .1, 2.0, hands="hold", hop_at=FLOOR_W)
        st["box_at"] = None if k < 1 else "desk"
        st["carry"] = Del if k < 1 else None
        look(Del, arr(-1.2, .8, 2.2))
        cam((0.6, 1.65, -3.6), (-1.4, 0.9, 0.8), 30)
    elif sid == "09":
        stand(Del, DESK_DROP[0], DESK_DROP[1] - .6, at=FLOOR_W); st["box_at"] = "desk"
        look(Del, W.head_world() if t < 1.0 else K)
        face_cam(Del, 2.4, -.25, mm=38, aim=-.38)
    else:
        st["door"] = -80
        walk(Del, (DESK_DROP[0], DESK_DROP[1] - .6), DOOR_IN, t, 0, dur, hop_at=FLOOR_W); st["box_at"] = "desk"
        cam((0.6, 1.65, -3.6), (-1.4, 0.9, 0.8), 30)


def ron_in(t=None):
    stand(Ron, *RON_AT, at=K_STAND, hands="hold"); st["vhs"] = Ron


@S("12")
def _(sid, t, dur):
    stand(K, *K_STAND, at=RON_AT, hands="pockets"); w_on_floor(); st["box_at"] = "desk"
    st["door"] = -80 * ease(t, 0, .5)
    walk(Ron, DOOR_IN, RON_AT, t, .1, dur, hands="hold"); st["vhs"] = Ron
    look(K, Ron); look(Ron, K)
    cam((0.9, 1.6, -3.4), (-2.2, 1.0, 0.0), 28)


@S("13 14 15 16 17 19 20 21 22 23")
def _(sid, t, dur):
    stand(K, *K_STAND, at=RON_AT, hands="pockets"); w_on_floor(); ron_in(); st["box_at"] = "desk"
    look(K, Ron); look(Ron, K)
    if sid in ("13", "15", "17", "19", "21", "23"):
        h = Ron.head_world(); kd = K.head_world() - h; kd[1] = 0; kd /= np.linalg.norm(kd)
        perp = arr(-kd[2], 0, kd[0]); perp = perp if perp[2] < 0 else -perp
        dist = 2.6 if sid == "13" else 1.7
        cam(h + kd * dist * .55 + perp * dist * .85 + arr(0, .02, 0), h + arr(0, -.18 if sid != "13" else -.4, 0), 40 if sid == "13" else 45)
        if sid == "19" and any(l["shot"] == "19" and "COVERED" in l["text"] for l in T["lines"]):
            ln = [l for l in T["lines"] if l["shot"] == "19" and "COVERED" in l["text"]][0]
            if ln["start"] - st["t_abs"] < 0 and st["t_abs"] < ln["end"] + 1.5:
                set_hands(Ron, "up"); Ron.lean = -.15
    elif sid in ("16", "22"):
        frame_char(K, "CU", toward=Ron, side=-1)
    elif sid in ("20",):
        floor_cu()
    elif sid == "14":
        two_shot(K, Ron, back=3.2, mm=34); look(K, W.head_world())


@S("24")
def _(sid, t, dur):
    stand(K, *K_STAND, at=RON_AT, hands="pockets"); st["box_at"] = "desk"
    if t < 1.0:
        w_on_floor()
    else:
        stand(W, FLOOR_W[0] + .3, FLOOR_W[1] - .2, at=RON_AT)
        k = ease(t, 1.0, 1.6)
        W.hip = .935 * (0.55 + .45 * k); W.lean = .6 * (1 - k)
    if t < 1.4:
        ron_in()
    else:
        walk(Ron, RON_AT, DOOR_IN, t, 1.4, dur + .4, hands="hold"); st["vhs"] = None if t > 1.4 else Ron
    look(K, Ron); look(W, Ron); look(Ron, W)
    cam((0.9, 1.6, -3.4), (-1.6, 0.9, 0.4), 28)


def pair():
    stand(K, *K_STAND, at=(K_STAND[0] + 1.8, K_STAND[1] - .3), hands="pockets")
    stand(W, K_STAND[0] + 1.8, K_STAND[1] - .1, at=(K_STAND[0], K_STAND[1] - .3))
    st["box_at"] = "desk"; st["vhs_on_desk"] = True


@S("25 27 47 56")
def _(sid, t, dur):
    pair(); look(K, W); look(W, K)
    if sid == "56":
        w_on_floor(); stand(K, -0.9, 0.2, at=FLOOR_W, hands="pockets"); look(K, W.head_world())
        Ron.visible = True; Ron.lie_face_down(FLOOR_R[0], FLOOR_R[1] - .4, head_toward=(FLOOR_R[0] - 1, FLOOR_R[1] - .4))
        cam((0.9, 1.4, -2.6), (-0.4, 0.4, 0.4), 30)
    else:
        two_shot(K, W, back=2.9, mm=36, side=1 if sid in ("25", "47") else -1)


@S("48 49 50 51 52 53")
def _(sid, t, dur):
    pair(); look(K, Ron); look(W, Ron); look(Ron, K)
    if sid == "48":
        st["door"] = -80 * ease(t, 0, .4)
        walk(Ron, DOOR_IN, RON_AT, t, .1, dur + .4, hands="hold")
        cam((0.9, 1.6, -3.4), (-2.2, 1.0, 0.0), 28)
    else:
        stand(Ron, *RON_AT, at=(K_STAND[0] + .9, K_STAND[1]), hands="hold" if sid != "49" else "sign")
        if sid in ("49", "50", "53"):
            h = Ron.head_world(); kd = K.head_world() - h; kd[1] = 0; kd /= np.linalg.norm(kd)
            perp = arr(-kd[2], 0, kd[0]); perp = perp if perp[2] < 0 else -perp
            cam(h + kd * .95 + perp * 1.45, h + arr(0, -.18, 0), 45)
        elif sid == "51":
            two_shot(K, W, back=2.9, mm=36)
        elif sid == "52":
            frame_char(K, "CU", toward=Ron, side=-1)


@S("55")
def _(sid, t, dur):
    stand(K, -0.9, 0.2, at=FLOOR_W, hands="pockets"); w_on_floor(); st["box_at"] = "desk"
    Ron.visible = True; Ron.lie_face_down(FLOOR_R[0], FLOOR_R[1] - .4, head_toward=(FLOOR_R[0] - 1, FLOOR_R[1] - .4))
    look(K, W.head_world())
    cam((0.9, 1.5, -3.0), (-0.5, 0.35, 0.4), 30)


@S("57")
def _(sid, t, dur):
    stand(K, -0.9, 0.2, at=FLOOR_W, hands="pockets"); w_on_floor(); st["box_at"] = "desk2"
    Ron.visible = True; Ron.lie_face_down(FLOOR_R[0], FLOOR_R[1] - .4, head_toward=(FLOOR_R[0] - 1, FLOOR_R[1] - .4))
    st["door"] = -80 * ease(t, 0, .5)
    k = walk(Del, DOOR_IN, (0.6, 1.0), t, .1, 2.1, hands="hold", hop_at=FLOOR_R)
    st["carry"] = Del if k < 1 else None
    look(K, Del); look(Del, K if k >= 1 else arr(0.6, .8, 1.5))
    cam((1.6, 1.55, -3.2), (-0.6, 0.6, 0.6), 28)


# ------------------------------------------------------------------ 1996 staging
def store_base(t_abs, frozen):
    st["scene"] = "1996"; st["frozen"] = frozen
    for i, c in enumerate(CROWD):
        x, z = CROWD_SPOTS[i]
        stand(c, x, z, at=(X, 1.0), hands="side" if i % 2 else "pockets")
        c.static = True
    stand(Dir, X - 3.2, -0.3, at=SD.HERO, hands="megaphone"); st["megaphone"] = Dir
    stand(Dale, X - 0.9, -0.2, at=SD.HERO, hands="boom"); st["boom"] = Dale
    stand(Kid, X + 2.7, 3.0, at=(X, 0.5), hands="juice"); st["juice"] = Kid
    look(Kid, SD.HERO + (0,)) if False else None


def yron_midair(spin=0.0):
    stand(YRon, SD.HERO[0], SD.HERO[1], at=(SD.HERO[0], SD.HERO[1] - 1), hands="up")
    YRon.face_dir += spin
    YRon.pos[1] = 1.05
    YRon.feet = [tuple(YRon.to_world(arr(s * .16, .45, .15))[[0, 2]]) + (1.05 + .45,) for s in (-1, 1)]


def yron_faceplant():
    YRon.visible = True
    YRon.lie_face_down(SD.HERO[0] + .1, SD.HERO[1] + .5, head_toward=(SD.HERO[0] + .1, SD.HERO[1] - 1))
    p = YRon.post; YRon.post = (p[0], p[1], p[2] + arr(0, .5, 0))


KW_1996 = ((X - .9, .35), (X + .5, .2))


@S("29 30 31 32")
def _(sid, t, dur):
    store_base(st["t_abs"], True)
    spin = 0.0
    if sid == "31":
        spin = max(0, t - .6) * 1.1
    if sid in ("32",):
        spin = 2.0
    yron_midair(spin)
    stand(K, *KW_1996[0], at=SD.HERO); stand(W, *KW_1996[1], at=SD.HERO)
    look(K, YRon); look(W, YRon)
    if sid == "31":
        stand(W, SD.HERO[0] + .35, SD.HERO[1] - .55, at=SD.HERO, hands="poke")
        jab = max(0, math.sin(t * 9)) if t < .6 else 0
        W.hands[1] = ("local", arr(.12, .7 + .1 * jab, -.45 - .15 * jab), .7, 1)
    if sid == "29":
        cam((X + 1.2, 1.7, -4.2), (X, 1.0, 1.8), 26)
    elif sid in ("30", "31"):
        two_shot(K, W, back=2.4, mm=32); st["cam"] = RR.Camera(st["cam"].eye, (SD.HERO[0], 1.3, SD.HERO[1]), 30, W_, H_)
    else:
        face_cam(Kid, 1.6, .3, dy=.05, mm=40, aim=-.15)


@S("33")
def _(sid, t, dur):
    unp = t > dur * .45
    store_base(st["t_abs"], not unp)
    stand(K, *KW_1996[0], at=SD.HERO)
    if t < dur * .35:
        walk(W, KW_1996[1], (SD.SIDE[0] - .1, SD.SIDE[1] - .75), t, 0, dur * .35)
    else:
        seat(W, SD.SIDE[0], SD.SIDE[1] - .45, 10, .5); W.lean = -.1 + .06 * math.sin(max(0, t - dur * .35) * 12) * math.exp(-max(0, t - dur * .35) * 4)
    if not unp:
        yron_midair(2.0)
    else:
        k = ease(t, dur * .45, dur * .6)
        if k < 1:
            yron_midair(2.0 + k); YRon.pos[1] = 1.05 * (1 - k) + .5 * k
        else:
            yron_faceplant()
    look(K, YRon); look(W, Dir)
    cam((X + .8, 1.7, -4.2), (X + .4, 1.0, 1.6), 26)


@S("34 35 36 37 38 39 41 42 44")
def _(sid, t, dur):
    store_base(st["t_abs"], False)
    yron_faceplant() if sid in ("34", "35", "36", "37") else stand(YRon, X - 3.0, 2.4, at=SD.HERO, hands="side")
    seat(W, SD.SIDE[0], SD.SIDE[1] - .45, 10, .5)
    stand(K, *KW_1996[0], at=SD.HERO)
    look(K, Dir); look(W, Dir); look(Dir, W); look(Dale, Dir)
    if sid in ("34", "36", "39"):
        face_cam(Dir, 2.5, .3, mm=38, aim=-.38)
        if sid == "34":
            set_hands(Dir, "point")
    elif sid in ("35", "42"):
        face_cam(Dale, 2.5, -.3, mm=38, aim=-.38)
        if sid == "42":
            look(Dale, arr(X - 1.1, .3, -1.4))
    elif sid == "37":
        set_hands(W, "fingergun"); look(W, arr(X - 2.2, 1.4, -1.4))
        frame_char(W, "MCU", side=1, dz=-.1)
    elif sid in ("38", "41"):
        stand(K, Kid.pos[0] - .45, Kid.pos[2] - .35, at=(Kid.pos[0], Kid.pos[2]), hands="side")
        K.hip = .62; K.lean = .3
        K.feet = [tuple(K.to_world(arr(s * .2, 0, -.35))[[0, 2]]) for s in (-1, 1)]
        look(K, Kid); look(Kid, K)
        if sid == "41":
            look(Kid, YRon); face_cam(Kid, 1.6, .45, dy=.05, mm=40, aim=-.15)
        else:
            two_shot(K, Kid, back=1.9, mm=34)
    elif sid == "44":
        stand(K, SD.SIDE[0] - .7, SD.SIDE[1] - .9, at=(SD.SIDE[0], SD.SIDE[1] - .6), hands="pockets")
        look(K, W); look(W, K)
        two_shot(K, W, back=2.2, mm=34)


@S("40 43")
def _(sid, t, dur):
    store_base(st["t_abs"], False)
    seat(W, SD.SIDE[0], SD.SIDE[1] - .45, 10, .5)
    stand(K, Kid.pos[0] - .45, Kid.pos[2] - .35, at=(Kid.pos[0], Kid.pos[2]))
    look(K, YRon); look(W, YRon); look(Dale, YRon); look(Kid, YRon)
    if sid == "40":
        k = walk(YRon, (X - 3.0, 2.4), (SD.HERO[0] - .2, SD.HERO[1] + .9), t, 0, .8)
        if k >= 1:
            j = ease(t, .8, 1.3)
            if j < 1:
                stand(YRon, SD.HERO[0], SD.HERO[1] + .6 - .6 * j, at=(SD.HERO[0], 0), hands="up")
                YRon.pos[1] = math.sin(math.pi * j) * .9 + .5 * j
            else:
                yron_faceplant(); set_hands(YRon, "flail")
        cam((X + 1.2, 1.7, -4.0), (X, 1.0, 1.6), 26)
    else:
        yron_faceplant()
        for i, c in enumerate(CROWD):
            set_hands(c, "up" if (i + int(t * 4)) % 3 else "side"); c.static = False
        set_hands(Dir, "up")
        cam((X + 1.2, 1.7, -4.0), (X, 1.2, 2.2), 26)


# ------------------------------------------------------------------ props + performance
def props():
    L.begin()
    if st["scene"] == "studio":
        sets.office_chair(GOOD, 35, 0, good=True); sets.office_chair(WCH, -25)
        sets.door(-.2, st["door"])
        SD.crt(np.array([TV_AT[0], 0, TV_AT[1]]), L.yaw(R(200)))
        carry = st.get("carry")
        if carry is not None:
            c = carry.to_world(arr(0, carry.hip + .3, -.4)); sets.box(c, [.5, .35, .4], (176, 136, 90), "paper")
            Rw = L.yaw(carry.face_dir)
            carry.hands = {-1: ("world", c + arr(-.26, 0, 0) @ Rw, .2, 0), 1: ("world", c + arr(.26, 0, 0) @ Rw, .2, 0)}
        if st.get("box_at") in ("desk", "desk2"):
            sets.box([-1.5, .95, 2.6], [.5, .35, .4], (176, 136, 90), "paper")
        if st.get("box_at") == "desk2":
            sets.box([0.6, .2, 1.4], [.5, .35, .4], (176, 136, 90), "paper")
        v = st.get("vhs")
        if v is not None and v.visible:
            c = v.to_world(arr(0, v.hip + .3, -.38)); SD.vhs(c, L.yaw(v.face_dir))
            Rw = L.yaw(v.face_dir)
            v.hands = {-1: ("world", c + arr(-.1, 0, 0) @ Rw, .3, 0), 1: ("world", c + arr(.1, 0, 0) @ Rw, .3, 0)}
        if st.get("vhs_on_desk"):
            SD.vhs(np.array([TV_AT[0], .82, TV_AT[1] - .1]), L.yaw(0))
    else:
        if st.get("megaphone") is not None:
            c = st["megaphone"]; h = c.head_world()
            Rw = L.yaw(c.face_dir); SD.megaphone(h + arr(.04, -.14, -.16) @ Rw, Rw)
        if st.get("boom") is not None:
            c = st["boom"]; Rw = L.yaw(c.face_dir)
            hand = c.to_world(arr(.08, c.hip + .95, -.15))
            dip = .25 if st.get("dip") else 0
            SD.boom(hand - arr(0, .8, 0) @ Rw * 0 - (arr(0, 0, 1.2) @ Rw), hand + arr(0, .5 - dip, -1.6) @ Rw)
        if st.get("juice") is not None:
            c = st["juice"]; SD.juicebox(c.head_world() + arr(.05, -.12, -.12) @ L.yaw(c.face_dir) * c.scale / .9, L.yaw(c.face_dir))
    return list(L.GEO)


SPR = {}
_static_cache = {}


def speaking(t):
    for ln in T["lines"]:
        if ln["start"] - .05 <= t <= ln["end"]:
            return ln
    return None


def blink_at(name, f):
    import random
    r = random.Random(hash(name) % 997); t, b = 0, 0.0
    while t < f + 5:
        t += r.randint(55, 110)
        if 0 <= f - t < 4: b = [1, 1, .6, .2][f - t]
    return b


def perform(f, dt):
    t_abs = f / FPS
    ln = speaking(t_abs)
    for who, c in CAST.items():
        if not c.visible:
            continue
        if st["frozen"] and who not in ("K", "W"):
            c.mouth = 0; c.blink = 0
            continue
        tgt = st["look"].get(c.name)
        if ln and ln["who"] != who and ln["who"] in CAST and CAST[ln["who"]].visible and tgt is not None and who in ("K", "W", "R"):
            tgt = CAST[ln["who"]]
        if tgt is not None and c.post is None:
            p = tgt.head_world() if hasattr(tgt, "head_world") else np.asarray(tgt, float)
            loc = c.to_local(p) - c.to_local(c.head_world())
            yaw_ = max(-1.25, min(1.25, math.atan2(loc[0], -loc[2]) - c.twist))
            pitch = -math.atan2(loc[1], max(.2, math.hypot(loc[0], loc[2]))) * .7
            if c.name not in SPR: SPR[c.name] = Spring(np.array([yaw_, pitch]), 7.0)
            y2, p2 = SPR[c.name].step(np.array([yaw_, pitch]), dt)
            c.head = [y2 * .78, p2 + c.head[1], c.head[2]]; c.twist += y2 * .22
        m = T["mouth"].get(who, [0])
        amp = m[f] if f < len(m) else 0
        c.mouth = min(1.0, amp * 1.25)
        if amp > .05:
            c.head[1] += .03 * math.sin(t_abs * 7); c.head[2] += .02 * math.sin(t_abs * 3.1)
        c.blink = blink_at(c.name, f)
        c.lean += .01 * math.sin(t_abs * 1.7 + hash(c.name) % 7)


def build_cast(t_abs, dt, shot_id):
    L.begin()
    for name, c in CAST.items():
        if not c.visible:
            continue
        if getattr(c, "static", False):
            key = (shot_id, name)
            if key not in _static_cache:
                n0 = len(L.GEO); c.build(t_abs, dt); _static_cache[key] = list(L.GEO[n0:])
            else:
                L.GEO.extend(_static_cache[key])
            continue
        c.build(t_abs, dt)
    return list(L.GEO)


def render_frame(shot, f, dt, path):
    t_abs = f / FPS
    reset_frame()
    for c in CROWD: c.static = False
    st["t_abs"] = t_abs
    STAGE[shot["id"]](shot["id"], t_abs - shot["start"], shot["end"] - shot["start"])
    perform(f, dt)
    geo = props() + build_cast(t_abs, dt, shot["id"])
    if st["scene"] == "studio":
        base = STUDIO_GEO; light = RR.Light([-.55, .8, -.35], [0, 1, .8], 9); kw = {}
    else:
        base = STORE_GEO; light = RR.Light([.3, .9, -.4], [X, 1, 1], 14)
        kw = dict(sky=(204, 198, 186), ground=(160, 156, 140), key=(255, 248, 232), rim=(255, 230, 200))
    img, _ = RR.render(base + geo, st["cam"], light, seed=f, focus=st["focus"], fstop=1.0, grade=(1.12, 1.1, 1.07), **kw)
    cv.imwrite(path, img[:, :, ::-1])


def stills():
    """The commercial frame shown on the TV (shot 46) and the paused frame (shot 26)."""
    for name, setup in (("paused", lambda: (store_base(0, True), yron_midair(0.0))),
                        ("commercial", lambda: (store_base(0, False), yron_faceplant(), seat(W, SD.SIDE[0], SD.SIDE[1] - .45, 10, .5),
                                                set_hands(W, "fingergun"), st.update(dip=True)))):
        reset_frame(); setup()
        for c in CROWD: c.static = False
        geo = props()
        L.begin()
        for c in CAST.values():
            if c.visible: c.build(0, 1 / 24)
        geo += list(L.GEO)
        st["cam"] = RR.Camera((X - 2.2, 1.45, -1.9), (X + .2, .9, 1.6), 28, 1280, 960)
        img, _ = RR.render(STORE_GEO + geo, st["cam"], RR.Light([.3, .9, -.4], [X, 1, 1], 14), focus=4, fstop=.3,
                           sky=(204, 198, 186), ground=(160, 156, 140))
        cv.imwrite(os.path.join(OUT, name + ".png"), img[:, :, ::-1]); print("still", name, flush=True)


if __name__ == "__main__":
    if "--stills" in sys.argv:
        stills(); sys.exit(0)
    shots = [s for s in T["shots"] if s["id"] in STAGE]
    if len(args) >= 3:
        shots = [s for s in shots if args[1] <= s["id"] <= args[2]]
    probe = "--probe" in sys.argv
    t0 = time.time(); n = 0
    for s in shots:
        f0, f1 = round(s["start"] * FPS), round(s["end"] * FPS)
        f0 -= f0 % 2
        frames = [f0 + (f1 - f0) // 2 // 2 * 2] if probe else range(f0, f1, 2)
        for f in frames:
            path = os.path.join(OUT, f"f{f:05d}.png")
            if os.path.exists(path): continue
            render_frame(s, f, 2 / FPS, path); n += 1
        print("SHOT", s["id"], f"{n} frames {time.time() - t0:.0f}s", flush=True)
