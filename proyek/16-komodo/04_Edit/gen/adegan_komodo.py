# adegan_komodo.py - the 9 Fusion scenes of "Kenapa Gigitan Komodo Mematikan?" (text-only narration, Adalah.67 look).
#   python3 adegan_komodo.py [n ...]  -> ../comp/adegan_NN.comp (+ _b/_c parts) and sfx/adegan_NN.json
# Local frames; card times come from kartu.json (naskah_komodo.py). Every asset sits in its own named group.
import os, sys
from gaya_komodo import *
import hewan_komodo as HK


# ------------------------------------------------------------------ helpers
def tpos(name, x, y, width, u, v, flip=False):
    """screen px of texture point (u, v) (0..1 of the cut-out) for an animal placed with feet at (x, y)"""
    inf = HK.info(name); sc = width / float(inf['w'])
    dx = (u - 0.5) * inf['w'] * sc
    return (x - dx if flip else x + dx), y - (inf['feet'] - v * inf['h']) * sc


def epos(name, x, y, width, j=0, flip=False):
    inf = HK.info(name); ex_, ey_, dm = inf['eyes'][j]
    return tpos(name, x, y, width, ex_ / float(inf['w']), ey_ / float(inf['h']), flip)


def kick(t0, tau=6.0):
    """0 before t0, jumps to 1 at t0 and decays (lunges, hits)"""
    return '(%s*exp(-max(time-%s,0)/%s))' % (on(t0), num(t0), num(tau))


def arc(t0, d):
    """0 -> 1 -> 0 hump between t0 and t0+d (hops)"""
    return 'sin(%s*pi)' % cl('(time-%s)/%s' % (num(t0), num(d)))


def eyes1(look=('0', '0'), lid='0.32', **kw):
    d = {'look': look, 'lid': lid}; d.update(kw); return [d]


def fnote(ko, tex, t0, t1=None):
    """small source line under the top edge (outside the camera move)"""
    ko.c.g('Sumber_Info')
    ko.img = ko.s.layer(ko.img, 'Sumber_%s' % tex[3:-4], tex, center=(0.5, py(205)), size=0.9,
                        blend='(0.9*%s%s)' % (ease(t0, 6), '' if t1 is None else '*' + outk(t1, 5)))


def bar(ko, grp, y, fill_tex, frac, t_track, t_fill, d_fill, t_end=None):
    """comparison bar: dark track fades in at t_track, coloured fill grows to `frac` of the length"""
    c = ko.c; s = ko.s; c.g(grp)
    bl = ease(t_track, 6) if t_end is None else '(%s*%s)' % (ease(t_track, 6), outk(t_end, 5))
    ko.img = s.layer(ko.img, grp + 'Jalur', 'bar_jalur.png', center=(0.5, py(y)), size=0.95, blend=bl)
    L = s.loader('L_' + grp + 'Isi', fill_tex)
    cv = bg(c, grp + 'Kanvas', 900, 110, alpha=0.0)
    e = ease(t_fill, d_fill)
    mk = c.add('RectangleMask', grp + 'Batas', {'MaskWidth': 900, 'MaskHeight': 110, 'UseFrameFormatSettings': 0,
                                                'PixelAspect': (1, 1), 'Center': Expr(P('(-0.5+%s*%s)' % (num(frac), e), '0.5'), (0.5, 0.5)),
                                                'Width': 1.0, 'Height': 1.3, 'SoftEdge': 0.0})
    n = merge(c, grp + 'IsiTampak', cv, L); c.set(n, 'EffectMask', Conn(mk))
    m = merge(c, grp + 'IsiM', ko.img, n, center=(0.5, py(y)), size=0.95); c.set(m, 'Blend', Expr(bl))
    ko.img = m


def germs(ko, grp, pts, t_in, gap=6, t_out=None, freeze=None, size=0.75, sfx='bloop'):
    """cartoon germs popping in one by one at screen px points, bobbing (bob stops at `freeze`)"""
    for j, (x, y) in enumerate(pts):
        t = t_in + j * gap
        tt = 'min(time,%d)' % freeze if freeze else 'time'
        cy = '(%s+%s)' % (num(py(y)), '0.006*sin(%s*0.21+%d)' % (tt, j * 2))
        cx = '(%s+%s)' % (num(px(x)), '0.004*sin(%s*0.17+%d)' % (tt, j * 3))
        sz = '(%s*%s%s)' % (num(size), pop_expr(t, 7), '' if t_out is None else '*(1-%s)' % ease(t_out + j, 5))
        ko.c.g(grp)
        ko.img = ko.s.layer(ko.img, '%s_%d' % (grp, j), 'dd_kuman_%d.png' % (j % 3), center=P(cx, cy), size=sz,
                            angle='(%s*sin(%s*0.13+%d))' % (num(8), tt, j))
        if sfx: ko.sfx(sfx, t, -16)


