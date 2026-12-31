"""DH-015: compare a confirmed ordinary-bar chain to geometry and schedule."""
import re


def positions(chain):
    points = [chain["start"]]
    for term in chain["gaps"]:
        match = re.fullmatch(r"(\d+(?:\.\d+)?)(?:[xX×*](\d+))?", str(term).strip())
        if not match:
            raise ValueError(f"尺寸段待核 {term}")
        step, count = float(match[1]), int(match[2] or 1)
        if step <= 0 or not 1 <= count <= 10000:
            raise ValueError("尺寸段超出范围")
        for _ in range(count):
            points.append(points[-1]+step)
    if len(points)<2 or abs(points[-1]+chain["end"]-chain["length"])>1:
        raise ValueError("尺寸链不闭合")
    return points


def compare(chain, scheduled):
    expected = positions(chain)
    drawn = sorted(set(chain["centres"]))
    tol = chain.get("tolerance", 2)
    missing = [p for p in expected if not any(abs(p-q)<=tol for q in drawn)]
    warnings = []
    if len(expected)!=len(drawn) or len(expected)!=scheduled:
        warnings.append(f"尺寸链{len(expected)}根，实画{len(drawn)}根，表列{scheduled}根")
    if drawn and (abs(drawn[0]-expected[0])>tol or abs(drawn[-1]-expected[-1])>tol):
        warnings.append("端部位置不符")
    if len(drawn)<len(expected) and len(missing)==len(expected)-len(drawn):
        warnings.append(f"疑缺位置（距起算边mm）{missing}")
    return dict(expected=len(expected), drawn=len(drawn), scheduled=scheduled,
                edges=[drawn[0],chain["length"]-drawn[-1]] if drawn else [],
                warnings=warnings)


def candidates(pc):
    for x,y,t,l,r in pc:
        if isinstance(t,str) and re.fullmatch(r"\s*\d+(?:\.\d+)?\s*[×xX*]\s*\d+\s*",t):
            yield [x,y,t,l,r]
