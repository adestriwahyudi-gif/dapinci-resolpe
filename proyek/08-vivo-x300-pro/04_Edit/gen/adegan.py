# adegan.py - the 17 scenes of Video 4 (vivo X300 Pro + Telephoto Extender Kit), style "Viewfinder ZEISS" (gaya.py).
#   python adegan.py            -> all scenes;   python adegan.py 3 7   -> scenes 3 and 7;   DBG=1 prints key screen points
# Each scene follows 02_Storyboard/storyboard.md. Word cues come from the VO alignment (g.w('kata')).
# Phone identity (vivo logo + ZEISS badge on the back) stays hidden until scene 16.
import os, sys
from gaya import *

DBG = os.environ.get('DBG')
LAND = (0, 180, -90)          # landscape, back towards the camera, phone top on the screen right, grip on the left


def F(x, y):
    """pixel (from top-left) -> Fusion point"""
    return (px(x), py(y))


def pxu(z):
    return 1920 / (2 * z * TH35)


def dbg(g, label, pt, ts, name='HP'):
    if DBG:
        print('  %-14s' % label, ' '.join('%d:(%.0f,%.0f)' % ((t,) + g.scr(pt, t, name)) for t in ts))


def hop_expr(t0, period, heights):
    """sum of parabolic hops: hop k runs t0+k*period .. t0+(k+1)*period with height heights[k]"""
    out = []
    for k, h in enumerate(heights):
        f = 'min(max((time-%s)/%s,0),1)' % (num(t0 + k * period), num(period))
        out.append('%s*4*%s*(1-%s)' % (num(h), f, f))
    return '(' + '+'.join(out) + ')'


# ============================================================================ 1  hook: from the hill into the building
def a01():
    g = Pg(1, leak=False, dust=False); w = g.w; s = g.s; c = g.c
    tz0, tz1 = 62, 128
    T0 = (0.5852, 0.222)                       # the target window in the full skyline frame (Fusion coords)
    e = sm('(time-%d)/%d' % (tz0, tz1 - tz0))
    z = 'exp(2.772589*%s)' % e                 # zoom factor 1 -> 16
    tsx = '(%s+%s*%s)' % (num(T0[0]), num(0.5 - T0[0]), e)
    tsy = '(%s+%s*%s)' % (num(T0[1]), num(0.5 - T0[1]), e)
    c.g('Kota_Senja_Zoom')
    city = bg(c, 'KotaDasar', W, H, color=(0.1, 0.085, 0.07))
    city = place(s, city, 'KotaA', s.loader('L_KotaA', 's01_sky_a.png'),
                 center=P('(%s+%s*%s)' % (tsx, z, num(0.5 - T0[0])), '(%s+%s*%s)' % (tsy, z, num(0.5 - T0[1]))), size='(%s/2)' % z,
                 blend='(1-%s)' % sm('(%s-0.9)/0.05' % e))
    city = place(s, city, 'KotaB', s.loader('L_KotaB', 's01_sky_b.png'), center=P(tsx, tsy), size='(%s/4)' % z, blend=sm('(%s-0.5)/0.07' % e))
    city = place(s, city, 'KotaC', s.loader('L_KotaC', 's01_sky_c.png'), center=P(tsx, tsy), size='(%s/10)' % z, blend=sm('(%s-0.8305)/0.05' % e))
    c.g('Jendela_Orang_Ilustrasi')
    city = place(s, city, 'Jendela', s.loader('L_Jendela', 's01_jendela.png'), center=P(tsx, tsy), size='(%s/16)' % z, blend=sm('(%s-0.86)/0.1' % e))
    c.g('Kota_Senja_Zoom')
    b = blur(c, 'KotaBokeh', city, 0); c.set(b, 'XBlurSize', Expr('(10*(1-%s))' % sm('(time-50)/14')))
    g.img = b
    g.lay('CahayaSenja', 'leak.png', blend=0.45, apply='Screen')
    g.lay('Bukit', 's01_bukit.png', center=P('0.5', slide(46, 16, py(1540), py(2420))), grp='Bukit_Depan')
    # the phone held up towards the city, turns round, the screen becomes the viewfinder
    scr = g.screen('HP', [(0, 'scr_cam.png')])
    ph = g.phone('HP', scr=scr, pos=(0, [(0, -3.4), (24, 0.15)], 0),
                 rot=([(0, -12), (24, -5), (52, 0)], [(0, 180), (28, 180), (52, 360)], [(0, 9), (24, 3), (52, 0)]))
    cm = g.cam([(0, (0, 0.15, 12.5)), (50, (0, 0.15, 11.0)), (66, (0, 0.15, 4.4))], [(0, (0, 0.15, 0)), (66, (0, 0.15, 0))])
    r = g.render([ph], cm, halo=0.18, blend='(1-%s)' % sm('(time-56)/9'))
    g.sheen(r, 8, d=24)
    g.sfx('wh2', 26, -16); g.sfx('focus', 52, -16); g.sfx('zoom', tz0, -14, 2.2)
    g.focus('ChipBukit', 's01_bukitc.png', F(540, 300), w('bukit') - 6, 58, grp='Chip_Dari_Atas_Bukit')
    g.dial('SkalaZoom', 24, 200, tz0, d=tz1 - tz0, t1=152, y=330, ta=60)
    g.af('AFJendela', (0.5, 0.5), 100, 126, size=1.3)
    g.ring((0.5, 0.5), 126, until=152, size=0.9, grp='Cincin_Kunci')
    g.fade('Ilustrasi', 's01_ilus.png', F(760, 1190), 128, 154, grp='Label_Ilustrasi')
    g.cap(1, w('lihat') - 4)
    g.focus('ChipJauh', 's01_jauh.png', F(540, 530), w('jauh') - 2, 154, grp='Chip_Jauh_Banget')
    g.iris_out(10)
    return g.done()


