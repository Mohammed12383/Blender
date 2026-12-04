"""Chemistry helpers: the flask mascot (Dawraq), glassware, burners, ball-and-stick molecules, lattices."""
import math
import random

import bmesh
import bpy

from . import kit, chars
from .kit import V, box, capsule, cone, cyl, empty, ico, mat, sphere, torus, curve
from .bioprops import revolve, radial_mat
from .physprops import MP, plus, minus, text3d, cr

R = math.radians


def GL():
    return mat("#e8f6ff", 0.04, sss=0, alpha=0.24, coat=0.9)


def LIQ(c, a=0.96, glow=0.35):
    h = c.lstrip("#")
    if all(int(h[i:i + 2], 16) > 0xD0 for i in (0, 2, 4)):   # near-colourless liquids stay clear
        return mat(c, 0.08, sss=0, coat=0.8, alpha=0.4)
    return mat(c, 0.12, sss=0.25, coat=0.6, alpha=a, emit=c if glow else None, emit_strength=glow)


# ═════════════════════════ Dawraq: the conical-flask host ═════════════════════════
def dawraq(expr="smile", pose="idle", brow="up", look=(0, 0), liquid="#2ec4b6", bubbles=0.0):
    root = empty("Dawraq")
    prof = cr([(0.0, -1.05), (0.88, -1.05), (0.96, -0.96), (0.98, -0.85), (0.52, 0.18), (0.3, 0.52), (0.29, 1.05), (0.0, 1.05)], 6)
    g = revolve(prof, mat("#eefaff", 0.05, sss=0, alpha=0.38, coat=1.0), name="flask")
    g.parent = root
    torus(0.3, 0.06, (0, 0, 1.05), mat("#eefaff", 0.05, alpha=0.6, coat=1.0, sss=0)).parent = root
    liq = revolve(cr([(0.0, -1.0), (0.86, -1.0), (0.93, -0.92), (0.95, -0.83), (0.7, -0.38), (0.0, -0.38)], 6), mat(liquid, 0.15, sss=0.3, coat=0.6, emit=liquid, emit_strength=0.35), name="liq")
    liq.parent = root
    rr = random.Random(5)
    bm = mat("#ffffff", 0.1, alpha=0.55, sss=0, emit="#ffffff", emit_strength=0.3)
    for k in range(7):
        a = rr.uniform(0, 6.28); r = rr.uniform(0.1, 0.55); z = -0.9 + ((k * 0.17 + bubbles) % 0.5)
        sphere(0.04 + 0.03 * rr.random(), (r * math.cos(a), r * math.sin(a) * 0.4 + 0.1, z), bm, seg=10, rings=6).parent = root
    for k in range(3):
        z = 1.25 + ((k * 0.33 + bubbles) % 1.0) * 0.6
        sphere(0.07 + 0.03 * k, (0.12 * math.sin(k * 2.1 + bubbles * 6), 0, z), mat("#bdf7ff", 0.1, alpha=0.55, sss=0, emit="#7fe8ff", emit_strength=0.5), seg=16, rings=8).parent = root
    cork = cyl(0.27, 0.22, (0, 0, 1.12), mat("#c68b52", 0.7), seg=24, bevel=0.04)
    cork.parent = root
    kit.face(root, -0.66, eye_dx=0.2, eye_z=-0.12, eye_r=0.12, expr=expr, brow=brow, scale=1.0, mouth_z=-0.36, look=look, blush="#ff8fa3")
    skin = mat("#7ad7f0", 0.35, sss=0.2, coat=0.4)
    glove = mat("#ffffff", 0.45, sss=0.05)
    P = {
        "idle": ((0, 14), (0, 14)), "wave": ((0, 14), (0, 155)), "point": ((0, 14), (80, 35)), "cheer": ((0, 150), (0, 150)),
        "think": ((0, 14), (125, 25)), "present": ((60, 50), (60, 50)), "surprise": ((10, 120), (10, 120)), "explain": ((50, 50), (95, 25)),
        "shrug": ((20, 65), (20, 65)), "hold": ((70, 14), (70, 14)),
    }[pose]
    chars._arm(root, "L", (-0.74, 0, -0.35), 0.42, 0.1, skin, glove, P[0])
    chars._arm(root, "R", (0.74, 0, -0.35), 0.42, 0.1, skin, glove, P[1])
    shoe = mat("#ff6b35", 0.35, coat=0.5)
    for x in (-0.38, 0.38):
        chars._leg(root, x, -1.0, 0.24, 0.11, skin, shoe)
    return root


