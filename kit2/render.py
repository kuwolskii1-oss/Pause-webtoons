"""
kit2 renderer: Codex's numba z-buffer rasterizer, grown into a small deferred renderer.

1. G-buffer: albedo (Kim's graphite baked in), depth, world normal, material, object id,
   supersampled for anti-aliasing, with near-plane culling only for fully-behind triangles.
2. Shadow map from the key light (orthographic), 5x5 PCF soft edges + a contact-shadow bias.
3. SSAO from depth, hemisphere sky/ground bounce, toon-banded key, fresnel rim, Blinn specular,
   planar floor reflections (mirrored raster) with fresnel, emissive windows.
4. Ink: depth/normal/id edges. Hatching where the light is low. DOF, bloom, grade, grain.
"""
import math
import numpy as np
import cv2 as cv
from numba import njit, prange

# material table: (spec, shininess, reflect, emissive, hatch)
MATS = {
    "cloth": (0.03, 8, 0.0, 0.0, 1.0),
    "skin": (0.10, 24, 0.0, 0.0, 0.0),
    "hair": (0.18, 30, 0.0, 0.0, 0.8),
    "wall": (0.0, 1, 0.0, 0.0, 0.5),
    "wood": (0.12, 20, 0.10, 0.0, 0.4),
    "floor_gloss": (0.35, 60, 0.30, 0.0, 0.3),
    "metal": (0.6, 50, 0.15, 0.0, 0.2),
    "copper": (0.7, 40, 0.10, 0.0, 0.2),
    "glass": (0.9, 90, 0.25, 0.0, 0.0),
    "screen": (0.5, 70, 0.05, 0.25, 0.0),
    "emit": (0.0, 1, 0.0, 1.0, 0.0),
    "paper": (0.0, 1, 0.0, 0.0, 0.7),
    "leather": (0.35, 30, 0.0, 0.0, 0.5),
    "paint": (0.05, 10, 0.0, 0.0, 0.3),
}
MAT_ID = {k: i for i, k in enumerate(MATS)}
MAT_TAB = np.array([MATS[k] for k in MATS], np.float32)


@njit(cache=True)
def raster(q, col, nrm, mat, oid, ALB, DEP, NRM, MID, OID):
    H, W = DEP.shape
    for j in range(q.shape[0] - 1):
        for i in range(q.shape[1] - 1):
            for k in range(2):
                a = q[j + k, i + k]; b = q[j, i + 1]; c = q[j + 1, i]
                ca = col[j + k, i + k]; cb = col[j, i + 1]; cc = col[j + 1, i]
                na = nrm[j + k, i + k]; nb = nrm[j, i + 1]; nc = nrm[j + 1, i]
                x, y, z = a[0], a[1], a[2]
                if min(z, b[2], c[2]) < .06:
                    continue
                u, v = b[0] - x, b[1] - y
                r, s = c[0] - x, c[1] - y
                d = u * s - r * v
                if abs(d) < 1e-6:
                    continue
                y0 = max(0, int(min(y, b[1], c[1]))); y1 = min(H, int(max(y, b[1], c[1])) + 1)
                x0 = max(0, int(min(x, b[0], c[0]))); x1 = min(W, int(max(x, b[0], c[0])) + 1)
                for Y in range(y0, y1):
                    for X in range(x0, x1):
                        l = ((X - x) * s - (Y - y) * r) / d
                        m = ((Y - y) * u - (X - x) * v) / d
                        n = 1 - l - m
                        if l < -1e-5 or m < -1e-5 or n < -1e-5:
                            continue
                        Z = z * n + b[2] * l + c[2] * m
                        if Z < DEP[Y, X]:
                            DEP[Y, X] = Z
                            for h in range(3):
                                ALB[Y, X, h] = ca[h] * n + cb[h] * l + cc[h] * m
                                NRM[Y, X, h] = na[h] * n + nb[h] * l + nc[h] * m
                            MID[Y, X] = mat
                            OID[Y, X] = oid


