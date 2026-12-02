"""Biology unit 4 (human reproduction): schematic reproductive systems, gametes, embryo, fetus in the womb, HIV, health icons."""
import math
import random

import bpy

from . import kit
from .assets_lib import asset
from .kit import V, box, capsule, cone, cyl, empty, ico, mat, sphere, torus, curve
from .bioprops import M, blob, revolve, smooth, arrow3d
from .assets_bio1 import slab, ellipse

R = math.radians
G = "bio4"


# ═══════════════════ female reproductive system (front view, schematic) ═══════════════════
@asset("female_sys", size=(900, 760), samples=40, group=G)
def female_sys(ctx):
    kit.studio(scale=2.4, key=950, fill=320, rim=220, amb=0.95)
    musc = mat("#e76f8a", 0.45, sss=0.3, coat=0.3)
    slab([(-0.85, 1.05), (0.0, 1.15), (0.85, 1.05), (0.75, 0.2), (0.38, -0.45), (-0.38, -0.45), (-0.75, 0.2)], 0.5, musc, 0.0, 0.08, "uterus")
    slab([(-0.5, 0.82), (0.5, 0.82), (0.12, -0.25), (-0.12, -0.25)], 0.1, mat("#ffc2d1", 0.5, sss=0.2), -0.25, 0.04, "cavity")
    slab([(-0.36, -0.42), (0.36, -0.42), (0.3, -0.85), (-0.3, -0.85)], 0.45, mat("#d65476", 0.5, sss=0.25), 0.0, 0.06, "cervix")
    slab([(-0.05, -0.3), (0.05, -0.3), (0.05, -0.9), (-0.05, -0.9)], 0.1, mat("#ffc2d1", 0.5), -0.25, 0.02, "canal")
    slab([(-0.3, -0.85), (0.3, -0.85), (0.32, -2.0), (-0.32, -2.0)], 0.4, mat("#f4a3b5", 0.5, sss=0.25), 0.02, 0.06, "vagina")
    slab([(-0.12, -0.9), (0.12, -0.9), (0.14, -2.0), (-0.14, -2.0)], 0.1, mat("#ffd6df", 0.5), -0.22, 0.02, "vcanal")
    tube = mat("#f08fa8", 0.45, sss=0.3, coat=0.3)
    ovm = mat("#f2a98f", 0.5, sss=0.3, coat=0.2)
    for sx in (-1, 1):
        curve([(sx * 0.78, -0.05, 0.95), (sx * 1.3, -0.05, 1.3), (sx * 1.85, -0.05, 1.25), (sx * 2.15, -0.05, 0.85)], 0.09, tube, name="oviduct")
        for k in range(6):
            a = R(-40 + k * 22)
            curve([(sx * 2.15, -0.05, 0.85), (sx * (2.15 + 0.32 * math.sin(a + 0.6)), -0.05, 0.85 - 0.32 * math.cos(a))], 0.04, tube)
        slab(ellipse(sx * 1.72, 0.32, 0.36, 0.24, 16), 0.32, ovm, 0.0, 0.08, "ovary")
        for (dx, dz) in ((-0.12, 0.05), (0.1, -0.05), (0.02, 0.12)):
            sphere(0.06, (sx * 1.72 + dx, -0.2, 0.32 + dz), mat("#fff1e6", 0.4, sss=0.2), seg=12, rings=8)
    kit.camera((0, -20, -0.3), (0, 0, -0.3), ortho=5.4)
    ctx.anchor(dict(ovary=(1.72, -0.25, 0.32), ovary_r=(-1.72, -0.25, 0.32), oviduct=(1.35, -0.2, 1.32), funnel=(2.2, -0.2, 0.7), fert=(1.75, -0.2, 1.27),
                    uterus=(0.62, -0.3, 0.55), lining=(0.0, -0.35, 0.65), implant=(0.25, -0.35, 0.75), cervix=(0.3, -0.3, -0.62), vagina=(0.25, -0.3, -1.5)))
    ctx.still()


