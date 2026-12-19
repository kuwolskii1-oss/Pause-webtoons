#!/usr/bin/env python3
"""
Episode 1 on kit2 (Codex's graphite characters + real lighting). Stages every shot from
shots.py / timing.json and renders frames on twos (12 fps) for assemble3d.py.

    python episode.py OUT_DIR [first_shot last_shot] [--stills] [--probe]

--stills renders the three photos (before / after / wedding). --probe renders one frame per shot.
"""
import json, math, os, sys, time
import numpy as np
import cv2 as cv

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(EP, "..", "..", "kit2"))
import codexlib as L                                   # noqa: E402
import render as RR                                    # noqa: E402
import sets                                            # noqa: E402
from actor import make_cast, Spring                    # noqa: E402
from codexlib import arr                               # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith("--")]
OUT = args[0] if args else "/tmp/k2frames"
os.makedirs(OUT, exist_ok=True)
T = json.load(open(os.environ.get("TIMING", os.path.join(EP, "timing.json"))))
FPS = T["fps"]
X = sets.SHOP_X
W_, H_ = 1280, 720
CAST = make_cast()
K, W, O, D, B = CAST["K"], CAST["W"], CAST["O"], CAST["M"], CAST["B"]
from actor import Actor, drawn_face                    # noqa: E402
SN = Actor("Sneezer", "G", shirt=(150, 160, 190), pants=(110, 100, 90), skin=(240, 226, 206),
           face=drawn_face(11, age=35, brows=.9, wrinkles=0), extras=("full_hair",)); SN.hair_color = (110, 80, 56)
PH = Actor("Photographer", "G", shirt=(120, 116, 110), pants=(70, 70, 74), skin=(230, 210, 186),
           face=drawn_face(13, age=50, brows=1.2, moustache=True), extras=("full_hair",)); PH.hair_color = (70, 60, 50)
CAST["SN"] = SN; CAST["PH"] = PH
BR = Actor("Bride", "G", shirt=(252, 250, 246), pants=(252, 250, 246), skin=(236, 216, 196),
           face=drawn_face(21, age=28, wrinkles=0, smile=.9, brows=.7), extras=("full_hair",)); BR.hair_color = (50, 40, 34)
CAST["BR"] = BR
R = math.radians

# ------------------------------------------------------------------ static set geometry (built once)
L.begin(); sets.studio(); STUDIO_GEO = list(L.GEO)
L.begin(); SHOP_GEO = None


def shop_geo(**kw):
    L.begin(); sets.shop(**kw); return list(L.GEO)


SHOP_STATIC = shop_geo()

# ------------------------------------------------------------------ marks (studio x/z, shop x/z)
GOOD = (-1.1, 1.6); WCH = (0.6, 1.7)
DOOR_IN = (-3.8, -0.75)
K_STAND = (-2.05, 1.05); W_STAND = (-0.15, 0.95)
BENCH_D = (X - 2.65, 2.5); BENCH_K = (X - 1.9, 2.5)
BCHAIR = (X - 0.2, 2.1); BARBER_AT = (X + 0.45, 2.35)
SEAT = .53; BENCH = .49; BSEAT = .62

st = {}


def reset_frame():
    for c in CAST.values():
        c.reset(); c.visible = False
    st.clear()
    st.update(props=[], look={}, chew={}, frozen=False, cam=None, focus=None, scene="studio", cape=False,
              lunch=None, recline=0.0, kswivel=25, wswivel=-25, door=0.0, sign_tilt=0.0, sign_fallen=False)


# ------------------------------------------------------------------ pose helpers
def stand(c, x, z, at=None, facing=None, hands="side"):
    c.visible = True
    c.place(x, z, facing=facing, at=at)
    set_hands(c, hands)


def seat(c, x, z, facing_deg, top, hands="lap"):
    c.visible = True
    c.place(x, z, facing=R(facing_deg))
    c.sit_on(top)
    c.feet = [tuple(c.to_world(arr(s * .14, 0, -.5))[[0, 2]]) for s in (-1, 1)]
    set_hands(c, hands)


