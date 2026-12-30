import re

def spec(lengths, h, model, section):
    if not lengths or any(v is None or v<=0 for v in lengths):
        return {"status":"板长待核"}
    m=re.fullmatch(r"([AB])([0-9]+)",model or "")
    required={v>3600 for v in lengths}
    kind="待核" if not m or len(required)>1 else ("需B型" if True in required and m[1]!="B" else "未触发B型" if False in required else "符合")
    target=h-50 if h and h>50 else None
    return dict(conflict=len(set(lengths))>1,kind=kind,target=target,
                delta=section-target if section is not None and target else None,
                match=int(m[2])==section if m and section is not None else None)

def credit(parallel, segments, span):
    if parallel is False: return 0,"异向"
    if parallel is not True or not segments: return None,"待核"
    parts=sorted((min(a,b),max(a,b)) for a,b in segments if a!=b)
    if not parts: return None,"待核"
    start,end=parts[0]
    for a,b in parts[1:]:
        if a>end: return 0,"断开"
        end=max(end,b)
    if not span or span[0]>=span[1]: return None,"有效区待核"
    if start>span[0] or end<span[1]: return None,"端部待核"
    return 1,"贯通"

def total_check(bars, credits, required):
    if bars is None or required is None:
        return None, "待核"
    known = bars + sum(v == 1 for v, _ in credits)
    if known >= required:
        return known, "达到"
    return known, "待核" if any(v is None for v, _ in credits) else "不足"

if __name__=="__main__":
    assert spec([3600],130,"A75",75)["kind"]=="未触发B型"
    assert spec([3601],140,"A90",90)["kind"]=="需B型"
    assert spec([3500,3800],160,"B100",100)["kind"]=="待核"
    assert spec([4620,4320],140,"B80",80)["delta"]==-10
    assert credit(True,[(0,3060),(3460,3720)],(0,3720))[0]==0
    assert credit(True,[(0,200),(150,400)],(0,400))[0]==1
    assert credit(True,[(0,300)],(0,400))[0] is None
    assert credit(False,[(0,400)],(0,400))[0]==0
    assert total_check(9,[(1,"")]*5,14)==(14,"达到")
    assert total_check(10,[(1,"")]*5,14)==(15,"达到")
    assert total_check(9,[(1,"")]*4+[(0,"断开")],14)==(13,"不足")
    assert total_check(9,[(1,"")]*4+[(None,"端缩")],14)==(13,"待核")
    print("12 tests passed")
