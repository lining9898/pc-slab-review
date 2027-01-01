import sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import outline,review,slab_match,dbs,check

class Slabs(unittest.TestCase):
    def test_shape(self):
        box=[[0,0],[2000,0],[2000,1200],[0,1200]]
        cut=box[:2]+[[2000,900],[1850,900],[1850,1200],box[-1]]
        self.assertIn('差异',outline.compare(box,cut))
        self.assertEqual(outline.compare([[-y,x] for x,y in cut],cut),'轮廓匹配')
        self.assertEqual(outline.compare([[-x,y] for x,y in cut],cut,True),'轮廓匹配')

    def test_ids(self):
        for name in ['DB-1','WDB-4F','8F-DBS-22','10F-DBS-45F']:
            self.assertTrue(slab_match.NAME.fullmatch(name))

    def test_split(self):
        self.assertEqual(check.credit(True,[(0,50),(80,100)],(0,100))[0],0)
        self.assertIsNone(check.credit(True,[(0,90)],(0,100))[0])

    def test_dbs_review(self):
        n='8F-DBS-22'
        rows=[]
        def put(x,y,t,l='构件_图表文字'):
            rows.append([x,y,t,l,0])
        put(0,0,n)
        put(800,0,'3200×1200×60')
        for y,line in enumerate([['1','Φ8','20','3400'],['2','Φ8','7','3400'],['4','A75','1','3100']]):
            for i,t in enumerate(line):
                put(i*400,6200-y*240,t)
        put(0,-3000,n,'构件_详图大标题')
        rect=[[0,0],[3200,0],[3200,1200],[0,1200]]
        for x,y,l in [(3000,500,'PKPM-主要轮廓线'),(20000,0,'PC-板-预制叠合板-轮廓线')]:
            put(x,y,[[x+i,y+j] for i,j in rect],l)
        put(21000,500,n,'构件编号')
        for y,h in [(850,-8),(3000,8),(3075,-8)]:
            put(3050,y,[[3050,y],[6150,y],[6150,y+h],[3050,y+h],[3050,y]],'叠合板_桁架筋')
        rule=dict(source='synthetic',h=130,span=[3050,6150],cross=dict(diameter=8,effective=7,count=7))
        with tempfile.TemporaryDirectory() as d:
            r=review.audit(rows,{'positions':{n+'@21000,500':rule}},Path(d))[0]
            self.assertEqual(r['shape'],'轮廓匹配')
            self.assertEqual(r['cross']['total'],8)
            self.assertEqual(r['cross']['status'],'达到')
            self.assertEqual(r['cross']['credited'],1)
