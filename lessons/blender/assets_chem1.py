"""Chemistry cast (Dawraq) + unit 1 (metals) + unit 2 (extraction, iron & steel, alloys, corrosion)."""
import math
import random

import bpy

from . import kit
from .assets_lib import asset, register_many
from .kit import V, box, capsule, cone, cyl, empty, ico, mat, sphere, torus, curve, stripes_mat
from .bioprops import revolve
from .props import prism_xz, rock
from .physprops import MP, plus, minus, text3d, ground, cr, bolt, house, cloud
from .chemprops import (dawraq, GL, LIQ, test_tube, beaker, conical_flask, bunsen, stand, clamp_arm, tripod, white_tile, bench,
                        lattice_ions, rock_lump, powder_pile, flame, fizz, molecule)

R = math.radians
G = "chem1"


# ═══════════════════ cast ═══════════════════
def _d(pose, expr, brow):
    def fn(ctx):
        kit.studio(scale=1.4)
        dawraq(expr=expr, pose=pose, brow=brow)
        kit.camera((0, -8.8, 0.5), (0, 0, 0.15), lens=60)
        ctx.still()
    return fn


DP = [("idle", "smile"), ("wave", "open"), ("present", "open"), ("point", "grin"), ("cheer", "grin"), ("think", "smile"), ("surprise", "oh"),
      ("shrug", "sad"), ("explain", "open"), ("hold", "smile"), ("idle", "happy"), ("point", "open"), ("present", "smile"), ("wave", "grin")]
register_many([dict(name=f"daw_{p}_{e}", fn=_d(p, e, "worried" if e == "sad" else "up"), size=(520, 600), loop=None, bg=False, samples=40, group="chemcast") for p, e in DP])


@asset("daw_spin", size=(440, 500), loop=(24, 12), samples=22, group="chemcast")
def daw_spin(ctx):
    kit.studio(scale=1.4)
    kit.camera((0, -8.8, 0.5), (0, 0, 0.15), lens=60)

    def upd(i, p):
        for o in list(bpy.context.scene.objects):
            if o.type in ("MESH", "CURVE", "EMPTY", "FONT") and o.name != "Cam":
                bpy.data.objects.remove(o, do_unlink=True)
        dawraq(expr="happy", pose="wave", bubbles=p)
    ctx.loop(upd)


# ═══════════════════ unit 1: metals ═══════════════════
@asset("metal_lattice", size=(760, 560), samples=40, group=G)
def metal_lattice(ctx):
    kit.studio(scale=1.8)
    lattice_ions((0, 0, 0), 6, 4, 2, r=0.4, sp=1.05)
    kit.camera((1.2, -9.0, 1.6), (0, 0.4, 0), lens=45)
    ctx.anchor(dict(ion=(1.05 * 0.5, -0.45, 0.5 * 1.05), electron=(0.0, -0.4, 0.0), layer=(-2.6, -0.4, -1.6)))
    ctx.still()


@asset("lattice_slide", size=(860, 460), samples=40, group=G)
def lattice_slide(ctx):
    kit.studio(scale=2.0)
    im = mat("#e0a96d", 0.25, metal=0.6, coat=0.6, sss=0)
    for row in range(4):
        shift = 0.55 if row >= 2 else 0.0
        for ix in range(7):
            sphere(0.42, ((ix - 3) * 0.86 + shift, 0, (row - 1.5) * 0.8), im, seg=32, rings=16)
    from .bioprops import arrow3d
    arrow3d((-2.8, -0.8, 0.95), (-1.2, -0.8, 0.95), mat("#e63946", 0.3, emit="#ff4d6d", emit_strength=1.0), r=0.08)
    kit.camera((0, -9.0, 0.4), (0.2, 0, 0), lens=48)
    ctx.anchor(dict(top=(1.0, -0.5, 0.8), bottom=(1.0, -0.5, -0.8), force=(-2.0, -0.8, 1.0)))
    ctx.still()


@asset("circuit_test", size=(820, 460), samples=40, group=G)
def circuit_test(ctx):
    kit.studio(scale=1.8)
    bench(10)
    cyl(0.45, 1.6, (-2.4, 0, 0.45), mat("#222b45", 0.35, coat=0.6), rot=(0, R(90), 0), seg=40)
    cyl(0.46, 0.5, (-2.95, 0, 0.45), mat("#ff9f1c", 0.3, coat=0.6), rot=(0, R(90), 0), seg=40)
    gl = mat("#ffe27a", 0.05, emit="#ffc533", emit_strength=2.0, coat=0.8)
    revolve(cr([(0.0, 0.9), (0.35, 0.8), (0.5, 0.45), (0.45, 0.1), (0.25, -0.15), (0.0, -0.15)]), gl, name="bulb").location = (0.0, 0.3, 1.0)
    cyl(0.25, 0.4, (0.0, 0.3, 0.65), MP("steel"), seg=24)
    w = mat("#e63946", 0.4)
    curve([(-1.6, 0, 0.45), (-0.8, -0.2, 0.35), (-0.25, 0.3, 0.5)], 0.04, w)
    curve([(-3.2, 0, 0.45), (-3.4, -0.6, 0.1), (1.0, -0.8, 0.05), (1.6, -0.3, 0.25)], 0.04, mat("#2b2d42", 0.4))
    curve([(0.25, 0.3, 0.5), (0.9, -0.2, 0.3), (1.0, -0.3, 0.25)], 0.04, w)
    box((1.6, 0.3, 0.12), (1.8, -0.3, 0.25), mat("#b8c2cc", 0.2, metal=0.9, sss=0), bevel=0.03)
    for x in (1.0, 2.6):
        box((0.16, 0.36, 0.22), (x, -0.3, 0.3), MP("plastic_r"), bevel=0.04)
    kit.camera((0, -7.6, 3.2), (-0.3, 0, 0.5), lens=45)
    ctx.anchor(dict(cell=(-2.4, -0.5, 0.45), bulb=(0.0, 0.0, 1.3), sample=(1.8, -0.45, 0.3)))
    ctx.still()


