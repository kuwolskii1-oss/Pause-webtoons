"""
Procedural characters for the 3D rough (Blender 4.2, run inside Blender).

Every character is a tree of pivots (empties) with simple meshes hanging off them, so a
pose is just a dict of pivot rotations: no armature, no weights, easy to drive per frame.
Front is -Y. Units are metres. Proportions follow Kim's sheets: big heads, baggy clothes.
"""
import math
import bpy
from mathutils import Vector

R = math.radians
_mats = {}


def mat(name, rgb):
    """Flat colour material (Workbench reads diffuse_color)."""
    key = (name, rgb)
    if key not in _mats:
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*[c / 255 for c in rgb], 1)
        m.roughness = 1
        _mats[key] = m
    return _mats[key]


def _link(ob, coll):
    coll.objects.link(ob)
    return ob


def pivot(name, parent, loc, coll):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.05
    e.location = loc
    e.rotation_mode = "XYZ"
    _link(e, coll)
    if parent:
        e.parent = parent
    return e


def mesh(kind, name, parent, loc, scale, color, coll, rot=(0, 0, 0), bevel=0.0, smooth=True, segs=24):
    """Primitive mesh child of a pivot. kind: ball, box, cyl, cone, torus."""
    if kind == "ball":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=max(8, segs // 2), radius=0.5)
    elif kind == "box":
        bpy.ops.mesh.primitive_cube_add(size=1)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=0.5, depth=1)
    elif kind == "taper":
        bpy.ops.mesh.primitive_cone_add(vertices=segs, radius1=0.5, radius2=0.36, depth=1)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=segs, radius1=0.5, radius2=0, depth=1)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.12, major_segments=segs, minor_segments=8)
    ob = bpy.context.active_object
    for c in ob.users_collection:
        c.objects.unlink(ob)
    coll.objects.link(ob)
    ob.name = name
    ob.scale = scale
    ob.rotation_euler = [R(a) for a in rot]
    ob.location = loc
    if parent:
        ob.parent = parent
    ob.data.materials.append(mat(name.split(".")[-1], color))
    if bevel:
        m = ob.modifiers.new("bevel", "BEVEL")
        m.width = bevel
        m.segments = 3
        m.affect = "EDGES"
        m.limit_method = "NONE"
    if smooth:
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


# ------------------------------------------------------------------ palette (temporary picks)
SKIN_K = (122, 78, 52)        # Kolurin
SKIN_W = (150, 98, 66)        # Kuwolskii
HAIR = (34, 26, 24)
WHITE = (246, 242, 232)
INK = (28, 22, 20)
CREAM = (236, 226, 204)


class Char:
    """Handle on a built character: root + named pivots + face parts."""
    def __init__(self, name, root, piv, face, height):
        self.name, self.root, self.p, self.face, self.height = name, root, piv, face, height
        self.rest = {k: tuple(v.location) for k, v in piv.items()}

    def head_world(self):
        bpy.context.view_layer.update()
        return self.p["head"].matrix_world.translation.copy()

    def set_pose(self, rot):
        """rot: {pivot: (x, y, z) degrees}; anything not listed goes back to rest (0)."""
        for k, pv in self.p.items():
            if k in ("root",):
                continue
            r = rot.get(k, (0, 0, 0))
            pv.rotation_euler = (R(r[0]), R(r[1]), R(r[2]))


