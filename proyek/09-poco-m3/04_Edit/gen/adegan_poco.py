# adegan_poco.py - the 15 scenes of the funny POCO M3 Short (style "Panggung Kuning-Hitam", see gaya_poco.py and the
# storyboard doc). python adegan_poco.py -> all scenes; python adegan_poco.py 1 7 -> only those.
# Word frames come from words.json via p.w('word'); every node sits in a named Fusion group (adez's rule).
import sys
from gaya_poco import *

CW, CH = 920, 1120                 # checklist card texture (s01/s02), rows from layout_poco.json
ROWS = [460, 670, 880]; BOX_X = 280


def kx(x): return x / float(CW)
def ky(y): return 1 - y / float(CH)


def ypx(expr_px):
    """pixel-y expression -> Fusion y expression"""
    return '(1-(%s)/%d)' % (expr_px, H)


def xpx(expr_px):
    return '((%s)/%d)' % (expr_px, W)


def slam(t0, size, big=1.7, d=4):
    """stamp slam: starts big, lands on `size` in d frames"""
    return '(%s*(1+%s*(1-%s)))' % (num(size), num(big - 1), ease(t0, d))


# ======================================================================= 1  syarat cuma tiga, yang ketiga aneh
def a01():
    p = Pg(1)
    tiga = p.w('tiga'); yang = p.w('yang'); ketiga = p.w('ketiga'); aneh = p.w('aneh')
    p.spot(0, 0.5, y=700)
    s = p.s; c = p.c; c.g('Kartu_Syarat')
    card = s.loader('L_Kartu', 's01_kartu.png')
    card = pop(s, card, 'Kartu_Syarat', 'Tanya3', 'em_red_question_mark.png', (kx(640), ky(ROWS[2])), ketiga + 2, size=0.42,
               angle=swing(ketiga + 2, 16, 18, 0.55))
    sz = '(0.78+0.02*%s+0.03*%s)' % (ease(0, 6), ease(6, p.N - 6))          # settles, then a slow push
    p.img = place(s, p.img, 'Kartu', card, center=(px(540), py(840)), size=sz, angle=swing(0, 2.5, 12, 0.35))
    p.emoji('Mikir', 'thinking_face', (850, 430), aneh, size=0.58, wob=10)
    p.cap(1, tiga, yang - 1)
    p.cap(0, yang, None, fn='a01_cap2a.png', y=CAP_Y - 62)
    p.cap(0, aneh, None, fn='a01_cap2b.png', y=CAP_Y + 62)
    p.sfx('paper', 0, -16); p.sfx('pop5', ketiga + 2, -15); p.sfx('boing', aneh + 2, -12)
    return p.done()


# ======================================================================= 2  baterai awet, suara kencang, remote AC
def a02():
    p = Pg(2)
    bat = p.w('baterai'); awet_e = p.w('awet', end=True); dua = p.w('dua'); suara = p.w('suara'); kencang_e = p.w('kencang', end=True)
    tiga = p.w('tiga'); jadi = p.w('jadi'); remote = p.w('remote'); ac_e = p.w('ac', end=True)
    p.spot(0, 0.5, y=700)
    s = p.s; c = p.c; c.g('Kartu_Syarat')
    card = s.loader('L_Kartu0', 's01_kartu.png')
    card = s.layer(card, 'Kartu1', 's02_kartu_1.png', blend=on(bat))
    card = s.layer(card, 'Kartu2', 's02_kartu_2.png', blend=on(suara))
    card = s.layer(card, 'Kartu3', 's02_kartu_3.png', blend=on(jadi))
    for i, (t, ry) in enumerate([(awet_e + 1, ROWS[0]), (kencang_e + 1, ROWS[1]), (ac_e + 1, ROWS[2])]):
        card = pop(s, card, 'Centang', 'Centang%d' % (i + 1), 'tick.png', (kx(BOX_X), ky(ry)), t, size=0.62, dur=6)
    card = pop(s, card, 'Ikon_Baterai', 'IkonBaterai', 'em_battery.png', (kx(845), ky(ROWS[0])), bat + 4, size=0.42)
    card = pop(s, card, 'Ikon_Speaker', 'IkonSpeaker', 'em_speaker_high_volume.png', (kx(845), ky(ROWS[1])), suara + 4, size=0.42)
    card = pop(s, card, 'Stiker_Remote', 'Remote', 's02_remote.png', (kx(790), ky(ROWS[2] + 20)), remote, size=0.36, angle=-8, dur=6)
    p.img = place(s, p.img, 'Kartu', card, center=(px(540), py(840)), size=0.81, angle='(-2.5*%s)' % ease(remote + 2, 6))
    p.cap(1, bat, dua - 1); p.cap(2, suara, tiga - 1); p.cap(3, remote)
    p.sfx('ding11', awet_e + 1, -12); p.sfx('ding11', kencang_e + 1, -12)
    p.sfx('thump', remote, -16); p.sfx('acbip', ac_e + 1, -6)            # the AC remote beep replaces the third ding
    return p.done()


