# a12.py - adegan 12 (VO 39.56-44.57 s, global 1182-1343): "Kamera utamanya 50 MP dengan sensor besar, bisa rekam video sampai 8K."
#  camera flies to the main lens (top left), focus brackets lock (f30), chip "50 MP" (f36); f63-97 sensor size card;
#  f105 REC blinks, f126 big "8K" chip. Words: Kamera 5, utamanya 18, 50 36, MP 54, dengan 63, sensor 72, besar 81, bisa 97, rekam 105, video 114, 8K 135
from xs import *

N = 162
s = Scene(N); c = s.c
parts = stage(s)
lx, ly = LENS_MAIN
c.g('Cincin_Lensa_Utama')
rings = ring_burst(s, 'MainRing', lx, ly, 0.03, 36, n=2, gap=8, period=26, scale=(0.3, 0.95), tex='ring_v.png', size=0.5, until=90)
ph, pp = phone(s, 'HP_Misteri', gain=0.95, extra=rings)
parts += pp
POS = [(0, (0.6, 0.4, 11.5)), (30, (lx, ly, 3.4)), (162, (lx - 0.06, ly - 0.03, 3.1))]
TGT = [(0, (0, -0.3, 0)), (30, (lx, ly, 0)), (162, (lx - 0.06, ly - 0.03, 0))]
parts.append(cam(s, POS, TGT))
img = finish3d(s, parts)
c.g('Kotak_Fokus')
img = s.layer(img, 'FocusW', 'focus_w.png', center=(0.5, 0.5), size='(2.6*%s)' % pop_expr(8, 8), blend=on(8, 30))
img = s.layer(img, 'FocusY', 'focus_y.png', center=(0.5, 0.5), size='(2.3*(1+0.12*exp(-(time-30)/3)))', blend=on(30))
img = pop(s, img, 'Chip_50MP', 'Mp', 'pill_50mp.png', (0.5, py(1240)), 36, 97, size=0.95)
img = pop(s, img, 'Kartu_Sensor', 'Sensor', 'a12_sensor.png', (0.5, py(400)), 63, 97, size=0.95, dur=10)
img = pop(s, img, 'Badge_8K', 'K8', 'a12_8k.png', (0.5, py(400)), 126, None, size=1.0, dur=10)
c.g('REC')
img = s.layer(img, 'Rec', 'a12_rec.png', center=(0.24, py(170)), size='(0.8*%s)' % pop_expr(105, 8), blend=blink(105, 30))
img = caps(s, img, 12, [(5, 63), (63, 97), (97, 162)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 12)
