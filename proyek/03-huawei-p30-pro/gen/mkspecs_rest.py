# mkspecs_rest.py - writes spec_04..16.json (audio plan for adegan 4-16) and copies the chosen SFX into audio/sfx
import json, os, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LIB = 'D:/Video Kerja/Pustaka Audio/SFX/'
SC = [(4, 452, 131), (5, 583, 159), (6, 742, 115), (7, 857, 186), (8, 1043, 107), (9, 1150, 170), (10, 1320, 129),
      (11, 1449, 130), (12, 1579, 228), (13, 1807, 72), (14, 1879, 134), (15, 2013, 168), (16, 2181, 149)]
MIS = 'bgm/nokia_bgm_A_sci_fi_mystery_NoodlezStudios.mp3'          # adez 2026-12-04: the old one sounded 'angker'
TEG = 'bgm/nokia_tegang_3_action_loop_dark.mp3'
CER = 'bgm/teknologi_futuristik_12_better_times_are_coming_alejandro_maga_a_a_m_mixkit173.mp3'
X = {'pop3': 'pop/pop_03_hard_pop_click_mixkit2364.mp3', 'pop5': 'pop/pop_05_dry_pop_up_notification_alert_mixkit2356.mp3',
     'pop1': 'pop/pop_01_long_pop_mixkit2358.mp3', 'spark7': 'magic_sparkle/magic_sparkle_07_sweeping_sparkle_presentation_mixkit2633.mp3',
     'spark3': 'magic_sparkle/magic_sparkle_03_magic_transition_sweep_present_mixkit2638.mp3', 'ding11': 'ding_chime/ding_chime_11_correct_mp3_fs335908.mp3',
     'ding12': 'ding_chime/ding_chime_12_ding_idea_mp3_fs407258.mp3', 'wh5': 'whoosh/whoosh_05_fast_whoosh_transition_mixkit1490.mp3',
     'wh3': 'whoosh/whoosh_03_arrow_whoosh_mixkit1491.mp3', 'wh2': 'whoosh/whoosh_02_cinematic_whoosh_fast_transiti_mixkit1492.mp3',
     'wh1': 'whoosh/whoosh_01_air_woosh_mixkit1489.mp3', 'wh7': 'whoosh/whoosh_07_explainer_video_pops_whoosh_li_mixkit3005.mp3',
     'wh6': 'whoosh/whoosh_06_cinematic_tunnel_reverb_woosh_mixkit1486.mp3', 'click5': 'ui_click/ui_click_05_modern_technology_select_mixkit3124.mp3',
     'click3': 'ui_click/ui_click_03_select_click_mixkit1109.mp3', 'denied': 'ui_click/ui_click_12_access_denied_fs249300.mp3',
     'tr10': 'transisi/transisi_10_technology_transition_slide_mixkit3120.mp3', 'tr3': 'transisi/transisi_03_air_zoom_vacuum_mixkit2608.mp3',
     'beep8': 'beep_scan_hightech/beep_scan_hightech_08_high_tech_bleep_confirmation_mixkit2520.mp3',
     'beep11': 'beep_scan_hightech/beep_scan_hightech_11_scanner_beep_wav_fs202530.mp3', 'glitch1': 'glitch/glitch_01_small_electric_glitch_mixkit2595.mp3',
     'glitch8': 'glitch/glitch_08_electric_whoosh_mixkit2596.mp3', 'hum': 'riser_swell/riser_swell_08_electric_charge_hum_mixkit3201.mp3',
     'shutter': 'kamera_shutter/kamera_shutter_03_camera_digital_shutter_mixkit1432.mp3', 'tick': 'jam_tik_countdown/jam_tik_countdown_05_fast_wall_clock_ticking_mixkit1063.mp3',
     'win': 'benar_sukses/benar_sukses_06_correct_answer_fast_notificati_mixkit953.mp3', 'energy': 'impact_hit/impact_hit_09_shot_light_energy_flowing_mixkit2589.mp3',
     'confirm': 'notifikasi/notifikasi_06_confirmation_tone_mixkit2867.mp3', 'thump': 'stamp/stamp_05_thump_mp3_fs683031.mp3',
     'buzz': 'error_salah/error_salah_03_game_show_wrong_answer_buzz_mixkit950.mp3', 'stamp2': 'stamp/stamp_02_stamp_fs362624.mp3',
     'stamp1': 'stamp/stamp_01_traditional_stamp_wav_fs470710.mp3', 'coins': 'uang_koin/uang_koin_07_coins_sound_mixkit2003.mp3',
     'clink': 'uang_koin/uang_koin_01_clinking_coins_mixkit1993.mp3', 'riser': 'riser_swell/riser_swell_12_riser_sound_effect_short_wav_fs685256.mp3',
     'boom': 'impact_hit/impact_hit_02_big_cinematic_impact_mixkit788.mp3', 'coin2': 'uang_koin/uang_koin_02_gold_coin_prize_mixkit1999.mp3',
     'drum': 'heartbeat/heartbeat_06_horror_deep_drum_heartbeat_mixkit559.mp3', 'notif5': 'notifikasi/notifikasi_05_positive_notification_mixkit951.mp3'}
