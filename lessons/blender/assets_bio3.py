"""Biology unit 3 (plant reproduction): flowers, sections, bee, pollen, pollen tube, seed, germination, asexual examples, chromosomes."""
import math
import random

import bpy

from . import kit, chars
from .assets_lib import asset
from .kit import V, box, capsule, cone, cyl, empty, ico, mat, sphere, torus, curve, tex_mat, stripes_mat
from .bioprops import M, blob, revolve, radial_mat, smooth, arrow3d
from .assets_bio1 import slab, ellipse

R = math.radians
G = "bio3"


def petal_obj(loc, rot, m, s=(0.55, 0.08, 1.0)):
    p = sphere(0.9, loc, m, scale=s, seg=40, rings=20)
    p.rotation_euler = rot
    bend = p.modifiers.new("b", "SIMPLE_DEFORM")
    bend.deform_method = "BEND"
    bend.angle = R(-35)
    bend.deform_axis = "X"
    return p


def flower3d(root_loc=(0, 0, 0), petal_hex="#ff5fa2", face=None):
    root = empty("flower", root_loc)
    stemm, leaf = M("stem"), M("leaf")
    curve([(0, 0, -3.2), (0.1, 0, -1.8), (0, 0, -0.25)], 0.09, stemm).parent = root
    sphere(0.32, (0, 0, -0.2), mat("#7cc96b", 0.5, sss=0.2), scale=(1, 1, 0.7)).parent = root
    pm = mat(petal_hex, 0.45, sss=0.4, coat=0.3)
    gm = mat("#b0125b", 0.5)
    for k in range(5):
        a = k * 2 * math.pi / 5
        sep = cone(0.25, 0.02, 0.9, (0.45 * math.cos(a + 0.6), 0.45 * math.sin(a + 0.6), -0.4), leaf, seg=12, scale=(1, 0.35, 1))
        sep.rotation_euler = (0, R(115), a + 0.6)
        sep.parent = root
        d = (math.cos(a), math.sin(a))
        p = petal_obj((0.95 * d[0], 0.95 * d[1], 0.1), (0, R(78), a), pm, s=(0.62, 0.08, 0.95))
        p.parent = root
        for g in (-0.12, 0.0, 0.12):
            curve([(0.35 * d[0] - g * d[1], 0.35 * d[1] + g * d[0], 0.06), (0.9 * d[0] - g * 1.6 * d[1], 0.9 * d[1] + g * 1.6 * d[0], 0.12)], 0.018, gm).parent = root
    for k in range(6):
        a = k * 2 * math.pi / 6 + 0.3
        tip = (0.45 * math.cos(a), 0.45 * math.sin(a), 0.85)
        curve([(0.12 * math.cos(a), 0.12 * math.sin(a), -0.05), (0.3 * math.cos(a), 0.3 * math.sin(a), 0.4), tip], 0.025, mat("#f6f1d0", 0.5)).parent = root
        an = capsule(0.07, 0.16, tip, M("anther"))
        an.rotation_euler = (R(90), 0, a)
        an.parent = root
    curve([(0, 0, -0.1), (0, 0, 1.05)], 0.05, mat("#8fd16f", 0.45, sss=0.2)).parent = root
    for k in range(3):
        a = k * 2 * math.pi / 3
        sphere(0.09, (0.07 * math.cos(a), 0.07 * math.sin(a), 1.08), mat("#d4e157", 0.35, sss=0.2, coat=0.6), seg=16, rings=8).parent = root
    lf = sphere(0.8, (0.55, 0, -2.1), leaf, scale=(1.0, 0.12, 0.38), seg=32, rings=16)
    lf.rotation_euler = (0, R(-30), 0)
    lf.parent = root
    return root


@asset("flower_toy", size=(620, 680), samples=40, group=G)
def flower_toy(ctx):
    kit.studio(scale=1.6)
    flower3d()
    kit.camera((0, -6.4, 4.6), (0, 0, -0.45), lens=50)
    ctx.still()