# ═════════════════════════ glassware & lab kit ═════════════════════════
def test_tube(loc, h=2.2, r=0.22, liquid=None, fill=0.4, stopper=False, rim=True):
    root = empty("tube", loc)
    capsule(r, h, (0, 0, h / 2 - r), GL()).parent = root
    for o in root.children:
        pass
    if rim:
        torus(r, 0.03, (0, 0, h - r + 0.05), GL()).parent = root
    if liquid:
        lh = max(0.05, h * fill)
        capsule(r * 0.88, lh, (0, 0, lh / 2 - r * 0.9), LIQ(liquid)).parent = root
    if stopper:
        cyl(r * 1.02, 0.28, (0, 0, h - r + 0.12), mat("#e85d04" if stopper is True else stopper, 0.6), seg=24, bevel=0.03).parent = root
    return root


def beaker(loc, r=0.8, h=1.5, liquid=None, fill=0.55, lab=None):
    root = empty("beaker", loc)
    outer = revolve([(0.0, 0.0), (r, 0.0), (r, h), (r + 0.06, h + 0.02), (r - 0.04, h + 0.02), (r - 0.04, 0.05), (0.0, 0.05)], GL(), name="beaker")
    outer.parent = root
    if liquid:
        cyl(r - 0.06, h * fill, (0, 0, 0.05 + h * fill / 2), LIQ(liquid), seg=48).parent = root
    for k in range(4):
        box((0.18, 0.01, 0.015), (-r * 0.5, -r - 0.005, 0.3 + k * h * 0.18), mat("#ffffff", 0.4), bevel=0).parent = root
    return root


def conical_flask(loc, s=1.0, liquid=None, fill=0.35):
    root = empty("cflask", loc)
    revolve(cr([(0.0, 0.0), (0.9, 0.0), (0.95, 0.08), (0.5, 1.15), (0.28, 1.5), (0.28, 2.0), (0.0, 2.0)], 5), GL(), name="cf").parent = root
    if liquid:
        top = 2.0 * fill * 0.6
        rt = 0.95 - (0.45 * top / 1.15)
        revolve([(0.0, 0.04), (0.87, 0.04), (rt - 0.05, top), (0.0, top)], LIQ(liquid), name="cfl").parent = root
    root.scale = (s, s, s)
    return root


def bunsen(loc, flame=True, s=1.0, hot=False):
    root = empty("bunsen", loc)
    cyl(0.5, 0.12, (0, 0, 0.06), MP("dark"), seg=40, bevel=0.03).parent = root
    cyl(0.12, 1.2, (0, 0, 0.7), MP("steel"), seg=24).parent = root
    cyl(0.15, 0.2, (0, 0, 0.35), MP("gold"), seg=24).parent = root
    if flame:
        fl = mat("#5ab0ff", 0.2, emit="#4dabf7", emit_strength=6, alpha=0.75, sss=0)
        cone(0.14, 0.0, 0.9 if hot else 0.65, (0, 0, 1.75 if hot else 1.62), fl, seg=24).parent = root
        cone(0.08, 0.0, 0.35, (0, 0, 1.5), mat("#a5f3ff", 0.2, emit="#c0f7ff", emit_strength=8, sss=0), seg=16).parent = root
    root.scale = (s, s, s)
    return root


def stand(loc, h=4.0, base=(2.0, 1.2)):
    root = empty("stand", loc)
    box((base[0], base[1], 0.15), (0.4, 0, 0.075), MP("dark"), bevel=0.03).parent = root
    cyl(0.06, h, (-0.4, 0.2, h / 2), MP("steel"), seg=16).parent = root
    return root


def clamp_arm(loc, length=1.0):
    root = empty("clamp", loc)
    cyl(0.04, length, (length / 2, 0, 0), MP("steel"), rot=(0, R(90), 0), seg=12).parent = root
    box((0.12, 0.3, 0.2), (length, 0, 0), MP("grey"), bevel=0.03).parent = root
    return root


def tripod(loc, h=1.6):
    root = empty("tripod", loc)
    st = MP("steel")
    for k in range(3):
        a = k * 2.094
        curve([(0.6 * math.cos(a), 0.6 * math.sin(a), h), (0.8 * math.cos(a), 0.8 * math.sin(a), 0)], 0.035, st).parent = root
    torus(0.62, 0.04, (0, 0, h), st).parent = root
    return root


