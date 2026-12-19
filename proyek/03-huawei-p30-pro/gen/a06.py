# a06.py - adegan 6 (VO 24.73-28.57 s, 115 frames): "Hasilnya? Foto di tempat gelap bisa kelihatan terang kayak sore hari."
#  l0-24    shutter flash, a photo frame swings in on the stage (dark: what the eye sees at night)
#  l24-78   the dark street photo hangs there, slow push-in
#  l78-92   on "terang" a light sweep runs across: the real P30 Pro night shot (Estormiz, CC0, EXIF HUAWEI VOG-L29)
#  l87-115  warm glow behind the frame ("kayak sore hari")
# Local frame l = global frame - 742.  VO: Hasilnya l4, Foto l27, di l36, tempat l39, gelap l46, bisa l56, kelihatan l64,
# terang l80, kayak l87, sore l94, hari l101, VO ends l108.
from rest import *

N = 115
s = Scene(N); c = s.c
parts = stage(s)

c.g('Foto_Gelap_ke_Terang')
TW, TH = 940, 1240
Ld = s.loader('L_dark', 'a06_dark.png'); Lb = s.loader('L_bright', 'a06_bright.png')
SX = '(-0.05+1.1*%s)' % sm('(time-78)/14')
mk = c.add('RectangleMask', 'SweepMask', {'MaskWidth': TW, 'MaskHeight': TH, 'UseFrameFormatSettings': 0, 'PixelAspect': (1, 1),
                                         'Center': Expr(P('(%s-1)' % SX, '0.5'), (0.5, 0.5)), 'Width': 2.0, 'Height': 4.0, 'SoftEdge': 0.015})
tex = merge(c, 'BrightM', Ld, Lb); c.set(tex, 'EffectMask', Conn(mk, 'Mask'))
tex = merge(c, 'SweepLineM', tex, s.loader('L_sweep', 'a06_sweep.png')); c.set(tex, 'Center', Expr(P(SX, '0.5'), (0.5, 0.5)))
c.set(tex, 'Blend', Expr('(%s*%s)' % (cl('(time-77)/2'), cl('(94-time)/3'))))
FW, FH = 1.3, 1.3 * TH / TW
photo = plane(c, 'PhotoP', FW, FH, img=tex)
c.g('Cahaya_Sore')
warm = plane(c, 'WarmGlow', 4.4, 4.4, pos=(0, 0, -0.2), img=s.loader('L_warm', 'glow_warm.png'))
c.set(warm, 'MtlStdInputs.Diffuse.Opacity', Expr('(0.8*%s)' % sm('(time-84)/14')))
c.g('Foto_Gelap_ke_Terang')
fr = xform3d(c, 'PhotoXf', merge3d(c, 'PhotoGrp', [warm, photo]), pos=(0, 1.15, 0.3))
anim(c, fr, 'Transform3DOp.Rotate.Y', '(75*(1-%s)+4*(1-%s))' % (sm('(time-2)/18'), sm('time/115')))
anim(c, fr, 'Transform3DOp.Translate.X', '(1.6*(1-%s))' % sm('(time-2)/18'))
c.g('Pantulan_Foto')
refl = xform3d(c, 'PhotoRefl', plane(c, 'PhotoReflP', FW, FH, img=tex, opacity=0.12), pos=(0, -4.15, 0.3), scale=(1, -1, 1))
c.set(refl, 'Transform3DOp.Rotate.Y', Expr('PhotoXf.Transform3DOp.Rotate.Y'))
c.set(refl, 'Transform3DOp.Translate.X', Expr('PhotoXf.Transform3DOp.Translate.X'))
parts += [refl, fr]
parts.append(cam(s, [(0, (0, 0.8, 7.6)), (115, (0.1, 0.85, 6.7))], [(0, (0, 0.8, 0.3)), (115, (0.05, 0.85, 0.3))]))
img = finish3d(s, parts)

c.g('Kilat_Shutter')
fl = bg(c, 'Flash', W, H, color=(1, 1, 1))
img = merge(c, 'FlashM', img, fl); c.set(img, 'Blend', Expr('(0.8*%s*%s)' % (on(3), cl('(10-time)/7'))))
img = pop(s, img, 'Kredit_Foto', 'Credit', 'a06_credit.png', (0.5, py(105)), 20, None, size=0.8)

img = caps(s, img, 6, [(4, 27), (27, 56), (56, 87), (87, 115)])
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    save_scene(s, 6)