# ============================================================================ 2  200MP periscope + the extender docks
def a02():
    g = Pg(2); w = g.w
    ta = 104
    ph = g.phone('HP', ext=[(80, 5.5), (ta, 0)], ext_spin=[(80, -150), (ta, 0)],
                 rot=([(0, 6), (70, 0), (140, 4)], [(0, 200), (60, 190), (84, 180), (ta + 4, 180), (140, 222)], 0))
    t0 = g.wpt('HP', TELE, 0); t1 = g.wpt('HP', TELE, 60)
    cm = g.cam([(0, (t0[0] + 0.3, t0[1], t0[2] + 3.0)), (60, (t1[0] + 0.25, t1[1], t1[2] + 2.8)), (86, (0, 0.3, 10.5)), (ta + 4, (0, 0.3, 10.5)),
                (140, (0, 0.55, 15.5))],
               [(0, t0), (60, t1), (86, (0, 0.3, 0)), (ta + 4, (0, 0.3, 0)), (140, (0, 0.55, 0))])
    r = g.render([ph], cm, halo=0.15)
    dbg(g, 'tele', TELE, (0, 29, 60, 90)); dbg(g, 'lensfront', EXT_FRONT, (ta, 140, 165)); dbg(g, 'top', (0, 1.5, 0), (140,)); dbg(g, 'bottom', (0, -1.5, 0), (140,))
    tz = w('200MP')
    g.ring(g.follow(TELE, 20, 66), tz - 2, until=64, size=0.55, grp='Cincin_Periskop')
    g.focus('Tag200', 's02_200.png', F(540, 1420), tz - 2, 66, grp='Tag_200MP')
    g.sfx('wh5', 80, -14); g.sfx('click5', ta, -10); g.sfx('thump', ta, -14)
    g.flare(g.at(g.wpt('HP', EXT_FRONT, ta + 2), ta + 2), ta + 2)
    g.sheen(r, ta + 8, d=24)
    tk = w('kayak')
    g.focus('IkonPro', 's02_pro.png', F(540, 400), tk - 4, size=0.7, grp='Ikon_Kamera_Pro')
    g.wipe('TeksPro', 's02_prow.png', 540 - 310, 585, tk + 4, grp='Teks_Kamera_Profesional')
    g.cap(2, w('dipasangi') - 4)
    g.iris_in(10)
    g.focus_out()
    return g.done()


# ============================================================================ 3  twist-lock, 85 -> 200 mm optical
def a03():
    g = Pg(3); w = g.w
    ph = g.phone('HP', ext=[(0, 0.7), (12, 0)], ext_spin=[(10, -70), (28, 0)], rot=(70, [(0, -62), (40, -44), (170, -36)], 0), pos=(0, -0.6, 0))
    cm = g.cam([(0, (0, 4.6, 10.8)), (170, (0, 4.4, 10.2))], [(0, (0, 0.9, 0)), (170, (0, 0.9, 0))])
    r = g.render([ph], cm, halo=0.14)
    dbg(g, 'lensfront', EXT_FRONT, (40, 100, 170)); dbg(g, 'axis+1', (EXT_FRONT[0], EXT_FRONT[1], EXT_FRONT[2] - 1), (40, 100, 170))
    dbg(g, 'phonetop', (0, 1.5, 0), (40, 170)); dbg(g, 'phonebot', (0, -1.5, 0), (40, 170))
    g.sfx('wh1', 0, -18); g.sfx('thump', 12, -14); g.sfx('switch', 28, -12); g.sfx('click3', 28, -14)
    # angle-of-view cones from the lens front along the lens axis (projected)
    ts = list(range(36, 171, 6)) + [170]
    apex = [g.scr(EXT_FRONT, t) for t in ts]
    ax1 = [g.scr((EXT_FRONT[0], EXT_FRONT[1], EXT_FRONT[2] - 1), t) for t in ts]
    phi = [math.atan2(-(b[1] - a[1]), b[0] - a[0]) for a, b in zip(apex, ax1)]
    ang = lin_expr([(t, math.degrees(p) - 90) for t, p in zip(ts, phi)])

    def cone(name, tex, t_in, t_out, d=248.0):
        cx = lin_expr([(t, (a[0] + d * math.cos(p)) / W) for t, a, p in zip(ts, apex, phi)])
        cy = lin_expr([(t, 1 - (a[1] - d * math.sin(p)) / H) for t, a, p in zip(ts, apex, phi)])
        g.c.g('Kerucut_' + name)
        g.img = g.s.layer(g.img, name, tex, center=P(cx, cy), size=0.75, angle=ang, blend=inout(t_in, t_out, 8, 6), apply='Screen')
        lx = lin_expr([(t, (a[0] + 330 * math.cos(p) + 130 * math.sin(p)) / W) for t, a, p in zip(ts, apex, phi)])
        ly = lin_expr([(t, 1 - (a[1] - 330 * math.sin(p) + 130 * math.cos(p)) / H) for t, a, p in zip(ts, apex, phi)])
        g.img = g.s.layer(g.img, name + 'Deg', tex.replace('.png', '_deg.png'), center=P(lx, ly), blend=inout(t_in + 6, t_out, 6, 6))
    t85 = w('85mm'); tr = w('langsung') - 2; t200 = w('200mm')
    cone('Kerucut85', 's03_cone85.png', t85 - 2, tr + 14)
    cone('Kerucut200', 's03_cone200.png', tr + 8, None)
    g.fade('LabelSudut', 's03_sudut.png', F(250, 470), t85 + 6, None, grp='Label_Sudut_Pandang')
    g.dial('SkalaZoom', 85, 200, tr, d=22, t1=w('secara') - 4, y=1720, ta=w('jarak') - 2)
    g.focus('Chip235', 's03_235.png', F(250, 560), t200 + 4, grp='Chip_235x_Optik')
    g.cap(1, w('secara') - 2)
    g.focus_in(); g.focus_out()
    return g.done()


