"""Physics cast (Zarra) + units 1-3: static electricity, circuits, electrical safety."""
import math
import random

import bpy

from . import kit
from .assets_lib import asset, register_many
from .kit import V, box, capsule, cone, cyl, empty, ico, mat, sphere, torus, curve, stripes_mat, tex_mat
from .bioprops import blob, revolve, smooth, arrow3d
from .physprops import MP, plus, minus, text3d, charge_ball, zarra, ground, house, cloud, bolt, cr

R = math.radians
G = "phy1"


# ═══════════════════ cast ═══════════════════
def _z(pose, expr, brow):
    def fn(ctx):
        kit.studio(scale=1.4)
        r = zarra(expr=expr, pose=pose, brow=brow, orbit=0.1)
        kit.camera((0, -8.6, 0.45), (0, 0, 0.1), lens=60)
        ctx.still()
    return fn


ZP = [("idle", "smile"), ("wave", "open"), ("present", "open"), ("point", "grin"), ("cheer", "grin"), ("think", "smile"), ("surprise", "oh"),
      ("shrug", "sad"), ("explain", "open"), ("hold", "smile"), ("idle", "happy"), ("point", "open"), ("present", "smile"), ("wave", "grin")]
register_many([dict(name=f"zar_{p}_{e}", fn=_z(p, e, "worried" if e == "sad" else "up"), size=(520, 560), loop=None, bg=False, samples=40, group="phycast") for p, e in ZP])


@asset("zar_spin", size=(440, 460), loop=(24, 12), samples=22, group="phycast")
def zar_spin(ctx):
    kit.studio(scale=1.4)
    kit.camera((0, -8.6, 0.45), (0, 0, 0.1), lens=60)

    def upd(i, p):
        for o in list(bpy.context.scene.objects):
            if o.type in ("MESH", "CURVE", "EMPTY") and o.name != "Cam":
                bpy.data.objects.remove(o, do_unlink=True)
        zarra(expr="happy", pose="wave", orbit=p)
    ctx.loop(upd)


# ═══════════════════ unit 1: static electricity ═══════════════════
@asset("rod_cloth", size=(700, 520), samples=40, group=G)
def rod_cloth(ctx):
    kit.studio(scale=1.6)
    rod = cyl(0.16, 3.4, (0.1, 0, 0.3), mat("#b388eb", 0.15, sss=0.2, coat=0.8, alpha=0.95), rot=(0, R(80), 0), seg=32, bevel=0.03)
    cloth = blob([dict(co=(-0.9, 0, -0.35), r=0.75, s=(1.1, 0.5, 0.7)), dict(co=(-0.4, 0, -0.1), r=0.6, s=(1.0, 0.5, 0.6))], mat("#e9c46a", 0.9, sss=0.1, coat=0), name="cloth")
    for k in range(5):
        minus((0.5 + k * 0.32, -0.25, 0.33 + 0.05 * k), 0.16)
    for k in range(4):
        plus((-1.25 + k * 0.28, -0.7, -0.2 + 0.08 * (k % 2)), 0.16)
    kit.camera((0, -6.8, 1.2), (0, 0, 0.0), lens=50)
    ctx.anchor(dict(rod=(1.3, -0.2, 0.45), cloth=(-0.9, -0.5, -0.4)))
    ctx.still()


@asset("rod_stand", size=(760, 620), samples=40, group=G)
def rod_stand(ctx):
    kit.studio(scale=1.8)
    wood = MP("wood")
    box((1.2, 0.8, 0.12), (-0.8, 0, -1.6), wood, bevel=0.03)
    cyl(0.06, 3.0, (-1.2, 0, -0.1), wood, seg=16)
    cyl(0.05, 1.3, (-0.6, 0, 1.35), wood, rot=(0, R(90), 0), seg=16)
    curve([(-0.2, 0, 1.35), (-0.2, 0, 0.55)], 0.01, mat("#ffffff", 0.5))
    curve([(-0.2, 0, 0.55), (-0.85, 0, 0.5), (0.45, 0, 0.6)], 0.012, mat("#ffffff", 0.5))
    cyl(0.12, 2.0, (-0.2, 0, 0.55), mat("#b388eb", 0.15, sss=0.2, coat=0.8), rot=(0, R(90), 0), seg=32, bevel=0.02)
    for k in range(4):
        minus((-0.95 + k * 0.42, -0.18, 0.55), 0.13)
    cyl(0.12, 2.0, (1.9, -0.2, 0.2), mat("#b388eb", 0.15, sss=0.2, coat=0.8), rot=(0, R(70), R(-20)), seg=32, bevel=0.02)
    for k in range(3):
        minus((1.45 + k * 0.38, -0.45, 0.04 + k * 0.13), 0.13)
    kit.camera((0.2, -7.6, 0.6), (0.3, 0, 0.1), lens=45)
    ctx.anchor(dict(hanging=(0.6, -0.1, 0.55), held=(1.9, -0.3, 0.2), stand=(-1.2, -0.1, -0.5)))
    ctx.still()


