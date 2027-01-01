"""PKPM DBS dimension and truss extraction. Ambiguity stays unresolved."""
from collections import defaultdict

def geometry(table,lines,plan):
    if not plan:
        return {},'详图轮廓待核'
    xx,yy=zip(*plan)
    A,B,C,D=min(xx),min(yy),max(xx),max(yy)
    tracks=defaultdict(list)
    directions=set()
    for x,y,p in lines:
        if len(p)!=5 or not (A<=x<=C and B<=y<=D):
            continue
        u,v=p[1]
        if u-x>=150 and v==y and p[2][1]<y:
            tracks[y].append((x,u))
            directions.add('X')
        if v-y>=150 and u==x and p[2][0]>x:
            tracks[x].append((y,v))
            directions.add('Y')
    expected=sorted(j for k,s,q,j in table['bars'] if k.startswith('4') for _ in range(q))
    measured=sorted(b-a for line in tracks.values() for a,b in line)
    if len(directions)!=1 or measured!=expected:
        return {},'桁架方向或料表长度待核'
    axis=directions.pop()
    length=C-A if axis=='X' else D-B
    if sorted([C-A,D-B])!=sorted(table['size'][:2]):
        return {},'详图与料表尺寸待核'
    candidates=[]
    for x,y,p in lines:
        if len(p)!=5:
            continue
        u,v=p[1]
        if axis=='X' and A-1000<x<C+9000 and B-6000<y<D+6000 and u-x in expected and y==v:
            candidates.append((x,y,u-x,p[2][1]-y))
        if axis=='Y' and A-1000<x<C+9000 and B-1000<y<D and v-y in expected and u==x:
            candidates.append((y,x,v-y,p[2][0]-x))
    sections={(x,y,b-y) for x,y,w,h in candidates if h>0
              for a,b,l,g in candidates if g<0 and x==a and w==l and 65<=b-y<=150}
    geo=dict(tracks=list(tracks.values()),axis=axis,length=length)
    if len(sections)!=1:
        return geo,'剖面待核'
    geo['section']=sections.pop()[2]
    return geo,None

