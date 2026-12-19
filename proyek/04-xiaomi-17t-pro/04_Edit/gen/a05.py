# a05.py - adegan 5 (VO 12.98-15.96 s, global 384-482): "Baterainya 7.000 mAh jenis silikon-karbon,"
#  2D x-ray: the mystery phone turns transparent (scan line f3-18), the battery cell fills bottom-up while the capacity
#  counts to 7.000 mAh (f27-52); f61 chip "Silikon-Karbon". Words: Baterainya 5, 7.000 27, mAh 46, jenis 61, silikon-karbon 70
from xs import *

N = 99
s = Scene(N); c = s.c
parts = stage(s)
parts.append(cam(s, [(0, (0, 0.6, 9.0)), (99, (0, 0.5, 8.4))], [(0, (0, 0.6, 0)), (99, (0, 0.55, 0))]))
img = finish3d(s, parts, dim=0.55)
SC = 0.56; CYP = 800                                   # phone 1000x2093 tex at 0.56 -> 560x1172 px, centre y 800 px
SWEEP = sm('(time-3)/15')
c.g('HP_Misteri_2D')
img = s.layer(img, 'Glow', 'glow_violet.png', center=(0.5, py(CYP)), size=3.2, blend=0.6, apply='Screen')
img = s.layer(img, 'Phone', 'phone_back_anon.png', center=(0.5, py(CYP)), size=SC, blend='(1-%s)' % SWEEP)
c.g('Xray')
img = s.layer(img, 'Xray', 'a05_xray.png', center=(0.5, py(CYP)), size=SC, blend=SWEEP)
SY = '(%s-%s*%s)' % (num(py(CYP - 586)), num(1172 / 1920.0), SWEEP)
img = s.layer(img, 'ScanLine', 'a11_scan.png', center=P('0.5', SY), size=0.7, blend='(%s*%s)' % (cl('(time-3)/2'), cl('(19-time)/2')), apply='Screen')
c.g('Isi_Baterai')
F = sm('(time-27)/25')
BYC = CYP + (1370 - 1046.5) * SC
cell = clip(s, 'Cell', 808, 1168, s.loader('L_cell', 'a05_cell.png'), P('0.5', '(-0.5+%s)' % F))
img = place(s, img, 'Cell', cell, (0.5, py(BYC)), SC, blend='(0.92*%s)' % on(27))
img = s.layer(img, 'CellGlow', 'glow_white.png', center=P('0.5', '(%s-%s+%s*%s)' % (num(py(BYC)), num(0.5 * 1168 * SC / 1920), num(1168 * SC / 1920), F)),
              size=1.2, blend='(0.35*%s*(1-%s))' % (on(27), sm('(time-52)/8')), apply='Screen')
MAH = '(7000*%s)' % F
TXT = 'Text(iif(%s>=1000, string.format("%%d.%%03d mAh", floor(%s/1000), floor(%s)%%1000), string.format("%%d mAh", floor(%s))))' % (MAH, MAH, MAH, MAH)
BUMP = '(1+0.16*iif(time>=52,exp(-(time-52)/4),0))'
img = live(s, img, 'Angka_mAh', 'Mah', (0.5, py(BYC)), 0.085, TXT, sizeexpr='(0.085*%s*%s)' % (pop_expr(25, 8), BUMP), blend=on(25))
img = pop(s, img, 'Chip_Silikon_Karbon', 'Sic', 'a05_sic.png', (0.5, py(240)), 61, None, size=0.95)
img = caps(s, img, 5, [(5, 61), (61, 99)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 5)
