import hashlib,sys,zipfile
from pathlib import Path
def pack(root,ret):
    root=Path(root);ret=Path(ret)
    if ret.exists():raise FileExistsError(ret)
    files=sorted(p for p in root.rglob('*') if p.is_file() and p!=root/'SHA256SUMS')
    with (root/'SHA256SUMS').open('w') as f:
        for p in files:
            with p.open('rb') as b: h=hashlib.file_digest(b,'sha256').hexdigest()
            f.write(f'{h}  {p.relative_to(root).as_posix()}\n')
    with zipfile.ZipFile(ret,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(root.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(root).as_posix())
    with zipfile.ZipFile(ret) as z:
        if z.testzip() is not None:raise ValueError('bad return zip')
    with ret.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
    print(f'{ret} {ret.stat().st_size} bytes\n{h}')
if __name__=='__main__':pack(*sys.argv[1:])