# ======================================================================= 3  baterai HP lama habis sebelum makan siang
def a03():
    p = Pg(3, hud=(0, 2), masalah=(24, None))
    bat = p.w('baterai'); lam = p.w('lamaku'); habis = p.w('habis'); makan = p.w('makan'); siang_e = p.w('siang', end=True)
    mati = siang_e + 3
    p.spot(0, 0.45, x=380, y=640)
    p.frames('HP_Lama', 's03_hp_%s.png', [(0, '100'), (bat, '060'), (lam, '030'), (habis, '010'), (mati, '000')],
             center=(px(360), py(870)), size=0.78, grp='HP_Lama')
    p.lay('Jam_Dinding', 's03_jam.png', center=(px(800), py(700)), size=0.62, grp='Jam_Dinding')
    ang = '(-6*floor(min(time,%d)/2)+%s)' % (siang_e, num(6 * (siang_e // 2) - 360))
    p.needle('Jarum_Detik', 's03_jam_detik.png', (px(800), py(700)), 0.62, ang, grp='Jam_Dinding')
    p.emoji('Piring', 'fork_and_knife_with_plate', (800, 1000), makan, size=0.45)
    p.emoji('Baterai_Lemah', 'low_battery', (560, 520), mati, size=0.42, wob=12)
    p.cap(0, habis, None, fn='a03_cap1a.png', y=CAP_Y - 62)
    p.cap(0, makan, None, fn='a03_cap1b.png', y=CAP_Y + 62)
    p.sfx('tick', habis, -20, 1.6); p.sfx('batt', mati, -8)
    return p.done()


# ======================================================================= 4  speaker cuma satu, ketutup jempol
def a04():
    p = Pg(4, hud=(0, 0), masalah=(0, None))
    spk = p.w('speakernya'); ket = p.w('ketutup'); jem = p.w('jempol')
    bob = '(0.004*sin(time*0.45))'
    p.lay('HP_Main_Game', 's04_hp_game.png', center=P(num(px(470)), '(%s+%s)' % (num(py(900)), bob)), size=0.74,
          angle='(1.5*sin(time*0.3))', grp='HP_Lama_Main_Game')
    pulse = '(0.42*(1+0.12*sin(time*0.9)))'
    p.lay('Gelombang_Kuat', 's04_gel_kuat.png', center=(px(950), py(900)), size=pulse, blend='(%s*%s)' % (ease(spk, 4), outk(ket + 4, 3)),
          grp='Gelombang_Suara')
    p.lay('Gelombang_Redam', 's04_gel_redam.png', center=(px(950), py(900)), size=0.42, blend=ease(ket + 3, 3), grp='Gelombang_Suara')
    xj = slide(ket, 6, 1.12, px(885))
    p.lay('Jempol', 'em_jempol_kiri.png', center=P(xj, num(py(905))), size=0.92, blend=on(ket), grp='Jempol')
    p.emoji('Speaker_Bisu', 'muted_speaker', (930, 700), jem, size=0.38)
    p.cap(1, ket)
    p.sfx('jump', 6, -18); p.sfx('jump', 24, -18); p.sfx('plop', ket + 5, -12)
    return p.done()


# ======================================================================= 5  masalah paling besar: dompetku
def a05():
    p = Pg(5, hud=(0, 0), masalah=(0, None))
    sini = p.w('sini'); dompet = p.w('dompetku'); dompet_e = p.w('dompetku', end=True)
    p.spot(0, 0.65, y=700)
    s = p.s; c = p.c; c.g('Dompet')
    L = s.loader('L_Dompet', 's05_dompet.png')
    k = bc(c, 'DompetTerang', L)
    c.set(k, 'Gain', Expr('(0.10+0.90*%s)' % ease(dompet, 4)))
    p.img = place(s, p.img, 'Dompet', k, center=(px(540), py(900)), size='(0.60+0.10*%s)' % ease(0, p.N))
    p.frames('Debu', 's05_debu_%d.png', [(dompet + 4, 0), (dompet + 8, 1), (dompet + 12, 2)], center=P(num(px(540)),
             '(%s+0.05*%s)' % (num(py(560)), ease(dompet + 4, 20))), size=0.9, blend=outk(dompet + 28, 10), grp='Debu')
    p.emoji('Sarang_Laba', 'spider_web', (380, 600), dompet + 10, size=0.45)
    p.emoji('Jangkrik', 'cricket', (840, 1290), dompet_e + 3, size=0.36, wob=8)
    p.cap(1, dompet)
    p.sfx('dhit', sini + 4, -12, 2.0); p.sfx('cricket', dompet_e + 3, -16, -1.0)       # krik... krik (cut by the boom)
    return p.done()


# ======================================================================= 6  ketemu HP ini, baterai 6.000 mAh (musik masuk)
def a06():
    p = Pg(6)
    enam = p.w('enam'); bat = p.w('baterainya'); maha = p.w('em-a-ha')
    p.hudspec = (0, 1, maha)
    p.spot(0, 0.6, y=640)
    # giant number behind the phone, with a light streak inside the digits
    s = p.s; c = p.c; c.g('Angka_6000')
    num_img = s.loader('L_Angka', 's06_angka.png')
    sheen = s.loader('L_Kilau', 's06_kilau.png')
    m = merge(c, 'AngkaKilauM', num_img, sheen, apply='Screen', op='Atop')
    c.set(m, 'Center', Expr(P(slide(enam, 16, -0.3, 1.3), '0.5'), (0.5, 0.5)))
    c.set(m, 'Blend', Expr('(%s*iif(time<%s,1,0))' % (on(enam), num(enam + 16))))
    p.img = place(s, p.img, 'Angka', m, center=(0.5, py(400)), size='(0.66*%s)' % pop_expr(bat, 9), blend=on(bat))
    rot = (-6, [(0, 160), (p.N, 192)], [(0, 6), (p.N, 2)])
    hp = p.phone('HP', None, pos=(0, -0.40, 0), rot=rot)
    cm = p.cam([(0, (0, 0, 16.6)), (p.N, (0, 0, 15.8))], [(0, (0, 0, 0)), (p.N, (0, 0, 0))])   # slow push-in
    p.render([hp], cm, halo=0.22, glow_col=(1.0, 0.85, 0.35))
    p.pop('Badge_Raksasa', 's06_badge.png', (0.5, py(1560)), maha, size=0.95)
    p.from_black(0, 10)
    p.sfx('boom', 0, -6, 2.5); p.sfx('spark7', enam, -12); p.sfx('ding11', maha, -14)
    return p.done()


# ======================================================================= 7  tes GSMArena: peringkat... tiga
def a07():
    p = Pg(7, hud=(1, 0))
    gsm = p.w('gsm'); daya = p.w('daya'); per = p.w('peringkat'); tiga = p.w('tiga'); sep = p.w('sepanjang')
    p.spot(0, 0.5, y=620)
    p.fade('Podium', 's07_podium.png', (0.5, py(1380)), 2, size=0.9, dy=-0.03)
    p.pop('Label_GSMArena', 's07_label.png', (0.5, py(365)), gsm, size=0.95)
    # phone hovers over the first place block during the drum roll, then hops onto block 3
    scr = p.screen('Layar_HP', [(0, 'scr_home.png')])
    hp = p.phone('HP', scr, rot=(0, 16, 0))
    cm = p.cam([(0, (0, 0, 11.5))], [(0, (0, 0, 0))])
    land = 0.41; half = 1178 * land / 2.0
    y1, y3 = 1249.5 - half - 40, 1438.5 - half
    hover = '(%s+12*sin(time*0.25)*%s)' % (ease_expr([(0, 760), (daya, 760), (tiga - 20, y1)]), on(daya))
    hop = '(%s-130*sin(3.14159*min(max((time-%s)/10,0),1)))' % (slide(tiga, 10, y1, y3), num(tiga))
    ypix = 'iif(time<%s,%s,%s)' % (num(tiga), hover, hop)
    xpix = slide(tiga, 10, 540, 837)
    cen = P('(0.5+(%s-540)/%d)' % (xpix, W), '(0.5-(%s-960)/%d)' % (ypix, H))
    p.render([hp], cm, halo=0.14, xf=(cen, land))
    for k, tex in enumerate(('s07_konfeti_a.png', 's07_konfeti_b.png')):
        y = frz(slide(tiga, 40, 0.62 + 0.05 * k, 0.40 + 0.04 * k), tiga + 16)
        p.lay('Konfeti_%d' % k, tex, center=P('0.5', y), blend=ease(tiga, 2), grp='Konfeti')
    p.emoji('Medali_3', '3rd_place_medal', (980, 1060), tiga + 12, size=0.42)
    p.cap(1, per, tiga - 1, y=565, size=0.8)
    p.cap(2, tiga, None, y=830, size=0.8, x=837)
    p.pop('Rating_154', 's07_rating.png', (0.5, py(565)), sep, size=0.95)
    p.sfx('drumroll', tiga - 20, -10, -0.67); p.sfx('cheer', tiga, -10, -0.55)
    return p.done()


# ======================================================================= 8  stereo beneran: satu ketutup, masih ada satu lagi
def a08():
    p = Pg(8)
    stereo = p.w('stereo'); ket = p.w('ketutup'); masih = p.w('masih'); lagi = p.w('lagi')
    p.hudspec = (1, 2, lagi)
    p.spot(0, 0.4, y=620)
    scr = p.screen('Layar_Game', [(0, 'scr_game.png')])
    bump = '(1+0.03*exp(-(time-%s)/4)*%s)' % (num(stereo + 6), on(stereo + 6))
    hp = p.phone('HP', scr, pos=(0, 0.25, 0), rot=(-8, 0, 90), scale=bump)
    cm = p.cam([(0, (0, 0, 18.8))], [(0, (0, 0, 0))])
    p.render([hp], cm, halo=0.14)
    yw = 815
    pulse = lambda b: '(%s*(1+0.12*sin(time*0.9)))' % num(b)
    p.lay('Gel_Kiri_Kuat', 's04_gel_kuat.png', center=(px(110), py(yw)), size=pulse(0.42), angle=180,
          blend='(%s*%s)' % (ease(stereo, 4), outk(ket + 4, 3)), grp='Gelombang_Kiri')
    p.lay('Gel_Kiri_Redam', 's04_gel_redam.png', center=(px(110), py(yw)), size=0.42, angle=180, blend=ease(ket + 3, 3), grp='Gelombang_Kiri')
    big = '(%s*(1+0.35*%s))' % (pulse(0.42), ease(masih, 6))
    p.lay('Gel_Kanan', 's04_gel_kuat.png', center=(px(970), py(yw)), size=big, blend=ease(stereo + 4, 4), grp='Gelombang_Kanan')
    p.pop('Chip_Kiri', 's08_kiri.png', (px(170), py(1060)), stereo, size=1.0)
    p.pop('Chip_Kanan', 's08_kanan.png', (px(910), py(1060)), stereo + 6, size=1.0)
    xj = slide(ket, 6, -0.12, px(150))
    p.lay('Jempol', 'em_jempol_kanan.png', center=P(xj, num(py(yw + 5))), size=0.9, blend=on(ket), grp='Jempol')
    p.cap(1, stereo, None)
    p.sfx('plop', ket + 5, -12); p.sfx('ding11', lagi, -12)
    return p.done()


# ======================================================================= 9  infra merah = remote AC
def a09():
    p = Pg(9)
    infra = p.w('infra'); remote = p.w('remote'); ac = p.w('ac'); ac_e = p.w('ac', end=True)
    p.hudspec = (2, 3, ac + 2)
    p.fade('Foto_AC', 's09_ac.png', (0.5, py(480)), 0, size=0.64, dy=0.02)
    rot = (60, 0, 8); pos = (0, -0.13, 0)
    scr = p.screen('Layar_HP', [(0, 'scr_home.png')])
    hp = p.phone('HP', scr, pos=pos, rot=rot)
    cm = p.cam([(0, (0, 0.2, 13.0))], [(0, (0, 0.2, 0))])
    p.render([hp], cm, halo=0.12)
    ir = p.atpx(world(loc_top(TOP_IR_PX), rot, pos), infra)
    p.beam('Sinar_Infra_Merah', ir, (540, 650), infra, d=7, t1=ac + 4)
    p.pop('Chip_Infra_Merah', 's09_ir.png', (px(min(ir[0] + 250, 880)), py(ir[1] - 30)), infra + 3, size=0.9)
    p.frames('Angin_AC', 's09_angin_%d.png', [(ac + 3 + 4 * k, k % 3) for k in range(10)], center=(0.5, py(700)), size=0.6,
             blend='(0.9*%s)' % ease(ac + 3, 4), grp='Angin_AC')
    p.emoji('Kedinginan', 'cold_face', (880, 300 + 560), ac + 8, size=0.42)
    p.cap(0, infra, None, fn='a09_cap1a.png', y=1455, size=0.72)
    p.cap(0, remote, None, fn='a09_cap1b.png', y=1560, size=0.72)
    p.sfx('beep8', infra, -14); p.sfx('acnyala', ac + 2, -8, 1.6); p.sfx('wh1', ac + 6, -16)
    return p.done()


# ======================================================================= 10  masalahnya: umurnya hampir enam tahun
def a10():
    p = Pg(10, base='bg_merah.png', hud=(3, 0))
    mas = p.w('masalahnya'); satu = p.w('satu'); umur = p.w('umurnya'); hampir = p.w('hampir'); enam = p.w('enam'); tahun_e = p.w('tahun', end=True)
    p.masspec = (mas, None)
    rot = (-4, [(0, 196), (p.N, 186)], 3)
    hp = p.phone('HP', None, pos=(0, -0.3, 0), rot=rot)
    cm = p.cam([(0, (0, 0, 12.5))], [(0, (0, 0, 0))])
    shk = shake(0, 0.012, 8)
    p.render([hp], cm, halo=0.10, xf=(P('(0.5+%s)' % shk, '0.5'), 1.0), blend='(1-0.75*%s)' % ease(umur, 6))
    p.emoji('Meringis', 'grimacing_face', (790, 620), satu, umur, size=0.5, wob=8)
    steps = [umur, umur + 6, umur + 11, umur + 16, umur + 21, umur + 26, enam]
    cy = '(%s+0.25*(1-%s))' % (num(py(910)), ease(umur, 6))
    c = p.c; c.g('Kalender')
    for k, t in enumerate(steps):
        t1 = steps[k + 1] if k + 1 < len(steps) else None
        p.img = p.s.layer(p.img, 'Kalender%d' % k, 's10_kal_%d.png' % k, center=P('0.5', cy), size=0.85, blend=on(t, t1))
    p.pop('Chip_Rilis', 's10_rilis.png', (0.5, py(1300)), tahun_e - 6, size=0.95)
    p.emoji('Jangkrik', 'cricket', (900, 1180), tahun_e + 4, size=0.36, wob=8)
    p.cap(1, hampir, None, y=1480)
    p.sfx('scratch', 0, -6); p.sfx('page', umur, -14); p.sfx('page', umur + 16, -16); p.sfx('pop5', tahun_e - 6, -14)
    p.sfx('cricket', tahun_e + 4, -16, -0.4)                                   # one chirp (callback)
    return p.done()


# ======================================================================= 11  ngecas hampir tiga jam (+ lagu)
def a11():
    p = Pg(11, base='bg_merah.png', hud=(3, 0), masalah=(0, None))
    hampir = p.w('hampir'); jam_e = p.w('jam', end=True); colok = p.w('colok'); mandi = p.w('mandi'); makan = p.w('makan')
    nonton = p.w('nonton'); baru = p.w('baru'); penuh_e = p.w('penuh', 2, end=True)
    lagu = penuh_e + 2                                    # Andra's sung line starts here (file placed 0.08 s in)
    S = lambda sec: lagu + int(round((sec - 0.08) * 30))  # second in the song file -> local frame
    held = S(3.45); tail = S(5.15)                        # "penuuuh" held note, "hu-uuu" tail
    bsz = '(0.82*(1+0.07*%s*%s))' % (ease(held, 8), outk(tail, 8))        # the full battery swells on the held note
    p.frames('Baterai', 's11_bat_%02d.png', [(int(round(k * penuh_e / 10.0)), k) for k in range(11)], center=(0.5, py(640)), size=bsz,
             grp='Bar_Baterai')
    p.pop('Info_GSMArena', 's11_info.png', (0.5, py(905)), jam_e, lagu, size=0.95)
    out = outk(lagu + 6, 6)
    p.lay('Jam', 's11_jam.png', center=(px(300), py(1180)), size=0.56, blend=out, grp='Jam_Cepat')
    run = 'min(max((time-%s)/%s,0),1)' % (num(colok), num(penuh_e - colok))
    p.needle('Jarum_Jam', 's11_jarum_j.png', (px(300), py(1180)), 0.56, '(-90*%s)' % run, blend=out, grp='Jam_Cepat')
    p.needle('Jarum_Menit', 's11_jarum_m.png', (px(300), py(1180)), 0.56, '(-1080*%s)' % run, blend=out, grp='Jam_Cepat')
    acts = [(colok, 'electric_plug', 0), (mandi, 'shower', 1), (makan, 'fork_and_knife_with_plate', 2), (nonton, 'popcorn', 3), (baru, 'battery', 4)]
    for i, (t, em, ch) in enumerate(acts):
        t1 = acts[i + 1][0] if i + 1 < len(acts) else lagu + 4
        p.emoji('Kegiatan_%d' % i, em, (780, 1140), t, t1, size=0.8, grp='Montase_Kegiatan')
        p.pop('Chip_%d' % i, 's11_chip_%d.png' % ch, (px(780), py(1330)), t, t1, size=1.0, grp='Montase_Kegiatan')
    p.emoji('Ngantuk', 'zzz', (440, 1020), nonton + 10, lagu + 4, size=0.4, wob=6)
    p.cap(1, hampir, colok - 2, y=1520)
    # the song: lights down, spotlight on the full battery, karaoke lyric in sync with the singing, a snail crawling past
    p.hud_off = lagu                                       # HUD + problem pill leave for the song
    p.vignette(1.0, t0=lagu)
    p.spot(lagu, 0.7, y=640)
    p.emoji('Kilau_Penuh', 'sparkles', (835, 470), held, tail, size=0.5, wob=10)
    l1 = (0.5, py(1400)); l2 = (0.5, py(1535)); l3 = (0.5, py(1470))
    bye = outk(S(5.05), 5)
    p.fade('Lirik1_Putih', 's11_lirik1_w.png', l1, S(0.0) - 3, S(5.05), size=0.95, grp='Lirik_Karaoke')
    p.wipe_in('Lirik1_Kuning', 's11_lirik1_y.png', l1, 0.95, S(0.12), S(1.95) - S(0.12), blend=bye, grp='Lirik_Karaoke')
    p.fade('Lirik2_Putih', 's11_lirik2_w.png', l2, S(2.0), S(5.05), size=0.95, grp='Lirik_Karaoke')
    p.wipe_in('Lirik2_Kuning', 's11_lirik2_y.png', l2, 0.95, S(2.3), S(4.85) - S(2.3), blend=bye, grp='Lirik_Karaoke')
    p.fade('Lirik3_Putih', 's11_lirik3_w.png', l3, S(4.95), size=0.95, grp='Lirik_Karaoke')
    p.wipe_in('Lirik3_Kuning', 's11_lirik3_y.png', l3, 0.95, tail, S(6.05) - tail, grp='Lirik_Karaoke')
    xs = slide(lagu, p.N - lagu, 0.10, 0.45)
    p.lay('Siput', 'em_snail.png', center=P(xs, num(py(1240))), size='(0.45*%s)' % ease(lagu, 4), grp='Siput')
    p.sfx('tick', colok, -20, 3.6); p.sfx('snore', nonton + 12, -18, 1.2)
    p.sfx('bed', lagu - 4, -12, None, 0); p.sfx('song', lagu, -4, None, 0.08)
    return p.done()


# ======================================================================= 12  update tamat di Android 12, turut berduka
def a12():
    p = Pg(12, base='bg_merah.png', hud=(3, 0), masalah=(0, None))
    pemb = p.w('pembaruan'); tamat = p.w('tamat'); android = p.w('android'); turut = p.w('turut'); berduka_e = p.w('berduka', end=True)
    p.fade('Badge_Android', 's12_android.png', (0.5, py(520)), pemb, size=0.85, dy=0.02)
    p.fade('Batu_Nisan', 's12_nisan.png', (0.5, py(1040)), tamat - 4, size=0.72, dy=-0.06, d=8)
    st = tamat + 3
    p.lay('Stempel_Tamat', 's12_stempel.png', center=P('(0.5+%s)' % shake(st + 4, 0.008, 6), num(py(1165))), size=slam(st, 0.72),
          blend=on(st), grp='Stempel_Tamat')
    p.emoji('Bunga_Kiri', 'wilted_flower', (330, 1300), turut, size=0.45)
    p.emoji('Bunga_Kanan', 'wilted_flower', (750, 1300), turut + 4, size=0.45)
    p.vignette(0.9, t0=turut)
    p.cap(0, tamat, None, fn='a12_cap1a.png', y=1450, size=0.72)
    p.cap(0, android, None, fn='a12_cap1b.png', y=1556, size=0.72)
    p.sfx('stamp2', st, -6); p.sfx('chopin', berduka_e + 2, -10, -2.05, 0)     # dum, dum, da-dum (x1.5) then hard cut
    return p.done()


# ======================================================================= 13  harga rilis Rp1,9 juta / Rp2,3 juta
def a13():
    p = Pg(13, hud=(3, 0))
    harga = p.w('harga'); satu = p.w('satu'); juta1_e = p.w('juta', 1, end=True); dua = p.w('dua'); juta2_e = p.w('juta', 2, end=True)
    p.spot(0, 0.45, y=600)
    for k, (t, x, tex) in enumerate(((satu, 320, 's13_tag_1.png'), (dua, 760, 's13_tag_2.png'))):
        drop = '(%s+0.35*(1-%s))' % (num(py(880)), pop_expr(t, 10))
        p.needle('Label_Harga_%d' % (k + 1), tex, P(num(px(x)), drop), 0.78, swing(t, 12, 18, 0.32), pivot=(0.5, 1 - 40 / 1010.0),
                 blend=on(t), grp='Label_Harga_%d' % (k + 1))
        p.sfx('wh1', t - 3, -16)
    p.cap(1, harga, None)
    p.sfx('chaching', juta1_e + 2, -8); p.sfx('chaching', juta2_e + 2, -8)
    return p.done()


# ======================================================================= 14  reveal: ini POCO M3, merek turunan Xiaomi
def a14():
    p = Pg(14, logo=True, base='bg.png')
    poco = p.w('poco'); merek = p.w('merek'); dompet = p.w('dompetku'); selamat = p.w('selamat'); ac = p.w('ac'); nurut = p.w('nurut')
    turun = dompet - 4
    p.needle('Sinar_Matahari', 's14_sinar.png', (0.5, py(1000)), 1.0, '(time*0.35)', blend='(0.8*%s)' % ease(0, 6), grp='Sinar_Belakang')
    rot = (-5, [(0, 168), (p.N, 198)], [(0, -4), (p.N, 3)])
    hp = p.phone('HP', None, pos=(0, -0.45, 0), rot=rot)
    cm = p.cam([(0, (0, 0, 14.0))], [(0, (0, 0, 0))])
    xf = (P('0.5', '(0.5+0.17*%s)' % ease(turun, 10)), '(1-0.36*%s)' % ease(turun, 10))
    p.render([hp], cm, halo=0.25, glow_col=(1.0, 0.85, 0.3), xf=xf)
    p.pop('Judul_POCO_M3', 's14_judul.png', (0.5, py(300)), poco, turun, size=0.75, dur=9)
    p.pop('Chip_Xiaomi', 's14_xiaomi.png', (0.5, py(560)), merek, turun, size=0.85)
    p.pop('Kartu_Dompet', 's14_kartu_dompet.png', (px(300), py(1300)), dompet, size=0.7)
    p.pop('Kartu_AC', 's14_kartu_ac.png', (px(780), py(1300)), ac, size=0.7)
    p.flash(0, 0.9, 10)
    p.sfx('boom', 0, -6, 2.5); p.sfx('spark7', poco, -10); p.sfx('pop5', merek, -14); p.sfx('coin2', selamat, -12); p.sfx('acbip', nurut + 2, -6)
    return p.done()


# ======================================================================= 15  kalau belum percaya, ulangi dari awal (rewind)
REWIND = [('s14_kartu_dompet.png', 540, 900, 1.0), ('s13_tag_2.png', 760, 880, 0.78), ('s12_nisan.png', 540, 1040, 0.72),
          ('s11_bat_10.png', 540, 640, 0.82), ('s10_kal_6.png', 540, 910, 0.85), ('s09_ac.png', 540, 520, 0.7),
          ('s07_podium.png', 540, 1380, 0.9), ('s06_angka.png', 540, 470, 0.72), ('s05_dompet.png', 540, 900, 0.66),
          ('s04_hp_game.png', 470, 900, 0.74), ('s03_hp_000.png', 360, 870, 0.78), ('s02_kartu_3.png', 540, 840, 0.81),
          ('s01_kartu.png', 540, 840, 0.78)]


def a15():
    p = Pg(15, logo=True)
    belum = p.w('belum'); ulangi = p.w('ulangi')
    scr = p.screen('Layar_HP', [(0, 'scr_home.png')])
    hp = p.phone('HP', scr, pos=(0, -0.2, 0), rot=(-4, [(0, -14), (ulangi, 8)], 2))
    cm = p.cam([(0, (0, 0, 13.0))], [(0, (0, 0, 0))])
    p.render([hp], cm, halo=0.18, glow_col=(1.0, 0.85, 0.3), blend=on(0, ulangi + 6))
    p.emoji('Tanya', 'red_question_mark', (820, 640), belum, ulangi + 6, size=0.5, wob=12)
    # rewind montage: earlier scenes flash by backwards, ending on the first frame of scene 01 (loop)
    t = ulangi + 6; n = len(REWIND)
    c = p.c; c.g('Rewind_Montase')
    starts = [t + int(round(k * (p.N - t) / float(n))) for k in range(n)]      # spread evenly up to the last frame
    for k, (tex, x, y, sz) in enumerate(REWIND):
        t0 = max(t, starts[k]); t1 = starts[k + 1] if k + 1 < n else None
        p.img = p.s.layer(p.img, 'Mundur%02d' % k, tex, center=(px(x), py(y)), size=sz, blend=on(t0, t1))
    c.g('Efek_VHS')
    jit = '(0.5+0.004*sin(time*7.3)*%s)' % on(ulangi)
    vend = p.N - 3                           # last frames = scene 01's first frame exactly (loop)
    p.lay('Garis_VHS', 's15_garis.png', blend=on(ulangi, vend), grp='Efek_VHS')
    for k in range(0, vend - ulangi, 3):
        p.lay('Tracking%d' % k, 's15_tracking_%d.png' % ((k // 3) % 3), center=P('0.5', '(0.5+%s)' % num(((k * 37) % 11 - 5) / 60.0)),
              blend=on(ulangi + k, ulangi + k + 3), grp='Efek_VHS')
    p.lay('OSD_Rewind', 's15_osd.png', center=P(jit, '0.5'), blend='(%s*iif((time-%s)%%14<10,1,0.35))' % (on(ulangi, vend), num(ulangi)), grp='Efek_VHS')
    p.cap(1, ulangi, p.N - 8)
    p.sfx('rewind', ulangi - 2, -8, 1.6); p.sfx('glitch3', ulangi + 8, -20, 1.0)
    return p.done()


if __name__ == '__main__':
    ns = [int(x) for x in sys.argv[1:]] or list(range(1, 16))
    for n in ns: globals()['a%02d' % n]()
