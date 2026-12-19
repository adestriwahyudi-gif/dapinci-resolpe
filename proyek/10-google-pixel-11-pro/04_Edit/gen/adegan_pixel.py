# adegan_pixel.py - the 15 scenes of the Google Pixel 11 Pro cinematic Short (style "Cahaya Kontak", see gaya_pixel.py and
# the storyboard doc). python adegan_pixel.py -> all scenes; python adegan_pixel.py 1 7 -> only those.
# Word frames come from words.json via p.w('word'); every node sits in a named Fusion group (adez's rule).
import sys
from gaya_pixel import *

TT = HPA.TT; PH = HPA.PH; PW = HPA.PW
FLAT = (90, 180, 0)                      # face-down on the table, top end away from the camera, back up
LED_LOC = loc_back(*FLASH_TEX, bar=True)
BAR_LOC = loc_back(*BAR_TEX, bar=True)


def pulse(t0, base=0.78, amp=0.22, w=0.33):
    """incoming-call breathing of the LED, from t0"""
    return '(%s*(%s+%s*sin((time-%s)*%s)))' % (ease(t0, 4), num(base), num(amp), num(t0), num(w))


def bar_edge(p, name, t, side=1):
    """screen px of the left/right end of the bar's far (top) edge"""
    a = p.atpx(p.wpt(name, (side * BAR_W / 2 * 0.92, BAR_LOC[1] + BAR_H / 2, BAR_LOC[2]), t), t)
    return a


# ======================================================================= 1  hook: HP tengkurap, lampu menyala biru
def a01():
    p = Pg = Px(1)
    tahu = p.w('tahu'); siapa = p.w('siapa'); nelpon = p.w('nelpon'); cuma = p.w('cuma'); warna = p.w('warna')
    nyala = 12
    # background (adez: no empty backgrounds): night-city bokeh far away, comes up with the LED, thin smoke drifting
    p.latar('plate', soft=3, zoom=0.07, gain_expr='(0.18+0.42*%s)' % ease(nyala, 12))
    p.latar('haze', gain=0.55, apply='Screen', blend=0.4, zoom=0.04, drift=(0.0, 0.012))
    p.spot(0, 0.30, y=820, size=1.25)
    vib = '(0.006*sin(time*3.1)*iif(((time-%d)%%30)<18,1,0)*%s*iif(time<%d,1,0))' % (nyala, on(nyala), nelpon + 30)
    led = pulse(nyala)
    hp = p.phone('HP', None, pos=(vib, TT / 2, 0), rot=FLAT)
    tb = p.table(opacity=0.5)
    cm = p.cam([(0, (0, 9.2, 9.6)), (p.N, (0, 8.5, 8.7))], [(0, (0, 0, 0.28)), (p.N, (0, 0, 0.14))])
    dark = '(0.16+0.30*%s+0.10*%s)' % (ease(nyala, 6), led)          # the LED is the light: darkness until it glows
    p.render([tb, hp], cm, gain=dark)
    p.render([p.led_only('HP', [('biru', led)])], cm, name='LED')
    # practical light: blue pool on the table around the bar + bloom on the LED
    bx, by = p.atpx(p.wpt('HP', BAR_LOC, 60), 60)
    p.pool('S1', 'biru', '(0.55*%s)' % led, (bx + 40, by - 10), 0.95)
    p.bloom('S1', 'HP', 'biru', '(0.9*%s)' % led)
    a0, a1 = bar_edge(p, 'HP', 6, -1), bar_edge(p, 'HP', 6, 1)
    p.rim('Bar', (a0[0] - 30, a0[1] - 6), (a1[0] + 30, a1[1] - 6), 2, d=30, size=0.55)
    p.latar('dust', gain=0.9, soft=1.5, apply='Screen', blend=0.35, zoom=0.03)
    p.vignette(0.75)
    # incoming call card
    bob = '(0.004*sin(time*0.21))'
    p.pop('Kartu_Panggilan', 'kartu_panggilan.png', P('0.5', '(%s+%s)' % (num(py(330)), bob)), siapa, size=0.92,
          angle='(%s)' % swing(siapa, 3, 12, 0.6))
    p.cap(1, tahu, cuma - 1)
    p.cap(2, cuma)
    p.from_black(0, 10)
    p.sfx('drone', 0, -14, 5.2); p.sfx('vibrate', nyala, -10); p.sfx('vibrate', nyala + 30, -12); p.sfx('vibrate', nyala + 60, -13)
    p.sfx('glow', nyala, -14); p.sfx('pop', siapa, -14); p.sfx('riser', p.N - 60, -12, 2.0)
    return p


def windows(items, end, d=3):
    """items [(t, colour)] -> {colour: opacity expr}: each colour from its t until the next item (short cross-fade)"""
    out = {}
    for i, (t, col) in enumerate(items):
        nxt = items[i + 1][0] if i + 1 < len(items) else None
        e = '(%s%s)' % (ease(t, d), '' if nxt is None else '*' + cl('(%s-time)/%d' % (num(nxt), d)))
        out[col] = e if col not in out else '(%s+%s)' % (out[col], e)
    return out


BACK = (0, 180, 0)


# ======================================================================= 2  lampu kecil, warna beda tiap orang
def a02():
    p = Px(2)
    lampu = p.w('lampu'); kecil = p.w('kecil'); bisa = p.w('bisa'); beda = p.w('beda'); buat = p.w('buat'); orang = p.w('orang')
    seq = [(lampu, 'putih'), (bisa, 'biru'), (buat, 'pink'), (orang, 'hijau')]
    ops = windows(seq, p.N)
    hp = p.phone('HP', None, rot=BACK, leds=[(col, ops[col]) for col in ('putih', 'biru', 'pink', 'hijau')])
    by = BAR_LOC[1]; bz = TT / 2 + BAR_Z
    cm = p.cam([(0, (-0.32, by - 0.66, 2.9)), (40, (0.24, by - 0.74, 3.4)), (p.N, (0.26, by - 0.76, 3.55))],
               [(0, (-0.32, by - 0.36, bz)), (40, (0.24, by - 0.42, bz)), (p.N, (0.26, by - 0.44, bz))])
    p.render([hp], cm)
    for col in ('putih', 'biru', 'pink', 'hijau'):
        p.bloom('S2', 'HP', col, '(0.9*%s)' % ops[col], mm_=30)
    p.vignette(0.8)
    led_t = lambda t: p.atpx(p.wpt('HP', LED_LOC, t), t)
    p.label('lampu', p.follow('HP', LED_LOC), kecil, bisa - 4, dx=-150, dy=190)
    chips = [('ibu', 'biru', bisa, 1010), ('pacar', 'pink', buat, 1150), ('bos', 'hijau', orang, 1290)]
    for nm, col, t, y in chips:
        lx, ly = led_t(t)
        p.thread('Benang_' + nm.capitalize(), (540 + 154, y), (lx, ly + 30), t, d=6, tex='garis_%s.png' % col, grp='Kontak_' + nm.capitalize())
        p.pop('Kontak_' + nm.capitalize(), 'kontak_%s.png' % nm, (0.5, py(y)), t, size=0.88)
    p.cap(1, beda + 2, None, y=1452)
    p.sfx('whoosh', 0, -16); p.sfx('glow', lampu, -14)
    for nm, col, t, y in chips: p.sfx('pop', t, -14); p.sfx('ding', t + 2, -16)
    return p