@njit(cache=True)
def raster_depth(q, DEP):
    H, W = DEP.shape
    for j in range(q.shape[0] - 1):
        for i in range(q.shape[1] - 1):
            for k in range(2):
                a = q[j + k, i + k]; b = q[j, i + 1]; c = q[j + 1, i]
                x, y, z = a[0], a[1], a[2]
                u, v = b[0] - x, b[1] - y
                r, s = c[0] - x, c[1] - y
                d = u * s - r * v
                if abs(d) < 1e-6:
                    continue
                y0 = max(0, int(min(y, b[1], c[1]))); y1 = min(H, int(max(y, b[1], c[1])) + 1)
                x0 = max(0, int(min(x, b[0], c[0]))); x1 = min(W, int(max(x, b[0], c[0])) + 1)
                for Y in range(y0, y1):
                    for X in range(x0, x1):
                        l = ((X - x) * s - (Y - y) * r) / d
                        m = ((Y - y) * u - (X - x) * v) / d
                        n = 1 - l - m
                        if l < -1e-5 or m < -1e-5 or n < -1e-5:
                            continue
                        Z = z * n + b[2] * l + c[2] * m
                        if Z < DEP[Y, X]:
                            DEP[Y, X] = Z


@njit(cache=True, parallel=True)
def ssao(DEP, F, radius):
    H, W = DEP.shape
    out = np.ones((H, W), np.float32)
    K = 12
    for y in prange(H):
        for x in range(W):
            z = DEP[y, x]
            if z > 9000:
                continue
            rp = radius * F / z
            occ = 0.0
            for k in range(K):
                a = k * 2.39996
                rr = rp * (0.25 + 0.75 * (k + 0.5) / K)
                sx = int(x + math.cos(a) * rr); sy = int(y + math.sin(a) * rr)
                if sx < 0 or sy < 0 or sx >= W or sy >= H:
                    continue
                dz = z - DEP[sy, sx]
                if dz > 0.015 and dz < radius * 3:
                    occ += 1.0 - dz / (radius * 3)
            out[y, x] = 1.0 - occ / K
    return out


@njit(cache=True, parallel=True)
def shade(ALB, DEP, NRM, MID, MAT, eye, V, F, SM, LV, lc, lscale, ldir, key, sky, ground, rim, AO, REF, refl_ok, lit_out):
    H, W = DEP.shape
    SH, SW = SM.shape
    out = np.empty((H, W, 3), np.float32)
    for y in prange(H):
        for x in range(W):
            z = DEP[y, x]
            if z > 9000:
                for c in range(3):
                    out[y, x, c] = ALB[y, x, c]
                lit_out[y, x] = 1.0
                continue
            u = (x - W * .5) / F; v = (y - H * .5) / F
            px = eye[0] + (V[0, 0] * u + V[0, 1] * v + V[0, 2]) * z
            py = eye[1] + (V[1, 0] * u + V[1, 1] * v + V[1, 2]) * z
            pz = eye[2] + (V[2, 0] * u + V[2, 1] * v + V[2, 2]) * z
            nx, ny, nz = NRM[y, x, 0], NRM[y, x, 1], NRM[y, x, 2]
            nl = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-8
            nx /= nl; ny /= nl; nz /= nl
            vx, vy, vz = eye[0] - px, eye[1] - py, eye[2] - pz
            vl = math.sqrt(vx * vx + vy * vy + vz * vz) + 1e-8
            vx /= vl; vy /= vl; vz /= vl
            if nx * vx + ny * vy + nz * vz < 0:            # two-sided
                nx, ny, nz = -nx, -ny, -nz
            m = MID[y, x]
            spec, shin, refl, emis = MAT[m, 0], MAT[m, 1], MAT[m, 2], MAT[m, 3]
            # shadow map lookup with 5x5 PCF, normal-offset to kill acne
            dx, dy, dz = px + nx * 0.03 - lc[0], py + ny * 0.03 - lc[1], pz + nz * 0.03 - lc[2]
            sx = (dx * LV[0, 0] + dy * LV[1, 0] + dz * LV[2, 0]) * lscale + SW * .5
            sy = (dx * LV[0, 1] + dy * LV[1, 1] + dz * LV[2, 1]) * lscale + SH * .5
            sz = dx * LV[0, 2] + dy * LV[1, 2] + dz * LV[2, 2]
            ndl = nx * ldir[0] + ny * ldir[1] + nz * ldir[2]
            bias = 0.02 + 0.05 * (1 - max(0.0, ndl))
            lit = 0.0
            for oy in range(-2, 3):
                for ox in range(-2, 3):
                    ix = int(sx) + ox; iy = int(sy) + oy
                    if ix < 0 or iy < 0 or ix >= SW or iy >= SH:
                        lit += 1
                    elif sz - bias <= SM[iy, ix]:
                        lit += 1
            lit /= 25.0
            # toon-banded key (Codex's two-band ramp, softened)
            band = min(1.0, max(0.0, (ndl + 0.05) * 6.0))
            direct = band * lit
            ao = AO[y, x]
            if m == 1:                       # skin: keep Kim's drawing clean
                ao = 0.5 + 0.5 * ao
                lit = 0.35 + 0.65 * lit
            hemi = 0.5 + 0.5 * ny
            fres = (1 - max(0.0, nx * vx + ny * vy + nz * vz)) ** 3
            rimk = max(0.0, nx * rim[3] + ny * rim[4] + nz * rim[5]) * fres
            hx, hy, hz = ldir[0] + vx, ldir[1] + vy, ldir[2] + vz
            hl = math.sqrt(hx * hx + hy * hy + hz * hz) + 1e-8
            sp = spec * (max(0.0, (nx * hx + ny * hy + nz * hz) / hl) ** shin) * lit
            for c in range(3):
                a = ALB[y, x, c]
                amb = (sky[c] * hemi + ground[c] * (1 - hemi)) * ao
                col = a * (amb + key[c] * direct * 0.75) + rim[c] * rimk * (0.4 + 0.6 * lit) + sp * 255
                if emis > 0:
                    col = col * (1 - emis) + a * emis
                if refl > 0 and refl_ok:
                    f = refl * (0.35 + 0.65 * fres)
                    col = col * (1 - f) + REF[y, x, c] * f
                out[y, x, c] = col
            lit_out[y, x] = min(1.0, (0.35 * hemi + direct) * ao)
    return out


