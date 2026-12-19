# narration_en.py - English narration for Resolve's AI Speech Generator (adez chose English AI voice, 2026-12-01).
# Captions stay Indonesian (captions.BEATS). Each line is sized to its beat window at ~2.8 spoken words/s.
BEATS_EN = [  # (start_s, end_s, text to paste into the speech generator)
    (0.2, 4.0, 'This tiny cafe sells coffee for 150,000.'),
    (4.0, 7.0, 'Everything else costs around twenty thousand.'),
    (7.0, 11.0, 'That crazy price sits on top, in the biggest letters.'),
    (11.0, 15.0, 'Bang Jago, the cafe owner across the street, just laughed.'),
    (15.0, 19.0, '"Who pays 150,000 for one coffee?"'),
    (19.0, 23.0, 'To steal customers, he launched a ten-thousand coffee promo.'),
    (23.0, 26.0, 'One month later.'),
    (26.0, 30.0, 'The 150,000 coffee sold just three cups.'),
    (30.0, 35.0, 'Bang Jago walked in, grinning: "Your silly menu is a total flop!"'),
    (35.0, 39.0, 'Bu Rina stayed quiet and turned her screen around.'),
    (39.0, 45.0, 'Her tiny cafe was actually making twice the revenue of the cafe next door.'),
    (45.0, 51.0, 'The secret? The 25,000 coffee below it sold over a thousand cups.'),
    (51.0, 55.0, 'In business psychology, this is called the anchoring effect.'),
    (55.0, 60.0, 'Our brain uses the first number it sees as a reference point.'),
    (60.0, 66.0, 'Alone, 25,000 feels pricey. Next to 150,000, it feels cheap.'),
    (66.0, 71.0, "The priciest item isn't meant to sell. It makes the rest look cheap."),
    (71.0, 75.0, 'Bang Jago realized: the trap worked from day one.'),
]


def spoken_words(t):
    """rough count of spoken words (numbers expanded the way TTS reads them)"""
    t = t.replace('150,000', 'one hundred fifty thousand').replace('25,000', 'twenty five thousand')
    t = t.replace('-', ' ')
    return len([w for w in t.split() if any(ch.isalnum() for ch in w)])


if __name__ == '__main__':
    for a, b, t in BEATS_EN:
        n = spoken_words(t)
        print('%5.1f-%5.1f  %4.1fs window  %2d words  ~%.1fs at 2.8 w/s  %s' % (a, b, b - a, n, n / 2.8, 'OK' if n / 2.8 <= (b - a) - 0.2 else 'LONG'))