@asset("balloon_wall", size=(700, 620), samples=40, group=G)
def balloon_wall(ctx):
    kit.studio(scale=1.6)
    box((0.4, 0.2, 4.0), (-1.4, 0, 0.3), mat("#f4e1c1", 0.8, sss=0.05), bevel=0.02)
    for k in range(6):
        z = -1.2 + k * 0.55
        plus((-1.18, -0.12, z), 0.14)
        minus((-1.55, -0.12, z + 0.25), 0.14)
    revolve(cr([(0.0, 1.0), (0.55, 0.85), (0.8, 0.3), (0.7, -0.4), (0.3, -0.95), (0.08, -1.05), (0.0, -1.05)]), mat("#e63946", 0.2, sss=0.3, coat=0.8), name="balloon", loc=(-0.38, 0, 0.5))
    curve([(-0.38, 0, -0.55), (-0.3, 0, -1.2), (-0.45, 0, -1.8)], 0.012, mat("#ffffff", 0.5))
    for (x, z) in ((-0.38, 1.0), (-0.1, 0.6), (-0.38, 0.2), (-0.15, -0.15)):
        minus((x, -0.82, z), 0.15, mat("#ffffff", 0.3))
    kit.camera((0.6, -7.0, 0.5), (-0.5, 0, 0.3), lens=50)
    ctx.anchor(dict(balloon=(-0.2, -0.8, 0.5), wall=(-1.3, -0.2, -1.0), surface=(-1.18, -0.2, 1.0)))
    ctx.still()


@asset("lightning_rod", size=(680, 760), samples=40, group=G)
def lightning_rod(ctx):
    kit.studio(scale=2.4, key=1000, fill=320, rim=260)
    ground(10, MP("grass"))
    tower = empty("tower")
    box((1.4, 1.2, 3.2), (0, 0, 1.6), mat("#e9d8a6", 0.7, sss=0.05), bevel=0.05)
    for z in (0.8, 1.6, 2.4):
        for x in (-0.35, 0.35):
            box((0.3, 0.05, 0.4), (x, -0.61, z), mat("#9ad1ff", 0.1, emit="#cfe9ff", emit_strength=0.4), bevel=0.02)
    cone(0.9, 0.0, 0.8, (0, 0, 3.6), mat("#d1495b", 0.5), seg=4, rot=(0, 0, R(45)))
    cu = MP("copper")
    cyl(0.04, 1.2, (0, 0, 4.5), cu, seg=12)
    cone(0.08, 0, 0.25, (0, 0, 5.2), cu, seg=12)
    curve([(0.05, -0.05, 4.0), (0.6, -0.62, 3.2), (0.72, -0.62, 1.5), (0.72, -0.62, 0.05), (1.4, -0.6, -0.05)], 0.035, cu)
    cyl(0.06, 0.8, (1.4, -0.6, -0.4), cu, seg=12)
    cloud((0.2, 0, 7.2), 1.6, dark=True)
    bolt([(0.6, -0.3, 6.6), (0.35, -0.3, 6.1), (0.6, -0.3, 5.9), (0.08, -0.3, 5.35)])
    kit.camera((0, -12.5, 3.4), (0, 0, 3.4), lens=45)
    ctx.anchor(dict(tip=(0, -0.2, 5.25), wire=(0.72, -0.7, 1.8), earth=(1.4, -0.7, -0.2), cloud=(0.2, -1.0, 7.2), bolt=(0.45, -0.4, 6.0)))
    ctx.still()


