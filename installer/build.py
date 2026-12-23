"""Build Ultron with NSIS 3.11 and the verified Windows x64 Python runtime."""
import hashlib
import os
import subprocess
import tempfile
import urllib.request
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent
version = '3.14.11'
digest = '52b9775fe08eb7344068fb2ea161482cd78fdccbbe921603271cd60aaaec5964'
url = f'https://www.python.org/ftp/python/{version}/python-{version}-embed-amd64.zip'
nsis = os.getenv('MAKENSIS', 'makensis')
with tempfile.TemporaryDirectory() as directory:
    archive = os.getenv('ULTRON_RUNTIME_ZIP') or urllib.request.urlretrieve(url, Path(directory)/'runtime.zip')[0]
    if hashlib.sha256(Path(archive).read_bytes()).hexdigest() != digest:
        raise ValueError('Python archive SHA-256 mismatch')
    runtime = Path(directory)/'runtime'
    with zipfile.ZipFile(archive) as z:
        z.extractall(runtime)
    include = root/'runtime-files.nsh'
    launcher = root/'Ultron.exe'
    try:
        include.write_text(''.join('Delete "$INSTDIR\\runtime\\'+p.name+'"\n' for p in sorted(runtime.iterdir())))
        subprocess.run([nsis,'-V2','Ultron.nsi'], cwd=root,check=True)
        subprocess.run([nsis,'-V2',f'-DRUNTIME={runtime}','Setup.nsi'],cwd=root,check=True)
    finally:
        include.unlink(missing_ok=True)
        launcher.unlink(missing_ok=True)
    target = root.parent/'Ultron-Setup-x64.exe'
    full = root.parent/'Ultron-0.3-Full-Offline-x64.exe'
    full.write_bytes(target.read_bytes())
    checksum = hashlib.sha256(target.read_bytes()).hexdigest()
    (root.parent/'SHA256SUMS').write_text(''.join(f'{checksum}  {f.name}\\n' for f in (target,full)))