@asset("copper_uses", size=(800, 480), samples=40, group=G)
def copper_uses(ctx):
    kit.studio(scale=1.8)
    cu = MP("copper")
    for k in range(9):
        torus(0.6 - k * 0.01, 0.05, (-1.8, 0, 0.15 + k * 0.1), cu)
    revolve([(0.0, 0.0), (1.1, 0.0), (1.2, 0.1), (1.25, 1.0), (1.32, 1.05), (1.22, 1.07), (1.15, 0.1), (0.0, 0.08)], cu, name="pot").location = (1.2, 0.3, 0)
    curve([(2.4, 0.3, 0.85), (3.1, 0.3, 0.95)], 0.07, MP("dark"))
    bench(10)
    kit.camera((0, -7.6, 2.6), (0, 0, 0.6), lens=45)
    ctx.anchor(dict(wire=(-1.8, -0.6, 0.6), pot=(1.2, -0.9, 0.6)))
    ctx.still()


@asset("transition_items", size=(860, 500), samples=40, group=G)
def transition_items(ctx):
    kit.studio(scale=2.0)
    bench(12)
    st = mat("#adb5bd", 0.25, metal=0.85, sss=0)
    for k in range(4):
        n = empty("nail", (-3.0 + k * 0.25, -0.4 + k * 0.12, 0.08), rot=(R(90), 0, R(20 + k * 8)))
        cyl(0.04, 1.4, (0, 0, 0), st, seg=12).parent = n
        cyl(0.11, 0.04, (0, 0, 0.7), st, seg=20).parent = n
    cu = MP("copper")
    cyl(0.18, 1.4, (-0.9, 0, 0.2), cu, rot=(0, R(90), 0), seg=32)
    cyl(0.22, 0.4, (-0.2, 0, 0.2), cu, rot=(0, R(90), 0), seg=32)
    cyl(0.18, 0.9, (-0.2, 0, 0.65), cu, seg=32)
    hs = mat("#e63946", 0.35, coat=0.5)
    pts = [(0.9 + 0.55 * math.cos(R(a)), 0, 0.9 + 0.55 * math.sin(R(a))) for a in range(0, 181, 15)]
    curve(pts, 0.16, hs)
    for x in (0.35, 1.45):
        cyl(0.16, 0.35, (x, 0, 0.75), MP("steel"), seg=24)
    for k, c in enumerate(("#c0c0c0", "#d9853b", "#b8c2cc")):
        cyl(0.36, 0.07, (2.4 + k * 0.85, -0.2 + 0.2 * k, 0.04 + k * 0.0), mat(c, 0.25, metal=0.85, sss=0), seg=48, bevel=0.02)
    kit.camera((0, -8.4, 3.4), (0, 0, 0.3), lens=45)
    ctx.anchor(dict(nails=(-2.8, -0.4, 0.1), pipe=(-0.5, -0.2, 0.4), magnet=(0.9, -0.2, 1.4), coins=(3.2, -0.3, 0.1)))
    ctx.still()


ION_COLS = [("#1e88e5", "Cu²⁺"), ("#7cb342", "Fe²⁺"), ("#d4721c", "Fe³⁺"), ("#2e7d32", "Cr³⁺"), ("#f48fb1", "Co²⁺"), ("#7b1fa2", "MnO₄⁻"), ("#fdd835", "CrO₄²⁻"), ("#fb8c00", "Cr₂O₇²⁻")]


@asset("ion_tubes", size=(900, 460), samples=40, group=G)
def ion_tubes(ctx):
    kit.studio(scale=2.0)
    box((7.6, 0.9, 0.18), (0, 0, 0.6), MP("wood"), bevel=0.03)
    box((7.6, 0.9, 0.12), (0, 0, -0.9), MP("wood"), bevel=0.03)
    for x in (-3.7, 3.7):
        box((0.15, 0.8, 1.6), (x, 0, -0.15), MP("wood"), bevel=0.02)
    for k, (c, _) in enumerate(ION_COLS):
        test_tube((-3.15 + k * 0.9, 0, -0.75), 2.4, 0.24, c, 0.55)
    kit.camera((0, -9.2, 0.6), (0, 0, 0.3), lens=45)
    ctx.anchor({f"t{k}": (-3.15 + k * 0.9, -0.3, -0.1) for k in range(8)})
    ctx.still()


@asset("hydroxide_ppt", size=(560, 560), samples=40, group=G)
def hydroxide_ppt(ctx):
    kit.studio(scale=1.4)
    for x, c, liq in ((-0.6, "#7cb342", "#dfeecf"), (0.6, "#b5541c", "#f6dcc4")):
        t = test_tube((x, 0, -1.1), 2.6, 0.32, liq, 0.6)
        rr = random.Random(3 if x < 0 else 5)
        pm = mat(c, 0.8, sss=0.2, coat=0)
        for k in range(40):
            sphere(0.08 + 0.05 * rr.random(), (x + rr.uniform(-0.2, 0.2), -0.12, -1.2 + rr.uniform(0, 0.5)), pm, seg=10, rings=6)
    kit.camera((0, -6.4, 0.2), (0, 0, 0.1), lens=50)
    ctx.anchor(dict(fe2=(-0.6, -0.3, -0.9), fe3=(0.6, -0.3, -0.9)))
    ctx.still()


@asset("stained_glass", size=(560, 700), samples=40, group=G)
def stained_glass(ctx):
    kit.studio(scale=1.6, key=600)
    frame = mat("#e9d8a6", 0.6, sss=0.05)
    box((3.2, 0.3, 4.6), (0, 0.3, 0), frame, bevel=0.05)
    rr = random.Random(7)
    cols = ["#1e88e5", "#7cb342", "#fdd835", "#e53935", "#8e24aa", "#fb8c00", "#00acc1"]
    for i in range(5):
        for j in range(8):
            x, z = -1.0 + i * 0.5, -1.7 + j * 0.42
            if abs(x) > 1.05 - (0 if z < 1.0 else (z - 1.0) * 0.9):
                continue
            c = cols[(i * 3 + j * 2) % len(cols)]
            box((0.46, 0.06, 0.38), (x, 0.12, z), mat(c, 0.1, emit=c, emit_strength=1.6, alpha=0.9, sss=0), bevel=0.01)
    kit.camera((0, -7.4, 0.1), (0, 0, 0.0), lens=50)
    ctx.still()


