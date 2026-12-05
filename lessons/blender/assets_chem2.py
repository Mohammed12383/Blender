"""Chemistry units 3 (quantitative chemistry) and 4 (organic chemistry, crude oil)."""
import math
import random

import bpy

from . import kit
from .assets_lib import asset
from .kit import V, box, capsule, cone, cyl, empty, ico, mat, sphere, torus, curve, stripes_mat
from .bioprops import revolve
from .props import prism_xz, rock
from .physprops import MP, plus, minus, text3d, ground, cr, cloud
from .chemprops import (GL, LIQ, test_tube, beaker, conical_flask, bunsen, stand, clamp_arm, tripod, white_tile, bench,
                        lattice_ions, rock_lump, powder_pile, flame, fizz, molecule, chain, TET, ACOL)

R = math.radians
G = "chem2"


# ═══════════════════ unit 3: quantitative chemistry ═══════════════════
@asset("atom_balance", size=(820, 560), samples=40, group=G)
def atom_balance(ctx):
    kit.studio(scale=2.0)
    st = mat("#adb5bd", 0.3, metal=0.8, sss=0)
    cyl(0.9, 0.15, (0, 0, 0.07), MP("dark"), seg=48, bevel=0.04)
    cyl(0.1, 2.4, (0, 0, 1.3), st, seg=20)
    box((5.0, 0.16, 0.14), (0, 0, 2.5), st, bevel=0.04)
    cone(0.18, 0.0, 0.35, (0, -0.1, 2.35), mat("#e63946", 0.3), seg=16, rot=(R(180), 0, 0))
    for sx in (-1, 1):
        curve([(sx * 2.3, 0, 2.5), (sx * 2.3, 0, 1.6)], 0.02, st)
        cyl(0.95, 0.08, (sx * 2.3, 0, 1.55), st, seg=48, bevel=0.02)
    hm = mat(ACOL["H"], 0.3, coat=0.7, sss=0.1)
    k = 0
    for row in range(3):
        for col in range(4 - row % 2):
            sphere(0.2, (-2.3 - 0.6 + col * 0.4 + (row % 2) * 0.2, -0.1 + row * 0.1, 1.8 + row * 0.33), hm, seg=24, rings=12)
            k += 1
            if k >= 12:
                break
    sphere(0.55, (2.3, 0, 2.15), mat(ACOL["C"], 0.3, coat=0.7, sss=0.1), seg=32, rings=16)
    kit.camera((0, -9.2, 2.2), (0, 0, 1.6), lens=45)
    ctx.anchor(dict(h=(-2.3, -0.4, 2.0), c=(2.3, -0.6, 2.2), beam=(0, -0.2, 2.5)))
    ctx.still()


def _mol_models():
    """Book colours: black C, blue N, green Cl, red O, white H."""
    return dict(
        HCl=([("H", (-0.55, 0, 0)), ("Cl", (0.6, 0, 0))], [(0, 1, 1)]),
        H2O=([("O", (0, 0, 0)), ("H", (-0.85, 0, -0.6)), ("H", (0.85, 0, -0.6))], [(0, 1, 1), (0, 2, 1)]),
        NH3=([("N", (0, 0, 0.1)), ("H", (-0.9, -0.3, -0.45)), ("H", (0.9, -0.3, -0.45)), ("H", (0, 0.7, -0.5))], [(0, 1, 1), (0, 2, 1), (0, 3, 1)]),
        CH4=chain(1),
    )


@asset("ball_stick", size=(900, 380), samples=40, group=G)
def ball_stick(ctx):
    kit.studio(scale=2.2)
    ms = _mol_models()
    for k, nm in enumerate(("HCl", "H2O", "NH3", "CH4")):
        a, b = ms[nm]
        molecule(a, b, (-3.6 + k * 2.4, 0, 0), 0.85)
    kit.camera((0, -10.5, 1.2), (0, 0, 0), lens=45)
    ctx.anchor({nm: (-3.6 + k * 2.4, -0.8, 0) for k, nm in enumerate(("HCl", "H2O", "NH3", "CH4"))})
    ctx.still()


