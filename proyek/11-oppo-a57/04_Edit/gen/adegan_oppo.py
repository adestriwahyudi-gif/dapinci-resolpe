# adegan_oppo.py - the 17 scenes of the OPPO A57 "kenapa?" Short (style "Blueprint Kenapa", see gaya_oppo.py).
#   python3 adegan_oppo.py        -> all scenes;  python3 adegan_oppo.py 3 7 -> only those
# Word frames come from words.json via p.w('word'). Brand hidden until scene 15 ("Ini Oppo A57"): band crops keep the
# logo out, the footnote says "*klaim pabrikan". Promo cuts (02_Footage_Promo) replace some band stills once downloaded:
# PROMO = {scene: (folder, frames, source note)} filled by mkpromo_oppo.py.
import json, os, sys
from gaya_oppo import *

PROMO = json.load(open(G + 'promo_oppo.json')) if os.path.exists(G + 'promo_oppo.json') else {}


def band_or_promo(p, still, **kw):
    """band picture: the promo cut planned for this scene if it exists, else the official still"""
    pr = PROMO.get(str(p.k))
    if pr:
        kw.pop('focus', None)
        return p.band(None, seq=(PROMO_W + pr['folder'] + '/f_0000.jpg', pr['frames'], 0, pr.get('w', int(BW * KB))),
                      focus=(0.0, 0.0), **kw)
    return p.band(still, **kw)


# ======================================================================= 1  "Pernah kepikiran nggak," (hook, no band)
def a01():
    p = Op(1)
    kep = p.w('kepikiran'); ngg = p.w('nggak')
    p.stage(plate_gain=0.32, dust=0.6)
    p.ghost('gh_kenapa.png', 0)
    p.lay('Sorot_Tengah', 'glow.png', center=(0.5, py(860)), size='(4.2*(0.9+0.1*%s))' % ease(0, 12), blend='0.22', grp='Sorot_Tengah')
    p.emoji('Mikir', 'thinking_face', (540, 860), 1, size=2.1, wob=6, dur=7)
    p.emoji('Tanya_1', 'red_question_mark', (300, 690), kep, size=1.0, angle=-14, wob=10)
    p.emoji('Tanya_2', 'red_question_mark', (790, 660), kep + 5, size=1.25, angle=12, wob=10)
    p.emoji('Tanya_3', 'red_question_mark', (840, 1010), ngg, size=0.8, angle=20, wob=12)
    p.caps()
    p.vignette(0.9)
    p.sfx('pop', 1, -10); p.sfx('pop', kep, -14); p.sfx('pop', kep + 5, -15); p.sfx('blip', ngg, -16)
    return p


# ======================================================================= 2  "kenapa HP ini kameranya cuma 13 megapiksel,"
def a02():
    p = Op(2)
    hp = p.w('hp'); kam = p.w('kameranya'); t13 = p.w('13')
    p.stage(plate_gain=0.28)
    p.ghost('gh_13mp.png', t13)
    p.band('b_kamera.jpg', zoom=0.16, focus=(0.06, -0.04), punch=0.06)
    # main lens: ring + 13 MP badge (lens centre on screen measured on the band crop)
    lens = p.band_pt(0.41, 0.472)
    p.pop('Cincin_Lensa', 'ring_merah.png', lens, kam + 4, size=0.62, dur=7)
    p.lay('Cincin_Lensa_Denyut', 'ring_merah.png', center=lens,
          size='(0.62*(1+0.35*((time-%d)/14-floor((time-%d)/14))))' % (kam + 4, kam + 4),
          blend='(%s*(1-((time-%d)/14-floor((time-%d)/14))))' % (on(kam + 4), kam + 4, kam + 4), grp='Cincin_Lensa')
    p.pop('Badge_13MP', 'badge_13mp.png', (770, 640), t13, size=1.0, angle=-4, dur=8)
    p.caps()
    p.vignette(0.8)
    p.sfx('whoosh', 0, -18); p.sfx('scan', kam + 4, -14); p.sfx('error', t13, -16)
    return p


