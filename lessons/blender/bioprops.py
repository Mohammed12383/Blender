"""Biology helpers: revolve/metaball builders, tissue materials, the red-blood-cell mascot (Kurayya) and the doctor."""
import math
import random

import bmesh
import bpy

from . import kit, chars
from .kit import V, box, capsule, cone, cyl, empty, ico, mat, sphere, torus, curve, tex_mat

R = math.radians


# ───────────────────────── materials ─────────────────────────
def M(name):
    return {
        "muscle": lambda: mat("#d9414f", 0.42, sss=0.3, coat=0.45),
        "muscle_in": lambda: mat("#b8303d", 0.5, sss=0.25, coat=0.2),
        "red": lambda: mat("#e3263a", 0.3, sss=0.35, coat=0.6),
        "blue": lambda: mat("#3a62d8", 0.32, sss=0.2, coat=0.6),
        "valve": lambda: mat("#fff1cf", 0.45, sss=0.25, coat=0.3),
        "fat": lambda: mat("#ffd24a", 0.55, sss=0.2, coat=0.2),
        "lung": lambda: mat("#ff9cb0", 0.55, sss=0.35, coat=0.25),
        "cart": lambda: mat("#e9f1f7", 0.45, sss=0.25, coat=0.3),
        "nucleus": lambda: mat("#6a35a8", 0.38, sss=0.25, coat=0.4),
        "leaf": lambda: mat("#4caf50", 0.5, sss=0.25, coat=0.25),
        "stem": lambda: mat("#3d8b3d", 0.55, sss=0.2, coat=0.1),
        "petal": lambda: mat("#ff5fa2", 0.45, sss=0.4, coat=0.3),
        "anther": lambda: mat("#ffc21a", 0.5, sss=0.2, coat=0.3),
        "white": lambda: mat("#ffffff", 0.45, sss=0.05),
        "ink": lambda: mat(kit.INK, 0.3, coat=0.5, sss=0),
        "glass": lambda: mat("#d9f2ff", 0.03, sss=0, alpha=0.28, coat=0.9),
        "skin": lambda: mat("#f2b9a0", 0.45, sss=0.35, coat=0.15),
    }[name]()


