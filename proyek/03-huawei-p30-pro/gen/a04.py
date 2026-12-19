# a04.py - adegan 4 (VO 15.07-19.43 s, 131 frames): "Zoom 5 kali tanpa pecah, waktu HP mahal lain rata-rata cuma 2 kali."
#  l0-55    a real night photo taken with this phone (CC0) pops in; red badge counts 1x -> 5x while the frame zooms
#           into the clock tower (l8-26) and it stays sharp; chip "ZOOM OPTIK" (l30)
#  l55-63   photo card slides out
#  l60-131  bar race: yellow bar (HP misterius) rises to 5x, grey bar (HP mahal lain 2019) only reaches 2x (l103-117)
# Local frame l = global frame - 452.  VO: Zoom l3, 5 l8, kali l17, tanpa l30, pecah l41, waktu l57, HP l67, mahal l75,
# lain l83, rata-rata l87, cuma l103, 2 l110, kali l117, VO ends l124.
from rest import *

N = 131
s = Scene(N); c = s.c
parts = stage(s)
parts.append(cam(s, [(0, (0, 2.2, 9.0)), (131, (0.3, 2.0, 8.2))], [(0, (0, 2.4, 0)), (131, (0.2, 2.3, 0))]))
img = finish3d(s, parts)

# ---------- photo card with live optical zoom ----------
c.g('Foto_Zoom_5x')
Lph = s.loader('L_photo', 'a04_photo.png')                       # 2160 px crop of Estormiz's P30 Pro night photo (CC0)
Z = '(1+4*%s)' % sm('(time-8)/18')
zoom = clip(s, 'Zoom', 540, 540, Lph, P('(0.5-0.4942*(%s-1))' % Z, '(0.5-0.3819*(%s-1))' % Z), size='(0.25*%s)' % Z)
OUT = sm('(time-55)/8')
CX = '(0.5-0.75*%s)' % OUT
CARD = '(%s*(1-0.3*%s))' % (pop_expr(0, 9), OUT)
img = place(s, img, 'Card', zoom, P(CX, py(760)), CARD, blend=on(0, 64))
c.g('Bingkai_Foto')
img = s.layer(img, 'Frame', 'a04_frame.png', center=P(CX, py(760)), size=CARD, blend=on(0, 64))
img = badge_counter(s, img, 'Badge_1x_5x', P('(%s+0.27)' % CX, py(470)), 5, 64,
                    'Text(string.format("%%dx", floor(%s+0.5)))' % Z)
img = pop(s, img, 'Chip_Zoom_Optik', 'ChipOptik', 'a04_chip_optik.png', (0.5, py(1170)), 30, 57, size=0.9)

# ---------- bar race 5x vs 2x ----------
BASE = 1230                                                     # bar bottom (px from top)
GH = sm('(time-62)/14')                                         # hero 0 -> 1 (= 5x)
GO = '(0.4*%s)' % sm('(time-103)/12')                           # other 0 -> 0.4 (= 2x)
for nm_, tex, x, G, t0 in [('Bar_HP_Misterius', 'bar_y.png', 0.3, GH, 60), ('Bar_HP_Lain', 'bar_g.png', 0.7, GO, 66)]:
    c.g(nm_)
    Lb = s.loader('L_' + nm_, tex)
    b = clip(s, nm_, 150, 560, Lb, P('0.5', '(-0.625+%s)' % G))     # 700 px bar slides up inside a 560 px window
    img = place(s, img, nm_, b, (x, py(BASE - 280)), blend=on(t0))
c.g('Garis_Dasar')
base = bg(c, 'BaseLine', 760, 10, color=(1, 1, 1))
img = place(s, img, 'BaseLine', base, (0.5, py(BASE + 5)), '(%s)' % sm('(time-58)/6'), blend=on(58))
img = pop(s, img, 'Label_HP_Misterius', 'LblHero', 'a04_lbl_hero.png', (0.3, py(420)), 60, None, size=0.75)
img = pop(s, img, 'Label_HP_Lain', 'LblOther', 'a04_lbl_other.png', (0.7, py(420)), 67, None, size=0.75)
img = pop(s, img, 'Angka_5x', 'Num5', 'a04_5x.png', P('0.3', '(%s+%s*560/1920+0.05)' % (py(BASE), GH)), 70, None, size=0.6)
img = pop(s, img, 'Angka_2x', 'Num2', 'a04_2x.png', P('0.7', '(%s+%s*560/1920+0.05)' % (py(BASE), GO)), 110, None, size=0.6)

img = caps(s, img, 4, [(3, 30), (30, 57), (57, 103), (103, 131)])
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    save_scene(s, 4)