# ═══════════════════ male reproductive system (side view, schematic) ═══════════════════
@asset("male_sys", size=(860, 860), samples=40, group=G)
def male_sys(ctx):
    kit.studio(scale=2.4, key=950, fill=320, rim=220, amb=0.95)
    slab(ellipse(0.0, 1.25, 0.72, 0.62, 20), 0.5, mat("#f6d365", 0.45, sss=0.3, coat=0.3), 0.0, 0.08, "bladder")
    slab(ellipse(-0.78, 0.55, 0.2, 0.42, 14), 0.35, mat("#c9a0dc", 0.45, sss=0.3), 0.05, 0.06, "vesicle")
    slab(ellipse(0.05, 0.22, 0.38, 0.27, 16), 0.45, mat("#e58f8f", 0.45, sss=0.3, coat=0.2), -0.02, 0.06, "prostate")
    skin = mat("#e9a98f", 0.5, sss=0.3)
    slab([(0.45, -0.2), (0.85, -0.05), (1.65, -1.05), (1.7, -1.35), (1.45, -1.45), (0.6, -0.65)], 0.4, skin, 0.05, 0.08, "penis")
    slab(ellipse(0.55, -1.55, 0.58, 0.55, 18), 0.4, mat("#dba08a", 0.55, sss=0.3), 0.1, 0.08, "scrotum")
    slab(ellipse(0.58, -1.55, 0.34, 0.42, 18), 0.4, mat("#f6cdbd", 0.45, sss=0.3, coat=0.2), -0.05, 0.06, "testis")
    curve([(0.28, -0.3, -1.22), (0.2, -0.3, -1.5), (0.3, -0.3, -1.9)], 0.07, mat("#d98b7a", 0.5), name="epididymis")
    ure = mat("#ffd166", 0.4, sss=0.2, coat=0.4)
    curve([(0.05, -0.32, 0.65), (0.05, -0.32, 0.0), (0.4, -0.32, -0.3), (1.05, -0.32, -0.75), (1.58, -0.32, -1.3)], 0.06, ure, name="urethra")
    duct = mat("#5d8ee8", 0.4, sss=0.2, coat=0.4)
    curve([(0.3, -0.35, -1.25), (0.55, -0.35, -0.7), (0.95, -0.35, 0.3), (0.85, -0.35, 1.55), (0.1, -0.35, 2.05), (-0.65, -0.35, 1.6),
           (-0.72, -0.35, 0.8), (-0.35, -0.35, 0.3), (0.02, -0.35, 0.22)], 0.05, duct, name="duct")
    kit.camera((0.1, -20, 0.2), (0.1, 0, 0.2), ortho=5.0)
    ctx.anchor(dict(bladder=(-0.2, -0.3, 1.35), vesicle=(-0.8, -0.3, 0.55), prostate=(0.25, -0.3, 0.18), duct=(0.95, -0.4, 0.4), urethra=(1.05, -0.4, -0.75),
                    penis=(1.35, -0.3, -1.0), testis=(0.7, -0.3, -1.65), scrotum=(0.95, -0.3, -1.85), epididymis=(0.22, -0.4, -1.55)))
    ctx.still()


# ═══════════════════ gametes ═══════════════════
@asset("egg_cell", size=(620, 620), samples=40, group=G)
def egg_cell(ctx):
    kit.studio(scale=1.6)
    slab(ellipse(0, 0, 1.8, 1.8, 32), 0.5, mat("#bde0fe", 0.25, sss=0.2, coat=0.6), 0.15, 0.1, "jelly")
    slab(ellipse(0, 0, 1.3, 1.3, 32), 0.4, mat("#7a4e2d", 0.4), 0.0, 0.04, "membrane")
    slab(ellipse(0, 0, 1.25, 1.25, 32), 0.4, mat("#ffe8b0", 0.45, sss=0.3), -0.02, 0.06, "cyto")
    rr = random.Random(8)
    for k in range(40):
        a, r = rr.uniform(0, 6.28), rr.uniform(0.2, 1.1)
        x, z = r * math.cos(a), r * math.sin(a)
        if (x - 0.3) ** 2 + (z - 0.25) ** 2 < 0.3:
            continue
        sphere(0.05, (x, -0.25, z), mat("#f4a261", 0.5), seg=10, rings=6)
    slab(ellipse(0.3, 0.25, 0.42, 0.42, 24), 0.2, M("nucleus"), -0.2, 0.06, "nucleus")
    kit.camera((0, -20, 0), (0, 0, 0), ortho=4.2)
    ctx.anchor(dict(jelly=(1.25, -0.3, 1.0), membrane=(-0.92, -0.3, -0.92), cytoplasm=(-0.4, -0.3, -0.5), yolk=(-0.6, -0.3, 0.3), nucleus=(0.3, -0.35, 0.25)))
    ctx.still()


