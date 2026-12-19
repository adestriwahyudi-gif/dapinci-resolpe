# adegan.py - the 16 scenes of Video 3 (Samsung Galaxy Z TriFold), style "Lipatan Premium" (gaya.py).
#   python adegan.py            -> all scenes;   python adegan.py 3 7   -> scenes 3 and 7
# Each scene follows 02_Storyboard/storyboard.md. Word cues come from the VO alignment (g.w('kata')).
# Phone identity (SAMSUNG on the back) stays hidden until scene 14.
import sys
from gaya import *

FOLD = dict(aA=180, aC=-180)


def pxu(z):
    """screen pixels per scene unit at distance z (35 mm)"""
    return 1920 / (2 * z * TH35)


# ============================================================================ 1  hook
def a01():
    g = Pg(1); w = g.w; s = g.s
    cv = g.cover('HP', [(0, 'home')])
    aC = [(36, -180), (48, -112), (64, -112), (78, -180)]
    aA = [(42, 180), (52, 140), (58, 140), (68, 180)]
    rig = g.trifold('HP', aA=aA, aC=aC, cover=cv, rot=(3, [(0, 148), (177, 198)], 0))
    cm = g.cam([(0, (0, 0, 16.5)), (177, (0, 0, 14.5))], [(0, (0, -0.73, 0)), (177, (0, -0.64, 0))])
    r = g.render([rig], cm, halo=0.15, refl=(-1.5, 0.11, rig))
    g.sfx('switch', 48, -14); g.sfx('switch', 78, -14)
    g.sheen(r, 16, d=26)
    g.img = fade_from(s, g.img, 0, 8, grp='Masuk_Dari_Gelap')
    t = w('Amerika')
    g.fade('ChipAmerika', 's01_usa.png', (0.5, py(250)), max(t - 2, 0), 162, dy=-0.012); g.sfx('click5', t, -16)
    t = w('seharga')
    L = w('ludes')
    g.unfold('KartuHarga', 's01_harga.png', (0.5, py(1480)), t - 2, L - 2, d=10); g.sfx('ding11', t + 6, -16)
    # stock bar draining while a minute timer runs
    c = g.c; mn = w('menit')
    g.fade('StokBg', 's01_bar_bg.png', (0.5, py(1330)), L, 162, grp='Stok_Habis')
    pr = sm('(time-%s)/%s' % (num(L), num(mn - L + 4)))
    Lf = s.loader('L_StokIsi', 's01_bar_fill.png')
    cr = c.add('Crop', 'StokIsiPotong', {'Input': Conn(Lf), 'XSize': Expr('max(1,760*(1-%s))' % pr), 'YSize': 40})
    g.img = place(s, g.img, 'StokIsi', cr, center=P('((160+380*(1-%s))/1080)' % pr, num(py(1330))), blend='(%s*%s)' % (sm('(time-%s)/6' % num(L)), outk(162, 5)))
    g.fade('StokLabel', 's01_stok.png', (px(160 + 52), py(1280)), L, 162, grp='Stok_Habis')
    v = '(299*%s)' % pr
    g.live('Timer', (px(920), py(1282)), 0.042, 'Text(string.format("%02d:%02d", floor(' + v + '/60), floor(' + v + ')%60))',
           color=SILVER, blend='(%s*%s)' % (sm('(time-%s)/6' % num(L)), outk(162, 5)), anchor=1, grp='Stok_Habis')
    g.sfx('tick', L, -20, 1.6)
    g.cap(1, L + 2, 162)
    t = w('hitungan') + 3
    g.pop('Ludes', 's01_ludes.png', (px(790), py(990)), t, 163, size=0.62, angle=-12); g.sfx('stamp2', t, -10)
    g.tri_out()
    return g.done()