@asset("cable_cut", size=(820, 480), samples=40, group=G)
def cable_cut(ctx):
    kit.studio(scale=1.6)
    cyl(0.62, 3.0, (-0.9, 0, 0), mat("#f4f4f4", 0.5, coat=0.3), rot=(0, R(90), 0), seg=48)
    for k, (dz, c) in enumerate(((0.22, "#8b5a2b"), (-0.22, "#2a6fdb"), (0.0, "#43aa8b"))):
        dy = 0.0 if k < 2 else 0.25
        cyl(0.2, 4.0, (-0.4, dy, dz), mat(c, 0.4, coat=0.3), rot=(0, R(90), 0), seg=32)
        for j in range(7):
            a = j * 2 * math.pi / 7
            cyl(0.035, 0.8, (1.9, dy + 0.09 * math.cos(a), dz + 0.09 * math.sin(a)), MP("copper"), rot=(0, R(90), 0), seg=8)
    kit.camera((1.4, -6.4, 1.8), (0.4, 0, 0), lens=50)
    ctx.anchor(dict(copper=(2.2, -0.2, 0.2), insulation=(1.0, -0.3, 0.3), sheath=(-1.4, -0.6, 0.3)))
    ctx.still()


@asset("pylon_insulators", size=(620, 760), samples=40, group=G)
def pylon_insulators(ctx):
    kit.studio(scale=2.2)
    st = mat("#8d99ae", 0.4, metal=0.6)
    for (x, y) in ((-0.6, -0.6), (0.6, -0.6), (-0.6, 0.6), (0.6, 0.6)):
        curve([(x * 1.6, y * 1.6, -3.0), (x * 0.6, y * 0.6, 1.5), (x * 0.4, y * 0.4, 3.2)], 0.06, st)
    for z in (-1.8, -0.6, 0.6, 1.8):
        k = 1.4 - (z + 1.8) * 0.18
        for a, b in (((-k, -k), (k, -k)), ((-k, -k), (k, k * 0.0 - k + 0.01))):
            curve([(a[0] * 0.8, -k * 0.8, z), (b[0] * 0.8, -k * 0.8, z + 0.6)], 0.03, st)
    box((4.0, 0.3, 0.25), (0, 0, 2.0), st, bevel=0.03)
    cer = mat("#f1f1f1", 0.25, coat=0.8, sss=0.1)
    for x in (-1.8, 1.8):
        for k in range(6):
            cyl(0.22, 0.07, (x, 0, 1.75 - k * 0.14), cer, seg=32, bevel=0.02)
        curve([(x - 2.5, 0, 0.9), (x, 0, 0.95), (x + 2.5, 0, 0.9)], 0.04, mat("#4a4e69", 0.4, metal=0.5))
    kit.camera((0, -10.5, 0.8), (0, 0, 0.6), lens=45)
    ctx.anchor(dict(insulator=(1.8, -0.3, 1.4), tower=(0.3, -0.6, -0.5), wire=(2.8, -0.1, 0.9)))
    ctx.still()


@asset("charged_sphere", size=(520, 640), samples=40, group=G)
def charged_sphere(ctx):
    kit.studio(scale=1.4)
    sphere(0.9, (0, 0, 1.2), MP("steel"), seg=64, rings=32)
    cyl(0.12, 1.6, (0, 0, -0.3), mat("#e9c46a", 0.3, coat=0.6, sss=0.2), seg=24)
    cyl(0.7, 0.15, (0, 0, -1.15), MP("wood"), seg=48, bevel=0.03)
    for (x, z) in ((-0.45, 1.7), (0.45, 1.7), (-0.75, 1.15), (0.75, 1.15), (-0.45, 0.6), (0.45, 0.6), (0, 2.05)):
        minus((x, -0.85 + abs(x) * 0.35, z), 0.17)
    kit.camera((0, -6.4, 0.7), (0, 0, 0.45), lens=55)
    ctx.anchor(dict(sphere=(0.6, -0.6, 1.5), stand=(0, -0.2, -0.3)))
    ctx.still()


def atom(loc=(0, 0, 0), s=1.0, electrons=3, orbit=0.0):
    root = empty("atom", loc)
    rr = random.Random(3)
    for k in range(10):
        p = (rr.uniform(-0.18, 0.18) * s, rr.uniform(-0.18, 0.18) * s, rr.uniform(-0.18, 0.18) * s)
        sphere(0.13 * s, p, MP("red") if k % 2 else MP("grey"), seg=20, rings=10).parent = root
    rm = mat("#9be7ff", 0.2, emit="#5ad1ff", emit_strength=0.5)
    for k in range(electrons):
        pv = empty("orb", (0, 0, 0), root, (R(70), R(-35 + k * 60), R(k * 30)))
        torus(1.1 * s, 0.015 * s, (0, 0, 0), rm).parent = pv
        a = orbit * 2 * math.pi + k * 2.0
        sphere(0.09 * s, (1.1 * s * math.cos(a), 1.1 * s * math.sin(a), 0), MP("blue"), seg=16, rings=8).parent = pv
    return root


