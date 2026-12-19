# a01.py - adegan 1 (HOOK, VO 0.00-5.93 s, 178 frames @30fps)
#  A f0-56    night skyline footage + camera HUD, small moon with halo + white AF square, zoom pill "1.0x"
#  B f56-92   zoom 1x -> 50x into the moon (footage fades to a starry sky), AF square locks yellow at f92
#  f92-107    hold on the big moon ("JAUH BANGET"), push + white flash into C at f107
#  C f107-164 night street photo: dark -> bright sweep f131-151 (real P30 Pro night shot), slow push
#  D f165-177 silent beat: dark anonymous phone back + glint, "SERIUS." slam (the VO does not say it)
from common import *

N = 178
s = Scene(N); c = s.c

# ---------- zoom maths (frames) ----------
E = sm('(time-56)/36')                                   # 0 -> 1 eased zoom progress
D0 = 52.0                                                # moon diameter at 1x (px)
LNZ = math.log(800 / D0)                                 # moon D0 -> 800 px
Z = '(exp(%s*%s)*(1+0.06*%s)*(1+0.5*%s))' % (num(LNZ), E, cl('(time-92)/15'), sm('(time-100)/8'))
import json
KP = json.load(open(B + 'tes/seq/kota02_path.json'))     # smoothed pan path of the footage (px vs frame 0), see seq_kota.py
X0, Y0 = 900.0, 310.0                                    # moon on frame 0 (px): clean sky, clear of the HUD corner
PMX = '((%s+(%s)*time+(%s)*time*time)/1080)' % (num(X0), num(KP['x'][1]), num(KP['x'][0]))   # moon locked to the city
PMY = '(1-(%s+(%s)*time+(%s)*time*time)/1920)' % (num(Y0), num(KP['y'][1]), num(KP['y'][0]))
TX, TY = 0.5, py(820)                                    # where the moon ends up (centre, 820 px from top)
SX = '(%s+%s*(%s-%s))' % (PMX, E, num(TX), PMX)
SY = '(%s+%s*(%s-%s))' % (PMY, E, num(TY), PMY)
HUDV = cl('(104-time)/4')                                # camera UI visible until the transition
V = 'exp(%s*%s)' % (num(math.log(50)), E)                # displayed zoom factor 1 -> 50

# ---------- A/B picture ----------
c.g('Footage_Kota')
Lsky = s.loader('L_sky', 'a01_sky.png')
sky = xform(c, 'SkyXf', Lsky); c.set(sky, 'Size', Expr('(1+0.5*%s)' % E))
Lk = s.seq('L_kota', B + 'tes/seq/kota02.mp4', 112)
kz = c.add('Transform', 'KotaZoom', {'Input': Conn(Lk), 'Pivot': Expr(P(PMX, PMY), (0.5, 0.5)),
                                     'Center': Expr(P('(0.5+%s*(%s-%s))' % (E, num(TX), PMX), '(0.5+%s*(%s-%s))' % (E, num(TY), PMY)), (0.5, 0.5)),
                                     'Size': Expr(Z)})
kb = c.add('DirectionalBlur', 'KotaBlur', {'Input': Conn(kz), 'Type': 3, 'Center': Expr(P(SX, SY), (0.5, 0.5)),
                                           'Length': Expr('(0.12*4*%s*(1-%s))' % (E, E))})
img = merge(c, 'KotaM', sky, kb); c.set(img, 'Blend', Expr('(1-%s)' % sm('(time-70)/10')))
c.g('Bulan')
img = s.layer(img, 'Halo', 'a01_halo.png', center=P(SX, SY), size='(%s*%s/600)' % (num(2.9 * D0), Z), blend='(0.8*(1-%s))' % E)
img = s.layer(img, 'Moon', 'a01_moon.png', center=P(SX, SY), size='(%s*%s/1200)' % (num(D0), Z))

# ---------- C: night street, dark -> bright ----------
c.g('Jalan_Malam')
XE = '(-0.05+1.1*%s)' % sm('(time-131)/20')
Ld = s.loader('L_ndark', 'a01_night_dark.png'); Lb = s.loader('L_nbright', 'a01_night_bright.png')
mk = s.rmask('SweepMask', P('(%s-1)' % XE, '0.5'))
nm = merge(c, 'NightM', Ld, Lb); c.set(nm, 'EffectMask', Conn(mk, 'Mask'))
nm = s.layer(nm, 'SweepLine', 'a01_sweep.png', center=P(XE, '0.5'), blend='(%s*%s)' % (cl('(time-129)/3'), cl('(154-time)/3')))
nx = xform(c, 'NightXf', nm); c.set(nx, 'Size', Expr('(1+0.15*(1-%s)+0.08*%s)' % (sm('(time-107)/8'), cl('(time-115)/49'))))
img = merge(c, 'NightOnM', img, nx); c.set(img, 'Blend', Expr(on(107, 165)))

