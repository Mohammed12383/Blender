"""Physics units 4-7: forces, moments & centre of mass, work & power, pressure."""
import math
import random

import bpy

from . import kit
from .assets_lib import asset
from .kit import V, box, capsule, cone, cyl, empty, ico, mat, sphere, torus, curve, stripes_mat
from .bioprops import revolve
from .props import prism_xz
from .assets_bio1 import slab, ellipse
from .physprops import MP, plus, minus, text3d, ground, house, cloud, cr

R = math.radians
G = "phy2"


def helix(top, bottom, r=0.25, turns=10, wire=0.035, m=None, n=24):
    """Coil spring from z=top down to z=bottom (x=y=0)."""
    pts = []
    tot = turns * n
    for i in range(tot + 1):
        a = 2 * math.pi * i / n
        z = top + (bottom - top) * i / tot
        pts.append((r * math.cos(a), r * math.sin(a), z))
    pts = [(0, 0, top + 0.15)] + pts + [(0, 0, bottom - 0.15)]
    return curve(pts, wire, m or MP("steel"), res=4)


def wheel(loc, r=0.35, w=0.22, rot=(R(90), 0, 0), tyre="#2b2d42", hub="#d9d9d9"):
    root = empty("wheel", loc, rot=rot)
    torus(r * 0.78, r * 0.28, (0, 0, 0), mat(tyre, 0.6, coat=0.1), scale=(1, 1, w / (r * 0.56))).parent = root
    cyl(r * 0.55, w * 0.9, (0, 0, 0), mat(hub, 0.3, metal=0.6), seg=32).parent = root
    return root


# ═══════════════════ unit 4: forces ═══════════════════
@asset("rollercoaster", size=(900, 560), samples=40, group=G)
def rollercoaster(ctx):
    kit.studio(scale=2.6, key=900, fill=260)
    path = [(-5.0, 0, 1.0), (-3.6, 0, 3.4), (-2.6, 0, 3.6), (-1.6, 0, 2.0), (-0.6, 0, 0.3), (0.6, 0, 0.3), (1.6, 0, 1.6), (1.9, 0, 2.6), (1.4, 0, 3.2), (0.8, 0, 2.6),
            (1.3, 0, 1.0), (2.6, 0, 0.4), (4.2, 0, 0.4), (5.4, 0, 1.2)]
    rail = mat("#e63946", 0.3, metal=0.4, coat=0.5)
    for dy in (-0.25, 0.25):
        curve([(x, y + dy * (1 if i < 8 or i > 10 else 1), z) for i, (x, y, z) in enumerate(path)], 0.06, rail, res=24)
    sup = mat("#f4f4f4", 0.4, metal=0.3)
    for (x, z) in ((-4.2, 2.3), (-3.0, 3.6), (-1.8, 2.3), (2.0, 2.4), (3.4, 0.4), (4.8, 0.8), (-0.0, 0.3)):
        cyl(0.07, z + 0.6, (x, 0.45, (z - 0.6) / 2), sup, seg=12)
    ground(16, mat("#bde0a0", 0.8, sss=0, coat=0), z=-0.6)
    cars = mat("#ffd23f", 0.3, coat=0.6)
    for k, (x, z, a) in enumerate(((-2.9, 3.85, -8), (-2.25, 3.62, -22))):
        c = box((0.6, 0.7, 0.4), (x, 0, z), cars, rot=(0, R(-a), 0), bevel=0.12)
        sphere(0.13, (x, -0.12, z + 0.3), mat("#ffb4a2", 0.5), seg=16, rings=8)
    kit.camera((0, -12.5, 2.2), (0, 0, 1.6), lens=40)
    ctx.anchor(dict(drop=(-1.1, -0.3, 1.2), top=(-2.6, -0.3, 3.9), loop=(1.4, -0.3, 2.4), brake=(3.6, -0.3, 0.5)))
    ctx.still()


@asset("shuttle", size=(560, 780), samples=40, group=G)
def shuttle(ctx):
    kit.studio(scale=2.6, key=900)
    tank = mat("#e07a2f", 0.6, sss=0.05)
    cyl(0.75, 6.0, (0, 0.5, 0.6), tank, seg=48)
    cone(0.75, 0.0, 1.4, (0, 0.5, 4.3), tank, seg=48)
    white = mat("#f4f4f4", 0.4, coat=0.3)
    for x in (-1.05, 1.05):
        cyl(0.36, 5.6, (x, 0.5, 0.3), white, seg=32)
        cone(0.36, 0.0, 0.9, (x, 0.5, 3.55), white, seg=32)
        cone(0.3, 0.42, 0.5, (x, 0.5, -2.7), MP("dark"), seg=24)
        cone(0.42, 0.05, 2.4, (x, 0.5, -4.1), mat("#ffd166", 0.2, emit="#ff9f1c", emit_strength=8, sss=0), seg=24)
    orb = capsule(0.55, 3.8, (0, -0.55, 0.2), white)
    cone(0.56, 0.0, 0.9, (0, -0.55, 2.55), white, seg=32, scale=(1, 1, 1))
    prism_xz([(-1.6, -2.0), (0, 0.6), (1.6, -2.0)], 0.12, white).location = (0, -0.6, 0)
    box((0.08, 0.9, 1.2), (0, -0.4, -1.4), white, rot=(R(20), 0, 0), bevel=0.03)
    box((0.7, 0.05, 0.25), (0, -1.1, 1.85), mat("#1d3557", 0.2, coat=0.9), bevel=0.05)
    for x in (-0.2, 0.2):
        cone(0.18, 0.25, 0.35, (x, -0.55, -1.9), MP("dark"), seg=16)
    cloud((0, 0.6, -5.2), 1.3)
    cloud((-1.6, 0.4, -5.0), 1.0)
    cloud((1.6, 0.4, -5.0), 1.0)
    kit.camera((2.5, -13.0, 0.4), (0, 0, -0.3), lens=42)
    ctx.anchor(dict(boosters=(1.05, -0.2, 1.2), tank=(0, -0.1, 3.4), orbiter=(0, -1.1, 0.6), flame=(-1.05, -0.2, -3.8)))
    ctx.still()


