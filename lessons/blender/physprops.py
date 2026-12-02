"""Physics helpers: the atom mascot (Zarra), charge signs, metals, simple machines parts."""
import math
import random

import bpy

from . import kit, chars
from .kit import V, box, capsule, cone, cyl, empty, ico, mat, sphere, torus, curve
from .bioprops import blob, revolve, smooth, arrow3d, radial_mat

R = math.radians


def MP(name):
    return {
        "steel": lambda: mat("#b8c2cc", 0.25, metal=0.85, sss=0),
        "dark": lambda: mat("#2b2d42", 0.4, coat=0.3, sss=0),
        "copper": lambda: mat("#d9853b", 0.25, metal=0.9, sss=0),
        "gold": lambda: mat("#e8b931", 0.25, metal=0.85, sss=0),
        "wood": lambda: mat("#b07a45", 0.6, sss=0.05, coat=0.1),
        "plastic_r": lambda: mat("#e63946", 0.35, coat=0.5),
        "plastic_b": lambda: mat("#2a6fdb", 0.35, coat=0.5),
        "plastic_y": lambda: mat("#ffc61a", 0.35, coat=0.5),
        "plastic_g": lambda: mat("#2a9d8f", 0.35, coat=0.5),
        "plastic_w": lambda: mat("#f4f4f4", 0.4, coat=0.4),
        "glass": lambda: mat("#d9f2ff", 0.03, sss=0, alpha=0.3, coat=0.9),
        "glow": lambda: mat("#fff3a8", 0.2, emit="#ffe066", emit_strength=6, sss=0),
        "lead": lambda: mat("#7d8597", 0.45, metal=0.6, sss=0),
        "concrete": lambda: mat("#c9c3b6", 0.8, sss=0, coat=0),
        "grass": lambda: mat("#6bbf59", 0.8, sss=0.1, coat=0),
        "red": lambda: mat("#e63946", 0.35, sss=0.2, coat=0.5),
        "blue": lambda: mat("#3a86ff", 0.35, sss=0.2, coat=0.5),
        "grey": lambda: mat("#9aa3ad", 0.4, sss=0.1, coat=0.4),
    }[name]()


def plus(loc, s=0.2, m=None, rot=(R(90), 0, 0)):
    m = m or mat("#e63946", 0.3, coat=0.5)
    root = empty("plus", loc, rot=rot)
    box((s, s * 0.28, s * 0.28), (0, 0, 0), m, bevel=s * 0.08).parent = root
    box((s * 0.28, s, s * 0.28), (0, 0, 0), m, bevel=s * 0.08).parent = root
    return root


def minus(loc, s=0.2, m=None, rot=(R(90), 0, 0)):
    m = m or mat("#2a6fdb", 0.3, coat=0.5)
    root = empty("minus", loc, rot=rot)
    box((s, s * 0.28, s * 0.28), (0, 0, 0), m, bevel=s * 0.08).parent = root
    return root


def text3d(body, loc, size=0.4, m=None, rot=(R(90), 0, 0), depth=0.03, align="CENTER"):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = depth
    cu.align_x = align
    cu.align_y = "CENTER"
    o = bpy.data.objects.new("txt", cu)
    bpy.context.collection.objects.link(o)
    cu.materials.append(m or mat(kit.INK, 0.4))
    o.location = loc
    o.rotation_euler = rot
    return o


def charge_ball(loc, sign="+", r=0.18):
    """Small glossy charge token with a sign facing the camera (-Y)."""
    col = "#ff6b6b" if sign == "+" else "#4dabf7"
    sphere(r, loc, mat(col, 0.25, coat=0.7, sss=0.2), seg=24, rings=12)
    fn = plus if sign == "+" else minus
    fn((loc[0], loc[1] - r * 0.92, loc[2]), r * 1.0, mat("#ffffff", 0.3))


