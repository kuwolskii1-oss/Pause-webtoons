"""
Episode 1 in 3D: builds the sets and cast, stages every shot from shots.py + timing.json,
and renders frames (Workbench, flat cartoon colour + ink outline) at 12 fps ("on twos").

    blender -b --factory-startup -P scene3d.py -- OUT_DIR [first_shot last_shot] [--stills]

Frames are written as OUT_DIR/f{frame24:05d}.png (every other frame at 24 fps); assemble3d.py
fills the gaps, adds the 2D inserts, sepia for 1974, subtitles and the voices.
"""
import json, math, os, random, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import rig, sets, look                                           # noqa: E402
from rig import POSES, blend, R                                  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/frames3d"
STILLS = "--stills" in argv
rng_ids = [a for a in argv[1:] if not a.startswith("--")]
os.makedirs(OUT, exist_ok=True)
T = json.load(open(os.environ.get("TIMING", os.path.join(EP, "timing.json"))))
FPS = T["fps"]
X = sets.SHOP_X

# ------------------------------------------------------------------ build
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
coll = scene.collection
look.setup(scene, 1280, 720)
ST = sets.studio(coll)
SH = sets.shop(coll)

K = rig.kolurin(coll)
W = rig.kuwolskii(coll)
O = rig.generic("Odeh", coll, skin=(170, 120, 90), shirt=(250, 250, 248), pants=(70, 70, 76), hair=(200, 200, 204), moustache=True)
D = rig.generic("Dennis", coll, skin=(214, 170, 140), shirt=(230, 226, 214), pants=(150, 130, 100), hair=(236, 236, 236),
                glasses=True, cardigan=(126, 92, 64), belly=1.12)
B = rig.generic("Barber", coll, skin=(168, 116, 86), shirt=(250, 250, 246), pants=(60, 60, 66), hair=(40, 34, 30),
                hair_style="full", moustache=True)
SN = rig.generic("Sneezer", coll, skin=(220, 180, 150), shirt=(140, 160, 190), pants=(90, 80, 70), hair=(120, 80, 50), hair_style="full")
PH = rig.generic("Photographer", coll, skin=(200, 150, 110), shirt=(110, 110, 116), pants=(60, 60, 64), hair=(60, 50, 40), hair_style="full")
CAST = {"K": K, "W": W, "O": O, "M": D, "B": B}
EXTRA = {"SN": SN, "PH": PH}

# props
lunch = rig.mesh("box", "lunchbox.lunch", None, (0, 0, -50), (0.26, 0.18, 0.1), (96, 150, 200), coll, bevel=0.02)
lid = rig.mesh("box", "lunchlid.lunchlid", lunch, (0, 0, 0.6), (1.02, 1.02, 0.25), (236, 236, 230), coll, bevel=0.01)
cape = rig.mesh("cone", "cape.cape", W.p["chest"], (0, 0, 0.18), (1.25, 1.05, 0.95), (236, 240, 244), coll)
cape.hide_render = True
photo_cam = rig.mesh("box", "phcam.ink", PH.p["head"], (0, -0.2, 0.18), (0.16, 0.12, 0.1), (30, 30, 30), coll)
tripod = rig.mesh("cone", "tripod.metal", None, (X + 0.6, -7.4, 0.7), (0.5, 0.5, 1.4), (70, 70, 74), coll)
bird = rig.pivot("bird", None, (X + 1.6, -3.0, 3.2), coll)
rig.mesh("ball", "birdbody.bird", bird, (0, 0, 0), (0.22, 0.12, 0.12), (90, 90, 100), coll)
for s in (-1, 1):
    rig.mesh("box", f"wing{s}.bird", bird, (0, s * 0.12, 0.04), (0.16, 0.2, 0.02), (80, 80, 92), coll, rot=(s * 30, 0, 0))
wedding = []                                                     # only for the wedding still
bride = rig.generic("Bride", coll, skin=(176, 124, 94), shirt=(250, 248, 244), pants=(250, 248, 244), hair=(30, 24, 22),
                    hair_style="full", shoes=(250, 248, 244))
young = rig.generic("YoungOdeh", coll, skin=(170, 120, 90), shirt=(40, 40, 48), pants=(40, 40, 48), hair=(30, 26, 24),
                    hair_style="full", moustache=True)