# ============================================================================ 2  6,5" -> 10"
def a02():
    g = Pg(2); w = g.w
    scr = g.screens('HP', [(0, 'home')]); cv = g.cover('HP', [(0, 'home')])
    tc0 = w('dibuka') + 2; ta0 = tc0 + 16
    aC = [(tc0, -180), (tc0 + 14, 0)]; aA = [(ta0, 180), (ta0 + 14, 0)]
    roty = [(0, 166), (62, 166), (tc0, 360)]
    rig = g.trifold('HP', aA=aA, aC=aC, scr=scr, cover=cv, rot=(0, roty, 0))
    cm = g.cam([(0, (0, 0, 12.5)), (tc0 - 2, (0, 0, 12.5)), (ta0 + 20, (0, 0, 21.5))],
               [(0, (0, -0.33, 0)), (tc0 - 2, (0, -0.33, 0)), (ta0 + 20, (0, -0.37, 0))])
    r = g.render([rig], cm, halo=0.14)
    g.sfx('wh1', 60, -16); g.sfx('switch', tc0 + 12, -12); g.sfx('switch', ta0 + 12, -12)
    # 6,5" diagonal on the cover screen
    t = w('6,5'); te = 64
    p0 = g.atpx(g.wpt('HP', 'M', cover_pt(70, 90), t), t); p1 = g.atpx(g.wpt('HP', 'M', cover_pt(930, 2140), t), t)
    g.line('Diagonal65', p0, p1, t - 3, d=10, tex='line_g.png', t1=te)
    g.fade('Label65', 's02_65.png', (px(905), py(760)), t + 4, te, dx=0.02)
    g.fade('ChipLuar', 's02_luar.png', (px(905), py(880)), t + 8, te, dx=0.02)
    g.sfx('click5', t, -16)
    # hinge badges while it opens (follow the camera pull-back)
    g.fade('Buka1', 's02_b1.png', g.trackpx((PW / 2, 1.5, 0), 0, -70), tc0 + 9, w('10') - 2, d=5); g.sfx('pop5', tc0 + 9, -18)
    g.fade('Buka2', 's02_b2.png', g.trackpx((-PW / 2, 1.5, 0), 0, -70), ta0 + 9, w('10') - 2, d=5); g.sfx('pop5', ta0 + 9, -18)
    g.cap(2, w('dibuka') - 2, w('kayak') - 2)
    # 10" diagonal over the whole inner screen
    t = w('10'); tb = ta0 + 20
    q0 = g.atpx(g.wpt('HP', 'A', front_pt('A', BZ + 40, BZ + 40), tb), tb); q1 = g.atpx(g.wpt('HP', 'C', front_pt('C', 1000 - BZ - 40, TXH - BZ - 40), tb), tb)
    g.line('Diagonal10', q0, q1, t - 3, d=12, tex='line_g.png')
    g.fade('Label10', 's02_10.png', (px(190), py(410)), t + 2, dx=-0.02)
    g.fade('ChipDalam', 's02_dalam.png', (px(190), py(528)), t + 6, dx=-0.02)
    g.sfx('spark7', t - 2, -18)
    # tablet outline around the open phone
    t = w('kayak')
    g.fade('Tablet', 's02_tablet.png', (0.5, py(882)), t, size=1.26, d=8)
    g.unfold('KataTablet', 's02_tabletw.png', (0.5, py(1340)), w('tablet') - 2, d=10)
    g.sfx('ding12', w('tablet'), -16)
    g.sweep_out()
    g.tri_in()
    return g.done()


# ============================================================================ 3  3,9 mm thin
def a03():
    g = Pg(3); w = g.w
    scr = g.screens('HP', [(0, 'home')])
    rig = g.trifold('HP', 0, 0, scr=scr, rot=([(0, -12), (34, -88)], 0, 0), layers=12)
    tz0, tz1 = w('tebalnya') - 4, w('3,9') + 12
    cm = g.cam([(0, (0, 0, 21)), (tz0, (0, 0.2, 21)), (tz1, (-1.5, 0.05, 4.9))],
               [(0, (0, -0.75, 1.5)), (tz0, (0, -0.55, 1.5)), (tz1, (-1.5, -0.25, 1.5))])
    r = g.render([rig], cm, halo=0.12)
    g.sfx('wh1', 6, -16); g.sfx('zoom', tz0, -16)
    g.fade('SaatTerbuka', 's03_buka.png', (0.5, py(240)), w('terbuka'), w('masih') - 2, dy=-0.01)
    # measurement on the edge of the left panel
    tm = tz1 + 2
    top = g.atpx(g.wpt('HP', 'A', (-0.155, -1.5, TA / 2), tm), tm); bot = g.atpx(g.wpt('HP', 'A', (-0.155, -1.5, -TA / 2), tm), tm)
    x = top[0]; t = w('3,9')
    g.line('UkurAtas', (x - 170, top[1]), (x + 170, top[1]), t - 2, d=8, tex='line_g.png')
    g.line('UkurBawah', (x - 170, bot[1]), (x + 170, bot[1]), t, d=8, tex='line_g.png')
    g.line('UkurTegak', (x + 190, top[1] - 26), (x + 190, bot[1] + 26), t + 4, d=6, tex='line_g.png')
    g.unfold('Label39', 's03_39.png', (px(x), py(top[1] - 170)), t + 4, d=10)
    g.sfx('beep8', t, -18)
    # comparison bars
    t = w('masih')
    g.wipe('BarHPIni', 's03_bar_tf.png', 90, 1150, t, d=14)
    g.wipe('BarAir', 's03_bar_air.png', 90, 1330, w('iPhone') - 4, d=14)
    g.cap(1, w('tipis') - 2)
    g.sweep_out()
    g.sweep_in()
    return g.done()