# ═════════════════════════ Zarra: the atom host ═════════════════════════
def zarra(expr="smile", pose="idle", brow="up", look=(0, 0), orbit=0.0):
    root = empty("Zarra")
    body_m = radial_mat("#ffd166", "#ff8c42", 0.1, 1.0, rough=0.3, sss=0.3, coat=0.7, axis="Y")
    body = sphere(0.95, (0, 0, 0), body_m, seg=64, rings=32)
    body.parent = root
    hl = sphere(0.12, (-0.45, -0.72, 0.5), mat("#ffffff", 0.2, emit="#ffffff", emit_strength=0.6, sss=0), scale=(1.4, 0.4, 0.7), seg=16, rings=8)
    hl.parent = root
    ringm = mat("#9be7ff", 0.2, emit="#5ad1ff", emit_strength=0.6, coat=0.6)
    em = mat("#3a86ff", 0.2, emit="#4dabf7", emit_strength=1.5, coat=0.8)
    for k, (rx, ry) in enumerate(((70, 20), (70, -40), (20, 75))):
        pv = empty("orb", (0, 0, 0), root, (R(rx), R(ry), 0))
        torus(1.45, 0.025, (0, 0, 0), ringm).parent = pv
        a = orbit * 2 * math.pi + k * 2.1
        e = sphere(0.11, (1.45 * math.cos(a), 1.45 * math.sin(a), 0), em, seg=16, rings=8)
        e.parent = pv
    kit.face(root, -0.93, eye_dx=0.24, eye_z=0.08, eye_r=0.13, expr=expr, brow=brow, scale=1.15, mouth_z=-0.18, look=look, blush="#ff8fa3")
    skin = mat("#ff9f43", 0.35, sss=0.2, coat=0.4)
    glove = mat("#ffffff", 0.45, sss=0.05)
    P = {
        "idle": ((0, 14), (0, 14)), "wave": ((0, 14), (0, 155)), "point": ((0, 14), (80, 35)), "cheer": ((0, 150), (0, 150)),
        "think": ((0, 14), (125, 25)), "present": ((60, 50), (60, 50)), "surprise": ((10, 120), (10, 120)), "explain": ((50, 50), (95, 25)),
        "shrug": ((20, 65), (20, 65)), "hold": ((70, 14), (70, 14)),
    }[pose]
    chars._arm(root, "L", (-0.9, 0, -0.1), 0.42, 0.1, skin, glove, P[0])
    chars._arm(root, "R", (0.9, 0, -0.1), 0.42, 0.1, skin, glove, P[1])
    shoe = mat("#7b2cbf", 0.35, coat=0.5)
    for x in (-0.33, 0.33):
        chars._leg(root, x, -0.85, 0.22, 0.11, skin, shoe)
    return root


def ground(size=12, m=None, z=0.0):
    return box((size, size, 0.2), (0, 0, z - 0.1), m or mat("#e9e4f2", 0.8, sss=0, coat=0), bevel=0.02)


def house(loc=(0, 0, 0), s=1.0, wall="#f4e1c1", roof="#d1495b"):
    root = empty("house", loc)
    box((2.0 * s, 1.6 * s, 1.4 * s), (0, 0, 0.7 * s), mat(wall, 0.7, sss=0.05), bevel=0.04).parent = root
    r = cone(1.55 * s, 0, 0.9 * s, (0, 0, 1.85 * s), mat(roof, 0.5), seg=4, rot=(0, 0, R(45)), scale=(1, 0.75, 1))
    r.parent = root
    box((0.4 * s, 0.05, 0.7 * s), (0, -0.81 * s, 0.35 * s), mat("#7a4b2a", 0.6), bevel=0.02).parent = root
    for x in (-0.6, 0.6):
        box((0.36 * s, 0.05, 0.36 * s), (x * s, -0.81 * s, 0.9 * s), mat("#9ad1ff", 0.1, emit="#cfe9ff", emit_strength=0.4), bevel=0.02).parent = root
    return root


def cloud(loc, s=1.0, dark=False):
    m = mat("#5c677d" if dark else "#ffffff", 0.8, sss=0.15, coat=0)
    root = empty("cloud", loc)
    for (x, z, r) in ((0, 0, 0.7), (0.7, -0.1, 0.55), (-0.7, -0.1, 0.55), (0.35, 0.35, 0.5), (-0.35, 0.3, 0.45)):
        sphere(r * s, (x * s, 0, z * s), m, seg=24, rings=12).parent = root
    return root


def bolt(pts, m=None, r=0.07):
    m = m or mat("#fff3a8", 0.2, emit="#ffe066", emit_strength=8, sss=0)
    for a, b in zip(pts, pts[1:]):
        d = V(b) - V(a)
        c = cyl(r, d.length, (V(a) + V(b)) / 2, m, seg=8)
        c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()


def cr(pts, n=8):
    """Catmull-Rom resample of a 2D polyline (keeps end points) - smooth revolve profiles."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    out.append(pts[-1])
    return [(max(0.0, r), z) for r, z in out]
