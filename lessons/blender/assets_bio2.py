"""Biology unit 2 (gas exchange & smoking): lungs, breathing chest, airway tree, alveoli, diffusion, cilia, cigarette, emphysema, limewater."""
import math
import random

import bmesh
import bpy

from . import kit, chars
from .assets_lib import asset
from .kit import V, box, capsule, cone, cyl, empty, ico, mat, sphere, torus, curve, tex_mat
from .bioprops import M, blob, rbc, revolve, radial_mat, smooth, arrow3d
from .assets_bio1 import slab, ellipse, rbc_mat

R = math.radians
G = "bio2"
GLOW = lambda: mat("#ffd23f", 0.3, emit="#ffb703", emit_strength=0.5)


def lung(side, m, loc=(0, 0, 0), s=1.0):
    o = blob([dict(co=(0, 0, 0.15), r=1.15, s=(0.72, 0.62, 1.15)), dict(co=(side * 0.12, 0, -0.65), r=0.95, s=(0.95, 0.6, 0.75)),
              dict(co=(-side * 0.32, 0, -0.2), r=0.6, s=(0.5, 0.5, 1.0), neg=True, stiff=1.5)], m, res=0.05, name="lung")
    o.location = loc
    o.scale = (s, s, s)
    return o


def trachea(top=2.25, bot=1.25, r=0.17, rings=True):
    curve([(0, 0, bot), (0, 0, top)], r, M("cart"), name="trachea")
    if rings:
        for k in range(int((top - bot) / 0.16)):
            torus(r + 0.01, 0.035, (0, 0, bot + 0.1 + k * 0.16), mat("#cfdce6", 0.4, sss=0.2), scale=(1, 1, 0.8))
    for sx in (-1, 1):
        curve([(0, 0, bot + 0.05), (sx * 0.25, 0, bot - 0.25), (sx * 0.55, 0, bot - 0.45)], r * 0.75, M("cart"), name="bronchus")


def lungs_pair(m=None, faces=None, beat=1.0):
    root = empty("lungs")
    m = m or M("lung")
    for sx in (-1, 1):
        L = lung(sx, m, (sx * 0.9, 0, -0.1))
        L.scale = (1.3 * beat, 1.3 * beat, 1.3 * beat)
        L.parent = root
        if faces:
            kit.face(L, -0.72, eye_dx=0.17, eye_z=0.25, eye_r=0.11, expr=faces[0], brow=faces[1], scale=1.0, mouth_z=-0.05)
    trachea()
    return root


@asset("lungs_toy", size=(620, 600), samples=40, group=G)
def lungs_toy(ctx):
    kit.studio(scale=1.4)
    lungs_pair(faces=("smile", "up"))
    kit.camera((0, -9.2, 0.6), (0, 0, 0.35), lens=55)
    ctx.anchor(dict(trachea=(0, -0.2, 1.9), lungR=(-0.9, -0.9, 0.0), lungL=(0.9, -0.9, 0.0), bronchi=(0.4, -0.2, 0.9)))
    ctx.still()


@asset("lungs_sick", size=(620, 600), samples=40, group=G)
def lungs_sick(ctx):
    kit.studio(scale=1.4)
    sick = tex_mat("noise", "#5b4a52", "#a88f97", scale=4, detail=6, mid=0.5, contrast=0.2, rough=0.7, sss=0.15, coat=0.05)
    lungs_pair(m=sick, faces=("sad", "worried"))
    kit.camera((0, -9.2, 0.7), (0, 0, 0.45), lens=55)
    ctx.still()


@asset("lungs_breathe", size=(560, 540), loop=(24, 12), samples=26, group=G)
def lungs_breathe(ctx):
    kit.studio(scale=1.4)
    kit.camera((0, -9.2, 0.7), (0, 0, 0.45), lens=55)
    holder = {"o": None}

    def upd(i, p):
        for o in list(bpy.context.scene.objects):
            if o.type in ("MESH", "CURVE", "EMPTY") and o.name != "Cam":
                bpy.data.objects.remove(o, do_unlink=True)
        k = 0.5 - 0.5 * math.cos(2 * math.pi * p)
        holder["o"] = lungs_pair(faces=("happy", "up"), beat=0.94 + 0.12 * k)
    ctx.loop(upd)


