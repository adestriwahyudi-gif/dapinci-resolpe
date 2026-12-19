# make_srt.py - the 2-word captions as SRT, from the SAME windows the Fusion caption comps use (captions2.chunk_windows)
# caption_kopi_resolve.srt: times from the Resolve timeline start (video starts after a 60-frame gap at 01:00:02:00)
# caption_kopi_video.srt:   times from the first frame of the rendered video (for YouTube or other players)
# Times are rounded UP to the next millisecond so Resolve maps every event back to the exact same frame.
import sys, math
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from captions2 import chunk_windows
FPS, GAP = 30, 60
OUT = '/mnt/project-files/resolve-anim/assets/'


def stamp(frame):
    ms = math.ceil(frame * 1000 / FPS)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return '%02d:%02d:%02d,%03d' % (h, m, s, ms)


def write(path, offset):
    wins = chunk_windows()
    with open(path, 'w', encoding='utf-8', newline='\r\n') as f:
        for i, (a, b, s) in enumerate(wins, 1):
            f.write('%d\n%s --> %s\n%s\n\n' % (i, stamp(a + offset), stamp(b + offset), s))
    return path, len(wins)


if __name__ == '__main__':
    print(write(OUT + 'caption_kopi_resolve.srt', GAP))
    print(write(OUT + 'caption_kopi_video.srt', 0))