for c in (bride, young, D, B, SN, PH, O):
    c.root.location = (0, 0, -60)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
coll.objects.link(cam)
scene.camera = cam
cam.data.clip_start = 0.05
cam.data.clip_end = 120

SEAT_Z = {"good": 0.53, "w": 0.53, "bench": 0.49, "barber": 0.62}


# ------------------------------------------------------------------ helpers
def put(c, x, y, face=0.0, z=0.0):
    """face: degrees (0 = toward -Y / camera side) or (x, y) point to face."""
    if isinstance(face, tuple):
        dx, dy = face[0] - x, face[1] - y
        face = math.degrees(math.atan2(dx, -dy))
    c.root.location = (x, y, z)
    c.root.rotation_euler = (0, 0, R(face))


def seat(c, x, y, face, kind="good"):
    put(c, x, y, face, z=SEAT_Z[kind] + 0.14 - 0.86)


def off(c):
    c.root.location = (0, 0, -60)


def walk_pose(base, phase, amt=1.0):
    s = math.sin(phase)
    p = dict(base)
    p["hipL"] = (-26 * s * amt, 0, 0); p["hipR"] = (26 * s * amt, 0, 0)
    p["knL"] = (max(0, 30 * math.sin(phase + 1.2)) * amt, 0, 0); p["knR"] = (max(0, -30 * math.sin(phase + 1.2)) * amt, 0, 0)
    if "shL" not in base or base is POSES["stand"]:
        p["shL"] = (22 * s * amt, 6, 0); p["shR"] = (-22 * s * amt, -6, 0)
    return p


def walk(c, a, b, t, t0, t1, base=None, face=None):
    """Move from a to b between t0 and t1 (seconds), legs swinging; returns progress 0..1."""
    k = min(1, max(0, (t - t0) / max(1e-3, t1 - t0)))
    k2 = k * k * (3 - 2 * k)
    x, y = a[0] + (b[0] - a[0]) * k2, a[1] + (b[1] - a[1]) * k2
    f = face if face is not None else (b if 0 < k < 1 else (b[0] + (b[0] - a[0]) * 0.01, b[1] + (b[1] - a[1]) * 0.01))
    put(c, x, y, f)
    dist = math.dist(a, b) * k2
    moving = 0 < k < 1
    c.set_pose(walk_pose(base or POSES["stand"], dist * 5.5, 1.0 if moving else 0.0))
    return k


def ease(t, t0, t1):
    k = min(1, max(0, (t - t0) / max(1e-3, t1 - t0)))
    return k * k * (3 - 2 * k)


# expressions: brow tilt (deg, + = inner end down) and lift (m); mouth width
EXPR = {"frown": (14, -0.008, 1.0), "glare": (24, -0.014, 0.95), "focused": (8, -0.004, 0.9), "surprised": (-10, 0.022, 0.8),
        "smirk": (-4, 0.008, 1.15), "grin": (-6, 0.008, 1.35), "serious": (6, -0.004, 0.95), "laughing": (-8, 0.012, 1.4),
        None: (4, 0, 1.0)}
DEFAULT_E = {"K": "frown", "W": "smirk"}
_rest = {}


def face_state(c, who, expr, mouth, blink, chew=0.0):
    tilt, lift, mw = EXPR.get(expr, EXPR[None])
    for side, s in (("L", 1), ("R", -1)):
        b = c.face["brow" + side]
        key = (c.name, side)
        if key not in _rest:
            _rest[key] = tuple(b.location)
        b.location = (_rest[key][0], _rest[key][1], _rest[key][2] + lift)
        b.rotation_euler = (0, R(-s * tilt), 0)
        for part in ("eye", "pup"):
            ob = c.face[part + side]
            k2 = (c.name, part, side)
            if k2 not in _rest:
                _rest[k2] = tuple(ob.scale)
            lid = 0.72 if who == "W" else 1.0
            ob.scale = (_rest[k2][0], _rest[k2][1], _rest[k2][2] * (0.08 if blink else lid))
    m = c.face["mouthpiv"]
    open_ = min(1.0, mouth * 1.3) + chew
    m.scale = (mw * (1 - 0.25 * open_), 1, 1 + 5.5 * open_)