@asset("atom_model", size=(560, 560), samples=40, group=G)
def atom_model(ctx):
    kit.studio(scale=1.3)
    atom(s=1.3)
    kit.camera((0, -6.0, 0.6), (0, 0, 0), lens=55)
    ctx.anchor(dict(nucleus=(0, -0.3, 0), electron=(1.2, -0.4, 0.35)))
    ctx.still()


@asset("atom_spin", size=(440, 440), loop=(24, 12), samples=22, group=G)
def atom_spin(ctx):
    kit.studio(scale=1.3)
    kit.camera((0, -6.0, 0.6), (0, 0, 0), lens=55)

    def upd(i, p):
        for o in list(bpy.context.scene.objects):
            if o.type in ("MESH", "CURVE", "EMPTY") and o.name != "Cam":
                bpy.data.objects.remove(o, do_unlink=True)
        atom(s=1.3, orbit=p)
    ctx.loop(upd)


# ═══════════════════ unit 2: circuit components ═══════════════════
@asset("battery_cell", size=(480, 560), samples=40, group=G)
def battery_cell(ctx):
    kit.studio(scale=1.3)
    cyl(0.6, 2.4, (0, 0, 0), mat("#222b45", 0.35, coat=0.6), seg=48, bevel=0.04)
    cyl(0.61, 0.9, (0, 0, 0.75), mat("#ff9f1c", 0.3, coat=0.6), seg=48)
    cyl(0.22, 0.2, (0, 0, 1.3), MP("steel"), seg=32, bevel=0.03)
    cyl(0.5, 0.06, (0, 0, -1.22), MP("steel"), seg=32)
    plus((0, -0.62, 0.85), 0.3, mat("#ffffff", 0.3))
    minus((0, -0.62, -0.7), 0.3, mat("#ffffff", 0.3))
    kit.camera((0, -6.2, 0.6), (0, 0, 0.05), lens=55)
    ctx.anchor(dict(pos=(0, -0.3, 1.35), neg=(0, -0.3, -1.25)))
    ctx.still()


def bulb(loc=(0, 0, 0), on=True, s=1.0):
    root = empty("bulb", loc)
    gl = mat("#ffe27a", 0.05, emit="#ffc533", emit_strength=1.4, coat=0.8) if on else mat("#eef3f7", 0.05, alpha=0.45, coat=0.9, sss=0)
    revolve(cr([(0.0, 1.05), (0.45, 0.95), (0.7, 0.55), (0.65, 0.05), (0.38, -0.3), (0.32, -0.55), (0.0, -0.55)]), gl, name="glass").parent = root
    fm = mat("#ffffff", 0.3, emit="#fff1b0", emit_strength=8, sss=0) if on else mat("#5c4b3a", 0.5, metal=0.5, sss=0)
    for x in (-0.12, 0.12):
        cyl(0.012, 0.75, (x, 0, -0.1), MP("steel"), seg=8).parent = root
    curve([(-0.12, 0, 0.28), (-0.06, 0, 0.36), (0, 0, 0.28), (0.06, 0, 0.36), (0.12, 0, 0.28)], 0.02, fm).parent = root
    cyl(0.33, 0.5, (0, 0, -0.75), MP("steel"), seg=32, bevel=0.02).parent = root
    for k in range(3):
        torus(0.335, 0.03, (0, 0, -0.62 - k * 0.12), MP("steel")).parent = root
    cyl(0.18, 0.12, (0, 0, -1.05), MP("dark"), seg=24).parent = root
    root.scale = (s, s, s)
    return root


@asset("bulb_on", size=(420, 560), samples=40, group=G)
def bulb_on(ctx):
    kit.studio(scale=1.2)
    bulb()
    kit.camera((0, -5.6, 0.2), (0, 0, 0.1), lens=55)
    ctx.still()


@asset("bulb_off", size=(420, 560), samples=40, group=G)
def bulb_off(ctx):
    kit.studio(scale=1.2)
    bulb(on=False)
    kit.camera((0, -5.6, 0.2), (0, 0, 0.1), lens=55)
    ctx.still()


