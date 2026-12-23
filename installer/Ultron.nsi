Unicode true
Name "Ultron"
Icon "Ultron.ico"
OutFile "Ultron.exe"
RequestExecutionLevel user
SilentInstall silent
Section
  SetOutPath "$EXEDIR"
  System::Call 'kernel32::CreateMutexW(p 0,i 0,w "Local\UltronDesktop_8771") p.r0 ?e'
  Pop $1
  StrCmp $1 183 running
  ClearErrors
  ExecWait '"$EXEDIR\runtime\pythonw.exe" -I -B "$EXEDIR\ultron.py"' $2
  IfErrors failed
  StrCmp $2 0 done
  failed:
  MessageBox MB_ICONSTOP "Ultron could not start. Check that port 8771 is free or reinstall the application."
  Goto done
  running:
  ExecShell "open" "http://127.0.0.1:8771/"
  done:
SectionEnd
