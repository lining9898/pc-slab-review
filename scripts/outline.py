"""Compare orthogonal CAD outlines without assuming a mirror transformation."""
def normalize(points):
    x,y=zip(*points)
    return [(a-min(x),b-min(y)) for a,b in points]

def edges(p):
    return list(zip(p,p[1:]+p[:1]))

def compare(plan,detail,mirror=False,tol=2):
    if not plan or not detail:
        return '轮廓待核'
    p,q=normalize(plan),normalize(detail)
    for z in (p,q):
        if len(set(z))<4 or any(x!=a and y!=b for (x,y),(a,b) in edges(z)):
            return '非正交或无效轮廓待核'
    if mirror:
        q=normalize([(-x,y) for x,y in q])
    def fits(a,b):
        segments=edges(b)
        for (x,y),(u,v) in edges(a):
            # Include intermediate samples so a notch cannot disappear on a long edge.
            cuts={0,1}
            for i,j in b:
                t=(i-x)/(u-x) if u!=x else (j-y)/(v-y) if v!=y else 0
                if 0<t<1:
                    cuts.add(t)
            ts=sorted(cuts)
            for t in ts+[(l+r)/2 for l,r in zip(ts,ts[1:])]:
                i,j=x+t*(u-x),y+t*(v-y)
                if not any(min(c,e)-tol<=i<=max(c,e)+tol and min(d,f)-tol<=j<=max(d,f)+tol
                           for (c,d),(e,f) in segments):
                    return False
        return True
    for _ in range(4):
        if fits(p,q) and fits(q,p):
            return '轮廓匹配'
        q=normalize([(-y,x) for x,y in q])
    return '外轮廓或切角差异'

def details(rows):
    from collections import defaultdict
    titles=defaultdict(list)
    plans=[]
    for x,y,t,l,_ in rows:
        if l=='构件_详图大标题' and isinstance(t,str):
            titles[t.strip()].append((x,y))
        if l=='PKPM-主要轮廓线' and isinstance(t,list) and len(t)>=4:
            a,b=zip(*t)
            if min(max(a)-min(a),max(b)-min(b))>300:
                plans.append((min(a),min(b),t))
    out={}
    for n,pts in titles.items():
        if len(pts)!=1:
            continue
        x,y=pts[0]
        hits=[p for a,b,p in plans if abs(a-x)<9500 and y<b<y+15500]
        if len(hits)==1:
            out[n]=hits[0]
    return out
