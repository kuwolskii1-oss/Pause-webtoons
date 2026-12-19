"""
kit2 actors: Codex's graphite characters on a real skeleton.

Each Actor is posed by a small state (root position + facing, pelvis height, torso lean/twist,
head yaw/pitch/tilt, foot targets, hand targets) and solved with two-bone IK for legs and arms
(knees forward, elbows out/back), so feet stay planted and hands reach props. Locs and strings
lag behind head motion (a damped spring), the jaw opens with the voice, blinks squash the drawing.
Bone lengths are Codex's: thigh/shin .416, upper arm .298, forearm .262, hip .867, shoulders +.575.
"""
from math import sin, cos, pi, atan2, sqrt
import numpy as np
import cv2 as cv
import codexlib as L
from codexlib import arr, norm, yaw, vec, paper, lead, hair
from render import MAT_ID

# ------------------------------------------------------------------ portraits (planar face projection)
_kf = L.source("kf")[330:650, 500:820]
_kw = cv.resize(L.source("face")[105:248, 338:482], (360, 358), interpolation=cv.INTER_CUBIC)
PORTRAITS = {"K": _kf, "W": _kw}
# projection: tx = a + b*x ; ty = c - d*v - e*x ; eye line ; mouth v ; face width guard
LAYOUT = {"K": (200, 940, 310, 358, 0, 146, .154, 307), "W": (211, 1040, 318, 376, 72, 132, .221, 339)}


def sharpen(a):
    return cv.addWeighted(a, 1.87, cv.GaussianBlur(a, (0, 0), 2.2), -.87, 0)


PORTRAITS = {k: sharpen(v) for k, v in PORTRAITS.items()}


def drawn_face(seed, *, age=60, glasses=False, moustache=False, brows=1.0, smile=0.0, heavy=False, wrinkles=1.0):
    """Side characters' faces, drawn in graphite on the same layout as Kolurin's portrait."""
    rng = np.random.default_rng(seed)
    img = np.full((320, 320), 246, np.uint8)
    def stroke(pts, w=2, tone=70, closed=False):
        p = np.array([[x + rng.normal(0, .6), y + rng.normal(0, .6)] for x, y in pts], np.int32)
        cv.polylines(img, [p], closed, tone, w, cv.LINE_AA)
    cx = 200
    # jaw / cheeks
    jaw = [(cx + 118 * sin(a), 150 + (150 if abs(a) < 1.2 else 120) * cos(a) * (.95 if heavy else .85)) for a in np.linspace(-1.75, 1.75, 30)]
    stroke(jaw, 3, 60)
    for s in (-1, 1):
        ex = cx + s * 62
        stroke([(ex - 26, 148), (ex - 10, 136), (ex + 10, 136), (ex + 26, 148)], 3, 50)          # upper lid
        stroke([(ex - 22, 152), (ex, 158), (ex + 22, 152)], 1, 120)                               # lower lid
        cv.circle(img, (ex, 147), 8, 70, -1, cv.LINE_AA)                                          # iris
        cv.circle(img, (ex + 3, 144), 2, 235, -1, cv.LINE_AA)
        b = 118 - 4 * brows
        stroke([(ex - 32, b + 10 * s * 0), (ex - 10, b - 8), (ex + 22, b - 4)][::s], int(4 * brows), 55)  # brow
        if age > 50 and wrinkles:
            for k in range(3):
                stroke([(ex + s * 30, 148 + k * 6), (ex + s * 42, 146 + k * 9)], 1, 150)            # crow's feet
            stroke([(ex - 18, 170), (ex, 176), (ex + 18, 170)], 1, 150)                           # bags
        if glasses:
            cv.ellipse(img, (ex, 150), (40, 30), 0, 0, 360, 55, 3, cv.LINE_AA)
    if glasses:
        stroke([(cx - 22, 146), (cx, 140), (cx + 22, 146)], 3, 55)
    # nose
    stroke([(cx - 6, 150), (cx - 12, 200), (cx - 22, 214), (cx - 8, 222), (cx + 8, 222), (cx + 22, 214)], 2, 80)
    # mouth + age lines
    mouth = 255
    stroke([(cx - 34, mouth - 2 * smile), (cx - 12, mouth + 3 + 4 * smile), (cx + 12, mouth + 3 + 4 * smile), (cx + 34, mouth - 2 * smile)], 3, 55)
    if age > 45:
        for s in (-1, 1):
            stroke([(cx + s * 34, 212), (cx + s * 52, 246), (cx + s * 48, 272)], 2, 130)          # nasolabial
        if wrinkles:
            for k in range(3):
                stroke([(cx - 50, 92 + k * 9), (cx, 88 + k * 9), (cx + 50, 92 + k * 9)], 1, 160)  # forehead
    if moustache:
        pts = np.array([(cx - 46, 246), (cx - 30, 230), (cx, 226), (cx + 30, 230), (cx + 46, 246), (cx + 20, 240), (cx, 242), (cx - 20, 240)], np.int32)
        cv.fillPoly(img, [pts], 120, cv.LINE_AA)
        for k in range(14):
            x = cx - 38 + k * 6
            stroke([(x, 232), (x - 2, 242)], 1, 90)
    # graphite shading on the shadow side + paper grain
    yy, xx = np.mgrid[:320, :320]
    side = np.clip((xx - cx - 40) / 120, 0, 1) * ((yy - 150) ** 2 / 170 ** 2 + (xx - cx) ** 2 / 125 ** 2 < 1)
    hatch = ((xx + yy * 1.3) % 7 < 1.6) * side * 40
    img = np.clip(img.astype(np.float32) - hatch - rng.normal(0, 3, img.shape), 0, 255).astype(np.uint8)
    return sharpen(cv.GaussianBlur(img, (3, 3), .6))