# ======================================================================= 3  "padahal saingannya udah 50?"
def a03():
    p = Op(3)
    sai = p.w('saingannya'); t50 = p.w('50')
    p.stage(plate_gain=0.30)
    p.ghost('gh_50mp.png', t50)
    p.band('b_panel.png', zoom=0.03, punch=0.03)
    p.slide_in('Kartu_HP_Ini', 'vs_kiri.png', (290, 900), 1, frm=(-0.45, 0), d=8, size=0.92)
    p.slide_in('Kartu_Saingan', 'vs_kanan.png', (790, 900), sai, frm=(0.45, 0), d=8, size=0.92)
    p.pop('VS', 'vs_bulat.png', (540, 900), sai + 6, size=0.9, dur=6)
    # 50 MP card bumps when the number is said
    p.lay('Kilau_50', 'glow.png', center=(px(790), py(930)), size='(3.0*%s)' % ease(t50, 6), blend='(0.35*%s*%s)' % (ease(t50, 4), outk(t50 + 18, 10)),
          apply='Screen', grp='Kilau_50')
    p.caps()
    p.vignette(0.8)
    p.sfx('whoosh', 1, -18); p.sfx('whoosh', sai, -17); p.sfx('pop', sai + 6, -12); p.sfx('ding', t50, -10)
    return p


# ======================================================================= 4  "Jawabannya, biayanya dipindah dari kamera ke hal yang kamu pakai tiap hari."
def a04():
    p = Op(4)
    jaw = p.w('jawabannya'); bia = p.w('biayanya'); dip = p.w('dipindah'); kam = p.w('kamera'); hal = p.w('hal')
    kamu = p.w('kamu'); pak = p.w('pakai'); tiap = p.w('tiap')
    p.stage(plate_gain=0.26, plate_sat=0.6)
    p.chip('chip_jawab.png', jaw)
    p.band('b_panel.png', zoom=0.03, punch=0.03)
    src = (250, 900)
    p.pop('Asal_Kamera', 'asal_kamera.png', src, jaw + 2, size=0.85)
    # coins fly from the camera card to the three target cards (arc), staggered
    tgt = [(800, 640), (800, 900), (800, 1160)]
    for i, t in enumerate(tgt):
        p.pop('Tujuan_%d' % (i + 1), 'tuju_%d.png' % i, t, [hal, kamu, pak][i], size=0.72)
    for j in range(6):
        t0 = dip + 4 * j; d = 18; ti = tgt[j % 3]
        fr = cl('(time-%d)/%d' % (t0, d)); e = ss(fr)
        x = '(%s+(%s)*%s)' % (num(px(src[0] + 60)), num(px(ti[0] - 60) - px(src[0] + 60)), e)
        y = '(%s+(%s)*%s+0.10*sin(%s*3.1416))' % (num(py(src[1])), num(py(ti[1]) - py(src[1])), e, fr)
        p.lay('Koin_%d' % (j + 1), 'em_coin.png', center=P(x, y), size='(0.42*(0.6+0.4*sin(%s*3.1416)))' % fr,
              blend='(%s*iif(time<%d,1,0))' % (on(t0), t0 + d), angle='(%s*400)' % fr, grp='Koin_Terbang')
    p.emoji('Uang_Terbang', 'money_with_wings', (250, 650), bia, size=0.75, wob=8)
    p.lay('Kilau_Tiap_Hari', 'glow.png', center=(px(800), py(900)), size='(5*%s)' % ease(tiap, 8), blend='(0.25*%s*%s)' % (ease(tiap, 4), outk(tiap + 24, 12)),
          apply='Screen', grp='Kilau_Tiap_Hari')
    p.caps()
    p.vignette(0.8)
    p.sfx('pop', jaw, -13); p.sfx('pop', jaw + 2, -15)
    for j in range(0, 6, 2): p.sfx('cash' if j == 0 else 'blip', dip + 4 * j + 16, -16 if j == 0 else -19)
    p.sfx('pop', hal, -14); p.sfx('pop', kamu, -14); p.sfx('pop', pak, -14); p.sfx('ding', tiap, -13)
    return p


