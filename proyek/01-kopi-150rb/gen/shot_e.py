# Shot E (37.4-41.3 s, retimed to the ElevenLabs narration): POS screen fills the frame - "OMZET BULAN INI" bar chart, Kedai Senja Rp86 JT vs Kafe Jago Rp41 JT,
# badge "2x LIPAT". Pure 2D (one shape render + Text+), layout kept above the caption line (y 0.30).
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from lib import *

N = 115
ASP = H / float(W)          # 1.7778 : shape y = (v - 0.5) * ASP
BASE_V, TOP_V = 0.42, 0.70  # bar baseline / top of the tallest bar (Text+ coords)


def sy(v):
    return (v - 0.5) * ASP


def grow(t0, dur):
    """ease-out 0->1 (single x occurrence keeps the expression short)"""
    return '(1-(1-min(max((time-%s)/%s,0),1))^3)' % (num(t0), num(dur))


def build():
    c = Comp(N)
    base = bg(c, 'Scr', W, H, grad=[(0, (0.02, 0.09, 0.08, 1)), (0.55, (0.04, 0.17, 0.14, 1)), (1, (0.06, 0.22, 0.18, 1))],
              start=(0.5, 0.0), end=(0.5, 1.0))
    glow = bg(c, 'ScrGlow', W, H, grad=[(0, (0.30, 0.85, 0.60, 0.16)), (1, (0.30, 0.85, 0.60, 0.0))], gtype='Radial',
              start=(0.5, 0.60), end=(1.0, 0.60))
    cur = merge(c, 'GlowM', base, glow)
    scan = noise(c, 'Scan', W, H, scale=60, detail=1, contrast=1, c1=(0, 0, 0, 0), c2=(1, 1, 1, 0.025))
    c.set(scan, 'XScale', 3)
    c.set(scan, 'YScale', 90)
    c.set(scan, 'LockXY', 0)
    cur = merge(c, 'ScanM', cur, scan)

    hmax = (TOP_V - BASE_V) * ASP
    e1 = grow(6, 50)             # Kedai Senja 0 -> 86 (done f56, "dua kali lipat" f53-80)
    e2 = grow(6, 32)             # Kafe Jago 0 -> 41
    h2max = hmax * 41 / 86.0
    yb = sy(BASE_V)
    s = []
    for k in range(5):           # faint grid
        v = BASE_V + (k + 1) * (TOP_V - BASE_V) / 4.0
        s.append(rect(c, 'Grid%d' % k, 0, sy(v), 0.80, 0.0022, (0.85, 1.0, 0.92), opacity=0.10))
    bars = [('Senja', -0.17, hmax, e1, (0.30, 0.82, 0.52), (0.16, 0.50, 0.32)),
            ('Jago', 0.17, h2max, e2, (0.90, 0.33, 0.33), (0.55, 0.16, 0.18))]
    for nm, x, hm, e, col, side in bars:
        sd = rect(c, 'Side' + nm, x + 0.022, 0, 0.24, 0, side, radius=0.04)
        c.set(sd, 'Height', Expr('%s*%s' % (num(hm), e), 0))
        c.set(sd, 'Translate.Y', Expr('%s + 0.014 + %s*%s/2' % (num(yb), num(hm), e), yb))
        br = rect(c, 'Bar' + nm, x, 0, 0.24, 0, col, radius=0.04)
        c.set(br, 'Height', Expr('%s*%s' % (num(hm), e), 0))
        c.set(br, 'Translate.Y', Expr('%s + %s*%s/2' % (num(yb), num(hm), e), yb))
        hl = rect(c, 'Hi' + nm, x - 0.07, 0, 0.035, 0, (1, 1, 1), radius=1.0, opacity=0.22)
        c.set(hl, 'Height', Expr('max(%s*%s-0.05,0)' % (num(hm), e), 0))
        c.set(hl, 'Translate.Y', Expr('%s + %s*%s/2' % (num(yb), num(hm), e), yb))
        s += [sd, br, hl]
    s.append(rect(c, 'Axis', 0, yb - 0.002, 0.84, 0.006, (0.90, 0.97, 0.93), radius=1.0))
    cur = merge(c, 'ChartM', cur, srender(c, 'ChartR', smerge(c, 'ChartS', s), W, H, ss=8))

    T = [text(c, 'Title', 'OMZET BULAN INI', W, H, (0.5, 0.885), 0.060, 'Poppins', 'ExtraBold', (0.95, 0.98, 0.95), tracking=1.05,
              shadow=(0, -0.003, 4, 0.5)),
         text(c, 'Sub', 'perbandingan kedua kedai', W, H, (0.5, 0.848), 0.026, 'Poppins', 'Medium', (0.65, 0.85, 0.75)),
         text(c, 'L1', 'KEDAI SENJA', W, H, (0.33, 0.392), 0.032, 'Poppins', 'Bold', (0.92, 0.97, 0.94)),
         text(c, 'L2', 'KAFE JAGO', W, H, (0.67, 0.392), 0.032, 'Poppins', 'Bold', (0.92, 0.97, 0.94))]
    for nm, u, val, e, col in (('V1', 0.33, 86, e1, YELLOW), ('V2', 0.67, 41, e2, (0.98, 0.90, 0.86))):
        topv = '%s + %s*%s' % (num(BASE_V), num((TOP_V - BASE_V) * val / 86.0), e)
        t = text(c, nm, 'Rp0 JT', W, H, (u, BASE_V + 0.03), 0.050, 'Poppins', 'ExtraBold', col,
                 expr='Text(string.format("Rp%%d JT", floor(%d*%s+0.5)))' % (val, e), shadow=(0, -0.003, 4, 0.6))
        c.set(t, 'Center', Expr('Point(%s, %s + 0.032)' % (num(u), topv), (u, BASE_V + 0.03)))
        T.append(t)
    for k, t in enumerate(T):
        cur = merge(c, 'T%d' % k, cur, t)
    b = badge(c, 'Lipat', '2x LIPAT', (0.33, 0.80), 51, N + 20, w=0.34, h=0.075, size=0.052)
    cur = merge(c, 'BadgeM', cur, b)
    # slow push-in on the whole screen
    cur = xform(c, 'Push', cur, center=(0.5, 0.5), size=Anim([(0, 1.0), (N - 1, 1.06)], 'linear'))
    g = bloom(c, cur, gain=0.35, threshold=0.78, size=18)
    vig = vignette(c, 0.32)
    c.output(merge(c, 'VigM', g, vig))
    return c


if __name__ == '__main__':
    c = build()
    print(c.save('/mnt/project-files/resolve-anim/comps/shot_e.comp'), len(c.tools), 'tools')