@asset("crate", size=(540, 500), samples=40, group=G)
def crate(ctx):
    kit.studio(scale=1.4)
    wood = mat("#c68b52", 0.65, sss=0.05)
    dark = mat("#8d5a2b", 0.6)
    box((1.8, 1.8, 1.6), (0, 0, 0.8), wood, bevel=0.04)
    for z in (0.12, 1.48):
        box((1.86, 1.86, 0.22), (0, 0, z), dark, bevel=0.03)
    for x in (-0.83, 0.83):
        box((0.22, 1.86, 1.6), (x, 0, 0.8), dark, bevel=0.03)
    box((1.5, 0.05, 0.2), (0, -0.93, 0.8), dark, rot=(0, R(-40), 0), bevel=0.02)
    box((5.0, 3.0, 0.2), (0, 0, -0.1), mat("#d6ccc2", 0.7, sss=0, coat=0), bevel=0.02)
    kit.camera((0, -7.4, 2.0), (0, 0, 0.6), lens=50)
    ctx.anchor(dict(center=(0, -0.9, 0.8), top=(0, -0.5, 1.6), bottom=(0, -0.9, 0.0), left=(-0.9, -0.9, 0.8), right=(0.9, -0.9, 0.8)))
    ctx.still()


def car(loc=(0, 0, 0), body="#e63946", s=1.0):
    root = empty("car", loc)
    bm = mat(body, 0.25, coat=0.8, sss=0.05)
    slab([(-2.1, 0.35), (-2.1, 0.95), (-1.3, 1.05), (-0.8, 1.95), (0.9, 1.95), (1.55, 1.1), (2.25, 0.95), (2.25, 0.35)], 1.6, bm, bevel=0.12, order=2).parent = root
    gl = mat("#a8dadc", 0.05, coat=1.0)
    slab([(-0.75, 1.1), (-0.45, 1.75), (0.0, 1.75), (0.0, 1.1)], 1.9, gl, bevel=0.02, order=2).parent = root
    slab([(0.2, 1.1), (0.2, 1.75), (0.75, 1.75), (1.25, 1.1)], 1.9, gl, bevel=0.02, order=2).parent = root
    for x in (-1.25, 1.35):
        wheel((x, -0.92, 0.42), 0.42, 0.3).parent = root
        wheel((x, 0.92, 0.42), 0.42, 0.3).parent = root
    sphere(0.12, (2.12, -0.55, 0.75), mat("#fff3b0", 0.2, emit="#ffe066", emit_strength=3), seg=16, rings=8).parent = root
    root.scale = (s, s, s)
    return root


@asset("car_side", size=(820, 440), samples=40, group=G)
def car_side(ctx):
    kit.studio(scale=1.9)
    car()
    box((9, 3, 0.2), (0, 0, -0.1), mat("#6c757d", 0.7, sss=0, coat=0), bevel=0.02)
    for x in (-3, -1, 1, 3):
        box((1.0, 0.05, 0.02), (x, -1.4, 0.01), mat("#ffffff", 0.5), bevel=0)
    kit.camera((0, -9.5, 1.2), (0, 0, 0.85), lens=50)
    ctx.anchor(dict(front=(2.2, -0.8, 0.9), back=(-2.1, -0.8, 0.9), center=(0, -0.8, 0.9), road=(0, -1.2, 0.0)))
    ctx.still()


def chute(loc, r=1.6, cols=("#e63946", "#ffffff"), lines_to=None, h=0.9):
    root = empty("chute", loc)
    m = stripes_mat(cols[0], cols[1], scale=4.0, axis="X")
    c = sphere(r, (0, 0, 0), m, scale=(1, 1, h / r), seg=48, rings=24)
    c.parent = root
    bpy.context.view_layer.objects.active = c
    # cut lower half
    cut = box((r * 3, r * 3, r * 2), (0, 0, -r), mat("#fff"), bevel=0)
    cut.parent = root
    mod = c.modifiers.new("b", "BOOLEAN"); mod.object = cut; mod.operation = "DIFFERENCE"; cut.hide_render = True
    if lines_to is not None:
        for k in range(8):
            a = 2 * math.pi * k / 8
            curve([(loc[0] + r * 0.95 * math.cos(a), loc[1] + r * 0.95 * math.sin(a), loc[2]), lines_to], 0.008, mat("#495057", 0.5))
    return root


@asset("parachutist", size=(560, 760), samples=40, group=G)
def parachutist(ctx):
    kit.studio(scale=2.0)
    chute((0, 0, 2.2), 1.8, lines_to=(0, 0, -0.3))
    suit = mat("#2a6fdb", 0.5, coat=0.2)
    capsule(0.28, 0.9, (0, 0, -0.75), suit)
    sphere(0.24, (0, 0, -0.05), mat("#f1c27d", 0.5), seg=24, rings=12)
    sphere(0.26, (0, 0.02, 0.02), mat("#ffd23f", 0.3, coat=0.7), scale=(1, 1, 0.75), seg=24, rings=12)
    for sx in (-1, 1):
        curve([(sx * 0.25, 0, -0.45), (sx * 0.45, 0, -0.1), (sx * 0.2, 0, 0.1)], 0.08, suit)
        curve([(sx * 0.12, 0, -1.2), (sx * 0.18, 0, -1.6), (sx * 0.12, 0, -1.9)], 0.1, suit)
    kit.camera((0, -10.5, 0.6), (0, 0, 0.5), lens=45)
    ctx.anchor(dict(canopy=(0, -1.8, 2.6), person=(0, -0.4, -0.8), feet=(0, -0.3, -1.95)))
    ctx.still()


@asset("capsule_chute", size=(600, 780), samples=40, group=G)
def capsule_chute(ctx):
    kit.studio(scale=2.4)
    for (x, z, c) in ((-1.9, 2.6, ("#ff9f1c", "#ffffff")), (0, 3.2, ("#e63946", "#ffffff")), (1.9, 2.6, ("#ff9f1c", "#ffffff"))):
        chute((x, 0, z), 1.2, cols=c, lines_to=(0, 0, -0.6), h=0.7)
    cone(1.1, 0.45, 1.4, (0, 0, -1.3), mat("#dee2e6", 0.35, metal=0.5), seg=48)
    cyl(1.12, 0.25, (0, 0, -2.05), mat("#6c4f3d", 0.6), seg=48)
    box((0.35, 0.05, 0.3), (0, -0.82, -1.2), mat("#1d3557", 0.1, coat=0.9), bevel=0.06)
    kit.camera((0, -13.0, 0.8), (0, 0, 0.6), lens=45)
    ctx.anchor(dict(chutes=(0, -1.2, 3.4), capsule=(0.6, -1.0, -1.3)))
    ctx.still()


