[Setup]
AppId=Ascend6943.AuctionClerk
AppName=Auction Clerk Server
AppVersion=1.0.0
DefaultDirName={localappdata}\Programs\Auction Clerk
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=AuctionClerk-Setup-x64
SetupIconFile=..\dist\auction-clerk.ico
UninstallDisplayIcon={app}\AuctionClerk.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes

[Files]
Source: "..\dist\AuctionClerk.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Auction Clerk Server"; Filename: "{app}\AuctionClerk.exe"
Name: "{autodesktop}\Auction Clerk Server"; Filename: "{app}\AuctionClerk.exe"

[Run]
Filename: "{app}\AuctionClerk.exe"; Description: "Start Auction Clerk Server"; Flags: postinstall nowait skipifsilent