# ============================================================================ 4  three apps
def a04():
    g = Pg(4); w = g.w
    ta = [w('aplikasi'), w('aplikasi') + 9, w('berdampingan')]
    scr = g.screens('HP', [(0, 'home'), (ta[0], {'A': 'apps', 'M': 'home', 'C': 'home'}),
                           (ta[1], {'A': 'apps', 'M': 'apps', 'C': 'home'}), (ta[2], 'apps')])
    rig = g.trifold('HP', 0, 0, scr=scr, rot=(6, -14, 0))
    cm = g.cam([(0, (0.3, 0.2, 22.5)), (145, (-0.3, 0.1, 21.0))], [(0, (0, -0.55, 0)), (145, (0, -0.5, 0))])
    r = g.render([rig], cm, halo=0.14)
    for i, (p, t) in enumerate(zip('AMC', ta)):
        cx = {'A': -PW, 'M': 0, 'C': PW}[p]
        top = world(panel_pt(p, (0, 1.5, 0)), (6, -14, 0))
        g.fade('App%d' % i, 's04_app%d.png' % i, g.trackpx(top, 0, -70), t, d=5, dy=-0.01); g.sfx('pop5', t, -18)
    g.cap(1, w('rasanya') - 2)
    tp = [w('pegang'), w('tiga', 2), w('HP')]
    for i, (p, t) in enumerate(zip('AMC', tp)):
        bot = world(panel_pt(p, (0, -1.5, 0)), (6, -14, 0))
        g.pop('Siluet%d' % i, 's04_ph%d.png' % i, g.trackpx(bot, 0, 170), t, size=0.9); g.sfx('click3', t, -16)
    g.sheen(r, w('sekaligus'), d=20)
    g.sweep_out()
    g.sweep_in()
    return g.done()


# ============================================================================ 5  wrong fold order
def a05():
    g = Pg(5); w = g.w
    tg = w('HP-nya'); tw = w('peringatan') - 8
    scr = g.screens('HP', [(0, 'home'), (tw, 'warn'), (tw + 34, 'home')])
    aC = [(w('salah') + 4, 0), (w('melipat'), -70), (tg + 22, -70), (tg + 40, 0)]
    rot = (10, -24, '(%s*1.6*sin(time*3.1)*iif(time<%s,1,0))' % (on(tg), num(tg + 26)))
    pos = ('(%s*0.035*sin(time*2.7)*iif(time<%s,1,0))' % (on(tg), num(tg + 26)), 0, 0)
    rig = g.trifold('HP', 0, aC, scr=scr, rot=rot, pos=pos)
    cm = g.cam([(0, (0, 0.3, 20)), (152, (0, 0.2, 19))], [(0, (0, -0.4, 0)), (152, (0, -0.4, 0))])
    r = g.render([rig], cm, halo=0.14)
    g.sfx('switch', w('salah') + 6, -14)
    t = w('salah')
    ctop = world(panel_pt('C', (0, 1.5, 0)), (10, -24, 0))
    g.pop('SilangSalah', 's05_x.png', g.trackpx(ctop, 0, -110), t, tw, size=0.85); g.sfx('denied', t + 2, -16)
    # vibration
    g.c.g('Getar_HP')
    for nm, tex, x in (('GetarKi', 's05_vib_l.png', 120), ('GetarKa', 's05_vib_r.png', 960)):
        g.lay(nm, tex, center=(px(x), py(860)), blend='(%s*iif(((time-%s)%%6)<3,1,0.35))' % (on(tg, tg + 28), num(tg)), grp='Getar_HP')
    g.sfx('buzzphone', tg, -10); g.sfx('buzzphone', tg + 12, -12); g.sfx('denied', tw + 2, -14)
    g.cap(1, tg - 2, tw + 36)
    # correct order
    tb = tw + 38
    acen = world(panel_pt('A', (0, 0, TA / 2)), (10, -24, 0)); ccen = world(panel_pt('C', (0, 0, TC / 2)), (10, -24, 0))
    g.pop('Urutan1', 's05_n1.png', g.track(acen), tb, size=0.9); g.pop('Urutan2', 's05_n2.png', g.track(ccen), tb + 6, size=0.9)
    g.sfx('pop3', tb, -16); g.sfx('pop3', tb + 6, -16)
    g.unfold('UrutanBenar', 's05_benar.png', (0.5, py(1450)), tb + 4, d=10); g.sfx('win', tb + 6, -16)
    g.sweep_out()
    g.sweep_in()
    return g.done()


