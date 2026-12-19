# xs.py - small helpers shared by the Xiaomi 17T Pro scene comps a01..a23 (on top of rest.py)
from rest import *

CAM_W = ([(0, (0, 0.2, 12.0))], [(0, (0, -0.4, 0))])    # standard wide framing: phone centre ~ y 810 px, bottom ~1375 px


def slide(t0, d, a, b):
    """eased a -> b between t0 and t0+d (expression string)"""
    return '(%s+(%s)*%s)' % (num(a), num(b - a), sm('(time-%s)/%s' % (num(t0), num(d))))


def swing(t0, amp=8.0, decay=18.0, w=0.28):
    return '(%s*%s*exp(-(time-%s)/%s)*sin((time-%s)*%s))' % (on(t0), num(amp), num(t0), num(decay), num(t0), num(w))


def blink(t0, period=30):
    return '(%s*iif(((time-%s)%%%d)<%d,1,0.25))' % (on(t0), num(t0), period, period // 2)


def live(s, img, grp, name, center, size, expr, color=(1, 1, 1), outline=0.06, blend=None, sizeexpr=None, canvas=None):
    """live Text+ (expression) merged onto img, with a soft dark outline; canvas=(w,h) draws it on a smaller canvas"""
    c = s.c; c.g(grp)
    if canvas:
        t = text(c, name, '', canvas[0], canvas[1], center=center if not isinstance(center, str) else (0.5, 0.5), size=size, color=color, expr=expr)
        if isinstance(center, str): c.set(t, 'Center', Expr(center, (0.5, 0.5)))
    else:
        t = label(s, name, '', center, size, color=color, expr=expr, sizeexpr=sizeexpr)
    if outline:
        c.set(t, 'Enabled2', 1); c.set(t, 'Thickness2', outline); c.set(t, 'Red2', 0); c.set(t, 'Green2', 0); c.set(t, 'Blue2', 0); c.set(t, 'Alpha2', 0.55)
    if img is None: return t
    m = merge(c, name + 'M', img, t)
    if blend is not None: c.set(m, 'Blend', Expr(blend) if isinstance(blend, str) else blend)
    return m


def caps_at(s, img, n, spans, y):
    """captions like rest.caps() but on another line (scenes where the bottom third is busy)"""
    return caps(s, img, n, spans, y)


def flash(s, img, t0, peak=0.85, d=8, grp='Kilat_Putih', color=(1, 1, 1)):
    c = s.c; c.g(grp)
    fl = bg(c, grp + 'Bg', W, H, color=color)
    m = merge(c, grp + 'M', img, fl); c.set(m, 'Blend', Expr('(%s*%s*exp(-(time-%s)/%s))' % (num(peak), on(t0), num(t0), num(d / 3.0))))
    return m


def fade_black(s, img, t0, t1, grp='Gelap'):
    c = s.c; c.g(grp)
    m = merge(c, grp + 'M', img, bg(c, grp + 'Bg', W, H)); c.set(m, 'Blend', Expr(sm('(time-%s)/%s' % (num(t0), num(t1 - t0)))))
    return m


def ring2d(s, img, grp, center, t0, period=24, n=3, gap=8, size=1.2, tex='ring_v.png', until=None):
    """2D rings radiating from a point (repeating)"""
    c = s.c; c.g(grp)
    for k in range(n):
        a = t0 + gap * k
        fr = '((time-%s)/%d-floor((time-%s)/%d))' % (num(a), period, num(a), period)
        op = '(%s*(1-%s))' % (on(a), fr)
        if until is not None: op = '(%s*%s)' % (op, cl('(%s-time)/5' % num(until)))
        img = s.layer(img, '%sRing%d' % (grp, k), tex, center=center, size='(%s*(0.2+%s))' % (num(size), fr), blend=op, apply='Screen')
    return img


def finish(s, img):
    s.c.g('Layar_Hitam_Akhir'); s.c.output(s.end(img))
