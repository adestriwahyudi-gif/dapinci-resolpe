"""Generate the "Smooth Transitions" Fusion transition pack (.setting files) for DaVinci Resolve 21.

Every transition is a GroupOperator with:
  MainInput1 -> outgoing clip A, MainInput2 -> incoming clip B, MainOutput1 -> result.
Timing: an Anim Curves (LUTLookup, Source = Transition) drives Ctl.NumberIn1 = progress 0..1 over the
transition, so every animation stretches with the transition length on the Edit page.
Ctl (Custom tool, not in the image flow) holds derived timing values; Prm (Custom tool) holds the
user sliders published to the Edit-page Inspector.

Ctl layout:
  NumberIn1 p    progress 0..1 (Anim Curves)
  NumberIn2 a    eased A phase 0..1 (ease-in, over p 0..0.5)
  NumberIn3 b    eased B phase 0..1 (ease-out, over p 0.5..1)
  NumberIn4 t    linear B phase 0..1
  NumberIn5 bell bump around the cut (flash / RGB / soft blur)
  NumberIn6 mix  A->B dissolve amount (short ramp around the cut)
  NumberIn7 u    linear A phase 0..1
Prm layout: NumberIn1 amount, NumberIn2 blur, NumberIn3 extra.
"""
import json
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/user/pack/build/settings"
PACK_FOLDER = "Smooth Transitions"


def num(x):
    if isinstance(x, bool):
        return "1" if x else "0"
    if float(x).is_integer():
        return str(int(x))
    return "%.10g" % float(x)


def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


class Tool:
    def __init__(self, name, regid, pos=None, extra=None):
        self.name = name
        self.regid = regid
        self.pos = pos
        self.inputs = []  # (id, text)
        self.extra = extra or []

    def val(self, iid, v):
        self.inputs.append((iid, "Input { Value = %s, }" % num(v)))
        return self

    def fuid(self, iid, s):
        self.inputs.append((iid, 'Input { Value = FuID { "%s" }, }' % s))
        return self

    def point(self, iid, x, y):
        self.inputs.append((iid, "Input { Value = { %s, %s }, }" % (num(x), num(y))))
        return self

    def expr(self, iid, e, v=0):
        self.inputs.append((iid, 'Input { Value = %s, Expression = "%s", }' % (num(v), esc(e))))
        return self

    def pexpr(self, iid, e):
        self.inputs.append((iid, 'Input { Value = { 0.5, 0.5 }, Expression = "%s", }' % esc(e)))
        return self

    def conn(self, iid, src, out="Output"):
        self.inputs.append((iid, 'Input { SourceOp = "%s", Source = "%s", }' % (src, out)))
        return self

    def text(self, ind):
        t = "\t" * ind
        lines = ["%s%s = %s {" % (t, self.name, self.regid)]
        for e in self.extra:
            lines.append("%s\t%s" % (t, e))
        lines.append("%s\tCtrlWZoom = false," % t)
        lines.append("%s\tNameSet = true," % t)
        lines.append("%s\tInputs = {" % t)
        for iid, txt in self.inputs:
            lines.append("%s\t\t%s = %s," % (t, iid, txt))
        lines.append("%s\t}," % t)
        if self.pos is not None:
            lines.append("%s\tViewInfo = OperatorInfo { Pos = { %s, %s } }," % (t, num(self.pos[0]), num(self.pos[1])))
        lines.append("%s}," % t)
        return "\n".join(lines)


# ---------------------------------------------------------------- shared expressions
P = "NumberIn1"  # bare names inside Ctl's own expressions