@asset("flower_spin", size=(480, 520), loop=(24, 12), samples=24, group=G)
def flower_spin(ctx):
    kit.studio(scale=1.6)
    r = flower3d()
    kit.camera((0, -7.6, 3.2), (0, 0, -0.35), lens=50)

    def upd(i, p):
        r.rotation_euler = (0, 0, p * 2 * math.pi / 5)
    ctx.loop(upd)


@asset("flower_section", size=(820, 860), samples=40, group=G)
def flower_section(ctx):
    kit.studio(scale=2.2, key=900, fill=300, rim=200, amb=0.95)
    green, lg = M("stem"), mat("#9ad36a", 0.5, sss=0.2)
    slab([(-0.13, -3.0), (0.13, -3.0), (0.13, -1.25), (-0.13, -1.25)], 0.25, green, 0.1, 0.03, "stalk")
    slab(ellipse(0, -1.15, 0.62, 0.24, 16), 0.35, lg, 0.05, 0.03, "receptacle")
    slab(ellipse(0, -0.65, 0.42, 0.5, 18), 0.32, mat("#5fb34a", 0.5, sss=0.2), 0.0, 0.03, "ovary")
    slab(ellipse(0, -0.65, 0.3, 0.38, 18), 0.1, mat("#d9f2c4", 0.5), -0.15, 0.02, "cavity")
    for (x, z) in ((-0.13, -0.42), (0.13, -0.55), (-0.12, -0.78), (0.12, -0.9)):
        sphere(0.08, (x, -0.23, z), mat("#ffffff", 0.4, sss=0.2), scale=(0.8, 0.5, 1.1), seg=16, rings=8)
    slab([(-0.06, -0.2), (0.06, -0.2), (0.06, 0.8), (-0.06, 0.8)], 0.15, mat("#7cc96b", 0.5, sss=0.2), 0, 0.02, "style")
    for k, dx in enumerate((-0.14, 0.0, 0.14)):
        sphere(0.13, (dx, -0.05, 0.88 + (0.05 if k == 1 else 0)), mat("#d4e157", 0.35, sss=0.2, coat=0.6), scale=(1, 0.6, 0.8), seg=20, rings=10)
    pet = mat("#ff5fa2", 0.45, sss=0.35, coat=0.3)
    sep = M("leaf")
    for sx in (-1, 1):
        slab([(sx * 0.55, -1.15), (sx * 1.25, -1.6), (sx * 1.45, -1.35), (sx * 0.65, -1.0)], 0.12, sep, 0.12, 0.04, "sepal")
        slab([(sx * 0.5, -1.0), (sx * 1.0, -0.7), (sx * 1.65, 0.3), (sx * 1.9, 1.3), (sx * 1.55, 1.35), (sx * 1.1, 0.4), (sx * 0.6, -0.65)], 0.12, pet, 0.08, 0.04, "petal")
        sphere(0.12, (sx * 0.52, -0.15, -0.92), M("anther"), scale=(1.2, 0.5, 0.7), seg=16, rings=8)
        for k, (bx, tx, tz) in enumerate(((0.3, 0.55, 0.55), (0.38, 0.85, 0.35))):
            curve([(sx * bx, -0.12, -1.0), (sx * (bx + tx) / 2, -0.12, -0.2), (sx * tx, -0.12, tz)], 0.03, mat("#f6f1d0", 0.5))
            a = sphere(0.13, (sx * tx, -0.14, tz + 0.18), M("anther"), scale=(0.75, 0.6, 1.3), seg=20, rings=10)
    kit.camera((0, -20, -0.8), (0, 0, -0.8), ortho=4.9)
    ctx.anchor(dict(stigma=(0, -0.2, 0.95), style=(0, -0.2, 0.35), ovary=(0.33, -0.2, -0.6), ovule=(0.13, -0.3, -0.55), petal=(-1.6, -0.2, 0.7),
                    sepal=(1.25, -0.2, -1.45), nectary=(0.55, -0.25, -0.92), anther=(-0.85, -0.25, 0.55), filament=(-0.62, -0.2, -0.25),
                    receptacle=(-0.45, -0.25, -1.15), stalk=(0, -0.2, -2.3)))
    ctx.still()


