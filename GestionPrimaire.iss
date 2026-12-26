; Script Inno Setup pour Gestion Primaire
#define AppName "Gestion Primaire"
#define AppExe "GestionPrimaire.exe"
#define Publisher "Gestion Primaire"
#define AppVersion "1.0"

[Setup]
AppId={{A9E7A41B-1B65-4E5D-9D7E-GP2026}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#Publisher}
DefaultDirName={autopf}\Gestion Primaire
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputDir=installer
OutputBaseFilename=Setup-Gestion-Primaire
SetupIconFile=eleves\static\eleves\gp-icon.ico
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=lowest

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Files]
Source: "dist-app\GestionPrimaire.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "eleves\static\eleves\gp-icon.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; IconFilename: "{app}\gp-icon.ico"; WorkingDir: "{app}"
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"; IconFilename: "{app}\gp-icon.ico"; WorkingDir: "{app}"

[Run]
Filename: "{app}\{#AppExe}"; Description: "Ouvrir {#AppName}"; Flags: nowait postinstall skipifsilent

[Code]
var
  AdminPage: TInputQueryWizardPage;

function EscapeJson(const Value: string): string;
begin
  Result := Value;
  StringChangeEx(Result, '\', '\\', True);
  StringChangeEx(Result, '"', '\"', True);
  StringChangeEx(Result, #13, '\r', True);
  StringChangeEx(Result, #10, '\n', True);
end;

function GenerateSecret: string;
var
  I: Integer;
  Characters: string;
begin
  Characters := 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
  Result := '';
  for I := 1 to 64 do
    Result := Result + Copy(Characters, Random(Length(Characters)) + 1, 1);
end;

procedure InitializeWizard;
begin
  AdminPage := CreateInputQueryPage(
    wpSelectTasks,
    'Compte administrateur',
    'Creer un nouvel administrateur',
    'Ces informations seront utilisees pour vous connecter a Gestion Primaire.'
  );
  AdminPage.Add('Nom d''utilisateur:', False);
  AdminPage.Add('Adresse e-mail:', False);
  AdminPage.Add('Mot de passe:', True);
  AdminPage.Add('Confirmer le mot de passe:', True);
end;

function IsValidEmail(const Email: string): Boolean;
begin
  Result := (Pos('@', Email) > 1) and (Pos('.', Email) > Pos('@', Email) + 1);
end;

function CheckAdminFields: Boolean;
begin
  Result := False;
  if Trim(AdminPage.Values[0]) = '' then
  begin
    MsgBox('Saisissez le nom d''utilisateur.', mbError, MB_OK);
    Exit;
  end;
  if not IsValidEmail(Trim(AdminPage.Values[1])) then
  begin
    MsgBox('Saisissez une adresse e-mail valide.', mbError, MB_OK);
    Exit;
  end;
  if Length(AdminPage.Values[2]) < 8 then
  begin
    MsgBox('Le mot de passe doit contenir au moins 8 caracteres.', mbError, MB_OK);
    Exit;
  end;
  if AdminPage.Values[2] <> AdminPage.Values[3] then
  begin
    MsgBox('Les deux mots de passe ne correspondent pas.', mbError, MB_OK);
    Exit;
  end;
  Result := True;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  if (CurPageID = AdminPage.ID) then
    Result := CheckAdminFields;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  JsonFile, EnvFile, JsonText, EnvText: string;
  ResultCode: Integer;
begin
  if CurStep = ssPostInstall then
  begin
    EnvFile := ExpandConstant('{localappdata}\Gestion Primaire\.env');
    if not ForceDirectories(ExtractFileDir(EnvFile)) then
      RaiseException('Impossible de creer le dossier de donnees utilisateur.');
    EnvText := 'SECRET_KEY=' + GenerateSecret + #13#10 +
               'DEBUG=False' + #13#10 +
               'ALLOWED_HOSTS=127.0.0.1,localhost' + #13#10 +
               'DB_ENGINE=sqlite' + #13#10 +
               'DB_NAME=gestion_primaire.sqlite3' + #13#10;
    if not SaveStringToFile(EnvFile, EnvText, False) then
      RaiseException('Impossible de creer le fichier de configuration.');

    JsonFile := ExpandConstant('{tmp}\gp_admin.json');
    JsonText := '{' +
      '"username":"' + EscapeJson(Trim(AdminPage.Values[0])) + '",' +
      '"email":"' + EscapeJson(Trim(AdminPage.Values[1])) + '",' +
      '"password":"' + EscapeJson(AdminPage.Values[2]) + '"' +
      '}';
    if not SaveStringToFile(JsonFile, JsonText, False) then
      RaiseException('Impossible de preparer le compte administrateur.');
    if not Exec(
      ExpandConstant('{app}\{#AppExe}'),
      '--create-admin "' + JsonFile + '"',
      ExpandConstant('{app}'),
      SW_HIDE,
      ewWaitUntilTerminated,
      ResultCode
    ) then
      RaiseException('Impossible de lancer la creation du compte administrateur.');
    if ResultCode <> 0 then
      RaiseException(
        'La creation du compte administrateur a echoue (code ' +
        IntToStr(ResultCode) + '). Consultez %LOCALAPPDATA%\Gestion Primaire\GestionPrimaire.log.'
      );
  end;
end;
