"""Biology unit 1 (transport in mammals): heart toy, heart section, double circulation, vessels, blood cells, smear, microscope."""
import math
import random

import bpy

from . import kit, chars
from .assets_lib import asset
from .kit import V, box, capsule, cone, cyl, empty, ico, mat, sphere, torus, curve
from .bioprops import M, blob, rbc, revolve, radial_mat, smooth, tube, arrow3d

R = math.radians
G = "bio1"


def front_cam(cz=0.0, scale=4.0, cx=0.0):
    return kit.camera((cx, -20, cz), (cx, 0, cz), ortho=scale)


# ═══════════════════ heart toy (character) ═══════════════════
def heart_body(m=None, face_expr=None, pose=None, beat=1.0):
    root = empty("heart")
    m = m or M("muscle")
    b = blob([
        dict(co=(0, 0, -0.15), r=1.0, s=(1.0, 0.82, 1.05), rot=(0, -18, 0)),
        dict(co=(0.18, 0, -0.85), r=0.55, s=(0.9, 0.8, 1.0)),
        dict(co=(-0.55, 0.0, 0.55), r=0.6, s=(1, 0.9, 0.85)),
        dict(co=(0.5, 0.1, 0.62), r=0.55, s=(1, 0.9, 0.8)),
    ], m, res=0.05, name="heartbody")
    b.parent = root
    b.scale = (beat, beat, beat * (2 - beat) ** 0.5)
    # great vessels
    curve([(0.12, 0.05, 0.7), (0.15, 0.1, 1.45), (0.55, 0.25, 1.75), (1.0, 0.35, 1.45), (1.05, 0.4, 0.9)], 0.2, M("red"), name="aorta").parent = root
    for k, (x, z) in enumerate(((0.32, 1.72), (0.58, 1.86), (0.82, 1.72))):
        curve([(x, 0.25, z - 0.1), (x + 0.05, 0.25, z + 0.35)], 0.07, M("red")).parent = root
    curve([(-0.15, -0.25, 0.6), (-0.2, -0.2, 1.25), (-0.55, 0.0, 1.5), (-0.95, 0.1, 1.45)], 0.17, M("blue"), name="pa").parent = root
    curve([(-0.7, 0.2, 0.9), (-0.72, 0.25, 1.9)], 0.16, M("blue"), name="svc").parent = root
    # coronary vessels on the surface
    cor = mat("#ffb703", 0.45, sss=0.2, coat=0.4)
    curve([(0.05, -0.78, 0.45), (0.2, -0.86, 0.0), (0.25, -0.8, -0.5), (0.2, -0.62, -0.95)], 0.035, cor).parent = root
    curve([(0.12, -0.83, 0.15), (0.55, -0.7, -0.15), (0.75, -0.45, -0.55)], 0.028, cor).parent = root
    if face_expr:
        kit.face(root, -0.84, eye_dx=0.24, eye_z=0.05, eye_r=0.13, expr=face_expr, brow="up", scale=1.1, mouth_z=-0.2)
    if pose:
        glove = mat("#ffffff", 0.45, sss=0.05)
        P = {"wave": ((0, 14), (0, 155)), "idle": ((0, 14), (0, 14)), "cheer": ((0, 150), (0, 150)), "present": ((60, 50), (60, 50))}[pose]
        chars._arm(root, "L", (-0.7, 0, -0.05), 0.42, 0.1, m, glove, P[0])
        chars._arm(root, "R", (0.76, 0, -0.1), 0.42, 0.1, m, glove, P[1])
        shoe = mat("#ffd23f", 0.35, coat=0.5)
        for x in (-0.3, 0.35):
            chars._leg(root, x, -1.05, 0.22, 0.11, m, shoe)
    return root


@asset("heart_toy", size=(560, 640), samples=40, group=G)
def heart_toy(ctx):
    kit.studio(scale=1.3)
    heart_body(face_expr="smile", pose="wave")
    kit.camera((0, -8.4, 0.5), (0, 0, 0.35), lens=60)
    ctx.still()