@asset("resistor_3d", size=(640, 360), samples=40, group=G)
def resistor_3d(ctx):
    kit.studio(scale=1.3)
    body = blob([dict(co=(-0.55, 0, 0), r=0.55, s=(1, 0.8, 0.8)), dict(co=(0.55, 0, 0), r=0.55, s=(1, 0.8, 0.8)), dict(co=(0, 0, 0), r=0.5, s=(1.6, 0.7, 0.7))], mat("#e8d5a3", 0.5, sss=0.1), name="res")
    for k, c in enumerate(("#8b4513", "#000000", "#ff8c00", "#d4af37")):
        torus(0.36 if k < 3 else 0.4, 0.06, (-0.55 + k * 0.33 + (0.15 if k == 3 else 0), 0, 0), mat(c, 0.4), rot=(0, R(90), 0), scale=(1, 1.05, 1.05))
    for sx in (-1, 1):
        cyl(0.04, 1.4, (sx * 1.6, 0, 0), MP("steel"), rot=(0, R(90), 0), seg=12)
    kit.camera((0.3, -4.8, 1.2), (0, 0, 0), lens=55)
    ctx.still()


@asset("rheostat", size=(620, 460), samples=40, group=G)
def rheostat(ctx):
    kit.studio(scale=1.5)
    cyl(1.0, 0.35, (0, 0, 0), mat("#2b2d42", 0.4, coat=0.4), seg=64, bevel=0.04)
    torus(0.7, 0.09, (0, 0, 0.2), mat("#6c584c", 0.6), scale=(1, 1, 0.6))
    cyl(0.22, 0.5, (0, 0, 0.42), MP("steel"), seg=32, bevel=0.03)
    k = box((0.12, 0.6, 0.06), (0, -0.4, 0.68), MP("gold"), bevel=0.02)
    k.rotation_euler = (0, 0, R(35))
    for x in (-0.6, 0.0, 0.6):
        box((0.12, 0.5, 0.05), (x, -1.1, -0.1), MP("steel"), bevel=0.01)
    knob = cyl(0.55, 0.5, (2.1, 0.0, 0.1), mat("#e63946", 0.35, coat=0.5), seg=48, bevel=0.06)
    for a in range(12):
        box((0.05, 0.05, 0.12), (2.1 + 0.75 * math.cos(a * math.pi / 6), 0.75 * math.sin(a * math.pi / 6), 0.0), MP("dark"), bevel=0.0)
    kit.camera((0.9, -5.4, 3.4), (0.8, 0, 0), lens=50)
    ctx.anchor(dict(slider=(0.15, -0.5, 0.7), terminals=(0, -1.3, -0.1), knob=(2.1, -0.4, 0.35)))
    ctx.still()


@asset("ldr_3d", size=(520, 520), samples=40, group=G)
def ldr_3d(ctx):
    kit.studio(scale=1.3)
    cyl(0.9, 0.25, (0, 0, 0), mat("#f1f1f1", 0.4, coat=0.5), rot=(R(90), 0, 0), seg=48, bevel=0.04)
    pts = []
    for k in range(9):
        x = -0.55 + k * 0.137
        pts += [(x, -0.14, 0.45 if k % 2 else -0.45), (x, -0.14, -0.45 if k % 2 else 0.45)]
    curve(pts, 0.04, mat("#c0392b", 0.4), name="track")
    for sx in (-1, 1):
        cyl(0.03, 1.6, (sx * 0.3, 0, -1.6), MP("steel"), seg=12)
    for k in range(2):
        arrow3d((-1.6 + k * 0.4, -1.0, 1.6), (-0.7 + k * 0.4, -0.3, 0.7), mat("#ffd23f", 0.3, emit="#ffb703", emit_strength=0.8), r=0.05, head=0.2)
    kit.camera((0, -5.6, 0.3), (0, 0, -0.1), lens=55)
    ctx.still()


@asset("thermistor_3d", size=(460, 520), samples=40, group=G)
def thermistor_3d(ctx):
    kit.studio(scale=1.2)
    sphere(0.45, (0, 0, 0.8), mat("#2a9d8f", 0.3, coat=0.6, sss=0.2), scale=(1, 0.8, 1.1), seg=48, rings=24)
    for sx in (-1, 1):
        curve([(sx * 0.12, 0, 0.4), (sx * 0.25, 0, -0.4), (sx * 0.3, 0, -1.6)], 0.035, MP("steel"))
    th = cyl(0.12, 1.6, (1.2, 0, 0.2), mat("#ffffff", 0.1, coat=0.8, alpha=0.6), seg=24)
    cyl(0.07, 1.0, (1.2, 0, -0.1), MP("red"), seg=16)
    sphere(0.16, (1.2, 0, -0.65), MP("red"))
    kit.camera((0, -5.4, 0.3), (0.35, 0, 0), lens=55)
    ctx.still()


