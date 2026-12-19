# Generator grafis overlay iPhone Air Short (ProRes 4444 + alpha), pycairo
import cairo, math, json, os, subprocess, sys
import numpy as np
W, H, FPS = 1080, 1920, 30
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'aset', 'grafis')
os.makedirs(OUT, exist_ok=True)
SKY = (0.56, 0.83, 1.0); SKY2 = (0.36, 0.66, 0.98); GOLD = (0.95, 0.86, 0.66)
RED = (1.0, 0.33, 0.33); WHITE = (1, 1, 1); INK = (0.06, 0.07, 0.09); GREY = (0.70, 0.72, 0.76)
F_B, F_M, F_R = 'Poppins', 'Poppins Medium', 'Poppins'

def ease_back(t, s=1.9):
    t = min(max(t, 0), 1); t -= 1; return t * t * ((s + 1) * t + s) + 1
def ease_out(t):
    t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def font(c, size, w='B'):
    if w == 'B': c.select_font_face(F_B, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    elif w == 'M': c.select_font_face(F_M, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    else: c.select_font_face(F_R, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
def tw(c, s): return c.text_extents(s).x_advance
def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def shadow_rrect(c, x, y, w, h, r, a=0.45):
    for i in range(10, 0, -1):
        c.set_source_rgba(0, 0, 0, a * 0.06); rrect(c, x - i * 1.5, y - i * 1.5 + 10, w + i * 3, h + i * 3, r + i * 1.5); c.fill()
def text(c, s, x, y, size, col=WHITE, w='B', anchor='c', outline=9, oa=0.85):
    font(c, size, w); ex = c.text_extents(s)
    if anchor == 'c': x0 = x - ex.x_advance / 2
    elif anchor == 'r': x0 = x - ex.x_advance
    else: x0 = x
    if outline:
        c.save(); c.move_to(x0 + 3, y + 5); c.text_path(s); c.set_source_rgba(0, 0, 0, 0.35); c.fill(); c.restore()
        c.move_to(x0, y); c.text_path(s); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_rgba(0, 0, 0, oa); c.set_line_width(outline); c.stroke()
    c.move_to(x0, y); c.text_path(s); c.set_source_rgb(*col); c.fill()
    return ex.x_advance
def rich(c, parts, x, y, size, anchor='c', outline=10):
    # parts: [(text, color)]
    font(c, size, 'B'); total = sum(tw(c, p) for p, _ in parts)
    cx = x - total / 2 if anchor == 'c' else x
    for p, col in parts:
        cx += text(c, p, cx, y, size, col, 'B', 'l', outline)
def card(c, x, y, w, h, r=34, alpha=0.88, border=SKY):
    shadow_rrect(c, x, y, w, h, r)
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgba(0, 0.11, 0.12, 0.15, alpha); g.add_color_stop_rgba(1, 0.04, 0.045, 0.06, alpha)
    rrect(c, x, y, w, h, r); c.set_source(g); c.fill()
    if border:
        g2 = cairo.LinearGradient(x, y, x + w, y + h); g2.add_color_stop_rgba(0, *border, 0.95); g2.add_color_stop_rgba(1, *border, 0.25)
        rrect(c, x + 1.5, y + 1.5, w - 3, h - 3, r - 1); c.set_source(g2); c.set_line_width(3); c.stroke()
    # kilau tipis di atas
    g3 = cairo.LinearGradient(0, y, 0, y + h * 0.5); g3.add_color_stop_rgba(0, 1, 1, 1, 0.08); g3.add_color_stop_rgba(1, 1, 1, 1, 0)
    rrect(c, x + 3, y + 3, w - 6, h * 0.5, r - 3); c.set_source(g3); c.fill()
def pill(c, s, x, y, size, bg, fg=INK, padx=26, h=None):
    font(c, size, 'B'); w = tw(c, s) + padx * 2; h = h or size * 1.75
    rrect(c, x - w / 2, y - h / 2, w, h, h / 2); c.set_source_rgb(*bg); c.fill()
    text(c, s, x, y + size * 0.36, size, fg, 'B', 'c', 0)
    return w
def icon(c, kind, x, y, r, col):
    c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgb(*col); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(r * 0.24); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if kind == 'ok':
        c.move_to(x - r * 0.45, y + r * 0.02); c.line_to(x - r * 0.1, y + r * 0.38); c.line_to(x + r * 0.5, y - r * 0.35); c.stroke()
    elif kind == 'no':
        k = r * 0.38; c.move_to(x - k, y - k); c.line_to(x + k, y + k); c.move_to(x + k, y - k); c.line_to(x - k, y + k); c.stroke()
    elif kind == 'down':
        c.move_to(x, y - r * 0.45); c.line_to(x, y + r * 0.42); c.stroke(); c.move_to(x - r * 0.38, y + r * 0.08); c.line_to(x, y + r * 0.45); c.line_to(x + r * 0.38, y + r * 0.08); c.stroke()
    elif kind == 'chip':
        s = r * 0.42; c.set_line_width(r * 0.14); rrect(c, x - s, y - s, 2 * s, 2 * s, s * 0.25); c.stroke()
        for i in (-1, 0, 1):
            for (a, b, dx, dy) in ((0, -1, i, 0), (0, 1, i, 0), (-1, 0, 0, i), (1, 0, 0, i)):
                px = x + a * s + dx * s * 0.55; py = y + b * s + dy * s * 0.55
                c.move_to(px, py); c.line_to(px + a * s * 0.35, py + b * s * 0.35); c.stroke()
    elif kind == 'clock':
        c.set_line_width(r * 0.14); c.arc(x, y, r * 0.5, 0, 2 * math.pi); c.stroke()
        c.move_to(x, y); c.line_to(x, y - r * 0.32); c.move_to(x, y); c.line_to(x + r * 0.24, y + r * 0.1); c.stroke()

# ---------- tipe grafis: draw(c, f, N) ----------
def anim_frame(c, f, N, cx, cy, draw, appear=0, exit_frames=5):
    t = (f - appear) / 8.0
    if f < appear: return
    sc = 0.55 + 0.45 * ease_back(t); al = min(1, (f - appear) / 4.0)
    if f > N - exit_frames: al *= max(0, (N - f) / exit_frames); sc *= 1 - 0.04 * (1 - (N - f) / exit_frames)
    c.push_group(); c.translate(cx, cy); c.scale(sc, sc); c.translate(-cx, -cy); draw(c, f - appear); c.pop_group_to_source(); c.paint_with_alpha(al)

def g_bigtext(sp):
    lines = sp['lines']; size = sp.get('size', 150); cy = sp.get('y', 520)
    def d(c, f):
        y = cy
        for ln in lines:
            rich(c, [(p, SKY if acc else WHITE) for p, acc in ln], W / 2, y, ln[0][2] if len(ln[0]) > 2 else size); y += size * 1.05
        if sp.get('sub'):
            text(c, sp['sub'], W / 2, y - size * 0.25 + 30, 46, WHITE, 'M', 'c', 7)
    return d, (W / 2, cy)

def g_price(sp):
    x, y, w, h = 120, 1150, 840, 330
    def d(c, f):
        card(c, x, y, w, h)
        text(c, sp['label'], W / 2, y + 78, 38, GREY, 'M', 'c', 0)
        if 'old' in sp:
            ofy = y + 150
            text(c, sp['old'], W / 2, ofy, 58, GREY, 'B', 'c', 0)
            font(c, 58, 'B'); ow = tw(c, sp['old']); k = ease_out((f - 10) / 8.0)
            if f >= 10:
                c.set_source_rgb(*RED); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.move_to(W / 2 - ow / 2 - 10, ofy - 18); c.line_to(W / 2 - ow / 2 - 10 + (ow + 20) * k, ofy - 18); c.stroke()
            if f >= 16:
                k2 = ease_back((f - 16) / 8.0); c.save(); c.translate(W / 2, y + 255); c.scale(0.6 + 0.4 * k2, 0.6 + 0.4 * k2)
                text(c, sp['price'], 0, 0, 96, SKY, 'B', 'c', 0); c.restore()
            if f >= 22 and sp.get('chip'):
                pill(c, sp['chip'], x + w - 150, y - 8, 34, RED, WHITE)
        else:
            text(c, sp['price'], W / 2, y + 205, 104, WHITE, 'B', 'c', 0)
            if sp.get('sub'): text(c, sp['sub'], W / 2, y + 278, 36, GREY, 'M', 'c', 0)
    return d, (W / 2, y + h / 2)

def g_compare(sp):
    x, y, w, h = 90, 1080, 900, 440
    def d(c, f):
        card(c, x, y, w, h)
        rows = sp['rows']
        for i, (lab, val, hi) in enumerate(rows):
            if f < 6 + i * 6: continue
            ry = y + 120 + i * 150
            text(c, lab, x + 60, ry, 40, GREY if not hi else WHITE, 'M', 'l', 0)
            text(c, val, x + w - 60, ry, 62 if hi else 54, SKY if hi else GREY, 'B', 'r', 0)
            if i == 0:
                c.set_source_rgba(1, 1, 1, 0.12); c.rectangle(x + 50, ry + 50, w - 100, 2); c.fill()
        if f >= 20 and sp.get('chip'):
            k = max(0.01, ease_back((f - 20) / 8.0)); c.save(); c.translate(W / 2, y + h - 2); c.scale(k, k); pill(c, sp['chip'], 0, 0, 40, SKY, INK); c.restore()
    return d, (W / 2, y + h / 2)

def g_badge(sp):
    kind = sp['icon']; col = {'ok': SKY, 'no': RED, 'down': RED, 'chip': SKY, 'clock': SKY}[kind]
    y = sp.get('y', 1260)
    def d(c, f):
        font(c, sp.get('size', 64), 'B'); tw0 = tw(c, sp['title'])
        font(c, 38, 'M'); sw = tw(c, sp.get('sub', '')) if sp.get('sub') else 0
        w = max(tw0, sw) + 220; w = min(w, 1000); x = W / 2 - w / 2; h = 170 if not sp.get('sub') else 240
        card(c, x, y, w, h, border=col)
        icon(c, kind, x + 95, y + 85, 52, col)
        text(c, sp['title'], x + 170, y + 108, sp.get('size', 64), WHITE, 'B', 'l', 0)
        if sp.get('sub') and f >= sp.get('sub_at', 0):
            text(c, sp['sub'], x + 170, y + 180, 38, GREY, 'M', 'l', 0)
    return d, (W / 2, y + 110)

def g_battery(sp):
    x, y, w, h = 90, 1100, 900, 420
    def d(c, f):
        card(c, x, y, w, h)
        text(c, 'KAPASITAS BATERAI', W / 2, y + 80, 36, GREY, 'M', 'c', 0)
        mx = max(v for _, v, _ in sp['rows'])
        for i, (lab, v, hi) in enumerate(sp['rows']):
            ry = y + 150 + i * 130; k = ease_out((f - 6 - i * 5) / 14.0)
            text(c, lab, x + 60, ry, 36, WHITE if hi else GREY, 'M', 'l', 0)
            text(c, '{:,}'.format(v).replace(',', '.') + ' mAh', x + w - 60, ry, 44, SKY if hi else GREY, 'B', 'r', 0)
            bw = (w - 120) * (v / mx) * max(k, 0)
            rrect(c, x + 60, ry + 24, w - 120, 28, 14); c.set_source_rgba(1, 1, 1, 0.08); c.fill()
            if bw > 28:
                rrect(c, x + 60, ry + 24, bw, 28, 14); c.set_source_rgb(*(SKY if hi else GREY)); c.fill()
    return d, (W / 2, y + h / 2)

def g_score(sp):
    x, y, w, h = 140, 1130, 800, 330
    def d(c, f):
        card(c, x, y, w, h)
        icon(c, 'clock', x + 110, y + 150, 58, SKY)
        text(c, sp['big'], x + 195, y + 175, 92, WHITE, 'B', 'l', 0)
        text(c, sp['sub'], W / 2, y + 275, 34, GREY, 'M', 'c', 0)
    return d, (W / 2, y + h / 2)

def g_tag(sp):
    # price tag detail: badan tag + lubang + tali + kilau + chip 256GB
    cx, cy = W / 2, 1290; tw_, th = 820, 380
    def d(c, f):
        ang = 0.10 * math.exp(-f / 14.0) * math.cos(f / 3.2)
        c.save(); c.translate(cx - tw_ / 2 - 40, cy - 20); c.rotate(ang); c.translate(-(cx - tw_ / 2 - 40), -(cy - 20))
        x, y = cx - tw_ / 2, cy - th / 2
        # tali
        c.set_source_rgba(0.9, 0.9, 0.92, 0.9); c.set_line_width(5); c.move_to(x + 70, cy); c.curve_to(x - 40, cy - 160, x - 10, cy - 330, x + 120, cy - 420); c.stroke()
        # bayangan
        for i in range(10, 0, -1):
            c.set_source_rgba(0, 0, 0, 0.035); c.move_to(x - i * 2, cy); c.line_to(x + 110, y - i * 2 + 14); c.line_to(x + tw_ + i * 2, y - i * 2 + 14)
            c.line_to(x + tw_ + i * 2, y + th + i * 2 + 14); c.line_to(x + 110, y + th + i * 2 + 14); c.close_path(); c.fill()
        # badan tag
        c.move_to(x, cy); c.line_to(x + 110, y); c.line_to(x + tw_ - 30, y); c.arc(x + tw_ - 30, y + 30, 30, -math.pi / 2, 0)
        c.line_to(x + tw_, y + th - 30); c.arc(x + tw_ - 30, y + th - 30, 30, 0, math.pi / 2); c.line_to(x + 110, y + th); c.close_path()
        g = cairo.LinearGradient(x, y, x + tw_, y + th); g.add_color_stop_rgb(0, 0.78, 0.92, 1.0); g.add_color_stop_rgb(0.55, *SKY); g.add_color_stop_rgb(1, *SKY2)
        c.set_source(g); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(4); c.stroke()
        # garis putus dalam
        c.set_dash([14, 10]); c.set_source_rgba(1, 1, 1, 0.55); c.set_line_width(3)
        c.move_to(x + 30, cy); c.line_to(x + 122, y + 22); c.line_to(x + tw_ - 22, y + 22); c.line_to(x + tw_ - 22, y + th - 22); c.line_to(x + 122, y + th - 22); c.close_path(); c.stroke(); c.set_dash([])
        # lubang + ring logam
        c.arc(x + 70, cy, 22, 0, 2 * math.pi); c.set_source_rgb(0.85, 0.87, 0.9); c.fill(); c.arc(x + 70, cy, 13, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, 0.55); c.fill()
        # kilau
        sh = (f % 90) / 90.0 if f > 12 else 0
        if 0 < sh < 0.5:
            sx = x + (tw_ + 300) * (sh / 0.5) - 150
            c.save(); c.move_to(x, cy); c.line_to(x + 110, y); c.line_to(x + tw_, y); c.line_to(x + tw_, y + th); c.line_to(x + 110, y + th); c.close_path(); c.clip()
            gg = cairo.LinearGradient(sx - 80, 0, sx + 80, 0); gg.add_color_stop_rgba(0, 1, 1, 1, 0); gg.add_color_stop_rgba(0.5, 1, 1, 1, 0.45); gg.add_color_stop_rgba(1, 1, 1, 1, 0)
            c.set_source(gg); c.paint(); c.restore()
        # teks
        text(c, sp['label'], x + 165, y + 92, 34, INK, 'B', 'l', 0)
        ps = 104
        font(c, ps, 'B')
        while tw(c, sp['price']) > tw_ - 210 and ps > 60:
            ps -= 2; font(c, ps, 'B')
        text(c, sp['price'], x + 150, y + 225, ps, INK, 'B', 'l', 0)
        pill(c, sp['chip'], x + 290, y + 305, 34, INK, WHITE)
        text(c, sp['note'], x + tw_ - 45, y + 318, 26, (0.15, 0.2, 0.3), 'M', 'r', 0)
        c.restore()
    return d, (cx, cy)

def g_title(sp):
    def d(c, f):
        y = 560
        k = ease_out(f / 12.0)
        c.save(); c.translate(0, 30 * (1 - k))
        text(c, sp['title'], W / 2, y, 150, WHITE, 'B', 'c', 12)
        g = cairo.LinearGradient(W / 2 - 260, 0, W / 2 + 260, 0); g.add_color_stop_rgba(0, *SKY, 0); g.add_color_stop_rgba(0.5, *SKY, 1); g.add_color_stop_rgba(1, *SKY, 0)
        c.rectangle(W / 2 - 260, y + 40, 520 * k, 5); c.set_source(g); c.fill()
        if f > 8: text(c, sp['sub'], W / 2, y + 115, 46, WHITE, 'M', 'c', 8)
        c.restore()
    return d, (W / 2, 520)

def g_credit(sp):
    def d(c, f):
        text(c, sp['text'], W / 2, 92, 32, WHITE, 'M', 'c', 6, 0.7)
    return d, None

TYPES = dict(bigtext=g_bigtext, price=g_price, compare=g_compare, badge=g_badge, battery=g_battery, score=g_score, tag=g_tag, title=g_title, credit=g_credit)

def render(sp):
    N = int(round(sp['dur'] * FPS)); fn = os.path.join(OUT, sp['name'] + '.mov')
    draw, center = TYPES[sp['type']](sp)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'prores_ks', '-profile:v', '4', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0', '-qscale:v', '9', fn], stdin=subprocess.PIPE)
    last_key = None; last_buf = None
    still_from = sp.get('still_from', 40)
    for f in range(N):
        animated = f < still_from or f > N - 7 or sp['type'] == 'tag'
        key = f if animated else 'hold'
        if key == last_key and last_buf is not None:
            p.stdin.write(last_buf); continue
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); c.set_antialias(cairo.ANTIALIAS_BEST)
        if center and sp['type'] not in ('credit',):
            anim_frame(c, f, N, center[0], center[1], draw, sp.get('appear', 0))
        else:
            al = min(1, f / 5.0) * (min(1, (N - f) / 5.0) if sp['type'] != 'credit' else 1)
            c.push_group(); draw(c, f); c.pop_group_to_source(); c.paint_with_alpha(al)
        s.flush()
        a = np.ndarray((H, W, 4), np.uint8, s.get_data()).copy()  # BGRA premultiplied
        al = a[:, :, 3:4].astype(np.uint16)
        rgb = a[:, :, :3].astype(np.uint16)
        nz = al[:, :, 0] > 0
        rgb[nz] = np.minimum(255, (rgb[nz] * 255 + al[nz] // 2) // al[nz])
        out = np.empty_like(a); out[:, :, 0] = rgb[:, :, 2]; out[:, :, 1] = rgb[:, :, 1]; out[:, :, 2] = rgb[:, :, 0]; out[:, :, 3] = a[:, :, 3]
        buf = out.tobytes(); p.stdin.write(buf); last_key = key; last_buf = buf
    p.stdin.close(); p.wait()
    return fn

if __name__ == '__main__':
    specs = json.load(open(sys.argv[1]))
    only = sys.argv[2:]  # nama tertentu
    for sp in specs:
        if only and sp['name'] not in only: continue
        fn = render(sp); print('OK', sp['name'], os.path.getsize(fn) // 1024, 'KB', flush=True)