# ═══════════════════ breathing chest: ribs, lungs, diaphragm ═══════════════════
def chest(k, arrows=None):
    """k = 0 exhaled .. 1 inhaled."""
    bone = mat("#fbf3e4", 0.5, sss=0.15, coat=0.2)
    for i in range(11):
        cyl(0.17, 0.14, (0, 0.75, -0.25 + i * 0.24), bone, seg=20, bevel=0.02)
    st = cyl(0.11, 1.35, (0, -0.9 - 0.08 * k, 1.05 + 0.12 * k), bone, seg=16, bevel=0.03)
    st.rotation_euler = (R(-8 - 6 * k), 0, 0)
    mus = mat("#c8434f", 0.5, sss=0.2)
    for i in range(7):
        z = 2.0 - i * 0.27
        for sx in (-1, 1):
            pv = empty("rib", (sx * 0.15, 0.72, z))
            pv.rotation_euler = (R(-16 * k), R(sx * -5 * k), 0)
            w = 1.25 + 0.1 * min(i, 4) - 0.06 * max(0, i - 4)
            curve([(0, 0, 0), (sx * w * 0.7, -0.15, -0.12), (sx * w, -0.8, -0.32), (sx * w * 0.75, -1.45, -0.52), (sx * 0.12, -1.62, -0.62)], 0.055, bone).parent = pv
            if i < 6:
                curve([(sx * w * 0.95, -0.75, -0.44), (sx * w * 0.97, -0.8, -0.58)], 0.03, mus).parent = pv
    for sx in (-1, 1):
        L = lung(sx, M("lung"), (sx * 0.62, -0.05, 1.12))
        L.scale = (0.78 + 0.06 * k, 0.9 + 0.08 * k, 0.88 + 0.1 * k)
    curve([(0, -0.05, 1.75), (0, -0.05, 2.75)], 0.12, M("cart"))
    dz = -0.22 * k
    dome = sphere(1.0, (0, -0.1, 0.02 + dz), mat("#b5323e", 0.5, sss=0.25, coat=0.2), scale=(1.55, 1.05, 0.55 - 0.2 * k), seg=64, rings=32)
    cutb = box((5, 5, 3), (0, 0, -1.5 + dz + 0.02), mat("#fff"), bevel=0)
    mod = dome.modifiers.new("c", "BOOLEAN"); mod.object = cutb; mod.operation = "DIFFERENCE"; cutb.hide_render = True
    if arrows:
        g = GLOW()
        if arrows == "in":
            arrow3d((0, -1.2, -0.05), (0, -1.2, -0.65), g, r=0.06, head=0.22)
            for sx in (-1, 1):
                arrow3d((sx * 1.75, -0.9, 0.9), (sx * 1.95, -1.2, 1.45), g, r=0.05, head=0.2)
            arrow3d((0, -0.3, 3.5), (0, -0.3, 2.85), mat("#4cc9f0", 0.3, emit="#4cc9f0", emit_strength=0.5), r=0.07, head=0.24)
        else:
            arrow3d((0, -1.2, -0.5), (0, -1.2, 0.1), g, r=0.06, head=0.22)
            for sx in (-1, 1):
                arrow3d((sx * 1.95, -1.2, 1.45), (sx * 1.75, -0.9, 0.9), g, r=0.05, head=0.2)
            arrow3d((0, -0.3, 2.85), (0, -0.3, 3.5), mat("#c9ced6", 0.3, emit="#9aa3ad", emit_strength=0.4), r=0.07, head=0.24)


def _chest_cam():
    kit.camera((2.2, -9.0, 1.9), (0, 0, 1.05), lens=50)


def _chest_still(k, arrows):
    def fn(ctx):
        kit.studio(scale=1.8, key=800, fill=260, rim=240)
        chest(k, arrows)
        _chest_cam()
        ctx.anchor(dict(diaphragm=(0, -1.0, 0.25 - 0.22 * k), ribs=(1.35, -0.9, 1.4), intercostal=(1.45, -0.9, 1.0), lungs=(-0.62, -0.7, 1.1), trachea=(0, -0.2, 2.5), sternum=(0, -1.0, 1.4)))
        ctx.still()
    return fn


asset("chest_in", size=(640, 680), samples=40, group=G)(_chest_still(1.0, "in"))
asset("chest_out", size=(640, 680), samples=40, group=G)(_chest_still(0.0, "out"))


@asset("chest_breathe", size=(560, 600), loop=(24, 8), samples=24, group=G)
def chest_breathe(ctx):
    kit.studio(scale=1.8, key=800, fill=260, rim=240)
    _chest_cam()

    def upd(i, p):
        for o in list(bpy.context.scene.objects):
            if o.type in ("MESH", "CURVE", "EMPTY") and o.name != "Cam":
                bpy.data.objects.remove(o, do_unlink=True)
        chest(0.5 - 0.5 * math.cos(2 * math.pi * p))
    ctx.loop(upd)