def meter(loc, letter, needle=20):
    root = empty("meter", loc)
    box((1.6, 0.6, 1.4), (0, 0, 0), mat("#222b45", 0.4, coat=0.4), bevel=0.12).parent = root
    face = cyl(0.62, 0.05, (0, -0.31, 0.12), mat("#fffdf5", 0.5), rot=(R(90), 0, 0), seg=48)
    face.parent = root
    for k in range(9):
        a = R(-60 + k * 15)
        box((0.02, 0.02, 0.1), (0.5 * math.sin(a), -0.34, 0.12 + 0.5 * math.cos(a) - 0.1), MP("dark"), rot=(0, a, 0), bevel=0).parent = root
    n = box((0.03, 0.02, 0.5), (0.25 * math.sin(R(needle)), -0.36, -0.05 + 0.25 * math.cos(R(needle))), MP("red"), rot=(0, R(needle), 0), bevel=0)
    n.parent = root
    text3d(letter, (0, -0.37, -0.25), 0.35, MP("dark")).parent = root
    for sx, c in ((-1, "#e63946"), (1, "#2b2d42")):
        cyl(0.1, 0.2, (sx * 0.45, -0.05, -0.75), mat(c, 0.4), seg=16).parent = root
    return root


@asset("meters_av", size=(820, 460), samples=40, group=G)
def meters_av(ctx):
    kit.studio(scale=1.6)
    meter((-1.1, 0, 0), "A", 25)
    meter((1.1, 0, 0), "V", -15)
    kit.camera((0, -6.4, 0.6), (0, 0, 0), lens=50)
    ctx.anchor(dict(ammeter=(-1.1, -0.4, 0.7), voltmeter=(1.1, -0.4, 0.7)))
    ctx.still()


@asset("string_lights", size=(900, 420), samples=36, group=G)
def string_lights(ctx):
    kit.studio(scale=2.0)
    cols = ["#ff595e", "#ffca3a", "#8ac926", "#1982c4", "#6a4c93"]
    pts = [(-4 + i * 0.5, 0, 0.6 * math.cos(i * 0.6)) for i in range(17)]
    curve(pts, 0.03, MP("dark"))
    for i in range(1, 16, 2):
        x, y, z = pts[i]
        b = bulb((x, 0, z - 0.4), True, 0.35)
        b.rotation_euler = (R(180), 0, 0)
        for o in b.children:
            if o.name.startswith("glass"):
                o.data.materials[0] = mat(cols[i % 5], 0.1, emit=cols[i % 5], emit_strength=3)
    kit.camera((0, -8.5, 0.0), (0, 0, 0.0), lens=45)
    ctx.still()


@asset("digital_clock", size=(620, 420), samples=40, group=G)
def digital_clock(ctx):
    kit.studio(scale=1.4)
    box((2.6, 1.0, 1.3), (0, 0, 0), mat("#2b2d42", 0.35, coat=0.6), bevel=0.2)
    box((2.1, 0.05, 0.8), (0, -0.5, 0.05), mat("#0b132b", 0.3), bevel=0.03)
    text3d("07:30", (0, -0.54, 0.05), 0.55, mat("#4cc9f0", 0.2, emit="#4cc9f0", emit_strength=4))
    sphere(0.08, (0.95, -0.52, 0.45), mat("#ffd23f", 0.3, emit="#ffd23f", emit_strength=2))
    kit.camera((0, -5.6, 1.0), (0, 0, 0), lens=50)
    ctx.anchor(dict(ldr=(0.95, -0.55, 0.45), screen=(0, -0.55, 0.05)))
    ctx.still()


