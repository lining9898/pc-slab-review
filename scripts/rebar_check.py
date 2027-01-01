from dimension_chain import compare
from check import required_count,total_check

def evaluate(table,credits,rule,matched):
    result={}
    for axis,key in [('cross','2'),('width','1')]:
        bars=[(s,q,j) for v,s,q,j in table['bars'] if v.startswith(key)]
        req=rule.get(axis,{})
        need=req.get('count') or required_count(req.get('distance'),req.get('spacing'))
        reasons=[]
        chain=None
        if req.get('chain'):
            try:
                chain=compare(req['chain'],sum(q for s,q,j in bars))
                reasons.extend(['DH-015 '+w for w in chain['warnings']])
            except (KeyError, ValueError, TypeError) as exc:
                reasons.append(f'DH-015 待核 {exc}')
        dia=req.get('diameter')
        if not dia or any(s!='Φ'+str(dia) for s,q,j in bars):
            reasons.append('直径待核')
        known=req.get('effective')
        if known is not None and (type(known) is not int or not 0 <= known <= sum(q for s,q,j in bars)):
            raise ValueError('有效根数须为非负整数且不超过表列件数')
        if known is None:
            reasons.append('有效根数待核')
        if not matched:
            reasons.append('匹配待核')
        count,status=total_check(known,(credits or [(None,'桁架待核')]) if axis=='cross' else [],need)
        result[axis]=dict(credited=sum(c==1 for c,_ in credits) if axis=='cross' else 0,chain=chain,schedule=bars,ordinary=known,total=count,required=need,
                          status='、'.join(reasons) if reasons else status)
    return result