# ======================================================================= 3  5 pilihan warna, HP ditelungkupin, tetap tahu
def a03():
    p = Px(3)
    lima = p.w('5'); pil = p.w('pilihan'); jadi = p.w('jadi'); dit = p.w('ditelungkupin'); nelpon = p.w('nelpon'); tanpa = p.w('tanpa')
    f0, f1 = dit - 10, dit + 2                                   # the fall
    spin = 22                                                    # lock screen faces the camera until here, then it turns
    p.latar('plate', gain=0.42, soft=3, zoom=0.07)
    p.latar('haze', gain=0.5, apply='Screen', blend=0.35, zoom=0.04, drift=(0.0, 0.012))
    # giant 5 behind the phone (2D, peeks out on both sides)
    p.pop('Angka_5', 'angka_5_redup.png', (0.5, py(640)), lima, t1=f0 + 4, size=1.5, grp='Angka_Raksasa_5')
    p.c.set(p.img, 'Blend', Expr('(0.88*%s)' % on(lima, f0 + 4)))
    k = cl('(time-%s)/%s' % (num(f0), num(f1 - f0)))
    theta = '(-90*%s*%s+5*exp(-(time-%s)/3)*abs(sin((time-%s)*0.7))*%s)' % (k, k, num(f1), num(f1), on(f1))
    led = pulse(nelpon)
    scr = p.screen('Layar', [(0, 'scr_kunci.png')])
    hp = p.phone('HP', scr, pos=(0, PH / 2, TT / 2), rot=(0, [(0, 24), (spin, 10), (f0 - 2, 182)], 0),
                 chain=[((0, 0, 0), (theta, 0, 0))], leds=[('pink', led)])
    tb = p.table(opacity=0.55)
    cm = p.cam([(0, (0, 1.3, 16.0)), (f0, (0, 1.35, 15.2)), (f1 + 18, (0, 8.9, 7.8)), (p.N, (0, 8.4, 7.1))],
               [(0, (0, 0.85, 0)), (f0, (0, 0.87, 0)), (f1 + 18, (0, 0, -1.15)), (p.N, (0, 0, -1.25))])
    p.render([tb, hp], cm, gain='(1-0.42*%s+0.08*%s)' % (ease(f1 + 24, 30), led))
    p.bloom('S3', 'HP', 'pink', '(0.95*%s)' % led, t0=nelpon - 2, mm_=55)
    p.vignette(0.85)
    # who is calling: the pink contact from scene 2 pops up above the glowing LED
    p.pop('Kontak_Pacar', 'kontak_pacar.png', p.follow('HP', LED_LOC, t0=nelpon, dx=-40, dy=-190), nelpon + 3, size=0.8,
          grp='Kontak_Pacar')
    # five colour orbs in front, one per beat
    cols = ['biru', 'pink', 'hijau', 'kuning', 'ungu']
    for i, col in enumerate(cols):
        p.pop('Bola_' + col.capitalize(), 'orb_%s.png' % col, (px(300 + 120 * i), py(1300)), pil + 3 * i, t1=f0 + 4, size=0.75,
              grp='Lima_Warna')
    p.cap(1, pil, f0)
    p.cap(2, tanpa)
    for i in range(5): p.sfx('ding', pil + 3 * i, -18 + i)
    p.sfx('whoosh', spin + 2, -17); p.sfx('whoosh', f0, -14); p.sfx('thud', f1, -10); p.sfx('vibrate', nelpon, -12)
    p.sfx('glow', nelpon, -15)
    return p


# ======================================================================= 4  tetap nyala saat senyap, kedip biru saat AI mikir
def a04():
    p = Px(4)
    lampu = p.w('lampunya'); tetap = p.w('tetap'); mode = p.w('mode'); dan = p.w('dan'); kedip = p.w('kedip'); biru = p.w('biru')
    asis = p.w('asisten'); mikir = p.w('mikir')
    p.latar('plate', gain=0.40, soft=3, zoom=0.06)
    p.latar('plate2', gain=0.40, soft=3, zoom=0.06, blend=ease(kedip - 4, 12))
    p.latar('haze', gain=0.5, apply='Screen', blend=0.3, zoom=0.04, drift=(0.0, 0.01))
    kuning = '(%s*%s*(0.88+0.12*sin(time*0.25)))' % (ease(lampu, 5), cl('(%s-time)/4' % num(kedip)))
    bl = '(%s*(0.55+0.45*sin((time-%s)*0.42)))' % (ease(kedip, 3), num(kedip))
    hp = p.phone('HP', None, pos=(0, TT / 2, 0), rot=FLAT, leds=[('kuning', kuning), ('biru', bl)])
    tb = p.table(opacity=0.55)
    R = 12.5; el = math.radians(40)
    def orb(az):
        a = math.radians(az); return (R * math.cos(el) * math.sin(a), R * math.sin(el), -0.55 + R * math.cos(el) * math.cos(a))
    cm = p.cam([(0, orb(-30)), (p.N, orb(18))], [(0, (0, 0.1, -0.75)), (p.N, (0, 0.1, -0.70))])
    p.render([tb, hp], cm, gain='(0.62+0.10*%s)' % kuning)
    p.bloom('S4', 'HP', 'kuning', '(0.85*%s)' % kuning)
    p.bloom('S4', 'HP', 'biru', '(0.9*%s)' % bl)
    p.vignette(0.85)
    p.label('nyala', p.follow('HP', LED_LOC), tetap, dan - 2, dx=-190, dy=-170)
    p.pop('Pil_Senyap', 'pill_senyap.png', (0.5, py(1300)), mode, t1=dan - 2, size=0.9)
    bdx, bdy = 95, -170                                          # balloon tail (lower left) points at the LED
    led = p.follow('HP', LED_LOC, dx=bdx, dy=bdy)
    p.pop('Balon_AI', 'balon_ai.png', led, asis, size=0.82)
    c = p.c; c.g('Balon_AI')
    for i in range(3):
        dot = p.follow('HP', LED_LOC, dx=bdx + 118 + 22 * i, dy=bdy - 2)
        p.img = p.s.layer(p.img, 'TitikAI%d' % i, 'titik_ai.png', center=dot, size=0.9,
                          blend='(%s*(0.35+0.65*abs(sin((time-%s)*0.22+%s))))' % (on(asis + 6), num(asis), num(0.9 * i)))
    p.cap(2, kedip, None)
    p.sfx('glow', lampu, -15); p.sfx('click', mode, -12); p.sfx('pop', mode, -16)
    for k in range(4): p.sfx('blip', kedip + 15 * k, -18)
    p.sfx('pop', asis, -15); p.sfx('whoosh', 0, -18)
    return p


