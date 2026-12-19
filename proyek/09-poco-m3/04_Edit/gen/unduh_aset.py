
import urllib.request, os, time
A = r"D:\Video Kerja\Poco M3\03_Aset"
UA = "PocoM3ShortAssets/1.0 (personal video project)"
W = "https://upload.wikimedia.org/wikipedia/commons/"
F = "https://cdn.freesound.org/previews/"
items = [
 ("foto", "ac_split_kantikkantemirgonov_cc0.jpg", W + "d/d3/%D0%9A%D0%BE%D0%BD%D0%B4%D0%B8%D1%86%D0%B8%D0%BE%D0%BD%D0%B5%D1%80.jpg"),
 ("foto", "remote_ac_devioussurfer_cc0.jpg", W + "1/1d/Mitsubishi_Mini-Split_Remote.jpg"),
 ("foto", "hp_lama_xperia_neo_v_cc0.jpg", W + "7/7a/Sony_Ericsson_Xperia_Neo_V_in_white.jpg"),
 ("foto", "dompet_kuttykrishnan_cc0.png", W + "1/1c/Men%27s_Wallet.png"),
 ("audio", "chopin_marche_funebre_cc0.ogg", W + "b/b2/Frederic_Chopin_Piano_Sonata_No.2_in_B_flat_minor_Op35_-_III_Marche_Funebre.ogg"),
 ("audio", "sfx_record_scratch_simkiott_fs43404.mp3", F + "43/43404_465423-hq.mp3"),
 ("audio", "sfx_record_scratch6_musicvision31_fs431779.mp3", F + "431/431779_817038-hq.mp3"),
 ("audio", "sfx_dengkur_kartun_stevielematt_fs760036.mp3", F + "760/760036_8476788-hq.mp3"),
 ("audio", "sfx_jangkrik_heckfricker_fs753271.mp3", F + "753/753271_12863902-hq.mp3"),
 ("audio", "sfx_jangkrik_gb01_fs530477.mp3", F + "530/530477_2579656-hq.mp3"),
 ("audio", "sfx_ac_nyala_bip_jackthemurray_fs429396.mp3", F + "429/429396_5618682-hq.mp3"),
 ("audio", "sfx_ac_bip_raygrote_fs189983.mp3", F + "189/189983_523101-hq.mp3"),
]
log = open(os.path.join(A, "_unduh_log.txt"), "w", encoding="utf-8")
for sub, name, url in items:
    dst = os.path.join(A, sub, name)
    try:
        if os.path.exists(dst) and os.path.getsize(dst) > 1000:
            log.write("SKIP %s\n" % name); continue
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        data = urllib.request.urlopen(req, timeout=60).read()
        open(dst, "wb").write(data)
        log.write("OK %s %d\n" % (name, len(data)))
    except Exception as e:
        log.write("FAIL %s %s\n" % (name, e))
    log.flush(); time.sleep(1.5)
log.write("DONE\n"); log.close()