def look_at(c, target, amount=1.0):
    """Turn the head (and a little of the chest) toward a world point."""
    bpy.context.view_layer.update()
    hw = c.p["head"].matrix_world.translation
    d = Vector(target) - hw
    root_rz = c.root.rotation_euler.z
    yaw = math.degrees(math.atan2(d.x, -d.y) - root_rz)
    yaw = (yaw + 180) % 360 - 180
    yaw = max(-75, min(75, yaw)) * amount
    pitch = math.degrees(math.atan2(d.z, max(0.2, math.hypot(d.x, d.y)))) * 0.6 * amount
    hp = c.p["head"].rotation_euler
    c.p["head"].rotation_euler = (hp.x + R(-pitch) * -1, hp.y, hp.z + R(yaw * 0.75))
    ch = c.p["chest"].rotation_euler
    c.p["chest"].rotation_euler = (ch.x, ch.y, ch.z + R(yaw * 0.25))


def head_of(c):
    bpy.context.view_layer.update()
    return c.p["head"].matrix_world.translation + Vector((0, 0, 0.2))


def aim(pos, target, lens):
    cam.location = pos
    d = Vector(target) - Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens


def frame_char(c, kind, toward=None, side=1, height=0.0):
    """Close framings: camera in front of the face, toward another character for shot/reverse."""
    h = head_of(c)
    if toward is not None:
        tv = head_of(toward) - h
        tv.z = 0
        d = tv.normalized()
    else:
        rz = c.root.rotation_euler.z
        d = Vector((math.sin(rz), -math.cos(rz), 0))
    perp = Vector((-d.y, d.x, 0)) * side
    dist, lens, dz = {"CU": (1.45, 50, -0.04), "MCU": (2.0, 45, -0.14), "MS": (2.9, 38, -0.4)}[kind]
    pos = h + d * dist + perp * dist * 0.32 + Vector((0, 0, 0.04 + height))
    aim(pos, h + Vector((0, 0, dz)), lens)


def two_shot(a, b, back=3.2, lens=35, side=1):
    ha, hb = head_of(a), head_of(b)
    mid = (ha + hb) / 2
    ab = hb - ha; ab.z = 0
    n = Vector((-ab.y, ab.x, 0)).normalized()
    if n.y > 0:
        n = -n                                    # stay on the camera (-Y) side of the room
    pos = mid + n * back + ab.normalized() * 0.4 * side + Vector((0, 0, 0.1))
    aim(pos, mid + Vector((0, 0, -0.2)), lens)


# ------------------------------------------------------------------ staging, shot by shot
# Studio marks
GOOD = (-1.1, 1.6)
WCH = (0.6, 1.7)
DOOR_IN = (-3.8, -0.75)
K_STAND = (-2.05, 1.05)
W_STAND = (-0.15, 0.95)
BENCH_D = (X - 2.6, 2.55)
BENCH_K = (X - 1.85, 2.55)
BCHAIR = (X - 0.2, 2.1)
BARBER_AT = (X + 0.45, 2.35)

state = {"cape": False, "lunch": "W", "recline": 0.0}


def studio_chairs(k_swivel=25, w_swivel=-25, recline=0.0):
    ST["good"][0].location = (*GOOD, 0)
    ST["good"][0].rotation_euler = (0, 0, R(k_swivel))
    ST["good"][2].rotation_euler = (R(-recline), 0, 0)
    ST["wchair"][0].location = (*WCH, 0)
    ST["wchair"][0].rotation_euler = (0, 0, R(w_swivel))


def cold_open(t):
    studio_chairs()
    seat(K, *GOOD, 25); K.set_pose(POSES["sit"])
    seat(W, *WCH, -25); W.set_pose(blend(POSES["sit"], POSES["hold2"], 0.8))
    for c in (O,):
        off(c)


