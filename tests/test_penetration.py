import unittest
from scripts.penetration import classify


class PenetrationTests(unittest.TestCase):
    def test_segments(self):
        def check(**kw):
            return classify(slab_bottom=0, slab_top=130, aligned=True,
                            evidence=True, opening=False, **kw)

        self.assertEqual(check(), "待核")
        self.assertEqual(check(turns_above=True), "暂不报漏洞，转弯标高待核")
        self.assertEqual(check(start=3000, end=2200), "该段不穿板")
        self.assertEqual(check(start=3000, end=-100), "疑似漏洞")
        self.assertEqual(check(start=-100, end=200, conflict=True), "待核")
        self.assertEqual(check(start=130, end=-100), "待核")
        self.assertEqual(check(start=3000, end=-100, turns_above=True), "待核")