# ═══════════════════ airway tree ═══════════════════
@asset("airway_tree", size=(760, 820), samples=40, group=G)
def airway_tree(ctx):
    kit.studio(scale=2.2, key=900, fill=300, rim=200, amb=0.95)
    lungbg = mat("#ff9fb3", 0.6, sss=0.2)
    for sx in (-1, 1):
        slab([(sx * 0.35, 1.25), (sx * 1.2, 1.15), (sx * 1.75, 0.2), (sx * 1.8, -1.2), (sx * 1.3, -1.75), (sx * 0.5, -1.55), (sx * 0.3, -0.5)], 0.3, lungbg, 0.45, 0.08, "lungbg")
    cart = M("cart")
    # larynx + epiglottis
    box((0.62, 0.5, 0.55), (0, 0, 2.55), mat("#c9879a", 0.5, sss=0.2), bevel=0.15)
    f = cone(0.22, 0.05, 0.42, (0.0, -0.05, 3.0), mat("#e76f8a", 0.5, sss=0.2), scale=(1, 0.35, 1))
    f.rotation_euler = (R(-25), 0, 0)
    curve([(0, 0, 2.3), (0, 0, 0.95)], 0.2, cart, name="trachea")
    for k in range(8):
        torus(0.21, 0.04, (0, 0, 1.05 + k * 0.16), mat("#cdd9e3", 0.4, sss=0.2), scale=(1, 1, 0.8))
    alv = M("lung")
    rr = random.Random(7)

    def grape(c):
        for _ in range(7):
            sphere(0.11, (c[0] + rr.uniform(-0.14, 0.14), -0.05, c[2] + rr.uniform(-0.14, 0.14)), mat("#ff8fa6", 0.5, sss=0.35), seg=16, rings=8)

    for sx in (-1, 1):
        b0 = (sx * 0.62, 0, 0.45)
        curve([(0, 0, 0.98), (sx * 0.3, 0, 0.75), b0], 0.14, cart)
        for a in (-1, 1):
            b1 = (b0[0] + sx * 0.45, 0, b0[2] + a * 0.55)
            curve([b0, b1], 0.08, mat("#f4a7b9", 0.5, sss=0.2))
            for c in (-1, 1):
                b2 = (b1[0] + sx * 0.35 + c * 0.12, 0, b1[2] + c * 0.38 - 0.1)
                curve([b1, b2], 0.045, mat("#f4a7b9", 0.5, sss=0.2))
                grape(b2)
    kit.camera((0, -20, 0.75), (0, 0, 0.75), ortho=5.5)
    ctx.anchor(dict(epiglottis=(0, -0.3, 3.05), larynx=(0.0, -0.4, 2.55), trachea=(0, -0.3, 1.5), bronchus=(0.45, -0.2, 0.6), bronchiole=(1.25, -0.2, 0.0),
                    alveoli=(1.4, -0.2, -0.45), lung=(-1.4, -0.2, -0.9)))
    ctx.still()


# ═══════════════════ alveoli cluster with capillaries ═══════════════════
@asset("alveoli_cluster", size=(640, 640), samples=40, group=G)
def alveoli_cluster(ctx):
    kit.studio(scale=1.5)
    curve([(0, 0.2, 2.2), (0, 0.1, 1.2)], 0.22, mat("#f4a7b9", 0.5, sss=0.2))
    rr = random.Random(2)
    al = mat("#ff9cb0", 0.45, sss=0.4, coat=0.3)
    cs = []
    for k in range(17):
        th, ph = rr.uniform(0, 2 * math.pi), rr.uniform(0.2, 2.6)
        c = (0.75 * math.sin(ph) * math.cos(th), 0.6 * math.sin(ph) * math.sin(th), 0.55 - 0.75 * math.cos(ph))
        cs.append(c)
        sphere(0.38, c, al, seg=32, rings=16)
    red, blue = M("red"), M("blue")
    for k in range(9):
        a = k * 0.7
        pts = [(1.15 * math.cos(a + t * 0.5), -0.65 + 0.1 * t, 0.9 - t * 0.38) for t in range(5)]
        curve(pts, 0.035, red if k % 2 else blue)
    curve([(-2.0, -0.2, -0.3), (-1.35, -0.4, 0.0), (-0.9, -0.55, 0.2)], 0.09, blue)
    curve([(0.9, -0.55, -0.2), (1.4, -0.4, -0.45), (2.0, -0.2, -0.6)], 0.09, red)
    kit.camera((0, -6.8, 0.6), (0, 0, 0.4), lens=55)
    ctx.anchor(dict(bronchiole=(0, 0.1, 1.6), alveolus=(cs[0][0], -0.6, cs[0][2]), cap_in=(-1.6, -0.3, -0.2), cap_out=(1.6, -0.3, -0.5)))
    ctx.still()


