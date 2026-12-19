# adegan.py - the 17 scenes of Video 2 "Nothing Phone (4a) Pro" (style "Glyph Dot Matrix", see gaya.py / 02_Storyboard).
#   python adegan.py            -> all scenes      python adegan.py 1 3 7 -> only those
# Word frames come from words.json via p.w('word'); every node sits in a named Fusion group.
import sys
from gaya import *

CAM0 = 11.5


def cam_std(p, keys=None, tkeys=None, flen=35):
    keys = keys or [(0, (0, 0.1, CAM0))]
    tkeys = tkeys or [(t, (v[0], v[1], 0)) for t, v in keys]
    return p.cam(keys, tkeys, flen)


def ease(t0, d):
    return sm('(time-%s)/%s' % (num(t0), num(d)))


def zoomview(p, name, items, cen=(540, 900), size=1.0, t_on=0, t_off=None):
    """photo viewfinder: items [(t0, tex, s0, s1, d)] stacked on a 810x1080 canvas (clipped), each fading in over
    3 frames and scaling s0 -> s1 over d frames; frame + brackets on top"""
    c = p.c; c.g(name)
    cv = bg(c, name + 'Kanvas', 810, 1080, alpha=0.0)
    for i, (t0, tex, s0, s1, d) in enumerate(items):
        L = p.s.loader('L_%s%d' % (name, i), tex)
        cv = merge(c, '%s_M%d' % (name, i), cv, L)
        c.set(cv, 'Size', Expr(slide(t0, d, s0, s1))); c.set(cv, 'Blend', Expr(ease(t0, 3)))
    cr = c.add('Crop', name + 'Crop', {'Input': Conn(cv), 'XSize': 810, 'YSize': 1080})
    cc = (px(cen[0]), py(cen[1]))
    p.img = place(p.s, p.img, name, cr, center=cc, size=size, blend=on(t_on, t_off))
    p.img = p.s.layer(p.img, name + 'Bingkai', 'vf_frame.png', center=cc, size=size, blend=on(t_on, t_off))
    return p.img


def ring_at(p, grp, pt_px, t0, until=None, size=0.5, tex='ring_w.png', period=26):
    p.img = ring2d(p.s, p.img, grp, (px(pt_px[0]), py(pt_px[1])), t0, tex, period=period, n=3, gap=8, size=size, until=until)
    return p.img


# ======================================================================= 1  zoom 140x, hampir nggak kepakai
def a01():
    p = Pg(1); hp_ = p.hp
    zoom = p.w('zoom'); kali = p.w('kali'); tapi = p.w('tapi'); kata = p.w('kata', 2); hampir = p.w('hampir')
    rot = ([(0, 10), (tapi, 2)], [(0, 204), (tapi, 188)], [(0, -8), (tapi, -2)])
    g = p.glyph('Matriks', [(0, None, 'zoom')])
    hp = p.phone('HP', None, rot=rot, glyph=g)
    lp = loc_back(*PERI_PX, island=True)
    wp = world(lp, (keyat(rot[0], 100), keyat(rot[1], 100), keyat(rot[2], 100)))
    cm = p.cam([(0, (0.5, 0.3, 10.5)), (zoom - 6, (0.4, 0.4, 9.0)), (kali + 6, (wp[0] * 0.98, wp[1], wp[2] + 1.15))],
               [(0, (0, 0.2, 0)), (zoom - 6, (0, 0.4, 0)), (kali + 6, wp)])
    p.render([hp], cm, blend=on(0, tapi))
    e = 'min(max((time-%s)/%s,0),1)' % (num(zoom), num(kali - zoom + 4))
    v = '(1+139*%s*%s*%s)' % (e, e, e)
    p.dotcount('Angka_Zoom', (0.5, py(420)), 0.17, v, suffix='X', blend=on(zoom, tapi), grp='Penghitung_Zoom')
    p.blinkin('Skala_Zoom', 's01_scale.png', (0.5, py(1400)), zoom, tapi)
    mx = '(%s+%s*sqrt(%s))/%d' % (num(70), num(880), e, W)
    p.lay('Penanda_Zoom', 's01_mark.png', center=P(mx, num(py(1352))), blend=on(zoom, tapi), grp='Skala_Zoom')
    # after "tapi": the 140x photo is mush
    zoomview(p, 'Foto_Zoom', [(tapi, 's01_z1.png', 1.0, 1.25, 12), (tapi + 11, 's01_z35.png', 1.0, 1.3, 11),
                              (tapi + 21, 's01_z12.png', 1.0, 1.3, 11), (tapi + 31, 's01_z40.png', 1.0, 1.3, 12),
                              (tapi + 42, 's01_z140.png', 1.0, 1.12, 40)], cen=(540, 930), size=0.88, t_on=tapi)
    p.pop('Chip_140X', 's01_140.png', (px(230), py(520)), tapi + 42, size=0.9)
    p.fade('Kata_Reviewer', 's01_rev.png', (0.5, py(300)), kata, dy=0.01)
    p.pop('Stempel', 's01_stamp.png', P('0.5', '(%s+%s)' % (num(py(930)), shake(hampir, 0.01))), hampir, size=1.0, dur=6)
    p.cap(1, zoom - 2, tapi); p.cap(2, kata, hampir - 2)
    p.flash(tapi)
    p.dw_out(p.N - 8)
    p.sfx('hum', 0, -20, 3.5); p.sfx('wh2', 4, -13); p.sfx('zoom', zoom, -8); p.sfx('beep8', kali, -13)
    p.sfx('focus', tapi + 2, -12); p.sfx('zoom', tapi + 12, -14); p.sfx('glitch9', tapi + 42, -14)
    p.sfx('stamp2', hampir, -6); p.sfx('bass', hampir, -9)
    return p.done()