def sperm(loc=(0, 0, 0), phase=0.0, s=1.0, rot=0.0):
    root = empty("sperm", loc)
    head = sphere(0.32 * s, (0.6 * s, 0, 0), mat("#e8f1ff", 0.35, sss=0.3, coat=0.4), scale=(1.35, 0.6, 0.9), seg=32, rings=16)
    head.parent = root
    sphere(0.2 * s, (0.62 * s, -0.12 * s, 0), M("nucleus"), scale=(1.3, 0.5, 0.85), seg=20, rings=10).parent = root
    cap = sphere(0.23 * s, (0.88 * s, 0, 0), mat("#ffd23f", 0.4, sss=0.2), scale=(0.7, 0.62, 0.92), seg=20, rings=10)
    cap.parent = root
    capsule(0.07 * s, 0.4 * s, (0.08 * s, 0, 0), mat("#9bb5e0", 0.4), rot=(0, R(90), 0)).parent = root
    for k in range(5):
        sphere(0.045 * s, ((0.25 - k * 0.09) * s, -0.06 * s, 0.05 * s * math.sin(k * 2)), mat("#ff8fab", 0.4), seg=8, rings=6).parent = root
    pts = [((-0.15 - t * 0.33) * s, 0, 0.22 * s * math.sin(t * 1.1 + phase * 2 * math.pi) * min(1, t / 2)) for t in range(10)]
    curve(pts, 0.035 * s, mat("#dbe7ff", 0.4, sss=0.2)).parent = root
    root.rotation_euler = (0, R(rot), 0)
    return root


@asset("sperm_cell", size=(760, 360), samples=40, group=G)
def sperm_cell(ctx):
    kit.studio(scale=1.4)
    sperm((0.6, 0, 0), 0.0, 1.6)
    kit.camera((0, -6.8, 0.4), (0.1, 0, 0), lens=50)
    ctx.anchor(dict(head=(1.55, -0.4, 0.3), enzymes=(2.05, -0.4, 0.0), nucleus=(1.6, -0.4, -0.05), mid=(0.73, -0.3, 0.0), tail=(-1.6, -0.3, 0.2)))
    ctx.still()


@asset("sperm_swim", size=(520, 260), loop=(12, 16), samples=22, group=G)
def sperm_swim(ctx):
    kit.studio(scale=1.4)
    kit.camera((0, -6.8, 0.4), (0.1, 0, 0), lens=50)

    def upd(i, p):
        for o in list(bpy.context.scene.objects):
            if o.type in ("MESH", "CURVE", "EMPTY") and o.name != "Cam":
                bpy.data.objects.remove(o, do_unlink=True)
        sperm((0.6, 0, 0), p, 1.6)
    ctx.loop(upd)


@asset("egg_sperm", size=(720, 640), samples=40, group=G)
def egg_sperm(ctx):
    kit.studio(scale=1.6)
    sphere(1.5, (0, 0, 0), mat("#bde0fe", 0.15, sss=0.1, coat=0.8, alpha=0.45), seg=64, rings=32)
    sphere(1.2, (0, 0, 0), mat("#ffe8b0", 0.45, sss=0.35), seg=64, rings=32)
    sphere(0.38, (0.3, -0.95, 0.35), M("nucleus"), scale=(1, 0.4, 1), seg=24, rings=12)
    for k, (a, d) in enumerate(((20, 1.65), (75, 2.4), (140, 2.3), (200, 2.5), (260, 2.2), (320, 2.6))):
        r = R(a)
        sperm((d * math.cos(r), -0.4, d * math.sin(r)), k * 0.17, 0.7, rot=180 - a)
    kit.camera((0, -7.6, 0.2), (0, 0, 0), lens=50)
    ctx.still()


@asset("embryo_ball", size=(520, 520), samples=40, group=G)
def embryo_ball(ctx):
    kit.studio(scale=1.4)
    cm = mat("#ffb4c6", 0.4, sss=0.4, coat=0.4)
    n = 32
    for k in range(n):
        y = 1 - 2 * (k + 0.5) / n
        r = math.sqrt(1 - y * y)
        th = k * math.pi * (3 - math.sqrt(5))
        sphere(0.38, (1.15 * r * math.cos(th), 1.15 * y, 1.15 * r * math.sin(th)), cm, seg=24, rings=12)
    kit.camera((0, -6.4, 0.8), (0, 0, 0), lens=50)
    ctx.still()