def tinted(ko, name, tex, x, y, size, t0, t1, rgb, grp):
    """PNG recoloured with a ColorCorrector gain (e.g. the blue drop as a green venom drop), pops in at t0"""
    c = ko.c; s = ko.s; c.g(grp)
    L = s.loader('L_' + name, tex); n = cc_tint(c, name + 'Warna', L, *rgb)
    sz = '(%s*%s%s)' % (num(size), pop_expr(t0, 7), '' if t1 is None else '*' + outk(t1, 4))
    m = merge(c, name + 'M', ko.img, n, center=(px(x), py(y)))
    c.set(m, 'Size', Expr(sz)); c.set(m, 'Blend', Expr(on(t0, t1)))
    c.set(m, 'Angle', Expr('(5*sin(time*0.2+%s))' % num(x % 7)))
    ko.img = m


def spin_layer(ko, name, tex, x, y, size, ang, t0, t1):
    ko.img = ko.s.layer(ko.img, name, tex, center=(px(x), py(y)), size='(%s*%s*%s)' % (num(size), pop_expr(t0, 7), outk(t1, 4)),
                        blend=on(t0, t1), angle=ang)


# ------------------------------------------------------------------ A01 hook: komodo walks in, buffalo panics
def a01():
    ko = Ko(1); c = ko.c
    ko.plate('p_latar_savana.jpg', focus=(0.47, 0.5), zoom=(1.0, 1.07), name='Latar_Savana')
    ko.atmos(cloud=0.2, dust=0.7)
    kx, ky, kw = 790, 1215, 400
    lid_k = Ko.blinks([22], base='(0.42*(1-%s))' % ease(50, 3))
    ko.animal('kerbau_rumput', 'Kerbau', kx, '(%d-42*%s)' % (ky, arc(50, 9)), kw,
              eyes=eyes1(look=('(-0.1-0.8*%s)' % ease(50, 4), '(0.5-0.6*%s)' % ease(50, 4)), lid=lid_k),
              body_ang=swing(51, 4, 10, 0.9), breathe=0.006, shadow=0.45)
    ex_, ey_ = epos('kerbau_rumput', kx, ky, kw)
    ko.doodle('Tanda_Seru', 'mk_seru.png', ex_ + 10, ey_ - 170, size=0.55, t0=51, grp='Tanda_Seru')
    ko.doodle('Keringat', 'dd_keringat.png', '(%s)' % num(px(ex_ - 60)), '(%s-0.02*%s)' % (num(py(ey_ - 60)), cl('(time-56)/14')),
              size=0.8, t0=56, grp='Keringat_Kerbau', how='fade', d=4)
    walk = '(%s+0.7*max(time-44,0))' % slide(0, 44, -520, 330)
    ko.animal('komodo_jalan', 'Komodo', walk, '(1645+%s)' % wob(5, 0.55), 980,
              eyes=eyes1(look=('0.75', '0.15'), lid=Ko.blinks([76], '0.5')),
              head=wob(3, 0.3), tail=wob(5, 0.21, 1), body_ang=wob(0.7, 0.55), breathe=0.0, shadow=0.6)
    ko.camera(zoom=('(1.02+0.04*%s)' % lin(0, 107),) * 2, shake_at=[(51, 0.006)])
    ko.vignette(0.75); ko.captions()
    ko.sfx('tanya', 0, -10); [ko.sfx('langkah', f, -15, 12) for f in (6, 20, 34)]
    ko.sfx('kaget', 50, -8); ko.sfx('tetes', 57, -14)
    return ko