# ============================================================================ 4  grip + two-stage shutter
def a04():
    g = Pg(4); w = g.w
    tg = 32; th = w('tombol') + 6; tf = w('tahap') + 2
    press = [(th - 6, 0), (th, 0.5), (tf - 4, 0.5), (tf, 1.0), (tf + 6, 1.0), (tf + 12, 0)]
    ph = g.phone('HP', ext=0, grip=[(12, 3.0), (tg, 0)], press=press, rot=LAND,
                 post=[(None, ([(0, -18), (153, -14)], [(0, 28), (153, 18)], 0))])
    sh = g.wpt('HP', SHUTTER, th)
    cm = g.cam([(0, (-0.05, 0.6, 22.5)), (th - 12, (-0.05, 0.6, 21.5)), (th - 2, (sh[0] + 0.6, sh[1] + 2.3, sh[2] + 5.4)),
                (tf + 12, (sh[0] + 0.5, sh[1] + 2.2, sh[2] + 5.1)), (tf + 30, (-0.05, 0.9, 22.0)), (153, (-0.05, 0.9, 21.5))],
               [(0, (-0.05, 0.3, 0)), (th - 12, (-0.05, 0.3, 0)), (th - 2, sh), (tf + 12, sh), (tf + 30, (-0.05, 0.2, 0)), (153, (-0.05, 0.2, 0))])
    r = g.render([ph], cm, halo=0.14)
    dbg(g, 'shutter', SHUTTER, (0, th, tf, 153)); dbg(g, 'lensfront', EXT_FRONT, (0, 153)); dbg(g, 'phonetop', (0, 1.5, 0), (0, 153))
    g.sfx('wh1', 12, -16); g.sfx('click5', tg, -10); g.sfx('thump', tg, -16)
    g.sheen(r, tg + 4, d=20)
    g.af('AFTombol', g.follow(SHUTTER, th - 10, tf + 14), th - 8, th, t1=tf + 14, size=0.9)
    g.pop('PanahTekan1', 's04_arrow.png', g.follow(SHUTTER, th - 6, th + 10, dy=-190), th - 5, th + 8, size=0.8, grp='Panah_Tekan')
    g.pop('PanahTekan2', 's04_arrow.png', g.follow(SHUTTER, tf - 6, tf + 10, dy=-190), tf - 5, tf + 8, size=0.8, grp='Panah_Tekan')
    g.pop('Nomor1', 's04_n1.png', F(291, 330), th, size=0.9, grp='Tahap_1_Fokus')
    g.wipe('Setengah', 's04_half.png', 362, 330, th + 2, grp='Tahap_1_Fokus', sound=None)
    g.pop('Nomor2', 's04_n2.png', F(310, 430), tf, size=0.9, grp='Tahap_2_Jepret')
    g.wipe('Penuh', 's04_full.png', 381, 430, tf + 2, grp='Tahap_2_Jepret', sound=None)
    g.sfx('pop5', th, -16); g.sfx('click3', th, -12); g.blink(tf)
    g.cap(1, w('tombol') - 2, w('rasanya') - 4)
    g.cap(2, w('rasanya') - 2)
    g.focus_in(); g.focus_out()
    return g.done()


# ============================================================================ 5  grip battery 2.300 mAh + tripod thread
def a05():
    g = Pg(5); w = g.w
    tr0, tr1 = w('plus') - 2, w('lubang') + 12
    ph = g.phone('HP', ext=0, grip=0, rot=LAND, post=[(None, ([(0, -10), (tr0, -10), (tr1, -62), (156, -66)], [(0, 22), (tr0, 14), (tr1, 4)], 0))])
    gc = g.wpt('HP', GRIP_C, 40); tp = g.wpt('HP', TRIPOD, tr1)
    cm = g.cam([(0, (gc[0] + 0.5, gc[1] + 0.1, gc[2] + 8.0)), (tr0, (gc[0] + 0.4, gc[1] + 0.1, gc[2] + 7.6)), (tr1, (tp[0] + 0.4, tp[1] - 0.3, tp[2] + 8.6)),
                (156, (tp[0] + 0.4, tp[1] - 0.3, tp[2] + 8.4))],
               [(0, gc), (tr0, gc), (tr1, (tp[0], tp[1] - 0.6, tp[2])), (156, (tp[0], tp[1] - 0.6, tp[2]))])
    r = g.render([ph], cm, halo=0.14)
    dbg(g, 'grip', GRIP_C, (0, 40, 90)); dbg(g, 'tripod', TRIPOD, (tr1, 156)); dbg(g, 'shutter', SHUTTER, (40,))
    # x-ray battery inside the grip
    gp = g.follow(GRIP_C, 0, tr0 + 6)
    tb = w('baterai') - 2; tc0, tc1 = w('2.300') - 2, w('mAh') - 2
    g.frames('Baterai', 's05_batt%02d.png', [(tb, 0)] + [(int(tc0 + (tc1 - tc0) * k / 10.0), k) for k in range(1, 11)], center=gp, size=0.85,
             blend=inout(tb, tr0 + 4, 6, 6), grp='Baterai_Grip_Xray')
    g.sfx('scan', tb, -18)
    g.focus('ChipSendiri', 's05_sendiri.png', F(540, 330), w('sendiri') - 4, tc0 + 4, grp='Chip_Baterai_Sendiri')
    v = '(2300*%s)' % sm('(time-%s)/%s' % (num(tc0), num(tc1 - tc0)))
    g.count('Mah', F(500, 330), 0.16, v, blend=inout(tc0 + 2, tr0 + 4, 6, 6), grp='Hitung_2300_mAh')
    g.fade('LabelMah', 's05_mah.png', F(700, 356), tc0 + 4, tr0 + 4, grp='Hitung_2300_mAh')
    g.sfx('coin2', tc1, -16); g.sfx('ding11', tc1 + 2, -18)
    # tripod thread underneath
    tt = w('tripod')
    g.ring(g.follow(TRIPOD, tr1 - 4, 156), tr1 - 2, until=156, size=0.45, grp='Cincin_Lubang_Tripod')
    tq = g.scr(TRIPOD, tr1 + 4)
    g.fade('Tripod', 's05_tripod.png', F(tq[0], tq[1] + 275), tt - 4, d=12, dy=-0.06, grp='Siluet_Tripod')
    g.sfx('wh3', tt - 4, -18)
    g.cap(2, w('lubang') - 2)
    g.focus_in(); g.focus_out()
    return g.done()


# ============================================================================ 6  PhoneArena zoom ranking
def a06():
    g = Pg(6); w = g.w
    g.focus('Sumber', 's06_src.png', F(250, 300), w('tes') - 2, grp='Chip_Tes_PhoneArena')
    t0 = w('skor') - 2; tw = w('paling') - 2
    g.wipe('Dasar', 's06_base.png', 90, 1335, t0 - 4, d=10, grp='Garis_Dasar_Grafik', sound=None)
    xs = [200, 370, 540, 710, 880]; hs = [520, 610, 560, 680, 820]
    for k in range(5):
        tk = t0 + 5 * k if k < 4 else tw
        g.rise('Batang%d' % k, 's06_bar_a.png' if k == 4 else 's06_bar_g.png', xs[k], 1330, tk, d=12 if k < 4 else 18, hgt=hs[k], grp='Batang_Grafik_%d' % k)
        g.fade('Label%d' % k, 's06_l%d.png' % k, F(xs[k], 1375), tk, grp='Batang_Grafik_%d' % k)
        g.sfx('tick', tk, -22, 0.35)
    g.fade('Sumbu', 's06_axis.png', F(540, 1440), t0 + 4, grp='Label_Skor_Zoom')
    tt = w('tinggi')
    g.af('AFJuara', F(880, 560), tw, tt + 2, size=0.8)
    g.pop('Nomor1', 's06_no1.png', F(880, 380), tt + 4, size=0.8, grp='Lencana_No1_Zoom'); g.sfx('ding12', tt + 4, -14)
    g.flare(F(880, 380), tt + 6, strength=0.8)
    g.cap(1, w('semua') - 4)
    g.focus_in(); g.focus_out()
    return g.done()


