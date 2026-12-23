Unicode true
!include "MUI2.nsh"
!include "x64.nsh"
!include "LogicLib.nsh"
!include "WinVer.nsh"
!define REGKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\UltronDesktop"
Name "Ultron"
OutFile "..\Ultron-Setup-x64.exe"
InstallDir "$LOCALAPPDATA\Programs\Ultron"
RequestExecutionLevel user
SetCompressor /SOLID lzma
VIProductVersion "0.5.0.0"
VIAddVersionKey "ProductName" "Ultron"
VIAddVersionKey "FileDescription" "Ultron Windows x64 offline setup"
VIAddVersionKey "FileVersion" "0.5.0"
VIAddVersionKey "LegalCopyright" "Ultron contributors"
!define MUI_ABORTWARNING
!define MUI_WELCOMEPAGE_TITLE "Install Ultron 0.5"
!define MUI_WELCOMEPAGE_TEXT "This installs Ultron and its private Python runtime for your Windows account. No separate Python installation is needed.$\r$\n$\r$\nUltron opens in your default browser. Internet access is optional for local tasks and required for online AI services.$\r$\n$\r$\nClose previous versions before continuing."
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\Ultron.exe"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH
!insertmacro MUI_LANGUAGE "English"
!macro checkRunning
 System::Call 'kernel32::OpenMutexW(i 0x100000,i 0,w "Local\UltronDesktop_8771") p.r0'
 StrCmp $0 0 +3
 MessageBox MB_ICONSTOP "Use Quit Ultron in the dashboard before continuing." /SD IDOK
 Abort
!macroend
Function .onInit
 ${IfNot} ${RunningX64}
 ${OrIfNot} ${AtLeastWin10}
 MessageBox MB_ICONSTOP "Windows 10 or newer, x64, is required." /SD IDOK
 Abort
 ${EndIf}
 !insertmacro checkRunning
FunctionEnd
Function un.onInit
 !insertmacro checkRunning
FunctionEnd
Section "Ultron and offline runtime (required)"
 SectionIn RO
 SetShellVarContext current
 SetOutPath "$INSTDIR"
 File "Ultron.exe"
 File "Ultron.ico"
 File "..\calculator.ps1"
 File "..\index.html"
 File "..\ultron.py"
 SetOutPath "$INSTDIR\runtime"
 File "${RUNTIME}\*.*"
 SetOutPath "$INSTDIR"
 WriteUninstaller "$INSTDIR\Uninstall.exe"
 CreateShortcut "$SMPROGRAMS\Ultron.lnk" "$INSTDIR\Ultron.exe" "" "$INSTDIR\Ultron.ico" 0
 WriteRegStr HKCU "${REGKEY}" "DisplayName" "Ultron"
 WriteRegStr HKCU "${REGKEY}" "DisplayVersion" "0.5.0"
 WriteRegStr HKCU "${REGKEY}" "DisplayIcon" "$INSTDIR\Ultron.exe"
 WriteRegStr HKCU "${REGKEY}" "InstallLocation" "$INSTDIR"
 WriteRegStr HKCU "${REGKEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
 WriteRegDWORD HKCU "${REGKEY}" "NoModify" 1
 WriteRegDWORD HKCU "${REGKEY}" "NoRepair" 1
SectionEnd
Section "Desktop shortcut"
 CreateShortcut "$DESKTOP\Ultron.lnk" "$INSTDIR\Ultron.exe" "" "$INSTDIR\Ultron.ico" 0
SectionEnd
Section "Uninstall"
 SetShellVarContext current
 Delete "$SMPROGRAMS\Ultron.lnk"
 Delete "$DESKTOP\Ultron.lnk"
 Delete "$INSTDIR\Ultron.exe"
 Delete "$INSTDIR\Ultron.ico"
 Delete "$INSTDIR\calculator.ps1"
 Delete "$INSTDIR\ultron.py"
 Delete "$INSTDIR\index.html"
 !include "runtime-files.nsh"
 RMDir "$INSTDIR\runtime"
 Delete "$INSTDIR\Uninstall.exe"
 RMDir "$INSTDIR"
 DeleteRegKey HKCU "${REGKEY}"
SectionEnd