# ═══════════════════ unit 3: electrical safety ═══════════════════
@asset("fuse_glass", size=(640, 360), samples=40, group=G)
def fuse_glass(ctx):
    kit.studio(scale=1.3)
    cyl(0.4, 2.2, (0, 0, 0), MP("glass"), rot=(0, R(90), 0), seg=48)
    for sx in (-1, 1):
        cyl(0.43, 0.5, (sx * 1.25, 0, 0), MP("steel"), rot=(0, R(90), 0), seg=48, bevel=0.03)
    curve([(-1.1, 0, 0.0), (-0.5, 0, 0.08), (0, 0, -0.05), (0.5, 0, 0.08), (1.1, 0, 0)], 0.022, MP("copper"))
    kit.camera((0, -4.6, 1.0), (0, 0, 0), lens=55)
    ctx.anchor(dict(wire=(0, -0.2, 0.0), cap=(1.3, -0.4, 0.0)))
    ctx.still()


@asset("plug_fuse", size=(560, 600), samples=40, group=G)
def plug_fuse(ctx):
    kit.studio(scale=1.4)
    shell = box((2.0, 1.0, 2.2), (0, 0, 0), mat("#f4f4f4", 0.4, coat=0.5), bevel=0.25)
    cut = box((1.7, 1.0, 1.9), (0, -0.55, 0.05), mat("#fff"), bevel=0)
    mod = shell.modifiers.new("c", "BOOLEAN"); mod.object = cut; mod.operation = "DIFFERENCE"; cut.hide_render = True
    for x, c in ((-0.5, "#2a6fdb"), (0.0, "#43aa8b"), (0.5, "#8b5a2b")):
        curve([(x * 0.6, 0.1, -1.2), (x, 0.0, -0.2), (x, -0.05, 0.4)], 0.07, mat(c, 0.4))
    f = cyl(0.17, 0.85, (0.55, -0.1, 0.55), mat("#f7d6a0", 0.4, coat=0.4), seg=24)
    cyl(0.18, 0.12, (0.55, -0.1, 1.0), MP("steel"), seg=24)
    cyl(0.18, 0.12, (0.55, -0.1, 0.1), MP("steel"), seg=24)
    for x in (-0.55, 0.55):
        box((0.12, 0.3, 0.6), (x, 0.3, 1.35), MP("steel"), bevel=0.02)
    box((0.15, 0.3, 0.75), (0, 0.3, 1.45), MP("steel"), bevel=0.02)
    curve([(0, 0.2, -1.1), (0, 0.4, -1.8), (0.2, 0.6, -2.4)], 0.2, MP("dark"))
    kit.camera((0.5, -5.8, 0.6), (0, 0, 0.1), lens=55)
    ctx.anchor(dict(fuse=(0.55, -0.3, 0.55), wires=(-0.3, -0.2, -0.2)))
    ctx.still()


@asset("frayed_cable", size=(760, 420), samples=40, group=G)
def frayed_cable(ctx):
    kit.studio(scale=1.6)
    cyl(0.32, 3.0, (-1.4, 0, 0), mat("#2b2d42", 0.5, coat=0.3), rot=(0, R(90), 0), seg=32)
    cyl(0.32, 1.2, (1.2, 0, 0), mat("#2b2d42", 0.5, coat=0.3), rot=(0, R(90), 0), seg=32)
    for k in range(9):
        a = k * 0.7
        curve([(0.1, 0.12 * math.cos(a), 0.12 * math.sin(a)), (0.35, 0.3 * math.cos(a), 0.3 * math.sin(a)), (0.6, 0.12 * math.cos(a), 0.12 * math.sin(a))], 0.02, MP("copper"))
    for k in range(5):
        a = k * 1.3
        bolt([(0.35, -0.2, 0.2), (0.35 + 0.25 * math.cos(a), -0.4, 0.25 + 0.25 * math.sin(a)), (0.35 + 0.45 * math.cos(a), -0.5, 0.3 + 0.4 * math.sin(a))], r=0.025)
    kit.camera((0, -5.6, 1.4), (0, 0, 0.05), lens=50)
    ctx.anchor(dict(exposed=(0.35, -0.3, 0.0)))
    ctx.still()


@asset("heater", size=(600, 560), samples=40, group=G)
def heater(ctx):
    kit.studio(scale=1.6)
    box((2.6, 0.8, 1.8), (0, 0, 0.6), mat("#d9d9d9", 0.35, metal=0.4), bevel=0.15)
    for k in range(3):
        cyl(0.09, 2.0, (0, -0.42, 0.25 + k * 0.38), mat("#ff5a1f", 0.3, emit="#ff7b00", emit_strength=5), rot=(0, R(90), 0), seg=16)
    for k in range(9):
        box((0.03, 0.05, 1.4), (-1.0 + k * 0.25, -0.45, 0.6), MP("steel"), bevel=0)
    for x in (-1.0, 1.0):
        box((0.3, 0.9, 0.12), (x, 0, -0.35), MP("dark"), bevel=0.03)
    kit.camera((0.6, -6.2, 1.6), (0, 0, 0.5), lens=50)
    ctx.still()


