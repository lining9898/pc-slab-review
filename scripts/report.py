from html import escape

def write(path,results,unused):
    lines=['<!doctype html><meta charset="utf-8"><title>叠合板专项初审</title>',
           '<style>body{font:15px/1.7 sans-serif;margin:3%;color:#18344a}th,td{padding:9px;border-bottom:1px solid #ccc}th{background:#175460;color:white;position:sticky;top:0}tr:hover{background:#eef}</style>',
           f'<h1>叠合板专项初审 · {len(results)} 个标注位置</h1>',
           '<p>请核实转换日志、镜像方向及局部标注。根数为有效总数 / 目标，空值待核。高度差为实画减要求，单位 mm。不可替代结构验算。</p>',
           '<p>未匹配详图表或配置：'+escape(str(unused))+'</p>',
           '<table><tr><th>板号及坐标</th><th>定位与尺寸</th><th>桁架</th><th>高度差</th><th>跨向</th><th>宽向</th><th>依据</th></tr>']
    for r in results:
        def counts(axis):
            a=r.get(axis,{})
            return f"普通 {a.get('ordinary')} + 桁架 {a.get('credited')} ="+' '+f"{a.get('total')} / {a.get('required')} {a.get('status','待核')}"
        t=r.get('spec',{})
        cells=[' '.join(map(str,[r.get('floor',''),r.get('grid',''),r['id']])),str(r['issues'])+' '+r.get('shape','轮廓待核'),str(t.get('model',''))+' '+str(t.get('kind','待核'))+' '+str(r.get('credits','')),t.get('delta') if t.get('delta') is not None else '待核',counts('cross'),counts('width'),r.get('source','')]
        lines.append('<tr>'+''.join('<td>'+escape(str(c))+'</td>' for c in cells)+'</tr>')
    path.write_text(''.join(lines)+'</table>',encoding='utf8')
