"""efek.py - teknik dari 44 tutorial DaVinci, versi Python untuk mesin render video.

Semua frame = numpy BGR uint8 (tinggi, lebar, 3). Waktu dalam detik. Butuh: numpy, opencv-python-headless, Pillow,
fonttools (hanya jendela_huruf), onnxruntime + model isnet (hanya Pemotong). Contoh pakai: contoh.py. Penjelasan: README.md
"""
import functools
import math
import os
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS = 30
SINI = os.path.dirname(os.path.abspath(__file__))
FONT = os.environ.get('EFEK_FONT', os.path.join(SINI, 'font'))
AA = cv2.LINE_AA

# ---------- kurva gerak ----------
cl = lambda x, a=0., b=1.: a if x < a else b if x > b else x
halus = lambda u: (lambda c: c * c * (3 - 2 * c))(cl(u))                      # Ease In and Out
out_cubic = lambda u: 1 - (1 - cl(u)) ** 3                                    # bawaan untuk semua teks dan benda yang masuk
in_cubic = lambda u: cl(u) ** 3                                               # keluar layar, awal zoom
out_back = lambda u, s=1.4: (lambda v: 1 + (s + 1) * v ** 3 + s * v * v)(cl(u) - 1)   # kelewatan sedikit lalu balik (Out Back Cubic)


def campur(a, b, k):
    """a*(1-k) + b*k, k angka atau peta 0..1"""
    if np.isscalar(k):
        return cv2.addWeighted(a, 1 - k, b, k, 0)
    k = k[..., None] if k.ndim == 2 else k
    return (a * (1 - k) + b * k + .5).astype(np.uint8)


def layar(a, b, k=1.):
    """composite Screen: cahaya ditambah tanpa jebol"""
    return 255 - cv2.multiply(255 - a, 255 - cv2.convertScaleAbs(b, alpha=k), scale=1 / 255)


# ---------- kamera ----------
def bidik(fr, cx=.5, cy=.5, s=1., rot=0., dx=0., dy=0., ukuran=None, tepi=cv2.BORDER_REFLECT_101):
    """crop halus sub-piksel. (cx,cy) = titik gambar yang ada di tengah layar, s = perbesaran"""
    h, w = fr.shape[:2]
    W, H = ukuran or (w, h)
    k = s * max(W / w, H / h)
    M = cv2.getRotationMatrix2D((cx * w, cy * h), rot, k)
    M[0, 2] += W / 2 - cx * w + dx
    M[1, 2] += H / 2 - cy * h + dy
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC if k > 1.02 else cv2.INTER_LINEAR, borderMode=tepi)


def zoom_dinamis(fr, u, dari=(.5, .5, 1.), ke=(.5, .5, 1.15), kurva=halus):
    """Dynamic Zoom: kotak hijau (dari) ke kotak merah (ke), skala dihitung logaritmik supaya lajunya terasa rata"""
    e = kurva(u)
    s = dari[2] * (ke[2] / dari[2]) ** e
    b = 1. / 2 / s                                                            # jaga supaya tepi gambar tidak masuk layar
    return bidik(fr, cl(dari[0] + (ke[0] - dari[0]) * e, b, 1 - b), cl(dari[1] + (ke[1] - dari[1]) * e, b, 1 - b), s)


def goyang(fr, t, kuat=1., laju=1., overscan=1.05, seed=0):
    """Camera Shake: gerak tangan halus untuk shot diam. kuat 1 = kira-kira 6 piksel"""
    n = lambda k, f: math.sin(t * f * laju * 2.1 + k + seed) + .6 * math.sin(t * f * laju * 3.7 + k * 2.3 + seed) + .3 * math.sin(t * f * laju * 7.9 + k * 4.1)
    return bidik(fr, .5, .5, overscan, .12 * kuat * n(5, .8), 3.2 * kuat * n(1, 1.), 4.2 * kuat * n(3, 1.1))


def hentak(u, kuat=22, seed=1):
    """getaran sesaat waktu ada hantaman: (dx, dy, rot), u 0..1 sejak kejadian"""
    if not 0 <= u < 1:
        return 0., 0., 0.
    k = kuat * (1 - u) ** 2
    return k * math.sin(u * 47 + seed), k * math.sin(u * 61 + seed * 2.7), .03 * k * math.sin(u * 38 + seed)


def buram_gerak(f, t, n=8, rana=.5, fps=FPS):
    """motion blur sungguhan: rata-rata n sub-frame dalam bukaan rana (0.5 = shutter 180 derajat)"""
    if n < 2:
        return f(t)
    z = None
    for i in range(n):
        g = f(t + ((i + .5) / n - .5) * rana / fps).astype(np.float32)
        z = g if z is None else z + g
    return (z / n + .5).astype(np.uint8)


# ---------- speed ramp + slow motion ----------
def ramp(kunci, akhir, lembut=.30):
    """kunci=[(detik sumber, kecepatan), ...] kecepatan berlaku mulai detik itu, akhir = detik sumber terakhir.
    lembut = panjang peralihan (detik sumber). Hasil: (fungsi waktu video -> detik sumber, durasi video, fungsi kecepatan)"""
    s = np.arange(kunci[0][0], akhir + 1e-6, 1 / 480)
    v = np.full_like(s, math.log(kunci[0][1]))
    for (a, k), (_, k0) in zip(kunci[1:], kunci[:-1]):
        u = np.clip((s - a) / lembut + .5, 0, 1)
        v += (math.log(k) - math.log(k0)) * u * u * (3 - 2 * u)
    v = np.exp(v)
    t = np.r_[0, np.cumsum((1 / v[1:] + 1 / v[:-1]) / 2 / 480)]
    return (lambda x: float(np.interp(x, t, s))), float(t[-1]), (lambda x: float(np.interp(np.interp(x, t, s), s, v)))


