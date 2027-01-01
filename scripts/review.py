import argparse,json
from pathlib import Path
from extract import extract,notes
import dimension_chain,outline,dbs
import slab_match,truss_check,rebar_check,report

def save(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8',errors='backslashreplace')

def audit(pc,config,out):
    save(out/'dimension_candidates.json',list(dimension_chain.candidates(pc)))
    tables=slab_match.tables(pc)
    lines=[(x,y,t) for x,y,t,l,r in pc if l=='叠合板_桁架筋' and isinstance(t,list)]
    plans=outline.details(pc)
    geometry={n:dbs.geometry(t,lines,plans.get(n)) if "DBS-" in n else truss_check.geometry(t,lines) for n,t in tables.items() if 'error' not in t}
    results=[]
    mapping=config.get('positions',{})
    unused=set(tables)
    template={}
    for pos in slab_match.placements(pc,config.get('windows')):
        tag=pos['id']
        name=pos['name']
        key=name if name in tables else name.removesuffix('F')
        unused.discard(key)
        t=tables.get(key,{'error':'无对应表'})
        problems=[]
        results.append(dict(**pos,issues=problems))
        rule=mapping.get(tag,{})
        template[tag]=rule or dict(source='',h=None,span=None,cross={},width={})
        if 'error' in t:
            problems.append(t['error'])
            continue
        geo,error=geometry[key]
        shape=outline.compare(pos['outline'],plans.get(key),name!=key)
        results[-1].update(shape=shape,floor=rule.get('floor',''),grid=rule.get('grid',''))
        L,W,_=t['size']
        if geo.get('length')==W:
            L,W=W,L
        lengths=[L]
        if not pos['box']:
            problems.append('轮廓缺失或重叠')
        else:
            w,h=pos['box']
            a,b=min([(w,h),(h,w)],key=lambda p:abs(p[0]-L)+abs(p[1]-W))
            lengths.append(a)
            if max(abs(a-L),abs(b-W))>2:
                problems.append('尺寸冲突')
        if error:
            problems.append(error)
        spec,credits=truss_check.evaluate(t,geo,rule,lengths)
        if spec.get('match') is not True:
            problems.append('剖面与型号待核')
        if not rule.get('source'):
            problems.append('结构区域待核')
        result=rebar_check.evaluate(t,credits,rule,not problems)
        results[-1].update(spec=spec,credits=credits,source=rule.get('source',''),**result)
    extra=sorted(unused | (set(mapping)-set(template)))
    save(out/'details.json',dict(tables=tables,geometry=geometry,plans=plans))
    save(out/'positions.json',dict(windows=config.get('windows'),positions=template))
    save(out/'results.json',results)
    report.write(out/'report.html',results,extra)
    print(f'{len(tables)} tables, {len(results)} positions, {len(extra)} unmatched keys')
    if not tables or not results:
        raise ValueError('未识别标准表格或板位，请检查图层、表格布局及图框范围')
    return results

def main():
    p=argparse.ArgumentParser()
    p.add_argument('structure',type=Path)
    p.add_argument('pc',type=Path)
    p.add_argument('--config',type=Path)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    out=args.out
    out.mkdir(parents=True,exist_ok=False)
    config=json.loads(args.config.read_text(encoding='utf-8-sig')) if args.config else {}
    def load(path,key):
        if path.suffix.lower()=='.json':
            return json.loads(path.read_text(encoding='utf8'))
        data=extract(path,out/(key+'.log'))
        save(out/(key+'.json'),data)
        return data
    save(out/'notes.json',list(notes(load(args.structure,'structure'))))
    audit(load(args.pc,'pc'),config,out)

if __name__=='__main__':
    main()
