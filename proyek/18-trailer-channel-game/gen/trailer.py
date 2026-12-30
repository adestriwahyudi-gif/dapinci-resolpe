# trailer.py: semua komposisi Fusion trailer channel (76 detik) + rencana susun untuk DaVinci Resolve
import sys, json, os, glob, math
sys.path.insert(0, '/tmp/efek')
from fus import *
O = '/tmp/komp/'
for f in glob.glob(O + '*.comp'): os.remove(f)
D = json.load(open('/tmp/bahan2/lacak.json')); INFO = json.load(open('/tmp/klip/info.json'))
EM = .5695                                                                    # lebar 1 em Poppins = EM * Size (bagian lebar layar)
EMAS, MERAH, ES, PUTIH, HIJAU = (1, .80, .36), (.90, .11, .08), (.62, .86, 1), (1, 1, 1), (.55, 1, .72)
for k in ('gw_ragnarok_cerita_2_26_8_2_30_4', 'gw_gow2018_fitur_pc_0_52_7_0_55_6'): INFO[k] = dict(fps={'gw_r': '30000/1001', 'gw_g': '60/1'}[k[:4]], w=1920, h=1080, n=0, path=json.load(open('/tmp/klip/nama.json'))[k])
KOMP = {}
def komp(nama, n, f, skala=1.):
    c = Comp(n, skala=skala); r = f(c); c.simpan(O + nama + '.comp', r); KOMP[nama] = n; return nama + '.comp'
def latar(c, nama, w, a=1.): return c.tambah('Background', nama, **dict(c.umum(), TopLeftRed=w[0], TopLeftGreen=w[1], TopLeftBlue=w[2], TopLeftAlpha=a))
def gabung(c, nama, b, f, mode=None, blend=1., **k):
    d = dict(Background=Dari(b), Foreground=Dari(f), PerformDepthMerge=0); d.update(k)
    if mode: d['ApplyMode'] = Id(mode)
    if blend != 1.: d['Blend'] = blend
    return c.tambah('Merge', nama, **d)
