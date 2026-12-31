# tulis ulang potongan tokoh: warna di luar siluet dikosongkan supaya file kecil. python3 kecilkan.py nama klip a b [baris_mati]
import sys; sys.path.insert(0, '/tmp/efek')
from efek import *
nama, klip, a, b = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
M = np.load(f'/tmp/bahan2/{nama}_topeng.npz')['m']; S = Sumber(f'/tmp/klip/{klip}.mp4', a, b); K = np.ones((25, 25), np.uint8)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', '1920x1080', '-r', '30', '-i', '-', '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-qscale:v', '6', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-threads', '2', f'/tmp/bahan2/{nama}_kecil.mov'], stdin=subprocess.PIPE)
for i, m in enumerate(M):
    m = m.copy(); m[m < 10] = 0; f = S.frame(i).copy(); f[cv2.dilate(m, K) == 0] = 0; p.stdin.write(np.dstack([f, m]).tobytes())
t = np.dstack([f, m]).tobytes(); [p.stdin.write(t) for _ in range(int(sys.argv[5]) if len(sys.argv) > 5 else 0)]
p.stdin.close(); p.wait(); print(nama, len(M), os.path.getsize(f'/tmp/bahan2/{nama}_kecil.mov') // 1024, 'KB')
