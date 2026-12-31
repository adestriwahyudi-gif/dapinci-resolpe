# preset.py: judul animasi dari trailer dijadikan preset Edit > Effects > Titles (berkas .setting, MacroOperator)
# Pakai: python3 preset.py FOLDER_KELUAR   lalu salin foldernya ke ...\Support\Fusion\Templates\Edit\Titles\ dan buka ulang Resolve
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fus import *
KELUAR = sys.argv[1] if len(sys.argv) > 1 else '/tmp/preset/Channel/'
os.makedirs(KELUAR, exist_ok=True)
EMAS, MERAH, PUTIH = (1, .80, .36), (.90, .11, .08), (1, 1, 1)
RASIO = '(comp:GetPrefs("Comp.FrameFormat.Width")/comp:GetPrefs("Comp.FrameFormat.Height"))'
KUNCI_MASK = dict(MaskWidth=W, MaskHeight=H, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'))


def latar(c, nama, w, a=1.): return c.tambah('Background', nama, **dict(c.umum(), TopLeftRed=w[0], TopLeftGreen=w[1], TopLeftBlue=w[2], TopLeftAlpha=a))


def gabung(c, nama, b, f, mode=None, **k):
    d = dict(Background=Dari(b), Foreground=Dari(f), PerformDepthMerge=0); d.update(k)
    if mode: d['ApplyMode'] = Id(mode)
    return c.tambah('Merge', nama, **d)


def isi(c, nama, warna, topeng, a=1.):
    return c.tambah('Background', nama, **dict(c.umum(), TopLeftRed=warna[0], TopLeftGreen=warna[1], TopLeftBlue=warna[2], TopLeftAlpha=a, EffectMask=Dari(topeng, 'Mask')))


def kotak(c, nama, tengah, w, h, warna, a=1., bulat=0., lembut=.0008, **k):
    m = c.tambah('RectangleMask', nama + '_Bentuk', **dict(KUNCI_MASK, Center=tengah, Width=w, Height=h, CornerRadius=bulat, SoftEdge=lembut, **k)); return isi(c, nama, warna, m, a)


class P:
    """satu preset: kumpulkan node di satu Comp, lalu tulis sebagai macro dengan pengaturan yang tampil di Inspector"""
    def __init__(s, nama, ket): s.nama, s.ket, s.c, s.masuk, s.kontrol, s.grup = nama, ket, Comp(150), [], {}, 1

    def tampil(s, label, alat, sumber, **k): s.masuk.append((label, alat, sumber, k))

    def geser(s, alat, id, label, nilai, kecil, besar, bulat=False):
        """tambah slider sendiri (UserControls) di node alat, lalu tampilkan"""
        s.kontrol.setdefault(alat, []).append((id, label, nilai, kecil, besar, bulat)); s.tampil(label, alat, id)

    def warna(s, label, alat, a=('Red1', 'Green1', 'Blue1'), nilai=None):
        s.grup += 1
        for i, x in enumerate(a): s.tampil(label if i == 0 else None, alat, x, ControlGroup=s.grup, **({'Default': nilai[i]} if nilai else {}))

    def huruf(s, alat):
        s.grup += 1; s.tampil('Font', alat, 'Font', ControlGroup=s.grup); s.tampil(None, alat, 'Style', ControlGroup=s.grup)

    def judul(s, awal, tx, cara, y=.5, ukuran=.12, warna=PUTIH, label='Teks', lengkap=True, **k):
        r = judul(s.c, awal, tx, cara, k.pop('x', .5), y, ukuran, warna, **k); f, t = awal + '_Follower', awal + '_Teks'
        s.tampil(label, f, 'Text')
        if lengkap: s.huruf(t); s.warna('Warna ' + label.lower(), t, nilai=warna); s.tampil('Ukuran ' + label.lower(), t, 'Size', Default=ukuran); s.tampil('Posisi ' + label.lower(), t, 'Center'); s.tampil('Jeda antar huruf', f, 'Delay'); s.tampil('Urutan huruf', f, 'Order')
        return r

    def tutup(s, k, lama=8):
        """pudar di akhir klip, mengikuti panjang klip di timeline"""
        a = s.c.tambah('BrightnessContrast', 'Pudar_Akhir', Input=Dari(k), Alpha=1, Gain=Ekspresi('iif(LamaKeluar<1, 1, max(0, min(1, (comp.RenderEnd-time)/max(1,LamaKeluar))))'))
        s.geser(a, 'LamaKeluar', 'Lama menghilang (frame)', lama, 0, 30, True); s.akhir = a; return s

    def teks(s):
        c = s.c; mid = re.sub(r'\W', '_', s.nama); T = '\t\t\t\t'; alat = ''
        for i, (nama, jenis, masuk, g) in enumerate(c.alat):
            d = {k: v for k, v in masuk.items() if k not in ('GlobalIn', 'GlobalOut', 'MaskWidth', 'MaskHeight') and not (k == 'Width' and v == W) and not (k == 'Height' and v == H)}
            if d.get('UseFrameFormatSettings') == 0: d['UseFrameFormatSettings'] = 1
            B = ''
            for id, label, v, a, b, bulat in s.kontrol.get(nama, []):
                d[id] = v; B += '%s\t\t%s = { LINKS_Name = %s, LINKID_DataType = "Number", INPID_InputControl = "SliderControl", INP_Default = %s, INP_MinScale = %s, INP_MaxScale = %s, INP_MinAllowed = %s, INP_MaxAllowed = 1000000000000, INP_Integer = %s, ICS_ControlPage = "Controls", },\n' % (T, id, q(label), n(v), n(a), n(b), n(a), 'true' if bulat else 'false')
            x = c._tulis((nama, jenis, d, g), i, T)
            if B: x = x[:x.rindex('%s},\n' % T)] + '%s\tUserControls = ordered() {\n%s%s\t},\n%s},\n' % (T, B, T, T)
            alat += x
        alat += ''.join(T + t for t in c.tambahan); I = ''
        for i, (label, al, sm, k) in enumerate(s.masuk):
            I += '%sInput%d = InstanceInput { SourceOp = %s, Source = %s, %s%s},\n' % (T, i + 1, q(al), q(sm), 'Name = %s, ' % q(label) if label else '', ''.join('%s = %s, ' % (a, n(b)) for a, b in k.items()))
        return ('{\n\tTools = ordered() {\n\t\t%s = MacroOperator {\n\t\t\tCtrlWZoom = false,\n\t\t\tNameSet = true,\n\t\t\tInputs = ordered() {\n%sComments = Input { Value = %s, },\n%s\t\t\t},\n\t\t\tOutputs = {\n%sMainOutput1 = InstanceOutput { SourceOp = %s, Source = "Output", },\n\t\t\t},\n'
                '\t\t\tViewInfo = GroupInfo { Pos = { 0, 0 }, Flags = { AllowPan = false, GridSnap = true, AutoSnap = true, RemoveRouters = true }, Size = { 640, 240, 320, 22 }, Direction = "Horizontal", PipeStyle = "Direct", Scale = 1, Offset = { 0, 0 } },\n'
                '\t\t\tTools = ordered() {\n%s\t\t\t},\n\t\t},\n\t},\n\tActiveTool = %s,\n}\n') % (mid, T, q(s.ket), I, T, q(s.akhir), alat, q(mid))

    def simpan(s): open(os.path.join(KELUAR, s.nama + '.setting'), 'w', encoding='utf-8').write(s.teks()); SEMUA.append((s.nama, s.ket))


SEMUA = []

# 1-5: satu baris teks, animasi per huruf atau per kata
p = P('SE Naik', 'Huruf naik satu per satu. Untuk judul biasa.'); p.tutup(p.judul('Judul', 'JUDUL NAIK', 'naik', ukuran=.13)).simpan()
p = P('SE Buram ke Tajam', 'Huruf menajam dari buram. Untuk momen misterius.'); p.tutup(p.judul('Judul', 'BURAM KE TAJAM', 'tajam', ukuran=.12, cahaya=.6)).simpan()
p = P('SE Pantul', 'Huruf jatuh lalu memantul. Untuk momen lucu.'); p.tutup(p.judul('Judul', 'MEMANTUL', 'pantul', ukuran=.15)).simpan()
p = P('SE Letup', 'Huruf membesar cepat dengan pantulan kecil. Pas di ketukan musik.'); p.tutup(p.judul('Judul', 'LETUP', 'letup', ukuran=.20)).simpan()
p = P('SE Renggang ke Rapat', 'Jarak huruf merapat pelan. Untuk judul besar yang megah.'); p.tutup(p.judul('Judul', 'JUDUL MEGAH', 'sebar', ukuran=.15)).simpan()

# 6: muncul dari garis
p = P('SE Muncul dari Garis', 'Teks naik dari balik garis tipis. Untuk nama tempat dan tahun.'); c = p.c
k = p.judul('Judul', 'NAMA TEMPAT', 'celah', ukuran=.10, gaya='Bold', lama=14, jeda=.9)
for a in c.alat:
    if a[0] == 'Judul_Celah': a[2].update(Center=Ekspresi('Point(0.5, Judul_Teks.Center.Y+Judul_Teks.Size*0.055*%s)' % RASIO), Height=Ekspresi('Judul_Teks.Size*0.72*%s' % RASIO))
g = kotak(c, 'Garis', Ekspresi('Point(Judul_Teks.Center.X, Judul_Teks.Center.Y-Judul_Teks.Size*0.33*%s)' % RASIO), Kunci([(0, 0.), (12, .34)], 'out'), .004, MERAH)
k = gabung(c, 'Garis_Tempel', k, g); p.warna('Warna garis', 'Garis', ('TopLeftRed', 'TopLeftGreen', 'TopLeftBlue'), MERAH); p.tutup(k).simpan()

# 7: mesin tik
p = P('SE Mesin Tik', 'Huruf muncul satu per satu seperti diketik. Untuk suasana tegang atau dokumen.'); p.tutup(p.judul('Judul', 'TIDAK ADA ORANG', 'ketik', ukuran=.09, font='Courier New', gaya='Bold', buram=False), 0).simpan()

# 8: neon
p = P('SE Neon', 'Lampu neon yang berkedip lalu menyala.'); c = p.c; U = dict(c.umum(), StyledText='NEON', Font='Poppins', Style='Bold', Size=.20, Center=(.5, .5), HorizontalJustificationNew=3, VerticalJustificationNew=3)
nyala = c.tambah('TextPlus', 'Lampu_Nyala', **dict(U, Red1=1, Green1=.20, Blue1=.13)); ikut = {x: Ekspresi('Lampu_Nyala.' + x) for x in ('Font', 'Style', 'StyledText', 'Size', 'Center')}
redup = {x: Ekspresi('Lampu_Nyala.%s*0.10' % x) for x in ('Red1', 'Green1', 'Blue1')}; mati = c.tambah('TextPlus', 'Lampu_Mati', **{**U, **ikut, **redup})
inti = c.tambah('TextPlus', 'Inti_Terang', **{**U, **ikut, 'Red1': Ekspresi('0.6+0.4*Lampu_Nyala.Red1'), 'Green1': Ekspresi('0.6+0.4*Lampu_Nyala.Green1'), 'Blue1': Ekspresi('0.6+0.4*Lampu_Nyala.Blue1'), 'Softness1': 1, 'SoftnessX1': 1.2, 'SoftnessY1': 1.2}); inti = c.tambah('ErodeDilate', 'Inti_Tipis', Input=Dari(inti), XAmount=-.0034)
g = c.tambah('SoftGlow', 'Cahaya_1', Input=Dari(nyala), Threshold=0., Gain=1.4, XGlowSize=34.); g = c.tambah('SoftGlow', 'Cahaya_2', Input=Dari(g), Threshold=0., Gain=.9, XGlowSize=150.); g = gabung(c, 'Neon_Isi', g, inti)   # cahaya dari lampu berwarna saja, inti terang di atasnya
z = gabung(c, 'Saklar', mati, g, Blend=Kunci([(0, 0), (5, 0), (6, 1), (8, 1), (9, .08), (12, .08), (13, 1), (15, 1), (16, .3), (18, 1), (149, 1)], 'linear'))
p.tampil('Teks', 'Lampu_Nyala', 'StyledText'); p.huruf('Lampu_Nyala'); p.warna('Warna lampu', 'Lampu_Nyala', nilai=(1, .20, .13)); p.tampil('Ukuran', 'Lampu_Nyala', 'Size', Default=.20); p.tampil('Posisi', 'Lampu_Nyala', 'Center'); p.tampil('Sebaran cahaya', 'Cahaya_2', 'XGlowSize', Default=150); p.tutup(z).simpan()

# 9: stempel
p = P('SE Stempel', 'Stempel menghantam layar. Pasang tepat setelah hening, dengan satu suara hantaman.'); c = p.c
t = c.tambah('TextPlus', 'Cap_Teks', **dict(c.umum(), StyledText='LUNAS', Font='Poppins', Style='Black', Size=.20, Center=(.5, .5), HorizontalJustificationNew=3, VerticalJustificationNew=3, Red1=MERAH[0], Green1=MERAH[1], Blue1=MERAH[2]))
m = c.tambah('RectangleMask', 'Bingkai_Bentuk', **dict(KUNCI_MASK, Center=(.5, .508), Width=.50, Height=Ekspresi('Cap_Teks.Size*0.83*%s' % RASIO), CornerRadius=.12, BorderWidth=.0115, Solid=0, SoftEdge=.0006))
b = c.tambah('Background', 'Bingkai', **dict(c.umum(), TopLeftRed=Ekspresi('Cap_Teks.Red1'), TopLeftGreen=Ekspresi('Cap_Teks.Green1'), TopLeftBlue=Ekspresi('Cap_Teks.Blue1'), TopLeftAlpha=1, EffectMask=Dari(m, 'Mask'))); k = gabung(c, 'Cap_Gabung', t, b)
no = c.tambah('FastNoise', 'Tinta_Aus', **dict(c.umum(), Detail=6., Contrast=2.2, Brightness=.70, XScale=22., SeetheRate=0.)); r = c.tambah('BitmapMask', 'Tinta_Topeng', Image=Dari(no), Channel=Id('Luminance')); k = gabung(c, 'Tinta', latar(c, 'Kosong', (0, 0, 0), 0), k, EffectMask=Dari(r, 'Mask'))
k = c.tambah('Transform', 'Hantam', Input=Dari(k), Angle=11., Center=(.5, .5), Size=Kunci([(0, 3.4), (3, .96), (6, 1.)], 'linear'), MotionBlur=1, Quality=6, ShutterAngle=180.); k = c.tambah('BrightnessContrast', 'Muncul', Input=Dari(k), Alpha=1, Gain=Kunci([(0, .3), (2, 1)], 'linear'))
p.tampil('Teks', 'Cap_Teks', 'StyledText'); p.huruf('Cap_Teks'); p.warna('Warna tinta', 'Cap_Teks', nilai=MERAH); p.tampil('Ukuran', 'Cap_Teks', 'Size', Default=.20); p.tampil('Lebar bingkai', 'Bingkai_Bentuk', 'Width', Default=.50); p.tampil('Kemiringan', 'Hantam', 'Angle', Default=11); p.tampil('Posisi', 'Hantam', 'Center'); p.tutup(k).simpan()

# 10: tombol subscribe
p = P('SE Tombol Subscribe', 'Tombol muncul, ditekan jari, lalu berubah jadi abu-abu.'); c = p.c; x, y, k0 = .5, .5, 32
b = kotak(c, 'Tombol', (x, y), .30, Ekspresi('0.0759*%s' % RASIO), (.86, .06, .06), 1., .35); t = c.tambah('TextPlus', 'Tombol_Teks', **dict(c.umum(), StyledText='SUBSCRIBE', Font='Poppins', Style='Bold', Size=.072, Center=(x, y), HorizontalJustificationNew=3, VerticalJustificationNew=3)); k = gabung(c, 'Tombol_Isi', b, t)
b = kotak(c, 'Tombol_Sudah', (x, y), .30, Ekspresi('0.0759*%s' % RASIO), (.22, .23, .25), 1., .35); t = c.tambah('TextPlus', 'Sudah_Teks', **dict(c.umum(), StyledText='DISUBSCRIBE', Font='Poppins', Style='Bold', Size=.060, Center=(x, y), HorizontalJustificationNew=3, VerticalJustificationNew=3)); k2 = gabung(c, 'Sudah_Isi', b, t)
k = c.tambah('Dissolve', 'Tombol_Ganti', Background=Dari(k), Foreground=Dari(k2), Mix=Kunci([(0, 0), (k0, 0), (k0 + 2, 1)], 'linear')); k = c.tambah('Shadow', 'Tombol_Bayangan', Input=Dari(k), ShadowOffset=(.5, .488), Softness=18., Alpha=.6)
k = c.tambah('Transform', 'Tombol_Gerak', Input=Dari(k), Pivot=(x, y), Size=Kunci([(0, .55), (7, 1.07), (11, 1.), (k0 - 3, 1.), (k0, .92), (k0 + 5, 1.03), (k0 + 9, 1.)], 'halus')); k = c.tambah('BrightnessContrast', 'Tombol_Muncul', Input=Dari(k), Alpha=1, Gain=Kunci([(0, 0), (2, 1)], 'linear'))
e = c.tambah('EllipseMask', 'Jari_Bentuk', **dict(KUNCI_MASK, Center=Titik2([(6, (.86, -.12)), (k0 - 3, (.605, .475)), (k0 + 14, (.605, .475)), (k0 + 26, (.84, -.12))], 'halus'), Width=Kunci([(k0 - 4, .034), (k0, .026), (k0 + 5, .034)], 'halus'), Height=Kunci([(k0 - 4, .034), (k0, .026), (k0 + 5, .034)], 'halus'), SoftEdge=.002)); j = isi(c, 'Jari', PUTIH, e, .9)
r = c.tambah('EllipseMask', 'Riak_Bentuk', **dict(KUNCI_MASK, Center=(.605, .475), Width=Kunci([(k0, .03), (k0 + 12, .13)], 'out'), Height=Kunci([(k0, .03), (k0 + 12, .13)], 'out'), BorderWidth=.003, Solid=0, SoftEdge=.002)); w = isi(c, 'Riak', PUTIH, r)
k = gabung(c, 'Riak_Tempel', k, w, Blend=Kunci([(k0 - 1, 0), (k0, .9), (k0 + 12, 0)], 'linear')); k = gabung(c, 'Jari_Tempel', k, j); k = c.tambah('Transform', 'Letak', Input=Dari(k), Center=(.5, .5), Size=1.)
p.tampil('Teks tombol', 'Tombol_Teks', 'StyledText'); p.tampil('Teks setelah ditekan', 'Sudah_Teks', 'StyledText'); p.warna('Warna tombol', 'Tombol', ('TopLeftRed', 'TopLeftGreen', 'TopLeftBlue'), (.86, .06, .06)); p.tampil('Ukuran', 'Letak', 'Size', Default=1); p.tampil('Posisi', 'Letak', 'Center'); p.tutup(k).simpan()

# 11: label kecil di pojok
p = P('SE Label Kecil', 'Label kecil di pojok kiri atas dengan latar gelap dan garis emas.'); c = p.c
t = c.tambah('TextPlus', 'Label_Teks', **dict(c.umum(), StyledText='Tulis keterangan di sini', Font='Poppins', Style='Medium', Size=.0265, Center=(.0415, .945), HorizontalLeftCenterRight=-1, HorizontalJustificationNew=3, VerticalJustificationNew=3, Red1=1, Green1=1, Blue1=1,
             Enabled4=1, ElementShape4=2, Level4=0, ExtendHorizontal4=.42, ExtendVertical4=.26, Round4=.28, Red4=.02, Green4=.02, Blue4=.03, Opacity4=.62))
g = kotak(c, 'Label_Garis', Ekspresi('Point(Label_Teks.Center.X-Label_Teks.Size*0.279, Label_Teks.Center.Y+0.0015)'), .0022, Ekspresi('Label_Teks.Size*0.722*%s' % RASIO), EMAS); k = gabung(c, 'Label_Gabung', t, g); k = c.tambah('BrightnessContrast', 'Label_Muncul', Input=Dari(k), Alpha=1, Gain=Kunci([(0, 0), (6, 1)], 'linear'))
p.tampil('Teks', 'Label_Teks', 'StyledText'); p.huruf('Label_Teks'); p.tampil('Ukuran', 'Label_Teks', 'Size', Default=.0265); p.tampil('Posisi', 'Label_Teks', 'Center'); p.warna('Warna garis', 'Label_Garis', ('TopLeftRed', 'TopLeftGreen', 'TopLeftBlue'), EMAS); p.tutup(k, 6).simpan()

# 12: nama tokoh
p = P('SE Nama Tokoh', 'Nama besar dan peran di papan kecil. Taruh di trek bawah potongan tokoh supaya namanya ada di belakang badan.'); c = p.c
k = p.judul('Nama', 'NAMA', 'besar', .60, .36, MERAH, 'Nama', jeda=.9, lama=8, bayang=.4)
b = kotak(c, 'Papan', Ekspresi('Point(Peran_Teks.Center.X, Peran_Teks.Center.Y+0.002)'), Ekspresi('LebarPapan*max(0, min(1, 1-(1-max(0,min(1,(time-10)/8)))^3))'), Ekspresi('Peran_Teks.Size*0.82*%s' % RASIO), (.04, .04, .05), .92); k = gabung(c, 'Papan_Tempel', k, b)
k2 = p.judul('Peran', 'PERAN TOKOH', 'naik', .20, .055, PUTIH, 'Peran', gaya='Bold', mulai=14, jeda=.6, lama=8, bayang=0); k = gabung(c, 'Peran_Tempel', k, k2); p.geser('Papan_Bentuk', 'LebarPapan', 'Lebar papan', .34, .05, 1.); p.tutup(k).simpan()

# 13: angka berjalan
p = P('SE Angka Berjalan', 'Angka naik sampai jumlah yang kamu tulis, dengan titik ribuan.'); c = p.c
t = c.tambah('TextPlus', 'Angka', **dict(c.umum(), Font='Poppins', Style='Black', Size=.15, Center=(.5, .5), HorizontalJustificationNew=3, VerticalJustificationNew=3, Red1=1, Green1=1, Blue1=1,
             StyledText=Ekspresi(':local v=math.floor(Jumlah*math.min(1,(time+1)/math.max(1,LamaHitung))^3+0.5); local s=string.reverse(string.gsub(string.reverse(string.format("%.0f",v)),"(%d%d%d)","%1.")); s=string.gsub(s,"^%.",""); return Text(s)')))
p.geser('Angka', 'Jumlah', 'Angka akhir', 1000000, 0, 10000000, True); p.geser('Angka', 'LamaHitung', 'Lama menghitung (frame)', 45, 1, 150, True); p.huruf('Angka'); p.warna('Warna', 'Angka', nilai=PUTIH); p.tampil('Ukuran', 'Angka', 'Size', Default=.15); p.tampil('Posisi', 'Angka', 'Center')
k = c.tambah('Shadow', 'Angka_Bayangan', Input=Dari(t), ShadowOffset=(.5, .49), Softness=16., Alpha=.7); p.tutup(k).simpan()

# 14: kata per kata
p = P('SE Kata per Kata', 'Tiga kata muncul bergantian. Atur frame munculnya supaya pas dengan suara.'); c = p.c; k = None
for i, (tx, y, u, m0, w) in enumerate([('KATA', .66, .11, 0, PUTIH), ('PENTING', .50, .17, 14, EMAS), ('DI SINI', .34, .11, 28, PUTIH)]):
    t = c.tambah('TextPlus', f'Kata_{i + 1}', **dict(c.umum(), StyledText=tx, Font='Poppins', Style='Black', Size=u, Center=(.5, y), HorizontalJustificationNew=3, VerticalJustificationNew=3, Red1=w[0], Green1=w[1], Blue1=w[2]))
    z = c.tambah('Transform', f'Gerak_{i + 1}', Input=Dari(t), Pivot=Ekspresi(f'Point(Kata_{i + 1}.Center.X, Kata_{i + 1}.Center.Y)'), Center=Ekspresi('Point(0.5, 0.5+%.2f*(%s/1.777778-1))' % (y - .5, RASIO)), Size=Ekspresi('iif(time<Mulai, 0.5, 1+0.18*exp(-(time-Mulai)/2.2)*sin((time-Mulai)*0.9+1.57)-0.62*exp(-(time-Mulai)/1.3))'))
    z = c.tambah('BrightnessContrast', f'Muncul_{i + 1}', Input=Dari(z), Alpha=1, Gain=Ekspresi(f'max(0, min(1, (time-Gerak_{i + 1}.Mulai+1)/2))'))
    p.tampil(f'Kata {i + 1}', f'Kata_{i + 1}', 'StyledText'); p.geser(f'Gerak_{i + 1}', 'Mulai', f'Kata {i + 1} muncul di frame', m0, 0, 150, True); p.warna(f'Warna kata {i + 1}', f'Kata_{i + 1}', nilai=w); p.tampil(f'Ukuran kata {i + 1}', f'Kata_{i + 1}', 'Size', Default=u); p.tampil(f'Posisi kata {i + 1}', f'Kata_{i + 1}', 'Center'); k = z if k is None else gabung(c, f'Susun_{i + 1}', k, z)
k = c.tambah('Shadow', 'Bayangan', Input=Dari(k), ShadowOffset=(.5, .488), Softness=14., Alpha=.7); p.tutup(k).simpan()

open(os.path.join(KELUAR, '..', 'daftar_preset.txt'), 'w', encoding='utf-8').write('\n'.join('%s: %s' % a for a in SEMUA) + '\n')
print(len(SEMUA), 'preset ke', KELUAR)