@asset("nacl_lattice", size=(620, 600), samples=40, group=G)
def nacl_lattice(ctx):
    kit.studio(scale=1.6)
    na = mat("#9d4edd", 0.3, coat=0.6, sss=0.1)
    cl = mat("#43aa8b", 0.3, coat=0.6, sss=0.1)
    st = mat("#ced4da", 0.4, sss=0)
    n = 3
    for i in range(n):
        for j in range(n):
            for k in range(n):
                p = ((i - 1) * 1.1, (j - 1) * 1.1, (k - 1) * 1.1)
                isna = (i + j + k) % 2 == 0
                sphere(0.26 if isna else 0.4, p, na if isna else cl, seg=32, rings=16)
                for d in range(3):
                    q = [i, j, k]; q[d] += 1
                    if q[d] < n:
                        a, b = V(p), V(((q[0] - 1) * 1.1, (q[1] - 1) * 1.1, (q[2] - 1) * 1.1))
                        c = cyl(0.04, 1.1, tuple((a + b) / 2), st, seg=8)
                        c.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    kit.camera((4.2, -6.4, 3.6), (0, 0, 0), lens=48)
    ctx.anchor(dict(na=(0, -1.1, 0), cl=(1.1, -1.1, 0)))
    ctx.still()


@asset("crucible_mg", size=(620, 640), samples=40, group=G)
def crucible_mg(ctx):
    kit.studio(scale=1.6)
    bench(8)
    tripod((0, 0, 0), 1.7)
    tri = mat("#f1e3c8", 0.7, sss=0)
    for k in range(3):
        a = k * 2.094
        curve([(0.6 * math.cos(a), 0.6 * math.sin(a), 1.72), (0.6 * math.cos(a + 2.094), 0.6 * math.sin(a + 2.094), 1.72)], 0.03, tri)
    revolve([(0.0, 0.0), (0.3, 0.0), (0.45, 0.55), (0.48, 0.58), (0.42, 0.58), (0.27, 0.05), (0.0, 0.05)], mat("#f8f9fa", 0.4, coat=0.5), name="cru").location = (0, 0, 1.6)
    cyl(0.5, 0.06, (0.15, 0, 2.28), mat("#f8f9fa", 0.4, coat=0.5), rot=(0, R(-14), 0), seg=40)
    sphere(0.22, (0, 0, 1.82), mat("#fffbe6", 0.2, emit="#ffffff", emit_strength=10, sss=0), scale=(1, 1, 0.5), seg=24, rings=12)
    bunsen((0, 0, 0), s=0.85, hot=True)
    kit.camera((0, -6.8, 1.9), (0, 0, 1.3), lens=48)
    ctx.anchor(dict(crucible=(0.35, -0.4, 1.95), lid=(0.4, -0.3, 2.3), flame=(0, -0.3, 1.2), mg=(0, -0.3, 1.85)))
    ctx.still()


@asset("mole_samples", size=(940, 440), samples=40, group=G)
def mole_samples(ctx):
    kit.studio(scale=2.4)
    bench(16)
    powder_pile((-3.6, 0, 0.0), 0.75, 0.55, "#1c1c1c")
    rr = random.Random(4)
    for k in range(40):
        box((0.12, 0.04, 0.04), (-1.3 + rr.uniform(-0.6, 0.6), rr.uniform(-0.4, 0.4), 0.05 + rr.uniform(0, 0.35) * (1 - abs(rr.uniform(-1, 1)))), mat("#8d99ae", 0.4, metal=0.7, sss=0), rot=(0, 0, rr.uniform(0, 3.14)), bevel=0)
    powder_pile((-1.3, 0, 0.0), 0.7, 0.3, "#6c757d")
    beaker((1.1, 0, 0.0), 0.6, 1.2, "#7fd1f0", 0.25)
    powder_pile((3.4, 0, 0.0), 0.75, 0.5, "#f8f9fa")
    kit.camera((0, -13.0, 2.6), (0, 0, 0.5), lens=50)
    ctx.anchor(dict(c=(-3.6, -0.7, 0.4), fe=(-1.3, -0.7, 0.3), water=(1.1, -0.7, 0.4), nacl=(3.4, -0.7, 0.4)))
    ctx.still()


