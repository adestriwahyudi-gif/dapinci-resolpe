# mkfinal.py - final MP4 for one video of the 4-video job (same file in every gen folder).
# Input : 04_Edit/render/<folder>_av.mov  (Resolve render: H.264 NVIDIA + 24-bit PCM audio)
# Output: <video folder>/<folder>.mp4     (video stream copied, audio -14 LUFS, limiter, AAC 320k, +faststart)
# python mkfinal.py
import json, os, re, subprocess
G = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(os.path.dirname(G)); NAME = os.path.basename(P)
SRC = os.path.join(P, '04_Edit', 'render', NAME + '_av.mov')
DST = os.environ.get('FINAL_DST') or os.path.join(P, NAME + '.mp4')   # Poco M3: FINAL_DST = Pre Post/Belum Upload/Poco M3.mp4
TARGET = -14.0; LIMIT = float(os.environ.get('FINAL_LIMIT', 0.85))   # limiter ceiling ~ -1.4 dBFS sample peak, keeps true peak under -1 dBTP


def loud(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-vn', '-af',
                        'loudnorm=I=-14:TP=-1:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    j = json.loads(re.findall(r'\{[^{}]*\}', r.stderr)[-1])
    return float(j['input_i']), float(j['input_tp'])


def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                        'stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,sample_rate,bit_rate:format=duration,size',
                        '-of', 'json', path], capture_output=True, text=True)
    return json.loads(r.stdout)


def encode(gain):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', SRC, '-map', '0:v:0', '-map', '0:a:0',
                    '-c:v', 'copy', '-af', 'volume=%.2fdB,alimiter=limit=%.3f:level=false:attack=5:release=50' % (gain, LIMIT),
                    '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-movflags', '+faststart', DST], check=True)


def main():
    i0, tp0 = loud(SRC); gain = TARGET - i0
    for _ in range(4):
        encode(gain); i1, tp1 = loud(DST)
        if abs(i1 - TARGET) <= 0.15: break
        gain += TARGET - i1
    p = probe(DST)
    v = [s for s in p['streams'] if s['codec_type'] == 'video'][0]; a = [s for s in p['streams'] if s['codec_type'] == 'audio'][0]
    print(json.dumps({'file': DST, 'src_lufs': round(i0, 2), 'src_tp': round(tp0, 2), 'gain_db': round(gain, 2),
                      'lufs': round(i1, 2), 'true_peak': round(tp1, 2), 'video': '%sx%s %s %s fps %s frames' % (
                          v['width'], v['height'], v['codec_name'], v['r_frame_rate'], v.get('nb_frames')),
                      'audio': '%s %s Hz' % (a['codec_name'], a['sample_rate']), 'duration_s': round(float(p['format']['duration']), 2),
                      'size_mb': round(int(p['format']['size']) / 1e6, 1)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