@asset("flower_wind", size=(560, 720), samples=40, group=G)
def flower_wind(ctx):
    kit.studio(scale=1.6)
    stemm = mat("#8fb35a", 0.55, sss=0.2)
    curve([(0, 0, -3.0), (0.05, 0, -1.0), (0, 0, 0.2)], 0.06, stemm)
    for k in range(3):
        b = cone(0.12, 0.0, 0.55, (0.08 * (k - 1), 0, 0.15 + k * 0.08), mat("#b8cc6e", 0.6), seg=10, scale=(1, 0.4, 1))
        b.rotation_euler = (0, R(20 * (k - 1)), 0)
    fil = mat("#f1eecf", 0.5)
    for k, (x, a) in enumerate(((-0.35, -1), (0.1, 1), (0.45, 1))):
        tipx, tipz = x + a * 0.55, -0.35 - 0.2 * k
        curve([(0, 0, 0.3), (x * 0.6, -0.05, 0.45), (tipx, -0.05, tipz + 0.4), (tipx, -0.05, tipz)], 0.018, fil)
        an = capsule(0.07, 0.32, (tipx, -0.05, tipz - 0.22), mat("#e9c46a", 0.5))
    hair = mat("#ffffff", 0.6, sss=0.2)
    for sx in (-1, 1):
        base = (sx * 0.08, 0, 0.5)
        tip = (sx * 0.7, 0, 1.35)
        curve([base, (sx * 0.35, 0, 0.95), tip], 0.02, hair)
        for j in range(12):
            t = 0.25 + j * 0.06
            px, pz = base[0] + (tip[0] - base[0]) * t, base[2] + (tip[2] - base[2]) * t
            for d in (-1, 1):
                curve([(px, 0, pz), (px + d * 0.12 - sx * 0.04, -0.05, pz + 0.1)], 0.008, hair)
    kit.camera((0, -6.6, 0.0), (0, 0, -0.2), lens=50)
    ctx.anchor(dict(anther=(1.0, -0.2, -0.95), stigma=(-0.55, -0.1, 1.2), bract=(0.15, -0.2, 0.25)))
    ctx.still()


def bee(wing=0.0, root_loc=(0, 0, 0), expr="smile"):
    root = empty("bee", root_loc)
    body = sphere(0.75, (0.0, 0, 0), stripes_mat("#ffc61a", "#2b2118", scale=2.2, axis="X", rough=0.5), scale=(1.25, 0.85, 0.85), seg=48, rings=24)
    body.parent = root
    sting = cone(0.12, 0.0, 0.35, (-1.05, 0, 0), mat("#2b2118", 0.4), rot=(0, R(-90), 0), seg=16)
    sting.parent = root
    head = sphere(0.55, (1.15, 0, 0.12), mat("#2b2118", 0.45, coat=0.4), seg=40, rings=20)
    head.parent = root
    face_root = empty("bf", (1.15, 0, 0.12), root)
    kit.face(face_root, -0.5, eye_dx=0.19, eye_z=0.05, eye_r=0.12, expr=expr, brow="up", scale=0.9, mouth_z=-0.17)
    for sx in (-1, 1):
        curve([(1.3, sx * 0.18, 0.55), (1.45, sx * 0.3, 0.95), (1.65, sx * 0.35, 1.05)], 0.025, mat("#2b2118", 0.4)).parent = root
        sphere(0.06, (1.66, sx * 0.35, 1.07), mat("#2b2118", 0.4)).parent = root
    wm = mat("#dff3ff", 0.1, sss=0, coat=0.9, alpha=0.55)
    for sx in (-1, 1):
        pv = empty("wing", (0.15, sx * 0.25, 0.55), root)
        pv.rotation_euler = (R(sx * (-20 + wing)), 0, 0)
        w = sphere(0.55, (-0.15, sx * 0.45, 0.3), wm, scale=(1.0, 0.75, 0.08), seg=32, rings=12)
        w.rotation_euler = (R(sx * 20), 0, 0)
        w.parent = pv
    for k in range(3):
        for sx in (-1, 1):
            curve([(0.35 - k * 0.35, sx * 0.4, -0.45), (0.3 - k * 0.38, sx * 0.55, -0.8), (0.2 - k * 0.4, sx * 0.5, -1.05)], 0.035, mat("#2b2118", 0.4)).parent = root
    for sx in (-1, 1):
        sphere(0.13, (-0.5, sx * 0.55, -0.85), M("anther")).parent = root
    return root