def white_tile(loc, w=2.4, d=1.6):
    return box((w, d, 0.08), loc, mat("#fbfbfb", 0.3, coat=0.6), bevel=0.03)


def bench(size=12, z=0.0, c="#d9c7a8"):
    return box((size, size * 0.6, 0.2), (0, 0, z - 0.1), mat(c, 0.7, sss=0, coat=0.1), bevel=0.02)


# ═════════════════════════ molecules (ball and stick) ═════════════════════════
ACOL = {"C": "#2b2d42", "H": "#f8f9fa", "O": "#e63946", "N": "#3a86ff", "Cl": "#43aa8b", "Br": "#9c4a1a", "S": "#ffd166", "Na": "#9d4edd", "Mg": "#adb5bd", "Fe": "#8d99ae"}
ARAD = {"C": 0.36, "H": 0.24, "O": 0.36, "N": 0.36, "Cl": 0.42, "Br": 0.46, "S": 0.42}


def molecule(atoms, bonds, loc=(0, 0, 0), s=1.0, name="mol"):
    """atoms: [(el, (x, y, z))]; bonds: [(i, j, order)]."""
    root = empty(name, loc)
    bm = mat("#ced4da", 0.35, coat=0.5, sss=0)
    for el, p in atoms:
        sphere(ARAD.get(el, 0.38), p, mat(ACOL.get(el, "#888"), 0.3, coat=0.7, sss=0.1), seg=32, rings=16).parent = root
    for i, j, o in bonds:
        a, b = V(atoms[i][1]), V(atoms[j][1])
        d = b - a
        perp = d.cross(V((0, 1, 0)))
        if perp.length < 1e-3:
            perp = d.cross(V((1, 0, 0)))
        perp.normalize()
        for k in range(o):
            off = perp * ((k - (o - 1) / 2) * 0.16)
            c = cyl(0.07, d.length, tuple((a + b) / 2 + off), bm if o == 1 else mat("#ff9f1c", 0.35, coat=0.5, sss=0), seg=12)
            c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            c.parent = root
    root.scale = (s, s, s)
    return root


TET = [V((0, 0, 1)), V((0.943, 0, -0.333)), V((-0.471, 0.816, -0.333)), V((-0.471, -0.816, -0.333))]


def chain(n, db=None, oh=False, br=()):
    """Zig-zag carbon chain along X with hydrogens; returns atoms, bonds. db = index (1-based) of carbon before the double bond."""
    atoms, bonds = [], []
    L = 1.5
    if n == 1:
        atoms.append(("C", (0, 0, 0)))
        for d in TET:
            atoms.append(("H", tuple(d * 1.1)))
            bonds.append((0, len(atoms) - 1, 1))
        return atoms, bonds
    for i in range(n):
        atoms.append(("C", (i * L * 0.87, 0, 0.45 if i % 2 else -0.45) if not db else (i * L * 0.85, 0, 0.42 if i % 2 else -0.42)))
    for i in range(n - 1):
        bonds.append((i, i + 1, 2 if db == i + 1 else 1))
    for i in range(n):
        cx, cy, cz = atoms[i][1]
        up = 1 if i % 2 else -1
        dbl = db is not None and (db == i or db == i + 1)
        dirs = []
        if dbl:
            dirs.append(V((0, 0, up)))
        else:
            dirs += [V((0, 0.85, up * 0.5)), V((0, -0.85, up * 0.5))]
        if i == 0:
            dirs.append(V((-0.85, 0, up * 0.5)) if not dbl else V((-0.85, 0, up * 0.5)))
        if i == n - 1:
            dirs.append(V((0.85, 0, up * 0.5)))
        need = 4 - ((2 if db == i else 0) + (2 if db == i + 1 else 0) + (1 if i > 0 and db != i else 0) + (1 if i < n - 1 and db != i + 1 else 0))
        dirs = dirs[:need]
        for k, d in enumerate(dirs):
            d = d.normalized()
            el = "H"
            if (i + 1) in br and k == 0:
                el = "Br"
            if oh and i == n - 1 and k == len(dirs) - 1:
                o = (cx + d.x * 1.35, cy + d.y * 1.35, cz + d.z * 1.35)
                atoms.append(("O", o))
                bonds.append((i, len(atoms) - 1, 1))
                hh = (o[0] + 0.7, o[1], o[2] + 0.6)
                atoms.append(("H", hh))
                bonds.append((len(atoms) - 2, len(atoms) - 1, 1))
                continue
            r = 1.1 if el == "H" else 1.55
            atoms.append((el, (cx + d.x * r, cy + d.y * r, cz + d.z * r)))
            bonds.append((i, len(atoms) - 1, 1))
    return atoms, bonds