def ctl_tool(a_expr=None, b_expr=None, bell_w=0.09, mix=None, mix_smooth=False, cut=0.5):
    c = Tool("Ctl", "Custom", (0, -66))
    c.conn("NumberIn1", "CtlProg", "Value")
    k = num(cut)
    c.expr("NumberIn7", "iif(NumberIn1<%s, NumberIn1/%s, 1)" % (k, k))
    c.expr("NumberIn4", "iif(NumberIn1>%s, (NumberIn1-%s)/%s, 0)" % (k, k, num(1 - cut)))
    c.expr("NumberIn2", a_expr or "NumberIn7^3")
    c.expr("NumberIn3", b_expr or "1-(1-NumberIn4)^3")
    c.expr("NumberIn5", "iif(NumberIn1<=0 or NumberIn1>=1, 0, exp(-((NumberIn1-%s)/%s)^2)*4*NumberIn1*(1-NumberIn1))"
           % (k, num(bell_w)))
    lo, hi = mix or (cut - 0.04, cut + 0.04)
    w = hi - lo
    if mix_smooth:
        r = "((NumberIn1-%s)/%s)" % (num(lo), num(w))
        c.expr("NumberIn6", "iif(NumberIn1<%s, 0, iif(NumberIn1>%s, 1, %s^2*(3-2*%s)))" % (num(lo), num(hi), r, r))
    else:
        c.expr("NumberIn6", "iif(NumberIn1<%s, 0, iif(NumberIn1>%s, 1, (NumberIn1-%s)/%s))" % (num(lo), num(hi), num(lo), num(w)))
    prog = Tool("CtlProg", "LUTLookup")
    prog.fuid("Source", "Transition").val("Scale", 1).val("Offset", 0)
    return [c, prog]


def prm_tool(amount, blur, extra):
    p = Tool("Prm", "Custom", (110, -66))
    p.val("NumberIn1", amount).val("NumberIn2", blur).val("NumberIn3", extra)
    return p


SHUTTER = "math.min(180*Prm.NumberIn2, 360)"


def xform(name, pos, size=None, angle=None, center=None, quality=12, src=None):
    t = Tool(name, "Transform", pos)
    if src:
        t.conn("Input", src)
    if center:
        t.pexpr("Center", center)
    if size:
        t.expr("Size", size, 1)
    if angle:
        t.expr("Angle", angle, 0)
    t.val("Edges", 3)  # Mirror
    t.val("MotionBlur", 1).val("Quality", quality).expr("ShutterAngle", SHUTTER, 180)
    return t


def zoom_len(xf):
    # zoom blur = log-scale change across a 180 deg shutter (half a frame around the frame time)
    return ("Prm.NumberIn2*0.5*abs(math.log(%s:GetValue('Size', time+0.25)/%s:GetValue('Size', time-0.25)))"
            % (xf, xf))


def lin_len(ctl_in, vertical=False):
    e = ("Prm.NumberIn2*0.5*Prm.NumberIn1*abs(Ctl:GetValue('%s', time+0.25)-Ctl:GetValue('%s', time-0.25))"
         % (ctl_in, ctl_in))
    if vertical:
        e += "*comp:GetPrefs('Comp.FrameFormat.Height')/comp:GetPrefs('Comp.FrameFormat.Width')"
    return e


def dblur(name, pos, src, kind, length_expr, angle=0):
    t = Tool(name, "DirectionalBlur", pos)
    t.conn("Input", src)
    t.val("Type", {"linear": 0, "centered": 2, "zoom": 3}[kind])
    if kind == "zoom":
        t.point("Center", 0.5, 0.5)
    else:
        t.val("Angle", angle)
    t.expr("Length", length_expr, 0)
    return t


def dissolve(src_a, src_b, pos):
    d = Tool("DisAB", "Dissolve", pos, extra=['Transitions = { [0] = "DFTDissolve" },'])
    d.conn("Background", src_a).conn("Foreground", src_b)
    d.expr("Mix", "Ctl.NumberIn6", 0)
    return d