# ======================================================================= 5  "Contohnya ngecas 33 watt."
def a05():
    p = Op(5)
    con = p.w('contohnya'); ngc = p.w('ngecas'); t33 = p.w('33')
    p.stage(plate_gain=0.30)
    p.chip('chip_1.png', 0)
    p.ghost('gh_33w.png', t33)
    band_or_promo(p, 'b_cas.jpg', zoom=0.12, focus=(-0.06, -0.08), punch=0.06)
    p.emoji('Petir', 'high_voltage', (180, 610), ngc, size=0.9, wob=10)
    p.pop('Badge_33W', 'badge_33w.png', (700, 700), t33, size=0.9, angle=-3, dur=8)
    p.note(t33 + 6)
    p.caps()
    p.vignette(0.8)
    p.sfx('whoosh', 0, -18); p.sfx('pop', 0, -16); p.sfx('glow', ngc, -15); p.sfx('impact', t33, -14, 1.2); p.sfx('ding', t33 + 4, -14)
    return p


# ======================================================================= 6  "10 menit aja, cukup buat nonton YouTube hampir 3 jam."
def a06():
    p = Op(6)
    t10 = p.w('10'); men = p.w('menit'); cuk = p.w('cukup'); non = p.w('nonton'); ham = p.w('hampir'); t3 = p.w('3')
    p.stage(plate_gain=0.24)
    p.chip('chip_1.png', 0)
    p.ghost('gh_3jam.png', ham)
    band_or_promo(p, 'b_cas_dekat.jpg', zoom=0.10, focus=(0.05, -0.05), punch=0.05)
    # timer 00:00 -> 10:00 (left card), then video time 0,0 -> 2,8 JAM (right card)
    p.slide_in('Kartu_Timer', 'kartu_timer.png', (300, 640), t10, frm=(-0.3, 0), d=7, size=0.9)
    v = '(10*%s)' % ease(t10 + 2, men + 8 - t10)
    p.livetext('Timer', (372, 668), 0.075, 'Text(string.format("%%02d:%%02d", floor(%s), floor(%s*60)%%60))' % (v, v), color=(1, 1, 1),
               blend=on(t10))
    p.slide_in('Kartu_Video', 'kartu_video.png', (700, 1150), non, frm=(0.3, 0), d=7, size=0.9)
    j = '(2.8*%s)' % ease(non + 4, t3 - non + 6)
    p.livetext('Jam_Video', (790, 1178), 0.075, 'Text(string.format("%%d,%%d JAM", floor(%s), floor(%s*10)%%10))' % (j, j),
               color=(0.36, 0.89, 0.71), blend=on(non))
    p.note(ham)
    p.caps()
    p.vignette(0.8)
    p.sfx('whoosh', t10, -18); p.sfx('tick', t10 + 2, -20, 0.8); p.sfx('ding', men + 8, -13); p.sfx('whoosh', non, -18)
    p.sfx('blip', non + 8, -18); p.sfx('ding', t3 + 4, -12)
    return p