# ------------------------------------------------------------------ A02 bite force: crocodile 252 N vs komodo 39 N
def a02():
    ko = Ko(2); c = ko.c
    ko.plate('p_latar_hutan.jpg', focus=(0.5, 0.55), zoom=(1.06, 1.12), blur=9, gain=0.72, name='Latar_Hutan')
    ko.atmos(cloud=0.0, dust=0.5)
    bx, by, bw = '(%s)' % slide(0, 12, 1800, 420), 1010, 1320
    sad = ease(178, 6)
    if 'buaya' in HK.H:
        ko.animal('buaya', 'Buaya', bx, by, bw, eyes=eyes1(look=('(0.2-0.3*%s)' % sad, '(0.1+0.6*%s)' % sad),
                                                        lid='(0.3+0.25*%s)' % sad),
                  body_ang='(%s)' % swing(30, 3, 8, 0.8), shadow=0.5)
        hx, hy = tpos('buaya', 420, by, bw, 0.89, 0.27)
        ko.doodle('Lingkar_Rahang', 'dd_lingkaran.png', hx, hy, size=0.75, t0=22, t1=60, how='wipe', d=8, grp='Lingkar_Rahang_Buaya')
    ko.label('Label_Buaya', 'lb_buaya.png', 205, 1040, t0=58, size=0.8)
    bar(ko, 'Bar_Buaya', 1110, 'bar_buaya.png', 1.0, 57, 62, 22)
    ko.doodle('Angka_252', 'lb_252.png', 540, 1112, size=0.8, t0=84, jitter=False, grp='Angka_252')
    ko.label('Label_Komodo', 'lb_komodo.png', 215, 1250, t0=120, size=0.8)
    bar(ko, 'Bar_Komodo', 1320, 'bar_komodo.png', 39 / 252.0, 120, 128, 14)
    ko.doodle('Angka_39', 'lb_39.png', 420, 1322, size=0.8, t0=144, jitter=False, grp='Angka_39')
    mx, my, mw = '(%s)' % slide(120, 12, -760, 490), 1965, 1100
    ko.animal('komodo_mulut', 'Komodo', mx, my, mw, eyes=eyes1(look=('(0.3-0.3*%s)' % sad, '(0.0+0.8*%s)' % sad),
                                                              lid=Ko.blinks([200], '(0.25+0.4*%s)' % sad)), shadow=0)
    ex_, ey_ = epos('komodo_mulut', 490, my, mw)
    ko.doodle('Keringat', 'dd_keringat.png', '(%s)' % num(px(ex_ - 70)), '(%s-0.02*%s)' % (num(py(ey_ - 50)), cl('(time-182)/14')),
              size=0.9, t0=182, grp='Keringat_Komodo', how='fade', d=4)
    ko.camera(zoom=('(1.02+0.03*%s)' % lin(0, 237),) * 2, center=('0.5', '(0.5-0.012*%s)' % ease(120, 30)), shake_at=[(30, 0.006)])
    ko.vignette(0.8); ko.captions()
    ko.sfx('whoosh', 0, -12); ko.sfx('gigit', 30, -8); ko.sfx('naik', 62, -12); ko.sfx('ding', 85, -10)
    ko.sfx('whoosh', 120, -12); ko.sfx('naik_pendek', 128, -14); ko.sfx('tetot', 146, -8); ko.sfx('tetes', 183, -14)
    return ko


# ------------------------------------------------------------------ A03 the bacteria myth
def a03():
    ko = Ko(3); c = ko.c
    ko.plate('p_latar_savana.jpg', focus=(0.62, 0.55), zoom=(1.08, 1.14), blur=6, gain=0.95, name='Latar_Savana')
    ko.atmos(cloud=0.15, dust=0.6)
    x, y, w = 60, 1750, 2000
    frz = '(1-%s)' % ease(100, 3)
    ko.animal('komodo_mulut', 'Komodo', x, y, w,
              eyes=eyes1(look=('(0.6-0.6*%s)' % ease(100, 4), '(0.2-0.2*%s)' % ease(100, 4)),
                         lid='(%s*(1-%s))' % (Ko.blinks([30], '0.4'), ease(100, 3)),
                         pupil='(1-0.25*%s+0.25*%s)' % (ease(100, 3), ease(140, 3))),
              breathe=0.006, shadow=0)
    # saliva drop falling from the open mouth
    sx, sy = tpos('komodo_mulut', x, y, w, 0.86, 0.55)
    ko.doodle('Air_Liur', 'dd_keringat.png', '(%s)' % num(px(sx)), '(%s-0.13*%s)' % (num(py(sy)), sm('(min(time,99)-40)/22')),
              size=0.9, t0=40, t1=140, grp='Air_Liur', how='fade', d=3, jitter=False)
    pts = [(430, 980), (880, 1000), (690, 1190), (470, 1320), (900, 1380)]
    germs(ko, 'Kuman', pts, 46, gap=6, t_out=141, freeze=99, size=0.85)
    c.g('Cap_Mitos')
    ko.img = ko.s.layer(ko.img, 'Cap_Mitos', 'cap_mitos.png', center=(0.5, py(1020)),
                        size='(1+0.9*(1-%s))' % ease(140, 5), blend='(%s*%s)' % (on(140), ease(140, 3)), angle='-9')
    ko.flash(140, peak=0.35, d=6)
    ko.camera(zoom=('(1.03+0.08*%s)' % cl('(min(time,99))/99'),) * 2, center=('(0.5-0.03*%s)' % cl('min(time,99)/99'), '0.5'),
              shake_at=[(140, 0.014)])
    ko.vignette(0.75); ko.captions()
    ko.sfx('tetes', 42, -14); ko.sfx('rewind', 99, -8); ko.sfx('stempel', 140, -4); ko.sfx('puff', 143, -12)
    return ko