class Camera:
    def __init__(self, eye, target, f_mm, W, H, roll=0.0):
        self.eye = np.asarray(eye, float)
        fwd = np.asarray(target, float) - self.eye
        fwd /= np.linalg.norm(fwd)
        right = np.cross([0, 1, 0], fwd); right /= np.linalg.norm(right)
        down = np.cross(right, fwd)            # image y grows downward (Codex's convention)
        if roll:
            c, s = math.cos(roll), math.sin(roll)
            right, down = right * c + down * s, down * c - right * s
        self.V = np.stack([right, down, fwd], 1)
        self.F = f_mm / 36.0 * W
        self.W, self.H = W, H
        self.target = np.asarray(target, float)

    def project(self, p):
        q = (p - self.eye) @ self.V
        z = np.maximum(q[..., 2:], 1e-4)
        q[..., :2] = q[..., :2] * self.F / z + [self.W / 2, self.H / 2]
        return q


class Light:
    """Directional key light with an orthographic shadow map around a centre."""
    def __init__(self, direction, center, extent, res=2048):
        d = np.asarray(direction, float); d /= np.linalg.norm(d)   # direction TOWARD the light
        self.ldir = d
        fwd = -d
        right = np.cross([0, 1, 0] if abs(fwd[1]) < .95 else [1, 0, 0], fwd); right /= np.linalg.norm(right)
        up = np.cross(fwd, right)
        self.LV = np.stack([right, up, fwd], 1)
        self.center = np.asarray(center, float) - fwd * 30
        self.scale = res / extent
        self.res = res