HANDS = {
    "side": {},
    "pockets": {-1: ("local", arr(-.2, .06, -.07), 0, 0), 1: ("local", arr(.2, .06, -.07), 0, 0)},
    "lap": {-1: ("local", arr(-.17, .05, -.3), 0, 0), 1: ("local", arr(.17, .05, -.3), 0, 0)},
    "hold": {-1: ("local", arr(-.13, .28, -.36), .3, 0), 1: ("local", arr(.13, .28, -.36), .3, 0)},
    "lift": {-1: ("local", arr(-.16, .3, -.5), .5, 0), 1: ("local", arr(.16, .3, -.5), .5, 0)},
    "poke": {1: ("local", arr(.12, .42, -.62), .7, 1)},
    "fingergun": {1: ("local", arr(.14, .42, -.5), .7, 1)},
    "clippers": {1: ("local", arr(.14, .48, -.45), .6, 0), -1: ("local", arr(-.18, .3, -.3), .2, 0)},
    "camera": {-1: ("local", arr(-.09, .62, -.26), .5, 0), 1: ("local", arr(.09, .62, -.26), .5, 0)},
    "shoulders": {-1: ("local", arr(-.32, .55, -.55), .2, 0), 1: ("local", arr(.32, .55, -.55), .2, 0)},
    "cap": {1: ("local", arr(.08, .9, -.05), .4, 0)},
}


def set_hands(c, kind):
    c.hands = dict(HANDS[kind]) if isinstance(kind, str) else dict(kind)


def ease(t, t0, t1):
    k = min(1, max(0, (t - t0) / max(1e-3, t1 - t0)))
    return k * k * (3 - 2 * k)


def walk(c, a, b, t, t0, t1, hands="side", step=.34):
    """Root moves a->b; feet plant and swing (foot locking), hips bob, arms swing."""
    c.visible = True
    k = ease(t, t0, t1)
    a, b = np.array(a, float), np.array(b, float)
    pos = a + (b - a) * k
    d = np.linalg.norm(b - a) * k
    dirn = (b - a) / max(np.linalg.norm(b - a), 1e-6)
    c.place(pos[0], pos[1], at=tuple(b + dirn * .01))
    side_v = np.array([-dirn[1], dirn[0]])
    moving = 0 < k < 1
    feet = []
    cyc = 2 * step
    for i, s in enumerate((-1, 1)):
        o = 0 if s < 0 else step
        u = (d + o) / cyc; n = math.floor(u); f = u - n
        q = n * cyc - o + step * .5
        lift = 0.0
        if f >= .5 and moving:
            sk = (f - .5) * 2
            qq = q + cyc * (sk * sk * (3 - 2 * sk))
            lift = math.sin(math.pi * sk) * .09
        else:
            qq = q
        qq = min(max(qq, 0), np.linalg.norm(b - a)) if not moving else qq
        fp = a + dirn * qq + side_v * .13 * s * (-1)
        feet.append((fp[0], fp[1], lift))
    if moving:
        c.feet = feet
        c.hip = .935 - .025 * abs(math.cos(d / step * math.pi))
        ph = d / step * math.pi
        sw = .12 * math.sin(ph)
        if hands == "side":
            c.hands = {-1: ("local", arr(-.27, -.02, -sw), 0, 0), 1: ("local", arr(.27, -.02, sw), 0, 0)}
        else:
            set_hands(c, hands)
        c.twist = .06 * math.sin(ph)
    else:
        c.feet = None
        set_hands(c, hands)
    return k


def look(c, target):
    st["look"][c.name] = target


# ------------------------------------------------------------------ cameras
def cam(eye, target, mm=35):
    st["cam"] = RR.Camera(eye, target, mm, W_, H_)


def frame_char(c, kind, toward=None, side=1, dz=0.0):
    h = c.head_world()
    if toward is not None:
        tv = toward.head_world() - h; tv[1] = 0
    else:
        a = c.face_dir; tv = arr(math.sin(a), 0, -math.cos(a))
    d = tv / max(np.linalg.norm(tv), 1e-6)
    perp = arr(-d[2], 0, d[0]) * side
    dist, mm, aimdz = {"CU": (1.25, 50, -.06), "MCU": (1.75, 45, -.16), "MS": (2.7, 38, -.42)}[kind]
    eye = h + d * dist + perp * dist * .33 + arr(0, .03 + dz, 0)
    cam(eye, h + arr(0, aimdz, 0), mm)
    st["focus"] = dist