@asset("bee_toy", size=(620, 520), samples=40, group=G)
def bee_toy(ctx):
    kit.studio(scale=1.4)
    b = bee(10)
    b.rotation_euler = (0, 0, R(-20))
    kit.camera((1.0, -7.4, 1.4), (0.2, 0, 0.05), lens=55)
    ctx.still()


@asset("bee_fly", size=(480, 420), loop=(8, 16), samples=22, group=G)
def bee_fly(ctx):
    kit.studio(scale=1.4)
    kit.camera((1.0, -7.4, 1.4), (0.2, 0, 0.05), lens=55)

    def upd(i, p):
        for o in list(bpy.context.scene.objects):
            if o.type in ("MESH", "CURVE", "EMPTY") and o.name != "Cam":
                bpy.data.objects.remove(o, do_unlink=True)
        b = bee(45 * math.sin(2 * math.pi * p), root_loc=(0, 0, 0.08 * math.sin(2 * math.pi * p)), expr="happy")
        b.rotation_euler = (0, 0, R(-20))
    ctx.loop(upd)


@asset("pollen_grains", size=(820, 440), samples=40, group=G)
def pollen_grains(ctx):
    kit.studio(scale=1.6)
    sp = ico(0.95, (-1.6, 0, 0), mat("#ffb703", 0.45, sss=0.3, coat=0.4), sub=2)
    smooth(sp)
    me = sp.data
    for v in list(me.vertices):
        n = v.co.normalized()
        c = cone(0.1, 0.0, 0.35, (-1.6 + n.x * 1.05, n.y * 1.05, n.z * 1.05), mat("#fb8500", 0.45, sss=0.2), seg=10)
        c.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
    sphere(1.0, (1.6, 0, 0), mat("#ffe8a3", 0.3, sss=0.3, coat=0.5), seg=64, rings=32)
    kit.camera((0, -7.6, 0.8), (0, 0, 0), lens=50)
    ctx.anchor(dict(spiky=(-1.6, -1, -1.25), smooth=(1.6, -1, -1.15)))
    ctx.still()


