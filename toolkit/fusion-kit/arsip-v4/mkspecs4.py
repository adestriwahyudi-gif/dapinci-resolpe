# mkspecs4.py - audio plan for one video of the 4-video job (same file in every video's gen folder).
#   python mkspecs4.py   -> 04_Edit/audio/vo_full_norm.wav, 03_Aset/audio/{bgm,sfx}/ copies, gen/spec/spec_NN.json
#   then python mkaudio.py spec/spec_NN.json for every scene (per-scene items in 04_Edit/audio/adegan_NN/)
# Inputs: scenes.json, sfx/adegan_NN.json (written by the scene scripts), audio_plan.json (BGM segments for this video).
# VO -14 LUFS; BGM gain chosen from the measured mean level of the used section (target mean ~ -30 dBFS under the VO);
# SFX rel dB against a -9 dBFS peak (same as the Xiaomi 17T Pro mix).
import json, os, re, shutil, subprocess
G = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(G); P = os.path.dirname(E)
A = os.path.join(E, 'audio'); ASET = os.path.join(P, '03_Aset', 'audio'); LIB = 'D:/Video Kerja/Pustaka Audio/'
REL = '../../03_Aset/audio/'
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


def ff(a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + a, check=True)


def mean_db(p, ss=0.0, t=20.0):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-ss', str(ss), '-t', str(t), '-i', p, '-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return float(re.search(r'mean_volume: ([-0-9.]+)', o).group(1))


def vo():
    o = os.path.join(A, 'vo_full_norm.wav')
    if os.path.exists(o): return
    os.makedirs(A, exist_ok=True)
    src = os.path.join(P, '01_Naskah_VO', 'voiceover.mp3')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    ff(['-i', src, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true,aresample=48000'
        % (m['input_i'], m['input_tp'], m['input_lra'], m['input_thresh'], m['target_offset']), '-ar', '48000', '-ac', '2', o])


def main():
    for k in ('bgm', 'sfx'): os.makedirs(os.path.join(ASET, k), exist_ok=True)
    os.makedirs(os.path.join(G, 'spec'), exist_ok=True)
    SC = json.load(open(os.path.join(G, 'scenes.json')))
    plan = json.load(open(os.path.join(G, 'audio_plan.json')))
    st_of = {n: st for n, N, st in SC}; N_of = {n: N for n, N, st in SC}
    segs = []
    for b in plan['bgm']:
        d = os.path.join(ASET, 'bgm', os.path.basename(b['src']))
        if not os.path.exists(d): shutil.copy(LIB + b['src'], d)
        a, z = b['scenes']; t0 = st_of[a] / 30.0; t1 = (st_of[z] + N_of[z]) / 30.0
        g = b.get('target', -30.0) - mean_db(d, b.get('offset', 0), min(30.0, t1 - t0))
        segs.append(dict(b, file=REL + 'bgm/' + os.path.basename(d), t0=t0, gain=round(g, 1)))
        print('BGM', os.path.basename(d), 'scenes %d-%d gain %.1f dB' % (a, z, g))
    used = []
    for n, N, st in SC:
        t, dur = st / 30.0, N / 30.0
        bg = []
        for s in segs:
            a, z = s['scenes']
            if a <= n <= z:
                fi = s.get('fin', 0) if n == a else 0
                fo = s.get('fout', 0) if n == z else 0
                bg.append([s['file'], round(s.get('offset', 0) + t - s['t0'], 6), s['gain'], 0, round(dur, 6), fi, fo])
        sfx = []
        p = os.path.join(G, 'sfx', 'adegan_%02d.json' % n)
        for e in (json.load(open(p))['sfx'] if os.path.exists(p) else []):
            src = X[e[0]]; fn = os.path.basename(src); used.append(src)
            d = os.path.join(ASET, 'sfx', fn)
            if not os.path.exists(d): shutil.copy(LIB + 'SFX/' + src, d)
            sfx.append([REL + 'sfx/' + fn] + e[1:])
        sp = {'n': n, 'start': round(t, 6), 'dur': round(dur, 6), 'vo_gain': 0, 'sfx_base': -9, 'bgm': bg, 'sfx': sfx}
        json.dump(sp, open(os.path.join(G, 'spec', 'spec_%02d.json' % n), 'w'))
    vo()
    json.dump(sorted(set(used)), open(os.path.join(G, 'audio_used.json'), 'w'), indent=0)
    print(len(set(used)), 'sfx files,', len(SC), 'specs')


if __name__ == '__main__':
    main()