# ======================================================================= 2  137 lampu LED, gambar dan angka
def a02():
    p = Pg(2); hp_ = p.hp
    t137 = p.w('137'); lampu = p.w('lampu'); nampilin = p.w('nampilin'); gambar = p.w('gambar'); angka = p.w('angka')
    items = [(t137 + 3 * k, t137 + 3 * (k + 1), 'spiral%02d' % k) for k in range(14)] + [(t137 + 42, gambar, 'spiral14'),
                                                                                      (gambar, angka, 'smile'), (angka, None, 'n137')]
    g = p.glyph('Matriks', items)
    scr = p.screen('Layar_Depan', [(0, 'scr_home.png')])
    rot = ([(0, 2), (6, 2), (30, 8), (p.N, 6)], [(0, -16), (6, -16), (30, 196), (p.N, 188)], [(0, 0), (30, 3), (p.N, 1)])
    hp = p.phone('HP', scr, rot=rot, glyph=g)
    mxl = loc_back(*MATRIX_PX, island=True)
    wm = world(mxl, (keyat(rot[0], lampu), keyat(rot[1], lampu), keyat(rot[2], lampu)))
    cm = p.cam([(0, (0, 0.1, 11.5)), (t137, (0, 0.3, 10.0)), (lampu, (wm[0] * 0.5, wm[1] * 0.7, 6.6)), (p.N, (wm[0] * 0.5, wm[1] * 0.7, 6.2))],
               [(0, (0, 0.1, 0)), (t137, (0, 0.3, 0)), (lampu, (wm[0] * 0.5, wm[1] * 0.7, 0)), (p.N, (wm[0] * 0.5, wm[1] * 0.7, 0))])
    p.render([hp], cm)
    e = 'min(max((time-%s)/42,0),1)' % num(t137)
    p.dotcount('Angka_137', (0.5, py(330)), 0.13, '(137*%s)' % e, color=RED, blend=on(t137 - 1), grp='Penghitung_LED')
    mp = p.atpx(wm, lampu + 4)
    p.line('Garis_Keterangan', (mp[0] - 60, mp[1] + 120), (300, 1240), lampu, d=8)
    p.lay('Dot_Ujung', 'dot_r.png', center=(px(mp[0] - 60), py(mp[1] + 120)), blend=on(lampu), grp='Garis_Keterangan')
    p.scan('Label_137', 's02_lbl.png', 60, 1250, lampu + 6, nampilin, d=10)
    p.pop('Chip_Gambar', 's02_c1.png', (px(820), py(1300)), gambar, size=1.0)
    p.pop('Chip_Angka', 's02_c2.png', (px(820), py(1400)), angka, size=1.0)
    p.dw_in()
    p.cap(1, t137, nampilin - 2); p.cap(2, nampilin)
    p.sfx('wh2', 6, -12); p.sfx('scan', t137, -13, 1.6); p.sfx('beep11', lampu, -12); p.sfx('pop5', gambar, -10); p.sfx('pop5', angka, -10)
    return p.done()


# ======================================================================= 3  jam, baterai, timer, fase bulan
def a03():
    p = Pg(3)
    jadi = p.w('jadi'); jam = p.w('jam'); bat = p.w('baterai'); timer = p.w('timer'); fase = p.w('fase')
    items = [(0, jam, 'wave'), (jam, bat, 'clock'), (bat, bat + 6, 'bat_lo'), (bat + 6, timer, 'bat')]
    items += [(timer + 6 * k, timer + 6 * (k + 1) if k < 3 else fase, 'timer%d' % k) for k in range(4)]
    items += [(fase + 6 * k, fase + 6 * (k + 1) if k < 3 else None, 'moon%d' % k) for k in range(4)]
    g = p.glyph('Matriks', items)
    hp = p.phone('HP', None, pos=(0, -0.25, 0), rot=([(0, -10), (p.N, -6)], [(0, 206), (p.N, 194)], [(0, 7), (p.N, 3)]), glyph=g)
    cm = p.cam([(0, (0.3, 0.75, 6.4)), (p.N, (0.1, 0.65, 6.0))], [(0, (0.15, 0.6, 0)), (p.N, (0.05, 0.6, 0))])
    p.render([hp], cm)
    ts = [jam, bat, timer, fase]
    for k in range(4):
        y = 1180 + 140 * k; t1 = ts[k + 1] if k < 3 else None
        p.blinkin('Mode_%d_Nyala' % k, 's03_c%d_on.png' % k, (px(60 + tsize('s03_c%d_on.png' % k)[0] / 2.0), py(y)), ts[k] - 1, t1, grp='Daftar_Mode')
        if t1: p.lay('Mode_%d_Redup' % k, 's03_c%d_off.png' % k, center=(px(60 + tsize('s03_c%d_off.png' % k)[0] / 2.0), py(y)), blend=on(t1), grp='Daftar_Mode')
        p.sfx('beep8', ts[k], -13)
    p.flash(0)
    p.sfx('tick', timer, -18, 1.5)
    return p.done()