@asset("coin_scale", size=(620, 520), samples=40, group=G)
def coin_scale(ctx):
    kit.studio(scale=1.4)
    box((2.4, 1.6, 0.5), (0, 0, 0.25), mat("#2b2d42", 0.35, coat=0.5), bevel=0.1)
    box((1.2, 0.05, 0.3), (0, -0.82, 0.28), mat("#0b132b", 0.3), bevel=0.02)
    text3d("1000.0", (0, -0.86, 0.28), 0.22, mat("#80ffdb", 0.2, emit="#80ffdb", emit_strength=4))
    cyl(0.9, 0.06, (0, 0.1, 0.55), MP("steel"), seg=48)
    gm = mat("#d4a843", 0.25, metal=0.9, sss=0)
    for k in range(14):
        cyl(0.3, 0.05, (0.1 * math.sin(k), 0.1 + 0.08 * math.cos(k), 0.6 + k * 0.055), gm, seg=32, bevel=0.01)
    kit.camera((0, -5.0, 1.8), (0, 0, 0.6), lens=50)
    ctx.still()


@asset("fe_s", size=(900, 420), samples=40, group=G)
def fe_s(ctx):
    kit.studio(scale=2.2)
    bench(14)
    powder_pile((-3.0, 0, 0.0), 0.8, 0.4, "#6c757d")
    powder_pile((-0.9, 0, 0.0), 0.65, 0.35, "#ffd60a")
    rock_lump((2.4, 0, 0.35), 0.6, "#2b2b2b", seed=6)
    from .bioprops import arrow3d
    arrow3d((0.3, -0.6, 0.5), (1.3, -0.6, 0.5), mat("#e63946", 0.3, emit="#ff4d6d", emit_strength=0.8), r=0.07)
    kit.camera((0, -9.0, 2.4), (0, 0, 0.3), lens=45)
    ctx.anchor(dict(fe=(-3.0, -0.7, 0.3), s=(-0.9, -0.6, 0.3), fes=(2.4, -0.6, 0.5)))
    ctx.still()


@asset("gas_cubes", size=(900, 420), samples=40, group=G)
def gas_cubes(ctx):
    kit.studio(scale=2.4)
    rr = random.Random(5)
    for k, (x, kind) in enumerate(((-3.0, "H"), (0.0, "O"), (3.0, "C"))):
        box((2.2, 2.2, 2.2), (x, 0, 0), mat("#e8f6ff", 0.05, alpha=0.18, coat=0.9, sss=0), bevel=0.05)
        for j in range(7):
            p = (x + rr.uniform(-0.75, 0.75), rr.uniform(-0.6, 0.6), rr.uniform(-0.75, 0.75))
            if kind == "H":
                molecule([("H", (-0.18, 0, 0)), ("H", (0.18, 0, 0))], [(0, 1, 1)], p, 0.6)
            elif kind == "O":
                molecule([("O", (-0.25, 0, 0)), ("O", (0.25, 0, 0))], [(0, 1, 2)], p, 0.45)
            else:
                molecule([("O", (-0.5, 0, 0)), ("C", (0, 0, 0)), ("O", (0.5, 0, 0))], [(0, 1, 2), (1, 2, 2)], p, 0.4)
    kit.camera((0, -10.5, 1.6), (0, 0, 0), lens=45)
    ctx.anchor(dict(h2=(-3.0, -1.1, 1.1), o2=(0.0, -1.1, 1.1), co2=(3.0, -1.1, 1.1)))
    ctx.still()