def two_shot(a, b, back=3.0, mm=35, side=1, toward_neg_z=True):
    ha, hb = a.head_world(), b.head_world()
    mid = (ha + hb) / 2
    ab = hb - ha; ab[1] = 0
    n = arr(-ab[2], 0, ab[0]); n /= max(np.linalg.norm(n), 1e-6)
    if (n[2] > 0) == toward_neg_z:
        n = -n
    eye = mid + n * back + ab / max(np.linalg.norm(ab), 1e-6) * .45 * side + arr(0, .05, 0)
    cam(eye, mid + arr(0, -.22, 0), mm)
    st["focus"] = back


# ------------------------------------------------------------------ shots
STAGE = {}


def S(ids):
    def deco(fn):
        for i in ids.split():
            STAGE[i] = fn
        return fn
    return deco


def cold_open():
    seat(K, *GOOD, 25, SEAT); seat(W, *WCH, -25, SEAT, hands="hold")
    st["lunch"] = "W"


@S("01 02 03 05 06 07 08 09 10")
def _(sid, t, dur):
    cold_open()
    look(K, W); look(W, K); st["chew"]["W"] = True
    if sid == "01":
        cam((0.2, 1.7, -4.3), (-0.25, 0.95, 1.6), 30); st["focus"] = 5.3
    elif sid in ("02", "06", "08", "10"):
        frame_char(K, "CU" if sid in ("08", "10") else "MCU", toward=W, side=-1)
    else:
        frame_char(W, "MCU", toward=K, side=1)


@S("11")
def _(sid, t, dur):
    cold_open()
    st["door"] = -80 * ease(t, .1, .8)
    stand(O, *DOOR_IN, at=(0, .6), hands="hold")
    look(K, O); look(W, O); look(O, arr(0, 1.4, .6)); st["chew"]["W"] = True
    cam((1.3, 1.65, -3.4), (-3.3, 1.15, -.2), 28); st["focus"] = 5


@S("13")
def _(sid, t, dur):
    st["kswivel"] = 0; st["door"] = -80
    walk(O, DOOR_IN, (GOOD[0], GOOD[1] - .6), t, 0, dur * .85, hands="hold")
    walk(W, (DOOR_IN[0] + .5, DOOR_IN[1] + .2), (GOOD[0] + .6, GOOD[1] - .65), t, 0, dur * .85)
    W.hands[-1] = ("local", arr(-.42, .5, -.05), .1, 0)
    stand(K, *K_STAND, at=(GOOD[0], GOOD[1] - .6), hands="pockets")
    look(K, O); look(W, O); look(O, arr(GOOD[0], .9, GOOD[1]))
    cam((0.8, 1.65, -4.0), (-1.8, 0.9, 0.6), 28); st["focus"] = 4.6


def odeh_lying(k=1.0):
    st["recline"] = 62 * k; st["kswivel"] = 0
    seat(O, GOOD[0], GOOD[1] + .05, 0, SEAT)
    O.lean = -1.05 * k
    O.feet = [tuple(O.to_world(arr(s * .14, .1 * k, -.5 - .35 * k))[[0, 2]]) + (.12 * k,) for s in (-1, 1)]
    O.hands = {-1: ("local", arr(-.17, .12, -.28), 0, 0), 1: ("local", arr(.17, .12, -.28), 0, 0)}


def standing_pair():
    stand(K, *K_STAND, at=(W_STAND[0], W_STAND[1] - .4), hands="pockets")
    stand(W, *W_STAND, at=(K_STAND[0], K_STAND[1] - .4))


@S("14 15 16 18 19 20 21 22 23 24")
def _(sid, t, dur):
    odeh_lying(); standing_pair()
    look(K, O); look(W, O); look(O, arr(GOOD[0], 3.0, GOOD[1] - .6))
    if sid in ("14", "15"):
        look(K, W); look(W, K)
    if sid == "14":
        frame_char(W, "MS", toward=K, side=1)
    elif sid == "15":
        frame_char(K, "CU", toward=W, side=-1)
    elif sid == "16":
        cam((-0.3, 1.55, -3.6), (-1.0, 0.8, 1.2), 30); st["focus"] = 4.4
    elif sid == "19":
        two_shot(K, W, back=2.6, mm=40)
    elif sid in ("18", "20", "22"):
        h = O.head_world()
        cam(h + arr(.35 if sid != "18" else -.35, .3, -1.45), h + arr(0, -.12, 0), 45); st["focus"] = 1.5
    elif sid in ("21", "24"):
        frame_char(K, "CU", toward=O, side=-1)
        if sid == "24":
            look(K, [W, O, W][min(2, int(t / (dur / 3)))])
    elif sid == "23":
        frame_char(W, "MCU", toward=O, side=1)


