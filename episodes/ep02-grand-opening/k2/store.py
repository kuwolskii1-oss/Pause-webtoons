"""Ron's Mattress Kingdom, grand opening day, 1996 (kit2 set). Lives at x = STORE_X."""
from math import sin, cos, pi
import numpy as np
import codexlib as L
from codexlib import arr
from sets import quad, box, cyl, ball, image_quad, text_image
from render import MAT_ID

STORE_X = 60.0
HERO = (STORE_X, 1.4)                 # the mattress Ron jumps on
SIDE = (STORE_X + 1.9, 1.0)           # the one Kuwolskii sits on


def mattress(x, z, rot=0.0, col=(244, 244, 250), pipe=(70, 110, 190)):
    R = L.yaw(rot)
    fr = (R, np.array([x, 0, z]))
    box([0, .1, 0], [1.5, .2, 2.0], (90, 80, 76), "wood", frame=fr)
    box([0, .34, 0], [1.5, .28, 2.0], col, "cloth", frame=fr)
    for k in range(3):
        box([0, .48, -.6 + k * .6], [1.46, .01, .03], tuple(c * .92 for c in col), "cloth", frame=fr)
    box([0, .205, 0], [1.52, .03, 2.02], pipe, "cloth", frame=fr)
    box([0, .485, 0], [1.52, .02, 2.02], pipe, "cloth", frame=fr)


def balloons(x, z, seed):
    r = np.random.default_rng(seed)
    cols = [(220, 50, 60), (250, 200, 40), (50, 110, 220), (220, 60, 170), (60, 190, 120)]
    for i in range(5):
        h = 2.0 + r.uniform(0, .5)
        px, pz = x + r.uniform(-.35, .35), z + r.uniform(-.35, .35)
        ball([px, h, pz], [.17, .21, .17], cols[(i + seed) % 5], "glass", 16)
        L.S["local"] = False; L.set_mat(MAT_ID["cloth"])
        L.curve([np.array([px, h - .21, pz]), np.array([(px + x) / 2, .9, (pz + z) / 2]), np.array([x, .5, z])], .004, arr(240, 240, 240))


def store():
    X = STORE_X
    carpet = lambda p: .92 + .08 * np.sin(p[..., 0] * 9) * np.sin(p[..., 2] * 9) + .05 * ((np.floor(p[..., 0] / .6) + np.floor(p[..., 2] / .6)) % 2)
    quad([X - 7, 0, -6], [14, 0, 0], [0, 0, 12], (58, 132, 140), "cloth", 50, 50, carpet)
    quad([X - 7, 0, 5], [14, 0, 0], [0, 3.6, 0], (244, 226, 176), "wall", 4, 4)
    quad([X - 7, 0, -6], [0, 0, 11], [0, 3.6, 0], (236, 214, 166), "wall", 4, 4)
    quad([X + 7, 0, 5], [0, 0, -11], [0, 3.6, 0], (236, 214, 166), "wall", 4, 4)
    quad([X - 7, 3.6, -6], [14, 0, 0], [0, 0, 11], (240, 238, 230), "wall", 2, 2)
    for i in range(-2, 3):                                                  # fluorescent panels
        for j in range(3):
            box([X + i * 2.6, 3.58, -1.5 + j * 2.6], [1.2, .02, .5], (255, 255, 248), "emit")
    # banner + store sign
    image_quad([X - 3.2, 2.45, 4.95], [6.4, 0, 0], [0, .9, 0], text_image("GRAND OPENING!", 1600, 220, (210, 30, 40), (255, 236, 120), border=(40, 90, 200)), "paint", (320, 44))
    image_quad([X - 2.6, 1.55, 4.95], [5.2, 0, 0], [0, .6, 0], text_image("RON'S MATTRESS KINGDOM", 1600, 180, (30, 60, 160), (250, 250, 245)), "paint", (320, 36))
    image_quad([X - 6.95, 1.2, 1.0], [0, 0, 2.4], [0, 1.0, 0], text_image("0% APR*", 800, 340, (250, 250, 250), (200, 30, 60), font_px=200), "paint", (120, 50))
    image_quad([X + 6.95, 1.2, 3.2], [0, 0, -2.4], [0, 1.0, 0], text_image("WATERBEDS", 800, 340, (20, 120, 200), (250, 250, 240), font_px=170), "paint", (120, 50))
    # mattresses: the hero one, the side one, rows behind
    mattress(*HERO)
    mattress(*SIDE, rot=.1, col=(250, 236, 236), pipe=(200, 60, 80))
    for i, (x, z) in enumerate([(-3.4, 2.6), (-1.7, 3.4), (0, 3.6), (1.8, 3.4), (3.6, 2.6), (-3.8, .2), (4.2, .4)]):
        mattress(X + x, z, rot=(i % 3 - 1) * .15, col=[(244, 244, 250), (250, 240, 220), (236, 244, 252)][i % 3])
        if i % 2 == 0:
            image_quad([X + x - .25, .52, z - 1.02], [.5, 0, 0], [0, .3, 0], text_image(f"${[199, 299, 149, 399][i % 4]}!", 400, 240, (200, 20, 30), (255, 250, 120)), "paint", (40, 24))
    for k, (x, z) in enumerate([(-2.5, 1.2), (2.9, 2.0), (-.9, 4.2), (4.6, 3.9), (-5, 3.8)]):
        balloons(X + x, z, k)
    # the camera crew's rig
    cx, cz = X - 2.2, -1.4
    for a in (0, 2.1, 4.2):
        L.S["local"] = False; L.set_mat(MAT_ID["metal"])
        L.tube([cx + .35 * cos(a), 0, cz + .35 * sin(a)], [cx, 1.25, cz], .018, arr(50, 50, 54), 6)
    box([cx, 1.4, cz], [.32, .3, .55], (40, 40, 44), "metal")
    cyl([cx, 1.42, cz + .27], [cx + .08, 1.42, cz + .5], .1, (30, 30, 32), "metal", 16)
    ball([cx + .1, 1.42, cz + .52], [.12, .12, .03], (120, 160, 200), "glass", 12)
    box([cx, 1.62, cz - .05], [.06, .1, .1], (200, 30, 30), "emit")              # tally light


