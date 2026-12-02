"""Biology cast: Kurayya (red blood cell host) and the doctor, in many poses x expressions."""
from . import kit, bioprops
from .assets_lib import register_many


def _kur(pose, expr, brow, prop=None):
    def fn(ctx):
        kit.studio(scale=1.2)
        bioprops.kurayya(expr=expr, pose=pose, brow=brow, prop=prop)
        kit.camera((0, -7.6, 0.4), (0, 0, 0.1), lens=60)
        ctx.still()
    return fn


def _doc(pose, expr, brow):
    def fn(ctx):
        kit.studio(scale=1.2)
        bioprops.doctor(expr=expr, pose=pose, brow=brow)
        kit.camera((0, -7.9, 1.45), (0, 0, 1.45), lens=60)
        ctx.still()
    return fn


KUR = [("idle", "smile"), ("wave", "open"), ("present", "open"), ("point", "grin"), ("cheer", "grin"), ("think", "smile"), ("surprise", "oh"),
       ("shrug", "sad"), ("explain", "open"), ("hold", "smile"), ("idle", "happy"), ("point", "open"), ("present", "smile"), ("wave", "grin")]
items = [dict(name=f"kur_{p}_{e}", fn=_kur(p, e, "worried" if e in ("sad",) else "up"), size=(480, 560), loop=None, bg=False, samples=40, group="biocast") for p, e in KUR]
items.append(dict(name="kur_o2_grin", fn=_kur("idle", "grin", "up", "o2"), size=(520, 560), loop=None, bg=False, samples=40, group="biocast"))
DOC = [("present", "open"), ("point", "smile"), ("explain", "open"), ("think", "smile"), ("cheer", "grin"), ("wave", "open"), ("hold", "smile"),
       ("idle", "smile"), ("pointup", "open"), ("surprise", "oh"), ("shrug", "sad"), ("present", "smile")]
items += [dict(name=f"doc_{p}_{e}", fn=_doc(p, e, "worried" if e == "sad" else "up"), size=(420, 600), loop=None, bg=False, samples=40, group="biocast") for p, e in DOC]
register_many(items)
