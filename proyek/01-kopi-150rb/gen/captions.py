# captions.py - 2-word captions (white, bold, soft shadow, ~70% height) as one Text+ driven by an expression
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from fgen import *

BEATS = [  # (start_s, end_s, narration)
    (0.2, 4.0, 'Kedai kecil ini memasang kopi seharga seratus lima puluh ribu.'),
    (4.0, 7.0, 'Padahal menu lainnya cuma dua puluhan ribu.'),
    (7.0, 11.0, 'Menu mustahil itu sengaja ditulis paling besar, di papan paling atas.'),
    (11.0, 15.0, 'Bang Jago, pemilik kafe di seberang, langsung tertawa.'),
    (15.0, 19.0, '"Siapa yang mau bayar seratus lima puluh ribu buat segelas kopi?"'),
    (19.0, 23.0, 'Demi menarik pembeli, kafenya pasang promo kopi sepuluh ribu.'),
    (23.0, 26.0, 'Sebulan berlalu.'),
    (26.0, 30.0, 'Kopi seratus lima puluh ribu itu cuma laku tiga gelas.'),
    (30.0, 35.0, 'Bang Jago datang sambil menyeringai: "Menu konyolmu gagal total!"'),
    (35.0, 39.0, 'Bu Rina diam saja, lalu memutar layar kasirnya.'),
    (39.0, 45.0, 'Omzet kedai kecil itu justru dua kali lipat dari kafe sebelah.'),
    (45.0, 51.0, 'Rahasianya ada di kopi dua puluh lima ribu di sebelahnya. Kopi itu terjual lebih dari seribu gelas.'),
    (51.0, 55.0, 'Dalam psikologi bisnis, ini disebut efek jangkar.'),
    (55.0, 60.0, 'Otak kita memakai angka pertama yang kita lihat sebagai patokan.'),
    (60.0, 66.0, 'Tanpa pembanding, kopi dua puluh lima ribu terasa mahal. Setelah melihat seratus lima puluh ribu, harganya terasa murah.'),
    (66.0, 71.0, 'Menu termahal tidak dibuat untuk dijual, tapi untuk membuat menu lain terlihat murah.'),
    (71.0, 75.0, 'Dan Bang Jago baru sadar, jebakan itu sudah bekerja sejak hari pertama.'),
]


def chunks_for(beats, offset_s=0.0, words_per=2, tail=0.25):
    out = []  # (frame, text)
    for (a, b, txt) in beats:
        words = txt.split()
        groups = [' '.join(words[i:i + words_per]) for i in range(0, len(words), words_per)]
        # merge a dangling single short word into previous group
        if len(groups) > 1 and len(groups[-1].split()) == 1 and len(groups[-1]) <= 6:
            groups[-2] = groups[-2] + ' ' + groups[-1]
            groups.pop()
        weights = [max(len(g.replace('"', '')), 4) for g in groups]
        tot = float(sum(weights))
        dur = (b - a) - tail
        t = a
        for g, wgt in zip(groups, weights):
            out.append((int(round((t - offset_s) * FPS)), g))
            t += dur * wgt / tot
        out.append((int(round((b - tail - offset_s) * FPS)), ''))
    # remove empty entries immediately followed by a new chunk within 3 frames
    clean = []
    for i, (f, s) in enumerate(out):
        if s == '' and i + 1 < len(out) and out[i + 1][0] - f <= 3:
            continue
        clean.append((f, s))
    return clean


def build(nframes, beats=BEATS, offset_s=0.0, size=0.058, y=0.30):
    c = Comp(nframes)
    ch = chunks_for(beats, offset_s)
    txt_items = [(f, 'Text(%s)' % lua_str(s)) for f, s in ch]
    t0_items = [(f, num(f)) for f, s in ch]
    txt_e = iif_tree(txt_items, default='Text("")')
    t0_e = iif_tree(t0_items, default='-100')
    size_e = '%s*(1+0.14*exp(-(time-(%s))/2.2))' % (num(size), t0_e)
    t = text(c, 'Caption', '', W, H, (0.5, y), size, 'Poppins', 'Bold', (1, 1, 1), expr=txt_e,
             shadow=(0.0, -0.004, 6, 0.75))
    c.set(t, 'Size', Expr(size_e, size))
    c.output(t)
    return c, ch


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2250
    c, ch = build(n)
    p = c.save('/mnt/project-files/resolve-anim/comps/captions.comp')
    print(p, len(ch), 'chunks')
    for f, s in ch[:20]:
        print(f, repr(s))