@S("25")
def _(sid, t, dur):
    standing_pair(); look(K, O); look(W, O)
    k = ease(t, 0, dur * .72)
    if t < dur * .78:
        odeh_lying(1 - k)
    else:
        walk(O, (GOOD[0], GOOD[1] - .45), DOOR_IN, t, dur * .8, dur * 1.3, hands="hold")
    cam((-0.3, 1.55, -3.6), (-1.0, 0.8, 1.2), 30); st["focus"] = 4.4


@S("26 28 43 47 53")
def _(sid, t, dur):
    st["kswivel"] = 0
    standing_pair(); look(K, W); look(W, K)
    if sid in ("43", "47", "53"):
        st["cape"] = True
    two_shot(K, W, back=2.9, mm=38, side=1 if sid in ("26", "43") else -1)


def shop_base():
    st["scene"] = "1974"
    stand(B, *BARBER_AT, at=(X - .2, 1.4), hands="clippers")
    seat(D, *BENCH_D, 0, BENCH, hands="hold")
    st["lunch_d"] = True


@S("30")
def _(sid, t, dur):
    shop_base()
    stand(K, X - .6, -1.4, at=(X - 1, 0), hands="pockets")
    stand(W, X + .2, -1.25, at=(X + 2, -3))
    st["sneezer"] = True
    look(K, arr(X - 1, 3.5, .5)); look(W, arr(X + 1.6, 3.2, -3))
    cam((X - .2, 1.55, -6.4), (X - .8, 1.5, 0), 30); st["focus"] = 6


@S("31")
def _(sid, t, dur):
    shop_base(); st["sneezer"] = True
    stand(W, X - 1.75, -1.2, at=(X - 2.6, -1.2), hands="poke")
    jab = max(0, math.sin(t * 9)) if (t % 1.6) < .5 else 0
    W.hands[1] = ("local", arr(.12, .42, -.42 - .2 * jab), .7, 1)
    stand(K, X - 1.0, -1.7, at=(X - 1.75, -1.2), hands="pockets")
    look(K, W); look(W, arr(X - 2.6, 1.6, -1.2))
    two_shot(W, K, back=2.6, mm=36)


@S("32 33 34")
def _(sid, t, dur):
    shop_base(); st["frozen"] = sid != "34"
    if sid == "32":
        stand(K, X - 1.3, 1.5, at=BENCH_D, hands="pockets"); stand(W, X - .7, 1.7, at=BENCH_D)
    elif sid == "33":
        stand(K, BENCH_D[0] + .5, BENCH_D[1] - .55, at=BENCH_D, hands="lift")
        K.lean = .25 + .04 * math.sin(t * 22)
        if t < dur * .6:
            stand(W, BENCH_D[0] - .5, BENCH_D[1] - .55, at=BENCH_D, hands="lift"); W.lean = .25 - .04 * math.sin(t * 22)
        else:
            k = walk(W, (BENCH_D[0] - .5, BENCH_D[1] - .6), (BCHAIR[0], BCHAIR[1] - .5), t, dur * .6, dur * .95)
            if k >= 1:
                seat(W, *BCHAIR, 0, BSEAT)
    else:
        seat(W, *BCHAIR, 0, BSEAT); st["cape"] = t > .4
        stand(K, BENCH_D[0] + .55, BENCH_D[1] - .55, at=BENCH_D, hands="lift")
    look(K, D); look(W, D); look(B, W if sid == "34" else arr(X, 1.7, 0))
    if sid == "34":
        look(K, W); look(W, B); look(D, K)
    cam((X + 2.9, 1.55, .6), (X - 1.4, .85, 2.7), 24); st["focus"] = 4


@S("35 36 37 38")
def _(sid, t, dur):
    shop_base(); st["cape"] = True
    seat(W, *BCHAIR, 0, BSEAT)
    if sid == "35":
        stand(K, BENCH_D[0] + .55, BENCH_D[1] - .55, at=BENCH_D, hands="lift")
    else:
        seat(K, *BENCH_K, 0, BENCH, hands="hold"); st["lunch"] = "K"; st["chew"]["K"] = True
    if sid == "38" and t > dur - .8:
        k = ease(t, dur - .8, dur)
        seat(D, BENCH_D[0], BENCH_D[1] - .15 * k, 0, BENCH + .35 * k)
    look(K, D); look(D, K); look(W, B); look(B, W)
    if sid == "37":
        frame_char(K, "CU", toward=None, side=-1)
    else:
        mid = arr((BENCH_D[0] + BENCH_K[0]) / 2, 1.0, 2.5)
        if sid == "35":
            cam(mid + arr(2.6, .5, -.9), mid + arr(-.2, -.05, 0), 34); st["focus"] = 2.8
        else:
            cam(mid + arr(.9, .45, -2.6), mid + arr(0, -.05, 0), 34); st["focus"] = 2.9


