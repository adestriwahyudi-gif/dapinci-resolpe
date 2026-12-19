# mkspecs_x.py - audio plan for Xiaomi 17T Pro (adegan 1-23): normalised VO, BGM beds, SFX copies, spec_NN.json
#   python mkspecs_x.py            -> 04_Edit/audio/vo_full_norm.wav, audio/bed/*.wav, 03_Aset/audio/{bgm,sfx}/, gen/spec_NN.json
#   then: for n in 01..23: python mkaudio.py spec_NN.json   (per-scene items in 04_Edit/audio/adegan_NN/)
# BGM (storyboard): misterius 0-44.8 s, tegang from the "TAPI" hit to the lights out (75.1 s), cerah from the boom on "Xiaomi"
# (frame 2286 = 76.2 s). One big boom only. VO -14 LUFS, SFX levels: rel dB against a -9 dBFS peak (mix ~ -14 LUFS, TP ~ -1.5).
import json, os, re, shutil, subprocess
G = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(G); P = os.path.dirname(E)        # gen, 04_Edit, project
A = os.path.join(E, 'audio'); ASET = os.path.join(P, '03_Aset', 'audio'); LIB = 'D:/Video Kerja/Pustaka Audio/'
from pauses_x import newf                                                                                # pause revision
PL = json.load(open(os.path.join(G, 'pauses_x.json')))                                                 # adez 2026-12-04: jeda antar kalimat
SCP = PL['scenes']                                                                                     # [n, N_new, start_new, N_old, start_old]
PS = {int(k): v for k, v in PL['pauses'].items()}
SC = [(n, Nn, sn) for n, Nn, sn, No, so in SCP]                                                        # new timing
SN = {n: (Nn, sn, No, so) for n, Nn, sn, No, so in SCP}
nf = lambda n, f: int(round(newf(PS[n], f)))                                                           # original local frame -> new
REL = '../../03_Aset/audio/'                                                                           # src paths relative to audio/
BGM = {'mis': 'BGM/01_misteri/nokia_bgm_A_sci_fi_mystery_NoodlezStudios.mp3',
       'teg': 'BGM/02_tegang_thriller/nokia_tegang_3_action_loop_dark.mp3',
       'cer': 'BGM/06_teknologi_futuristik/teknologi_futuristik_12_better_times_are_coming_alejandro_maga_a_a_m_mixkit173.mp3'}