# ======================================================================= 7  "Selain itu speakernya dua, stereo,"
def a07():
    p = Op(7)
    sel = p.w('selain'); spk = p.w('speakernya'); dua = p.w('dua'); ste = p.w('stereo')
    p.stage(plate_gain=0.30)
    p.chip('chip_2.png', 0)
    p.ghost('gh_stereo.png', ste)
    band_or_promo(p, 'b_volume.jpg', zoom=0.10, focus=(0.04, 0.0), punch=0.05)
    for side, x in (('Kiri', 150), ('Kanan', 930)):
        p.emoji('Speaker_' + side, 'speaker_high_volume', (x, 900), spk if side == 'Kiri' else dua, size=0.9, angle=0 if side == 'Kiri' else 0,
                wob=6)
        p.img = ring2d(p.s, p.img, 'Gelombang_' + side, (px(x), py(900)), (spk if side == 'Kiri' else dua) + 4, 'ring.png', period=22, n=3,
                       gap=7, size=0.75, apply='Screen')
    p.pop('Label_Stereo', 'label_stereo.png', (540, 1220), ste, size=0.95)
    p.caps()
    p.vignette(0.8)
    p.sfx('whoosh', 0, -18); p.sfx('pop', spk, -13); p.sfx('pop', dua, -13); p.sfx('ding', ste, -12)
    return p


# ======================================================================= 8  "kerasnya sampai 85 desibel."
def a08():
    p = Op(8)
    ker = p.w('kerasnya'); sam = p.w('sampai'); t85 = p.w('85'); des = p.w('desibel')
    p.stage(plate_gain=0.30)
    p.chip('chip_2.png', 0)
    p.ghost('gh_85db.png', t85)
    band_or_promo(p, 'b_volume_dekat.jpg', zoom=0.08, punch=0.04, gain=0.45, soft=6)
    gy = 860
    p.pop('Gauge_dB', 'gauge_db.png', (540, gy), 1, size=1.0, dur=7)
    v = '(85*%s)' % ease(sam, des + 2 - sam)
    piv = (540, gy - 275 + 440)                                   # arc centre inside gauge_db.png (430, 440 of 860 x 550)
    p.needle('Jarum_dB', 'jarum.png', (px(piv[0]), py(piv[1])), 1.0, '(180-1.8*%s+%s)' % (v, '1.2*sin(time*1.7)*%s' % on(des)), grp='Jarum_dB')
    p.count('Desibel', (540, 1240), 0.13, sam, des + 2 - sam, 0, 85, suffix=' dB', color=(1.0, 0.78, 0.24))
    p.note(t85 + 4)
    p.caps()
    p.vignette(0.8)
    p.sfx('pop', 1, -14); p.sfx('scan', sam, -17); p.sfx('impact', t85, -16, 1.0); p.sfx('ding', des, -13)
    return p


# ======================================================================= 9  "Baterainya 5000 mAh."
def a09():
    p = Op(9)
    bat = p.w('baterainya'); t5 = p.w('5000'); mah = p.w('mah')
    p.stage(plate_gain=0.30)
    p.chip('chip_3.png', 0)
    p.ghost('gh_5000.png', t5)
    band_or_promo(p, 'b_batu.jpg', zoom=0.08, punch=0.05, gain=0.42, soft=4)
    by = 880
    p.pop('Baterai_Cangkang', 'baterai_cangkang.png', (540, by), 1, size=1.0, dur=7)
    p.wipe_in('Baterai_Isi', 'baterai_isi.png', (px(520), py(by)), 1.0, t5 - 6, mah - t5 + 10, grp='Baterai_Isi')
    p.count('mAh', (540, 1180), 0.13, t5 - 6, mah - t5 + 10, 0, 5000, suffix=' mAh', thousands_at=1000, color=(0.36, 0.89, 0.71))
    p.caps()
    p.vignette(0.8)
    p.sfx('whoosh', 0, -18); p.sfx('pop', 1, -14); p.sfx('scan', t5 - 6, -17); p.sfx('ding', mah + 4, -11)
    return p


