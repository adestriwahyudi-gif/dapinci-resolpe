# fus.py: penulis berkas .comp Fusion untuk judul dan efek asli DaVinci Resolve (landscape 1920x1080, 30 fps)
# Semua judul memakai Text+ + Follower (animasi per huruf) persis seperti di playlist, jadi teks, warna, dan waktunya bisa diubah di Resolve.
import re

W, H, FPS = 1920, 1080, 30


def q(s):
    return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'


def n(v):
    if isinstance(v, bool): return '1' if v else '0'
    return ('%.6f' % float(v)).rstrip('0').rstrip('.') or '0'


class Id(str): pass                                                           # FuID


class Dari:                                                                    # sambungan node
    def __init__(s, alat, keluar='Output'): s.alat, s.keluar = alat, keluar


class Ekspresi(str): pass


class Kunci:
    """kunci angka [(frame, nilai)]. cara: linear, halus, out (Out Cubic), masuk (In Cubic), back (Out Back)"""
    def __init__(s, k, cara='out'): s.k, s.cara = sorted((int(round(a)), float(b)) for a, b in k), cara


class Poli(dict):
    """bentuk pena beranimasi untuk PolylineMask: {frame: [(x, y), ...]}, x y 0..1 dari kiri bawah, jumlah titik harus sama di semua kunci"""


class Titik2:
    """kunci titik (x, y) lewat dua lengkung (XYPath)"""
    def __init__(s, k, cara='out'): s.x, s.y = Kunci([(a, b[0]) for a, b in k], cara), Kunci([(a, b[1]) for a, b in k], cara)


GAGANG = {'linear': (1 / 3, 1 / 3, 2 / 3, 2 / 3), 'halus': (.42, 0., .58, 1.), 'out': (.18, .62, .42, 1.), 'masuk': (.58, 0., .82, .38), 'back': (.2, .85, .4, 1.35), 'diam': (0., 0., 1., 0.)}


def lengkung(nama, a, skala=1.):
    B = []
    K = [(t * skala, v) for t, v in a.k]
    if a.cara == 'lancar':
        d = [(K[i + 1][1] - K[i][1]) / (K[i + 1][0] - K[i][0]) for i in range(len(K) - 1)]
        m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, len(d))] + [d[-1]]
        for i, (t, v) in enumerate(K):
            o = [n(v)]
            if i: h = (t - K[i - 1][0]) / 3; o.append('LH = { %s, %s }' % (n(t - h), n(v - m[i] * h)))
            if i < len(K) - 1: h = (K[i + 1][0] - t) / 3; o.append('RH = { %s, %s }' % (n(t + h), n(v + m[i] * h)))
            B.append('[%s] = { %s }' % (n(t), ', '.join(o)))
        return '%s = BezierSpline { SplineColor = { Red = 255, Green = 128, Blue = 0 }, NameSet = true, KeyFrames = { %s } },\n' % (nama, ', '.join(B))
    x1, y1, x2, y2 = GAGANG[a.cara]
    for i, (t, v) in enumerate(K):
        o = [n(v)]
        if i:
            t0, v0 = K[i - 1]; o.append('LH = { %s, %s }' % (n(t0 + (t - t0) * x2), n(v0 + (v - v0) * y2)))
        if i < len(K) - 1:
            t2, v2 = K[i + 1]; o.append('RH = { %s, %s }' % (n(t + (t2 - t) * x1), n(v + (v2 - v) * y1)))
        if a.cara == 'linear': o.append('Flags = { Linear = true }')
        B.append('[%s] = { %s }' % (n(t), ', '.join(o)))
    return '%s = BezierSpline { SplineColor = { Red = 255, Green = 128, Blue = 0 }, NameSet = true, KeyFrames = { %s } },\n' % (nama, ', '.join(B))