@asset("a380", size=(900, 480), samples=40, group=G)
def a380(ctx):
    kit.studio(scale=3.0, key=900)
    white = mat("#f8f9fa", 0.35, coat=0.5)
    blue = mat("#1d3557", 0.35, coat=0.5)
    capsule(0.85, 8.0, (0, 0, 0), white, rot=(0, R(90), 0))
    cone(0.85, 0.2, 1.6, (-4.9, 0, 0.25), white, rot=(0, R(-90), 0), seg=32)
    prism_xz([(-1.0, 0), (1.2, 0), (-1.8, 4.8), (-2.5, 4.8)], 0.14, white, bevel=0.02).rotation_euler = (R(90), 0, 0)
    w2 = prism_xz([(-1.0, 0), (1.2, 0), (-1.8, -4.8), (-2.5, -4.8)], 0.14, white, bevel=0.02)
    w2.rotation_euler = (R(90), 0, 0)
    for o in bpy.data.objects:
        if o.name.startswith("prism"):
            o.location.z = -0.35
    prism_xz([(-5.6, 0.4), (-4.4, 0.4), (-5.9, 2.4), (-6.3, 2.4)], 0.12, blue, bevel=0.02)
    for yy in (-1.6, 1.6):
        prism_xz([(-5.4, 0), (-4.6, 0), (-5.9, 1.3), (-6.2, 1.3)], 0.1, white, bevel=0.02).rotation_euler = (R(90 if yy > 0 else -90), 0, 0)
    for y in (-1.8, -3.2, 1.8, 3.2):
        x = -0.2 - abs(y) * 0.28
        cyl(0.32, 1.0, (x + 0.6, y, -0.75), white, rot=(0, R(90), 0), seg=32)
        cyl(0.27, 0.05, (x + 1.1, y, -0.75), MP("dark"), rot=(0, R(90), 0), seg=32)
    for k in range(14):
        sphere(0.08, (3.0 - k * 0.5, -0.82, 0.25), blue, seg=12, rings=6)
        sphere(0.08, (3.0 - k * 0.5, -0.82, -0.25), blue, seg=12, rings=6)
    box((0.6, 0.06, 0.25), (4.05, -0.6, 0.35), mat("#1d3557", 0.1, coat=0.9), rot=(0, 0, R(35)), bevel=0.04)
    kit.camera((6.0, -15.0, 4.5), (0, 0, 0), lens=40)
    ctx.anchor(dict(engine=(-0.1, -1.9, -0.8), body=(0, -0.9, 0.2), wing=(-1.4, -3.6, -0.35), nose=(4.6, -0.4, 0)))
    ctx.still()


def weight_stack(loc, n=3, m=None):
    m = m or mat("#adb5bd", 0.35, metal=0.7)
    for k in range(n):
        cyl(0.28, 0.2, (loc[0], loc[1], loc[2] - 0.12 - k * 0.24), m, seg=32, bevel=0.03)
    cyl(0.03, 0.3 + n * 0.24, (loc[0], loc[1], loc[2] - 0.2 - n * 0.12), m, seg=8)
    torus(0.07, 0.02, (loc[0], loc[1], loc[2] + 0.05), m, rot=(R(90), 0, 0))


@asset("spring_load", size=(640, 760), samples=40, group=G)
def spring_load(ctx):
    kit.studio(scale=2.0)
    wood = MP("wood")
    box((3.6, 1.4, 0.2), (0, 0, -3.0), wood, bevel=0.04)
    cyl(0.07, 6.0, (-1.6, 0, 0), MP("steel"), seg=16)
    box((3.4, 0.25, 0.25), (0.05, 0, 2.95), MP("steel"), bevel=0.03)
    # ruler
    r = box((0.45, 0.06, 4.6), (1.75, 0, 0.55), mat("#ffe8a3", 0.5), bevel=0.02)
    for k in range(24):
        box((0.18 if k % 5 else 0.3, 0.02, 0.015), (1.62 + (0.06 if k % 5 else 0.12), -0.04, 2.8 - k * 0.19), MP("dark"), bevel=0)
    # unloaded and loaded spring
    helix(2.8, 1.2, 0.22, 9, m=MP("steel")).location = (-0.6, 0, 0)
    helix(2.8, -0.2, 0.22, 9, m=MP("steel")).location = (0.75, 0, 0)
    weight_stack((0.75, 0, -0.38), 4, mat("#e63946", 0.35, coat=0.4))
    kit.camera((0, -10.5, 0.4), (0.2, 0, 0.0), lens=45)
    ctx.anchor(dict(spring_a=(-0.6, -0.3, 2.0), spring_b=(0.75, -0.3, 1.0), load=(0.75, -0.3, -0.9), ruler=(1.75, -0.1, 0.0), top=(0.2, -0.2, 2.95),
                    end_a=(-0.6, -0.3, 1.05), end_b=(0.75, -0.3, -0.35)))
    ctx.still()


