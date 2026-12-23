"""Reproduce the x64 setup using Linux x86_64 GCC and GNU ld with i386pep."""
import subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[1]
out = root / 'Ultron-Setup-x64.exe'
files = dict(html='index.html',server='ultron.py',launcher='Start.cmd',
             shortcut='installer/shortcut.cmd',remove_app='installer/remove.cmd')
libs = dict(kernel32='ExitProcess CreateDirectoryW GetLastError GetFileAttributesW CreateFileW WriteFile CloseHandle DeleteFileW MoveFileExW lstrcatW lstrcpyW lstrlenW',
            user32='MessageBoxW',shell32='SHGetFolderPathW')
with TemporaryDirectory() as work:
    def run(*args):
        sp.run(args,cwd=work,check=True)
    with open(Path(work)/'payload.h','w') as header:
        for name, path in files.items():
            data=(root/path).read_bytes().replace(b'\r\n',b'\n')
            if path.endswith('.cmd'):
                data=data.replace(b'\n',b'\r\n')
            print('static const unsigned char '+name+'[]={'+','.join(map(str,data))+'};',file=header)
    for lib, exports in libs.items():
        # Generate import libraries only. Stub DLLs never ship.
        (Path(work)/'exports.def').write_text('LIBRARY '+lib+'.dll\nEXPORTS\n'+'\n'.join(exports.split())+'\n')
        (Path(work)/'stub.c').write_text(''.join('void '+s+'(void){}\n' for s in exports.split()))
        run('gcc','-fno-ident','-fno-asynchronous-unwind-tables','-c','stub.c')
        run('ld','-mi386pep','--dll','--no-insert-timestamp','exports.def','stub.o','-o',lib+'.dll','--out-implib',lib+'.a')
    run('gcc','-mabi=ms','-fshort-wchar','-mno-red-zone','-Os','-fpie','-fno-ident','-ffreestanding','-fno-stack-protector','-fno-asynchronous-unwind-tables','-I.', '-c',root/'installer/setup.c')
    run('ld','-mi386pep','--no-insert-timestamp','--subsystem','windows','--nxcompat','--dynamicbase','-s','-e','setup','setup.o',*[lib+'.a' for lib in libs],'-o',out)
    run('gcc','-I.',root/'installer/test_setup.c','-o','check')
    run('./check')
    binary=out.read_bytes()
    for path in files.values():
        data=(root/path).read_bytes().replace(b'\r\n',b'\n')
        if path.endswith('.cmd'):
            data=data.replace(b'\n',b'\r\n')
        assert data in binary, path
    print('Installer simulation and embedded payload checks passed')