# ---------------------------------------------------------------- transition builders
def build(spec):
    """Returns (tools, last_tool_name)."""
    kind = spec["kind"]
    tools = []
    q = spec.get("quality", 12)
    tools += ctl_tool(spec.get("a"), spec.get("b"), spec.get("bell", 0.09), spec.get("mix"),
                      spec.get("mix_smooth", False), spec.get("cut", 0.5))
    tools.append(prm_tool(*spec["defaults"]))

    xa = xform("XfA", (0, 16.5), spec.get("sizeA"), spec.get("angA"), spec.get("cenA"), q)
    xb = xform("XfB", (0, 82.5), spec.get("sizeB"), spec.get("angB"), spec.get("cenB"), q)
    tools += [xa, xb]
    if kind in ("zoom", "spin"):
        tools.append(dblur("BlA", (110, 16.5), "XfA", "zoom", zoom_len("XfA")))
        tools.append(dblur("BlB", (110, 82.5), "XfB", "zoom", zoom_len("XfB")))
    elif kind == "whip":
        vert = spec["vertical"]
        ang = 90 if vert else 0
        tools.append(dblur("BlA", (110, 16.5), "XfA", "centered", lin_len("NumberIn2", vert), ang))
        tools.append(dblur("BlB", (110, 82.5), "XfB", "centered", lin_len("NumberIn3", vert), ang))
    tools.append(dissolve("BlA", "BlB", (220, 49.5)))
    last = "DisAB"
    x = 330

    if spec.get("soft"):
        b = Tool("SoftBlur", "Blur", (x, 49.5))
        b.conn("Input", last).fuid("Filter", "Fast Gaussian")
        b.expr("XBlurSize", "Prm.NumberIn2*%s*Ctl.NumberIn5" % num(spec["soft"]), 0)
        tools.append(b)
        last, x = "SoftBlur", x + 110

    if spec.get("rgb"):
        def iso(name, keep, pos):
            t = Tool(name, "BrightnessContrast", pos)
            t.conn("Input", last)
            for ch in ("Red", "Green", "Blue"):
                t.val(ch, 0 if ch == keep else 1)
            t.val("Alpha", 0).val("Gain", 0)
            return t
        tools.append(iso("IsoR", "Red", (x, 16.5)))
        tools.append(iso("IsoG", "Green", (x, 49.5)))
        tools.append(iso("IsoB", "Blue", (x, 82.5)))
        r = Tool("XfRed", "Transform", (x + 110, 16.5))
        r.conn("Input", "IsoR").expr("Size", "1+Prm.NumberIn3*0.035*Ctl.NumberIn5", 1).val("Edges", 3)
        bl = Tool("XfBlue", "Transform", (x + 110, 82.5))
        bl.conn("Input", "IsoB").expr("Size", "1-Prm.NumberIn3*0.035*Ctl.NumberIn5", 1).val("Edges", 3)
        m1 = Tool("MrgRG", "Merge", (x + 220, 49.5))
        m1.conn("Background", "IsoG").conn("Foreground", "XfRed").fuid("ApplyMode", "Screen").val("PerformDepthMerge", 0)
        m2 = Tool("MrgRGB", "Merge", (x + 330, 49.5))
        m2.conn("Background", "MrgRG").conn("Foreground", "XfBlue").fuid("ApplyMode", "Screen").val("PerformDepthMerge", 0)
        tools += [r, bl, m1, m2]
        last, x = "MrgRGB", x + 440

    if spec.get("flash"):
        f = Tool("Flash", "BrightnessContrast", (x, 49.5))
        f.conn("Input", last)
        f.expr("Gain", "1+Prm.NumberIn3*1.6*Ctl.NumberIn5", 1)
        f.expr("Brightness", "Prm.NumberIn3*0.3*Ctl.NumberIn5", 0)
        tools.append(f)
        last, x = "Flash", x + 110
    return tools, last


def setting_text(group, spec):
    tools, last = build(spec)
    lines = ["{", "\tTools = ordered() {", "\t\t%s = GroupOperator {" % group, "\t\t\tCtrlWZoom = false,",
             "\t\t\tNameSet = true,", "\t\t\tInputs = ordered() {",
             '\t\t\t\tMainInput1 = InstanceInput { SourceOp = "XfA", Source = "Input", },',
             '\t\t\t\tMainInput2 = InstanceInput { SourceOp = "XfB", Source = "Input", },']
    for i, (src, label, lo, hi) in enumerate(spec["controls"], 1):
        default = spec["defaults"][int(src[-1]) - 1]
        lines.append('\t\t\t\tInput%d = InstanceInput { SourceOp = "Prm", Source = "%s", Name = "%s", '
                     'MinScale = %s, MaxScale = %s, Default = %s, },' % (i, src, label, num(lo), num(hi), num(default)))
    lines += ["\t\t\t},", "\t\t\tOutputs = {",
              '\t\t\t\tMainOutput1 = InstanceOutput { SourceOp = "%s", Source = "Output", },' % last,
              "\t\t\t},", "\t\t\tViewInfo = GroupInfo { Pos = { 0, 0 } },", "\t\t\tTools = ordered() {"]
    for t in tools:
        lines.append(t.text(4))
    lines += ["\t\t\t},", "\t\t},", "\t},", '\tActiveTool = "%s"' % group, "}", ""]
    return "\n".join(lines)