def body(name, coll, skin, shirt, pants, shoes, *, chest_w=0.46, chest_d=0.28, torso_h=0.56,
         hip_h=0.86, leg_w=0.2, arm_w=0.11, head_r=0.17, head_stretch=1.18, sleeve=None, shirt_kind="tee"):
    """Shared humanoid. Returns (root, pivots dict). Head pivot sits at the neck top."""
    P = {}
    root = pivot(name, None, (0, 0, 0), coll)
    P["hips"] = hips = pivot(name + ".hips", root, (0, 0, hip_h), coll)
    # pelvis + trousers top
    mesh("ball", name + ".pelvis.pants", hips, (0, 0, 0.0), (chest_w * 0.98, chest_d * 1.0, 0.3), pants, coll)
    P["chest"] = chest = pivot(name + ".chest", hips, (0, 0, 0.08), coll)
    mesh("ball", name + ".torso.shirt", chest, (0, 0, torso_h * 0.5), (chest_w * 1.08, chest_d * 1.08, torso_h * 1.22), shirt, coll)
    mesh("ball", name + ".shoulders.shirt", chest, (0, 0, torso_h * 0.86), (chest_w * 1.18, chest_d * 0.95, 0.2), shirt, coll)
    P["neck"] = neck = pivot(name + ".neck", chest, (0, 0, torso_h), coll)
    mesh("cyl", name + ".neck.skin", neck, (0, 0, 0.04), (0.11, 0.11, 0.1), skin, coll)
    P["head"] = head = pivot(name + ".head", neck, (0, 0, 0.07), coll)
    mesh("ball", name + ".skull.skin", head, (0, 0, head_r * head_stretch), (head_r * 2, head_r * 1.9, head_r * 2 * head_stretch), skin, coll)
    # ears
    for s in (-1, 1):
        mesh("ball", f"{name}.ear{s}.skin", head, (s * head_r * 0.98, 0.0, head_r * 1.15), (0.06, 0.035, 0.08), skin, coll)
    # arms
    for side, s in (("L", 1), ("R", -1)):
        sh = P["sh" + side] = pivot(f"{name}.sh{side}", chest, (s * (chest_w / 2 + arm_w * 0.35), 0, torso_h - 0.07), coll)
        mesh("ball", f"{name}.uarm{side}.shirt", sh, (0, 0, -0.15), (arm_w * 1.4, arm_w * 1.4, 0.4), sleeve or shirt, coll)
        el = P["el" + side] = pivot(f"{name}.el{side}", sh, (0, 0, -0.3), coll)
        mesh("ball", f"{name}.farm{side}.shirt", el, (0, 0, -0.12), (arm_w * 1.2, arm_w * 1.2, 0.34), sleeve or shirt, coll)
        mesh("ball", f"{name}.hand{side}.skin", el, (0, 0, -0.29), (0.09, 0.07, 0.11), skin, coll)
        # legs
        hp = P["hip" + side] = pivot(f"{name}.hip{side}", hips, (s * chest_w * 0.24, 0, -0.04), coll)
        mesh("ball", f"{name}.thigh{side}.pants", hp, (0, 0, -0.2), (leg_w * 1.25, leg_w * 1.25, 0.56), pants, coll)
        kn = P["kn" + side] = pivot(f"{name}.kn{side}", hp, (0, 0, -0.42), coll)
        mesh("taper", f"{name}.shin{side}.pants", kn, (0, 0, -0.2), (leg_w * 1.55, leg_w * 1.45, 0.42), pants, coll)
        mesh("box", f"{name}.shoe{side}.shoes", kn, (0, -0.06, -0.42 + 0.015), (0.15, 0.3, 0.12), shoes, coll, bevel=0.05)
        mesh("box", f"{name}.sole{side}.sole", kn, (0, -0.06, -0.42 - 0.04), (0.16, 0.31, 0.03), (60, 52, 48), coll, bevel=0.01)
    return root, P


def face(name, coll, head, head_r, stretch, brow_w=0.075, brow_h=0.025, eye=(0.045, 0.03, 0.05), lidded=0.0):
    """Eyes, pupils, brows, mouth, nose on the front (-Y) of a head pivot."""
    F = {}
    zc = head_r * stretch * 1.05
    y = -head_r * 0.93
    for side, s in (("L", 1), ("R", -1)):
        F["eye" + side] = mesh("ball", f"{name}.eye{side}.eyewhite", head, (s * 0.062, y, zc + 0.03), eye, WHITE, coll)
        F["pup" + side] = mesh("ball", f"{name}.pup{side}.ink", head, (s * 0.062, y - eye[1] * 0.45, zc + 0.027 - lidded * 0.01),
                               (eye[0] * 0.5, 0.012, eye[2] * 0.55), INK, coll, segs=12)
        F["lid" + side] = mesh("ball", f"{name}.lid{side}.lidskin", head, (s * 0.062, y + 0.004, zc + 0.03 + eye[2] * 0.6),
                               (eye[0] * 1.15, eye[1] * 1.15, 0.001), (0, 0, 0), coll, segs=12)
        b = pivot(f"{name}.browpiv{side}", head, (s * 0.064, y - 0.012, zc + 0.085), coll)
        F["brow" + side] = b
        mesh("box", f"{name}.brow{side}.hair", b, (0, 0, 0), (brow_w, 0.02, brow_h), HAIR, coll, bevel=0.008)
    F["nose"] = mesh("ball", f"{name}.nose.skin", head, (0, y - 0.03, zc - 0.03), (0.055, 0.05, 0.05), None or (0, 0, 0), coll)
    mp = F["mouthpiv"] = pivot(f"{name}.mouthpiv", head, (0, y + 0.01, zc - 0.095), coll)
    F["mouth"] = mesh("ball", f"{name}.mouth.mouthink", mp, (0, 0, 0), (0.07, 0.02, 0.012), (60, 26, 26), coll, segs=16)
    return F


