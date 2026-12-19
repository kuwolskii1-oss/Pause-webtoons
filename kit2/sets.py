"""kit2 sets: the Pause studio and the 1974 barbershop + street, as real geometry (Y up)."""
from math import sin, cos, pi, radians
import numpy as np
import codexlib as L
from codexlib import arr, norm
from render import MAT_ID

SHOP_X = 40.0


def quad(c0, du, dv, col, mat, nu=2, nv=2, shade=None):
    u = np.linspace(0, 1, nu)[None, :, None]; v = np.linspace(0, 1, nv)[:, None, None]
    du, dv = np.asarray(du, float), np.asarray(dv, float)
    p = np.asarray(c0, float) + u * du + v * dv
    n = norm(np.cross(du, dv))
    c = np.broadcast_to(np.asarray(col, float), p.shape).copy()
    if shade is not None:
        c = c * shade(p)[..., None]
    L.S["local"] = False; L.set_mat(MAT_ID[mat]); L.draw(p, c, np.broadcast_to(n, p.shape))


def box(center, size, col, mat, ry=0.0, sub=2, top=None, frame=None):
    """Axis box (optionally yawed by ry degrees, or placed in a (R, origin) frame)."""
    c = np.asarray(center, float); sx, sy, sz = np.asarray(size, float) / 2
    a = radians(ry); R = np.array([[cos(a), 0, -sin(a)], [0, 1, 0], [sin(a), 0, cos(a)]])
    def P(x, y, z):
        p = np.array([x, y, z]) @ R + c
        return p if frame is None else p @ frame[0] + frame[1]
    def D(x, y, z):
        d = np.array([x, y, z], float) @ R
        return d if frame is None else d @ frame[0]
    faces = [((-sx, -sy, -sz), (2 * sx, 0, 0), (0, 2 * sy, 0)),      # front (-z), normal -z
             ((sx, -sy, sz), (-2 * sx, 0, 0), (0, 2 * sy, 0)),        # back
             ((-sx, -sy, sz), (0, 0, -2 * sz), (0, 2 * sy, 0)),       # left
             ((sx, -sy, -sz), (0, 0, 2 * sz), (0, 2 * sy, 0)),        # right
             ((-sx, sy, -sz), (2 * sx, 0, 0), (0, 0, 2 * sz)),        # top
             ((-sx, -sy, sz), (2 * sx, 0, 0), (0, 0, -2 * sz))]       # bottom
    for i, (o, du, dv) in enumerate(faces):
        quad(P(*o), D(*du), D(*dv), top if (i == 4 and top is not None) else col, mat, sub, sub)


def cyl(a, b, r, col, mat, N=24):
    L.set_mat(MAT_ID[mat]); L.S["local"] = False
    L.tube(a, b, r, col, N)
    for end, s in ((a, -1), (b, 1)):
        L.oval(end, [r, .002, r] if abs(np.asarray(b)[1] - np.asarray(a)[1]) > 1e-3 else [r] * 3, col, N)


def ball(c, r, col, mat, N=24):
    L.set_mat(MAT_ID[mat]); L.S["local"] = False
    L.oval(c, r, col, N)


