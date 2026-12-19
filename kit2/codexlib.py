"""
Codex's character primitives (from codex/over-the-counter, reverse.py), kept as close to the
original as possible. The one change: draw() no longer rasterizes on the spot with a baked
light; it collects geometry (position, albedo with Kim's graphite folds, normal, material)
so kit2's renderer can light it properly (shadows, AO, bounce, reflections).

Coordinates: Y up, metres. A character's front is -Z in its local frame.
"""
import base64, os
from math import sin, cos, pi
import numpy as np
import cv2 as cv

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


def arr(*a): return np.array(a, float)
def norm(v): return v / np.maximum(1e-8, np.linalg.norm(v, axis=-1, keepdims=True))
def vec(*a): return np.stack(np.broadcast_arrays(*a), -1)
def yaw(a): return np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]])
def ease(t):
    t = max(0, min(1, t)); return t * t * (3 - 2 * t)


def source(n):
    return cv.imdecode(np.frombuffer(base64.b64decode(open(os.path.join(ASSETS, n + ".txt")).read()), np.uint8), 0)


paper = arr(247, 243, 230); lead = arr(66, 55, 55); hair = arr(126, 109, 96)

# ------------------------------------------------------------------ geometry collector
GEO = []                 # list of (p[n,m,3], col[n,m,3], nrm[n,m,3], mat)
S = dict(local=False, R=np.eye(3), origin=np.zeros(3), mat=0, expressive=0.0, model=0)


def begin():
    GEO.clear()


def set_mat(m): S["mat"] = m


def draw(p, c, n):
    p = np.asarray(p, float); n = np.asarray(n, float)
    if S["local"]:
        p = p @ S["R"] + S["origin"]; n = n @ S["R"]
    c = np.broadcast_to(np.asarray(c, float), p.shape).astype(np.float32)
    GEO.append((p.astype(np.float64), np.ascontiguousarray(c), np.ascontiguousarray(np.broadcast_to(n, p.shape), dtype=np.float32), S["mat"]))


# ------------------------------------------------------------------ Codex primitives (unchanged maths)
def section(path, r, c, sz=1, N=14, rot=None):
    path = np.asarray(path, float)
    a = np.linspace(-pi, pi, N + 1)[None, :]
    v = vec(np.sin(a), 0, -np.cos(a) * sz)
    radius = np.asarray(r, float).reshape(-1, 1, 1)
    p = path[:, None] + v * radius
    tangent = np.gradient(p, axis=0)
    n = norm(np.cross(tangent, vec(np.cos(a), 0, np.sin(a) * sz)))
    if rot is not None:
        p = p @ rot[0] + rot[1]; n = n @ rot[0]
    draw(p, c, n)


def tube(a, b, r, c, N=9):
    a = np.array(a, float); b = np.array(b, float); w = norm(b - a)
    u = norm(np.cross(w, [0, 0, 1] if abs(w[2]) < .85 else [0, 1, 0]))
    v = np.cross(w, u)
    t = np.linspace(0, 2 * pi, N + 1)[None, :, None]
    n = u * np.cos(t) + v * np.sin(t)
    draw(np.stack((a, b))[:, None] + n * np.asarray(r).reshape(-1, 1, 1), c, np.broadcast_to(n, (2, N + 1, 3)))


