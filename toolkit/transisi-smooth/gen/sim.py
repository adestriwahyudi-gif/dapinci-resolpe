"""Parse each .setting as Lua (syntax check) and evaluate its Fusion expressions per frame.

Usage: python3 sim.py <settings_dir> [frames]
Writes sim_<frames>.json next to settings dir: per transition, per frame values of the animated inputs.
Fails loudly on Lua syntax errors, nil results, NaN/inf, or wrong start/end states.
"""
import glob
import json
import math
import os
import sys

from lupa import LuaRuntime

LUA = r"""
local function mkenv()
  local env = {}
  env.ordered = function() return function(t) return t end end
  setmetatable(env, {__index = function(_, k)
    return function(t) if type(t) == 'table' then t.__regid = k end return t end
  end})
  return env
end

function parse_setting(text)
  local f, err = load('return ' .. text, 'setting', 't', mkenv())
  if not f then error('SYNTAX: ' .. err) end
  return f()
end

local function iif(c, a, b) if c then return a else return b end end
local function Point(x, y) return {X = x, Y = y, __point = true} end

function make_evaluator(group, nframes, clamp)
  local tools = group.Tools
  local comp = {RenderStart = 0, RenderEnd = nframes - 1}
  function comp:GetPrefs(k)
    if k == 'Comp.FrameFormat.Width' then return 1080 end
    if k == 'Comp.FrameFormat.Height' then return 1920 end
    error('pref ' .. tostring(k))
  end
  local defaults = {Size = 1, Angle = 0, Center = Point(0.5, 0.5), Mix = 0, Gain = 1, Brightness = 0,
                    XBlurSize = 0, Length = 0}
  local evalInput
  local function proxy(tn, t)
    return setmetatable({}, {__index = function(_, k)
      if k == 'GetValue' then return function(_, name, tt) return evalInput(tn, name, tt) end end
      return evalInput(tn, k, t)
    end})
  end
  evalInput = function(tn, iname, t)
    local tool = tools[tn]
    if not tool then error('no tool ' .. tostring(tn)) end
    local inp = tool.Inputs[iname]
    if inp == nil then
      if defaults[iname] ~= nil then return defaults[iname] end
      error('no input ' .. tn .. '.' .. tostring(iname))
    end
    if inp.SourceOp then
      local src = tools[inp.SourceOp]
      if src.__regid ~= 'LUTLookup' then error('unsupported modifier ' .. src.__regid) end
      local p = (t - comp.RenderStart) / (comp.RenderEnd - comp.RenderStart)
      if clamp then if p < 0 then p = 0 elseif p > 1 then p = 1 end end
      local sc = src.Inputs.Scale and src.Inputs.Scale.Value or 1
      local of = src.Inputs.Offset and src.Inputs.Offset.Value or 0
      return p * sc + of
    end
    if inp.Expression then
      local code = inp.Expression
      local body = (code:sub(1, 1) == ':') and code:sub(2) or ('return ' .. code)
      local env = setmetatable({time = t, comp = comp, iif = iif, Point = Point, math = math,
        abs = math.abs, exp = math.exp, sin = math.sin, cos = math.cos, pi = math.pi, floor = math.floor,
        min = math.min, max = math.max},
        {__index = function(_, k)
          if tools[k] then return proxy(k, t) end
          if tool.Inputs[k] ~= nil then return evalInput(tn, k, t) end
          error('unknown name in expression of ' .. tn .. '.' .. iname .. ': ' .. tostring(k))
        end})
      local f, err = load(body, tn .. '.' .. iname, 't', env)
      if not f then error('EXPR SYNTAX ' .. tn .. '.' .. iname .. ': ' .. err) end
      local v = f()
      if v == nil then error('nil from ' .. tn .. '.' .. iname) end
      return v
    end
    return inp.Value
  end
  return evalInput
end
"""