@asset("gas_syringe", size=(880, 460), samples=40, group=G)
def gas_syringe(ctx):
    kit.studio(scale=2.2)
    bench(14)
    conical_flask((-2.4, 0, 0), 0.9, "#e3f6ff", 0.4)
    rr = random.Random(2)
    for k in range(16):
        sphere(0.04, (-2.4 + rr.uniform(-0.4, 0.4), -0.1, 0.1 + rr.uniform(0, 0.5)), mat("#ffffff", 0.2, sss=0, coat=0.8), seg=8, rings=6)
    cyl(0.26, 0.2, (-2.4, 0, 1.85), mat("#e63946", 0.6), seg=24)
    curve([(-2.4, 0, 1.95), (-2.4, 0, 2.3), (-1.4, 0, 2.3), (-0.6, 0, 1.6)], 0.04, GL())
    cyl(0.4, 3.0, (1.0, 0, 1.6), mat("#e8f6ff", 0.05, alpha=0.3, coat=0.9, sss=0), rot=(0, R(90), 0), seg=32)
    for k in range(10):
        box((0.02, 0.02, 0.2), (-0.2 + k * 0.3, -0.41, 1.75), MP("dark"), bevel=0)
    cyl(0.36, 0.1, (1.2, 0, 1.6), MP("grey"), rot=(0, R(90), 0), seg=32)
    cyl(0.06, 1.8, (2.1, 0, 1.6), MP("grey"), rot=(0, R(90), 0), seg=12)
    stand((2.0, 0.8, 0), 2.2)
    kit.camera((0, -9.0, 2.0), (0, 0, 1.0), lens=45)
    ctx.anchor(dict(flask=(-2.4, -0.7, 0.4), syringe=(0.5, -0.5, 1.6), plunger=(1.2, -0.4, 1.6)))
    ctx.still()


@asset("titration", size=(620, 780), samples=48, group=G)
def titration(ctx):
    kit.studio(scale=2.2)
    bench(10)
    stand((-0.3, 0.6, 0), 6.0, base=(2.6, 1.6))
    clamp_arm((-0.7, 0.2, 4.6), 0.75)
    gl = GL()
    cyl(0.16, 4.6, (0, 0, 3.6), gl, seg=24)
    cyl(0.13, 3.0, (0, 0, 4.3), LIQ("#ffb3c6", 0.9), seg=24)
    for k in range(20):
        box((0.12 if k % 5 else 0.22, 0.01, 0.012), (0.05, -0.17, 1.6 + k * 0.22), MP("dark"), bevel=0)
    cone(0.16, 0.04, 0.4, (0, 0, 1.1), gl, seg=24)
    box((0.3, 0.06, 0.1), (0, -0.05, 1.2), MP("plastic_b"), bevel=0.02)
    cyl(0.03, 0.3, (0, 0, 0.8), gl, seg=12)
    white_tile((0, 0, 0.04), 2.2, 1.6)
    conical_flask((0, 0, 0.08), 0.55, "#ffd166", 0.35)
    cyl(0.07, 2.8, (1.5, 0, 1.4), gl, rot=(0, R(10), 0), seg=16)
    sphere(0.22, (1.48, 0, 1.2), gl, scale=(1, 1, 1.6), seg=24, rings=12)
    kit.camera((0, -9.2, 2.6), (0.1, 0, 2.4), lens=40)
    ctx.anchor(dict(burette=(0, -0.3, 3.4), tap=(0, -0.3, 1.2), flask=(0, -0.4, 0.4), tile=(0.8, -0.8, 0.05), pipette=(1.5, -0.3, 1.8), reading=(0.1, -0.3, 5.2)))
    ctx.still()


@asset("cuso4_conc", size=(860, 440), samples=40, group=G)
def cuso4_conc(ctx):
    kit.studio(scale=2.2)
    bench(14)
    for k, c in enumerate(("#d6ecff", "#90caf9", "#42a5f5", "#1565c0")):
        beaker((-3.0 + k * 2.0, 0, 0), 0.7, 1.4, c, 0.55)
    kit.camera((0, -9.4, 1.8), (0, 0, 0.6), lens=45)
    ctx.anchor({f"b{k}": (-3.0 + k * 2.0, -0.8, 0.5) for k in range(4)})
    ctx.still()