# ============================================================================ 6  309 g vs tablet
def a06():
    g = Pg(6); w = g.w; s = g.s; c = g.c
    t_tab = w('tapi') + 2
    th = ease_expr([(8, 0), (20, 9), (t_tab, 9), (t_tab + 16, -11)])
    th = '(%s+%s)' % (th, swing(t_tab + 16, amp=3.0, decay=14, w=0.35))
    rad = '(%s*0.0174533)' % th
    PX, PY, L, S = 540, 820, 344, 0.8
    # balance (2D, thin line style)
    c.g('Neraca_Tiang')
    g.img = s.layer(g.img, 'Tiang', 's06_stand.png', center=(0.5, py(PY + 208)), size=S, blend=sm('time/8'))
    lx = '((%d-%d*cos(%s))/1080)' % (PX, L, rad); ly = '(1-(%d+%d*sin(%s)+%d)/1920)' % (PY, L, rad, int(120 * S))
    rx = '((%d+%d*cos(%s))/1080)' % (PX, L, rad); ry = '(1-(%d-%d*sin(%s)+%d)/1920)' % (PY, L, rad, int(120 * S))
    c.g('Neraca_Piring')
    g.img = s.layer(g.img, 'PiringKi', 's06_pan.png', center=P(lx, ly), size=S, blend=sm('time/8'))
    g.img = s.layer(g.img, 'PiringKa', 's06_pan.png', center=P(rx, ry), size=S, blend=sm('time/8'))
    c.g('Neraca_Lengan')
    g.img = s.layer(g.img, 'Lengan', 's06_beam.png', center=(0.5, py(PY)), size=S, angle=th, blend=sm('time/8'))
    # tablet drops onto the right pan
    tx = '((%d+%d*cos(%s))/1080)' % (PX, L, rad)
    tyd = '(1-(%d-%d*sin(%s)+%d-%s)/1920)' % (PY, L, rad, int(195 * S) - 82, '(360*(1-%s))' % sm('(time-%s)/7' % num(t_tab - 7)))
    g.lay('TabletBenda', 's06_tablet.png', center=P(tx, tyd), size=S, blend=on(t_tab - 7), grp='Tablet')
    g.sfx('thump', t_tab, -12)
    # the folded phone (3D) standing on the left pan, moved in 2D with the pan
    cv = g.cover('HP', [(0, 'home')])
    rest_y = PY + int(195 * S) - 180
    wx = (PX - L - 540) / pxu(12.0); wy = (960 - rest_y) / pxu(12.0)
    rig = g.trifold('HP', cover=cv, scale=0.32, rot=(0, [(0, 160), (193, 205)], 0),
                    pos=(wx, [(4, wy + 3.2), (12, wy)], 0), **FOLD)
    cm = g.cam((0, 0, 12), (0, 0, 0))
    off = P('(0.5+%d*(1-cos(%s))/1080)' % (L, rad), '(0.5-%d*sin(%s)/1920)' % (L, rad))
    r = g.render([rig], cm, halo=0.12, offset=off)
    g.sfx('thump', 12, -12)
    g.fade('LabelHP', 's06_hlab.png', (px(PX - L), py(1150)), 14, d=6)
    g.fade('LabelTablet', 's06_tlab.png', (px(PX + L - 40), py(1150)), t_tab + 2, d=6)
    g.fade('Label460', 's06_460.png', (px(PX + L - 30), py(650)), t_tab + 10, d=6, dy=-0.01)
    t = w('309')
    g.count('Berat', (px(PX - L + 40), py(440)), 0.09, '(309*%s)' % sm('(time-%s)/22' % num(t)), suffix=' g', blend=sm('(time-%s)/4' % num(t)))
    g.sfx('scan', t, -22, 0.8)
    g.cap(1, w('gram') - 2, w('150') - 4)
    t = w('ringan')
    g.unfold('ChipRingan', 's06_ringan.png', (0.5, py(1330)), w('150') + 2, d=10); g.sfx('ding11', w('150') + 6, -16)
    g.cap(2, w('tablet') - 2)
    g.sweep_out()
    g.sweep_in()
    return g.done()


# ============================================================================ 7  chip, RAM, memory
def a07():
    g = Pg(7); w = g.w; s = g.s; c = g.c
    scr = g.screens('HP', [(0, 'home')])
    t0 = w('Snapdragon') - 6
    c.g('Chip_3D')
    Lc = s.loader('L_Chip', 's07_chip.png'); Lr = s.loader('L_ChipCincin', 'ring_g.png')
    chip = plane(c, 'ChipP', 0.95, 0.95, img=Lc)
    c.set(chip, 'Transform3DOp.Translate.Z', Expr(ease_expr([(t0, 0.0), (t0 + 20, 0.95)])))
    c.set(chip, 'Transform3DOp.Rotate.Z', Expr(ease_expr([(t0, -40), (185, 25)])))
    ring = plane(c, 'ChipCincinP', 1.4, 1.4, pos=(0, 0, TM / 2 + 0.004), img=Lr)
    c.set(ring, 'MtlStdInputs.Diffuse.Opacity', Expr(sm('(time-%s)/10' % num(t0))))
    rig = g.trifold('HP', 0, 0, scr=scr, chip=[chip, ring], rot=([(0, -20), (40, -58)], [(0, -10), (185, 8)], 0))
    cm = g.cam([(0, (0, 0.6, 21)), (185, (0, 0.4, 19.5))], [(0, (0, -1.75, 0)), (185, (0, -1.7, 0))])
    r = g.render([rig], cm, halo=0.16)
    g.sfx('riser', max(0, t0 - 6), -20); g.sfx('energy', t0 + 10, -16)
    g.cap(1, w('Snapdragon') - 2, w('RAM') - 8)
    g.unfold('KartuChip', 's07_c1.png', (0.5, py(1090)), w('RAM') - 10, d=10)
    g.unfold('KartuRAM', 's07_c2.png', (px(300), py(1470)), w('16GB') - 2, d=10)
    g.unfold('KartuMemori', 's07_c3.png', (px(790), py(1470)), w('memorinya') + 4, d=10)
    g.sfx('click5', w('16GB'), -16); g.sfx('click5', w('memorinya') + 6, -16)
    g.sweep_out()
    g.sweep_in()
    return g.done()


