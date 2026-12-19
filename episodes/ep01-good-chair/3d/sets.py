"""Sets for the 3D rough: the Pause studio and the 1974 barbershop (inside + street)."""
import math
import bpy
from rig import mesh, pivot, mat, R

SHOP_X = 40.0          # the 1974 set lives far from the studio so they never see each other


def text(body, coll, loc, size, color, rot=(90, 0, 0), name="txt", extrude=0.01, font=None):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    cu.extrude = extrude
    if font:
        cu.font = font
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc
    ob.rotation_euler = [R(a) for a in rot]
    ob.data.materials.append(mat(name, color))
    coll.objects.link(ob)
    return ob


def office_chair(name, coll, loc, rotz, *, good=False):
    """Swivel chair. The good chair is big, padded and reclines (pivot 'back')."""
    root = pivot(name, None, loc, coll)
    root.rotation_euler = (0, 0, R(rotz))
    c = (56, 92, 74) if good else (70, 70, 76)
    mesh("cyl", name + ".post.metal", root, (0, 0, 0.22), (0.06, 0.06, 0.4), (150, 150, 156), coll)
    for i in range(5):
        a = i * 72
        mesh("box", f"{name}.leg{i}.metal", root, (math.cos(R(a)) * 0.2, math.sin(R(a)) * 0.2, 0.05),
             (0.4, 0.05, 0.04), (120, 120, 126), coll, rot=(0, 0, a))
    seat = pivot(name + ".seat", root, (0, 0, 0.47), coll)
    mesh("box", name + ".cushion.seat", seat, (0, 0, 0), (0.58 if good else 0.48, 0.55 if good else 0.46, 0.12), c, coll, bevel=0.05)
    back = pivot(name + ".back", seat, (0, 0.26 if good else 0.22, 0.04), coll)
    mesh("box", name + ".backrest.seat", back, (0, 0.04, 0.42 if good else 0.3), (0.56 if good else 0.44, 0.13, 0.85 if good else 0.55), c, coll, bevel=0.06)
    if good:
        mesh("box", name + ".headrest.seat", back, (0, 0.05, 0.95), (0.36, 0.14, 0.2), c, coll, bevel=0.06)
        for s in (-1, 1):
            mesh("box", f"{name}.arm{s}.seat", seat, (s * 0.31, 0.02, 0.16), (0.08, 0.42, 0.06), c, coll, bevel=0.03)
    return root, seat, back


