# vo_align_oppo.py naskah_oppo.txt vo.mp3 words.json [pins_json] - vo_align.py with the Oppo A57 spoken forms.
import json, sys
import vo_align
vo_align.WORDS.update({'megapiksel': 'me ga pik sel', 'watt': 'wat', 'youtube': 'yu tub', 'speakernya': 'spi ker nya',
                       'stereo': 'ste re o', 'g35': 'ji tiga puluh lima', 'hd,': 'ha de', 'hd': 'ha de', 'game': 'gem',
                       'a57': 'a lima puluh tujuh', 'a57.': 'a lima puluh tujuh', 'oppo': 'op po', 'helio': 'he li o',
                       'ngecas': 'nge cas', 'nggak': 'ngak'})
if __name__ == '__main__':
    pins = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    vo_align.run(sys.argv[1], sys.argv[2], sys.argv[3], {int(k): v for k, v in pins.items()})