# ======================================================================= 10  "Ditinggal tidur semalaman, cuma turun sekitar 2 persen."
def a10():
    p = Op(10)
    tid = p.w('tidur'); sem = p.w('semalaman'); cum = p.w('cuma'); tur = p.w('turun'); t2 = p.w('2'); per = p.w('persen')
    p.stage(plate_gain=0.34, tint=(0.6, 0.75, 1.3), dust=0.4)
    p.chip('chip_3.png', 0)
    p.ghost('gh_2persen.png', t2)
    p.band('b_panel.png', zoom=0.03, punch=0.03, gain=0.8)
    p.phone_front('hp_depan_kunci.png', roty=(-18, 14), rotx=(6, -2), height=780, gain=0.85, tint=(0.82, 0.9, 1.15))
    p.emoji('Bulan', 'crescent_moon', (170, 600), tid, size=1.0, wob=6)
    p.emoji('Zzz', 'zzz', (880, 640), sem, size=0.8, wob=8)
    p.slide_in('Kartu_Baterai', 'kartu_baterai.png', (820, 1190), cum, frm=(0.3, 0), d=7, size=0.85)
    p.count('Persen', (905, 1196), 0.062, tur, per - tur + 4, 100, 98, suffix='%', color=(0.36, 0.89, 0.71), blend=ease(cum + 3, 4))
    p.note(per)
    p.caps()
    p.vignette(0.95)
    p.sfx('whoosh', 0, -18); p.sfx('glow', tid, -16); p.sfx('pop', sem, -15); p.sfx('whoosh', cum, -19); p.sfx('blip', t2, -16)
    p.sfx('ding', per + 2, -13)
    return p


# ======================================================================= 11  "Kurangnya, chipnya Helio G35 dan layarnya HD,"
def a11():
    p = Op(11)
    kur = p.w('kurangnya'); chp = p.w('chipnya'); hel = p.w('helio'); dan = p.w('dan'); lay = p.w('layarnya'); hd = p.w('hd')
    p.stage(plate_gain=0.40, tint=(1.3, 0.6, 0.6), dust=0.5)
    p.chip('chip_minus.png', kur)
    p.ghost('gh_g35.png', hel)
    p.band('b_chip.jpg', 0, dan, zoom=0.10, focus=(0.08, 0.04), punch=0.06, tint=(1.15, 0.8, 0.8))
    p.band('b_panel.png', dan, zoom=0.03, punch=0.03, tint=(1.2, 0.8, 0.8), name='Pita_Panel')
    p.phone_front('hp_depan.png', roty=(16, -10), rotx=(4, 0), height=760, t0=dan, blend=ease(dan, 5))
    p.pop('Tag_G35', 'tag_g35.png', (540, 1180), hel, dan, size=0.92, angle=-3)
    p.pop('Tag_HD', 'tag_hd.png', (540, 1180), hd - 4, size=0.92, angle=3)
    p.caps()
    p.vignette(0.9)
    p.sfx('error', kur, -14); p.sfx('scan', chp, -18); p.sfx('stamp', hel + 6, -14); p.sfx('whoosh', dan, -18); p.sfx('stamp', hd - 2, -14)
    return p


# ======================================================================= 12  "jadi bukan buat game berat."
def a12():
    p = Op(12)
    buk = p.w('bukan'); gam = p.w('game')
    p.stage(plate_gain=0.42, tint=(1.3, 0.55, 0.55), dust=0.35)
    p.chip('chip_minus.png', 0)
    p.band('b_panel.png', zoom=0.03, punch=0.04, tint=(1.2, 0.8, 0.8))
    p.emoji('Game', 'video_game', (540, 880), 1, size=1.6, wob=6, float_=False)
    p.pop('Larangan', 'larangan.png', (540, 880), gam, size=0.95, dur=6)
    p.pop('Label_Game', 'label_game.png', (540, 1210), gam + 3, size=0.9)
    p.shake2d(gam, 0.012, 12)
    p.caps()
    p.vignette(0.9)
    p.sfx('pop', 1, -15); p.sfx('error', gam, -11); p.sfx('thud', gam, -12)
    return p