X = {'pop3': 'pop/pop_03_hard_pop_click_mixkit2364.mp3', 'pop5': 'pop/pop_05_dry_pop_up_notification_alert_mixkit2356.mp3',
     'pop1': 'pop/pop_01_long_pop_mixkit2358.mp3', 'msg': 'pop/pop_02_message_pop_alert_mixkit2354.mp3', 'plop': 'pop/pop_15_plop_fs447910.mp3',
     'spark7': 'magic_sparkle/magic_sparkle_07_sweeping_sparkle_presentation_mixkit2633.mp3',
     'spark3': 'magic_sparkle/magic_sparkle_03_magic_transition_sweep_present_mixkit2638.mp3',
     'ach': 'magic_sparkle/magic_sparkle_15_achievement_sparkle_fs715067.mp3',
     'ding11': 'ding_chime/ding_chime_11_correct_mp3_fs335908.mp3', 'ding12': 'ding_chime/ding_chime_12_ding_idea_mp3_fs407258.mp3',
     'wh5': 'whoosh/whoosh_05_fast_whoosh_transition_mixkit1490.mp3', 'wh3': 'whoosh/whoosh_03_arrow_whoosh_mixkit1491.mp3',
     'wh2': 'whoosh/whoosh_02_cinematic_whoosh_fast_transiti_mixkit1492.mp3', 'wh1': 'whoosh/whoosh_01_air_woosh_mixkit1489.mp3',
     'wh7': 'whoosh/whoosh_07_explainer_video_pops_whoosh_li_mixkit3005.mp3', 'wh6': 'whoosh/whoosh_06_cinematic_tunnel_reverb_woosh_mixkit1486.mp3',
     'click5': 'ui_click/ui_click_05_modern_technology_select_mixkit3124.mp3', 'click3': 'ui_click/ui_click_03_select_click_mixkit1109.mp3',
     'denied': 'ui_click/ui_click_12_access_denied_fs249300.mp3',
     'tr10': 'transisi/transisi_10_technology_transition_slide_mixkit3120.mp3', 'tr3': 'transisi/transisi_03_air_zoom_vacuum_mixkit2608.mp3',
     'zoom': 'transisi/transisi_12_quick_zoom_slow_down_fs366092.mp3',
     'beep8': 'beep_scan_hightech/beep_scan_hightech_08_high_tech_bleep_confirmation_mixkit2520.mp3',
     'beep11': 'beep_scan_hightech/beep_scan_hightech_11_scanner_beep_wav_fs202530.mp3',
     'scan': 'beep_scan_hightech/beep_scan_hightech_04_sci_fi_loading_operative_syste_mixkit2529.mp3',
     'glitch1': 'glitch/glitch_01_small_electric_glitch_mixkit2595.mp3', 'glitch9': 'glitch/glitch_09_digital_glitch_break_mixkit2951.mp3',
     'switch': 'glitch/glitch_15_flicking_a_switch_fs566176.mp3', 'rewind': 'glitch/glitch_07_glitch_sci_fi_rewind_transitio_mixkit1093.mp3',
     'hum': 'riser_swell/riser_swell_08_electric_charge_hum_mixkit3201.mp3', 'riser': 'riser_swell/riser_swell_12_riser_sound_effect_short_wav_fs685256.mp3',
     'focus': 'kamera_shutter/kamera_shutter_10_camera_auto_focus_mixkit1436.mp3', 'click_cam': 'kamera_shutter/kamera_shutter_04_classic_camera_click_mixkit1440.mp3',
     'tick': 'jam_tik_countdown/jam_tik_countdown_05_fast_wall_clock_ticking_mixkit1063.mp3',
     'win': 'benar_sukses/benar_sukses_06_correct_answer_fast_notificati_mixkit953.mp3',
     'energy': 'impact_hit/impact_hit_09_shot_light_energy_flowing_mixkit2589.mp3', 'boom': 'impact_hit/impact_hit_02_big_cinematic_impact_mixkit788.mp3',
     'thump': 'stamp/stamp_05_thump_mp3_fs683031.mp3', 'stamp2': 'stamp/stamp_02_stamp_fs362624.mp3',
     'buzz': 'error_salah/error_salah_03_game_show_wrong_answer_buzz_mixkit950.mp3', 'distort': 'error_salah/error_salah_07_vacuum_distortion_mixkit2128.mp3',
     'coins': 'uang_koin/uang_koin_07_coins_sound_mixkit2003.mp3', 'clink': 'uang_koin/uang_koin_01_clinking_coins_mixkit1993.mp3',
     'coin2': 'uang_koin/uang_koin_02_gold_coin_prize_mixkit1999.mp3', 'chaching': 'uang_koin/uang_koin_13_cha_ching_wav_fs351304.mp3',
     'scanbeep': 'uang_koin/uang_koin_14_store_scanner_beep_fs144418.mp3',
     'paper': 'kertas_halaman/kertas_halaman_03_papers_being_moved_or_wrinklin_mixkit2379.mp3',
     'page': 'kertas_halaman/kertas_halaman_02_page_turn_single_mixkit1104.mp3',
     'dhit': 'drum_roll/drum_roll_05_drum_deep_impact_mixkit563.mp3', 'bass': 'drum_roll/drum_roll_03_short_bass_hit_mixkit2299.mp3',
     'buzzphone': 'notifikasi/notifikasi_14_phone_short_buzz_fs476836.mp3'}
