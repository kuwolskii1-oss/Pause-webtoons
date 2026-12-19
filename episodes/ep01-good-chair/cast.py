"""
Cut-outs of Kolurin and Kuwolskii from the character sheets, for the visual rough.

Each pose is a crop of a sheet (original pixel coordinates). The paper around the
drawing is removed by flood-filling the blank page from the crop's open edges, so
the inside of the drawing stays opaque (cream fill, pencil lines).
Heads are cut at the shoulders, so their bottom edge is left open and is placed
at the bottom of the frame.
"""
import os
import cv2
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))

# name: (sheet, (x0, y0, x1, y1), open edges flood-filled from, mirror)
POSES = {
    # Kolurin: logo-free full body; heads from chars1 cropped above the old chest logo
    "K_body":      ("refs/chars2/chars2-kol-turn-1.jpg", (780, 80, 1350, 1330), "tlrb", False),
    "K_front":     ("refs/chars2/chars2-kol-turn-1.jpg", (180, 90, 680, 1330), "tlrb", False),
    "K_frown":     ("refs/chars1/chars1-kol-expr-2.jpg", (170, 70, 810, 700), "tlr", False),
    "K_glare":     ("refs/chars1/chars1-kol-expr-2.jpg", (900, 70, 1560, 700), "tlr", False),
    "K_smile":     ("refs/chars1/chars1-kol-expr-2.jpg", (1640, 70, 2260, 700), "tlr", False),
    "K_surprised": ("refs/chars1/chars1-kol-expr-2.jpg", (170, 890, 810, 1460), "tlr", False),
    "K_laughing":  ("refs/chars1/chars1-kol-expr-2.jpg", (900, 890, 1560, 1460), "tlr", False),
    "K_focused":   ("refs/chars1/chars1-kol-expr-2.jpg", (1640, 890, 2260, 1460), "tlr", False),
    # Kuwolskii: cap forward; the 3/4 body is mirrored so the two face each other
    "W_body":      ("refs/chars2/chars2-kuw-turn-2.jpg", (790, 110, 1300, 1390), "tlrb", True),
    "W_smirk":     ("refs/chars2/chars2-kuw-expr-2.jpg", (130, 120, 780, 790), "tlr", True),
    "W_grin":      ("refs/chars2/chars2-kuw-expr-2.jpg", (870, 120, 1510, 790), "tlr", True),
    "W_surprised": ("refs/chars2/chars2-kuw-expr-2.jpg", (1650, 120, 2260, 790), "tlr", True),
    "W_serious":   ("refs/chars2/chars2-kuw-expr-2.jpg", (110, 900, 780, 1570), "tlr", True),
    "W_laughing":  ("refs/chars2/chars2-kuw-expr-2.jpg", (870, 920, 1510, 1570), "tlr", True),
}


def cutout(name):
    sheet, (x0, y0, x1, y1), edges, mirror = POSES[name]
    rgb = np.array(Image.open(os.path.join(ROOT, sheet)).convert("RGB"))[y0:y1, x0:x1]
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    paper = np.median(np.concatenate([gray[0], gray[:, 0], gray[:, -1]]))
    ink = (gray < paper - 38).astype(np.uint8)
    closed = cv2.dilate(ink, np.ones((5, 5), np.uint8), iterations=2)   # seal gaps in the outline
    free = (1 - closed).astype(np.uint8)
    h, w = free.shape
    mask = np.zeros((h + 2, w + 2), np.uint8)
    seeds = []
    if "t" in edges: seeds += [(x, 0) for x in range(0, w, 6)]
    if "b" in edges: seeds += [(x, h - 1) for x in range(0, w, 6)]
    side = h if "b" in edges else int(h * 0.7)        # heads: sides only down to the shoulders
    if "l" in edges: seeds += [(0, y) for y in range(0, side, 6)]
    if "r" in edges: seeds += [(w - 1, y) for y in range(0, side, 6)]
    for x, y in seeds:
        if free[y, x] and not mask[y + 1, x + 1]:
            cv2.floodFill(free, mask, (x, y), 2, flags=4 | (1 << 8))
    outside = mask[1:-1, 1:-1].astype(bool)
    alpha = (~outside).astype(np.uint8) * 255
    alpha = cv2.erode(alpha, np.ones((3, 3), np.uint8), iterations=3)  # give back the dilation
    keep = cv2.connectedComponentsWithStats((alpha > 0).astype(np.uint8))
    if keep[0] > 1:                                                     # largest blob only: drops labels, specks
        big = 1 + np.argmax(keep[2][1:, cv2.CC_STAT_AREA])
        alpha[keep[1] != big] = 0
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.2)
    img = Image.fromarray(np.dstack([rgb, alpha]), "RGBA")
    img = img.crop(img.getbbox())
    return img.transpose(Image.FLIP_LEFT_RIGHT) if mirror else img


_cache = {}
def pose(name):
    if name not in _cache:
        _cache[name] = cutout(name)
    return _cache[name]


if __name__ == "__main__":
    import sys
    out = sys.argv[1]
    tiles = [pose(n) for n in POSES]
    H = 420
    tiles = [t.resize((max(1, round(t.width * H / t.height)), H)) for t in tiles]
    W = sum(t.width for t in tiles[:8]) + 20 * 8
    sheet = Image.new("RGB", (max(W, sum(t.width for t in tiles[8:]) + 160), 2 * H + 60), (70, 110, 90))
    x = 10
    for t in tiles[:8]:
        sheet.paste(t, (x, 10), t); x += t.width + 20
    x = 10
    for t in tiles[8:]:
        sheet.paste(t, (x, H + 40), t); x += t.width + 20
    sheet.save(out)
