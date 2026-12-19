# latar_oppo.py - living background plan for the OPPO A57 Short (adez 2026-12-06 rule: no empty backgrounds).
# Real Mixkit footage from D:\Video Kerja\Pustaka Footage (Mixkit free licence, no attribution), cut per scene into
# 540x960 JPG sequences by mklatar_oppo.py (04_Edit/latar/aNN_<layer>/f_0000.jpg ...), loaded by Op.latar() under the
# navy blueprint grid. Layers: plate (dimmed, tinted far background), dust (particles, Screen).
CLIPS = {
    'bokeh_kota': ('Hook/03_partikel_bokeh/partikel_bokeh_01_vertical_video_of_bokeh_defocused_V_mixkit44694.mp4', 'V'),
    'bokeh_warna': ('Hook/03_partikel_bokeh/partikel_bokeh_02_vertical_shot_of_colorful_bokeh_li_V_mixkit99858.mp4', 'V'),
    'bokeh_biru': ('Hook/03_partikel_bokeh/partikel_bokeh_03_vertical_video_of_blurred_bokeh_li_V_mixkit99852.mp4', 'V'),
    'debu': ('Hook/03_partikel_bokeh/partikel_bokeh_04_dust_floating_on_black_background_H_mixkit47285.mp4', 'H'),
    'partikel_biru': ('Hook/03_partikel_bokeh/partikel_bokeh_05_luminous_particles_on_black_backgr_H_mixkit18142.mp4', 'H'),
    'emas': ('Hook/03_partikel_bokeh/partikel_bokeh_06_golden_particles_rising_in_a_digit_H_mixkit14154.mp4', 'H'),
    'debu_emas': ('Hook/03_partikel_bokeh/partikel_bokeh_07_stardust_golden_background_H_mixkit46392.mp4', 'H'),
    'uang_jatuh': ('Hook/04_uang_bisnis/uang_bisnis_04_banknotes_falling_on_a_dark_backgr_H_mixkit18305.mp4', 'H'),
    'stopwatch': ('Hook/10_waktu_jam/waktu_jam_04_digital_stopwatch_seen_in_detail_V_mixkit3679.mp4', 'V'),
    'kota_malam': ('Hook/05_kota_timelapse/kota_timelapse_02_night_panorama_of_the_skyscrapers_V_mixkit40654.mp4', 'V'),
    'cahaya_merah': ('Hook/01_gelap_cahaya/gelap_cahaya_02_abstract_red_glow_V_mixkit101432.mp4', 'V'),
    'glitch': ('Hook/12_abstrak_glitch/abstrak_glitch_03_screen_with_static_and_pixel_noise_H_mixkit4111.mp4', 'H'),
    'bocor_cahaya': ('Hook/01_gelap_cahaya/gelap_cahaya_07_blurred_light_leaks_spin_on_a_blac_H_mixkit46236.mp4', 'H'),
}
# scene: {layer: (clip, start second in the source, speed, frames or None = whole scene)}
PLAN = {
    1: {'plate': ('bokeh_biru', 0.0, 0.8, None), 'dust': ('partikel_biru', 0.0, 0.8, None)},
    2: {'plate': ('bokeh_biru', 2.0, 0.8, None), 'dust': ('debu', 0.0, 0.8, None)},
    3: {'plate': ('bokeh_kota', 1.0, 0.8, None), 'dust': ('debu', 3.5, 0.8, None)},
    4: {'plate': ('uang_jatuh', 0.5, 0.8, None), 'dust': ('partikel_biru', 3.0, 0.8, None)},
    5: {'plate': ('bokeh_biru', 6.0, 0.8, None), 'dust': ('partikel_biru', 7.0, 0.8, None)},
    6: {'plate': ('stopwatch', 1.0, 0.8, None), 'dust': ('debu', 6.0, 0.8, None)},
    7: {'plate': ('bokeh_warna', 1.0, 0.8, None), 'dust': ('partikel_biru', 1.5, 0.8, None)},
    8: {'plate': ('bokeh_warna', 6.0, 0.8, None), 'dust': ('debu', 4.5, 0.8, None)},
    9: {'plate': ('bokeh_biru', 9.0, 0.8, None), 'dust': ('partikel_biru', 5.0, 0.8, None)},
    10: {'plate': ('kota_malam', 1.0, 0.8, None), 'dust': ('debu', 6.0, 0.8, None)},
    11: {'plate': ('cahaya_merah', 0.4, 0.8, None), 'dust': ('debu', 2.0, 0.8, None)},
    12: {'plate': ('cahaya_merah', 5.0, 0.8, None), 'dust': ('glitch', 1.0, 1.0, None)},
    13: {'plate': ('emas', 1.0, 0.8, None), 'dust': ('debu_emas', 0.5, 0.8, None)},
    14: {'plate': ('emas', 4.0, 0.8, None), 'dust': ('debu_emas', 4.0, 0.8, None)},
    15: {'plate': ('bocor_cahaya', 1.0, 0.8, None), 'dust': ('partikel_biru', 4.0, 0.8, None)},
    16: {'plate': ('bokeh_kota', 3.5, 0.8, None), 'dust': ('partikel_biru', 2.0, 0.8, None)},
    17: {'plate': ('bokeh_warna', 9.0, 0.8, None), 'dust': ('debu', 1.0, 0.8, None)},
}


def frames(k, layer, N):
    n = PLAN[k][layer][3]
    return N if n is None else n


def folder(k, layer):
    return 'a%02d_%s' % (k, layer)