# ======================================================================= 4  diatur sendiri, hati tiap pesan dari pacar
def a04():
    p = Pg(4); hp_ = p.hp
    diatur = p.w('diatur'); hati = p.w('hati'); tiap = p.w('tiap'); pesan = p.w('pesan'); pacar = p.w('pacar')
    scr = p.screen('Layar_Editor', [(0, 'scr_edit_0.png'), (diatur, 'scr_edit_1.png'), (diatur + 10, 'scr_edit_2.png'),
                                    (diatur + 20, 'scr_edit_3.png'), (diatur + 30, 'scr_edit_4.png'), (diatur + 40, 'scr_edit_5.png'),
                                    (hati, 'scr_edit_6.png')])
    items = [(pesan + 8 * k, pesan + 8 * (k + 1), 'heart' if k % 2 == 0 else 'heart_s') for k in range((p.N - pesan) // 8 + 1)]
    g = p.glyph('Matriks', items)
    rot = ([(0, -4), (tiap, -3), (tiap + 16, 6), (p.N, 4)], [(0, 10), (tiap, 6), (tiap + 16, 194), (p.N, 186)], [(0, -2), (tiap + 16, 2)])
    hp = p.phone('HP', scr, rot=rot, glyph=g)
    cm = p.cam([(0, (0, 0.1, 8.8)), (tiap, (0, 0.2, 8.4)), (tiap + 16, (0, 0.5, 7.4)), (p.N, (0, 0.5, 7.0))],
               [(0, (0, 0.1, 0)), (tiap, (0, 0.2, 0)), (tiap + 16, (0, 0.5, 0)), (p.N, (0, 0.5, 0))])
    p.render([hp], cm)
    # tap on SAVE
    btn = world(loc_front(500, 1741), (keyat(rot[0], hati), keyat(rot[1], hati), keyat(rot[2], hati)))
    ring_at(p, 'Ketuk_Simpan', p.atpx(btn, hati), hati, until=tiap - 2, size=0.18)
    mxl = loc_back(*MATRIX_PX, island=True)
    wm = world(mxl, (keyat(rot[0], pesan + 10), keyat(rot[1], pesan + 10), keyat(rot[2], pesan + 10)))
    ring_at(p, 'Denyut_Lampu', p.atpx(wm, pesan + 10), pesan, size=0.42, tex='ring_r.png', period=16)
    p.pop('Notif_Pacar', 's04_notif.png', (0.5, py(330)), pesan, size=1.0)
    p.flash(0)
    p.cap(1, diatur, tiap); p.cap(2, tiap + 2)
    p.sfx('click3', diatur + 10, -16); p.sfx('click3', diatur + 30, -16); p.sfx('click5', hati, -10); p.sfx('wh3', tiap, -10)
    p.sfx('msg', pesan, -6); p.sfx('pop1', pacar, -13)
    return p.done()


# ======================================================================= 5  ditelungkupkan, mode senyap, notifikasi lewat lampu
def a05():
    p = Pg(5)
    telungkup = p.w('ditelungkupkan'); mode = p.w('mode'); senyap = p.w('senyap'); notif = p.w('notifikasi'); cukup = p.w('cukup')
    land = telungkup + 22
    items = [(mode, notif, 'bell')] + [(notif + 12 * k, notif + 12 * k + 7, 'env') for k in range((p.N - notif) // 12 + 1)]
    g = p.glyph('Matriks', items)
    scr = p.screen('Layar_Depan', [(0, 'scr_home.png')])
    rz = [(0, 0), (telungkup, 0), (land, 180)]
    hp = p.phone('HP', scr, pos=(0, [(0, 0), (telungkup, 0), (telungkup + 11, 0.5), (land, 0)], 0.2), rot=(-90, [(0, -6), (p.N, 4)], rz), glyph=g)
    cm = p.cam([(0, (0, 8.6, 5.6)), (p.N, (0, 8.0, 5.0))], [(0, (0, 0, 0.2)), (p.N, (0, 0, 0.2))])
    p.render([hp], cm, halo=0.12)
    for k, t in enumerate((0, telungkup + 30, telungkup + 35, telungkup + 40, telungkup + 45)):
        nxt = [telungkup + 30, telungkup + 35, telungkup + 40, telungkup + 45, notif][k]
        p.lay('Gelombang_%d' % k, 's05_wave%d.png' % k, center=(px(420), py(330)), blend=on(t, nxt), grp='Gelombang_Suara')
    p.pop('Lonceng_Senyap', 's05_bell.png', (px(900), py(330)), senyap, size=0.62)
    mxl = loc_back(*MATRIX_PX, island=True)
    rot_end = (-90, keyat([(0, -6), (p.N, 4)], notif), 180)
    wm = world(mxl, rot_end, pos=(0, 0, 0.2))
    mp = p.atpx(wm, notif)
    ring_at(p, 'Kedip_Notifikasi', mp, notif, size=0.4, tex='ring_w.png', period=24)
    p.pop('Chip_Notifikasi', 's05_notif.png', (px(420), py(330)), notif + 2, size=1.0)
    p.flash(0)
    p.cap(1, mode, cukup - 2); p.cap(2, cukup)
    p.sfx('wh1', telungkup, -10); p.sfx('thump', land, -10); p.sfx('switch', mode, -10)
    for k in range(4): p.sfx('beep11', notif + 12 * k, -18)
    return p.done()


# ======================================================================= 6  aluminium utuh, 7,95 mm, 210 gram
def a06():
    p = Pg(6)
    alu = p.w('aluminium'); tebal = p.w('tebalnya'); t795 = p.w('795'); mm = p.w('milimeter'); berat = p.w('beratnya'); t210 = p.w('210'); gram = p.w('gram')
    g = p.glyph('Matriks', [(0, None, 'all', '0.0'), (alu, tebal, 'wave')])
    rot = ([(0, 4), (tebal, 2), (t795, 0)], [(0, 196), (tebal, 186), (t795, 270)], [(0, -4), (tebal, 0)])
    pos = (0, [(0, 0), (berat, 0), (berat + 14, 0.2)], 0); scl = [(0, 1.0), (berat, 1.0), (berat + 14, 0.8)]
    hp = p.phone('HP', None, pos=pos, rot=rot, glyph=g, scale=scl)
    cm = p.cam([(0, (0, 0.1, 10.8)), (tebal, (0, 0.1, 10.6)), (t795, (0, 0.1, 10.5)), (p.N, (0, 0.1, 10.5))],
               [(0, (0, 0.1, 0)), (t795, (0, 0.1, 0)), (p.N, (0, 0.1, 0))])
    r = p.render([hp], cm, halo=0.12)
    p.sheen(r, alu - 2, d=28)
    p.pop('Chip_Aluminium', 's06_alu.png', (0.5, py(330)), alu, tebal, size=1.0)
    # thickness gauge (phone edge-on, strip centred on x=540)
    p.blinkin('Garis_Tebal', 's06_dim.png', (0.5, py(1150)), t795, berat)
    v = 'min(max((time-%s)/30,0),1)*795' % num(t795)
    p.dotlive('Angka_Tebal', (px(868), py(1150)), 0.075, [('Text(string.format("%%d,%%02d MM", floor(floor(%s)/100), floor(%s)%%100))' % (v, v), None)],
              blend=on(t795, berat), grp='Angka_Tebal')
    # weight: scale platform under the phone
    bot = p.atpx(world((HPA.PW / 2, -HPA.PH / 2, 0), (0, 270, 0), (0, 0.2, 0), 0.8), berat + 16)
    p.fade('Timbangan', 's06_scale.png', (0.5, py(bot[1] + 70)), berat + 4, dy=-0.02)
    p.dotcount('Angka_Berat', (0.5, py(bot[1] + 200)), 0.1, 'min(max((time-%s)/%s,0),1)*210' % (num(t210 - 6), num(gram - t210)), suffix=' G',
               blend=on(t210 - 6), grp='Angka_Berat')
    p.flash(0)
    p.cap(1, alu, tebal)
    p.sfx('wh5', 4, -13); p.sfx('spark3', alu, -11); p.sfx('wh2', tebal, -12); p.sfx('scan', t795, -14, 1.2); p.sfx('beep8', mm, -14)
    p.sfx('thump', t210 - 6, -9); p.sfx('beep11', gram, -12)
    return p.done()


# ======================================================================= 7  6,83 inci 144Hz, Snapdragon 7 Gen 4
def a07():
    p = Pg(7); hp_ = p.hp
    t683 = p.w('683'); inci = p.w('inci'); hz = p.w('144hz'); dengan = p.w('dengan'); pros = p.w('prosesor'); snap = p.w('snapdragon')
    scr = p.screen('Layar_Depan', [(0, 'scr_home.png')])
    rot = ([(0, -3), (dengan, -3), (dengan + 18, -38), (p.N, -36)], [(0, 6), (dengan, 4), (dengan + 18, 14), (p.N, 10)], 0)
    c = p.c; c.g('Chip_Prosesor')
    Lc = p.s.loader('L_Chip', 's07_chip.png')
    chp = plane(c, 'ChipP', 1.05, 1.05, img=Lc)
    z = '(%s+%s*%s)' % (num(hp_.TT / 2 - 0.06), num(0.95), ease(dengan + 8, 22))
    chip3d = c.add('Transform3D', 'ChipNaik', {'SceneInput': Conn(chp), 'Transform3DOp.Translate.Y': -0.15, 'Transform3DOp.Translate.Z': Expr(z)})
    hp = p.phone('HP', scr, pos=(0, -0.3, 0), rot=rot)
    # chip moves with the phone: same transform as the phone body
    chipm = move(p.s, chip3d, pos=(0, -0.3, 0), rot=rot, name='ChipGerak')
    cm = p.cam([(0, (0, -0.1, 12.6)), (dengan, (0, -0.1, 12.6)), (dengan + 18, (0, 0.2, 10.6)), (p.N, (0, 0.2, 10.2))],
               [(0, (0, -0.2, 0)), (dengan + 18, (0, 0.1, 0)), (p.N, (0, 0.1, 0))])
    p.render([hp, chipm], cm)
    rt = (keyat(rot[0], t683 + 6), keyat(rot[1], t683 + 6), 0)
    a = p.atpx(world(loc_front(80, 2060), rt, (0, -0.3, 0)), t683 + 6); b = p.atpx(world(loc_front(920, 76), rt, (0, -0.3, 0)), t683 + 6)
    p.line('Garis_Diagonal', a, b, t683, d=14, t1=hz, tex='line_r.png')
    p.lay('Diag_Ujung_A', 'dot_r.png', center=(px(a[0]), py(a[1])), blend=on(t683, hz), grp='Garis_Diagonal')
    p.lay('Diag_Ujung_B', 'dot_r.png', center=(px(b[0]), py(b[1])), blend=on(t683 + 14, hz), grp='Garis_Diagonal')
    p.scan('Label_Inci', 's07_inch.png', 540 - tsize('s07_inch.png')[0] / 2.0, 240, t683 + 10, hz - 2, d=8)
    # refresh meter
    p.blinkin('Meter_Off', 's07_arc_off.png', (0.5, py(330)), hz - 2, dengan, grp='Meter_144Hz')
    p.frames('Meter_Nyala', 's07_arc_%d.png', [(hz + 7 * k, k) for k in range(5)], center=(0.5, py(330)), grp='Meter_144Hz', blend=on(hz, dengan))
    p.dotcount('Angka_Hz', (0.5, py(380)), 0.07, '(60+84*min(max((time-%s)/32,0),1))' % num(hz), suffix=' HZ', blend=on(hz, dengan), grp='Meter_144Hz')
    p.flash(0)
    p.cap(1, pros)
    p.sfx('wh1', t683, -12); p.sfx('beep8', inci, -14); p.sfx('scan', hz, -13, 1.2); p.sfx('beep11', hz + 32, -14)
    p.sfx('wh6', dengan + 6, -11); p.sfx('energy', snap, -11)
    return p.done()


# ======================================================================= 8  stabil di atas 97 persen, cuma hangat
def a08():
    p = Pg(8)
    terus = p.w('terus'); t97 = p.w('97'); persen = p.w('persen'); bodi = p.w('bodinya'); hangat = p.w('hangat')
    p.frames('Grafik_Tes', 's08_bars_%02d.png', [(0, 0)] + [(15 + 4 * k, k) for k in range(1, 21)], center=(0.5, py(800)), blend=on(0, bodi))
    p.blinkin('Label_97', 's08_97.png', (px(80), py(538)), 20, bodi)
    p.lay('Sumbu_Tes', 's08_axis.png', center=(0.5, py(1140)), blend=on(15, bodi), grp='Grafik_Tes')
    p.dotcount('Angka_97', (0.5, py(360)), 0.15, '(97*%s)' % ease(t97, 22), suffix='%', blend=on(t97, bodi), grp='Angka_Performa', color=RED)
    # warm body: phone + thermometer
    scr = p.screen('Layar_Depan', [(0, 'scr_home.png')])
    hp = p.phone('HP', scr, pos=(-0.62, 0.05, 0), rot=(-4, [(0, 30), (p.N, 14)], 0))
    cm = cam_std(p, [(0, (0, 0.1, 11.0))])
    p.render([hp], cm, blend=ease(bodi, 6))
    p.fade('Termometer', 's08_thermo.png', (px(800), py(900)), bodi + 2, dy=-0.02)
    p.fill('Isi_Termo', 's08_tfill.png', 40, 470, '(0.52*%s)' % ease(bodi + 6, hangat - bodi), (px(800), py(865)), 1.0, blend=on(bodi + 4))
    p.lay('Bola_Termo', 's08_bulb.png', center=(px(800), py(1135)), size=0.86, blend=ease(bodi + 2, 6), grp='Termometer')
    p.fade('Label_Panas', 's08_panas.png', (px(915), py(625)), bodi + 6)
    p.pop('Chip_Hangat', 's08_hangat.png', (px(900), py(860)), hangat, size=0.9)
    p.flash(0); p.flash(bodi, 0.6)
    p.cap(1, terus, t97); p.cap(2, hangat)
    p.sfx('scan', 15, -15, 2.5); p.sfx('beep8', t97, -12); p.sfx('ding11', persen, -14); p.sfx('hum', bodi + 2, -18, 1.4); p.sfx('pop5', hangat, -10)
    return p.done()


# ======================================================================= 9  periskop 50MP, optik 3,5x, ditarik 140x
def a09():
    p = Pg(9)
    zoom = p.w('zoom'); peri = p.w('periskop'); mp50 = p.w('50mp'); zoom2 = p.w('zoom', 2); t35 = p.w('35'); kali = p.w('kali')
    ditarik = p.w('ditarik'); sampai = p.w('sampai'); t140 = p.w('140'); kali2 = p.w('kali', 2)
    g = p.glyph('Matriks', [(0, None, 'zoom')])
    rot = ([(0, 6), (zoom2, 2)], [(0, 196), (zoom2, 188)], [(0, -4), (zoom2, 0)])
    hp = p.phone('HP', None, rot=rot, glyph=g)
    wp = world(loc_back(*PERI_PX, island=True), (keyat(rot[0], 40), keyat(rot[1], 40), keyat(rot[2], 40)))
    cm = p.cam([(0, (0.2, 0.9, 5.5)), (zoom2, (wp[0] * 0.6, wp[1] * 0.8, 3.4))], [(0, (0, 0.85, 0)), (zoom2, (wp[0] * 0.8, wp[1] * 0.9, 0))])
    p.render([hp], cm, blend=on(0, zoom2))
    p.scan('Diagram_Periskop', 's09_peri.png', 90, 1060, peri, zoom2, d=12)
    p.pop('Chip_Periskop', 's09_peri_lbl.png', (0.5, py(330)), peri - 2, zoom2, size=1.0)
    zoomview(p, 'Foto_Zoom', [(zoom2, 's09_z1.png', 1.0, 1.08, 20), (t35, 's09_z35.png', 1.0, 1.06, kali - t35),
                              (ditarik, 's09_z10.png', 1.0, 1.15, 11), (sampai, 's09_z30.png', 1.0, 1.2, 8),
                              (t140, 's09_z140.png', 1.0, 1.1, 40)], cen=(540, 900), size=0.88, t_on=zoom2)
    p.pop('Chip_Optik', 's09_opt.png', (px(330), py(410)), t35, ditarik, size=0.95)
    p.pop('Chip_Digital', 's09_dig.png', (px(340), py(410)), t140, size=0.95)
    p.flash(0); p.flash(zoom2)
    p.cap(1, mp50, zoom2); p.cap(2, t35, ditarik); p.cap(3, t140)
    p.sfx('focus', zoom, -12); p.sfx('beep8', mp50, -12); p.sfx('zoom', t35 - 2, -10); p.sfx('click_cam', kali, -14)
    p.sfx('zoom', ditarik, -12); p.sfx('glitch9', t140, -12); p.sfx('beep11', kali2, -14)
    return p.done()


# ======================================================================= 10  Tom's Guide: 3,5x lebih detail dari 5x Pixel 10
def a10():
    p = Pg(10)
    tes = p.w('tes'); zoom = p.w('zoom'); lebih = p.w('lebih'); zoom2 = p.w('zoom', 2); pixel = p.w('pixel')
    c = p.c; out = []
    for nm, tex, y, t0 in (('KartuA', 's10_a.png', 0.86, zoom), ('KartuB', 's10_b.png', -0.80, zoom2)):
        c.g('Kartu_' + nm[-1])
        L = p.s.loader('L_' + nm, tex); pl = plane(c, nm + 'P', 1.6, 1.6 * 760 / 860.0, img=L)
        out.append(move(p.s, pl, pos=([(0, 30), (t0 - 1, 30), (t0, 0)], y, 0), rot=([(0, 6), (p.N, 2)], [(0, 90), (t0, 90), (t0 + 14, -4), (p.N, 3)], 0), name=nm))
    cm = cam_std(p, [(0, (0, 0.05, 10.0)), (p.N, (0, 0.05, 9.7))])
    p.render(out, cm, halo=0.06, scrim=False)
    p.fade('Chip_Tes', 's10_test.png', (0.5, py(270)), tes, dy=0.01)
    p.pop('Lebih_Detail', 's10_check.png', (px(760), py(780)), lebih, size=0.9)
    p.flash(0)
    p.cap(1, lebih)
    p.sfx('beep8', tes, -14); p.sfx('wh3', zoom, -10); p.sfx('win', lebih, -10); p.sfx('wh3', zoom2, -10); p.sfx('click3', pixel, -15)
    return p.done()


# ======================================================================= 11  5.080 mAh, 24 jam, cas 1 jam
def a11():
    p = Pg(11)
    t5080 = p.w('5080'); mah = p.w('mah'); tes = p.w('tes'); tahan = p.w('tahan'); t24 = p.w('24'); jam = p.w('jam'); dicas = p.w('dicas')
    penuh = p.w('penuh'); jam2 = p.w('jam', 2)
    items = [(0, t5080, 'bat_lo'), (t5080, tahan, 'bat')] + [(tahan + 11 * k, tahan + 11 * (k + 1) if k < 3 else dicas, 'timer%d' % k) for k in range(4)]
    items += [(dicas + 10 * k, dicas + 10 * k + 5, 'bat') for k in range((p.N - dicas) // 10 + 1)]
    items += [(dicas + 10 * k + 5, dicas + 10 * (k + 1), 'bat_lo') for k in range((p.N - dicas) // 10 + 1)]
    g = p.glyph('Matriks', items)
    hp = p.phone('HP', None, pos=(0, 1.15, 0), scale=0.55, rot=(-6, [(0, 200), (p.N, 170)], 0), glyph=g)
    cm = cam_std(p, [(0, (0, 0.1, 11.5))])
    p.render([hp], cm)
    # battery + count
    p.fade('Baterai', 's11_bat.png', (px(330), py(1220)), 2, tes, size=0.78, dy=-0.02)
    p.fill('Isi_Baterai', 's11_fill.png', 250, 480, ease(5, mah - 5), (px(330), py(1235)), 0.78, blend='(%s*%s)' % (on(4), outk(tes, 5)))
    p.dotcount('Angka_mAh', (px(700), py(1180)), 0.12, '(5080*%s)' % ease(t5080, mah - t5080), blend='(%s*%s)' % (on(t5080), outk(tes, 5)), grp='Angka_mAh')
    p.dotlive('Satuan_mAh', (px(700), py(1320)), 0.07, [('Text("MAH")', None)], blend='(%s*%s)' % (on(t5080), outk(tes, 5)), color=GREY)
    # 24 hours
    p.fade('Chip_Engadget', 's11_test.png', (0.5, py(940)), tes, dicas, dy=0.01)
    p.frames('Cincin_24', 'ring24_%02d.png', [(tes, 0)] + [(tahan + int(round((t24 + 30 - tahan) * k / 12.0)), k) for k in range(1, 13)],
             center=(0.5, py(1250)), size=0.8, blend=on(tes, dicas))
    p.dotcount('Angka_24', (0.5, py(1250)), 0.075, '(24*%s)' % ease(tahan, jam - tahan), suffix=' JAM', blend=on(tahan, dicas), grp='Angka_24')
    # charge to 100 % in about 1 hour
    p.frames('Cincin_Cas', 'ring24_%02d.png', [(dicas, 0)] + [(dicas + int(round((jam2 - dicas) * k / 12.0)), k) for k in range(1, 13)],
             center=(0.5, py(1250)), size=0.8, blend=on(dicas))
    p.pop('Petir', 's11_bolt.png', (0.5, py(1200)), dicas + 2, size=0.6)
    p.dotcount('Persen_Cas', (0.5, py(1335)), 0.08, '(100*%s)' % ease(dicas, jam2 - dicas), suffix='%', blend=on(dicas + 2), grp='Persen_Cas')
    p.flash(0); p.flash(tes, 0.5, sound=False); p.flash(dicas, 0.5, sound=False)
    p.cap(1, tahan, dicas - 2); p.cap(2, penuh)
    p.dw_out(p.N - 8)
    p.sfx('energy', 5, -12); p.sfx('scan', t5080, -14, 1.5); p.sfx('beep8', mah, -12); p.sfx('beep8', tes, -14); p.sfx('tick', tahan, -18, 1.6)
    p.sfx('beep11', jam, -12); p.sfx('hum', dicas, -16, 1.8); p.sfx('ding12', jam2, -12)
    return p.done()


# ======================================================================= 12  klaim 5.000 nits, diukur 1.600 nits
def a12():
    p = Pg(12, tense=True)
    t5000 = p.w('5000'); nits = p.w('nits'); tapi = p.w('tapi'); diukur = p.w('diukur'); sekitar = p.w('sekitar'); t1600 = p.w('1600')
    scr = p.screen('Layar_Depan', [(0, 'scr_home.png'), (t1600, 'scr_home_dim.png')])
    hp = p.phone('HP', scr, pos=(-0.78, -0.05, 0), scale=0.82, rot=(-3, [(0, 22), (p.N, 16)], 0))
    cm = cam_std(p, [(0, (0, 0.1, 11.0))])
    p.render([hp], cm)
    p.pop('Matahari', 's12_sun.png', (px(300), py(330)), 4, size=0.75)
    p.lay('Garis_Dasar', 's12_base.png', center=(px(780), py(1420)), blend=on(t5000 - 4), grp='Grafik_Terang')
    p.fill('Batang_Klaim', 's12_bar_w.png', 170, 900, ease(t5000, nits - t5000 + 4), (px(690), py(970)), 0.9, blend=on(t5000))
    p.lay('Label_Klaim', 's12_klaim.png', center=(px(690), py(1465)), blend=on(t5000), grp='Grafik_Terang')
    p.dotcount('Angka_Klaim', (px(690), py(520)), 0.065, '(5000*%s)' % ease(t5000, nits - t5000 + 4), blend=on(t5000), grp='Angka_Klaim')
    p.fill('Batang_Ukur', 's12_bar_r.png', 170, 900, '(0.32*%s)' % ease(sekitar, t1600 - sekitar + 12), (px(880), py(970)), 0.9, blend=on(diukur))
    p.lay('Label_Ukur', 's12_ukur.png', center=(px(880), py(1465)), blend=on(diukur), grp='Grafik_Terang')
    p.dotcount('Angka_Ukur', (px(880), py(1110)), 0.065, '(1600*%s)' % ease(sekitar, t1600 - sekitar + 12), color=RED, blend=on(sekitar), grp='Angka_Ukur')
    p.dw_in()
    p.cap(1, t5000, tapi); p.cap(2, t1600)
    p.sfx('scan', t5000, -14, 1.0); p.sfx('beep8', nits, -14); p.sfx('buzz', t1600, -12); p.sfx('distort', t1600 + 4, -18)
    return p.done()


# ======================================================================= 13  IP65, 25 cm 20 menit, bukan buat berenang
def a13():
    p = Pg(13, tense=True)
    ip = p.w('ip65'); aman = p.w('aman'); t25 = p.w('25'); cm_ = p.w('cm'); selama = p.w('selama'); t20 = p.w('20'); menit = p.w('menit')
    bukan = p.w('bukan'); berenang = p.w('berenang')
    scr = p.screen('Layar_Depan', [(0, 'scr_home.png')])
    hp = p.phone('HP', scr, pos=([(0, -0.1), (aman, -0.1), (aman + 20, 0.25)], [(0, 0.35), (aman, 0.35), (aman + 20, -0.55)], 0), scale=0.78, rot=(-6, [(0, -18), (p.N, -8)], [(0, 4), (p.N, -2)]))
    cm = cam_std(p, [(0, (0, 0.1, 11.0))])
    p.render([hp], cm, blend='(1-0.7*%s)' % ease(bukan, 8))
    # drops before the dip
    for k in range(6):
        x = 0.2 + 0.12 * k; ph = 7 * k
        yy = '(1.05-((time+%d)%%30)/30*0.55)' % ph
        p.lay('Tetes_%d' % k, 's13_drop.png', center=P(num(x), yy), blend='(%s*%s)' % (on(ip, aman + 10), '0.8'), grp='Tetes_Air')
    p.pop('Badge_IP65', 's13_ip65.png', (0.5, py(330)), ip, bukan, size=0.8)
    # water band over the lower part
    wx = '(0.5+0.06*sin(time/9))'
    p.lay('Air', 's13_water.png', center=P(wx, '(%s+%s)' % (num(py(1500)), '0.25*(1-%s)' % ease(aman, 16))),
          blend='(%s*(1-0.6*%s))' % (on(aman), ease(bukan, 8)), grp='Air')
    p.blinkin('Penggaris', 's13_ruler.png', (px(930), py(1080)), t25 - 2, bukan)
    p.scan('Label_25cm', 's13_25.png', 1040 - tsize('s13_25.png')[0], 630, t25, bukan, d=8)
    p.frames('Timer_20', 'ring24_%02d.png', [(selama, 0)] + [(selama + int(round((menit - selama) * k / 12.0)), k) for k in range(1, 13)],
             center=(px(230), py(640)), size=0.5, blend=on(selama, bukan))
    p.dotcount('Angka_20', (px(230), py(640)), 0.065, '(20*%s)' % ease(selama, menit - selama), blend=on(selama, bukan), grp='Timer_20')
    p.pop('Chip_20Menit', 's13_20.png', (px(230), py(850)), t20, bukan, size=0.9)
    p.pop('Ikon_Berenang', 's13_swim.png', (0.5, py(820)), bukan, size=1.0)
    p.pop('Silang_Merah', 's13_cross.png', (0.5, py(820)), bukan + 8, size=1.1)
    p.flash(0)
    p.cap(1, ip, selama); p.cap(2, bukan)
    p.sfx('plop', ip, -8); p.sfx('wh1', aman, -12); p.sfx('plop', aman + 16, -14); p.sfx('scan', t25, -14, 1.0)
    p.sfx('tick', selama, -18, 1.3); p.sfx('beep8', menit, -14); p.sfx('buzz', bukan + 8, -12); p.sfx('denied', berenang, -14)
    return p.done()


# ======================================================================= 14  $499, versi India 7,4 juta
def a14():
    p = Pg(14)
    mulai = p.w('mulai'); t499 = p.w('499'); dolar = p.w('dolar'); versi = p.w('versi'); setara = p.w('setara'); t74 = p.w('74')
    c = p.c; c.g('Papan_Harga')
    fa = p.s.loader('L_PapanKosong', 's14_blank.png'); fa = p.s.layer(fa, 'PapanA', 's14_a.png', blend=on(t499))
    fb = p.s.loader('L_PapanB', 's14_b.png')
    w_, h_ = 1.8, 1.8 * 470 / 940.0
    pa = plane(c, 'PapanDepan', w_, h_, img=fa); pb = plane(c, 'PapanBelakang', w_, h_, pos=(0, 0, -0.01), rot=(180, 0, 0), img=fb)
    board = merge3d(c, 'Papan', [pa, pb])
    bm = move(p.s, board, pos=(0, 0.35, 0), rot=([(0, 8), (setara, 4), (setara + 16, 184), (p.N, 182)], [(0, -16), (p.N, 10)], 0), name='PapanGerak')
    cm = cam_std(p, [(0, (0, 0.2, 9.0)), (p.N, (0, 0.2, 8.6))])
    p.render([bm], cm, halo=0.08)
    p.pop('Chip_India', 's14_india.png', (0.5, py(1250)), versi, size=1.0)
    p.flash(0); p.flash(t499, 0.5, sound=False)
    p.cap(1, t499, setara); p.cap(2, t74)
    p.dw_out(p.N - 8)
    p.sfx('beep8', mulai, -14); p.sfx('scanbeep', t499, -10); p.sfx('coin2', dolar, -12); p.sfx('wh2', setara, -10); p.sfx('chaching', t74, -10)
    return p.done()


# ======================================================================= 15  REVEAL: Nothing Phone (4a) Pro, Maret 2026
def a15():
    p = Pg(15, logo=True)
    nothing = p.w('nothing'); phone = p.w('phone'); pro = p.w('pro'); rilis = p.w('rilis')
    g = p.glyph('Matriks', [(0, None, 'fourA')])
    scr = p.screen('Layar_Depan', [(0, 'scr_home.png')])
    rot = ([(0, 6), (40, 4), (62, 0), (p.N, -2)], [(0, 160), (40, 196), (62, 362), (p.N, 352)], [(0, -6), (40, 2), (p.N, 0)])
    hp = p.phone('HP', scr, pos=(0, -0.45, 0), scale=0.92, rot=rot, glyph=g)
    cm = cam_std(p, [(0, (0, 0.0, 11.5))])
    p.render([hp], cm, halo=0.16, scrim=False)
    p.scan('Nama_1', 's15_n1.png', 540 - tsize('s15_n1.png')[0] / 2.0, 230, nothing, None, d=10)
    p.scan('Nama_2', 's15_n2.png', 540 - tsize('s15_n2.png')[0] / 2.0, 400, phone, None, d=12)
    p.pop('Chip_Rilis', 's15_rilis.png', (0.5, py(1700)), rilis, size=1.0)
    p.dw_in()
    p.sfx('boom', 2, -11); p.sfx('spark7', nothing, -10); p.sfx('beep8', phone, -14); p.sfx('beep8', pro, -14); p.sfx('pop5', rilis, -10)
    return p.done()


# ======================================================================= 16  pertama aluminium utuh, belum resmi di Indonesia
def a16():
    p = Pg(16, logo=True)
    pertama = p.w('pertama'); alu = p.w('aluminium'); tapi = p.w('tapi'); belum = p.w('belum'); resmi = p.w('resmi')
    g = p.glyph('Matriks', [(0, tapi, 'fourA'), (tapi, None, 'cross')])
    hp = p.phone('HP', None, pos=(0, [(0, -0.2), (tapi, -0.2), (tapi + 14, 1.05)], 0), scale=[(0, 0.95), (tapi, 0.95), (tapi + 14, 0.55)],
                 rot=(-4, [(0, 168), (p.N, 214)], [(0, -3), (p.N, 3)]), glyph=g)
    cm = cam_std(p, [(0, (0, 0.0, 11.5))])
    p.render([hp], cm)
    p.scan('Badge_Pertama', 's16_first.png', 70, 230, pertama, tapi, d=10)
    p.pop('Chip_Aluminium', 's16_alu.png', (px(60 + tsize('s16_alu.png')[0] / 2.0), py(450)), alu, tapi, size=1.0)
    p.scan('Peta_Indonesia', 's16_map.png', 50, 1050, tapi + 6, resmi, d=14)
    p.blinkin('Peta_Merah', 's16_map_r.png', (px(50 + 490), py(1050 + tsize('s16_map_r.png')[1] / 2.0)), resmi)
    p.pop('Chip_Belum', 's16_belum.png', (0.5, py(965)), resmi, size=1.0)
    p.flash(0)
    p.cap(1, belum)
    p.sfx('ach', pertama, -12); p.sfx('beep8', alu, -14); p.sfx('glitch1', tapi, -14); p.sfx('scan', tapi + 6, -15, 1.0); p.sfx('denied', resmi, -10)
    return p.done()


# ======================================================================= 17  CTA: dan semua itu cuma bisa kejadian karena...
def a17():
    p = Pg(17, logo=True)
    karena = p.w('karena')
    items = [(12 * k, 12 * (k + 1), 'dots%d' % (k % 3 + 1)) for k in range(p.N // 12 + 1)]
    g = p.glyph('Matriks', items)
    rot = (-8, [(0, 200), (p.N, 192)], 4)
    hp = p.phone('HP', None, pos=(0, -0.4, 0), rot=rot, glyph=g)
    wm = world(loc_back(*MATRIX_PX, island=True), (-8, 196, 4), (0, -0.4, 0))
    cm = p.cam([(0, (wm[0] * 0.6, wm[1] * 0.9, 6.5)), (p.N, (wm[0] * 0.8, wm[1], 4.6))], [(0, (wm[0] * 0.6, wm[1] * 0.9, 0)), (p.N, (wm[0] * 0.8, wm[1], 0))])
    p.render([hp], cm)
    p.scan('Karena', 's17_karena.png', 540 - tsize('s17_karena.png')[0] / 2.0, 1500, karena, None, d=16, cols=9)
    p.img = fade_to(p.s, p.img, p.N - 8, p.N, grp='Padam')
    p.flash(0)
    for k in range(0, p.N - 10, 12): p.sfx('beep11', k, -20)
    p.sfx('hum', 0, -20, 3.0); p.sfx('switch', p.N - 7, -12)
    return p.done()


if __name__ == '__main__':
    ns = [int(x) for x in sys.argv[1:]] or list(range(1, 18))
    for n in ns: globals()['a%02d' % n]()