RISER0 = 2286 - 89                       # riser peaks ~2.97 s after its start -> starts at global 2197 (adegan 18 f130)
SFX = {  # [key, local frame, rel dB, (max dur s), (source offset s)] - frames from the scene scripts' event comments
    1: [['paper', 0, -14, 3.0], ['pop3', 3, -7], ['spark7', 5, -10, 1.2], ['wh5', 30, -9], ['clink', 58, -11, 1.0]],
    2: [['wh6', 0, -11, 1.5], ['pop3', 39, -7], ['coin2', 41, -11], ['pop5', 59, -9]],
    3: [['tr10', 0, -10], ['hum', 28, -12, 1.5], ['beep8', 46, -8], ['pop5', 53, -9]],
    4: [['pop3', 5, -8], ['ding11', 11, -11], ['wh3', 22, -10], ['pop3', 30, -8], ['click5', 46, -9]],
    5: [['glitch1', 2, -8], ['beep11', 5, -11], ['energy', 27, -10, 1.6], ['ding11', 52, -11], ['pop5', 61, -9]],
    6: [['wh2', 4, -9], ['click3', 34, -11], ['click3', 38, -11], ['click5', 41, -7], ['pop5', 43, -10]],
    7: [['pop1', 5, -8], ['page', 46, -7], ['pop3', 93, -8], ['hum', 95, -12, 1.4]],
    8: [['energy', 3, -7, 1.2], ['pop3', 9, -8], ['tick', 37, -11, 1.6], ['tick', 103, -11, 1.4], ['win', 147, -8]],
    9: [['wh5', 0, -9], ['focus', 18, -11, 1.0], ['pop3', 27, -8], ['tr10', 58, -10]],
    10: [['zoom', 8, -10, 1.4], ['beep11', 30, -10], ['ding11', 44, -9]],
    11: [['zoom', 4, -10, 1.3], ['ding11', 54, -10], ['tr3', 80, -9], ['glitch9', 104, -7], ['scan', 140, -10, 1.3], ['spark7', 153, -9, 1.2]],
    12: [['wh2', 0, -9], ['focus', 24, -10, 1.0], ['beep11', 30, -11], ['pop3', 36, -8], ['tr10', 61, -10], ['beep8', 105, -9],
         ['pop1', 126, -7], ['spark7', 128, -11, 1.0]],
    13: [['dhit', 12, -4], ['glitch1', 12, -11]],
    14: [['dhit', 0, -4, 1.8, 0.4], ['pop3', 5, -9], ['pop3', 14, -9], ['wh3', 55, -11], ['buzz', 84, -9], ['stamp2', 104, -4], ['spark3', 132, -11, 1.2]],
    15: [['wh2', 4, -10], ['pop3', 34, -8], ['denied', 48, -8], ['pop5', 80, -10], ['pop5', 84, -10], ['tick', 92, -12, 1.8], ['thump', 136, -4]],
    16: [['pop1', 6, -9], ['ding11', 46, -10], ['distort', 64, -10, 1.0], ['wh3', 80, -9], ['bass', 97, -5], ['scanbeep', 132, -10]],
    17: [['wh5', 4, -9], ['coins', 38, -11, 1.0], ['chaching', 66, -7], ['pop3', 136, -8]],
    18: [['wh1', 3, -10], ['pop5', 12, -11], ['wh5', 20, -9], ['coins', 28, -11, 1.0], ['chaching', 52, -7], ['pop3', 133, -8],
         ['riser', RISER0 - 2067, -8], ['switch', 168, -6]],
    19: [['riser', 0, -8, 1.0, round((2255 - RISER0) / 30.0, 5)], ['boom', 31, -2], ['spark7', 34, -11, 1.0], ['wh7', 44, -10]],
    20: [['boom', 0, -2, 2.2, round((74 - 31) / 30.0, 5)], ['pop3', 9, -9], ['pop3', 15, -9], ['ach', 21, -9]],
    21: [['wh1', 0, -11], ['plop', 23, -7], ['pop5', 26, -10], ['page', 34, -8]],
    22: [['spark3', 5, -10, 1.4, 0.5], ['wh6', 40, -11, 1.5], ['click_cam', 46, -6], ['pop3', 87, -8], ['pop5', 113, -9]],
    23: [['msg', 5, -8], ['msg', 18, -8], ['msg', 31, -8], ['pop3', 54, -8], ['buzzphone', 62, -10], ['rewind', 100, -8, 1.5]],
}
BOOM = SN[19][1] + nf(19, 31)            # global frame of the boom on "Xiaomi" (new timing)
RISER = BOOM - 89                        # riser peaks ~2.97 s after its start
T_TEG = (SN[13][1] + nf(13, 12)) / 30.0  # tegang starts on the "TAPI" hit (adegan 13 f12)
T_CER = BOOM / 30.0                      # cerah starts on the boom
CONT = {  # sfx that run over a scene cut: their continuation in the next scene (source offset from the new timing)
    14: ['dhit', 0, -4, 1.8, round((SN[13][0] - nf(13, 12)) / 30.0, 5)],
    19: ['riser', 0, -8, 1.0, round((SN[19][1] - RISER) / 30.0, 5)],
    20: ['boom', 0, -2, 2.2, round((SN[19][0] - nf(19, 31)) / 30.0, 5)]}


def ff(a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + a, check=True)