# ======================================================================= 13  "Harga rilisnya cuma 2,4 juta,"
def a13():
    p = Op(13)
    har = p.w('harga'); cum = p.w('cuma'); t24 = p.w('24')
    p.stage(plate_gain=0.30, tint=(1.2, 1.0, 0.6), dust=0.6)
    p.chip('chip_harga.png', har)
    p.ghost('gh_harga.png', t24)
    p.band('b_harga.jpg', zoom=0.06, punch=0.04)
    p.lay('Sorot_Harga', 'glow.png', center=(px(540), py(900)), size='(5.5*%s)' % ease(t24, 8), blend='(0.20*%s)' % ease(t24, 6), apply='Screen',
          grp='Sorot_Harga')
    p.pop('Price_Tag', 'tag_harga.png', (540, 900), t24 - 2, size=0.84, angle='(%s)' % swing(t24 - 2, 4, 16, 0.45), dur=9)
    p.emoji('Koin_Kiri', 'coin', (150, 1180), t24 + 6, size=0.6, wob=12)
    p.emoji('Koin_Kanan', 'coin', (930, 640), t24 + 10, size=0.5, wob=12)
    p.caps()
    p.vignette(0.85)
    p.sfx('whoosh', 0, -18); p.sfx('pop', har, -15); p.sfx('cash', t24, -10); p.sfx('sparkle', t24 + 6, -18)
    return p


# ======================================================================= 14  "malah 300 ribu lebih murah dari kakaknya."
def a14():
    p = Op(14)
    mal = p.w('malah'); t300 = p.w('300'); leb = p.w('lebih'); mur = p.w('murah'); kak = p.w('kakaknya')
    p.stage(plate_gain=0.30, tint=(1.2, 1.0, 0.6), dust=0.6)
    p.chip('chip_harga.png', 0)
    p.ghost('gh_300k.png', t300)
    p.band('b_harga.jpg', zoom=0.06, punch=0.03)
    p.pop('Tag_Kakak', 'tag_kakak.png', (520, 690), 1, size=0.86, angle=-2)
    p.wipe_in('Coret_Harga', 'coret.png', (px(520 + 70), py(690 + 4)), 0.86, t300 - 2, 8, grp='Coret_Harga')
    p.pop('Tag_Harga_Kecil', 'tag_harga.png', (470, 1120), leb, size=0.68, angle=2)
    p.pop('Cap_Hemat', 'cap_hemat.png', (790, 905), t300 + 4, size=0.68, dur=6)
    p.caps()
    p.vignette(0.85)
    p.sfx('pop', 1, -15); p.sfx('stamp', t300 + 4, -12); p.sfx('whoosh', leb, -18); p.sfx('cash', mur, -13)
    return p


# ======================================================================= 15  "Ini Oppo A57." (reveal)
def a15():
    p = Op(15)
    ini = p.w('ini'); opp = p.w('oppo'); a57 = p.w('a57')
    p.stage(plate_gain=0.40, tint=(0.9, 1.1, 1.1), dust=0.7)
    p.ghost('gh_a57.png', a57)
    band_or_promo(p, 'b_kv_penuh.jpg', zoom=0.10, focus=(0.0, -0.02), punch=0.10, gain_expr='(1-0.5*%s)' % ease(opp, 6))
    p.lay('Kilau_Reveal', 'glow.png', center=(px(540), py(880)), size='(7*%s)' % ease(opp, 10), blend='(0.30*%s)' % ease(opp, 6), apply='Screen',
          grp='Kilau_Reveal')
    p.pop('Judul_OPPO_A57', 'judul_oppo_a57.png', (540, 880), opp, size=0.9, dur=10)
    p.flash(opp - 1, 0.9, 9)
    p.caps()
    p.vignette(0.75)
    p.sfx('riser', 0, -16, 0.6); p.sfx('impact', opp - 1, -10); p.sfx('reveal', opp, -12); p.sfx('sparkle', a57, -16)
    return p


