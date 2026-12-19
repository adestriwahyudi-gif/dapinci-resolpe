# a14.py - adegan 14 (VO 45.78-50.97 s, global 1368-1534): "kamera sudut lebarnya cuma 12 MP, paling lemah dibanding dua kamera lainnya."
#  red stage, three camera bars: Utama 50 MP, Zoom 50 MP (yellow, f5/f14), Sudut lebar 12 MP (red, short, f55-75, shake f84),
#  f104 stamp "PALING LEMAH", f132 the two strong bars glow. Words: kamera 5, sudut 23, lebarnya 35, cuma 50, 12 60, MP 84,
#  paling 104, lemah 112, dibanding 120, dua 132, kamera 141, lainnya 153
from xs import *

N = 167
s = Scene(N); c = s.c
parts = stage(s, wall='wall_red.png')
parts.append(cam(s, [(0, (0, 2.3, 8.8)), (167, (0.3, 2.1, 7.8))], [(0, (0, 2.4, 0)), (167, (0.2, 2.3, 0))]))
img = finish3d(s, parts)
BASE, BS = 1180, 0.9
for k, (nm, x, tex, hgt, t0, d, val, lbl) in enumerate((('Utama', 0.22, 'bar_y.png', 1.0, 5, 14, '50 MP', 'utama'),
                                                         ('Zoom', 0.5, 'bar_y.png', 1.0, 14, 14, '50 MP', 'zoom'),
                                                         ('Sudut_Lebar', 0.78, 'bar_r.png', 0.24, 55, 20, '12 MP', 'lebar'))):
    c.g('Batang_' + nm)
    Hh = '(%s*%s)' % (num(hgt), sm('(time-%d)/%d' % (t0, d)))
    bar = clip(s, 'Bar' + nm, 150, 700, s.loader('L_bar' + nm, tex), P('0.5', '(-0.5+%s)' % Hh))
    sx = shake(84, 0.01, 10) if lbl == 'lebar' else '0'
    img = place(s, img, 'Bar' + nm, bar, P('(%s+%s)' % (num(x), sx), num(py(BASE - 350 * BS))), BS, blend=on(t0))
    if lbl != 'lebar':
        img = s.layer(img, 'BarGlow' + nm, 'glow_warm.png', center=(x, py(BASE - 330)), size='(2.8+0.4*sin(time*0.5))',
                      blend='(0.55*%s)' % sm('(time-132)/8'), apply='Screen')
    top = BASE - 630 * hgt - 52
    img = live(s, img, 'Nilai_' + nm, 'Val' + nm, P('(%s+%s)' % (num(x), sx), num(py(top))), 0.075, 'Text("%s")' % val,
               color=(1, 0.3, 0.3) if lbl == 'lebar' else (1, 1, 1), sizeexpr='(0.075*%s)' % pop_expr(t0 + d - 2, 8), blend=on(t0 + d - 2))
    img = pop(s, img, 'Label_' + nm, 'Lbl' + nm, 'a14_lbl_%s.png' % lbl, (x, py(1255)), t0, None, size=0.8)
c.g('Stempel_Paling_Lemah')
img = s.layer(img, 'Stamp', 'a14_stamp.png', center=(0.6, py(760)), size='(0.85*(1+0.9*(1-%s)))' % sm('(time-104)/5'),
              blend='(%s*%s)' % (on(104), cl('(time-104)/2')))
img = caps(s, img, 14, [(5, 50), (50, 104), (104, 132), (132, 167)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 14)
