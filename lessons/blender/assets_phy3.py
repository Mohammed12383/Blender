"""Physics units 8-11: the nucleus, radioactivity, half-life, safety."""
import math
import random

import bpy

from . import kit
from .assets_lib import asset
from .kit import V, box, capsule, cone, cyl, empty, ico, mat, sphere, torus, curve, stripes_mat
from .bioprops import revolve
from .props import prism_xz, rock
from .assets_bio1 import slab, ellipse
from .physprops import MP, plus, minus, text3d, ground, house, cloud, cr, bolt

R = math.radians
G = "phy3"

PROTON = lambda: mat("#ef476f", 0.3, coat=0.7, sss=0.2)
NEUTRON = lambda: mat("#adb5bd", 0.35, coat=0.6, sss=0.1)
ELECTRON = lambda: mat("#3a86ff", 0.2, emit="#4dabf7", emit_strength=1.5, coat=0.8)


def nucleons(n_p, n_n, loc=(0, 0, 0), r=0.2, seed=1, signs=True):
    """Packed cluster of protons (red, +) and neutrons (grey)."""
    rr = random.Random(seed)
    kinds = ["p"] * n_p + ["n"] * n_n
    rr.shuffle(kinds)
    pts = []
    n = len(kinds)
    for i in range(n):  # fibonacci-ish packing on shells
        if n == 1:
            pts.append((0, 0, 0)); break
        shell = 0 if i == 0 and n > 6 else 1
        k = i
        y = 1 - 2 * (k + 0.5) / n
        rad = math.sqrt(max(0, 1 - y * y))
        th = k * 2.39996
        R0 = r * (0.9 * n ** (1 / 3))
        pts.append((R0 * rad * math.cos(th), R0 * y, R0 * rad * math.sin(th)))
    pm, nm = PROTON(), NEUTRON()
    root = empty("nuc", loc)
    for (x, y, z), kd in zip(pts, kinds):
        s = sphere(r, (x, y, z), pm if kd == "p" else nm, seg=24, rings=12)
        s.parent = root
        if signs and kd == "p" and y < 0.05:
            pl = plus((x, y - r * 0.95, z), r * 0.8, mat("#ffffff", 0.3))
            pl.parent = root
    return root


def orbit(loc, rad, n_e=1, tilt=(R(70), 0, 0), phase=0.0, ring="#9be7ff"):
    pv = empty("orb", loc, rot=tilt)
    torus(rad, 0.015, (0, 0, 0), mat(ring, 0.2, emit="#5ad1ff", emit_strength=0.5)).parent = pv
    for k in range(n_e):
        a = phase + 2 * math.pi * k / n_e
        sphere(0.09, (rad * math.cos(a), rad * math.sin(a), 0), ELECTRON(), seg=16, rings=8).parent = pv
    return pv


# ═══════════════════ unit 8: the nucleus ═══════════════════
@asset("nucleus_3d", size=(560, 560), samples=40, group=G)
def nucleus_3d(ctx):
    kit.studio(scale=1.3)
    nucleons(6, 7, r=0.3, seed=4)
    kit.camera((0, -6.0, 0.8), (0, 0, 0), lens=55)
    ctx.anchor(dict(proton=(0.25, -0.8, 0.3), neutron=(-0.4, -0.7, -0.3), center=(0, -0.8, 0)))
    ctx.still()


@asset("nucleus_emit", size=(560, 480), loop=(24, 12), samples=24, group=G)
def nucleus_emit(ctx):
    kit.studio(scale=1.6)
    kit.camera((0, -8.0, 0.6), (0.9, 0, 0), lens=50)

    def upd(i, p):
        for o in list(bpy.context.scene.objects):
            if o.type in ("MESH", "CURVE", "EMPTY", "FONT") and o.name != "Cam":
                bpy.data.objects.remove(o, do_unlink=True)
        nucleons(8, 10, (-1.0, 0, 0), r=0.26, seed=9)
        d = 0.9 + p * 3.4
        nucleons(2, 2, (-1.0 + d, 0, 0.12 * math.sin(p * 6)), r=0.17, seed=2)
        for k in range(3):
            q = (p + k / 3) % 1
            sphere(0.05, (-1.0 + 0.9 + q * 3.0, 0, 0.25 * math.sin(q * 20)), mat("#ffe066", 0.2, emit="#ffd23f", emit_strength=5 * (1 - q)), seg=10, rings=6)
    ctx.loop(upd)