def studio(coll):
    """Warm creative studio after refs/studio1: desks, monitors, the big Pause button, plants, a door."""
    S = {}
    wood, wall, wall2 = (196, 160, 118), (238, 226, 204), (226, 212, 188)
    mesh("box", "st.floor.floor", None, (0, 0, -0.05), (9, 8, 0.1), wood, coll, smooth=False)
    for i in range(-4, 5):
        mesh("box", f"st.plank{i}.plank", None, (i * 0.9, 0, 0.001), (0.01, 8, 0.002), (176, 140, 100), coll, smooth=False)
    mesh("box", "st.backwall.wall", None, (0, 3.5, 1.7), (9, 0.2, 3.4), wall, coll, smooth=False)
    mesh("box", "st.leftwall.wall2", None, (-4.5, 0, 1.7), (0.2, 8, 3.4), wall2, coll, smooth=False)
    mesh("box", "st.rightwall.wall2", None, (4.5, 0, 1.7), (0.2, 8, 3.4), wall2, coll, smooth=False)
    # big window on the back wall
    mesh("box", "st.window.sky", None, (1.6, 3.39, 1.9), (2.6, 0.02, 1.8), (184, 214, 228), coll, smooth=False)
    for x in (0.3, 1.6, 2.9):
        mesh("box", f"st.mull{x}.frame", None, (x, 3.37, 1.9), (0.07, 0.04, 1.86), (90, 70, 56), coll, smooth=False)
    for z in (1.0, 2.8, 1.9):
        mesh("box", f"st.tran{z}.frame", None, (1.6, 3.37, z), (2.66, 0.04, 0.07), (90, 70, 56), coll, smooth=False)
    # pinboard with sketches
    mesh("box", "st.board.cork", None, (-1.6, 3.38, 2.0), (2.2, 0.03, 1.1), (200, 170, 130), coll, smooth=False)
    for i, (x, z) in enumerate([(-2.3, 2.2), (-1.8, 1.8), (-1.2, 2.25), (-0.9, 1.75), (-2.1, 1.7), (-1.4, 1.95)]):
        mesh("box", f"st.sketch{i}.paper", None, (x, 3.36, z), (0.34, 0.01, 0.26), (250, 246, 236), coll, smooth=False)
    # desks against the back wall with monitors
    for i, x in enumerate((-1.1, 0.6)):
        mesh("box", f"st.desk{i}.desk", None, (x, 2.75, 0.74), (1.5, 0.8, 0.05), (150, 112, 80), coll, bevel=0.01)
        for s in (-1, 1):
            mesh("box", f"st.dleg{i}{s}.metal", None, (x + s * 0.68, 2.75, 0.37), (0.05, 0.7, 0.74), (60, 60, 64), coll, smooth=False)
        mesh("box", f"st.mon{i}.screen", None, (x, 2.95, 1.12), (0.72, 0.04, 0.44), (40, 44, 52), coll, bevel=0.01)
        mesh("box", f"st.monstand{i}.metal", None, (x, 3.0, 0.86), (0.06, 0.06, 0.24), (60, 60, 64), coll)
        mesh("box", f"st.kb{i}.metal", None, (x, 2.55, 0.78), (0.44, 0.15, 0.02), (90, 90, 96), coll)
    S["screen"] = bpy.data.objects["st.mon0.screen"] if "st.mon0.screen" in bpy.data.objects else None
    # the Pause button sculpture (copper ball with two bars) on a plinth
    mesh("box", "st.plinth.stone", None, (3.2, 2.4, 0.4), (0.7, 0.7, 0.8), (214, 200, 172), coll, bevel=0.03)
    mesh("ball", "st.pause.copper", None, (3.2, 2.4, 1.32), (1.0, 1.0, 1.0), (192, 108, 58), coll, segs=40)
    for s in (-1, 1):
        mesh("box", f"st.bar{s}.copperdark", None, (3.2 + s * 0.12, 1.92, 1.32), (0.1, 0.06, 0.42), (110, 56, 30), coll, bevel=0.02)
    # plants
    for i, (x, y) in enumerate([(-3.9, 3.0), (2.4, 3.1), (-3.9, -2.2)]):
        mesh("cyl", f"st.pot{i}.pot", None, (x, y, 0.22), (0.4, 0.4, 0.44), (180, 90, 60), coll)
        for j in range(5):
            mesh("ball", f"st.leaf{i}{j}.leaf", None, (x + math.cos(j * 1.3) * 0.18, y + math.sin(j * 1.3) * 0.18, 0.7 + j * 0.12),
                 (0.42, 0.42, 0.5), (96, 140, 84), coll, segs=12)
    # door on the left wall
    S["door"] = pivot("st.doorpiv", None, (-4.38, -0.2, 0), coll)
    mesh("box", "st.door.doorwood", S["door"], (0, -0.48, 1.05), (0.06, 0.96, 2.1), (136, 96, 64), coll, bevel=0.01)
    mesh("ball", "st.knob.metal", S["door"], (0.06, -0.85, 1.0), (0.07, 0.07, 0.07), (210, 190, 120), coll, segs=12)
    mesh("box", "st.doorframe.frame", None, (-4.4, -0.68, 1.07), (0.08, 1.1, 2.2), (90, 70, 56), coll, smooth=False)
    # rug
    mesh("cyl", "st.rug.rug", None, (-0.2, 0.6, 0.006), (3.6, 2.6, 0.01), (214, 150, 96), coll)
    # chairs
    S["good"] = office_chair("goodchair", coll, (-1.1, 1.6, 0), 180, good=True)
    S["wchair"] = office_chair("wchair", coll, (0.6, 1.7, 0), 180)
    return S