# ------------------------------------------------------------------ A04 venom glands (Fry 2009)
def a04():
    ko = Ko(4); c = ko.c
    ko.plate('p_latar_hutan.jpg', focus=(0.35, 0.5), zoom=(1.05, 1.12), blur=12, gain=0.85, name='Latar_Hutan')
    ko.atmos(cloud=0.0, dust=0.6)
    x, y, w = 310, 1880, 1500
    look_x = '(0.0+0.55*%s-0.55*%s)' % (ease(106, 5), ease(165, 5))
    look_y = '(0.0+0.6*%s-0.6*%s)' % (ease(106, 5), ease(165, 5))
    ko.animal('komodo_kepala', 'Komodo', x, y, w, eyes=eyes1(look=(look_x, look_y), lid=Ko.blinks([70, 150], '0.42'), k=1.6),
              body_ang=wob(0.8, 0.12), breathe=0.004, shadow=0)
    jx, jy = 770, 1330
    ko.doodle('Lingkar_Rahang', 'dd_lingkaran.png', jx, jy, size=1.0, t0=20, t1=103, how='wipe', d=9, grp='Lingkar_Rahang')
    gx, gy = 780, 1350
    ko.doodle('Kelenjar_Bisa', 'dd_kelenjar.png', gx, gy, size='(1.1+0.04*sin(time*0.35))', t0=50, how='wipe', d=12,
              grp='Kelenjar_Bisa', jitter=False, blend='0.92')
    ko.doodle('Darah_1', 'dd_darah.png', 830, 850, size=0.8, t0=106, grp='Tetes_Darah', angle=6)
    ko.doodle('Darah_2', 'dd_darah.png', 960, 960, size=0.55, t0=116, grp='Tetes_Darah', angle=-8, k=4)
    ko.doodle('Panah_Turun', 'dd_panah_bawah.png', 660, '(%s-0.03*%s)' % (num(py(860)), sm('((time-165)%30)/22')), size=1.0,
              t0=163, grp='Panah_Tekanan')
    ko.camera(zoom=('(1+0.06*%s)' % lin(0, 215),) * 2, center=('(0.5-0.02*%s)' % lin(0, 215), '0.5'))
    ko.vignette(0.8); ko.captions(); fnote(ko, 'fn_fry.png', 6, 210)
    ko.sfx('magic', 20, -14); ko.sfx('sparkle', 50, -12); ko.sfx('bloop', 106, -12); ko.sfx('bloop', 116, -14)
    ko.sfx('turun', 163, -10)
    return ko


