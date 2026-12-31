"""Render a selected model-space window to PNG, without modifying the source."""
import sys
from pathlib import Path
import ezdxf,pymupdf
from ezdxf.addons.drawing import Frontend,RenderContext,layout,svg
from ezdxf.math import BoundingBox2d
from dwg_convert import drawing

def render(path,dest,box):
    if dest.exists():
        raise FileExistsError(dest)
    with drawing(path,dest.with_suffix('.conversion.log')) as source:
        doc=ezdxf.readfile(source)
    backend=svg.SVGBackend()
    Frontend(RenderContext(doc),backend).draw_layout(doc.modelspace())
    x,y,X,Y=box
    if X<=x or Y<=y:
        raise ValueError('xmin ymin xmax ymax')
    page=layout.Page(420,297,layout.Units.mm)
    content=backend.get_string(page,render_box=BoundingBox2d([(x,y),(X,Y)]))
    with pymupdf.open(stream=content.encode(),filetype='svg') as pdf:
        pdf[0].get_pixmap(matrix=pymupdf.Matrix(2,2)).save(str(dest))

if __name__=='__main__':
    render(Path(sys.argv[1]),Path(sys.argv[2]),list(map(float,sys.argv[3:])))