# ═══════════════════ diffusion across alveolus + capillary ═══════════════════
def half_shell(r_out, r_in, ang=math.pi, m=None, name="shell"):
    prof = [(r_out * math.sin(t), r_out * math.cos(t)) for t in [i * math.pi / 2 / 16 for i in range(17)]]
    prof += [(r_in * math.sin(t), r_in * math.cos(t)) for t in [i * math.pi / 2 / 16 for i in range(16, -1, -1)]]
    prof.append(prof[0])
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=ang, steps=48, use_duplicate=False)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    return kit._fin(o, m)


def diffuse_scene(p):
    shell = half_shell(1.5, 1.4, math.pi, mat("#ff9cb0", 0.45, sss=0.35, coat=0.3), "alveolus")
    shell.rotation_euler = (0, 0, 0)
    cap = revolve([(0.34, -2.1), (0.44, -2.1), (0.44, 2.1), (0.34, 2.1), (0.34, -2.1)], mat("#f7b6c6", 0.45, sss=0.25), 64, "cap")
    cap.rotation_euler = (0, R(90), 0)
    cap.location = (0, 0, -0.5)
    cutb = box((5, 2, 2), (0, -1.0, -0.5), mat("#fff"), bevel=0)
    mod = cap.modifiers.new("c", "BOOLEAN"); mod.object = cutb; mod.operation = "DIFFERENCE"; cutb.hide_render = True
    for k in range(4):
        x = -2.1 + ((k * 1.05 + p * 1.05 * 4) % 4.2)
        rbc(0.26, rbc_mat(), (x, -0.05, -0.5), (R(80), R(20 * k), 0), segs=32)
    o2 = mat("#ff3b3b", 0.3, emit="#ff3b3b", emit_strength=0.4)
    co2 = mat("#8d99ae", 0.4)
    rr = random.Random(9)
    for k in range(10):
        ph = (k / 10 + p) % 1
        sx = rr.uniform(-1.0, 1.0)
        a = (sx, -0.3, 1.0 + rr.uniform(-0.2, 0.25))
        b = (sx * 0.7 + 0.4, -0.3, -0.5)
        pos = [a[i] + (b[i] - a[i]) * ph for i in range(3)]
        sphere(0.08, pos, o2, seg=12, rings=8)
    for k in range(8):
        ph = (k / 8 + p + 0.05) % 1
        sx = rr.uniform(-1.0, 1.0)
        a = (sx * 0.7 - 0.3, -0.3, -0.5)
        b = (sx, -0.3, 1.0 + rr.uniform(-0.2, 0.25))
        pos = [a[i] + (b[i] - a[i]) * ph for i in range(3)]
        sphere(0.09, pos, co2, seg=12, rings=8)


@asset("alveolus_diffuse", size=(700, 600), loop=(24, 8), samples=24, group=G)
def alveolus_diffuse(ctx):
    kit.studio(scale=1.6)
    kit.camera((0, -7.4, 0.9), (0, 0, 0.25), lens=52)

    def upd(i, p):
        for o in list(bpy.context.scene.objects):
            if o.type in ("MESH", "CURVE", "EMPTY") and o.name != "Cam":
                bpy.data.objects.remove(o, do_unlink=True)
        diffuse_scene(p)
    ctx.loop(upd)
    ctx.anchor(dict(air=(0.0, 0, 1.0), wall=(-1.45, -0.2, 0.4), capillary=(1.7, -0.3, -0.5), rbc=(-1.2, -0.3, -0.5)))
    ctx._anchors()


@asset("alveolus_still", size=(700, 600), samples=40, group=G)
def alveolus_still(ctx):
    kit.studio(scale=1.6)
    diffuse_scene(0.3)
    kit.camera((0, -7.4, 0.9), (0, 0, 0.25), lens=52)
    ctx.anchor(dict(air=(0.0, 0, 1.0), wall=(-1.45, -0.2, 0.4), capillary=(1.7, -0.3, -0.5), rbc=(-1.2, -0.3, -0.5)))
    ctx.still()