def radial_mat(c_in="#ff7f8c", c_out="#e3263a", r0=0.15, r1=0.62, rough=0.3, sss=0.4, coat=0.6, axis="Z"):
    """Colour by distance from the object's local axis (pale centre of a red blood cell, nucleus halos...)."""
    m = bpy.data.materials.new("rad")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    a1, a2 = {"Z": ("X", "Y"), "Y": ("X", "Z"), "X": ("Y", "Z")}[axis]
    nt.links.new(sep.outputs[a1], cmb.inputs["X"])
    nt.links.new(sep.outputs[a2], cmb.inputs["Y"])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    nt.links.new(cmb.outputs["Vector"], ln.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = r0
    ramp.color_ramp.elements[0].color = kit.hexc(c_in)
    ramp.color_ramp.elements[1].position = r1
    ramp.color_ramp.elements[1].color = kit.hexc(c_out)
    nt.links.new(ln.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    for k, v in (("Roughness", rough), ("Subsurface Weight", sss), ("Coat Weight", coat)):
        kit._set(bsdf, k, v)
    kit._set(bsdf, "Subsurface Radius", (0.12, 0.06, 0.04))
    return m


def smooth(o):
    if o.type == "MESH":
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        o.data.update()
    return o


def revolve(profile, m=None, segs=64, name="rev", loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    """Spin a (r, z) profile around the Z axis."""
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in profile]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=segs, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return kit._fin(o, m, loc=loc, rot=rot, scale=scale)


def rbc_profile(R0=1.0, c0=0.207, c1=2.003, c2=-1.123, n=28, thick=1.0):
    """Evans-Fung biconcave disc profile (top surface then bottom), axis = Z."""
    top, bot = [], []
    for i in range(n + 1):
        th = (math.pi / 2) * i / n
        rho = math.sin(th)
        z = 0.5 * math.sqrt(max(0.0, 1 - rho * rho)) * (c0 + c1 * rho ** 2 + c2 * rho ** 4) * thick
        top.append((rho * R0, z * R0))
        bot.append((rho * R0, -z * R0))
    return top + bot[::-1][1:]


def rbc(r=1.0, m=None, loc=(0, 0, 0), rot=(0, 0, 0), c0=0.207, thick=1.0, segs=64, name="rbc"):
    o = revolve(rbc_profile(r, c0=c0, thick=thick), m or M("red"), segs, name, loc, rot)
    return o


def blob(elems, m, res=0.06, name="blob", thresh=0.6):
    """Metaball union converted to a smooth mesh. elems: dicts with co, r, s=(sx,sy,sz), type, rot (euler deg), neg."""
    mb = bpy.data.metaballs.new(name)
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = thresh
    o = bpy.data.objects.new(name, mb)
    bpy.context.collection.objects.link(o)
    for e in elems:
        el = mb.elements.new(type=e.get("type", "ELLIPSOID"))
        el.co = e["co"]
        el.radius = e.get("r", 1.0)
        sx, sy, sz = e.get("s", (1, 1, 1))
        el.size_x, el.size_y, el.size_z = sx, sy, sz
        el.stiffness = e.get("stiff", 2.0)
        if e.get("rot"):
            el.rotation = kit.Euler(tuple(R(a) for a in e["rot"])).to_quaternion()
        if e.get("neg"):
            el.use_negative = True
    for ob in bpy.context.view_layer.objects:
        ob.select_set(False)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.view_layer.objects.active
    o.name = name
    if o.data.materials:
        o.data.materials[0] = m
    else:
        o.data.materials.append(m)
    return smooth(o)


def tube(pts, r, m, res=16, name="tube", taper=None):
    c = curve(pts, r, m, name=name, res=res)
    return c


def arrow3d(a, b, m, r=0.06, head=0.18):
    a, b = V(a), V(b)
    d = (b - a)
    L = d.length
    u = d.normalized()
    body = cyl(r, L - head, a + u * (L - head) / 2, m, seg=20)
    body.rotation_euler = u.to_track_quat("Z", "Y").to_euler()
    hd = cone(r * 2.6, 0, head, b - u * head / 2, m, seg=24)
    hd.rotation_euler = u.to_track_quat("Z", "Y").to_euler()
    return body, hd


def label_dot(loc, m=None, r=0.05):
    return sphere(r, loc, m or mat("#ffd23f", 0.3, emit="#ffd23f", emit_strength=1.0), seg=12, rings=8)


# ═════════════════════════ Kurayya: the red-blood-cell host ═════════════════════════
def kurayya(expr="smile", pose="idle", brow="up", look=(0, 0), prop=None):
    """A plump biconcave red blood cell standing up (disc plane = XZ, facing -Y) with arms, sneakers and a face."""
    root = empty("Kurayya")
    body_m = radial_mat("#ff6f7e", "#e2233a", 0.1, 0.7, rough=0.28, sss=0.45, coat=0.7)
    disc = rbc(1.0, body_m, (0, 0, 0), (R(90), 0, 0), c0=0.62, thick=1.05, segs=96, name="kbody")
    disc.parent = root
    # glossy rim highlight
    hl = sphere(0.13, (-0.55, -0.42, 0.62), mat("#ffffff", 0.2, emit="#ffffff", emit_strength=0.6, sss=0), scale=(1.4, 0.4, 0.6), seg=16, rings=8)
    hl.rotation_euler = (0, R(-35), 0)
    hl.parent = root
    kit.face(root, -0.34, eye_dx=0.2, eye_z=0.1, eye_r=0.12, expr=expr, brow=brow, scale=1.15, mouth_z=-0.17, look=look, blush="#ff9eb5")
    skin = mat("#d61f33", 0.3, sss=0.3, coat=0.5)
    glove = mat("#ffffff", 0.45, sss=0.05)
    P = {
        "idle": ((0, 14), (0, 14)), "wave": ((0, 14), (0, 155)), "point": ((0, 14), (80, 35)), "cheer": ((0, 150), (0, 150)),
        "think": ((0, 14), (125, 25)), "present": ((60, 50), (60, 50)), "surprise": ((10, 120), (10, 120)), "explain": ((50, 50), (95, 25)),
        "shrug": ((20, 65), (20, 65)), "hold": ((70, 14), (70, 14)),
    }[pose]
    chars._arm(root, "L", (-0.98, 0, -0.05), 0.42, 0.1, skin, glove, P[0])
    chars._arm(root, "R", (0.98, 0, -0.05), 0.42, 0.1, skin, glove, P[1])
    shoe = mat("#2a6fdb", 0.35, coat=0.5)
    for x in (-0.33, 0.33):
        chars._leg(root, x, -0.88, 0.22, 0.11, skin, shoe)
    if prop == "o2":
        b = sphere(0.32, (1.25, -0.2, 1.05), mat("#57b8ff", 0.15, sss=0.2, coat=0.8), seg=32, rings=16)
        b.parent = root
        s = curve([(1.25, -0.2, 0.73), (1.15, -0.25, 0.4), (1.05, -0.2, 0.15)], 0.01, M("white"))
        s.parent = root
    return root


# ═════════════════════════ the doctor (lab coat, hijab, stethoscope) ═════════════════════════
def doctor(expr="smile", pose="idle", brow="up", look=(0, 0)):
    root = empty("doc")
    skin = mat("#e9b48c", 0.42, sss=0.25)
    coat = mat("#fbfcff", 0.6, sss=0.06, coat=0.1)
    body = cone(0.68, 0.44, 1.4, (0, 0, 0.8), coat, seg=48)
    body.parent = root
    # scrubs collar + lapels
    v = cone(0.3, 0.0, 0.5, (0, -0.33, 1.27), mat("#2bb3a3", 0.6), seg=3, rot=(R(-12), 0, R(180)), scale=(1, 0.35, 1))
    v.parent = root
    for sx in (-1, 1):
        lp = box((0.14, 0.04, 0.7), (sx * 0.17, -0.5, 1.12), coat, rot=(R(-14), R(sx * 14), 0), bevel=0.02)
        lp.parent = root
    pk = box((0.22, 0.03, 0.18), (0.3, -0.62, 0.7), mat("#e9edf5", 0.6), rot=(R(-14), 0, 0), bevel=0.02)
    pk.parent = root
    for i, c in enumerate(("#e63946", "#2a6fdb")):
        pen = cyl(0.022, 0.2, (0.24 + i * 0.07, -0.62, 0.83), mat(c, 0.4), rot=(R(-14), 0, 0), seg=10)
        pen.parent = root
    neck = cyl(0.2, 0.2, (0, 0, 1.52), skin, seg=24)
    neck.parent = root
    head = sphere(0.64, (0, 0, 2.05), skin, scale=(1.0, 0.94, 0.98), seg=64, rings=32)
    head.parent = root
    nose = sphere(0.075, (0, -0.6, 1.93), skin, seg=16, rings=10)
    nose.parent = root
    chars._kid_face(root, expr, brow, look, "maryam")
    # hijab (teal) framing the face
    hj = mat("#1f9e8f", 0.75, sss=0.05, coat=0.0)
    shell = sphere(0.72, (0, 0.17, 2.1), hj, scale=(1.0, 0.95, 1.0), seg=64, rings=32)
    shell.parent = root
    drape = cone(0.66, 0.5, 0.5, (0, 0.14, 1.66), hj, seg=48)
    drape.parent = root
    trim = torus(0.62, 0.04, (0, -0.42, 2.05), mat("#9be3d8", 0.5), rot=(R(90), 0, 0), scale=(0.82, 0.86, 1))
    trim.parent = root
    # stethoscope
    st = mat("#2b2d42", 0.35, coat=0.4)
    tube_pts = [(-0.32, -0.42, 1.42), (-0.28, -0.62, 1.1), (-0.05, -0.7, 0.86), (0.18, -0.66, 0.95)]
    curve(tube_pts, 0.025, st).parent = root
    curve([(0.32, -0.42, 1.42), (0.3, -0.6, 1.12), (0.18, -0.66, 0.95)], 0.025, st).parent = root
    chest = cyl(0.08, 0.04, (0.18, -0.7, 0.9), mat("#c9ced6", 0.25, metal=0.7), rot=(R(80), 0, 0), seg=24)
    chest.parent = root
    a = chars.POSES[pose]
    chars._arm(root, "L", (-0.52, 0, 1.38), 0.5, 0.15, coat, skin, a[0], hand_r=0.17)
    chars._arm(root, "R", (0.52, 0, 1.38), 0.5, 0.15, coat, skin, a[1], hand_r=0.17)
    sh = mat("#2b2d42", 0.45, coat=0.3)
    for x in (-0.22, 0.22):
        s = sphere(0.16, (x, -0.35, 0.06), sh, scale=(1.0, 1.7, 0.45), seg=20, rings=10)
        s.parent = root
    return root