# ------------------------------------------------------------------ studio
def studio():
    """Warm design studio (refs/studio1): back wall with window + pinboard, two desks, the Pause button."""
    wood = (196, 160, 118)
    plank = lambda p: .9 + .1 * np.sin(p[..., 0] * 7.0) * np.sin(p[..., 2] * 1.3 + 1) + .06 * (np.floor(p[..., 0] / .3) % 2)
    quad([-4.5, 0, -6], [9, 0, 0], [0, 0, 10], wood, "wood", 60, 60, plank)
    quad([-4.5, 0, 3.5], [9, 0, 0], [0, 3.4, 0], (236, 224, 200), "wall", 4, 4)
    quad([-4.5, 0, -6], [0, 0, 9.5], [0, 3.4, 0], (228, 214, 190), "wall", 4, 4)   # left wall
    quad([4.5, 0, 3.5], [0, 0, -9.5], [0, 3.4, 0], (228, 214, 190), "wall", 4, 4)  # right wall
    quad([-4.5, 3.4, -6], [9, 0, 0], [0, 0, 9.5], (240, 234, 222), "wall", 2, 2)   # ceiling
    # window (bright sky, mullions) on the back wall
    quad([.3, 1.0, 3.48], [2.6, 0, 0], [0, 1.8, 0], (232, 240, 236), "emit", 2, 2)
    for x in (.3, 1.6, 2.9):
        box([x, 1.9, 3.44], [.07, 1.86, .06], (96, 74, 58), "wood")
    for y in (1.0, 1.9, 2.8):
        box([1.6, y, 3.44], [2.66, .07, .06], (96, 74, 58), "wood")
    # pinboard with sketches
    box([-1.6, 2.0, 3.47], [2.2, 1.1, .03], (200, 170, 130), "wall")
    for i, (x, y) in enumerate([(-2.3, 2.2), (-1.8, 1.8), (-1.2, 2.25), (-.9, 1.75), (-2.1, 1.7), (-1.4, 1.95)]):
        box([x, y, 3.44], [.34, .26, .01], (250, 246, 236), "paper")
    # desks + monitors + keyboards
    for x in (-1.1, .6):
        box([x, .74, 2.75], [1.5, .05, .8], (150, 112, 80), "wood")
        for s in (-1, 1):
            box([x + s * .68, .37, 2.75], [.05, .74, .7], (60, 60, 64), "metal")
        box([x, 1.12, 2.97], [.72, .44, .04], (40, 44, 52), "screen")
        box([x, 1.12, 2.95], [.66, .38, .01], (60, 96, 110), "screen")
        box([x, .86, 3.02], [.06, .24, .06], (60, 60, 64), "metal")
        box([x, .78, 2.55], [.44, .02, .15], (90, 90, 96), "metal")
        box([x + .45, .8, 2.55], [.08, .07, .08], (200, 90, 60), "skin")        # mug
    # the Pause button sculpture
    box([3.2, .4, 2.4], [.7, .8, .7], (214, 200, 172), "wall")
    ball([3.2, 1.32, 2.4], [.5] * 3, (192, 108, 58), "copper", 40)
    for s in (-1, 1):
        box([3.2 + s * .12, 1.32, 1.92], [.1, .42, .06], (110, 56, 30), "copper")
    # plants
    for x, z in [(-3.9, 3.0), (2.4, 3.1), (-3.9, -2.2)]:
        cyl([x, 0, z], [x, .44, z], .2, (180, 90, 60), "wall")
        for j in range(6):
            ball([x + cos(j * 1.3) * .16, .7 + j * .11, z + sin(j * 1.3) * .16], [.21, .24, .21], (96, 140, 84), "cloth", 14)
    # rug + door frame
    L.set_mat(MAT_ID["cloth"]); L.S["local"] = False
    a = np.linspace(-pi, pi, 48)[None, :]; r = np.linspace(0, 1, 4)[:, None]
    p = np.stack(np.broadcast_arrays(-.2 + 1.8 * r * np.sin(a), .004 + 0 * a, .6 + 1.3 * r * np.cos(a)), -1)
    L.draw(p, (214, 150, 96), np.broadcast_to(arr(0, 1, 0), p.shape))
    box([-4.45, 1.07, -.68], [.05, 2.2, 1.1], (90, 70, 56), "wood")