WATCH = [("XfA", "Size"), ("XfA", "Angle"), ("XfA", "Center"), ("XfB", "Size"), ("XfB", "Angle"),
         ("XfB", "Center"), ("XfA", "ShutterAngle"), ("BlA", "Length"), ("BlB", "Length"), ("DisAB", "Mix"),
         ("Flash", "Gain"), ("Flash", "Brightness"), ("SoftBlur", "XBlurSize"), ("XfRed", "Size"),
         ("XfBlue", "Size")]


def to_py(v):
    if isinstance(v, (int, float)):
        return float(v)
    # Lua table (point)
    try:
        if v["__point"] or v["X"] is not None:
            return [float(v["X"]), float(v["Y"])]
    except Exception:
        pass
    try:
        return [float(v[1]), float(v[2])]
    except Exception:
        raise ValueError("bad value %r" % (v,))


def main():
    sdir = sys.argv[1]
    nframes = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute(LUA)
    out = {}
    problems = []
    for path in sorted(glob.glob(os.path.join(sdir, "Edit", "Transitions", "*", "*.setting"))):
        title = os.path.basename(path)[:-8]
        text = open(path, encoding="utf-8").read()
        root = lua.globals().parse_setting(text)
        gname = root["ActiveTool"]
        group = root["Tools"][gname]
        assert group is not None and group["__regid"] == "GroupOperator", title
        ins = group["Inputs"]
        assert ins["MainInput1"]["SourceOp"] == "XfA" and ins["MainInput2"]["SourceOp"] == "XfB", title
        mo = group["Outputs"]["MainOutput1"]["SourceOp"]
        assert group["Tools"][mo] is not None, title
        # every SourceOp inside the group must resolve
        for tn in list(group["Tools"].keys()):
            tool = group["Tools"][tn]
            for iname in list(tool["Inputs"].keys()):
                inp = tool["Inputs"][iname]
                if inp["SourceOp"] is not None:
                    assert group["Tools"][inp["SourceOp"]] is not None, (title, tn, iname)
        for k in list(ins.keys()):
            src = ins[k]["SourceOp"]
            assert group["Tools"][src] is not None, (title, k)
        ev = lua.globals().make_evaluator(group, nframes, True)
        rows = {}
        for tn, iname in WATCH:
            if group["Tools"][tn] is None:
                continue
            series = []
            for f in range(nframes):
                v = to_py(ev(tn, iname, f))
                vals = v if isinstance(v, list) else [v]
                if any(math.isnan(x) or math.isinf(x) for x in vals):
                    problems.append("%s %s.%s frame %d = %r" % (title, tn, iname, f, v))
                series.append(v)
            rows["%s.%s" % (tn, iname)] = series
        # start / end states
        def close(a, b, tol=1e-3):
            if isinstance(a, list):
                return all(abs(x - y) < 1e-3 for x, y in zip(a, b))
            return abs(a - b) < tol
        checks = [("XfA.Size", 0, 1), ("XfA.Angle", 0, 0), ("XfA.Center", 0, [0.5, 0.5]), ("DisAB.Mix", 0, 0),
                  ("XfB.Size", -1, 1), ("XfB.Angle", -1, 0), ("XfB.Center", -1, [0.5, 0.5]), ("DisAB.Mix", -1, 1),
                  ("BlA.Length", 0, 0), ("BlB.Length", -1, 0), ("Flash.Gain", 0, 1), ("Flash.Gain", -1, 1),
                  ("XfRed.Size", 0, 1), ("XfRed.Size", -1, 1), ("SoftBlur.XBlurSize", 0, 0),
                  ("SoftBlur.XBlurSize", -1, 0)]
        for key, idx, want in checks:
            tol = 0.004 if ("Length" in key or "BlurSize" in key) else 1e-3
            if key in rows and not close(rows[key][idx], want, tol):
                problems.append("%s %s[%d] = %r (want %r)" % (title, key, idx, rows[key][idx], want))
        out[title] = rows
    with open(os.path.join(sdir, "sim_%d.json" % nframes), "w") as f:
        json.dump(out, f)
    print("checked", len(out), "transitions at", nframes, "frames")
    for p in problems:
        print("PROBLEM", p)
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