@asset("stadium_nucleus", size=(860, 500), samples=40, group=G)
def stadium_nucleus(ctx):
    kit.studio(scale=3.4, key=1000)
    box((10, 6.4, 0.1), (0, 0, 0), mat("#52b788", 0.8, sss=0, coat=0), bevel=0)
    for k in range(5):
        box((2.0, 6.4, 0.11), (-4 + k * 2.0, 0, 0.001), mat("#40916c", 0.8, sss=0, coat=0), bevel=0)
    wm = mat("#ffffff", 0.5, sss=0, coat=0)
    for x in (-4.8, 4.8):
        box((0.05, 6.0, 0.12), (x, 0, 0.01), wm, bevel=0)
    for y in (-3.0, 3.0):
        box((9.6, 0.05, 0.12), (0, y, 0.01), wm, bevel=0)
    box((0.05, 6.0, 0.12), (0, 0, 0.01), wm, bevel=0)
    torus(0.9, 0.03, (0, 0, 0.06), wm)
    st = mat("#457b9d", 0.5, coat=0.2)
    for k in range(3):
        box((11.5 + k * 0.8, 0.6, 0.4), (0, 3.6 + k * 0.5, 0.25 + k * 0.4), st, bevel=0.04)
        box((0.6, 7.6 + k * 1.0, 0.4), (-5.5 - k * 0.5, 0, 0.25 + k * 0.4), st, bevel=0.04)
        box((0.6, 7.6 + k * 1.0, 0.4), (5.5 + k * 0.5, 0, 0.25 + k * 0.4), st, bevel=0.04)
    sphere(0.09, (0, 0, 0.25), mat("#ffffff", 0.05, emit="#ffd23f", emit_strength=8, sss=0), seg=24, rings=12)
    torus(0.35, 0.015, (0, 0, 0.25), mat("#ffd23f", 0.2, emit="#ffd23f", emit_strength=3), rot=(R(90), 0, 0))
    rr = random.Random(5)
    for k in range(10):
        a = rr.uniform(0, 2 * math.pi)
        sphere(0.04, (4.5 * math.cos(a), 2.8 * math.sin(a), 0.3), ELECTRON(), seg=10, rings=6)
    kit.camera((0, -12.5, 7.5), (0, 0.4, 0), lens=38)
    ctx.anchor(dict(nucleus=(0, 0, 0.25), edge=(4.5, -2.8, 0.3), field=(-3.0, 0, 0.1)))
    ctx.still()


@asset("h_isotopes", size=(900, 420), samples=40, group=G)
def h_isotopes(ctx):
    kit.studio(scale=2.2)
    for k, (x, nn) in enumerate(((-3.0, 0), (0.0, 1), (3.0, 2))):
        nucleons(1, nn, (x, 0, 0), r=0.34, seed=k + 3)
        orbit((x, 0, 0), 1.2, 1, (R(75), R(10), 0), phase=0.5 + k)
    kit.camera((0, -11.0, 1.2), (0, 0, 0), lens=45)
    ctx.anchor(dict(h1=(-3.0, -0.3, 0), h2=(0.0, -0.3, 0), h3=(3.0, -0.3, 0), e1=(-3.0, -0.5, -1.0)))
    ctx.still()