def juicebox(c, R):
    box([0, 0, 0], [.07, .1, .045], (250, 170, 40), "paint", frame=(R, c))
    L.S["local"] = False; L.set_mat(MAT_ID["glass"])
    L.tube(np.array([.015, .05, 0]) @ R + c, np.array([.03, .11, -.01]) @ R + c, .004, arr(255, 255, 255), 6)


def boom(hand, tip):
    L.S["local"] = False; L.set_mat(MAT_ID["metal"])
    L.tube(hand, tip, .016, arr(60, 60, 64), 8)
    d = (tip - hand) / np.linalg.norm(tip - hand)
    L.set_mat(MAT_ID["cloth"])
    L.oval(tip + d * .12, [.07, .07, .16], arr(110, 110, 104), 14)


def megaphone(c, R):
    fr = (R, c)
    L.S["local"] = False; L.set_mat(MAT_ID["paint"])
    pts = np.array([[0, 0, 0], [0, 0, -.3]]) @ R + c
    L.tube(pts[0], pts[1], [.04, .12], arr(240, 240, 236), 16)
    box([0, -.08, -.05], [.03, .1, .03], (40, 40, 44), "metal", frame=fr)


def vhs(c, R, label=True):
    box([0, 0, 0], [.19, .025, .1], (30, 30, 32), "metal", frame=(R, c))
    if label:
        box([0, .014, 0], [.15, .002, .06], (244, 240, 230), "paper", frame=(R, c))


def crt(c, R, img=None):
    """A 90s TV on a stand with a VCR under it."""
    fr = (R, c)
    box([0, .35, 0], [.9, .7, .5], (60, 50, 44), "wood", frame=fr)
    box([0, .78, 0], [.48, .06, .36], (30, 30, 32), "metal", frame=fr)
    box([0, 1.08, .05], [.78, .58, .6], (40, 40, 44), "metal", frame=fr)
    if img is not None:
        c0 = np.array([-.33, .84, -.255]) @ R + c
        image_quad(c0, np.array([.66, 0, 0]) @ R, np.array([0, .48, 0]) @ R, img, "screen", (64, 48))
    else:
        box([0, 1.08, -.25], [.66, .48, .01], (70, 90, 130), "screen", frame=fr)