# ============================================================================ 7  50 + 50 + 50 MP
def a07():
    g = Pg(7); w = g.w
    tf0, tf1 = w('kamera', 3) - 26, w('kamera', 3) + 4
    ph = g.phone('HP', scr=g.screen('HP', [(0, 'scr_cam.png')]), rot=([(0, 6), (tf0, 4), (tf1, 0)], [(0, 168), (tf0, 190), (tf1, 360), (211, 372)], 0))
    cm = g.cam([(0, (0, 0.8, 6.4)), (tf0, (0, 0.8, 6.0)), (tf1, (0, 0.9, 7.5)), (211, (0, 1.0, 7.0))],
               [(0, (0, 0.72, 0)), (tf0, (0, 0.72, 0)), (tf1, (0, 0.6, 0)), (211, (0, 0.7, 0))])
    r = g.render([ph], cm, halo=0.13)
    M = lens_pt('main'); Wd = lens_pt('wide')
    dbg(g, 'main', M, (18, 40, 100)); dbg(g, 'wide', Wd, (85, 110)); dbg(g, 'punch', PUNCH, (tf1, 160, 200)); dbg(g, 'module', MOD_C + (ZM,), (0, tf0))
    tu = w('utamanya')
    g.af('AFUtama', g.follow(M, tu - 4, tu + 50), tu - 2, w('50MP') - 4, t1=tu + 50, size=0.62)
    pm = g.scr(M, w('50MP'))
    g.line('GarisUtama', pm, (760, 1340), w('50MP'), d=8, tex='line_a.png', t1=tf0 - 2)
    g.focus('TagUtama', 's07_main.png', F(760, 1440), w('50MP') + 4, tf0 - 2, grp='Tag_Utama_50MP')
    ts = w('sudut')
    g.af('AFLebar', g.follow(Wd, ts - 4, ts + 40), ts - 2, w('50MP', 2) - 4, t1=tf0 - 2, size=0.6)
    pw = g.scr(Wd, w('50MP', 2))
    g.line('GarisLebar', pw, (330, 1340), w('50MP', 2), d=8, tex='line_a.png', t1=tf0 - 2)
    g.focus('TagLebar', 's07_wide.png', F(330, 1440), w('50MP', 2) + 4, tf0 - 2, grp='Tag_Lebar_50MP')
    g.sfx('wh2', tf0, -16)
    td = w('depannya')
    g.af('AFDepan', g.follow(PUNCH, tf1, 211), td - 4, td + 6, size=0.42)
    g.focus('TagDepan', 's07_front.png', F(540, 760), w('50MP', 3) - 4, grp='Tag_Depan_50MP')
    g.focus('Tiga50', 's07_triple.png', F(540, 1180), w('50MP', 3) + 6, grp='Tiga_50')
    g.fade('LabelMP', 's07_mp.png', F(540, 1290), w('50MP', 3) + 10, grp='Tiga_50')
    g.sfx('ding12', w('50MP', 3) + 6, -16)
    g.cap(1, w('juga') - 4)
    g.focus_in(); g.focus_out()
    return g.done()


# ============================================================================ 8  4K 120 fps video, main + zoom camera
def a08():
    g = Pg(8); w = g.w
    tf0, tf1 = w('baik') - 6, w('baik') + 18

    def extra(c, img):
        return g.screen_text(img, 'KodeLayar', (512, 405), 0.024, 'Text(string.format("00:%02d", floor(time/30)))', color=WARM, font='Consolas',
                             style='Bold')
    scr = g.screen('HP', [(0, 'scr_rec.png')], extra)
    ph = g.phone('HP', scr=scr, ext=None, rot=([(0, 4), (tf1, 2)], [(0, -16), (tf0, 8), (tf1, 180 + 14), (172, 180 - 6)], 0), pos=(0.35, 0, 0))
    cm = g.cam([(0, (0, 0.4, 12.0)), (tf0, (0, 0.4, 11.5)), (tf1, (0.2, 0.7, 8.0)), (172, (0.2, 0.7, 7.6))],
               [(0, (0, 0.4, 0)), (tf0, (0, 0.4, 0)), (tf1, (0.25, 0.7, 0)), (172, (0.25, 0.7, 0))])
    r = g.render([ph], cm, halo=0.13)
    dbg(g, 'top', (0, 1.5, 0), (0, 60)); dbg(g, 'left', (-PW / 2, 0, 0), (0, 60)); dbg(g, 'main', lens_pt('main'), (tf1, 127)); dbg(g, 'tele', TELE, (166,))
    # viewfinder REC indicator + running timecode
    g.c.g('Indikator_REC')
    g.img = g.s.layer(g.img, 'TitikRec', 'rec_dot.png', center=F(92, 262), size=1.2, blend='(%s*iif((time%%30)<18,1,0.2))' % on(w('rekam') - 2))
    g.live('KodeRec', F(118, 262), 0.024, 'Text("REC  "..string.format("00:00:%02d:%02d", floor(time/30), floor(time%30)))', color=WARM,
           font='Consolas', style='Bold', anchor=-1, blend=on(w('rekam') - 2), grp='Indikator_REC')
    g.sfx('beep8', w('rekam') - 2, -16)
    # film strip racing past at 120 fps
    tv = w('4K') - 2
    g.c.g('Pita_Film_120fps')
    for k in (0, 1):
        cy = '(1-(-970+%d*1940+((time-%s)*46)%%1940)/1920)' % (k, num(tv))
        g.img = g.s.layer(g.img, 'PitaFilm%d' % k, 's08_film.png', center=P(num(px(150)), cy), size=0.63, blend=inout(tv, tf0 + 4, 6, 6))
    g.focus('Lencana4K', 's08_4k.png', F(640, 320), tv, tf0 + 4, size=0.85, grp='Lencana_4K_120')
    g.fade('LabelFps', 's08_fps.png', F(640, 458), w('120fps') + 2, tf0 + 4, grp='Lencana_4K_120')
    g.sfx('wh6', tv, -20)
    # both cameras record 4K 120
    tu = w('utama')
    g.ring(g.follow(lens_pt('main'), tu - 6, 172), tu - 2, size=0.45, grp='Cincin_Utama')
    g.focus('ChipUtama', 's08_utama.png', F(540, 1330), tu, grp='Chip_Kamera_Utama'); g.sfx('ding11', tu, -18)
    tz = w('zoom')
    g.ring(g.follow(TELE, tz - 6, 172), tz - 2, size=0.45, grp='Cincin_Zoom')
    g.focus('ChipZoom', 's08_zoom.png', F(540, 1420), tz - 2, grp='Chip_Kamera_Zoom'); g.sfx('ding11', tz, -18)
    g.cap(1, w('baik') - 2)
    g.focus_in(); g.focus_out()
    return g.done()