# ═══════════════════ unit 9: radioactivity ═══════════════════
@asset("radon_house", size=(760, 640), samples=40, group=G)
def radon_house(ctx):
    kit.studio(scale=2.6, key=900)
    soil = mat("#8d6e63", 0.9, sss=0, coat=0)
    box((9, 3, 2.4), (0, 0, -1.2), soil, bevel=0.02)
    box((9, 3, 0.15), (0, 0, 0.0), MP("grass"), bevel=0.02)
    rr = random.Random(2)
    for k in range(9):
        rock(rr.uniform(0.25, 0.5), (rr.uniform(-3.8, 3.8), -1.35, rr.uniform(-2.0, -0.6)), rr.choice(["#6c757d", "#a1887f", "#5d4037"]), seed=k)
    house((0, 0.2, 0.08), 1.4)
    gas = mat("#80ed99", 0.2, emit="#57cc99", emit_strength=1.6, alpha=0.75, sss=0)
    for k in range(16):
        x = rr.uniform(-1.4, 1.4)
        z = rr.uniform(-1.9, 1.6)
        sphere(0.09 + rr.random() * 0.07, (x, -1.2, z), gas, seg=12, rings=6)
    kit.camera((0, -11.0, 0.6), (0, 0, 0.4), lens=45)
    ctx.anchor(dict(gas=(0.4, -1.3, -0.6), rocks=(-2.8, -1.4, -1.4), house=(0.8, -1.2, 1.3), ground=(3.0, -1.5, -0.5)))
    ctx.still()


@asset("geiger", size=(760, 520), samples=40, group=G)
def geiger(ctx):
    kit.studio(scale=1.8)
    box((2.4, 1.2, 1.5), (-0.6, 0, 0), mat("#ffc300", 0.35, coat=0.6), bevel=0.15)
    box((1.6, 0.05, 0.7), (-0.6, -0.62, 0.25), mat("#0b132b", 0.3), bevel=0.04)
    text3d("0583", (-0.6, -0.66, 0.25), 0.42, mat("#80ffdb", 0.2, emit="#80ffdb", emit_strength=4))
    for k, c in enumerate(("#e63946", "#2a9d8f", "#2b2d42")):
        cyl(0.11, 0.1, (-1.2 + k * 0.4, -0.62, -0.45), mat(c, 0.4), rot=(R(90), 0, 0), seg=24)
    sphere(0.25, (0.25, -0.6, -0.4), mat("#2b2d42", 0.4), scale=(1, 0.2, 1), seg=24, rings=12)
    curve([(0.6, 0, -0.3), (1.3, -0.3, -0.7), (1.9, -0.2, 0.0), (2.0, 0, 0.5)], 0.06, MP("dark"))
    cyl(0.17, 1.6, (2.0, 0, 1.25), mat("#dee2e6", 0.25, metal=0.7), seg=32)
    cyl(0.18, 0.08, (2.0, 0, 2.06), mat("#ff9f1c", 0.4, coat=0.6), seg=32)
    box((7, 3, 0.2), (0, 0, -0.85), mat("#e9ecef", 0.7, sss=0, coat=0), bevel=0.02)
    kit.camera((0.3, -7.2, 1.2), (0.6, 0, 0.4), lens=45)
    ctx.anchor(dict(display=(-0.6, -0.7, 0.25), tube=(2.0, -0.2, 1.5), window=(2.0, -0.1, 2.05), speaker=(0.25, -0.7, -0.4)))
    ctx.still()


def gamma_wave(p0, p1, amp=0.18, waves=6, m=None, r=0.035):
    p0, p1 = V(p0), V(p1)
    d = p1 - p0
    n = waves * 12
    pts = []
    for i in range(n + 1):
        t = i / n
        q = p0 + d * t
        pts.append((q.x, q.y, q.z + amp * math.sin(t * waves * 2 * math.pi)))
    return curve(pts, r, m or mat("#ffe066", 0.2, emit="#ffd23f", emit_strength=5, sss=0), res=6)