@asset("catalyst_uses", size=(860, 460), samples=40, group=G)
def catalyst_uses(ctx):
    kit.studio(scale=2.0)
    hc = mat("#ced4da", 0.3, metal=0.7, sss=0)
    body = cyl(0.9, 2.2, (-2.0, 0, 0), hc, rot=(0, R(90), 0), seg=48, bevel=0.05)
    for i in range(6):
        for j in range(6):
            cyl(0.06, 0.05, (-0.89, -0.3 + i * 0.12, -0.3 + j * 0.12), mat("#495057", 0.5), rot=(0, R(90), 0), seg=6).location = (-3.12, -0.3 + i * 0.12, -0.3 + j * 0.12)
    for x in (-3.4, -0.6):
        cyl(0.3, 0.6, (x, 0, 0), MP("steel"), rot=(0, R(90), 0), seg=24)
    nm = mat("#adb5bd", 0.2, metal=0.9, sss=0)
    for k in range(5):
        cyl(0.25, 0.1, (1.4 + (k % 3) * 0.55, -0.2 + (k // 3) * 0.5, -0.5 + 0.08 * k), nm, seg=32, bevel=0.02)
    box((2.0, 1.4, 0.8), (2.2, 0.4, -0.2), mat("#ffe066", 0.4, coat=0.3), bevel=0.15)
    kit.camera((0, -8.4, 2.2), (0, 0, 0), lens=45)
    ctx.anchor(dict(converter=(-2.0, -0.9, 0.4), nickel=(1.6, -0.4, -0.4), margarine=(2.2, -0.5, 0.2)))
    ctx.still()


@asset("alkali_oil", size=(760, 520), samples=40, group=G)
def alkali_oil(ctx):
    kit.studio(scale=1.6)
    bench(10)
    revolve([(0.0, 0.0), (0.9, 0.0), (0.9, 1.9), (0.0, 1.9)], GL(), name="jar").location = (-1.6, 0, 0)
    cyl(0.86, 1.3, (-1.6, 0, 0.68), LIQ("#f4d35e", 0.55), seg=48)
    cyl(0.95, 0.25, (-1.6, 0, 2.0), MP("plastic_b"), seg=48, bevel=0.04)
    na = mat("#c9c9c9", 0.5, metal=0.3, sss=0)
    for k in range(4):
        box((0.35, 0.3, 0.28), (-1.9 + (k % 2) * 0.5, -0.1 + (k // 2) * 0.3, 0.2 + 0.05 * k), na, rot=(0, 0, R(20 * k)), bevel=0.08)
    white_tile((1.2, 0, 0.04), 2.4, 1.6)
    box((0.9, 0.6, 0.5), (1.0, 0, 0.33), mat("#9a9a9a", 0.8, sss=0), bevel=0.1)
    box((0.02, 0.6, 0.5), (1.46, 0, 0.33), mat("#f2f4f7", 0.05, metal=1.0, sss=0), bevel=0.0)
    blade = box((1.0, 0.03, 0.25), (2.1, 0, 0.75), mat("#dee2e6", 0.15, metal=0.9, sss=0), rot=(0, R(-25), 0), bevel=0.01)
    box((0.7, 0.12, 0.18), (2.8, 0, 1.08), MP("plastic_r"), rot=(0, R(-25), 0), bevel=0.05)
    kit.camera((0.2, -7.0, 2.4), (-0.1, 0, 0.6), lens=45)
    ctx.anchor(dict(oil=(-1.6, -0.9, 0.9), metal=(-1.7, -0.4, 0.3), cut=(1.47, -0.35, 0.4), knife=(2.1, -0.2, 0.8)))
    ctx.still()


@asset("alkali_water", size=(820, 500), samples=40, group=G)
def alkali_water(ctx):
    kit.studio(scale=1.8)
    bench(10)
    root = empty("trough", (0, 0, 0.1))
    box((4.4, 2.0, 1.0), (0, 0, 0.5), GL(), bevel=0.06).parent = root
    box((4.3, 1.9, 0.75), (0, 0, 0.38), LIQ("#7b2cbf", 0.75), bevel=0.03).parent = root
    na = mat("#e9ecef", 0.15, metal=0.8, sss=0)
    sphere(0.22, (0.2, 0, 0.9), na, seg=32, rings=16)
    fizz((0.2, 0, 0.85), 22, 0.45, 0.6, r=0.05)
    flame((0.2, 0, 1.0), 0.8, col="#ffd166", strength=6)
    for k in range(5):
        a = k * 1.2
        sphere(0.06, (0.2 + 0.5 * math.cos(a), 0.3 * math.sin(a), 0.9), mat("#ffffff", 0.2, alpha=0.6, sss=0), seg=10, rings=6)
    from .bioprops import arrow3d
    curve([(-0.8, -0.8, 0.88), (-0.3, -0.85, 0.9), (0.0, -0.6, 0.9)], 0.025, mat("#ffffff", 0.4, alpha=0.8, sss=0))
    kit.camera((0, -7.6, 3.0), (0, 0, 0.6), lens=45)
    ctx.anchor(dict(metal=(0.2, -0.3, 0.95), solution=(-1.5, -1.0, 0.5), flame=(0.2, -0.2, 1.6), path=(-0.6, -0.9, 0.9)))
    ctx.still()


@asset("alkali_trio", size=(900, 420), samples=36, group=G)
def alkali_trio(ctx):
    kit.studio(scale=2.4)
    bench(14)
    for k, (x, rad, fl, fc) in enumerate(((-3.2, 0.16, False, None), (0.0, 0.2, True, "#ffd166"), (3.2, 0.2, True, "#c77dff"))):
        box((2.6, 1.6, 0.8), (x, 0, 0.4), GL(), bevel=0.05)
        box((2.5, 1.5, 0.6), (x, 0, 0.3), LIQ("#7b2cbf" if k else "#5f3dc4", 0.7), bevel=0.03)
        sphere(rad, (x, 0, 0.72), mat("#e9ecef", 0.15, metal=0.8, sss=0), seg=24, rings=12)
        fizz((x, 0, 0.68), 8 + k * 8, 0.3 + k * 0.1, 0.4, seed=k + 2, r=0.04)
        if fl:
            flame((x, 0, 0.8), 0.7 + 0.3 * k, col=fc, strength=6 + 2 * k)
    kit.camera((0, -10.5, 3.2), (0, 0, 0.5), lens=42)
    ctx.anchor(dict(li=(-3.2, -0.3, 0.8), na=(0.0, -0.3, 0.8), k=(3.2, -0.3, 0.8)))
    ctx.still()


@asset("acid_tubes", size=(720, 560), samples=40, group=G)
def acid_tubes(ctx):
    kit.studio(scale=1.6)
    box((4.0, 0.9, 0.16), (0, 0, 0.7), MP("wood"), bevel=0.03)
    box((4.0, 0.9, 0.12), (0, 0, -1.0), MP("wood"), bevel=0.03)
    for x in (-1.95, 1.95):
        box((0.12, 0.8, 1.8), (x, 0, -0.15), MP("wood"), bevel=0.02)
    for k, (x, nb, mc) in enumerate(((-1.2, 30, "#c9c9c9"), (0.0, 10, "#6c757d"), (1.2, 0, "#d9853b"))):
        test_tube((x, 0, -0.85), 2.6, 0.3, "#e3f6ff", 0.55)
        box((0.26, 0.2, 0.2), (x, -0.05, -1.0), mat(mc, 0.4, metal=0.6, sss=0), bevel=0.05)
        if nb:
            rr = random.Random(k + 3)
            for j in range(nb):
                sphere(0.035 + 0.03 * rr.random(), (x + rr.uniform(-0.16, 0.16), -0.2, -0.95 + rr.uniform(0, 1.0)), mat("#ffffff", 0.2, sss=0, coat=0.8), seg=10, rings=6)
    kit.camera((0, -7.2, 0.2), (0, 0, -0.2), lens=48)
    ctx.anchor(dict(mg=(-1.2, -0.3, -0.6), fe=(0.0, -0.3, -0.6), cu=(1.2, -0.3, -0.6)))
    ctx.still()


@asset("steam_iron", size=(900, 480), samples=40, group=G)
def steam_iron(ctx):
    kit.studio(scale=2.4)
    bench(14)
    capsule(0.3, 3.4, (-1.4, 0, 1.4), GL(), rot=(0, R(90), 0))
    sphere(0.26, (-2.7, 0, 1.4), mat("#f8f9fa", 0.9, sss=0.1), scale=(1.6, 1, 1), seg=24, rings=12)
    rr = random.Random(4)
    wm = mat("#8d99ae", 0.5, metal=0.6, sss=0)
    for k in range(14):
        curve([(-1.6 + rr.uniform(-0.3, 0.3), rr.uniform(-0.2, 0.2), 1.4 + rr.uniform(-0.2, 0.2)) for _ in range(3)], 0.015, wm)
    cyl(0.25, 0.2, (0.3, 0, 1.4), mat("#e63946", 0.6), rot=(0, R(90), 0), seg=24)
    curve([(0.4, 0, 1.4), (1.6, 0, 1.5), (2.0, 0, 0.9), (2.3, 0, 0.55)], 0.05, GL())
    box((2.0, 1.4, 0.9), (2.7, 0, 0.45), GL(), bevel=0.05)
    box((1.9, 1.3, 0.7), (2.7, 0, 0.36), LIQ("#a8dadc", 0.6), bevel=0.03)
    test_tube((2.6, 0, 2.3), 2.0, 0.22, None, rim=False).rotation_euler = (R(180), 0, 0)
    bunsen((-1.5, 0, 0), s=0.9, hot=True)
    stand((-3.2, 0.8, 0), 2.6)
    kit.camera((0, -9.5, 2.2), (0, 0, 1.0), lens=42)
    ctx.anchor(dict(wool=(-2.7, -0.3, 1.4), iron=(-1.5, -0.3, 1.4), flame=(-1.5, -0.3, 1.0), tube=(2.6, -0.3, 1.2), gas=(2.3, -0.3, 0.6)))
    ctx.still()


@asset("zn_cuso4", size=(800, 520), samples=40, group=G)
def zn_cuso4(ctx):
    kit.studio(scale=1.8)
    bench(10)
    for x, liq, coat in ((-1.3, "#1e88e5", False), (1.3, "#e9f5ff", True)):
        beaker((x, 0, 0), 0.85, 1.7, liq, 0.6)
        box((0.25, 0.05, 2.0), (x, 0, 1.1), mat("#adb5bd", 0.35, metal=0.8, sss=0), rot=(0, R(8), 0), bevel=0.02)
        if coat:
            rr = random.Random(2)
            for k in range(30):
                sphere(0.05, (x + rr.uniform(-0.12, 0.12) + 0.05, -0.04, 0.2 + rr.uniform(0, 0.8)), mat("#a0522d", 0.8, sss=0), seg=8, rings=6)
            powder_pile((x - 0.2, 0, 0.08), 0.3, 0.08, "#a0522d")
    kit.camera((0, -7.6, 1.6), (0, 0, 0.8), lens=45)
    ctx.anchor(dict(before=(-1.3, -0.9, 0.6), after=(1.3, -0.9, 0.6), zinc=(-1.25, -0.2, 1.6), copper=(1.35, -0.2, 0.6)))
    ctx.still()


@asset("thermite_rail", size=(860, 480), samples=40, group=G)
def thermite_rail(ctx):
    kit.studio(scale=2.4, key=700)
    ground(16, mat("#9c8f7a", 0.9, sss=0, coat=0), z=-0.3)
    st = mat("#6c757d", 0.35, metal=0.8, sss=0)
    for y in (-0.8, 0.8):
        for x0, x1 in ((-5, -0.25), (0.25, 5)):
            box((x1 - x0, 0.25, 0.4), ((x0 + x1) / 2, y, 0.1), st, bevel=0.03)
    for k in range(-4, 5):
        box((0.5, 2.4, 0.2), (k * 1.1, 0, -0.2), MP("wood"), bevel=0.03)
    hot = mat("#ffb703", 0.3, emit="#ff7b00", emit_strength=10, sss=0)
    box((0.5, 0.3, 0.42), (0, -0.8, 0.1), hot, bevel=0.05)
    cyl(0.5, 0.9, (0, -0.8, 1.0), mat("#8d99ae", 0.5, metal=0.4, sss=0), seg=32)
    rr = random.Random(9)
    sp = mat("#fff3b0", 0.2, emit="#ffd166", emit_strength=12, sss=0)
    for k in range(26):
        a = rr.uniform(0, 6.28)
        r = rr.uniform(0.3, 1.4)
        sphere(0.03, (r * math.cos(a), -0.9 - rr.random() * 0.4, 0.4 + abs(r * math.sin(a))), sp, seg=8, rings=4)
    kit.camera((2.5, -8.0, 3.0), (0, -0.3, 0.3), lens=45)
    ctx.anchor(dict(weld=(0, -1.0, 0.1), crucible=(0, -1.3, 1.0), rail=(-2.5, -1.0, 0.2)))
    ctx.still()


@asset("spot_plate", size=(760, 480), samples=40, group=G)
def spot_plate(ctx):
    kit.studio(scale=1.6)
    pl = box((4.2, 2.8, 0.3), (0, 0, 0), mat("#fbfbfb", 0.2, coat=0.8, sss=0), bevel=0.08)
    cols = [["#cfe8ff", "#a0522d", "#a0522d", "#a0522d"], ["#2e7d32", "#cfe8ff", "#7cb342", "#5d5d5d"], ["#f1f3f5", "#f1f3f5", "#cfe8ff", "#5d5d5d"], ["#f1f3f5", "#f1f3f5", "#f1f3f5", "#cfe8ff"]]
    for i in range(4):
        for j in range(4):
            x, y = -1.5 + j * 1.0, 0.9 - i * 0.62
            cyl(0.3, 0.06, (x, y, 0.13), mat(cols[i][j], 0.2, coat=0.8, sss=0.1), seg=32)
            torus(0.31, 0.025, (x, y, 0.15), mat("#e9ecef", 0.2, sss=0))
    kit.camera((0, -4.8, 4.8), (0, 0.05, 0), lens=45)
    ctx.still()


# ═══════════════════ unit 2: extraction, iron & steel, alloys, corrosion ═══════════════════
ORES = [("bauxite", "#b5653a", 0.0), ("chalcopyrite", "#c9a227", 0.6), ("hematite", "#7d2e2e", 0.35), ("rocksalt", "#f4c7c3", 0.0), ("cassiterite", "#5b4636", 0.2), ("zincblende", "#4a4e69", 0.3), ("galena", "#9aa3ad", 0.85)]


@asset("ores", size=(940, 420), samples=40, group=G)
def ores(ctx):
    kit.studio(scale=2.4)
    bench(16)
    for k, (nm, c, met) in enumerate(ORES):
        x = -4.2 + k * 1.4
        if nm == "rocksalt":
            for j in range(3):
                box((0.42, 0.42, 0.42), (x + (j - 1) * 0.3, 0.1 * j, 0.25 + 0.1 * (j % 2)), mat(c, 0.3, coat=0.6, sss=0.3, alpha=0.9), rot=(0, 0, R(15 * j)), bevel=0.03)
        elif nm == "galena":
            for j in range(3):
                box((0.4, 0.4, 0.4), (x + (j - 1) * 0.28, 0.08 * j, 0.22 + 0.12 * (j % 2)), mat(c, 0.15, metal=0.85, sss=0), rot=(R(10 * j), 0, R(20 * j)), bevel=0.02)
        else:
            rock_lump((x, 0, 0.45), 0.5, c, seed=k + 3, metal=met)
    kit.camera((0, -10.0, 2.0), (0, 0, 0.4), lens=48)
    ctx.anchor({nm: (-4.2 + k * 1.4, -0.5, 0.5) for k, (nm, c, m) in enumerate(ORES)})
    ctx.still()


@asset("gold_nugget", size=(520, 440), samples=40, group=G)
def gold_nugget(ctx):
    kit.studio(scale=1.2)
    rock_lump((0, 0, 0), 0.8, "#e8b931", seed=11, metal=0.9)
    rock_lump((1.1, 0.4, -0.3), 0.35, "#e8b931", seed=5, metal=0.9)
    kit.camera((0, -5.2, 1.2), (0.2, 0, 0), lens=50)
    ctx.still()


@asset("cuo_carbon", size=(880, 480), samples=40, group=G)
def cuo_carbon(ctx):
    kit.studio(scale=2.2)
    bench(14)
    stand((-3.0, 0.8, 0), 3.2)
    capsule(0.32, 2.8, (-1.4, 0, 1.6), GL(), rot=(0, R(80), 0))
    sphere(0.3, (-2.2, 0, 1.45), mat("#111111", 0.9, sss=0), scale=(1.6, 0.9, 0.7), seg=24, rings=12)
    sphere(0.3, (-1.4, 0, 1.6), mat("#3d3d3d", 0.9, sss=0), scale=(1.4, 0.9, 0.75), seg=24, rings=12)
    sphere(0.2, (-1.8, 0, 1.52), mat("#c46a3b", 0.5, metal=0.6, sss=0), scale=(1.2, 0.9, 0.6), seg=24, rings=12)
    curve([(-0.1, 0, 1.75), (1.0, 0, 1.9), (1.6, 0, 1.2), (1.8, 0, 0.5)], 0.045, GL())
    test_tube((1.8, 0, 0.15), 2.0, 0.28, "#e9ecef", 0.6)
    bunsen((-1.8, 0, 0), s=0.85, hot=True)
    kit.camera((0, -9.0, 2.4), (-0.2, 0, 1.0), lens=42)
    ctx.anchor(dict(cuo=(-2.2, -0.3, 1.5), charcoal=(-1.2, -0.3, 1.65), copper=(-1.8, -0.3, 1.5), limewater=(1.8, -0.3, 0.7)))
    ctx.still()


@asset("recycling", size=(820, 500), samples=40, group=G)
def recycling(ctx):
    kit.studio(scale=1.8)
    bench(10)
    al = mat("#d0d6dc", 0.2, metal=0.9, sss=0)
    red = mat("#e63946", 0.35, coat=0.6)
    for k in range(4):
        x = -2.4 + (k % 2) * 0.8
        y = -0.3 + (k // 2) * 0.7
        cyl(0.3, 1.0, (x, y, 0.5), red if k % 2 else al, seg=32, bevel=0.03)
        cyl(0.27, 0.05, (x, y, 1.02), al, seg=32)
    st = mat("#8d99ae", 0.4, metal=0.7, sss=0)
    for k in range(3):
        cyl(0.33, 0.9, (1.0 + k * 0.4, 0.1 * k, 0.45), st, seg=32, bevel=0.03)
    mg = mat("#e63946", 0.35, coat=0.5)
    pts = [(1.4 + 0.55 * math.cos(R(a)), 0, 2.3 - 0.55 * math.sin(R(a))) for a in range(0, 181, 15)]
    curve(pts, 0.16, mg)
    for x in (0.85, 1.95):
        cyl(0.16, 0.3, (x, 0, 2.15), MP("steel"), seg=24)
    kit.camera((0, -8.0, 2.6), (-0.2, 0, 1.0), lens=45)
    ctx.anchor(dict(cans=(-2.0, -0.6, 0.8), steel=(1.4, -0.5, 0.6), magnet=(1.4, -0.3, 2.4)))
    ctx.still()


@asset("blast_furnace", size=(700, 780), samples=48, group=G)
def blast_furnace(ctx):
    kit.studio(scale=3.2, key=900)
    shell = mat("#6c757d", 0.45, metal=0.5, sss=0)
    brick = mat("#b5653a", 0.8, sss=0.02)
    prof = [(1.0, 0.0), (1.25, 0.6), (1.45, 2.0), (1.35, 4.4), (0.85, 6.6), (0.7, 7.0)]
    import bmesh
    for (pr, m, nm, sc) in ((prof, shell, "shell", 1.0), ([(r - 0.18, z) for r, z in prof], brick, "lining", 1.0)):
        bm = bmesh.new()
        vs = [bm.verts.new((r, 0, z)) for r, z in pr]
        es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
        bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=math.pi, steps=32, use_duplicate=False)
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(nm, me); bpy.context.collection.objects.link(o)
        kit._fin(o, m, rot=(0, 0, 0))
        s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = 0.12
    # interior zones (half discs seen through the open front)
    def zone(z0, z1, r0, r1, c, emit=0.0):
        bm = bmesh.new()
        pts = [(0, z0), (r0, z0), (r1, z1), (0, z1)]
        vs = [bm.verts.new((r, 0, z)) for r, z in pts]
        bm.faces.new(vs)
        bmesh.ops.spin(bm, geom=bm.faces[:] + bm.edges[:] + bm.verts[:], cent=(0, 0, 0), axis=(0, 0, 1), angle=math.pi, steps=24, use_duplicate=False)
        me = bpy.data.meshes.new("z"); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new("zone", me); bpy.context.collection.objects.link(o)
        kit._fin(o, mat(c, 0.6, sss=0, emit=c if emit else None, emit_strength=emit))
        return o
    zone(0.05, 0.45, 0.95, 1.0, "#ffdd55", 6)       # molten iron
    zone(0.45, 0.8, 1.0, 1.08, "#c97d1a", 2.5)       # slag
    zone(0.8, 2.2, 1.08, 1.27, "#ff5400", 4)        # 1900
    zone(2.2, 4.0, 1.27, 1.2, "#ff9e00", 1.6)       # 1000
    zone(4.0, 6.4, 1.2, 0.7, "#5a3d2b", 0.0)        # charge
    rr = random.Random(5)
    for k in range(70):
        z = rr.uniform(4.2, 6.3)
        rmax = 1.15 - (z - 4.0) * 0.2
        a = rr.uniform(R(185), R(355))
        r = rr.uniform(0.1, rmax)
        c = rr.choice(["#7d2e2e", "#2b2b2b", "#e9e4d4"])
        sphere(rr.uniform(0.08, 0.14), (r * math.cos(a), r * math.sin(a) - 0.0, z), mat(c, 0.8, sss=0), seg=10, rings=6)
    # hopper / bell on top
    cone(0.7, 0.25, 0.7, (0, 0, 7.4), shell, seg=32)
    cyl(0.25, 0.6, (0, 0, 7.9), shell, seg=24)
    # waste gas pipes
    for sx in (-1, 1):
        curve([(sx * 0.6, 0.2, 6.9), (sx * 1.3, 0.2, 7.5), (sx * 1.9, 0.2, 7.5), (sx * 2.1, 0.2, 6.0)], 0.16, shell)
    # hot air pipes (tuyeres)
    for sx in (-1, 1):
        curve([(sx * 2.6, 0.0, 1.6), (sx * 1.5, 0.0, 1.5)], 0.16, mat("#e63946", 0.4, coat=0.3))
    # tap holes
    curve([(0.3, -0.9, 0.25), (0.9, -1.8, 0.1), (1.6, -2.3, -0.4)], 0.12, mat("#ffdd55", 0.3, emit="#ffbb00", emit_strength=6, sss=0))
    curve([(-0.4, -0.95, 0.65), (-1.0, -1.8, 0.4), (-1.6, -2.3, -0.2)], 0.1, mat("#c97d1a", 0.4, emit="#c97d1a", emit_strength=2.5, sss=0))
    ground(14, mat("#5c5146", 0.9, sss=0, coat=0), z=-0.5)
    kit.camera((0, -17.0, 3.4), (0, 0, 3.4), lens=40)
    ctx.anchor(dict(charge=(0, -0.3, 7.6), gas=(1.9, -0.2, 7.3), zone600=(0.5, -0.9, 5.2), zone1000=(0.5, -1.1, 3.1), zone1900=(0.5, -1.1, 1.5),
                    air=(2.5, -0.2, 1.6), air2=(-2.5, -0.2, 1.6), iron=(1.5, -2.3, -0.3), slag=(-1.5, -2.3, -0.1), pool=(0.3, -0.9, 0.25), slagpool=(-0.3, -1.0, 0.62)))
    ctx.still()


@asset("boc_converter", size=(640, 720), samples=40, group=G)
def boc_converter(ctx):
    kit.studio(scale=2.4, key=900)
    pv = empty("conv", (0, 0, 0), rot=(0, R(-18), 0))
    vessel = revolve(cr([(0.0, -1.6), (1.1, -1.55), (1.45, -0.6), (1.45, 0.8), (0.75, 1.9), (0.7, 2.2)], 5), mat("#495057", 0.5, metal=0.6, sss=0), name="vessel")
    vessel.parent = pv
    s = vessel.modifiers.new("s", "SOLIDIFY"); s.thickness = 0.12
    hot = cyl(1.3, 1.6, (0, -0.05, -0.6), mat("#ffb703", 0.3, emit="#ff7b00", emit_strength=7, sss=0), seg=48)
    hot.parent = pv
    for sx in (-1, 1):
        cyl(0.25, 0.5, (sx * 1.6, 0, 0.2), MP("steel"), rot=(0, R(90), 0), seg=24).parent = pv
    lance = cyl(0.12, 4.0, (0.3, 0, 2.6), mat("#ced4da", 0.3, metal=0.7, sss=0), seg=20)
    rr = random.Random(2)
    sp = mat("#fff3b0", 0.2, emit="#ffd166", emit_strength=12, sss=0)
    for k in range(30):
        sphere(0.03, (rr.uniform(-1.0, 1.4), rr.uniform(-0.6, 0.0), rr.uniform(1.6, 3.4)), sp, seg=8, rings=4)
    box((3.4, 0.5, 0.5), (0.0, 0.8, 4.6), mat("#adb5bd", 0.5, metal=0.4, sss=0), bevel=0.05)
    ground(12, mat("#5c5146", 0.9, sss=0, coat=0), z=-2.2)
    kit.camera((0, -12.0, 1.2), (0, 0, 1.0), lens=42)
    ctx.anchor(dict(lance=(0.3, -0.2, 3.2), molten=(0.0, -1.3, -0.4), hood=(0.0, 0.5, 4.6), mouth=(0.6, -0.3, 2.0)))
    ctx.still()


@asset("alloy_layers", size=(900, 460), samples=40, group=G)
def alloy_layers(ctx):
    kit.studio(scale=2.2)
    im = mat("#e0a96d", 0.25, metal=0.6, coat=0.6, sss=0)
    for ix in range(5):
        for iz in range(4):
            sphere(0.4, (-3.6 + ix * 0.82, 0, -1.2 + iz * 0.8), im, seg=32, rings=16)
    om = mat("#5c7cfa", 0.25, metal=0.4, coat=0.6, sss=0)
    odd = {(1, 1), (3, 2), (2, 0)}
    for ix in range(5):
        for iz in range(4):
            if (ix, iz) in odd:
                sphere(0.58, (0.9 + ix * 0.82, -0.05, -1.2 + iz * 0.8 + 0.05), om, seg=32, rings=16)
            else:
                sphere(0.4, (0.9 + ix * 0.82 + (0.12 if iz in (1, 2) and ix > 1 else 0), 0, -1.2 + iz * 0.8 + (0.1 if ix in (1, 2) and iz == 2 else 0)), im, seg=32, rings=16)
    kit.camera((0, -9.4, 0.0), (-0.1, 0, 0), lens=45)
    ctx.anchor(dict(pure=(-1.96, -0.5, 1.4), alloy=(2.54, -0.5, 1.4), big=(1.72, -0.6, -0.4)))
    ctx.still()


@asset("alloy_objects", size=(900, 460), samples=40, group=G)
def alloy_objects(ctx):
    kit.studio(scale=2.2)
    bench(14)
    brass = mat("#d4a843", 0.2, metal=0.9, sss=0)
    curve([(-3.6, 0, 0.6), (-2.6, 0, 0.6), (-2.4, 0, 0.9), (-2.6, 0, 1.2), (-3.2, 0, 1.2), (-3.4, 0, 0.9), (-3.0, 0, 0.85), (-2.2, 0, 0.85)], 0.07, brass)
    cone(0.12, 0.55, 0.8, (-1.8, 0, 0.85), brass, rot=(0, R(90), 0), seg=32)
    bronze = mat("#a9713a", 0.3, metal=0.85, sss=0)
    cyl(0.6, 0.12, (-0.2, 0, 0.75), bronze, rot=(R(90), 0, 0), seg=48, bevel=0.03)
    curve([(-0.5, 0, 1.3), (-0.2, 0, 1.9), (0.1, 0, 1.3)], 0.06, MP("red"))
    sol = mat("#c0c4c8", 0.3, metal=0.8, sss=0)
    cyl(0.5, 0.5, (1.5, 0, 0.3), MP("plastic_b"), seg=40)
    for k in range(6):
        torus(0.32, 0.04, (1.5, 0, 0.12 + k * 0.07), sol)
    ss = mat("#dee2e6", 0.12, metal=0.95, sss=0)
    box((0.18, 0.06, 1.4), (3.0, 0, 0.85), ss, rot=(0, R(10), 0), bevel=0.03)
    sphere(0.3, (3.12, 0, 1.75), ss, scale=(0.75, 0.3, 1.0), seg=24, rings=12)
    kit.camera((0, -9.5, 2.4), (-0.2, 0, 0.8), lens=42)
    ctx.anchor(dict(brass=(-2.6, -0.3, 1.0), bronze=(-0.2, -0.3, 0.75), solder=(1.5, -0.6, 0.4), stainless=(3.05, -0.3, 1.2)))
    ctx.still()


def nail(loc, rust=0.0, rot=(0, 0, 0)):
    root = empty("nail", loc, rot=rot)
    m = mat("#8d99ae", 0.35, metal=0.8, sss=0) if rust < 0.3 else mat("#9c4a1a" if rust > 0.7 else "#b0703a", 0.9, sss=0)
    cyl(0.05, 1.3, (0, 0, 0), m, seg=12).parent = root
    cyl(0.12, 0.05, (0, 0, 0.65), m, seg=20).parent = root
    cone(0.05, 0.0, 0.12, (0, 0, -0.71), m, rot=(R(180), 0, 0), seg=12).parent = root
    return root


@asset("rust_tubes", size=(860, 560), samples=40, group=G)
def rust_tubes(ctx):
    kit.studio(scale=2.0)
    box((5.4, 0.9, 0.16), (0, 0, 0.7), MP("wood"), bevel=0.03)
    box((5.4, 0.9, 0.12), (0, 0, -1.2), MP("wood"), bevel=0.03)
    for x in (-2.6, 2.6):
        box((0.12, 0.8, 2.0), (x, 0, -0.25), MP("wood"), bevel=0.02)
    xs = [-1.9, -0.65, 0.65, 1.9]
    test_tube((xs[0], 0, -1.05), 2.8, 0.32, "#d8f0ff", 0.45, stopper=False)
    nail((xs[0], 0, -0.35), 0.75)
    test_tube((xs[1], 0, -1.05), 2.8, 0.32, None, stopper=True)
    rr = random.Random(2)
    for k in range(14):
        sphere(0.06, (xs[1] + rr.uniform(-0.18, 0.18), -0.02, -1.18 + rr.uniform(0, 0.25)), mat("#f8f9fa", 0.8, sss=0), seg=8, rings=6)
    sphere(0.22, (xs[1], 0, -0.6), mat("#f8f9fa", 0.95, sss=0.2), scale=(1, 1, 0.6), seg=16, rings=8)
    nail((xs[1], 0, 0.1), 0.0)
    test_tube((xs[2], 0, -1.05), 2.8, 0.32, "#d8f0ff", 0.55, stopper=True)
    cyl(0.29, 0.16, (xs[2], 0, 0.36), LIQ("#f4d35e", 0.8), seg=32)
    nail((xs[2], 0, -0.4), 0.0)
    test_tube((xs[3], 0, -1.05), 2.8, 0.32, "#d8f0ff", 0.4, stopper=True)
    nail((xs[3], 0, -0.4), 1.0)
    kit.camera((0, -9.0, 0.3), (0, 0, -0.2), lens=45)
    ctx.anchor(dict(t1=(xs[0], -0.35, -0.4), t2=(xs[1], -0.35, -0.4), t3=(xs[2], -0.35, -0.4), t4=(xs[3], -0.35, -0.4), oil=(xs[2], -0.35, 0.36), drier=(xs[1], -0.35, -1.1)))
    ctx.still()


@asset("ship_zinc", size=(900, 480), samples=40, group=G)
def ship_zinc(ctx):
    kit.studio(scale=3.0, top="#9ad1ff", bottom="#03406b")
    hull = mat("#c1121f", 0.4, coat=0.4)
    prism_xz([(-4.5, 1.2), (4.2, 1.2), (4.8, 2.6), (-4.8, 2.6)], 2.0, mat("#1d3557", 0.4, coat=0.4), bevel=0.05)
    prism_xz([(-4.2, -0.6), (3.6, -0.6), (4.2, 1.2), (-4.5, 1.2)], 2.0, hull, bevel=0.05)
    zn = mat("#b8c2cc", 0.35, metal=0.8, sss=0)
    for x in (-3.0, -1.2, 0.6, 2.4):
        box((0.9, 0.2, 0.45), (x, -1.05, 0.0), zn, bevel=0.06)
    box((14, 6, 0.1), (0, 0, 1.0), mat("#4cc9f0", 0.05, alpha=0.35, coat=0.9, sss=0), bevel=0)
    kit.camera((0, -12.0, 0.2), (0, 0, 0.8), lens=42)
    ctx.anchor(dict(zinc=(0.6, -1.15, 0.0), hull=(-2.0, -1.0, 0.6), water=(3.5, -1.2, 0.8)))
    ctx.still()


@asset("galvanised", size=(820, 500), samples=40, group=G)
def galvanised(ctx):
    kit.studio(scale=2.0)
    bench(12)
    gz = mat("#c9d1d9", 0.35, metal=0.85, sss=0)
    revolve([(0.0, 0.0), (0.85, 0.0), (1.05, 1.6), (1.1, 1.62), (1.0, 1.62), (0.8, 0.06), (0.0, 0.06)], gz, name="bin").location = (-1.6, 0, 0)
    curve([(-2.6, 0, 1.6), (-1.6, 0, 2.3), (-0.6, 0, 1.6)], 0.04, gz)
    for k in range(9):
        cyl(0.18, 2.4, (0.8 + k * 0.32, 0.4, 0.9), gz, rot=(R(90), 0, 0), seg=16)
    kit.camera((0, -8.0, 2.6), (0, 0, 0.8), lens=45)
    ctx.anchor(dict(bin=(-1.6, -0.9, 0.9), roof=(2.1, -0.8, 0.9)))
    ctx.still()


@asset("al_oxide", size=(800, 460), samples=40, group=G)
def al_oxide(ctx):
    kit.studio(scale=2.0)
    al = mat("#d0d6dc", 0.2, metal=0.9, sss=0)
    box((3.0, 1.4, 0.4), (-1.9, 0, 0), al, bevel=0.03)
    box((3.0, 1.4, 0.06), (-1.9, 0, 0.24), mat("#a8dadc", 0.1, alpha=0.5, coat=0.9, sss=0), bevel=0.01)
    fe = mat("#8d99ae", 0.35, metal=0.8, sss=0)
    box((3.0, 1.4, 0.4), (1.9, 0, 0), fe, bevel=0.03)
    rr = random.Random(3)
    rm = mat("#9c4a1a", 0.95, sss=0)
    for k in range(18):
        box((rr.uniform(0.2, 0.5), rr.uniform(0.2, 0.5), 0.05), (1.9 + rr.uniform(-1.2, 1.2), rr.uniform(-0.5, 0.5), 0.26 + rr.uniform(0, 0.25)), rm, rot=(rr.uniform(-0.5, 0.5), rr.uniform(-0.5, 0.5), rr.uniform(0, 3)), bevel=0.01)
    kit.camera((0, -6.6, 3.0), (0, 0, 0.0), lens=45)
    ctx.anchor(dict(al=(-1.9, -0.6, 0.3), rust=(1.9, -0.6, 0.4)))
    ctx.still()