def beds():
    os.makedirs(os.path.join(A, 'bed'), exist_ok=True)
    mis, teg = os.path.join(ASET, 'bgm', os.path.basename(BGM['mis'])), os.path.join(ASET, 'bgm', os.path.basename(BGM['teg']))
    # misterius is 43.4 s and fades out from 40 s: loop back into its main section (16 s) with a 1 s crossfade -> 47 s bed
    o = os.path.join(A, 'bed', 'bed_misterius.wav')
    if not os.path.exists(o):
        ff(['-i', mis, '-i', mis, '-filter_complex', '[0:a]atrim=0:40,asetpts=PTS-STARTPTS[a];[1:a]atrim=16:24,asetpts=PTS-STARTPTS[b];'
            '[a][b]acrossfade=d=1:c1=tri:c2=tri,aresample=48000', '-ac', '2', o])
    # v2 (pause revision, the strengths part is now ~50 s): 0-40 s + 16-40 s + 16-30 s, crossfaded; the quieter intro
    # (0-16 s) is lifted +3 dB inside the bed so one gain fits every scene
    o = os.path.join(A, 'bed', 'bed_misterius_v2.wav')
    if not os.path.exists(o):
        ff(['-i', mis, '-i', mis, '-i', mis, '-filter_complex',
            '[0:a]atrim=0:40,asetpts=PTS-STARTPTS[a];[1:a]atrim=16:40,asetpts=PTS-STARTPTS[b];[2:a]atrim=16:30,asetpts=PTS-STARTPTS[c];'
            '[a][b]acrossfade=d=1:c1=tri:c2=tri[ab];[ab][c]acrossfade=d=1:c1=tri:c2=tri,'
            "volume='if(lt(t,15.5),1.413,if(lt(t,16.5),1.413-0.413*(t-15.5),1))':eval=frame,aresample=48000", '-ac', '2', o])
    # tegang is a 29.1 s loop: two copies with a short crossfade -> 58 s bed
    o = os.path.join(A, 'bed', 'bed_tegang.wav')
    if not os.path.exists(o):
        ff(['-i', teg, '-i', teg, '-filter_complex', '[0:a][1:a]acrossfade=d=0.08,aresample=48000', '-ac', '2', o])


def vo():
    o = os.path.join(A, 'vo_full_norm.wav')
    if os.path.exists(o): return
    src = os.path.join(P, '01_Naskah_VO', 'voiceover.mp3')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    ff(['-i', src, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true,aresample=48000'
        % (m['input_i'], m['input_tp'], m['input_lra'], m['input_thresh'], m['target_offset']), '-ar', '48000', '-ac', '2', o])


def bgm(n, N, st):
    t, d = st / 30.0, N / 30.0
    if n <= 12:
        return [['bed/bed_misterius_v2.wav', round(t, 6), -15.0, 0, round(d, 6), 0, 0.35 if n == 12 else 0]]
    if n == 13:
        a = nf(13, 12) / 30.0
        return [['bed/bed_tegang.wav', 0, -17.0, round(a, 6), round(d - a, 6), 0, 0]]
    if n <= 18:
        ln = nf(18, 186) / 30.0 if n == 18 else d              # adegan 18: fades out with the lights (f168-186)
        return [['bed/bed_tegang.wav', round(t - T_TEG, 6), -17.0, 0, round(ln, 6), 0, 0.7 if n == 18 else 0]]
    cer = REL + 'bgm/' + os.path.basename(BGM['cer'])
    if n == 19:
        a = nf(19, 31) / 30.0
        return [[cer, 0, -14.0, round(a, 6), round(d - a, 6), 0, 0]]
    return [[cer, round(t - T_CER, 6), -14.0, 0, round(d, 6), 0, 0.6 if n == 23 else 0]]


def main():
    for k in ('bgm', 'sfx'): os.makedirs(os.path.join(ASET, k), exist_ok=True)
    for src in BGM.values():
        d = os.path.join(ASET, 'bgm', os.path.basename(src))
        if not os.path.exists(d): shutil.copy(LIB + src, d)
    used = set()
    for n, N, st in SC:
        sfx = []
        ents = [list(e) for e in SFX[n] if not (n in CONT and e[0] == CONT[n][0] and e[1] == 0)]
        for e in ents: e[1] = nf(n, e[1])
        if n == 18: ents = [e for e in ents if e[0] != 'riser'] + [['riser', RISER - SN[18][1], -8]]
        if n in CONT: ents.insert(0, list(CONT[n]))
        for e in ents:
            src = X[e[0]]; fn = os.path.basename(src); used.add('SFX/' + src)
            d = os.path.join(ASET, 'sfx', fn)
            if not os.path.exists(d): shutil.copy(LIB + 'SFX/' + src, d)
            sfx.append([REL + 'sfx/' + fn] + e[1:])
        Nn, sn, No, so = SN[n]
        sp = {'n': n, 'outdir': 'jeda', 'start': round(so / 30.0, 6), 'vo_dur': round(No / 30.0, 6), 'dur': round(Nn / 30.0, 6),
              'vo_gaps': [[v, E] for w, E, f, v in PS[n]], 'vo_gain': 0, 'sfx_base': -9, 'bgm': bgm(n, N, st), 'sfx': sfx}
        json.dump(sp, open(os.path.join(G, 'spec_%02d.json' % n), 'w'))
    vo(); beds()
    json.dump(sorted(used) + ['BGM/' + v.split('BGM/')[1] for v in BGM.values()], open(os.path.join(G, 'audio_used_x.json'), 'w'), indent=0)
    print(len(used), 'sfx files,', len(SC), 'specs')


if __name__ == '__main__':
    main()