# ------------------------------------------------------------------ A05 serrated, iron-edged teeth (KCL 2024)
def a05():
    ko = Ko(5); c = ko.c
    ko.plate('p_latar_hutan.jpg', focus=(0.6, 0.5), zoom=(1.1, 1.16), blur=16, gain=0.45, sat=0.6, name='Latar_Gelap')
    ko.atmos(cloud=0.0, dust=0.45)
    x, y, w = 600, 1560, 1150
    ko.animal('tengkorak2', 'Tengkorak', '(%s)' % slide(0, 12, 1760, 600), y, w, eyes=None, body_ang='(1.2*sin(time*0.05))',
              breathe=0.0, shadow=0.35)
    tx, ty = tpos('tengkorak2', x, y, w, 0.17, 0.42)
    ko.doodle('Lingkar_Gigi', 'dd_lingkaran.png', tx, ty, size=0.95, t0=18, how='wipe', d=8, grp='Lingkar_Gigi')
    ko.doodle('Gigi_Besi', 'dd_gigi_besi.png', 820, 650, size='(0.75+0.02*%s*sin(time*0.5))' % on(92), t0=44, grp='Gigi_Besi_Zoom')
    ko.doodle('Label_Besi', 'lb_besi.png', 590, 560, size=0.85, t0=92, grp='Label_Besi', jitter=False)
    ko.doodle('Panah_Besi', 'dd_panah_kanan.png', 660, 630, size=0.45, t0=94, angle=-35, grp='Label_Besi', k=2)
    ko.flash(92, peak=0.22, d=6, color=(1, 0.75, 0.4))
    ko.camera(zoom=('(1+0.05*%s)' % lin(0, 147),) * 2)
    ko.vignette(0.9); ko.captions(); fnote(ko, 'fn_kcl.png', 88)
    ko.sfx('whoosh', 0, -12); ko.sfx('pop', 20, -16); ko.sfx('besi', 44, -10); ko.sfx('kling', 92, -10)
    return ko


# ------------------------------------------------------------------ A06 GIGIT. TARIK. ROBEK.
def a06():
    ko = Ko(6); c = ko.c
    ko.plate('p_latar_savana.jpg', focus=(0.62, 0.5), zoom=(1.08, 1.14), name='Latar_Savana')
    ko.atmos(cloud=0.18, dust=0.7)
    run = slide(62, 22, 790, 1450)
    hit = '(%s+%s+%s)' % (swing(2, 6, 8, 0.9), swing(21, 4, 8, 0.9), swing(40, 7, 8, 0.9))
    rx = '(%s+%s)' % (run, '22*(%s+%s)' % (kick(2), kick(40)))
    ko.animal('rusa_samping', 'Rusa', rx, '(1505-30*%s)' % arc(64, 10), 380,
              eyes=[{'look': ('-0.8', '0.1'), 'lid': '0'}, {'look': ('-0.8', '0.1'), 'lid': '0'}],
              body_ang=hit, shadow=0.45, blend=on(0, 108))
    ko.doodle('Cakar_1', 'dd_cakar.png', 860, 1380, size=0.7, t0=3, t1=58, angle=20, grp='Bekas_Gigitan')
    ko.doodle('Cakar_2', 'dd_cakar.png', 930, 1310, size=0.6, t0=40, t1=58, angle=35, grp='Bekas_Gigitan', k=3)
    ko.doodle('Garis_Laju', 'dd_laju.png', '(%s/%d-0.25)' % (run, W), py(1400), size=0.9, t0=64, t1=92, grp='Garis_Laju', angle=180)
    # LUKA DALAM + BISA: a blood drop plus a green venom drop where the bite was
    ko.doodle('Luka_Darah', 'dd_darah.png', 640, 1150, size=0.75, t0=60, t1=108, grp='Luka_Plus_Bisa', angle=-6)
    ko.doodle('Tanda_Plus', 'dd_silang.png', 770, 1180, size=0.38, t0=64, t1=108, grp='Luka_Plus_Bisa', angle=45, jitter=False)
    tinted(ko, 'Tetes_Bisa', 'dd_keringat.png', 890, 1160, 1.25, 68, 108, (0.45, 1.1, 0.25), 'Luka_Plus_Bisa')
    # the deer far away, getting weak
    ko.animal('rusa_samping', 'Rusa_Lemas', 880, 1185, 190,
              eyes=[{'look': ('0.3', '0.5'), 'lid': '0.68'}, {'look': ('-0.3', '0.5'), 'lid': '0.68'}],
              body_ang='(7*sin((time-108)*0.22))', shadow=0.35, blend=on(108))
    ko.doodle('Pusing', 'dd_pusing.png', 880, 1000, size='(0.55)', t0=112, grp='Pusing', angle='(time*6)', jitter=False)
    lx = '(250+150*%s-90*%s+150*%s)' % (kick(0), kick(19), kick(38))
    ko.animal('komodo_jalan', 'Komodo', lx, 1625, 1000,
              eyes=eyes1(look=('0.8', '0.1'), lid=Ko.blinks([90], '0.45')),
              head='(-11*%s+12*%s-11*%s+%s)' % (kick(0), kick(19), kick(38), wob(2, 0.3)), tail=wob(6, 0.25, 2),
              body_ang='(-2*%s+2*%s-2*%s)' % (kick(0), kick(19), kick(38)), breathe=0.0, shadow=0.6)
    ko.camera(zoom=('(1.04+0.04*%s)' % lin(0, 154),) * 2, shake_at=[(2, 0.012), (21, 0.006), (40, 0.014)])
    ko.flash(40, peak=0.3, d=6)
    ko.vignette(0.75); ko.captions(skip=(18,)); ko.word_pops(18, 3, 19)
    ko.sfx('gigit', 2, -6); ko.sfx('tarik', 20, -10); ko.sfx('robek', 39, -6); ko.sfx('lari', 62, -14, 30)
    ko.sfx('pusing', 110, -10)
    return ko