# ============================================================================ 9  6.510 mAh, 90 W, 31 minutes
def a09():
    g = Pg(9); w = g.w
    tc0, tc1 = w('penuh') - 2, w('menit') + 2
    pe = sm('(time-%s)/%s' % (num(tc0), num(tc1 - tc0)))
    items = [(0, 'scr_charge00.png')] + [(int(tc0 + (tc1 - tc0) * k / 10.0), 'scr_charge%02d.png' % k) for k in range(1, 11)]

    def extra(c, img):
        return g.screen_text(img, 'PersenLayar', (479, 905), 0.22, 'Text(string.format("%d", floor(100*' + pe + '))..' + '"%")', color=WARM,
                             font='Century Gothic', style='Regular')
    ph = g.phone('HP', scr=g.screen('HP', items, extra), rot=(4, [(0, -18), (227, 14)], 0))
    cm = g.cam((0, 0.25, 12.5), (0, 0.25, 0))
    r = g.render([ph], cm, halo=0.13)
    dbg(g, 'top', (0, 1.5, 0), (0, 200)); dbg(g, 'left', (-PW / 2, 0, 0), (0, 200)); dbg(g, 'right', (PW / 2, 0, 0), (0, 200))
    tm0, tm1 = w('6.510') - 2, w('mAh') - 4
    v = '(6510*%s)' % sm('(time-%s)/%s' % (num(tm0), num(tm1 - tm0)))
    g.count('Mah', F(500, 330), 0.16, v, grp='Hitung_6510_mAh')
    g.fade('LabelMah', 's09_mah.png', F(705, 356), tm0 + 2, grp='Hitung_6510_mAh')
    g.sfx('coin2', tm1, -16)
    g.cap(1, w('mAh') - 2, w('cuma') - 6)
    td = w('dicas')
    g.pop('Petir', 's09_bolt.png', F(150, 820), td - 2, size=0.75, grp='Petir_90W'); g.sfx('energy', td - 2, -16)
    g.fade('Watt', 's09_90w.png', F(150, 960), w('90') - 2, size=0.8, grp='Petir_90W')
    # stopwatch 0 -> 31 minutes
    g.c.g('Stopwatch_31_Menit')
    g.fade('Jam', 's09_watch.png', F(920, 820), tc0 - 6, size=0.62, grp='Stopwatch_31_Menit')
    cx, cy = 920, 826
    a = '(90-360*%s*31/60)' % pe
    Ld = g.s.loader('L_Jarum', 'line_a.png')
    cr = g.c.add('Crop', 'JarumPjg', {'Input': Conn(Ld), 'XSize': 74, 'YSize': 24})
    hx = '((%d+37*cos(%s*0.0174533))/%d)' % (cx, a, W); hy = '(1-(%d-37*sin(%s*0.0174533))/%d)' % (cy, a, H)
    g.img = place(g.s, g.img, 'Jarum', cr, center=P(hx, hy), angle=a, blend=inout(tc0 - 4, None, 6))
    g.live('Menit', F(920, 832), 0.1, numfmt('(31*%s)' % pe), color=AMBER, blend=inout(tc0 - 2, None, 6), grp='Stopwatch_31_Menit')
    g.fade('LabelMenit', 's09_menit.png', F(920, 950), tc0, grp='Stopwatch_31_Menit')
    g.sfx('tick', tc0, -20, 1.4); g.sfx('ding11', tc1, -14); g.flash(tc1, 0.18, grp='Kilat_Penuh')
    g.focus('Sumber', 's09_src.png', F(540, 1430), w('tes') - 2, grp='Chip_Tes_PhoneArena')
    g.cap(2, w('cuma') - 4)
    g.focus_in(); g.focus_out()
    return g.done()