# ------------------------------------------------------------------ helpers
def two_bone(a, target, l1, l2, pole):
    """Two-bone IK: joint between a and target, bending toward pole."""
    d = target - a
    dist = np.linalg.norm(d)
    dist_c = min(max(dist, abs(l1 - l2) + 1e-3), l1 + l2 - 1e-3)
    dirn = d / max(dist, 1e-6)
    end = a + dirn * dist_c
    x = (l1 * l1 - l2 * l2 + dist_c * dist_c) / (2 * dist_c)
    h = sqrt(max(0.0, l1 * l1 - x * x))
    pp = pole - dirn * (pole @ dirn)
    pp = pp / max(np.linalg.norm(pp), 1e-6)
    mid = a + dirn * x + pp * h
    return mid, end


def rot_xyz(pitch=0.0, yaw_=0.0, roll=0.0):
    """Row-vector rotation: pitch about X (+ = nod forward), yaw about Y, roll about Z."""
    cx, sx, cy, sy, cz, sz = cos(pitch), sin(pitch), cos(yaw_), sin(yaw_), cos(roll), sin(roll)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Rz = np.array([[cz, sz, 0], [-sz, cz, 0], [0, 0, 1]])
    return Rz @ Rx @ yaw(yaw_)


class Spring:
    """Critically damped spring for gaze, locs and cloth lag."""
    def __init__(self, x=0.0, w=10.0):
        self.x, self.v, self.w = np.array(x, float), np.zeros_like(np.array(x, float)), w

    def step(self, target, dt):
        target = np.asarray(target, float)
        a = self.w * self.w * (target - self.x) - 2 * self.w * self.v
        self.v = self.v + a * dt
        self.x = self.x + self.v * dt
        return self.x