def kotak(c, nama, x, y, w, h, warna, a=1., bulat=0., lembut=.0008, **k):
    m = c.tambah('RectangleMask', nama + '_Bentuk', MaskWidth=c.w, MaskHeight=c.h, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'), Center=(x, y) if not isinstance(x, (Titik2, Ekspresi)) else x, Width=w, Height=h, CornerRadius=bulat, SoftEdge=lembut, **k)
    return c.tambah('Background', nama, **dict(c.umum(), TopLeftRed=warna[0], TopLeftGreen=warna[1], TopLeftBlue=warna[2], TopLeftAlpha=a, EffectMask=Dari(m, 'Mask')))
def label(nama, tx, n):
    """nama teknik kecil di kiri atas, trek sendiri supaya bisa dimatikan"""
    def f(c):
        c.g('Label_Teknik'); T = dict(c.umum(), StyledText=tx, Font='Poppins', Style='Medium', Size=.0265, Center=(.0415, .945), HorizontalLeftCenterRight=-1, HorizontalJustificationNew=3, VerticalJustificationNew=3, Red1=1, Green1=1, Blue1=1,
                 Enabled4=1, ElementShape4=2, Level4=0, ExtendHorizontal4=.42, ExtendVertical4=.26, Round4=.28, Red4=.02, Green4=.02, Blue4=.03, Opacity4=.62)
        t = c.tambah('TextPlus', 'Label_Teks', **T); g = kotak(c, 'Label_Garis', .0341, .9465, .0022, .034, EMAS)
        m = gabung(c, 'Label_Gabung', t, g); s = c.tambah('Shadow', 'Label_Bayangan', Input=Dari(m), ShadowOffset=(.5, .497), Softness=5., Alpha=.75)
        k = c.tambah('BrightnessContrast', 'Label_Pudar', Input=Dari(s), Alpha=1, Gain=Kunci([(0, 0), (6, .92), (n - 7, .92), (n - 1, 0)], 'linear')); c.tampil('Label_Teknik', 'Nama teknik', t, 'StyledText'); c.g(None); return k
    return komp(nama, n, f)
R = []                                                                        # rencana klip
BASIS = 'dasar_transparan.mov'
def klip(adegan, trek, sumber, a, n_src, rec, lama, **k):
    if trek > 1 and k.get('alir') and sumber.endswith('_p.mov'): k['pelan'] = n_src / lama * 100; n_src = lama
    R.append(dict(adegan=adegan, trek=trek, sumber=sumber, a=a, b=a + n_src, rec=rec, lama=lama, **k))
def judulan(adegan, trek, nama, rec, lama, comp, **k): R.append(dict(adegan=adegan, trek=trek, sumber=BASIS, a=0, b=lama, rec=rec, lama=lama, comp=comp, nama=nama, **k))
def teknik(rec, lama, tx, no): judulan('Teknik', 7, tx, rec, lama, label(f'z{len(KOMP):03d}_label', tx, lama), no=no)
SUB = dict(zoom=1.22, tilt=-108)                                               # buang subtitle bawaan trailer
def tumpuk(c, *a):
    k = a[0]
    for i, z in enumerate(a[1:]): k = gabung(c, 'Susun', k, z)
    return k

def c_beku(c): m = media(c); c.g('Freeze'); return beku(c, m)
ANALOG = dict(scanIsEnabled=1, scanAspect=16 / 9, scanHShift=0, scanVShift=0, scanVHold=0, scanOverscan=.90, scanVScale=1.0, buildCurvature=0, buildIsMask=0)   # tanpa pinggir hitam 4:3
def analog(c, nama, m, **k): return c.tambah(FX + 'AnalogDamage', nama, Source=Dari(m), **dict(ANALOG, **k))

# ============ 1. ELDEN RING ============
klip('Adegan 01', 1, 'er_ksatria_menghadap_cahaya', 0, 52, 0, 91, alir=1, grup='ER', comp=komp('c01_sinar', 91, lambda c: (c.g('Sinar_Cahaya'), m := media(c), c.tambah(FX + 'Lightray', 'Sinar', Source=Dari(m), threshold=.68, xyPosition=(.40, .60), length=.55, brightness=.26))[-1]))
def t01(c):
    a = judul(c, 'Baris_1', 'TIDAK ADA', 'naik', .5, .735, .232, (1, .95, .86), mulai=33, jeda=1.2, lama=12, bayang=.4)
    b = judul(c, 'Baris_2', 'YANG MATI', 'naik', .5, .495, .232, (1, .95, .86), mulai=43, jeda=1.2, lama=12, bayang=.4); return tumpuk(c, a, b)
judulan('Adegan 01', 2, 'Judul TIDAK ADA YANG MATI', 0, 91, komp('t01_judul', 91, t01))
klip('Adegan 01', 4, 'S01_ksatria_h.mov', 0, 91, 0, 91, grup='ER', nama='Ksatria (potongan)')
klip('Adegan 01', 6, 'st_bara', 60, 91, 0, 91, mode='Screen', op=75, nama='Bara api', zoom=1.05)
teknik(6, 80, 'Teks di belakang tokoh  +  slow motion', [4, 28])
klip('Adegan 02', 1, 'er_lompat_di_depan_bulan', 0, 59, 91, 59, grup='ER', comp=komp('c02_ramp', 59, lambda c: (m := media(c), c.g('Speed_Ramp'), ramp_asli(c, m, [(0, 0), (9, 15.5), (44, 30), (58, 40)], True))[-1]), **SUB)
teknik(93, 54, 'Speed ramp (kurva di Spline Fusion)', [1, 44])
def c03(c):
    m = media(c); c.g('Power_Window'); e = c.tambah('EllipseMask', 'Jendela', MaskWidth=W, MaskHeight=H, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'), Center=Titik2([(0, (.505, .30)), (29, (.52, .27))], 'linear'), Width=.44, Height=.62, SoftEdge=.13, Invert=1)
    b = c.tambah('Blur', 'Luar_Buram', Input=Dari(m), XBlurSize=5., EffectMask=Dari(e, 'Mask'))
    return c.tambah('BrightnessContrast', 'Luar_Gelap', Input=Dari(b), Gain=.36, Saturation=.7, EffectMask=Dari(e, 'Mask'))
klip('Adegan 03', 1, 'er_rumput', 14, 30, 150, 30, grup='ER', malam=1, zoom=1.12, comp=komp('c03_jendela', 30, c03))
teknik(151, 28, 'Power window: gelapkan sekitar tokoh', [11])
klip('Adegan 04', 1, 'er_tiga', 33, 27, 180, 60, alir=1, grup='ER')
judulan('Adegan 04', 5, 'Judul PISAU HITAM', 180, 60, komp('t04_judul', 60, lambda c: judul(c, 'Pisau_Hitam', 'PISAU HITAM', 'tajam', .5, .16, .165, PUTIH, mulai=20, jeda=1.1, lama=11, cahaya=.8, bayang=.75)))
teknik(182, 56, 'Text+ dan Follower: buram ke tajam', [9, 29])
klip('Adegan 05a', 1, 'er_naga_dan_api', 36, 15, 240, 15, grup='ER', tr=('Zoom In and Out', 6), pusat=(.62, .5))
klip('Adegan 05b', 1, 'er_raksasa_anyaman_api', 88, 15, 255, 15, grup='ER', tr=('Zoom In and Out', 6))
klip('Adegan 05c', 1, 'er_singa_penari', 80, 15, 270, 15, grup='ER', tr=('Zoom In and Out', 6))
teknik(242, 42, 'Transisi zoom tepat di ketukan musik', [33, 6])
def c06(c):
    m = media(c); c.g('Video_Dalam_Huruf'); m = ramp_asli(c, m, [(0, 0), (59, 44)], True)
    v = c.tambah('Transform', 'Video_Zoom', Input=Dari(m), Size=1.22, Center=(.5, .5 - .10))
    # titik tuju: batang huruf I di RING
    dx, dy = PUSAT_I[0], PUSAT_I[1]
    t = c.tambah('TextPlus', 'Huruf', **dict(c.umum(), StyledText='ELDEN RING', Font='Poppins', Style='Black', Size=Kunci([(0, .205), (30, .222), (44, .55), (59, 13.)], 'masuk'), Center=Ekspresi('Point(0.5-(%.5f)*Size*math.max(0,math.min(1,(time-30)/10)), 0.5-(%.5f)*Size*math.max(0,math.min(1,(time-30)/10)))' % (dx * EM, dy * EM * 16 / 9)), HorizontalJustificationNew=3, VerticalJustificationNew=3))
    b = latar(c, 'Latar_Gelap', (.018, .014, .012)); k = c.tambah('BitmapMask', 'Topeng_Huruf', Image=Dari(t), Channel=Id('Alpha'))
    c.tampil('Video_Dalam_Huruf', 'Teks', t, 'StyledText'); return gabung(c, 'Isi_Huruf', b, v, EffectMask=Dari(k, 'Mask'))
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
_f = TTFont('/tmp/pc/Trailer Channel/gen/font/Poppins_Black.ttf'); _c, _h, _g = _f.getBestCmap(), _f['hmtx'], _f.getGlyphSet()
lebar_em = lambda t: sum(_h[_c[ord(x)]][0] for x in t) / 1000
def batas(x): p = BoundsPen(_g); _g[_c[ord(x)]].draw(p); return [v / 1000 for v in p.bounds]
_t = 'ELDEN RING'; _i = _t.index('I'); _b = batas('I'); PUSAT_I = (lebar_em(_t[:_i]) + (_b[0] + _b[2]) / 2 - lebar_em(_t) / 2, .0306); print('titik I', PUSAT_I, 'lebar judul', lebar_em(_t) * EM * .205)
klip('Adegan 06', 1, 'er_berkuda_di_bawah_pohon_emas', 1, 60, 285, 60, grup='ER', comp=komp('c06_huruf', 60, c06))
teknik(287, 46, 'Video di dalam huruf, lalu masuk lewat huruf I', [18])
def c07(c):
    m = media(c); P = [(t, D['kamu'][t][0] / W, 1 - D['kamu'][t][1] / H) for t in range(0, 60, 5)] + [(59, D['kamu'][59][0] / W, 1 - D['kamu'][59][1] / H)]
    a = judul(c, 'Kamu', 'KAMU', 'letup', .7, .5, .07, EMAS, mulai=14, jeda=1.4, bayang=.6)
    for i, z in enumerate(c.alat):
        if z[0] == 'Kamu_Teks': z[2]['Center'] = Titik2([(t, (x, y + .175)) for t, x, y in P], 'linear')
    c.g('Kamu'); g = kotak(c, 'Kamu_Garis', Titik2([(t, (x, y + .105)) for t, x, y in P], 'linear'), 0, .0016, Kunci([(12, 0.), (18, .062)], 'out'), EMAS)
    k = gabung(c, 'Tempel_Garis', m, g); k = gabung(c, 'Tempel_Teks', k, a); c.g(None); c.g('Kamera_Ikut')
    k = c.tambah('Transform', 'Kamera_Ikut_Zoom', Input=Dari(k), Pivot=Titik2([(t, (x, y + .06)) for t, x, y in P], 'linear'), Size=Kunci([(0, 1.12), (59, 1.95)], 'halus'), MotionBlur=0); return k
klip('Adegan 07', 1, 'er_berkuda_di_dunia_luas', 0, 60, 345, 60, grup='ER', comp=komp('c07_tempel', 60, c07))
teknik(347, 56, 'Teks menempel ke objek bergerak', [39])
klip('Adegan 08', 1, 'er_memanggil_kuda', 37, 28, 405, 60, alir=1, grup='ER', **SUB)
def c08(c):
    m = media(c); c.g('Pasukan_Kembar'); k = latar(c, 'Kosong', (0, 0, 0), 0)
    for i, (dx, dy, s, a, g) in enumerate([(-.335, .055, .74, 26, .55), (.365, .055, .74, 22, .55), (-.20, .03, .86, 16, .75), (.215, .03, .86, 12, .75)]):
        z = c.tambah('Transform', f'Kembar_{i + 1}', Input=Dari(m), Center=(.5 + dx, .5 + dy), Pivot=(.42, .2), Size=Kunci([(a, s * .8), (a + 6, s)], 'back'))
        z = c.tambah('BrightnessContrast', f'Kembar_{i + 1}_Gelap', Input=Dari(z), Gain=g, Alpha=0); k = gabung(c, f'Kembar_{i + 1}_Tempel', k, z, Blend=Kunci([(a, 0), (a + 4, 1)], 'linear'))
    return gabung(c, 'Asli_Di_Depan', k, m)
klip('Adegan 08', 4, 'S08_ksatria_h.mov', 0, 60, 405, 60, grup='ER', nama='Ksatria kembar', comp=komp('c08_kembar', 60, c08), **SUB)
def t08(c):
    c.g('Penghitung'); T = dict(c.umum(), Font='Poppins', Style='Black', HorizontalJustificationNew=3, VerticalJustificationNew=3, Red1=1, Green1=1, Blue1=1)
    x = Ekspresi(':local v=math.floor(9000000000*math.min(1,(time+1)/34)^3); local s=string.reverse(string.gsub(string.reverse(string.format("%.0f",v)),"(%d%d%d)","%1.")); s=string.gsub(s,"^%.",""); return Text(s)')
    t = c.tambah('TextPlus', 'Angka', **dict(T, StyledText=x, Size=.142, Center=(.5, .845))); s = c.tambah('Shadow', 'Angka_Bayangan', Input=Dari(t), ShadowOffset=(.5, .49), Softness=16., Alpha=.75); c.g(None)
    a = judul(c, 'Kali', 'KALI', 'besar', .5, .16, .17, EMAS, mulai=36, jeda=1.2, lama=8, bayang=.7); return tumpuk(c, s, a)
judulan('Adegan 08', 5, 'Angka 9 miliar', 405, 60, komp('t08_angka', 60, t08))
teknik(407, 56, 'Efek kloning  +  angka berjalan (ekspresi)', [20, 4])
klip('Adegan 09a', 1, 'er_lompat_dan_terbang', 1, 22, 465, 45, alir=1, grup='ER', **SUB)
klip('Adegan 09b', 1, 'er_lompat_dan_terbang', 23, 36, 510, 36, grup='ER', comp=komp('c09_beku', 36, c_beku), **SUB)
judulan('Adegan 09b', 5, 'Judul SUKARELA', 510, 36, komp('t09_judul', 36, lambda c: judul(c, 'Sukarela', 'SUKARELA', 'pantul', .5, .20, .175, PUTIH, mulai=0, jeda=1.3, lama=13, bayang=.75)))
teknik(467, 76, 'Slow motion lalu freeze frame, teks memantul', [27, 29, 30])
klip('Adegan 10', 1, 'er_lompat_dan_terbang', 23, 54, 546, 54, grup='ER', bw=1, comp=komp('c10_beku', 54, c_beku), zoom=1.6, pan=-88, tilt=-324)
def t10(c):
    c.g('Stempel_Lunas'); a = 26
    t = c.tambah('TextPlus', 'Lunas_Teks', **dict(c.umum(), StyledText='LUNAS', Font='Poppins', Style='Black', Size=.225, Center=(.5, .5), HorizontalJustificationNew=3, VerticalJustificationNew=3, Red1=MERAH[0], Green1=MERAH[1], Blue1=MERAH[2]))
    m = c.tambah('RectangleMask', 'Lunas_Bingkai_Bentuk', MaskWidth=W, MaskHeight=H, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'), Center=(.5, .508), Width=.545, Height=.335, CornerRadius=.12, BorderWidth=.0125, Solid=0, SoftEdge=.0006)
    b = c.tambah('Background', 'Lunas_Bingkai', **dict(c.umum(), TopLeftRed=MERAH[0], TopLeftGreen=MERAH[1], TopLeftBlue=MERAH[2], TopLeftAlpha=1, EffectMask=Dari(m, 'Mask')))
    k = gabung(c, 'Lunas_Gabung', t, b)
    n = c.tambah('FastNoise', 'Tinta_Aus', **dict(c.umum(), Detail=6., Contrast=2.2, Brightness=.70, XScale=22., SeetheRate=0.))
    r = c.tambah('BitmapMask', 'Tinta_Topeng', Image=Dari(n), Channel=Id('Luminance')); z = c.tambah('Background', 'Lunas_Kosong', **dict(c.umum(), TopLeftAlpha=0))
    k = gabung(c, 'Lunas_Tinta', z, k, EffectMask=Dari(r, 'Mask'))
    k = c.tambah('Transform', 'Lunas_Hantam', Input=Dari(k), Angle=11., Center=(.5, .37), Size=Kunci([(a, 3.4), (a + 3, .96), (a + 6, 1.)], 'linear'), MotionBlur=1, Quality=6, ShutterAngle=180.)
    k = c.tambah('BrightnessContrast', 'Lunas_Muncul', Input=Dari(k), Alpha=1, Gain=Kunci([(a - 1, 0), (a, 0), (a + 2, 1)], 'linear')); c.tampil('Stempel_Lunas', 'Teks', t, 'StyledText'); c.g(None); return k
judulan('Adegan 10', 5, 'Stempel LUNAS', 546, 54, komp('t10_stempel', 54, t10))
teknik(548, 50, 'Hening, lalu satu hantaman (stempel)', [33])

# ============ 2. GOD OF WAR ============
def c11(c):
    m = media(c); c.g('Latar_Kartu'); m = beku(c, m); b = c.tambah('Blur', 'Latar_Buram', Input=Dari(m), XBlurSize=26.); g = c.tambah('BrightnessContrast', 'Latar_Redup', Input=Dari(b), Gain=.42, Saturation=.18); return c.tambah('Transform', 'Latar_Zoom', Input=Dari(g), Size=Kunci([(0, 1.18), (44, 1.10)], 'linear'))
klip('Adegan 11', 1, 'gw_gow2018_pc_1_18_8_1_21_4', 60, 90, 600, 45, grup='GOW', comp=komp('c11_latar', 45, c11, 2))
judulan('Adegan 11', 2, 'Nama KRATOS', 600, 45, komp('t11_nama', 45, lambda c: judul(c, 'Nama', 'KRATOS', 'besar', .5, .735, .40, MERAH, mulai=1, jeda=.9, lama=8, bayang=.4, zoom=1.05)))
def c11b(c):
    m = media(c); c.g('Garis_Tepi'); e = c.tambah('ErodeDilate', 'Lebarkan', Input=Dari(m), XAmount=.0032, ProcessRed=0, ProcessGreen=0, ProcessBlue=0); k = c.tambah('BitmapMask', 'Siluet', Image=Dari(e), Channel=Id('Alpha'), Low=.35, High=.75)
    b = c.tambah('Background', 'Garis_Putih', **dict(c.umum(), TopLeftRed=1, TopLeftGreen=1, TopLeftBlue=1, TopLeftAlpha=1, EffectMask=Dari(k, 'Mask'))); g = gabung(c, 'Tokoh_Bergaris', b, m)
    return c.tambah('Transform', 'Tokoh_Masuk', Input=Dari(g), Center=Titik2([(0, (.60, .5)), (7, (.5, .5)), (44, (.494, .5))], 'out'), Size=Kunci([(0, 1.0), (44, 1.045)], 'linear'), Pivot=(.5, .3))
klip('Adegan 11', 4, 'S11_kratos_h2.mov', 0, 45, 600, 45, grup='GOW', nama='Kratos (relight)', comp=komp('c11_tokoh', 45, c11b))
def t11(c):
    a = 10; c.g('Keterangan'); g = kotak(c, 'Papan', Titik2([(a, (.60, .145)), (a + 8, (.70, .145))], 'out'), 0, Kunci([(a, 0.), (a + 8, .30)], 'out'), .085, (.04, .04, .05), .92); r = kotak(c, 'Papan_Garis', .5495, .145, .0035, Kunci([(a - 3, 0.), (a + 2, .085)], 'out'), MERAH); k = gabung(c, 'Papan_Gabung', g, r); c.g(None)
    t = judul(c, 'Peran', 'DEWA PERANG', 'naik', .703, .143, .058, PUTIH, gaya='Bold', mulai=a + 4, jeda=.6, lama=8, bayang=0); return tumpuk(c, k, t)
judulan('Adegan 11', 5, 'Keterangan DEWA PERANG', 600, 45, komp('t11_peran', 45, t11))
teknik(602, 41, 'Kartu tokoh: freeze frame  +  Relight', [27, 36])
def bersih(c, m):
    n = c.tambah(FX + 'NoiseReduction', 'Kurangi_Noise', Source=Dari(m), neighbourhoodWidth=Id('NeighbourhoodWidth5'), temporalLumaThresh=26, temporalChromaThresh=30, spatialChromaThresh=60, spatialLumaThresh=34)
    b = c.tambah('Blur', 'Haluskan_Kotak', Input=Dari(n), XBlurSize=3.4); u = c.tambah('UnsharpMask', 'Pertajam', Input=Dari(b), XSize=6., Gain=2.1); return c.tambah('BrightnessContrast', 'Kontras', Input=Dari(u), Contrast=.22, Saturation=1.22)
def c12(c):
    m = media(c); c.g('Bersihkan_Gambar'); a, z = 5, 27; w = bersih(c, m); c.g(None); c.g('Sapu_Sebelum_Sesudah')
    x = Kunci([(a, 0.), (z, 1.)], 'halus'); k = c.tambah('RectangleMask', 'Sapu', MaskWidth=W, MaskHeight=H, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'), Center=Ekspresi('Point(Width/2, 0.5)'), Width=x, Height=1.2, SoftEdge=0.)
    g = gabung(c, 'Sebelum_Sesudah', m, w, EffectMask=Dari(k, 'Mask')); l = kotak(c, 'Garis_Sapu', Ekspresi('Point(Sapu.Width, 0.5)'), 0, .0028, 1.1, PUTIH)
    U = dict(c.umum(), Font='Poppins', Style='Bold', Size=.036, HorizontalJustificationNew=3, VerticalJustificationNew=3)
    p = c.tambah('TextPlus', 'Tulisan_Sesudah', **dict(U, StyledText='SESUDAH', Center=Ekspresi('Point(Sapu.Width-0.012, 0.09)'), HorizontalLeftCenterRight=1)); q_ = c.tambah('TextPlus', 'Tulisan_Sebelum', **dict(U, StyledText='SEBELUM', Center=Ekspresi('Point(Sapu.Width+0.012, 0.09)'), HorizontalLeftCenterRight=-1))
    l = gabung(c, 'Tulisan_1', l, p); l = gabung(c, 'Tulisan_2', l, q_); l = c.tambah('Shadow', 'Tulisan_Bayangan', Input=Dari(l), ShadowOffset=(.5, .497), Softness=6., Alpha=.7)
    return gabung(c, 'Garis_Tempel', g, l, Blend=Kunci([(a - 1, 0), (a, 1), (z, 1), (z + 1, 0)], 'linear'))
klip('Adegan 12a', 1, 'gow1_lama_1080.mp4', 0, 35, 645, 35, grup='GOW', comp=komp('c12a_sapu', 35, c12))
klip('Adegan 12b', 1, 'gow1_lama_1080.mp4', 35, 25, 680, 25, grup='GOW', comp=komp('c12b_bersih', 25, lambda c: (m := media(c), c.g('Bersihkan_Gambar'), bersih(c, m))[-1]))
teknik(647, 56, 'Noise reduction: sebelum dan sesudah', [32])
klip('Adegan 13', 1, 'gw_ascension_iklan_1_32_4_1_34_5', 0, 62, 705, 75, alir=1, grup='GOW')
def c13(c):
    m = media(c); c.g('Ganti_Langit'); k = c.tambah('RectangleMask', 'Batas_Cakrawala', MaskWidth=W, MaskHeight=H, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'), Center=(.5, .87), Width=1.6, Height=.66, SoftEdge=.075); b = latar(c, 'Kosong', (0, 0, 0), 0); return gabung(c, 'Langit_Baru', b, m, EffectMask=Dari(k, 'Mask'))
klip('Adegan 13', 2, 'langit_badai.mov', 0, 75, 705, 75, grup='GOW', nama='Langit badai baru', comp=komp('c13_langit', 75, c13))
klip('Adegan 13', 4, 'S13_kratos_p.mov', 0, 62, 705, 75, alir=1, grup='GOW', nama='Kratos (potongan)')
teknik(707, 71, 'Ganti langit: badai baru di belakang Kratos', [34])
klip('Adegan 14a', 1, 'gw_gow3_0_54_2_0_56_6', 12, 32, 780, 40, grup='GOW')
klip('Adegan 14b', 1, 'gw_gow2018_pgw_0_44_0_0_49_0', 0, 20, 820, 20, grup='GOW', tr=('Drop Warp', 10, 'right'))
judulan('Adegan 14', 5, 'Judul IKUT KENA', 780, 60, komp('t14_judul', 60, lambda c: judul(c, 'Ikut_Kena', 'IKUT KENA', 'sebar', .5, .17, .19, PUTIH, mulai=25, jeda=.8, lama=11, bayang=.75)))
teknik(782, 56, 'Transisi gelombang (Drop Warp)', [20])
jejak = lambda nama, n: komp(nama, n, lambda c: (m := media(c), c.g('Jejak_Gerakan'), c.tambah(FX + 'MotionTrails', 'Jejak', Source=Dari(m), trailLength=6, dropoff=.36))[-1])
klip('Adegan 15a', 1, 'gw_ragnarok_cerita_2_38_3_2_42_2', 0, 30, 840, 15, laju=200, grup='GOW', comp=jejak('c15a_jejak', 15))
klip('Adegan 15b', 1, 'gw_ragnarok_cerita_2_38_3_2_42_2', 30, 12, 855, 30, alir=1, grup='GOW')
klip('Adegan 15c', 1, 'gw_ragnarok_cerita_2_38_3_2_42_2', 42, 30, 885, 15, laju=200, grup='GOW', comp=jejak('c15c_jejak', 15))
klip('Adegan 15d', 1, 'gw_gow2018_pgw_0_31_0_0_36_0', 82, 30, 900, 30, grup='GOW', terang=1.45, stabil=1)
klip('Adegan 15e', 1, 'gw_ragnarok_cerita_2_38_3_2_42_2', 86, 30, 930, 30, grup='GOW')
teknik(842, 56, 'Cepat, pelan, cepat  +  jejak gerakan', [1, 20])
teknik(901, 28, 'Stabilkan gambar yang goyang', [10])
klip('Adegan 16', 1, 'gw_gow2018_pc_0_32_0_0_34_3', 72, 64, 960, 67, alir=1, grup='GOW')
judulan('Adegan 16', 2, 'Judul GOD OF WAR', 960, 67, komp('t16_judul', 67, lambda c: judul(c, 'God_of_War', 'GOD OF WAR', 'sebar', .5, .66, .238, PUTIH, mulai=5, jeda=.9, lama=16, bayang=.35)))
klip('Adegan 16', 4, 'S16_ayah_anak_p.mov', 0, 32, 960, 67, alir=1, grup='GOW', nama='Ayah dan anak (potongan)')
teknik(962, 63, 'Teks di belakang dua tokoh (masking)', [4])
klip('Adegan 17', 1, 'gw_gow3_1_23_4_1_26_2', 6, 60, 1027, 75, grup='GOW', terang=1.14)
def t17(c):
    a = 48; c.g('Neon_Marah'); U = dict(c.umum(), StyledText='MARAH', Font='Poppins', Style='Bold', Size=.20, Center=(.5, .175), HorizontalJustificationNew=3, VerticalJustificationNew=3)
    mati = c.tambah('TextPlus', 'Lampu_Mati', **dict(U, Red1=.10, Green1=.02, Blue1=.02)); nyala = c.tambah('TextPlus', 'Lampu_Nyala', **dict(U, Red1=1, Green1=.20, Blue1=.13))
    inti = c.tambah('TextPlus', 'Inti_Terang', **dict(U, Red1=1, Green1=.72, Blue1=.60, Softness1=1, SoftnessX1=1.2, SoftnessY1=1.2)); inti = c.tambah('ErodeDilate', 'Inti_Tipis', Input=Dari(inti), XAmount=-.0022)
    k = gabung(c, 'Neon_Isi', nyala, inti); g = c.tambah('SoftGlow', 'Cahaya_1', Input=Dari(k), Threshold=0., Gain=1.1, XGlowSize=34.); g = c.tambah('SoftGlow', 'Cahaya_2', Input=Dari(g), Threshold=0., Gain=.7, XGlowSize=150.)
    kd = Kunci([(a, 0), (a + 1, 1), (a + 3, 1), (a + 4, .08), (a + 6, .08), (a + 7, 1), (a + 9, 1), (a + 10, .3), (a + 11, 1), (74, 1)], 'linear'); z = gabung(c, 'Saklar', mati, g, Blend=kd)
    k = c.tambah('BrightnessContrast', 'Neon_Muncul', Input=Dari(z), Alpha=1, Gain=Kunci([(0, 0), (a - 5, 0), (a - 1, 1)], 'linear')); c.tampil('Neon_Marah', 'Teks', nyala, 'StyledText'); c.g(None); return k
judulan('Adegan 17', 5, 'Neon MARAH', 1027, 75, komp('t17_neon', 75, t17))
teknik(1029, 71, 'Teks neon yang berkedip', [12])
klip('Adegan 18', 1, 'gw_gow2018_pc_2_13_0_2_16_4', 0, 102, 1102, 68, alir=1, grup='GOW', dz=1)
def t18(c):
    a = judul(c, 'Ayah', 'AYAH', 'naik', .105, .80, .082, (.05, .10, .17), mulai=22, jeda=1.5, lama=12, bayang=0); b = judul(c, 'Anak', 'ANAK', 'naik', .70, .74, .062, (.05, .10, .17), mulai=43, jeda=1.5, lama=12, bayang=0); return tumpuk(c, a, b)
judulan('Adegan 18', 5, 'AYAH dan ANAK', 1102, 68, komp('t18_label', 68, t18))
teknik(1104, 64, 'Dynamic Zoom pelan  +  slow motion', [8, 28])

# ============ 3. RESIDENT EVIL ============
import numpy as np, cv2
klip('Adegan 20', 1, 'st_malam', 100, 65, 1212, 78, grup='STOK', zoom=1.08)
def c19(c):
    m = media(c); c.g('Zoom_Mata'); T = list(range(0, 60, 4)) + [59]; mt = lambda t, j: float(np.interp(t * 1.2, range(75), [v[j] for v in D['mata']])); P = {t: ((mt(t, 0) - 22) / W, 1 - (mt(t, 1) - 12) / H) for t in T}; mu, ak = 24, 59
    u = lambda t: max(0., min(1., (t - mu) / (ak - mu))); s = lambda t: 1.0 + .05 * min(1, t / mu) if t <= mu else 1.05 * math.exp(math.log(46) * u(t) ** 1.55); ke = lambda t: 1 - (1 - min(1, u(t) * 2.1)) ** 2
    Z = [t for t in range(0, 60, 3)] + [59]; pt = lambda t: (sum(P[q][0] for q in sorted(P, key=lambda q: abs(q - t))[:2]) / 2, sum(P[q][1] for q in sorted(P, key=lambda q: abs(q - t))[:2]) / 2)
    z = c.tambah('Transform', 'Kamera_Ke_Mata', Input=Dari(m), Pivot=Titik2([(t, P[t]) for t in T], 'linear'), Center=Titik2([(t, (.5 + (.5 - pt(t)[0]) * ke(t), .5 + (.5 - pt(t)[1]) * ke(t))) for t in Z], 'linear'), Size=Kunci([(t, s(t)) for t in Z], 'lancar'), Edges=3)
    e = c.tambah('EllipseMask', 'Lubang_Pupil', MaskWidth=W, MaskHeight=H, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'), Center=(.5, .5), Width=Kunci([(40, 0.)] + [(t, .030 * s(t)) for t in range(43, 60, 2)], 'lancar'), Height=Kunci([(40, 0.)] + [(t, .030 * s(t)) for t in range(43, 60, 2)], 'lancar'), SoftEdge=Kunci([(40, .004), (59, .11)], 'linear'), Invert=1)
    b = latar(c, 'Kosong', (0, 0, 0), 0); return gabung(c, 'Lubang', b, z, EffectMask=Dari(e, 'Mask'))
klip('Adegan 19', 2, 'st_mata', 85, 60, 1170, 60, grup='STOK', comp=komp('c19_mata', 60, c19))
def t19(c):
    t = judul(c, 'Menangis', 'menangis?', 'diam', .5, .135, .125, PUTIH, font='Segoe Script', gaya='Bold', mulai=0, bayang=.8); c.g('Tulisan_Tangan')
    m = c.tambah('RectangleMask', 'Pena', MaskWidth=W, MaskHeight=H, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'), Center=Ekspresi('Point(0.24+Width/2, 0.15)'), Width=Kunci([(0, 0.), (20, .56)], 'linear'), Height=.5, SoftEdge=.012); b = latar(c, 'Kosong', (0, 0, 0), 0)
    k = gabung(c, 'Ditulis', b, t, EffectMask=Dari(m, 'Mask')); k = c.tambah('BrightnessContrast', 'Pudar', Input=Dari(k), Alpha=1, Gain=Kunci([(28, 1), (35, 0)], 'linear')); c.g(None); return k
judulan('Adegan 19', 5, 'Tulisan menangis?', 1170, 42, komp('t19_tulis', 42, t19))
teknik(1172, 56, 'Tulisan tangan, lalu zoom masuk ke mata', [12, 35])
def t20(c):
    c.g('Bayangan_Bawah'); d = kotak(c, 'Gelap_Bawah', .22, .16, .95, .60, (0, 0, 0), .62, 0., .30); c.g(None); c.g('Garis_Tempat'); g = kotak(c, 'Garis', Ekspresi('Point(0.0745+Width/2, 0.222)'), 0, Kunci([(20, 0.), (32, .33)], 'out'), .0035, MERAH); c.g(None)
    a = judul(c, 'Tempat', 'KANTOR CAPCOM', 'celah', .075, .275, .072, PUTIH, gaya='Bold', rata=-1, mulai=24, jeda=.6, lama=10, bayang=.7); b = judul(c, 'Kota', 'OSAKA, JEPANG', 'celah', .075, .17, .046, (.82, .86, .9), gaya='Medium', rata=-1, mulai=32, jeda=.5, lama=10, bayang=.7)
    i = c.tambah('TextPlus', 'Ilustrasi', **dict(c.umum(), StyledText='gambar ilustrasi', Font='Poppins', Style='Medium', Size=.024, Center=(.96, .06), HorizontalLeftCenterRight=1, HorizontalJustificationNew=3, VerticalJustificationNew=3, Opacity1=.7)); return tumpuk(c, d, i, g, a, b)
judulan('Adegan 20', 5, 'Nama tempat', 1212, 78, komp('t20_tempat', 78, t20))
teknik(1236, 52, 'Teks muncul dari garis (text reveal)', [26])
klip('Adegan 21', 1, 're_requiem_trailer_3_2_04_2_09', 96, 120, 1290, 60, grup='RE', terang=1.55)
def lekat(nama, dasar, kunci_t, frame_src, teks_baris, ukuran, warna, tampil_mulai, blend=1., tekstur=False):
    """teks di bidang yang dilacak: Text+ lalu CornerPositioner berkunci (sama seperti Corner Pin di Planar Tracker)"""
    Q0 = np.float32(D[nama][0]); K = {}
    for t in kunci_t:
        x = frame_src(t); i = min(int(x), len(D[nama]) - 2); k = x - i; A = np.float32(D[nama][i]) * (1 - k) + np.float32(D[nama][i + 1]) * k
        Hm = cv2.getPerspectiveTransform(Q0, A); K[t] = cv2.perspectiveTransform(np.float32([dasar]), Hm)[0] / (W, H)
    def f(c):
        c.g('Teks_Menempel'); T = dict(c.umum(), Font='Poppins', Style='Black', HorizontalJustificationNew=3, VerticalJustificationNew=3, Red1=warna[0], Green1=warna[1], Blue1=warna[2]); k = None
        for i, (tx, y, u, m0) in enumerate(teks_baris):
            fo = c.tambah('StyledTextFollower', f'Baris_{i + 1}_Follower', Order=0, DelayType=1, Delay=1.2, Text=tx, Opacity1=Kunci([(m0, 0), (m0 + 6, 1)], 'halus')); t = c.tambah('TextPlus', f'Baris_{i + 1}', **dict(T, StyledText=Dari(fo, 'StyledText'), Size=u, Center=(.5, y))); c.tampil('Teks_Menempel', f'Teks {i + 1}', fo, 'Text'); k = t if k is None else gabung(c, f'Baris_Gabung_{i}', k, t)
        if tekstur:
            n = c.tambah('FastNoise', 'Cat_Aus', **dict(c.umum(), Detail=5., Contrast=2.2, Brightness=.52, XScale=14., SeetheRate=0.)); r = c.tambah('BitmapMask', 'Cat_Topeng', Image=Dari(n), Channel=Id('Luminance')); z = latar(c, 'Kosong', (0, 0, 0), 0); k = gabung(c, 'Cat', z, k, EffectMask=Dari(r, 'Mask'))
        P = lambda j: Titik2([(t, (float(K[t][j][0]), 1 - float(K[t][j][1]))) for t in kunci_t], 'linear')
        k = c.tambah('CornerPositioner', 'Tempel_Ke_Bidang', Input=Dari(k), MappingType=1, TopLeft=P(0), TopRight=P(1), BottomRight=P(2), BottomLeft=P(3)); c.g(None); return k
    return f
TK = list(range(0, 60, 4)) + [59]
judulan('Adegan 21', 2, 'Teks di lantai', 1290, 60, komp('t21_lantai', 60, lekat('lantai', [(736, 700), (1194, 700), (1615, 1060), (315, 1060)], TK, lambda t: float(t), [('LANGKAH', .80, .185, 11), ('KAKI', .40, .285, 25)], None, (.92, .97, 1), 11, tekstur=True)), mode='Screen', op=88)
teknik(1292, 56, 'Teks di lantai, ikut gerak kamera (planar)', [2, 14])
def c22(c):
    m = media(c); c.g('Fokus_Pindah'); d = c.tambah('DepthMap', 'Peta_Kedalaman', Input=Dari(m), Mode=Id('Faster'), DepthMapPreview=1); k = c.tambah('BitmapMask', 'Bagian_Jauh', Image=Dari(d), Channel=Id('Luminance'), Invert=1, Low=.30, High=.95)
    b = c.tambah('Blur', 'Jauh_Buram', Input=Dari(m), XBlurSize=Kunci([(0, 24.), (9, 24.), (27, 0.)], 'halus'), EffectMask=Dari(k, 'Mask')); f = latar(c, 'Warna_Kabut', (.30, .37, .36)); return gabung(c, 'Kabut_Jauh', b, f, 'Screen', EffectMask=Dari(k, 'Mask'), Blend=Kunci([(0, .5), (12, .5), (34, .18)], 'halus'))
klip('Adegan 22', 1, 're_veronica_trailer_2_0_06_0_10', 44, 132, 1350, 66, grup='RE', comp=komp('c22_fokus', 66, c22, 2), terang=1.25, **SUB)
judulan('Adegan 22', 5, 'Judul DI ATAS', 1350, 66, komp('t22_judul', 66, lambda c: judul(c, 'Di_Atas', 'DI ATAS', 'fokus', .5, .74, .19, (.94, 1, .97), mulai=21, jeda=2, lama=14, cahaya=.6, bayang=.5)))
teknik(1352, 62, 'Depth Map: fokus pindah ke bagian jauh', [19])
klip('Adegan 23', 1, 'st_kantor', 20, 70, 1416, 84, grup='STOK', zoom=1.10, comp=komp('c23_cctv', 84, lambda c: (m := media(c), c.g('Kamera_CCTV'), d := c.tambah('BrightnessContrast', 'Gelapkan', Input=Dari(m), Gain=.50, Gamma=.86, Saturation=.25), analog(c, 'CCTV', d, signalNoise=.20, signalNoiseScale=.9, signalChromaNoise=.10, signalDetailLoss=.14, signalGhosting=.10, signalChromaOffset=.001, dialsBrightness=0, dialsContrast=1.12, dialsSaturation=.35, dialsTint=0, lineColor=0, lineSharp=.30, vhsShakyFootHeight=0, vhsShakyFootOffset=0, vhsShakyFootJitter=0))[-1], 70 / 84))
def t23(c):
    c.g('Tampilan_CCTV'); U = dict(c.umum(), Font='Courier Prime', Style='Bold', HorizontalJustificationNew=3, VerticalJustificationNew=3, Red1=.92, Green1=1, Blue1=.95)
    a = c.tambah('TextPlus', 'Lokasi', **dict(U, StyledText='KAMERA 4  LANTAI ATAS', Size=.042, Center=(.945, .945), HorizontalLeftCenterRight=1)); b = c.tambah('TextPlus', 'Jam', **dict(U, StyledText=Ekspresi('Text(string.format("00:13:%02d", 20+floor(time/30)))'), Size=.042, Center=(.945, .895), HorizontalLeftCenterRight=1)); k = gabung(c, 'Tampilan', a, b)
    e = c.tambah('EllipseMask', 'Titik_Rekam_Bentuk', MaskWidth=W, MaskHeight=H, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'), Center=(.963, .9455), Width=.0135, Height=.0135, SoftEdge=.001); r = c.tambah('Background', 'Titik_Rekam', **dict(c.umum(), TopLeftRed=1, TopLeftGreen=.1, TopLeftBlue=.08, TopLeftAlpha=1, EffectMask=Dari(e, 'Mask')))
    k = gabung(c, 'Rekam', k, r, Blend=Ekspresi('iif(time%30<18,1,0)'))
    i = c.tambah('TextPlus', 'Ilustrasi', **dict(U, StyledText='REKA ULANG', Size=.030, Center=(.955, .06), HorizontalLeftCenterRight=1, Opacity1=.8)); k = gabung(c, 'Tampilan_2', k, i); c.g(None)
    t = judul(c, 'Tidak_Ada_Orang', 'TIDAK ADA ORANG', 'ketik', .5, .18, .118, (.92, 1, .95), font='Courier Prime', gaya='Bold', mulai=44, jeda=2, buram=False, bayang=.8); return tumpuk(c, k, t)
judulan('Adegan 23', 5, 'Tampilan CCTV', 1416, 84, komp('t23_cctv', 84, t23))
teknik(1418, 80, 'Analog Damage (CCTV)  +  mesin tik', [13, 12])
klip('Adegan 24', 1, 're_re7_tape_4_0_32_0_34', 126, 40, 1500, 20, grup='RE', terang=1.3)
klip('Adegan 25', 1, 'st_takut', 352, 80, 1520, 100, grup='STOK')
def c24(c):
    """topeng pena mengikuti tangan Jack: semua di belakang tangan menjadi adegan berikutnya"""
    m = media(c); c.g('Sapu_Tangan'); PJ = {0: 5 * [(-.3, 0)], 3: 5 * [(-.3, 0)], 4: [(.12, 1.15), (.11, .75), (.11, .50), (.13, .25), (.16, -.15)], 5: [(.23, 1.15), (.235, .75), (.225, .50), (.30, .25), (.36, -.15)], 6: [(.27, 1.15), (.215, .78), (.20, .55), (.42, .30), (.50, -.15)],
          7: [(.38, 1.15), (.43, .78), (.45, .55), (.53, .30), (.68, -.15)], 8: [(.42, 1.15), (.455, .78), (.46, .58), (.56, .36), (.82, -.15)], 9: [(.44, 1.15), (.455, .78), (.47, .55), (.58, .41), (.95, .10)], 10: [(.44, 1.15), (.45, .85), (.50, .62), (.62, .47), (.90, .44)],
          11: [(.46, 1.15), (.45, .88), (.50, .72), (.64, .585), (.90, .565)], 12: [(.48, 1.15), (.48, .97), (.53, .89), (.62, .845), (.85, .85)], 13: [(.50, 1.30), (.50, 1.25), (.55, 1.20), (.65, 1.18), (.85, 1.18)]}
    for t in (0, 3): PJ[t] = [(-.3, y) for y in (1.15, .75, .50, .25, -.15)]
    ka = {0: -.15, 3: -.15, 4: -.15, 5: -.15, 6: -.15, 7: -.15, 8: -.15, 9: .05, 10: .46, 11: .58, 12: .92, 13: 1.2}
    K_ = {t: [(x, 1 - y) for x, y in P + [(1.2, ka[t]), (1.2, 1.35 if t == 13 else 1.15)]] for t, P in PJ.items()}
    p = c.tambah('PolylineMask', 'Pena_Tangan', MaskWidth=W, MaskHeight=H, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'), SoftEdge=.012, Polyline=Poli(K_)); b = latar(c, 'Kosong', (0, 0, 0), 0); return gabung(c, 'Tangan_Saja', b, m, EffectMask=Dari(p, 'Mask'))
klip('Adegan 24', 4, 're_re7_tape_4_0_32_0_34', 162, 28, 1517, 14, grup='RE', nama='Tangan Jack (mask wipe)', pelan=50, comp=komp('c24_sapu', 28, c24), terang=1.3)
teknik(1502, 36, 'Mask wipe: tangan membuka adegan baru', [3])
def t25(c):
    w = [('MENAKUTI', .5, .385, .105, 22, PUTIH), ('JUTAAN', .5, .24, .165, 40, EMAS), ('ORANG', .5, .105, .095, 56, PUTIH)]
    return tumpuk(c, *[judul(c, 'Kata_' + t.title(), t, 'kata', x, y, u, f, mulai=a - 10, jeda=0, lama=6, bayang=.8) for t, x, y, u, a, f in w])
judulan('Adegan 25', 5, 'Kata per kata', 1540, 80, komp('t25_kata', 80, t25))
teknik(1542, 76, 'Teks kata per kata mengikuti suara', [31])
klip('Adegan 26', 1, 're_re2_2019_0_16_0_18', 36, 27, 1620, 60, alir=1, grup='RE', terang=1.15)
BP = [(t, y, min(.36, .94 / (EM * lebar_em(t))), m) for t, y, m in (('JANGAN', .84, 26), ('PULANG', .50, 34), ('MALAM', .16, 42))]
judulan('Adegan 26', 2, 'Teks di papan iklan', 1620, 60, komp('t26_papan', 60, lekat('papan', [(300, 150), (930, 150), (930, 640), (300, 640)], TK, lambda t: t * 27 / 60, BP, None, (.72, .05, .04), 30, tekstur=True)), mode='Overlay', op=100)
judulan('Adegan 26', 3, 'Teks di papan iklan (isi)', 1620, 60, komp('t26_papan2', 60, lekat('papan', [(300, 150), (930, 150), (930, 640), (300, 640)], TK, lambda t: t * 27 / 60, BP, None, (.72, .05, .04), 30, tekstur=True)), op=78)
teknik(1622, 56, 'Teks menempel di papan iklan (tracking)', [2, 25])
klip('Adegan 27a', 1, 're_requiem_trailer_1_2_14_2_19', 80, 44, 1680, 37, alir=1, grup='RE', bw=1, tr=('Glitch', 6))
klip('Adegan 27b', 1, 're_requiem_trailer_1_2_14_2_19', 141, 66, 1717, 33, grup='RE', terang=1.25)
klip('Adegan 27c', 1, 'er_malenia_dan_bunga_merah', 6, 26, 1750, 26, grup='ER', bw=1, zoom=1.34, tr=('Glitch', 6))
klip('Adegan 27d', 1, 'er_malenia_dan_bunga_merah', 124, 24, 1776, 24, grup='ER', zoom=1.34)
def t27(a, tx, n, w, u=.24, cara='besar'): return lambda c: judul(c, 'Kata', tx, cara, .5, .19, u, w, mulai=a, jeda=.8, lama=8, bayang=.7)
judulan('Adegan 27a', 5, 'MATI 1', 1680, 37, komp('t27a', 37, t27(4, 'MATI', 37, (.86, .86, .86), cara='tajam'))); judulan('Adegan 27b', 5, 'BANGUN 1', 1717, 33, komp('t27b', 33, t27(0, 'BANGUN', 33, EMAS))); judulan('Adegan 27c', 5, 'MATI 2', 1750, 26, komp('t27c', 26, t27(0, 'MATI', 26, (.86, .86, .86), cara='tajam'))); judulan('Adegan 27d', 5, 'BANGUN LAGI', 1776, 24, komp('t27d', 24, t27(0, 'BANGUN LAGI', 24, EMAS, .165)))
teknik(1682, 112, 'Hitam putih dan glitch waktu "mati", warna waktu "bangun"', [13, 20])

# ============ 4. MONTASE DI DROP ============
def c28a(c):
    m = media(c); c.g('Tepi_Menyala'); e = c.tambah(FX + 'EdgeDetect', 'Tepi', Source=Dari(m), edgeWidth=.2, Brightness=2., RGBColorRed=.85, RGBColorGreen=.55, RGBColorBlue=1); z = c.tambah('Transform', 'Tepi_Membesar', Input=Dari(e), Size=Kunci([(0, 1.), (14, 1.10)], 'out')); return gabung(c, 'Tepi_Screen', m, z, 'Screen', .72)
B = 1800
klip('Adegan 28a', 1, 'er_radahn_dan_hujan_cahaya', 128, 15, B, 15, grup='ER', comp=komp('c28a_tepi', 15, c28a), **SUB)
klip('Adegan 28b', 1, 'gw_ragnarok_cerita_2_26_8_2_30_4', 8, 15, B + 15, 15, grup='GOW', tr=('Zoom In and Out', 6))
klip('Adegan 28c', 1, 'gw_gow2018_fitur_pc_0_52_7_0_55_6', 48, 30, B + 30, 15, grup='GOW')
klip('Adegan 28d', 1, 'er_malenia_dan_bunga_merah', 172, 15, B + 45, 15, grup='ER', zoom=1.34, ubah=1, tr=('Zoom In and Out', 6))
klip('Adegan 28e', 1, 'er_raksasa', 42, 15, B + 60, 15, grup='ER')
klip('Adegan 28f', 1, 're_village_trailer_3_1_27_1_29', 74, 30, B + 75, 15, grup='RE', terang=1.25, tr=('Zoom In and Out', 6))
klip('Adegan 28g', 1, 'er_kastel_dan_padang', 40, 15, B + 90, 15, grup='ER', comp=komp('c28g_dunia', 15, lambda c: (m := media(c), c.g('Dunia_Ganda'), c.tambah(FX + 'Mirror', 'Cermin', Source=Dari(m), mirrorPlacement=Id('MIRROR_PLACEMENT_INDIVIDUAL'), angle1=-90, xyPosition1=(.5, .60)))[-1]))
klip('Adegan 28h', 1, 're_re6_2_28_2_36', 176, 15, B + 105, 15, grup='RE', zoom=1.345, terang=1.2, tr=('Zoom In and Out', 6))
klip('Adegan 28i', 1, 'er_raksasa_anyaman_api', 100, 15, B + 120, 15, grup='ER', comp=komp('c28i_kaleido', 15, lambda c: (m := media(c), c.g('Kaleidoskop'), c.tambah(FX + 'Mirror', 'Kaleido', Source=Dari(m), mirrorPlacement=Id('MIRROR_PLACEMENT_KALEIDOSCOPE'), kaleidoscopeSize=.24, kaleidoscopeSides=3, kaleidoscopeAngle=Kunci([(0, 0), (14, 110)], 'halus')))[-1]))
klip('Adegan 28j', 1, 're_re1_1996_1_22_1_24', 14, 5, B + 135, 15, grup='RE', zoom=1.10, comp=komp('c28j_tv', 15, lambda c: (m := media(c), c.g('TV_Lama'), z := c.tambah('Transform', 'Buang_Pinggir_4x3', Input=Dari(m), Size=1.36), analog(c, 'TV', z, signalNoise=.36, signalChromaNoise=.7, signalDetailLoss=.3, signalChromaOffset=.006, dialsBrightness=-.05, dialsContrast=1.2, dialsSaturation=1.25, dialsTint=.03, lineColor=1, lineSharp=.25))[-1], 5 / 15), terang=1.3)
klip('Adegan 28k', 1, 're_requiem_trailer_3_3_12_3_12', 78, 60, B + 150, 30, grup='RE', comp=komp('c28k_latar', 30, lambda c: (m := media(c), c.g('Latar_Kartu'), m := beku(c, m), b := c.tambah('Blur', 'Latar_Buram', Input=Dari(m), XBlurSize=26.), c.tambah('BrightnessContrast', 'Latar_Redup', Input=Dari(b), Gain=.7, Saturation=.3))[-1], 2))
judulan('Adegan 28k', 2, 'Nama LEON', B + 150, 30, komp('t28_leon', 30, lambda c: judul(c, 'Nama', 'LEON', 'besar', .5, .60, .52, HIJAU, mulai=0, jeda=.9, lama=6, bayang=.4, zoom=1.05)))
def c28k(c): return c11b(c)
klip('Adegan 28k', 4, 'S28_leon_h.mov', 0, 30, B + 150, 30, grup='RE', nama='Leon (potongan)', comp=komp('c28k_tokoh', 30, c28k), terang=1.5)
judulan('Adegan 28', 5, 'Judul DEWA', B + 15, 30, komp('t28_dewa', 30, lambda c: judul(c, 'Dewa', 'DEWA', 'letup', .5, .5, .30, PUTIH, mulai=0, keluar=24, jeda=.8, lama=6, bayang=.6)))
judulan('Adegan 28', 5, 'Judul MONSTER', B + 60, 30, komp('t28_monster', 30, lambda c: judul(c, 'Monster', 'MONSTER', 'letup', .5, .5, .255, PUTIH, mulai=0, keluar=24, jeda=.6, lama=6, bayang=.6)))
teknik(B + 2, 26, 'Tepi menyala (Edge Detect)', [20]); teknik(B + 46, 28, 'Ganti warna: bunga merah jadi biru', [38]); teknik(B + 91, 28, 'Dunia ganda (Mirrors)', [20]); teknik(B + 121, 28, 'Kaleidoskop  +  TV lama', [20, 13]); teknik(B + 151, 28, 'Kartu tokoh versi cepat', [27])
P0 = B + 180
def panel(nama, n, xs, px, dari, z=1., skala=1., besar=False, waktu=None):
    def f(c):
        m = media(c); c.g('Panel_Vertikal')
        if waktu: m = ramp_asli(c, m, waktu, True)
        if besar: m = c.tambah('BetterResize', 'Jadi_1080p', Input=Dari(m), Width=W, Height=H)
        y = Titik2([(0, (px, dari)), (8, (px, .5))], 'out'); t = c.tambah('Transform', 'Bingkai_Geser', Input=Dari(m), Center=Titik2([(0, (px + (.5 - xs) * z, dari)), (8, (px + (.5 - xs) * z, .5))], 'out'), Size=z)
        k = c.tambah('RectangleMask', 'Bingkai_9x16', MaskWidth=W, MaskHeight=H, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'), Center=y, Width=.3255, Height=.985, CornerRadius=.03, SoftEdge=.0006); b = latar(c, 'Kosong', (0, 0, 0), 0)
        return gabung(c, 'Bingkai', b, t, EffectMask=Dari(k, 'Mask'))
    return komp(nama, n, f, skala)
klip('Adegan 28l', 2, 'er_tiga', 2, 60, P0, 60, grup='ER', nama='Panel Elden Ring', comp=panel('c28l_1', 60, .36, .1685, 1.12, waktu=[(0, 34), (59, 58.5)]))
judulan('Adegan 28l', 1, 'Latar panel', P0, 60, komp('c28l_latar', 60, lambda c: (c.g('Latar'), latar(c, 'Hitam', (.012, .012, .016)))[-1]))
klip('Adegan 28l', 3, 'gw_gow3_1_23_4_1_26_2', 26, 36, P0 + 15, 45, grup='GOW', nama='Panel God of War', comp=panel('c28l_2', 45, .52, .5, -.5, 1., 36 / 45, True), terang=1.3)
klip('Adegan 28l', 4, 're_re4_2023_0_21_0_23', 84, 60, P0 + 30, 30, grup='RE', nama='Panel Resident Evil', comp=panel('c28l_3', 30, .50, .8315, 1.5, 1., 2.))
judulan('Adegan 28l', 5, 'SEJARAH CERITA RAHASIA', P0, 60, komp('t28l_kata', 60, lambda c: tumpuk(c, judul(c, 'Kata_1', 'SEJARAH', 'naik', .1685, .125, .082, PUTIH, mulai=5, jeda=.7, lama=8, bayang=.8), judul(c, 'Kata_2', 'CERITA', 'naik', .5, .125, .082, PUTIH, mulai=20, jeda=.7, lama=8, bayang=.8), judul(c, 'Kata_3', 'RAHASIA', 'naik', .8315, .125, .082, PUTIH, mulai=35, jeda=.7, lama=8, bayang=.8))))
teknik(P0 + 2, 56, 'Format vertikal: tiga bingkai 9:16', [22])

# ============ 5. PENUTUP ============
klip('Adegan 29', 1, 'er_ksatria_menatap_dunia', 14, 60, 2040, 120, alir=1, grup='ER', **SUB)
def t29(c):
    a, k0 = 12, 40; c.g('Tombol_Subscribe'); x, y = .5, .30
    b = kotak(c, 'Tombol', x, y, .30, .135, (.86, .06, .06), 1., .35); t = c.tambah('TextPlus', 'Tombol_Teks', **dict(c.umum(), StyledText='SUBSCRIBE', Font='Poppins', Style='Bold', Size=.072, Center=(x, y - .002), HorizontalJustificationNew=3, VerticalJustificationNew=3))
    k = gabung(c, 'Tombol_Isi', b, t); b2 = kotak(c, 'Tombol_Sudah', x, y, .30, .135, (.22, .23, .25), 1., .35); t2 = c.tambah('TextPlus', 'Sudah_Teks', **dict(c.umum(), StyledText='DISUBSCRIBE', Font='Poppins', Style='Bold', Size=.060, Center=(x, y - .002), HorizontalJustificationNew=3, VerticalJustificationNew=3)); k2 = gabung(c, 'Sudah_Isi', b2, t2)
    k = gabung(c, 'Tombol_Ganti', k, k2, Blend=Kunci([(0, 0), (k0, 0), (k0 + 2, 1)], 'linear')); k = c.tambah('Shadow', 'Tombol_Bayangan', Input=Dari(k), ShadowOffset=(.5, .488), Softness=18., Alpha=.6)
    k = c.tambah('Transform', 'Tombol_Gerak', Input=Dari(k), Pivot=(x, y), Size=Kunci([(a, .55), (a + 7, 1.07), (a + 11, 1.), (k0 - 3, 1.), (k0, .92), (k0 + 5, 1.03), (k0 + 9, 1.)], 'halus')); k = c.tambah('BrightnessContrast', 'Tombol_Muncul', Input=Dari(k), Alpha=1, Gain=Kunci([(a, 0), (a + 2, 1), (74, 1), (82, 0)], 'linear')); c.g(None); c.g('Sentuhan')
    p = Titik2([(a + 6, (.82, -.09)), (k0 - 3, (.605, .275)), (k0 + 14, (.605, .275)), (k0 + 26, (.80, -.08))], 'halus')
    e = c.tambah('EllipseMask', 'Jari_Bentuk', MaskWidth=W, MaskHeight=H, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'), Center=p, Width=Kunci([(k0 - 4, .034), (k0, .026), (k0 + 5, .034)], 'halus'), Height=Kunci([(k0 - 4, .034), (k0, .026), (k0 + 5, .034)], 'halus'), SoftEdge=.002); j = c.tambah('Background', 'Jari', **dict(c.umum(), TopLeftRed=1, TopLeftGreen=1, TopLeftBlue=1, TopLeftAlpha=.86, EffectMask=Dari(e, 'Mask')))
    r = c.tambah('EllipseMask', 'Riak_Bentuk', MaskWidth=W, MaskHeight=H, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'), Center=(.605, .275), Width=Kunci([(k0, .03), (k0 + 12, .13)], 'out'), Height=Kunci([(k0, .03), (k0 + 12, .13)], 'out'), BorderWidth=.003, Solid=0, SoftEdge=.002); w = c.tambah('Background', 'Riak', **dict(c.umum(), TopLeftRed=1, TopLeftGreen=1, TopLeftBlue=1, TopLeftAlpha=1, EffectMask=Dari(r, 'Mask')))
    k = gabung(c, 'Riak_Tempel', k, w, Blend=Kunci([(k0 - 1, 0), (k0, .9), (k0 + 12, 0)], 'linear')); k = gabung(c, 'Jari_Tempel', k, j); c.g(None)
    s = judul(c, 'Sampai_Jumpa', 'SAMPAI JUMPA', 'naik', .5, .24, .15, PUTIH, mulai=70, jeda=.9, lama=13, bayang=.7); return tumpuk(c, k, s)
judulan('Adegan 29', 5, 'Subscribe dan sampai jumpa', 2040, 120, komp('t29_subscribe', 120, t29))
teknik(2042, 64, 'Judul buatan sendiri, disimpan sebagai preset', [42])
klip('Adegan 30', 1, 'logo_latar.mov', 0, 120, 2160, 120, comp=komp('c30_latar', 120, lambda c: (m := media(c), c.g('Latar_Logo'), c.tambah('Transform', 'Latar_Gerak', Input=Dari(m), Size=Kunci([(0, 1.22), (119, 1.04)], 'linear'), Angle=Kunci([(0, -2.), (119, 1.)], 'linear')))[-1]))
def c30(c):
    m = media(c); c.g('Logo_Masuk'); z = c.tambah('Transform', 'Logo_Gerak', Input=Dari(m), Pivot=(.5, .60), Size=Kunci([(0, 1.9), (9, .985), (119, 1.035)], 'out'), MotionBlur=1, Quality=6, ShutterAngle=180.); z = c.tambah('BrightnessContrast', 'Logo_Muncul', Input=Dari(z), Alpha=1, Gain=Kunci([(0, 0), (4, 1)], 'linear')); c.g(None); return z
klip('Adegan 30', 4, 'logo_depan.mov', 0, 120, 2160, 120, nama='Logo Channel', comp=komp('c30_logo', 120, c30))
def t30(c):
    t = judul(c, 'Slogan', 'SEMUA GAME PUNYA CERITA', 'tajam', .5, .125, .088, PUTIH, mulai=24, jeda=.8, lama=14, cahaya=.5, bayang=.55); c.g('Sinar_Judul'); z = c.tambah(FX + 'Lightray', 'Sinar', Source=Dari(t), threshold=.3, xyPosition=Titik2([(24, (.22, -.35)), (72, (.78, -.35))], 'halus'), length=.45, brightness=Kunci([(24, 0), (36, .26), (60, .26), (78, 0)], 'halus')); c.g(None); c.g('Kilau_Lensa')
    e = c.tambah('EllipseMask', 'Titik_Kilau_Bentuk', MaskWidth=W, MaskHeight=H, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'), Center=Titik2([(6, (.40, .745)), (119, (.60, .745))], 'out'), Width=.05, Height=.0075, SoftEdge=.006)
    p = c.tambah('Background', 'Titik_Kilau', **dict(c.umum(), TopLeftRed=1, TopLeftGreen=1, TopLeftBlue=1, TopLeftAlpha=1, EffectMask=Dari(e, 'Mask')))
    g = c.tambah(FX + 'Glow', 'Garis_Lensa', Source=Dari(p), outputSelection=Id('OUTPUT_SELECTION_GLOW_ALONE'), threshold=.3, spread=1, hvRatio=1., brightness=4., colorRed=.45, colorGreen=.7, colorBlue=1)
    return gabung(c, 'Kilau_Tempel', z, g, 'Screen', Blend=Kunci([(5, 0), (9, 1), (34, .5), (80, 0)], 'halus'))
judulan('Adegan 30', 5, 'Slogan', 2160, 120, komp('t30_slogan', 120, t30), mode='Screen')   # Light Rays menghasilkan latar hitam pekat, jadi trek ini wajib Screen
teknik(2164, 60, 'Sinar cahaya  +  kilau lensa memanjang', [12, 20])
json.dump(dict(klip=R, info={k: dict(fps=v['fps'], w=v['w'], h=v['h'], n=v['n'], path=v['path'].split('/V3/')[1]) for k, v in INFO.items()}), open(O + 'rencana.json', 'w'), indent=0)
print('komposisi', len(KOMP), 'klip', len(R), 'sampai', max(r['rec'] + r['lama'] for r in R))
# periksa: tiap trek tidak bertabrakan, V1 tanpa celah
for t in range(1, 8):
    L = sorted([(r['rec'], r['rec'] + r['lama'], r['adegan']) for r in R if r['trek'] == t])
    for a, b in zip(L, L[1:]):
        if b[0] < a[1]: print('TABRAK trek', t, a, b)
        elif t == 1 and b[0] > a[1]: print('CELAH V1', a, b)