class Comp:
    def __init__(s, frame, w=W, h=H, skala=1.):
        """skala = frame sumber / frame timeline. Comp di klip yang diperlambat, dipercepat, atau beda fps berjalan memakai frame SUMBER, jadi semua kunci ikut dikali skala"""
        s.n, s.w, s.h, s.alat, s.tambahan, s.grup, s.buka, s.skala = int(round(frame * skala)), w, h, [], [], None, {}, float(skala)

    def g(s, nama): s.grup = nama and re.sub(r'\W', '_', nama)

    def tambah(s, jenis, nama, **masuk):
        nama = re.sub(r'\W', '_', nama); ada = {a[0] for a in s.alat}; d, i = nama, 2
        while nama in ada: nama = f'{d}_{i}'; i += 1
        s.alat.append((nama, jenis, masuk, s.grup))
        return nama

    def umum(s): return dict(GlobalIn=0, GlobalOut=s.n - 1, UseFrameFormatSettings=0, Width=s.w, Height=s.h, Depth=2)

    def tampil(s, grup, label, alat, masukan):
        """munculkan satu pengaturan di Inspector halaman Edit"""
        s.buka.setdefault(re.sub(r'\W', '_', grup), []).append((label, alat, masukan))

    def nilai(s, alat, k, v):
        if isinstance(v, Dari): return 'Input { SourceOp = %s, Source = %s, }' % (q(v.alat), q(v.keluar))
        if isinstance(v, Kunci):
            m = alat + re.sub(r'\W', '', k); s.tambahan.append(lengkung(m, v, s.skala)); return 'Input { SourceOp = %s, Source = "Value", }' % q(m)
        if isinstance(v, Titik2):
            m = alat + re.sub(r'\W', '', k)
            s.tambahan.append(lengkung(m + 'X', v.x, s.skala)); s.tambahan.append(lengkung(m + 'Y', v.y, s.skala))
            s.tambahan.append('%s = XYPath { ShowKeyPoints = false, DrawMode = "ModifyOnly", Inputs = { X = Input { SourceOp = "%sX", Source = "Value", }, Y = Input { SourceOp = "%sY", Source = "Value", }, }, },\n' % (m, m, m))
            return 'Input { SourceOp = %s, Source = "Value", }' % q(m)
        if isinstance(v, Poli):
            m = alat + re.sub(r'\W', '', k); B = []
            for i, (t, P) in enumerate(sorted(v.items())):
                T = ', '.join('{ Linear = true, X = %s, Y = %s }' % (n(x - .5), n(y - .5)) for x, y in P)
                B.append('[%s] = { %d, Flags = { Linear = true, LockedY = true }, Value = Polyline { Closed = true, Points = { %s } } }' % (n(t * s.skala), i, T))
            s.tambahan.append('%s = BezierSpline { SplineColor = { Red = 173, Green = 255, Blue = 47 }, NameSet = true, KeyFrames = { %s } },\n' % (m, ', '.join(B)))
            return 'Input { SourceOp = %s, Source = "Value", }' % q(m)
        if isinstance(v, Ekspresi): return 'Input { Expression = %s, }' % q(re.sub(r'\btime\b', '(time/%s)' % n(s.skala), v) if s.skala != 1 else v)
        if isinstance(v, Id): return 'Input { Value = FuID { %s }, }' % q(v)
        if isinstance(v, str): return 'Input { Value = %s, }' % q(v)
        if isinstance(v, (tuple, list)): return 'Input { Value = { %s }, }' % ', '.join(n(x) for x in v)
        return 'Input { Value = %s, }' % n(v)

    def _tulis(s, a, i, tab):
        nama, jenis, masuk, _ = a
        kunci = lambda k: k if re.match(r'^[A-Za-z_]\w*$', k) else '["%s"]' % k
        isi = ''.join('%s\t\t%s = %s,\n' % (tab, kunci(k), s.nilai(nama, k, v)) for k, v in masuk.items())
        info = '' if jenis in ('StyledTextFollower',) else '%s\tViewInfo = OperatorInfo { Pos = { %d, %d } },\n' % (tab, 110 * (i % 9), 49 * (i // 9) + 33)
        return '%s%s = %s {\n%s\tNameSet = true,\n%s\tInputs = {\n%s%s\t},\n%s%s},\n' % (tab, nama, jenis, tab, tab, isi, tab, info, tab)

    def teks(s, keluar):
        urut = []
        for a in s.alat:
            if a[3] and a[3] not in urut: urut.append(a[3])
        atas = ''.join(s._tulis(a, i, '\t\t') for i, a in enumerate(s.alat) if not a[3])
        badan = ''
        for gi, gn in enumerate(urut):
            A = [a for a in s.alat if a[3] == gn]
            dalam = ''.join(s._tulis(a, i, '\t\t\t\t') for i, a in enumerate(A))
            buka = ''.join('\t\t\t\tInput%d = InstanceInput { SourceOp = %s, Source = %s, Name = %s, },\n' % (j + 1, q(al), q(ms), q(lb)) for j, (lb, al, ms) in enumerate(s.buka.get(gn, [])))
            akhir = [a[0] for a in A if a[1] != 'StyledTextFollower'][-1]
            badan += ('\t\t%s = GroupOperator {\n\t\t\tNameSet = true,\n\t\t\tInputs = ordered() {\n%s\t\t\t},\n\t\t\tOutputs = {\n\t\t\t\tMainOutput1 = InstanceOutput { SourceOp = %s, Source = "Output", },\n\t\t\t},\n'
                      '\t\t\tViewInfo = GroupInfo { Pos = { %d, 0 }, Flags = { AllowPan = false, AutoSnap = true, RemoveRouters = true }, Size = { 220, 120, 110, 22 }, Direction = "Horizontal", PipeStyle = "Direct", Scale = 1, Offset = { 0, 0 } },\n'
                      '\t\t\tTools = ordered() {\n%s\t\t\t},\n\t\t},\n') % (gn, buka, q(akhir), 160 * (gi + 1), dalam)
        return ('Composition {\n\tCurrentTime = 0,\n\tRenderRange = { 0, %d },\n\tGlobalRange = { 0, %d },\n\tVersion = "DaVinci Resolve Studio 21.1.0.0014",\n\tTools = {\n' % (s.n - 1, s.n - 1)
                + atas + badan + ''.join('\t\t' + t for t in s.tambahan)
                + '\t\tMediaOut1 = MediaOut {\n\t\t\tInputs = { Index = Input { Value = "0", }, Input = Input { SourceOp = %s, Source = "Output", }, },\n\t\t\tViewInfo = OperatorInfo { Pos = { %d, 33 } },\n\t\t},\n' % (q(keluar), 160 * (len(urut) + 2))
                + '\t},\n\tPrefs = { Comp = { FrameFormat = { Width = %d, Height = %d, Rate = %d, DepthFull = 3, }, }, },\n}\n' % (s.w, s.h, FPS))

    def simpan(s, file, keluar):
        open(file, 'w', encoding='utf-8').write(s.teks(keluar)); return file


# ---------- judul Text+ dengan Follower ----------
URUT = dict(kiri=0, kanan=1, tengah_keluar=2, luar_ke_tengah=3, acak=4, acak_penuh=5)   # terbukti di Resolve 21.1 (7 = Automatic)


FX = 'ofx.com.blackmagicdesign.resolvefx.'


def media(c, nama='MediaIn1'):
    """gambar dari klip timeline"""
    c.alat.append((nama, 'MediaIn', dict(Layer='0'), None)); return nama


def ramp_asli(c, sumber, kunci, alir=True):
    """speed ramp asli Fusion: kunci = [(frame timeline, frame sumber)]. Kurvanya bisa digeser di Spline"""
    if alir: sumber = c.tambah('Dimension.OpticalFlow', 'Ramp_AliranOptik', Input=Dari(sumber))
    return c.tambah('TimeStretcher', 'Ramp_Waktu', Input=Dari(sumber), SourceTime=Kunci(kunci, 'lancar'), InterpolateBetweenFrames=2 if alir else 1)


def beku(c, sumber, frame=0):
    """freeze frame di dalam Fusion: gambar diam, tetapi waktu comp tetap jalan (jadi animasi lain tetap bergerak)"""
    return c.tambah('TimeStretcher', 'Freeze_Frame', Input=Dari(sumber), SourceTime=float(frame), InterpolateBetweenFrames=0)


def judul(c, nama, tx, cara='naik', x=.5, y=.5, ukuran=.12, warna=(1, 1, 1), font='Poppins', gaya='Black', rata=0, mulai=0, keluar=None, jeda=None, lama=None, urut=None,
          jarak=None, bayang=.55, garis=None, cahaya=0., warna_cahaya=None, alpha=1., sudut=None, buram=True, spasi_baris=None, zoom=None):
    """satu judul dalam satu Group. mulai/keluar = frame. rata -1 kiri, 0 tengah, 1 kanan. y ukur dari bawah (cara Fusion). Hasil: nama node terakhir"""
    lama_d = dict(naik=15, sebar=16, besar=14, tajam=14, fokus=14, pantul=20, kata=10, celah=12, ketik=1, kedip=15, letup=9, diam=1)[cara]
    jeda_d = dict(naik=2, sebar=1.4, besar=2, tajam=1.5, fokus=1.5, pantul=2.4, kata=2, celah=1.2, ketik=2, kedip=3, letup=1.6, diam=0)[cara]
    L = lama or lama_d; J = jeda_d if jeda is None else jeda
    a, z = mulai, mulai + L
    s0, s1 = (keluar, keluar + max(5, L // 2)) if keluar is not None else (None, None)
    ki = lambda awal, akhir, cr='out': Kunci([(a, awal), (z, akhir)] + ([(s0, akhir), (s1, awal)] if s0 and s0 > z else []), cr)
    pudar = lambda k=.6: Kunci([(a, 0), (a + max(1, round(L * k)), alpha)] + ([(s0, alpha), (s1, 0)] if s0 and s0 > a + L * k else []), 'halus')
    F = dict(Order=URUT[urut] if urut else (4 if cara in ('fokus', 'kedip') else 0), DelayType=1, Delay=J, Text=tx)
    if cara == 'naik': F.update(CharacterOffset=Titik2([(a, (0, -.3)), (z, (0, 0))] + ([(s0, (0, 0)), (s1, (0, .2))] if s0 and s0 > z else [])), Opacity1=pudar())
    elif cara == 'sebar': F.update(CharacterSpacing=ki(1.4, 1.), Opacity1=pudar(.7), DelayByCharacterPosition=0)
    elif cara == 'besar': F.update(CharacterSizeX=ki(.01, 1), CharacterSizeY=ki(.01, 1), Opacity1=pudar(.4))
    elif cara == 'letup': F.update(CharacterSizeX=ki(.2, 1, 'back'), CharacterSizeY=ki(.2, 1, 'back'), Opacity1=pudar(.3))
    elif cara in ('tajam', 'fokus'): F.update(Opacity1=pudar(.75), SoftnessX1=ki(18, 0), SoftnessY1=ki(18, 0), SoftnessOnFillColorToo1=1)
    elif cara == 'pantul': F.update(CharacterOffset=Titik2([(a, (0, .34)), (z, (0, 0))] + ([(s0, (0, 0)), (s1, (0, .34))] if s0 and s0 > z else []), 'back'), CharacterAngleZ=ki(9, 0, 'back'), Opacity1=pudar(.35))
    elif cara == 'kata': F.update(WordSizeX=ki(.05, 1, 'back'), WordSizeY=ki(.05, 1, 'back'), Opacity1=pudar(.3))
    elif cara == 'celah': F.update(CharacterOffset=Titik2([(a, (0, -1.25)), (z, (0, 0))] + ([(s0, (0, 0)), (s1, (0, 1.25))] if s0 and s0 > z else [])))
    elif cara == 'ketik': F.update(Opacity1=Kunci([(a, 0), (a + 1, alpha)] + ([(s0, alpha), (s0 + 1, 0)] if s0 else []), 'linear'))
    elif cara == 'kedip': F.update(Opacity1=Kunci([(a, 0), (a + 4, .9), (a + 8, .06), (a + 13, alpha)] + ([(s0, alpha), (s0 + 4, 0)] if s0 else []), 'linear'))
    c.g(nama)
    f = c.tambah('StyledTextFollower', nama + '_Follower', **F)
    T = dict(c.umum(), StyledText=Dari(f, 'StyledText'), Font=font, Style=gaya, Size=ukuran, Center=(x, y), HorizontalLeftCenterRight=rata, HorizontalJustificationNew=3, VerticalJustificationNew=3,
             Red1=warna[0], Green1=warna[1], Blue1=warna[2])
    if buram: T.update(MotionBlur=1, Quality=8, ShutterAngle=180)
    if jarak: T['CharacterSpacing'] = jarak
    if spasi_baris: T['LineSpacing'] = spasi_baris
    if garis: T.update(Enabled2=1, ElementShape2=1, Thickness2=garis[0], Red2=garis[1][0], Green2=garis[1][1], Blue2=garis[1][2])
    if sudut: T['AngleZ'] = sudut
    if zoom: T['Size'] = Kunci([(0, ukuran), (c.n - 1, ukuran * zoom)], 'linear')
    t = c.tambah('TextPlus', nama + '_Teks', **T)
    c.tampil(nama, 'Teks', f, 'Text'); c.tampil(nama, 'Font', t, 'Font'); c.tampil(nama, 'Gaya', t, 'Style')
    if not zoom: c.tampil(nama, 'Ukuran', t, 'Size')
    c.tampil(nama, 'Posisi', t, 'Center'); c.tampil(nama, 'Jeda antar huruf (frame)', f, 'Delay')
    for w in ('Red1', 'Green1', 'Blue1'): c.tampil(nama, {'R': 'Merah', 'G': 'Hijau', 'B': 'Biru'}[w[0]], t, w)
    k = t
    if cara == 'celah':                                                        # jendela sempit: huruf muncul dari garis
        m = c.tambah('RectangleMask', nama + '_Celah', MaskWidth=c.w, MaskHeight=c.h, PixelAspect=(1, 1), UseFrameFormatSettings=0, ClippingMode=Id('None'), Center=(.5, y), Width=2., Height=ukuran * 1.35 * c.w / c.h * .56, SoftEdge=.0015)
        k = c.tambah('Transform', nama + '_Potong', Input=Dari(k), EffectMask=Dari(m, 'Mask'))
        b = c.tambah('Background', nama + '_Kosong', **dict(c.umum(), TopLeftAlpha=0))
        k = c.tambah('Merge', nama + '_Isi', Background=Dari(b), Foreground=Dari(t), EffectMask=Dari(m, 'Mask'), PerformDepthMerge=0)
    if cahaya:
        G = dict(Input=Dari(k), Threshold=0., Gain=cahaya, XGlowSize=60., Blend=1.)
        k = c.tambah('SoftGlow', nama + '_Cahaya', **G)
    if bayang:
        k = c.tambah('Shadow', nama + '_Bayangan', Input=Dari(k), ShadowOffset=(.5, .488), Softness=14., Alpha=bayang)
    c.g(None)
    return k