# ═══════════════════ unit 4: organic chemistry ═══════════════════
def _mol_asset(name, atoms_bonds, size=(560, 440), cam=7.0, s=1.0):
    def fn(ctx):
        kit.studio(scale=1.6)
        a, b = atoms_bonds()
        xs = [p[0] for _, p in a]; zs = [p[2] for _, p in a]
        cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
        molecule(a, b, (-cx * s, 0, -cz * s), s)
        span = max(max(xs) - min(xs), (max(zs) - min(zs)) * 1.45, 2.4) * s
        kit.camera((0.0, -(span * 2.1 + 2.2), span * 0.35), (0, 0, 0), lens=50)
        ctx.still()
    return fn


from .assets_lib import register_many
MOLS = [("methane_3d", lambda: chain(1)), ("ethane_3d", lambda: chain(2)), ("propane_3d", lambda: chain(3)), ("butane_3d", lambda: chain(4)),
        ("ethene_3d", lambda: chain(2, db=1)), ("propene_3d", lambda: chain(3, db=1)), ("ethanol_3d", lambda: chain(2, oh=True)),
        ("dibromoethane_3d", lambda: chain(2, br=(1, 2))), ("hexane_3d", lambda: chain(6)), ("hexene_3d", lambda: chain(6, db=1)), ("decane_3d", lambda: chain(10))]
register_many([dict(name=n, fn=_mol_asset(n, f), size=(640, 440), loop=None, bg=False, samples=40, group=G) for n, f in MOLS])


@asset("carbon_forms", size=(860, 460), samples=40, group=G)
def carbon_forms(ctx):
    kit.studio(scale=2.0)
    dm = mat("#d6f4ff", 0.05, alpha=0.55, coat=1.0, sss=0)
    cone(0.95, 0.0, 1.2, (-2.2, 0, -0.1), dm, seg=8, rot=(R(180), 0, 0))
    cone(0.95, 0.55, 0.45, (-2.2, 0, 0.73), dm, seg=8)
    gm = mat("#2b2d42", 0.3, metal=0.4, sss=0)
    for layer in range(3):
        for i in range(5):
            for j in range(3):
                x = 1.0 + i * 0.5 + (j % 2) * 0.25
                sphere(0.13, (x, j * 0.45 - 0.45, -0.8 + layer * 0.8), gm, seg=16, rings=8)
        box((2.8, 1.4, 0.02), (2.0, 0, -0.8 + layer * 0.8), mat("#495057", 0.4, alpha=0.4, sss=0), bevel=0)
    kit.camera((0, -8.2, 1.4), (0, 0, 0), lens=45)
    ctx.anchor(dict(diamond=(-2.2, -0.6, 0.3), graphite=(2.0, -0.6, 0.6)))
    ctx.still()


@asset("lpg_items", size=(860, 500), samples=40, group=G)
def lpg_items(ctx):
    kit.studio(scale=2.0)
    bench(12)
    cyl_m = mat("#e63946", 0.3, coat=0.6)
    revolve(cr([(0.0, 0.0), (0.9, 0.0), (1.0, 0.2), (1.0, 2.0), (0.7, 2.4), (0.25, 2.5), (0.0, 2.5)], 4), cyl_m, name="lpg").location = (-2.4, 0, 0)
    cyl(0.18, 0.4, (-2.4, 0, 2.7), MP("steel"), seg=24)
    torus(0.45, 0.07, (-2.4, 0, 2.6), MP("steel"))
    box((1.8, 1.2, 0.3), (0.6, 0, 0.15), MP("dark"), bevel=0.05)
    cyl(0.32, 0.12, (0.6, 0, 0.36), MP("steel"), seg=32)
    fl = mat("#5ab0ff", 0.2, emit="#4dabf7", emit_strength=6, alpha=0.8, sss=0)
    for k in range(10):
        a = k * 0.628
        cone(0.05, 0.0, 0.3, (0.6 + 0.25 * math.cos(a), 0.25 * math.sin(a), 0.56), fl, seg=8)
    box((0.35, 0.22, 1.0), (2.6, 0, 0.5), MP("plastic_b"), bevel=0.08)
    box((0.36, 0.24, 0.25), (2.6, 0, 1.12), MP("steel"), bevel=0.04)
    flame((2.6, 0, 1.25), 0.6, col="#ffb347")
    kit.camera((0, -9.0, 2.8), (0, 0, 0.9), lens=45)
    ctx.anchor(dict(cylinder=(-2.4, -1.0, 1.2), stove=(0.6, -0.6, 0.4), lighter=(2.6, -0.3, 0.8)))
    ctx.still()


