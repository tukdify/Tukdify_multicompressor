; Inno Setup script for Tukdify MultiCompressor Windows installer.
; Compiled in CI with ISCC (preinstalled on windows-latest) after PyInstaller build.
;
; Install model: per-user by default (no admin prompt required, lands in
; {localappdata}\Programs\Tukdify MultiCompressor), with an override dialog so an admin
; can install machine-wide to Program Files.

#define MyAppName "Tukdify MultiCompressor"
#define MyAppVersion "1.1.0"
#define MyAppExeName "Tukdify-MultiCompressor.exe"
#define MyAppPublisher "Tukdify"
#define MyAppContact "sourabhjangid4002@gmail.com"

[Setup]
; Stable AppId across versions to recognize upgrades
AppId={{D37E6B81-5E21-4A8C-8F74-B3C57912E8B2}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppContact={#MyAppContact}
AppSupportURL=https://github.com/Tukdify
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=Output
OutputBaseFilename=Tukdify-MultiCompressor-Setup-{#MyAppVersion}
SetupIconFile=..\assets\tukdify.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ExtraDiskSpaceRequired=104857600

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Registry]
; Windows Explorer context menu for all files
Root: HKCU; Subkey: "Software\Classes\*\shell\Compress with Tukdify MultiCompressor"; ValueType: string; ValueName: ""; ValueData: "Compress with Tukdify MultiCompressor"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\*\shell\Compress with Tukdify MultiCompressor"; ValueType: string; ValueName: "Icon"; ValueData: """{app}\{#MyAppExeName}"""; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\*\shell\Compress with Tukdify MultiCompressor\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#MyAppExeName}"" ""%1"""; Flags: uninsdeletekey

; Windows Explorer context menu for directories / folders
Root: HKCU; Subkey: "Software\Classes\Directory\shell\Compress with Tukdify MultiCompressor"; ValueType: string; ValueName: ""; ValueData: "Compress with Tukdify MultiCompressor"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\Directory\shell\Compress with Tukdify MultiCompressor"; ValueType: string; ValueName: "Icon"; ValueData: """{app}\{#MyAppExeName}"""; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\Directory\shell\Compress with Tukdify MultiCompressor\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#MyAppExeName}"" ""%1"""; Flags: uninsdeletekey

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Clean up runtime files without touching %APPDATA% user settings or compressed outputs
Type: filesandordirs; Name: "{app}"