# ======================================================================= 16  "Kameranya dikorbankan, biar ngecas suara, dan baterainya naik kelas." (both colours)
def a16():
    p = Op(16)
    kam = p.w('kameranya'); dik = p.w('dikorbankan'); bia = p.w('biar'); ngc = p.w('ngecas'); sua = p.w('suara')
    bat = p.w('baterainya'); nai = p.w('naik')
    p.stage(plate_gain=0.32, dust=0.6)
    p.chip('chip_simpul.png', 0)
    p.band_split('h_hijau.jpg', 'h_hitam.jpg', 0, d=9)
    p.pop('Warna_Hijau', 'warna_hijau.png', (270, 540), 6, size=0.8)
    p.pop('Warna_Hitam', 'warna_hitam.png', (810, 540), 10, size=0.8)
    p.pop('Kamera_Dikorbankan', 'kamera_dikorbankan.png', (540, 880), dik, bia, size=0.95, dur=7)
    for i, (key, t) in enumerate((('ngecas', ngc), ('suara', sua), ('baterai', bat))):
        p.slide_in('Naik_' + key.capitalize(), 'naik_%s.png' % key, (540, 720 + 150 * i), t, frm=(0, -0.03), d=7, size=0.9)
    p.pop('Naik_Kelas', 'naik_kelas.png', (540, 1235), nai, size=0.95, dur=8)
    p.lay('Kilau_Naik', 'glow.png', center=(px(540), py(1235)), size='(6*%s)' % ease(nai, 8), blend='(0.28*%s*%s)' % (ease(nai, 4), outk(nai + 26, 12)),
          apply='Screen', grp='Kilau_Naik')
    p.caps()
    p.vignette(0.8)
    p.sfx('whoosh', 0, -17); p.sfx('pop', 6, -16); p.sfx('pop', 10, -16); p.sfx('error', dik, -15)
    p.sfx('ding', ngc, -15); p.sfx('ding', sua, -15); p.sfx('ding', bat, -14); p.sfx('sparkle', nai, -12); p.sfx('impact', nai, -18, 1.0)
    return p


# ======================================================================= 17  "Kalau kamu, pilih foto tajam atau ngecas kilat? Coba komen."
def a17():
    p = Op(17)
    kal = p.w('kalau'); pil = p.w('pilih'); fot = p.w('foto'); ata = p.w('atau'); ngc = p.w('ngecas'); cob = p.w('coba')
    p.stage(plate_gain=0.30, dust=0.6)
    p.ghost('gh_vs.png', pil)
    p.band('b_panel.png', zoom=0.03, punch=0.03)
    p.slide_in('Pilih_Foto', 'pilih_foto.png', (285, 850), fot - 2, frm=(-0.45, 0), d=8, size=0.84, angle='(-3)')
    p.slide_in('Pilih_Ngecas', 'pilih_cas.png', (795, 850), ngc - 2, frm=(0.45, 0), d=8, size=0.84, angle='(3)')
    p.pop('VS_Akhir', 'vs_bulat.png', (540, 850), ngc + 6, size=0.95)
    p.emoji('Mikir_Akhir', 'thinking_face', (540, 850), kal, fot - 2, size=1.6, wob=6)
    p.pop('Tombol_Komen', 'tombol_komen.png', (520, 1262), cob, size=0.92, dur=8)
    p.emoji('Tunjuk_Bawah', 'backhand_index_pointing_down', (900, 1200), cob + 6, size=0.62, wob=10)
    p.caps()
    p.vignette(0.8)
    p.sfx('pop', kal, -15); p.sfx('whoosh', fot - 2, -17); p.sfx('whoosh', ngc - 2, -17); p.sfx('pop', ngc + 6, -13)
    p.sfx('ding', cob, -11); p.sfx('pop', cob + 6, -15)
    return p


ALL = [a01, a02, a03, a04, a05, a06, a07, a08, a09, a10, a11, a12, a13, a14, a15, a16, a17]

if __name__ == '__main__':
    ks = [int(a) for a in sys.argv[1:]] or list(range(1, 18))
    for k in ks:
        ALL[k - 1]().done()