def lattice_ions(loc, nx=6, nz=4, ny=1, r=0.42, sp=1.0, col="#e0a96d", e_col="#4dabf7", electrons=True, seed=3, odd=None):
    """Grid of positive metal ions (with + signs) in a sea of electrons. odd: [(ix, iz, color, r)] bigger/different atoms (alloy)."""
    root = empty("lattice", loc)
    im = mat(col, 0.25, metal=0.6, coat=0.6, sss=0)
    pm = mat("#ffffff", 0.3, sss=0)
    oddd = {(a, b): (c, rr) for a, b, c, rr in (odd or [])}
    for iy in range(ny):
        for iz in range(nz):
            for ix in range(nx):
                x, y, z = (ix - (nx - 1) / 2) * sp, iy * sp, (iz - (nz - 1) / 2) * sp
                if (ix, iz) in oddd and iy == 0:
                    c, rr = oddd[(ix, iz)]
                    sphere(rr, (x, y, z), mat(c, 0.25, metal=0.5, coat=0.6, sss=0), seg=32, rings=16).parent = root
                    continue
                sphere(r, (x, y, z), im, seg=32, rings=16).parent = root
                if iy == 0:
                    plus((x, y - r * 0.98, z), r * 0.55, pm).parent = root
    if electrons:
        rr = random.Random(seed)
        em = mat(e_col, 0.2, emit=e_col, emit_strength=2.0, coat=0.7, sss=0)
        for k in range(int(nx * nz * 1.6)):
            x = rr.uniform(-(nx - 1) / 2 * sp - 0.3, (nx - 1) / 2 * sp + 0.3)
            z = rr.uniform(-(nz - 1) / 2 * sp - 0.3, (nz - 1) / 2 * sp + 0.3)
            gx, gz = round(x / sp + (nx - 1) / 2), round(z / sp + (nz - 1) / 2)
            if abs(x - (gx - (nx - 1) / 2) * sp) < r * 0.9 and abs(z - (gz - (nz - 1) / 2) * sp) < r * 0.9:
                continue
            sphere(0.09, (x, -0.35, z), em, seg=12, rings=6).parent = root
    return root


def rock_lump(loc, r=0.6, c="#8d6e63", seed=1, metal=0.0, rough=0.8, squash=0.8):
    from .props import rock
    o = rock(r, loc, c, seed=seed, squash=squash, rough=rough)
    if metal:
        o.data.materials[0] = mat(c, 0.35, metal=metal, coat=0.3, sss=0)
    return o


def powder_pile(loc, r=0.6, h=0.35, c="#222222", rough=0.9):
    return sphere(r, (loc[0], loc[1], loc[2]), mat(c, rough, sss=0, coat=0), scale=(1, 1, h / r), seg=32, rings=12)


def flame(loc, s=1.0, col="#ffb347", core="#fff3b0", strength=8):
    root = empty("flame", loc)
    cone(0.22 * s, 0.0, 0.8 * s, (0, 0, 0.4 * s), mat(col, 0.2, emit=col, emit_strength=strength, alpha=0.85, sss=0), seg=24).parent = root
    cone(0.12 * s, 0.0, 0.45 * s, (0, 0, 0.25 * s), mat(core, 0.2, emit=core, emit_strength=strength * 1.4, sss=0), seg=16).parent = root
    return root


def fizz(center, n=14, spread=0.5, h=0.8, seed=2, r=0.05):
    rr = random.Random(seed)
    m = mat("#ffffff", 0.1, alpha=0.55, sss=0, coat=0.8)
    for k in range(n):
        sphere(r * (0.6 + rr.random()), (center[0] + rr.uniform(-spread, spread), center[1] + rr.uniform(-spread * 0.4, spread * 0.4), center[2] + rr.uniform(0, h)), m, seg=10, rings=6)