@S("39")
def _(sid, t, dur):
    shop_base(); st["cape"] = True; st["lunch"] = "K"; st["chew"]["K"] = True
    seat(W, *BCHAIR, 0, BSEAT)
    seat(K, *BENCH_K, 0, BENCH, hands="hold")
    walk(D, (BENCH_D[0], BENCH_D[1] - .4), (X + 2.1, -.6), t, 0, dur)
    look(K, D); look(W, D); look(B, W)
    cam((X + 2.9, 1.55, .6), (X - 1.4, .85, 2.7), 24); st["focus"] = 4


@S("40")
def _(sid, t, dur):
    shop_base(); D.visible = False; st["cape"] = True; st["lunch"] = "K"; st["chew"]["K"] = True
    seat(W, *BCHAIR, 0, BSEAT); seat(K, *BENCH_K, 0, BENCH, hands="hold")
    st["photographer"] = ease(t, 0, .8)
    look(K, arr(X + .6, 1.6, -7.6)); look(W, arr(X + .6, 1.6, -7.6))
    cam((X - .6, 1.35, 1.2), (X + .6, 1.3, -7.6), 70); st["focus"] = 8.8


@S("44 45 46 48 50 52")
def _(sid, t, dur):
    st["cape"] = True; st["kswivel"] = 0
    standing_pair()
    stand(O, -1.1, -.2, at=(-1.1, 1.0), hands="hold")
    look(K, O); look(W, O); look(O, arr(-1.1, .85, .4))
    if sid == "44":
        st["door"] = -80 * ease(t, 0, .5)
        walk(O, DOOR_IN, (-1.1, -.2), t, .2, dur + .6, hands="hold")
        cam((1.3, 1.65, -3.4), (-2.4, 1.15, .2), 26); st["focus"] = 4.5
    elif sid in ("45", "46", "48", "50"):
        if sid in ("48", "50"):
            look(O, K)
        h = O.head_world()
        cam(h + arr(.45, .05, 1.75), h + arr(0, -.18, 0), 45); st["focus"] = 1.8
    elif sid == "52":
        k = ease(t, .3, 1.2)
        stand(O, -1.1, .35, at=(-1.1, 1.0), hands="shoulders" if (k > .5 and t < dur * .8) else "hold")
        if t > dur * .8:
            walk(O, (-1.1, .35), DOOR_IN, t, dur * .8, dur * 1.4)
        look(O, arr(-1.1, 1.6, 1.0))
        cam((-0.3, 1.55, -3.6), (-1.0, 1.0, 1.0), 30); st["focus"] = 4.4


@S("49 54 56 57")
def _(sid, t, dur):
    st["cape"] = True; st["kswivel"] = 0
    standing_pair()
    if sid == "49":
        stand(O, -1.1, -.2, at=(-1.1, 1.0), hands="hold"); look(K, O)
    else:
        look(K, W)
    look(W, K)
    if sid == "57":
        up = ease(t, .2, .6)
        W.cap_lift = .22 * up
        if up > 0:
            set_hands(W, "cap")
    frame_char(K, "CU" if sid in ("56", "57") else "MCU", toward=W, side=-1)


