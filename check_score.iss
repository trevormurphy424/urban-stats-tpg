[Setup]
AppName=Urbanstats Score Checker
AppVersion=0.1.0
DefaultDirName={pf}\us_score_checker
DefaultGroupName=us_score_checker
OutputDir=installer_output
OutputBaseFilename=Urbanstats_Score_Checker_Win_AMD64
Compression=lzma
SolidCompression=yes

[Files]
Source: "check_score.dist\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs

[Icons]
Name: "{group}\US Score Check"; Filename: "{app}\check_score.exe"
Name: "{commondesktop}\US Score Check"; Filename: "{app}\check_score.exe"; Tasks: desktopicon
Name: "{group}\US Score Check (Uninstall)"; Filename: "{uninstallexe}"

[Tasks]
Name: "desktopicon"; Description: "Create desktop shortcut"; Flags: unchecked

[Run]
Filename: "{app}\check_score.exe"; Description: "Launch Score Check Utility"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{localappdata}/Urbanstats Score Checker"