def shop(coll):
    """1974: the barbershop front, the street, and the shop inside (one building, real window)."""
    X = SHOP_X
    S = {}
    # street + sidewalk + far side
    mesh("box", "sh.road.road", None, (X, -5.0, -0.06), (40, 6, 0.1), (110, 104, 98), coll, smooth=False)
    mesh("box", "sh.walk.walk", None, (X, -1.0, 0.0), (40, 2.0, 0.12), (190, 182, 170), coll, smooth=False)
    mesh("box", "sh.farwalk.walk", None, (X, -8.6, 0.0), (40, 1.6, 0.12), (190, 182, 170), coll, smooth=False)
    for i in range(-6, 7):
        mesh("box", f"sh.lane{i}.paint", None, (X + i * 3, -5.0, 0.0), (1.4, 0.12, 0.01), (232, 220, 170), coll, smooth=False)
    mesh("box", "sh.farbldg.brick2", None, (X, -10.0, 3), (40, 1.0, 6), (150, 96, 76), coll, smooth=False)
    for i in range(-6, 7):
        mesh("box", f"sh.farwin{i}.glass", None, (X + i * 3, -9.48, 3.2), (1.2, 0.02, 1.4), (90, 110, 120), coll, smooth=False)
    # the building: front wall with a big window and a door
    brick = (176, 118, 92)
    mesh("box", "sh.wallL.brick", None, (X - 3.6, 0.0, 2.2), (2.0, 0.2, 4.4), brick, coll, smooth=False)
    mesh("box", "sh.wallM.brick", None, (X + 1.3, 0.0, 2.2), (0.4, 0.2, 4.4), brick, coll, smooth=False)
    mesh("box", "sh.wallR.brick", None, (X + 3.7, 0.0, 2.2), (2.0, 0.2, 4.4), brick, coll, smooth=False)
    mesh("box", "sh.wallTop.brick", None, (X, 0.0, 3.7), (9.4, 0.2, 1.4), brick, coll, smooth=False)
    mesh("box", "sh.wallLow.brick", None, (X - 1.1, 0.0, 0.3), (3.6, 0.2, 0.6), brick, coll, smooth=False)
    mesh("box", "sh.sill.frame", None, (X - 1.1, -0.08, 0.62), (3.7, 0.3, 0.06), (236, 230, 214), coll, smooth=False)
    mesh("box", "sh.lintel.frame", None, (X - 1.1, -0.08, 2.98), (3.7, 0.3, 0.06), (236, 230, 214), coll, smooth=False)
    mesh("box", "sh.doorTop.brick", None, (X + 2.1, 0.0, 2.7), (1.2, 0.2, 0.6), brick, coll, smooth=False)
    S["door"] = pivot("sh.doorpiv", None, (X + 1.5, -0.05, 0), coll)
    mesh("box", "sh.door.doorwood", S["door"], (0.6, 0, 1.2), (1.2, 0.06, 2.4), (74, 104, 90), coll, smooth=False)
    mesh("box", "sh.doorglass.glass", S["door"], (0.6, -0.04, 1.6), (0.7, 0.02, 0.9), (150, 180, 186), coll, smooth=False)
    # barber pole
    mesh("cyl", "sh.pole.white", None, (X + 3.0, -0.3, 1.8), (0.18, 0.18, 1.2), (246, 244, 238), coll)
    for i in range(5):
        mesh("cyl", f"sh.stripe{i}.red", None, (X + 3.0, -0.3, 1.35 + i * 0.22), (0.19, 0.19, 0.07), (200, 50, 44) if i % 2 else (50, 80, 170), coll)
    # the hand-painted sign: a plank, uneven letters in three colours
    S["sign"] = pivot("sh.signpiv", None, (X - 2.9, -0.18, 3.2), coll)
    mesh("box", "sh.plank.signwood", S["sign"], (2.9, 0, 0.3), (5.8, 0.08, 0.72), (236, 226, 196), coll, bevel=0.02)
    cols = [(196, 60, 46), (40, 84, 150), (214, 150, 40)]
    for i, ch in enumerate("ODEH  BARBER"):
        if ch == " ":
            continue
        text(ch, coll, (X - 2.9 + 0.55 + i * 0.44, -0.24, 3.32 + (0.05 if i % 3 == 1 else -0.02)), 0.5 + (i % 2) * 0.06,
             cols[i % 3], rot=(90, 0, (-6, 4, -2)[i % 3]), name=f"sh.sign{i}")
    for o in [o for o in bpy.data.objects if o.name.startswith("sh.sign") and o.type == "FONT"]:
        o.parent = S["sign"]
        o.matrix_parent_inverse = S["sign"].matrix_world.inverted()
    # inside: floor, walls, chair, bench, mirror, radio, sweets jar
    for i in range(-4, 4):
        for j in range(0, 6):
            mesh("box", f"sh.tile{i}{j}.{'tilew' if (i + j) % 2 else 'tileb'}", None, (X + i * 0.8 + 0.4, j * 0.8 + 0.5, 0.0),
                 (0.8, 0.8, 0.02), (232, 226, 210) if (i + j) % 2 else (60, 64, 70), coll, smooth=False)
    mesh("box", "sh.back.wallin", None, (X, 5.0, 2.2), (9.4, 0.2, 4.4), (196, 208, 186), coll, smooth=False)
    mesh("box", "sh.sideL.wallin", None, (X - 4.6, 2.5, 2.2), (0.2, 5.2, 4.4), (196, 208, 186), coll, smooth=False)
    mesh("box", "sh.sideR.wallin", None, (X + 4.6, 2.5, 2.2), (0.2, 5.2, 4.4), (196, 208, 186), coll, smooth=False)
    mesh("box", "sh.ceil.ceil", None, (X, 2.5, 4.4), (9.4, 5.2, 0.1), (236, 232, 220), coll, smooth=False)
    mesh("box", "sh.mirror.mirror", None, (X + 0.0, 4.88, 1.7), (1.8, 0.04, 1.2), (200, 214, 220), coll, smooth=False)
    mesh("box", "sh.counter.desk", None, (X + 0.0, 4.6, 0.85), (2.2, 0.5, 0.08), (150, 112, 80), coll)
    mesh("box", "sh.counterbase.desk", None, (X + 0.0, 4.6, 0.42), (2.2, 0.48, 0.84), (130, 96, 70), coll, smooth=False)
    mesh("box", "sh.radio.radio", None, (X + 0.7, 4.6, 1.0), (0.4, 0.2, 0.24), (120, 70, 50), coll, bevel=0.03)
    mesh("cyl", "sh.jar.glass", None, (X - 0.6, 4.6, 1.02), (0.22, 0.22, 0.28), (190, 210, 214), coll)
    for i in range(6):
        mesh("ball", f"sh.sweet{i}.sweet", None, (X - 0.6 + (i % 3 - 1) * 0.05, 4.6 + (i // 3 - 0.5) * 0.05, 0.94 + (i % 2) * 0.05),
             (0.05, 0.05, 0.05), (220, 80, 120) if i % 2 else (240, 200, 60), coll, segs=8)
    # barber chair (red, faces the window)
    root = pivot("barberchair", None, (X - 0.2, 2.1, 0), coll)
    mesh("cyl", "bc.base.chrome", root, (0, 0, 0.1), (0.6, 0.6, 0.2), (200, 200, 206), coll)
    mesh("cyl", "bc.post.chrome", root, (0, 0, 0.32), (0.16, 0.16, 0.3), (200, 200, 206), coll)
    seat = pivot("bc.seat", root, (0, 0, 0.55), coll)
    mesh("box", "bc.cushion.red", seat, (0, 0, 0), (0.6, 0.6, 0.14), (176, 40, 40), coll, bevel=0.05)
    mesh("box", "bc.back.red", seat, (0, 0.3, 0.45), (0.58, 0.14, 0.8), (176, 40, 40), coll, bevel=0.05)
    for s in (-1, 1):
        mesh("box", f"bc.arm{s}.red", seat, (s * 0.33, 0.02, 0.2), (0.1, 0.5, 0.08), (176, 40, 40), coll, bevel=0.03)
    mesh("box", "bc.foot.chrome", seat, (0, -0.48, -0.3), (0.4, 0.2, 0.04), (200, 200, 206), coll)
    S["barberchair"] = (root, seat)
    # the waiting bench against the left side, seen through the window
    mesh("box", "sh.bench.benchwood", None, (X - 2.3, 2.6, 0.45), (1.8, 0.5, 0.08), (130, 86, 54), coll, bevel=0.02)
    mesh("box", "sh.benchback.benchwood", None, (X - 2.3, 2.86, 0.8), (1.8, 0.06, 0.6), (130, 86, 54), coll, bevel=0.02)
    for s in (-1, 1):
        mesh("box", f"sh.benchleg{s}.metal", None, (X - 2.3 + s * 0.8, 2.6, 0.22), (0.05, 0.45, 0.44), (60, 60, 64), coll, smooth=False)
    # a lamp so the inside reads warm
    mesh("ball", "sh.lamp.lamp", None, (X, 2.5, 4.1), (0.5, 0.5, 0.3), (250, 230, 170), coll)
    return S
