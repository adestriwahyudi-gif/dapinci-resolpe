# naskah_komodo.py - text cards of the Komodo Short (no voice-over: the narration IS the text).
# A card = (scene, text, extra hold seconds). *word* = yellow keyword. Card time = 0.55 s + 0.25 s per word + extra.
# python3 naskah_komodo.py -> scenes.json [[scene, frames, start]], kartu.json [{i, scene, text, f0, f1 (global)}]
import json, os, re
G = os.path.dirname(os.path.abspath(__file__)) + '/'
FPS = 30
CARDS = [
    (1, 'KENAPA GIGITAN *KOMODO*', 0.15),
    (1, 'BISA BIKIN *KERBAU* TUMBANG?', 0.35),
    (2, 'PREDATOR LAIN ANDALKAN *GIGITAN KUAT*', 0.1),
    (2, 'BUAYA SEUKURAN KOMODO: *252 NEWTON*', 0.3),
    (2, 'KOMODO? CUMA *39 NEWTON*', 0.3),
    (2, '*6 KALI* LEBIH LEMAH', 0.5),
    (3, 'DULU ORANG MENGIRA', 0.0),
    (3, 'RAHASIANYA *BAKTERI* DI AIR LIURNYA', 0.2),
    (3, 'TAPI...', 0.55),
    (3, 'ITU *MITOS*.', 0.45),
    (4, 'TAHUN 2009 ILMUWAN MENEMUKAN', 0.0),
    (4, '*KELENJAR BISA* DI RAHANGNYA', 0.35),
    (4, 'BISANYA BIKIN DARAH *SUSAH MEMBEKU*', 0.15),
    (4, 'DAN TEKANAN DARAH *ANJLOK*', 0.25),
    (5, 'SENJATA KEDUA: *GIGINYA*', 0.1),
    (5, 'BERGERIGI SEPERTI *GERGAJI*', 0.2),
    (5, 'TEPI & UJUNGNYA *BERLAPIS BESI*!', 0.45),
    (6, '*GIGIT.* *TARIK.* *ROBEK.*', 0.6),
    (6, 'LUKA DALAM *+ BISA*', 0.15),
    (6, 'MANGSA MAKIN *LEMAS*', 0.25),
    (7, 'LALU KOMODO CUMA PERLU...', 0.1),
    (7, '*SABAR.*', 0.8),
    (7, 'LIDAHNYA *MENGENDUS* JEJAK MANGSA', 0.2),
    (7, 'SAMPAI MANGSANYA *TUMBANG*', 0.35),
    (8, 'KALAU *KERBAU*?', 0.15),
    (8, 'DIA SUKA BERENDAM DI *KUBANGAN KOTOR*', 0.2),
    (8, 'LUKANYA *INFEKSI* DARI SITU', 0.15),
    (8, 'BUKAN DARI LIUR KOMODO', 0.35),
    (9, 'SEKALI MAKAN BISA *80%* BERAT BADANNYA', 0.45),
    (9, 'DAN NAGA INI CUMA ADA DI *INDONESIA*', 0.25),
    (9, 'SEKITAR *3.400 EKOR* DI TN KOMODO', 0.3),
    (9, 'SEKARANG KAMU TAHU KENAPA...', 0.5),
]


def nwords(t):
    return len([w for w in re.sub(r'[*.,!?:]', ' ', t).split() if w not in ('&', '+')]) + t.count('+')


def build():
    f = 6     # a short establishing beat before the first card (visual in second 1)
    cards = []
    for i, (sc, t, extra) in enumerate(CARDS):
        d = int(round((0.55 + 0.25 * nwords(t) + extra) * FPS))
        cards.append({'i': i + 1, 'scene': sc, 'text': t, 'f0': f, 'f1': f + d}); f += d
    cards[0]['f0'] = 0
    scs = []
    for sc in sorted({c['scene'] for c in cards}):
        cs = [c for c in cards if c['scene'] == sc]
        scs.append([sc, cs[-1]['f1'] - cs[0]['f0'], cs[0]['f0']])
    return scs, cards


if __name__ == '__main__':
    scs, cards = build()
    json.dump(scs, open(G + 'scenes.json', 'w'))
    json.dump(cards, open(G + 'kartu.json', 'w'), ensure_ascii=False, indent=0)
    for s in scs: print('Adegan %02d  %4d f  (%.2f s) start %d' % (s[0], s[1], s[1] / 30.0, s[2]))
    print('total %.2f s, %d cards' % (cards[-1]['f1'] / 30.0, len(cards)))