def render(geo, cam, light, *, ss=1.5, sky=(176, 172, 166), ground=(150, 128, 104), key=(255, 242, 226),
           rim=(255, 200, 140), rim_dir=(-0.6, 0.4, 0.7), bg=(236, 226, 206), focus=None, fstop=0.0,
           floor_reflect=True, ink=True, hatch=True, grade=None, grain=5, seed=0, bloom=0.18):
    W, H = int(cam.W * ss), int(cam.H * ss)
    c2 = Camera(cam.eye, cam.target, 1, W, H); c2.V = cam.V; c2.F = cam.F * ss
    ALB = np.zeros((H, W, 3), np.float32); ALB[:] = bg
    DEP = np.full((H, W), 1e4, np.float32)
    NRM = np.zeros((H, W, 3), np.float32)
    MID = np.zeros((H, W), np.int32)
    OID = np.zeros((H, W), np.int32)
    SM = np.full((light.res, light.res), 1e4, np.float32)
    RH, RW = H // 2, W // 2
    REF = np.zeros((RH, RW, 3), np.float32); RDEP = np.full((RH, RW), 1e4, np.float32)
    RN = np.zeros((RH, RW, 3), np.float32); RM = np.zeros((RH, RW), np.int32); RO = np.zeros((RH, RW), np.int32)
    cr = Camera(cam.eye, cam.target, 1, RW, RH); cr.V = cam.V; cr.F = cam.F * ss / 2
    for oid, (p, col, n, mat) in enumerate(geo, 1):
        q = c2.project(p)
        if q[..., 2].max() > .06 and not (q[..., 0].max() < 0 or q[..., 0].min() > W or q[..., 1].max() < 0 or q[..., 1].min() > H):
            raster(np.ascontiguousarray(q), col, n, mat, oid, ALB, DEP, NRM, MID, OID)
        s = (p - light.center) @ light.LV
        s[..., :2] = s[..., :2] * light.scale + light.res / 2
        if MAT_TAB[mat, 3] < 1 and mat != MAT_ID["hair"]:      # locs don't shadow faces (too dirty)
            raster_depth(np.ascontiguousarray(s), SM)
        if floor_reflect and p[..., 1].max() > 0.02:
            pm = p * [1, -1, 1]
            qm = cr.project(pm)
            if qm[..., 2].max() > .06:
                raster(np.ascontiguousarray(qm), col, (n * [1, -1, 1]).astype(np.float32), mat, oid, REF, RDEP, RN, RM, RO)
    AO = ssao(cv.resize(DEP, (W // 2, H // 2), interpolation=cv.INTER_NEAREST), cam.F * ss / 2, 0.18)
    AO = cv.resize(cv.GaussianBlur(AO, (5, 5), 1.2), (W, H))
    REFu = cv.resize(cv.GaussianBlur(REF * 0.78, (9, 9), 2.5), (W, H))
    lit = np.ones((H, W), np.float32)
    rimv = np.array([*rim, *(np.asarray(rim_dir) / np.linalg.norm(rim_dir))], np.float32)
    img = shade(ALB, DEP, NRM, MID, MAT_TAB, c2.eye, c2.V, c2.F, SM, light.LV, light.center, light.scale, light.ldir,
                np.array(key, np.float32) / 255 * 1.0, np.array(sky, np.float32) / 255, np.array(ground, np.float32) / 255,
                rimv, AO, REFu, floor_reflect, lit)
    img = np.clip(img, 0, 255)
    # ink: depth / normal / object edges, thinner far away
    if ink:
        d = np.minimum(DEP, 99)
        rel = (cv.dilate(d, np.ones((3, 3), np.uint8)) - d) / np.maximum(d, .3)
        ne = np.zeros((H, W), np.float32)
        for ax in (0, 1):
            g = np.abs(np.diff(NRM, axis=ax, prepend=NRM[:1] if ax == 0 else NRM[:, :1])).sum(-1)
            ne = np.maximum(ne, g)
        idn = (cv.dilate(OID.astype(np.float32), np.ones((2, 2), np.uint8)) != OID) & (DEP < 9000)
        line = ((rel > .045) | (ne > 1.1) | idn) & (DEP < 9000)
        img[line] *= .22
    if hatch:
        yy, xx = np.mgrid[:H, :W]
        h1 = (np.remainder(xx + yy * 1.42, 7.0 * ss) < 1.15 * ss) & (lit < .55)
        h2 = (np.remainder(xx * 1.3 - yy, 7.5 * ss) < 1.1 * ss) & (lit < .32)
        hm = MAT_TAB[MID, 4] > 0.3
        img[(h1 | h2) & hm & (DEP < 9000)] *= .84
    # depth of field (focus distance in metres)
    if focus and fstop > 0:
        coc = np.clip(np.abs(DEP - focus) / np.maximum(DEP, .3) * fstop, 0, 1)
        b1 = cv.GaussianBlur(img, (0, 0), 2.2 * ss); b2 = cv.GaussianBlur(img, (0, 0), 6 * ss)
        k1 = np.clip(coc * 2, 0, 1)[..., None]; k2 = np.clip(coc * 2 - 1, 0, 1)[..., None]
        img = img * (1 - k1) + b1 * k1
        img = img * (1 - k2) + b2 * k2
    out = cv.resize(img, (cam.W, cam.H), interpolation=cv.INTER_AREA)
    if bloom:
        small = cv.resize(out, (cam.W // 6, cam.H // 6))
        br = cv.GaussianBlur(np.clip(small - 200, 0, 255), (0, 0), 4)
        out = out + cv.resize(br, (cam.W, cam.H)) * bloom * 2
    if grade is not None:
        out = out * np.asarray(grade, np.float32)
    yy, xx = np.mgrid[:cam.H, :cam.W]
    vig = 1 - .22 * (((xx - cam.W / 2) / (cam.W / 2)) ** 2 + ((yy - cam.H / 2) / (cam.H / 2)) ** 2) ** 1.5
    out = out * vig[..., None]
    if grain:
        out = out + np.random.default_rng(seed).normal(0, grain, out.shape[:2])[..., None]
    return np.clip(out, 0, 255).astype(np.uint8), DEP