def odeh_lying():
    studio_chairs(0, -25, 62)
    put(O, GOOD[0], GOOD[1] + 0.05, 0, z=SEAT_Z["good"] + 0.14 - 0.86)
    O.set_pose({"hips": (-70, 0, 0), "hipL": (-18, 0, 3), "hipR": (-18, 0, -3), "knL": (20, 0, 0), "knR": (20, 0, 0),
                "shL": (-30, 8, 0), "shR": (-30, -8, 0), "elL": (-80, 0, 0), "elR": (-80, 0, 0), "head": (40, 0, 0)})


def standing_pair():
    put(K, *K_STAND, face=(W_STAND[0], W_STAND[1] - 0.4)); K.set_pose(POSES["pockets"])
    put(W, *W_STAND, face=(K_STAND[0], K_STAND[1] - 0.4)); W.set_pose(POSES["stand"])


def shop_base():
    put(B, *BARBER_AT, face=(X - 0.2, 1.4)); B.set_pose(POSES["clippers"])
    seat(D, *BENCH_D, 0, "bench"); D.set_pose(blend(POSES["sit"], POSES["hold2"], 0.7))
    put(SN, X - 2.6, -1.2, face=(X - 4, -1.2)); SN.set_pose(POSES["sneeze"])
    put(PH, X + 0.6, -7.6, face=(X - 0.8, 0)); PH.set_pose(POSES["stand"])
    ST_SIGN_STRAIGHT()


def ST_SIGN_STRAIGHT():
    SH["sign"].rotation_euler = (0, 0, 0)


def W_POKE(t):
    p = dict(POSES["poke"])
    jab = max(0, math.sin(t * 9)) if (t % 1.6) < 0.5 else 0
    p["elR"] = (-6 - 30 * (1 - jab), 0, 0)
    return p


STAGE = {}


def S(ids):
    def deco(fn):
        for i in ids.split():
            STAGE[i] = fn
        return fn
    return deco


@S("01 02 03 04 05 06 07 08 09 10")
def _(sid, t, dur):
    cold_open(t)
    if sid == "01":
        aim((0.1, -4.4, 1.75), (-0.3, 1.6, 0.85), 30)
    elif sid in ("02", "06", "08", "10"):
        frame_char(K, "CU" if sid in ("08", "10") else "MCU", toward=W, side=-1)
    else:
        frame_char(W, "MCU", toward=K, side=1)
    return dict(look={"K": W, "W": K}, chew={"W": True})


@S("11")
def _(sid, t, dur):
    cold_open(t)
    ST["door"].rotation_euler = (0, 0, R(-80 * ease(t, 0.1, 0.8)))
    put(O, *DOOR_IN, face=(0, 0.6)); O.set_pose(POSES["hold2"])
    aim((1.4, -3.4, 1.7), (-3.4, -0.2, 1.2), 26)
    return dict(look={"K": O, "W": O, "O": (0, 0.6, 1.4)}, chew={"W": True})


@S("13")
def _(sid, t, dur):
    studio_chairs(0, -25)
    ST["door"].rotation_euler = (0, 0, R(-80))
    k = walk(O, DOOR_IN, (GOOD[0], GOOD[1] - 0.55), t, 0.0, dur * 0.8, base=POSES["hold2"])
    walk(W, (DOOR_IN[0] + 0.55, DOOR_IN[1] + 0.15), (GOOD[0] + 0.6, GOOD[1] - 0.6), t, 0.0, dur * 0.8, base=POSES["arm_over"])
    put(K, *K_STAND, face=(GOOD[0], GOOD[1] - 0.6)); K.set_pose(POSES["pockets"])
    aim((0.8, -4.0, 1.7), (-1.8, 0.6, 0.95), 28)
    return dict(look={"K": O, "W": O, "O": GOOD + (0.9,)})


@S("14 15")
def _(sid, t, dur):
    odeh_lying()
    standing_pair()
    if sid == "14":
        frame_char(W, "MS", toward=K, side=1)
    else:
        frame_char(K, "CU", toward=W, side=-1)
    return dict(look={"K": W, "W": K, "O": (GOOD[0], GOOD[1] - 1, 3)})