# ------------------------------------------------------------------ props per frame
def props(t):
    L.begin()
    s = st
    if s["scene"] == "studio":
        sets.office_chair(GOOD, s["kswivel"], s["recline"], good=True)
        sets.office_chair(WCH, s["wswivel"])
        sets.door(-.2, s["door"])
    else:
        sets.sign(s["sign_tilt"], s["sign_fallen"])
        stand(PH, X + .6, -7.6, at=(X - .6, 0), hands="camera" if s.get("photographer", 0) > .5 else "side")
        if s.get("photographer", 0) > .5:
            c = PH.to_world(arr(0, PH.hip + .62, -.3)); sets.box(c, [.18, .13, .12], (30, 30, 30), "metal")
        if s.get("sneezer"):
            stand(SN, X - 2.6, -1.2, at=(X - 4, -1.2), hands={-1: ("local", arr(-.1, .7, -.25), .2, 0), 1: ("local", arr(.14, .55, -.3), .2, 0)})
            SN.lean = -.18; SN.head = [0, -.45, .1]
    holder = {"W": W, "K": K}.get(s.get("lunch"))
    if holder is not None and holder.visible:
        c = holder.to_world(arr(0, holder.hip + .28, -.36))
        sets.lunchbox(c, L.yaw(holder.face_dir))
        Rw = L.yaw(holder.face_dir)
        holder.hands = {-1: ("world", c + arr(-.14, .02, 0) @ Rw, .3, 0), 1: ("world", c + arr(.14, .02, 0) @ Rw, .3, 0)}
    if s.get("cape") and W.visible:
        n = W.neck_world(); Rw = L.yaw(W.face_dir)
        L.S["local"] = False; L.set_mat(RR.MAT_ID["cloth"])
        path = [n + arr(0, -.02, 0), n + arr(0, -.2, 0), n + arr(0, -.6, -.15) @ Rw, n + arr(0, -.95, -.3) @ Rw]
        L.section(path, [.07, .2, .3, .34], arr(246, 248, 250), 1.0, 30)
    return list(L.GEO)


def stand_extra(kind, t):
    """Frozen sneezing man on the 1974 sidewalk (a generic graphite passer-by)."""
    x, z = X - 2.6, -1.2
    for y0, y1, r, col in ((0, .9, .14, (110, 100, 90)), (.9, 1.5, .22, (150, 160, 190))):
        L.S["local"] = False; L.set_mat(RR.MAT_ID["cloth"])
        L.tube([x, y0, z], [x, y1, z], r, arr(*col), 16)
    L.set_mat(RR.MAT_ID["skin"]); L.oval([x - .05, 1.68, z - .02], [.13, .15, .13], arr(224, 190, 160), 18)
    L.set_mat(RR.MAT_ID["skin"]); L.oval([x - .17, 1.62, z], [.06, .04, .04], arr(240, 240, 236), 10)


def photographer(k):
    x, z = X + .6, -7.6
    L.S["local"] = False; L.set_mat(RR.MAT_ID["cloth"])
    L.tube([x, 0, z], [x, .9, z], .14, arr(60, 60, 64), 16)
    L.tube([x, .9, z], [x, 1.5, z], .22, arr(110, 110, 116), 16)
    L.set_mat(RR.MAT_ID["skin"]); L.oval([x, 1.68, z], [.13, .15, .13], arr(200, 150, 110), 18)
    L.set_mat(RR.MAT_ID["metal"])
    cy = 1.3 + .36 * k
    sets.box([x, cy, z + .25], [.2, .14, .12], (30, 30, 30), "metal")
    L.S["local"] = False
    L.tube([x, 0, z + .4], [x, cy - .08, z + .28], .02, arr(70, 70, 74), 6)


# ------------------------------------------------------------------ per-frame performance
lines_by_who = {}
for ln in T["lines"]:
    lines_by_who.setdefault(ln["who"], []).append(ln)
SPR = {}


def speaking(t):
    for ln in T["lines"]:
        if ln["start"] - .05 <= t <= ln["end"]:
            return ln
    return None


def blink_at(name, f):
    import random
    r = random.Random(hash(name) % 997)
    t, b = 0, 0.0
    while t < f + 5:
        t += r.randint(55, 110)
        if 0 <= f - t < 4:
            b = [1, 1, .6, .2][f - t]
    return b