@asset("trolley_pulley", size=(940, 480), samples=40, group=G)
def trolley_pulley(ctx):
    kit.studio(scale=2.6, key=800)
    box((8.0, 2.0, 0.3), (0, 0, -0.15), MP("wood"), bevel=0.04)
    for x in (-3.6, 3.6):
        box((0.3, 0.3, 3.0), (x, 0.6, -1.8), MP("wood"), bevel=0.03)
    box((7.0, 0.8, 0.08), (-0.3, 0, 0.04), MP("grey"), bevel=0.02)
    tro = mat("#2a6fdb", 0.35, coat=0.6)
    box((1.4, 0.7, 0.45), (-1.5, 0, 0.55), tro, bevel=0.08)
    for dx in (-0.45, 0.45):
        for dy in (-0.38, 0.38):
            wheel((-1.5 + dx, dy, 0.2), 0.16, 0.08, tyre="#222")
    for k in range(3):
        cyl(0.18, 0.12, (-1.8 + k * 0.32, 0, 0.85), mat("#adb5bd", 0.35, metal=0.7), seg=24, bevel=0.02)
    # light gate
    gate = mat("#343a40", 0.4)
    box((0.12, 0.12, 1.4), (0.6, -0.6, 0.7), gate, bevel=0.02)
    box((0.12, 0.12, 1.4), (0.6, 0.6, 0.7), gate, bevel=0.02)
    box((0.14, 1.32, 0.14), (0.6, 0, 1.4), gate, bevel=0.02)
    sphere(0.05, (0.6, -0.53, 0.9), mat("#ff006e", 0.3, emit="#ff006e", emit_strength=6), seg=12, rings=6)
    # pulley at the edge
    cyl(0.32, 0.12, (4.05, 0, 0.32), mat("#e9ecef", 0.3, metal=0.6), rot=(R(90), 0, 0), seg=32, bevel=0.02)
    box((0.5, 0.2, 0.5), (3.85, 0, 0.05), MP("dark"), bevel=0.04)
    s = mat("#f8f9fa", 0.6)
    curve([(-0.8, 0, 0.55), (4.05, 0, 0.64)], 0.012, s)
    curve([(4.37, 0, 0.32), (4.37, 0, -1.3)], 0.012, s)
    weight_stack((4.37, 0, -1.25), 3, mat("#e63946", 0.35, coat=0.4))
    kit.camera((0.5, -12.0, 1.8), (0.4, 0, -0.3), lens=42)
    ctx.anchor(dict(trolley=(-1.5, -0.4, 0.6), pulley=(4.05, -0.2, 0.4), masses=(4.37, -0.3, -1.6), gate=(0.6, -0.7, 1.2), string=(1.8, -0.1, 0.6)))
    ctx.still()


# ═══════════════════ unit 5: moments ═══════════════════
@asset("door_hinge", size=(600, 760), samples=40, group=G)
def door_hinge(ctx):
    kit.studio(scale=1.8)
    frame = mat("#f1e3c8", 0.7, sss=0.03)
    box((0.25, 0.4, 5.2), (-1.7, 0.3, 0), frame, bevel=0.02)
    box((3.6, 0.4, 0.25), (0.0, 0.3, 2.7), frame, bevel=0.02)
    pv = empty("door", (-1.55, 0, 0), rot=(0, 0, R(-28)))
    d = box((3.0, 0.16, 5.0), (1.5, 0, 0), mat("#a5683b", 0.55, coat=0.25), bevel=0.04)
    d.parent = pv
    for z in (1.5, -1.5):
        box((2.2, 0.04, 1.6), (1.5, -0.09, z * 0.95), mat("#93592f", 0.55), bevel=0.06).parent = pv
    for z in (1.9, -1.9):
        cyl(0.07, 0.5, (0.0, -0.05, z), MP("gold"), seg=16).parent = pv
    knob = mat("#e8b931", 0.25, metal=0.85)
    sphere(0.13, (2.7, -0.25, 0.0), knob, seg=24, rings=12).parent = pv
    cyl(0.04, 0.2, (2.7, -0.15, 0.0), knob, rot=(R(90), 0, 0), seg=12).parent = pv
    box((8, 6, 0.2), (0, 0, -2.6), mat("#d6ccc2", 0.7, sss=0, coat=0), bevel=0.02)
    kit.camera((1.6, -9.5, 0.9), (0.2, 0, 0.0), lens=45)
    import mathutils
    m = pv.matrix_world.copy() if False else None
    a = R(-28)
    hx = lambda x, y, z: (-1.55 + x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)
    ctx.anchor(dict(hinge=hx(0.0, -0.1, 0.0), handle=hx(2.7, -0.3, 0.0), mid=hx(1.4, -0.1, 0.0)))
    ctx.still()


@asset("seesaw", size=(900, 460), samples=40, group=G)
def seesaw(ctx):
    kit.studio(scale=2.6, key=800)
    prism_xz([(-0.6, -0.9), (0.6, -0.9), (0, 0.2)], 0.9, mat("#2a9d8f", 0.4, coat=0.4), bevel=0.05)
    box((7.0, 0.7, 0.18), (0, 0, 0.3), mat("#ffb703", 0.4, coat=0.5), bevel=0.05)
    sphere(0.12, (0, -0.48, 0.0), MP("steel"), seg=16, rings=8)
    for x in (-3.0, 3.0):
        cyl(0.06, 0.5, (x, 0, 0.6), MP("steel"), seg=12)
    blk = mat("#e63946", 0.35, coat=0.5)
    box((0.8, 0.6, 0.8), (-2.2, 0, 0.8), blk, bevel=0.08)
    blu = mat("#3a86ff", 0.35, coat=0.5)
    box((0.6, 0.6, 0.6), (2.2, 0, 0.7), blu, bevel=0.08)
    box((0.6, 0.6, 0.45), (1.1, 0, 0.62), blu, bevel=0.08)
    ground(14, mat("#bde0a0", 0.8, sss=0, coat=0), z=-0.9)
    kit.camera((0, -11.0, 1.4), (0, 0, 0.2), lens=45)
    ctx.anchor(dict(pivot=(0, -0.5, 0.15), left=(-2.2, -0.4, 0.9), right=(2.2, -0.4, 0.8), right2=(1.1, -0.4, 0.7), plank_l=(-3.4, -0.4, 0.3), plank_r=(3.4, -0.4, 0.3)))
    ctx.still()


@asset("spanner_nut", size=(820, 420), samples=40, group=G)
def spanner_nut(ctx):
    kit.studio(scale=1.8)
    st = mat("#adb5bd", 0.25, metal=0.85)
    cyl(0.45, 0.4, (-2.2, 0.1, 0), mat("#6c757d", 0.35, metal=0.8), rot=(R(90), 0, 0), seg=6, bevel=0.03)
    cyl(0.18, 1.2, (-2.2, 0.6, 0), MP("steel"), rot=(R(90), 0, 0), seg=24)
    box((3.4, 0.16, 0.4), (-0.2, -0.15, 0), st, bevel=0.08)
    head = cyl(0.62, 0.18, (-2.2, -0.15, 0), st, rot=(R(90), 0, 0), seg=48, bevel=0.04)
    cut = cyl(0.42, 1.0, (-2.2, -0.15, 0), st, rot=(R(90), 0, 0), seg=6)
    mod = head.modifiers.new("b", "BOOLEAN"); mod.object = cut; mod.operation = "DIFFERENCE"; cut.hide_render = True
    cyl(0.32, 0.19, (1.5, -0.15, 0), st, rot=(R(90), 0, 0), seg=48, bevel=0.04)
    box((1.6, 0.2, 0.5), (1.0, -0.18, 0), mat("#e63946", 0.4, coat=0.3), bevel=0.12)
    box((9, 0.2, 5), (0, 0.9, 0), mat("#e9ecef", 0.6, sss=0, coat=0), bevel=0.02)
    kit.camera((0, -6.8, 0.4), (-0.3, 0, 0), lens=45)
    ctx.anchor(dict(nut=(-2.2, -0.4, 0), grip=(1.2, -0.4, 0.0), near=(-0.6, -0.4, 0.0), end=(1.75, -0.4, 0.0)))
    ctx.still()