# ------------------------------------------------------------------ A07 SABAR + tongue tracking + the prey falls
def a07():
    ko = Ko(7); c = ko.c
    ko.plate('p_latar_savana.jpg', focus=(0.3, 0.55), zoom=(1.0, 1.06), name='Latar_Savana_A', t0=0, t1=98)
    ko.atmos(cloud=0.22, dust=0.7)
    x, y, w = 250, 1700, 1500
    ko.animal('komodo_rebahan', 'Komodo_Rebahan', x, y, w,
              eyes=eyes1(look=('0.5', '0.2'), lid=Ko.blinks([70], '0.62', d=12)), breathe=0.012, shadow=0.5, blend=on(0, 98))
    c.g('Jam_Sabar')
    jx, jy = 800, 830
    spin_layer(ko, 'Jam_Muka', 'dd_jam.png', jx, jy, 0.9, '0', 52, 98)
    spin_layer(ko, 'Jam_Jarum_Panjang', 'dd_jam_jarum_panjang.png', jx, jy, 0.9, '(-(time-52)*22)', 52, 98)
    spin_layer(ko, 'Jam_Jarum_Pendek', 'dd_jam_jarum_pendek.png', jx, jy, 0.9, '(-(time-52)*2)', 52, 98)
    # close-up: the tongue reads the air
    ko.plate('p_komodo_lidah_dekat.jpg', focus=(0.44, 0.42), zoom=(1.0, 1.1), name='Latar_Lidah', t0=98, t1=150, base=ko.img)
    ko.plate_eye('Lidah_Mata', 0.505, 0.305, 105, look=('0.7', '0.1'), lid=Ko.blinks([132], '0.35'))
    ko.doodle('Aroma_1', 'dd_aroma.png', '(%s/%d)' % (slide(102, 30, 900, 640), W), py(1180), size=0.9, t0=102, t1=150,
              how='wipe', d=10, grp='Aroma_Mangsa')
    ko.doodle('Aroma_2', 'dd_aroma.png', '(%s/%d)' % (slide(116, 30, 980, 720), W), py(1330), size=0.7, t0=116, t1=150,
              how='wipe', d=10, grp='Aroma_Mangsa', k=5)
    # wide: the deer falls, the komodo strolls in
    ko.plate('p_latar_savana.jpg', focus=(0.55, 0.5), zoom=(1.14, 1.18), name='Latar_Savana_C', t0=150, base=ko.img)
    ko.animal('rusa_samping', 'Rusa_Tumbang', 680, 1330, 380,
              eyes=[{'look': ('0', '0.3'), 'lid': '(0.6+0.4*%s)' % ease(160, 4)}, {'look': ('0', '0.3'), 'lid': '(0.6+0.4*%s)' % ease(160, 4)}],
              body_ang='(-84*%s)' % sm('(time-156)/10'), shadow=0.35, blend=on(150))
    ko.doodle('Debu_Jatuh', 'dd_debu.png', 560, 1300, size=0.95, t0=165, t1=198, grp='Debu_Jatuh', how='fade', d=4)
    ko.animal('komodo_jalan_lidah', 'Komodo_Datang', '(%s)' % slide(172, 26, -560, 250), '(1720+%s)' % wob(4, 0.55), 900,
              eyes=eyes1(look=('0.8', '0.2'), lid='0.42'), head=wob(3, 0.3), tail=wob(5, 0.22, 1), breathe=0.0, shadow=0.55,
              blend=on(150))
    ko.camera(zoom=('(1+0.03*%s)' % lin(0, 200),) * 2)
    ko.vignette(0.75); ko.captions()
    ko.sfx('tiktok', 52, -12, 46); ko.sfx('endus', 104, -12); ko.sfx('endus', 118, -12); ko.sfx('gedebuk', 165, -6)
    ko.sfx('langkah', 178, -15, 12); ko.sfx('langkah', 190, -15, 12)
    return ko