@asset("bromine_test", size=(560, 620), samples=40, group=G)
def bromine_test(ctx):
    kit.studio(scale=1.4)
    test_tube((-0.6, 0, -1.2), 2.8, 0.32, "#d9822b", 0.5, stopper="#2b2d42")
    test_tube((0.6, 0, -1.2), 2.8, 0.32, "#f2f8fb", 0.5, stopper="#2b2d42")
    kit.camera((0, -6.6, 0.3), (0, 0, 0.1), lens=50)
    ctx.anchor(dict(alkane=(-0.6, -0.35, -0.6), alkene=(0.6, -0.35, -0.6)))
    ctx.still()


@asset("fossil_fuels", size=(900, 440), samples=40, group=G)
def fossil_fuels(ctx):
    kit.studio(scale=2.4)
    bench(14)
    rock_lump((-3.0, 0, 0.5), 0.7, "#151515", seed=8, metal=0.3)
    barrel = cyl(0.75, 1.8, (0.0, 0, 0.9), mat("#1d3557", 0.4, coat=0.4), seg=40, bevel=0.05)
    for z in (0.4, 1.4):
        torus(0.76, 0.04, (0.0, 0, z), MP("steel"))
    revolve(cr([(0.0, 1.0), (0.2, 0.6), (0.38, 0.2), (0.36, -0.15), (0.0, -0.35)]), mat("#111111", 0.1, coat=1.0, sss=0), name="drop").location = (0.0, -0.8, 1.2)
    cyl(0.5, 0.2, (3.0, 0, 0.1), MP("steel"), seg=32)
    fl = mat("#5ab0ff", 0.2, emit="#4dabf7", emit_strength=6, alpha=0.8, sss=0)
    cone(0.35, 0.0, 1.2, (3.0, 0, 0.8), fl, seg=24)
    kit.camera((0, -9.6, 2.0), (0, 0, 0.6), lens=45)
    ctx.anchor(dict(coal=(-3.0, -0.7, 0.6), oil=(0.0, -0.9, 0.9), gas=(3.0, -0.4, 0.9)))
    ctx.still()


@asset("oil_rig", size=(760, 760), samples=48, group=G)
def oil_rig(ctx):
    kit.studio(scale=3.0, key=900)
    layers = [(3.4, 4.0, "#4cc9f0", 0.35), (2.2, 3.4, "#c9b18f", 1), (0.6, 2.2, "#8d6e63", 1), (-0.8, 0.6, "#d4a373", 1), (-2.6, -0.8, "#6d4c41", 1)]
    for z0, z1, c, a in layers:
        box((8, 2, z1 - z0), (0, 0, (z0 + z1) / 2), mat(c, 0.7 if a == 1 else 0.05, sss=0, alpha=a, coat=0.3), bevel=0.0)
    oil = mat("#111111", 0.2, coat=0.8, sss=0)
    sphere(1.6, (0.5, -0.4, -0.15), oil, scale=(1.4, 0.5, 0.42), seg=48, rings=24)
    sphere(1.2, (0.5, -0.5, 0.3), mat("#ffe8a3", 0.3, alpha=0.7, sss=0), scale=(1.3, 0.45, 0.18), seg=48, rings=24)
    st = mat("#ffc300", 0.4, coat=0.4)
    for x in (-0.9, 0.9):
        cyl(0.12, 2.4, (x, -0.2, 4.6), st, seg=16)
    box((2.8, 1.6, 0.3), (0, 0, 5.9), MP("grey"), bevel=0.05)
    for x in (-0.6, 0.6):
        curve([(x, 0, 6.0), (0, 0, 7.6)], 0.05, st)
    cyl(0.06, 6.8, (0, -0.3, 2.8), MP("steel"), seg=12)
    kit.camera((0, -15.5, 2.4), (0, 0, 2.2), lens=40)
    ctx.anchor(dict(rig=(0, -1.0, 6.0), sea=(-2.8, -1.2, 3.7), cap=(-2.6, -1.1, 1.4), oil=(1.6, -1.1, -0.2), gas=(1.4, -1.1, 0.35), porous=(-2.6, -1.1, -0.2)))
    ctx.still()