# ============================================================================ 8  back cameras
def a08():
    g = Pg(8); w = g.w
    ry = [(0, -30), (40, -6)]
    rig = g.trifold('HP', rot=(6, ry, 0), **FOLD)
    tp = 42
    lens = [g.wpt('HP', 'C', lens_pt(i), tp) for i in range(3)]
    pc = lens[1]
    tgt = (pc[0] + 0.24, pc[1] - 0.15, pc[2])
    cm = g.cam([(0, (0, 0.2, 12.5)), (10, (0, 0.2, 12.5)), (tp, (tgt[0] + 0.25, tgt[1] + 0.06, pc[2] + 5.2))],
               [(0, (0, -0.25, 0)), (10, (0, -0.25, 0)), (tp, tgt)])
    r = g.render([rig], cm, halo=0.14)
    g.sfx('zoom', 10, -16); g.sfx('focus', tp, -16)
    ts = [w('200MP') + 4, w('12MP') - 2, w('zoom') - 2]
    for i in range(3):
        lp = g.atpx(lens[i], tp + 2)
        lw = {0: 345, 1: 355, 2: 298}[i] * 0.95; x0 = 560
        g.line('Garis%d' % i, (lp[0] + 95, lp[1]), (x0, lp[1]), ts[i], d=6, tex='line_g.png')
        g.unfold('LabelLensa%d' % i, 's08_l%d.png' % (i + 1), (px(x0 + lw / 2 - 18), py(lp[1])), ts[i] + 3, d=8, size=0.95, sound=None)
        g.sfx('click_cam' if i == 0 else 'click5', ts[i] + 3, -16)
    g.cap(1, w('200MP') - 2, w('ditambah') + 20)
    g.sheen(r, w('kali') - 10, d=18)
    g.sweep_out()
    g.sweep_in()
    return g.done()


# ============================================================================ 9  battery
def a09():
    g = Pg(9); w = g.w
    t = w('5.600'); td = w('dicas')
    scr = g.screens('HP', [(0, 'xray0'), (t + 8, 'xray1'), (t + 18, 'xray2'), (t + 28, 'xray3'), (t + 38, 'xray4'),
                           (td, 'xray1'), (td + 12, 'xray2'), (td + 24, 'xray3'), (td + 36, 'xray4')])
    rig = g.trifold('HP', 0, 0, scr=scr, rot=(4, [(0, -12), (212, -3)], 0))
    cm = g.cam([(0, (0, 0.1, 22)), (212, (0, 0.1, 20.5))], [(0, (0, -0.55, 0)), (212, (0, -0.52, 0))])
    r = g.render([rig], cm, halo=0.15)
    g.count('Baterai', (px(450), py(330)), 0.2, '(5600*%s)' % sm('(time-%s)/40' % num(t)), blend='(%s*%s)' % (sm('(time-%s)/4' % num(t)), outk(td - 4, 6)))
    g.fade('mAh', 's09_mah.png', (px(720), py(362)), t + 6, td - 4)
    g.sfx('scan', t, -20, 1.2); g.sfx('ding11', t + 40, -18)
    g.cap(1, w('dibagi') + 4, td - 4)
    g.sfx('beep11', w('sel') - 2, -18)
    g.pop('Petir', 's09_bolt.png', (px(380), py(1330)), td, w('cas') - 2, size=0.8); g.sfx('energy', td, -16)
    g.fade('Watt45', 's09_45.png', (px(640), py(1330)), w('45') - 2, w('cas') - 2, dx=0.02)
    g.cap(2, w('45') - 2)
    tn = w('cas')
    g.ring((0.5, py(842)), tn, tex='ring_g.png', size=1.8)
    g.unfold('ChipNirkabel', 's09_nir.png', (0.5, py(1330)), tn, d=8); g.sfx('beep8', tn, -18)
    g.sweep_out()
    g.sweep_in()
    return g.done()