# ═══════════════════ fetus in the womb ═══════════════════
@asset("fetus_womb", size=(760, 860), samples=40, group=G)
def fetus_womb(ctx):
    kit.studio(scale=2.2, key=950, fill=320, rim=220, amb=0.95)
    slab([(-1.7, 1.2), (-0.9, 2.2), (0.9, 2.2), (1.7, 1.2), (1.65, -0.6), (0.9, -1.75), (0.35, -2.05), (-0.35, -2.05), (-0.9, -1.75), (-1.65, -0.6)],
         0.5, mat("#e76f8a", 0.45, sss=0.3, coat=0.3), 0.2, 0.1, "wall")
    slab([(-1.35, 1.1), (-0.75, 1.85), (0.75, 1.85), (1.35, 1.1), (1.3, -0.5), (0.7, -1.45), (0.0, -1.62), (-0.7, -1.45), (-1.3, -0.5)],
         0.12, mat("#bfe7ff", 0.2, sss=0.2, coat=0.6), -0.1, 0.05, "amnion")
    slab([(-0.15, -1.6), (0.15, -1.6), (0.18, -2.4), (-0.18, -2.4)], 0.4, mat("#d65476", 0.5), 0.1, 0.05, "cervix")
    slab(ellipse(-0.95, 1.35, 0.55, 0.3, 16), 0.3, mat("#9d0208", 0.5, sss=0.3), -0.18, 0.06, "placenta")
    for k in range(5):
        curve([(-1.35 + k * 0.18, -0.25, 1.55), (-1.4 + k * 0.18, -0.25, 1.85)], 0.04, mat("#9d0208", 0.5))
    skin = mat("#f6b8a2", 0.45, sss=0.4, coat=0.2)
    head = sphere(0.55, (0.35, -0.45, 0.65), skin, seg=48, rings=24)
    kit.face(head, -0.5, eye_dx=0.18, eye_z=0.02, eye_r=0.08, expr="happy", brow="none", scale=0.85, mouth_z=-0.17, blush="#ff9eb5")
    for o in head.children:
        o.location.x += 0.0
    body = sphere(0.62, (0.15, -0.4, -0.35), skin, scale=(0.85, 0.75, 1.0), seg=48, rings=24)
    capsule(0.15, 0.55, (0.55, -0.62, -0.55), skin, rot=(0, R(60), 0))
    capsule(0.16, 0.6, (-0.05, -0.65, -0.95), skin, rot=(0, R(-70), 0))
    capsule(0.12, 0.35, (0.65, -0.75, 0.05), skin, rot=(0, R(-30), 0))
    cord = mat("#c9c3e6", 0.4, sss=0.3, coat=0.3)
    curve([(-0.15, -0.6, -0.25), (-0.65, -0.55, -0.1), (-0.5, -0.5, 0.5), (-0.95, -0.45, 0.8), (-0.95, -0.35, 1.2)], 0.07, cord, name="cord")
    kit.camera((0, -20, 0.05), (0, 0, 0.05), ortho=5.4)
    ctx.anchor(dict(placenta=(-1.0, -0.4, 1.4), cord=(-0.6, -0.7, 0.35), amnion=(1.1, -0.3, -0.6), fluid=(-0.85, -0.3, -0.75), fetus=(0.2, -0.9, -0.2),
                    wall=(1.55, -0.3, 0.6), cervix=(0.0, -0.3, -2.1)))
    ctx.still()


# ═══════════════════ HIV ═══════════════════
def hiv(cut=True):
    root = empty("hiv")
    env = mat("#b392ac", 0.4, sss=0.3, coat=0.4)
    ball = sphere(1.0, (0, 0, 0), env, seg=64, rings=32)
    ball.parent = root
    if cut:
        cb = box((2, 2, 2), (-1.0, -1.0, 1.0), mat("#fff"), bevel=0)
        mod = ball.modifiers.new("c", "BOOLEAN"); mod.object = cb; mod.operation = "DIFFERENCE"; cb.hide_render = True
        sphere(0.92, (0, 0, 0), mat("#f3e9f7", 0.5, sss=0.2), seg=48, rings=24).parent = root
        core = cone(0.42, 0.15, 1.0, (-0.1, 0, 0.0), mat("#ffd23f", 0.4, sss=0.2, coat=0.4), seg=32)
        core.rotation_euler = (R(30), R(-25), 0)
        core.parent = root
        for k in range(2):
            curve([(-0.2 + k * 0.1, -0.3, -0.25 + 0.5 * t / 5 + 0.05 * math.sin(t * 2 + k)) for t in range(6)], 0.03, mat("#e63946", 0.4)).parent = root
    spk = mat("#7b2cbf", 0.35, sss=0.2, coat=0.4)
    knob = mat("#c77dff", 0.35, sss=0.2, coat=0.5)
    n = 46
    for k in range(n):
        y = 1 - 2 * (k + 0.5) / n
        r = math.sqrt(1 - y * y)
        th = k * math.pi * (3 - math.sqrt(5))
        d = V((r * math.cos(th), y, r * math.sin(th)))
        if cut and d.x < 0 and d.y < 0 and d.z > 0:
            continue
        st = cyl(0.05, 0.28, d * 1.1, spk, seg=10)
        st.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        st.parent = root
        sphere(0.11, d * 1.27, knob, seg=14, rings=8).parent = root
    return root