# ═══════════════════ cilia & goblet cells ═══════════════════
def cilia_scene(p, smoker=False):
    cellm = mat("#f8d5df", 0.5, sss=0.3)
    nuc = M("nucleus")
    for i in range(6):
        x = -2.5 + i * 1.0
        box((0.92, 0.9, 1.2), (x, 0, 0), cellm, bevel=0.12)
        sphere(0.2, (x, -0.42, -0.1), nuc, scale=(1, 0.5, 1.3), seg=16, rings=8)
        if i == 1:
            cup = sphere(0.36, (x, -0.2, 0.42), mat("#e8f6c8", 0.4, sss=0.3), scale=(1, 0.9, 1.1), seg=24, rings=12)
            continue
        if smoker and i in (2, 4, 5):
            continue
        n = 3 if smoker else 7
        for c in range(n):
            cx = x - 0.36 + c * (0.72 / max(1, n - 1))
            ph = 2 * math.pi * (p - (cx + 3) * 0.12)
            ang = 28 * math.sin(ph)
            pv = empty("cil", (cx, -0.1, 0.6))
            pv.rotation_euler = (0, R(ang), 0)
            capsule(0.03, 0.42, (0, 0, 0.24), mat("#f2c6d2", 0.5, sss=0.2)).parent = pv
    muc = mat("#d9ef9a", 0.25, sss=0.35, coat=0.6)
    if smoker:
        box((5.8, 0.8, 0.5), (0, 0, 1.25), muc, bevel=0.2)
    else:
        box((5.8, 0.8, 0.28), (0, 0, 1.2), muc, bevel=0.12)
    rr = random.Random(3)
    for k in range(8):
        x = -2.8 + ((k * 0.72 + (0 if smoker else p * 0.72 * 8 / 8)) % 5.6)
        sphere(0.06, (x, -0.42, 1.25 + rr.uniform(-0.05, 0.05)), mat("#4b3a2a", 0.6), seg=10, rings=6)


@asset("cilia_wave", size=(900, 420), loop=(24, 12), samples=24, group=G)
def cilia_wave(ctx):
    kit.studio(scale=2.0)
    kit.camera((0, -9.0, 1.2), (0, 0, 0.5), lens=50)

    def upd(i, p):
        for o in list(bpy.context.scene.objects):
            if o.type in ("MESH", "CURVE", "EMPTY") and o.name != "Cam":
                bpy.data.objects.remove(o, do_unlink=True)
        cilia_scene(p)
        arrow3d((-1.0, -0.6, 1.75), (1.2, -0.6, 1.75), GLOW(), r=0.05, head=0.25)
    ctx.loop(upd)
    ctx.anchor(dict(goblet=(-1.5, -0.4, 0.4), cilia=(0.5, -0.3, 0.85), mucus=(-0.2, -0.4, 1.25), dust=(1.8, -0.45, 1.25)))
    ctx._anchors()


@asset("cilia_smoker", size=(900, 420), samples=40, group=G)
def cilia_smoker(ctx):
    kit.studio(scale=2.0)
    kit.camera((0, -9.0, 1.2), (0, 0, 0.5), lens=50)
    cilia_scene(0.0, smoker=True)
    arrow3d((1.0, -0.6, 1.85), (-1.2, -0.6, 1.85), mat("#ff4d4d", 0.3, emit="#ff4d4d", emit_strength=0.4), r=0.05, head=0.25)
    ctx.still()


# ═══════════════════ cigarette villain ═══════════════════
@asset("cigarette_toy", size=(640, 560), samples=40, group=G)
def cigarette_toy(ctx):
    kit.studio(scale=1.4)
    root = empty("cig")
    paper = mat("#f7f5ef", 0.6, sss=0.1)
    c = cyl(0.42, 3.0, (0.3, 0, 0), paper, rot=(0, R(90), 0), seg=48, bevel=0.03)
    c.parent = root
    cyl(0.43, 0.9, (-1.65, 0, 0), mat("#e9a23b", 0.6, sss=0.1), rot=(0, R(90), 0), seg=48, bevel=0.03).parent = root
    cyl(0.4, 0.12, (1.84, 0, 0), mat("#ff5a1f", 0.4, emit="#ff7b00", emit_strength=4), rot=(0, R(90), 0), seg=48).parent = root
    cyl(0.41, 0.1, (1.74, 0, 0), mat("#555555", 0.8), rot=(0, R(90), 0), seg=48).parent = root
    kit.face(root, -0.41, eye_dx=0.22, eye_z=0.05, eye_r=0.11, expr="grin", brow="angry", scale=0.9, mouth_z=-0.15)
    for o in root.children:
        if o.location.y < -0.3:
            o.location.x += 0.4
    root.rotation_euler = (0, R(-14), 0)
    smoke = mat("#9aa3ad", 0.9, sss=0.1, coat=0)
    for k, (x, z, r) in enumerate(((2.05, 0.8, 0.22), (2.2, 1.25, 0.3), (2.0, 1.75, 0.38), (2.3, 2.2, 0.45))):
        sphere(r, (x, 0.2, z), smoke, seg=24, rings=12)
    kit.camera((0, -8.6, 0.9), (0.3, 0, 0.7), lens=50)
    ctx.still()


