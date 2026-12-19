# build_demo.py - "Foto jadi 3D" di Fusion (DaVinci Resolve 21.1), tanpa Blender.
# Membangun HP 3D dari tampak depan + belakang di satu gambar produk:
#   depan & belakang = ImagePlane3D bertekstur (dipotong + sudut membulat di Fusion),
#   ketebalan = tumpukan Duplicate3D dari tampak belakang yang digelapkan (tepinya = warna frame).
# Dipanggil dari run_script_unsafe:  exec(open(path).read()); build(comp, CFG)
import math

FPS = 30
W, H = 1080, 1920


def S(x):
    """smoothstep 0..1 dari ekspresi x (dipotong ke 0..1)"""
    c = "min(max(%s,0),1)" % x
    return "(%s*%s*(3-2*%s))" % (c, c, c)


def pop(t0, dur=10, over=0.12):
    """naik 0->1 dengan overshoot kecil lalu settle"""
    c = "min(max((time-%d)/%d,0),1)" % (t0, dur)
    return "(%s + %s*sin(pi*%s))" % (S("(time-%d)/%d" % (t0, dur)), over, c)


class B:
    def __init__(self, comp):
        self.c = comp; self.n = 0; self.err = []

    def add(self, rid, name, x, y, inputs=None):
        t = self.c.AddTool(rid, x, y)
        if not t:
            self.err.append("AddTool gagal: %s" % rid); return None
        t.SetAttrs({"TOOLS_Name": name})
        for k, v in (inputs or {}).items():
            self.set(t, k, v)
        return t

    def set(self, t, k, v):
        try:
            t.SetInput(k, v)
        except Exception as e:
            self.err.append("%s.%s: %s" % (t.GetAttrs()["TOOLS_Name"], k, e))

    def expr(self, t, k, e):
        for _, inp in t.GetInputList().items():
            if inp.GetAttrs().get("INPS_ID") == k:
                inp.SetExpression(e); return
        self.err.append("input tidak ada: %s.%s" % (t.GetAttrs()["TOOLS_Name"], k))

    def con(self, t, k, src):
        ok = t.ConnectInput(k, src)
        if not ok:
            self.err.append("ConnectInput gagal: %s.%s" % (t.GetAttrs()["TOOLS_Name"], k))


def face(b, L, name, box, img_h, radius, x, y, wm=None, inset=1.5):
    """crop satu tampak dari gambar sumber -> perbesar 4x -> (tutup watermark) -> sudut membulat (alpha)
    radius = jari-jari sudut dalam piksel sumber; wm = (cx, cy, w, h) watermark dalam piksel crop"""
    bx, by, bw, bh = box
    k = 4
    cr = b.add("Crop", name + "_Crop", x, y, {"XOffset": bx, "YOffset": img_h - (by + bh), "XSize": bw, "YSize": bh})
    b.con(cr, "Input", L)
    rs = b.add("BetterResize", name + "_Besar4x", x + 1, y, {"Width": bw * k, "Height": bh * k})
    b.con(rs, "Input", cr)
    if wm:
        cx, cy, ww, wh = wm
        sh = wh + 3   # ambil tekstur tepat di atas watermark
        wmm = b.add("RectangleMask", name + "_Watermark_Mask", x + 1, y - 2,
                    {"UseFrameFormatSettings": 0, "MaskWidth": bw * k, "MaskHeight": bh * k, "PixelAspect": {1: 1, 2: 1},
                     "Center": {1: cx / float(bw), 2: 1 - cy / float(bh)}, "Width": ww / float(bw), "Height": wh / float(bh), "SoftEdge": 0.01})
        cl = b.add("Merge", name + "_Tutup_Watermark", x + 1, y - 1, {"Center": {1: 0.5, 2: 0.5 - sh / float(bh)}})
        b.con(cl, "Background", rs); b.con(cl, "Foreground", rs); b.con(cl, "EffectMask", wmm)
        rs = cl
    bg = b.add("Background", name + "_Transparan", x + 2, y - 1,
               {"UseFrameFormatSettings": 0, "Width": bw * k, "Height": bh * k,
                "TopLeftRed": 0, "TopLeftGreen": 0, "TopLeftBlue": 0, "TopLeftAlpha": 0})
    mk = b.add("RectangleMask", name + "_SudutBulat", x + 2, y + 1,
               {"UseFrameFormatSettings": 0, "MaskWidth": bw * k, "MaskHeight": bh * k, "PixelAspect": {1: 1, 2: 1},
                "Width": 1 - 2.0 * inset / bw, "Height": 1 - 2.0 * inset / bh,
                "CornerRadius": min(1.0, 2.0 * radius / (min(bw, bh) - 2 * inset)), "SoftEdge": 0.002})
    m = b.add("Merge", name + "_Alpha", x + 3, y)
    b.con(m, "Background", bg); b.con(m, "Foreground", rs); b.con(m, "EffectMask", mk)
    return m


