# vo_align_pixel.py naskah_pixel.txt voiceover.mp3 words.json [pins_json] - vo_align.py with the Pixel 11 Pro spoken forms.
# naskah_pixel.txt has one [Lnn] section per scene line (the Penutup is split into L13 + L14), so segment[3] = 'L01'...
import json, sys
import vo_align
vo_align.WORDS.update({'ai': 'e ai', 'ai-nya': 'e ai nya', 'game': 'gem', 'flagship': 'fleg sip', 'ram-nya': 'rem nya',
                       'ram': 'rem', 'gb': 'ji bi', 'rp1,8': 'rupiah satu koma delapan', 'rp19,6': 'rupiah sembilan belas koma enam',
                       'watt': 'wat', 'google': 'gu gel', 'hilight': 'hai lait', 'gemini': 'je mi ni', 'tensor': 'ten sor',
                       'g6': 'ji enam', 'zoomnya': 'zum nya', 'nit': 'nit', 'chip': 'cip'})
if __name__ == '__main__':
    pins = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    vo_align.run(sys.argv[1], sys.argv[2], sys.argv[3], {int(k): v for k, v in pins.items()})