def _fix_face_colors(F, skin):
    F["nose"].data.materials[0] = mat("nose" + str(skin), tuple(int(c * 0.9) for c in skin))
    for k in ("lidL", "lidR"):
        F[k].data.materials[0] = mat("lid" + str(skin), skin)


def kolurin(coll):
    """Locs on top, faded sides, heavy brows, oversized button-up, wide trousers, chunky sneakers."""
    shirt, pants, shoes = (232, 224, 206), (70, 74, 88), (240, 238, 232)
    root, P = body("Kolurin", coll, SKIN_K, shirt, pants, shoes, chest_w=0.5, chest_d=0.3, leg_w=0.22, arm_w=0.13)
    h = P["head"]; hr, st = 0.17, 1.18
    F = face("Kolurin", coll, h, hr, st, brow_w=0.085, brow_h=0.032)
    _fix_face_colors(F, SKIN_K)
    # fade: a tight dark shell on the back/sides, locs on top
    mesh("ball", "Kolurin.fade.fade", h, (0, 0.012, hr * st + 0.02), (hr * 2.04, hr * 1.96, hr * 2 * st * 0.98), (58, 44, 40), coll)
    import random
    rnd = random.Random(7)
    for i in range(34):
        a = rnd.uniform(0, 2 * math.pi); r = hr * 0.88 * math.sqrt(rnd.uniform(0.05, 1))
        x, y = math.cos(a) * r, math.sin(a) * r * 0.95 + 0.01
        z = hr * st * 2 - 0.02 - (r / hr) ** 2 * 0.06
        tilt_x, tilt_y = -y / hr * 40, x / hr * 40
        lc = mesh("cyl", f"Kolurin.loc{i}.hair", h, (x, y, z + 0.05), (0.032, 0.032, 0.085 + rnd.uniform(-0.015, 0.02)), HAIR, coll,
                  rot=(tilt_x + rnd.uniform(-8, 8), tilt_y + rnd.uniform(-8, 8), 0), segs=8)
        mesh("ball", f"Kolurin.loct{i}.hair", lc, (0, 0, 0.5), (1.15, 1.15, 0.35), HAIR, coll, segs=8)
    # collar + buttons
    ch = P["chest"]
    for s in (-1, 1):
        mesh("box", f"Kolurin.collar{s}.collar", ch, (s * 0.07, -0.13, 0.54), (0.12, 0.03, 0.09), (244, 238, 224), coll,
             rot=(10, 0, s * -25), bevel=0.01)
    for i in range(4):
        mesh("ball", f"Kolurin.btn{i}.ink", ch, (0, -0.165, 0.46 - i * 0.12), (0.018, 0.01, 0.018), (150, 140, 128), coll, segs=8)
    return Char("Kolurin", root, P, F, 1.75)