def office_chair(pos, yaw_deg, recline=0.0, good=False):
    """Swivel chair (dynamic: swivel + recline). Returns the seat top height."""
    R = L.yaw(radians(yaw_deg))
    o = np.array([pos[0], 0, pos[1]])
    c = (56, 92, 74) if good else (70, 70, 76)
    fr = (R, o)
    cyl(np.array([0, .05, 0]) @ R + o, np.array([0, .42, 0]) @ R + o, .035, (150, 150, 156), "metal", 10)
    for i in range(5):
        aa = i * 2 * pi / 5
        box([cos(aa) * .2, .05, sin(aa) * .2], [.4, .04, .05], (120, 120, 126), "metal", ry=-i * 72, frame=fr)
    w, d = (.58, .55) if good else (.48, .46)
    box([0, .47, 0], [w, .12, d], c, "leather", frame=fr)
    # backrest pivots at the rear of the seat
    b = radians(recline)
    Rb = np.array([[1, 0, 0], [0, cos(b), sin(b)], [0, -sin(b), cos(b)]])
    hinge = np.array([0, .5, d / 2 - .02])
    frb = (Rb @ R, hinge @ R + o)
    bh = .85 if good else .55
    box([0, bh / 2, .05], [w - .02, bh, .12], c, "leather", frame=frb)
    if good:
        box([0, bh + .1, .05], [.36, .2, .14], c, "leather", frame=frb)
        for s in (-1, 1):
            box([s * .31, .63, .02], [.08, .06, .42], c, "leather", frame=fr)
    return .53


def door(pos_z, angle_deg):
    """Studio door on the left wall (hinged at z = pos_z)."""
    R = L.yaw(radians(angle_deg))
    o = np.array([-4.42, 0, pos_z])
    box([.03, 1.05, -.48], [.06, 2.1, .96], (136, 96, 64), "wood", frame=(R, o))
    ball(np.array([.08, 1.0, -.85]) @ R + o, [.035] * 3, (210, 190, 120), "metal", 10)


def lunchbox(c, R, lid=True):
    box([0, 0, 0], [.26, .1, .18], (96, 150, 200), "leather", frame=(R, c))
    if lid:
        box([0, .055, 0], [.265, .02, .185], (236, 236, 230), "paper", frame=(R, c))


