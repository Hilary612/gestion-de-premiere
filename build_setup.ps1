$ErrorActionPreference = "Stop"
$ProjectDir = $PSScriptRoot
Set-Location $ProjectDir

py -m pip install Django openpyxl python-dotenv pyinstaller

$DistDir = Join-Path $ProjectDir "dist-app"
$BuildDir = Join-Path $ProjectDir "build-app"
$PyInstaller = py -m PyInstaller --version
if (-not $PyInstaller) { throw "PyInstaller n'est pas disponible." }

Remove-Item -Recurse -Force $DistDir, $BuildDir -ErrorAction SilentlyContinue

py -m PyInstaller `
  --noconsole `
  --onefile `
  --name "GestionPrimaire" `
  --icon "eleves\static\eleves\gp-icon.ico" `
  --distpath $DistDir `
  --workpath $BuildDir `
  --specpath $ProjectDir `
  --collect-all django `
  --collect-submodules eleves `
  --add-data "$ProjectDir\config;config" `
  --add-data "$ProjectDir\eleves;eleves" `
  app_launcher.py

$InnoCompiler = (Get-Command ISCC.exe -ErrorAction SilentlyContinue).Source
if (-not $InnoCompiler) {
    $InnoCompiler = Get-ChildItem `
        'C:\Program Files','C:\Program Files (x86)',"$env:LOCALAPPDATA\Programs" `
        -Filter ISCC.exe -Recurse -ErrorAction SilentlyContinue |
        Select-Object -First 1 -ExpandProperty FullName
}
if (-not (Test-Path $InnoCompiler)) { throw "Inno Setup 6 n'a pas ete trouve." }

$InstallerDir = Join-Path $ProjectDir "installer"
New-Item -ItemType Directory -Force -Path $InstallerDir | Out-Null
& $InnoCompiler "GestionPrimaire.iss"
if ($LASTEXITCODE -ne 0) {
    throw "La compilation Inno Setup a echoue avec le code $LASTEXITCODE."
}

$InstallerFile = Join-Path $InstallerDir "Setup-Gestion-Primaire.exe"
if (-not (Test-Path $InstallerFile)) {
    throw "Le fichier installeur n'a pas ete genere."
}
Write-Host "Installeur cree dans: $InstallerFile"
