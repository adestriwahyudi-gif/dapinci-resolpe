# a16.py - adegan 16 (VO 56.73-62.16 s, global 1696-1870): "Speakernya cuma enak di volume sedang, dan bobotnya lumayan berat, 219 gram."
#  speaker + volume slider: middle = clean waves + "ENAK" (f46), max = broken waves + "PECAH" (f66); f80 the phone drops on a
#  digital scale (lands f97), display counts to 219 g (f110-132). Words: Speakernya 6, cuma 22, enak 31, di 40, volume 46, sedang 60,
#  dan 78, bobotnya 82, lumayan 97, berat 110, 219 127, gram 165
from xs import *

N = 175
s = Scene(N); c = s.c
parts = stage(s, wall='wall_red.png')
parts.append(cam(s, [(0, (0, 2.3, 8.8)), (175, (0.3, 2.1, 7.8))], [(0, (0, 2.4, 0)), (175, (0.2, 2.3, 0))]))
img = finish3d(s, parts)
OUT = '(1-%s)' % sm('(time-76)/8')
KV = '(0.12+0.38*%s+0.5*%s)' % (sm('(time-8)/30'), sm('(time-60)/10'))
MAXK = cl('(%s-0.75)/0.1' % KV)
c.g('Speaker')
img = s.layer(img, 'Spk', 'a16_spk.png', center=(0.22, py(430)), size='(0.85*%s*%s)' % (pop_expr(6, 9), OUT), blend=on(6))
c.set(img, 'Center', Expr(P('(0.22+%s*0.004*sin(time*2.3))' % MAXK, num(py(430))), (0.5, 0.5)))
img = s.layer(img, 'WaveOk', 'a16_wave_ok.png', center=(0.425, py(430)), size='(0.85*(1+0.05*sin(time*0.6)))',
              blend='(%s*(1-%s)*%s*%s)' % (on(20), MAXK, OUT, cl('(time-20)/6')))
img = s.layer(img, 'WaveBad', 'a16_wave_bad.png', center=P('(0.425+0.006*sin(time*3.1))', num(py(430))), size=0.85, blend='(%s*%s)' % (MAXK, OUT))
c.g('Slider_Volume')
SX, SYp, SS_ = 0.5, py(760), 1.5
img = s.layer(img, 'Track', 'a16_track.png', center=(SX, SYp), size='(%s*%s*%s)' % (num(SS_), pop_expr(8, 8), OUT), blend=on(8))
vf = clip(s, 'VolFill', 440, 60, s.loader('L_volfill', 'a16_fill.png'), P('(-0.5+%s)' % KV, '0.5'))
img = place(s, img, 'VolFill', vf, (SX, SYp), '(%s*%s*%s)' % (num(SS_), pop_expr(8, 8), OUT), blend=on(8))
KX = '(%s+(%s-0.5)*%s)' % (num(SX), KV, num(440 * SS_ / 1080.0 - 0.04))
img = s.layer(img, 'Knob', 'a16_knob.png', center=P(KX, num(SYp)), size='(1.0*%s*%s)' % (pop_expr(10, 8), OUT), blend=on(10))
img = live(s, img, 'Label_Volume', 'VolTxt', (SX, py(850)), 0.04, 'Text(string.format("Volume %%d%%%%", floor(100*%s+0.5)))' % KV, blend='(%s*%s)' % (on(10), OUT))
img = pop(s, img, 'Enak', 'Ok', 'a16_ok.png', (0.78, py(430)), 46, 62, size=0.8)
img = pop(s, img, 'Pecah', 'Pecah', 'a16_pecah.png', (0.78, py(430)), 66, 78, size=0.8)
c.g('Timbangan')
img = s.layer(img, 'Scale', 'a16_scale.png', center=(0.5, py(1200)), size='(1.0*%s)' % pop_expr(80, 9), blend=on(80))
x_ = cl('(time-84)/13')
YP = '(757-1150*(1-%s*%s)-28*%s*exp(-(time-97)/4)*abs(sin((time-97)*0.55)))' % (x_, x_, on(97))
c.g('HP_Ditimbang')
img = s.layer(img, 'PhoneDrop', 'thumb_anon.png', center=P('0.5', '(1-%s/1920)' % YP), size=0.95, blend=on(84))
img = ring2d(s, img, 'Hentakan', (0.5, py(1060)), 97, period=30, n=1, size=1.4, tex='ring_w.png', until=125)
G_ = '(219*%s)' % sm('(time-110)/22')
img = live(s, img, 'Angka_Gram', 'Gram', (0.5, py(1295)), 0.068, 'Text(string.format("%%d g", floor(%s+0.5)))' % G_, color=(0.04, 0.16, 0.1), outline=0, blend=on(82))
img = caps(s, img, 16, [(6, 78), (78, 127), (127, 175)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 16)