# ======================================================================= 5  demi lampu ini, sensor suhu generasi lama dihapus
def a05():
    p = Px(5)
    demi = p.w('demi'); lampu = p.w('lampu'); sensor = p.w('sensor'); suhu = p.w('suhu'); benda = p.w('benda'); gen = p.w('generasi')
    malah = p.w('malah'); dihapus = p.w('dihapus')
    wp0, wp1 = sensor - 9, sensor - 1                            # whip pan new -> old phone
    p.latar('plate', gain=0.26, sat=0.6, soft=2, zoom=0.05, drift=(0.0, 0.01))
    p.spot(0, 0.26, y=760, size=1.3)
    led = '(0.9*%s)' % ease(demi, 6)
    nb = p.phone('Baru', None, pos=(-1.15, 0, 0), rot=BACK, leds=[('putih', led)])
    ol = p.phone('Lama', None, pos=(1.15, 0, 0), rot=BACK, warna='fog', bar='lama')
    bz = TT / 2 + BAR_Z

    def at(cx, cy, d, tilt=-0.2):                                # camera slightly below, looking up a little (hero)
        return (cx, cy + tilt, bz + d), (cx, cy, bz)
    keys = [(0, at(-1.12, 0.66, 6.4)), (wp0, at(-1.10, 0.70, 5.9)), (wp1, at(1.18, 0.78, 6.0)), (p.N, at(1.40, 0.85, 4.6))]
    cm = p.cam([(t, a[0]) for t, a in keys], [(t, a[1]) for t, a in keys])
    p.render([nb, ol], cm, gain='0.9')
    p.bloom('S5', 'Baru', 'putih', led, t1=wp1 + 2, mm_=30)
    # motion blur during the whip
    c = p.c; c.g('Blur_Whip')
    bl = c.add('Blur', 'WhipBlur', {'Input': Conn(p.img), 'LockXY': 0, 'YBlurSize': 0.0,
                                     'XBlurSize': Expr('(60*%s*%s)' % (cl('(time-%s)/3' % num(wp0)), cl('(%s-time)/3' % num(wp1 + 1))))})
    p.img = bl
    p.latar('dust', gain=0.9, soft=1.5, apply='Screen', blend=0.35, zoom=0.03)
    p.vignette(0.8)
    sloc = loc_back(*OLD_SENSOR_TEX, bar=True)
    p.label('sensor', p.follow('Lama', sloc, t0=sensor), sensor + 1, malah - 2, dx=-200, dy=210)
    p.pop('Tag_Suhu', 'tag_suhu.png', (px(720), py(1220)), suhu, t1=malah - 2, size=0.8)
    p.emoji('Kopi', 'hot_beverage', (430, 1235), benda, t1=malah - 2, size=0.62, wob=6)
    top = (-0.10, 1.40, -TT / 2)                                 # a point on the old phone's back glass near its top edge
    p.label('lama', p.follow('Lama', top, t0=gen), gen, None, dx=60, dy=-190)
    sp = p.follow('Lama', sloc, t0=dihapus, dx=-80)
    slam = '(0.78*(1+0.7*(1-%s)))' % ease(dihapus, 4)
    p.lay('Stempel', 'stempel_dihapus.png', center=sp, size=slam, blend=ease(dihapus, 2), angle=-12, grp='Stempel_Dihapus')
    p.cap(1, dihapus + 2, None)
    p.sfx('glow', demi, -15); p.sfx('whoosh', wp0 - 2, -10); p.sfx('scan', sensor + 1, -15); p.sfx('pop', suhu, -15)
    p.sfx('pop', gen, -16); p.sfx('stamp', dihapus + 3, -8); p.sfx('error', dihapus + 6, -16)
    return p

# ======================================================================= 6  zoom AI 120x, paling bagus 30-70x
RUL_Y, RUL_S = 1150, 0.95                                        # zoom ruler (zoom_penggaris 1000x280, baseline y 150)


def a06():
    p = Px(6)
    ai = p.w('AI'); z120 = p.w('120'); tapi = p.w('tapi'); paling = p.w('paling'); bagus = p.w('bagus')
    t30 = p.w('30'); t70 = p.w('70')
    fl = 38                                                      # white flash: 3D lens -> viewfinder
    # --- 3D: dolly into the tele lens
    hp = p.phone('HP', None, rot=BACK)
    bz = TT / 2 + BAR_Z
    tl_ = loc_back(*LENS_TEX['tele'], bar=True); tele = (-tl_[0], tl_[1])          # BACK pose mirrors x

    def at(cx, cy, d, tilt=-0.2):
        return (cx, cy + tilt, bz + d), (cx, cy, bz)
    keys = [(0, at(0.0, 0.62, 6.6)), (22, at(0.09, 0.98, 3.2, -0.08)), (fl, at(tele[0], tele[1], 0.42, 0.0))]
    cm = p.cam([(t, a[0]) for t, a in keys], [(t, a[1]) for t, a in keys])
    p.latar('plate', gain=0.42, soft=4, zoom=0.12, blend=on(0, fl + 2))
    p.spot(0, 0.24, y=700, size=1.3)
    p.render([hp], cm, blend=on(0, fl + 2))
    p.vignette(0.8)
    p.pop('Chip_AI', 'chip_ai.png', (px(800), py(560)), ai, t1=fl, size=0.9)
    # --- viewfinder: zoom value z(t) drives the city, the needle and the readout
    lz = '(4.787*%s-0.8755*%s-0.5108*%s+0.8473*%s)' % (ease(z120, 34), ease(tapi, 14), ease(t30 - 4, 12), ease(t70 - 4, 14))
    z = 'exp(%s)' % lz
    c = p.c; c.g('Kota_Zoom')
    Lk = p.s.loader('L_Kota', 'kota.png')
    Q = (860 / 1080.0, 1 - 870 / 1920.0); S = (0.5, 1 - 880 / 1920.0)     # lit window -> viewfinder crosshair
    kc = ease(z120, 20)
    xf = c.add('Transform', 'KotaZoom', {'Input': Conn(Lk), 'Pivot': Q, 'Size': Expr('exp(0.4*%s)' % lz),
                                         'Center': Expr(P('(0.5+%s*%s)' % (num(S[0] - Q[0]), kc), '(0.5+%s*%s)' % (num(S[1] - Q[1]), kc)),
                                                        (0.5, 0.5))})
    blr = c.add('Blur', 'KotaBlur', {'Input': Conn(xf), 'XBlurSize': Expr('(22*%s)' % cl('(%s-70)/50' % z))})
    p.img = place(p.s, p.img, 'Kota', blr, blend=on(fl))
    p.lay('Bingkai', 'vf_bingkai.png', blend=on(fl), grp='Bingkai_Kamera')
    # ruler + green 30-70x band + needle + live readout
    p.fade('Penggaris', 'zoom_penggaris.png', (0.5, py(RUL_Y)), fl + 3, size=RUL_S, dy=-0.01, grp='Penggaris_Zoom')
    p.fade('Pita_Terbaik', 'zoom_pita.png', (0.5, py(RUL_Y)), paling, size=RUL_S, grp='Penggaris_Zoom')
    zx = '(50+(%s+0.693147)/5.480639*840)' % lz                 # = prep_aset_pixel.zx(z)
    nx = '((540+(%s-470)*%s)/1080)' % (zx, num(RUL_S))
    tip = RUL_Y + (116 - 140) * RUL_S
    p.needle('Jarum_Zoom', 'zoom_jarum.png', P(nx, num(py(tip - 50))), 1.0, 0, blend='(%s)' % ease(fl + 5, 6), grp='Penggaris_Zoom')
    rx = 'min(max(%s,0.15),0.85)' % nx
    p.img = live(p.s, p.img, 'Angka_Zoom', 'AngkaZoom', P(rx, num(py(tip - 205))), 0.085, numfmt(z, '%d', False, 'x'),
                 blend='(%s)' % ease(fl + 5, 6))
    p.cap(1, z120, tapi - 2)
    p.cap(2, bagus)
    p.flash(fl, peak=0.95, d=8)
    p.sfx('whoosh', 0, -14); p.sfx('pop', ai, -15); p.sfx('click', fl, -10); p.sfx('riser', z120, -15, 1.2)
    p.sfx('whoosh', tapi, -18); p.sfx('pop', paling, -15); p.sfx('ding', bagus + 2, -14)
    return p