def lattice(p0, p1, w=0.5, m=None, n=8):
    """Square lattice mast between two points along X or Z."""
    m = m or mat("#ffc300", 0.4, coat=0.4)
    p0, p1 = V(p0), V(p1)
    d = p1 - p0
    ax = d.normalized()
    side = V((0, 1, 0)) if abs(ax.z) > 0.5 else V((0, 0, 1))
    oth = ax.cross(side).normalized()
    offs = [(side * a + oth * b) * w / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for o in offs:
        curve([tuple(p0 + o), tuple(p1 + o)], 0.05, m, res=2)
    for k in range(n):
        a, b = p0 + d * (k / n), p0 + d * ((k + 1) / n)
        for i in range(4):
            curve([tuple(a + offs[i]), tuple(b + offs[(i + 1) % 4])], 0.025, m, res=2)


@asset("crane_tower", size=(760, 760), samples=40, group=G)
def crane_tower(ctx):
    kit.studio(scale=3.2, key=1000)
    y = mat("#ffc300", 0.4, coat=0.4)
    lattice((0, 0, -3.0), (0, 0, 3.0), 0.6, y, 10)
    lattice((-2.6, 0, 3.3), (5.2, 0, 3.3), 0.45, y, 14)
    box((0.9, 0.9, 0.7), (0, 0, 3.55), mat("#f8f9fa", 0.4, coat=0.4), bevel=0.06)
    box((0.6, 0.06, 0.4), (0, -0.46, 3.6), mat("#1d3557", 0.1, coat=0.9), bevel=0.03)
    con = MP("concrete")
    for k in range(3):
        box((0.8, 0.8, 0.5), (-2.3, 0, 2.75 - k * 0.52), con, bevel=0.04)
    for (x, yy) in ((-0.8, -0.8), (0.8, -0.8), (-0.8, 0.8), (0.8, 0.8)):
        box((0.9, 0.9, 0.6), (x, yy, -3.0), con, bevel=0.04)
    curve([(4.2, 0, 3.1), (4.2, 0, 0.6)], 0.02, MP("dark"))
    torus(0.12, 0.04, (4.2, 0, 0.5), MP("steel"), rot=(R(90), 0, 0))
    box((1.0, 1.0, 0.9), (4.2, 0, -0.1), mat("#c68b52", 0.6), bevel=0.05)
    ground(14, mat("#d6ccc2", 0.8, sss=0, coat=0), z=-3.3)
    kit.camera((1.0, -16.0, 0.8), (1.2, 0, 0.3), lens=42)
    ctx.anchor(dict(counterweight=(-2.3, -0.5, 2.3), load=(4.2, -0.6, -0.1), mast=(0, -0.4, 0.0), base=(0.8, -1.3, -3.0), jib=(2.5, -0.3, 3.3), pivot=(0, -0.4, 3.3)))
    ctx.still()


def tall_glass(loc, tilt=0.0, m=None, piv=0.33):
    """Top-heavy tall glass; tilts about the right edge of its base (x=+piv)."""
    root = empty("glass", (loc[0] + piv, loc[1], loc[2]), rot=(0, R(tilt), 0))
    g = revolve(cr([(0.0, 0.0), (0.33, 0.0), (0.33, 0.05), (0.12, 0.12), (0.1, 0.9), (0.45, 1.3), (0.62, 2.4), (0.62, 2.5), (0.0, 2.5)]), m or mat("#90e0ef", 0.08, coat=0.9, alpha=0.75), name="glass")
    g.location = (-piv, 0, 0)
    g.parent = root
    s = sphere(0.09, (-piv, -0.7, 1.55), mat("#e63946", 0.3, emit="#ff4d6d", emit_strength=1.0), seg=16, rings=8)
    s.parent = root
    return root


@asset("glass_tilt", size=(900, 520), samples=40, group=G)
def glass_tilt(ctx):
    kit.studio(scale=2.0)
    tall_glass((-3.2, 0, 0), 0)
    tall_glass((-0.7, 0, 0), 12)
    tall_glass((1.9, 0, 0), 32)
    box((11, 3, 0.2), (0, 0, -0.1), mat("#d6ccc2", 0.7, sss=0, coat=0), bevel=0.02)

    def p(x0, t, x, z):
        a = R(t)
        px = x0 + 0.33
        dx = x - 0.33
        return (px + dx * math.cos(a) + z * math.sin(a), -0.7, -dx * math.sin(a) + z * math.cos(a))
    kit.camera((-0.3, -10.5, 1.4), (-0.3, 0, 1.0), lens=42)
    ctx.anchor(dict(c1=p(-3.2, 0, 0, 1.55), c2=p(-0.7, 12, 0, 1.55), c3=p(1.9, 32, 0, 1.55), e1=(-2.87, -0.5, 0.0), e2=(-0.37, -0.5, 0.0), e3=(2.23, -0.5, 0.0)))
    ctx.still()


@asset("lamina_plumb", size=(640, 760), samples=40, group=G)
def lamina_plumb(ctx):
    kit.studio(scale=1.8)
    box((6, 0.2, 7), (0, 0.4, 0), mat("#e9ecef", 0.6, sss=0, coat=0), bevel=0.02)
    cyl(0.07, 0.6, (0, 0.05, 2.4), MP("steel"), rot=(R(90), 0, 0), seg=16)
    pts = [(0, 2.4), (1.3, 2.0), (1.9, 0.6), (1.3, -1.2), (0.2, -1.6), (-1.2, -1.0), (-1.7, 0.4), (-1.0, 1.7)]
    pts = [(x + 0.15, z - 0.05) for x, z in pts]
    sl = slab(pts, 0.06, mat("#d4a373", 0.7, sss=0.02), y=0.18, bevel=0.01, order=3)
    for (x, z) in ((0.0, 2.32), (1.75, 0.0), (-1.45, -0.6)):
        cyl(0.07, 0.1, (x, 0.1, z), MP("dark"), rot=(R(90), 0, 0), seg=16)
    curve([(0, 0.0, 2.35), (0, 0.0, -1.9)], 0.01, mat("#495057", 0.5))
    cone(0.12, 0.0, 0.3, (0, 0.0, -2.05), MP("gold"), rot=(R(180), 0, 0), seg=24)
    pen = mat("#e63946", 0.4)
    box((0.03, 0.02, 3.8), (0.0, 0.13, 0.4), pen, bevel=0)
    a = math.atan2(1.75 - (-1.0), 0.0 - (-0.2))
    box((0.03, 0.02, 3.6), (0.2, 0.13, -0.3), pen, rot=(0, R(64), 0), bevel=0)
    sphere(0.1, (0.05, 0.1, -0.2), mat("#ffd23f", 0.3, emit="#ffd23f", emit_strength=1.5), seg=16, rings=8)
    kit.camera((0, -9.5, 0.2), (0, 0, 0.1), lens=45)
    ctx.anchor(dict(nail=(0, -0.2, 2.4), plumb=(0, -0.2, -2.0), com=(0.05, -0.2, -0.2), hole2=(1.75, -0.1, 0.0), hole3=(-1.45, -0.1, -0.6)))
    ctx.still()


@asset("lever_rock", size=(860, 460), samples=40, group=G)
def lever_rock(ctx):
    kit.studio(scale=2.4)
    from .props import rock
    rock(1.1, (-2.6, 0, 0.9), "#8b8f98", seed=3)
    rock(0.32, (-1.1, 0, 0.25), "#6c757d", seed=7)
    b = box((6.0, 0.18, 0.16), (0.6, 0, 0.9), mat("#6c757d", 0.3, metal=0.8), rot=(0, R(-10), 0), bevel=0.04)
    ground(14, mat("#e9c46a", 0.9, sss=0, coat=0), z=-0.05)
    kit.camera((0, -11.5, 1.6), (0.3, 0, 0.8), lens=45)
    ctx.anchor(dict(rock=(-2.6, -0.8, 1.2), pivot=(-1.1, -0.4, 0.45), end=(3.5, -0.2, 1.4), bar=(1.2, -0.2, 1.0)))
    ctx.still()


# ═══════════════════ unit 6: work and power ═══════════════════
@asset("ramp_box", size=(880, 480), samples=40, group=G)
def ramp_box(ctx):
    kit.studio(scale=2.4)
    prism_xz([(-3.2, 0), (3.0, 0), (3.0, 1.8)], 1.6, mat("#a5683b", 0.6, sss=0.03), bevel=0.03)
    a = math.atan2(1.8, 6.2)
    cx, cz = 0.6, 0.6 / 6.2 * 1.8 + 1.8 * (0.6 + 3.2) / 6.2 - 0.6 / 6.2 * 1.8
    cx = 0.4
    cz = (cx + 3.2) / 6.2 * 1.8
    box((0.9, 0.9, 0.8), (cx - 0.4 * math.sin(a), 0, cz + 0.4 * math.cos(a) + 0.02), mat("#c68b52", 0.6), rot=(0, -a, 0), bevel=0.05)
    box((14, 4, 0.2), (0, 0, -0.1), mat("#d6ccc2", 0.7, sss=0, coat=0), bevel=0.02)
    kit.camera((0, -11.0, 1.4), (0, 0, 0.8), lens=45)
    ctx.anchor(dict(box=(cx - 0.4 * math.sin(a), -0.6, cz + 0.45), height=(3.0, -0.85, 0.9), slope=(-1.4, -0.85, 0.6), base=(0, -0.85, 0.0), top=(3.0, -0.85, 1.8), bottom=(-3.2, -0.85, 0.0)))
    ctx.still()


@asset("shop_trolley", size=(640, 560), samples=40, group=G)
def shop_trolley(ctx):
    kit.studio(scale=1.8)
    m = mat("#adb5bd", 0.25, metal=0.85)
    basket = box((2.4, 1.4, 1.2), (0, 0, 1.4), m, bevel=0)
    w = basket.modifiers.new("w", "WIREFRAME"); w.thickness = 0.04
    sd = basket.modifiers.new("s", "SUBSURF"); sd.levels = 0
    bpy.context.view_layer.objects.active = basket
    basket.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=5)
    bpy.ops.object.mode_set(mode="OBJECT")
    for x in (-1.0, 1.0):
        for yy in (-0.6, 0.6):
            curve([(x, yy, 0.8), (x * 1.0, yy, 0.25)], 0.04, m)
            wheel((x, yy, 0.18), 0.17, 0.1, tyre="#222")
    curve([(1.2, -0.7, 2.0), (1.6, -0.7, 2.25)], 0.04, m)
    curve([(1.2, 0.7, 2.0), (1.6, 0.7, 2.25)], 0.04, m)
    cyl(0.07, 1.5, (1.62, 0, 2.27), mat("#e63946", 0.4, coat=0.4), rot=(R(90), 0, 0), seg=16)
    box((0.5, 0.4, 0.4), (-0.4, 0.1, 1.1), mat("#ffb703", 0.5), bevel=0.05)
    box((0.4, 0.4, 0.55), (0.3, -0.1, 1.15), mat("#2a9d8f", 0.5), bevel=0.05)
    box((10, 4, 0.2), (0, 0, -0.1), mat("#d6ccc2", 0.7, sss=0, coat=0), bevel=0.02)
    kit.camera((-2.2, -7.2, 2.6), (0.1, 0, 1.0), lens=45)
    ctx.anchor(dict(handle=(1.62, -0.6, 2.27), basket=(-0.4, -0.7, 1.5), wheels=(-1.0, -0.6, 0.18)))
    ctx.still()