@asset("carpel_tube", size=(700, 900), samples=40, group=G)
def carpel_tube(ctx):
    kit.studio(scale=2.0, key=900, fill=300, rim=200, amb=0.95)
    slab(ellipse(0, -1.4, 0.95, 0.95, 20), 0.4, mat("#5fb34a", 0.5, sss=0.2), 0.0, 0.04, "ovary")
    slab(ellipse(0, -1.4, 0.75, 0.75, 20), 0.12, mat("#d9f2c4", 0.5), -0.18, 0.02, "cavity")
    slab(ellipse(0, -1.55, 0.36, 0.5, 18), 0.12, mat("#ffffff", 0.4, sss=0.2), -0.24, 0.03, "ovule")
    slab([(-0.05, -1.08), (0.05, -1.08), (0.05, -1.02), (-0.05, -1.02)], 0.1, mat("#d9f2c4", 0.5), -0.31, 0.01, "micropyle")
    sphere(0.12, (0, -0.33, -1.65), M("nucleus"), scale=(1, 0.5, 1), seg=20, rings=10)
    slab([(-0.2, -0.5), (0.2, -0.5), (0.13, 1.55), (-0.13, 1.55)], 0.3, mat("#7cc96b", 0.5, sss=0.2), 0, 0.03, "style")
    slab(ellipse(0, 1.75, 0.55, 0.28, 18), 0.35, mat("#d4e157", 0.35, sss=0.2, coat=0.6), 0, 0.05, "stigma")
    g = ico(0.22, (-0.15, -0.25, 2.05), mat("#ffb703", 0.45, sss=0.3), sub=2)
    smooth(g)
    for v in list(g.data.vertices)[::2]:
        n = v.co.normalized()
        c = cone(0.04, 0.0, 0.12, (-0.15 + n.x * 0.24, -0.25 + n.y * 0.24, 2.05 + n.z * 0.24), mat("#fb8500", 0.45), seg=8)
        c.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
    tubem = mat("#ffd166", 0.35, sss=0.3, coat=0.5)
    curve([(-0.1, -0.3, 1.9), (0.0, -0.3, 1.2), (0.02, -0.3, 0.2), (-0.05, -0.3, -0.6), (0.0, -0.32, -1.05)], 0.045, tubem)
    sphere(0.07, (0.0, -0.36, 0.6), mat("#3a0ca3", 0.4), seg=12, rings=8)
    kit.camera((0, -20, 0.2), (0, 0, 0.2), ortho=4.8)
    ctx.anchor(dict(grain=(-0.15, -0.4, 2.05), stigma=(0.42, -0.3, 1.75), style=(0.12, -0.3, 0.9), tube=(0.02, -0.4, 0.2), male=(0.0, -0.4, 0.6),
                    ovary=(-0.82, -0.3, -1.4), ovule=(0.25, -0.4, -1.7), micropyle=(0.0, -0.4, -1.05), female=(0, -0.4, -1.65)))
    ctx.still()


@asset("bean_seed", size=(820, 520), samples=40, group=G)
def bean_seed(ctx):
    kit.studio(scale=1.6)
    coat = mat("#8b3a2b", 0.45, coat=0.5, sss=0.1)
    whole = blob([dict(co=(0, 0, 0), r=1.0, s=(1.35, 0.6, 0.9)), dict(co=(0.0, 0, -0.55), r=0.6, s=(1.2, 0.6, 0.5), neg=True, stiff=1.2)], coat, name="bean")
    whole.location = (-1.8, 0, 0)
    cot = mat("#f4d58d", 0.5, sss=0.3)
    for sx in (-1, 1):
        h = blob([dict(co=(0, 0, 0), r=1.0, s=(1.3, 0.3, 0.85)), dict(co=(0.0, 0, -0.55), r=0.6, s=(1.2, 0.4, 0.5), neg=True, stiff=1.2)], cot, name="cot")
        h.location = (1.55 + sx * 0.0, sx * 0.25, 0)
        h.rotation_euler = (R(-90 + sx * 25), 0, 0)
    curve([(1.2, -0.55, 0.15), (1.0, -0.6, -0.15), (0.9, -0.62, -0.45)], 0.07, mat("#e9edc9", 0.5, sss=0.2))
    for d in (-1, 1):
        sphere(0.09, (1.25 + d * 0.06, -0.62, 0.25), mat("#a7c957", 0.5), scale=(0.6, 0.5, 1.2), seg=12, rings=8)
    kit.camera((-0.1, -6.2, 2.1), (-0.1, 0, -0.05), lens=42)
    ctx.anchor(dict(coat=(-1.8, -0.6, 0.5), cotyledon=(2.1, -0.8, -0.1), embryo=(1.1, -0.7, 0.0), radicle=(0.9, -0.7, -0.45), plumule=(1.25, -0.7, 0.3)))
    ctx.still()