_kecil = lambda z, q=2: cv2.cvtColor(cv2.resize(z, None, fx=1 / q, fy=1 / q, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)


def arus(A, B, q=2):
    """optical flow A ke B (piksel), dihitung di ukuran 1/q supaya cepat"""
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    return cv2.resize(d.calc(_kecil(A, q), _kecil(B, q), None), (A.shape[1], A.shape[0])) * q


class Sumber:
    """pembaca video maju terus; simpan beberapa frame terakhir. ambil(detik) = frame terdekat, aliran(detik) = frame antara"""

    def __init__(s, file, a=0., b=None, fps=FPS, ukuran=(1920, 1080), saring='', simpan=40):
        s.fps, s.wh, s.a, s.n, s.simpan = fps, ukuran, a, 0, simpan
        W, H = ukuran
        vf = (saring + ',' if saring else '') + f'fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase:flags=bicubic,crop={W}:{H}'
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}'] + (['-t', f'{b - a + .3:.3f}'] if b else []) + ['-i', file, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=W * H * 3)
        s.c, s.fl = {}, {}

    def frame(s, i):
        i = max(0, i)
        while i >= s.n and s.p:
            d = s.p.stdout.read(s.wh[0] * s.wh[1] * 3)
            if len(d) < s.wh[0] * s.wh[1] * 3:
                s.p.stdout.close(); s.p.wait(); s.p = None
                break
            s.c[s.n] = np.frombuffer(d, np.uint8).reshape(s.wh[1], s.wh[0], 3)
            s.n += 1
            s.c.pop(s.n - 1 - s.simpan, None)
        i = min(i, s.n - 1)
        return s.c[i if i in s.c else min(s.c)]

    def ambil(s, t):
        return s.frame(round((t - s.a) * s.fps))

    def aliran(s, t):
        """Optical Flow: bikin frame yang tidak ada di antara dua frame"""
        x = max(0., (t - s.a) * s.fps)
        i = int(x)
        k = x - i
        if k < .04 or k > .96:
            return s.frame(round(x))
        A, B = s.frame(i), s.frame(i + 1)
        if i not in s.fl:
            s.fl = {i: (arus(A, B), arus(B, A), cv2.absdiff(_kecil(A), _kecil(B)).mean())}
        f, b, beda = s.fl[i]
        if beda > 45:                                                         # potongan adegan: jangan dicampur
            return A if k < .5 else B
        Y, X = np.mgrid[0:A.shape[0], 0:A.shape[1]].astype(np.float32)
        P = cv2.remap(A, X + b[..., 0] * k, Y + b[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        Q = cv2.remap(B, X + f[..., 0] * (1 - k), Y + f[..., 1] * (1 - k), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return campur(P, Q, k)


def ramp_frame(src, peta, laju, t, rana=.5, fps=FPS, alir=True):
    """satu frame video pada waktu t: cepat = rata-rata banyak frame (blur gerak), pelan = optical flow, biasa = frame asli"""
    v = laju(t)
    if v > 1.35:
        n = int(cl(round(v * 1.6), 3, 12))
        z = np.zeros((src.wh[1], src.wh[0], 3), np.float32)
        for i in range(n):
            z += src.ambil(peta(max(0, t + ((i + .5) / n - .5) * rana / fps)))
        return (z / n + .5).astype(np.uint8)
    return src.aliran(peta(t)) if alir and v < .8 else src.ambil(peta(t))


# ---------- transisi ketukan ----------
def buram_zoom(fr, kuat, pusat=(.5, .5)):
    """Buram memancar dari satu titik, halus tanpa bayangan ganda. kuat = beda skala dalam satu rana (0.02 sampai 0.6)"""
    if kuat < .004:
        return fr
    z = fr.astype(np.float32)
    k = kuat / 2
    while k > .0025:
        s = 1 + k
        z = (z + bidik(z, pusat[0] - (pusat[0] - .5) / s, pusat[1] - (pusat[1] - .5) / s, s)) * .5
        k /= 2
    return (z + .5).clip(0, 255).astype(np.uint8)


def buram_arah(fr, px, arah=(1, 0)):
    """Buram lurus sejauh px piksel"""
    k = int(abs(px))
    if k < 3:
        return fr
    z = fr
    for q in (k, max(3, k // 2)):
        z = cv2.blur(z, (q | 1, 1) if arah[0] else (1, q | 1), borderType=cv2.BORDER_REFLECT_101)
    return z


def zoom_ketukan(A, B, u, pusat=(.5, .5), kuat=.55, lama=8, rana=.7):
    """Zoom In and Zoom Out: A(t) dan B(t) = frame. u 0..1 sepanjang transisi, potongan di u=.5, lama = jumlah frame transisi"""
    def skala(v):
        v = cl(v)
        return 1 + kuat * (in_cubic(v * 2) if v < .5 else 1 - out_cubic(v * 2 - 1))
    s = skala(u)
    fr = bidik(A if u < .5 else B, pusat[0] - (pusat[0] - .5) / s, pusat[1] - (pusat[1] - .5) / s, s)
    d = .25 / lama
    return buram_zoom(fr, abs(math.log(skala(u + d) / skala(u - d))) * 2 * rana, pusat)


def cambuk(A, B, u, arah=(1, 0), lama=9, rana=.6):
    """Whip pan: A terlempar, B datang dari arah yang sama. u 0..1, lama = 8-10 frame"""
    h, w = A.shape[:2]
    e = lambda v: (lambda c: c ** 3 / (c ** 3 + (1 - c) ** 3))(cl(v))
    g = e(u)
    panjang = w if arah[0] else h
    ax = 1 if arah[0] else 0
    maju = (arah[0] or arah[1]) > 0
    peta2 = np.concatenate([A, B] if maju else [B, A], axis=ax)
    px = (e(u + .5 / lama) - e(u - .5 / lama)) * panjang * rana
    geser = g * panjang if maju else (1 - g) * panjang
    M = np.float32([[1, 0, -geser], [0, 1, 0]]) if ax else np.float32([[1, 0, 0], [0, 1, -geser]])
    return buram_arah(cv2.warpAffine(peta2, M, (w, h), borderMode=cv2.BORDER_REFLECT), px, arah)


def riak(fr, u, pusat=(.5, .5), kuat=95., lebar=.15):
    """Drop Warp: gelombang kejut melebar dari titik pusat, u 0..1 (10-14 frame), pas sebelum/ saat hantaman"""
    if not 0 < u < 1:
        return fr
    h, w = fr.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = X - pusat[0] * w, Y - pusat[1] * h
    r = np.sqrt(dx * dx + dy * dy) + 1e-3
    R = (.35 * u + .65 * out_cubic(u)) * math.hypot(w, h) * .62
    b = lebar * w * (.6 + .6 * u)
    g = np.exp(-((r - R) / b * 2.2) ** 2) * np.sin((r - R) / b * math.pi) * kuat * (1 - u) ** .5
    return cv2.remap(fr, X - dx / r * g, Y - dy / r * g, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


# ---------- teks ----------
@functools.lru_cache(None)
def huruf(nama, ukuran):
    return ImageFont.truetype(nama if os.path.exists(nama) else os.path.join(FONT, nama + '.ttf'), int(ukuran))


@functools.lru_cache(600)
def _alfa(tx, nama, ukuran, tepi):
    f = huruf(nama, ukuran)
    p = int(ukuran * .32) + tepi + 4
    a, d = f.getmetrics()
    m = Image.new('L', (int(f.getlength(tx)) + 2 * p, a + d + 2 * p))
    ImageDraw.Draw(m).text((p, p), tx, font=f, fill=255, stroke_width=tepi)
    return np.asarray(m).astype(np.float32) / 255, p, a


#  cara masuk satu huruf/kata. u = detik sejak gilirannya. hasil: geser x,y (kali ukuran huruf), skala, putar, tembus, buram (kali ukuran)
def _naik(u, L): e = out_cubic(u / L); return 0, .55 * (1 - e), 1, 0, out_cubic(u / L), 0
def _besar(u, L): e = out_cubic(u / L); return 0, 0, max(.02, e), 0, cl(u / L * 2), 0
def _tajam(u, L): return 0, 0, 1, 0, out_cubic(u / (L * .75)), .16 * (1 - out_cubic((u - .1 * L) / (L * .9)))
def _pantul(u, L): e = out_back(u / L, 1.9); return 0, .9 * (1 - e), 1, 5 * (1 - e), cl(u / L * 3), 0
def _letup(u, L): e = out_back(u / L, 2.2); return 0, 0, max(.02, .3 + .7 * e), 0, cl(u / L * 4), 0
def _ketik(u, L): return 0, 0, 1, 0, 1. if u >= 0 else 0., 0
def _kedip(u, L): return 0, 0, 1, 0, (0. if u < 0 else .9 if u < L / 3 else .08 if u < 2 * L / 3 else 1.), 0
def _celah(u, L): return 0, 1.25 * (1 - out_cubic(u / L)), 1, 0, 1. if u >= 0 else 0., 0


#          fungsi, satuan, jeda (detik), lama (detik), acak, kotak penutup
CARA = dict(naik=(_naik, 'huruf', 2 / 30, 15 / 30, 0, 0), sebar=(_naik, 'huruf', 1 / 30, 15 / 30, 0, 0), besar=(_besar, 'huruf', 2 / 30, 15 / 30, 0, 0),
            tajam=(_tajam, 'huruf', 1.5 / 30, 13 / 30, 0, 0), fokus=(_tajam, 'huruf', 2 / 30, 20 / 30, 1, 0), pantul=(_pantul, 'huruf', 1.5 / 30, 20 / 30, 0, 0),
            kata=(_letup, 'kata', 4 / 30, 10 / 30, 0, 0), letup=(_letup, 'huruf', 1 / 30, 9 / 30, 0, 0), ketik=(_ketik, 'huruf', 1.3 / 30, .01, 0, 0),
            kedip=(_kedip, 'huruf', 2 / 30, 12 / 30, 1, 0), celah=(_celah, 'kata', 2.5 / 30, 12 / 30, 0, 1))


@functools.lru_cache(300)
def _susun(tx, nama, ukuran, jarak, satuan):
    """posisi tiap huruf/kata relatif ke awal baris, lengkap dengan kerning"""
    f = huruf(nama, ukuran)
    H = []
    if satuan == 'kata':
        i = 0
        for k in tx.split(' '):
            H.append((k, f.getlength(tx[:i]) + jarak * i)); i += len(k) + 1
    else:
        for i, c in enumerate(tx):
            if c != ' ':
                H.append((c, f.getlength(tx[:i + 1]) - f.getlength(c) + jarak * i))
    return H, f.getlength(tx) + jarak * (len(tx) - 1)


def teks(fr, t, tx, x, y, ukuran=130, cara='naik', t0=0., t1=None, font='Montserrat-Black', warna=(255, 255, 255), sorot=None, rata='c', jarak=0, jeda=None, lama=None,
         tepi=0, warna_tepi=(0, 0, 0), bayang=.6, cahaya=0., warna_cahaya=None, blur=6, seed=3, kuat=1., topeng=None):
    """tulis tx di atas fr (diubah di tempat). (x, y) = titik jangkar, y = garis dasar huruf. t0 = detik mulai masuk, t1 = detik mulai keluar.
    sorot = {kata: warna RGB}. cahaya 0..1 = glow. blur = jumlah sub-frame motion blur. topeng = peta 0..1, teks hilang di tempat bernilai 1 (teks di belakang orang)"""
    if t < t0 - .02 or not tx:
        return fr
    fn, sat, jd, lm, acak, kotak = CARA[cara]
    jd, lm = jd if jeda is None else jeda, lm if lama is None else lama
    U, lebar = _susun(tx, font, ukuran, jarak, sat)
    x0 = x - {'l': 0, 'c': lebar / 2, 'r': lebar}[rata]
    urut = np.random.default_rng(seed).permutation(len(U)) if acak else range(len(U))
    keluar = 0. if t1 is None else cl((t - t1) / .26)
    if keluar >= 1:
        return fr
    H, W = fr.shape[:2]
    pd = int(ukuran * 1.5)
    X0, X1 = int(max(0, x0 - pd)), int(min(W, x0 + lebar + pd))
    Y0, Y1 = int(max(0, y - ukuran * 1.15 - pd)), int(min(H, y + ukuran * .35 + pd))
    if X1 <= X0 or Y1 <= Y0:
        return fr
    A = np.zeros((Y1 - Y0, X1 - X0), np.float32)
    C = np.zeros((Y1 - Y0, X1 - X0, 3), np.float32) if sorot else None
    T = np.zeros_like(A) if tepi else None
    bergerak = t < t0 + jd * len(U) + lm + .05 or keluar > 0
    N = blur if bergerak else 1
    kata_ke = {}
    if sorot:
        i = 0
        for k in tx.split(' '):
            for j in range(len(k)):
                kata_ke[i + j] = k
            i += len(k) + 1
        peta = [kata_ke[i] for i, c in enumerate(tx) if c != ' '] if sat == 'huruf' else tx.split(' ')
    for s in range(N):
        ts = t + ((s + .5) / N - .5) * .5 / FPS if N > 1 else t
        for i, ((c, px), o) in enumerate(zip(U, urut)):
            u = ts - t0 - o * jd
            dx, dy, sk, rot, al, bl = fn(u, lm)
            if cara == 'sebar':
                px = lebar / 2 + (px - lebar / 2) * (.74 + .26 * out_cubic(u / lm)); dy = 0
            if u < 0 or al <= .003:
                continue
            if keluar > 0:
                e = in_cubic(cl((ts - t1) / .26)); dy -= (1.25 if kotak else .35) * e; al *= 1 if kotak else 1 - e
            for lapis, m in ((A, 0), (T, tepi)):
                if lapis is None:
                    continue
                a, p, asc = _alfa(c, font, ukuran, m)
                hh, ww = a.shape
                cxh, cyh = x0 + px + (ww - 2 * p) / 2 + dx * ukuran * kuat - X0, y - asc * .36 + dy * ukuran * kuat - Y0
                M = cv2.getRotationMatrix2D((ww / 2, p + asc - asc * .36), rot * kuat, sk)
                M[0, 2] += cxh - ww / 2; M[1, 2] += cyh - (p + asc - asc * .36)
                r = .75 * math.hypot(ww, hh) * max(sk, 1) + 4
                a0, b0, a1, b1 = int(max(0, cxh - r)), int(max(0, cyh - r)), int(min(A.shape[1], cxh + r)), int(min(A.shape[0], cyh + r))
                if a1 <= a0 or b1 <= b0:
                    continue
                M[0, 2] -= a0; M[1, 2] -= b0
                z = cv2.warpAffine(a, M, (a1 - a0, b1 - b0), flags=cv2.INTER_LINEAR)
                if bl * ukuran > .6:
                    z = cv2.GaussianBlur(z, (0, 0), bl * ukuran)
                z = z * (al / N)
                lapis[b0:b1, a0:a1] += z
                if sorot and m == 0:
                    C[b0:b1, a0:a1] += z[..., None] * np.float32(sorot.get(peta[i].strip('.,!?:'), warna)[::-1])
    if kotak:                                                                 # Reveal: huruf hanya terlihat di dalam kotak setinggi baris
        ya, yb = int(cl(y - ukuran * .98 - Y0, 0, A.shape[0])), int(cl(y + ukuran * .26 - Y0, 0, A.shape[0]))
        for q in (A, T, C):
            if q is not None:
                q[:ya] = 0; q[yb:] = 0
    if topeng is not None:
        g = 1 - topeng[Y0:Y1, X0:X1]
        A *= g
        if T is not None: T *= g
        if C is not None: C *= g[..., None]
    A = np.minimum(A, 1)
    R = fr[Y0:Y1, X0:X1].astype(np.float32)
    dasar = np.maximum(A, T) if T is not None else A
    if bayang:
        b1_ = cv2.GaussianBlur(dasar, (0, 0), ukuran * .035 + 1); b2_ = cv2.GaussianBlur(cv2.resize(dasar, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), ukuran * .16 / 4 + .5)
        b2_ = cv2.resize(b2_, (dasar.shape[1], dasar.shape[0]))
        g = np.clip(np.roll(b1_, int(ukuran * .03) + 1, 0) * .55 + np.roll(b2_, int(ukuran * .06), 0) * .75, 0, 1) * bayang
        R *= (1 - g)[..., None]
    if T is not None:
        q = np.minimum(T, 1)[..., None]; R = R * (1 - q) + np.float32(warna_tepi[::-1]) * q
    q = A[..., None]
    R = R * (1 - q) + (np.where(A[..., None] > 0, C / np.maximum(A, 1e-4)[..., None], 0) if sorot else np.float32(warna[::-1])) * q
    if cahaya:
        g = pendar(A, ukuran) * cahaya
        R = 255 - (255 - np.clip(R, 0, 255)) * (1 - np.clip(g[..., None] * np.float32((warna_cahaya or warna)[::-1]) / 255, 0, 1))
    fr[Y0:Y1, X0:X1] = np.clip(R, 0, 255).astype(np.uint8)
    return fr


def pendar(a, ukuran=120):
    """Glow tiga lapis (tipis, sedang, lebar) dari peta 0..1"""
    z = np.zeros_like(a)
    for q, sg, k in ((2, .06, .55), (4, .22, .45), (8, .65, .30)):
        b = cv2.resize(a, (max(1, a.shape[1] // q), max(1, a.shape[0] // q)), interpolation=cv2.INTER_AREA)
        z += cv2.resize(cv2.GaussianBlur(b, (0, 0), max(.6, ukuran * sg / q)), (a.shape[1], a.shape[0])) * k
    return z


def kedip_lampu(t, seed=5, laju=1., tenang=.35):
    """angka 0..1 seperti neon yang hampir mati. tenang = bagian waktu lampu menyala rata"""
    r = np.random.default_rng(int(seed * 1000 + math.floor(t * laju * 2.2)))
    if r.random() < tenang:
        return 1.
    return .35 + .65 * abs(math.sin(math.floor(t * 30) * 12.9898 + seed)) ** .5


def sinar(fr, sumber, pusat=(.5, .5), panjang=.5, kuat=.9, warna=(255, 235, 200), ambang=.25):
    """Light Rays: berkas cahaya memancar dari pusat (0..1) lewat peta terang sumber (0..1), digabung Screen"""
    h, w = fr.shape[:2]
    q = 4
    s = cv2.resize(sumber, (w // q, h // q), interpolation=cv2.INTER_AREA).astype(np.float32)
    s = np.clip((s - ambang) / (1 - ambang), 0, 1)
    c = (pusat[0] * w / q, pusat[1] * h / q)
    z = s
    for i in range(6):                                                        # tiap putaran menggandakan jumlah sampel
        k = 1 + panjang / 2 ** (i + 1)
        M = np.float32([[k, 0, c[0] * (1 - k)], [0, k, c[1] * (1 - k)]])
        z = z * .5 + cv2.warpAffine(z, M, (w // q, h // q), flags=cv2.INTER_LINEAR) * .5
    z = cv2.resize(cv2.GaussianBlur(z, (0, 0), 1.2), (w, h))[..., None] * np.float32(warna[::-1]) * kuat * 2.2
    return layar(fr, np.clip(z, 0, 255).astype(np.uint8))


def peta_teks(ukuran_layar, tx, x, y, ukuran=130, font='Montserrat-Black', rata='c', jarak=0):
    """peta 0..1 dari teks diam, untuk sinar() atau topeng"""
    W, H = ukuran_layar
    z = np.zeros((H, W, 3), np.uint8)
    teks(z, 99., tx, x, y, ukuran, 'ketik', 0., font=font, rata=rata, jarak=jarak, bayang=0)
    return z[..., 0].astype(np.float32) / 255


# ---------- video di dalam huruf ----------
@functools.lru_cache(8)
def _garis_huruf(tx, nama):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.ttLib import TTFont
    f = TTFont(nama if os.path.exists(nama) else os.path.join(FONT, nama + '.ttf'))
    gs, cm, hm, up = f.getGlyphSet(), f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm
    G, x = [], 0.
    for c in tx:
        n = cm.get(ord(c)); pen = DecomposingRecordingPen(gs); gs[n].draw(pen); K, P = [], []
        for op, a in pen.value:
            if op == 'moveTo': P = [a[0]]
            elif op == 'lineTo': P.append(a[0])
            elif op == 'qCurveTo':
                L = list(a); p0 = P[-1]
                for i in range(len(L) - 1):
                    c1 = L[i]; p1 = L[i + 1] if i == len(L) - 2 else ((L[i][0] + L[i + 1][0]) / 2, (L[i][1] + L[i + 1][1]) / 2)
                    P += [((1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * c1[0] + u * u * p1[0], (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * c1[1] + u * u * p1[1]) for u in np.linspace(0, 1, 26)[1:]]; p0 = p1
            elif op == 'curveTo':
                p0 = P[-1]; c1, c2, p1 = a
                P += [tuple((1 - u) ** 3 * p0[k] + 3 * u * (1 - u) ** 2 * c1[k] + 3 * u * u * (1 - u) * c2[k] + u ** 3 * p1[k] for k in (0, 1)) for u in np.linspace(0, 1, 40)[1:]]
            elif op in ('closePath', 'endPath'): K.append(np.float64(P) * (1, -1) / up + (x, 0))
        G.append(K); x += hm[n][0] / up
    return G, x


def jendela_huruf(latar, video, tx, u, ukuran=430, titik=None, font='Montserrat-Black', y=.5, skala=60., lubang=True, kurva=None):
    """Video di dalam huruf. u=0: huruf penuh di tengah layar berisi video, u=1: kamera menembus huruf sampai video memenuhi layar.
    titik=(nomor huruf, x 0..1, y 0..1) = tempat yang dituju di dalam huruf (harus kena batang huruf). u dibalik = judul muncul dari video"""
    H, W = latar.shape[:2]
    G, L = _garis_huruf(tx, font)
    k = kurva(u) if kurva else cl(u) ** 2.2
    s = ukuran * skala ** k
    i, a, b = titik or (len(tx) // 2, .5, .5)
    P = np.vstack(G[i]); lo, hi = P.min(0), P.max(0); fokus = lo + (hi - lo) * (a, b)
    pusat = np.float64((L / 2, -.36)); m = pusat + (fokus - pusat) * (1 - (1 - k) ** 3)         # kamera bergeser dari tengah tulisan ke titik tujuan
    z = np.zeros((H, W), np.uint8)
    for K in G:
        Q = [np.clip((p - m) * s + (W / 2, H * y), -60000, 60000) for p in K]
        if Q and any((q.max(0) > -4).all() and q.min(0)[0] < W + 4 and q.min(0)[1] < H + 4 for q in Q):
            cv2.fillPoly(z, [np.int32(q * 16) for q in Q], 255, AA, 4)
    return campur(latar, video, z.astype(np.float32) / 255) if lubang else campur(video, latar, z.astype(np.float32) / 255)


# ---------- potong tokoh (pengganti Magic Mask) ----------
class Pemotong:
    """topeng tokoh 0..1. model: isnet-anime (anime dan game kartun) atau isnet-general-use (orang, benda, game realistis)"""

    def __init__(s, model, benang=4):
        import onnxruntime as o
        q = o.SessionOptions(); q.intra_op_num_threads = benang
        s.n, s.anime = o.InferenceSession(model, q, providers=['CPUExecutionProvider']), 'anime' in os.path.basename(model)
        s.masuk = s.n.get_inputs()[0].name

    def _jalan(s, fr):
        h, w = fr.shape[:2]
        N = 1024
        k = N / max(h, w)
        a, b = round(w * k), round(h * k)
        y, x = (N - b) // 2, (N - a) // 2
        g = np.zeros((N, N, 3), np.float32)
        g[y:y + b, x:x + a] = cv2.resize(fr, (a, b), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)[..., ::-1] / 255.
        g -= (.485, .456, .406) if s.anime else (.5, .5, .5)
        m = s.n.run(None, {s.masuk: g.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0][y:y + b, x:x + a]
        return cv2.resize(np.clip(m, 0, 1), (w, h), interpolation=cv2.INTER_CUBIC)

    def __call__(s, fr, dua=True):
        """dua=True: setelah tokoh ketemu, dipotong lagi dari dekat. Lebih rapi untuk tokoh kecil, waktunya dua kali"""
        m = s._jalan(fr)
        if dua:
            Y, X = np.where(m > .35)
            H, W = m.shape
            if len(Y) > 200:
                x0, x1, y0, y1 = X.min(), X.max(), Y.min(), Y.max()
                p = int(.18 * max(x1 - x0, y1 - y0)) + 12
                x0, x1, y0, y1 = max(0, x0 - p), min(W, x1 + p), max(0, y0 - p), min(H, y1 + p)
                if (x1 - x0) * (y1 - y0) < .55 * W * H:
                    d, q = s._jalan(fr[y0:y1, x0:x1]), m[y0:y1, x0:x1]
                    (la, ya), (lb, yb) = nilai_topeng(q), nilai_topeng(d)
                    if yb > ya - .03 and lb > .6 * la:                        # dipakai hanya kalau memang lebih yakin
                        z = np.zeros_like(m)
                        z[y0:y1, x0:x1] = np.maximum(d, q * (q > .85))
                        m = z
        return tajamkan_topeng(m, fr)


def nilai_topeng(m):
    """(bagian layar 0..1, keyakinan 0..1). Keyakinan di bawah .80 = potongannya ragu-ragu: ganti frame, jangan dipakai"""
    k = m > .15
    return float((m > .5).mean()), float(m[k].mean()) if k.any() else 0.


def topeng_klip(F, P, tiap=3, dua=False):
    """topeng untuk semua frame video: model tiap n frame, di antaranya topeng digeser optical flow. F = daftar frame"""
    K = sorted({*range(0, len(F), tiap), len(F) - 1})
    M = {i: P(F[i], dua) for i in K}
    H, W = F[0].shape[:2]
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    for a, b in zip(K[:-1], K[1:]):
        for i in range(a + 1, b):
            g = 0
            for k, bobot in ((a, (b - i) / (b - a)), (b, (i - a) / (b - a))):
                f = arus(F[i], F[k], 4)
                g = g + cv2.remap(M[k], X + f[..., 0], Y + f[..., 1], cv2.INTER_LINEAR) * bobot
            M[i] = g
    return [M[i] for i in range(len(F))]


def tajamkan_topeng(m, fr, r=6, eps=2e-4):
    """guided filter: tepi topeng menempel ke tepi gambar asli"""
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; m = m.astype(np.float32); B = lambda z: cv2.boxFilter(z, -1, (2 * r + 1, 2 * r + 1))
    mg, mm = B(g), B(m); a = (B(g * m) - mg * mm) / (B(g * g) - mg * mg + eps); return np.clip((B(a) * g + B(mm - a * mg) - .06) / .88, 0, 1)


def muat(tx, font, lebar, tinggi):
    """ukuran huruf terbesar yang masih muat di lebar dan tinggi (piksel)"""
    return min(lebar / max(1, huruf(font, 200).getlength(tx)) * 200, tinggi)


def kartu_tokoh(fr, topeng, t, nama, peran='', warna=(255, 196, 40), y=.42, x=.5, ukuran=None, sisi='l', gelap=.62, garis=6, font='Montserrat-Black', font2='Montserrat-Bold', masuk=.12, pusat=None):
    """perkenalan tokoh: gambar berhenti (freeze frame), latar menggelap dan buram, nama raksasa DI BELAKANG tokoh, tokoh bergaris tepi.
    t = detik sejak berhenti. pusat = (x, y) 0..1 titik yang dituju kamera, bawaan = tengah tokoh"""
    H, W = fr.shape[:2]
    e = out_cubic(t / .45)
    m = np.clip((topeng - .12) / .5, 0, 1).astype(np.float32)                 # topeng yang ragu ditegaskan
    if pusat is None:
        Y, X = np.where(cv2.resize(m, (160, 90)) > .5)
        pusat = ((X.mean() + .5) / 160, (Y.mean() + .5) / 90) if len(X) else (.5, .5)
    s = 1 + .07 * e + .014 * t
    bt = .5 / s
    c = (cl(pusat[0], bt, 1 - bt), cl(pusat[1], bt, 1 - bt))
    c = (.5 + (c[0] - .5) * e, .5 + (c[1] - .5) * e)
    lat = cv2.resize(cv2.GaussianBlur(cv2.resize(fr, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), 5), (W, H))
    abu = cv2.cvtColor(cv2.cvtColor(lat, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    lat = cv2.convertScaleAbs(cv2.addWeighted(lat, .35, abu, .65, 0), alpha=1 - gelap)
    z = bidik(campur(fr, lat, e), *c, 1 + (s - 1) * .5)
    tk = bidik(fr, *c, s)
    mt = bidik(cv2.merge([m] * 3), *c, s, tepi=cv2.BORDER_CONSTANT)[..., 0]
    uk = ukuran or muat(nama, font, W * .9, H * .42)
    lb = huruf(font, uk).getlength(nama) / 2 + W * .035
    teks(z, t, nama, cl(W * x, min(lb, W / 2), max(W - lb, W / 2)), H * y + uk * .36, uk, 'naik', masuk, font=font, warna=warna, bayang=.4, jeda=1 / 30, lama=.4)
    if garis:
        g = (cv2.GaussianBlur(mt, (0, 0), 3) > .5).astype(np.uint8) * 255
        g = cv2.dilate(g, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * garis + 1, 2 * garis + 1)))
        g = cv2.GaussianBlur(g, (0, 0), 1.3).astype(np.float32) / 255 * e
        bay = cv2.resize(cv2.GaussianBlur(cv2.resize(g, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA), (0, 0), 4), (W, H))
        z = campur((z * (1 - .55 * bay[..., None])).astype(np.uint8), np.full_like(z, 255), g)
    z = campur(z, tk, mt)
    q = out_cubic((t - masuk - .25) / .35)
    if peran and q > 0:
        k = -1 if sisi == 'r' else 1
        xx = W * (.94 if sisi == 'r' else .06)
        w = huruf(font2, H * .042).getlength(peran) + H * .05
        a, b = sorted((int(xx), int(xx + k * w * q)))
        cv2.rectangle(z, (a, int(H * .845)), (b, int(H * .915)), warna[::-1], -1)
        teks(z, t, peran, xx + k * H * .025, H * .895, H * .042, 'celah', masuk + .4, font=font2, warna=(18, 18, 18), rata=sisi, bayang=0)
    return z


# ---------- menempel ke benda yang bergerak (Planar Tracker) ----------
def lacak(frames, kotak, mundur=False):
    """ikuti bidang datar. frames = daftar frame, kotak = 4 titik di frame pertama. Hasil: homografi tiap frame (dari frame pertama), None kalau lepas"""
    F = list(frames)[::-1] if mundur else list(frames)
    g0 = cv2.cvtColor(F[0], cv2.COLOR_BGR2GRAY); P = np.float32(kotak); H = np.eye(3); R = [H.copy()]
    kecil = lambda H_: cv2.perspectiveTransform(P[None], H_)[0]
    for f in F[1:]:
        g1 = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); m = np.zeros_like(g0); cv2.fillConvexPoly(m, np.int32(kecil(H)), 255)
        a = cv2.goodFeaturesToTrack(g0, 400, .005, 6, mask=m)
        if a is None or len(a) < 6: R.append(None); g0 = g1; continue
        b, ok, _ = cv2.calcOpticalFlowPyrLK(g0, g1, a, None, winSize=(25, 25), maxLevel=4); c, ok2, _ = cv2.calcOpticalFlowPyrLK(g1, g0, b, None, winSize=(25, 25), maxLevel=4)
        k = (ok[:, 0] == 1) & (ok2[:, 0] == 1) & (np.abs(a - c).max((1, 2)) < 1.); a, b = a[k], b[k]
        if len(a) < 6: R.append(None); g0 = g1; continue
        D, _ = cv2.findHomography(a, b, cv2.RANSAC, 2.) if len(a) >= 12 else (None, None)
        if D is None: A, _ = cv2.estimateAffinePartial2D(a, b); D = np.vstack([A, (0, 0, 1)]) if A is not None else np.eye(3)
        H = D @ H; H /= H[2, 2]; R.append(H.copy()); g0 = g1
    return R[::-1] if mundur else R


def tempel(fr, gambar, alfa, sudut, H=None, tembus=1., cara='biasa'):
    """tempel gambar (BGR) + alfa 0..1 ke 4 sudut (kiri atas, kanan atas, kanan bawah, kiri bawah) yang digeser homografi H. cara: biasa, kali, layar, overlay"""
    h, w = gambar.shape[:2]; Q = np.float32(sudut)
    if H is not None: Q = cv2.perspectiveTransform(Q[None], H)[0]
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(Q)); S = (fr.shape[1], fr.shape[0])
    g = cv2.warpPerspective(gambar, M, S, flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); a = cv2.warpPerspective(alfa.astype(np.float32), M, S) * tembus
    if cara == 'kali': g = cv2.multiply(fr, g, scale=1 / 255)
    elif cara == 'layar': g = layar(fr, g)
    elif cara == 'overlay':
        b, q = fr.astype(np.float32) / 255, g.astype(np.float32) / 255; g = (np.where(b < .5, 2 * b * q, 1 - 2 * (1 - b) * (1 - q)) * 255).astype(np.uint8)
    return campur(fr, g, a)


# ---------- gaya gambar ----------
class Gema:
    """Motion Trails / hantu: 3-4 frame terakhir membayang di belakang gerakan"""

    def __init__(s, n=4, turun=.45): s.n, s.k, s.L = n, turun, []

    def __call__(s, fr, kuat=1.):
        s.L = (s.L + [fr])[-s.n - 1:]; z = fr.astype(np.float32); b = 1.
        for i, g in enumerate(s.L[-2::-1]): k = s.k ** (i + 1) * kuat; z += g.astype(np.float32) * k; b += k
        return (z / b).astype(np.uint8)


def kaleido(fr, sudut=0., n=6, pusat=(.5, .5), s=1.2):
    """Kaleidoscope dari Mirrors: n sisi, putar lewat sudut (derajat)"""
    h, w = fr.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X -= w / 2; Y -= h / 2; r = np.hypot(X, Y) / s; a = np.arctan2(Y, X) + math.radians(sudut); q = 2 * math.pi / n; a = np.abs((a % q) - q / 2) + math.radians(sudut) * .5
    return cv2.remap(fr, (r * np.cos(a) + pusat[0] * w).astype(np.float32), (r * np.sin(a) + pusat[1] * h).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def dunia_ganda(fr, garis=.5):
    """Mirrors -90: langit jadi kota terbalik. garis = tinggi cermin 0..1"""
    h = fr.shape[0]; y = np.arange(h, dtype=np.float32) - garis * h; m = np.abs(y) + (1 - garis) * 0 + garis * h; X, Y = np.meshgrid(np.arange(fr.shape[1], dtype=np.float32), np.minimum(m, 2 * h - 2 - m)); return cv2.remap(fr, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def vhs(fr, t, kuat=1.):
    """Analog Damage: warna bergeser, garis pindai, noise, pita rusak yang lewat. Untuk kilas balik"""
    h, w = fr.shape[:2]; r = np.random.default_rng(int(t * FPS) + 7); y = np.arange(h, dtype=np.float32)
    gs = 1.6 * np.sin(y * .021 + t * 5) + .9 * np.sin(y * .17 + t * 31); p = (t * .23 % 1.3 - .15) * h; gs += 26 * np.exp(-((y - p) / 16) ** 2) * (1 + .6 * r.normal(size=h).astype(np.float32)); gs += (y > h * .972) * (30 + 14 * np.sin(y * 1.9 + t * 40))
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), y); g = cv2.remap(fr, X + gs[:, None].astype(np.float32) * kuat, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    c = cv2.cvtColor(g, cv2.COLOR_BGR2YCrCb).astype(np.float32); k = cv2.blur(cv2.resize(c[..., 1:], (w // 8, h // 2), interpolation=cv2.INTER_AREA), (3, 1)); k = cv2.resize(k, (w, h)); c[..., 1] = np.roll(k[..., 0], int(9 * kuat), 1); c[..., 2] = np.roll(k[..., 1], int(-7 * kuat), 1)
    c[..., 0] = cv2.GaussianBlur(c[..., 0], (0, 0), sigmaX=1.4 * kuat + .01, sigmaY=.3); c[..., 0] = 16 + c[..., 0] * .88; n = r.normal(0, 9 * kuat, (h // 2, w // 3)).astype(np.float32); c[..., 0] += cv2.resize(n, (w, h), interpolation=cv2.INTER_LINEAR); c[..., 0] *= (1 - .10 * kuat * (np.arange(h) % 3 == 0))[:, None]
    return cv2.cvtColor(np.clip(c, 0, 255).astype(np.uint8), cv2.COLOR_YCrCb2BGR)


def glitch(fr, t, kuat=1., seed=1):
    """Digital Glitch: potongan blok bergeser + warna pecah. Pakai 3-6 frame saja"""
    h, w = fr.shape[:2]; r = np.random.default_rng(int(t * FPS / 2) * 13 + seed); z = fr.copy(); d = int(14 * kuat); z[..., 2] = np.roll(fr[..., 2], d, 1); z[..., 0] = np.roll(fr[..., 0], -d, 1)
    for _ in range(int(11 * kuat)):
        y, b = int(r.integers(0, h - 10)), int(r.integers(8, h // 9)); z[y:y + b] = np.roll(z[y:y + b], int(r.normal(0, 90 * kuat)), 1)
    return z


def kilat(fr, u, kuat=1.):
    """kedip putih 3-4 frame di titik hantam, u 0..1"""
    k = kuat * (1 - cl(u)) ** 2; return cv2.addWeighted(fr, 1 - .75 * k, np.full_like(fr, 255), .75 * k, 0) if 0 <= u < 1 else fr


def sorot_orang(fr, topeng, gelap=.45, buram=0., abu=.5):
    """Power Window / Depth Map versi praktis: di luar tokoh lebih gelap, kurang warna, boleh buram"""
    b = cv2.GaussianBlur(fr, (0, 0), buram) if buram else fr; g = cv2.cvtColor(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); b = cv2.convertScaleAbs(cv2.addWeighted(b, 1 - abu, g, abu, 0), alpha=1 - gelap)
    m = cv2.GaussianBlur(topeng.astype(np.float32), (0, 0), 1.2); return campur(b, fr, m)


# ---------- tulis file ----------
def tulis(file, n, f, fps=FPS, ukuran=(1920, 1080), crf=16, suara=None):
    """render n frame dari f(i) ke mp4 bt709"""
    a = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{ukuran[0]}x{ukuran[1]}', '-r', str(fps), '-i', '-'] + (['-i', suara, '-c:a', 'aac', '-b:a', '192k', '-shortest'] if suara else [])
    p = subprocess.Popen(a + ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', file], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(np.ascontiguousarray(f(i)).tobytes())
    p.stdin.close()
    assert p.wait() == 0, file