@asset("abg_particles", size=(940, 420), samples=40, group=G)
def abg_particles(ctx):
    kit.studio(scale=2.2)
    nucleons(2, 2, (-2.9, 0, 0), r=0.36, seed=7)
    sphere(0.26, (0.0, 0, 0), ELECTRON(), seg=24, rings=12)
    minus((0.0, -0.27, 0.0), 0.24, mat("#ffffff", 0.3))
    gamma_wave((1.9, 0, 0), (4.1, 0, 0), 0.3, 4, r=0.05)
    kit.camera((0.55, -11.5, 0.6), (0.55, 0, 0), lens=42)
    ctx.anchor(dict(alpha=(-3.0, -0.6, 0.0), beta=(0.0, -0.3, 0.0), gamma=(3.1, -0.2, 0.3)))
    ctx.still()


@asset("penetration", size=(940, 520), samples=40, group=G)
def penetration(ctx):
    kit.studio(scale=2.4, key=800)
    box((1.0, 1.0, 1.2), (-4.2, 0, 0), MP("lead"), bevel=0.08)
    sphere(0.18, (-3.7, -0.0, 0.0), mat("#c77dff", 0.2, emit="#c77dff", emit_strength=4, sss=0), seg=16, rings=8)
    box((0.04, 2.0, 2.6), (-2.0, 0, 0), mat("#fffdf5", 0.6, sss=0.1), bevel=0.01)
    box((0.14, 2.0, 2.6), (0.2, 0, 0), mat("#ced4da", 0.2, metal=0.9), bevel=0.02)
    box((0.9, 2.0, 2.6), (2.5, 0, 0), MP("lead"), bevel=0.04)
    red = mat("#ff4d6d", 0.2, emit="#ff4d6d", emit_strength=4, sss=0)
    blu = mat("#4dabf7", 0.2, emit="#4dabf7", emit_strength=4, sss=0)
    for k in range(4):
        sphere(0.11, (-3.4 + k * 0.4, -0.3, 0.75), red, seg=12, rings=6)
    for k in range(9):
        sphere(0.06, (-3.4 + k * 0.4, -0.3, 0.0), blu, seg=12, rings=6)
    gamma_wave((-3.6, -0.3, -0.75), (2.0, -0.3, -0.75), 0.15, 11)
    gamma_wave((3.0, -0.3, -0.75), (4.4, -0.3, -0.75), 0.07, 3, m=mat("#ffe066", 0.2, emit="#ffd23f", emit_strength=1.5, sss=0), r=0.02)
    box((14, 4, 0.2), (0, 0, -1.4), mat("#e9ecef", 0.7, sss=0, coat=0), bevel=0.02)
    kit.camera((0, -12.5, 2.4), (0, 0, 0.0), lens=42)
    ctx.anchor(dict(source=(-4.2, -0.6, 0.0), paper=(-2.0, -1.0, 1.1), aluminium=(0.2, -1.0, 1.1), lead=(2.5, -1.0, 1.1), alpha=(-2.4, -0.3, 0.75), beta=(-0.6, -0.3, 0.0), gamma=(3.8, -0.3, -0.75)))
    ctx.still()


@asset("deflection", size=(860, 520), samples=40, group=G)
def deflection(ctx):
    kit.studio(scale=2.4)
    box((5.0, 1.6, 0.12), (0.5, 0, 1.6), mat("#e63946", 0.3, coat=0.5), bevel=0.02)
    box((5.0, 1.6, 0.12), (0.5, 0, -1.6), mat("#3a86ff", 0.3, coat=0.5), bevel=0.02)
    for x in (-1.2, 0.2, 1.6):
        plus((x, -0.85, 1.6), 0.25, mat("#ffffff", 0.3))
        minus((x, -0.85, -1.6), 0.25, mat("#ffffff", 0.3))
    box((0.9, 0.9, 0.9), (-3.0, 0, 0), MP("lead"), bevel=0.06)
    red = mat("#ff4d6d", 0.2, emit="#ff4d6d", emit_strength=3, sss=0)
    blu = mat("#4dabf7", 0.2, emit="#4dabf7", emit_strength=3, sss=0)
    curve([(-2.5, 0, 0), (-0.5, 0, -0.08), (1.5, 0, -0.35), (3.4, 0, -0.75)], 0.04, red)
    curve([(-2.5, 0, 0), (-1.2, 0, 0.25), (0.0, 0, 0.95), (0.6, 0, 1.45)], 0.03, blu)
    gamma_wave((-2.5, 0, 0), (3.5, 0, 0), 0.08, 12, r=0.025)
    kit.camera((0, -10.5, 0.4), (0.2, 0, 0), lens=45)
    ctx.anchor(dict(alpha=(3.2, -0.1, -0.7), beta=(0.55, -0.1, 1.3), gamma=(3.4, -0.1, 0.0), plus=(1.6, -0.9, 1.7), minus=(1.6, -0.9, -1.7), source=(-3.0, -0.5, 0.0)))
    ctx.still()