# ---------------------------------------------------------------- the pack
Z = "Prm.NumberIn1"
A = "Ctl.NumberIn2"
B = "Ctl.NumberIn3"
T = "Ctl.NumberIn4"
U = "Ctl.NumberIn7"
R = "Prm.NumberIn3"

C_ZOOM = ("NumberIn1", "Kekuatan Zoom", 1.1, 4)
C_BLUR = ("NumberIn2", "Kekuatan Blur", 0, 2)

ZIN = dict(sizeA="%s^%s" % (Z, A), sizeB="%s^(%s-1)" % (Z, B))
ZOUT = dict(sizeA="%s^(-%s)" % (Z, A), sizeB="%s^(1-%s)" % (Z, B))

SPECS = [
    ("Smooth Zoom In", dict(kind="zoom", **ZIN, defaults=(2, 1, 0), controls=[C_ZOOM, C_BLUR],
                            desc="Klip A maju (zoom in) dengan blur, klip B lanjut zoom in sampai normal.")),
    ("Smooth Zoom Out", dict(kind="zoom", **ZOUT, defaults=(2, 1, 0), controls=[C_ZOOM, C_BLUR],
                             desc="Klip A mundur (zoom out), klip B datang dari besar mengecil ke normal.")),
    ("Smooth Zoom In Out", dict(kind="zoom", sizeA="%s^%s" % (Z, A), sizeB="%s^(1-%s)" % (Z, B),
                                defaults=(2, 1, 0), controls=[C_ZOOM, C_BLUR],
                                desc="Punch: A zoom in cepat, B mulai dari dekat lalu mundur ke normal.")),
    ("Smooth Zoom Out In", dict(kind="zoom", sizeA="%s^(-%s)" % (Z, A), sizeB="%s^(%s-1)" % (Z, B),
                                defaults=(2, 1, 0), controls=[C_ZOOM, C_BLUR],
                                desc="A mundur mengecil, B mulai kecil lalu maju ke normal.")),
    ("Smooth Zoom In Spin", dict(kind="spin", **ZIN, angA="-%s*%s" % (R, A), angB="%s*(1-%s)" % (R, B),
                                 quality=24, soft=5, defaults=(2, 1, 90),
                                 controls=[C_ZOOM, C_BLUR, ("NumberIn3", "Putaran (derajat)", 0, 360)],
                                 desc="Zoom in sambil berputar searah jarum jam.")),
    ("Smooth Zoom Out Spin", dict(kind="spin", **ZOUT, angA="%s*%s" % (R, A), angB="-%s*(1-%s)" % (R, B),
                                  quality=24, soft=5, defaults=(2, 1, 90),
                                  controls=[C_ZOOM, C_BLUR, ("NumberIn3", "Putaran (derajat)", 0, 360)],
                                  desc="Zoom out sambil berputar berlawanan jarum jam.")),
    ("Smooth Zoom In Flash", dict(kind="zoom", **ZIN, flash=True, bell=0.07, defaults=(2, 1, 0.8),
                                  controls=[C_ZOOM, C_BLUR, ("NumberIn3", "Kilatan", 0, 2)],
                                  desc="Zoom in dengan kilatan putih tepat di titik potong.")),
    ("Smooth Zoom Out Flash", dict(kind="zoom", **ZOUT, flash=True, bell=0.07, defaults=(2, 1, 0.8),
                                   controls=[C_ZOOM, C_BLUR, ("NumberIn3", "Kilatan", 0, 2)],
                                   desc="Zoom out dengan kilatan putih tepat di titik potong.")),
    ("Smooth Zoom Bounce", dict(kind="zoom", sizeA="%s^%s" % (Z, A),
                                sizeB="1+(%s-1)*(1-%s)^2*abs(cos(1.5*pi*%s))" % (Z, T, T), cut=0.4,
                                defaults=(1.8, 1, 0), controls=[C_ZOOM, C_BLUR],
                                desc="A zoom in, B mendarat dari dekat lalu memantul kecil (bounce) sampai diam.")),
    ("Smooth Zoom Shake", dict(kind="zoom", **ZIN,
                               cenA="Point(0.5+%s*0.02*%s^2*sin(%s*29), 0.5+%s*0.02*%s^2*sin(%s*37+1))" % (R, U, U, R, U, U),
                               cenB="Point(0.5+%s*0.03*(1-%s)^2*sin(%s*31), 0.5+%s*0.03*(1-%s)^2*sin(%s*23+1))" % (R, T, T, R, T, T),
                               angB="%s*2*(1-%s)^2*sin(%s*27+2)" % (R, T, T),
                               defaults=(2, 1, 1), controls=[C_ZOOM, C_BLUR, ("NumberIn3", "Guncangan", 0, 3)],
                               desc="Zoom in plus guncangan kamera yang mereda setelah potong.")),
    ("Smooth Zoom RGB", dict(kind="zoom", **ZIN, rgb=True, bell=0.12, defaults=(2, 1, 1),
                             controls=[C_ZOOM, C_BLUR, ("NumberIn3", "Pecah Warna RGB", 0, 3)],
                             desc="Zoom in dengan efek pecah warna merah-biru (glitch halus) di titik potong.")),
    ("Smooth Cross Zoom", dict(kind="zoom", a="NumberIn1^2*(3-2*NumberIn1)", b="NumberIn1^2*(3-2*NumberIn1)",
                               sizeA="%s^%s" % (Z, A), sizeB="%s^(%s-1)" % (Z, B), soft=5, bell=0.2,
                               mix=(0.3, 0.7), mix_smooth=True, defaults=(1.5, 1, 0), controls=[C_ZOOM, C_BLUR],
                               desc="Versi lembut: dua klip zoom pelan sambil larut (dissolve) dengan blur.")),
]

