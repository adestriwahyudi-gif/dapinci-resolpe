# potong tokoh -> ProRes 4444 (alpha lurus) + lembar periksa. python3 siap_potong.py nama klip a b tiap [dua]
import sys, time, json
sys.path.insert(0, '/tmp/efek')
from efek import *
nama, klip, a, b, tiap = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]); dua = 'dua' in sys.argv; model = 'isnet-anime' if 'anime' in sys.argv else 'isnet-general-use'
T = time.time()
S = Sumber(f'/tmp/klip/{klip}.mp4', a, b); n = int(round((b - a) * 30)); F = [S.frame(i).copy() for i in range(n)]
P = Pemotong(f'/tmp/model/{model}.onnx', 2)
M = topeng_klip(F, P, tiap, dua)
np.savez_compressed(f'/tmp/bahan2/{nama}_topeng.npz', m=(np.stack(M) * 255).astype(np.uint8))
print(nama, 'frame', n, 'nilai', [tuple(round(x, 2) for x in nilai_topeng(M[i])) for i in range(0, n, max(1, n // 6))], round(time.time() - T, 1), 'dtk')
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', '1920x1080', '-r', '30', '-i', '-', '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-qscale:v', '9', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', f'/tmp/bahan2/{nama}.mov'], stdin=subprocess.PIPE)
L = []
for i, (f, m) in enumerate(zip(F, M)):
    z = np.dstack([f, (np.clip(m, 0, 1) * 255).astype(np.uint8)]); p.stdin.write(z.tobytes())
    if i % max(1, n // 5) == 0 and len(L) < 6: L.append(cv2.resize((f * m[..., None] + np.array([80, 160, 40]) * (1 - m[..., None])).astype(np.uint8), (480, 270)))
p.stdin.close(); p.wait()
cv2.imwrite(f'/tmp/lembar/pt_{nama}.jpg', np.hstack(L), [1, 88]); print(nama, 'selesai', round(time.time() - T, 1), os.path.getsize(f'/tmp/bahan2/{nama}.mov') // 1024, 'KB')
