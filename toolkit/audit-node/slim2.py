import re,sys
from analyze import parse,targets
SRC,OUT,PREFIX,RENDERER=sys.argv[1:5]
BAKESUB=sys.argv[5] if len(sys.argv)>5 else 'bake'
BAKEDIR=r"D:\\Video Kerja\\Shorts Animasi Bisnis\\uji_ramping\\"+BAKESUB+r"\\"
s,groups=parse(SRC)
import re as _r
GEND=int(_r.search(r'GlobalRange = \{ 0, (\d+)',s).group(1))
tg=[t for t in targets(groups) if not t['anim']]
fname={'BoardT33':'A_BoardT33_0000.exr','FloorM2':'A_FloorM2_0000.exr'}
def loader(name,fn,indent):
    I='\t'*indent
    return f'''{I}{name} = Loader {{
{I}	Clips = {{
{I}		Clip {{
{I}			ID = "Clip1",
{I}			Filename = "{BAKEDIR}{fn}",
{I}			FormatID = "OpenEXRFormat",
{I}			LengthSetManually = true,
{I}			TrimIn = 0,
{I}			TrimOut = 0,
{I}			ExtendFirst = 0,
{I}			ExtendLast = {GEND},
{I}			Loop = 1,
{I}			AspectMode = 0,
{I}			Depth = 0,
{I}			TimeCode = 0,
{I}			GlobalStart = 0,
{I}			GlobalEnd = {GEND}
{I}		}}
{I}	}},
{I}	Inputs = {{
{I}		["Clip1.OpenEXRFormat.RedName"] = Input {{ Value = FuID {{ "R" }}, }},
{I}		["Clip1.OpenEXRFormat.GreenName"] = Input {{ Value = FuID {{ "G" }}, }},
{I}		["Clip1.OpenEXRFormat.BlueName"] = Input {{ Value = FuID {{ "B" }}, }},
{I}		["Clip1.OpenEXRFormat.AlphaName"] = Input {{ Value = FuID {{ "A" }}, }},
{I}	}},
{I}	ViewInfo = OperatorInfo {{ Pos = {{ -110, 0 }} }},
{I}}},
'''
bygroup={}
for t in tg: bygroup.setdefault(t['group'],set()).add(t['src'])
removed=0
for g,srcs in bygroup.items():
    m=re.search(r'^\t\t'+g+r' = GroupOperator \{\n(.*?)^\t\t\},',s,re.M|re.S)
    body=m.group(1); tools=groups[g]
    keep={n for n,(t,b) in tools.items() if n not in srcs}
    # iteratively drop tools only feeding srcs/removed
    # compute set of tools referenced by kept tools (excluding srcs which become loaders)
    while True:
        refd=set()
        for n in keep:
            refd|=set(re.findall(r'SourceOp = "(\w+)"',tools[n][1]))
        refd|=set(re.findall(r'InstanceOutput \{ SourceOp = "(\w+)"',body))
        drop={n for n in keep if n not in refd and tools[n][0]!='Shape3D'}
        if not drop: break
        keep-=drop
    newbody=body
    for n,(t,b) in tools.items():
        blk=re.search(r'^\t\t\t\t'+n+r' = \w+ \{\n.*?^\t\t\t\t\},\n',newbody,re.M|re.S)
        if n in srcs:
            newbody=newbody.replace(blk.group(0),loader(n,PREFIX+'_'+n+'_0000.exr',4)); removed+=1
        elif n not in keep:
            newbody=newbody.replace(blk.group(0),''); removed+=1
    s=s.replace(body,newbody)
if RENDERER=='gpu':
    s=s.replace('FuID { "RendererSoftware" }','FuID { "RendererOpenGL" }')
open(OUT,'w').write(s)
print('targets',len(tg),'removed/replaced',removed)