# ======================================================================= 7  layar 6,3 inci, 2.860 nit
def a07():
    p = Px(7)
    i63 = p.w('6,3'); diuji = p.w('diuji'); n2860 = p.w('2.860'); nit = p.w('nit'); paling = p.w('paling')
    up0, up1 = n2860, nit                                        # brightness ramp
    p.latar('plate', soft=3, zoom=0.06, gain_expr='(0.32+0.22*%s)' % ease(up0, up1 - up0))
    p.latar('haze', gain=0.5, apply='Screen', blend=0.3, zoom=0.04)
    scr = p.screen('Layar', [(0, 'scr_home.png'), (up0, 'scr_terang.png', up1 - up0)])
    hp = p.phone('HP', scr, pos=(-0.6, 0, 0), rot=(0, [(0, 30), (p.N, 2)], 0))
    cm = p.cam([(0, (0, -0.30, 12.9)), (p.N, (0, -0.34, 12.1))], [(0, (0, -0.42, 0)), (p.N, (0, -0.44, 0))])
    p.spot(0, 0.3, x=330, y=800, size=1.2)
    p.render([hp], cm)
    sc = p.follow('HP', loc_front(500, 1062))
    p.lay('Pendar_Layar', 'hl_soft_putih.png', center=sc, size=2.3, blend='(0.55*%s)' % ease(up0, up1 - up0), apply='Screen',
          grp='Pendar_Layar')
    p.vignette(0.8)
    # 6,3" diagonal corner to corner + chip
    tl = loc_front(28, 28); br = loc_front(972, 2096)

    def ends(t):
        return p.atpx(p.wpt('HP', tl, t), t), p.atpx(p.wpt('HP', br, t), t)
    t0d, t1d = i63, diuji - 2
    cen = p.track(lambda t: ((ends(t)[0][0] + ends(t)[1][0]) / 2 / W, 1 - (ends(t)[0][1] + ends(t)[1][1]) / 2 / H), t0d, t1d)
    sz = p.track_num(lambda t: math.hypot(ends(t)[1][0] - ends(t)[0][0], ends(t)[1][1] - ends(t)[0][1]) / 1020.0, t0d, t1d)
    an = p.track_num(lambda t: -math.degrees(math.atan2(ends(t)[1][1] - ends(t)[0][1], ends(t)[1][0] - ends(t)[0][0])), t0d, t1d)
    c = p.c; c.g('Diagonal_Layar')
    Ld = p.s.loader('L_Diagonal', 'garis_diag.png')
    xs = c.add('Transform', 'DiagonalTumbuh', {'Input': Conn(Ld), 'UseSizeAndAspect': 0, 'XSize': Expr('max(0.01,%s)' % ease(t0d, 8)),
                                                'YSize': 1.0})
    p.img = place(p.s, p.img, 'Diagonal', xs, center=cen, size=sz, angle=an, blend='(%s*%s)' % (on(t0d), outk(t1d, 5)))
    p.pop('Chip_63', 'chip_63.png', cen, t0d + 5, t1=t1d, size=0.95, grp='Diagonal_Layar')
    # brightness meter on the right: fill to 2.860 of 3.000 nit + live count
    MX, MY, MS = 850, 800, 0.85
    p.pop('Meter_Terang', 'meter_terang.png', (px(MX), py(MY)), diuji, size=MS, grp='Meter_Kecerahan')
    p.wipe_in('Meter_Isi', 'meter_isi.png', (px(MX), py(MY + 30 * MS)), MS, up0, up1 - up0, vertical=True, upto=2860 / 3000.0,
              grp='Meter_Kecerahan')
    p.count('Nit', (MX, MY - 384 * MS - 70), 0.072, up0, up1 - up0, 0, 2860, suffix=' nit', thousands_at=True,
            blend='(%s)' % ease(up0 - 4, 4), grp='Meter_Kecerahan')
    p.pop('Badge_Terang', 'badge_terang.png', (0.5, py(1440)), paling, size=0.95)
    p.sfx('whoosh', 0, -18); p.sfx('pop', i63, -15); p.sfx('scan', i63 + 2, -18); p.sfx('pop', diuji, -15)
    p.sfx('riser', up0, -14, 1.8); p.sfx('ding', up1, -14); p.sfx('glow', paling, -14); p.sfx('pop', paling, -15)
    return p