SFX = {  # [key, local frame, rel dB, (max dur s), (source offset s)]
    4: [['pop3', 0, -6], ['spark7', 8, -8, 1.2], ['ding11', 30, -9], ['wh5', 54, -7], ['pop5', 62, -9], ['click5', 110, -8]],
    5: [['tr10', 0, -8], ['beep8', 30, -7], ['pop3', 64, -7], ['glitch1', 80, -6], ['wh3', 104, -9], ['hum', 116, -11, 1.8]],
    6: [['wh2', 1, -9], ['shutter', 3, -4], ['spark3', 77, -7, 1.6, 0.5], ['ding11', 90, -11]],
    7: [['pop1', 5, -7], ['hum', 20, -11, 1.2], ['glitch8', 81, -6], ['tick', 108, -10, 1.1], ['hum', 111, -12, 1.9], ['win', 168, -8]],
    8: [['pop5', 27, -9], ['wh5', 47, -7], ['energy', 70, -7, 1.2], ['confirm', 82, -10]],
    9: [['thump', 6, -3], ['wh3', 22, -9], ['denied', 61, -8], ['denied', 80, -8], ['pop5', 108, -9]],
    10: [['pop3', 4, -7], ['buzz', 24, -8], ['pop5', 48, -8], ['pop5', 88, -8]],
    11: [['pop5', 8, -9], ['pop5', 48, -8], ['stamp2', 60, -4], ['wh1', 81, -9], ['click3', 84, -12], ['click3', 91, -12], ['click3', 98, -12], ['click3', 105, -12]],
    12: [['wh5', 4, -8], ['coins', 46, -10, 1.1], ['clink', 80, -10, 1.0], ['tr3', 150, -9], ['pop3', 168, -8], ['wh5', 174, -9], ['ding12', 192, -8],
         ['riser', 162, -8]],                                     # riser builds through the dark into the reveal (continues in adegan 13)
    13: [['riser', 0, -8, 0.85, 2.2], ['boom', 23, -2], ['spark7', 26, -11, 1.0], ['wh7', 41, -9]],
    14: [['boom', 0, -2, 2.2, 1.6333], ['pop3', 4, -9], ['pop5', 33, -8], ['wh2', 68, -9], ['beep11', 76, -11], ['ding11', 118, -10]],
    15: [['coin2', 22, -10], ['pop5', 41, -9], ['pop5', 56, -9], ['wh6', 70, -11, 1.5], ['stamp1', 124, -3]],
    16: [['pop3', 36, -8], ['click5', 68, -8], ['click5', 78, -8], ['notif5', 122, -7]],
}
def bgm(n, st, dur):
    t = st / 30.0
    if n <= 8: return [[MIS, round(t + 2.0, 5), -16.0, 0, round(dur, 5), 0.01, 0.6 if n == 8 else 0.01]]
    if n <= 12:
        ln = dur if n < 12 else 59.9 - t
        return [[TEG, round(t - 38.33333, 5), -18.0, 0, round(ln, 5), 0.05 if n == 9 else 0.01, 1.6 if n == 12 else 0.01]]
    if n == 13: return [[CER, 0, -15.0, 0.76667, round(dur - 0.76667, 5), 0.02, 0.01]]
    return [[CER, round(t - 61.0, 5), -15.0, 0, round(dur, 5), 0.01, 0.8 if n == 16 else 0.01]]
os.makedirs(os.path.join(R, 'audio', 'sfx'), exist_ok=True); used = set()
for n, st, N in SC:
    sfx = []
    for e in SFX[n]:
        src = X[e[0]]; fn = os.path.basename(src); used.add(src)
        if not os.path.exists(os.path.join(R, 'audio', 'sfx', fn)): shutil.copy(LIB + src, os.path.join(R, 'audio', 'sfx', fn))
        sfx.append(['sfx/' + fn] + e[1:])
    sp = {'bgm_tag': '_b2' if n <= 12 else '', 'n': n, 'start': round(st / 30.0, 5), 'dur': round(N / 30.0, 5), 'vo_gain': 0.6, 'bgm': bgm(n, st, N / 30.0), 'sfx': sfx}
    json.dump(sp, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spec_%02d.json' % n), 'w'))
json.dump(sorted(used), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sfx_used_rest.json'), 'w'))
print(len(used), 'sfx files')