def perform(f, dt):
    t_abs = f / FPS
    ln = speaking(t_abs)
    for who, c in CAST.items():
        if not c.visible:
            continue
        tgt = st["look"].get(c.name)
        if ln and ln["who"] != who and CAST[ln["who"]].visible and tgt is not None and not st["frozen"]:
            tgt = CAST[ln["who"]] if CAST[ln["who"]] is not c else tgt
        if st["frozen"] and who in ("B", "M"):
            c.mouth = .1 if who == "M" else 0
            continue
        if tgt is not None:
            p = tgt.head_world() if hasattr(tgt, "head_world") else np.asarray(tgt, float)
            loc = c.to_local(p) - c.to_local(c.head_world())
            yaw_ = math.atan2(loc[0], -loc[2]) - c.twist
            yaw_ = max(-1.25, min(1.25, yaw_))
            pitch = -math.atan2(loc[1], max(.2, math.hypot(loc[0], loc[2]))) * .7
            key = c.name
            if key not in SPR:
                SPR[key] = Spring(np.array([yaw_, pitch]), 7.0)
            y2, p2 = SPR[key].step(np.array([yaw_, pitch]), dt)
            c.head = [y2 * .78, p2 + (c.head[1] if c.head else 0), c.head[2]]
            c.twist += y2 * .22
        m = T["mouth"].get(who, [0])
        amp = m[f] if f < len(m) else 0
        if st["chew"].get(who) and amp < .05:
            amp = .2 * (.5 + .5 * math.sin(t_abs * 9))
        c.mouth = min(1.0, amp * 1.25)
        if amp > .05:
            c.head[1] += .03 * math.sin(t_abs * 7)
            c.head[2] += .02 * math.sin(t_abs * 3.1)
        c.blink = blink_at(c.name, f)
        c.lean += .01 * math.sin(t_abs * 1.7 + hash(c.name) % 7)          # breathing


def render_frame(shot, f, dt, path):
    t_abs = f / FPS
    reset_frame()
    STAGE[shot["id"]](shot["id"], t_abs - shot["start"], shot["end"] - shot["start"])
    perform(f, dt)
    geo = props(t_abs)
    L.begin()
    for c in CAST.values():
        c.build(t_abs, dt)
    geo += list(L.GEO)
    if st.get("cap_up") is not None:
        pass
    base = STUDIO_GEO if st["scene"] == "studio" else SHOP_STATIC
    light = (RR.Light([-.55, .8, -.35], [0, 1, .8], 9) if st["scene"] == "studio"
             else RR.Light([.45, .85, -.6], [X - 1, 1, 0], 14))
    kw = dict(focus=st["focus"], fstop=1.1, grade=(1.13, 1.11, 1.08))
    if st["scene"] == "1974":
        kw.update(sky=(186, 176, 160), ground=(160, 140, 116), key=(255, 236, 200), rim=(255, 190, 120))
    img, _ = RR.render(base + geo, st["cam"], light, seed=f, **kw)
    cv.imwrite(path, img[:, :, ::-1])


def stills():
    def before():
        reset_frame(); shop_base(); look(B, arr(X - .2, 1.6, 0)); look(D, arr(X, 1, -5))
    def after():
        before(); D.visible = False
        seat(K, *BENCH_K, 0, BENCH, hands="hold"); st["lunch"] = "K"
        seat(W, *BCHAIR, 0, BSEAT); st["cape"] = True
        look(K, arr(X, 1, -5)); look(W, arr(X, 1, -5))
    def wedding():
        before(); B.visible = False
        stand(O, X - .45, -1.3, at=(X - .45, -5)); O.shirt = arr(60, 60, 68); O.pants = arr(50, 50, 58)
        stand(BR, X + .2, -1.3, at=(X + .2, -5))
        seat(D, *BENCH_D, 0, BENCH, hands="hold")
        look(O, arr(X, 1.5, -8))
    for name, fn in (("photo_before", before), ("photo_after", after), ("photo_wedding", wedding)):
        fn()
        perform(0, 1 / 24)
        for c in CAST.values():
            c.mouth = 0; c.blink = 0
        if name == "photo_before":
            B.mouth = .8
        geo = props(0); L.begin()
        for c in CAST.values():
            c.build(0, 1 / 24)
        geo += list(L.GEO)
        st["cam"] = RR.Camera((X - .6, 1.55, -8.2), (X - .9, 1.35, 1.5), 30, 1600, 1200)
        img, _ = RR.render(SHOP_STATIC + geo, st["cam"], RR.Light([.45, .85, -.6], [X - 1, 1, 0], 14), focus=9, fstop=0.3,
                           sky=(186, 176, 160), ground=(160, 140, 116))
        cv.imwrite(os.path.join(OUT, name + ".png"), img[:, :, ::-1])
        O.shirt = arr(250, 248, 242); O.pants = arr(150, 146, 140)
        print("still", name, flush=True)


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
            if os.path.exists(path):
                continue
            render_frame(s, f, 2 / FPS, path)
            n += 1
        print("SHOT", s["id"], f"{n} frames {time.time() - t0:.0f}s", flush=True)