# ======================================================================= 8  TAPI: skor grafis < 1/2 pesaing
def a08():
    p = Px(8, base='bg_merah.png')
    tapi = p.w('Tapi'); game = p.w('game'); skor = p.w('skor'); grafis = p.w('grafisnya'); ngg = p.w('nggak'); seten = p.w('setengah')
    dari = p.w('dari')
    p.latar('plate', gain=0.65, soft=2, apply='Screen', blend=0.55, zoom=0.06)
    p.latar('haze', gain=0.5, apply='Screen', blend=0.25, zoom=0.04, drift=(0.0, 0.01))
    p.spot(0, 0.35, y=760, size=1.3, tex='sorot_merah.png')
    p.emoji('Stik_Game', 'video_game', (540, 760), game, t1=skor - 2, size=1.45, wob=8)
    p.fade('Judul_Grafik', 'judul_grafik.png', (0.5, py(250)), skor, d=6, dy=-0.01)
    p.fade('Sub_Grafik', 'sub_grafik.png', (0.5, py(322)), skor + 3, d=6, dy=-0.01, grp='Judul_Grafik')
    B0, HMAX = 1180, 620.0                                       # bar baseline (px) and the competitor's height
    fh = 3113 / 6645.0 * HMAX
    p.wipe_in('Batang_HP', 'batang_hp.png', (px(300), py(B0 - 450)), 1.0, grafis, 24, vertical=True, upto=fh / 900.0)
    p.wipe_in('Batang_Pesaing', 'batang_pesaing.png', (px(780), py(B0 - 450)), 1.0, grafis + 3, 26, vertical=True, upto=HMAX / 900.0)
    p.pop('Angka_3113', 'angka_3113.png', (px(300), py(B0 - fh - 85)), ngg, size=0.9, grp='Batang_HP')
    p.pop('Angka_6645', 'angka_6645.png', (px(780), py(B0 - HMAX - 85)), ngg + 3, size=0.9, grp='Batang_Pesaing')
    p.fade('Lbl_HP_Ini', 'lbl_hp_ini.png', (px(300), py(B0 + 55)), grafis + 6, grp='Batang_HP')
    p.fade('Lbl_Pesaing', 'lbl_pesaing.png', (px(780), py(B0 + 55)), grafis + 9, grp='Batang_Pesaing')
    p.fade('Lbl_Pesaing2', 'lbl_pesaing2.png', (px(780), py(B0 + 112)), grafis + 12, grp='Batang_Pesaing')
    hy = B0 - HMAX / 2                                           # half of the competitor's score
    p.wipe_in('Garis_Setengah', 'garis_putus.png', (0.5, py(hy)), 1.0, seten, 10)
    p.pop('Chip_Setengah', 'chip_setengah.png', (px(555), py(hy)), seten + 6, size=0.9, grp='Garis_Setengah')
    p.cap(1, dari)
    p.flash(tapi, peak=0.7, d=8, color=(1, 0.3, 0.3))
    p.shake2d(tapi, amp=0.008, d=12)
    p.from_black(0, 6)
    p.sfx('impact', tapi, -6); p.sfx('pop', game, -15); p.sfx('pop', skor, -16); p.sfx('scan', grafis, -17)
    p.sfx('pop', ngg, -15); p.sfx('error', seten + 6, -13); p.sfx('thud', dari, -14)
    return p


# ======================================================================= 9  RAM turun 16 -> 12 GB, harga naik Rp1,8 juta
def a09():
    p = Px(9, base='bg_merah.png')
    ram = p.w('RAM'); turun = p.w('turun'); n12 = p.w('12'); n16 = p.w('16'); padahal = p.w('padahal'); naik = p.w('naik')
    rp = p.w('Rp1')
    p.latar('plate', gain=0.65, soft=2, apply='Screen', blend=0.55, zoom=0.06)
    p.latar('haze', gain=0.5, apply='Screen', blend=0.25, zoom=0.04, drift=(0.0, 0.01))
    p.spot(0, 0.32, y=700, size=1.3, tex='sorot_merah.png')
    RY = 660
    p.pop('RAM_16', 'ram_16.png', (0.5, py(RY)), ram, t1=n12, size=0.9, grp='Chip_RAM')
    drop = '(%s+0.012*(1-%s)+0.004*sin((time-%s)*0.12))' % (num(py(RY)), ease(n12, 6), num(n12))
    p.pop('RAM_12', 'ram_12.png', P('0.5', drop), n12, size=0.9, grp='Chip_RAM')
    bob = '(%s+0.006*sin((time-%s)*0.35))' % (num(py(RY)), num(turun))
    p.pop('Panah_Turun', 'panah_turun.png', P(num(px(930)), bob), turun, t1=padahal, size=0.7)
    p.fade('Lbl_Gen_Lalu', 'lbl_gen_lalu.png', (px(760), py(230)), n16, dy=-0.008, grp='Generasi_Lalu')
    p.pop('Tag_16_Coret', 'tag_16_coret.png', (px(760), py(320)), n16 + 2, size=0.9, grp='Generasi_Lalu')
    p.pop('Tag_Naik', 'tag_naik.png', (0.5, py(1120)), naik, size=0.85, angle='(%s)' % swing(naik, 8, 14, 0.5))
    p.cap(1, padahal)
    p.sfx('pop', ram, -15); p.sfx('whoosh', turun, -17); p.sfx('error', n12, -14); p.sfx('thud', n12 + 4, -15)
    p.sfx('pop', n16 + 2, -16); p.sfx('whoosh', naik, -16); p.sfx('cash', rp, -12)
    return p


# ======================================================================= 10  ngecas 30 W, 85 menit
def a10():
    p = Px(10)
    ngecas = p.w('Ngecasnya'); w30 = p.w('30'); kosong = p.w('kosong'); butuh = p.w('butuh'); n85 = p.w('85'); menit = p.w('menit')
    p.latar('plate', gain=0.40, soft=3, zoom=0.06)
    scr = p.screen('Layar', [(0, 'scr_cas.png')])
    hp = p.phone('HP', scr, rot=(0, [(0, -16), (p.N, 10)], 0))
    cm = p.cam([(0, (0, -0.70, 15.4)), (p.N, (0, -0.72, 14.6))], [(0, (0, -0.76, 0)), (p.N, (0, -0.76, 0))])
    p.spot(0, 0.3, y=720, size=1.2)
    # short cable slides up into the USB-C port; drawn behind the render so the plug disappears into the phone
    CS = 0.9
    kx, ky = p.follow_xy('HP', (0, -PH / 2, 0), dy=(220 - 62) * CS)
    slide = '(%s*(1-%s))' % (num(300.0 / H), ease(ngecas, 10))
    p.lay('Kabel', 'kabel_pendek.png', center=P(kx, '(%s-%s)' % (ky, slide)), size=CS, blend=ease(ngecas, 3), grp='Kabel_USB_C')
    p.render([hp], cm)
    p.latar('dust', gain=0.9, soft=1.5, apply='Screen', blend=0.35, zoom=0.03)
    p.vignette(0.8)
    c0, c1 = kosong, menit                                       # 0 -> 100 % and 0 -> 85 min, together
    ring = p.follow('HP', loc_front(500, 1008))
    p.count('Persen', ring, 0.07, c0, c1 - c0, 0, 100, suffix='%', blend='(%s)' % ease(c0 - 4, 4), grp='Persen_Cas')
    p.pop('Chip_30W', 'chip_30w.png', (px(915), py(430)), w30, t1=butuh, size=0.9)
    BY = 1350
    p.fade('Bar_Progres', 'bar_progres.png', (0.5, py(BY)), c0 - 6, grp='Progres_Cas')
    fr = ease(c0, c1 - c0)
    p.wipe_in('Bar_Isi', 'bar_progres_isi.png', (0.5, py(BY)), 1.0, c0, c1 - c0, grp='Progres_Cas')
    hx = '((136+808*%s)/1080)' % fr
    p.emoji('Siput', 'snail', P(hx, num(py(BY - 62))), c0, size=0.45, grp='Progres_Cas')
    p.emoji('Stopwatch', 'stopwatch', (330, 1500), butuh, size=0.5)
    p.count('Menit', (610, 1500), 0.08, butuh, menit - butuh, 0, 85, suffix=' menit', grp='Angka_Menit',
            blend='(%s)' % ease(butuh - 2, 4))
    p.sfx('whoosh', ngecas, -16); p.sfx('click', ngecas + 10, -10); p.sfx('pop', w30, -15); p.sfx('pop', c0 - 6, -17)
    p.sfx('tick', butuh, -18, 1.7); p.sfx('pop', n85, -15)
    return p