def oval(pos, r, c, N=14, rot=None):
    a = np.linspace(-pi, pi, N + 1)[None, :]
    b = np.linspace(-pi / 2, pi / 2, N // 2 + 2)[:, None]
    n = vec(np.sin(a) * np.cos(b), np.sin(b), -np.cos(a) * np.cos(b))
    p = np.asarray(pos, float) + n * r
    if rot is not None:
        p = p @ rot[0] + rot[1]; n = n @ rot[0]
    draw(p, c, n)


def curve(pts, r, c):
    for a, b in zip(pts, pts[1:]):
        tube(a, b, r, c)


def lock(path, r, c, phase):
    a, b, d = path[0], path[1], path[-1]
    u = np.linspace(0, 1, 11)[:, None]
    mid = path[2] if len(path) > 3 else .5 * (b + d)
    P = (1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b + 3 * (1 - u) * u * u * mid + u ** 3 * d
    tangent = norm(np.gradient(P, axis=0))
    A = norm(np.cross(tangent, [.8, .12, .58]))
    B = np.cross(tangent, A)
    theta = np.linspace(0, 2 * pi, 10)[None, :, None] + u[:, None, :] * 2
    n = A[:, None, :] * np.sin(theta) + B[:, None, :] * np.cos(theta)
    rad = r * (1 + .12 * np.sin(u * 20 + phase)) * (1 - u ** 4 * .94)
    draw(P[:, None] + n * rad[:, None], c * (.88 + .12 * np.sin(theta * 3 + phase)), n)


sketch = cv.resize(source("kim"), (700, 1043), interpolation=cv.INTER_AREA)


def cloth(path, radii, c, stretch, kind, side):
    """Kim's graphite folds resampled onto shaped garment rings (Codex)."""
    n = 121
    a = np.linspace(-pi, pi, n)[None, :]
    v = np.linspace(0, 1, 124)[:, None]
    pts = np.array(path, float)
    f = np.linspace(0, 1, len(pts))
    mid = np.stack([np.interp(v, f, k) for k in pts.T], -1)
    rad = np.interp(v, f, radii)
    u = np.sin(a) * side
    if kind == 0: folds = [(.077, -1, .17, 1.33), (.19, 1, .11, 1.52), (.33, -1, -.11, 1.21), (.43, 1, -.16, 1.04), (.55, -1, .12, .88), (.81, 1, -.28, 1.18)]
    elif kind == 1: folds = [(.18, -1, .11, 1), (.33, 1, .14, 1.22), (.49, -1, -.12, 1.17), (.61, 1, -.14, 1.41), (.72, -1, .21, .91)]
    else: folds = [(.13, -1, .15, 1.08), (.19, 1, .13, .95), (.33, 1, -.11, .53), (.5, -1, .24, .6), (.72, 1, .15, .36)]
    strength = 0; shade = 0
    for h, k, s, l in folds:
        q = (1 - u * k) / l
        d = (v - h - s * q) / (.006 + .056 * np.maximum(.02, 1 - q))
        fade = np.clip((1 - q) * 5, 0, 1)
        strength += fade * (np.exp(-((d - .71) / .61) ** 2) - .62 * np.exp(-((d + .35) / .56) ** 2))
        shade += fade * (.26 * np.exp(-d * d) + .43 * np.exp(-((d + .33) / .2) ** 2) + .18 * (np.sin(204 * v + 42 * a) > 0) * np.exp(-((d + .49) / .83) ** 2))
    rad = rad * (1 + .023 * np.sin(7 * a + 3 * v) + strength * (.077 if kind != 2 else .044))
    # sweep frame follows the limb (Codex used a fixed vertical frame; bent limbs need a real one)
    # rotation-minimising frame along the limb; identical to Codex's frame when the limb is vertical
    tng = norm(np.gradient(mid[:, 0, :], axis=0))
    bx = np.zeros_like(tng)
    x = arr(1, 0, 0) - tng[0] * tng[0, 0]
    bx[0] = x / max(1e-6, np.linalg.norm(x))
    for i in range(1, len(tng)):
        x = bx[i - 1] - tng[i] * (bx[i - 1] @ tng[i])
        bx[i] = x / max(1e-6, np.linalg.norm(x))
    bz = np.cross(bx, tng)
    pos = mid + (bx[:, None, :] * np.sin(a)[..., None] - bz[:, None, :] * np.cos(a)[..., None] * stretch) * rad[..., None]
    normal = norm(np.cross(np.gradient(pos, axis=0), np.gradient(pos, axis=1)))
    hatching = (np.sin(245 * v + 38 * a) > .24) * np.clip((abs(u) - .42) * .42, 0, .21)
    weavegrain = .028 * np.sin(59 * a - 277 * v) + .021 * np.sin(931 * v + 103 * a)
    shade = shade + hatching + weavegrain
    if kind == 0: shade = shade + .28 * np.exp(-((abs(a) - 1.44) / .033) ** 2)
    draw(pos, c * (1 - np.clip(shade, 0, .82)[..., None]), normal)


def flap(points, tone):
    p = np.array(points, float)
    m = np.array([[p[0], p[1]], [p[3], p[2]]])
    nn = norm(np.cross(p[1] - p[0], p[3] - p[0]))
    draw(m, tone, np.broadcast_to(-nn, m.shape))
    curve(list(points) + [points[0]], .0036, lead)


def fingers(h, e, side, power, pointing, skin=paper):
    axis = norm(h - e)
    back = norm(np.cross(axis, [1, 0, 0]))
    across = norm(np.cross(back, axis))
    oval(h - axis * .038, [.056, .062, .056], skin * .8, 16)
    tube(h - axis * .104, h - axis * .002, [.065, .062], paper * .82, 22)
    for a in np.arange(0, 2 * pi, .34):
        v = back * cos(a) + across * sin(a)
        tube(h - axis * .064 + v * .066, h - axis * .005 + v * .062, .0019, hair, 5)
    tube(h - axis * .007, h, [.063, .063], lead)
    d = norm(.55 * axis + arr(-side * .055 * power, -.55 + .63 * power, -.07))
    back = norm((1 - power) * back + power * norm(np.cross(d, [1, .04, -.18])))
    across = norm(np.cross(back, d))
    root = h + d * .012
    base = root + d * .073
    oval(root + d * .032, [.037, .061, .049], skin * .86, 16)
    for k in range(4):
        offset = back * (k - 1.5) * .022
        curl = pointing * (k > 0)
        p = base + offset * (1 + .24 * power)
        q = p + d * (.039 - .005 * abs(k - 1)) - .007 * side * across
        tip = q + d * (.023 - .003 * abs(k - 1)) - .017 * side * across
        q = q + curl * (-d * .029 - side * .025 * across)
        tip = tip + curl * (-d * .067 - side * .031 * across)
        tube(root + offset * .78, p, [.017, .013], skin * .91)
        tube(p, q, [.013, .011], skin * .92)
        tube(q, tip, [.011, .009], skin * .83)
        oval(tip, [.009] * 3, skin, 8)
    thumb = root - .04 * back
    curve([thumb, thumb + .036 * d - .028 * back, thumb + .071 * d - (.024 + .041 * power) * back - side * .012 * across], .015, skin * .93)


def neckline(j, y, shirt):
    def p(x, h, z): return arr(x, y + h, z)
    if not j:
        flap([p(-.101, 0, -.068), p(.101, 0, -.068), p(.006, -.206, -.194), p(-.006, -.206, -.194)], paper * .65)
        for b in [-1, 1]:
            flap([p(.078 * b, .054, -.07), p(.158 * b, -.03, -.13), p(.141 * b, -.145, -.176), p(.034 * b, -.079, -.178)], shirt)
            flap([p(.034 * b, -.079, -.181), p(.141 * b, -.145, -.18), p(.083 * b, -.137, -.192), p(.004 * b, -.208, -.197)], shirt * .84)
    else:
        oval([0, y - .048, .062], [.251, .105, .207], shirt * .76, 24)
        for b in [-1, 1]:
            path = [p(b * .119, .029, .07), p(b * .178, -.015, -.034), p(b * .15, -.05, -.142), p(b * .08, -.098, -.151), p(0, -.136, -.19)]
            for a, d in zip(path, path[1:]):
                tube(a, d, [.054, .045], shirt * .95, 16)
                oval(a, [.052] * 3, shirt * .95, 14)
            curve([a + [0, .019, -.043] for a in path], .005, hair)
            tube(p(b * .071, -.101, -.206), p(b * .084, -.288, -.202), .005, lead)
            tube(p(b * .084, -.288, -.202), p(b * .086, -.317, -.201), .008, hair)


def sneaker(base, orient, sole=paper * .71, upper=paper):
    """Codex's chunky sneaker, formed on the ground plane (from walker())."""
    saved = S["origin"], S["R"], S["local"]
    S["origin"], S["R"], S["local"] = base, orient, True
    shoe = arr(0, 0, -.066)
    section([shoe + [0, yy, zz] for yy, zz in [(0, 0), (.015, 0), (.047, 0), (.05, 0)]], [.115, .124, .124, .115], sole, 1.71, 26)
    section([shoe + [0, yy, 0] for yy in [.016, .024]], [.125, .125], lead, 1.71, 26)
    section([shoe + [0, yy, zz] for yy, zz in [(.048, 0), (.086, 0), (.103, .018), (.146, .068), (.173, .086)]], [.121, .114, .104, .092, .081], upper, 1.69, 26)
    for b in [-1, 1]:
        curve([shoe + [b * .112, .048, .003], shoe + [b * .102, .097, -.019], shoe + [b * .078, .135, .058]], .009, lead)
        curve([shoe + [b * .1, .054, .095], shoe + [b * .09, .098, .09], shoe + [b * .066, .139, .12]], .005, hair)
    for l in range(4):
        q = shoe + [0, .103 + .013 * l, -.131 + .035 * l]
        curve([q + [-.072, -.012, -.013], q, q + [.072, -.012, -.013]], .0065, lead)
    curve([shoe + [.115 * sin(a), .061 + .029 * cos(a), -.187 * cos(a)] for a in np.linspace(-1.48, 1.48, 11)], .005, hair)
    S["origin"], S["R"], S["local"] = saved