# ═══════════════════ emphysema comparison ═══════════════════
@asset("emphysema_pair", size=(1000, 520), samples=40, group=G)
def emphysema_pair(ctx):
    kit.studio(scale=2.0)
    al = mat("#ff9cb0", 0.45, sss=0.4, coat=0.3)
    bad = mat("#c98a96", 0.6, sss=0.3, coat=0.1)
    rr = random.Random(5)
    for k in range(34):
        th, ph = rr.uniform(0, 2 * math.pi), rr.uniform(0.15, 2.9)
        sphere(0.3, (-2.0 + 0.85 * math.sin(ph) * math.cos(th), 0.7 * math.sin(ph) * math.sin(th), 0.8 * math.cos(ph)), al, seg=24, rings=12)
    for (x, z, r) in ((1.55, 0.35, 0.62), (2.45, 0.3, 0.55), (1.95, -0.45, 0.6), (2.15, 0.95, 0.4)):
        sphere(r, (x, 0, z), bad, seg=40, rings=20)
    for x in (-2.0, 2.0):
        curve([(x, 0.2, 2.0), (x, 0.1, 1.05)], 0.16, mat("#f4a7b9", 0.5, sss=0.2))
    kit.camera((0, -8.4, 0.6), (0, 0, 0.25), lens=50)
    ctx.anchor(dict(healthy=(-2.0, -0.8, -0.9), damaged=(2.0, -0.8, -0.95)))
    ctx.still()


# ═══════════════════ limewater test ═══════════════════
@asset("limewater_pair", size=(720, 620), samples=40, group=G)
def limewater_pair(ctx):
    kit.studio(scale=1.6)
    for x, liq, lab in ((-1.1, mat("#cfe9ff", 0.1, sss=0.1, coat=0.8, alpha=0.75), "A"), (1.1, mat("#f4f4f4", 0.6, sss=0.3), "B")):
        revolve([(0.0, -1.5), (0.3, -1.45), (0.48, -1.2), (0.5, -0.8), (0.5, 1.3), (0.0, 1.3)], M("glass"), name="tube", loc=(x, 0, 0))
        cyl(0.47, 1.6, (x, 0, -0.55), liq, seg=48)
        sphere(0.46, (x, 0, -1.25), liq, scale=(1, 1, 0.55))
        cyl(0.52, 0.35, (x, 0, 1.35), mat("#e63946", 0.5), seg=48, bevel=0.04)
        curve([(x - 0.12, 0, 1.6), (x - 0.12, 0, -1.0)], 0.04, M("glass"))
        curve([(x + 0.15, 0, 1.6), (x + 0.15, 0, 0.6)], 0.04, M("glass"))
        for k in range(5):
            sphere(0.06 + 0.015 * k, (x - 0.12 + 0.05 * math.sin(k), -0.05, -0.9 + k * 0.28), mat("#ffffff", 0.1, coat=0.9, alpha=0.7), seg=12, rings=8)
    curve([(-1.23, 0, 1.6), (-1.2, 0, 2.2), (0, 0, 2.6), (0, -0.2, 3.0)], 0.07, mat("#f4a261", 0.5))
    curve([(1.25, 0, 1.6), (1.2, 0, 2.2), (0.05, 0, 2.6)], 0.07, mat("#f4a261", 0.5))
    cyl(0.12, 0.4, (0, -0.25, 3.15), mat("#2a9d8f", 0.4), seg=24)
    kit.camera((0, -8.6, 0.8), (0, 0, 0.55), lens=50)
    ctx.anchor(dict(A=(-1.1, -0.6, -0.5), B=(1.1, -0.6, -0.5), mouth=(0, -0.3, 3.2)))
    ctx.still()