# ======================================================================= 11  belum resmi di Indonesia, jalur impor (peta)
def a11():
    import json
    p = Px(11)
    hp_ = p.w('HP'); resmi = p.w('resmi'); di = p.w('di'); indo = p.w('Indonesia'); jadi = p.w('jadi'); kalau = p.w('kalau')
    beli = p.w('beli'); jalur = p.w('jalur'); impor = p.w('impor')
    R = json.load(open(G + 'peta_rute.json')); A_, B_, pts = R['a'], R['b'], R['pts']
    IND, MID, C0 = (356.0, 455.0), (597.0, 380.0), (540.0, 800.0)   # map px; MID lands on screen C0 after the pull back
    tp, dp = jadi, 24                                             # pull back from Indonesia to the Pacific route
    t2 = tp + dp

    def e_(t, t0, d):
        k = min(max((t - t0) / float(max(d, 1)), 0.0), 1.0); return k * k * (3 - 2 * k)

    def view(t):
        e0, e1, e2 = e_(t, 0, tp), e_(t, tp, dp), e_(t, t2, p.N - t2)
        return ((2.35 + 0.25 * e0) * (1 - e1) + (1.45 + 0.06 * e2) * e1, IND[0] + (MID[0] - IND[0]) * e1, IND[1] + (MID[1] - IND[1]) * e1)

    def m2s(m, t, dx=0, dy=0):
        sc, fx, fy = view(t); return (C0[0] + (m[0] - fx) * sc + dx, C0[1] + (m[1] - fy) * sc + dy)

    def mtrack(m, t0, t1=None, dx=0, dy=0):
        return p.track(lambda t: (m2s(m, t, dx, dy)[0] / W, 1 - m2s(m, t, dx, dy)[1] / H), t0, p.N if t1 is None else t1)
    e0, e1, e2 = ease(0, tp), ease(tp, dp), ease(t2, p.N - t2)
    sz = '((2.35+0.25*%s)*(1-%s)+(1.45+0.06*%s)*%s)' % (e0, e1, e2, e1)
    fx = '(%s+%s*%s)' % (num(IND[0]), num(MID[0] - IND[0]), e1); fy = '(%s+%s*%s)' % (num(IND[1]), num(MID[1] - IND[1]), e1)
    p.latar('plate', gain=0.42, soft=5, zoom=0.05)
    # map canvas 1600x900: dotted world + glowing Indonesia + route revealed from the US to Jakarta
    c = p.c; c.g('Peta_Dunia')
    canv = p.s.loader('L_PetaTitik', 'peta_titik.png')
    canv = p.s.layer(canv, 'PetaIndonesia', 'peta_indonesia.png', blend='(%s*(0.82+0.18*sin((time-%s)*0.3)))' % (ease(di, 6), num(di)))
    X0, X1 = A_[0] + 16, B_[0] - 16
    r0, r1 = tp + dp - 2, beli + 28
    xo = '(%s+(%s)*%s)' % (num(X0), num(X1 - X0), ease(r0, r1 - r0))
    Lr = p.s.loader('L_PetaRute', 'peta_rute.png')
    cr = c.add('Crop', 'RuteMuncul', {'Input': Conn(Lr), 'XOffset': Expr(xo), 'XSize': Expr('(1600-%s)' % xo), 'YSize': 900})
    canv = place(p.s, canv, 'Rute', cr, center=P('((%s+(1600-%s)/2)/1600)' % (xo, xo), '0.5'), blend=on(r0))
    cen = P('((%s+(800-%s)*%s)/1080)' % (num(C0[0]), fx, sz), '(1-(%s+(450-%s)*%s)/1920)' % (num(C0[1]), fy, sz))
    p.img = place(p.s, p.img, 'Peta', canv, center=cen, size=sz, blend=ease(0, 8))
    p.latar('dust', gain=0.9, soft=1.5, apply='Screen', blend=0.35, zoom=0.03)
    p.vignette(0.75)
    # phase 1: this phone, Indonesia, not sold officially (Indonesia sits on C0 until the pull back)
    p.pop('HP_Kecil', 'hp_kecil.png', (0.5, py(430)), hp_, t1=tp + 6, size=0.65)
    p.pop('Lbl_Indonesia', 'lbl_indonesia.png', (0.5, py(662)), indo, t1=tp + 6, size=1.0, grp='Label_Indonesia')
    slam = '(0.8*(1+0.7*(1-%s))*%s)' % (ease(indo + 8, 4), outk(tp + 6, 5))
    p.lay('Stempel_Belum_Resmi', 'stempel_belum_resmi.png', center=(0.5, py(1010)), size=slam, blend=ease(indo + 8, 2), angle=-4,
          grp='Stempel_Belum_Resmi')
    # phase 2: the US, the import route with a plane at its head, the label
    p.pop('Lbl_AS', 'lbl_as.png', mtrack(A_, r0 - 2, dx=-170, dy=-80), r0 - 2, size=0.95, grp='Label_AS')
    hx = lambda t: X0 + (X1 - X0) * e_(t, r0, r1 - r0)
    xs_ = [q[0] for q in pts]; ys_ = [q[1] for q in pts]

    def route_at(x):
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            if min(xa, xb) <= x <= max(xa, xb):
                k = (x - xa) / float(xb - xa) if xb != xa else 0; return ya + (yb - ya) * k
        return ys_[0] if x > max(xs_) else ys_[-1]
    pl0, pl1 = r0 + 4, r1 + 8
    plane = p.track(lambda t: (m2s((hx(t), route_at(hx(t))), t)[0] / W, 1 - m2s((hx(t), route_at(hx(t))), t)[1] / H), pl0, pl1)

    def head(t):
        x = hx(t); a_ = m2s((x + 6, route_at(x + 6)), t); b_ = m2s((x - 6, route_at(x - 6)), t)
        return math.degrees(math.atan2(-(b_[1] - a_[1]), b_[0] - a_[0])) - 135.0
    pang = p.track_num(head, pl0, pl1, tol=0.5)
    c.g('Pesawat_Impor')
    La = p.s.loader('L_Pesawat', 'em_airplane.png')
    fl_ = c.add('Transform', 'PesawatBalik', {'Input': Conn(La), 'UseSizeAndAspect': 0, 'XSize': -1.0, 'YSize': 1.0})
    p.img = place(p.s, p.img, 'Pesawat', fl_, center=plane, size='(0.42*%s)' % pop_expr(pl0, 6), angle=pang,
                  blend='(%s*%s)' % (on(pl0), outk(pl1, 6)))
    top = min(pts, key=lambda q: q[1])
    p.label('impor', mtrack(top, jalur), jalur, None, dx=-120, dy=-150)
    p.emoji('Paket', 'package', mtrack(B_, impor, dx=70, dy=105), impor, size=0.5, wob=6)
    p.sfx('whoosh', 0, -18); p.sfx('pop', hp_, -16); p.sfx('glow', di, -15); p.sfx('pop', indo, -16); p.sfx('stamp', indo + 10, -8)
    p.sfx('whoosh', tp, -16); p.sfx('pop', r0 - 2, -16); p.sfx('plane', pl0, -14); p.sfx('pop', jalur, -15); p.sfx('pop', impor, -15)
    return p