@asset("smoke_detector", size=(620, 520), samples=40, group=G)
def smoke_detector(ctx):
    kit.studio(scale=1.6)
    box((6, 0.2, 6), (0, 0.5, 0), mat("#e9ecef", 0.7, sss=0, coat=0), bevel=0.02)
    rev = revolve(cr([(0.0, 0.0), (1.4, 0.0), (1.45, 0.2), (1.2, 0.45), (0.0, 0.5)]), mat("#f8f9fa", 0.35, coat=0.5), name="det")
    rev.rotation_euler = (R(90), 0, 0)
    rev.location = (0, 0.4, 0)
    for k in range(10):
        a = 2 * math.pi * k / 10
        box((0.5, 0.06, 0.08), (0.95 * math.cos(a), -0.06, 0.95 * math.sin(a)), mat("#ced4da", 0.5), rot=(0, -a, 0), bevel=0.02)
    sphere(0.08, (0.55, -0.12, 0.45), mat("#ff006e", 0.3, emit="#ff006e", emit_strength=6), seg=12, rings=6)
    cyl(0.2, 0.06, (0, -0.12, 0), mat("#c77dff", 0.3, emit="#c77dff", emit_strength=1.5), rot=(R(90), 0, 0), seg=24)
    rr = random.Random(4)
    sm = mat("#adb5bd", 0.9, alpha=0.45, sss=0)
    for k in range(14):
        sphere(rr.uniform(0.1, 0.22), (rr.uniform(-1.9, -0.6), -0.5, rr.uniform(-1.8, -0.8)), sm, seg=16, rings=8)
    kit.camera((0, -6.0, -0.6), (-0.2, 0, -0.3), lens=45)
    ctx.anchor(dict(source=(0, -0.2, 0.0), smoke=(-1.1, -0.9, -1.2), alarm=(0.55, -0.2, 0.45)))
    ctx.still()


@asset("thickness_gauge", size=(900, 520), samples=40, group=G)
def thickness_gauge(ctx):
    kit.studio(scale=2.2)
    st = mat("#ced4da", 0.25, metal=0.85)
    for x in (-2.6,):
        cyl(0.5, 2.4, (x, 0, 0.55), st, rot=(R(90), 0, 0), seg=48)
        cyl(0.5, 2.4, (x, 0, -0.55), st, rot=(R(90), 0, 0), seg=48)
    box((7.0, 2.0, 0.06), (0.8, 0, 0.0), mat("#fffdf5", 0.6, sss=0.1), bevel=0.01)
    box((0.7, 0.7, 0.6), (1.6, 0, -1.0), MP("lead"), bevel=0.06)
    sphere(0.12, (1.6, -0.0, -0.65), mat("#4dabf7", 0.2, emit="#4dabf7", emit_strength=3), seg=12, rings=6)
    blu = mat("#4dabf7", 0.2, emit="#4dabf7", emit_strength=3, sss=0)
    for k in range(4):
        sphere(0.05, (1.6, -0.3, -0.55 + k * 0.3), blu, seg=10, rings=6)
    cyl(0.17, 1.3, (1.6, 0, 1.0), mat("#dee2e6", 0.25, metal=0.7), seg=32)
    curve([(1.6, 0, 1.65), (2.4, 0, 2.0), (3.4, 0, 1.6)], 0.04, MP("dark"))
    box((1.2, 0.8, 0.8), (3.9, 0, 1.4), mat("#ffc300", 0.35, coat=0.6), bevel=0.1)
    box((0.8, 0.05, 0.35), (3.9, -0.42, 1.5), mat("#0b132b", 0.3), bevel=0.03)
    kit.camera((0.4, -10.5, 1.2), (0.6, 0, 0.3), lens=42)
    ctx.anchor(dict(rollers=(-2.6, -1.0, 1.0), paper=(0.0, -0.9, 0.0), source=(1.6, -0.4, -1.0), detector=(1.6, -0.2, 1.2), counter=(3.9, -0.5, 1.5)))
    ctx.still()


