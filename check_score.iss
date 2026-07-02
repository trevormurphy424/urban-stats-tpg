[Setup]
AppName=Urbanstats Score Checker
AppVersion=1.0
DefaultDirName={pf}\Urbanstats Score Checker
DefaultGroupName=Urbanstats Score Checker
OutputDir=installer_output
OutputBaseFilename=Urbanstats_Score_Checker_Win_AMD64
Compression=lzma
SolidCompression=yes

[Files]
Source: "check_score.dist\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Urbanstats Score Check"; Filename: "{app}\check_score.exe"
Name: "{commondesktop}\Urbanstats Score Check"; Filename: "{app}\check_score.exe"; Tasks: desktopicon
Name: "{group}\Uninstall Urbanstats Score Checker"; Filename: "{uninstallexe}"

[Tasks]
Name: "desktopicon"; Description: "Create desktop shortcut"; Flags: unchecked

[Run]
Filename: "{app}\check_score.exe"; Description: "Launch Score Check Utility"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{localappdata}/Urbanstats Score Checker"