# ======================================================================= 12  harga mulai Rp19,6 juta (podium + LED ticker)
def a12():
    p = Px(12)
    rp = p.w('Rp19'); ram = p.w('RAM'); memori = p.w('memori')
    p.latar('plate', gain=0.6, soft=2, zoom=0.05)                # golden particles + light beam behind the podium
    # slow turntable: back -> side -> front (lock screen) over the whole scene (adez: show the front now and then)
    scr = p.screen('Layar', [(0, 'scr_kunci.png')])
    hp = p.phone('HP', scr, pos=(0, PH / 2, 0), rot=(0, [(0, 200), (p.N, 360)], 0), leds=[('putih', '0.55')])
    cm = p.cam([(0, (0, 1.35, 17.5)), (p.N, (0, 1.32, 16.8))], [(0, (0, 0.72, 0)), (p.N, (0, 0.72, 0))])
    p.spot(0, 0.32, y=640, size=1.25)
    bot = p.atpx(p.wpt('HP', (0, -PH / 2, 0), 0), 0)              # phone bottom on screen -> podium top
    PS = 0.83
    pod_y = bot[1] + (180 - 70) * PS
    p.fade('Podium', 'podium.png', (0.5, py(pod_y)), 0, size=PS, d=6)
    # LED ticker on the podium's face, scrolling left forever (wrap)
    c = p.c; c.g('Pita_LED')
    LW = 5126.0
    Ll = p.s.loader('L_PitaLED', 'led_pita.png')
    sc = c.add('Transform', 'PitaGeser', {'Input': Conn(Ll), 'Edges': 1, 'Center': Expr(P('(0.5-time*5/%s)' % num(LW), '0.5'), (0.5, 0.5))})
    cr = c.add('Crop', 'PitaJendela', {'Input': Conn(sc), 'XSize': 860, 'YSize': 150})
    p.img = place(p.s, p.img, 'PitaLED', cr, center=(0.5, py(bot[1] + (240 - 70) * PS)), size=PS * 0.95, blend=ease(4, 8))
    p.render([hp], cm)
    p.bloom('S12', 'HP', 'putih', '(0.5*%s)' % p.vis('HP'), mm_=26)
    p.latar('dust', gain=0.9, soft=1.5, apply='Screen', blend=0.35, zoom=0.03)
    p.vignette(0.8)
    p.pop('Tag_Harga', 'tag_harga.png', (0.5, py(1475)), rp, size=0.76, angle='(%s)' % swing(rp, 7, 16, 0.45))
    p.fade('Pilar_RAM', 'pilar_ram.png', (px(170), py(700)), ram, size=0.6, dy=-0.03)
    p.fade('Pilar_Memori', 'pilar_memori.png', (px(910), py(700)), memori, size=0.6, dy=-0.03)
    p.sfx('whoosh', 0, -18); p.sfx('pop', rp, -15); p.sfx('cash', rp + 4, -12); p.sfx('pop', ram, -15); p.sfx('pop', memori, -15)
    p.sfx('whoosh', 150, -20)
    return p


# ======================================================================= 13  REVEAL: Ini Google Pixel 11 Pro, rilis Agustus 2026
FAN = [('olive', -2.12, -0.5, 12), ('canyon', -0.74, 0.3, 4), ('fog', 0.74, 0.3, -4), ('obsidian', 2.12, -0.5, -12)]


def a13():
    p = Px(13, logo=True)
    ini = p.w('Ini'); google = p.w('Google'); pixel = p.w('Pixel'); pro = p.w('Pro'); rilis = p.w('rilis')
    p.latar('plate', soft=4, zoom=0.08, gain_expr='(0.12+0.30*%s)' % ease(ini, 14))
    p.spot(0, 0.36, y=900, size=1.3)
    # giant name behind the phones (Store hero style), "Google" above
    p.fade('Teks_Raksasa', 'teks_raksasa.png', (0.5, py(455)), pixel, size=0.62, dy=-0.012, d=8, blend=0.95)
    # all four colours (adez): Canyon alone first, the other three slide out from behind it at "Pro", camera pulls back
    D = 16
    land = {'canyon': pro, 'fog': pro, 'olive': pro + 4, 'obsidian': pro + 8}
    led = '(0.75*%s)' % ease(google, 8)
    nodes = []
    for w_, x, z, ry in FAN:
        t0 = land[w_]; k = ease(t0, D); nm = 'HP_' + w_.capitalize()
        if w_ == 'canyon':
            pos = ('(%s*%s)' % (num(x), k), 0, z); rot = (0, [(0, 204), (pro, 188), (pro + D, 180 + ry)], 0); lo = led
        else:
            pos = ('(%s*%s)' % (num(x), k), 0, '(-0.8+%s*%s)' % (num(z + 0.8), k)); rot = (0, '(180+%s*%s)' % (num(ry), k), 0)
            lo = '(0.6*%s)' % ease(t0 + D - 6, 6)
        nodes.append(p.phone(nm, None, pos=pos, rot=rot, warna=w_, leds=[('putih', lo)]))
    cm = p.cam([(0, (0, -0.18, 18.0)), (pro, (0, -0.19, 17.4)), (pro + D + 10, (0, -0.24, 25.6)), (p.N, (0, -0.25, 25.0))],
               [(0, (0, 0.02, 0)), (pro, (0, 0.02, 0)), (pro + D + 10, (0, -0.08, 0)), (p.N, (0, -0.08, 0))])
    # glossy floor: faint reflection of the lineup
    c = p.c; c.g('Pantulan_Lantai')
    refl, rb = mirror(p.s, 'Lineup', merge3d(c, 'LineupSemua', nodes), -PH / 2 - 0.04, 0.14, cm)
    p.img = place(p.s, p.img, 'Pantulan', refl, blend='(%s*%s)' % (num(rb), ease(pro, D)))
    p.render(nodes, cm, gain='(0.25+0.75*%s)' % ease(ini, 10))
    for w_, x, z, ry in FAN:
        nm = 'HP_' + w_.capitalize()
        op = led if w_ == 'canyon' else '(0.5*%s)' % ease(land[w_] + D - 6, 6)
        p.bloom('S13_' + w_, nm, 'putih', op, mm_=30 if w_ == 'canyon' else 24)
    b0, b1 = bar_edge(p, 'HP_Canyon', google, -1), bar_edge(p, 'HP_Canyon', google, 1)
    p.rim('Bar', (b0[0] - 30, b0[1] - 6), (b1[0] + 30, b1[1] - 6), google, d=26, size=0.6)
    p.latar('dust', gain=0.9, soft=1.5, apply='Screen', blend=0.35, zoom=0.03)
    p.vignette(0.85)
    p.fade('Logo_Google', 'logo_google_putih.png', (0.5, py(268)), google, size=0.62, dy=-0.01, d=7)
    # colour names under the phones as each one lands
    for w_, x, z, ry in FAN:
        nm = 'HP_' + w_.capitalize(); t = land[w_] + D - 3
        p.pop('Chip_Warna_' + w_.capitalize(), 'chip_warna_%s.png' % w_, p.follow(nm, (0, -PH / 2, 0), t0=t, dy=62), t, size=0.72,
              grp='Nama_Warna')
    p.pop('Kartu_Rilis', 'kartu_rilis.png', (0.5, py(1480)), rilis + 14, size=0.95)
    p.flash(0, peak=0.9, d=10)
    p.sfx('impact', 0, -8); p.sfx('reveal', google, -10); p.sfx('whoosh', pixel, -16); p.sfx('whoosh', pro, -14)
    for w_ in ('fog', 'olive', 'obsidian'): p.sfx('pop', land[w_] + D - 3, -17)
    p.sfx('pop', rilis + 14, -15)
    return p