@asset("hiv_virus", size=(600, 600), samples=40, group=G)
def hiv_virus(ctx):
    kit.studio(scale=1.4)
    hiv(True)
    kit.camera((-2.6, -5.8, 2.4), (0, 0, 0), lens=55)
    ctx.anchor(dict(envelope=(0.9, -0.6, -0.6), spikes=(0.4, -1.0, 1.05), core=(-0.15, -0.3, 0.2), rna=(-0.1, -0.3, -0.1)))
    ctx.still()


@asset("hiv_spin", size=(420, 420), loop=(24, 12), samples=22, group=G)
def hiv_spin(ctx):
    kit.studio(scale=1.4)
    r = hiv(False)
    kit.camera((0, -6.4, 0.6), (0, 0, 0), lens=55)

    def upd(i, p):
        r.rotation_euler = (R(15), 0, p * 2 * math.pi / 7)
    ctx.loop(upd)


# ═══════════════════ health icons ═══════════════════
@asset("syringe_toy", size=(620, 360), samples=40, group=G)
def syringe_toy(ctx):
    kit.studio(scale=1.4)
    root = empty("syr")
    cyl(0.35, 2.2, (0, 0, 0), mat("#e0f4ff", 0.1, coat=0.9, alpha=0.6), rot=(0, R(90), 0), seg=48).parent = root
    cyl(0.31, 1.3, (0.4, 0, 0), mat("#e63946", 0.35, sss=0.3), rot=(0, R(90), 0), seg=48).parent = root
    cyl(0.33, 0.12, (-0.3, 0, 0), mat("#22223b", 0.4), rot=(0, R(90), 0), seg=48).parent = root
    cyl(0.08, 1.2, (-0.95, 0, 0), mat("#c9ced6", 0.3, metal=0.6), rot=(0, R(90), 0), seg=16).parent = root
    cyl(0.4, 0.1, (-1.6, 0, 0), mat("#c9ced6", 0.3, metal=0.6), rot=(0, R(90), 0), seg=32).parent = root
    cyl(0.12, 0.4, (1.25, 0, 0), mat("#c9ced6", 0.3, metal=0.6), rot=(0, R(90), 0), seg=24).parent = root
    cyl(0.018, 1.0, (1.9, 0, 0), mat("#e9edf2", 0.2, metal=0.8), rot=(0, R(90), 0), seg=12).parent = root
    root.rotation_euler = (0, R(-12), 0)
    kit.camera((0, -6.4, 0.6), (0.2, 0, 0), lens=50)
    ctx.still()


@asset("shield_toy", size=(460, 520), samples=40, group=G)
def shield_toy(ctx):
    kit.studio(scale=1.3)
    slab([(0, 1.3), (1.05, 1.0), (1.0, -0.1), (0.55, -0.9), (0, -1.3), (-0.55, -0.9), (-1.0, -0.1), (-1.05, 1.0)], 0.4, mat("#2a9d8f", 0.35, coat=0.6, sss=0.1), 0, 0.12, "shield")
    box((0.22, 0.2, 1.0), (0, -0.3, 0.05), mat("#ffffff", 0.4), bevel=0.06)
    box((1.0, 0.2, 0.22), (0, -0.3, 0.05), mat("#ffffff", 0.4), bevel=0.06)
    kit.camera((0.8, -6.4, 0.6), (0, 0, 0), lens=50)
    ctx.still()


@asset("pills_toy", size=(520, 420), samples=40, group=G)
def pills_toy(ctx):
    kit.studio(scale=1.3)
    for k, (x, z, a, c) in enumerate(((-0.8, 0, 30, "#e63946"), (0.1, 0.25, -20, "#2a6fdb"), (0.85, -0.1, 60, "#ffb703"))):
        p = capsule(0.25, 0.5, (x, 0, z), mat(c, 0.3, coat=0.7), rot=(0, R(a), 0))
        h = capsule(0.252, 0.25, (x, 0, z), mat("#ffffff", 0.3, coat=0.7), rot=(0, R(a), 0))
        h.location = (x + 0.2 * math.sin(R(a)), 0, z + 0.2 * math.cos(R(a)))
    kit.camera((0, -5.8, 1.4), (0, 0, 0), lens=50)
    ctx.still()