# ------------------------------------------------------------------ A08 the buffalo: dirty wallows (UQ 2013)
def a08():
    ko = Ko(8); c = ko.c
    ko.plate('p_latar_savana.jpg', focus=(0.4, 0.5), zoom=(1.1, 1.14), blur=5, name='Latar_Savana', t0=0, t1=36)
    ko.animal('kerbau_rumput', 'Kerbau', 560, 1640, 820, eyes=eyes1(look=('-0.2', '-0.4'), lid=Ko.blinks([20], '0.15'), k=2.4),
              size_mul='(0.85+0.15*%s)' % pop_expr(0, 9), shadow=0.5, blend=on(0, 36))
    ko.doodle('Tanda_Tanya', 'mk_tanya.png', 840, 860, size=0.6, t0=6, t1=36, grp='Tanda_Tanya', angle=10)
    ko.plate('p_kerbau_lumpur.jpg', focus=(0.5, 0.6), zoom=(1.0, 1.14), name='Latar_Kubangan', t0=36, t1=104, base=ko.img)
    for j, u in enumerate((0.462, 0.537)):
        ko.plate_eye('Kubangan_Mata%d' % (j + 1), u, 0.675, 55, look=('0', '-0.3'), lid=Ko.blinks([80], '0.2'), k=2.2)
    pts = [(300, 1460), (760, 1560), (520, 1700)]
    germs(ko, 'Kuman_Air', pts, 56, gap=8, t_out=101, size=0.7)
    ko.plate('p_kerbau_kubang.jpg', focus=(0.36, 0.42), zoom=(1.0, 1.06), name='Latar_Luka', t0=104, t1=155, base=ko.img)
    wx, wy = ko.plate_pt(0.30, 0.38)
    c.g('Luka_Infeksi')
    ko.img = ko.s.layer(ko.img, 'Luka_Darah', 'dd_darah.png', center=P(wx, wy), size='(0.5*%s)' % pop_expr(106, 6), blend=on(104, 155))
    ko.img = ko.s.layer(ko.img, 'Luka_Lingkar', 'dd_lingkaran.png', center=P(wx, wy),
                        size='(0.7+0.08*sin((time-108)*0.45))', blend='(%s*%s)' % (on(108, 155), ease(108, 5)))
    for j, (sx, sy) in enumerate(((120, 1560), (980, 1650))):
        tx, ty = '(%s)' % wx, '(%s)' % wy
        e = sm('(time-%d)/22' % (114 + 6 * j))
        cx = '(%s+(%s-%s)*%s)' % (num(px(sx)), tx, num(px(sx)), e)
        cy = '(%s+(%s-%s)*%s)' % (num(py(sy)), ty, num(py(sy)), e)
        ko.img = ko.s.layer(ko.img, 'Kuman_Masuk_%d' % j, 'dd_kuman_%d.png' % j, center=P(cx, cy),
                            size='(0.6*%s*(1-0.6*%s))' % (pop_expr(112 + 6 * j, 6), e), blend=on(112, 155))
    ko.plate('p_kerbau_kubang.jpg', focus=(0.68, 0.42), zoom=(1.08, 1.12), name='Latar_Kerbau_Wajah', t0=155, base=ko.img)
    ko.plate_eye('Wajah_Mata', 0.73, 0.34, 80, look=('(-0.5-0.3*%s)' % ease(160, 6), '0.5'), lid=Ko.blinks([200], '0.35'))
    mx, my, mw = '(%s)' % slide(156, 10, -700, 340), 1960, 960
    ko.animal('komodo_mulut', 'Komodo_Polos', mx, my, mw, eyes=eyes1(look=('0.2', '-0.9'), lid=Ko.blinks([192], '0')),
              shadow=0, blend=on(155))
    ex_, ey_ = tpos('komodo_mulut', 340, my, mw, 0.86, 0.45)
    ko.doodle('Silang_Liur', 'dd_silang.png', ex_, ey_, size=0.9, t0=168, grp='Silang_Liur', jitter=False)
    ko.camera(zoom=('(1+0.02*%s)' % lin(0, 212),) * 2)
    ko.vignette(0.75); ko.captions(); fnote(ko, 'fn_uq.png', 106, 210)
    ko.sfx('boing', 2, -10); ko.sfx('ciprat', 38, -10); ko.sfx('denyut', 110, -10); ko.sfx('denyut', 128, -12)
    ko.sfx('whoosh', 156, -12); ko.sfx('salah', 168, -10)
    return ko