@asset("kettle", size=(520, 580), samples=40, group=G)
def kettle(ctx):
    kit.studio(scale=1.4)
    body = mat("#f8f9fa", 0.3, coat=0.7)
    revolve(cr([(0.0, 0.0), (0.85, 0.0), (0.95, 0.4), (0.85, 1.6), (0.7, 2.0), (0.0, 2.05)]), body, name="kettle").location = (0, 0, 0.25)
    cyl(1.0, 0.25, (0, 0, 0.12), MP("dark"), seg=48, bevel=0.05)
    curve([(-0.82, 0, 2.0), (-1.35, 0, 1.85), (-1.35, 0, 0.75), (-0.92, 0, 0.6)], 0.11, MP("dark"))
    cone(0.22, 0.1, 0.7, (0.95, 0, 1.95), body, rot=(0, R(55), 0), seg=24)
    box((0.12, 0.05, 0.9), (0.0, -0.93, 1.1), mat("#90e0ef", 0.1, coat=0.9, alpha=0.6), rot=(R(5), 0, 0), bevel=0.04)
    sphere(0.08, (-1.35, -0.12, 1.75), mat("#ff006e", 0.3, emit="#ff006e", emit_strength=4), seg=12, rings=6)
    for k in range(3):
        curve([(1.4 + k * 0.1, 0, 2.3 + k * 0.25), (1.6, 0, 2.6 + k * 0.25), (1.45, 0, 2.9 + k * 0.25)], 0.05 - k * 0.012, mat("#ffffff", 0.9, alpha=0.6, sss=0))
    kit.camera((0, -6.8, 1.4), (0, 0, 1.2), lens=50)
    ctx.anchor(dict(body=(0.3, -0.9, 1.2), base=(0, -1.0, 0.12), steam=(1.5, -0.2, 2.8)))
    ctx.still()


