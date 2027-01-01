"""PKPM-style model-space tables. All distances in mm."""
import collections,re
NAME=re.compile(r'(?:[A-Za-z0-9]+F-)?W?DBS?-\d+F?')

def tables(rows):
    cells=[(x,y,t.strip().replace(r'\U+0084','Φ').replace('\x84','Φ').replace(r'\U+00D7','×'))
           for x,y,t,l,r in rows if l=='构件_图表文字' and isinstance(t,str)]
    found={}
    for x,y,n in cells:
        if not NAME.fullmatch(n):
            continue
        if n in found:
            found[n]=dict(error='同号多表，请分区核对')
            continue
        lines=collections.defaultdict(list)
        for u,v,t in cells:
            if -800<u-x<3300 and -5<v-y<(10500 if 'DBS-' in n else 5500):
                lines[v].append((u,t))
        grid=[[t for _,t in sorted(lines[v])] for v in sorted(lines,reverse=True)]
        sizes=[t for t in grid[-1] if re.fullmatch(r'\d+×\d+×\d+',t)]
        bars=[]
        for line in grid:
            for i,v in enumerate(line[:-3]):
                symbol,q,length=line[i+1:i+4]
                if re.fullmatch('[124][a-z]?',v) and re.fullmatch('[ABΦ][0-9]+',symbol) and q.isdigit() and length.isdigit():
                    bars.append((v,symbol,int(q),int(length)))
        if len(sizes)!=1 or any(not any(v.startswith(k) for v,*_ in bars) for k in '124'):
            found[n]=dict(error='表格不完整',xy=[x,y])
        else:
            found[n]=dict(xy=[x,y],size=list(map(int,sizes[0].split('×'))),bars=bars)
    return found

def placements(rows, windows=None):
    boxes=[]
    for _,_,p,l,_ in rows:
        if l=='PC-板-预制叠合板-轮廓线' and isinstance(p,list):
            a,b=zip(*p)
            boxes.append((min(a),min(b),max(a),max(b),p))
    for x,y,t,l,_ in rows:
        if l not in ('PC-编号-预制板','构件编号') or not isinstance(t,str) or not NAME.fullmatch(t.strip()):
            continue
        if windows and not any(a<=x<=c and b<=y<=d for a,b,c,d in windows):
            continue
        t=t.strip()
        hits=[((c-a,d-b),p) for a,b,c,d,p in boxes if a<x<c and b<y<d]
        yield dict(id=f'{t}@{x},{y}',name=t,xy=[x,y],outline=hits[0][1] if len(hits)==1 else None,box=hits[0][0] if len(hits)==1 else None)
