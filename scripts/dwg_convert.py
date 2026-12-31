import os, shutil, subprocess, tempfile
from pathlib import Path
from contextlib import contextmanager

def converter():
    local = Path(__file__).resolve().parents[1]/'.tools/dwg2dxf.exe'
    exe = os.getenv('DWG2DXF') or (str(local) if local.is_file() else shutil.which('dwg2dxf'))
    if not exe:
        raise RuntimeError("Install GNU LibreDWG and set DWG2DXF to its executable path.")
    return str(Path(exe).resolve())

@contextmanager
def drawing(path, log):
    path = Path(path)
    if path.suffix.lower() == '.dxf':
        yield path
        return
    with path.open('rb') as f:
        if path.suffix.lower() != '.dwg' or f.read(2) != b'AC':
            raise ValueError(f"{path.name} 文件头异常，请从 CAD 另存为普通 DWG/DXF")
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copyfile(path, Path(tmp)/'in.dwg')
        r = subprocess.run([converter(),'-o','out.dxf','in.dwg'], cwd=tmp,
                           capture_output=True,timeout=300)
        log.write_bytes(r.stdout+r.stderr)
        if r.returncode or not (Path(tmp)/'out.dxf').is_file():
            raise RuntimeError(f"Conversion failed: {log}")
        yield Path(tmp)/'out.dxf'

if __name__ == '__main__':
    subprocess.run([converter(),'--version'],check=True)
