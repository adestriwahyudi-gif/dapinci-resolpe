# adegan.py - the 16 scenes of Video 1 "Minimal Phone" (style "Halaman E-Ink", see gaya.py / 02_Storyboard).
#   python adegan.py            -> all scenes      python adegan.py 1 3 7 -> only those
# Word frames come from words.json via p.w('word'); every node sits in a named Fusion group.
import sys
from gaya import *

CAM0 = 12.0                                    # default camera distance: phone ~1130 px tall, room for captions


def cam_std(p, keys=None, tkeys=None, flen=35):
    keys = keys or [(0, (0, 0.1, CAM0))]
    tkeys = tkeys or [(t, (v[0], v[1], 0)) for t, v in keys]
    return p.cam(keys, tkeys, flen)


# ======================================================================= 1  hitam putih, video patah-patah
def a01():
    p = Pg(1); hitam = p.w('hitam'); nonton = p.w('nonton'); video = p.w('video'); patah = p.w('patah')
    items = [(0, 'scr_city.png')] + [(video + 5 * i, 'scr_vid_%02d.png' % (i % 14)) for i in range((p.N - video) // 5 + 1)]
    scr = p.screen('Layar_Video', items, ghost=0.3)
    hp = p.phone('HP', scr, pos=(0, [(0, -4.6), (32, 0.35)], 0),
                 rot=([(0, 25), (34, -6), (157, -3)], [(0, 200), (36, -14), (157, 9)], 0))
    cm = cam_std(p, [(0, (0, 0.05, 12.6)), (157, (0, 0.1, 11.6))])
    p.render([hp], cm)
    p.cap(1, hitam - 4, nonton - 2); p.cap(2, nonton - 2)
    p.pop('Chip_6fps', 's01_fps.png', (0.8, py(420)), patah, size=0.9)
    p.fade('Chip_60fps', 's01_fps60.png', (0.8, py(505)), patah + 8, size=0.8, dy=0.01)
    p.refresh(0)
    p.sfx('wh3', 6, -10); p.sfx('tick', video, -15, 2.0); p.sfx('pop3', patah, -9); p.sfx('click3', patah + 8, -14)
    return p.done()


# ======================================================================= 2  4,3 inci, kertas elektronik, buku digital
def a02():
    p = Pg(2); hp_ = p.hp
    t43 = p.w('43'); inci = p.w('inci'); jenis = p.w('jenis'); elek = p.w('elektronik'); hitam = p.w('hitam')
    kayak = p.w('kayak'); buku = p.w('buku')
    scr = p.screen('Layar_Halaman', [(0, 'scr_home.png'), (kayak, 'scr_book.png')])
    S = sm('(time-%s)/14' % num(t43 + 2))
    cen = P('(0.0362+0.4638*%s)' % S, '(0.0271+0.4729*%s)' % S)
    scr = p.on_screen(scr, 'GarisUkur', 's02_diag.png', center=cen, size=S, blend=on(t43 + 2, jenis + 4), grp='Garis_Ukur_43')
    # exploded e-ink layers in front of the screen (body-local), out on "kertas", back on "hitam"
    c = p.c; c.g('Lapisan_EInk')
    E = '(%s*(1-%s))' % (sm('(time-%s)/14' % num(jenis + 4)), sm('(time-%s)/12' % num(hitam)))
    sx, sy, sz = loc_front(500.5, 671); w_ = SW / TW_ * hp_.PW; h_ = SH / TW_ * hp_.PW
    lays = []
    for k, tex in enumerate(('s02_panel.png', 's02_ink.png', 's02_glass.png')):
        L = p.s.loader('L_Lapis%d' % k, tex)
        pl = plane(c, 'Lapis%d' % k, w_, h_, img=L)
        c.set(pl, 'MtlStdInputs.Diffuse.Opacity', Expr('min(1,%s*4)' % E))
        z = '(%s+%s*%s)' % (num(sz + 0.004), num(0.42 * (k + 1)), E)
        lays.append(c.add('Transform3D', 'LapisPos%d' % k, {'SceneInput': Conn(pl), 'Transform3DOp.Translate.X': sx,
                                                            'Transform3DOp.Translate.Y': sy, 'Transform3DOp.Translate.Z': Expr(z)}))
    hp = p.phone('HP', scr, extra_front=lays,
                 pos=([(0, 0), (t43, 0), (t43 + 12, 0.42)], 0.35, 0), scale=[(0, 1.0), (t43, 1.0), (t43 + 12, 0.86)],
                 rot=([(0, -4), (jenis, -4), (jenis + 14, -10), (hitam, -10), (hitam + 14, -3)],
                      [(0, 6), (jenis, -6), (jenis + 14, -38), (hitam, -38), (hitam + 14, -8)], 0))
    cm = cam_std(p, [(0, (0, 0.1, 11.6)), (175, (0, 0.1, 12.0))])
    p.render([hp], cm)
    p.pop('Angka_43', 's02_43.png', (0.22, py(700)), t43, jenis, size=0.95)
    p.fade('Chip_Inci', 's02_inci.png', (0.22, py(850)), inci, jenis, dy=0.01)
    for k, (nm, y) in enumerate((('s02_l1.png', 420), ('s02_l2.png', 560), ('s02_l3.png', 700))):
        p.ink('Label_Lapis%d' % (3 - k), nm, (0.3, py(y)), elek + 2 + 5 * k, hitam + 2, size=0.85)
    p.pop('Kapsul_Mikro', 's02_capsule.png', (0.2, py(1120)), elek + 14, hitam + 6, size=0.62)
    p.fade('EReader', 's02_ereader.png', (0.22, py(800)), kayak + 2, None, size=0.62, dx=-0.08, grp='Alat_Baca_Digital')
    p.ink('Label_EReader', 's02_ereader_lbl.png', (0.24, py(1130)), buku - 2, size=0.8)
    p.cap(1, t43 - 2, jenis - 1); p.cap(2, jenis - 1, kayak); p.cap(3, kayak)
    p.sfx('wh1', t43 + 2, -12); p.sfx('pop3', t43, -9); p.sfx('click3', inci, -12); p.sfx('tr10', jenis + 4, -11)
    p.sfx('wh1', hitam, -13); p.sfx('paper', kayak + 2, -12, 1.5); p.sfx('pop5', buku - 2, -11)
    return p.done()


# ======================================================================= 3  keyboard fisik 35 tombol, zaman dulu
KEY_BOTTOM = [1, 1, 5.0, 1.5, 1.5]


def key_centres():
    out = []
    for r in range(3):
        for i in range(10): out.append(key_xy(r, i))
    x = 52
    for wk in KEY_BOTTOM:
        w = 89.6 * wk; out.append((x + (w - 10) / 2.0, 1652 + 41)); x += w
    return out


def a03():
    p = Pg(3); kb = p.w('keyboard'); t35 = p.w('35'); tombol = p.w('tombol'); ngetik = p.w('ngetiknya'); zaman = p.w('zaman')
    items = [(0, 'scr_type_0.png')] + [(ngetik + 7 * i, 'scr_type_%d.png' % i) for i in range(1, 6)]
    scr = p.screen('Layar_Ketik', items)
    PY = 0.35
    hp = p.phone('HP', scr, pos=([(0, 0), (ngetik + 6, 0), (ngetik + 30, 0.42)], PY, 0),
                 scale=[(0, 1.0), (ngetik + 6, 1.0), (ngetik + 30, 0.86)], rot=(0, [(0, -6), (kb, 0), (ngetik + 6, 0), (ngetik + 30, -8)], 0))
    kyw = loc_front(500, 1543)[1] + PY
    ZK = 7.2
    cm = cam_std(p, [(0, (0, 0.1, CAM0)), (kb, (0, 0.0, CAM0 - 0.6)), (kb + 16, (0, kyw, ZK)), (ngetik + 6, (0, kyw, ZK)),
                     (ngetik + 30, (0, 0.1, CAM0))])
    p.render([hp], cm)
    # 35 key highlights (keys counted one by one), positions from the camera at rest on the keyboard
    c = p.c; c.g('Sorot_35_Tombol')
    Ls = {wk: p.s.loader('L_SorotTombol' + nm, 's03_keyhl_%s.png' % nm) for wk, nm in ((1, '1'), (1.5, '15'), (5.0, '5'))}
    ppt = p.pxsize(p.hp.PW / 1000.0, ZK) / 2.0          # screen px per (front texture px x2)
    for i, (x, y) in enumerate(key_centres()):
        q = loc_front(x, y); X, Y = p.at((q[0], q[1] + PY, q[2]), kb + 20)
        ti = t35 + i * 0.9
        wk = 1 if i < 30 else KEY_BOTTOM[i - 30]
        m = merge(c, 'Sorot%02d' % i, p.img, Ls[wk], center=(X, Y), size=ppt)
        c.set(m, 'Blend', Expr('(%s*(0.3+0.7*exp(-(time-%s)/6))*%s)' % (on(ti), num(ti), outk(ngetik + 2, 5))))
        p.img = m
    p.live('Hitung_35', (0.5, py(330)), 0.16, numfmt('min(35,max(0,(time-%s)/0.9+1))' % num(t35)), color=ORANGE,
           blend='(%s*%s)' % (on(t35), outk(ngetik + 2, 5)))
    p.ink('Chip_Tombol', 's03_tombol.png', (0.5, py(470)), tombol, ngetik + 2, size=0.9)
    p.fade('HP_Zaman_Dulu', 's03_oldphone.png', (0.21, py(780)), zaman - 6, None, size=0.78, dx=-0.08)
    p.ink('Label_Zaman', 's03_old_lbl.png', (0.25, py(1150)), zaman + 2, size=0.82)
    p.cap(1, kb - 2, ngetik - 2); p.cap(2, ngetik - 2, p.N - 14)
    p.page_out(p.N - 14, nxt=4)
    p.sfx('zoom', kb, -12, 1.2); p.sfx('tick', t35, -14, 1.1)
    for k in range(6): p.sfx('click3', ngetik + 7 * k + 2, -15)
    p.sfx('paper', zaman - 6, -13, 1.2)
    return p.done()


# ======================================================================= 4  tanpa cahaya biru, nyaman, jelas di bawah matahari
def a04():
    p = Pg(4); cahaya = p.w('cahaya'); biru = p.w('biru'); nyaman = p.w('nyaman'); jelas = p.w('jelas'); mata = p.w('matahari')
    scr = p.screen('Layar_Buku', [(0, 'scr_book.png')])
    hp = p.phone('HP', scr, pos=([(0, 0), (cahaya, 0), (cahaya + 14, 0.38)], [(0, 0.35), (cahaya, 0.35), (cahaya + 14, 0.0)], 0),
                 scale=[(0, 1.0), (cahaya, 1.0), (cahaya + 14, 0.76)],
                 rot=([(0, -3), (cahaya + 14, -6)], [(0, 8), (cahaya + 14, -12), (157, -5)], 0))
    cm = cam_std(p)
    p.render([hp], cm)
    T1 = jelas - 3; G1 = 'Perbandingan_Cahaya_Biru'; Y1 = 430
    p.fade('HP_LCD', 's04_lcd.png', (0.17, py(Y1)), cahaya + 2, T1, size=0.48, dx=-0.06, grp=G1)
    p.fade('Sinar_Biru', 's04_rays.png', (0.53, py(Y1)), cahaya + 6, T1, size=0.6, dx=-0.05, grp=G1)
    p.pop('Ikon_Mata', 'ic_eye.png', (0.86, py(Y1)), cahaya + 8, T1, size=0.52, grp=G1)
    p.ink('Label_Biru', 's04_lbl_b.png', (0.53, py(Y1 - 150)), cahaya + 8, T1, size=0.8, grp=G1)
    p.pop('Coret_Biru', 'ic_cross.png', (0.53, py(Y1)), biru + 2, T1, size=0.72, grp=G1)
    # clock: hours pass while reading
    G2 = 'Jam_Baca_Lama'; CY = 1020
    p.fade('Jam', 'ic_clock.png', (0.2, py(CY)), nyaman, jelas - 2, size=0.6, grp=G2)
    for nm, tex, sp in (('JarumJam', 'ic_hand_h.png', 1.0), ('JarumMenit', 'ic_hand_m.png', 12.0)):
        p.lay(nm, tex, center=(0.2, py(CY)), size=0.6, blend='(%s*%s)' % (sm('(time-%s)/6' % num(nyaman)), outk(jelas - 2, 5)),
              angle='(-%s*max(0,time-%s))' % (num(sp), num(nyaman)), grp=G2)
    # sun -> light bounces off the e-ink screen -> eye (vertex of the arrows on the screen)
    G3 = 'Matahari_Pantul'
    p.pop('Matahari', 'ic_sun.png', (0.33, py(455)), jelas, size=0.5, grp=G3)
    p.lay('MatahariPutar', 'ic_sun.png', center=(0.33, py(455)), size=0.5, blend='(0.35*%s)' % on(jelas + 8),
          angle='((time-%s)*1.2)' % num(jelas), grp=G3)
    p.fade('Pantulan', 's04_reflect.png', (0.646, py(670)), jelas + 6, size=0.75, grp=G3)
    p.pop('Mata_Jelas', 'ic_eye.png', (0.9, py(470)), jelas + 10, size=0.42, grp=G3)
    p.ink('Label_Pantul', 's04_lbl_e.png', (0.27, py(640)), mata, size=0.8, grp=G3)
    p.cap(1, cahaya - 4, nyaman - 2); p.cap(2, nyaman - 2, jelas - 2); p.cap(3, jelas - 2)
    p.sfx('wh3', cahaya, -11); p.sfx('pop5', cahaya + 8, -12); p.sfx('denied', biru + 2, -11); p.sfx('tick', nyaman, -15, 1.4)
    p.sfx('spark3', jelas, -12, 1.2); p.sfx('pop3', mata, -11)
    return p.done()


# ======================================================================= 5  Android 14 + Play Store, aplikasi tetap bisa dipasang
def a05():
    p = Pg(5); android = p.w('android'); play = p.w('play'); apl = p.w('aplikasi'); pasang = p.w('dipasang')
    items = [(0, 'scr_home.png')] + [(apl + 22 + 8 * i, 'scr_inst_%d.png' % i) for i in range(5)]
    scr = p.screen('Layar_Pasang', items)
    hp = p.phone('HP', scr, pos=(0, 0.3, 0), rot=(-4, [(0, -12), (156, 10)], 0))
    cm = cam_std(p)
    # six paper app cards fall in 3D into the screen
    c = p.c; c.g('Kartu_Aplikasi_3D'); cards = []
    tgt = world(loc_front(500.5, 671), pos=(0, 0.3, 0))
    for i in range(6):
        ti = apl + 3 + 4 * i; x0 = (-1.35, 1.25, -0.6, 0.75, -1.1, 0.3)[i]
        L = p.s.loader('L_KartuApp%d' % i, 's05_app%d.png' % i)
        pl = plane(c, 'KartuApp%d' % i, 0.56, 0.646, img=L)
        c.set(pl, 'MtlStdInputs.Diffuse.Opacity', Expr('(%s*(1-%s))' % (on(ti), sm('(time-%s)/4' % num(ti + 18)))))
        cards.append(move(p.s, pl, name='KartuJatuh%d' % i,
                          pos=([(ti, x0), (ti + 22, tgt[0])], [(ti, 3.3), (ti + 22, tgt[1])], [(ti, 1.4), (ti + 22, tgt[2] + 0.05)]),
                          rot=([(ti, 35), (ti + 22, 0)], 0, [(ti, (-28, 24, -16, 20, -24, 14)[i]), (ti + 22, 0)]),
                          scale=[(ti, 1.0), (ti + 14, 0.9), (ti + 22, 0.15)]))
        p.sfx('plop', ti + 20, -15)
    p.render([hp] + cards, cm)
    p.pop('Lencana_Android14', 's05_android.png', (0.27, py(300)), android - 2, size=0.85)
    p.pop('Lencana_PlayStore', 's05_store.png', (0.73, py(300)), play - 2, size=0.85)
    p.pop('Centang_Terpasang', 'ic_check.png', (0.84, py(640)), pasang, size=0.5)
    p.cap(1, android - 4, apl - 2); p.cap(2, apl - 2)
    p.sfx('pop3', android - 2, -9); p.sfx('pop3', play - 2, -9); p.sfx('wh7', apl + 2, -12); p.sfx('win', pasang, -10)
    return p.done()


# ======================================================================= 6  tulisan polos, tanpa ikon warna-warni
def a06():
    p = Pg(6); tulisan = p.w('tulisan'); tanpa = p.w('tanpa'); ikon = p.w('ikon'); warna = p.w('warna'); apl = p.w('aplikasi')
    scr = p.screen('Layar_Teks', [(0, 'scr_home.png')])
    hp = p.phone('HP', scr, pos=([(0, 0), (tanpa, 0), (tanpa + 14, 0.42)], [(0, 0.3), (tanpa, 0.3), (tanpa + 14, 0.25)], 0),
                 scale=[(0, 1.0), (tanpa, 1.0), (tanpa + 14, 0.8)], rot=([(0, -2), (161, -5)], [(0, 0), (tanpa, 3), (tanpa + 14, -12)], 0))
    sy = world(loc_front(500.5, 671), pos=(0, 0.3, 0))[1]
    cm = cam_std(p, [(0, (0, sy, 7.0)), (tulisan, (0, sy, 6.4)), (tanpa, (0, sy - 0.05, 6.2)), (tanpa + 16, (0, 0.1, CAM0))])
    p.render([hp], cm)
    G = 'HP_Biasa_Warna'
    p.fade('HP_Biasa', 's06_hpbiasa.png', (0.21, py(830)), tanpa + 2, None, size=0.62, dx=-0.1, angle=-5, grp=G)
    p.ink('Label_HP_Biasa', 's06_biasa_lbl.png', (0.21, py(490)), tanpa + 6, size=0.8, grp=G)
    p.pop('Coret_Ikon', 'ic_cross.png', (0.21, py(830)), warna + 2, size=0.8, grp=G)
    G2 = 'Meter_Godaan'
    p.fade('Meter', 's06_meter.png', (0.22, py(1250)), ikon + 6, size=0.5, grp=G2)
    ang = '(%s*(-70+130*%s)+(1-%s)*90)' % (on(ikon + 6), sm('(time-%s)/10' % num(apl)), on(ikon + 6))
    ang = '(%s+%s)' % (ang, swing(ikon + 8, 6, 10, 0.5))
    p.needle('JarumGodaan', 's06_needle.png', (0.22, py(1250)), 0.5, ang, (0.5, 1 - 270 / 330.0),
             blend=sm('(time-%s)/6' % num(ikon + 6)), grp=G2)
    p.cap(1, tulisan - 4, tanpa - 2); p.cap(2, tanpa - 2, p.N - 14)
    p.page_out(p.N - 14, nxt=7)
    p.sfx('zoom', 2, -14, 1.0); p.sfx('wh3', tanpa, -11); p.sfx('denied', warna + 2, -11); p.sfx('tick', ikon + 6, -16, 0.8)
    p.sfx('wh1', apl, -13)
    return p.done()


# ======================================================================= 7  baterai 3.000 mAh, tahan 2-3 hari
def a07():
    p = Pg(7); t3k = p.w('3000'); mah = p.w('mah'); tahan = p.w('tahan'); dua = p.w('dua'); tiga = p.w('tiga'); hari = p.w('hari')
    hp = p.phone('HP', None, pos=([(0, -0.45), (tahan, -0.45), (tahan + 12, -0.6)], 0.25, 0), scale=0.85,
                 rot=(0, [(0, -40), (24, 180), (tahan, 180), (tahan + 12, 194)], 0))
    cm = cam_std(p)
    # desk calendar: 3 pages, hinged at the top, flipped on "dua" and "tiga"
    c = p.c; c.g('Kalender_3D'); pages = []
    pw_, ph_ = 1.05, 1.15
    for k in range(3):
        L = p.s.loader('L_Kal%d' % k, 'cal_%d.png' % k)
        pl = plane(c, 'Kal%d' % k, pw_, ph_, pos=(0, -ph_ / 2, 0), img=L)
        tf = (dua, tiga, None)[k]
        if tf is not None:
            c.set(pl, 'MtlStdInputs.Diffuse.Opacity', Expr('(1-%s)' % sm('(time-%s)/3' % num(tf + 2))))
        xf = c.add('Transform3D', 'KalEngsel%d' % k, {'SceneInput': Conn(pl), 'Transform3DOp.Translate.Z': -0.03 * k})
        if tf is not None: c.set(xf, 'Transform3DOp.Rotate.X', Expr('(-180*%s)' % sm('(time-%s)/9' % num(tf - 2))))
        pages.append(xf)
    kal = merge3d(c, 'KalTumpuk', pages)
    kal = move(p.s, kal, name='KalMuncul', pos=(0.72, 0.9, 0.5), rot=(0, -10, 0), scale=[(0, 0.01), (tahan, 0.01), (tahan + 8, 1.0)])
    p.render([hp, kal], cm)
    # x-ray battery on the back + dither fill rising (choppy, e-ink)
    X, Y = p.at((-0.45, 0.25, 0.07), 40)
    T1 = tahan - 2; G = 'Baterai_XRay'
    p.fade('Baterai', 'ic_bat_w.png', (X, Y), 22, T1, size=0.875, grp=G)
    fr = steps(sm('(time-%s)/22' % num(t3k - 6)), 10)
    p.fill('IsiBaterai', 'bat_fill2_o.png', 252, 512, fr, (X, Y - 17.5 / H), 0.875,
           blend='(%s*%s)' % (sm('(time-22)/6'), outk(T1, 5)), grp=G)
    p.count('Angka_3000', (0.74, py(560)), 0.11, '(3000*%s)' % fr, blend='(%s*%s)' % (on(t3k - 4), outk(T1, 5)), grp='Angka_3000_mAh')
    p.ink('Chip_mAh', 's07_mah.png', (0.74, py(690)), mah, T1, size=1.0)
    p.pop('Teks_2_3_Hari', 's07_hari.png', (0.72, py(1180)), hari - 2, size=0.6)
    p.cap(1, t3k - 4, tahan - 2); p.cap(2, tahan - 2)
    p.sfx('wh2', 2, -12); p.sfx('scan', t3k - 6, -13, 1.2); p.sfx('pop5', mah, -11); p.sfx('pop1', tahan + 2, -12)
    p.sfx('page', dua - 2, -7); p.sfx('page', tiga - 2, -7); p.sfx('pop3', hari - 2, -9)
    return p.done()


# ======================================================================= 8  165 gram, jack 3,5 mm, sidik jari di tombol power
def a08():
    p = Pg(8); g165 = p.w('165'); jack = p.w('jack'); j35 = p.w('35'); sensor = p.w('sensor'); sidik = p.w('sidik'); power = p.w('power')
    scr = p.screen('Layar_Awal', [(0, 'scr_home.png')])
    A1, B0, B1, C0 = jack - 8, jack + 4, sensor - 8, sensor + 4
    hp = p.phone('HP', scr,
                 pos=([(0, 0.42), (A1, 0.42), (B0, 0), (B1, 0), (C0, -0.213)], [(0, 0.35), (A1, 0.35), (B0, -1.1), (B1, -1.1), (C0, -0.117)], 0),
                 scale=[(0, 0.8), (A1, 0.8), (B0, 1.0)],
                 rot=([(0, 0), (A1, 0), (B0, 42), (B1, 42), (C0, 0)], [(0, -10), (A1, -10), (B0, 0), (B1, 0), (C0, -75)], 0))
    CA = ((0, 0.1, CAM0), (0, 0.1, 0)); CB = ((-0.263, 1.015, 5.004), (-0.263, 0.015, 1.004)); CC = ((0, 0.15, 7.2), (0, 0.15, 0.795))
    ks = [(0, CA), (A1, CA), (B0 + 2, CB), (B1, CB), (C0 + 2, CC)]
    cm = p.cam([(t, v[0]) for t, v in ks], [(t, v[1]) for t, v in ks])
    p.render([hp], cm)
    # A: scale + 165 g
    GA = 'Timbangan_165g'
    p.fade('Timbangan', 'ic_scale.png', (0.22, py(600)), g165 - 4, A1 + 4, size=0.55, grp=GA)
    p.pop('Teks_165g', 's08_165.png', (0.22, py(850)), g165, A1 + 4, size=0.5, grp=GA)
    # B: 3.5 mm jack on the top edge, plug comes down into it
    GB = 'Jack_Audio_35'
    p.lay('Cincin_Jack', 's08_ring.png', center=(0.5, 0.5), size='(0.42*%s)' % pop_expr(jack + 6, 8),
          blend='(%s*%s)' % (on(jack + 6, B1), outk(B1, 4)), grp=GB)
    yplug = '(%s)' % slide(j35 - 6, 12, py(-260), py(960 - 210 + 8))
    p.lay('Steker_35', 'ic_plug.png', center=P('0.5', yplug), size=0.6, angle=180, blend='(%s*%s)' % (on(j35 - 6), outk(B1, 4)), grp=GB)
    p.pop('Teks_35mm', 's08_35.png', (0.26, py(560)), j35 + 4, B1, size=0.5, grp=GB)
    # C: fingerprint sensor in the power key (right side)
    GC = 'Sidik_Jari_Power'
    p.img = ring2d(p.s, p.img, GC, (0.5, 0.5), sidik, 's08_ring.png', period=26, n=3, gap=9, size=1.1)
    p.pop('Ikon_Sidik', 'ic_finger.png', (0.5, 0.5), sidik, size=0.42, grp=GC)
    for k, (nm, tt) in enumerate((('s08_li0.png', g165), ('s08_li1.png', jack), ('s08_li2.png', sensor))):
        w, h = tsize(nm); p.ink('Daftar_%02d' % (k + 1), nm, (px(62 + w * 0.68 / 2), py(230 + 72 * k)), tt, size=0.68, grp='Daftar_Fitur')
    p.cap(1, g165 - 4, jack - 2); p.cap(2, jack - 2, sensor - 2); p.cap(3, sensor - 2)
    p.sfx('pop3', g165, -9); p.sfx('thump', g165 + 4, -12); p.sfx('wh2', A1, -11); p.sfx('click3', j35 + 6, -8)
    p.sfx('pop5', j35 + 4, -12); p.sfx('wh2', B1, -11); p.sfx('beep8', sidik, -11); p.sfx('click5', power, -10)
    return p.done()


# ======================================================================= 9  kutipan 9to5Google, jadi jarang main HP
def a09():
    p = Pg(9); src = p.w('9to5google'); bikin = p.w('bikin'); jarang = p.w('jarang')
    c = p.c; c.g('Kartu_Kutipan_3D')
    Lq = p.s.loader('L_Kutipan', 's09_quote.png')
    q = plane(c, 'Kutipan', 1.6, 1.6 * 810 / 940.0, img=Lq)
    q = move(p.s, q, name='KutipanGerak', pos=(0, [(0, 0.6), (jarang, 0.6), (jarang + 12, 0.95)], [(0, 0.3), (184, 0.5)]),
             rot=([(0, -8), (16, 0)], [(0, 95), (16, 0), (184, -7)], 0), scale=[(0, 1.0), (jarang, 1.0), (jarang + 12, 0.8)])
    hp = p.phone('HP', p.screen('Layar_Mati', [(0, 'scr_blank.png')]),
                 pos=([(0, -3.0), (jarang, -3.0), (jarang + 12, -0.5)], -0.75, 0.2), scale=0.62,
                 rot=([(0, -55), (jarang + 12, -55)], [(0, 0), (jarang + 16, 0), (jarang + 30, 180)], [(0, -8), (jarang + 30, 12)]))
    cm = cam_std(p)
    p.render([q, hp], cm)
    G = 'Grafik_Waktu_Layar'
    for k in range(3):
        p.pop('Batang%d' % k, 's09_bar%d.png' % k, (0.62 + 0.12 * k, py(1170)), jarang + 8 + 5 * k, size=0.6, grp=G)
    p.ink('Label_Grafik', 's09_bars_lbl.png', (0.74, py(960)), jarang + 6, size=0.78, grp=G)
    p.cap(1, src - 4, bikin - 2); p.cap(2, bikin - 2, p.N - 14)
    p.page_out(p.N - 14, nxt=10)
    p.sfx('wh1', 0, -12); p.sfx('paper', 3, -14, 1.2); p.sfx('pop5', src, -12); p.sfx('wh3', jarang, -12)
    p.sfx('thump', jarang + 30, -11); p.sfx('pop3', jarang + 8, -12)
    return p.done()


# ======================================================================= 10  KURANGNYA: berbayang, tombol khusus
def a10():
    p = Pg(10); kur = p.w('kurangnya'); tampil = p.w('tampilannya'); bayang = p.w('berbayang'); pencet = p.w('pencet')
    tombol = p.w('tombol'); khusus = p.w('khusus'); layar = p.w('layar')
    p.tone()
    scr = p.screen('Layar_Bayangan', [(0, 'scr_ghost.png'), (layar - 1, 'scr_black.png'), (layar + 1, 'scr_blank.png'), (layar + 3, 'scr_home.png')])
    B0, B1 = pencet + 2, layar - 4
    hp = p.phone('HP', scr, pos=([(0, 0), (pencet - 4, 0), (B0, 0.2815), (B1, 0.2815), (layar + 6, 0)],
                                 [(0, 0.2), (pencet - 4, 0.2), (B0, -0.334), (B1, -0.334), (layar + 6, 0.2)], 0),
                 rot=(0, [(0, -6), (pencet - 4, 4), (B0, 70), (B1, 70), (layar + 6, 0)], 0))
    sy = world(loc_front(500.5, 671), pos=(0, 0.2, 0))[1]
    CB = ((0, 0.2, 5.77), (0, 0.2, 0.773))
    ks = [(0, ((0, 0.1, CAM0), (0, 0.1, 0))), (bayang - 6, ((0, 0.1, CAM0), (0, 0.1, 0))), (bayang + 6, ((0, sy, 7.6), (0, sy, 0))),
          (pencet - 4, ((0, sy, 7.6), (0, sy, 0))), (B0 + 2, CB), (B1, CB), (layar + 8, ((0, 0.1, CAM0 - 1), (0, 0.1, 0)))]
    cm = p.cam([(t, v[0]) for t, v in ks], [(t, v[1]) for t, v in ks])
    p.render([hp], cm)
    p.pop('Stempel_Kurangnya', 's10_kurang.png', (0.5, py(380)), kur + 2, bayang - 8, size=0.9, angle=None)
    p.img = ring2d(p.s, p.img, 'Tombol_Khusus', (0.5, 0.5), tombol, 's10_ring.png', period=22, n=2, gap=10, size=0.9, until=B1)
    p.fade('Chip_Berbayang', 's10_ghost_lbl.png', (0.5, py(300)), bayang + 4, pencet, size=0.9, dy=0.01)
    p.ink('Chip_Tombol_Khusus', 's10_btn_lbl.png', (0.5, py(1290)), khusus - 2, B1 + 4, size=0.85)
    p.img = flash(p.s, p.img, khusus + 6, peak=0.25, d=6, grp='Kilat_Tekan', color=PAPER)
    p.cap(1, tampil - 2, pencet - 2); p.cap(2, pencet - 2)
    p.refresh(0, strength=0.9)
    p.sfx('stamp2', kur + 3, -5); p.sfx('distort', bayang - 2, -13, 1.0); p.sfx('wh2', pencet - 4, -11)
    p.sfx('click5', khusus + 6, -7); p.sfx('glitch1', layar - 1, -10)
    return p.done()


# ======================================================================= 11  YouTube 3 jam = -78% baterai (Tom's Guide)
def a11():
    p = Pg(11); yt = p.w('youtube'); j3 = p.w('3'); jam = p.w('jam'); kuras = p.w('terkuras'); t78 = p.w('78'); toms = p.w('toms')
    p.tone()
    scr = p.screen('Layar_Video', [(0, 'scr_player.png')])
    hp = p.phone('HP', scr, pos=(-0.5, 0.2, 0), scale=0.82, rot=(-3, [(0, 14), (135, 4)], 0))
    cm = cam_std(p)
    p.render([hp], cm)
    XR = 0.74
    p.pop('Ikon_Putar', 'ic_play.png', (XR, py(330)), yt, kuras - 2, size=0.34, grp='Ikon_Video')
    G = 'Jam_3_Jam'
    p.fade('Jam', 'ic_clock.png', (XR, py(620)), j3 - 2, kuras - 2, size=0.5, grp=G)
    for nm, tex, sp in (('JarumJam', 'ic_hand_h.png', 3.0), ('JarumMenit', 'ic_hand_m.png', 36.0)):
        p.lay(nm, tex, center=(XR, py(620)), size=0.5, blend='(%s*%s)' % (sm('(time-%s)/6' % num(j3 - 2)), outk(kuras - 2, 5)),
              angle='(-%s*min(30,max(0,time-%s)))' % (num(sp), num(j3)), grp=G)
    p.pop('Teks_3_Jam', 's11_3jam.png', (XR, py(860)), jam, kuras - 2, size=0.5, grp=G)
    G2 = 'Baterai_Terkuras'
    p.fade('Baterai', 'ic_bat.png', (XR, py(700)), kuras - 2, size=0.62, grp=G2)
    fr = '(1-0.78*%s)' % steps(sm('(time-%s)/26' % num(kuras)), 13)
    p.fill('IsiBaterai', 'bat_fill2.png', 252, 512, fr, (XR, py(700) - 12.4 / H), 0.62, blend=sm('(time-%s)/6' % num(kuras - 2)), grp=G2)
    p.live('Persen_Baterai', (XR, py(950)), 0.07, 'Text(string.format("%%d%%%%", floor(100*%s+0.5)))' % fr, color=INK,
           blend=sm('(time-%s)/6' % num(kuras)), grp=G2)
    p.pop('Teks_Min78', 's11_78.png', (XR, py(1180)), t78, size=0.5, grp=G2)
    p.ink('Sumber_TomsGuide', 's11_src.png', (XR, py(1340)), toms - 2, size=0.8)
    p.cap(1, yt - 4, kuras - 2); p.cap(2, kuras - 2)
    p.sfx('pop3', yt, -10); p.sfx('tick', j3, -14, 1.2); p.sfx('pop5', jam, -11); p.sfx('distort', kuras, -14, 1.0)
    p.sfx('buzz', t78, -11); p.sfx('click3', toms - 2, -12)
    return p.done()


# ======================================================================= 12  performa memalukan, kamera 16MP kebiruan
def a12():
    p = Pg(12); malu = p.w('memalukan'); kam = p.w('kamera'); blk = p.w('belakang'); mp16 = p.w('16mp'); biru = p.w('kebiruan')
    p.tone()
    G = 'Skor_Performa'
    p.fade('Gauge', 's12_gauge.png', (0.5, py(560)), 0, kam - 2, size=0.85, grp=G)
    p.needle('JarumSkor', 's12_needle.png', (0.5, py(560)), 0.85, '(78+4*sin(time*0.9)+2*sin(time*2.3))', (0.5, 1 - 310 / 380.0),
             blend=outk(kam - 2, 5), grp=G)
    p.pop('Stempel_Memalukan', 's12_malu.png', (0.5, py(830)), malu, kam - 2, size=0.85)
    ring = (-0.51 + 0.3 + 0.0, 1.204 - 0.5, 0.09)          # back camera ring in world coords (phone at (0.3,-0.5) turned 180)
    hp = p.phone('HP', None, pos=([(0, 2.6), (kam - 4, 2.6), (kam + 10, 0.3)], -0.5, 0),
                 rot=([(kam - 4, 20), (kam + 10, 0)], [(kam - 4, 40), (kam + 12, 180), (176, 186)], 0))
    CB = ((ring[0] + 0.15, ring[1] - 0.1, 6.2), (ring[0] + 0.15, ring[1] - 0.1, 0))
    ks = [(0, ((0, 0.1, CAM0), (0, 0.1, 0))), (blk - 2, ((0, 0.1, CAM0), (0, 0.1, 0))), (blk + 12, CB)]
    cm = p.cam([(t, v[0]) for t, v in ks], [(t, v[1]) for t, v in ks])
    p.render([hp], cm, blend=on(kam - 4))
    X, Y = p.at(ring, blk + 14)
    p.img = ring2d(p.s, p.img, 'Cincin_Kamera', (X, Y), mp16, 's10_ring.png', period=24, n=2, gap=10, size=1.0, until=mp16 + 30)
    p.pop('Chip_16MP', 's12_16mp.png', (X, Y - 0.12), mp16, size=0.9)
    p.img = flash(p.s, p.img, mp16 + 10, peak=0.75, d=8, grp='Kilat_Foto')
    p.pop('Foto_Asli', 's12_foto_asli.png', (0.3, py(560)), mp16 + 16, size=0.5, angle=4)
    p.pop('Foto_Biru', 's12_foto_biru.png', (0.7, py(640)), biru - 8, size=0.56, angle=-5)
    p.fade('Sampel_Warna', 's12_swatch.png', (0.7, py(1030)), biru - 2, size=0.6, dy=-0.01)
    p.ink('Label_Kebiruan', 's12_biru_lbl.png', (0.7, py(1150)), biru, size=0.82)
    p.cap(1, 2, kam - 2); p.cap(2, kam - 2)
    p.sfx('pop1', 2, -12); p.sfx('stamp2', malu + 2, -5); p.sfx('wh2', kam - 4, -11); p.sfx('focus', blk + 4, -11, 1.0)
    p.sfx('click_cam', mp16 + 10, -7); p.sfx('pop5', mp16 + 16, -12); p.sfx('distort', biru - 6, -14, 0.9)
    return p.done()


# ======================================================================= 13  harga 499 dolar = Rp8,1 juta
def a13():
    p = Pg(13); d499 = p.w('499'); setara = p.w('setara'); r81 = p.w('81')
    G = 'Struk_Harga'
    PX, PY0 = 0.31, 300
    fr = '(0.36*%s+0.64*%s)' % (steps(cl('(time-2)/16'), 6), steps(cl('(time-%s)/20' % num(setara - 4)), 8))
    p.reveal_down('Struk', 's13_struk.png', 620, 1180, fr, PX, PY0 + 50, 0.75, grp=G)
    p.lay('Printer', 's13_printer.png', center=(PX, py(PY0)), size=0.75, grp=G)
    # 3D price tag flips from $499 to Rp8,1 jt
    c = p.c; c.g('Label_Harga_3D')
    La = p.s.loader('L_LabelA', 's13_tag_a.png'); Lb = p.s.loader('L_LabelB', 's13_tag_b.png')
    tw, th = 1.3, 0.75
    fa = plane(c, 'LabelDepan', tw, th, img=La); fb = plane(c, 'LabelBelakang', tw, th, pos=(0, 0, -0.004), rot=(0, 180, 0), img=Lb)
    tag = merge3d(c, 'LabelHarga', [fa, fb])
    flip = sm('(time-%s)/12' % num(r81 - 6))
    tag = move(p.s, tag, name='LabelGerak', pos=(0.66, [(0, 2.8), (d499 - 6, 2.8), (d499 + 6, 0.5)], 0.6),
               rot=([(0, 10), (d499 + 6, -6)], '(-22+180*%s+6*sin(time*0.08))' % flip, '(%s)' % swing(d499 + 6, 10, 20, 0.22)),
               scale=0.88)
    cm = cam_std(p)
    p.render([tag], cm, shadow=0.3)
    p.cap(1, d499 - 4, setara - 2); p.cap(2, setara - 2, p.N - 14)
    p.page_out(p.N - 14, nxt=14)
    p.sfx('tick', 2, -14, 0.6); p.sfx('chaching', d499, -9); p.sfx('wh3', d499 - 6, -12); p.sfx('tick', setara - 4, -14, 0.7)
    p.sfx('wh1', r81 - 6, -11); p.sfx('coins', r81, -12, 1.0)
    return p.done()


# ======================================================================= 14  REVEAL: Minimal Phone, Januari 2025
def a14():
    p = Pg(14, logo=True); mn = p.w('minimal'); jan = p.w('januari')
    items = [(0, 'scr_home.png')] + [(jan - 6 + 4 * k, 'scr_pack_%02d.png' % (k % 10)) for k in range((p.N - jan + 6) // 4 + 1)]
    scr = p.screen('Layar_Paket', items, ghost=0.25)
    hp = p.phone('HP', scr, pos=([(0, 0), (jan - 8, 0), (jan + 6, -0.38)], [(0, 0.05), (122, 0.0)], 0), scale=0.78,
                 rot=([(0, 18), (18, 0)], [(0, -300), (18, 180), (jan - 8, 180), (jan + 6, 352), (121, 360)], 0))
    cm = cam_std(p)
    p.render([hp], cm)
    p.pop('Nama_Minimal_Phone', 's14_nama.png', (0.5, py(330)), mn - 1, size=0.8)
    p.pop('Label_Kirim', 's14_label.png', (0.76, py(1150)), jan, size=0.55, angle=-6)
    p.cap(1, mn - 2, jan - 2); p.cap(2, jan - 2)
    p.refresh(0)
    p.sfx('wh6', 2, -12, 1.2); p.sfx('dhit', mn - 1, -5); p.sfx('spark7', mn, -12, 1.2); p.sfx('wh3', jan - 8, -12)
    p.sfx('stamp2', jan, -9)
    return p.done()


# ======================================================================= 15  versi 2 malah pakai layar AMOLED
def a15():
    p = Pg(15, logo=True, header=False, base='s15_bg.png'); lucu = p.w('lucunya'); versi = p.w('versi'); amo = p.w('amoled')
    c = p.c; c.g('Kertas_Robek')
    T = sm('(time-%s)/10' % num(amo - 1))
    p.lay('KertasAtas', 's15_paper_top.png', center=P('0.5', '(0.5+0.75*%s)' % T), angle='(-5*%s)' % T, grp='Kertas_Robek')
    p.lay('KertasBawah', 's15_paper_bot.png', center=P('0.5', '(0.5-0.8*%s)' % T), angle='(4*%s)' % T, grp='Kertas_Robek')
    p.lay('GridRobek', 'grid.png', blend='(0.6*(1-%s))' % T, grp='Kertas_Robek')
    p.lay('Header15', 'hdr_15.png', center=P('0.5', '(%s+0.75*%s)' % (num(py(104)), T)), angle='(-5*%s)' % T, grp='Kertas_Robek')
    scr = p.screen('Layar_AMOLED', [(0, 'scr_home.png'), (amo - 1, 'scr_black.png'), (amo + 1, 'scr_amoled.png')])
    hp = p.phone('HP', scr, pos=(0, 0.2, 0), scale='(0.9+0.06*%s*exp(-(time-%s)/8))' % (on(amo), num(amo)),
                 rot=(-3, [(0, -14), (amo, 6), (181, 12)], 0))
    cm = cam_std(p)
    p.render([hp], cm)
    p.pop('Stempel_Lucunya', 's15_lucu.png', (0.5, py(360)), lucu, amo - 4, size=0.85)
    p.pop('Chip_Versi2', 's15_v2.png', (0.78, py(560)), versi, size=0.8)
    p.pop('Teks_AMOLED', 's15_amoled.png', (0.5, py(330)), amo + 1, size=0.8)
    p.cap(1, versi - 2)
    p.sfx('stamp2', lucu, -8); p.sfx('pop5', versi, -11); p.sfx('paper', amo - 2, -6, 1.2); p.sfx('spark7', amo + 1, -10, 1.2)
    p.sfx('boom', amo, -12, 1.5)
    return p.done()


# ======================================================================= 16  solusi kecanduan atau gimmick mahal?
def a16():
    p = Pg(16); kal = p.w('kalian'); sol = p.w('solusi'); gim = p.w('gimmick'); mahal = p.w('mahal')
    hp = p.phone('HP', p.screen('Layar_Akhir', [(0, 'scr_home.png')]), pos=(0, 0.45, -0.6), scale=0.72,
                 rot=(-3, [(0, -8), (131, 8)], 0))
    c = p.c; c.g('Kartu_Pilihan_3D'); cards = []
    cw, chh = 1.15, 1.15 * 460 / 510.0
    for k, (tex, x, ry, t0) in enumerate((('s16_a.png', -0.78, 18, sol), ('s16_b.png', 0.78, -18, gim))):
        L = p.s.loader('L_Pilihan%d' % k, tex)
        pl = plane(c, 'Pilihan%d' % k, cw, chh, img=L)
        cards.append(move(p.s, pl, name='PilihanGerak%d' % k, pos=(x, '(0.15+0.03*sin(time*0.09+%d))' % k, 0.6),
                          rot=(0, [(t0, ry + (60 if k == 0 else -60)), (t0 + 10, ry)], 0),
                          scale='(0.001+0.999*%s)' % pop_expr(t0, 10)))
    cm = cam_std(p)
    p.render([hp] + cards, cm)
    # pencil hovers between the two check boxes (undecided)
    bx = []
    for k, (x, ry) in enumerate(((-0.78, 18), (0.78, -18))):
        lp = ((90 / 510.0 - 0.5) * cw, (0.5 - 90 / 460.0) * chh, 0)
        bx.append(p.at(world(lp, rot=(0, ry, 0), pos=(x, 0.15, 0.6)), 100))
    tip = 290 * 0.5 / H
    xs = slide(gim + 4, 10, bx[0][0], bx[1][0]); ys = slide(gim + 4, 10, bx[0][1], bx[1][1])
    cen = P('(%s+0.03+0.02*sin(time*0.2))' % xs, '(%s+%s+0.012*sin(time*0.25))' % (ys, num(tip)))
    p.lay('Pensil', 's16_pensil.png', center=cen, size=0.5, angle=-28, blend=sm('(time-%s)/6' % num(sol + 10)), grp='Pensil_Ragu')
    p.pop('Tanda_Tanya', 's16_q.png', (0.5, py(1250)), mahal + 2, size=0.45)
    p.ink('Chip_Komentar', 's16_komen.png', (0.5, py(1380)), mahal + 6, size=0.85)
    p.cap(1, kal - 4, sol - 2); p.cap(2, sol - 2)
    p.sfx('pop3', kal, -11); p.sfx('wh1', sol, -12); p.sfx('paper', sol + 10, -15, 0.8); p.sfx('wh1', gim, -12)
    p.sfx('paper', gim + 4, -15, 0.8); p.sfx('ding12', mahal + 2, -10)
    return p.done()


ALL = {i: globals()['a%02d' % i] for i in range(1, 17) if 'a%02d' % i in globals()}

if __name__ == '__main__':
    todo = [int(x) for x in sys.argv[1:]] or sorted(ALL)
    for k in todo: ALL[k]()