@S("16 19 20 21 22 23 24")
def _(sid, t, dur):
    odeh_lying()
    standing_pair()
    lookO = {"K": O, "W": O, "O": (GOOD[0], GOOD[1] - 0.5, 3.0)}
    if sid == "16":
        aim((-0.3, -3.6, 1.6), (-1.0, 1.2, 0.8), 30)
    elif sid == "19":
        two_shot(K, W, back=2.6, lens=40)
        lookO = {"K": O, "W": O}
    elif sid in ("20", "22"):
        h = head_of(O)
        aim(h + Vector((0.45, -1.5, 0.35)), h + Vector((0, 0, -0.12)), 45)
    elif sid in ("21", "24"):
        frame_char(K, "CU", toward=O, side=-1)
        if sid == "24":
            k = int(t / (dur / 3))
            lookO["K"] = [W, O, W][min(2, k)]
    elif sid == "23":
        frame_char(W, "MCU", toward=O, side=1)
    return dict(look=lookO)


@S("18")
def _(sid, t, dur):
    odeh_lying(); standing_pair()
    h = head_of(O)
    aim(h + Vector((-0.35, -1.5, 0.35)), h + Vector((0, 0, -0.12)), 45)
    return dict(look={"K": O, "W": O, "O": (GOOD[0], GOOD[1] - 0.5, 3.0)})


@S("25")
def _(sid, t, dur):
    standing_pair()
    k = ease(t, 0.0, dur * 0.72)
    studio_chairs(0, -25, 62 * (1 - k))
    lying = {"hips": (-70, 0, 0), "hipL": (-18, 0, 3), "hipR": (-18, 0, -3), "knL": (20, 0, 0), "knR": (20, 0, 0),
             "shL": (-30, 8, 0), "shR": (-30, -8, 0), "elL": (-80, 0, 0), "elR": (-80, 0, 0), "head": (40, 0, 0)}
    if t < dur * 0.78:
        put(O, GOOD[0], GOOD[1] + 0.05, 0, z=SEAT_Z["good"] + 0.14 - 0.86)
        O.set_pose(blend(lying, POSES["sit"], k))
    else:
        walk(O, (GOOD[0], GOOD[1] - 0.4), DOOR_IN, t, dur * 0.8, dur * 1.25, base=POSES["hold2"])
    aim((-0.3, -3.6, 1.6), (-1.0, 1.2, 0.8), 30)
    return dict(look={"K": O, "W": O})


@S("26 28 43 47 53")
def _(sid, t, dur):
    studio_chairs(0, -25)
    off(O)
    standing_pair()
    if sid in ("43", "47", "53"):
        state["cape"] = True
    two_shot(K, W, back=2.9, lens=38, side=1 if sid in ("26", "43") else -1)
    return dict(look={"K": W, "W": K})


@S("30")
def _(sid, t, dur):
    shop_base()
    put(K, X - 0.6, -1.4, face=(X - 1, 0)); K.set_pose(POSES["pockets"])
    put(W, X + 0.2, -1.25, face=(X + 2, -3)); W.set_pose(POSES["stand"])
    aim((X - 0.2, -6.4, 1.6), (X - 0.8, 0.0, 1.6), 30)
    return dict(look={"K": (X - 1, 0.5, 3.5), "W": bird.location})


@S("31")
def _(sid, t, dur):
    shop_base()
    put(W, X - 1.75, -1.2, face=(X - 2.6, -1.2)); W.set_pose(W_POKE(t))
    put(K, X - 1.0, -1.7, face=(X - 1.75, -1.2)); K.set_pose(POSES["pockets"])
    two_shot(W, K, back=2.6, lens=36)
    return dict(look={"K": W, "W": SN})