@asset("power_station", size=(900, 520), samples=40, group=G)
def power_station(ctx):
    kit.studio(scale=3.2, key=1000)
    con = mat("#dee2e6", 0.7, sss=0.02, coat=0)
    for x in (-3.4, -1.4):
        revolve(cr([(0.0, 0.0), (1.2, 0.0), (0.85, 1.6), (0.7, 2.4), (0.8, 3.0), (0.0, 3.0)]), con, name="tower").location = (x, 1.0, 0)
        for k in range(3):
            cloud((x + k * 0.3, 1.0, 3.6 + k * 0.6), 0.6 + k * 0.15)
    box((3.0, 1.8, 1.6), (1.4, -0.2, 0.8), mat("#457b9d", 0.5, coat=0.3), bevel=0.06)
    box((1.6, 1.4, 1.0), (3.4, -0.2, 0.5), mat("#a8dadc", 0.5, coat=0.3), bevel=0.06)
    cyl(0.22, 3.4, (2.4, 0.4, 1.7), mat("#e63946", 0.5), seg=24)
    for k in range(5):
        box((0.35, 0.05, 0.3), (0.3 + k * 0.55, -1.11, 1.0), mat("#ffe066", 0.2, emit="#ffd23f", emit_strength=2), bevel=0.02)
    st = mat("#6c757d", 0.4, metal=0.6)
    for x in (4.8, 6.4):
        curve([(x - 0.4, 0, 0), (x, 0, 2.4)], 0.05, st)
        curve([(x + 0.4, 0, 0), (x, 0, 2.4)], 0.05, st)
        box((0.9, 0.08, 0.08), (x, 0, 2.0), st, bevel=0)
    curve([(4.1, 0, 1.6), (4.8, 0, 1.95), (5.6, 0, 1.8), (6.4, 0, 1.95), (7.2, 0, 1.7)], 0.02, MP("dark"))
    ground(20, MP("grass"), z=0)
    kit.camera((1.2, -16.0, 3.0), (1.2, 0, 1.6), lens=40)
    ctx.anchor(dict(towers=(-2.4, 0, 1.8), plant=(1.4, -1.2, 1.0), pylons=(5.6, -0.2, 1.9), steam=(-2.4, 0.5, 4.5)))
    ctx.still()


@asset("camel", size=(740, 620), samples=40, group=G)
def camel(ctx):
    kit.studio(scale=2.0)
    fur = mat("#d4a373", 0.75, sss=0.1, coat=0)
    sphere(1.0, (0, 0, 2.0), fur, scale=(1.5, 0.75, 0.75), seg=48, rings=24)
    sphere(0.75, (-0.1, 0, 2.6), fur, scale=(1.1, 0.7, 0.9), seg=32, rings=16)
    curve([(1.3, 0, 2.2), (1.8, 0, 2.6), (2.0, 0, 3.3), (2.15, 0, 3.6)], 0.26, fur, taper=None)
    sphere(0.32, (2.35, 0, 3.6), fur, scale=(1.4, 0.8, 0.8), seg=32, rings=16)
    sphere(0.12, (2.15, 0, 3.92), fur, scale=(0.6, 0.5, 1), seg=12, rings=6)
    for y in (-0.22, 0.22):
        sphere(0.06, (2.4, y, 3.72), MP("dark"), seg=12, rings=6)
    for x in (-1.0, -0.6, 0.8, 1.15):
        for yy in (-0.3,) if x in (-1.0, 0.8) else (0.3,):
            curve([(x, yy, 1.6), (x + 0.05, yy, 0.8), (x, yy, 0.05)], 0.13, fur)
            cyl(0.17, 0.08, (x, yy, 0.04), mat("#8d5a2b", 0.6), seg=16)
    sad = mat("#e63946", 0.5, coat=0.2)
    box((1.4, 1.6, 0.12), (-0.1, 0, 2.95), sad, rot=(0, 0, 0), bevel=0.05)
    curve([(-1.45, 0, 2.2), (-1.7, 0, 1.6)], 0.06, fur)
    curve([(-2.6, 0, 2.8), (-2.6, 0, 0)], 0.0001, fur)
    ground(14, mat("#f2cc8f", 0.9, sss=0, coat=0), z=0)
    kit.camera((0.5, -9.0, 2.2), (0.2, 0, 1.9), lens=45)
    ctx.anchor(dict(body=(0, -0.8, 2.0), head=(2.4, -0.3, 3.6), legs=(0.9, -0.4, 0.6)))
    ctx.still()