def kuwolskii(coll, cap_back=False):
    """Cap (forward visor), locs under it, goatee, hoodie with strings, cargo pants."""
    hood, pants, shoes = (196, 98, 52), (178, 160, 128), (238, 236, 230)
    root, P = body("Kuwolskii", coll, SKIN_W, hood, pants, shoes, chest_w=0.48, chest_d=0.3, leg_w=0.21, arm_w=0.13)
    h = P["head"]; hr, st = 0.17, 1.15
    F = face("Kuwolskii", coll, h, hr, st, brow_w=0.07, brow_h=0.022, eye=(0.045, 0.03, 0.04), lidded=1)
    _fix_face_colors(F, SKIN_W)
    capc = (40, 40, 44)
    F["cap"] = cap = pivot("Kuwolskii.cappiv", h, (0, 0, hr * st * 1.55), coll)
    mesh("ball", "Kuwolskii.crown.cap", cap, (0, 0.01, 0), (hr * 2.12, hr * 2.08, hr * 1.5), capc, coll)
    mesh("cyl", "Kuwolskii.visor.cap", cap, (0, (1 if cap_back else -1) * hr * 1.25, -0.03), (0.24, 0.2, 0.018), capc, coll,
         rot=(-6 if not cap_back else 6, 0, 0))
    mesh("ball", "Kuwolskii.button.cap", cap, (0, 0.01, hr * 0.74), (0.035, 0.035, 0.02), capc, coll, segs=8)
    # locs hanging out under the cap
    for i in range(14):
        a = math.radians(-70 + i * (320 / 13))           # around the sides and back, not the face
        if -0.6 < math.sin(a) < -0.2 and abs(math.cos(a)) < 0.5:
            continue
        x, y = math.cos(a) * hr * 0.95, math.sin(a) * hr * 0.9 + 0.03
        if y < -0.08:
            continue
        mesh("cyl", f"Kuwolskii.loc{i}.hair", h, (x, y, hr * st * 1.25), (0.032, 0.032, 0.2), HAIR, coll,
             rot=(-y / hr * 12, x / hr * 12, 0), segs=8)
    # goatee + light moustache
    mesh("cone", "Kuwolskii.goatee.hair", h, (0, -hr * 0.88, hr * st * 1.05 - 0.17), (0.07, 0.04, 0.07), HAIR, coll, rot=(180, 0, 0))
    mesh("box", "Kuwolskii.stache.hair", h, (0, -hr * 0.98, hr * st * 1.05 - 0.07), (0.08, 0.015, 0.012), HAIR, coll, bevel=0.005)
    # hood bump, strings, pocket
    ch = P["chest"]
    mesh("torus", "Kuwolskii.hood.hoodie", ch, (0, 0.06, 0.56), (0.42, 0.36, 0.5), (184, 90, 48), coll, rot=(12, 0, 0))
    for s in (-1, 1):
        mesh("cyl", f"Kuwolskii.string{s}.string", ch, (s * 0.05, -0.17, 0.42), (0.012, 0.012, 0.16), (240, 230, 210), coll, segs=6)
    mesh("box", "Kuwolskii.pocket.hoodie", ch, (0, -0.165, 0.14), (0.28, 0.02, 0.14), (184, 90, 48), coll, bevel=0.02)
    for s in (-1, 1):
        mesh("box", f"Kuwolskii.cargo{s}.pants", P["hip" + ("L" if s > 0 else "R")], (s * 0.12, 0, -0.26), (0.05, 0.14, 0.16), (164, 146, 116), coll, bevel=0.02)
    return Char("Kuwolskii", root, P, F, 1.75)


def generic(name, coll, *, skin=(196, 150, 120), shirt=(240, 240, 236), pants=(60, 60, 64), shoes=(40, 34, 30),
            hair=(220, 220, 220), hair_style="sides", moustache=False, glasses=False, cardigan=None, height=1.7, belly=1.0):
    """Side characters: Mr. Odeh, the barber, Dennis, the photographer, passers-by."""
    root, P = body(name, coll, skin, shirt, pants, shoes, chest_w=0.46 * belly, chest_d=0.3 * belly, hip_h=0.84,
                   arm_w=0.11, leg_w=0.2, sleeve=cardigan)
    h = P["head"]; hr, st = 0.165, 1.12
    F = face(name, coll, h, hr, st, brow_w=0.06, brow_h=0.018)
    _fix_face_colors(F, skin)
    for b in ("browL", "browR"):
        for c in F[b].children:
            c.data.materials[0] = mat("brow" + str(hair), hair)
    if hair_style == "sides":           # bald top, hair round the sides
        for sx in (-1, 1):
            mesh("ball", f"{name}.side{sx}.hair", h, (sx * hr * 0.9, 0.03, hr * st * 1.25), (0.07, 0.22, 0.12), hair, coll)
        mesh("ball", name + ".back.hair", h, (0, hr * 0.85, hr * st * 1.2), (0.26, 0.08, 0.14), hair, coll)
    elif hair_style == "full":
        mesh("ball", name + ".hair.hair", h, (0, 0.02, hr * st * 1.3), (hr * 2.1, hr * 2.05, hr * 1.7), hair, coll)
    if moustache:
        mesh("box", name + ".stache.stache", h, (0, -hr * 0.97, hr * st * 1.05 - 0.07), (0.1, 0.03, 0.03), hair, coll, bevel=0.012)
    if glasses:
        for s in (-1, 1):
            mesh("torus", f"{name}.glass{s}.ink", h, (s * 0.062, -hr * 1.0, hr * st * 1.05 + 0.03), (0.11, 0.11, 0.06), INK, coll, rot=(90, 0, 0), segs=16)
    if cardigan:
        ch = P["chest"]
        mesh("ball", name + ".cardi.cardi", ch, (0, 0.012, 0.28), (0.52 * belly, 0.33 * belly, 0.7), cardigan, coll)
        mesh("box", name + ".placket.shirt", ch, (0, -0.16 * belly, 0.36), (0.1, 0.03, 0.4), shirt, coll, bevel=0.01)
    if height != 1.7:
        root.scale = (height / 1.7,) * 3
    return Char(name, root, P, F, height)