@S("32 33 34")
def _(sid, t, dur):
    shop_base()
    if sid == "32":
        put(K, X - 1.3, 1.5, face=BENCH_D); K.set_pose(POSES["pockets"])
        put(W, X - 0.7, 1.7, face=BENCH_D); W.set_pose(POSES["stand"])
    elif sid == "33":
        put(K, BENCH_D[0] + 0.5, BENCH_D[1] - 0.55, face=BENCH_D)
        wob = math.sin(t * 22) * 4
        K.set_pose(blend(POSES["lift"], {"chest": (14 + wob, 0, 0)}, 0.5))
        if t < dur * 0.6:
            put(W, BENCH_D[0] - 0.5, BENCH_D[1] - 0.55, face=BENCH_D)
            W.set_pose(blend(POSES["lift"], {"chest": (14 - wob, 0, 0)}, 0.5))
        else:
            k = walk(W, (BENCH_D[0] - 0.5, BENCH_D[1] - 0.6), (BCHAIR[0], BCHAIR[1] - 0.5), t, dur * 0.6, dur * 0.95)
            if k >= 1:
                seat(W, *BCHAIR, 0, "barber"); W.set_pose(POSES["sit"])
    else:
        seat(W, *BCHAIR, 0, "barber"); W.set_pose(POSES["sit"])
        state["cape"] = t > 0.4
        put(K, BENCH_D[0] + 0.55, BENCH_D[1] - 0.55, face=BENCH_D); K.set_pose(POSES["lift"])
    aim((X + 2.9, 0.6, 1.55), (X - 1.4, 2.7, 0.85), 24)
    lk = {"K": D, "W": D, "B": W if sid == "34" else (X, 0, 1.7)}
    if sid == "34":
        lk = {"K": W, "W": B, "B": W, "M": K}
    return dict(look=lk, frozen=sid != "34", chew={"M": sid == "34"})


@S("35 36 37 38")
def _(sid, t, dur):
    shop_base(); state["cape"] = True
    seat(W, *BCHAIR, 0, "barber"); W.set_pose(POSES["sit"])
    if sid == "35":
        put(K, BENCH_D[0] + 0.55, BENCH_D[1] - 0.55, face=BENCH_D); K.set_pose(POSES["lift"])
    else:
        seat(K, *BENCH_K, 0, "bench"); K.set_pose(blend(POSES["sit"], POSES["hold2"], 0.8))
        state["lunch"] = "K"
    if sid == "38" and t > dur - 0.8:
        k = ease(t, dur - 0.8, dur)
        put(D, BENCH_D[0], BENCH_D[1] - 0.2 * k, 0, z=(SEAT_Z["bench"] + 0.14 - 0.86) * (1 - k))
        D.set_pose(blend(POSES["sit"], POSES["stand"], k))
    if sid == "37":
        frame_char(K, "CU", toward=None, side=-1)
    else:
        mid = Vector(((BENCH_D[0] + BENCH_K[0]) / 2, 2.5, 1.0))
        aim(mid + Vector((1.3, -2.6, 0.45)), mid + Vector((0, 0, -0.05)), 34)
    return dict(look={"K": D, "M": K, "W": B, "B": W}, chew={"K": sid != "35", "M": sid in ("35",)})


@S("39")
def _(sid, t, dur):
    shop_base(); state["cape"] = True; state["lunch"] = "K"
    seat(W, *BCHAIR, 0, "barber"); W.set_pose(POSES["sit"])
    seat(K, *BENCH_K, 0, "bench"); K.set_pose(blend(POSES["sit"], POSES["hold2"], 0.8))
    walk(D, (BENCH_D[0], BENCH_D[1] - 0.4), (X + 2.1, -0.6), t, 0.0, dur)
    aim((X + 2.9, 0.6, 1.55), (X - 1.4, 2.7, 0.85), 24)
    return dict(look={"K": D, "W": D, "B": W}, chew={"K": True})


@S("40")
def _(sid, t, dur):
    shop_base(); state["cape"] = True; state["lunch"] = "K"
    off(D)
    seat(W, *BCHAIR, 0, "barber"); W.set_pose(POSES["sit"])
    seat(K, *BENCH_K, 0, "bench"); K.set_pose(blend(POSES["sit"], POSES["hold2"], 0.8))
    PH.set_pose(blend(POSES["stand"], POSES["camera"], ease(t, 0.0, 0.8)))
    aim((X - 0.6, 1.2, 1.35), (X + 0.6, -7.6, 1.4), 55)
    return dict(look={"K": (X + 0.6, -7.6, 1.6), "W": (X + 0.6, -7.6, 1.6)}, chew={"K": True})