# ============================================================================ 10  IP68 + IP69, pressurised water jet
def a10():
    g = Pg(10); w = g.w
    ph = g.phone('HP', scr=g.screen('HP', [(0, 'scr_home.png')]), rot=(-8, [(0, 28), (175, 16)], -4))
    cm = g.cam((0, 0.1, 12.0), (0, 0.1, 0))
    r = g.render([ph], cm, halo=0.12)
    dbg(g, 'screen', (0, 0.2, TT / 2), (130, 175)); dbg(g, 'top', (0, 1.5, 0), (0,)); dbg(g, 'bottom', (0, -1.5, 0), (0,))
    # water drops on the viewfinder glass
    rng = random.Random(10); g.c.g('Butir_Air_Kaca')
    for i in range(9):
        x, y = rng.uniform(120, 960), rng.uniform(380, 1500); t = w('air') - 4 + i * 2; k = rng.randint(0, 2)
        cyy = '(%s-0.00025*max(time-%s,0))' % (num(py(y)), num(t))
        g.img = g.s.layer(g.img, 'Butir%d' % i, 's10_drop%d.png' % k, center=P(num(px(x)), cyy), size=rng.uniform(1.4, 2.4),
                          blend='(0.75*%s)' % inout(t, w('jadi') + 6, 6, 8))
    g.sfx('pop1', w('air') - 2, -20)
    g.pop('IP68', 's10_ip68.png', F(290, 340), w('IP68') - 2, size=0.75, grp='Lencana_IP68'); g.sfx('stamp2', w('IP68'), -16)
    g.pop('Plus', 's15_plus.png', F(540, 340), w('plus') - 2, size=0.45, grp='Lencana_IP69')
    g.pop('IP69', 's10_ip69.png', F(790, 340), w('IP69') - 2, size=0.75, grp='Lencana_IP69'); g.sfx('stamp2', w('IP69'), -16)
    # pressurised jet from the upper left + splash
    tj = w('semprotan') - 6; hit = g.scr((0.05, 0.25, TT / 2), tj + 10)
    g.line('Semprot', (-80, 560), hit, tj, d=6, tex='s10_jet.png', tw=1300, th=260, blend='(0.85+0.15*sin(time*1.9))', grp='Semprotan_Air')
    g.sfx('wh7', tj, -12); g.sfx('hum', tj + 4, -22, 1.4)
    g.c.g('Percikan_Air')
    for i in range(14):
        ang = math.radians(rng.uniform(-10, 120)); sp = rng.uniform(9, 20); t0 = tj + 6 + i * 1.3; P_ = 16.0
        f = '(((time-%s)%%%s)/%s)' % (num(t0), num(P_), num(P_))
        xe = '(%s+%s*%s*%s/%d)' % (num(hit[0] / W), num(sp * math.cos(ang)), f, num(P_), W)
        ye = '(%s+(%s*%s*%s-0.9*(%s*%s)^2)/%d)' % (num(py(hit[1])), num(sp * math.sin(ang)), f, num(P_), f, num(P_), H)
        g.img = g.s.layer(g.img, 'Percik%d' % i, 's10_drop%d.png' % (i % 3), center=P(xe, ye), size=rng.uniform(0.6, 1.1),
                          blend='(%s*(1-%s))' % (on(t0), f))
    g.ring(F(*hit), tj + 6, tex='ring_b.png', size=0.5, grp='Cincin_Semprot')
    g.focus('ChipSemprot', 's10_semprot.png', F(540, 1430), w('semprotan') + 4, grp='Chip_Semprotan')
    g.cap(1, w('jadi') - 4)
    g.focus_in(); g.focus_out()
    return g.done()


# ============================================================================ 11  thrown ~6 times by a 2-year-old
def a11():
    g = Pg(11); w = g.w
    th0, P_ = w('dilempar') - 3, 13
    hs = [0.75, 0.6, 0.8, 0.55, 0.7, 0.5]
    hits = [th0 + P_ * (k + 1) for k in range(6)]
    ty = '(%s+%s+%s)' % (slide(w('HP') - 6, 14, 0.0, 0.25), hop_expr(th0, P_, hs), slide(hits[-1], 12, 0.0, -0.25))
    ry = [(0, -20), (th0, 0)] + [(t, 180 * (k + 1)) for k, t in enumerate(hits)] + [(hits[-1] + 16, 1080 + 12)]
    rz = '(%s*16*sin((time-%s)*0.48)*iif(time<%s,1,0))' % (on(th0), num(th0), num(hits[-1]))
    ph = g.phone('HP', scr=g.screen('HP', [(0, 'scr_home.png')]), pos=(0, ty, 0), rot=(4, ry, rz))
    cm = g.cam((0, -0.18, 14.0), (0, -0.18, 0))
    r = g.render([ph], cm, halo=0.12)
    fy = g.at((0, -1.55, 0), 0)[1]
    if DBG: print('  floor y px', (1 - fy) * H, 'top', g.scr((0, 1.5, 0), 0))
    g.lay('Lantai', 's11_lantai.png', center=(0.5, fy), blend=inout(th0 - 8, None, 8), grp='Garis_Lantai')
    g.c.g('Tanda_Benturan')
    for k, t in enumerate(hits):
        g.img = g.s.layer(g.img, 'Bentur%d' % k, 's11_hit.png', center=(0.5, fy + 55.0 / H), size=0.9, blend='(%s*exp(-(time-%s)/5))' % (on(t), num(t)))
        g.sfx('thump', t, -12); g.sfx('dhit', t, -20, 0.6)
    g.focus('Sumber', 's11_src.png', F(540, 300), w('Kata') - 2, th0 - 4, grp='Chip_Android_Central')
    g.focus('ChipAnak', 's11_anak.png', F(170, 560), w('anak') - 2, grp='Chip_Anak_2_Tahun')
    n = 'min(6,floor((time-%s)/%s))' % (num(th0), num(P_))
    g.live('HitungLempar', F(930, 560), 0.075, 'Text("x"..string.format("%d", ' + n + '))', color=AMBER, blend=on(hits[0]), grp='Hitung_Lemparan')
    g.fade('LabelLempar', 's11_lemp.png', F(930, 640), hits[0], grp='Hitung_Lemparan')
    ta = w('tetap')
    g.af('AFKaca', g.follow((0, 0.1, TT / 2), ta - 8, 192), ta - 6, ta + 4, size=1.5)
    g.flare(F(540, 760), ta + 6, strength=0.6)
    g.cap(1, w('kacanya') - 6)
    g.focus_in(); g.iris_out(10)
    return g.done()


