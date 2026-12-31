import sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import review,slab_match,truss_check,rebar_check
from extract import extract
import ezdxf

class Review(unittest.TestCase):
    def test_pipeline(self):
        d=ezdxf.new()
        m=d.modelspace()
        def text(x,y,t,l='构件_图表文字'):
            m.add_text(t,dxfattribs={'insert':(x,y),'layer':l})
        text(0,0,'DB-1')
        text(500,0,'C30')
        text(1000,0,'3620×1000×60')
        for y,row in enumerate([['1','Φ8','25','1200'],['2','Φ8','7','3800'],['4','A75','1','3520']],1):
            for i,v in enumerate(row):
                text(i*400,y*150,v)
        for y,h in [(0,8),(75,-8),(-2000,-8)]:
            m.add_lwpolyline([(-6000,y),(-2480,y),(-2480,y+h),(-6000,y+h),(-6000,y)],dxfattribs={'layer':'叠合板_桁架筋'})
        text(10100,100,'DB-1F','PC-编号-预制板')
        m.add_lwpolyline([(10000,0),(13620,0),(13620,1000),(10000,1000)],dxfattribs={'layer':'PC-板-预制叠合板-轮廓线'})
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            d.saveas(out/'test.dxf')
            from preview import render
            render(out/'test.dxf',out/'test.png',(-7000,-3000,15000,3000))
            self.assertGreater((out/'test.png').stat().st_size,100)
            pc=extract(out/'test.dxf',out/'log')
            rule=dict(source='test',h=130,span=[-6000,-2480],cross=dict(diameter=8,effective=7,count=8))
            r=review.audit(pc,dict(positions={'DB-1F@10100,100':rule}),out)[0]
            self.assertEqual(r['spec']['kind'],'需B型')
            self.assertEqual(r['cross']['status'],'达到')
            self.assertIn('待核',r['width']['status'])
            self.assertTrue((out/'report.html').is_file())