@S("44 45 46 48 50 52")
def _(sid, t, dur):
    studio_chairs(0, -25)
    state["cape"] = True
    standing_pair()
    put(O, -1.1, -0.2, face=(-1.1, 1.0)); O.set_pose(POSES["hold2"])
    lk = {"K": O, "W": O, "O": (-1.1, 0.5, 0.85)}
    if sid == "44":
        ST["door"].rotation_euler = (0, 0, R(-80 * ease(t, 0, 0.5)))
        walk(O, DOOR_IN, (-1.1, -0.2), t, 0.2, dur + 0.6, base=POSES["hold2"])
        aim((1.4, -3.4, 1.7), (-2.4, 0.2, 1.2), 26)
        lk = {"K": O, "W": O}
    elif sid in ("45", "46", "48", "50"):
        h = head_of(O)
        aim(h + Vector((0.5, 1.8, 0.05)), h + Vector((0, 0, -0.18)), 45)
        if sid in ("48", "50"):
            lk["O"] = K
    elif sid == "52":
        k = ease(t, 0.3, 1.2)
        put(O, -1.1, 0.35, face=(-1.1, 1.0))
        O.set_pose(blend(POSES["hold2"], POSES["shoulders"], k if t < dur * 0.65 else 1 - ease(t, dur * 0.65, dur * 0.8)))
        if t > dur * 0.8:
            walk(O, (-1.1, 0.35), DOOR_IN, t, dur * 0.8, dur * 1.4)
        aim((-0.3, -3.6, 1.6), (-1.0, 1.0, 1.0), 30)
        lk = {"K": O, "W": O, "O": (-1.1, 1.0, 1.6)}
    return dict(look=lk)


@S("49 54 56 57")
def _(sid, t, dur):
    studio_chairs(0, -25)
    state["cape"] = True
    off(O) if sid != "49" else (put(O, -1.1, -0.2, face=(-1.1, 1.0)), O.set_pose(POSES["hold2"]))
    standing_pair()
    if sid == "57":
        cap_up = ease(t, 0.2, 0.6)
        W.face["cap"].location.z = 0.17 * 1.15 * 1.55 + 0.25 * cap_up
        W.set_pose(blend(POSES["stand"], {"shR": (-150, -20, 0), "elR": (-20, 0, 0)}, cap_up))
    frame_char(K, "CU" if sid in ("56", "57") else "MCU", toward=W, side=-1)
    return dict(look={"K": W, "W": K, "O": K})


# ------------------------------------------------------------------ per-frame
lines_by_who = {}
for ln in T["lines"]:
    lines_by_who.setdefault(ln["who"], []).append(ln)


def speaking(t):
    for ln in T["lines"]:
        if ln["start"] - 0.05 <= t <= ln["end"]:
            return ln
    return None


def expr_at(who, t):
    e = DEFAULT_E.get(who)
    for ln in lines_by_who.get(who, []):
        if ln["start"] <= t and ln.get("e"):
            e = ln["e"]
        if ln["start"] > t:
            break
    return e


_blinks = {}


def blinking(who, f):
    if who not in _blinks:
        r = random.Random(hash(who) % 1000)
        b, t = set(), 0
        while t < T["total"] * FPS:
            t += r.randint(60, 110)
            b.update({t, t + 1, t + 2})
        _blinks[who] = b
    return f in _blinks[who]