# ============================================================================ 10  hinge test
def a10():
    g = Pg(10); w = g.w
    t0 = w('dites'); t1 = t0 + 96
    lA, lC = fold_loop(t0, t1, 24)
    tk = w('kendor')
    aA = '(%s+%s)' % (lA, swing(t1 + 4, amp=10, decay=16, w=0.5))
    scr = g.screens('HP', [(0, 'home')])
    rig = g.trifold('HP', aA, lC, scr=scr, rot=(-18, -28, 0))
    cm = g.cam([(0, (0, 1.0, 19.5)), (186, (0, 0.9, 18.5))], [(0, (0, -1.0, 0)), (186, (0, -1.0, 0))])
    r = g.render([rig], cm, halo=0.14)
    for k in range(4):
        g.sfx('switch', t0 + 24 * k + 6, -18); g.sfx('switch', t0 + 24 * k + 12, -18)
    td = w('8'); step = (tk - td) / 8.0
    g.frames('Hari', 's10_hari%d.png', [(max(0, td - 12), 0)] + [(int(td + step * k), k + 1) for k in range(8)], center=(0.5, py(240)))
    g.fade('LabelHari', 's10_hlab.png', (0.5, py(298)), td - 10)
    g.sfx('tick', td, -22, 1.4)
    g.fade('LabelLipatan', 's10_llab.png', (0.5, py(1110)), w('dilipat'))
    tc = w('dilipat')
    g.count('Lipatan', (0.5, py(1225)), 0.15, '(144000*min(max((time-%s)/%s,0),1)^2)' % (num(tc), num(w('ribu') - tc)))
    g.cap(1, td - 2, w('lipatan') - 4)
    g.unfold('Kendor', 's10_kendor.png', (0.5, py(1392)), tk - 2, d=8); g.sfx('denied', tk, -18)
    g.cap(2, w('ke-144') - 2)
    g.tri_out()
    g.sweep_in()
    return g.done()


# ============================================================================ 11  sand + reverse bend (weakness)
def a11():
    g = Pg(11, tense=True); w = g.w; s = g.s
    tb = w('ditekuk') - 2; tcr = w('sobek') - 6
    scr = g.screens('HP', [(0, 'home'), (tcr, 'crack')])
    aA = [(0, 35), (tb - 12, 35), (tb, 0), (tb + 20, -26), (tcr + 10, -26), (tcr + 24, -18)]
    rot = (8, 18, '(%s*2.2*exp(-(time-%s)/5)*sin((time-%s)*2.4))' % (on(tcr), num(tcr), num(tcr)))
    rig = g.trifold('HP', aA, 0, scr=scr, rot=rot)
    hinge = world(panel_pt('M', (-PW / 2, 1.1, TM / 2)), (8, 18, 0))
    cp = (hinge[0] + 1.6, hinge[1] + 3.0, hinge[2] + 10.5); ht = (hinge[0] + 0.3, hinge[1] - 0.7, hinge[2])
    cm = g.cam([(0, cp), (tb - 10, cp), (tb + 10, (0.8, 0.4, 20.5))], [(0, ht), (tb - 10, ht), (tb + 10, (-0.3, -0.45, 0))])
    r = g.render([rig], cm, halo=0.12)
    g.sfx('zoom', tb - 10, -16)
    # sand grains falling into the hinge
    import random as _r
    rng = _r.Random(11); hp = g.atpx(hinge, 40)
    tp = w('pasir')
    g.c.g('Pasir_Masuk_Engsel')
    for i in range(16):
        st = tp - 6 + rng.randint(0, 34); d = rng.randint(14, 22)
        x0 = hp[0] + rng.uniform(-260, 260); y0 = rng.uniform(150, 420); x1 = hp[0] + rng.uniform(-14, 14); y1 = hp[1] + rng.uniform(-60, 60)
        f = clamp01('(time-%s)/%s' % (num(st), num(d)))
        cx = '((%s+(%s)*%s)/1080)' % (num(x0), num(x1 - x0), f); cy = '(1-(%s+(%s)*%s*%s)/1920)' % (num(y0), num(y1 - y0), f, f)
        bl = '(%s*(1-%s))' % (on(st, st + d + 2), clamp01('(time-%s)/3' % num(st + d - 2)))
        g.lay('Butir%d' % i, 's11_pasir%d.png' % (i % 3), center=P(cx, cy), blend=bl, grp='Pasir_Masuk_Engsel')
    g.sfx('paper', tp, -20, 1.5)
    g.cap(1, w('Kurangnya'), tb - 4)
    # reverse bend + crack
    arr = g.atpx(world(panel_pt('A', (-0.2, 1.1, 0), -26, 0), (8, 18, 0)), tb + 12, )
    g.pop('Panah', 's11_arah.png', (px(arr[0] - 60), py(arr[1] - 160)), tb + 8, tcr, size=0.9, angle=-20)
    g.unfold('ChipTekuk', 's11_tekuk.png', (0.5, py(270)), w('paksa') - 2, d=8, sound=None); g.sfx('denied', w('paksa'), -16)
    g.sfx('glitch9', tcr, -10); g.sfx('distort', tcr + 2, -16)
    g.flash(tcr, peak=0.35, d=8)
    g.cap(2, w('sebaliknya'))
    g.tri_in()
    g.sweep_out()
    return g.done()