C_DIST = ("NumberIn1", "Jarak Geser", 0.3, 2)
for nm, axis, sgn, desc in [("Left", "x", -1, "kiri"), ("Right", "x", 1, "kanan"),
                            ("Up", "y", 1, "atas"), ("Down", "y", -1, "bawah")]:
    s = "-" if sgn < 0 else "+"
    o = "+" if sgn < 0 else "-"
    if axis == "x":
        ca = "Point(0.5%s%s*%s, 0.5)" % (s, Z, A)
        cb = "Point(0.5%s%s*(1-%s), 0.5)" % (o, Z, B)
    else:
        ca = "Point(0.5, 0.5%s%s*%s)" % (s, Z, A)
        cb = "Point(0.5, 0.5%s%s*(1-%s))" % (o, Z, B)
    SPECS.append(("Smooth Whip %s" % nm, dict(kind="whip", vertical=(axis == "y"), cenA=ca, cenB=cb,
                                               defaults=(1, 1, 0), controls=[C_DIST, C_BLUR],
                                               desc="Whip pan cepat ke %s dengan motion blur." % desc)))

for nm, sgn, desc in [("Left", 1, "berlawanan jarum jam"), ("Right", -1, "searah jarum jam")]:
    s = "" if sgn > 0 else "-"
    o = "-" if sgn > 0 else ""
    SPECS.append(("Smooth Spin %s" % nm, dict(kind="spin", sizeA="%s^%s" % (Z, A), sizeB="%s^(1-%s)" % (Z, B),
                                               angA="%s%s*%s" % (s, R, A), angB="%s%s*(1-%s)" % (o, R, B),
                                               quality=24, soft=6, defaults=(1.3, 1, 90),
                                               controls=[("NumberIn1", "Zoom Saat Putar", 1, 2.5), C_BLUR,
                                                         ("NumberIn3", "Putaran (derajat)", 0, 360)],
                                               desc="Putar %s dengan sedikit zoom dan motion blur." % desc)))


def main():
    sub = os.path.join(OUT, "Edit", "Transitions", PACK_FOLDER)
    os.makedirs(sub, exist_ok=True)
    index = []
    for title, spec in SPECS:
        group = title.replace(" ", "")
        path = os.path.join(sub, title + ".setting")
        with open(path, "w", newline="\r\n") as f:
            f.write(setting_text(group, spec))
        index.append(dict(title=title, group=group, desc=spec["desc"], kind=spec["kind"],
                          controls=[c[1] for c in spec["controls"]], defaults=spec["defaults"]))
    with open(os.path.join(OUT, "index.json"), "w") as f:
        json.dump(index, f, indent=1, ensure_ascii=False)
    print(len(index), "settings written to", sub)


if __name__ == "__main__":
    main()