# ═══════════════════ unit 7: pressure ═══════════════════
@asset("sharp_tools", size=(900, 460), samples=40, group=G)
def sharp_tools(ctx):
    kit.studio(scale=2.0)
    # drawing pin
    red = mat("#e63946", 0.3, coat=0.7)
    cyl(0.55, 0.14, (-3.0, 0, 0.9), red, seg=48, bevel=0.05)
    cyl(0.25, 0.4, (-3.0, 0, 0.6), red, seg=32, bevel=0.04)
    cone(0.05, 0.0, 0.7, (-3.0, 0, 0.05), MP("steel"), seg=16, rot=(R(180), 0, 0))
    # nail
    st = MP("steel")
    cyl(0.33, 0.08, (-1.3, 0, 1.25), st, seg=32, bevel=0.02)
    cyl(0.08, 1.6, (-1.3, 0, 0.45), st, seg=16)
    cone(0.08, 0.0, 0.3, (-1.3, 0, -0.5), st, seg=16, rot=(R(180), 0, 0))
    # knife
    b = prism_xz([(1.4, 0.2), (3.5, 0.2), (3.9, 0.6), (1.4, 0.75)], 0.04, mat("#dee2e6", 0.15, metal=0.9), bevel=0.01)
    b.location = (0, 0, 0.3)
    box((1.4, 0.22, 0.5), (0.75, 0, 0.78), mat("#6f4518", 0.5, coat=0.3), bevel=0.1)
    box((9, 0.2, 5), (0, 0.6, 0), mat("#e9ecef", 0.6, sss=0, coat=0), bevel=0.02)
    kit.camera((0.45, -11.5, 0.6), (0.45, 0, 0.4), lens=42)
    ctx.anchor(dict(pin_tip=(-3.0, -0.2, -0.3), pin_head=(-3.0, -0.3, 0.95), nail_tip=(-1.3, -0.2, -0.65), nail_head=(-1.3, -0.3, 1.3), blade=(3.0, -0.2, 0.75), edge=(2.6, -0.2, 0.5)))
    ctx.still()


@asset("submersible", size=(860, 500), samples=40, group=G)
def submersible(ctx):
    kit.studio(scale=2.4, top="#9ad1ff", bottom="#03406b")
    hull = mat("#ffc300", 0.3, coat=0.7)
    capsule(1.0, 4.4, (0, 0, 0), hull, rot=(0, R(90), 0))
    sphere(1.02, (2.1, 0, 0), mat("#caf0f8", 0.03, coat=1.0, alpha=0.4, sss=0), seg=48, rings=24)
    sphere(0.3, (2.1, 0, -0.25), mat("#f1c27d", 0.5), seg=24, rings=12)
    box((1.4, 0.5, 0.6), (-0.3, 0, 1.05), hull, bevel=0.2)
    prism_xz([(-2.4, 0.2), (-1.9, 0.2), (-2.6, 1.4), (-2.9, 1.4)], 0.12, mat("#1d3557", 0.4), bevel=0.02)
    cyl(0.45, 0.08, (-2.75, 0, 0), MP("steel"), rot=(0, R(90), 0), seg=6)
    for k in range(4):
        sphere(0.15, (1.3 - k * 0.7, -0.92, 0.25), mat("#1d3557", 0.1, coat=0.9), scale=(1, 0.3, 1), seg=16, rings=8)
    for k in range(9):
        sphere(0.05 + 0.02 * (k % 3), (-1.2 + k * 0.45, -0.4, 1.6 + (k % 4) * 0.4), mat("#ffffff", 0.1, alpha=0.4, sss=0), seg=12, rings=6)
    kit.camera((0, -10.5, 0.8), (0, 0, 0.2), lens=45)
    ctx.anchor(dict(window=(2.4, -0.8, 0.3), hull=(-0.6, -1.0, 0.0), top=(-0.3, -0.3, 1.3)))
    ctx.still()


@asset("cupboard", size=(560, 700), samples=40, group=G)
def cupboard(ctx):
    kit.studio(scale=1.8)
    w = mat("#bc8a5f", 0.55, sss=0.03, coat=0.2)
    box((2.2, 1.2, 3.2), (0, 0, 2.0), w, bevel=0.05)
    for x in (-0.53, 0.53):
        box((1.0, 0.05, 2.9), (x, -0.6, 2.0), mat("#a47148", 0.55), bevel=0.03)
        sphere(0.07, (x * 0.2, -0.66, 2.0), MP("gold"), seg=16, rings=8)
    for x in (-0.95, 0.95):
        for yy in (-0.45, 0.45):
            cyl(0.09, 0.45, (x, yy, 0.2), MP("dark"), seg=24)
    box((8, 4, 0.2), (0, 0, -0.1), mat("#e9c46a", 0.6, sss=0, coat=0), bevel=0.02)
    kit.camera((1.6, -8.0, 2.0), (0.0, 0, 1.6), lens=45)
    ctx.anchor(dict(leg=(-0.95, -0.5, 0.2), leg2=(0.95, -0.5, 0.2), body=(0, -0.7, 2.2), floor=(0.2, -1.2, 0.0)))
    ctx.still()


@asset("bricks_pressure", size=(860, 460), samples=40, group=G)
def bricks_pressure(ctx):
    """Same brick (same weight): standing on its small end vs lying on its large face, sinking into sand."""
    kit.studio(scale=2.0)
    sand = mat("#f2cc8f", 0.9, sss=0, coat=0)
    box((10, 4, 0.4), (0, 0, -0.2), sand, bevel=0.02)
    br = mat("#c1440e", 0.7, sss=0.03)
    box((0.9, 0.9, 1.9), (-2.0, 0, 0.95 - 0.35), br, bevel=0.04)
    box((1.9, 0.9, 0.9), (1.8, 0, 0.45 - 0.08), br, bevel=0.04)
    dk = mat("#d4a373", 0.95, sss=0, coat=0)
    box((1.1, 1.1, 0.05), (-2.0, 0, 0.0), dk, bevel=0.03)
    box((2.1, 1.1, 0.05), (1.8, 0, 0.0), dk, bevel=0.03)
    kit.camera((0, -8.6, 2.6), (0.0, 0, 0.5), lens=45)
    ctx.anchor(dict(small=(-2.0, -0.5, 0.05), large=(1.8, -0.5, 0.05), brick1=(-2.0, -0.5, 1.2), brick2=(1.8, -0.5, 0.6)))
    ctx.still()
