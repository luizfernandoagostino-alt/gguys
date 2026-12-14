; Gera Output\SiteAI-Setup.exe. Rode antes: pyinstaller --noconfirm SiteAI.spec
[Setup]
AppName=Site AI
AppVersion=0.2.0
DefaultDirName={autopf}\SiteAI
DefaultGroupName=Site AI
PrivilegesRequired=lowest
OutputDir=Output
OutputBaseFilename=SiteAI-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "atalho"; Description: "Criar atalho na área de trabalho"; GroupDescription: "Atalhos:"

[Files]
Source: "dist\SiteAI.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Site AI"; Filename: "{app}\SiteAI.exe"
Name: "{autodesktop}\Site AI"; Filename: "{app}\SiteAI.exe"; Tasks: atalho
