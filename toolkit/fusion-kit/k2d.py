# k2d.py - 2D helpers shared by the 4-video job (entrances, clip canvases, live numbers, flashes, wipes).
from k3d import *


def slide(t0, d, a, b):
    """eased a -> b between t0 and t0+d (expression string)"""
    return '(%s+(%s)*%s)' % (num(a), num(b - a), sm('(time-%s)/%s' % (num(t0), num(max(d, 1)))))


def swing(t0, amp=8.0, decay=18.0, w=0.28):
    return '(%s*%s*exp(-(time-%s)/%s)*sin((time-%s)*%s))' % (on(t0), num(amp), num(t0), num(decay), num(t0), num(w))


def blink(t0, period=30):
    return '(%s*iif(((time-%s)%%%d)<%d,1,0.25))' % (on(t0), num(t0), period, period // 2)


def outk(t1, d=5):
    """1 -> 0 starting d frames before t1"""
    return '(1-%s)' % sm('(time-%s)/%s' % (num(t1 - d), num(d)))


def inout(t0, t1=None, d=6, dout=5):
    """0 -> 1 eased from t0 (d frames), back to 0 ending at t1"""
    e = sm('(time-%s)/%s' % (num(t0), num(d)))
    return e if t1 is None else '(%s*%s)' % (e, outk(t1, dout))


def shake(t0, amp=0.012, d=8):
    return '(%s*%s*exp(-(time-%s)/%s)*sin((time-%s)*2.6))' % (on(t0), num(amp), num(t0), num(d / 3.0), num(t0))


def steps(expr, n):
    """quantise a 0..1 expression into n steps (choppy, e-ink style)"""
    return '(floor(%s*%d)/%d)' % (expr, n, n)


def pop(s, img, grp, name, tex, center, t0, t1=None, size=1.0, dur=8, out=5, blend=None, angle=None, apply=None):
    """PNG pops in at t0 (elastic), shrinks away before t1"""
    c = s.c; c.g(grp)
    sz = '(%s*%s%s)' % (num(size) if not isinstance(size, str) else size, pop_expr(t0, dur), '' if t1 is None or not out else '*' + outk(t1, out))
    bl = blend if blend is not None else on(t0, t1)
    return s.layer(img, name, tex, center=center, size=sz, blend=bl, angle=angle, apply=apply)


def fadein(s, img, grp, name, tex, center, t0, t1=None, size=1.0, d=6, dy=0.0, dx=0.0, blend=1.0, apply=None, angle=None):
    """PNG fades in at t0 while sliding by (dx, dy) Fusion units into place; fades out before t1"""
    c = s.c; c.g(grp)
    e = sm('(time-%s)/%s' % (num(t0), num(d)))
    if isinstance(center, str):
        cen = center
    else:
        cen = P('(%s+%s*(1-%s))' % (num(center[0]), num(dx), e), '(%s+%s*(1-%s))' % (num(center[1]), num(dy), e))
    bl = '(%s*%s%s)' % (num(blend), e, '' if t1 is None else '*' + outk(t1, 5))
    return s.layer(img, name, tex, center=cen, size=size, blend=bl, apply=apply, angle=angle)


def clip(s, name, w, h, fg, center, size=1.0):
    """fg merged onto a transparent w x h canvas, cropped: whatever leaves the canvas is cut off"""
    c = s.c
    cv = bg(c, name + 'Canvas', w, h, alpha=0.0)
    m = merge(c, name + 'Clip', cv, fg)
    c.set(m, 'Center', Expr(center, (0.5, 0.5)) if isinstance(center, str) else center)
    if size != 1.0: c.set(m, 'Size', Expr(size) if isinstance(size, str) else size)
    return c.add('Crop', name + 'Crop', {'Input': Conn(m), 'XSize': w, 'YSize': h})


def place(s, img, name, node, center=(0.5, 0.5), size=1.0, blend=None, angle=None, apply=None):
    c = s.c; m = merge(c, name + 'M', img, node, apply=apply)
    if center != (0.5, 0.5): c.set(m, 'Center', Expr(center, (0.5, 0.5)) if isinstance(center, str) else center)
    if size != 1.0: c.set(m, 'Size', Expr(size) if isinstance(size, str) else size)
    if blend is not None: c.set(m, 'Blend', Expr(blend) if isinstance(blend, str) else blend)
    if angle is not None: c.set(m, 'Angle', Expr(angle) if isinstance(angle, str) else angle)
    return m


def live(s, img, grp, name, center, size, expr, color=(1, 1, 1), font='Poppins', style='Bold', blend=None, sizeexpr=None,
         outline=None, tracking=None, anchor=0):
    """live Text+ (expression text) merged onto img"""
    c = s.c; c.g(grp)
    t = text(c, name, '', W, H, center=center if not isinstance(center, str) else (0.5, 0.5), size=size, color=color, expr=expr,
             font=font, style=style, tracking=tracking, anchor=anchor)
    if isinstance(center, str): c.set(t, 'Center', Expr(center, (0.5, 0.5)))
    if sizeexpr: c.set(t, 'Size', Expr(sizeexpr))
    if outline:
        th, col, a = outline
        for k, v in (('Enabled2', 1), ('Thickness2', th), ('Red2', col[0]), ('Green2', col[1]), ('Blue2', col[2]), ('Alpha2', a)): c.set(t, k, v)
    if img is None: return t
    m = merge(c, name + 'M', img, t)
    if blend is not None: c.set(m, 'Blend', Expr(blend) if isinstance(blend, str) else blend)
    return m


def numfmt(val_expr, fmt='%d', thousands=False, suffix='', prefix=''):
    """Text() expression for a counting number. Fusion's iif() only returns numbers (an iif between strings shows
    nothing - tested 2026-12-04), so thousands=True assumes the value is >= 1000 ("3.000"); use two layers switched by a
    numeric Blend for a count that crosses 1000 (gaya.count)."""
    v = 'floor(%s)' % val_expr
    if thousands:
        body = 'string.format("%%d.%%03d", floor(%s/1000), %s%%1000)' % (v, v)
    else:
        body = 'string.format("%s", %s)' % (fmt, v)
    return 'Text(%s..%s..%s)' % (lua_str(prefix), body, lua_str(suffix))


def flash(s, img, t0, peak=0.85, d=8, grp='Kilat', color=(1, 1, 1)):
    c = s.c; c.g(grp)
    fl = bg(c, grp + 'Bg', W, H, color=color)
    m = merge(c, grp + 'M', img, fl); c.set(m, 'Blend', Expr('(%s*%s*exp(-(time-%s)/%s))' % (num(peak), on(t0), num(t0), num(d / 3.0))))
    return m


def fade_to(s, img, t0, t1, color=(0, 0, 0), grp='Gelap'):
    c = s.c; c.g(grp)
    m = merge(c, grp + 'M', img, bg(c, grp + 'Bg', W, H, color=color)); c.set(m, 'Blend', Expr(sm('(time-%s)/%s' % (num(t0), num(t1 - t0)))))
    return m


def fade_from(s, img, t0, t1, color=(0, 0, 0), grp='Terang'):
    c = s.c; c.g(grp)
    m = merge(c, grp + 'M', img, bg(c, grp + 'Bg', W, H, color=color)); c.set(m, 'Blend', Expr('(1-%s)' % sm('(time-%s)/%s' % (num(t0), num(t1 - t0)))))
    return m


def ring2d(s, img, grp, center, t0, tex, period=24, n=3, gap=8, size=1.2, until=None, apply='Screen'):
    """2D rings radiating from a point (repeating)"""
    c = s.c; c.g(grp)
    for k in range(n):
        a = t0 + gap * k
        fr = '((time-%s)/%d-floor((time-%s)/%d))' % (num(a), period, num(a), period)
        op = '(%s*(1-%s))' % (on(a), fr)
        if until is not None: op = '(%s*%s)' % (op, cl('(%s-time)/5' % num(until)))
        img = s.layer(img, '%sRing%d' % (grp, k), tex, center=center, size='(%s*(0.2+%s))' % (num(size), fr), blend=op, apply=apply)
    return img


def wipe_mask(s, name, x_expr, soft=0.004, angle=0, w=2.4, h=4.0):
    """rectangle mask whose LEFT edge sits at x_expr (Fusion x): everything right of it is inside"""
    c = s.c
    return c.add('RectangleMask', name, {'MaskWidth': W, 'MaskHeight': H, 'UseFrameFormatSettings': 0, 'PixelAspect': (1, 1),
                                          'Center': Expr(P('(%s+%s)' % (x_expr, num(w / 2.0)), '0.5'), (0.5, 0.5)), 'Width': w, 'Height': h,
                                          'SoftEdge': soft, 'Angle': angle})


def mmerge(s, name, bgimg, fgimg, mask, blend=None, center=None, size=None):
    """Merge whose result only shows inside `mask` (EffectMask on the Merge): fg appears inside the mask only"""
    c = s.c; m = merge(c, name, bgimg, fgimg); c.set(m, 'EffectMask', Conn(mask))
    if blend is not None: c.set(m, 'Blend', Expr(blend) if isinstance(blend, str) else blend)
    if center is not None: c.set(m, 'Center', Expr(center, (0.5, 0.5)) if isinstance(center, str) else center)
    if size is not None: c.set(m, 'Size', Expr(size) if isinstance(size, str) else size)
    return m


def finish(s, img):
    s.c.g('Layar_Hitam_Akhir'); s.c.output(s.end(img))
