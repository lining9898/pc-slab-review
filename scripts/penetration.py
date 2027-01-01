"""针对同一穿板候选段，按已核实的图纸证据判定，标高采用同一基准。"""


def classify(*, slab_bottom, slab_top, start=None, end=None,
             aligned=False, conflict=False, evidence=False,
             turns_above=False, opening=None):
    """start/end 为该点连续竖段的两端。opening 仅指已核实有无对应预留。"""
    if conflict or not aligned or not evidence or not slab_bottom < slab_top:
        return "待核"
    if start is None or end is None:
        return "暂不报漏洞，转弯标高待核" if turns_above else "待核"
    low, high = sorted((start, end))
    if turns_above and low <= slab_top:
        return "待核"
    if low > slab_top or high < slab_bottom:
        return "该段不穿板"
    if low < slab_bottom and high > slab_top:
        if opening is False:
            return "疑似漏洞"
        return "穿板，核尺寸及位置" if opening is True else "穿板，预留待核"
    return "待核"