@asset("heart_sad", size=(560, 640), samples=40, group=G)
def heart_sad(ctx):
    kit.studio(scale=1.3)
    root = heart_body(face_expr="sad", pose="idle")
    # a fatty plug on the coronary artery
    sphere(0.12, (0.22, -0.85, -0.2), M("fat"), scale=(1.3, 0.8, 1.6))
    kit.camera((0, -8.4, 0.5), (0, 0, 0.35), lens=60)
    ctx.still()


@asset("heart_beat", size=(520, 600), loop=(16, 12), samples=28, group=G)
def heart_beat(ctx):
    kit.studio(scale=1.3)
    kit.camera((0, -8.4, 0.5), (0, 0, 0.35), lens=60)
    holder = {"o": None}

    def upd(i, p):
        if holder["o"]:
            for o in list(holder["o"].children_recursive) + [holder["o"]]:
                bpy.data.objects.remove(o, do_unlink=True)
        # lub-dub: two quick squeezes then rest
        k = 1.0 - 0.09 * math.exp(-((p - 0.12) / 0.06) ** 2) - 0.06 * math.exp(-((p - 0.32) / 0.06) ** 2)
        holder["o"] = heart_body(face_expr="happy", beat=k)
    ctx.loop(upd)


# ═══════════════════ heart cross-section (front view, ortho) ═══════════════════
def slab(pts, depth, m, y=0.0, bevel=0.03, name="slab", order=3):
    """Smooth closed 2D outline (x, z) extruded along Y, front face toward the camera (-Y)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.extrude = depth / 2
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    cu.resolution_u = 16
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, (x, z) in zip(sp.points, pts):
        p.co = (x, z, 0, 1)
    sp.use_cyclic_u = True
    sp.order_u = order
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    cu.materials.append(m)
    o.rotation_euler = (R(90), 0, 0)
    o.location = (0, y, 0)
    return o


def ellipse(cx, cz, rx, rz, n=14):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cz + rz * math.sin(2 * math.pi * k / n)) for k in range(n)]


def heart_section_build():
    mus = M("muscle")
    outline = [(-1.55, 0.9), (-1.45, 1.4), (-1.0, 1.62), (-0.4, 1.4), (0.0, 1.12), (0.45, 1.42), (1.05, 1.62), (1.55, 1.35), (1.68, 0.8),
               (1.45, 0.25), (1.42, -0.35), (1.18, -1.05), (0.75, -1.7), (0.3, -2.2), (-0.25, -1.9), (-0.85, -1.3), (-1.25, -0.65), (-1.45, 0.0), (-1.55, 0.5)]
    slab(outline, 0.6, mus, 0.0, 0.06, "wall")
    blue, red = M("blue"), M("red")
    yf = -0.33
    slab(ellipse(-0.88, 0.88, 0.46, 0.4), 0.1, blue, yf, 0.02, "RA")
    slab([(-1.1, 0.22), (-0.62, 0.3), (-0.22, 0.18), (-0.15, -0.55), (-0.45, -1.35), (-0.92, -0.92), (-1.18, -0.3)], 0.1, blue, yf, 0.02, "RV")
    slab(ellipse(0.92, 0.92, 0.46, 0.38), 0.1, red, yf, 0.02, "LA")
    slab([(0.22, 0.18), (0.62, 0.3), (0.98, 0.2), (1.0, -0.45), (0.6, -1.45), (0.24, -0.95), (0.14, -0.3)], 0.1, red, yf, 0.02, "LV")
    # openings between atria and ventricles (where the AV valves sit)
    slab(ellipse(-0.7, 0.4, 0.22, 0.2), 0.1, blue, yf, 0.02, "rav")
    slab(ellipse(0.66, 0.42, 0.22, 0.2), 0.1, red, yf, 0.02, "lav")
    val = M("valve")
    for cx in (-0.7, 0.66):
        for d in (-0.13, 0.13):
            f = cone(0.09, 0.015, 0.34, (cx + d, -0.42, 0.25), val, seg=12, scale=(1, 0.4, 1))
            f.rotation_euler = (R(180), R(d * 120), 0)
            curve([(cx + d * 1.1, -0.42, 0.1), (cx + d * 1.6, -0.42, -0.3), (cx + d * 1.5, -0.42, -0.62)], 0.012, val)
    for (x, z) in ((-0.3, 0.32), (0.32, 0.3)):
        for d in (-0.07, 0.07):
            sphere(0.07, (x + d, -0.42, z), val, scale=(1, 0.5, 0.7), seg=12, rings=8)
    # vessels
    yv = -0.38
    curve([(-0.98, yv, 1.1), (-1.0, yv, 1.9), (-1.0, yv, 2.75)], 0.22, blue, name="svc")
    curve([(-1.15, yv, 0.6), (-1.6, yv, 0.25), (-1.85, yv, -0.4), (-1.9, yv, -1.4)], 0.22, blue, name="ivc")
    curve([(-0.3, yv, 0.28), (-0.3, yv, 1.3), (-0.35, yv, 2.05), (-1.3, yv, 2.45), (-2.25, yv, 2.4)], 0.19, blue, name="pa")
    curve([(-0.33, 0.12, 2.0), (0.4, 0.12, 2.4), (1.4, 0.12, 2.45)], 0.15, blue, name="pa_r")
    curve([(0.32, yv - 0.06, 0.25), (0.3, yv - 0.06, 1.6), (0.45, yv - 0.06, 2.65), (1.25, yv - 0.06, 2.8), (1.95, yv - 0.06, 2.3), (2.05, yv - 0.06, 1.4)], 0.23, red, name="aorta")
    for z in (1.2, 0.72):
        curve([(1.25, yv, z), (1.9, yv, z + 0.06), (2.45, yv, z + 0.12)], 0.14, red, name="pv")
    return dict(svc=(-1.0, -0.6, 2.3), ivc=(-1.85, -0.6, -0.6), RA=(-0.88, -0.5, 0.88), tri=(-0.7, -0.55, 0.3), RV=(-0.66, -0.5, -0.45),
                pv_valve=(-0.3, -0.55, 0.36), pa=(-1.4, -0.6, 2.45), pa_r=(1.2, -0.2, 2.45), pveins=(2.15, -0.5, 1.0), LA=(0.92, -0.5, 0.92),
                mit=(0.66, -0.55, 0.3), LV=(0.6, -0.5, -0.5), ao_valve=(0.32, -0.6, 0.34), aorta=(1.3, -0.6, 2.8), septum=(-0.02, -0.5, -0.5),
                desc=(2.05, -0.6, 1.5), apex=(0.3, -0.4, -2.0), wall_lv=(1.25, -0.4, -0.6), wall_rv=(-1.3, -0.4, -0.4))


@asset("heart_section", size=(860, 900), samples=40, group=G)
def heart_section(ctx):
    kit.studio(scale=2.2, key=900, fill=300, rim=200, amb=0.9)
    an = heart_section_build()
    kit.camera((0.08, -20, 0.3), (0.08, 0, 0.3), ortho=5.6)
    ctx.anchor(an)
    ctx.still()


# ═══════════════════ double circulation map ═══════════════════
def lung_icon(loc, s=1.0, side=1):
    o = blob([dict(co=(0, 0, 0), r=0.75, s=(0.75, 0.4, 1.1)), dict(co=(side * 0.15, 0, -0.45), r=0.6, s=(0.9, 0.4, 0.8))], M("lung"), res=0.06, name="lung")
    o.location = loc
    o.scale = (s, s, s)
    return o


@asset("double_circ", size=(820, 900), samples=36, group=G)
def double_circ(ctx):
    kit.studio(scale=2.6, key=1000, fill=320, rim=220, amb=0.95)
    red, blue = M("red"), M("blue")
    # heart: right side (blue, viewer's left) and left side (red)
    slab(ellipse(-0.42, 0.0, 0.4, 0.62, 18), 0.5, blue, 0, 0.08, "hR")
    slab(ellipse(0.42, 0.0, 0.4, 0.62, 18), 0.5, red, 0, 0.08, "hL")
    box((0.1, 0.5, 1.15), (0, 0, 0), M("muscle"), bevel=0.03)
    # lungs on top
    for sx in (-1, 1):
        slab([(sx * 0.12, 3.05), (sx * 0.65, 3.0), (sx * 1.05, 2.4), (sx * 1.1, 1.75), (sx * 0.6, 1.6), (sx * 0.12, 1.85)], 0.45, M("lung"), 0, 0.12, "lung")
    curve([(0, 0, 3.4), (0, 0, 2.95)], 0.1, M("cart"))
    # body tissues at the bottom
    slab([(-1.3, -2.0), (1.3, -2.0), (1.45, -2.6), (1.2, -3.15), (-1.2, -3.15), (-1.45, -2.6)], 0.45, mat("#f2a68e", 0.5, sss=0.3), 0, 0.12, "body")
    rr = random.Random(3)
    for k in range(9):
        sphere(0.16, (-1.0 + k * 0.25, -0.3, -2.6 + rr.uniform(-0.25, 0.25)), mat("#f7c3b4", 0.45, sss=0.3), scale=(1, 0.5, 1), seg=16, rings=8)
    # pulmonary loop (top) and systemic loop (bottom)
    yv = -0.05
    curve([(-0.45, yv, 0.55), (-0.5, yv, 1.1), (-0.65, yv, 1.6)], 0.13, blue)
    curve([(0.65, yv, 1.6), (0.5, yv, 1.1), (0.45, yv, 0.55)], 0.13, red)
    curve([(0.6, yv, -0.5), (1.3, yv, -0.9), (1.55, yv, -1.5), (1.15, yv, -2.0)], 0.13, red)
    curve([(-1.15, yv, -2.0), (-1.55, yv, -1.5), (-1.3, yv, -0.9), (-0.6, yv, -0.5)], 0.13, blue)
    glow = mat("#ffd23f", 0.3, emit="#ffb703", emit_strength=0.4)
    for a, b in (((-0.52, -0.25, 1.05), (-0.6, -0.25, 1.45)), ((0.55, -0.25, 1.45), (0.47, -0.25, 1.05)),
                 ((1.42, -0.25, -1.15), (1.52, -0.25, -1.6)), ((-1.5, -0.25, -1.6), (-1.38, -0.25, -1.15))):
        arrow3d(a, b, glow, r=0.05, head=0.2)
    kit.camera((0, -20, 0.1), (0, 0, 0.1), ortho=7.2)
    ctx.anchor(dict(lungs=(0, -0.3, 2.4), body=(0, -0.3, -2.6), right=(-0.42, -0.3, 0), left=(0.42, -0.3, 0), pul=(0, 0, 1.2), sys=(0, 0, -1.3),
                    to_lungs=(-0.55, -0.2, 1.1), from_lungs=(0.55, -0.2, 1.1), to_body=(1.45, -0.2, -1.3), from_body=(-1.45, -0.2, -1.3)))
    ctx.still()


# ═══════════════════ fish (single circulation) ═══════════════════
@asset("fish_toy", size=(640, 480), samples=40, group=G)
def fish_toy(ctx):
    kit.studio(scale=1.4)
    org = mat("#ff8c1a", 0.35, sss=0.3, coat=0.6)
    b = blob([dict(co=(0, 0, 0), r=1.45, s=(1.3, 0.62, 0.95)), dict(co=(0.9, 0, 0.05), r=1.0, s=(1, 0.75, 0.95)), dict(co=(-1.1, 0, 0), r=0.75, s=(1, 0.45, 0.6))], org, name="fish")
    tail = cone(0.7, 0.05, 0.9, (-2.0, 0, 0), mat("#ffb703", 0.4, sss=0.2), rot=(0, R(-90), 0), scale=(1, 0.25, 1))
    for z in (0.75, -0.7):
        cone(0.35, 0.02, 0.5, (0.0, 0, z), mat("#ffb703", 0.4, sss=0.2), rot=(0, R(0 if z > 0 else 180), 0), scale=(1, 0.2, 1))
    for k in range(3):
        curve([(0.75 - k * 0.12, -0.55, 0.35), (0.62 - k * 0.12, -0.6, 0), (0.75 - k * 0.12, -0.55, -0.35)], 0.025, mat("#d94f00", 0.5))
    kit.face(b, -0.55, eye_dx=0.2, eye_z=0.15, eye_r=0.13, expr="smile", brow="up", scale=1.0, mouth_z=-0.2)
    for o in b.children:
        o.location.x += 1.35
    kit.camera((0.3, -7.5, 0.6), (-0.2, 0, 0), lens=55)
    ctx.still()


# ═══════════════════ blood cells ═══════════════════
def rbc_mat():
    return radial_mat("#ff8a95", "#d81f35", 0.12, 0.72, rough=0.3, sss=0.45, coat=0.6)


@asset("rbc_cell", size=(560, 480), samples=40, group=G)
def rbc_cell(ctx):
    kit.studio(scale=1.2)
    rbc(1.25, rbc_mat(), (0, 0, 0), (R(38), 0, R(8)), segs=96)
    kit.camera((0, -7, 0.6), (0, 0, 0), lens=60)
    ctx.still()


@asset("rbc_cut", size=(620, 440), samples=40, group=G)
def rbc_cut(ctx):
    kit.studio(scale=1.2)
    o = rbc(1.3, rbc_mat(), (0, 0, 0), (R(90), 0, 0), segs=96)
    cut = box((3, 3, 3), (1.5, 0, 0), mat("#fff"), bevel=0)
    mod = o.modifiers.new("cut", "BOOLEAN"); mod.object = cut; mod.operation = "DIFFERENCE"
    cut.hide_render = True
    kit.camera((5.2, -2.6, 1.3), (0, 0, 0), lens=55)
    ctx.still()


@asset("rbc_spin", size=(420, 420), loop=(24, 12), samples=24, group=G)
def rbc_spin(ctx):
    kit.studio(scale=1.2)
    o = rbc(1.2, rbc_mat(), (0, 0, 0), (R(70), 0, 0), segs=96)
    kit.camera((0, -6.2, 0), (0, 0, 0), lens=60)

    def upd(i, p):
        o.rotation_euler = (R(70 + 25 * math.sin(p * 2 * math.pi)), R(p * 360), 0)
    ctx.loop(upd)


def wbc(kind, loc=(0, 0, 0), s=1.0, up=False):
    if up:
        root = empty("wbc", loc)
        wbc(kind, (0, 0, 0), s)
        for o in list(bpy.context.scene.objects):
            if o.parent is None and o is not root and o.get("wbc_part"):
                o.parent = root
        root.rotation_euler = (R(-90), 0, 0)
        return root
    n0 = set(bpy.context.scene.objects)
    cyto = mat("#f1d3ee", 0.4, sss=0.35, coat=0.3)
    cell = sphere(1.0 * s, loc, cyto, scale=(1, 0.42, 1), seg=64, rings=32)
    disp = cell.modifiers.new("d", "DISPLACE")
    tx = bpy.data.textures.new("n", "CLOUDS"); tx.noise_scale = 0.5
    disp.texture = tx; disp.strength = 0.05 * s
    nuc = M("nucleus")
    x0, y0, z0 = loc
    yf = y0 - 0.36 * s
    if kind == "phago":
        lobes = ((-0.42, 0.2, 0.3), (-0.05, 0.42, 0.28), (0.36, 0.2, 0.28), (0.18, -0.25, 0.26))
        for (x, z, r) in lobes:
            sphere(r * s, (x0 + x * s, yf, z0 + z * s), nuc, scale=(1, 0.45, 1), seg=24, rings=12)
        for a, b in zip(lobes, lobes[1:]):
            curve([(x0 + a[0] * s, yf, z0 + a[1] * s), (x0 + b[0] * s, yf, z0 + b[1] * s)], 0.09 * s, nuc)
        rr = random.Random(5)
        for k in range(22):
            ang, rad = rr.uniform(0, 6.28), rr.uniform(0.35, 0.85)
            sphere(0.035 * s, (x0 + rad * math.cos(ang) * s, yf + 0.06 * s, z0 + rad * math.sin(ang) * s), mat("#c98bd3", 0.4), seg=8, rings=6)
    else:
        sphere(0.74 * s, (x0, yf + 0.05 * s, z0 + 0.04 * s), nuc, scale=(1, 0.5, 0.96), seg=48, rings=24)
    for o in set(bpy.context.scene.objects) - n0:
        o["wbc_part"] = 1
    return cell


@asset("wbc_phago", size=(480, 480), samples=40, group=G)
def wbc_phago(ctx):
    kit.studio(scale=1.2)
    wbc("phago")
    kit.camera((0, -6.4, 0.2), (0, 0, 0), lens=60)
    ctx.still()


@asset("wbc_lympho", size=(480, 480), samples=40, group=G)
def wbc_lympho(ctx):
    kit.studio(scale=1.2)
    wbc("lympho", s=0.85)
    kit.camera((0, -6.4, 0.2), (0, 0, 0), lens=60)
    ctx.still()


@asset("platelets", size=(480, 400), samples=36, group=G)
def platelets(ctx):
    kit.studio(scale=1.0)
    pm = mat("#c58ad9", 0.4, sss=0.3, coat=0.4)
    rr = random.Random(4)
    for k in range(7):
        o = ico(0.28, (rr.uniform(-1.1, 1.1), rr.uniform(-0.3, 0.3), rr.uniform(-0.7, 0.7)), pm, sub=2, scale=(1.4, 0.7, 0.9))
        o.rotation_euler = (rr.uniform(0, 3), rr.uniform(0, 3), rr.uniform(0, 3))
        smooth(o)
    kit.camera((0, -6, 0.3), (0, 0, 0), lens=60)
    ctx.still()


@asset("blood_smear", size=(760, 760), samples=36, group=G)
def blood_smear(ctx):
    kit.studio(scale=2.2, amb=1.0)
    cyl(3.6, 0.05, (0, 0, -0.1), mat("#fde3ea", 0.6, sss=0.2), seg=96)
    torus(3.62, 0.08, (0, 0, -0.07), mat("#2b2d42", 0.4))
    rr = random.Random(11)
    pts = []
    tries = 0
    while len(pts) < 70 and tries < 4000:
        tries += 1
        x, y = rr.uniform(-3.2, 3.2), rr.uniform(-3.2, 3.2)
        if x * x + y * y > 3.05 ** 2 or any((x - a) ** 2 + (y - b) ** 2 < 0.58 for a, b in pts) or ((x + 1.1) ** 2 + (y - 0.9) ** 2 < 1.4) or ((x - 1.3) ** 2 + (y + 1.0) ** 2 < 1.2):
            continue
        pts.append((x, y))
    for x, y in pts:
        rbc(0.36, rbc_mat(), (x, y, 0.06), (0, 0, 0), segs=40)
    wbc("phago", (-1.1, 0.9, 0.3), 0.55, up=True)
    wbc("lympho", (1.3, -1.0, 0.3), 0.48, up=True)
    pm = mat("#9a5bb8", 0.4)
    for (x, y) in ((0.3, 1.9), (-2.2, -1.2), (2.2, 1.1), (0.2, -2.6)):
        ico(0.09, (x, y, 0.08), pm, sub=2, scale=(1.5, 1, 0.6))
    kit.camera((0, 0, 20), (0, 0, 0), ortho=7.6)
    ctx.anchor(dict(rbc=(pts[5][0], pts[5][1], 0), phago=(-1.1, 0.9, 0.3), lympho=(1.3, -1.0, 0.3), plate=(0.3, 1.9, 0.08)))
    ctx.still()


@asset("blood_tube", size=(360, 640), samples=40, group=G)
def blood_tube(ctx):
    kit.studio(scale=1.2)
    revolve([(0.0, -1.6), (0.3, -1.55), (0.42, -1.35), (0.45, -1.0), (0.45, 1.6), (0.0, 1.6)], M("glass"), name="tube")
    cyl(0.43, 1.45, (0, 0, -0.55), mat("#c3122c", 0.35, sss=0.4, coat=0.5), seg=48)
    cyl(0.43, 0.06, (0, 0, 0.2), mat("#fff4e6", 0.6), seg=48)
    cyl(0.43, 1.0, (0, 0, 0.73), mat("#f7c948", 0.15, sss=0.3, coat=0.7, alpha=0.85), seg=48)
    sphere(0.42, (0, 0, -1.28), mat("#c3122c", 0.35, sss=0.4), scale=(1, 1, 0.6))
    cyl(0.5, 0.3, (0, 0, 1.75), mat("#e63946", 0.5, coat=0.3), seg=48, bevel=0.03)
    kit.camera((0, -7.4, 0.2), (0, 0, 0.1), lens=60)
    ctx.anchor(dict(plasma=(0.0, -0.45, 0.8), cells=(0.0, -0.45, -0.6), buffy=(0.0, -0.45, 0.2)))
    ctx.still()


# ═══════════════════ blood vessels (cut tubes) ═══════════════════
def vessel(kind, loc=(0, 0, 0)):
    root = empty(kind, loc)
    L = 2.2
    if kind == "cap":
        L = 1.1
    if kind == "artery":
        layers = [(0.62, 0.42, mat("#f6c9c4", 0.6, sss=0.2)), (0.42, 0.27, mat("#d9414f", 0.5, sss=0.3)), (0.27, 0.2, mat("#ffe6a7", 0.4, sss=0.2))]
        lumen = 0.2
    elif kind == "vein":
        layers = [(0.75, 0.66, mat("#f6c9c4", 0.6, sss=0.2)), (0.66, 0.6, mat("#a94b5b", 0.5, sss=0.3))]
        lumen = 0.6
    else:
        layers = [(0.2, 0.16, mat("#f7b6c6", 0.45, sss=0.25))]
        lumen = 0.15
    for ro, ri, m in layers:
        prof = [(ri, -L / 2), (ro, -L / 2), (ro, L / 2), (ri, L / 2), (ri, -L / 2)]
        o = revolve(prof, m, 64, kind)
        o.rotation_euler = (0, R(90), 0)
        o.parent = root
    blood = mat("#c3122c" if kind != "vein" else "#7b1d3a", 0.35, sss=0.4, coat=0.5)
    if kind == "vein":
        for sx in (-1, 1):
            f = cone(0.55, 0.0, 0.7, (0.2, 0, sx * 0.25), mat("#f7e1e5", 0.5, sss=0.2), rot=(0, R(90), 0), scale=(1, 0.18, 1))
            f.rotation_euler = (R(sx * 20), R(90), 0)
            f.parent = root
        for k in range(4):
            rbc(0.17, rbc_mat(), (-0.7 + k * 0.32, 0.05 * (k % 2), -0.25 + 0.17 * k), (R(30 * k), R(60), 0), segs=32).parent = root
    elif kind == "cap":
        rbc(0.13, rbc_mat(), (0.45, 0, 0), (0, R(90), 0), segs=32).parent = root
        for k in range(6):
            sphere(0.035, (-0.9 + k * 0.33, -0.17, 0.16 * math.sin(k * 2.1)), mat("#f4a7b9", 0.5), scale=(1.8, 0.6, 1.2), seg=10, rings=6).parent = root
    else:
        cyl(lumen * 0.98, L * 0.9, (0, 0, 0), blood, rot=(0, R(90), 0), seg=32).parent = root
    return root


def _vessel_asset(kind, size, s=1.0):
    def fn(ctx):
        kit.studio(scale=1.4)
        v = vessel(kind)
        v.scale = (s, s, s)
        kit.camera((3.6, -5.2, 1.6), (0.2, 0, 0), lens=55)
        ctx.still()
    return fn


for _k, _s in (("artery", 1.0), ("vein", 0.85), ("cap", 2.6)):
    asset(f"vessel_{_k}", size=(560, 440), samples=40, group=G)(_vessel_asset(_k, None, _s))


@asset("vessels_trio", size=(1100, 460), samples=40, group=G)
def vessels_trio(ctx):
    kit.studio(scale=2.2, key=900, fill=280, rim=200)
    for k, x, s in (("artery", 2.6, 0.9), ("cap", 0.0, 2.2), ("vein", -2.6, 0.8)):
        v = vessel(k, (x, 0, 0))
        v.scale = (s, s, s)
        v.rotation_euler = (0, 0, R(-35))
    kit.camera((0, -9.5, 2.8), (0, 0, -0.1), lens=45)
    ctx.anchor(dict(artery=(2.6, 0, 0.75), cap=(0, 0, 0.6), vein=(-2.6, 0, 0.75)))
    ctx.still()


# ═══════════════════ microscope / stopwatch / kidney-free extras ═══════════════════
@asset("microscope", size=(480, 600), samples=40, group=G)
def microscope(ctx):
    kit.studio(scale=1.3)
    body = mat("#2a6fdb", 0.35, coat=0.6)
    dark = mat("#22223b", 0.4, coat=0.4)
    metal = mat("#c9ced6", 0.25, metal=0.8)
    box((1.6, 1.1, 0.25), (0, 0, 0.12), dark, bevel=0.08)
    curve([(0.45, 0.2, 0.3), (0.55, 0.25, 1.2), (0.3, 0.2, 2.0), (-0.1, 0.1, 2.3)], 0.17, body)
    box((1.0, 0.7, 0.1), (-0.05, -0.05, 0.95), dark, bevel=0.03)
    cyl(0.12, 0.05, (-0.05, -0.05, 1.01), mat("#bde0fe", 0.1, emit="#bde0fe", emit_strength=1.2), seg=24)
    cyl(0.2, 1.1, (-0.2, -0.05, 2.0), body, rot=(R(-12), R(-20), 0), seg=32)
    cyl(0.12, 0.45, (-0.38, -0.1, 2.68), dark, rot=(R(-12), R(-20), 0), seg=24)
    for k, a in enumerate((-25, 0, 25)):
        cyl(0.07, 0.35, (-0.08 + k * 0.08, -0.05, 1.38), metal, rot=(0, R(a), 0), seg=16)
    cyl(0.2, 0.08, (0.62, 0.25, 0.85), metal, rot=(0, R(90), 0), seg=24)
    cyl(0.14, 0.08, (0.62, 0.25, 0.55), metal, rot=(0, R(90), 0), seg=24)
    cyl(0.16, 0.03, (-0.05, -0.05, 0.6), mat("#fff7c2", 0.2, emit="#fff1a8", emit_strength=2), seg=24)
    kit.camera((2.2, -6.2, 1.9), (0, 0, 1.25), lens=55)
    ctx.still()


@asset("stopwatch", size=(440, 480), samples=40, group=G)
def stopwatch(ctx):
    kit.studio(scale=1.0)
    cyl(1.0, 0.35, (0, 0, 0), mat("#ffd23f", 0.3, coat=0.6), rot=(R(90), 0, 0), seg=64, bevel=0.06)
    cyl(0.86, 0.38, (0, 0, 0), mat("#ffffff", 0.4), rot=(R(90), 0, 0), seg=64)
    cyl(0.12, 0.3, (0, 0, 1.15), mat("#c9ced6", 0.3, metal=0.7), seg=24)
    cyl(0.2, 0.12, (0, 0, 1.32), mat("#e63946", 0.4), seg=24)
    for k in range(12):
        a = k * math.pi / 6
        box((0.04, 0.02, 0.14 if k % 3 == 0 else 0.08), (0.72 * math.sin(a), -0.2, 0.72 * math.cos(a)), mat(kit.INK, 0.4), rot=(0, a, 0), bevel=0)
    box((0.05, 0.02, 0.62), (0.18, -0.22, 0.25), mat("#e63946", 0.4), rot=(0, R(35), 0), bevel=0.01)
    sphere(0.06, (0, -0.22, 0), mat(kit.INK, 0.4))
    kit.camera((0, -5.4, 0.25), (0, 0, 0.2), lens=60)
    ctx.still()