# ============================================================================ 12  weakness: 1.600 mm mush + heat throttling
def a12():
    g = Pg(12, tense=True); w = g.w; c = g.c; s = g.s
    tz0, tz1 = w('sampai') - 2, w('1.600mm') + 16
    tp = w('dan') - 4                                # switch to the performance part
    e = sm('(time-%s)/%s' % (num(tz0), num(tz1 - tz0)))
    zf = 'exp(2.0794*%s)' % e                        # 1 -> 8
    c.g('Jendela_Zoom_1600')
    vf = bg(c, 'ZoomDasar', W, H, color=(0.1, 0.085, 0.07))
    vf = place(s, vf, 'Tajam', s.loader('L_Tajam', 's12_sharp.png'), size=zf)
    vf = place(s, vf, 'Belepotan', s.loader('L_Belepotan', 's12_mush.png'), size='(0.6+0.4*%s)' % e, blend=sm('(%s-0.55)/0.35' % e))
    b = blur(c, 'ZoomKabur', vf, 0)
    c.set(b, 'XBlurSize', Expr('(3*%s+14*%s)' % (sm('(%s-0.5)/0.4' % e), sm('(time-%s)/10' % num(tp)))))
    k = bc(c, 'ZoomGelap', b, gain=1.0); c.set(k, 'Gain', Expr('(1-0.6*%s)' % sm('(time-%s)/10' % num(tp))))
    g.img = merge(c, 'ZoomM', g.img, k)
    g.lay('MerahLagi', 'red_vig.png', blend=0.85, grp='Nada_Kekurangan')
    g.focus('Chip200', 's12_200.png', F(540, 520), 8, tz0 + 4, grp='Chip_200mm')
    g.dial('SkalaZoom', 200, 1600, tz0, d=tz1 - tz0, t1=tp, y=330, ta=10)
    g.focus('Chip1600', 's12_1600.png', F(540, 520), tz1 - 4, tp, grp='Chip_1600mm')
    g.af('AFGagal', (0.5, 0.5), tz0 + 6, w('kebablasan') - 2, t1=tp, size=1.4, lock_col='af_r.png', sound=False)
    g.sfx('focus', tz0 + 6, -18, 2.0); g.sfx('denied', w('kebablasan') - 2, -14)
    g.pop('Cap', 's12_stamp.png', F(540, 960), w('kebablasan'), tp, size=0.9, grp='Cap_Kebablasan'); g.sfx('stamp2', w('kebablasan'), -12)
    g.cap(1, w('hasilnya') - 4, tp)
    # heat -> performance drops
    tq = w('performanya') - 2
    g.fade('Termometer', 's12_thermo.png', F(190, 1000), tq, d=8, grp='Termometer')
    g.rise('IsiTermo', 's12_thermo_fill.png', 190, 1280, tq + 6, d=w('panas') - tq, grp='Termometer')
    g.fade('Grafik0', 's12_perf.png', F(400, 780), tq + 4, grp='Grafik_Performa')
    g.wipe('Grafik', 's12_graph.png', 290, 1000, tq + 4, d=w('turun') - tq + 4, grp='Grafik_Performa', sound=None)
    g.fade('Grafik1', 's12_time.png', F(880, 1215), tq + 8, grp='Grafik_Performa')
    g.focus('ChipTurun', 's12_turun.png', F(640, 1330), w('turun') - 2, grp='Chip_Performa_Turun')
    g.sfx('riser', tq, -22, 1.6); g.sfx('distort', w('turun'), -20)
    g.cap(2, w('turun') - 2)
    g.iris_in(10); g.focus_out()
    return g.done()


# ============================================================================ 13  4 years of updates vs 7
def a13():
    g = Pg(13, tense=True); w = g.w
    ph = g.phone('HP', scr=g.screen('HP', [(0, 'scr_home.png')]), rot=(4, [(0, -20), (150, 12)], 0), pos=(0, 0.0, 0))
    cm = g.cam((0, -1.4, 22.0), (0, -1.4, 0))
    r = g.render([ph], cm, halo=0.12)
    dbg(g, 'top', (0, 1.5, 0), (0,)); dbg(g, 'bottom', (0, -1.5, 0), (0,)); dbg(g, 'topright', (PW / 2, 1.5, 0), (0,))
    g.pop('Android', 's13_android.png', F(830, 420), w('Android') - 2, size=0.8, grp='Ikon_Android'); g.sfx('pop3', w('Android'), -16)
    g.fade('LabelUpdate', 's13_lab.png', F(540, 1010), w('cuma') - 2, grp='Label_Jaminan_Update')
    y1, y2 = 1150, 1370
    g.fade('HPIni', 's13_hpini.png', F(150, y1 - 70), w('dijanjikan') - 2, grp='Baris_HP_Ini')
    g.fade('Pesaing', 's13_pesaing.png', F(160, y2 - 70), w('kalah') - 2, grp='Baris_Pesaing')
    t4 = w('4')
    for k in range(7):
        x = 240 + 100 * k
        g.fade('Kosong1_%d' % k, 's13_off.png', F(x, y1), w('dijanjikan') + k, size=0.85, grp='Baris_HP_Ini')
        if k < 4:
            g.pop('Nyala1_%d' % k, 's13_on_r.png', F(x, y1), t4 - 2 + 3 * k, size=0.85, grp='Baris_HP_Ini'); g.sfx('tick', t4 - 2 + 3 * k, -18, 0.3)
        g.fade('Kosong2_%d' % k, 's13_off.png', F(x, y2), w('kalah') + k, size=0.85, grp='Baris_Pesaing')
        g.pop('Nyala2_%d' % k, 's13_on_w.png', F(x, y2), w('7') - 8 + 2 * k, size=0.85, grp='Baris_Pesaing'); g.sfx('tick', w('7') - 8 + 2 * k, -20, 0.25)
    g.focus('Empat', 's13_4.png', F(880, y1 - 70), w('tahun') - 2, size=0.6, grp='Baris_HP_Ini')
    g.focus('Tujuh', 's13_7.png', F(880, y2 - 70), w('tahun', 2) - 2, size=0.6, grp='Baris_Pesaing')
    g.sfx('denied', w('tahun') - 2, -16)
    g.cap(1, w('kalah') - 4)
    g.focus_in(); g.focus_out()
    return g.done()


# ============================================================================ 14  price of the phone
def a14():
    g = Pg(14); w = g.w
    ph = g.phone('HP', scr=g.screen('HP', [(0, 'scr_home.png')]), rot=(3, [(0, -22), (128, 10)], 0))
    cm = g.cam((0, -0.58, 13.0), (0, -0.58, 0))
    r = g.render([ph], cm, halo=0.13)
    dbg(g, 'top', (0, 1.5, 0), (0,)); dbg(g, 'bottom', (0, -1.5, 0), (0,))
    g.af('AFHP', F(540, 760), 6, 18, t1=40, size=2.2)
    g.sheen(r, 30, d=24)
    tp = w('Rp18.999.000') - 2
    g.focus('Plat', 's14_plate.png', F(540, 1430), tp - 8, grp='Label_Harga_HP', dy=-0.01)
    v = '(18999000*%s)' % sm('(time-%s)/%s' % (num(tp), 34))
    g.count('Harga', F(258, 1405), 0.1, v, millions=True, color=AMBER, anchor=-1, grp='Hitung_Harga_HP')
    g.sfx('coins', tp, -16, 1.2); g.sfx('chaching', tp + 34, -14)
    g.focus_in(); g.focus_out()
    return g.done()


