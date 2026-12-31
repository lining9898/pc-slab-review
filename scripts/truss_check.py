from check import spec,credit
from collections import defaultdict

def geometry(table,lines):
    x,y=table['xy']
    hh=[(a,b,t[1][0]-a,t[2][1]-b) for a,b,t in lines
        if x-11500<a<x-1000 and y-7500<b<y+7500 and len(t)==5 and t[1][0]-a>=250]
    sections={(a,b,d-b) for a,b,j,h in hh if h>0 for c,d,k,g in hh
              if c==a and k==j and g<0 and 65<=d-b<=150}
    if len(sections)!=1:
        return {},'剖面待核'
    a,b,actual=sections.pop()
    tracks=defaultdict(list)
    for c,d,k,g in hh:
        if g<0 and b-4800<d<b-400:
            tracks[d].append((c,c+k))
    expected=sorted(j for v,s,q,j in table['bars'] if v.startswith('4') for _ in range(q))
    if sorted(end-start for line in tracks.values() for start,end in line)!=expected:
        return dict(section=actual),'桁架料表与图形未匹配'
    return dict(section=actual,tracks=list(tracks.values())),None

def evaluate(table,geo,rule,lengths):
    models={s for v,s,q,j in table['bars'] if v.startswith('4')}
    model=next(iter(models)) if len(models)==1 else ''
    result=spec(lengths,rule.get('h'),model,geo.get('section'))
    span=rule.get('span')
    if span is None and rule.get('end_margin') is not None and geo.get('tracks'):
        x=min(a for line in geo['tracks'] for a,b in line)
        span=(x,x+lengths[0]-2*rule['end_margin'])
    credits=[credit(True,line,span) for line in geo.get('tracks',[])]
    return dict(model=model,**result),credits