@asset("becquerel_film", size=(700, 480), samples=40, group=G)
def becquerel_film(ctx):
    kit.studio(scale=1.6)
    box((3.4, 2.4, 0.06), (0, 0, 0), mat("#1b1b1e", 0.4, sss=0, coat=0.3), bevel=0.02)
    box((3.1, 2.1, 0.07), (0, 0, 0.005), mat("#3c3c44", 0.5, sss=0), bevel=0.02)
    slab([(-0.8, 0.0), (0.3, 0.0), (0.3, 0.25), (0.6, 0.25), (0.6, -0.25), (0.3, -0.25), (0.3, 0.0)], 0.02, mat("#dee2e6", 0.4, emit="#ffffff", emit_strength=0.6), order=2).rotation_euler = (0, 0, 0)
    for o in bpy.data.objects:
        if o.name.startswith("slab"):
            o.location = (0.0, 0.0, 0.05)
    rock(0.45, (1.0, 0.3, 0.45), "#8d8f6b", seed=2)
    rock(0.3, (-1.0, 0.5, 0.35), "#9a8c5b", seed=4)
    kit.camera((0, -4.8, 4.6), (0, 0.1, 0), lens=45)
    ctx.anchor(dict(film=(-0.9, -0.8, 0.05), shadow=(-0.1, 0, 0.05), rock=(1.0, 0.3, 0.6)))
    ctx.still()


# ═══════════════════ unit 10: half-life ═══════════════════
@asset("pyramid_step", size=(860, 520), samples=40, group=G)
def pyramid_step(ctx):
    kit.studio(scale=3.0, key=1000)
    stone = mat("#e0c08a", 0.85, sss=0.02, coat=0)
    for k in range(6):
        w = 6.0 - k * 0.85
        box((w * 1.15, w * 0.9, 0.62), (0, 0, 0.31 + k * 0.62), stone, bevel=0.06)
    box((0.5, 0.1, 0.6), (0, -2.75, 0.3), mat("#5c4033", 0.7), bevel=0.02)
    ground(24, mat("#f2cc8f", 0.9, sss=0, coat=0), z=0)
    kit.camera((4.0, -12.5, 3.0), (0, 0, 1.6), lens=42)
    ctx.anchor(dict(top=(0, -0.6, 3.75), base=(2.5, -2.8, 0.3), door=(0, -2.8, 0.3)))
    ctx.still()


@asset("decay_dice", size=(760, 480), samples=40, group=G)
def decay_dice(ctx):
    """Grid of atoms: half decayed (dim) — randomness of decay."""
    kit.studio(scale=1.8)
    rr = random.Random(11)
    on = mat("#ef476f", 0.3, coat=0.7, sss=0.2)
    off = mat("#6c757d", 0.6, alpha=0.55, sss=0)
    for i in range(8):
        for j in range(5):
            dec = rr.random() < 0.5
            sphere(0.22, (-2.45 + i * 0.7, 0, -1.3 + j * 0.65), off if dec else on, seg=20, rings=10)
    kit.camera((0, -8.4, 0.2), (0, 0, 0), lens=45)
    ctx.still()