# ---------- D: SERIUS beat ----------
c.g('HP_Siluet')
blk = bg(c, 'BlackD', W, H)
Lp = s.loader('L_phone', 'phone_back_anon.png')
pd = bc(c, 'PhoneDark', Lp, gain=0.42, sat=0.85)
TG = cl('(time-165)/12')
gl = blur(c, 'GlintBlur', s.loader('L_glint', 'a01_glint.png'), 9)
pg = merge(c, 'GlintM', pd, gl, op='Atop', size=1.7, blend=0.6)
c.set(pg, 'Center', Expr(P('(0.05+0.9*%s)' % TG, '(0.95-0.9*%s)' % TG), (0.5, 0.5)))
SHK = 'iif(time<165,0,exp(-(time-165)/3)*sin((time-165)*2.4))'
ph = merge(c, 'PhoneM', blk, pg)
c.set(ph, 'Size', Expr('(%s*(1+0.04*%s))' % (num(1250 / 2127.0), TG)))
c.set(ph, 'Center', Expr(P('(0.5+0.008*%s)' % SHK, '(0.5-0.004*%s)' % SHK), (0.5, 0.5)))
img = merge(c, 'DOnM', img, ph); c.set(img, 'Blend', Expr(on(165)))

# ---------- film look, vignette, flash ----------
c.g('Film_Look')
img = s.film(img, blend=0.55, grain=0.1)
img = merge(c, 'VigM', img, vignette(c, strength=0.45, inner=0.5))
c.g('Kilat_Putih')
fl = bg(c, 'Flash', W, H, color=(1, 1, 1))
img = merge(c, 'FlashM', img, fl); c.set(img, 'Blend', Expr('(0.9*%s*%s)' % (cl('(time-105)/2'), cl('(111-time)/4'))))

# ---------- camera UI ----------
c.g('HUD_Kamera')
img = s.layer(img, 'Hud', 'a01_hud.png', blend=HUDV)
img = s.layer(img, 'Mark', 'a01_mark.png', center=P('((250+580*%s)/1080)' % E, num(py(1610))), blend=HUDV)
PULSE = '(1+0.12*iif(time>=92,exp(-(time-92)/3),0))'
img = s.layer(img, 'Pill', 'a01_pill.png', center=(0.5, py(1500)), size=PULSE, blend=HUDV)
cnt = text(c, 'Counter', '1.0x', W, H, center=(0.5, py(1500)), size=0.065, font='Poppins', style='Bold',
           expr='Text(string.format((%s<9.95) and "%%.1fx" or "%%.0fx", %s))' % (V, V))
c.set(cnt, 'Green1', Expr('iif(time>=92,0.769,1)')); c.set(cnt, 'Blue1', Expr('iif(time>=92,0,1)'))
c.set(cnt, 'Size', Expr('(0.065*%s)' % PULSE))
img = merge(c, 'CounterM', img, cnt); c.set(img, 'Blend', Expr(HUDV))
c.g('Kotak_Fokus')
FS = '(min(max(150,1.1*%s*%s),300)/300)' % (num(D0), Z)
img = s.layer(img, 'FocusW', 'a01_focus_w.png', center=P(SX, SY), size='(%s*%s)' % (FS, pop_expr(2, 8)),
              blend='(%s*%s)' % (on(2, 92), HUDV))
img = s.layer(img, 'FocusY', 'a01_focus_y.png', center=P(SX, SY), size='(%s*%s)' % (FS, PULSE), blend='(%s*%s)' % (on(92), HUDV))

# ---------- captions (Hormozi style PNGs, hard cuts + soft pop) ----------
for nm_, t0, t1, y in [('cap1', 1, 56, 1330), ('cap2', 56, 84, 1330), ('cap3', 84, 107, 1330),
                       ('cap4', 112, 144, 560), ('cap5', 144, 165, 560)]:
    c.g('Caption_' + nm_[3:])
    img = s.layer(img, nm_.capitalize(), 'a01_%s.png' % nm_, center=(0.5, py(y)),
                  size='(0.85+0.15*%s)' % pop_expr(t0, 8), blend=on(t0, t1))
# adez 2026-12-04: no "SERIUS." text (the word was paused out of the TTS); the dark phone beat stays
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    print(s.save(B + 'tes/tes_adegan1.comp'))
