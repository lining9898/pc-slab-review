import re

HEIGHTS = {130: 75, 140: 85, 150: 95, 160: 100, 180: 100}

def spec(lengths, h, model, section):
    if not lengths or any(v is None or v<=0 for v in lengths):
        return {"status":"板长待核"}
    m=re.fullmatch(r"([AB])([0-9]+)",model or "")
    required={v>3600 for v in lengths}
    kind="待核" if not m or len(required)>1 else ("需B型" if True in required and m[1]!="B" else "未触发B型" if False in required else "符合")
    target=HEIGHTS.get(h)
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


def classify_note(text, angle=0):
    """筛选候选标注，区域与方向需结合图元核实。"""
    t = re.sub(r"\s+", "", text).replace("＠", "@")
    t = re.sub(r"%%13[0-9]|\\U\+0084|\x84", "Φ", t)
    roles = [k for k in ("附加", "板顶", "面筋", "桁架加强", "吊点") if k in t]
    both = "双层双向" in t or "双向双层" in t
    kind = ("混合待核" if both else "排除") if roles else ("双层双向" if both else "待核")
    return kind, angle, re.findall(r"[ΦφØ]?(\d+)@(\d+)", t)

def required_count(distance, spacing):
    from decimal import Decimal, ROUND_CEILING
    if distance is None or spacing is None or distance <= 0 or spacing <= 0:
        return None
    return int((Decimal(str(distance))/Decimal(str(spacing))).to_integral_value(rounding=ROUND_CEILING)) + 1

if __name__=="__main__":
    assert spec([3600],130,"A75",75)["kind"]=="未触发B型"
    assert spec([3601],140,"A90",90)["kind"]=="需B型"
    assert spec([3500,3800],160,"B100",100)["kind"]=="待核"
    assert spec([4620,4320],140,"B80",80)["delta"]==-5
    assert credit(True,[(0,3060),(3460,3720)],(0,3720))[0]==0
    assert credit(True,[(0,200),(150,400)],(0,400))[0]==1
    assert credit(True,[(0,300)],(0,400))[0] is None
    assert credit(False,[(0,400)],(0,400))[0]==0
    assert total_check(9,[(1,"")]*5,14)==(14,"达到")
    assert total_check(10,[(1,"")]*5,14)==(15,"达到")
    assert total_check(9,[(1,"")]*4+[(0,"断开")],14)==(13,"不足")
    assert total_check(9,[(1,"")]*4+[(None,"端缩")],14)==(13,"待核")
    assert classify_note("%%1328@150双层双向拉通", -70)==("双层双向",-70,[("8","150")])
    assert classify_note("附加Φ8@150",90)[0]=="排除"
    assert classify_note("桁架加强筋",0)[0]=="排除"
    assert classify_note("双层双向板顶附加")[0]=="混合待核"
    assert required_count(1560,150)==12
    assert required_count(3560,150)==25
    assert required_count(2760,130)==23
    assert required_count(None,150) is None
    for h, height in [(130,75),(140,85),(150,95),(160,100),(180,100)]:
        assert spec([3620],h,f"B{height}",height)["delta"] == 0
    assert spec([3620],170,"B100",100)["target"] is None
    print("26 tests passed")