def apply_frame(shot, f):
    t_abs = f / FPS
    t = t_abs - shot["start"]
    dur = shot["end"] - shot["start"]
    state["cape"] = state.get("cape_persist", False)
    W.face["cap"].location.z = 0.17 * 1.15 * 1.55
    extra = STAGE[shot["id"]](shot["id"], t, dur) or {}
    cape.hide_render = not state["cape"]
    if state["cape"]:
        state["cape_persist"] = True
    # lunchbox
    holder = {"W": W, "K": K}.get(state["lunch"])
    if holder and shot["id"] not in ("54", "56", "57") and int(shot["id"]) < 44 or shot["id"] in ("01",):
        bpy.context.view_layer.update()
        ch = holder.p["chest"].matrix_world
        lunch.location = ch @ Vector((0, -0.36, 0.18))
        lunch.rotation_euler = ch.to_euler()
    else:
        lunch.location = (0, 0, -50)
    ln = speaking(t_abs)
    looks = extra.get("look", {})
    frozen = extra.get("frozen", False)
    for who, c in CAST.items():
        if c.root.location.z < -10:
            continue
        if frozen and who in ("B", "M"):
            face_state(c, who, None, 0, False, 0.12 if who == "M" else 0)
            continue
        tgt = looks.get(who)
        if ln and ln["who"] != who and ln["who"] in CAST and CAST[ln["who"]].root.location.z > -10 and who in looks:
            if not isinstance(tgt, tuple) and tgt is not None:
                tgt = CAST[ln["who"]] if CAST[ln["who"]] is not c else tgt
        if tgt is not None:
            look_at(c, head_of(tgt) if hasattr(tgt, "root") else tgt, 0.9)
        m = T["mouth"].get(who, [0])[f] if f < len(T["mouth"].get(who, [])) else 0
        chew = 0.0
        if extra.get("chew", {}).get(who) and m < 0.05:
            chew = 0.18 * (0.5 + 0.5 * math.sin(t_abs * 9))
        talk_bob = 0.0
        if m > 0.05:
            hr = c.p["head"].rotation_euler
            c.p["head"].rotation_euler = (hr.x + R(2.5 * math.sin(t_abs * 7.0)), hr.y, hr.z + R(1.5 * math.sin(t_abs * 3.1)))
        face_state(c, who, expr_at(who, t_abs), m, blinking(who, f), chew)
    # small idle breathing so nobody is a statue
    for c in list(CAST.values()) + list(EXTRA.values()):
        if c.root.location.z > -10 and not (frozen and c in (B, D, SN)):
            ch = c.p["chest"].rotation_euler
            c.p["chest"].rotation_euler = (ch.x + R(0.8 * math.sin(t_abs * 1.7 + hash(c.name) % 7)), ch.y, ch.z)


def render_still(name, setup, campos, target, lens, w=1600, h=1200):
    setup()
    aim(campos, target, lens)
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720


def photo_setups():
    def before():
        shop_base(); off(K); off(W); off(SN); off(PH)
        B.set_pose(blend(POSES["clippers"], {"head": (-14, 0, 0)}, 0.6))
        face_state(B, "B", "laughing", 0.7, False)
        face_state(D, "M", None, 0, False, 0.15)
        cape.hide_render = True
        lunch.location = (0, 0, -50)
        bird.location = (0, 0, -50)

    def after():
        before()
        off(D)
        seat(K, *BENCH_K, 0, "bench"); K.set_pose(blend(POSES["sit"], POSES["hold2"], 0.8))
        seat(W, *BCHAIR, 0, "barber"); W.set_pose(POSES["sit"])
        cape.hide_render = False
        bpy.context.view_layer.update()
        ch = K.p["chest"].matrix_world
        lunch.location = ch @ Vector((0, -0.36, 0.18))
        face_state(K, "K", "frown", 0.15, False, 0.2)
        face_state(W, "W", "smirk", 0, False)

    def wed():
        before()
        off(B)
        put(young, X - 0.4, -1.3, 0); young.set_pose(POSES["stand"])
        put(bride, X + 0.25, -1.3, 0); bride.set_pose(POSES["stand"])
        face_state(young, "O", "grin", 0.2, False); face_state(bride, "O", "grin", 0.3, False)
        face_state(D, "M", None, 0, False, 0.15)

    for name, fn in (("photo_before", before), ("photo_after", after), ("photo_wedding", wed)):
        render_still(name, fn, (X - 0.6, -8.2, 1.55), (X - 0.9, 1.5, 1.45), 30)
        if name == "photo_wedding":
            put(young, 0, 0, z=-60); put(bride, 0, 0, z=-60)


# ------------------------------------------------------------------ go
if STILLS:
    photo_setups()
    sys.exit(0)

shots = [s for s in T["shots"] if s["id"] in STAGE]
if rng_ids:
    lo, hi = rng_ids[0], rng_ids[-1]
    shots = [s for s in shots if lo <= s["id"] <= hi]
step = int(os.environ.get("STEP", "2"))
for s in shots:
    f0, f1 = round(s["start"] * FPS), round(s["end"] * FPS)
    f0 -= f0 % step
    for f in range(f0, f1, step):
        path = os.path.join(OUT, f"f{f:05d}.png")
        if os.path.exists(path):
            continue
        apply_frame(s, f)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
    print("SHOT", s["id"], "done", flush=True)
