Unicode true
Target amd64-unicode
RequestExecutionLevel user
Name "OpenStudio"
OutFile "..\dist\OpenStudio-Setup-x64.exe"
InstallDir "$LOCALAPPDATA\Programs\OpenStudio Woodland"
Icon "..\build\windows\payload\pine.ico"
UninstallIcon "..\build\windows\payload\pine.ico"
SetCompressor /SOLID lzma
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\OpenStudioWoodland"
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles

Section
  SetOutPath "$INSTDIR"
  File /r "..\build\windows\payload\*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortcut "$SMPROGRAMS\OpenStudio.lnk" "$INSTDIR\pythonw.exe" '-B "$INSTDIR\studio.py"' "$INSTDIR\pine.ico"
  WriteRegStr HKCU "${KEY}" "DisplayName" "OpenStudio Woodland"
  WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\pine.ico"
  WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${KEY}" "NoModify" 1
  WriteRegDWORD HKCU "${KEY}" "NoRepair" 1
SectionEnd

Section "Uninstall"
  Delete "$SMPROGRAMS\OpenStudio.lnk"
  DeleteRegKey HKCU "${KEY}"
  !include "..\build\windows\remove.nsh"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
SectionEnd
