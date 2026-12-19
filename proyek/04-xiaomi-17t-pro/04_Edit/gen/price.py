# price.py - yellow hang tag (980x380) with a live rolling price, used by adegan 17 + 18
from xs import *

def rp(v):
    """Lua text expression for an amount v (expression) as Rp11.999.000"""
    return ('Text(iif(%s>=1000000, string.format("Rp%%d.%%03d.%%03d", floor(%s/1000000), floor(%s/1000)%%1000, floor(%s)%%1000),'
            ' iif(%s>=1000, string.format("Rp%%d.%%03d", floor(%s/1000), floor(%s)%%1000), string.format("Rp%%d", floor(%s)))))' % ((v,) * 8))

def tag(s, name, tex, value):
    c = s.c
    t = text(c, name + 'Harga', '', 980, 380, center=(598 / 980.0, 1 - 196 / 380.0), size=0.082, color=(0.08, 0.09, 0.12), expr=rp(value))
    return merge(c, name + 'HargaM', s.loader('L_' + name, tex), t)
