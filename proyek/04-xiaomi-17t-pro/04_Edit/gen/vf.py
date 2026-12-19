# vf.py - camera viewfinder used by adegan 10 + 11: photo stack (900x1600 canvas) -> UI -> clipped -> placed with bezel
from xs import *

VS, VY = 0.78, 820                     # viewfinder scale and centre (px)
TY = 0.357                             # zoom target height on the photo canvas (Fusion y), see prep_x.s10


def vpt(cx, cy):
    """photo-canvas coords -> screen Fusion coords"""
    return (0.5 + (cx - 0.5) * 900 * VS / 1080.0, py(VY - (cy - 0.5) * 1600 * VS))


def zl(s, name, tex, zk, Z, TP='0.5', pivot_first=False):
    """zoom layer: texture zk (centred on the target) shown at zoom Z with the target at canvas height TP (expression)"""
    c = s.c; L = s.loader('L_' + name, tex)
    if pivot_first:   # the 1x photo has the target at TY: zoom about it, then shift it to TP
        return c.add('Transform', name + 'Xf', {'Input': Conn(L), 'Pivot': (0.5, TY), 'Center': Expr(P('0.5', '(0.5+%s-%s)' % (TP, num(TY))), (0.5, 0.5)),
                                                'Size': Expr('(%s/%s)' % (Z, num(zk)))})
    return c.add('Transform', name + 'Xf', {'Input': Conn(L), 'Center': Expr(P('0.5', TP), (0.5, 0.5)), 'Size': Expr('(%s/%s)' % (Z, num(zk)))})


def viewfinder(s, img, photo, focus_t=None, lock_t=None):
    c = s.c; c.g('Viewfinder_UI')
    ph = merge(c, 'UiM', photo, s.loader('L_ui', 'a10_ui.png'))
    vf = clip(s, 'Layar', 900, 1600, ph, (0.5, 0.5))
    img = place(s, img, 'Layar', vf, (0.5, py(VY)), VS)
    img = s.layer(img, 'Bezel', 'a10_bezel.png', center=(0.5, py(VY)), size=VS)
    return img


def zoom_pill(s, img, Zexpr, t0=0):
    c = s.c; c.g('Angka_Zoom'); p = vpt(0.5, 1 - 230 / 1600.0)
    img = s.layer(img, 'ZoomPill', 'zoom_pill.png', center=p, size=0.95)
    txt = 'Text((%s<9.95) and string.format("%%.1fx", %s) or string.format("%%.0fx", %s))' % (Zexpr, Zexpr, Zexpr)
    return live(s, img, 'Angka_Zoom', 'ZoomTxt', p, 0.05, txt, color=(1, 0.77, 0), outline=0)