# ============================================================================ 12  IP48, no stylus, wobble (weakness)
def a12():
    g = Pg(12, tense=True); w = g.w; s = g.s; c = g.c
    t = w('IP48'); tn = w('nggak'); tk = w('kameranya') - 4; tg = w('goyang')
    g.unfold('IP48', 's12_ip48.png', (0.5, py(640)), t - 4, tn - 4, d=10); g.sfx('beep8', t, -18)
    g.fade('IPLabel', 's12_iplab.png', (0.5, py(870)), t + 6, tn - 4, dy=-0.01)
    g.pop('Stylus', 's12_stylus.png', (0.5, py(600)), tn, tk - 2, size=1.1); g.sfx('denied', w('stylus'), -16)
    g.unfold('ChipStylus', 's12_nostylus.png', (0.5, py(800)), w('stylus') - 2, tk - 2, d=8, sound=None)
    # phone lying on the table, screen up: the camera pill makes it rock
    cv = g.cover('HP', [(0, 'home')])
    bump = panel_pt('C', lens_pt(1), 180, -180)
    far = [panel_pt('C', (sx * PW / 2, sy * 1.5, -TC / 2), 180, -180) for sx in (-1, 1) for sy in (-1, 1)]
    def ys(th):
        R = rotm(0, 90, th) @ rotm(90, 0, 0)
        yb = float((R @ np.array(bump))[1]); yf = min(float((R @ np.array(p_))[1]) for p_ in far)
        return yb, yf
    th = 0.0
    for _ in range(60):
        yb, yf = ys(th); th += (yf - yb) * 8      # tilt until the pill and the far end are level
    tilt = th; lift = -min(ys(tilt))
    # rocking on the camera pill: the far end lifts and drops back (pivot = the pill's contact point)
    wob = '(0-(%s*3.2*exp(-(time-%s)/10)*abs(sin((time-%s)*0.42))+%s*2.6*exp(-(time-%s)/10)*abs(sin((time-%s)*0.42))))' % (
        on(tg), num(tg), num(tg), on(tg + 30), num(tg + 30), num(tg + 30))
    rig = g.trifold('HP', cover=cv, rot=(90, 0, 0), post=[((0, lift, 0), (0, 90, tilt))], layers=8, **FOLD)
    bw = world(world(bump, (90, 0, 0)), (0, 90, tilt), (0, lift, 0))
    c.g('HP_Goyang')
    rig = move(s, rig, rot=(0, 0, wob), name='HPGoyang')
    for ax, v in zip('XYZ', bw): c.set(rig, 'Transform3DOp.Pivot.' + ax, v)
    c.g('Meja_3D')
    top = plane(c, 'MejaAtas', 9, 5, pos=(0, 0, 0), rot=(-90, 0, 0), color=(0.07, 0.10, 0.17), opacity=0.92)
    Le = s.loader('L_MejaTepi', 's12_meja.png')
    edge = plane(c, 'MejaTepi', 9, 0.09, pos=(0, -0.045, 2.5), img=Le)
    cm = g.cam([(0, (0, 1.6, 16)), (tk, (0, 1.6, 16)), (tk + 16, (2.2, 3.4, 7.2))], [(0, (0, 1.3, 0)), (tk, (0, 1.3, 0)), (tk + 16, (0.3, -0.1, 0))])
    r = g.render([top, edge, rig], cm, halo=0.10)
    g.sfx('zoom', tk, -16); g.sfx('thump', tg, -14); g.sfx('thump', tg + 30, -15)
    bp = g.atpx(bw, tk + 20)
    for k, tt in enumerate((tg, tg + 30)):
        g.fade('Goyang%d' % k, 's12_goyang.png', (px(bp[0]), py(bp[1] - 150)), tt, tt + 22, d=4)
    g.cap(2, w('ditaruh') - 2)
    g.sweep_out()
    g.sweep_in()
    return g.done()


# ============================================================================ 13  price
def a13():
    g = Pg(13); w = g.w; s = g.s; c = g.c
    cv = g.cover('HP', [(0, 'home')])
    rig = g.trifold('HP', cover=cv, rot=(2, [(0, 150), (227, 212)], 0), **FOLD)
    cm = g.cam([(0, (0, 0, 23)), (227, (0, 0, 21.5))], [(0, (0, -2.0, 0)), (227, (0, -1.95, 0))])
    r = g.render([rig], cm, halo=0.13, refl=(-1.5, 0.11, rig))
    t = w('2.899'); tf = w('setara') - 2
    c.g('Kartu_Harga_Balik')
    fr = 'max(0.004,%s)' % sm('(time-%s)/10' % num(t - 4))
    for nm, tex, xs, bl in (('A', 's13_a.png', '(1-%s)' % sm('(time-%s)/6' % num(tf)), '(%s*iif(time<%s,1,0))' % (on(t - 4), num(tf + 6))),
                            ('B', 's13_b.png', sm('(time-%s)/6' % num(tf + 6)), on(tf + 6))):
        L = s.loader('L_Kartu' + nm, tex)
        src = L
        if nm == 'A':
            src = c.add('Crop', 'KartuABuka', {'Input': Conn(L), 'XOffset': Expr('(980*(1-%s)/2)' % fr), 'XSize': Expr('(980*%s)' % fr), 'YSize': 600})
        tr = c.add('Transform', 'Kartu%sBalik' % nm, {'Input': Conn(src), 'UseSizeAndAspect': 0, 'XSize': Expr('max(0.01,%s)' % xs), 'YSize': 1.0})
        g.img = place(s, g.img, 'Kartu' + nm, tr, center=(0.5, py(1250)), size=0.92, blend=bl)
    g.sfx('wh1', t - 6, -16); g.sfx('page', tf, -12); g.sfx('chaching', tf + 8, -18)
    g.flash(tf + 6, peak=0.15, d=6)
    g.sheen(r, w('juta') - 6, d=22)
    g.tri_out()
    g.sweep_in()
    return g.done()