# ============================================================================ 15  prices of the lens and the grip
def a15():
    g = Pg(15); w = g.w; s = g.s
    e = g.extender('Lensa')
    zmid = -TT / 2 - EXT_LEN / 2
    e = move(s, e, pos=(-TELE[0], -TELE[1], -zmid), name='LensaTengah')
    e = move(s, e, pos=(0, [(0, 1.25), (242, 1.2)], 0), rot=(-24, [(0, 40), (242, 120)], 10), name='LensaGerak')
    gp = g.grip('GripS')
    gp = move(s, gp, pos=tuple(-v for v in GRIP_C), name='GripTengah')
    tg = w('grip') - 4
    gp = move(s, gp, pos=([(0, 4.0), (tg, 4.0), (tg + 16, 0)], -0.75, 0), rot=(-28, [(0, -40), (242, 30)], -8), name='GripGerak')
    cm = g.cam((0, 0.2, 12.5), (0, 0.2, 0))
    r = g.render([e, gp], cm, halo=0.15)
    if DBG: print('  lens', g.atpx((0, 1.3, 0), 0), 'grip', g.atpx((0, -0.75, 0), 0))
    g.sheen(r, 14, d=24)
    tl = w('Rp2.999.000') - 2
    g.focus('TagLensa', 's15_lensa.png', F(540, 880), tl, grp='Harga_Lensa_Tambahan'); g.sfx('coin2', tl + 2, -16)
    g.pop('Tambah', 's15_plus.png', F(540, 1045), w('dan') - 2, size=0.5, grp='Tanda_Tambah'); g.sfx('pop3', w('dan'), -16)
    g.sfx('wh3', tg, -16); g.sfx('thump', tg + 16, -18)
    tgp = w('Rp1.599.000') - 2
    g.focus('TagGrip', 's15_grip.png', F(540, 1600), tgp, grp='Harga_Grip'); g.sfx('coin2', tgp + 2, -16)
    g.focus_in(); g.iris_out(10)
    return g.done()


# ============================================================================ 16  REVEAL
def a16():
    g = Pg(16); w = g.w
    tv = w('vivo')
    tl0, tl1 = w('Telephoto') - 2, w('Extender') - 2          # the extender docks while "Telephoto Extender" is said
    tg0, tg1 = w('Kit') - 8, w('Kit') + 8                      # the grip slides on at "Kit"
    ph = g.phone('HP', logo=True, ext=[(tl0, 9.0), (tl1, 0)], ext_spin=[(tl0, -120), (tl1, 0)], grip=[(tg0, 4.0), (tg1, 0)],
                 rot=([(0, 8), (60, 6), (261, 4)], [(0, 196), (60, 212), (261, 222)], 0))
    m0 = g.wpt('HP', MOD_C + (ZM,), 0)
    cm = g.cam([(0, (m0[0] + 0.2, m0[1] + 0.1, m0[2] + 4.4)), (tv - 4, (m0[0] + 0.2, m0[1] + 0.1, m0[2] + 4.7)), (60, (0.25, -0.05, 16.4)), (261, (0.25, -0.05, 15.8))],
               [(0, m0), (tv - 4, m0), (60, (0.25, -0.05, 0)), (261, (0.25, -0.05, 0))])
    r = g.render([ph], cm, halo=0.17)
    dbg(g, 'module', MOD_C + (ZM,), (0, 30)); dbg(g, 'top', (0, 1.5, 0), (60, 261)); dbg(g, 'grip', (0, -2.25, 0), (60, 261)); dbg(g, 'lens', EXT_FRONT, (60, 261))
    g.flare(g.at(g.wpt('HP', MOD_C + (ZM,), tv), tv), tv, d=30, strength=1.0)
    g.sfx('boom', tv, -12); g.sfx('win', tv + 2, -16)
    g.sfx('wh5', tl0, -14); g.sfx('click5', tl1, -10); g.sfx('thump', tl1, -16)
    g.sfx('wh3', tg0, -16); g.sfx('click5', tg1, -12)
    g.sheen(r, tv + 34, d=26)
    g.focus('Nama', 's16_nama.png', F(540, 330), tv - 2, d=10, grp='Nama_vivo_X300_Pro')
    g.wipe('Kit', 's16_kit.png', 540 - 354, 440, w('Telephoto') - 2, d=18, grp='Telephoto_Extender_Kit_Zeiss')
    g.flare(F(540, 440), w('Zeiss') - 2, d=24, strength=0.7, ghosts=False)
    g.focus('Rilis', 's16_rilis.png', F(540, 1640), w('resmi') - 2, grp='Chip_Resmi_Indonesia')
    g.sfx('ding12', w('resmi'), -16); g.sfx('stamp2', w('20') - 2, -20)
    g.iris_in(10); g.focus_out()
    return g.done()


# ============================================================================ 17  the full set costs nearly a real camera
def a17():
    g = Pg(17); w = g.w
    tb = 134
    ph = g.phone('HP', logo=True, ext=0, grip=0, press=[(tb - 6, 0), (tb - 2, 1.0), (tb + 4, 1.0), (tb + 8, 0)], rot=LAND,
                 post=[(None, ([(0, -16), (144, -12)], [(0, 24), (144, 16)], 0))])
    cm = g.cam([(0, (0.1, -1.86, 21.5)), (144, (0.1, -1.86, 20.5))], [(0, (0.1, -1.86, 0)), (144, (0.1, -1.86, 0))])
    r = g.render([ph], cm, halo=0.15)
    dbg(g, 'top', (0, 1.5, 0), (0, 144)); dbg(g, 'grip', GRIP_C, (0,)); dbg(g, 'lens', EXT_FRONT, (0,))
    ts = w('satu') - 2
    g.focus('Set', 's17_set.png', F(540, 930), ts, grp='Harga_Satu_Set'); g.sfx('coins', ts, -18, 0.8)
    g.pop('Kira', 's17_approx.png', F(540, 1110), w('hampir') - 2, size=0.5, grp='Tanda_Hampir_Sama'); g.sfx('pop3', w('hampir'), -16)
    g.focus('Kamera', 's17_cam.png', F(540, 1290), w('kamera') - 4, size=0.75, grp='Kamera_Beneran')
    g.wipe('KameraTeks', 's17_camw.png', 540 - 243, 1460, w('beneran') - 4, grp='Kamera_Beneran')
    g.blink(tb)
    g.img = fade_to(g.s, g.img, tb + 2, 144, grp='Hitam_Akhir')
    g.focus_in()
    return g.done()


SCENES = {k: globals()['a%02d' % k] for k in range(1, 18)}

if __name__ == '__main__':
    ks = [int(a) for a in sys.argv[1:]] or list(range(1, 18))
    for k in ks:
        if DBG: print('--- scene', k)
        SCENES[k]()