def germ_tube_build(sprout=False, x=0.0):
    revolve([(0.0, -1.6), (0.3, -1.55), (0.45, -1.3), (0.48, -0.9), (0.48, 1.4), (0.0, 1.4)], M("glass"), name="tube", loc=(x, 0, 0))
    cot = mat("#ffffff", 0.95, sss=0.2, coat=0)
    rr = random.Random(int(x * 10) + 3)
    for k in range(9):
        sphere(0.2, (x + rr.uniform(-0.25, 0.25), rr.uniform(-0.2, 0.2), -1.05 + rr.uniform(-0.15, 0.15)), cot, seg=16, rings=8)
    seedm = mat("#c97b3b", 0.45, coat=0.4)
    for k, dx in enumerate((-0.18, 0.12)):
        sphere(0.12, (x + dx, -0.12, -0.75), seedm, scale=(1.2, 0.8, 0.8), seg=16, rings=8)
        if sprout:
            curve([(x + dx, -0.12, -0.75), (x + dx + 0.05, -0.15, -0.3), (x + dx - 0.02, -0.15, 0.1)], 0.03, mat("#9ccc65", 0.5, sss=0.2))
            for sx in (-1, 1):
                l = sphere(0.1, (x + dx + sx * 0.08, -0.15, 0.15), M("leaf"), scale=(1.2, 0.3, 0.6))
            curve([(x + dx, -0.12, -0.8), (x + dx - 0.05, -0.12, -1.1)], 0.02, mat("#f1e6c8", 0.5))
    cyl(0.52, 0.32, (x, 0, 1.45), mat("#d4a373", 0.6), seg=40, bevel=0.03)


@asset("germ_tube", size=(360, 640), samples=40, group=G)
def germ_tube(ctx):
    kit.studio(scale=1.2)
    germ_tube_build(False)
    kit.camera((0, -7.0, 0.2), (0, 0, 0.0), lens=60)
    ctx.still()


@asset("germ_sprout", size=(360, 640), samples=40, group=G)
def germ_sprout(ctx):
    kit.studio(scale=1.2)
    germ_tube_build(True)
    kit.camera((0, -7.0, 0.2), (0, 0, 0.0), lens=60)
    ctx.still()


@asset("hydra_bud", size=(560, 640), samples=40, group=G)
def hydra_bud(ctx):
    kit.studio(scale=1.4)
    hm = mat("#9bd18b", 0.45, sss=0.45, coat=0.3)
    curve([(0, 0, -1.6), (0.05, 0, -0.5), (0, 0, 0.9)], 0.3, hm)
    sphere(0.42, (0, 0, -1.65), hm, scale=(1.2, 1.2, 0.5))
    for k in range(6):
        a = k * math.pi / 3
        curve([(0.2 * math.cos(a), 0.2 * math.sin(a), 1.0), (0.6 * math.cos(a), 0.6 * math.sin(a), 1.55), (0.9 * math.cos(a), 0.9 * math.sin(a), 1.4)], 0.06, hm)
    curve([(0.25, 0, -0.3), (0.7, 0, 0.0), (1.05, 0, 0.35)], 0.16, hm)
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        curve([(1.05, 0, 0.4), (1.05 + 0.25 * math.cos(a), 0.25 * math.sin(a), 0.75), (1.1 + 0.35 * math.cos(a), 0.35 * math.sin(a), 0.7)], 0.035, hm)
    kit.camera((0, -7.0, 0.3), (0.2, 0, -0.05), lens=50)
    ctx.anchor(dict(bud=(1.0, -0.3, 0.35), parent=(-0.1, -0.4, -0.3)))
    ctx.still()