# ============================================================================ 14  REVEAL
def a14():
    g = Pg(14); w = g.w; s = g.s
    tu = w('Galaxy') - 2
    scr = g.screens('HP', [(0, 'home')])
    aC = [(tu, -180), (tu + 13, 0)]; aA = [(tu + 11, 180), (tu + 24, 0)]
    rig = g.trifold('HP', aA, aC, scr=scr, logo=True, rot=(3, [(0, -26), (tu, -6), (tu + 30, 0)], 0))
    cm = g.cam([(0, (0, 0.1, 12.5)), (tu - 2, (0, 0.1, 12.0)), (tu + 30, (0, 0.2, 21.5))],
               [(0, (0, -0.3, 0)), (tu - 2, (0, -0.3, 0)), (tu + 30, (0, -1.15, 0))])
    g.c.g('Sorot_Reveal')
    g.img = s.layer(g.img, 'SorotReveal', 'cone.png', blend='(0.6*%s)' % sm('(time-%s)/12' % num(tu)), apply='Screen')
    r = g.render([rig], cm, halo=0.18, refl=(-1.5, 0.07, rig))
    g.sfx('riser', 2, -18); g.sfx('switch', tu + 11, -12); g.sfx('switch', tu + 22, -12); g.sfx('dhit', tu + 24, -12)
    g.flash(tu + 24, peak=0.3, d=10)
    g.sheen(r, tu + 26, d=24)
    tz = w('TriFold')
    g.unfold('Samsung', 's14_samsung.png', (0.5, py(1170)), tz - 2, d=10, sound=None)
    g.unfold('NamaHP', 's14_nama.png', (0.5, py(1300)), tz, d=14, sound=None); g.sfx('ach', tz, -16)
    g.unfold('Rilis', 's14_rilis.png', (0.5, py(1460)), w('rilis') - 2, d=10)
    g.tri_in()
    g.sweep_out()
    return g.done()


# ============================================================================ 15  not official in Indonesia
def a15():
    g = Pg(15); w = g.w
    g.unfold('Peta', 's15_peta.png', (0.5, py(520)), 6, d=16)
    t = w('resmi')
    g.pop('CapBelum', 's15_belum.png', (px(560), py(540)), t - 2, size=0.85, dur=7); g.sfx('stamp2', t - 1, -10)
    cv = g.cover('HP', [(0, 'home')])
    rig = g.trifold('HP', cover=cv, rot=(2, [(0, 160), (155, 200)], 0), **FOLD)
    cm = g.cam([(0, (0, 0, 25)), (155, (0, 0, 24))], [(0, (0, 0.18, 0)), (155, (0, 0.18, 0))])
    r = g.render([rig], cm, halo=0.13, refl=(-1.5, 0.10, rig))
    g.unfold('KartuTKDN', 's15_tkdn.png', (0.5, py(1540)), w('karena') + 2, d=12)
    g.sweep_out()
    g.sweep_in()
    return g.done()


# ============================================================================ 16  question
def a16():
    g = Pg(16); w = g.w
    cv = g.cover('HP', [(0, 'home')])
    rig = g.trifold('HP', cover=cv, rot=(2, [(0, 150), (113, 215)], 0), **FOLD)
    cm = g.cam((0, 0, 30), (0, -3.5, 0))
    r = g.render([rig], cm, halo=0.13)
    g.cap(1, w('kamu') - 2)
    g.unfold('KartuHP', 's16_hp.png', (px(270), py(960)), w('ini') - 4, d=10, size=0.9)
    g.pop('Atau', 's16_atau.png', (0.5, py(960)), w('atau') - 2, size=0.6); g.sfx('pop3', w('atau'), -16)
    g.unfold('KartuMotor', 's16_motor.png', (px(810), py(960)), w('motor') - 4, d=10, size=0.9)
    tq = w('baru')
    g.c.g('Tanya')
    g.lay('Tanya', 's16_q.png', center=(px(860), py(330)), size='(0.62*(1+0.06*sin((time-%s)*0.35)))' % num(tq),
          blend=sm('(time-%s)/5' % num(tq)), grp='Tanya')
    g.sfx('ding12', tq, -14)
    g.sweep_in()
    return g.done()


SCENES = {k: globals()['a%02d' % k] for k in range(1, 17)}

if __name__ == '__main__':
    ks = [int(a) for a in sys.argv[1:]] or list(range(1, 17))
    for k in ks: SCENES[k]()