# ======================================================================= 14  HiLight, Gemini, Tensor G6
def a14():
    p = Px(14, logo=True)
    hil = p.w('HiLight'); gem = p.w('Gemini'); asis = p.w('asisten'); ten = p.w('Tensor'); chip = p.w('chip')
    p.latar('plate', gain=0.32, sat=0.85, soft=5, zoom=0.06)        # calmer: the tunnel lines must not fight the cards
    p.latar('haze', gain=0.5, apply='Screen', blend=0.3, zoom=0.04, drift=(0.0, 0.01))
    cyc = ['pink', 'biru', 'hijau', 'kuning', 'ungu']
    seq = [(0, 'putih')] + [(hil + 8 * i, cyc[i % 5]) for i in range(0, 6)] + [(asis, 'biru'), (chip, 'putih')]
    ops = windows(seq, p.N, d=3)
    blink = '(0.55+0.45*sin((time-%s)*0.42))' % num(asis)
    ops['biru'] = '(%s*iif(time>=%s,%s,1))' % (ops['biru'], num(asis), blink)
    cols = ['putih'] + cyc
    # back for HiLight, then a slow turn to the front (AI assistant screen) for "Gemini"
    scr = p.screen('Layar', [(0, 'scr_asisten.png')])
    hp = p.phone('HP', scr, rot=(0, [(0, 194), (asis + 4, 184), (gem + 22, 360)], 0), leds=[(col, ops[col]) for col in cols])
    cm = p.cam([(0, (0, -1.75, 21.5)), (p.N, (0, -1.75, 20.6))], [(0, (0, -2.05, 0)), (p.N, (0, -2.0, 0))])
    p.spot(0, 0.3, y=560, size=1.1)
    p.render([hp], cm)
    vis = p.vis('HP')
    for col in cols:
        p.bloom('S14', 'HP', col, '(0.9*%s*%s)' % (ops[col], vis), mm_=34)
    sc = p.follow('HP', loc_front(500, 1062))
    p.lay('Pendar_Layar', 'hl_soft_ungu.png', center=sc, size=2.0, blend='(0.35*%s)' % p.vis('HP', side=1), apply='Screen',
          grp='Pendar_Layar')
    p.vignette(0.8)
    p.fade('Pilar_HiLight', 'pilar_hilight.png', (px(200), py(1250)), hil, size=0.68, dy=-0.03)
    p.fade('Pilar_Gemini', 'pilar_gemini.png', (px(540), py(1250)), gem, size=0.68, dy=-0.03)
    p.fade('Pilar_Tensor', 'pilar_tensor.png', (px(880), py(1250)), ten, size=0.68, dy=-0.03)
    p.sfx('whoosh', 0, -18); p.sfx('pop', hil, -15); p.sfx('glow', hil, -15); p.sfx('whoosh', asis + 6, -17)
    p.sfx('pop', gem, -15); p.sfx('sparkle', gem + 2, -15)
    for k in range(3): p.sfx('blip', asis + 12 * k, -19)
    p.sfx('pop', ten, -15)
    return p


# ======================================================================= 15  CTA: pantas ditunggu? + 4 colours, front screens
def a15():
    p = Px(15, logo=True)
    kalian = p.w('kalian'); pantas = p.w('pantas'); nggak = p.w('nggak'); ditunggu = p.w('ditunggu')
    p.latar('plate', gain=0.55, soft=3, zoom=0.06)               # same night-city bokeh as the hook (loop)
    p.latar('haze', gain=0.5, apply='Screen', blend=0.3, zoom=0.04, drift=(0.0, 0.01))
    lineup = [('canyon', -2.12, -0.5, 12, 'scr_home.png'), ('olive', -0.74, 0.3, 4, 'scr_home_olive.png'),
              ('fog', 0.74, 0.3, -4, 'scr_home_fog.png'), ('obsidian', 2.12, -0.5, -12, 'scr_home_obsidian.png')]
    nodes = []
    for i, (w_, x, z, ry, sc_) in enumerate(lineup):
        nm = 'HP_' + w_.capitalize()
        scr = p.screen('Layar_' + w_.capitalize(), [(0, sc_)])
        sway = '(%s+3*sin(time*0.05+%s))' % (num(ry), num(0.9 * i))           # fronts, gently breathing
        nodes.append(p.phone(nm, scr, pos=(x, 0, z), rot=(0, sway, 0), warna=w_))
    cm = p.cam([(0, (0, -1.0, 26.4)), (p.N, (0, -1.0, 25.4))], [(0, (0, -0.95, 0)), (p.N, (0, -0.92, 0))])
    p.spot(0, 0.34, y=820, size=1.35)
    c = p.c; c.g('Pantulan_Lantai')                               # glossy floor, same as the reveal
    refl, rb = mirror(p.s, 'Lineup', merge3d(c, 'LineupSemua', nodes), -PH / 2 - 0.04, 0.14, cm)
    p.img = place(p.s, p.img, 'Pantulan', refl, blend=rb)
    p.render(nodes, cm)
    p.latar('dust', gain=0.9, soft=1.5, apply='Screen', blend=0.35, zoom=0.03)
    p.vignette(0.8)
    p.fade('CTA_Judul', 'cta_judul.png', (0.5, py(330)), kalian, size=1.0, dy=-0.01, d=7)
    p.pop('Tombol_Pantas', 'tombol_pantas.png', (px(300), py(1330)), pantas, size=0.88)
    p.pop('Tombol_Nggak', 'tombol_nggak.png', (px(780), py(1330)), nggak, size=0.88)
    p.fade('Teks_Komen', 'teks_komen.png', (0.5, py(1470)), ditunggu, d=6)
    p.to_black(p.N - 12, p.N)
    p.sfx('whoosh', 0, -18); p.sfx('pop', kalian, -16); p.sfx('pop', pantas, -14); p.sfx('pop', nggak, -14); p.sfx('pop', ditunggu, -17)
    p.sfx('drone', p.N - 24, -16, 1.0)
    return p


SCENES = {k: globals()['a%02d' % k] for k in range(1, 16)}


if __name__ == '__main__':
    ks = [int(a) for a in sys.argv[1:]] or sorted(SCENES)
    for k in ks:
        SCENES[k]().done()
