import re,json,sys
def parse(path):
    s=open(path).read()
    groups={}
    for m in re.finditer(r'^\t\t(\w+) = GroupOperator \{\n(.*?)^\t\t\},',s,re.M|re.S):
        g,b=m.group(1),m.group(2)
        tools={}
        for n,t,bb in re.findall(r'^\t\t\t\t(\w+) = (\w+) \{\n(.*?)^\t\t\t\t\},',b,re.M|re.S):
            tools[n]=(t,bb)
        groups[g]=tools
    return s,groups
def targets(groups):
    out=[]
    for g,tools in groups.items():
        def ups(n,seen):
            if n in seen or n not in tools: return
            seen.add(n)
            for src in re.findall(r'SourceOp = "(\w+)"',tools[n][1]):
                ups(src,seen)
        def animated(n):
            t,b=tools[n]
            if re.search(r'Expression = "(?:[^"\\]|\\.)*time',b): return True
            for src in re.findall(r'SourceOp = "(\w+)"',b):
                if src not in tools: return True   # spline/path or external input
                if tools[src][0] in ('BezierSpline','PolyPath','XYPath'): return True
            return False
        for n,(t,b) in tools.items():
            if t!='Shape3D': continue
            mi=re.search(r'MaterialInput = Input \{ SourceOp = "(\w+)"',b)
            if not mi: continue
            src=mi.group(1); sub=set(); ups(src,sub)
            anim=[x for x in sub if animated(x)]
            out.append(dict(group=g,shape=n,src=src,n_sub=len(sub),anim=anim,typ=tools[src][0]))
    return out
if __name__=='__main__':
    s,g=parse(sys.argv[1])
    for t in targets(g): print(t['group'],t['shape'],t['src'],t['typ'],t['n_sub'],t['anim'][:4])