# ------------------------------------------------------------------ A09 80 % meal, only in Indonesia, 3,400, loop stare
def a09():
    ko = Ko(9); c = ko.c
    ko.plate('p_latar_savana.jpg', focus=(0.4, 0.55), zoom=(1.04, 1.1), name='Latar_Savana', t0=0, t1=75)
    x, y, w = 560, 1720, 900
    ko.animal('komodo_berdiri', 'Komodo_Kenyang', x, y, w, eyes=eyes1(look=('0', '0.2'), lid=Ko.blinks([40], '0.45'), k=2.2),
              size_mul='(1+0.05*%s)' % ease(10, 24), breathe=0.018, shadow=0.55, blend=on(0, 75))
    bx, by = tpos('komodo_berdiri', x, y, w, 0.58, 0.74)
    ko.doodle('Perut', 'dd_perut.png', bx, by, size=0.85, t0=8, t1=75, how='wipe', d=10, grp='Perut_Kenyang')
    ko.doodle('Angka_80', 'lb_80.png', bx, by, size=0.9, t0=14, t1=75, grp='Angka_80', jitter=False)
    ko.plate('p_latar_padar.jpg', focus=(0.42, 0.5), zoom=(1.0, 1.1), name='Latar_Padar', t0=75, t1=229, base=ko.img)
    ko.atmos(cloud=0.12, dust=0.5)
    ko.doodle('Pin_Lokasi', 'dd_pin.png', 560, '(%s+0.006*sin(time*0.2))' % num(py(860)), size=0.8, t0=80, t1=151, grp='Pin_Lokasi', jitter=False)
    ko.label('Label_Padar', 'lb_padar.png', 560, 1000, t0=84, t1=151, size=0.95)
    ko.label('Label_TN', 'lb_tn.png', 560, 1062, t0=88, t1=151, size=0.9)
    ko.plate('p_latar_savana.jpg', focus=(0.5, 0.5), zoom=(1.12, 1.18), name='Latar_Kawanan', t0=151, t1=229, base=ko.img)
    spots = [(230, 1760, 440, 0), (790, 1810, 470, 1), (530, 1560, 300, 0), (880, 1470, 240, 1), (160, 1420, 210, 1),
             (630, 1350, 170, 0), (380, 1300, 140, 1), (830, 1285, 125, 0)]
    for j, (sx, sy, sw, fl) in enumerate(spots):
        t = 154 + 6 * j
        ko.animal('komodo_jalan', 'Komodo_Kawanan_%d' % (j + 1), sx, sy, sw, flip=bool(fl), eyes=None, breathe=0.0,
                  size_mul=pop_expr(t, 7), shadow=0.4, blend=on(t, 229))
        ko.sfx('pop', t, -16)
    ko.plate('p_latar_savana.jpg', focus=(0.5, 0.6), zoom=(1.1, 1.18), blur=7, name='Latar_Akhir', t0=229, base=ko.img)
    ko.animal('komodo_depan2', 'Komodo_Tatap', 540, 1800, 1000,
              eyes=[{'look': ('0.15', '-0.1'), 'lid': '0.36'}, {'look': ('-0.15', '-0.1'), 'lid': Ko.blinks([262], '0.36', d=8)}],
              size_mul='(1+0.12*%s)' % lin(229, 290), breathe=0.008, shadow=0.5, blend=on(229))
    ko.camera(zoom=('(1+0.03*%s)' % lin(0, 290),) * 2)
    ko.vignette(0.75); ko.captions(); fnote(ko, 'fn_smith.png', 4, 72); fnote(ko, 'fn_btnk.png', 155, 226)
    ko.sfx('kembung', 10, -10); ko.sfx('pop', 14, -12); ko.sfx('whoosh', 75, -12); ko.sfx('pin', 80, -10)
    ko.sfx('whoosh', 229, -14); ko.sfx('kedip', 262, -10)
    return ko


ALL = [a01, a02, a03, a04, a05, a06, a07, a08, a09]

if __name__ == '__main__':
    ks = [int(a) for a in sys.argv[1:]] or list(range(1, 10))
    for k in ks:
        ko = ALL[k - 1]().done()
        save_scene(ko.s, k)