@asset("hairdryer", size=(600, 560), samples=40, group=G)
def hairdryer(ctx):
    kit.studio(scale=1.4)
    body = cyl(0.55, 1.6, (0, 0, 0.6), mat("#ff70a6", 0.3, coat=0.6), rot=(0, R(90), 0), seg=48, bevel=0.1)
    cone(0.5, 0.38, 0.6, (1.05, 0, 0.6), mat("#ff70a6", 0.3, coat=0.6), rot=(0, R(90), 0), seg=48)
    cyl(0.56, 0.12, (-0.85, 0, 0.6), MP("dark"), rot=(0, R(90), 0), seg=48)
    capsule(0.22, 1.0, (-0.2, 0, -0.35), mat("#ff70a6", 0.3, coat=0.6), rot=(0, R(-12), 0))
    box((0.12, 0.08, 0.25), (-0.12, -0.22, -0.1), MP("plastic_w"), bevel=0.02)
    curve([(-0.32, 0, -0.95), (-0.5, 0, -1.5), (-1.2, 0, -1.7)], 0.05, MP("dark"))
    for k in range(3):
        curve([(1.45, -0.05, 0.6 + (k - 1) * 0.2), (1.9, -0.05, 0.65 + (k - 1) * 0.3), (2.3, -0.05, 0.6 + (k - 1) * 0.4)], 0.025, mat("#ffb3c6", 0.5, alpha=0.8))
    kit.camera((0.4, -6.0, 0.7), (0.3, 0, 0.2), lens=50)
    ctx.still()


@asset("overloaded_socket", size=(660, 560), samples=40, group=G)
def overloaded_socket(ctx):
    kit.studio(scale=1.6)
    box((3.0, 0.8, 0.6), (0, 0, 0), mat("#f4f4f4", 0.4, coat=0.5), bevel=0.15)
    for k in range(4):
        x = -1.05 + k * 0.7
        box((0.5, 0.9, 0.6), (x, 0, 0.55), [MP("plastic_r"), MP("plastic_b"), MP("plastic_y"), MP("plastic_g")][k], bevel=0.12)
        curve([(x, 0, 0.85), (x + 0.2, 0, 1.6), (x + 0.6 * (k - 1.5), 0, 2.4)], 0.07, MP("dark"))
    curve([(1.5, 0, 0), (2.3, 0, -0.3), (2.6, 0, -0.9)], 0.09, MP("dark"))
    sm = mat("#6c757d", 0.9, sss=0.1, coat=0)
    for k, (x, z, r) in enumerate(((0.0, 1.2, 0.25), (0.2, 1.6, 0.32), (-0.1, 2.0, 0.38))):
        sphere(r, (x, -0.6, z), sm, seg=20, rings=10)
    bolt([(-0.6, -0.6, 0.9), (-0.45, -0.6, 1.15), (-0.62, -0.6, 1.3), (-0.4, -0.6, 1.55)], r=0.035)
    kit.camera((0, -6.4, 1.4), (0, 0, 0.7), lens=50)
    ctx.still()


@asset("cables_compare", size=(760, 420), samples=40, group=G)
def cables_compare(ctx):
    kit.studio(scale=1.6)
    curve([(-2.6, 0, 0.8), (-0.5, 0, 0.6), (2.0, 0, 0.9)], 0.06, mat("#ffffff", 0.4, coat=0.4))
    box((0.5, 0.3, 0.25), (2.2, 0, 0.9), MP("plastic_w"), bevel=0.06)
    curve([(-2.6, 0, -0.6), (-0.5, 0, -0.8), (2.0, 0, -0.5)], 0.22, mat("#1d3557", 0.4, coat=0.4))
    box((0.8, 0.6, 0.6), (2.3, 0, -0.5), MP("plastic_g"), bevel=0.12)
    kit.camera((0, -6.4, 0.4), (0, 0, 0.1), lens=50)
    ctx.anchor(dict(thin=(-0.8, -0.2, 0.65), thick=(-0.8, -0.3, -0.75)))
    ctx.still()