FRACTIONS = ["refinery_gas", "gasoline", "naphtha", "kerosene", "diesel", "fuel_oil", "lubricating", "bitumen"]


@asset("fraction_column", size=(700, 780), samples=48, group=G)
def fraction_column(ctx):
    kit.studio(scale=3.2, key=900)
    H = 7.0
    col = cyl(1.1, H, (0, 0, H / 2 + 0.4), mat("#adb5bd", 0.4, metal=0.6, sss=0), seg=48, bevel=0.05)
    grad = [("#4dabf7", 0), ("#74c0fc", 1), ("#a9e34b", 2), ("#ffd43b", 3), ("#ffa94d", 4), ("#ff8787", 5), ("#e03131", 6), ("#9c1c1c", 7)]
    for i, (c, k) in enumerate(grad):
        z = H + 0.2 - i * 0.85
        torus(1.12, 0.05, (0, 0, z - 0.42), mat("#6c757d", 0.5, metal=0.6, sss=0))
        box((0.2, 2.24, 0.62), (0, -0.0, z), mat(c, 0.5, emit=c, emit_strength=0.4, sss=0), bevel=0.02).location = (-0.0, -1.1, z)
        curve([(1.1, 0, z), (2.4, 0, z), (2.6, 0, z - 0.3)], 0.12, mat("#868e96", 0.4, metal=0.6, sss=0))
        sphere(0.12, (2.6, 0, z - 0.45), mat(c, 0.2, emit=c, emit_strength=1.0, sss=0), seg=16, rings=8)
    box((2.6, 1.8, 1.4), (-2.6, 0, 0.7), mat("#495057", 0.5, metal=0.3, sss=0), bevel=0.08)
    hot = mat("#ffb703", 0.3, emit="#ff7b00", emit_strength=4, sss=0)
    for k in range(3):
        cone(0.18, 0.0, 0.5, (-3.3 + k * 0.6, -0.92, 0.5), hot, seg=12)
    curve([(-1.3, 0, 1.0), (-0.9, 0, 0.9)], 0.15, mat("#2b2b2b", 0.4, sss=0))
    ground(12, mat("#5c5146", 0.9, sss=0, coat=0), z=0)
    kit.camera((0.2, -16.0, 3.8), (0.2, 0, 3.8), lens=40)
    ctx.anchor({FRACTIONS[i]: (2.6, -0.2, H + 0.2 - i * 0.85 - 0.45) for i in range(8)} | dict(furnace=(-2.6, -1.0, 0.9), top=(0, -1.1, H + 0.3), bottom=(0, -1.1, 0.9)))
    ctx.still()