# ------------------------------------------------------------------ 1974
def shop(sign_tilt=0.0, sign_fallen=False):
    X = SHOP_X
    quad([X - 20, -.01, -8], [40, 0, 0], [0, 0, 6], (110, 104, 98), "wall", 20, 4)          # road
    for i in range(-6, 7):
        quad([X + i * 3 - .7, .0, -5.06], [1.4, 0, 0], [0, 0, .12], (232, 220, 170), "paint")
    quad([X - 20, .12, -2], [40, 0, 0], [0, 0, 2], (196, 188, 176), "wall", 20, 2,
         lambda p: .92 + .08 * ((np.floor(p[..., 0] / .9) + np.floor(p[..., 2] / .9)) % 2))   # sidewalk
    box([X, .06, -2.0], [40, .12, .08], (170, 162, 150), "wall")                                  # kerb
    quad([X - 20, .12, -10.2], [40, 0, 0], [0, 0, 1.6], (196, 188, 176), "wall", 10, 2)
    box([X, 3, -10.6], [40, 6, .8], (150, 96, 76), "wall")
    for i in range(-6, 7):
        box([X + i * 3, 3.2, -10.18], [1.2, 1.4, .04], (90, 110, 120), "glass")
    brick = (176, 118, 92)
    bshade = lambda p: .93 + .07 * ((np.floor(p[..., 1] / .09) % 2) * (np.floor(p[..., 0] / .22) % 2))
    # front wall with big window + door
    for cx, w in ((X - 3.6, 2.0), (X + 1.3, .4), (X + 3.7, 2.0)):
        quad([cx - w / 2, 0, 0], [w, 0, 0], [0, 4.4, 0], brick, "wall", 6, 30, bshade)
    quad([X - 4.6, 3.0, 0], [9.2, 0, 0], [0, 1.4, 0], brick, "wall", 20, 10, bshade)
    quad([X - 2.9, 0, 0], [3.6, 0, 0], [0, .6, 0], brick, "wall", 10, 4, bshade)
    box([X - 1.1, .62, -.08], [3.7, .06, .3], (236, 230, 214), "paint")
    box([X - 1.1, 2.98, -.08], [3.7, .06, .3], (236, 230, 214), "paint")
    for x in (X - 2.95, X + .75):
        box([x, 1.8, -.04], [.08, 2.4, .12], (236, 230, 214), "paint")
    quad([X + 1.5, 2.4, 0], [1.2, 0, 0], [0, .6, 0], brick, "wall", 4, 4, bshade)
    box([X + 2.1, 1.2, -.02], [1.2, 2.4, .06], (74, 104, 90), "wood")
    box([X + 2.1, 1.6, -.06], [.7, .9, .02], (150, 180, 186), "glass")
    # barber pole
    cyl([X + 3.0, 1.2, -.3], [X + 3.0, 2.4, -.3], .09, (246, 244, 238), "glass")
    for i in range(6):
        cyl([X + 3.0, 1.25 + i * .19, -.3], [X + 3.0, 1.3 + i * .19, -.3], .095, (200, 50, 44) if i % 2 else (50, 80, 170), "paint")
    # inside
    tile = lambda p: np.where(((np.floor(p[..., 0] / .5) + np.floor(p[..., 2] / .5)) % 2) == 0, 1.0, .3)
    quad([X - 4.6, .0, 0], [9.2, 0, 0], [0, 0, 5], (232, 226, 210), "floor_gloss", 37, 21, tile)
    quad([X - 4.6, 0, 5], [9.2, 0, 0], [0, 4.4, 0], (196, 208, 186), "wall", 4, 4)
    quad([X - 4.6, 0, 0], [0, 0, 5], [0, 4.4, 0], (196, 208, 186), "wall", 4, 4)
    quad([X + 4.6, 0, 5], [0, 0, -5], [0, 4.4, 0], (196, 208, 186), "wall", 4, 4)
    quad([X - 4.6, 4.4, 0], [9.2, 0, 0], [0, 0, 5], (236, 232, 220), "wall", 2, 2)
    box([X, 1.7, 4.9], [1.8, 1.2, .04], (200, 214, 220), "glass")                                # mirror
    box([X, .85, 4.6], [2.2, .08, .5], (150, 112, 80), "wood")
    box([X, .42, 4.6], [2.2, .84, .48], (130, 96, 70), "wood")
    box([X + .7, 1.0, 4.6], [.4, .24, .2], (120, 70, 50), "wood")                                # radio
    cyl([X - .6, .89, 4.6], [X - .6, 1.17, 4.6], .11, (190, 210, 214), "glass")                  # sweets jar
    for i in range(6):
        ball([X - .6 + (i % 3 - 1) * .05, .95 + (i // 3) * .06, 4.6], [.03] * 3, (220, 80, 120) if i % 2 else (240, 200, 60), "glass", 8)
    # barber chair (red, faces the window)
    bx, bz = X - .2, 2.1
    cyl([bx, 0, bz], [bx, .2, bz], .3, (200, 200, 206), "metal")
    cyl([bx, .2, bz], [bx, .5, bz], .08, (200, 200, 206), "metal")
    box([bx, .55, bz], [.6, .14, .6], (176, 40, 40), "leather")
    box([bx, 1.0, bz + .3], [.58, .8, .14], (176, 40, 40), "leather")
    for s in (-1, 1):
        box([bx + s * .33, .75, bz], [.1, .08, .5], (176, 40, 40), "leather")
    box([bx, .25, bz - .48], [.4, .04, .2], (200, 200, 206), "metal")
    # waiting bench along the window side
    box([X - 2.3, .45, 2.6], [1.8, .08, .5], (130, 86, 54), "wood")
    box([X - 2.3, .8, 2.86], [1.8, .6, .06], (130, 86, 54), "wood")
    for s in (-1, 1):
        box([X - 2.3 + s * .8, .22, 2.6], [.05, .44, .45], (60, 60, 64), "metal")
    ball([X, 4.1, 2.5], [.25, .15, .25], (250, 236, 190), "emit", 16)
    # the hand-painted sign (dynamic: it falls later)
    sign(sign_tilt, sign_fallen)


SIGN_LETTERS = "ODEH  BARBER"


def sign(tilt=0.0, fallen=False):
    X = SHOP_X
    a = radians(tilt)
    if fallen:
        R = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]); o = np.array([X + 1.4, .16, -.9])
    else:
        R = np.array([[cos(a), sin(a), 0], [-sin(a), cos(a), 0], [0, 0, 1]]); o = np.array([X - 2.9, 3.2, -.2])
    fr = (R, o)
    box([2.9, .3, 0], [5.8, .72, .08], (236, 226, 196), "paint", frame=fr)
    cols = [(196, 60, 46), (40, 84, 150), (214, 150, 40)]
    for i, ch in enumerate(SIGN_LETTERS):
        if ch == " ":
            continue
        x = .55 + i * .44; y = .3 + (.05 if i % 3 == 1 else -.02)
        letter(ch, x, y, .44 + (i % 2) * .05, cols[i % 3], fr, (-6, 4, -2)[i % 3])


_STROKES = {  # crude brush strokes per letter in a 1x1 box (x right, y up)
    "O": [[(.5 + .42 * cos(t), .5 + .45 * sin(t)) for t in np.linspace(0, 2 * pi, 14)]],
    "D": [[(.12, 0), (.12, 1)], [(.12, 1), (.6, .95), (.88, .6), (.88, .4), (.6, .05), (.12, 0)]],
    "E": [[(.85, 1), (.15, 1), (.15, 0), (.85, 0)], [(.15, .52), (.7, .52)]],
    "H": [[(.15, 0), (.15, 1)], [(.85, 0), (.85, 1)], [(.15, .5), (.85, .5)]],
    "B": [[(.15, 0), (.15, 1), (.65, .98), (.8, .78), (.62, .54), (.15, .52)], [(.62, .54), (.88, .3), (.7, .03), (.15, 0)]],
    "A": [[(.08, 0), (.5, 1), (.92, 0)], [(.25, .4), (.75, .4)]],
    "R": [[(.15, 0), (.15, 1), (.7, .97), (.85, .75), (.65, .52), (.15, .5)], [(.5, .5), (.9, 0)]],
}


def letter(ch, x, y, s, col, fr, rot):
    L.set_mat(MAT_ID["paint"] if "paint" in MAT_ID else MAT_ID["wall"]); L.S["local"] = False
    a = radians(rot)
    for stroke in _STROKES.get(ch, []):
        pts = []
        for px, py in stroke:
            dx, dy = (px - .5) * s * .8, (py - .5) * s
            dx, dy = dx * cos(a) - dy * sin(a), dx * sin(a) + dy * cos(a)
            pts.append(np.array([x + dx, y + dy, -.05]) @ fr[0] + fr[1])
        L.curve(pts, .028 * s / .44, col)


def image_quad(c0, du, dv, img, mat="paint", res=(240, 60)):
    """A quad whose vertex colours sample an image (banners, signs, screens, posters)."""
    import cv2 as cv
    im = np.asarray(img, np.float32)
    if im.ndim == 2:
        im = np.repeat(im[..., None], 3, -1)
    nu, nv = res
    small = cv.resize(im[..., :3], (nu, nv), interpolation=cv.INTER_AREA)[::-1]   # v goes up
    u = np.linspace(0, 1, nu)[None, :, None]; v = np.linspace(0, 1, nv)[:, None, None]
    du, dv = np.asarray(du, float), np.asarray(dv, float)
    p = np.asarray(c0, float) + u * du + v * dv
    n = norm(np.cross(du, dv))
    L.S["local"] = False; L.set_mat(MAT_ID[mat]); L.draw(p, small.astype(np.float32), np.broadcast_to(n, p.shape))


def text_image(text, w=1200, h=200, fg=(200, 40, 40), bg=(250, 240, 200), font_px=150, bold=True, border=None):
    from PIL import Image, ImageDraw, ImageFont
    f = "/usr/share/fonts/opentype/inter/InterDisplay-" + ("Black.otf" if bold else "Bold.otf")
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(f, font_px)
    while d.textlength(text, font=font) > w * .92 and font_px > 10:
        font_px -= 4; font = ImageFont.truetype(f, font_px)
    d.text((w / 2, h / 2), text, font=font, fill=fg, anchor="mm")
    if border:
        d.rectangle([4, 4, w - 5, h - 5], outline=border, width=8)
    return np.array(img)