# ═══════════════════ unit 11: safety ═══════════════════
def trefoil(loc, s=1.0, rot=(R(90), 0, 0), bg=True):
    root = empty("tref", loc, rot=rot)
    blk = mat("#111111", 0.4, sss=0)
    if bg:
        cyl(1.25 * s, 0.05, (0, 0, -0.03), mat("#ffd60a", 0.4, coat=0.5), seg=64).parent = root
    cyl(0.18 * s, 0.06, (0, 0, 0.02), blk, seg=32).parent = root
    for k in range(3):
        a0 = R(90 + k * 120 - 30)
        pts = [(0.3 * s * math.cos(a0 + t * R(60) / 8), 0.3 * s * math.sin(a0 + t * R(60) / 8)) for t in range(9)]
        pts += [(1.0 * s * math.cos(a0 + t * R(60) / 8), 1.0 * s * math.sin(a0 + t * R(60) / 8)) for t in range(8, -1, -1)]
        sl = prism_xz(pts, 0.06, blk, bevel=0)
        sl.rotation_euler = (R(-90), 0, 0)
        sl.location = (0, 0, 0.02)
        sl.parent = root
    return root


@asset("trefoil_sign", size=(520, 520), samples=40, group=G)
def trefoil_sign(ctx):
    kit.studio(scale=1.4)
    yl = mat("#ffd60a", 0.35, coat=0.6)
    prism_xz([(-1.6, -1.0), (1.6, -1.0), (0, 1.8)], 0.15, yl, bevel=0.06)
    prism_xz([(-1.38, -0.86), (1.38, -0.86), (0, 1.53)], 0.17, mat("#111111", 0.4, sss=0), bevel=0)
    prism_xz([(-1.24, -0.78), (1.24, -0.78), (0, 1.36)], 0.19, yl, bevel=0)
    trefoil((0, -0.12, -0.05), 0.62, bg=False)
    kit.camera((0, -6.5, 0.3), (0, 0, 0.3), lens=50)
    ctx.anchor(dict(sign=(0, -0.2, 0.0)))
    ctx.still()


@asset("lead_box", size=(700, 560), samples=40, group=G)
def lead_box(ctx):
    kit.studio(scale=1.8)
    outer = box((2.4, 1.8, 1.4), (0, 0, 0.7), mat("#2a9d8f", 0.4, coat=0.3), bevel=0.06)
    inner = box((1.9, 1.3, 1.4), (0, 0, 1.0), mat("#fff"), bevel=0)
    mod = outer.modifiers.new("b", "BOOLEAN"); mod.object = inner; mod.operation = "DIFFERENCE"; inner.hide_render = True
    lead = box((1.9, 1.3, 1.1), (0, 0, 0.85), MP("lead"), bevel=0.02)
    inn = box((1.5, 0.9, 1.0), (0, 0, 1.1), mat("#fff"), bevel=0)
    m2 = lead.modifiers.new("b", "BOOLEAN"); m2.object = inn; m2.operation = "DIFFERENCE"; inn.hide_render = True
    cyl(0.22, 0.3, (0, 0, 0.5), mat("#adb5bd", 0.3, metal=0.8), seg=32, bevel=0.03)
    sphere(0.1, (0, 0, 0.7), mat("#c77dff", 0.2, emit="#c77dff", emit_strength=3), seg=16, rings=8)
    pv = empty("lid", (0, 0.9, 1.4), rot=(R(-110), 0, 0))
    box((2.4, 1.8, 0.2), (0, -0.9, 0.1), mat("#2a9d8f", 0.4, coat=0.3), bevel=0.05).parent = pv
    box((1.9, 1.3, 0.12), (0, -0.9, -0.02), MP("lead"), bevel=0.02).parent = pv
    trefoil((0, -0.92, 0.7), 0.38)
    box((9, 5, 0.2), (0, 0, -0.1), mat("#e9ecef", 0.7, sss=0, coat=0), bevel=0.02)
    kit.camera((1.6, -6.8, 3.4), (0, 0.1, 0.7), lens=45)
    ctx.anchor(dict(lead=(-0.85, -0.5, 1.1), source=(0, 0, 0.7), sign=(0, -0.95, 0.7), lid=(0, 1.2, 2.3)))
    ctx.still()