@asset("kalanchoe_leaf", size=(680, 520), samples=40, group=G)
def kalanchoe_leaf(ctx):
    kit.studio(scale=1.5)
    leafm = mat("#4f9a46", 0.45, sss=0.3, coat=0.3)
    lf = sphere(1.0, (0, 0, 0), leafm, scale=(2.0, 0.18, 1.0), seg=64, rings=32)
    curve([(-2.0, -0.05, 0), (2.0, -0.05, 0)], 0.035, mat("#3d7a36", 0.5))
    for k in range(9):
        a = math.pi * (0.1 + 0.8 * k / 8)
        x, z = -2.0 * math.cos(a), 1.0 * math.sin(a)
        base = (x * 0.98, -0.05, z * 0.98)
        for sx in (-1, 1):
            p = sphere(0.12, (base[0] + sx * 0.1, -0.1, base[2] + 0.12), M("leaf"), scale=(1.1, 0.3, 0.6), seg=16, rings=8)
            p.rotation_euler = (0, R(sx * 30), 0)
        curve([(base[0], -0.1, base[2] + 0.02), (base[0] + 0.03, -0.12, base[2] - 0.18)], 0.012, mat("#f1e6c8", 0.5))
    kit.camera((0, -7.0, 1.6), (0, 0, 0.1), lens=50)
    ctx.anchor(dict(plantlet=(0.0, -0.2, 1.15), leaf=(0.6, -0.3, -0.3)))
    ctx.still()


def leaf_rosette(c, s=1.0):
    for k in range(5):
        a = k * 2 * math.pi / 5
        curve([(c[0], c[1], c[2]), (c[0] + 0.3 * s * math.cos(a), c[1] + 0.3 * s * math.sin(a), c[2] + 0.5 * s)], 0.02 * s, M("stem"))
        l = sphere(0.28 * s, (c[0] + 0.42 * s * math.cos(a), c[1] + 0.42 * s * math.sin(a), c[2] + 0.6 * s), M("leaf"), scale=(1.0, 1.0, 0.25), seg=24, rings=12)
        l.rotation_euler = (0, R(25), a)


@asset("runner_plant", size=(900, 520), samples=40, group=G)
def runner_plant(ctx):
    kit.studio(scale=2.0)
    soil = tex_mat("noise", "#7a4b2a", "#9c6b43", scale=3, detail=4, mid=0.5, contrast=0.2, rough=0.9, sss=0.0, coat=0)
    box((7, 2, 0.6), (0, 0, -0.3), soil, bevel=0.06)
    leaf_rosette((-1.8, 0, 0), 2.0)
    leaf_rosette((1.9, 0, 0), 1.3)
    curve([(-1.6, 0, 0.05), (-0.5, -0.1, 0.25), (0.8, -0.1, 0.2), (1.85, 0, 0.05)], 0.035, mat("#b5503e", 0.5))
    for x in (-1.8, 1.9):
        for k in range(4):
            curve([(x, -0.1, 0.0), (x + 0.1 * (k - 1.5), -0.6, -0.15), (x + 0.2 * (k - 1.5), -1.0, -0.45)], 0.012, mat("#efe2c4", 0.5))
    sphere(0.12, (-2.3, -0.2, 0.75), mat("#e63946", 0.4, coat=0.5), scale=(1, 1, 1.2))
    kit.camera((0, -6.6, 2.3), (0, 0, 0.45), lens=42)
    ctx.anchor(dict(parent=(-1.8, -0.5, 0.6), runner=(0.4, -0.2, 0.25), daughter=(1.9, -0.4, 0.5)))
    ctx.still()


