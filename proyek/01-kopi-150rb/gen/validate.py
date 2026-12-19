# validate .comp syntax and evaluate expressions with a mock Fusion environment
import sys, re, glob, lupa
L = lupa.LuaRuntime()
chk = L.eval('function(s) local fn,err = load(s); if fn then return "OK" else return err end end')
env = L.execute('''
local E = {}
E.iif = function(c,a,b) if c then return a else return b end end
E.Text = function(s) return "T:"..tostring(s) end
E.Point = function(x,y) return "P:"..x..","..y end
for k,v in pairs(math) do E[k]=v end
E.string = string
return E
''')
evalf = L.eval('function(env, expr, t) local f,err = load("return "..expr, "e", "t", setmetatable({time=t}, {__index=env})); if not f then return "ERR "..err end; local ok,r = pcall(f); if ok then return tostring(r) else return "RTERR "..tostring(r) end end')
for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read()
    r = chk('return ' + s)
    exprs = re.findall(r'Expression = ("(?:[^"\\]|\\.)*")', s)
    bad = 0
    for e in exprs:
        ee = L.eval(e)  # unescape via Lua
        res = evalf(env, ee, 17)
        if res.startswith('ERR') or res.startswith('RTERR'):
            bad += 1
            print('  BAD EXPR', ee[:120], res[:160])
    print(p, r, len(exprs), 'expressions', bad, 'bad')
