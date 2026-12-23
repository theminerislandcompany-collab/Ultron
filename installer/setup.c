// Minimal Windows x64 installer. No shell commands or network access during setup.
#include <stdint.h>
#include <stddef.h>
#include "payload.h"
typedef void *Handle;
typedef const wchar_t *Path;
extern int MessageBoxW(Handle,Path,Path,unsigned);
extern void ExitProcess(unsigned) __attribute__((noreturn));
extern int SHGetFolderPathW(Handle,int,Handle,unsigned,wchar_t *);
extern int CreateDirectoryW(Path,Handle);
extern unsigned GetLastError(void);
extern unsigned GetFileAttributesW(Path);
extern Handle CreateFileW(Path,unsigned,unsigned,Handle,unsigned,unsigned,Handle);
extern int WriteFile(Handle,const void *,unsigned,unsigned *,Handle);
extern int CloseHandle(Handle);
extern int DeleteFileW(Path);
extern int MoveFileExW(Path,Path,unsigned);
extern wchar_t *lstrcatW(wchar_t *,Path);
extern wchar_t *lstrcpyW(wchar_t *,Path);
extern int lstrlenW(Path);
static wchar_t home[400], menu[400], dest[400], tmp[400];
static void fail(void){
 MessageBoxW(0,L"Installation incomplete. Close Ultron and check folder permissions, available disk space and path length before retrying.",L"Ultron Setup",16);
 ExitProcess(1);
}
static void put(Path folder,Path name,const unsigned char *data,unsigned length){
 lstrcpyW(dest,folder);
 lstrcatW(dest,name);
 lstrcpyW(tmp,dest);
 lstrcatW(tmp,L".installing");
 Handle h=CreateFileW(tmp,0x40000000,0,0,1,128,0);
 if(h==(Handle)(intptr_t)-1)fail();
 unsigned n=0;
 int ok=WriteFile(h,data,length,&n,0);
 if(!CloseHandle(h)||!ok||n!=length||!MoveFileExW(tmp,dest,1|8)){
  DeleteFileW(tmp);
  fail();
 }
}
void setup(void){
 if(MessageBoxW(0,L"Install Ultron 0.1 preview for this user?\n\nSetup will add or replace Ultron files in Local AppData and two Start menu entries. Full mode requires Python 3.11 or newer. Without Python the basic dashboard opens in your browser.",L"Ultron Setup",0x21)!=1)ExitProcess(0);
 if(SHGetFolderPathW(0,28,0,0,home)!=0||SHGetFolderPathW(0,2,0,0,menu)!=0||lstrlenW(home)>210||lstrlenW(menu)>210) fail();
 lstrcatW(home,L"\\UltronPreview");
 if(!CreateDirectoryW(home,0)&&GetLastError()!=183)fail();
 if(GetFileAttributesW(home)&0x400)fail();
 put(home,L"\\index.html",html,sizeof html);
 put(home,L"\\ultron.py",server,sizeof server);
 put(home,L"\\Start.cmd",launcher,sizeof launcher);
 put(menu,L"\\Ultron Preview.cmd",shortcut,sizeof shortcut);
 put(menu,L"\\Uninstall Ultron Preview.cmd",remove_app,sizeof remove_app);
 MessageBoxW(0,L"Installation complete. Open Ultron Preview from Start. To remove it use Uninstall Ultron Preview.",L"Ultron Setup",64);
 ExitProcess(0);
}