def build(comp, cfg):
    b = B(comp)
    N = int(comp.GetAttrs()["COMPN_GlobalEnd"]) + 1
    comp.Lock()
    # bersihkan comp (kecuali MediaOut)
    out = None
    for t in list(comp.GetToolList(False).values()):
        if t.GetAttrs()["TOOLS_RegID"] == "MediaOut":
            out = t
        else:
            t.Delete()

    # ---------- sumber ----------
    L = b.add("Loader", "Foto_Sumber", -6, 0)
    b.set(L, "Clip", cfg["src"])
    b.set(L, "GlobalIn", 0); b.set(L, "GlobalOut", N - 1)
    b.set(L, "HoldLastFrame", N); b.set(L, "Loop", 1)

    front = face(b, L, "Depan", cfg["front"], cfg["img_h"], cfg["radius_px"], -5, -3)
    back = face(b, L, "Belakang", cfg["back"], cfg["img_h"], cfg["radius_px"], -5, 3, wm=cfg.get("wm_back"))
    edge = b.add("BrightnessContrast", "Tepi_Gelap", -1, 6, {"Gain": cfg.get("edge_gain", 0.8), "Saturation": 1.1})
    b.con(edge, "Input", back)

    T = cfg["thick"]; e = 0.002; NC = 64
    vis = {"SurfacePlaneInputs.Visibility.DiscardTransparentPixels": 1, "MtlStdInputs.Specular.Intensity": cfg.get("spec", 0.12), "MtlStdInputs.Specular.Exponent": 40}
    pf = b.add("ImagePlane3D", "Bidang_Depan", 0, -2, dict(vis, **{"Transform3DOp.Translate.Z": T / 2}))
    b.con(pf, "MaterialInput", front)
    pb = b.add("ImagePlane3D", "Bidang_Belakang", 0, 2, dict(vis, **{"Transform3DOp.Translate.Z": -T / 2, "Transform3DOp.Rotate.Y": 180}))
    b.con(pb, "MaterialInput", back)
    pe = b.add("ImagePlane3D", "Bidang_Tepi", 0, 4, dict(vis, **{"Transform3DOp.Translate.Z": -T / 2 + e, "SurfacePlaneInputs.Lighting.IsAffectedByLights": 0}))
    b.con(pe, "MaterialInput", edge)
    dup = b.add("Duplicate3D", "Ketebalan_Tumpuk", 1, 4, {"LastCopy": NC, "Translate.Z": (T - 2 * e) / NC})
    b.con(dup, "SceneInput", pe)

    ph = b.add("Merge3D", "HP_3D", 2, 0)
    b.con(ph, "SceneInput1", pf); b.con(ph, "SceneInput2", pb); b.con(ph, "SceneInput3", dup)

    # ---------- gerak HP: depan miring -> putar ke belakang -> settle ----------
    rig = b.add("Transform3D", "HP_Gerak", 3, 0)
    b.con(rig, "SceneInput", ph)
    a, t1, t2 = 0, int(N * 0.30), int(N * 0.72)
    b.expr(rig, "Transform3DOp.Rotate.Y",
           "-32 + 46*%s + 152*%s + 26*%s" % (S("(time-%d)/%d" % (a, t1)), S("(time-%d)/%d" % (t1, t2 - t1)), S("(time-%d)/%d" % (t2, N - 1 - t2))))
    b.expr(rig, "Transform3DOp.Rotate.X", "6 + 3*sin(time/%d*2*pi)" % N)
    b.expr(rig, "Transform3DOp.Rotate.Z", "-4 + 2*sin(time/%d*2*pi+1.3)" % N)
    b.expr(rig, "Transform3DOp.Translate.Y", "%s + 0.035*sin(time/%d*2*pi)" % (cfg.get("y", 0.08), N))

    # ---------- lampu ----------
    amb = b.add("LightAmbient", "Lampu_Ambient", 3, 3, {"Intensity": 0.22})
    key = b.add("LightDirectional", "Lampu_Key", 4, 3, {"Transform3DOp.Rotate.X": -22, "Transform3DOp.Rotate.Y": -38})
    b.expr(key, "Intensity", "0.4 + 0.65*%s" % S("time/14"))
    tr, tg, tb = cfg["tint"]
    rim = b.add("LightDirectional", "Lampu_Rim_Aksen", 5, 3,
                {"Transform3DOp.Rotate.X": -10, "Transform3DOp.Rotate.Y": 158, "Red": min(1, tr * 1.4 + 0.25), "Green": min(1, tg * 1.4 + 0.25), "Blue": min(1, tb * 1.4 + 0.25)})
    b.expr(rim, "Intensity", "0.45*%s" % S("(time-12)/26"))
    fill = b.add("LightDirectional", "Lampu_Fill", 6, 3, {"Transform3DOp.Rotate.X": 15, "Transform3DOp.Rotate.Y": 70, "Intensity": 0.3})

    cam = b.add("Camera3D", "Kamera", 4, -3, {"FLength": cfg.get("flen", 40)})
    b.expr(cam, "Transform3DOp.Translate.Z", "%s - 0.9*%s" % (cfg["camz"], S("time/%d" % (N - 1))))
    b.expr(cam, "Transform3DOp.Translate.X", "0.12*sin(time/%d*2*pi)" % N)

    sc = b.add("Merge3D", "Scene_3D", 5, 0)
    for i, t in enumerate([rig, amb, key, rim, fill, cam]):
        b.con(sc, "SceneInput%d" % (i + 1), t)

    r3 = b.add("Renderer3D", "Render3D_GPU", 6, 0, {"UseFrameFormatSettings": 0, "Width": W, "Height": H, "RendererType": "RendererOpenGL"})
    b.con(r3, "SceneInput", sc)
    b.set(r3, "RendererOpenGL.LightingEnabled", 1)
    b.set(r3, "RendererOpenGL.TransparencySorting", 1)
    b.set(r3, "RendererOpenGL.AntiAliasing.Channels.RGBA.HighQuality.Enable", 1)
    b.set(r3, "RendererOpenGL.AntiAliasing.Presets.Color.Multisampling.HighQuality.SampleCount", 8)
    # ---------- 2D: latar, teks raksasa, judul ----------
    base = b.add("Background", "Latar_Hitam", 6, -6, {"UseFrameFormatSettings": 0, "Width": W, "Height": H,
                                                    "TopLeftRed": 0.012, "TopLeftGreen": 0.010, "TopLeftBlue": 0.012, "TopLeftAlpha": 1})
    tint = b.add("Background", "Latar_Warna", 7, -7, {"UseFrameFormatSettings": 0, "Width": W, "Height": H,
                                                     "TopLeftRed": tr, "TopLeftGreen": tg, "TopLeftBlue": tb, "TopLeftAlpha": 1})
    gm = b.add("EllipseMask", "Mask_Cahaya_Latar", 8, -8, {"UseFrameFormatSettings": 0, "MaskWidth": W, "MaskHeight": H, "PixelAspect": {1: 1, 2: 1},
                                                          "Center": {1: 0.5, 2: 0.52}, "Width": 1.25, "Height": 0.62, "SoftEdge": 0.45})
    mg = b.add("Merge", "Cahaya_Latar", 7, -6)
    b.con(mg, "Background", base); b.con(mg, "Foreground", tint); b.con(mg, "EffectMask", gm)
    b.expr(mg, "Blend", "0.15 + 0.3*%s" % S("time/24"))

    big = b.add("TextPlus", "Teks_Raksasa", 8, -5, {"UseFrameFormatSettings": 0, "Width": W, "Height": H, "StyledText": cfg["big"],
                                                    "Font": "Poppins", "Style": "Bold", "Size": cfg.get("big_size", 0.30),
                                                    "Red1": min(1, tr + 0.35), "Green1": min(1, tg + 0.35), "Blue1": min(1, tb + 0.35)})
    mb = b.add("Merge", "Teks_Raksasa_M", 8, -6)
    b.con(mb, "Background", mg); b.con(mb, "Foreground", big)
    b.expr(mb, "Blend", "0.13*%s" % S("(time-6)/30"))
    b.expr(mb, "Center", "Point(0.5 + 0.03 - 0.06*time/%d, 0.53)" % N)

    m3 = b.add("Merge", "HP_di_Latar", 9, 0)
    b.con(m3, "Background", mb); b.con(m3, "Foreground", r3)

    glow = b.add("SoftGlow", "Bloom_Halus", 10, 0, {"Threshold": 0.72, "Gain": 0.35, "XGlowSize": 18})
    b.con(glow, "Input", m3)

    title = b.add("TextPlus", "Judul", 11, -3, {"UseFrameFormatSettings": 0, "Width": W, "Height": H, "StyledText": cfg["title"],
                                                 "Font": "Poppins", "Style": "Bold", "Size": 0.11, "Center": {1: 0.5, 2: 0.885},
                                                 "Red1": 1, "Green1": 1, "Blue1": 1})
    tt0 = int(N * 0.62)
    mt = b.add("Merge", "Judul_Pop", 11, 0)
    b.con(mt, "Background", glow); b.con(mt, "Foreground", title)
    b.expr(mt, "Blend", S("(time-%d)/6" % tt0))
    b.expr(mt, "Size", "0.9 + 0.1*%s" % pop(tt0, 10))
    b.expr(mt, "Center", "Point(0.5, 0.5 - 0.02*(1-%s))" % S("(time-%d)/10" % tt0))

    acc = b.add("Background", "Garis_Aksen", 12, -4, {"UseFrameFormatSettings": 0, "Width": W, "Height": H,
                                                      "TopLeftRed": min(1, tr * 1.3 + 0.3), "TopLeftGreen": min(1, tg * 1.3 + 0.3), "TopLeftBlue": min(1, tb * 1.3 + 0.3), "TopLeftAlpha": 1})
    am = b.add("RectangleMask", "Garis_Aksen_Mask", 13, -5, {"UseFrameFormatSettings": 0, "MaskWidth": W, "MaskHeight": H, "PixelAspect": {1: 1, 2: 1},
                                                             "Center": {1: 0.5, 2: 0.852}, "Height": 0.0035, "CornerRadius": 1})
    b.expr(am, "Width", "0.16*%s" % S("(time-%d)/8" % (tt0 - 6)))
    ma = b.add("Merge", "Garis_Aksen_M", 12, 0)
    b.con(ma, "Background", mt); b.con(ma, "Foreground", acc); b.con(ma, "EffectMask", am)

    vg = b.add("EllipseMask", "Vignette_Mask", 13, 2, {"UseFrameFormatSettings": 0, "MaskWidth": W, "MaskHeight": H, "PixelAspect": {1: 1, 2: 1},
                                                       "Width": 1.35, "Height": 0.95, "SoftEdge": 0.5, "Invert": 1})
    vb = b.add("Background", "Vignette_Hitam", 13, 1, {"UseFrameFormatSettings": 0, "Width": W, "Height": H, "TopLeftAlpha": 1})
    mv = b.add("Merge", "Vignette", 13, 0, {"Blend": 0.45})
    b.con(mv, "Background", ma); b.con(mv, "Foreground", vb); b.con(mv, "EffectMask", vg)

    if out:
        b.con(out, "Input", mv)
        out.SetAttrs({"TOOLS_Name": "MediaOut1"})
    comp.Unlock()
    return {"tools": len(comp.GetToolList(False)), "err": b.err, "N": N}
