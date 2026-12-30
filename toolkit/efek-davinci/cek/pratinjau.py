# pratinjau.py: sambung render cek dari Resolve (960x540) menjadi satu film utuh + suara acuan, untuk ditonton di HP
import cv2, subprocess, sys
D = '/tmp/pc/Trailer Channel/9 Hasil Render/_cek/'
AWAL = {1: 0, 2: 240, 3: 540, 4: 780, 5: 1027, 6: 1290, 7: 1500, 8: 1800, 9: 2040, 11: 462, 12: 1196, 14: 1930, 15: 2160, 16: 1416, 17: 1930, 18: 2155}
SUSUN = [(1, 0, 240), (2, 240, 462), (11, 462, 704), (3, 704, 780), (4, 780, 1027), (5, 1027, 1196), (12, 1196, 1232), (5, 1232, 1290), (6, 1290, 1500), (7, 1500, 1800), (8, 1800, 1930), (17, 1930, 1952), (14, 1952, 2100), (9, 2100, 2155), (18, 2155, 2260)]
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '960x540', '-r', '30', '-i', '-', '-i', '/tmp/musik/campur_uji.wav', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sys.argv[1]], stdin=subprocess.PIPE)
n = 0
for c, a, b in SUSUN:
    v = cv2.VideoCapture(D + 'cek_%d.mp4' % c); i = 0
    while i < a - AWAL[c]: v.grab(); i += 1
    for f in range(a, b):
        ok, g = v.read(); assert ok, (c, f); p.stdin.write(g.tobytes()); n += 1
for k in range(1, 21): p.stdin.write(cv2.warpAffine(g, cv2.getRotationMatrix2D((480, 216), 0, 1 + .0003 * k), (960, 540), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes()); n += 1   # 20 frame terakhir: gambar logo diteruskan pelan
p.stdin.close(); p.wait(); print('frame', n)