# ------------------------------------------------------------------ poses (degrees on pivots)
POSES = {
    "stand": {"shL": (0, 6, 0), "shR": (0, -6, 0), "elL": (-10, 0, 0), "elR": (-10, 0, 0)},
    "pockets": {"shL": (8, 14, 0), "shR": (8, -14, 0), "elL": (-38, 0, 0), "elR": (-38, 0, 0)},
    "sit": {"hips": (0, 0, 0), "hipL": (-88, 0, 4), "hipR": (-88, 0, -4), "knL": (88, 0, 0), "knR": (88, 0, 0),
            "shL": (-20, 8, 0), "shR": (-20, -8, 0), "elL": (-50, 0, 0), "elR": (-50, 0, 0)},
    "sit_back": {"chest": (-10, 0, 0), "hipL": (-80, 0, 6), "hipR": (-80, 0, -6), "knL": (80, 0, 0), "knR": (80, 0, 0),
                 "shL": (-8, 10, 0), "shR": (-8, -10, 0), "elL": (-60, 0, 0), "elR": (-60, 0, 0)},
    "lie": {"hipL": (-10, 0, 3), "hipR": (-10, 0, -3), "knL": (12, 0, 0), "knR": (12, 0, 0),
            "shL": (10, 6, 0), "shR": (10, -6, 0), "elL": (-70, 0, 0), "elR": (-70, 0, 0)},
    "lift": {"shL": (-70, 10, 0), "shR": (-70, -10, 0), "elL": (-20, 0, 0), "elR": (-20, 0, 0), "chest": (8, 0, 0)},
    "poke": {"shL": (0, 6, 0), "shR": (-82, 0, -8), "elR": (-6, 0, 0), "elL": (-10, 0, 0)},
    "hold2": {"shL": (-40, 10, 10), "shR": (-40, -10, -10), "elL": (-60, 0, 0), "elR": (-60, 0, 0)},
    "camera": {"shL": (-60, 10, 20), "shR": (-60, -10, -20), "elL": (-80, 0, 0), "elR": (-80, 0, 0), "head": (-4, 0, 0)},
    "sneeze": {"chest": (-12, 0, 0), "head": (-28, 0, 0), "shL": (-30, 20, 0), "shR": (-40, -10, 0), "elL": (-90, 0, 0), "elR": (-80, 0, 0)},
    "clippers": {"shL": (-20, 10, 0), "shR": (-75, -20, 0), "elR": (-50, 0, 0), "elL": (-40, 0, 0), "chest": (-6, 0, 0)},
    "arm_over": {"shL": (-10, 70, 0), "elL": (-30, 0, 0), "shR": (0, -6, 0), "elR": (-10, 0, 0)},
    "shoulders": {"shL": (-75, 30, 0), "shR": (-75, -30, 0), "elL": (-10, 0, 0), "elR": (-10, 0, 0)},
}


def blend(a, b, k):
    keys = set(a) | set(b)
    return {n: tuple(x + (y - x) * k for x, y in zip(a.get(n, (0, 0, 0)), b.get(n, (0, 0, 0)))) for n in keys}