@asset("orchid_bulbs", size=(760, 640), samples=40, group=G)
def orchid_bulbs(ctx):
    kit.studio(scale=1.8)
    soil = tex_mat("noise", "#6b4226", "#8d5a36", scale=3, detail=4, mid=0.5, contrast=0.2, rough=0.9, sss=0.0, coat=0)
    box((4.8, 1.2, 1.6), (0, 0.4, -0.8), soil, bevel=0.05)
    bm = mat("#a3b86c", 0.45, sss=0.25, coat=0.3)
    for (x, s) in ((-0.9, 1.0), (0.1, 0.9), (0.95, 0.7)):
        sphere(0.38 * s, (x, -0.25, -0.7), bm, scale=(1, 1, 1.25), seg=32, rings=16)
        for k in range(3):
            curve([(x, -0.25, -1.1 * s), (x + 0.2 * (k - 1), -0.25, -1.45)], 0.015, mat("#efe2c4", 0.5))
    for k, x in enumerate((-0.9, 0.1)):
        for sx in (-1, 1):
            curve([(x, -0.25, 0.0), (x + sx * 0.4, -0.3, 0.8), (x + sx * 0.7, -0.3, 1.2)], 0.06, M("leaf"))
    curve([(0.1, -0.25, 0.0), (0.3, -0.3, 1.2), (0.55, -0.3, 1.9)], 0.03, M("stem"))
    for k in range(5):
        a = k * 2 * math.pi / 5
        p = sphere(0.18, (0.55 + 0.2 * math.cos(a), -0.4, 2.0 + 0.2 * math.sin(a)), mat("#e056a8", 0.45, sss=0.35), scale=(1, 0.3, 0.6), seg=20, rings=10)
        p.rotation_euler = (0, -a, 0)
    sphere(0.08, (0.55, -0.5, 2.0), M("anther"))
    kit.camera((0, -7.6, 0.5), (0, 0, 0.2), lens=50)
    ctx.anchor(dict(bulbs=(0.1, -0.7, -0.7), flower=(0.55, -0.5, 2.0), soil=(-1.8, -0.3, -1.2)))
    ctx.still()


def chromosome(loc, m, rot=0.0, s=1.0):
    root = empty("chr", loc)
    for d in (-1, 1):
        c = capsule(0.1 * s, 0.85 * s, (0, 0, 0), m)
        c.rotation_euler = (0, R(d * 24), 0)
        c.parent = root
    sphere(0.09 * s, (0, -0.02, 0), mat("#ffd23f", 0.4), seg=12, rings=8).parent = root
    root.rotation_euler = (0, R(rot), 0)
    return root


def cell_with(chroms, label_loc=None):
    slab(ellipse(0, 0, 1.6, 1.6, 24), 0.3, mat("#fde2ec", 0.5, sss=0.3), 0.2, 0.08, "cell")
    slab(ellipse(0, 0, 1.0, 1.0, 24), 0.2, mat("#e7d6ff", 0.45, sss=0.3), 0.05, 0.06, "nucleus")
    for (x, z, hexc, rot) in chroms:
        chromosome((x, -0.15, z), mat(hexc, 0.4, sss=0.2, coat=0.4), rot, 0.9)


@asset("cell_2n", size=(560, 560), samples=40, group=G)
def cell_2n(ctx):
    kit.studio(scale=1.5)
    cell_with([(-0.45, 0.3, "#3a86ff", 10), (-0.15, 0.3, "#ff5fa2", -8), (0.25, -0.25, "#3a86ff", 20), (0.55, -0.25, "#ff5fa2", -15)])
    kit.camera((0, -20, 0), (0, 0, 0), ortho=3.8)
    ctx.still()


@asset("cell_n", size=(560, 560), samples=40, group=G)
def cell_n(ctx):
    kit.studio(scale=1.5)
    cell_with([(-0.3, 0.25, "#3a86ff", 10), (0.35, -0.2, "#ff5fa2", -15)])
    kit.camera((0, -20, 0), (0, 0, 0), ortho=3.8)
    ctx.still()


@asset("chromosomes", size=(560, 440), samples=40, group=G)
def chromosomes(ctx):
    kit.studio(scale=1.3)
    for k, (x, c) in enumerate(((-0.9, "#3a86ff"), (-0.3, "#ff5fa2"), (0.4, "#3a86ff"), (1.0, "#ff5fa2"))):
        chromosome((x, 0, 0.1 * (k % 2)), mat(c, 0.4, sss=0.2, coat=0.4), (-1) ** k * 12, 1.4 if k < 2 else 1.0)
    kit.camera((0, -6.4, 0.6), (0, 0, 0), lens=55)
    ctx.still()
