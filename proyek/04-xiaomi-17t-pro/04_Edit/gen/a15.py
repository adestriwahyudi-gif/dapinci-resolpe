# a15.py - adegan 15 (VO 51.37-56.32 s, global 1535-1695): "Colokannya masih USB 2.0, jadi mindahin video besar ke laptop lebih lama."
#  close-up of the USB-C port (f6), red chip "USB 2.0" (f34); f80 phone -> laptop: a video file crawls along, progress bar
#  barely moves; f136 chip "LEBIH LAMA". Words: Colokannya 6, masih 24, USB 34, 2.0 48, jadi 78, mindahin 85, video 96, besar 109, ke 119, laptop 126, lebih 136, lama 145
from xs import *

N = 161
s = Scene(N); c = s.c
parts = stage(s, wall='wall_red.png')
parts.append(cam(s, [(0, (0, 2.3, 8.8)), (161, (-0.3, 2.1, 7.8))], [(0, (0, 2.4, 0)), (161, (-0.2, 2.3, 0))]))
img = finish3d(s, parts)
OUT1 = '(1-%s)' % sm('(time-74)/8')
c.g('Port_USB_C')
img = s.layer(img, 'Port', 'a15_port.png', center=(0.5, py(640)), size='(0.95*(1.25-0.25*%s))' % sm('(time-6)/14'),
              blend='(%s*%s*%s)' % (on(6), cl('(time-6)/4'), OUT1))
c.g('Chip_USB_2')
img = s.layer(img, 'Usb2', 'a15_usb2.png', center=P('(0.5+%s)' % shake(48, 0.01, 8), num(py(980))), size='(1.0*%s*%s)' % (pop_expr(34, 9), OUT1), blend=on(34, 82))
img = pop(s, img, 'Ikon_HP', 'Phone', 'a15_phone.png', (0.2, py(800)), 80, None, size=0.85)
img = pop(s, img, 'Ikon_Laptop', 'Laptop', 'a15_laptop.png', (0.77, py(790)), 84, None, size=0.85)
c.g('File_Video')
FX = '(0.25+0.45*%s)' % cl('(time-90)/220')
img = s.layer(img, 'File', 'a15_file.png', center=P(FX, '(%s+0.006*sin(time*0.25))' % num(py(800))), size='(0.75*%s)' % pop_expr(90, 8), blend=on(90))
c.g('Progress_Transfer')
F = '(0.33*%s)' % cl('(time-92)/69')
img = s.layer(img, 'Well', 'meter_well.png', center=(0.5, py(1080)), size='(1.5*%s)' % pop_expr(88, 8), blend=on(88))
fill = clip(s, 'Prog', 440, 60, s.loader('L_prog', 'meter_v.png'), P('(-0.5+%s)' % F, '0.5'))
img = place(s, img, 'Prog', fill, (0.5, py(1080)), '(1.5*%s)' % pop_expr(88, 8), blend=on(88))
img = live(s, img, 'Persen_Transfer', 'Pct', (0.5, py(1160)), 0.042, 'Text(string.format("Memindahkan video... %%d%%%%", floor(100*%s)))' % F, blend=on(92))
img = pop(s, img, 'Lebih_Lama', 'Lama', 'a15_lama.png', (0.5, py(1255)), 136, None, size=0.85)
img = caps(s, img, 15, [(6, 78), (78, 119), (119, 161)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 15)
