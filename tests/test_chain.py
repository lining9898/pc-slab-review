import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from dimension_chain import compare
from rebar_check import evaluate

class Chain(unittest.TestCase):
    def setUp(self):
        self.c=dict(length=650,start=25,gaps=['150×3',150],end=25,centres=[175,325,475,625])
    def test_missing(self):
        r=compare(self.c,4)
        self.assertEqual((r['expected'],r['drawn'],r['edges']),(5,4,[175,25]))
        self.assertIn('25',r['warnings'][-1])
    def test_internal_shift(self):
        self.assertFalse(compare(dict(self.c,centres=[25,165,325,475,625]),5)['warnings'])
    def test_end(self):
        self.assertTrue(compare(dict(self.c,centres=[25,175,325,475]),4)['warnings'])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            compare(dict(self.c,length=700),4)
    def test_override(self):
        r=evaluate(dict(bars=[('1','Φ8',4,900)]),[],dict(width=dict(chain=self.c,effective=4,count=4,diameter=8)),True)
        self.assertIn('DH-015',r['width']['status'])