# ------------------------------------------------------------------ actor
class Actor:
    def __init__(self, name, look, *, shirt, pants, skin=paper, size=1.0, belly=1.0, face=None, extras=(), scale=.9):
        self.name, self.look, self.size, self.belly, self.scale = name, look, size, belly, scale
        self.shirt, self.pants, self.skin = arr(*shirt), arr(*pants), arr(*skin)
        self.face_img = PORTRAITS.get(look) if face is None else face
        self.layout = LAYOUT.get(look, LAYOUT["K"])
        self.extras = set(extras)
        self.head_spring = Spring(np.zeros(3), 9.0)
        self.loc_spring = Spring(np.zeros(3), 6.0)
        self.prev_head = np.zeros(3)
        self.reset()

    def reset(self):
        s = self.size
        self.pos = arr(0, 0, 0)
        self.face_dir = 0.0            # angle a: facing world (sin a, 0, -cos a)
        self.hip = .935 * s
        self.lean = 0.0; self.twist = 0.0; self.side_tilt = 0.0
        self.head = [0.0, 0.0, 0.0]    # yaw, pitch(+ down), tilt
        self.feet = None               # None = standing, else [(x, z) world for L, R]
        self.foot_y = 0.0
        self.hands = {}                # side -> ("local"|"world", point, power, pointing)
        self.mouth = 0.0; self.blink = 0.0; self.smile = 0.0
        self.visible = True
        self.hold = None               # prop drawn between the hands
        self.cap_lift = 0.0
        self.post = None               # (R, pivot, offset): whole-body transform (lying down, mid-air spin)

    # --- placement
    def place(self, x, z, facing=None, at=None):
        self.pos = arr(x, 0, z)
        if at is not None:
            dx, dz = at[0] - x, at[1] - z
            self.face_dir = atan2(dx, -dz)
        elif facing is not None:
            self.face_dir = facing

    def R(self):
        return yaw(self.face_dir)

    def to_world(self, p):
        """Local (unscaled body units) -> world."""
        return (np.asarray(p) * self.scale) @ self.R() + self.pos

    def to_local(self, p):
        return ((np.asarray(p) - self.pos) @ self.R().T) / self.scale

    def _w(self, p):
        return np.asarray(p) @ self.R() + self.pos

    def sit_on(self, seat_top):
        self.hip = (seat_top + .1) / self.scale

    def neck_world(self):
        R = self.R()
        up = rot_xyz(self.lean, self.twist, self.side_tilt) @ R
        n = arr(0, .575 + .02, -.037) @ up + arr(0, self.hip, 0) @ R
        return n * self.scale + self.pos

    def head_world(self):
        h = self.neck_world() + arr(0, .2 * self.scale, 0)
        if self.post is not None:
            Rp, piv, off = self.post
            h = (h - piv) @ Rp + piv + off
        return h

    def lie_face_down(self, x, z, head_toward):
        """Flat on the floor, face down, head pointing at head_toward (x, z)."""
        self.place(x, z, at=head_toward)
        self.hip = .935
        self.hands = {-1: ("local", arr(-.3, .35, -.05), 0, 0), 1: ("local", arr(.3, .35, -.05), 0, 0)}
        a = -pi / 2                                    # pitch forward 90 degrees about the body's own x axis
        Rb = self.R()
        ax = Rb[0]                                     # body right axis in world
        K_ = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        Rr = np.eye(3) + sin(a) * K_ + (1 - cos(a)) * K_ @ K_
        self.post = (Rr.T, self.pos.copy(), arr(0, .2, 0))
        self.head = [1.35, 0.0, 0.0]                   # cheek on the floor, face turned to the side

    # --- build geometry for this frame
    def build(self, t, dt):
        if not self.visible:
            return
        start = len(L.GEO)
        self._build(t, dt)
        sc = self.scale
        for i in range(start, len(L.GEO)):
            p, c, n, m = L.GEO[i]
            p = (p - self.pos) * sc + self.pos
            if self.post is not None:
                Rp, piv, off = self.post
                p = (p - piv) @ Rp + piv + off
                n = (n @ Rp).astype(np.float32)
            L.GEO[i] = (p, c, n, m)

    def _build(self, t, dt):
        s = self.size
        R = self.R()
        L.S["local"] = True
        L.S["R"], L.S["origin"] = R, self.pos
        L.set_mat(MAT_ID["cloth"])
        hip = self.hip
        upR = rot_xyz(self.lean, self.twist, self.side_tilt)     # upper-body rotation, local
        # ---------------- legs (IK to planted feet)
        for i, side in enumerate((-1, 1)):
            hippt = arr(.112 * side * self.belly, hip - .02, .01)
            if self.feet is None:
                foot = arr(.13 * side, self.foot_y, -.02)
            else:
                ft = self.feet[i]
                foot = self.to_local(arr(ft[0], ft[2] if len(ft) > 2 else self.foot_y, ft[1]))
            ankle = foot + arr(0, .112, 0)
            knee, ankle = two_bone(hippt, ankle, .416 * s, .416 * s, arr(.12 * side, 0, -1))
            path = [ankle + arr(0, -.06, 0), ankle, ankle * .78 + knee * .22, ankle * .65 + knee * .35, knee,
                    knee * .85 + hippt * .15, knee * .72 + hippt * .28, hippt, hippt + [0, .055, 0]]
            L.cloth(path, np.array([.126, .144, .137, .124, .132, .139, .129, .132, .087]) * (1 + .15 * (self.belly - 1)), self.pants, 1.06, 0, side)
            if self.look == "W":
                q = knee * .5 + hippt * .5; x = side * .124
                L.flap([q + [x * .68, .099, -.123], q + [x * 1.25, .098, -.029], q + [x * 1.21, -.081, -.023], q + [x * .71, -.093, -.119]], self.pants)
            # shoe on the floor, pointing where the knee points
            kdir = knee - hippt; az = atan2(kdir[0], -kdir[2]) * .3 + .1 * side
            base = self._w(arr(ankle[0], ankle[1] - .112, ankle[2]))
            L.S["local"] = False
            L.set_mat(MAT_ID["cloth"])
            L.sneaker(base, yaw(self.face_dir + az * -1), sole=paper * .71 if self.look in "KW" else arr(60, 50, 44),
                      upper=paper if self.look in "KW" else arr(70, 56, 46))
            L.S["local"] = True; L.S["R"], L.S["origin"] = R, self.pos
        # ---------------- pelvis + torso (in the upper-body frame)
        L.oval([0, hip - .022, 0], np.array([.222, .144, .157]) * [self.belly, 1, self.belly], self.pants, 24)
        L.S["R"] = upR @ R
        L.S["origin"] = arr(0, hip, 0) @ R + self.pos
        torso = [[0, k, 0] for k in [-.084, -.051, .09, .222, .39, .49, .527, .578]]
        rad = np.array([.214, .238, .232, .212, .235, .247, .204, .093])
        rad = rad * np.array([1, 1, 1 + .25 * (self.belly - 1), 1 + .35 * (self.belly - 1), 1 + .2 * (self.belly - 1), 1, 1, 1])
        L.cloth(torso, rad, self.shirt, .738 * (1 + .2 * (self.belly - 1)), 2, 1)
        sh_y = .575
        neck = arr(0, sh_y + .02, -.037)
        L.set_mat(MAT_ID["skin"])
        L.tube(neck - [0, .104, 0], neck + [0, .113, 0], .069, self.skin)
        L.set_mat(MAT_ID["cloth"])
        L.neckline(1 if self.look == "W" else 0, sh_y, self.shirt)
        if self.look == "W":
            L.flap([[-.108, .155, -.169], [.108, .155, -.169], [.179, .012, -.149], [-.179, .012, -.149]], self.shirt * .93)
        else:
            for yy in np.arange(.015, .37, .083):
                L.oval([0, yy, -.178 * self.belly], [.009] * 3, hair, 8)
            L.tube([0, -.04, -.174 * self.belly], [0, sh_y - .163, -.177 * self.belly], .003, hair)
        if "cardigan" in self.extras:
            for yy in np.arange(.02, .4, .09):
                L.oval([0, yy, -.205 * self.belly], [.014] * 3, arr(90, 70, 50), 8)
            L.tube([0, -.05, -.2 * self.belly], [0, sh_y - .14, -.195 * self.belly], .006, arr(120, 96, 70))
        if "tie" in self.extras:
            L.flap([[-.035, .55, -.2], [.035, .55, -.2], [.055, .08, -.25], [-.055, .08, -.25]], arr(150, 46, 46))
        if "apron" in self.extras:
            L.curve([[-.12, .5, -.2], [-.16, .2, -.235], [-.15, -.05, -.24]], .004, lead)
        # ---------------- arms (IK to hand targets)
        for side in (-1, 1):
            sh = arr(side * .207 * (1 + .3 * (self.belly - 1)), sh_y - .074, 0)
            mode, pt, power, pointing = self.hands.get(side, ("local", None, 0.0, 0.0))
            if pt is None:
                hand = sh + arr(side * .08, -.54, .02)
            elif mode == "world":
                hand = (self.to_local(pt) - arr(0, hip, 0)) @ upR.T
            else:
                hand = np.asarray(pt, float)
            elbow, hand = two_bone(sh, hand, .298, .262, arr(side * .7, -.35, .55))
            L.set_mat(MAT_ID["cloth"])
            L.S["expressive"] = power
            L.cloth([hand * .72 + elbow * .28, hand * .65 + elbow * .35, elbow * .78 + hand * .22, elbow, elbow * .51 + sh * .49, sh, sh + [-.036 * side, .048, 0]],
                    [.064, .095, .092, .102, .092, .085, .064], self.shirt, 1, 1, side)
            L.oval(sh - [side * .022, .003, 0], [.099, .07, .093], self.shirt, 16)
            L.set_mat(MAT_ID["skin"])
            L.fingers(hand, elbow, side, power, pointing, skin=self.skin)
        if self.hold is not None:
            self.hold(self)
        # ---------------- head
        hy, hp, ht = self.head
        Rh = rot_xyz(hp, hy, ht) @ L.S["R"]
        neck_w = neck @ L.S["R"] + L.S["origin"]
        # loc spring: tips lag behind head motion
        hw = neck_w.copy()
        vel = (hw - self.prev_head) / max(dt, 1e-3) if dt > 0 else np.zeros(3)
        self.prev_head = hw
        lag = self.loc_spring.step(-np.clip(vel, -3, 3) * .025, dt if dt > 0 else 1 / 24)
        self.face_geo(Rh, neck_w, t, lag)
        L.S["local"] = False

    def face_geo(self, T, neck, t, lag):
        """Codex's face(): Kim's drawing projected onto a rounded head; plus mouth, blink, hair, cap."""
        L.S["local"] = False
        def pt(x, y, z): return arr(x, y, z) @ T + neck
        tf = (T, neck)
        ang = np.linspace(-pi, pi, 226)[None, :]; v = np.linspace(0, 1, 169)[:, None]
        rad = np.interp(v, [0, .038, .12, .235, .45, .63, .78, .905, 1], [.021, .047, .097, .137, .154, .158, .148, .12, .002])
        rad = cv.GaussianBlur(rad, (1, 13), 2)
        x = np.sin(ang) * rad; y = .014 + .379 * v; z = -np.cos(ang) * rad * 1.06 - .119 * (1 - v) ** 4
        z = z - .013 * np.exp(-((v - .324) / .078) ** 2 - (ang / .161) ** 2)
        a0, b0, c0, d0, e0, ey, mv, guard = self.layout
        tx = a0 + b0 * x
        ty = c0 - d0 * v - e0 * x
        eyl = ey - (72 * x if self.look == "W" else 0)
        ty = ty + self.blink * np.clip((ty - eyl) * 2.8, -22, 22) * np.exp(-((ty - eyl) / 24) ** 2)
        # mouth: open the drawn lips with the voice (Codex's syllable code, driven by real amplitude)
        mouth = (v - (mv + (.38 * x + 1.56 * x * x if self.look == "W" else .9 * x * x)))
        lips = np.clip(1 - ((x - (.013 if self.look == "W" else 0)) / .05) ** 2, 0, 1)
        opening = self.mouth * lips
        y = y - .014 * opening * np.exp(-((mouth + .026) / .076) ** 2) * np.clip(.5 - mouth * 98, 0, 1)
        tx, ty = np.broadcast_arrays(tx, ty)
        img = self.face_img
        ink = cv.remap(img, tx.astype("f"), ty.astype("f"), cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE).astype("f")
        mix = np.clip((1.03 - abs(ang)) * 9, 0, 1) * np.clip((.703 - v) * 20, 0, 1)
        mix *= np.clip((1.09 - abs(ang) - .56 * np.clip((.304 - v) * 4, 0, 1)) * 8, 0, 1)
        mix *= np.clip((tx - 91) / 17, 0, 1) * np.clip((guard - tx) / 12, 0, 1)
        value = 1 - mix * np.clip((212 - ink) / 108, 0, .98)
        if self.look == "W":
            value *= 1 - .66 * np.clip((.097 - v) * 25, 0, 1) * np.clip((.72 - abs(ang)) * 7, 0, 1)
        else:
            value *= 1 - .38 * np.clip((abs(ang) - .87) * 6, 0, 1) * np.clip((v - .39) * 9, 0, 1)
        value *= 1 - .12 * np.exp(-((v - .634) / .055) ** 2)
        value *= 1 - .85 * np.clip((opening * .016 - abs(mouth)) * 210, 0, 1)
        p = vec(x, y, z)
        n = norm(cv.GaussianBlur(np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1)), (7, 11), 2))
        L.set_mat(MAT_ID["skin"])
        tint = self.skin / 247.0
        L.draw(p @ T + neck, value[..., None] * paper * tint, n @ T)
        for b in [-1, 1]:
            L.oval([b * .155, .145, -.005], [.022, .04, .026], self.skin * .9, 14, tf)
        L.set_mat(MAT_ID["hair"])
        lx, ly, lz = lag
        if self.look == "W":
            for i, an in enumerate(np.linspace(.97, 5.31, 16)):
                path = [pt(.154 * sin(an), .279, -.15 * cos(an)), pt(.174 * sin(an), .15, -.16 * cos(an)),
                        pt(.193 * sin(an) + .024 * sin(7 * t + i) + lx, .012 + .045 * sin(i * 8) + ly, -.183 * cos(an) + lz)]
                L.lock(path, .018, arr(86, 79, 77) + 13 * cos(i * 2), i)
            L.set_mat(MAT_ID["cloth"])
            cl = self.cap_lift
            tf = (T, neck + arr(0, cl, 0) @ T)
            neck = neck + arr(0, cl, 0) @ T
            def pt(x, y, z): return arr(x, y, z) @ T + neck
            if cl > .05:                       # what the barber did: half a haircut
                L.set_mat(MAT_ID["skin"])
                L.oval(arr(.06, .33, .01) @ T + neck - arr(0, cl, 0) @ T, [.13, .09, .15], self.skin * .92, 16, (T, np.zeros(3)))
                L.set_mat(MAT_ID["cloth"])
            L.section([[0, q, 0] for q in [.239, .29, .36, .41, .428]], [.194, .191, .172, .102, .003], paper, 1.04, 36, tf)
            u = np.linspace(-1, 1, 47)[None, :]; s = np.linspace(0, 1, 10)[:, None]
            pp = vec(.174 * u * (1 + .06 * s), .271 - .02 * u * u - .012 * s, -.19 * np.sqrt(1 - .8 * u * u) - s * (.161 - .129 * u * u))
            L.draw(pp @ T + neck, paper, norm(np.cross(np.gradient(pp, axis=1), np.gradient(pp, axis=0))) @ T)
            L.curve((pp[-1, ::4] @ T + neck).tolist(), .0022, hair)
            L.oval([0, .428, 0], [.021, .011, .021], hair, 10, tf)
            for an in [-.78, 0, .78]:
                L.curve([pt(rr * sin(an), q, -rr * cos(an)) for q, rr in [(.248, .201), (.36, .181), (.41, .108), (.428, .005)]], .0019, hair)
        elif self.look == "K":
            L.oval([0, .329, .002], [.156, .084, .161], arr(69, 62, 61), 20, tf)
            for i in range(39):
                an = i * 2.4 + .14 * sin(t * 6 + i) * .21; rr = .19 + .038 * sin(i * 11)
                length = .271 + .049 * sin(i * 13) + .012 * sin(10 * t + i)
                if i > 22: rr *= .94; length += .132
                path = [pt(.044 * sin(an), .398, .044 * cos(an)), pt(.132 * sin(an + .49), .526 + .055 * sin(i * 5), .132 * cos(an + .49)),
                        pt(rr * sin(an - .18), .431, rr * cos(an - .18)), pt((rr + .019) * sin(an) + lx * 1.5, length + ly, (rr + .019) * cos(an) + lz * 1.5)]
                L.lock(path, .0165, arr(94, 83, 78) + 34 * sin(i), i)
        else:
            hc = arr(*self.extras_color("hair", (226, 222, 214)))
            if "full_hair" in self.extras:
                L.oval([0, .34, .02], [.17, .11, .175], hc, 22, tf)
            else:
                for b in (-1, 1):
                    L.oval([b * .148, .24, .04], [.03, .05, .085], hc, 14, tf)
                L.oval([0, .24, .13], [.11, .05, .035], hc, 14, tf)
            if "headphones" in self.extras:
                for b in (-1, 1):
                    L.oval([b * .17, .16, 0], [.035, .07, .07], arr(40, 40, 44), 14, tf)
                L.curve([pt(.17 * sin(a2), .2 + .2 * cos(a2) ** .5 if cos(a2) > 0 else .2, .0) for a2 in np.linspace(-pi / 2, pi / 2, 9)], .012, arr(40, 40, 44))
            if "cap" in self.extras:
                cc = arr(*getattr(self, "cap_color", (60, 70, 120)))
                L.oval([0, .33, .01], [.18, .11, .18], cc, 22, tf)
                L.section([[0, .3, -.18], [0, .3, -.28]], [.12, .1], cc, .4, 14, tf) if False else None
                u2 = np.linspace(-1, 1, 21)[None, :]; s2 = np.linspace(0, 1, 6)[:, None]
                pp = vec(.15 * u2, .29 + 0 * s2, -.16 - s2 * .12 * np.sqrt(1 - .8 * u2 * u2))
                L.draw(pp @ T + neck, cc * .9, np.broadcast_to(arr(0, 1, 0) @ T, pp.shape))
            if "glasses" in self.extras:
                for b in (-1, 1):
                    L.curve([pt(b * .062 + .04 * sin(a2), .145 + .03 * cos(a2), -.165) for a2 in np.linspace(0, 2 * pi, 12)], .004, lead)
                    L.curve([pt(b * .1, .15, -.16), pt(b * .16, .15, -.05)], .003, lead)
        L.set_mat(MAT_ID["cloth"])

    def extras_color(self, key, default):
        return getattr(self, key + "_color", default)


# ------------------------------------------------------------------ the cast
def make_cast():
    K = Actor("Kolurin", "K", shirt=(244, 231, 209), pants=(184, 176, 168))
    W = Actor("Kuwolskii", "W", shirt=(219, 205, 180), pants=(202, 193, 178))
    O = Actor("Odeh", "G", shirt=(250, 248, 242), pants=(150, 146, 140), skin=(236, 224, 206),
              face=drawn_face(3, age=64, moustache=True, brows=1.1), extras=("apron",))
    O.hair_color = (214, 212, 206)
    D = Actor("Dennis", "G", shirt=(196, 172, 140), pants=(176, 160, 132), skin=(244, 232, 216), belly=1.18,
              face=drawn_face(9, age=78, glasses=True, brows=.8, smile=.6), extras=("cardigan", "glasses"))
    D.hair_color = (236, 234, 228)
    B = Actor("Barber", "G", shirt=(250, 250, 246), pants=(110, 104, 98), skin=(226, 212, 192),
              face=drawn_face(5, age=40, moustache=True, brows=1.4, smile=.8, wrinkles=0), extras=("apron", "full_hair"))
    B.hair_color = (60, 52, 46)
    return {"K": K, "W": W, "O": O, "M": D, "B": B}
