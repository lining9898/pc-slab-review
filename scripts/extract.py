from dwg_convert import drawing
from check import classify_note

def extract(path, log):
    import ezdxf
    from ezdxf.disassemble import recursive_decompose
    with drawing(path,log) as src:
        doc=ezdxf.readfile(src)
    out=[]
    for e in recursive_decompose(doc.modelspace()):
        k,l=e.dxftype(),e.dxf.layer
        if k in ('TEXT','MTEXT','ATTRIB'):
            u=e.dxf.insert
            t=e.plain_text() if k=='MTEXT' else e.dxf.text
            angle=e.get_rotation() if k=='MTEXT' else e.dxf.get('rotation',0)
            out.append([round(u.x),round(u.y),t,l,angle])
        elif k in ('LINE','LWPOLYLINE'):
            pts=[e.dxf.start,e.dxf.end] if k=='LINE' else e.get_points('xy')
            if len(pts):
                out.append([round(pts[0][0]),round(pts[0][1]),[[round(p[0]),round(p[1])] for p in pts],l,0])
    return out

def notes(rows):
    for x,y,t,l,r in rows:
        if isinstance(t,str):
            kind,angle,values=classify_note(t,r)
            if values or '板厚' in t or 'h=' in t:
                yield [x,y,t,l,angle,kind,values]