@asset("tongs_source", size=(760, 440), samples=40, group=G)
def tongs_source(ctx):
    kit.studio(scale=1.8)
    st = mat("#ced4da", 0.25, metal=0.85)
    for dz in (0.08, -0.08):
        box((3.6, 0.12, 0.06), (0.4, 0, dz + (0.12 if dz > 0 else -0.12)), st, rot=(0, R(3 if dz > 0 else -3), 0), bevel=0.02)
    box((0.9, 0.3, 0.5), (2.4, 0, 0), mat("#e63946", 0.4, coat=0.3), bevel=0.1)
    cyl(0.25, 0.25, (-1.55, 0, 0), mat("#adb5bd", 0.3, metal=0.8), rot=(0, 0, 0), seg=32, bevel=0.03)
    sphere(0.08, (-1.55, -0.2, 0.0), mat("#c77dff", 0.2, emit="#c77dff", emit_strength=4), seg=12, rings=6)
    box((9, 0.2, 5), (0, 0.8, 0), mat("#e9ecef", 0.6, sss=0, coat=0), bevel=0.02)
    kit.camera((0, -6.5, 1.6), (0.3, 0, 0), lens=45)
    ctx.anchor(dict(source=(-1.55, -0.3, 0.0), handle=(2.4, -0.3, 0.0), tongs=(0.4, -0.2, 0.15)))
    ctx.still()


@asset("dna_damage", size=(620, 760), samples=40, group=G)
def dna_damage(ctx):
    kit.studio(scale=2.0)
    cols = ["#ef476f", "#ffd166", "#06d6a0", "#118ab2"]
    for strand, ph in ((0, 0.0), (1, math.pi)):
        pts = [(0.7 * math.cos(t * 0.5 + ph), 0.7 * math.sin(t * 0.5 + ph), -3.0 + t * 0.2) for t in range(31) if not (13 <= t <= 16 and strand == 0)]
        seg1 = [p for p in pts if p[2] < -0.4]
        seg2 = [p for p in pts if p[2] > -0.4]
        for sg in (seg1, seg2):
            if len(sg) > 1:
                curve(sg, 0.09, mat("#7209b7" if strand else "#3a0ca3", 0.3, coat=0.6), res=8)
    for t in range(0, 31, 2):
        if 12 <= t <= 17:
            continue
        a = t * 0.5
        z = -3.0 + t * 0.2
        p0 = (0.7 * math.cos(a), 0.7 * math.sin(a), z)
        p1 = (0.7 * math.cos(a + math.pi), 0.7 * math.sin(a + math.pi), z)
        curve([p0, p1], 0.05, mat(cols[t // 2 % 4], 0.35, coat=0.5), res=2)
    bolt([(2.2, -0.6, 1.4), (1.4, -0.6, 0.6), (1.8, -0.6, 0.2), (0.6, -0.6, -0.4)], mat("#ffe066", 0.2, emit="#ffd23f", emit_strength=6), 0.06)
    for k in range(6):
        a = k * 1.1
        sphere(0.06, (0.3 + 0.6 * math.cos(a), -0.4, -0.4 + 0.5 * math.sin(a)), mat("#ffe066", 0.2, emit="#ffd23f", emit_strength=4), seg=10, rings=6)
    kit.camera((0, -9.5, 0.2), (0.3, 0, -0.1), lens=45)
    ctx.anchor(dict(break_=(0.3, -0.6, -0.4), helix=(-0.6, -0.4, 1.6), ray=(2.0, -0.6, 1.2)))
    ctx.still()
