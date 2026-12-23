// Run the same installer logic against simulated filesystem and dialog APIs.
#include <assert.h>
#include <stdlib.h>
#include <setjmp.h>
#include <wchar.h>
#include "setup.c"
static int cancel, diskfull, writes, moves, deletes;
static jmp_buf end;
void ExitProcess(unsigned code){longjmp(end,1+code);}
int MessageBoxW(Handle h,Path a,Path b,unsigned mode){return cancel?2:1;}
int SHGetFolderPathW(Handle h,int id,Handle t,unsigned f,wchar_t *out){
 wcscpy(out,id==28?L"C:\\Local":L"C:\\Programs");return 0;
}
int CreateDirectoryW(Path p,Handle h){return 1;}
unsigned GetLastError(void){return 0;}
unsigned GetFileAttributesW(Path p){return 16;}
Handle CreateFileW(Path p,unsigned a,unsigned b,Handle c,unsigned d,unsigned e,Handle f){
 assert(wcsstr(p,L".installing")&&d==1);return (Handle)1;
}
int WriteFile(Handle h,const void *p,unsigned n,unsigned *done,Handle o){
 assert(n>0);writes++;*done=diskfull?0:n;return 1;
}
int CloseHandle(Handle h){return 1;}
int DeleteFileW(Path p){deletes++;return 1;}
int MoveFileExW(Path a,Path b,unsigned mode){
 const Path paths[]={L"C:\\Local\\UltronPreview\\index.html",L"C:\\Local\\UltronPreview\\ultron.py",L"C:\\Local\\UltronPreview\\Start.cmd",L"C:\\Programs\\Ultron Preview.cmd",L"C:\\Programs\\Uninstall Ultron Preview.cmd"};
 assert(moves<5&&!wcscmp(paths[moves],b));moves++;return 1;
}
wchar_t *lstrcatW(wchar_t *d,Path s){return wcscat(d,s);}
wchar_t *lstrcpyW(wchar_t *d,Path s){return wcscpy(d,s);}
int lstrlenW(Path p){return wcslen(p);}
static int attempt(void){int rc=setjmp(end);if(!rc)setup();return rc-1;}
int main(void){
 cancel=1;assert(attempt()==0&&!writes);
 cancel=0;diskfull=1;assert(attempt()==1&&deletes==1&&!moves);
 diskfull=0;assert(attempt()==0&&moves==5&&writes==6);
}
