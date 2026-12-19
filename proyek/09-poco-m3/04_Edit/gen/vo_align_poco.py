# vo_align_poco.py script.txt vo.(mp3|wav) words.json [pins_json] - vo_align.py with the POCO M3 spoken forms added.
# The script file has one [Lnn] section per scene line, so every segment knows its scene (segment[3] = 'L01'...).
import json, sys
import vo_align
vo_align.WORDS.update({'ac': 'a se', 'gsm': 'ji es em', 'game': 'gem', 'speakernya': 'spi ker nya', 'remote': 'ri mot',
                       'xiaomi': 'syau mi', 'poco': 'po ko', 'arena': 'a re na', 'film': 'film'})
if __name__ == '__main__':
    pins = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    vo_align.run(sys.argv[1], sys.argv[2], sys.argv[3], {int(k): v for k, v in pins.items()})