@asset("lab_distill", size=(880, 500), samples=40, group=G)
def lab_distill(ctx):
    kit.studio(scale=2.2)
    bench(14)
    stand((-3.2, 0.8, 0), 3.4)
    capsule(0.3, 2.4, (-2.0, 0, 1.9), GL())
    cyl(0.27, 0.7, (-2.0, 0, 1.0), LIQ("#5c3a1a", 0.95), seg=24)
    sphere(0.26, (-2.0, 0, 1.45), mat("#f1e3c8", 0.9, sss=0.1), scale=(1, 1, 0.8), seg=16, rings=8)
    cyl(0.04, 2.0, (-2.0, 0, 3.2), GL(), seg=12)
    sphere(0.07, (-2.0, 0, 2.3), mat("#e63946", 0.3, emit="#ff4d6d", emit_strength=0.6), seg=12, rings=6)
    curve([(-1.75, 0, 2.6), (-0.5, 0, 2.1), (0.6, 0, 1.6)], 0.05, GL())
    beaker((0.9, 0, 0), 0.7, 1.3, "#a5d8ff", 0.6)
    test_tube((0.9, 0, 0.2), 1.6, 0.18, "#ffe8a3", 0.3)
    bunsen((-2.0, 0, 0), s=0.75)
    for k, c in enumerate(("#fff3bf", "#ffd43b", "#f08c00", "#7c4a03")):
        test_tube((2.2 + k * 0.5, 0.3, 0.1), 1.4, 0.16, c, 0.35)
    kit.camera((0, -9.0, 2.4), (0, 0, 1.2), lens=42)
    ctx.anchor(dict(tube=(-2.0, -0.4, 1.2), wool=(-2.0, -0.4, 1.45), thermometer=(-2.0, -0.2, 2.6), collect=(0.9, -0.8, 0.6), fractions=(2.95, -0.3, 0.5)))
    ctx.still()


@asset("cracking_lab", size=(880, 480), samples=40, group=G)
def cracking_lab(ctx):
    kit.studio(scale=2.2)
    bench(14)
    stand((-3.4, 0.8, 0), 2.8)
    capsule(0.32, 3.0, (-1.8, 0, 1.6), GL(), rot=(0, R(88), 0))
    sphere(0.28, (-3.0, 0, 1.6), mat("#f1e3c8", 0.9, sss=0.1), scale=(1.5, 1, 0.9), seg=16, rings=8)
    rr = random.Random(3)
    for k in range(14):
        rock_lump((-1.6 + rr.uniform(-0.3, 0.3), rr.uniform(-0.15, 0.15), 1.5 + rr.uniform(0, 0.15)), 0.08, "#e9ecef", seed=k)
    cyl(0.25, 0.2, (-0.25, 0, 1.6), mat("#e63946", 0.6), rot=(0, R(90), 0), seg=24)
    curve([(-0.15, 0, 1.6), (0.9, 0, 1.7), (1.4, 0, 1.0), (1.8, 0, 0.55)], 0.045, GL())
    box((2.0, 1.4, 0.9), (2.2, 0, 0.45), GL(), bevel=0.05)
    box((1.9, 1.3, 0.7), (2.2, 0, 0.36), LIQ("#a8dadc", 0.6), bevel=0.03)
    test_tube((2.1, 0, 2.2), 1.8, 0.22, None, rim=False).rotation_euler = (R(180), 0, 0)
    bunsen((-1.6, 0, 0), s=0.85, hot=True)
    kit.camera((0, -9.4, 2.0), (-0.2, 0, 1.0), lens=42)
    ctx.anchor(dict(paraffin=(-3.0, -0.35, 1.6), catalyst=(-1.6, -0.35, 1.6), flame=(-1.6, -0.3, 1.1), gas=(2.1, -0.3, 1.2), trap=(-0.25, -0.3, 1.6)))
    ctx.still()


@asset("cracking_molecule", size=(900, 420), samples=40, group=G)
def cracking_molecule(ctx):
    kit.studio(scale=2.2)
    a, b = chain(5)
    molecule(a, b, (-5.6, 0, 0.3), 0.55)
    a, b = chain(3, db=1)
    molecule(a, b, (0.0, 0, 0.3), 0.55)
    a, b = chain(2, db=1)
    molecule(a, b, (3.4, 0, 0.3), 0.55)
    kit.camera((-0.6, -15.5, 1.6), (-0.6, 0, 0.3), lens=44)
    ctx.anchor(dict(pentane=(-3.8, -0.5, 0.3), propene=(0.8, -0.5, 0.3), ethene=(3.8, -0.5, 0.3)))
    ctx.still()
