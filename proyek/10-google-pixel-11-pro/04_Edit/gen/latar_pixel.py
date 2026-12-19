# latar_pixel.py - background footage plan for the Pixel 11 Pro Short (adez 2026-12-06: "terlalu kosong untuk background-nya").
# Real Mixkit footage from D:\Video Kerja\Pustaka Footage (Mixkit free licence, no attribution), cut per scene into
# 540x960 JPG sequences by mklatar_pixel.py (04_Edit/latar/aNN_<layer>/f_0000.jpg ...), loaded in Fusion by Px.latar().
# Layers: plate (far background), plate2 (second plate cross-faded in), haze (thin smoke, Screen), dust (floating dust, Screen).
CLIPS = {                                   # key: (file relative to Pustaka Footage, 'V' vertical / 'H' horizontal = centre crop)
    'bokeh_kota': ('Hook/03_partikel_bokeh/partikel_bokeh_01_vertical_video_of_bokeh_defocused_V_mixkit44694.mp4', 'V'),
    'bokeh_warna': ('Hook/03_partikel_bokeh/partikel_bokeh_02_vertical_shot_of_colorful_bokeh_li_V_mixkit99858.mp4', 'V'),
    'bokeh_biru': ('Hook/03_partikel_bokeh/partikel_bokeh_03_vertical_video_of_blurred_bokeh_li_V_mixkit99852.mp4', 'V'),
    'cahaya_api': ('Hook/01_gelap_cahaya/gelap_cahaya_01_vertical_abstract_visuals_V_mixkit101422.mp4', 'V'),
    'cahaya_merah': ('Hook/01_gelap_cahaya/gelap_cahaya_02_abstract_red_glow_V_mixkit101432.mp4', 'V'),
    'cahaya_kuning': ('Hook/01_gelap_cahaya/gelap_cahaya_03_flowing_yellow_lights_background_V_mixkit101425.mp4', 'V'),
    'cahaya_oranye': ('Hook/01_gelap_cahaya/gelap_cahaya_04_vibrant_orange_lights_V_mixkit101424.mp4', 'V'),
    'asap_tipis': ('Hook/02_asap_kabut/asap_kabut_01_black_background_with_smoke_foregr_V_mixkit1968.mp4', 'V'),
    'asap_tebal': ('Hook/02_asap_kabut/asap_kabut_02_smoke_with_black_background_black_V_mixkit1966.mp4', 'V'),
    'debu': ('Hook/03_partikel_bokeh/partikel_bokeh_04_dust_floating_on_black_background_H_mixkit47285.mp4', 'H'),
    'partikel_biru': ('Hook/03_partikel_bokeh/partikel_bokeh_05_luminous_particles_on_black_backgr_H_mixkit18142.mp4', 'H'),
    'emas': ('Hook/03_partikel_bokeh/partikel_bokeh_06_golden_particles_rising_in_a_digit_H_mixkit14154.mp4', 'H'),
    'terowongan': ('Hook/12_abstrak_glitch/abstrak_glitch_06_black_tunnel_with_neon_lights_and_H_mixkit27175.mp4', 'H'),
}
# scene: {layer: (clip, start second in the source, speed, frames or None = whole scene)}
PLAN = {
    1: {'plate': ('bokeh_kota', 0.4, 0.8, None), 'haze': ('asap_tipis', 0.0, 0.7, None), 'dust': ('debu', 0.0, 0.8, None)},
    3: {'plate': ('bokeh_warna', 1.0, 0.8, None), 'haze': ('asap_tipis', 4.0, 0.7, None)},
    4: {'plate': ('bokeh_warna', 7.5, 0.8, None), 'plate2': ('bokeh_biru', 2.0, 0.8, None), 'haze': ('asap_tipis', 8.0, 0.7, None)},
    5: {'plate': ('asap_tebal', 3.0, 0.7, None), 'dust': ('debu', 3.0, 0.8, None)},
    6: {'plate': ('bokeh_kota', 3.0, 0.8, 48)},
    7: {'plate': ('cahaya_kuning', 2.0, 0.8, None), 'haze': ('asap_tipis', 1.0, 0.7, None)},
    8: {'plate': ('cahaya_merah', 0.4, 0.8, None), 'haze': ('asap_tipis', 6.0, 0.7, None)},
    9: {'plate': ('cahaya_merah', 4.8, 0.8, None), 'haze': ('asap_tipis', 9.5, 0.7, None)},
    10: {'plate': ('cahaya_api', 3.0, 0.8, None), 'dust': ('debu', 5.5, 0.8, None)},
    11: {'plate': ('partikel_biru', 1.5, 0.8, None), 'dust': ('debu', 1.0, 0.8, None)},
    12: {'plate': ('emas', 1.5, 0.8, None), 'dust': ('debu', 2.0, 0.8, None)},
    13: {'plate': ('cahaya_oranye', 3.0, 0.8, None), 'dust': ('debu', 4.0, 0.8, None)},
    14: {'plate': ('terowongan', 3.0, 0.8, None), 'haze': ('asap_tipis', 3.0, 0.7, None)},
    15: {'plate': ('bokeh_kota', 4.4, 0.8, None), 'haze': ('asap_tipis', 10.0, 0.7, None), 'dust': ('debu', 6.0, 0.8, None)},
}


def frames(k, layer, N):
    n = PLAN[k][layer][3]
    return N if n is None else n


def folder(k, layer):
    return 'a%02d_%s' % (k, layer)
